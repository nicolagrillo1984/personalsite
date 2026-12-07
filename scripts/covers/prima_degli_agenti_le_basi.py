"""Technical cover: the article's thesis as a foundation stack plus its readiness test written as code.

Stack (bottom -> top): the four "classic" foundations the article lists, in its order - clean & governed
data, mapped & standardised processes, basic automations, conscious use of LLMs - and only on top of them
the agent (the site's spark node, linked by a dashed path; dimmer unconnected nodes around it).

Code card: the article's criterion for when an activity is ready for an agent (repetitive, structured and
reliable data, clear rules, reversible) as a plain boolean function, followed by its two caveats as
comments (costly / hard-to-correct errors -> less autonomy; decision and signature stay with a person).
No numbers: the article gives none.

Animation (6s loop): a glow climbs the four layers one by one and then reaches the agent node, whose
dashed link flows upward; in the code card a highlight steps through the four conditions (1.5s each),
with a blinking cursor.
"""

LAYERS = [  # bottom -> top
    ("01", "Dati puliti e governati"),
    ("02", "Processi mappati e standardizzati"),
    ("03", "Automazioni di base"),
    ("04", "Uso consapevole degli LLM"),
]
SX, SW, LH, GAP, DEPTH = 672, 410, 52, 12, 16   # stack left, width, layer height, gap, 3D depth
Y_BOT = 566                                      # bottom of the lowest layer
AX, AY = SX + SW / 2 + DEPTH / 2, 176            # agent node centre


def _layer_top(k):
    return Y_BOT - LH - k * (LH + GAP)


CODE = "\n".join([
    '<span class="k">def</span> <span class="f">pronta_per_agente</span>(attività) -&gt; <span class="t">bool</span>:',
    '    <span class="k">return</span> (attività.<span class="c c1">ripetitiva</span>',
    '            <span class="k">and</span> attività.<span class="c c2">dati_strutturati_affidabili</span>',
    '            <span class="k">and</span> attività.<span class="c c3">regole_chiare</span>',
    '            <span class="k">and</span> attività.<span class="c c4">reversibile</span>)<span class="cur">▍</span>',
    '',
    '<span class="cm"># errore caro o difficile da correggere → meno autonomia</span>',
    '<span class="cm"># decisione e firma: restano a una persona</span>',
])

CSS = """
svg.stk{position:absolute;inset:0}
.ly{position:absolute;box-sizing:border-box;display:flex;align-items:center;gap:16px;padding:0 20px;border-radius:10px;
  background:rgba(28,28,32,.95);border:1px solid rgba(138,166,255,.38);font:600 17px/1 Inter,sans-serif;color:var(--ink);
  animation:lyglow 6s ease-in-out infinite;z-index:1}
.ly b{font:600 13px/1 'JetBrains Mono',monospace;color:var(--accent-strong);letter-spacing:.04em}
@keyframes lyglow{0%,100%{border-color:rgba(138,166,255,.38);box-shadow:0 0 0 rgba(91,132,255,0)}
  12%{border-color:rgba(138,166,255,.95);box-shadow:0 0 24px rgba(91,132,255,.38)}30%{border-color:rgba(138,166,255,.38);box-shadow:0 0 0 rgba(91,132,255,0)}}
.cap{font:600 12px 'JetBrains Mono',monospace;letter-spacing:.08em;fill:var(--ink-faint)}
.alb{font:600 15px 'JetBrains Mono',monospace;fill:var(--ink);letter-spacing:.04em}
.asub{font:500 12px 'JetBrains Mono',monospace;fill:var(--ink-dim)}
.link{animation:flow 1s linear infinite}
@keyframes flow{to{stroke-dashoffset:18}}
.halo{transform-box:fill-box;transform-origin:center;animation:halo 6s ease-in-out infinite}
@keyframes halo{0%,100%{transform:scale(.8);opacity:.35}58%{transform:scale(.8);opacity:.35}74%{transform:scale(1.1);opacity:.75}}
.code{position:absolute;left:70px;top:304px;width:536px;box-sizing:border-box;padding:18px 22px 20px;border-radius:16px;
  background:rgba(10,10,11,.72);border:1px solid rgba(243,241,234,.12);box-shadow:0 20px 60px rgba(0,0,0,.45);z-index:2}
.code .bar{display:flex;gap:7px;margin-bottom:14px;align-items:center}
.code .bar i{width:10px;height:10px;border-radius:50%;background:rgba(243,241,234,.18);display:block}
.code .bar span{margin-left:10px;font:500 12px/1 'JetBrains Mono',monospace;color:var(--ink-faint)}
.code pre{margin:0;font:400 13.6px/1.8 'JetBrains Mono',monospace;color:#d8d5cc;white-space:pre}
.k{color:var(--accent-2)} .f{color:var(--accent-strong)} .t{color:var(--cyan-soft)} .cm{color:var(--ink-faint)}
.c{color:var(--violet);border-radius:4px;padding:1px 2px;margin:0 -2px;animation:step 6s steps(1,end) infinite}
.c2{animation-delay:-4.5s} .c3{animation-delay:-3s} .c4{animation-delay:-1.5s}
@keyframes step{0%{background:rgba(94,231,255,.18);color:var(--cyan-soft)}25%,100%{background:transparent;color:var(--violet)}}
.cur{color:var(--cyan-soft);animation:blink 1s step-end infinite}
@keyframes blink{50%{opacity:0}}
"""


