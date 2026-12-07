"""Technical cover: the two channels the article contrasts, as a forked flow from "people with work to
deliver". The authorised channel passes the gates the article names (framework contract, security review,
budget + owner) and ends in a log; the personal channel (phone app, self-paid subscription, browser tab)
ends where the article says it does: no log to consult. Under the title, the four levers the article lists
for channelling instead of banning.

No numbers are shown (the article gives none). The only quantitative cue is qualitative, as in the article
("il secondo è molto più usato del primo", the official channel "arriva dopo"): more requests take the
personal lane, and they don't stop at gates.
"""

import math

SRC_X, SRC_Y, SRC_BOTTOM = 725, 82, 104
LANE_L, LANE_R = 580, 870        # lane x
BUS_Y, R = 128, 10               # horizontal fork and corner radius
STATIONS = [196, 244, 292]       # station y, same on both lanes
LOG_Y, LOG_W, LOG_H = 344, 280, 220

GATES_L = ["contratto quadro", "sicurezza", "budget · referente"]
GATES_R = ["app sul telefono", "abbonamento personale", "tab del browser"]
LEVERS = ["provisioning rapido", "accesso a basso rischio", "visibilità, non sorveglianza", "amnistia onesta"]


def _lane(x):
    s = 1 if x > SRC_X else -1
    return (f"M{SRC_X},{SRC_BOTTOM} L{SRC_X},{BUS_Y - R} Q{SRC_X},{BUS_Y} {SRC_X + s * R},{BUS_Y} "
            f"L{x - s * R},{BUS_Y} Q{x},{BUS_Y} {x},{BUS_Y + R} L{x},{LOG_Y}")


def _lane_len(x):
    # arc length of the quadratic corner (control point at the corner), integrated numerically
    n = 400
    pts = [(R * (1 - (1 - t) ** 2), R * t * t) for t in (i / n for i in range(n + 1))]
    arc = sum(math.dist(a, b) for a, b in zip(pts, pts[1:]))
    head = (BUS_Y - R - SRC_BOTTOM) + arc + (abs(x - SRC_X) - 2 * R) + arc
    return head, head + (LOG_Y - BUS_Y - R)


def _slow_keyframes():
    """Authorised lane: the request stops at every gate (the article: the official tool 'arriva dopo')."""
    head, total = _lane_len(LANE_L)
    stops = [(head + y - BUS_Y - R) / total * 100 for y in STATIONS]
    frames = ["0%{offset-distance:0%;opacity:0}", "4%{opacity:1}"]
    t = 14
    for d in stops:
        frames.append(f"{t}%,{t + 12}%{{offset-distance:{d:.2f}%}}")
        t += 20
    frames += ["90%{opacity:1}", "100%{offset-distance:100%;opacity:0}"]
    return "@keyframes slow{" + "".join(frames) + "}"


CSS = """
svg.flow{position:absolute;inset:0;z-index:1}
.lane-l{fill:none;stroke:#5b84ff;stroke-opacity:.8;stroke-width:2.2}
.lane-r{fill:none;stroke:#e08a4e;stroke-opacity:.65;stroke-width:2.2;stroke-dasharray:5 7;animation:flow 1s linear infinite}
@keyframes flow{to{stroke-dashoffset:-12}}
.lane-lbl{font:600 12.5px 'JetBrains Mono',monospace;letter-spacing:.06em}
.st{font:600 17px Inter,sans-serif;fill:var(--ink)}
.st.r{fill:var(--ink-dim)}
.src{position:absolute;left:590px;top:60px;width:270px;height:44px;box-sizing:border-box;border-radius:22px;z-index:2;
  display:flex;align-items:center;justify-content:center;gap:10px;font:600 15px/1 Inter,sans-serif;color:var(--ink);
  background:rgba(28,28,32,.94);border:1px solid rgba(243,241,234,.22)}
.src i{width:9px;height:9px;border-radius:50%;background:#eafcff;box-shadow:0 0 10px 3px rgba(94,231,255,.6)}
.log{position:absolute;top:344px;width:280px;height:220px;box-sizing:border-box;margin-left:-22px;padding:14px 20px;border-radius:14px;z-index:2}
.log.l{background:rgba(10,10,11,.82);border:1px solid rgba(91,132,255,.42);box-shadow:0 18px 50px rgba(0,0,0,.45)}
.log.r{background:rgba(10,10,11,.45);border:1px dashed rgba(224,138,78,.5)}
.log .hd{display:flex;align-items:center;gap:7px;margin-bottom:18px;font:500 12px/1 'JetBrains Mono',monospace;color:var(--ink-faint)}
.log .hd i{width:8px;height:8px;border-radius:50%;background:rgba(243,241,234,.18)}
.log .ttl{font:700 27px/1 'Bricolage Grotesque',sans-serif;letter-spacing:-.01em;margin-bottom:16px}
.log.l .ttl{color:var(--ink)} .log.r .ttl{color:var(--accent-2)}
.log pre{margin:0;font:400 13.2px/1.9 'JetBrains Mono',monospace;color:#d8d5cc;white-space:pre}
.log.r pre{color:var(--ink-faint)}
.ok{color:var(--cyan-soft)} .ko{color:var(--accent-2)}
.cur{color:var(--cyan-soft);animation:blink 1s step-end infinite}
@keyframes blink{50%{opacity:0}}
.p{position:absolute;left:0;top:0;width:10px;height:10px;border-radius:50%;z-index:3;offset-rotate:0deg}
.p.l{background:#eaf0ff;box-shadow:0 0 9px 3px rgba(138,166,255,.85),0 0 22px 8px rgba(91,132,255,.35);animation:slow 6s ease-in-out infinite}
.p.r{background:#ffe9d9;box-shadow:0 0 9px 3px rgba(224,138,78,.8),0 0 22px 8px rgba(224,138,78,.3);animation:fast 3s linear infinite}
@keyframes fast{0%{offset-distance:0%;opacity:0}6%{opacity:1}82%{opacity:.85}100%{offset-distance:100%;opacity:0}}
.levers{position:absolute;left:70px;top:300px;width:420px;z-index:2}
.levers .h{font:600 13px/1 'JetBrains Mono',monospace;letter-spacing:.06em;color:var(--accent-strong);margin-bottom:18px}
.lever{display:flex;align-items:center;gap:14px;height:48px;box-sizing:border-box;padding:0 22px 0 20px;margin-bottom:14px;width:max-content;
  border-radius:24px;background:rgba(28,28,32,.82);border:1px solid rgba(243,241,234,.14);font:600 19px/1 Inter,sans-serif;color:var(--ink)}
.lever i{width:9px;height:9px;border-radius:50%;background:#5b84ff;animation:lever 6s ease-in-out infinite}
@keyframes lever{0%,28%,100%{background:#5b84ff;box-shadow:0 0 0 0 rgba(91,132,255,0)}12%{background:#eaf0ff;box-shadow:0 0 10px 4px rgba(138,166,255,.7)}}
"""


