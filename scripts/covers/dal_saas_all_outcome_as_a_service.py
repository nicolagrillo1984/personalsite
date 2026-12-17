"""Technical cover: the SaaS being absorbed by the outcome. Left, a grid of per-user licence "seats" (one user
icon per tile) moves like a conveyor belt to the right; the column leaving the grid fades and turns into three
small packets running along dashed paths (the site's "spark" motif) into a single bright node: "risultato".
The belt always reloads from the left: SaaS doesn't disappear, it *feeds* the outcome. Underneath, the two
pricing formulas as a caption: "prezzo = utenti × canone" under the grid, "prezzo = risultati × tariffa" under
the node, with the comment "ancora di nicchia".

Honesty constraint: the image claims no more than the article. Per-user licensing is weakening, not dead
(Gartner via CIO.com, July 2026), so the SaaS formula is never struck through or dimmed out; outcome-based
pricing is still niche (Bain, August 2026), hence the "ancora di nicchia" comment. No numbers on the image:
no prices, no percentages - the article's figures need their context, a cover can't give it.

"Computed, not faked" here means: build() asserts that no text label on the image contains a digit or a
currency sign (the site URL in the share image's byline excepted: it's an address, not a figure), and that
the belt's pitch (tile width + column gap) is exactly the translation of its animation - which is what makes
the 84px -> 0 jump at the end of each cycle invisible (identical tiles, static mask).

Animation: 3s cycle played twice in the 6s loop, every 3s animation with the same delay -1.9s, so frame 0
(the poster / share image) is at 1.9s into the cycle: belt at rest after its step, packets a third of the way
along the paths, node at rest just before it lights up. Dashes flow toward the node (1s), the orbit ring
turns (6s).

The "share" key renders the 1200x627 link-preview image (og:image): same frame 0, the formula strip and the grid
label replaced by a one-line formula under the title (its "# ancora di nicchia" hangs under "risultati" only),
plus a byline and a "Leggi l'articolo" pill (the whole card is the link
on LinkedIn, so the invitation is honest). One geometry for both: the left block sits 12px lower than in the
first draft of the spec, so it clears the share image's formula line.
"""

import re

