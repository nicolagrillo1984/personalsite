"""Technical cover: the Multi-Token Prediction chain described in the article (DeepSeek-V3 technical report).

The main model predicts t(i+1); sequential MTP modules predict t(i+2), t(i+3), each one combining the
previous depth's representation h(k-1) with the embedding of the next input token. Embedding layer and
output head are shared by all depths (one bar each, spanning the three columns). Every depth has its own
loss on the same position i: that is the "denser training signal" the article is about.

The only numbers shown (≈1.8x tokens/s, 85-90% second-token acceptance) are quoted from the article,
which reports them as the inference-time *re-use* of the MTP modules, not the technique's main purpose -
the meta block keeps that hierarchy (training first, inference re-use second).

Animation (6s loop): dashes flow upward along every connector (input -> embedding -> block -> head -> target),
the hand-off of h(k-1) to the next depth flows as moving dashes, and a soft glow climbs the blocks and target
pills level by level, a beat later per depth.
"""

# column geometry (canvas px)
COLS = [  # x-left, label, block-label, input, target, loss
    (650, "modello principale", "Transformer", "t<sub>i</sub>", "t<sub>i+1</sub>", "ℒ<sub>main</sub>"),
    (820, "MTP · profondità 1", "Transformer", "t<sub>i+1</sub>", "t<sub>i+2</sub>", "ℒ<sub>MTP·1</sub>"),
    (990, "MTP · profondità 2", "Transformer", "t<sub>i+2</sub>", "t<sub>i+3</sub>", "ℒ<sub>MTP·2</sub>"),
]
CW = 150                  # column width
Y_HDR = 44                # column header baseline area
Y_TGT, H_PILL = 70, 34    # target pills
Y_HEAD, H_BAR = 132, 42   # shared output head
Y_BLK = 222               # blocks top
Y_MAIN_B = 404            # main stack bottom
Y_TRM, H_TRM = 238, 58    # MTP transformer block
Y_CMB = 352               # MTP combine node (concat + proj) centre y
Y_EMB = 452               # shared embedding bar
Y_IN = 534                # input pills


def _delay(col, level):
    """Negative delay for the glow wave: climbs level by level, a beat later per depth."""
    return f"-{(3 - (level * 0.45 + col * 0.35)) % 3:.2f}s"


def _cx(i):
    return COLS[i][0] + CW / 2


CSS = """
svg.mtp{position:absolute;inset:0}
.hdr{position:absolute;width:150px;text-align:center;font:600 12px/1 'JetBrains Mono',monospace;letter-spacing:.06em;
  text-transform:uppercase;color:var(--ink-dim)}
.hdr.main{color:var(--accent-strong)}
.pill{position:absolute;height:34px;border-radius:17px;display:flex;align-items:center;justify-content:center;gap:10px;
  font:600 16px/1 'JetBrains Mono',monospace;color:var(--ink);box-sizing:border-box}
.pill sub,.pill sup,.box sub{font-size:.68em;line-height:0}
.tgt{background:rgba(94,231,255,.10);border:1px solid rgba(94,231,255,.45)}
.tgt.main{background:rgba(91,132,255,.16);border-color:rgba(138,166,255,.6)}
.tgt .loss{font-weight:400;font-size:13px;color:var(--ink-dim)}
.inp{background:rgba(243,241,234,.05);border:1px solid rgba(243,241,234,.22);color:var(--ink-dim);font-weight:400}
.bar{position:absolute;left:650px;width:490px;height:42px;border-radius:12px;box-sizing:border-box;display:flex;
  align-items:center;justify-content:space-between;padding:0 18px;font:600 15px/1 Inter,sans-serif;color:var(--ink);
  background:rgba(201,182,255,.09);border:1px solid rgba(201,182,255,.42)}
.bar i{font:500 12px/1 'JetBrains Mono',monospace;font-style:normal;color:var(--violet);letter-spacing:.06em;text-transform:uppercase}
.box{position:absolute;box-sizing:border-box;border-radius:12px;display:flex;align-items:center;justify-content:center;
  font:600 14px/1.2 'JetBrains Mono',monospace;color:var(--ink);text-align:center}
.blk{background:rgba(28,28,32,.92);border:1px solid rgba(94,231,255,.5)}
.blk.main{border-color:rgba(138,166,255,.65)}
.stack{background:rgba(28,28,32,.92);border:1px solid rgba(138,166,255,.35)}
.cmb{border-radius:10px;background:rgba(10,10,11,.9);border:1px dashed rgba(94,231,255,.55);color:var(--cyan-soft);
  font:500 12px/1.25 'JetBrains Mono',monospace}
.hl{font:500 13px 'JetBrains Mono',monospace;fill:var(--cyan-soft)}
.hl tspan{font-size:9.5px}
.st{margin-top:4px;display:grid;gap:14px}
.st div{font:500 14.5px/1.45 'JetBrains Mono',monospace;color:var(--ink-dim);padding-left:16px;border-left:2px solid var(--line)}
.st div b{display:block;font:700 13px/1 Inter,sans-serif;letter-spacing:.12em;text-transform:uppercase;margin-bottom:6px}
.st .p{border-left-color:var(--accent-strong)} .st .p b{color:var(--accent-strong)}
.st .s{border-left-color:rgba(94,231,255,.45)} .st .s b{color:var(--cyan-soft)}
.st .s em{font-style:normal;color:var(--ink)}
/* animation: 6s loop */
.flow{animation:flow 1.5s linear infinite}
@keyframes flow{to{stroke-dashoffset:-20}}
.up{animation:up 1s linear infinite}
@keyframes up{to{stroke-dashoffset:-10}}
.tgt,.glow{animation:breathe 3s ease-in-out infinite}
@keyframes breathe{0%,100%{box-shadow:0 0 0 0 rgba(94,231,255,0)}50%{box-shadow:0 0 20px 3px rgba(94,231,255,.30)}}
.cv-meta{margin-top:64px}
"""


