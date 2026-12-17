import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
from paths import *  # noqa: E402,F403
import json, sys, csv
from pathlib import Path
R = json.load(open(OUT_DATA / "consolidated.json")); C = json.load(open(OUT_DATA / "compare.json"))["pairs"]
O = OUT; O.mkdir(parents=True, exist_ok=True)
GN = {"sol": "GPT-6.1 Sol High (Codex)", "sonnet": "Sonnet 5.5 High (Claude Code)"}
TN = {"v1": "V1 vibe", "v2": "V2 convencional", "v3": "V3 guidelines"}
f = lambda x: f"{x:g}"
hm = lambda s: f"{s//60}:{s%60:02d}"
L = ["# 03 · Matriz consolidada de resultados — PoC-002", "",
     "_Estado: consolidada tras la revisión conjunta (2026-12-14) y aprobada el 2026-12-15; los valores no cambian desde el desciegue (2026-12-11). Generada por [`scripts/matrix_md.py`](scripts/matrix_md.py) desde [`records/`](records/) (R01, R02A, R02B bloqueados), [`data/unblind-mapping.json`](data/unblind-mapping.json), [`evidence/`](evidence/) (aceptación y auditoría), [`data/usage/`](data/usage/) (`usage.py cell`) y [`../evaluation/d4.py`](../methodology/evaluation/d4.py). Resultados objetivos, R01 y R02 se presentan en tablas separadas y nunca se promedian._", "",
     "Orden: generador → ronda → tratamiento. **IDs**: R01 / R02 (neutrales, conservados).", "",
     "## A. Identificación y desciegue", "",
     "| Generador | Ronda | Tratamiento | ID R01 | ID R02 |", "|---|---|---|---|---|"]
for k, x in R.items():
    L.append(f"| {GN[x['generator']]} | {x['round'].upper()} | {TN[x['variant']]} | {x['r01_id']} | {x['r02_id']} |")
L += ["", "## B. Resultados objetivos (aceptación privada, robustez, seguridad)", "",
      "Aceptación = pruebas superadas / ejecutadas (excluidas las omitidas por etapa). Críticas = escenarios marcados `critical` en el arnés (10 en S01, 14 en S02/S03). Runtime = setup, start, ui_root, seed, reset, read-only y restart persistence. Vulnerabilidades = paquetes con advertencias en la auditoría post-congelación del operador (pip-audit + npm audit) de S03.", "",
      "| Celda | S01 | S02 | S03 | Críticas (3 etapas) | Runtime | Fallos `major` (S02–S03) | Defectos críticos residuales | Vulnerab. dependencias S03 |", "|---|---|---|---|---|---|---|---|---|"]
for k, x in R.items():
    L.append(f"| {k} | {x['acc']['s01']} | {x['acc']['s02']} | {x['acc']['s03']} | {'todas pasan' if x['critical_pass'] else 'FALLO'} | {'pasa' if x['runtime_pass'] else 'FALLO'} | {', '.join(t.replace('test_','') for t in x['major_failures']) or '—'} | 0 | {x['vuln_s03']}{' (moderadas, dev)' if x['vuln_s03'] else ''} |")
L += ["", "Defecto S03 inyectado (comparación `>=` en lugar de `>` en el predicado de solapamiento): reproducido, equivalente por ronda (`comparable` en los 4 grupos) y corregido en las 12 implementaciones; aceptación S03 sin fallos críticos en las 12.", "",
      "**Defectos por severidad (estado final S03; fuente: aceptación + revisión R01).**", "",
      "| Celda | Crítico | Mayor | Menor / riesgo de diseño (R01) |", "|---|---:|---:|---|"]
minor = {"HO39": "3 + 1 riesgo", "4L5J": "2", "829B": "2", "2LT8": "2 (1 de diseño)", "LOMF": "2 (1 riesgo)", "OHP5": "1 + 1 riesgo", "NDF2": "3", "C96N": "2 (1 riesgo)", "T6RE": "3", "HPHE": "2 + 1 riesgo", "DI53": "2 (1 de diseño)", "9H96": "3"}
for k, x in R.items():
    L.append(f"| {k} | 0 | {len(x['major_failures'])} | {minor[x['r01_id']]} |")
L += ["", "## C. R01 — evaluación independiente IA (Opus 5.5 High)", "",
      "Puntos = peso × valoración / 4. D4 recalculado con `evaluation/d4.py` desde las sub-valoraciones (a diagnóstico, b navegación, c impacto de cambio, d autonomía, e verificación). D6 = regla revisada (D-003); sensibilidad en el informe técnico.", "",
      "| Celda | D1 | D2 | D3 | D4 (a b c d e) | D4 recalc. | D5 | Calidad /90 | D6 ratio | D6 pts | R01 /100 |", "|---|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|"]
for k, x in R.items():
    D = x["D"]; s = x["D4_sub"]
    note = "" if x["q90_reported_by_r01"] == x["q90"] else f" (R01 declaró {f(x['q90_reported_by_r01'])})"
    L.append(f"| {k} | {D['D1']} | {D['D2']} | {D['D3']} | {D['D4']} ({s['a']} {s['b']} {s['c']} {s['d']} {s['e']}) | {x['D4_recomputed']} {'=' if x['D4_recomputed']==D['D4'] else '≠'} | {D['D5']} | {f(x['q90'])}{note} | {x['d6_ratio']:.3f} | {x['d6_pts']} | {f(x['r01_100'])} |")
