"""Technical cover: the article's method instead of a number.

- Under the title, the anecdotal "30%" the article opens with, questioned exactly as the article does
  (of what, compared to what, measured how) - the only number on the cover, quoted from the article.
- Top right, the repeatable measurement loop the article prescribes: a baseline timed on a sample of real
  cases before the tool, the tool in use, then the same measure on the same kind of case after 3-6 months
  ("passati tre o sei mesi"), around the three measures (time on a specific task, error rate, cost per result).
- Bottom, the article's definition of cost per result: total cost (licence + human review + corrections)
  divided by the units of output actually delivered and accepted - "non costo per ora".
"""

import math

CX, CY, RR = 935, 196, 112      # measurement loop
NODES = [  # (angle clockwise from top, title, subtitle, label anchor)
    (0, "baseline", "prima · casi reali", "right"),
    (120, "strumento", "in uso", "right"),
    (240, "stessa misura", "dopo qualche mese", "left"),
]


def _pt(deg, r=RR):
    a = math.radians(deg)
    return CX + r * math.sin(a), CY - r * math.cos(a)


CSS = """
.claim{display:flex;align-items:center;gap:22px;margin-top:6px}
.pct{position:relative;font:800 66px/1 'Bricolage Grotesque',sans-serif;letter-spacing:-.03em;color:var(--ink-dim)}
.pct sup{font-size:34px;color:var(--accent-2);margin-left:4px;vertical-align:26px}
.claim .cl{display:flex;flex-direction:column;gap:7px;font:500 14px/1.3 'JetBrains Mono',monospace;color:var(--ink-faint)}
.claim .cl b{font-weight:500;color:var(--ink-dim)}
.claim .cl em{font-style:normal;color:var(--accent-2)}
svg.loop{position:absolute;inset:0;z-index:1}
.ring{fill:none;stroke:rgba(138,166,255,.35);stroke-width:1.6;stroke-dasharray:3 6;animation:flow 1s linear infinite}
@keyframes flow{to{stroke-dashoffset:-9}}
.chev{fill:none;stroke:#8aa6ff;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round}
.nt{font:700 19px 'Bricolage Grotesque',sans-serif;fill:var(--ink);letter-spacing:-.01em}
.ns{font:500 12.5px 'JetBrains Mono',monospace;fill:var(--ink-dim)}
.ctr{font:500 13px 'JetBrains Mono',monospace;fill:var(--ink-dim)}
.ctr-h{font:600 11.5px 'JetBrains Mono',monospace;fill:var(--accent-strong);letter-spacing:.08em}
.halo{transform-box:fill-box;transform-origin:center;animation:node 6s ease-out infinite}
@keyframes node{0%{transform:scale(1.4);opacity:1}25%{transform:scale(.8);opacity:.25}100%{transform:scale(1.4);opacity:1}}
.orb{position:absolute;left:0;top:0;width:11px;height:11px;border-radius:50%;background:#eafcff;z-index:2;
  box-shadow:0 0 10px 4px rgba(94,231,255,.75),0 0 26px 10px rgba(94,231,255,.3);offset-rotate:0deg;
  animation:orbit 6s linear infinite}
@keyframes orbit{to{offset-distance:100%}}
.fx{position:absolute;left:70px;right:70px;top:368px;height:202px;box-sizing:border-box;padding:0 38px;display:flex;flex-direction:column;justify-content:center;border-radius:20px;z-index:2;
  background:rgba(10,10,11,.6);border:1px solid rgba(243,241,234,.12);box-shadow:0 20px 60px rgba(0,0,0,.4)}
.fx .h{font:600 12.5px/1 'JetBrains Mono',monospace;letter-spacing:.06em;color:var(--ink-faint);margin-bottom:18px}
.fx .h b{color:var(--accent-strong);font-weight:600}
.row{display:flex;align-items:center;gap:32px}
.lhs{font:800 44px/1.03 'Bricolage Grotesque',sans-serif;letter-spacing:-.02em;color:var(--ink);white-space:nowrap}
.eq{font:700 40px/1 'Bricolage Grotesque',sans-serif;color:var(--ink-dim)}
.frac{display:flex;flex-direction:column;align-items:center}
.num{display:flex;align-items:center;gap:12px}
.t{font:700 31px/1 'Bricolage Grotesque',sans-serif;letter-spacing:-.01em;padding:8px 16px;border-radius:13px;white-space:nowrap;
  animation:term 6s ease-in-out infinite}
.t1{color:var(--accent-strong);background:rgba(91,132,255,.12)}
.t2{color:var(--cyan-soft);background:rgba(94,231,255,.09)}
.t3{color:var(--accent-2);background:rgba(224,138,78,.11)}
@keyframes term{0%,40%,100%{box-shadow:inset 0 0 0 1px rgba(243,241,234,0)}15%{box-shadow:inset 0 0 0 1px rgba(243,241,234,.45)}}
.op{font:600 26px/1 'JetBrains Mono',monospace;color:var(--ink-faint)}
.bar{align-self:stretch;height:2px;margin:14px 0 12px;background:rgba(243,241,234,.55);border-radius:1px}
.den{font:700 31px/1 'Bricolage Grotesque',sans-serif;letter-spacing:-.01em;color:var(--ink)}
.den span{color:var(--ink-dim);font-weight:700}
"""


