"""Technical cover: the three new roles the article describes, placed where each one sits on the path that
work takes once AI is in the loop - an implicit process becomes an automatable flow (role 01 translates
it), runs on an agent in production (role 02 owns its life cycle), produces output that someone verifies
before it becomes a decision, an email or data written in a system (role 03).

Every label is the article's own wording: "chi traduce i processi in flussi automatizzabili", "chi gestisce
il ciclo di vita degli agenti" (monitora, correzioni, aggiorna, ritira/spegne), "chi verifica gli output"
("prima che diventi una decisione, un'email inviata, un dato scritto in un sistema"), and the common thread
(dominio, giudizio, ambiguita' - not primarily machine-learning skills). No numbers are shown.

Animation (6s loop): work items flow left to right along the path, the agent's life-cycle ring turns, and
the dashed hand-offs from each role to its checkpoint stream downwards.
"""

LOOP = 6
LINE_Y = 470
STAGES = [  # x, title, subtitle, kind
    (140, "processo", "chi lo esegue", "proc"),
    (360, "flusso", "automatizzabile", "ai"),
    (600, "agente AI", "in produzione", "ai"),
    (830, "output", "generato dal modello", "ai"),
    (1050, "decisione", "email · dato in un sistema", "out"),
]
ROLES = [  # gate x on the line, card centre x, number, title, sub
    (250, 250, "01", "Chi traduce i processi in flussi automatizzabili", "dove un processo si presta e dove nasconde eccezioni"),
    (600, 600, "02", "Chi gestisce il ciclo di vita degli agenti", "monitora · raccoglie correzioni · decide quando spegnerlo"),
    (940, 948, "03", "Chi verifica gli output", "prima che diventino una decisione, un'email, un dato scritto"),
]
CARD_W, CARD_TOP, CARD_H = 304, 236, 140
RING_R = 36

CSS = f"""
svg.flow{{position:absolute;inset:0}}
.st{{font:600 14px 'JetBrains Mono',monospace;fill:var(--ink);letter-spacing:.02em}}
.ss{{font:500 12px 'JetBrains Mono',monospace;fill:var(--ink-dim)}}
.rail{{stroke:rgba(143,240,255,.32);stroke-width:1.6;stroke-dasharray:2 6}}
.node-ai{{fill:var(--panel);stroke:var(--cyan);stroke-width:2.2}}
.node-proc{{fill:var(--panel);stroke:var(--ink-dim);stroke-width:2;stroke-dasharray:3 3}}
.node-out{{fill:var(--panel);stroke:var(--accent-strong);stroke-width:2.2}}
.core-ai{{fill:var(--cyan)}} .core-out{{fill:var(--accent-strong)}} .core-proc{{fill:var(--ink-dim)}}
.gate{{fill:var(--accent-2)}}
.gate-halo{{fill:rgba(224,138,78,.28);transform-box:fill-box;transform-origin:center;animation:gh 3s ease-in-out infinite}}
@keyframes gh{{0%,100%{{transform:scale(.8);opacity:.5}}50%{{transform:scale(1.35);opacity:1}}}}
.drop{{stroke:rgba(224,138,78,.6);stroke-width:1.4;stroke-dasharray:3 6;animation:drop 1s linear infinite}}
@keyframes drop{{to{{stroke-dashoffset:-9}}}}
.item{{fill:var(--cyan-soft);animation:move 6s linear infinite}}
@keyframes move{{0%{{transform:translateX(0);opacity:0}}5%{{opacity:1}}93%{{opacity:1}}100%{{transform:translateX({STAGES[-1][0] - STAGES[0][0]}px);opacity:0}}}}
.ring{{fill:none;stroke:rgba(94,231,255,.4);stroke-width:1.3;stroke-dasharray:4 5}}
.orbit{{transform-box:view-box;transform-origin:{STAGES[2][0]}px {LINE_Y}px;animation:spin 6s linear infinite}}
@keyframes spin{{to{{transform:rotate(360deg)}}}}
.card{{position:absolute;top:{CARD_TOP}px;width:{CARD_W}px;height:{CARD_H}px;box-sizing:border-box;padding:16px 18px;border-radius:14px;z-index:2;
  background:rgba(10,10,11,.74);border:1px solid rgba(224,138,78,.32);box-shadow:0 16px 44px rgba(0,0,0,.42)}}
.card .n{{font:600 12.5px/1 'JetBrains Mono',monospace;color:var(--accent-2);letter-spacing:.06em}}
.card .h{{font:800 20px/1.12 'Bricolage Grotesque',sans-serif;color:var(--ink);letter-spacing:-.01em;margin-top:8px}}
.card .s{{font:500 11.5px/1.45 'JetBrains Mono',monospace;color:var(--ink-dim);margin-top:9px}}
.thread{{position:absolute;left:70px;bottom:40px;z-index:2;font:500 13.5px/1 'JetBrains Mono',monospace;color:var(--ink-dim)}}
.thread b{{color:var(--accent-2);font-weight:600}} .thread i{{font-style:normal;color:var(--ink)}}
"""


