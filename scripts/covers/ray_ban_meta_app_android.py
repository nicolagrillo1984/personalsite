"""Technical cover: the race condition between "ho finito" and "ho davvero iniziato" (the article's last section).

One trigger, the spark on the left (`«Hey Meta, start GlassNotes»`), and the same moment told twice on two
lanes, "Meta AI" and "GlassNotes":
  prima - the signal "fatto" leaves while the confirmation tone is still playing, before the microphone is
          open: the uncovered window is the warm band, and Meta AI goes back to listening inside it;
  dopo  - tone, microphone open, and only then "fatto".

Honesty constraints: every label is wording from the article; the drawing shows an ORDER of events, not a
measurement, so there is no time axis, no unit and no digit on the image (build() asserts both the digits
and the order). Names are plain text: no Meta or Ray-Ban logo, no picture of the glasses.

Animation: a playhead crosses both panels together on one 6s timeline and lights each event as it reaches it;
dashes flow (1s) and the orbit ring turns (6s). Frame 0 (the still) is just after "fatto" in the second panel.
"""

import re

LOOP = 6
FRAME0 = 0.513                     # fraction of the cycle shown at frame 0
DELAY = f"-{FRAME0 * LOOP:.2f}s"

# geometry (1200x630 canvas)
PX, PW, PH = 570, 572, 232         # panels: left, width, height
PY = (66, 330)                     # panel tops
LX, LW = 126, 420                  # lanes: left inside the panel, width
Y_META, Y_APP = 92, 152            # lane centres inside the panel
SPARK = (212, 446)

# events, in px along the lane (an order, not durations)
TONE = (0, 166)                    # same in both panels: the tone does not change
MIC = TONE[1] + 4
DONE = (22, 214)                   # where "fatto" leaves: before / after the fix
RESUME = 102                       # Meta AI listens again, inside the uncovered window
RUN = (6, 88)                      # playhead travel, % of the cycle

LABELS = ["«Hey Meta, start GlassNotes»", "prima", "le due cose partono insieme", "dopo",
          "prima il microfono, poi il segnale", "Meta AI", "GlassNotes", "fatto", "riprende l'ascolto",
          "tono", "microfono aperto", "finestra scoperta"]


def pct(x):
    """Cycle % at which the playhead reaches lane position x."""
    return round(RUN[0] + (RUN[1] - RUN[0]) * x / LW, 2)


def lit(name, x, off, on, length=16):
    a = pct(x)
    return f"@keyframes {name}{{0%,{a - 1:.2f}%,{a + length:.2f}%,100%{{{off}}}{a + 2:.2f}%{{{on}}}}}"


def panel_path(ty):
    """Spark -> panel edge at height ty (the upper one stays below the title)."""
    return f"M{SPARK[0] + 16},{SPARK[1]} C{SPARK[0] + 190},{SPARK[1]} {PX - 150},{ty} {PX},{ty}"


