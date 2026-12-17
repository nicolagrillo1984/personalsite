"""Render an article's technical cover and wire it into the article page.

Usage:
    python scripts/render_cover.py               # every article that has a design in scripts/covers/
    python scripts/render_cover.py <slug> ...    # only these
    python scripts/render_cover.py --no-wire ... # render files only, don't touch the article HTML

Each article's cover is designed individually in scripts/covers/<slug_with_underscores>.py:

    def build() -> dict
        "visual":     HTML positioned absolutely on the 1200x630 canvas (SVG plots, code cards, diagrams...)
        "css":        CSS for that visual, including its animations (optional)
        "meta":       HTML for the line under the title, e.g. a key number (optional)
        "text_width": width in px of the title column (optional, default 560)
        "loop":       seconds of the seamless animation loop (optional, default 6)
        "thumb":      (x, y, width) of the blog-card crop on the canvas, 16:9 (optional, default: found
                      automatically around the visual)
        "share":      {"css": ..., "visual": ..., "meta": ...} (optional) - a dedicated link-preview image
                      (1200x627, the LinkedIn/Open Graph ratio): frame 0 of the same page, on a 627px-high
                      canvas, with this extra CSS appended (e.g. to hide or move cover-only elements) and this
                      extra HTML added to the visual (e.g. a byline and a "read the article" pill); "meta"
                      replaces the cover's meta line if given

Animations must be CSS animations (keyframes / transitions-free), infinite, with an iteration duration
that divides "loop" and only negative delays, so the loop is seamless and frame 0 == the still image.
The script checks this and fails otherwise. SMIL (<animate>) is not allowed: it can't be frame-stepped.

Outputs, per article:
    assets/img/covers/<slug>.jpg  2400x1260 still (frame 0) - the social share preview (og:image)
    assets/img/covers/<slug>.mp4  1600x840 silent H.264 loop - shown animated at the top of the article
    assets/img/covers/thumbs/<slug>.jpg  960x540 still of the visual alone (no title) - the blog-card image
    assets/img/covers/<slug>-share.jpg  2400x1254 share image - only for designs with a "share" key
and, unless --no-wire, it rewrites in blog/<slug>/index.html: the .article-cover contents (a muted looping
<video> with the jpg as poster) and the og:image / twitter:image tags (the -share.jpg when the design has
one, otherwise the cover jpg); and in blog/index.html the article's card image (.blog-cover). Re-running is
idempotent.
Everything shared (palette, fonts, background, eyebrow + title read from the article) lives here.
Rendering: headless Microsoft Edge driven over the DevTools protocol; encoding: ffmpeg (imageio-ffmpeg).
"""

import asyncio
import base64
import contextlib
import html
import importlib.util
import io
import re
import subprocess
import sys
import tempfile
from pathlib import Path

import aiohttp
import imageio_ffmpeg
from PIL import Image, ImageChops

ROOT = Path(__file__).resolve().parent.parent
COVERS_SRC = ROOT / "scripts" / "covers"
OUT_DIR = ROOT / "assets" / "img" / "covers"
THUMB_DIR = OUT_DIR / "thumbs"
BLOG_INDEX = ROOT / "blog" / "index.html"
SITE = "https://nicolagrillo1984.github.io/personalsite"
W, H = 1200, 630
SHARE_H = 627  # 1.91:1, the Open Graph / LinkedIn link-preview ratio
THUMB_W, THUMB_H = 960, 540
STILL_SCALE, VIDEO_SCALE, FPS = 2, 4 / 3, 30
EDGE_CANDIDATES = [
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
]

