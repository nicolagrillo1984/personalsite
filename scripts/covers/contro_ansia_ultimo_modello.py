"""Technical cover: the same malicious input fed to two versions of the same database lookup, both of which
"work" in a demo. Left: an input pill (the email field) holding ' OR '1'='1, a spark forking into two dashed
wires. Card 1 builds the SQL by string concatenation: the input fuses into the query and the lookup returns
every row. Card 2 passes it as a parameter behind `?`: it stays a value, not a command, and returns 0 rows.

It mirrors the article's own wording ("interrogazioni parametrizzate, che tengono i dati separati dai
comandi") and its point: two versions that both pass a demo, only one of which resists hostile input.
No "sicura", no vulnerability names, no numbers on the image.

Computed, not faked: build() runs both queries against an in-memory sqlite3 test table (`prenotazioni`,
two made-up example.com rows - nothing on the image is real data) and asserts that the concatenated
query returns all rows, the parameterized one returns 0, and a benign email returns exactly 1 row with
both versions (which backs the shared label "funziona"). Card 1's result row is rendered from the
computed query string, with exactly the 11 injected characters highlighted.

Animation (6s loop): dashes stream from the spark to the cards (1s), the spark breathes (3s), one packet
travels each wire (the one entering card 2 turns blue: the input becomes a value), then the fused input in
card 1 and the `?` capsules in card 2 glow, then both result badges. Frame 0 shows the whole story at rest.
"""

import html
import sqlite3

EMAIL = "' OR '1'='1"
TEMPLATE_HEAD, TEMPLATE_TAIL = "SELECT * FROM prenotazioni WHERE email = '", "'"
PARAM_SQL = "SELECT * FROM prenotazioni WHERE email = ?"
ROWS = [("anna.rossi@example.com", "Anna"), ("marco.bianchi@example.com", "Marco")]

# wire geometry: spark at the pill's right edge, landing on card 1's `q = ...` line and card 2's execute line
SPARK = (234, 421)
PATH_A = "M234,421 C270,421 262,339 300,339"
PATH_B = "M234,421 C270,421 262,504 300,504"


def _check(q: str) -> None:
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE prenotazioni (email TEXT, nome TEXT)")
    db.executemany("INSERT INTO prenotazioni VALUES (?, ?)", ROWS)
    concat = db.execute(q).fetchall()
    param = db.execute(PARAM_SQL, (EMAIL,)).fetchall()
    assert len(concat) == len(ROWS) == 2, f"concatenated query should return all rows, got {len(concat)}"
    assert len(param) == 0, f"parameterized query should return 0 rows, got {len(param)}"
    benign = ROWS[0][0]
    assert len(db.execute(TEMPLATE_HEAD + benign + TEMPLATE_TAIL).fetchall()) == 1, "benign email, concatenated"
    assert len(db.execute(PARAM_SQL, (benign,)).fetchall()) == 1, "benign email, parameterized"
    db.close()


def _e(s: str) -> str:
    return html.escape(s, quote=False)