CSS = f"""
svg.rb{{position:absolute;inset:0;z-index:1}}
.pth{{fill:none;stroke:#8aa6ff;stroke-opacity:.5;stroke-width:1.6;stroke-dasharray:2 7;stroke-linecap:round;animation:flow 1s linear infinite}}
@keyframes flow{{0%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:-9}}}}
.ring{{fill:none;stroke:#8aa6ff;stroke-opacity:.4;stroke-width:1.6;stroke-dasharray:2 7;stroke-linecap:round;
  transform-box:fill-box;transform-origin:center;animation:orbit 6s linear infinite}}
@keyframes orbit{{to{{transform:rotate(360deg)}}}}
.halo{{position:absolute;left:{SPARK[0] - 95}px;top:{SPARK[1] - 95}px;width:190px;height:190px;z-index:2;
  background:radial-gradient(circle closest-side,rgba(91,132,255,.30),rgba(91,132,255,0));
  animation:halo {LOOP}s ease-in-out infinite;animation-delay:{DELAY}}}
{lit("halo", 0, "opacity:.6;scale:1", "opacity:1;scale:1.18")}
.core{{position:absolute;left:{SPARK[0] - 12}px;top:{SPARK[1] - 12}px;width:24px;height:24px;border-radius:50%;z-index:4;
  background:#eef2ff;box-shadow:0 0 16px 6px rgba(91,132,255,.8),0 0 48px 18px rgba(91,132,255,.35)}}
.say{{position:absolute;left:{SPARK[0] - 170}px;width:340px;top:{SPARK[1] + 62}px;text-align:center;z-index:4;
  font:600 18px/1 'JetBrains Mono',monospace;color:var(--ink);white-space:nowrap}}

.pn{{position:absolute;left:{PX}px;width:{PW}px;height:{PH}px;box-sizing:border-box;border-radius:14px;z-index:3;
  background:rgba(20,20,23,.94);border:1px solid rgba(243,241,234,.14);font-family:'JetBrains Mono',monospace}}
.pn>*{{position:absolute;box-sizing:border-box;white-space:nowrap}}
.hd{{left:22px;top:22px;font:800 25px/1 'Bricolage Grotesque',sans-serif;color:var(--accent-strong)}}
.a .hd{{color:var(--accent-2)}}
.sub{{right:24px;top:28px;font-size:15px;line-height:1;color:var(--ink-dim)}}
.ln{{left:22px;font-size:15px;line-height:20px;color:var(--ink-dim)}}
.rail{{left:{LX}px;width:{LW}px;height:0;border-top:1.6px dashed rgba(243,241,234,.18)}}
.bk{{height:34px;border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:15px;line-height:1}}
.tone{{left:{LX + TONE[0]}px;width:{TONE[1] - TONE[0]}px;top:{Y_APP - 17}px;color:var(--ink-dim);
  background:#28282a;border:1px solid rgba(243,241,234,.2)}}
.mic{{left:{LX + MIC}px;width:{LW - MIC}px;top:{Y_APP - 17}px;color:var(--ink);
  background:#222a45;border:1px solid rgba(138,166,255,.5);animation:mic {LOOP}s infinite;animation-delay:{DELAY}}}
{lit("mic", MIC, "background:#222a45", "background:#324378", 24)}
.back,.mic{{justify-content:flex-end;padding-right:16px}}
.back{{left:{LX + RESUME}px;width:{LW - RESUME}px;top:{Y_META - 17}px;color:var(--accent-2);
  background:#2c221e;border:1px solid rgba(224,138,78,.45);animation:back {LOOP}s infinite;animation-delay:{DELAY}}}
{lit("back", RESUME, "background:#2c221e", "background:#513728", 30)}
.done{{width:72px;top:{Y_META - 17}px;border-radius:999px;font-weight:600;z-index:5}}
.a .done{{left:{LX + DONE[0]}px;color:#1b120b;background:var(--accent-2);animation:da {LOOP}s infinite;animation-delay:{DELAY}}}
.b .done{{left:{LX + DONE[1]}px;color:#0d1226;background:var(--accent-strong);animation:db {LOOP}s infinite;animation-delay:{DELAY}}}
{lit("da", DONE[0], "box-shadow:0 0 0 rgba(224,138,78,0)", "box-shadow:0 0 22px rgba(224,138,78,.8)")}
{lit("db", DONE[1], "box-shadow:0 0 0 rgba(91,132,255,0)", "box-shadow:0 0 24px rgba(91,132,255,.95)")}
.win{{left:{LX + DONE[0]}px;width:{MIC - DONE[0]}px;top:{Y_META - 27}px;height:{Y_APP - Y_META + 54}px;border-radius:6px;
  background:repeating-linear-gradient(135deg,rgba(224,138,78,.2) 0 5px,rgba(224,138,78,.05) 5px 11px);
  border-left:1.6px solid rgba(224,138,78,.8);border-right:1.6px solid rgba(224,138,78,.8);
  animation:win {LOOP}s infinite;animation-delay:{DELAY}}}
{lit("win", DONE[0], "opacity:.7", "opacity:1", 34)}
.wl{{left:{LX + DONE[0]}px;top:{Y_APP + 37}px;font-size:15px;line-height:1;color:var(--accent-2)}}
.up{{left:{LX + DONE[1] + 36}px;top:{Y_META + 17}px;width:0;height:{Y_APP - Y_META - 34}px;border-left:2px dotted var(--accent-strong)}}
.ph{{left:{LX}px;top:{Y_META - 30}px;width:2px;height:{Y_APP - Y_META + 60}px;border-radius:2px;z-index:4;background:#eef2ff;
  box-shadow:0 0 10px 2px rgba(91,132,255,.8);animation:ph {LOOP}s linear infinite;animation-delay:{DELAY}}}
@keyframes ph{{0%,{RUN[0]}%{{transform:translateX(0);opacity:0}}{RUN[0] + 2}%{{opacity:1}}{RUN[1] - 3}%{{opacity:1}}
  {RUN[1]}%,100%{{transform:translateX({LW}px);opacity:0}}}}
"""


def build() -> dict:
    for t in LABELS:
        assert not re.search(r"\d", t), f"no numbers on the image: {t!r}"
    # the story the picture must tell: before, "fatto" and Meta AI's resume precede the open microphone; after, it follows
    assert TONE[0] < DONE[0] < RESUME < MIC < DONE[1] < LW
    L = LABELS
    lanes = (f'<div class="ln" style="top:{Y_META - 10}px">{L[5]}</div><div class="ln" style="top:{Y_APP - 10}px">{L[6]}</div>'
             f'<div class="rail" style="top:{Y_META}px"></div><div class="rail" style="top:{Y_APP}px"></div>')
    app = f'<div class="bk tone">{L[9]}</div><div class="bk mic">{L[10]}</div>'
    visual = f"""
<svg class="rb" viewBox="0 0 1200 630" xmlns="http://www.w3.org/2000/svg">
 <path class="pth" d="{panel_path(PY[0] + PH - 22)}"/><path class="pth" d="{panel_path(PY[1] + PH // 2)}"/>
 <circle class="ring" cx="{SPARK[0]}" cy="{SPARK[1]}" r="42"/>
</svg>
<div class="halo"></div><div class="core"></div><div class="say">{L[0]}</div>
<div class="pn a" style="top:{PY[0]}px"><div class="hd">{L[1]}</div><div class="sub">{L[2]}</div>{lanes}{app}
 <div class="bk back">{L[8]}</div><div class="win"></div><div class="bk done">{L[7]}</div><div class="wl">{L[11]}</div><div class="ph"></div></div>
<div class="pn b" style="top:{PY[1]}px"><div class="hd">{L[3]}</div><div class="sub">{L[4]}</div>{lanes}{app}
 <div class="up"></div><div class="bk done">{L[7]}</div><div class="ph"></div></div>"""
    return {"visual": visual, "css": CSS, "meta": "", "text_width": 470, "loop": LOOP, "thumb": (290, 52, 904)}
