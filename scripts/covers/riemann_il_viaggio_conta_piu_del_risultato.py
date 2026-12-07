"""Technical cover: Hardy's Z(t) (zeta on the critical line) with its first non-trivial zeros, a dashed
"journey" hopping zero to zero (the article's theme), and Mathlib's Lean statement of the hypothesis.

Z(t) is computed with the Riemann-Siegel formula (first remainder term); the assert below checks the
curve really vanishes at the known zeros, so the plot is data, not decoration.
"""

import math

import numpy as np

ZEROS = [14.134725, 21.022040, 25.010858, 30.424876, 32.935062,
         37.586178, 40.918719, 43.327073, 48.005151, 49.773832]
T0, T1 = 9.0, 53.5
PX0, PX1, PY_MID, AMP = 70, 1130, 432, 42


def _theta(t):
    return t / 2 * np.log(t / (2 * np.pi)) - t / 2 - np.pi / 8 + 1 / (48 * t) + 7 / (5760 * t ** 3)


def hardy_z(t):
    a = math.sqrt(t / (2 * math.pi))
    n_max = int(a)
    n = np.arange(1, n_max + 1)
    main = 2 * np.sum(np.cos(_theta(t) - t * np.log(n)) / np.sqrt(n))
    p = a - n_max
    psi = math.cos(2 * math.pi * (p * p - p - 1 / 16)) / math.cos(2 * math.pi * p)
    return main + (-1) ** (n_max - 1) * (t / (2 * math.pi)) ** -0.25 * psi


def _x(t):
    return PX0 + (t - T0) / (T1 - T0) * (PX1 - PX0)


def _y(z):
    return PY_MID - np.tanh(z / 3.2) * 2 * AMP


LEAN = "\n".join([
    '<span class="k">def</span> <span class="f">RiemannHypothesis</span> : <span class="t">Prop</span> :=',
    '  ∀ (s : <span class="t">ℂ</span>) (_ : <span class="f">riemannZeta</span> s = <span class="n">0</span>)',
    '    (_ : ¬∃ n : <span class="t">ℕ</span>, s = <span class="n">-2</span> * (n + <span class="n">1</span>))',
    '    (_ : s ≠ <span class="n">1</span>), s.re = <span class="n">1</span> / <span class="n">2</span><span class="cur">▍</span>',
])

CSS = """
.big{font-family:'Bricolage Grotesque',sans-serif;font-weight:800;font-size:40px;line-height:1;color:var(--ink);letter-spacing:-.02em}
.big-lbl{font:500 15px/1.4 'JetBrains Mono',monospace;color:var(--ink-dim);margin-top:6px}
.code{position:absolute;right:60px;top:66px;width:470px;padding:18px 22px 20px;border-radius:16px;
  background:rgba(10,10,11,.72);border:1px solid rgba(243,241,234,.12);box-shadow:0 20px 60px rgba(0,0,0,.45);z-index:2}
.code .bar{display:flex;gap:7px;margin-bottom:14px;align-items:center}
.code .bar i{width:10px;height:10px;border-radius:50%;background:rgba(243,241,234,.18);display:block}
.code .bar span{margin-left:10px;font:500 12px/1 'JetBrains Mono',monospace;color:var(--ink-faint)}
.code pre{margin:0;font:400 14.2px/1.65 'JetBrains Mono',monospace;color:#d8d5cc;white-space:pre}
.k{color:var(--accent-2)} .f{color:var(--accent-strong)} .t{color:var(--cyan-soft)} .n{color:var(--violet)}
.note{margin-top:12px;font:500 12.5px/1.4 'JetBrains Mono',monospace;color:var(--ink-dim)}
.note b{color:var(--accent-strong);font-weight:600}
svg.plot{position:absolute;inset:0}
.tick{font:500 12.5px 'JetBrains Mono',monospace;fill:var(--ink-faint)}
.lbl{font:600 13px 'JetBrains Mono',monospace;fill:var(--ink-dim);letter-spacing:.04em}
/* animation: 6s seamless loop - every duration divides 6s, delays are negative */
.halo{transform-box:fill-box;transform-origin:center;animation:halo 3s ease-in-out infinite}
@keyframes halo{0%,100%{transform:scale(.7);opacity:.3}50%{transform:scale(1.4);opacity:.95}}
.journey{animation:flow 2s linear infinite}
@keyframes flow{to{stroke-dashoffset:-18}}
.curve{animation:breathe 3s ease-in-out infinite}
@keyframes breathe{0%,100%{stroke-opacity:1}50%{stroke-opacity:.7}}
.traveler{position:absolute;left:0;top:0;width:12px;height:12px;border-radius:50%;background:#eafcff;z-index:1;
  box-shadow:0 0 10px 4px rgba(94,231,255,.75),0 0 28px 10px rgba(94,231,255,.35);offset-rotate:0deg;
  animation:travel 6s linear infinite}
@keyframes travel{0%{offset-distance:0%;opacity:0}6%{opacity:1}94%{opacity:1}100%{offset-distance:100%;opacity:0}}
.cur{color:var(--cyan-soft);animation:blink 1s step-end infinite}
@keyframes blink{50%{opacity:0}}
"""


