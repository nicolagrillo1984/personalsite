"""Technical cover: the knowledge base that stays alive through the update loop (the article's thesis).

Flow, in the site's spark motif (bright node + dashed paths + dimmer cards, dark background, dot grid):
  a resolved case - `on_resolution(event)`, the entry point of the article's code - flows along a dashed path
  into the spark node, the "agente di aggiornamento", which only *proposes*: it emits a diff card
  (`propose_update` -> `proposals/`, +/- lines, `+ last_verified: oggi`); the proposal passes the warm
  "approva" gate (`apply_proposal`, the operator's approval in the article) and lands on the stack of
  `pages/*.md`, where the front page `pages/rimborso_promo.md` (the article's example page) gets its
  `last_verified` refreshed. One page at the back of the stack is dimmed with `status: obsolete` - the
  article's expiry path (`propose_expirations`). A faint dashed return path from the pages back to the
  cases closes the loop: the base is read by whoever resolves the next cases.

Honesty constraint: every label is a name from the article's code/frontmatter or a plain description of it;
no numbers on the image (build() asserts it: no digit in any label), no dates, no ticket ids, no product names.
`last_verified: oggi` is literal: propose_update sets last_verified=date.today().

Animation: one 6s timeline shared by every step, all with the same negative delay; a packet travels event ->
agent -> diff -> gate -> page, each station lighting up as it arrives; the dashes flow (1s) and the orbit
ring turns (6s). Frame 0 (the still / og:image) is chosen at the moment the packet reaches the gate.
"""

import re

LOOP = 6
FRAME0 = 0.58                 # fraction of the cycle shown at frame 0
DELAY = f"-{FRAME0 * LOOP:.2f}s"

# geometry (1200x630 canvas)
EV = (70, 352, 262, 118)      # event card x, y, w, h
SPARK = (528, 418)
DIFF = (700, 62, 430, 158)    # diff card x, y, w, h
GATE_C = (915, 270)           # gate pill centre
GATE_W, GATE_H = 150, 40
STACK_X, STACK_R = 720, 1130  # front page card left / right
FRONT_Y, PAGES_B = 384, 590   # front page top, bottom of every page card