def build() -> dict:
    main_x, mtp1_x, mtp2_x = (c[0] for c in COLS)
    parts_html, svg = [], []

    for i, (x, hdr, _blk, inp, tgt, loss) in enumerate(COLS):
        main = " main" if i == 0 else ""
        parts_html.append(f'<div class="hdr{main}" style="left:{x}px;top:{Y_HDR}px">{hdr}</div>')
        parts_html.append(f'<div class="pill tgt{main}" style="left:{x}px;top:{Y_TGT}px;width:{CW}px;'
                          f'animation-delay:{_delay(i, 4)}"><span>{tgt}</span><span class="loss">{loss}</span></div>')
        parts_html.append(f'<div class="pill inp" style="left:{x + 25}px;top:{Y_IN}px;width:{CW - 50}px"><span>{inp}</span></div>')

    # main model: a stack of transformer blocks (xL), drawn as receding cards
    for k, inset in enumerate((16, 8, 0)):
        top = Y_BLK + 16 - inset
        cls = "box blk main glow" if inset == 0 else "box stack"
        label = "Transformer<br>blocks × L" if inset == 0 else ""
        parts_html.append(f'<div class="{cls}" style="left:{main_x + 12 + inset}px;top:{top}px;width:{CW - 24 - 2 * inset}px;'
                          f'height:{Y_MAIN_B - Y_BLK - 16}px;animation-delay:{_delay(0, 2)}">{label}</div>')
    # MTP modules: one transformer block + the combine step
    for i, x in ((1, mtp1_x), (2, mtp2_x)):
        parts_html.append(f'<div class="box blk glow" style="left:{x + 12}px;top:{Y_TRM}px;width:{CW - 24}px;height:{H_TRM}px;'
                          f'animation-delay:{_delay(i, 2)}">Transformer<br>block</div>')
        parts_html.append(f'<div class="box cmb" style="left:{x + 22}px;top:{Y_CMB - 22}px;width:{CW - 44}px;height:44px">'
                          f'norm · concat<br>proiezione</div>')
    parts_html.append(f'<div class="bar" style="top:{Y_HEAD}px">Output head<i>condivisa</i></div>')
    parts_html.append(f'<div class="bar" style="top:{Y_EMB}px">Embedding<i>condiviso</i></div>')

    # vertical data paths per column (input -> embedding -> block -> head -> target)
    for i in range(3):
        cx = _cx(i)
        segs = [(Y_IN, Y_EMB + H_BAR), (Y_EMB, Y_CMB + 22 if i else Y_MAIN_B),
                (Y_BLK if i == 0 else Y_TRM, Y_HEAD + H_BAR), (Y_HEAD, Y_TGT + H_PILL)]
        if i:
            segs.insert(2, (Y_CMB - 22, Y_TRM + H_TRM))
        for a, b in segs:
            svg.append(f'<line x1="{cx}" y1="{a}" x2="{cx}" y2="{b + 4}" stroke="rgba(243,241,234,.16)" stroke-width="1.5" '
                       f'marker-end="url(#ah)"/>')
            svg.append(f'<line class="up" x1="{cx}" y1="{a}" x2="{cx}" y2="{b + 8}" stroke="{"#8aa6ff" if i == 0 else "#8ff0ff"}" '
                       f'stroke-opacity=".8" stroke-width="2" stroke-dasharray="3 7"/>')

    # h(k-1) hand-off: from the previous depth's output (just under the head) to the next depth's combine node
    y_out = Y_HEAD + H_BAR + 22
    for k, (src, dst) in enumerate(((0, 1), (1, 2)), start=1):
        sx, dx = _cx(src), COLS[dst][0] + 22
        gx = COLS[dst][0] - 10
        d = f"M{sx},{y_out} H{gx} V{Y_CMB} H{dx - 2}"
        svg.append(f'<path d="{d}" fill="none" stroke="rgba(94,231,255,.25)" stroke-width="1.5"/>')
        svg.append(f'<path class="flow" d="{d}" fill="none" stroke="#5ee7ff" stroke-width="2" stroke-dasharray="4 6" '
                   f'marker-end="url(#ahc)"/>')
        svg.append(f'<circle cx="{sx}" cy="{y_out}" r="3.5" fill="#5ee7ff"/>')
        svg.append(f'<text x="{gx - 8}" y="{y_out - 8}" class="hl" text-anchor="end">h<tspan dy="-6">{k - 1}</tspan></text>')

    visual = f"""
<svg class="mtp" viewBox="0 0 1200 630" xmlns="http://www.w3.org/2000/svg">
 <defs>
  <marker id="ah" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto">
   <path d="M0,0 L8,4 L0,8 z" fill="rgba(243,241,234,.4)"/></marker>
  <marker id="ahc" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto">
   <path d="M0,0 L8,4 L0,8 z" fill="#5ee7ff"/></marker>
  <filter id="glow" x="-50%" y="-10%" width="200%" height="120%"><feGaussianBlur stdDeviation="3" result="b"/>
   <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
 </defs>
 {''.join(svg)}
</svg>
{''.join(parts_html)}"""

    meta = ('<div class="st"><div class="p"><b>Contributo centrale · training</b>più obiettivi per posizione<br>→ segnale più denso</div>'
            '<div class="s"><b>Riuso in inferenza</b><em>≈ 1,8×</em> token/s · <em>85–90%</em><br>accettazione del 2° token</div></div>')
    return {"visual": visual, "css": CSS, "meta": meta, "text_width": 530}