def build() -> dict:
    assert all(abs(hardy_z(z)) < 0.15 for z in ZEROS), "Riemann-Siegel curve doesn't vanish at the known zeros"
    ts = np.linspace(T0, T1, 900)
    zs = np.array([hardy_z(t) for t in ts])
    curve = "M" + " L".join(f"{_x(t):.1f},{_y(z):.1f}" for t, z in zip(ts, zs))
    fill = curve + f" L{_x(T1):.1f},{PY_MID} L{_x(T0):.1f},{PY_MID} Z"

    marks = []
    for i, z in enumerate(ZEROS):
        x = _x(z)
        ly = PY_MID + 108 + (18 if i and z - ZEROS[i - 1] < 2.5 else 0)
        bright = i in (0, 4, 9)
        r = 7 if bright else 4.5
        marks.append(
            f'<circle class="halo" style="animation-delay:-{i * 0.3:.1f}s" cx="{x:.1f}" cy="{PY_MID}" r="{r + 10}" fill="url(#halo)"/>'
            f'<circle cx="{x:.1f}" cy="{PY_MID}" r="{r}" fill="{"#eafcff" if bright else "#8ff0ff"}" fill-opacity="{1 if bright else 0.75}"/>'
            f'<text x="{x:.1f}" y="{ly}" class="tick" text-anchor="middle">{z:.2f}</text>'
            f'<line x1="{x:.1f}" y1="{PY_MID + 12}" x2="{x:.1f}" y2="{ly - 16}" stroke="rgba(143,240,255,.16)" stroke-dasharray="1 4"/>')
    journey = f"M{_x(ZEROS[0]):.1f},{PY_MID} " + " ".join(
        f"Q{(_x(a) + _x(b)) / 2:.1f},{PY_MID - 70 - (b - a) * 3:.1f} {_x(b):.1f},{PY_MID}"
        for a, b in zip(ZEROS, ZEROS[1:]))

    visual = f"""
<svg class="plot" viewBox="0 0 1200 630" xmlns="http://www.w3.org/2000/svg">
 <defs>
  <linearGradient id="fillg" x1="0" y1="{PY_MID - 90}" x2="0" y2="{PY_MID + 90}" gradientUnits="userSpaceOnUse">
   <stop offset="0" stop-color="#5ee7ff" stop-opacity=".22"/><stop offset=".5" stop-color="#5ee7ff" stop-opacity="0"/>
   <stop offset="1" stop-color="#8aa6ff" stop-opacity=".18"/></linearGradient>
  <linearGradient id="fadeX" x1="{PX0}" x2="{PX1}" y1="0" y2="0" gradientUnits="userSpaceOnUse">
   <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".06" stop-color="#fff"/>
   <stop offset=".9" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <mask id="mx"><rect width="1200" height="630" fill="url(#fadeX)"/></mask>
  <radialGradient id="halo"><stop offset="0" stop-color="#5ee7ff" stop-opacity=".55"/><stop offset="1" stop-color="#5ee7ff" stop-opacity="0"/></radialGradient>
  <filter id="glow" x="-10%" y="-50%" width="120%" height="200%"><feGaussianBlur stdDeviation="4" result="b"/>
   <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
 </defs>
 <g mask="url(#mx)">
  <line x1="{PX0}" y1="{PY_MID}" x2="{PX1}" y2="{PY_MID}" stroke="rgba(143,240,255,.35)" stroke-dasharray="2 6"/>
  <path d="{fill}" fill="url(#fillg)"/>
  <path class="journey" d="{journey}" fill="none" stroke="#eafcff" stroke-opacity=".45" stroke-width="1.2" stroke-dasharray="3 6"/>
  <path class="curve" d="{curve}" fill="none" stroke="#5ee7ff" stroke-width="2.4" filter="url(#glow)"/>
  {''.join(marks)}
 </g>
 <text x="{PX0 + 10}" y="{PY_MID - 92}" class="lbl">Z(t) = e<tspan dy="-6" font-size="10">iθ(t)</tspan><tspan dy="6">ζ(1/2 + it)</tspan></text>
 <text x="{PX1 - 10}" y="{PY_MID - 92}" class="lbl" text-anchor="end">Re(s) = 1/2 · zeri non banali → ∞</text>
</svg>
<div class="traveler" style="offset-path:path('{journey}')"></div>
<div class="code"><div class="bar"><i></i><i></i><i></i><span>Lean · enunciato dell'ipotesi</span></div>
<pre>{LEAN}</pre><div class="note"><b>✓</b> formalizzata in Lean · revisione tra pari in corso</div></div>"""

    meta = '<div class="big">≈ 17 milioni</div><div class="big-lbl">righe di Lean · verifica formale</div>'
    return {"visual": visual, "css": CSS, "meta": meta, "text_width": 560}