BASE = """<!doctype html><html lang="it"><head><meta charset="UTF-8">
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,700;12..96,800&family=Inter:wght@500;600&family=JetBrains+Mono:wght@400;600&display=block" rel="stylesheet">
<style>
:root{{--bg:#121214;--bg-soft:#1a1a1d;--surface:#1c1c20;--panel:#0a0a0b;--ink:#f3f1ea;--ink-dim:#aba79c;--ink-faint:#747068;
  --line:rgba(243,241,234,.1);--accent:#5b84ff;--accent-strong:#8aa6ff;--accent-2:#e08a4e;--cyan:#5ee7ff;--cyan-soft:#8ff0ff;--violet:#c9b6ff}}
/* a Windows contrast theme would otherwise make headless Edge render in forced-colors mode
   (no backgrounds/shadows, white borders) */
html{{forced-color-adjust:none;color-scheme:dark}}
html,body{{margin:0;width:{w}px;height:{h}px;overflow:hidden;background:var(--bg)}}
.cover{{position:relative;width:{w}px;height:{h}px;overflow:hidden;
  background:radial-gradient(70% 80% at 100% 0%, rgba(91,132,255,.22), transparent 60%),
             radial-gradient(60% 70% at 0% 100%, rgba(224,138,78,.13), transparent 60%),
             radial-gradient(50% 40% at 50% 75%, rgba(94,231,255,.10), transparent 70%), var(--bg)}}
.grid{{position:absolute;inset:0;opacity:.3;background-image:radial-gradient(rgba(243,241,234,.22) 1px,transparent 1.3px);background-size:36px 36px}}
.cv-text{{position:absolute;left:70px;top:58px;width:{tw}px;z-index:2}}
.cv-eyebrow{{font:600 17px/1 Inter,sans-serif;letter-spacing:.13em;text-transform:uppercase;color:var(--accent-strong);margin:0 0 18px}}
.cv-title{{font-family:'Bricolage Grotesque',sans-serif;font-weight:800;font-size:50px;line-height:1.04;letter-spacing:-.02em;color:var(--ink);margin:0;text-wrap:balance}}
.cv-meta{{margin-top:22px}}
.mono{{font-family:'JetBrains Mono',monospace}}
{css}
</style></head><body><div class="cover"><div class="grid"></div>
{visual}
<div class="cv-text"><p class="cv-eyebrow">{eyebrow}</p><h1 class="cv-title">{title}</h1><div class="cv-meta">{meta}</div></div>
</div></body></html>"""

SET_TIME = "document.getAnimations().forEach(a=>{a.pause();a.currentTime=%f});"
CHECK_LOOP = """(() => { const L = %f, bad = [];
  document.getAnimations().forEach(a => { const t = a.effect.getComputedTiming(), d = a.effect.getTiming();
    const ok = t.iterations === Infinity && t.duration > 0 && Math.abs(L / t.duration - Math.round(L / t.duration)) < 1e-6
               && (d.delay || 0) <= 0;
    if (!ok) bad.push((a.animationName || 'anim') + ' dur=' + t.duration + ' it=' + t.iterations + ' delay=' + d.delay); });
  return JSON.stringify({count: document.getAnimations().length, bad}); })()"""


def browser() -> Path:
    for p in EDGE_CANDIDATES:
        if p.exists():
            return p
    sys.exit("Microsoft Edge (or Chrome) not found; needed for headless rendering.")


def module_name(slug: str) -> str:
    return slug.replace("-", "_")


def read_article(slug: str) -> str:
    with (ROOT / "blog" / slug / "index.html").open(encoding="utf-8", newline="") as fh:
        return fh.read()


def article_text(page: str, slug: str):
    title = re.search(r"<!--EDIT:TITLE:START-->(.*?)<!--EDIT:TITLE:END-->", page, re.S)
    eyebrow = re.search(r'<p class="eyebrow[^"]*">(.*?)</p>', page, re.S)
    if not title:
        raise ValueError(f"{slug}: no EDIT:TITLE markers")
    clean = lambda s: html.unescape(re.sub(r"<[^>]+>", "", s)).strip()
    return clean(title.group(1)), clean(eyebrow.group(1)) if eyebrow else "Blog"


def load_design(slug: str) -> dict:
    src = COVERS_SRC / f"{module_name(slug)}.py"
    if not src.exists():
        raise FileNotFoundError(f"{slug}: no cover design at {src.relative_to(ROOT)}")
    spec = importlib.util.spec_from_file_location(f"cover_{module_name(slug)}", src)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.build()