CSS = """
/* this PC runs a Windows contrast theme: without this, headless Edge renders in forced-colors mode
   (no backgrounds/shadows, white borders) */
html{forced-color-adjust:none;color-scheme:dark}
svg.wire{position:absolute;inset:0;z-index:1}
.wp{animation:flow 1s linear infinite}
@keyframes flow{0%{stroke-dashoffset:0}100%{stroke-dashoffset:-8}}
.inp-h{position:absolute;left:70px;top:376px;font:600 12px/1 'JetBrains Mono',monospace;letter-spacing:.08em;text-transform:uppercase;color:var(--ink-dim);z-index:2}
.inp{position:absolute;left:70px;top:398px;width:164px;height:46px;box-sizing:border-box;border-radius:12px;display:flex;align-items:center;justify-content:center;
  background:rgba(28,28,32,.95);border:1.5px solid rgba(224,138,78,.55);font:600 20px/1 'JetBrains Mono',monospace;color:#f3c9a8;z-index:2;white-space:pre}
.spark{position:absolute;left:234px;top:421px;width:10px;height:10px;margin:-5px 0 0 -5px;border-radius:50%;background:#ffe2cc;z-index:3;
  box-shadow:0 0 10px 4px rgba(224,138,78,.8),0 0 26px 10px rgba(224,138,78,.35);animation:spark 3s ease-in-out infinite}
@keyframes spark{0%,100%{box-shadow:0 0 10px 4px rgba(224,138,78,.8),0 0 26px 10px rgba(224,138,78,.35)}
  50%{box-shadow:0 0 14px 6px rgba(224,138,78,.9),0 0 36px 14px rgba(224,138,78,.4)}}
.card{position:absolute;left:300px;width:830px;box-sizing:border-box;padding:14px 24px;border-radius:16px;z-index:2;
  background:rgba(10,10,11,.74);border:1px solid rgba(243,241,234,.12);box-shadow:0 20px 60px rgba(0,0,0,.45)}
.c1{top:286px} .c2{top:451px;border-color:rgba(138,166,255,.30)}
.card pre{margin:0;font:400 16px/26px 'JetBrains Mono',monospace;color:#d8d5cc;white-space:pre}
.cm{color:var(--ink-dim)} .cm b{color:var(--accent-strong);font-weight:600}
.f{color:var(--accent-strong)} .s{color:var(--cyan-soft)} .o{color:var(--ink-faint)}
.res{display:flex;align-items:center;justify-content:space-between;margin-top:6px;padding-top:6px;border-top:1px dashed rgba(243,241,234,.14);height:30px}
.res pre{color:var(--ink-dim)}
.v1{background:rgba(224,138,78,.14);border-radius:4px;box-shadow:inset 0 -2px 0 rgba(224,138,78,.55);animation:v1 6s ease-in-out infinite}
@keyframes v1{0%,38%,56%,100%{background:rgba(224,138,78,.14)}44%{background:rgba(224,138,78,.32)}}
.inj{color:#f3c9a8;background:rgba(224,138,78,.18);border-radius:3px;box-shadow:inset 0 -2px 0 #e08a4e;animation:inj 6s ease-in-out infinite}
@keyframes inj{0%,42%,72%,100%{background:rgba(224,138,78,.18);box-shadow:inset 0 -2px 0 #e08a4e,0 0 0 rgba(224,138,78,0)}
  52%{background:rgba(224,138,78,.34);box-shadow:inset 0 -2px 0 #e08a4e,0 0 14px rgba(224,138,78,.45)}}
.ph{color:#eef2ff;background:rgba(91,132,255,.22);border-radius:4px;box-shadow:0 0 0 1px rgba(138,166,255,.75),0 0 0 rgba(91,132,255,0);animation:ph 6s ease-in-out infinite}
@keyframes ph{0%,40%,64%,100%{box-shadow:0 0 0 1px rgba(138,166,255,.75),0 0 0 rgba(91,132,255,0)}
  48%{box-shadow:0 0 0 1px #8aa6ff,0 0 12px rgba(91,132,255,.6)}}
.val{color:var(--cyan-soft);background:rgba(91,132,255,.10);border-radius:4px;box-shadow:0 0 0 1px rgba(138,166,255,.6),0 0 0 rgba(91,132,255,0);animation:val 6s ease-in-out infinite}
@keyframes val{0%,46%,70%,100%{box-shadow:0 0 0 1px rgba(138,166,255,.6),0 0 0 rgba(91,132,255,0)}
  54%{box-shadow:0 0 0 1px #8aa6ff,0 0 12px rgba(91,132,255,.6)}}
.b{display:inline-flex;align-items:center;gap:8px;height:30px;padding:0 12px;box-sizing:border-box;border-radius:999px;font:600 14px/1 Inter,sans-serif;white-space:nowrap}
.b strong{font:800 21px/1 'Bricolage Grotesque',sans-serif;letter-spacing:-.01em}
.b1{background:rgba(224,138,78,.16);border:1px solid rgba(224,138,78,.6);color:#f3c9a8;box-shadow:0 0 0 0 rgba(224,138,78,0);animation:b1 6s ease-in-out infinite}
@keyframes b1{0%,48%,80%,100%{box-shadow:0 0 0 0 rgba(224,138,78,0)}58%{box-shadow:0 0 18px 2px rgba(224,138,78,.45)}}
.b2{background:rgba(91,132,255,.14);border:1px solid rgba(138,166,255,.55);color:var(--accent-strong);box-shadow:0 0 0 0 rgba(91,132,255,0);animation:b2 6s ease-in-out infinite}
@keyframes b2{0%,48%,80%,100%{box-shadow:0 0 0 0 rgba(91,132,255,0)}58%{box-shadow:0 0 18px 2px rgba(91,132,255,.45)}}
.pkt{position:absolute;left:0;top:0;width:8px;height:8px;margin:-4px 0 0 -4px;border-radius:50%;z-index:4;offset-rotate:0deg;opacity:0;
  background:#ffe2cc;box-shadow:0 0 8px 3px rgba(224,138,78,.8),0 0 18px 7px rgba(224,138,78,.35)}
.pa{animation:pa 6s ease-in-out infinite}
@keyframes pa{0%{offset-distance:0%;opacity:0}8%{opacity:1}40%{offset-distance:100%;opacity:1}48%,100%{offset-distance:100%;opacity:0}}
.pb{animation:pb 6s ease-in-out infinite}
@keyframes pb{0%{offset-distance:0%;opacity:0;background:#ffe2cc;box-shadow:0 0 8px 3px rgba(224,138,78,.8),0 0 18px 7px rgba(224,138,78,.35)}
  8%{opacity:1}
  28%{background:#ffe2cc;box-shadow:0 0 8px 3px rgba(224,138,78,.8),0 0 18px 7px rgba(224,138,78,.35)}
  40%{offset-distance:100%;opacity:1;background:#eef2ff;box-shadow:0 0 8px 3px rgba(91,132,255,.8),0 0 18px 7px rgba(91,132,255,.35)}
  48%{offset-distance:100%;opacity:0;background:#eef2ff;box-shadow:0 0 8px 3px rgba(91,132,255,.8),0 0 18px 7px rgba(91,132,255,.35)}
  52%,100%{offset-distance:100%;opacity:0;background:#ffe2cc;box-shadow:0 0 8px 3px rgba(224,138,78,.8),0 0 18px 7px rgba(224,138,78,.35)}}
"""

