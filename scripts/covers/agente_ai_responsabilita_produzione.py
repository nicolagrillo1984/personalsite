"""Technical cover: an agent's ownership manifest (right) and the article's two-level ownership model for
cross-cutting agents (below the title): a platform owner (standards, security, updates) plus a named owner
for every use case running on it.

Every field and label comes from the article: the agent belongs to the team that asked for it (not IT,
not whoever built it), operational vs legal responsibility (the organisation stays the AI Act "deployer"),
the four things an owner must know (which decisions, on which data, within which limits, what happens
when it errs) and the three lifecycle choices (keep, evolve, switch off). The manifest is marked as an
example: it is not a real standard's schema.
"""

# --- two-level ownership tree (below the title) -------------------------------------------------------
PLAT = dict(x=70, y=326, w=600, h=74)          # platform box
CASES_Y, CASE_W, CASE_H = 472, 180, 86          # use-case boxes
CASES_X = [70, 280, 490]
PLAT_OUT = (PLAT["x"] + PLAT["w"] / 2, PLAT["y"] + PLAT["h"])


def _link(cx):
    """Cubic connector from the platform box's bottom centre to a use-case box's top centre."""
    x0, y0 = PLAT_OUT
    x1, y1 = cx, CASES_Y
    my = (y0 + y1) / 2
    return f"M{x0:.0f},{y0:.0f} C{x0:.0f},{my:.0f} {x1:.0f},{my:.0f} {x1:.0f},{y1:.0f}"


Y = "\n".join([
    '<span class="k">kind</span>: Agent',
    '<span class="k">name</span>: <span class="s">agente-verticale</span>  <span class="c"># un solo team</span>',
    '<span class="k">stato</span>: <span class="s">in produzione</span>',
    '<span class="own"><span class="k">owner</span>:                <span class="c"># ne risponde</span>',
    '  <span class="k">team</span>: <span class="s">chi-l-ha-chiesto</span>',
    '  <span class="k">ruolo</span>: <span class="s">manager operativo</span></span>',
    '<span class="k">legal</span>:',
    '  <span class="k">deployer</span>: <span class="s">organizzazione</span>  <span class="c"># AI Act</span>',
    '<span class="k">scope</span>:               <span class="c"># noto all\'owner</span>',
    '  <span class="k">decisioni</span>: <span class="n">[…]</span>',
    '  <span class="k">dati</span>: <span class="n">[…]</span>',
    '  <span class="k">limiti</span>: <span class="n">[…]</span>',
    '  <span class="k">on_error</span>: <span class="n">[…]</span>',
    '<span class="k">lifecycle</span>: <span class="n">[</span><span class="lc">mantieni</span>, <span class="lc">evolvi</span>, <span class="lc">dismetti</span><span class="n">]</span><span class="cur">▍</span>',
])

CSS = """
.code{position:absolute;right:50px;top:60px;bottom:74px;width:384px;box-sizing:border-box;padding:18px 24px 22px;display:flex;flex-direction:column;border-radius:16px;
  background:rgba(10,10,11,.74);border:1px solid rgba(243,241,234,.12);box-shadow:0 20px 60px rgba(0,0,0,.45);z-index:2}
.code .bar{display:flex;gap:7px;margin-bottom:14px;align-items:center}
.code .bar i{width:10px;height:10px;border-radius:50%;background:rgba(243,241,234,.18);display:block}
.code .bar span{margin-left:10px;font:500 12px/1 'JetBrains Mono',monospace;color:var(--ink-faint)}
.code pre{margin:0;font:400 14.2px/1.95 'JetBrains Mono',monospace;color:#d8d5cc;white-space:pre}
.k{color:var(--accent-strong)} .s{color:var(--cyan-soft)} .n{color:var(--violet)} .c{color:var(--ink-faint)}
.lc{color:var(--accent-2)}
.own{display:inline-block;margin:2px -10px;padding:2px 10px;border-radius:8px;border-left:2px solid var(--accent);
  background:rgba(91,132,255,.12);animation:own 3s ease-in-out infinite}
@keyframes own{0%,100%{background:rgba(91,132,255,.10);border-left-color:rgba(91,132,255,.7)}
  50%{background:rgba(91,132,255,.22);border-left-color:#8aa6ff}}
.note{margin-top:auto;font:500 12.5px/1.4 'JetBrains Mono',monospace;color:var(--ink-dim)}
.note b{color:var(--accent-strong);font-weight:600}
.cur{color:var(--cyan-soft);animation:blink 1s step-end infinite}
@keyframes blink{50%{opacity:0}}

svg.tree{position:absolute;inset:0;z-index:1}
.box{fill:rgba(28,28,32,.82);stroke:rgba(243,241,234,.14)}
.box.plat{stroke:rgba(91,132,255,.45)}
.hd{font:600 12.5px 'JetBrains Mono',monospace;fill:var(--ink-dim);letter-spacing:.04em}
.nm{font:700 21px 'Bricolage Grotesque',sans-serif;fill:var(--ink);letter-spacing:-.01em}
.sub{font:500 12.5px 'JetBrains Mono',monospace;fill:var(--ink-dim)}
.ow{font:600 12.5px 'JetBrains Mono',monospace;fill:var(--accent-strong)}
.link{fill:none;stroke:#8aa6ff;stroke-opacity:.55;stroke-width:1.6;stroke-dasharray:4 6;animation:flow 1s linear infinite}
@keyframes flow{to{stroke-dashoffset:-10}}
.halo{transform-box:fill-box;transform-origin:center;animation:halo 3s ease-in-out infinite}
@keyframes halo{0%,100%{transform:scale(.7);opacity:.35}50%{transform:scale(1.35);opacity:.95}}
.pulse{position:absolute;left:0;top:0;width:9px;height:9px;border-radius:50%;background:#eafcff;z-index:1;
  box-shadow:0 0 8px 3px rgba(138,166,255,.8),0 0 20px 7px rgba(91,132,255,.35);offset-rotate:0deg;offset-anchor:center;
  animation:travel 3s ease-in-out infinite}
@keyframes travel{0%{offset-distance:0%;opacity:0}12%{opacity:1}85%{opacity:1}100%{offset-distance:100%;opacity:0}}
"""