class Cdp:
    def __init__(self, ws):
        self.ws, self.n = ws, 0

    async def __call__(self, method, params=None):
        self.n += 1
        await self.ws.send_json({"id": self.n, "method": method, "params": params or {}})
        while True:
            msg = await self.ws.receive_json()
            if msg.get("id") == self.n:
                if "error" in msg:
                    raise RuntimeError(f"{method}: {msg['error']}")
                return msg.get("result", {})

    async def eval(self, expr, await_promise=False):
        r = await self("Runtime.evaluate", {"expression": expr, "awaitPromise": await_promise, "returnByValue": True})
        if "exceptionDetails" in r:
            raise RuntimeError(f"JS error: {r['exceptionDetails']}")
        return r.get("result", {}).get("value")

    async def shot(self, scale, fmt, h=H):
        await self("Emulation.setDeviceMetricsOverride", {"width": W, "height": h, "deviceScaleFactor": scale, "mobile": False})
        params = {"format": fmt, "clip": {"x": 0, "y": 0, "width": W, "height": h, "scale": 1}}
        if fmt == "jpeg":
            params["quality"] = 93
        return base64.b64decode((await self("Page.captureScreenshot", params))["data"])


HIDE_TEXT = "document.querySelector('.cv-text').style.visibility='hidden';"
HIDE_VISUAL = ("document.querySelectorAll('.cover > *').forEach(e => {"
               " if (!e.classList.contains('grid')) e.style.visibility = 'hidden'; });")
SHOW_ALL = "document.querySelectorAll('.cover > *').forEach(e => e.style.visibility = '');"


def thumb_crop(bbox, box=None):
    """16:9 crop (in 1200x630 canvas px) around the visual's bounding box, or the design's own "thumb" box."""
    if box:
        x, y, w = box
        h = w * THUMB_H / THUMB_W
    else:
        x0, y0, x1, y1 = bbox
        pad = 28
        x0, y0, x1, y1 = x0 - pad, y0 - pad, x1 + pad, y1 + pad
        w, h = x1 - x0, y1 - y0
        if w / h < THUMB_W / THUMB_H:
            w = h * THUMB_W / THUMB_H
        else:
            h = w * THUMB_H / THUMB_W
        if h > H:
            h, w = H, H * THUMB_W / THUMB_H
        x, y = (x0 + x1) / 2 - w / 2, (y0 + y1) / 2 - h / 2
    x, y = min(max(x, 0), W - w), min(max(y, 0), H - h)
    return x, y, w, h


async def render_thumb(cdp, slug: str, box):
    """Blog-card thumbnail: frame 0 without the eyebrow/title/meta (the card prints those itself), cropped
    16:9 around the technical visual. The visual's extent is found by diffing against the bare background."""
    await cdp.eval(HIDE_TEXT)
    with_visual = Image.open(io.BytesIO(await cdp.shot(1, "png"))).convert("RGB")
    await cdp.eval(HIDE_VISUAL)
    bare = Image.open(io.BytesIO(await cdp.shot(1, "png"))).convert("RGB")
    await cdp.eval(SHOW_ALL + HIDE_TEXT)
    diff = ImageChops.difference(with_visual, bare).convert("L").point(lambda v: 255 if v > 18 else 0)
    bbox = diff.getbbox() or (0, 0, W, H)
    x, y, w, h = thumb_crop(bbox, box)
    full = Image.open(io.BytesIO(await cdp.shot(STILL_SCALE, "png"))).convert("RGB")
    s = STILL_SCALE
    thumb = full.crop((round(x * s), round(y * s), round((x + w) * s), round((y + h) * s)))
    thumb = thumb.resize((THUMB_W, THUMB_H), Image.LANCZOS)
    THUMB_DIR.mkdir(parents=True, exist_ok=True)
    thumb.save(THUMB_DIR / f"{slug}.jpg", "JPEG", quality=84, optimize=True, progressive=True)
    await cdp.eval(SHOW_ALL)


