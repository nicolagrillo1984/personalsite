"""LinkedIn post media in the author's house format (dev-only tooling, used by the
`linkedin-post-designer` agent).

    python scripts/render_linkedin_post.py <slug>          -> _export/<slug>/linkedin-post.gif (+ .mp4)
    python scripts/render_linkedin_post.py --bold "testo"  -> prints the text in Unicode bold

The post media is the article's own ANIMATED cover, in the site's original dark style (no white
background: the author rejected that), recomposed as a near-square 1200x1068 (1.125:1): eyebrow + a short headline about the
article's thesis (1-3 lines, one underlined by a hand-drawn stroke) on top, the cover's visual centred
below. Square because LinkedIn's mobile composer cropped the 1.9:1 cover GIF on both sides, cutting
the headline (Dec 2026). Output: a looping GIF (autoplays in the feed), 1080x961, plus a 1600x1424 MP4.
The headline lives in scripts/linkedin/<slug_with_underscores>.json:

    {"lines": ["...", "..."], "underline": 1}
"""
import asyncio
import html
import io
import json
import subprocess
import sys
import unicodedata
from pathlib import Path

import imageio_ffmpeg
from PIL import Image, ImageChops

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render_cover as rc  # noqa: E402  (shared headless-Edge helpers, BASE template and cover designs)

CFG_DIR = rc.ROOT / "scripts" / "linkedin"
OUT_ROOT = rc.ROOT / "_export"
GIF_FPS, GIF_W, GIF_COLORS = 15, 1080, 128  # a few MB: light enough for a LinkedIn upload
SIZE = 1200        # canvas width (1x)
HEIGHT = 1068      # 1.125:1 - the ratio of the reference post the author showed, which LinkedIn displayed uncropped
TEXT_W = 1060      # headline width: canvas minus the cover's 70px left margin and 70px right

# headline in the cover's own title style; the underline is the site's warm accent, hand-drawn
HEADLINE_CSS = """
.cv-text{top:96px}
.cv-eyebrow{font-size:20px;margin-bottom:22px}
.cv-title{font-size:var(--fs,80px);line-height:1.06}
.li-visual{position:absolute;left:0;top:0;width:1200px;height:630px}
.li-line{display:block;white-space:nowrap;width:max-content}
.li-u{position:relative}
.li-u svg{position:absolute;left:-6px;bottom:-.22em;width:calc(100% + 14px);height:.34em;overflow:visible}
"""
UNDERLINE = ('<svg viewBox="0 0 1000 30" preserveAspectRatio="none" aria-hidden="true">'
             '<path d="M6 18 C 180 9, 360 22, 540 14 S 860 10, 994 16" fill="none" stroke="#e08a4e" '
             'stroke-width="5" stroke-linecap="round" vector-effect="non-scaling-stroke"/></svg>')
# shrink the headline until every line fits; returns the headline's bottom edge and right-most line end
FIT = """(() => { const max = %d, ls = [...document.querySelectorAll('.li-line')];
  const set = v => document.documentElement.style.setProperty('--fs', v + 'px');
  let fs = 80; set(fs);
  while (fs > 44 && Math.max(...ls.map(l => l.getBoundingClientRect().width)) > max) set(--fs);
  return JSON.stringify({fs, head: document.querySelector('.cv-text').getBoundingClientRect().bottom,
                         right: Math.max(...ls.map(l => l.getBoundingClientRect().right))}); })()"""


def bold(text: str) -> str:
    """Unicode 'mathematical sans-serif bold' for LinkedIn's missing bold. Accented letters are
    decomposed (NFD) so the base letter is bold and the accent stays as a combining mark."""
    out = []
    for ch in unicodedata.normalize("NFD", text):
        if "A" <= ch <= "Z":
            out.append(chr(0x1D5D4 + ord(ch) - ord("A")))
        elif "a" <= ch <= "z":
            out.append(chr(0x1D5EE + ord(ch) - ord("a")))
        elif "0" <= ch <= "9":
            out.append(chr(0x1D7EC + ord(ch) - ord("0")))
        else:
            out.append(ch)
    return "".join(out)


def load_headline(slug: str) -> dict:
    path = CFG_DIR / f"{rc.module_name(slug)}.json"
    if not path.exists():
        sys.exit(f'{slug}: write the headline first in {path.relative_to(rc.ROOT)} '
                 '({"lines": [...], "underline": <index>})')
    cfg = json.loads(path.read_text(encoding="utf-8"))
    lines = cfg.get("lines") or []
    if not 1 <= len(lines) <= 3:
        sys.exit(f"{slug}: the headline needs 1-3 lines, got {len(lines)}")
    return {"lines": lines, "underline": cfg.get("underline", len(lines) - 1)}


