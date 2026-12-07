"""Technical cover: the operating model the article argues for - a small stable core ("nucleo stabile",
custodian of competence and culture) with ad-hoc mission teams of people + AI agents that form around a
problem, solve it and dissolve to re-form elsewhere. The 50 -> 10 people-per-project figure is the
article's own scenario.

Every term on the image is quoted from the article: nucleo stabile, competenza, cultura, problema, team ad
hoc, persone, agenti AI, risolto / si scioglie, 50 -> 10 persone. No data series is plotted.

Animation (6s loop): each of the three teams cycles assembled -> problem solved -> members flow back to
the core -> a new problem emerges -> members arrive from the core. The three teams are phase-shifted, so
frame 0 (the share image) shows three complete teams, one of them with its problem just solved.
"""

import math

CORE = (905, 332)
CORE_R = 50
# mission spots: (problem centre, phase offset in seconds of the 6s cycle, member kinds)
MISSIONS = [
    ((905, 112), 0.6, "PAPA"),
    ((1088, 444), 2.25, "PAAP"),
    ((722, 444), 4.6, "APPA"),
]
TEAM_R = 58
LOOP = 6

CSS = """
svg.org{position:absolute;inset:0}
.big{font-family:'Bricolage Grotesque',sans-serif;font-weight:800;font-size:46px;line-height:1;color:var(--ink);letter-spacing:-.02em}
.big .arr{color:var(--accent-strong);font-weight:700;padding:0 .12em}
.big-lbl{font:500 15px/1.45 'JetBrains Mono',monospace;color:var(--ink-dim);margin-top:8px}
.legend{position:absolute;left:70px;bottom:46px;display:flex;gap:22px;align-items:center;z-index:2;
  font:500 13.5px/1 'JetBrains Mono',monospace;color:var(--ink-dim)}
.legend span{display:flex;align-items:center;gap:8px}
.legend i{display:block;width:11px;height:11px}
.legend .lp{border-radius:50%;background:var(--accent-strong)}
.legend .la{border-radius:3px;background:var(--cyan)}
.legend .lq{width:9px;height:9px;background:var(--accent-2);transform:rotate(45deg)}
.legend .lok{color:var(--cyan-soft)}
.lbl{font:600 13.5px 'JetBrains Mono',monospace;fill:var(--ink);letter-spacing:.03em}
.sub{font:500 12px 'JetBrains Mono',monospace;fill:var(--ink-dim);letter-spacing:.03em}
.person{fill:var(--accent-strong)}
.agent{fill:var(--cyan)}
.spoke{stroke:rgba(243,241,234,.32);stroke-width:1.2}
.bound{fill:rgba(91,132,255,.05);stroke:rgba(138,166,255,.35);stroke-width:1;stroke-dasharray:3 5}
.path{fill:none;stroke:rgba(138,166,255,.5);stroke-width:1.3;stroke-dasharray:3 7;animation:flow 1.5s linear infinite}
.orbit{fill:none;stroke:rgba(243,241,234,.13);stroke-width:1;stroke-dasharray:2 9;animation:flow 3s linear infinite}
@keyframes flow{to{stroke-dashoffset:-20}}
.core-ring{fill:rgba(91,132,255,.16);stroke:var(--accent);stroke-width:2}
.halo{transform-box:fill-box;transform-origin:center;animation:halo 3s ease-in-out infinite}
@keyframes halo{0%,100%{transform:scale(.85);opacity:.45}50%{transform:scale(1.18);opacity:.9}}
/* one mission = team (members + spokes + boundary) + problem node; 6s cycle, phase set by negative delay */
.team{transform-box:view-box;animation:team 6s cubic-bezier(.45,0,.35,1) infinite}
@keyframes team{0%,40%{transform:translate(0,0) scale(1);opacity:1}
  52%,60%{transform:translate(var(--dx),var(--dy)) scale(.25);opacity:0}
  76%,100%{transform:translate(0,0) scale(1);opacity:1}}
.prob{transform-box:fill-box;transform-origin:center;animation:prob 6s ease-in-out infinite}
@keyframes prob{0%,20%{fill:var(--accent-2);transform:rotate(45deg) scale(1);opacity:1}
  28%,40%{fill:var(--cyan-soft);transform:rotate(45deg) scale(1);opacity:1}
  47%,56%{fill:var(--cyan-soft);transform:rotate(45deg) scale(.3);opacity:0}
  57%{fill:var(--accent-2)}
  64%,100%{fill:var(--accent-2);transform:rotate(45deg) scale(1);opacity:1}}
.pglow{transform-box:fill-box;transform-origin:center;animation:pglow 6s ease-in-out infinite}
@keyframes pglow{0%,20%{opacity:.75;fill:rgba(224,138,78,.35)}28%,40%{opacity:.9;fill:rgba(94,231,255,.35)}
  47%,58%{opacity:0;fill:rgba(94,231,255,.35)}59%{fill:rgba(224,138,78,.35)}66%,100%{opacity:.75;fill:rgba(224,138,78,.35)}}
"""