FULL_TABLE = ('<svg width="16" height="14" viewBox="0 0 16 14" aria-hidden="true">'
              '<rect y="0" width="16" height="3" rx="1" fill="#e08a4e"/><rect y="5.5" width="16" height="3" rx="1" fill="#e08a4e"/>'
              '<rect y="11" width="16" height="3" rx="1" fill="#e08a4e"/></svg>')
EMPTY_TABLE = ('<svg width="16" height="14" viewBox="0 0 16 14" fill="none" stroke="#8aa6ff" stroke-opacity=".7" stroke-dasharray="2 2" aria-hidden="true">'
               '<rect x=".5" y=".5" width="15" height="2.5" rx="1"/><rect x=".5" y="6" width="15" height="2.5" rx="1"/>'
               '<rect x=".5" y="11.5" width="15" height="2.5" rx="1"/></svg>')


def build() -> dict:
    q = TEMPLATE_HEAD + EMAIL + TEMPLATE_TAIL
    _check(q)
    i = q.index(EMAIL)
    prefix, injected, suffix = q[:i], q[i:i + len(EMAIL)], q[i + len(EMAIL):]
    assert injected == EMAIL and len(injected) == 11

    head_lit, tail_lit = '"' + TEMPLATE_HEAD + '"', '"' + TEMPLATE_TAIL + '"'
    p_head, p_tail = PARAM_SQL.split("?")
    sx, sy = SPARK

    visual = f"""
<svg class="wire" viewBox="0 0 1200 630" xmlns="http://www.w3.org/2000/svg">
 <path class="wp" d="{PATH_A}" fill="none" stroke="#e08a4e" stroke-opacity=".7" stroke-width="1.6" stroke-dasharray="2 6"/>
 <path class="wp" d="{PATH_B}" fill="none" stroke="#e08a4e" stroke-opacity=".7" stroke-width="1.6" stroke-dasharray="2 6"/>
 <circle cx="300" cy="339" r="3" fill="#e08a4e"/><circle cx="300" cy="504" r="3" fill="#8aa6ff"/>
</svg>
<div class="inp-h">input · campo email</div>
<div class="inp">{_e(EMAIL)}</div>
<div class="spark" style="left:{sx}px;top:{sy}px"></div>
<div class="card c1"><pre><span class="cm"># funziona</span>
q = <span class="s">{_e(head_lit)}</span> + <span class="v1">email</span> + <span class="s">{_e(tail_lit)}</span>
db.<span class="f">execute</span>(q)</pre>
<div class="res"><pre><span class="o">→</span> {_e(prefix)}<span class="inj">{_e(injected)}</span>{_e(suffix)}</pre>
<span class="b b1">{FULL_TABLE}<strong>tutte</strong> le righe</span></div></div>
<div class="card c2"><pre><span class="cm"># funziona, <b>e resiste all'input malevolo</b></span>
db.<span class="f">execute</span>(<span class="s">"{_e(p_head)}<span class="ph">?</span>{_e(p_tail)}"</span>, (email,))</pre>
<div class="res"><pre><span class="o">→</span> <span class="ph">?</span> = <span class="val">"{_e(EMAIL)}"</span>  <span class="o"># un dato, non un comando</span></pre>
<span class="b b2">{EMPTY_TABLE}<strong>0</strong> righe</span></div></div>
<div class="pkt pa" style="offset-path:path('{PATH_A}')"></div>
<div class="pkt pb" style="offset-path:path('{PATH_B}')"></div>"""

    return {"visual": visual, "css": CSS, "meta": "", "text_width": 800, "loop": 6}