async def render(slug: str, exe: Path) -> Path:
    head = load_headline(slug)
    _, eyebrow = rc.article_text(rc.read_article(slug), slug)
    d = rc.load_design(slug)
    u = head["underline"]
    title = "".join(f'<span class="li-line{" li-u" if i == u else ""}">{html.escape(t)}{UNDERLINE if i == u else ""}</span>'
                    for i, t in enumerate(head["lines"]))
    doc = rc.BASE.format(w=SIZE, h=HEIGHT, tw=TEXT_W, css=d.get("css", "") + HEADLINE_CSS,
                         visual=f'<div class="li-visual">{d["visual"]}</div>', eyebrow=html.escape(eyebrow),
                         title=title, meta="")
    out_dir = OUT_ROOT / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    mp4, gif = out_dir / "linkedin-post.mp4", out_dir / "linkedin-post.gif"
    loop = float(d.get("loop", 6))
    vw, vh = round(SIZE * rc.VIDEO_SCALE), round(HEIGHT * rc.VIDEO_SCALE)
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    async with rc.edge_page(doc, exe, HEIGHT) as cdp:
        layout = json.loads(await cdp.eval(FIT % TEXT_W))
        if layout["right"] > SIZE - 60:
            raise ValueError(f"{slug}: a headline line is too long even at 44px ({layout}); shorten it")
        # where the visual really is: diff frame 0 with and without it (glows/masks fool the DOM boxes)
        await cdp.eval(rc.SET_TIME % 0)
        await cdp.eval(rc.HIDE_TEXT)
        with_visual = Image.open(io.BytesIO(await cdp.shot(1, "png", HEIGHT))).convert("RGB")
        await cdp.eval(rc.HIDE_VISUAL)
        bare = Image.open(io.BytesIO(await cdp.shot(1, "png", HEIGHT))).convert("RGB")
        await cdp.eval(rc.SHOW_ALL)
        diff = ImageChops.difference(with_visual, bare).convert("L").point(lambda v: 255 if v > 18 else 0)
        _, top, _, bottom = diff.getbbox() or (0, 0, SIZE, rc.H)
        room = HEIGHT - layout["head"]
        offset = round(layout["head"] + max(48, (room - (bottom - top)) / 2) - top)
        await cdp.eval(f"document.querySelector('.li-visual').style.top = '{offset}px'")
        ff = subprocess.Popen([ffmpeg, "-v", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg",
                               "-framerate", str(rc.FPS), "-i", "-",
                               "-vf", f"scale={vw}:{vh}:in_range=pc:out_range=tv,format=yuv420p",
                               "-c:v", "libx264", "-preset", "slow", "-crf", "20", "-tune", "animation",
                               "-an", "-movflags", "+faststart", str(mp4)], stdin=subprocess.PIPE)
        for f in range(round(loop * rc.FPS)):
            await cdp.eval(rc.SET_TIME % (f * 1000 / rc.FPS))
            ff.stdin.write(await cdp.shot(rc.VIDEO_SCALE, "jpeg", HEIGHT))
        ff.stdin.close()
        if ff.wait() != 0:
            raise RuntimeError("ffmpeg (mp4) failed")
    pal = (f"fps={GIF_FPS},scale={GIF_W}:-1:flags=lanczos,split[a][b];"
           f"[a]palettegen=max_colors={GIF_COLORS}:stats_mode=diff[p];"
           "[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle")
    subprocess.run([ffmpeg, "-v", "error", "-y", "-i", str(mp4), "-vf", pal, "-loop", "0", str(gif)], check=True)
    print(f"ok   {slug}: headline {layout['fs']}px; {gif.relative_to(rc.ROOT)} ({gif.stat().st_size // 1024}KB) + "
          f"{mp4.name} ({mp4.stat().st_size // 1024}KB, {vw}x{vh}), {loop:g}s loop")
    return gif


def main():
    if "--bold" in sys.argv:
        sys.stdout.reconfigure(encoding="utf-8")  # the Windows console codepage has no Unicode bold
        print(bold(" ".join(sys.argv[sys.argv.index("--bold") + 1:])))
        return
    slugs = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not slugs:
        sys.exit(__doc__)
    exe = rc.browser()
    for slug in slugs:
        asyncio.run(render(slug, exe))


if __name__ == "__main__":
    main()