def build() -> dict:
    lane_l, lane_r = _lane(LANE_L), _lane(LANE_R)
    stations = []
    for y, gl, gr in zip(STATIONS, GATES_L, GATES_R):
        stations.append(f'<circle cx="{LANE_L}" cy="{y}" r="6.5" fill="#121214" stroke="#8aa6ff" stroke-width="2.2"/>'
                        f'<circle cx="{LANE_L}" cy="{y}" r="2.6" fill="#8aa6ff"/>'
                        f'<text class="st" x="{LANE_L + 20}" y="{y + 6}">{gl}</text>')
        stations.append(f'<circle cx="{LANE_R}" cy="{y}" r="5.5" fill="#121214" stroke="#e08a4e" stroke-opacity=".7" stroke-width="1.6" stroke-dasharray="2.5 2.5"/>'
                        f'<text class="st r" x="{LANE_R + 20}" y="{y + 6}">{gr}</text>')
    levers = "".join(f'<div class="lever"><i style="animation-delay:-{(6 - i * 1.5) % 6:.1f}s"></i>{t}</div>'
                     for i, t in enumerate(LEVERS))
    parts_r = "".join(f'<div class="p r" style="offset-path:path(\'{lane_r}\');animation-delay:-{i + 0.4:.1f}s"></div>'
                      for i in range(3))

    visual = f"""
<svg class="flow" viewBox="0 0 1200 630" xmlns="http://www.w3.org/2000/svg">
 <path class="lane-l" d="{lane_l}"/>
 <path class="lane-r" d="{lane_r}"/>
 <text class="lane-lbl" x="{LANE_L + 20}" y="160" fill="#8aa6ff">CANALE AUTORIZZATO</text>
 <text class="lane-lbl" x="{LANE_R + 20}" y="160" fill="#e08a4e">CANALE PERSONALE</text>
 {''.join(stations)}
</svg>
<div class="p l" style="offset-path:path('{lane_l}');animation-delay:-1.2s"></div>
{parts_r}
<div class="src"><i></i>persone · lavoro da consegnare</div>
<div class="log l" style="left:{LANE_L}px"><div class="hd"><i></i><i></i><i></i>&nbsp;log</div>
 <div class="ttl">tracciabile</div>
<pre><span class="ok">✓</span> accesso registrato
<span class="ok">✓</span> condizioni verificate
<span class="ok">✓</span> log consultabile
<span class="cur">▍</span></pre></div>
<div class="log r" style="left:{LANE_R}px"><div class="hd"><i></i><i></i><i></i>&nbsp;log</div>
 <div class="ttl">pochissime tracce</div>
<pre><span class="ko">—</span> nessun log da consultare
<span class="ko">?</span> condizioni non verificate
<span class="ko">?</span> output non ricostruibile</pre></div>
<div class="levers"><div class="h">INCANALARE, NON SPEGNERE</div>{levers}</div>"""
    return {"visual": visual, "css": CSS + _slow_keyframes(), "meta": "", "text_width": 330}
