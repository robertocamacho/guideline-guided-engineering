import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
from paths import *  # noqa: E402,F403
import json, sys
from pathlib import Path
R = json.load(open(OUT_DATA / "consolidated.json")); OUT = OUT_FIG; OUT.mkdir(parents=True, exist_ok=True)
STYLE = """<style>
.viz{--s:#fff;--t1:#191919;--t2:#666;--g:#e6e6e6;--v1:#257de0;--v2:#f47230;--v3:#00b894;--band:#f3f3f3}
@media (prefers-color-scheme: dark){.viz{--s:#191919;--t1:#efefef;--t2:#9c9c9c;--g:#333;--v1:#338ced;--v2:#e76624;--v3:#00a888;--band:#242424}}
text{font-family:system-ui,-apple-system,Segoe UI,sans-serif;fill:var(--t1)} .s{fill:var(--t2);font-size:11px} .l{font-size:12px} .h{font-size:14px;font-weight:600}
</style>"""
GROUPS = [("sol", "r1", "Sol · R1"), ("sol", "r2", "Sol · R2"), ("sonnet", "r1", "Sonnet · R1"), ("sonnet", "r2", "Sonnet · R2")]
VN = {"v1": "V1", "v2": "V2", "v3": "V3"}
def rbar(x, y0, w, h, cls, tip):  # bar rounded only at the data end (top), anchored to baseline
    r = min(4, h)
    return (f'<path d="M{x},{y0} V{y0-h+r} Q{x},{y0-h} {x+r},{y0-h} H{x+w-r} Q{x+w},{y0-h} {x+w},{y0-h+r} V{y0} Z" '
            f'style="fill:var(--{cls})"><title>{tip}</title></path>')
def grouped(metric, vmax, ticks, title, sub, fname, fmt):
    W, H, L, T, B = 720, 360, 48, 64, 300
    pw = W - L - 20; gw = pw / 4; bw = 34; gap = 2
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" class="viz" role="img" aria-label="{title}">', STYLE,
         f'<rect width="{W}" height="{H}" style="fill:var(--s)"/>',
         f'<text x="{L}" y="24" class="h">{title}</text><text x="{L}" y="42" class="s">{sub}</text>']
    sy = lambda v: B - (B - T) * v / vmax
    for t in ticks:
        o.append(f'<line x1="{L}" x2="{W-20}" y1="{sy(t)}" y2="{sy(t)}" style="stroke:var(--g)"/><text x="{L-6}" y="{sy(t)+4}" text-anchor="end" class="s">{t}</text>')
    for gi, (g, r, lab) in enumerate(GROUPS):
        x0 = L + gi * gw + (gw - (3 * bw + 2 * gap)) / 2
        for vi, v in enumerate(("v1", "v2", "v3")):
            val = metric(R[f"{g}/{r}/{v}"]); x = x0 + vi * (bw + gap); h = B - sy(val)
            o.append(rbar(x, B, bw, h, v, f"{lab} {VN[v]}: {fmt(val)}"))
            o.append(f'<text x="{x+bw/2}" y="{sy(val)-5}" text-anchor="middle" class="s">{fmt(val)}</text>')
            o.append(f'<text x="{x+bw/2}" y="{B+14}" text-anchor="middle" class="s">{VN[v]}</text>')
        o.append(f'<text x="{L+gi*gw+gw/2}" y="{B+32}" text-anchor="middle" class="l">{lab}</text>')
    o.append(f'<line x1="{L}" x2="{W-20}" y1="{B}" y2="{B}" style="stroke:var(--t2)"/>')
    lx = W - 230
    for vi, (v, n) in enumerate((("v1", "V1 vibe coding"), ("v2", "V2 convencional"), ("v3", "V3 guidelines"))):
        o.append(f'<rect x="{lx+vi*72}" y="{H-14}" width="10" height="10" rx="2" style="fill:var(--{v})"/><text x="{lx+vi*72+14}" y="{H-5}" class="s">{VN[v]}</text>')
    o.append("</svg>")
    (OUT / fname).write_text("\n".join(o))
