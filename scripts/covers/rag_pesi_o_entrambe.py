"""Technical cover: the hybrid the article describes - dynamic routing between parametric knowledge (weights)
and retrieval from an external index - plus the RAG formulation from Lewis et al. (2020), the paper the
article cites as combining a parametric memory with a non-parametric one.

Formula (RAG-Sequence, Lewis et al. 2020):  p(y|x) ≈ Σ_{z ∈ top-k(p(·|x))} p_η(z|x) · p_θ(y|x,z)
  z  = documents retrieved from the external index (non-parametric memory), p_η = retriever
  θ  = the generator's weights (parametric memory)

Diagram: question -> router -> either the weights-only lane (stable, general facts) or the retrieval lane
(recent / specific / verifiable info: retriever -> top-k documents). Both lanes end in the same LLM node,
because - as the article stresses - even with retrieval the model still uses its own weights to read what
it got. The retrieved documents also feed the answer's "fonte" badge (traceability). No numbers on purpose:
the article gives none for this topic.

Animation (6s loop): a query packet takes the weights-only lane in the first half of the loop and the
retrieval lane in the second; the formula's p_η term glows while the retrieval lane is active, the p_θ
term glows whenever a packet reaches the LLM; lane dashes flow continuously.
"""

QY = 468                     # band centre line
X_Q0, X_Q1 = 70, 196         # question pill
RX = 282                     # router centre x
Y_UP, Y_DN = 390, 532        # lane y
X_RET0, X_RET1 = 392, 528    # retriever box
X_DOC0, X_DOC1 = 580, 712    # top-k documents
X_LLM0, X_LLM1 = 790, 914    # LLM box
X_ANS0, X_ANS1 = 990, 1130   # answer pill

UP = f"M{X_Q1},{QY} H{RX - 26} M{RX + 26},{QY} C{RX + 70},{QY} {RX + 60},{Y_UP} {RX + 130},{Y_UP} H{X_LLM0 - 110} " \
     f"C{X_LLM0 - 40},{Y_UP} {X_LLM0 - 50},{QY} {X_LLM0},{QY}"
DN = f"M{RX + 26},{QY} C{RX + 70},{QY} {RX + 50},{Y_DN} {X_RET0},{Y_DN} M{X_RET1},{Y_DN} H{X_DOC0} " \
     f"M{X_DOC1},{Y_DN} H{X_LLM0 - 110} C{X_LLM0 - 40},{Y_DN} {X_LLM0 - 50},{QY} {X_LLM0},{QY}"
OUT = f"M{X_LLM1},{QY} H{X_ANS0}"
# continuous paths for the travelling packets (through the boxes)
P_UP = f"M{X_Q1},{QY} H{RX + 26} C{RX + 70},{QY} {RX + 60},{Y_UP} {RX + 130},{Y_UP} H{X_LLM0 - 110} " \
       f"C{X_LLM0 - 40},{Y_UP} {X_LLM0 - 50},{QY} {X_LLM0 + 62},{QY} H{X_ANS0}"
P_DN = f"M{X_Q1},{QY} H{RX + 26} C{RX + 70},{QY} {RX + 50},{Y_DN} {X_RET0},{Y_DN} H{X_LLM0 - 110} " \
       f"C{X_LLM0 - 40},{Y_DN} {X_LLM0 - 50},{QY} {X_LLM0 + 62},{QY} H{X_ANS0}"
SRC = f"M{(X_DOC0 + X_DOC1) / 2},{Y_DN + 52} V{Y_DN + 66} H{X_ANS0 + 46} V{QY + 62}"