def build() -> dict:
    layers, faces = [], []
    for k, (num, label) in enumerate(LAYERS):
        top = _layer_top(k)
        delay = f"-{(6 - k * 0.9) % 6:.1f}s"
        layers.append(f'<div class="ly" style="left:{SX}px;top:{top}px;width:{SW}px;height:{LH}px;animation-delay:{delay}">'
                      f'<b>{num}</b>{label}</div>')
        # 3D top + side faces (behind the front face)
        faces.append(f'<path d="M{SX + 8},{top} L{SX + 8 + DEPTH},{top - DEPTH} H{SX + SW + DEPTH - 2} '
                     f'L{SX + SW + DEPTH - 2},{top + LH - DEPTH - 6} L{SX + SW - 2},{top + LH - 8} V{top + 8} Z" '
                     f'fill="rgba(91,132,255,.10)" stroke="rgba(138,166,255,.28)" stroke-width="1"/>')
    top4 = _layer_top(3) - DEPTH
    # spark motif: bright agent node, dashed link down to the top foundation, dim unconnected nodes
    dim = [(AX - 168, AY + 38, 5), (AX + 172, AY - 18, 4.5), (AX - 110, AY - 104, 3.5), (AX + 120, AY + 92, 4),
           (AX + 236, AY + 60, 3)]
    dims = "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#8aa6ff" fill-opacity=".35"/>' for x, y, r in dim)
    faint = (f'<path d="M{AX - 168},{AY + 38} Q{AX - 90},{AY - 30} {AX - 22},{AY - 6}" fill="none" stroke="rgba(138,166,255,.18)" '
             f'stroke-dasharray="2 6"/>')
    visual = f"""
<svg class="stk" viewBox="0 0 1200 630" xmlns="http://www.w3.org/2000/svg">
 <defs><radialGradient id="halo"><stop offset="0" stop-color="#8aa6ff" stop-opacity=".7"/>
  <stop offset="1" stop-color="#5b84ff" stop-opacity="0"/></radialGradient></defs>
 {''.join(faces)}
 {faint}{dims}
 <line x1="{AX}" y1="{AY + 24}" x2="{AX}" y2="{top4 - 4}" stroke="rgba(138,166,255,.25)" stroke-width="1.5"/>
 <line class="link" x1="{AX}" y1="{top4 - 4}" x2="{AX}" y2="{AY + 24}" stroke="#8aa6ff" stroke-width="2" stroke-dasharray="4 5"/>
 <circle class="halo" cx="{AX}" cy="{AY}" r="52" fill="url(#halo)"/>
 <circle cx="{AX}" cy="{AY}" r="15" fill="#eef2ff"/>
 <circle cx="{AX}" cy="{AY}" r="24" fill="none" stroke="#8aa6ff" stroke-width="1.5" stroke-opacity=".7"/>
 <text x="{AX + 40}" y="{AY - 2}" class="alb">AGENTE</text>
 <text x="{AX + 40}" y="{AY + 17}" class="asub">con approvazione umana</text>
 <text x="{SX + SW + DEPTH}" y="{Y_BOT + 26}" class="cap" text-anchor="end">LE BASI · STRUMENTI CLASSICI</text>
</svg>
{''.join(layers)}
<div class="code"><div class="bar"><i></i><i></i><i></i><span>quando un'attività è pronta per un agente</span></div>
<pre>{CODE}</pre></div>"""
    return {"visual": visual, "css": CSS, "meta": "", "text_width": 560}