grouped(lambda c: c["q90"], 90, [0, 30, 60, 90], "R01 — calidad /90 (D1–D5)", "Evaluador IA (Opus 5.5). Comparar sólo dentro de cada grupo generador·ronda.", "fig1-r01-calidad.svg", lambda v: f"{v:g}")
grouped(lambda c: c["r02_100"], 100, [0, 25, 50, 75, 100], "R02 — evaluación humana /100 (H1–H4)", "Un único evaluador humano; riesgo de descegado residual (ver validez).", "fig2-r02-humana.svg", lambda v: f"{v:g}")
# fig3: V3 vs V2 quality gain vs token ratio, with D6 decision bands
W, H, L, T, B = 720, 380, 56, 64, 320; xmax = 4.2; ymax = 25
sx = lambda r: L + (W - L - 30) * r / xmax; sy = lambda d: B - (B - T) * d / ymax
o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" class="viz" role="img" aria-label="Ganancia V3 frente a V2 y ratio de tokens">', STYLE,
     f'<rect width="{W}" height="{H}" style="fill:var(--s)"/>',
     f'<text x="{L}" y="24" class="h">V3 frente a V2: ganancia de calidad R01 y consumo relativo</text>',
     f'<text x="{L}" y="42" class="s">Eje x: ratio de tokens procesados V3/V2 (D6). Bandas: umbrales del protocolo. Línea: ganancia material (≥ 5 pts /90).</text>']
bands = [(0, 1.10, "≤1.10 adopción provisional"), (1.10, 1.50, "justificar"), (1.50, 3.00, "1.50–3.00 revisión dirigida"), (3.00, 4.2, "≥3.00 no apto general")]
for i, (a, b, lab) in enumerate(bands):
    if i % 2: o.append(f'<rect x="{sx(a)}" y="{T}" width="{sx(b)-sx(a)}" height="{B-T}" style="fill:var(--band)"/>')
    o.append(f'<text x="{(sx(a)+sx(b))/2}" y="{T+14}" text-anchor="middle" class="s">{lab}</text>')
for t in (0, 5, 10, 15, 20, 25):
    o.append(f'<line x1="{L}" x2="{W-30}" y1="{sy(t)}" y2="{sy(t)}" style="stroke:var(--g)"/><text x="{L-6}" y="{sy(t)+4}" text-anchor="end" class="s">+{t}</text>')
for t in (0, 0.5, 1.1, 1.5, 2, 3, 4):
    o.append(f'<text x="{sx(t)}" y="{B+16}" text-anchor="middle" class="s">{t:g}</text>')
o.append(f'<line x1="{L}" x2="{W-30}" y1="{sy(5)}" y2="{sy(5)}" style="stroke:var(--t2);stroke-dasharray:4 3"/>')
o.append(f'<line x1="{L}" x2="{W-30}" y1="{B}" y2="{B}" style="stroke:var(--t2)"/>')
for g, r, lab in GROUPS:
    a, b = R[f"{g}/{r}/v3"], R[f"{g}/{r}/v2"]; ratio = a["tokens"] / b["tokens"]; d = a["q90"] - b["q90"]
    cx, cy = sx(ratio), sy(d)
    o.append(f'<circle cx="{cx}" cy="{cy}" r="6" style="fill:var(--v3);stroke:var(--s);stroke-width:2"><title>{lab}: ΔR01 +{d:g} /90; ratio {ratio:.2f}</title></circle>')
    dx, dy, anc = {"Sol · R1": (-10, -12, "end"), "Sol · R2": (10, -12, "start"), "Sonnet · R1": (-10, 4, "end"), "Sonnet · R2": (10, 4, "start")}[lab]
    o.append(f'<text x="{cx+dx}" y="{cy+dy}" text-anchor="{anc}" class="l">{lab} (+{d:g}; r={ratio:.2f})</text>')
o.append(f'<text x="{(L+W-30)/2}" y="{H-12}" text-anchor="middle" class="s">ratio de tokens V3/V2 · Sonnet: regla revisada de herramienta rechazada (con la original, D6 = NE)</text></svg>')
(OUT / "fig3-ganancia-vs-consumo.svg").write_text("\n".join(o))
print(sorted(p.name for p in OUT.iterdir()))
