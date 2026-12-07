"""Generate a 1200x630 Open Graph preview image per blog article and wire its meta tags.

Usage:
    python scripts/generate_og_images.py            # every article under blog/
    python scripts/generate_og_images.py <slug> ... # only these articles

The image reuses the article's own inline cover SVG (.article-cover) next to its
eyebrow and title, rendered by headless Microsoft Edge so the site's real web fonts
are used. Output: assets/img/og/<slug>.jpg. The script then inserts or refreshes
og:image / twitter:image tags in the article's <head>, so re-running it is safe.
"""

import html
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
BLOG = ROOT / "blog"
OUT_DIR = ROOT / "assets" / "img" / "og"
SITE = "https://nicolagrillo1984.github.io/personalsite"
W, H = 1200, 630

EDGE_CANDIDATES = [
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
]

TEMPLATE = """<!doctype html>
<html lang="it"><head><meta charset="UTF-8">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,700;12..96,800&family=Inter:wght@500;600&display=block" rel="stylesheet">
<style>
  html,body{{margin:0;width:{w}px;height:{h}px;overflow:hidden;background:#121214;}}
  .card{{position:relative;width:{w}px;height:{h}px;overflow:hidden;
    background:radial-gradient(120% 90% at 0% 100%, rgba(224,138,78,0.16), transparent 55%), #121214;}}
  .art{{position:absolute;top:0;right:0;width:560px;height:{h}px;}}
  .art svg{{width:100%;height:100%;display:block;}}
  .fade{{position:absolute;inset:0;
    background:linear-gradient(90deg,#121214 0%,#121214 54%,rgba(18,18,20,0.6) 62%,rgba(18,18,20,0) 74%);}}
  .grid{{position:absolute;inset:0;opacity:.35;
    background-image:radial-gradient(rgba(243,241,234,0.22) 1px, transparent 1.2px);background-size:40px 40px;}}
  .text{{position:absolute;left:84px;top:0;bottom:0;width:560px;display:flex;flex-direction:column;justify-content:center;}}
  .eyebrow{{font:600 22px/1 Inter,sans-serif;letter-spacing:.08em;text-transform:uppercase;color:#8aa6ff;margin:0 0 26px;}}
  h1{{font-family:'Bricolage Grotesque',sans-serif;font-weight:800;color:#f3f1ea;margin:0;
    font-size:{fs}px;line-height:1.08;letter-spacing:-0.015em;text-wrap:balance;}}
  .nw{{white-space:nowrap;}}
  .rule{{width:150px;height:4px;border-radius:2px;background:#5b84ff;margin:34px 0 0;}}
  .foot{{position:absolute;left:84px;bottom:52px;font:500 22px/1 Inter,sans-serif;color:#aba79c;}}
  .foot b{{color:#f3f1ea;font-weight:600;}}
</style></head>
<body><div class="card">
  <div class="art">{svg}</div>
  <div class="grid"></div>
  <div class="fade"></div>
  <div class="text">
    <p class="eyebrow">{eyebrow}</p>
    <h1>{title}</h1>
    <div class="rule"></div>
  </div>
  <div class="foot"><b>Nicola Grillo</b> &nbsp;·&nbsp; Blog</div>
</div></body></html>
"""


def find_browser() -> Path:
    for p in EDGE_CANDIDATES:
        if p.exists():
            return p
    sys.exit("Microsoft Edge (or Chrome) not found; needed for headless rendering.")


def extract(page: str, slug: str):
    title = re.search(r"<!--EDIT:TITLE:START-->(.*?)<!--EDIT:TITLE:END-->", page, re.S)
    eyebrow = re.search(r'<p class="eyebrow[^"]*">(.*?)</p>', page, re.S)
    cover = re.search(r'<div class="article-cover[^"]*"[^>]*>\s*(<svg.*?</svg>)', page, re.S)
    if not (title and cover):
        raise ValueError(f"{slug}: missing EDIT:TITLE markers or .article-cover <svg>")
    plain_title = html.unescape(re.sub(r"<[^>]+>", "", title.group(1))).strip()
    return plain_title, (html.unescape(eyebrow.group(1)).strip() if eyebrow else "Blog"), cover.group(1)


def title_html(title: str) -> str:
    return " ".join(f'<span class="nw">{html.escape(w)}</span>' if "-" in w else html.escape(w)
                    for w in title.split(" "))


def font_size(title: str) -> int:
    n = len(title)
    if n <= 40:
        return 64
    if n <= 60:
        return 56
    if n <= 80:
        return 48
    return 42


def render(browser: Path, page_html: str, out_jpg: Path) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        src = Path(tmp) / "og.html"
        png = Path(tmp) / "og.png"
        src.write_text(page_html, encoding="utf-8")
        subprocess.run(
            [str(browser), "--headless=new", "--disable-gpu", "--hide-scrollbars",
             "--force-device-scale-factor=1", f"--window-size={W},{H}",
             "--virtual-time-budget=8000", f"--screenshot={png}", src.as_uri()],
            check=True, capture_output=True, timeout=90,
        )
        img = Image.open(png).convert("RGB").crop((0, 0, W, H))
        if img.size != (W, H):
            raise RuntimeError(f"unexpected screenshot size {img.size}")
        out_jpg.parent.mkdir(parents=True, exist_ok=True)
        img.save(out_jpg, "JPEG", quality=88, optimize=True, progressive=True)


def wire_meta(page: str, slug: str, title: str) -> str:
    nl = "\r\n" if "\r\n" in page else "\n"
    url = f"{SITE}/assets/img/og/{slug}.jpg"
    alt = html.escape(f"Copertina dell'articolo: {title}", quote=True)
    tags = nl.join([
        f'<meta property="og:image" content="{url}">',
        f'<meta property="og:image:width" content="{W}">',
        f'<meta property="og:image:height" content="{H}">',
        f'<meta property="og:image:alt" content="{alt}">',
        f'<meta name="twitter:image" content="{url}">',
    ]) + nl
    page = re.sub(r'<meta (?:property="og:image(?::\w+)?"|name="twitter:image(?::alt)?") [^>]*>\r?\n', "", page)
    anchor = re.search(r'<meta name="twitter:card"[^>]*>\r?\n', page)
    if not anchor:
        raise ValueError(f"{slug}: no twitter:card meta to anchor og:image tags")
    return page[:anchor.start()] + tags + page[anchor.start():]


def main() -> None:
    slugs = sys.argv[1:] or sorted(p.parent.name for p in BLOG.glob("*/index.html"))
    browser = find_browser()
    failed = []
    for slug in slugs:
        path = BLOG / slug / "index.html"
        try:
            with path.open(encoding="utf-8", newline="") as fh:
                page = fh.read()
            title, eyebrow, svg = extract(page, slug)
            doc = TEMPLATE.format(w=W, h=H, fs=font_size(title), svg=svg,
                                  eyebrow=html.escape(eyebrow), title=title_html(title))
            render(browser, doc, OUT_DIR / f"{slug}.jpg")
            new_page = wire_meta(page, slug, title)
            if new_page != page:
                path.write_text(new_page, encoding="utf-8", newline="")
            print(f"ok   {slug}")
        except Exception as exc:  # keep going so one bad article doesn't block the rest
            failed.append(slug)
            print(f"FAIL {slug}: {exc}")
    if failed:
        sys.exit(f"{len(failed)} failed: {', '.join(failed)}")


if __name__ == "__main__":
    main()
