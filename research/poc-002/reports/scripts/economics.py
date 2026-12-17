import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
from paths import *  # noqa: E402,F403
"""Economic and operational balance of PoC-002 by phase, up to the last measurable checkpoint.

Inputs (published): data/usage/usage-cell-*.json (generators, usage.py), data/consolidated.json (stage time,
R02 Phase A minutes), data/economics/operator-usage.json (operator sessions and R01, from operator_usage.py),
and the figures of 05-execution-closure.md §3.4-3.5 that come from records not published here (CLOSURE).
Output: data/economics/balance.{json,csv}. Every row states its source and whether it is complete, a lower
bound or not reconstructible. Tokens, reference USD, effective time, calendar time and measured human effort
are kept in separate columns and never combined.
"""
import csv, json
from datetime import datetime

# 05-execution-closure.md §3.4-3.5 (operator records not published in this folder)
CLOSURE = {
    "preflight_usd": 1.04, "toolchain_usd": 0.06,
    "codex_sol_r1": (27.2e6, 4.24), "codex_sol_r2": (18.2e6, 2.47),
    "impl_calendar_s": 22 * 3600 + 47 * 60, "waits_s": {"quota": 7 * 3600 + 23 * 60 + 29, "auth": 3600 + 29 * 60 + 57,
                                                         "other": 8 * 3600 + 29 * 60 + 7},
}
ts = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))

op = json.loads((DATA / "economics/operator-usage.json").read_text())
P, r01 = op["phases"], op["r01_reviews"]
cons = json.loads((DATA / "consolidated.json").read_text())
gen_tok = gen_usd = 0
for f in sorted((DATA / "usage").glob("usage-cell-*.json")):
    u = json.loads(f.read_text())
    for v in u["variants"].values():
        gen_tok += v["processed_tokens"]; gen_usd += float(v["cost_usd"])
gen_sec = sum(x["sec"] for x in cons.values())
phaseA_min = sum(x["phaseA_min"] for x in cons.values())


def sess(*keys):
    return (sum(P[k]["processed_tokens"] for k in keys), round(sum(P[k]["usd"] for k in keys), 2),
            sum(P[k]["active_s"] for k in keys), sum(P[k]["calendar_s"] for k in keys))


rows = []
def row(phase, item, tokens, usd, eff_s, cal_s, human, status, source):
    rows.append({"phase": phase, "item": item, "processed_tokens": tokens, "usd": usd, "effective_s": eff_s,
                 "calendar_s": cal_s, "human_effort": human, "status": status, "source": source})

t, u, a, c = sess("prep_s00_preflight")
row("Preparación y S00", "Sesión de operador (Opus 5.5), incluida la operación de preflight", t, u, a, c, "no medido",
    "completo; la parte de S00 no es separable", "operator-usage.json")
row("Preflight", "Llamadas de modelo de smoke y sondas dentro de los CLI", None, CLOSURE["preflight_usd"], None, None, "no medido",
    "USD completo; tokens no registrados en el total procesado", "05-execution-closure §3.5")
row("Implementaciones", "36 intentos de los generadores", gen_tok, round(gen_usd, 2), gen_sec, CLOSURE["impl_calendar_s"], "no medido",
    "completo", "data/usage (usage.py cell); calendario: 05-execution-closure §3.4")
row("Implementaciones", "Revalidación del toolchain (D-002)", None, CLOSURE["toolchain_usd"], None, None, "no medido",
    "USD completo; tokens no registrados", "05-execution-closure §3.5")
for k, lab in (("codex_sol_r1", "Sol R1"), ("codex_sol_r2", "Sol R2")):
    row("Orquestación", f"Operador Codex, {lab}", int(CLOSURE[k][0]), CLOSURE[k][1], None, None, "no medido",
        "completo (tiempo no reconstruible aquí)", "05-execution-closure §3.5")