def build() -> dict:
    ring = (f"M{CX},{CY - RR} A{RR},{RR} 0 0 1 {CX},{CY + RR} A{RR},{RR} 0 0 1 {CX},{CY - RR}")
    nodes, chevs = [], []
    for i, (deg, title, sub, side) in enumerate(NODES):
        x, y = _pt(deg)
        delay = (6 - deg / 60) % 6  # the orbiting dot passes this node at t = deg/360 * 6s
        nodes.append(f'<circle class="halo" style="animation-delay:-{delay:.0f}s" cx="{x:.1f}" cy="{y:.1f}" r="19" fill="url(#halo)"/>'
                     f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="#121214" stroke="#8ff0ff" stroke-width="2.2"/>'
                     f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="#8ff0ff"/>')
        if deg == 0:
            tx, ty, anchor = x + 24, y - 2, "start"
        elif side == "right":
            tx, ty, anchor = x + 22, y + 26, "start"
        else:
            tx, ty, anchor = x - 22, y + 26, "end"
        nodes.append(f'<text class="nt" x="{tx:.0f}" y="{ty:.0f}" text-anchor="{anchor}">{title}</text>'
                     f'<text class="ns" x="{tx:.0f}" y="{ty + 19:.0f}" text-anchor="{anchor}">{sub}</text>')
        # direction chevron halfway to the next node, pointing clockwise
        mid = deg + 60
        mx, my = _pt(mid)
        a = math.radians(mid)
        tx_, ty_ = math.cos(a), math.sin(a)          # tangent (clockwise) in screen coords
        nx_, ny_ = math.sin(a), -math.cos(a)         # outward normal
        s = 7
        p1 = (mx - tx_ * s + nx_ * s, my - ty_ * s + ny_ * s)
        p2 = (mx - tx_ * s - nx_ * s, my - ty_ * s - ny_ * s)
        chevs.append(f'<path class="chev" d="M{p1[0]:.1f},{p1[1]:.1f} L{mx:.1f},{my:.1f} L{p2[0]:.1f},{p2[1]:.1f}"/>')

    visual = f"""
<svg class="loop" viewBox="0 0 1200 630" xmlns="http://www.w3.org/2000/svg">
 <defs><radialGradient id="halo"><stop offset="0" stop-color="#5ee7ff" stop-opacity=".55"/>
  <stop offset="1" stop-color="#5ee7ff" stop-opacity="0"/></radialGradient></defs>
 <circle cx="{CX}" cy="{CY}" r="{RR + 0.5}" fill="rgba(94,231,255,.035)"/>
 <path class="ring" d="{ring}"/>
 {''.join(chevs)}
 <text class="ctr-h" x="{CX}" y="{CY - 34}" text-anchor="middle">TRE MISURE</text>
 <text class="ctr" x="{CX}" y="{CY - 8}" text-anchor="middle">tempo · task</text>
 <text class="ctr" x="{CX}" y="{CY + 14}" text-anchor="middle">tasso di errore</text>
 <text class="ctr" x="{CX}" y="{CY + 36}" text-anchor="middle">costo/risultato</text>
 {''.join(nodes)}
</svg>
<div class="orb" style="offset-path:path('{ring}')"></div>
<div class="fx"><div class="h"><b>COSTO PER RISULTATO</b> · non costo per ora</div>
 <div class="row"><div class="lhs">costo per<br>risultato</div><div class="eq">=</div>
  <div class="frac"><div class="num"><span class="t t1">licenza</span><span class="op">+</span>
   <span class="t t2" style="animation-delay:-4s">revisione umana</span><span class="op">+</span>
   <span class="t t3" style="animation-delay:-2s">correzioni</span></div>
   <div class="bar"></div><div class="den">output consegnato <span>e accettato</span></div></div></div></div>"""

    meta = ('<div class="claim"><div class="pct">30%<sup>?</sup></div><div class="cl">'
            '<b>«con l\'AI risparmiamo il 30% del tempo»</b>'
            '<span>di cosa · rispetto a cosa · <em>misurato come</em></span></div></div>')
    return {"visual": visual, "css": CSS, "meta": meta, "text_width": 560}