CSS = """
svg.rag{position:absolute;inset:0}
.lane{fill:none;stroke-width:2;stroke-linecap:round}
.dash{fill:none;stroke-width:2;stroke-dasharray:3 9;animation:flow 1s linear infinite}
@keyframes flow{to{stroke-dashoffset:-12}}
.lbl{font:500 13px 'JetBrains Mono',monospace;fill:var(--ink-dim)}
.lbl b{font-weight:600}
.n{position:absolute;z-index:2;box-sizing:border-box;display:flex;align-items:center;justify-content:center;flex-direction:column;
  font:600 16px/1.15 Inter,sans-serif;color:var(--ink);text-align:center}
.n small{font:500 12px/1.2 'JetBrains Mono',monospace;color:var(--ink-dim);margin-top:4px}
.q{border-radius:22px;background:rgba(243,241,234,.06);border:1px solid rgba(243,241,234,.3)}
.router{width:52px;height:52px;transform:rotate(45deg);border-radius:10px;background:rgba(224,138,78,.14);
  border:1.5px solid var(--accent-2);box-shadow:0 0 22px rgba(224,138,78,.25)}
.rlbl{position:absolute;font:600 12px/1 'JetBrains Mono',monospace;letter-spacing:.06em;text-transform:uppercase;color:var(--accent-2)}
.ret{border-radius:12px;background:rgba(28,28,32,.92);border:1px solid rgba(94,231,255,.5)}
.doc{position:absolute;z-index:2;width:44px;height:54px;border-radius:6px;background:#1c1c20;border:1px solid rgba(94,231,255,.55)}
.doc::before,.doc::after{content:"";position:absolute;left:8px;right:8px;height:2px;border-radius:1px;background:rgba(143,240,255,.5)}
.doc::before{top:14px}.doc::after{top:24px;right:16px}
.llm{border-radius:16px;background:rgba(91,132,255,.16);border:1.5px solid var(--accent-strong);
  box-shadow:0 0 30px rgba(91,132,255,.25);font:800 24px/1 'Bricolage Grotesque',sans-serif;animation:llm 3s ease-in-out -.9s infinite}
@keyframes llm{0%,100%{box-shadow:0 0 30px rgba(91,132,255,.22)}60%{box-shadow:0 0 44px 4px rgba(138,166,255,.5)}}
.llm small{font-weight:500}
.ans{border-radius:22px;background:rgba(243,241,234,.08);border:1px solid rgba(243,241,234,.35)}
.src{position:absolute;padding:5px 10px;border-radius:10px;font:600 12px/1 'JetBrains Mono',monospace;color:var(--cyan-soft);
  background:rgba(94,231,255,.10);border:1px solid rgba(94,231,255,.45)}
.pkt{position:absolute;left:0;top:0;width:12px;height:12px;margin:-6px 0 0 -6px;border-radius:50%;offset-rotate:0deg;z-index:1;
  offset-anchor:center}
.pkt.w{background:#eef2ff;box-shadow:0 0 10px 4px rgba(138,166,255,.75),0 0 26px 10px rgba(91,132,255,.35);animation:pw 6s linear infinite}
.pkt.r{background:#eafcff;box-shadow:0 0 10px 4px rgba(94,231,255,.75),0 0 26px 10px rgba(94,231,255,.35);animation:pr 6s linear infinite}
@keyframes pw{0%{offset-distance:0%;opacity:0}4%{opacity:1}46%{opacity:1}50%,100%{offset-distance:100%;opacity:0}}
@keyframes pr{0%,50%{offset-distance:0%;opacity:0}54%{opacity:1}96%{opacity:1}100%{offset-distance:100%;opacity:0}}
.card{position:absolute;right:60px;top:62px;width:470px;box-sizing:border-box;padding:18px 24px 20px;border-radius:16px;
  background:rgba(10,10,11,.72);border:1px solid rgba(243,241,234,.12);box-shadow:0 20px 60px rgba(0,0,0,.45)}
.card .hd{font:500 12px/1 'JetBrains Mono',monospace;color:var(--ink-faint);margin-bottom:18px;display:flex;gap:7px;align-items:center}
.card .hd i{width:10px;height:10px;border-radius:50%;background:rgba(243,241,234,.18);display:block}
.card .hd span{margin-left:10px}
.fx{font:400 27px/1 'Bricolage Grotesque',sans-serif;font-weight:700;color:var(--ink);white-space:nowrap;letter-spacing:-.01em}
.fx sub{font:500 13px/0 'JetBrains Mono',monospace;color:var(--ink-dim)}
.fx .sig{font-size:36px;vertical-align:-4px;margin-right:2px}
.fx .t{border-radius:8px;padding:2px 5px}
.fx .eta{color:var(--cyan-soft);animation:eta 6s ease-in-out -1.6s infinite}
.fx .th{color:var(--accent-strong);animation:th 3s ease-in-out -.9s infinite}
@keyframes eta{0%,45%,100%{background:rgba(94,231,255,0)}68%{background:rgba(94,231,255,.16)}}
@keyframes th{0%,100%{background:rgba(91,132,255,0)}60%{background:rgba(91,132,255,.2)}}
.leg{margin-top:18px;display:grid;grid-template-columns:auto 1fr;gap:7px 14px;font:500 13px/1.35 'JetBrains Mono',monospace;color:var(--ink-dim)}
.leg b{font-weight:600}
.leg .c{color:var(--cyan-soft)} .leg .a{color:var(--accent-strong)}
"""