EV_R = (EV[0] + EV[2], EV[1] + EV[3] // 2 + 4)
PATHS = {
    "p1": f"M{EV_R[0]},{EV_R[1]} C{EV_R[0] + 90},{EV_R[1]} {SPARK[0] - 110},{SPARK[1]} {SPARK[0] - 16},{SPARK[1]}",
    "p2": f"M{SPARK[0] + 16},{SPARK[1]} C{SPARK[0] + 110},{SPARK[1]} {DIFF[0] - 70},{DIFF[1] + 78} {DIFF[0]},{DIFF[1] + 78}",
    "p3": f"M{GATE_C[0]},{DIFF[1] + DIFF[3]} L{GATE_C[0]},{GATE_C[1] - GATE_H // 2}",
    "p4": f"M{GATE_C[0]},{GATE_C[1] + GATE_H // 2} L{GATE_C[0]},{FRONT_Y - 60}",
}
RETURN = f"M{STACK_X - 6},{PAGES_B - 22} C{STACK_X - 160},{PAGES_B + 4} {EV[0] + 230},{PAGES_B + 4} {EV[0] + 150},{EV[1] + EV[3] + 8}"

# packet windows, in % of the cycle: (start, end)
WIN = {"p1": (2, 18), "p2": (22, 42), "p3": (48, 56), "p4": (64, 74)}

LABELS = [
    "evento", "caso risolto", "on_resolution(event)",
    "agente di aggiornamento", "propone, non scrive",
    "propose_update → proposals/", "@@ pages/rimborso_promo.md", "+ last_verified: oggi",
    "approva", "apply_proposal",
    "pages/*.md", "status: obsolete", "status: active",
    "pages/rimborso_promo.md", "topic: rimborso_promo", "last_verified: oggi", "## Procedura",
]

CHECK = ('<svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="#e08a4e" stroke-width="2" '
         'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polyline points="3,8.5 6.5,12 13,4.5"/></svg>')


def _packet_keyframes(name, a, b):
    return (f"@keyframes {name}{{0%,{a}%{{offset-distance:0%;opacity:0}}"
            f"{a}%{{animation-timing-function:cubic-bezier(.45,0,.55,1)}}"
            f"{a + 2}%{{opacity:1}}{b - 2}%{{opacity:1}}"
            f"{b}%,100%{{offset-distance:100%;opacity:0}}}}")


def _glow_keyframes(name, at, off, on, length=10):
    """Station lights up when the packet arrives (at %), fades back over `length` %."""
    return f"@keyframes {name}{{0%,{at - 1}%,{at + length}%,100%{{{off}}}{at + 2}%{{{on}}}}}"


CSS = f"""
svg.kf{{position:absolute;inset:0;z-index:1}}
.pth{{fill:none;stroke:#8aa6ff;stroke-opacity:.5;stroke-width:1.6;stroke-dasharray:2 7;stroke-linecap:round;
  animation:flow 1s linear infinite}}
.ret{{fill:none;stroke:#aba79c;stroke-opacity:.28;stroke-width:1.4;stroke-dasharray:2 7;stroke-linecap:round;
  animation:flow 1s linear infinite}}
@keyframes flow{{0%{{stroke-dashoffset:0}}100%{{stroke-dashoffset:-9}}}}
.ring{{fill:none;stroke:#8aa6ff;stroke-opacity:.4;stroke-width:1.6;stroke-dasharray:2 7;stroke-linecap:round;
  transform-box:fill-box;transform-origin:center;animation:orbit 6s linear infinite}}
@keyframes orbit{{to{{transform:rotate(360deg)}}}}
.mono{{font-family:'JetBrains Mono',monospace}}
.card{{position:absolute;box-sizing:border-box;border-radius:14px;background:rgba(20,20,23,.94);
  border:1px solid rgba(243,241,234,.14)}}
.cap{{font:400 12px/1 'JetBrains Mono',monospace;letter-spacing:.1em;text-transform:uppercase;color:var(--ink-faint)}}

/* event */
.ev{{left:{EV[0]}px;top:{EV[1]}px;width:{EV[2]}px;height:{EV[3]}px;padding:18px 20px;
  animation:evg {LOOP}s infinite;animation-delay:{DELAY}}}
.ev .t{{margin:12px 0 12px;font:600 21px/1 Inter,sans-serif;color:var(--ink)}}
.ev .c{{font:400 14px/1 'JetBrains Mono',monospace;color:var(--ink-dim)}}
{_glow_keyframes("evg", 2, "border-color:rgba(243,241,234,.14)", "border-color:rgba(138,166,255,.6)", 6)}

/* spark: the update agent */
.halo{{position:absolute;left:{SPARK[0] - 95}px;top:{SPARK[1] - 95}px;width:190px;height:190px;z-index:2;opacity:.55;
  background:radial-gradient(circle closest-side,rgba(91,132,255,.30),rgba(91,132,255,0));
  animation:halo {LOOP}s ease-in-out infinite;animation-delay:{DELAY}}}
{_glow_keyframes("halo", 18, "opacity:.55;scale:1", "opacity:1;scale:1.18")}
.core{{position:absolute;left:{SPARK[0] - 12}px;top:{SPARK[1] - 12}px;width:24px;height:24px;border-radius:50%;z-index:4;
  background:#eef2ff;box-shadow:0 0 16px 6px rgba(91,132,255,.8),0 0 48px 18px rgba(91,132,255,.35);
  animation:core {LOOP}s ease-in-out infinite;animation-delay:{DELAY}}}
{_glow_keyframes("core", 18, "scale:1", "scale:1.25")}
.sl{{position:absolute;left:{SPARK[0] - 160}px;width:320px;text-align:center;z-index:4}}
.sl1{{top:{SPARK[1] + 54}px;font:800 24px/1 'Bricolage Grotesque',sans-serif;letter-spacing:-.01em;color:var(--ink)}}
.sl2{{top:{SPARK[1] + 88}px;font:400 12px/1 'JetBrains Mono',monospace;letter-spacing:.1em;text-transform:uppercase;
  color:var(--accent-strong)}}

/* diff proposal */
.diff{{left:{DIFF[0]}px;top:{DIFF[1]}px;width:{DIFF[2]}px;height:{DIFF[3]}px;padding:16px 20px;z-index:3;
  animation:dfg {LOOP}s infinite;animation-delay:{DELAY}}}
{_glow_keyframes("dfg", 42, "border-color:rgba(243,241,234,.14);box-shadow:0 0 0 rgba(91,132,255,0)",
                 "border-color:rgba(138,166,255,.7);box-shadow:0 0 22px rgba(91,132,255,.35)", 12)}
.diff .h{{font:400 14px/1 'JetBrains Mono',monospace;color:var(--accent-strong);margin-bottom:16px}}
.dl{{display:flex;align-items:center;gap:12px;height:24px;font:400 14px/1 'JetBrains Mono',monospace;white-space:pre}}
.dl .s{{width:12px;text-align:center}}
.dl.hh{{color:var(--ink-faint)}}
.dl.m .s{{color:var(--ink-faint)}} .dl.p .s{{color:var(--accent-strong)}}
.bar{{height:8px;border-radius:4px}}
.dl.m .bar{{background:rgba(171,167,156,.22)}}
.dl.p .bar{{background:rgba(138,166,255,.45)}}
.dl.p .tx{{color:var(--ink)}}
.dl.m{{background:rgba(243,241,234,.03)}} .dl.p{{background:rgba(91,132,255,.08)}}
.dl{{margin:0 -20px;padding:0 20px}}

/* approval gate */
.gate{{position:absolute;left:{GATE_C[0] - GATE_W // 2}px;top:{GATE_C[1] - GATE_H // 2}px;width:{GATE_W}px;height:{GATE_H}px;
  box-sizing:border-box;border-radius:999px;z-index:3;display:flex;align-items:center;justify-content:center;gap:9px;
  background:rgba(224,138,78,.10);border:1px solid rgba(224,138,78,.6);
  font:600 17px/1 Inter,sans-serif;color:var(--accent-2);
  animation:gtg {LOOP}s ease-in-out infinite;animation-delay:{DELAY}}}
{_glow_keyframes("gtg", 56, "box-shadow:0 0 0 rgba(224,138,78,0);background:rgba(224,138,78,.10)",
                 "box-shadow:0 0 24px rgba(224,138,78,.55);background:rgba(224,138,78,.22)", 12)}
.gfn{{position:absolute;left:{GATE_C[0] + GATE_W // 2 + 14}px;top:{GATE_C[1] - 7}px;z-index:3;
  font:400 14px/1 'JetBrains Mono',monospace;color:var(--ink-dim)}}

/* pages stack */
.plbl{{color:var(--ink-dim);position:absolute;left:{STACK_X}px;top:{FRONT_Y - 82}px;z-index:3}}
.pg{{display:flex;align-items:flex-start;justify-content:space-between;padding:10px 16px}}
.pg .fb{{width:150px;height:8px;border-radius:4px;margin-top:3px;background:rgba(243,241,234,.16)}}
.pg .st{{font:400 12px/1 'JetBrains Mono',monospace;color:var(--ink-faint)}}
.pg2{{left:{STACK_X + 24}px;top:{FRONT_Y - 60}px;width:{STACK_R - STACK_X - 48}px;height:{PAGES_B - FRONT_Y + 60}px;z-index:2;opacity:.5}}
.pg1{{left:{STACK_X + 12}px;top:{FRONT_Y - 30}px;width:{STACK_R - STACK_X - 24}px;height:{PAGES_B - FRONT_Y + 30}px;z-index:2;opacity:.85}}
.front{{left:{STACK_X}px;top:{FRONT_Y}px;width:{STACK_R - STACK_X}px;height:{PAGES_B - FRONT_Y}px;padding:15px 20px;z-index:3;
  background:rgba(22,22,26,.98);animation:fpg {LOOP}s infinite;animation-delay:{DELAY}}}
{_glow_keyframes("fpg", 74, "border-color:rgba(243,241,234,.14)", "border-color:rgba(138,166,255,.6)", 18)}
.front .fn{{font:400 14px/1 'JetBrains Mono',monospace;color:var(--ink);margin-bottom:10px}}
.fm{{font:400 13px/1 'JetBrains Mono',monospace;color:var(--ink-dim);height:20px;display:flex;align-items:center;white-space:pre}}
.fm.d{{color:var(--ink-faint)}}
.fm .k{{color:var(--ink-faint)}}
.lv{{margin:0 -8px;padding:4px 8px;border-radius:6px;animation:lvg {LOOP}s infinite;animation-delay:{DELAY}}}
{_glow_keyframes("lvg", 74, "background:rgba(91,132,255,0);color:var(--ink-dim)",
                 "background:rgba(91,132,255,.24);color:var(--ink)", 22)}
.front .bars{{margin-top:8px;display:flex;flex-direction:column;gap:9px}}
.front .bars i{{display:block;height:7px;border-radius:4px;background:rgba(243,241,234,.12)}}

/* packets */
.pkt{{position:absolute;left:0;top:0;width:9px;height:9px;border-radius:50%;z-index:5;offset-rotate:0deg;opacity:0;
  background:#eef2ff;box-shadow:0 0 8px 3px rgba(91,132,255,.8),0 0 18px 7px rgba(91,132,255,.35)}}
.pkt.w{{background:#fff3ea;box-shadow:0 0 8px 3px rgba(224,138,78,.75),0 0 18px 7px rgba(224,138,78,.3)}}
""" + "\n".join(
    f".pk-{k}{{offset-path:path('{d}');animation:pk{k} {LOOP}s infinite;animation-delay:{DELAY}}}\n"
    + _packet_keyframes(f"pk{k}", *WIN[k]) for k, d in PATHS.items())


def build() -> dict:
    for t in LABELS:
        assert not re.search(r"\d", t), f"no numbers on the image: {t!r}"
    # each station lights up exactly when its packet arrives
    assert WIN["p1"][1] == 18 and WIN["p2"][1] == 42 and WIN["p3"][1] == 56 and WIN["p4"][1] == 74
    for k, (a, b) in WIN.items():
        assert 0 < a < b < 100
    assert 0 <= FRAME0 < 1

    paths = "".join(f'<path class="pth" d="{d}"/>' for d in PATHS.values())
    pkts = "".join(f'<div class="pkt pk-{k}{" w" if k == "p4" else ""}"></div>' for k in PATHS)
    L = LABELS
    visual = f"""
<svg class="kf" viewBox="0 0 1200 630" xmlns="http://www.w3.org/2000/svg">
 <path class="ret" d="{RETURN}"/>{paths}
 <circle class="ring" cx="{SPARK[0]}" cy="{SPARK[1]}" r="46"/>
</svg>
<div class="card ev"><div class="cap">{L[0]}</div><div class="t">{L[1]}</div><div class="c">{L[2]}</div></div>
<div class="halo"></div><div class="core"></div>
<div class="sl sl1">{L[3]}</div><div class="sl sl2">{L[4]}</div>
<div class="card diff"><div class="h">{L[5]}</div>
 <div class="dl hh">{L[6]}</div>
 <div class="dl m"><span class="s">-</span><span class="bar" style="width:210px"></span></div>
 <div class="dl p"><span class="s">+</span><span class="bar" style="width:270px"></span></div>
 <div class="dl p"><span class="s">+</span><span class="tx">{L[7][2:]}</span></div>
</div>
<div class="gate">{CHECK}<span>{L[8]}</span></div><div class="gfn">{L[9]}</div>
<div class="cap plbl">{L[10]}</div>
<div class="card pg pg2"><span class="fb"></span><span class="st">{L[11]}</span></div>
<div class="card pg pg1"><span class="fb" style="width:120px"></span><span class="st">{L[12]}</span></div>
<div class="card front"><div class="fn">{L[13]}</div>
 <div class="fm d">---</div>
 <div class="fm"><span class="k">topic: </span>rimborso_promo</div>
 <div class="fm"><span class="k">status: </span>active</div>
 <div class="fm"><span class="lv"><span class="k">last_verified: </span>oggi</span></div>
 <div class="fm d">---</div>
 <div class="fm">{L[16]}</div>
 <div class="bars"><i style="width:300px"></i><i style="width:230px"></i></div>
</div>
{pkts}"""
    return {"visual": visual, "css": CSS, "meta": "", "text_width": 560, "loop": LOOP}