t, u, a, c = sess("orchestration_sonnet")
row("Orquestación", "Operador Claude, Sonnet R1 y R2", t, u, a, c, "no medido", "completo", "operator-usage.json")
t, u, a, c = sess("execution_closure")
row("Cierre de la ejecución", "Operador Claude (registro de cierre)", t, u, a, c, "no medido", "completo", "operator-usage.json")
t, u, a, c = sess("r01_orchestration")
row("R01", "Orquestación y verificación de las revisiones", t, u, a, c, "no medido", "completo", "operator-usage.json")
row("R01", "12 revisiones Opus 5.5 y smoke V10", r01["processed_tokens"] + r01["smoke_processed_tokens"],
    round(r01["usd"] + r01["smoke_usd"], 2), r01["elapsed_s"], int((ts(r01["closed_utc"]) - ts(r01["first_utc"])).total_seconds()),
    "no aplica", "completo", "operator-usage.json")
t, u, a, c = sess("r02a_support")
row("Preparación y soporte de R02", "Paquete R02A y soporte durante la Fase A", t, u, a, c, f"Fase A: {phaseA_min} min netos de diagnóstico",
    "completo en tokens; esfuerzo humano sólo de la Fase A", "operator-usage.json; r02b-record")
t, u, a, c = sess("r02b_support")
row("Preparación y soporte de R02", "Verificación R02A, paquete R02B y bloqueos", t, u, a, c, "Fase B: no cronometrada",
    "completo en tokens; esfuerzo humano no medido", "operator-usage.json")
for k, ph in (("unblinding_analysis", "Desciegue y análisis"), ("pr_publication", "Preparación de informes"),
              ("guideline_metrics", "Mediciones complementarias"), ("documentary_closure", "Cierre documental")):
    t, u, a, c = sess(k)
    status = "cota inferior: la sesión sigue abierta en el punto de control" if k == "documentary_closure" else "completo"
    row(ph, P[k]["label"], t, u, a, c, "revisión humana no medida", status, "operator-usage.json")

tot_tok = sum(r["processed_tokens"] or 0 for r in rows)
tot_usd = round(sum(r["usd"] or 0 for r in rows), 2)
first = min(ts(p["first_utc"]) for p in P.values() if p["first_utc"])
span = int((ts(op["checkpoint_utc"]) - first).total_seconds())
out = {"checkpoint_utc": op["checkpoint_utc"], "rows": rows,
       "totals": {"processed_tokens": tot_tok, "usd": tot_usd, "generators_usd": round(gen_usd, 2),
                  "generators_share": round(gen_usd / tot_usd, 3), "calendar_span_s": span,
                  "calendar_from_utc": first.strftime("%Y-%m-%dT%H:%M:%SZ")},
       "waits_s": CLOSURE["waits_s"],
       "not_reconstructible": [
           "Tokens de las llamadas de preflight y de la revalidación del toolchain (sólo USD).",
           "Tiempo activo de las sesiones de operador Codex (Sol R1 y R2).",
           "Parte de S00 dentro de la sesión de preparación.",
           "Esfuerzo humano fuera de la Fase A de R02: Fase B, aprobaciones, revisión de informes y PR.",
           "Cargos reales de suscripción (ChatGPT Plus, Claude Pro): no registrados; costo marginal dentro de la cuota nulo.",
           "Costo del cierre documental posterior al punto de control (incluido el commit final)."]}
dst = OUT_DATA / "economics"
dst.mkdir(parents=True, exist_ok=True)
(dst / "balance.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
with open(dst / "balance.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader(); w.writerows(rows)
for r in rows:
    print(f"{r['phase'][:28]:<28} {r['item'][:44]:<44} {(r['processed_tokens'] or 0)/1e6:7.2f} M  USD {r['usd']:7.2f}  "
          f"eff {(r['effective_s'] or 0)/3600:5.2f} h  cal {(r['calendar_s'] or 0)/3600:6.2f} h")
print(f"TOTAL {tot_tok/1e6:.1f} M tokens, USD {tot_usd}, generators {gen_usd/tot_usd:.1%}, span {span/3600:.1f} h")