def build() -> dict:
    x0, x1 = STAGES[0][0], STAGES[-1][0]
    items = "".join(
        f'<circle class="item" style="animation-delay:-{d}s" cx="{x0}" cy="{LINE_Y}" r="4.5"/>' for d in (0.6, 2.1, 3.6, 5.1))
    nodes = []
    for x, title, sub, kind in STAGES:
        nodes.append(f'<circle class="node-{kind}" cx="{x}" cy="{LINE_Y}" r="15"/>'
                     f'<circle class="core-{kind}" cx="{x}" cy="{LINE_Y}" r="5"/>'
                     f'<text class="st" x="{x}" y="{LINE_Y + 54}" text-anchor="middle">{title}</text>'
                     f'<text class="ss" x="{x}" y="{LINE_Y + 73}" text-anchor="middle">{sub}</text>')
    gates, cards = [], []
    for gx, cx, num, title, sub in ROLES:
        on_agent = gx == STAGES[2][0]
        gy = LINE_Y - RING_R if on_agent else LINE_Y  # role 02 sits on the agent's life-cycle ring, not on the line
        gates.append(f'<line class="drop" x1="{gx}" y1="{CARD_TOP + CARD_H}" x2="{gx}" y2="{gy - 12}"/>'
                     f'<circle class="gate-halo" style="animation-delay:-{ROLES.index((gx, cx, num, title, sub))}s" cx="{gx}" cy="{gy}" r="14"/>'
                     f'<circle class="gate" cx="{gx}" cy="{gy}" r="7"/>')
        cards.append(f'<div class="card" style="left:{cx - CARD_W // 2}px"><div class="n">nuovo mestiere</div>'
                     f'<div class="h">{title}</div><div class="s">{sub}</div></div>')
    ax = STAGES[2][0]
    visual = f"""
<svg class="flow" viewBox="0 0 1200 630" xmlns="http://www.w3.org/2000/svg">
 <line class="rail" x1="{x0 - 40}" y1="{LINE_Y}" x2="{x1 + 40}" y2="{LINE_Y}"/>
 {items}
 <circle class="ring" cx="{ax}" cy="{LINE_Y}" r="{RING_R}"/>
 <g class="orbit"><circle cx="{ax + RING_R}" cy="{LINE_Y}" r="4" style="fill:var(--cyan-soft)"/></g>
 {''.join(nodes)}
 {''.join(gates)}
</svg>
{''.join(cards)}
<div class="thread"><b>filo comune</b> · <i>dominio · giudizio · ambiguità</i> — più che machine learning</div>"""
    return {"visual": visual, "css": CSS, "meta": "", "text_width": 1000, "loop": LOOP}