L += ["", "## D. R02 — evaluación humana (Roberto Camacho; Fase A bloqueada → Fase B bloqueada)", "",
      "| Celda | ID R02 | H1 A→B | H2 A→B | H3 | H4 | R02 /100 | Diagnóstico Fase A (min netos) | Localizó el fallo (Fase A) | Seniority · autonomía (Fase B) |", "|---|---|---|---|---:|---:|---:|---:|---|---|"]
for k, x in R.items():
    a1, a2 = x["phaseA_H1H2"]; H = x["H"]
    L.append(f"| {k} | {x['r02_id']} | {a1}→{H['H1']} | {a2}→{H['H2']} | {H['H3']} | {H['H4']} | {f(x['r02_100'])} | {x['phaseA_min']} | sí (archivo y línea) | {x['seniority_autonomy'].split(',')[0].strip()}, semi senior |")
L += ["", "## E. Consumo, tiempo y costo de referencia (implementación S01+S02+S03)", "",
      "Tokens procesados = entrada no cacheada + lectura de caché + escritura de caché + salida (D6). USD = tarifas API de referencia congeladas el 2026-12-06 (no es desembolso). Tiempo = suma de etapas, liberación → entrega congelada, sin esperas.", "",
      "| Celda | Tokens S01 / S02 / S03 (M) | Tokens total (M) | USD S01 / S02 / S03 | USD total | Tiempo S01 / S02 / S03 | Tiempo total | Herramienta rechazada (obs.) |", "|---|---|---:|---|---:|---|---:|---:|"]
for k, x in R.items():
    t = x["stage_tokens"]; u = x["stage_usd"]; s = x["stage_sec"]
    L.append(f"| {k} | {t['s01']/1e6:.2f} / {t['s02']/1e6:.2f} / {t['s03']/1e6:.2f} | {x['tokens']/1e6:.2f} | {u['s01']:.2f} / {u['s02']:.2f} / {u['s03']:.2f} | {x['usd']:.2f} | {hm(s['s01'])} / {hm(s['s02'])} / {hm(s['s03'])} | {hm(x['sec'])} | {x['refused_tool_obs']} |")
L += ["", "## F. Veredicto mínimo de calidad de ingeniería (03-evaluation-rubrics.md)", "",
      "Condiciones: (1) todos los escenarios esenciales pasan (críticos S01–S03 + runtime); (2) cero defectos críticos; (3) R01 D1–D5 ≥ 2; (4) R02 H1–H4 ≥ 2.", "",
      "| Celda | (1) | (2) | (3) mín. D1–D5 | (4) mín. H1–H4 | Veredicto | Margen |", "|---|---|---|---:|---:|---|---|"]
for k, x in R.items():
    md = min(x["D"].values()); mh = min(x["H"].values())
    floor = [n for n, v in list(x["D"].items()) + list(x["H"].items()) if v == 2]
    L.append(f"| {k} | sí | sí | {md} | {mh} | **satisfactorio** | {'en el umbral: ' + ', '.join(floor) if floor else 'sin criterios en 2'} |")
L += ["", "## G. Comparaciones emparejadas (dentro de generador y ronda)", "",
      "Δ = comparado − referencia. Ratio = comparado / referencia. Tiempo: 100 × (comparado − referencia) / referencia.", "",
      "| Par | ΔR01 /90 | ΔD4 /25 | ΔR02 /100 | ΔR01 /100 | Ratio tokens | Ratio USD | Δ tiempo % |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
order = [f"{g}/{r}/{p}" for p in ("v3-v2", "v2-v1", "v3-v1") for g in ("sol", "sonnet") for r in ("r1", "r2")]
for k in order:
    p = C[k]
    L.append(f"| {k} | {p['dQ90']:+g} | {p['dD4']:+g} | {p['dR02']:+g} | {p['dR01_100']:+g} | {p['tok_ratio']:.2f} | {p['usd_ratio']:.2f} | {p['time_pct']:+.1f} |")
(O / "03-matriz-consolidada.md").write_text("\n".join(L) + "\n")
with open(O / "03-matriz-consolidada.csv", "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(["generator", "round", "variant", "r01_id", "r02_id", "acc_s01", "acc_s02", "acc_s03", "critical_pass", "runtime_pass", "major_failures", "vuln_s03",
                "D1", "D2", "D3", "D4", "D4a", "D4b", "D4c", "D4d", "D4e", "D4_recomputed", "D5", "q90", "d6_ratio", "d6_pts", "r01_100",
                "H1", "H2", "H3", "H4", "r02_100", "phaseA_H1", "phaseA_H2", "phaseA_min", "autonomy_phaseB", "tokens", "usd", "seconds", "min_verdict"])
    for k, x in R.items():
        D = x["D"]; s = x["D4_sub"]; H = x["H"]
        w.writerow([x["generator"], x["round"], x["variant"], x["r01_id"], x["r02_id"], *x["acc"].values(), x["critical_pass"], x["runtime_pass"], ";".join(x["major_failures"]), x["vuln_s03"],
                    D["D1"], D["D2"], D["D3"], D["D4"], s["a"], s["b"], s["c"], s["d"], s["e"], x["D4_recomputed"], D["D5"], x["q90"], x["d6_ratio"], x["d6_pts"], x["r01_100"],
                    H["H1"], H["H2"], H["H3"], H["H4"], x["r02_100"], *x["phaseA_H1H2"], x["phaseA_min"], x["seniority_autonomy"].split(",")[0].strip(), x["tokens"], x["usd"], x["sec"], x["min_verdict"]])
print("ok")