# belt geometry (canvas px)
TILE_W, TILE_H, COL_GAP, ROW_GAP = 66, 54, 18, 16
PITCH = TILE_W + COL_GAP            # 84: horizontal step of the belt
ROW_PITCH = TILE_H + ROW_GAP        # 70
COLS, ROWS = 6, 3
SEATS_TOP = 304                     # window y 304-498
TRACK_LEFT = -14                    # columns at x -14 (hidden), 70, 154, 238, 322 (visible), 406 (leaving)
EXIT_X = TRACK_LEFT + (COLS - 1) * PITCH + TILE_W // 2 + 1   # 440: centre of the leaving column
ROW_Y = [SEATS_TOP + TILE_H // 2 + r * ROW_PITCH for r in range(ROWS)]   # 331, 401, 471
NODE = (950, 230)
LAND = (924, 230)
CTRL = [(620, 760), (640, 760), (660, 760)]
PATHS = [f"M{EXIT_X},{y} C{c1},{y} {c2},{NODE[1]} {LAND[0]},{LAND[1]}" for y, (c1, c2) in zip(ROW_Y, CTRL)]
DELAY = "-1.9s"

USER = ('<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#aba79c" stroke-width="1.6" '
        'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<circle cx="12" cy="8" r="4"/><path d="M4,21 C4,16 8,14 12,14 C16,14 20,16 20,21"/></svg>')

LABELS = [
    "SaaS · licenza per utente / mese",
    "risultato", "outcome",
    "# SaaS", "prezzo = utenti × canone",
    "# outcome · ", "ancora di nicchia", "prezzo = risultati × tariffa",
]
SHARE_LABELS = ["prezzo = utenti × canone", " → ", "risultati", " × tariffa", "# ancora di nicchia",
                "Nicola Grillo", "Leggi l'articolo →"]
SHARE_URL = "nicolagrillo1984.github.io/personalsite"   # an address, not a figure: exempt from the digit check

CSS = f"""
/* this PC runs a Windows contrast theme: without this, headless Edge renders in forced-colors mode */
html{{forced-color-adjust:none;color-scheme:dark}}
.glow{{position:absolute;left:{EXIT_X - 10 - 160}px;top:{ROW_Y[1] - 160}px;width:320px;height:320px;z-index:1;
  background:radial-gradient(circle closest-side,rgba(91,132,255,.10),rgba(91,132,255,0))}}
svg.paths{{position:absolute;inset:0;z-index:1}}
.pth{{fill:none;stroke:#8aa6ff;stroke-opacity:.5;stroke-width:1.6;stroke-dasharray:2 7;stroke-linecap:round;
  animation:flow 1s linear infinite}}
@keyframes flow{{0%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:-9}}}}
.ring{{fill:none;stroke:#8aa6ff;stroke-opacity:.4;stroke-width:1.6;stroke-dasharray:2 7;stroke-linecap:round;
  transform-box:fill-box;transform-origin:center;animation:orbit 6s linear infinite}}
@keyframes orbit{{to{{transform:rotate(360deg)}}}}
.glbl{{position:absolute;left:70px;top:{SEATS_TOP - 30}px;z-index:2;font:400 13px/1 'JetBrains Mono',monospace;
  letter-spacing:.08em;text-transform:uppercase;color:var(--ink-dim)}}
.seats{{position:absolute;left:0;top:{SEATS_TOP}px;width:480px;height:{ROWS * TILE_H + (ROWS - 1) * ROW_GAP}px;overflow:hidden;z-index:2;
  -webkit-mask-image:linear-gradient(90deg,transparent 0,#000 70px,#000 388px,transparent 472px);
  mask-image:linear-gradient(90deg,transparent 0,#000 70px,#000 388px,transparent 472px)}}
.track{{position:absolute;left:{TRACK_LEFT}px;top:0;display:grid;grid-template-columns:repeat({COLS},{TILE_W}px);
  grid-template-rows:repeat({ROWS},{TILE_H}px);column-gap:{COL_GAP}px;row-gap:{ROW_GAP}px;
  animation:belt 3s infinite;animation-delay:{DELAY}}}
@keyframes belt{{0%{{transform:translateX(0)}}
  10%{{transform:translateX(0);animation-timing-function:cubic-bezier(.65,0,.35,1)}}
  50%,100%{{transform:translateX({PITCH}px)}}}}
.seat{{box-sizing:border-box;border-radius:10px;background:rgba(28,28,32,.95);border:1px solid rgba(243,241,234,.16);
  display:flex;align-items:center;justify-content:center}}
.pkt{{position:absolute;left:0;top:0;width:10px;height:8px;z-index:3;offset-rotate:0deg;opacity:0;border-radius:2px;
  background:#eef2ff;box-shadow:0 0 8px 3px rgba(91,132,255,.8),0 0 18px 7px rgba(91,132,255,.35);
  animation:pmove 3s infinite,pfade 3s linear infinite;animation-delay:{DELAY},{DELAY}}}
/* transform (not the `scale` property): `scale` would apply after the motion-path offset and shrink it */
@keyframes pmove{{0%{{offset-distance:0%;border-radius:2px;transform:scale(1)}}
  40%{{offset-distance:0%;border-radius:2px;transform:scale(1);animation-timing-function:cubic-bezier(.55,0,.85,.45)}}
  80%,100%{{offset-distance:100%;border-radius:50%;transform:scale(.6)}}}}
@keyframes pfade{{0%,40%{{opacity:0}}45%,77%{{opacity:1}}80%,100%{{opacity:0}}}}
.halo{{position:absolute;left:{NODE[0] - 100}px;top:{NODE[1] - 100}px;width:200px;height:200px;z-index:3;opacity:.55;
  background:radial-gradient(circle closest-side,rgba(91,132,255,.30),rgba(91,132,255,0));
  animation:halo 3s ease-in-out infinite;animation-delay:{DELAY}}}
@keyframes halo{{0%,78%,97%,100%{{opacity:.55;scale:1}}85%{{opacity:.95;scale:1.15}}}}
.core{{position:absolute;left:{NODE[0] - 12}px;top:{NODE[1] - 12}px;width:24px;height:24px;border-radius:50%;z-index:4;
  background:#eef2ff;box-shadow:0 0 16px 6px rgba(91,132,255,.8),0 0 48px 18px rgba(91,132,255,.35);
  animation:core 3s ease-in-out infinite;animation-delay:{DELAY}}}
@keyframes core{{0%,78%,97%,100%{{scale:1}}85%{{scale:1.25}}}}
.nlbl{{position:absolute;left:{NODE[0] - 150}px;width:300px;text-align:center;z-index:4}}
.n1{{top:312px;font:800 34px/1 'Bricolage Grotesque',sans-serif;letter-spacing:-.01em;color:var(--ink)}}
.n2{{top:356px;font:400 13px/1 'JetBrains Mono',monospace;letter-spacing:.1em;text-transform:uppercase;color:var(--accent-strong)}}
.fx{{position:absolute;top:516px;z-index:2;display:flex;flex-direction:column;gap:9px}}
.fx-saas{{left:70px;align-items:flex-start}}
.fx-out{{right:70px;align-items:flex-end}}
.cm{{font:400 13px/1 'JetBrains Mono',monospace;color:var(--ink-faint);white-space:pre}}
.cm b{{font-weight:400;color:var(--accent-2)}}
.chip{{display:inline-flex;align-items:center;height:44px;box-sizing:border-box;padding:0 16px;border-radius:12px;
  font:400 19px/1 'JetBrains Mono',monospace;white-space:pre;
  background:rgba(10,10,11,.72);border:1px solid rgba(243,241,234,.12);color:var(--ink-dim)}}
.chip .w{{color:var(--ink)}} .chip .o{{color:var(--ink-faint)}} .chip .v{{color:var(--ink-dim)}}
.chip-out{{background:rgba(91,132,255,.10);border-color:rgba(138,166,255,.55);box-shadow:0 0 0 rgba(91,132,255,0);
  animation:chip 3s ease-in-out infinite;animation-delay:{DELAY}}}
.chip-out .v{{color:var(--accent-strong)}}
@keyframes chip{{0%,78%,97%,100%{{box-shadow:0 0 0 rgba(91,132,255,0)}}85%{{box-shadow:0 0 16px rgba(91,132,255,.45)}}}}
svg.farrow{{position:absolute;inset:0;z-index:2}}
"""

SHARE_CSS = """
.fstrip{display:none}
/* the formula line already says "utenti × canone": no grid label, so the formula block sits clear of the grid */
.glbl{display:none}
.sfx{position:absolute;left:70px;top:220px;z-index:2;font:400 20px/1 'JetBrains Mono',monospace;white-space:pre;color:var(--ink-dim)}
.sfx .a{color:var(--accent-strong)}
/* the comment hangs from the "risultati" span (its left edge), so it qualifies only the outcome half */
.sfx .r{position:relative}
.scm{position:absolute;left:0;top:28px;font:400 13px/1 'JetBrains Mono',monospace;color:var(--accent-2);white-space:pre}
.by{position:absolute;left:70px;top:527px;z-index:2}
.by-n{font:600 20px/1 Inter,sans-serif;color:var(--ink)}
.by-u{position:absolute;left:0;top:28px;font:400 14px/1 'JetBrains Mono',monospace;color:var(--ink-dim);white-space:nowrap}
.cta{position:absolute;right:64px;top:527px;height:56px;box-sizing:border-box;padding:0 28px;border-radius:999px;z-index:2;
  display:inline-flex;align-items:center;white-space:nowrap;background:#5b84ff;color:#ffffff;font:700 22px/1 Inter,sans-serif;
  box-shadow:0 20px 34px -14px rgba(35,71,214,.5)}
"""


def _check_labels(labels):
    for t in labels:
        assert not re.search(r"[\d€$]", t), f"no numbers or currency on the image: {t!r}"


def build() -> dict:
    _check_labels(LABELS)
    _check_labels(SHARE_LABELS)
    assert PITCH == 84 and f"translateX({PITCH}px)" in CSS, "belt step must equal the tile pitch (seamless reload)"
    assert EXIT_X == 440 and ROW_Y == [331, 401, 471]

    seats = "".join(f'<div class="seat">{USER}</div>' for _ in range(COLS * ROWS))
    paths = "".join(f'<path class="pth" d="{d}"/>' for d in PATHS)
    pkts = "".join(f'<div class="pkt" style="offset-path:path(\'{d}\')"></div>' for d in PATHS)

    visual = f"""
<div class="glow"></div>
<svg class="paths" viewBox="0 0 1200 630" xmlns="http://www.w3.org/2000/svg">{paths}
 <circle class="ring" cx="{NODE[0]}" cy="{NODE[1]}" r="58"/></svg>
<div class="glbl">{LABELS[0]}</div>
<div class="seats"><div class="track">{seats}</div></div>
{pkts}
<div class="halo"></div><div class="core"></div>
<div class="nlbl n1">{LABELS[1]}</div><div class="nlbl n2">{LABELS[2]}</div>
<div class="fstrip">
 <svg class="farrow" viewBox="0 0 1200 630" xmlns="http://www.w3.org/2000/svg">
  <line x1="392" y1="560" x2="761" y2="560" stroke="#747068" stroke-opacity=".7" stroke-width="1.6" stroke-dasharray="2 6" stroke-linecap="round"/>
  <polyline points="755,552 763,560 755,568" fill="none" stroke="#8aa6ff" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
 </svg>
 <div class="fx fx-saas"><span class="cm">{LABELS[3]}</span>
  <span class="chip"><span><span class="w">prezzo</span> <span class="o">=</span> <span class="v">utenti</span> <span class="o">×</span> <span class="v">canone</span></span></span></div>
 <div class="fx fx-out"><span class="cm">{LABELS[5]}<b>{LABELS[6]}</b></span>
  <span class="chip chip-out"><span><span class="w">prezzo</span> <span class="o">=</span> <span class="v">risultati</span> <span class="o">×</span> <span class="v">tariffa</span></span></span></div>
</div>"""

    share_visual = f"""
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@700&display=block" rel="stylesheet">
<div class="sfx">{SHARE_LABELS[0]}<span class="a">{SHARE_LABELS[1]}<span class="r">{SHARE_LABELS[2]}<span class="scm">{SHARE_LABELS[4]}</span></span>{SHARE_LABELS[3]}</span></div>
<div class="by"><div class="by-n">{SHARE_LABELS[5]}</div><div class="by-u">{SHARE_URL}</div></div>
<div class="cta">{SHARE_LABELS[6]}</div>"""

    return {"visual": visual, "css": CSS, "meta": "", "text_width": 600, "loop": 6,
            "share": {"css": SHARE_CSS, "visual": share_visual}}