def _member(kind, x, y):
    if kind == "P":
        return f'<circle class="person" cx="{x:.1f}" cy="{y:.1f}" r="8"/>'
    return f'<rect class="agent" x="{x - 7:.1f}" y="{y - 7:.1f}" width="14" height="14" rx="3.5"/>'


def _mission(centre, phase, kinds):
    px, py = centre
    cx, cy = CORE
    to_core = math.atan2(cy - py, cx - px)
    members, spokes = [], []
    for off, kind in zip((62, 132, 228, 298), kinds):
        a = to_core + math.radians(off)
        mx, my = px + TEAM_R * math.cos(a), py + TEAM_R * math.sin(a)
        spokes.append(f'<line class="spoke" x1="{px}" y1="{py}" x2="{mx:.1f}" y2="{my:.1f}"/>')
        members.append(_member(kind, mx, my))
    # dashed "spark" path from the core rim to the team boundary
    d = math.hypot(px - cx, py - cy)
    ux, uy = (px - cx) / d, (py - cy) / d
    path = (f'<path class="path" style="animation-delay:-{phase:.2f}s" d="M{cx + ux * (CORE_R + 8):.1f},{cy + uy * (CORE_R + 8):.1f} '
            f'L{px - ux * (TEAM_R + 18):.1f},{py - uy * (TEAM_R + 18):.1f}"/>')
    dx, dy = (cx - px) * 0.8, (cy - py) * 0.8
    team = (f'<g class="team" style="--dx:{dx:.0f}px;--dy:{dy:.0f}px;transform-origin:{px}px {py}px;animation-delay:-{phase:.2f}s">'
            f'<circle class="bound" cx="{px}" cy="{py}" r="{TEAM_R + 16}"/>{"".join(spokes)}{"".join(members)}</g>')
    prob = (f'<circle class="pglow" style="animation-delay:-{phase:.2f}s" cx="{px}" cy="{py}" r="20"/>'
            f'<rect class="prob" style="animation-delay:-{phase:.2f}s" x="{px - 9}" y="{py - 9}" width="18" height="18" rx="2"/>')
    return path + team + prob


def build() -> dict:
    cx, cy = CORE
    core_people = "".join(
        f'<circle class="person" cx="{cx + 21 * math.cos(math.radians(a)):.1f}" cy="{cy + 21 * math.sin(math.radians(a)):.1f}" r="7.5"/>'
        for a in (-90, 30, 150))
    visual = f"""
<svg class="org" viewBox="0 0 1200 630" xmlns="http://www.w3.org/2000/svg">
 <defs>
  <radialGradient id="coreglow"><stop offset="0" stop-color="#5b84ff" stop-opacity=".55"/><stop offset="1" stop-color="#5b84ff" stop-opacity="0"/></radialGradient>
 </defs>
 <circle class="orbit" cx="{cx}" cy="{cy}" r="222"/>
 {''.join(_mission(*m) for m in MISSIONS)}
 <circle class="halo" cx="{cx}" cy="{cy}" r="{CORE_R + 30}" fill="url(#coreglow)"/>
 <circle class="core-ring" cx="{cx}" cy="{cy}" r="{CORE_R}"/>
 {core_people}
 <text x="{cx}" y="{cy + CORE_R + 26}" class="lbl" text-anchor="middle">nucleo stabile</text>
 <text x="{cx}" y="{cy + CORE_R + 44}" class="sub" text-anchor="middle">competenza · cultura</text>
</svg>
<div class="legend"><span><i class="lp"></i>persone</span><span><i class="la"></i>agenti AI</span>
<span><i class="lq"></i>problema → <b class="lok">risolto</b> → il team si scioglie</span></div>"""

    meta = ('<div class="big">50<span class="arr">→</span>10</div>'
            '<div class="big-lbl">persone per progetto: oggi → forse tra qualche anno</div>')
    return {"visual": visual, "css": CSS, "meta": meta, "text_width": 560, "thumb": (280, 20, 900), "loop": LOOP}
