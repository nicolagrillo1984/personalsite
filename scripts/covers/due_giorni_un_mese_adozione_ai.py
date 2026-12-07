"""Technical cover: the article's paradox - building the AI tool takes 2 days, giving it to everyone takes
1 month - as (a) two share-of-time bars, before vs. with AI, and (b) the sequential rollout pipeline the
article lists, styled like a CI run stuck on its first step.

Sources (all from the article body): "tre mesi per sviluppare, un mese per mettere in produzione" (bar
"prima": 3:1); "Due giorni di sviluppo, un mese di processo: il 95% del tempo va nel far arrivare lo
strumento alle persone" (bar "con l'AI": 5% / 95%, and the big number); the six steps are the article's own
list, in its order; "sequenziale ... ogni passo aspetta il precedente" is quoted from its critique.
Each bar is normalised to its own total (share of time), so no absolute time axis is drawn.

Animation (6s loop): a time cursor sweeps both bars together; in the pipeline the "running" highlight
walks the six steps one after another (sequential - the step timing is ambient, not a duration claim).
"""

LOOP = 6

STEPS = [
    "censire lo strumento nel registry",
    "caso d'uso + aprire un progetto",
    "requisiti funzionali e non",
    "revisioni di sicurezza e privacy",
    "installer e piano di deployment",
    "chi lo supporta, come si aggiorna",
]

CSS = """
.big{font-family:'Bricolage Grotesque',sans-serif;font-weight:800;font-size:64px;line-height:1;color:var(--accent-2);letter-spacing:-.02em}
.big-lbl{font:500 15px/1.45 'JetBrains Mono',monospace;color:var(--ink-dim);margin-top:10px}
.bars{position:absolute;left:70px;bottom:109px;width:536px;z-index:2}
.row+.row{margin-top:30px}
.rl{display:flex;justify-content:space-between;align-items:baseline;font:500 13px/1 'JetBrains Mono',monospace;color:var(--ink-dim);margin-bottom:11px}
.rl b{font:600 12px/1 Inter,sans-serif;letter-spacing:.13em;text-transform:uppercase;color:var(--ink)}
.rl .c{color:var(--cyan-soft)} .rl .w{color:var(--accent-2)}
.bar{position:relative;display:flex;height:20px;border-radius:10px;overflow:hidden;background:rgba(243,241,234,.06)}
.bar .b{background:linear-gradient(90deg,var(--accent),var(--cyan))}
.bar .a{background:linear-gradient(90deg,rgba(224,138,78,.75),var(--accent-2));border-left:2px solid var(--bg)}
.bar .cur{position:absolute;top:-4px;bottom:-4px;left:0;width:2px;background:var(--ink);
  box-shadow:0 0 8px 2px rgba(243,241,234,.6);animation:sweep 6s linear infinite}
@keyframes sweep{0%{left:0%;opacity:0}4%{opacity:1}96%{opacity:1}100%{left:100%;opacity:0}}

.card{position:absolute;right:58px;top:64px;width:410px;padding:18px 22px 18px;border-radius:16px;z-index:2;
  background:rgba(10,10,11,.74);border:1px solid rgba(243,241,234,.12);box-shadow:0 20px 60px rgba(0,0,0,.45)}
.card .bar-top{display:flex;gap:7px;align-items:center;margin-bottom:16px}
.card .bar-top i{width:10px;height:10px;border-radius:50%;background:rgba(243,241,234,.18);display:block}
.card .bar-top span{margin-left:10px;font:500 12.5px/1 'JetBrains Mono',monospace;color:var(--ink-faint)}
.step{position:relative;display:flex;align-items:center;gap:14px;height:46px;padding:0 10px;margin:0 -10px;border-radius:9px;
  font:400 14px/1 'JetBrains Mono',monospace;color:#d8d5cc}
.step .dot{position:relative;flex:none;width:14px;height:14px;border-radius:50%;border:1.6px solid var(--ink-faint);box-sizing:border-box;z-index:1;background:var(--panel)}
.step .t{flex:1}
.step .d{font-weight:600;font-size:13px}
.done{color:var(--ink)}
.done .dot{border:none;background:var(--cyan);display:flex;align-items:center;justify-content:center;font:700 10px/1 Inter,sans-serif;color:var(--panel)}
.done .d{color:var(--cyan-soft)}
.sep{display:flex;justify-content:space-between;margin:10px 0 4px;font:600 12px/1 Inter,sans-serif;letter-spacing:.13em;text-transform:uppercase;color:var(--ink-dim)}
.sep .w{color:var(--accent-2);font-family:'JetBrains Mono',monospace;letter-spacing:0;text-transform:none;font-size:13px}
.rail{position:relative}
.rail:before{content:"";position:absolute;left:6.5px;top:23px;bottom:23px;width:1.4px;
  background:repeating-linear-gradient(180deg,rgba(243,241,234,.28) 0 3px,transparent 3px 7px)}
.q{animation:run 6s step-end infinite}
@keyframes run{0%{background:rgba(224,138,78,.13);color:var(--ink)}16.66%{background:transparent;color:#d8d5cc}}
.q .dot{animation:rdot 6s step-end infinite}
@keyframes rdot{0%{border-color:var(--accent-2);box-shadow:0 0 0 4px rgba(224,138,78,.22),0 0 12px 2px rgba(224,138,78,.55)}
  16.66%{border-color:var(--ink-faint);box-shadow:none}}
.q .t:after{content:"in corso";margin-left:10px;font-size:11.5px;color:var(--accent-2);animation:rtag 6s step-end infinite;animation-delay:var(--d)}
@keyframes rtag{0%{opacity:1}16.66%{opacity:0}}
.foot{margin-top:12px;padding-top:12px;border-top:1px solid rgba(243,241,234,.1);font:500 12.5px/1.4 'JetBrains Mono',monospace;color:var(--ink-dim)}
.foot b{color:var(--accent-2);font-weight:600}
"""