def _owner_dot(x, y, r=6, delay=0.0):
    return (f'<circle class="halo" style="animation-delay:-{delay:.1f}s" cx="{x}" cy="{y}" r="{r + 11}" fill="url(#halo)"/>'
            f'<circle cx="{x}" cy="{y}" r="{r}" fill="#eafcff"/>')


def build() -> dict:
    px, py, pw, ph = PLAT["x"], PLAT["y"], PLAT["w"], PLAT["h"]
    links = [_link(x + CASE_W / 2) for x in CASES_X]
    cases = []
    for i, x in enumerate(CASES_X):
        cases.append(
            f'<rect class="box" x="{x}" y="{CASES_Y}" width="{CASE_W}" height="{CASE_H}" rx="14"/>'
            f'<text class="sub" x="{x + 18}" y="{CASES_Y + 28}">caso d\'uso</text>'
            f'<text class="nm" x="{x + 18}" y="{CASES_Y + 54}">{"ABC"[i]}</text>'
            f'<text class="ow" x="{x + 42}" y="{CASES_Y + 73}">owner</text>'
            + _owner_dot(x + 26, CASES_Y + 69, 5, delay=1 + i * 0.6))
    for i, x in enumerate(CASES_X):  # keep the connector arrival points visible on top of the boxes
        cases.append(f'<circle cx="{x + CASE_W / 2:.0f}" cy="{CASES_Y}" r="3" fill="#8aa6ff"/>')

    visual = f"""
<svg class="tree" viewBox="0 0 1200 630" xmlns="http://www.w3.org/2000/svg">
 <defs><radialGradient id="halo"><stop offset="0" stop-color="#8aa6ff" stop-opacity=".6"/>
  <stop offset="1" stop-color="#5b84ff" stop-opacity="0"/></radialGradient></defs>
 <text class="hd" x="{px}" y="{py - 18}">agente trasversale · ownership a due livelli</text>
 {''.join(f'<path class="link" d="{d}"/>' for d in links)}
 <rect class="box plat" x="{px}" y="{py}" width="{pw}" height="{ph}" rx="14"/>
 <text class="sub" x="{px + 20}" y="{py + 28}">piattaforma</text>
 <text class="nm" x="{px + 20}" y="{py + 56}">standard · sicurezza · aggiornamenti</text>
 {_owner_dot(px + pw - 72, py + 37, 6.5)}
 <text class="ow" x="{px + pw - 56}" y="{py + 42}">owner</text>
 <circle cx="{PLAT_OUT[0]:.0f}" cy="{PLAT_OUT[1]:.0f}" r="3" fill="#8aa6ff"/>
 {''.join(cases)}
</svg>
{''.join(f'<div class="pulse" style="offset-path:path(&quot;{d}&quot;);animation-delay:-{i:.0f}s"></div>' for i, d in enumerate(links))}
<div class="code"><div class="bar"><i></i><i></i><i></i><span>agent.yaml · esempio</span></div>
<pre>{Y}</pre><div class="note"><b>●</b> responsabilità operativa, non legale</div></div>"""
    return {"visual": visual, "css": CSS, "meta": "", "text_width": 630}