@contextlib.asynccontextmanager
async def edge_page(page_html: str, exe: Path, h: int = H):
    """Headless Edge with page_html loaded (fonts ready, two frames painted); yields a Cdp session."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        src = Path(tmp) / "cover.html"
        src.write_text(page_html, encoding="utf-8")
        profile = Path(tmp) / "profile"
        proc = subprocess.Popen([str(exe), "--headless=new", "--remote-debugging-port=0", f"--user-data-dir={profile}",
                                 "--hide-scrollbars", "--disable-gpu", f"--window-size={W},{h}", "about:blank"],
                                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try:
            port_file = profile / "DevToolsActivePort"
            for _ in range(100):
                if port_file.exists() and port_file.read_text().strip():
                    break
                await asyncio.sleep(0.1)
            port = int(port_file.read_text().splitlines()[0])
            async with aiohttp.ClientSession() as http:
                for _ in range(50):
                    async with http.get(f"http://127.0.0.1:{port}/json") as r:
                        pages = [t for t in await r.json() if t["type"] == "page"]
                    if pages:
                        break
                    await asyncio.sleep(0.1)
                async with http.ws_connect(pages[0]["webSocketDebuggerUrl"], max_msg_size=0) as ws:
                    cdp = Cdp(ws)
                    await cdp("Page.enable")
                    await cdp("Emulation.setDeviceMetricsOverride", {"width": W, "height": h, "deviceScaleFactor": 1, "mobile": False})
                    await cdp("Page.navigate", {"url": src.as_uri()})
                    await asyncio.sleep(0.8)
                    await cdp.eval("document.fonts.ready.then(() => true)", await_promise=True)
                    await cdp.eval("new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))", await_promise=True)
                    yield cdp
        finally:
            proc.terminate()
            proc.wait(timeout=15)


async def render_files(slug: str, page_html: str, loop: float, exe: Path, thumb_box=None):
    still_path, video_path = OUT_DIR / f"{slug}.jpg", OUT_DIR / f"{slug}.mp4"
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    async with edge_page(page_html, exe) as cdp:
        check = await cdp.eval(CHECK_LOOP % (loop * 1000))
        if '"bad":[]' not in check:
            raise ValueError(f"{slug}: animations don't loop seamlessly in {loop}s: {check}")

        await cdp.eval(SET_TIME % 0)
        png = await cdp.shot(STILL_SCALE, "png")
        still = Image.open(io.BytesIO(png)).convert("RGB")
        if still.size != (W * STILL_SCALE, H * STILL_SCALE):
            raise RuntimeError(f"unexpected still size {still.size}")
        still.save(still_path, "JPEG", quality=90, optimize=True, progressive=True)
        await render_thumb(cdp, slug, thumb_box)

        vw, vh = round(W * VIDEO_SCALE), round(H * VIDEO_SCALE)
        ff = subprocess.Popen([imageio_ffmpeg.get_ffmpeg_exe(), "-v", "error", "-y", "-f", "image2pipe",
                               "-c:v", "mjpeg", "-framerate", str(FPS), "-i", "-",
                               "-vf", f"scale={vw}:{vh}:in_range=pc:out_range=tv,format=yuv420p",
                               "-c:v", "libx264", "-preset", "slow", "-crf", "25", "-tune", "animation",
                               "-color_range", "tv", "-an", "-movflags", "+faststart", str(video_path)],
                              stdin=subprocess.PIPE)
        for f in range(round(loop * FPS)):
            await cdp.eval(SET_TIME % (f * 1000 / FPS))
            ff.stdin.write(await cdp.shot(VIDEO_SCALE, "jpeg"))
        ff.stdin.close()
        if ff.wait() != 0:
            raise RuntimeError("ffmpeg failed")
    return still_path, video_path


async def render_share(slug: str, page_html: str, exe: Path) -> Path:
    """The dedicated link-preview image: frame 0 of the share variant of the page, 1200x627 at 2x."""
    share_path = OUT_DIR / f"{slug}-share.jpg"
    async with edge_page(page_html, exe, SHARE_H) as cdp:
        await cdp.eval(SET_TIME % 0)
        img = Image.open(io.BytesIO(await cdp.shot(STILL_SCALE, "png", SHARE_H))).convert("RGB")
        if img.size != (W * STILL_SCALE, SHARE_H * STILL_SCALE):
            raise RuntimeError(f"unexpected share image size {img.size}")
        img.save(share_path, "JPEG", quality=90, optimize=True, progressive=True)
    return share_path


def wire_article(page: str, slug: str, title: str, share: bool = False) -> str:
    nl = "\r\n" if "\r\n" in page else "\n"
    rel = f"../../assets/img/covers/{slug}"
    video = (f'<!--COVER:START--><video class="tech-cover" src="{rel}.mp4" poster="{rel}.jpg" width="1600" height="840" '
             f'autoplay muted loop playsinline preload="metadata"></video><!--COVER:END-->')
    cover_re = re.compile(r'<div class="article-cover[^"]*"([^>]*)>\s*(?:<svg.*?</svg>|<!--COVER:START-->.*?<!--COVER:END-->)\s*</div>', re.S)
    m = cover_re.search(page)
    if not m:
        raise ValueError(f"{slug}: no .article-cover block to replace")
    indent = re.search(r"[ \t]*$", page[:m.start()]).group(0)
    block = f'<div class="article-cover article-cover--tech reveal"{m.group(1)}>{nl}{indent}  {video}{nl}{indent}</div>'
    page = page[:m.start()] + block + page[m.end():]

    url = f"{SITE}/assets/img/covers/{slug}{'-share' if share else ''}.jpg"
    alt = html.escape(f"Copertina dell'articolo: {title}", quote=True)
    tags = nl.join([
        f'<meta property="og:image" content="{url}">',
        f'<meta property="og:image:width" content="{W * STILL_SCALE}">',
        f'<meta property="og:image:height" content="{(SHARE_H if share else H) * STILL_SCALE}">',
        f'<meta property="og:image:alt" content="{alt}">',
        f'<meta name="twitter:image" content="{url}">',
    ]) + nl
    page = re.sub(r'<meta (?:property="og:image(?::\w+)?"|name="twitter:image(?::alt)?") [^>]*>\r?\n', "", page)
    anchor = re.search(r'<meta name="twitter:card"[^>]*>\r?\n', page)
    if not anchor:
        raise ValueError(f"{slug}: no twitter:card meta to anchor og:image tags")
    return page[:anchor.start()] + tags + page[anchor.start():]


def wire_blog_card(index: str, slug: str) -> str:
    """Swap the card's cover (old inline SVG or a previous thumbnail) in blog/index.html for the thumbnail."""
    card_re = re.compile(r'(<a class="blog-cover" href="%s/"[^>]*>)\s*(?:<svg.*?</svg>|<img [^>]*>)?\s*(</a>)' % re.escape(slug), re.S)
    m = card_re.search(index)
    if not m:
        raise ValueError(f"{slug}: no .blog-cover card in blog/index.html")
    img = (f'<img src="../assets/img/covers/thumbs/{slug}.jpg" alt="" width="{THUMB_W}" height="{THUMB_H}" '
           f'loading="lazy" decoding="async">')
    return index[:m.start()] + m.group(1) + img + m.group(2) + index[m.end():]