def build() -> dict:
    cy_doc = Y_DN - 27
    docs = "".join(f'<div class="doc" style="left:{X_DOC0 + 10 + k * 14}px;top:{cy_doc - k * 5}px"></div>' for k in range(3))
    visual = f"""
<svg class="rag" viewBox="0 0 1200 630" xmlns="http://www.w3.org/2000/svg">
 <defs><marker id="ah" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto">
  <path d="M0,0 L8,4 L0,8 z" fill="rgba(243,241,234,.55)"/></marker></defs>
 <path class="lane" d="{UP}" stroke="rgba(138,166,255,.28)"/>
 <path class="lane" d="{DN}" stroke="rgba(94,231,255,.25)"/>
 <path class="lane" d="{OUT}" stroke="rgba(243,241,234,.25)" marker-end="url(#ah)"/>
 <path class="dash" d="{UP}" stroke="#8aa6ff"/>
 <path class="dash" d="{DN}" stroke="#8ff0ff"/>
 <path class="dash" d="{OUT}" stroke="#f3f1ea" stroke-opacity=".6"/>
 <path d="{SRC}" fill="none" stroke="rgba(94,231,255,.4)" stroke-width="1.3" stroke-dasharray="2 5" marker-end="url(#ah)"/>
 <text x="{RX + 140}" y="{Y_UP - 16}" class="lbl"><tspan fill="#8aa6ff" font-weight="600">solo pesi</tspan> · fatti stabili e generali</text>
 <text x="{RX + 140}" y="{Y_DN - 42}" class="lbl"><tspan fill="#8ff0ff" font-weight="600">recupero</tspan> · info recenti, verificabili</text>
</svg>
<div class="n q" style="left:{X_Q0}px;top:{QY - 22}px;width:{X_Q1 - X_Q0}px;height:44px">domanda</div>
<div class="n router" style="left:{RX - 26}px;top:{QY - 26}px"></div>
<div class="rlbl" style="left:{RX - 60}px;top:{QY + 46}px;width:120px;text-align:center">router</div>
<div class="n ret" style="left:{X_RET0}px;top:{Y_DN - 25}px;width:{X_RET1 - X_RET0}px;height:50px">retriever<small>p<sub>η</sub>(z | x)</small></div>
{docs}
<div class="rlbl" style="left:{X_DOC0 - 10}px;top:{Y_DN + 36}px;width:{X_DOC1 - X_DOC0 + 20}px;text-align:center;color:var(--cyan-soft)">top-k · z</div>
<div class="n llm" style="left:{X_LLM0}px;top:{QY - 44}px;width:{X_LLM1 - X_LLM0}px;height:88px">LLM<small>pesi θ</small></div>
<div class="n ans" style="left:{X_ANS0}px;top:{QY - 22}px;width:{X_ANS1 - X_ANS0}px;height:44px">risposta</div>
<div class="src" style="left:{X_ANS0 + 22}px;top:{QY + 38}px">↗ fonte</div>
<div class="pkt w" style="animation-delay:-1.4s;offset-path:path('{P_UP}')"></div>
<div class="pkt r" style="animation-delay:-1.4s;offset-path:path('{P_DN}')"></div>
<div class="card"><div class="hd"><i></i><i></i><i></i><span>RAG-Sequence · Lewis et al., 2020</span></div>
<div class="fx">p(y|x) ≈ <span class="sig">Σ</span><sub>z ∈ top-k</sub> <span class="t eta">p<sub>η</sub>(z|x)</span> <span class="t th">p<sub>θ</sub>(y|x,z)</span></div>
<div class="leg"><b>z</b><span>documenti recuperati · memoria non parametrica</span>
<b class="c">η</b><span>retriever · sceglie i top-k documenti</span>
<b class="a">θ</b><span>pesi del generatore · memoria parametrica</span></div></div>"""
    return {"visual": visual, "css": CSS, "meta": "", "text_width": 560}