def build() -> dict:
    steps = "".join(
        f'<div class="step q" style="animation-delay:-{(LOOP - i) % LOOP}s">'
        f'<span class="dot" style="animation-delay:-{(LOOP - i) % LOOP}s"></span>'
        f'<span class="t" style="--d:-{(LOOP - i) % LOOP}s">{s}</span></div>'
        for i, s in enumerate(STEPS))
    visual = f"""
<div class="card"><div class="bar-top"><i></i><i></i><i></i><span>da prototipo a servizio</span></div>
<div class="step done"><span class="dot">✓</span><span class="t">costruire: codice, test</span><span class="d">2 giorni</span></div>
<div class="sep"><span>per darlo a tutti</span><span class="w">1 mese</span></div>
<div class="rail">{steps}</div>
<div class="foot"><b>sequenziale</b> · ogni passo aspetta il precedente</div></div>
<div class="bars">
 <div class="row"><div class="rl"><b>prima</b><span><span class="c">3 mesi</span> sviluppo · <span class="w">1 mese</span> produzione</span></div>
  <div class="bar"><span class="b" style="width:75%"></span><span class="a" style="width:25%"></span><i class="cur" style="animation-delay:-1.5s"></i></div></div>
 <div class="row"><div class="rl"><b>con l'AI</b><span><span class="c">2 giorni</span> · <span class="w">1 mese</span> di processo</span></div>
  <div class="bar"><span class="b" style="width:5%"></span><span class="a" style="width:95%"></span><i class="cur" style="animation-delay:-1.5s"></i></div></div>
</div>"""

    meta = f"""<div class="big">95%</div>
<div class="big-lbl">del tempo va nel far arrivare lo strumento alle persone</div>"""
    return {"visual": visual, "css": CSS, "meta": meta, "text_width": 560, "loop": LOOP}