async def render(slug: str, exe: Path, wire: bool):
    page = read_article(slug)
    title, eyebrow = article_text(page, slug)
    d = load_design(slug)
    doc = BASE.format(w=W, h=H, tw=d.get("text_width", 560), css=d.get("css", ""), visual=d["visual"],
                      eyebrow=html.escape(eyebrow), title=html.escape(title), meta=d.get("meta", ""))
    files = await render_files(slug, doc, float(d.get("loop", 6)), exe, d.get("thumb"))
    share = d.get("share")
    if share:
        share_doc = BASE.format(w=W, h=SHARE_H, tw=d.get("text_width", 560),
                                css=d.get("css", "") + share.get("css", ""), visual=d["visual"] + share.get("visual", ""),
                                eyebrow=html.escape(eyebrow), title=html.escape(title),
                                meta=share.get("meta", d.get("meta", "")))
        share_path = await render_share(slug, share_doc, exe)
        print(f"     {slug}: {share_path.stat().st_size // 1024}KB share jpg")
    if wire:
        new_page = wire_article(page, slug, title, bool(share))
        if new_page != page:
            with (ROOT / "blog" / slug / "index.html").open("w", encoding="utf-8", newline="") as fh:
                fh.write(new_page)
        with BLOG_INDEX.open(encoding="utf-8", newline="") as fh:
            index = fh.read()
        new_index = wire_blog_card(index, slug)
        if new_index != index:
            with BLOG_INDEX.open("w", encoding="utf-8", newline="") as fh:
                fh.write(new_index)
    return files


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    wire = "--no-wire" not in sys.argv
    slugs = args or sorted(p.stem.replace("_", "-") for p in COVERS_SRC.glob("*.py"))
    exe, failed = browser(), []
    for slug in slugs:
        try:
            still, video = asyncio.run(render(slug, exe, wire))
            print(f"ok   {slug}: {still.stat().st_size // 1024}KB jpg, {video.stat().st_size // 1024}KB mp4")
        except Exception as exc:
            failed.append(slug)
            print(f"FAIL {slug}: {exc}")
    if failed:
        sys.exit(f"{len(failed)} failed: {', '.join(failed)}")


if __name__ == "__main__":
    main()
