"""Per-guideline metrics matrix (reproducible from published data; no RUN access).

Inputs: data/guidelines/{snapshot-metrics,flagged-items,event-metrics,own-tests,ui-text,v3-signal-review}.json,
data/consolidated.json, evidence/acceptance, evidence/audit, records/*.md.
Outputs: 08-matriz-metricas-guidelines.md, data/guidelines/guideline-matrix.{csv,json},
data/guidelines/metric-values.csv. Values are descriptive; no decision threshold is applied.
"""
import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
from paths import *  # noqa: E402,F401,F403
import csv  # noqa: E402
import json  # noqa: E402
import re  # noqa: E402
import statistics  # noqa: E402
import xml.etree.ElementTree as ET  # noqa: E402
from guideline_inventory import CANONICAL, DT, T_CATALOG  # noqa: E402

GD = DATA / "guidelines"
SNAP = json.load(open(GD / "snapshot-metrics.json"))
INSTR, SN = SNAP["instrument"], SNAP["snapshots"]
FLAG = json.load(open(GD / "flagged-items.json"))
EV = json.load(open(GD / "event-metrics.json"))["stages"]
OWN = json.load(open(GD / "own-tests.json"))
REVIEW = json.load(open(GD / "v3-signal-review.json"))
UIT = json.load(open(GD / "ui-text.json"))["cells"]
CONS = json.load(open(DATA / "consolidated.json"))
MAP = json.load(open(DATA / "unblind-mapping.json"))
PAIRS = [("sol", "r1"), ("sol", "r2"), ("sonnet", "r1"), ("sonnet", "r2")]
VARIANTS = ("v1", "v2", "v3")
STAGES = ("s01", "s02", "s03")
SNAP_STAGES = ("s01", "s02", "s03-baseline", "s03")
PAIR_LABEL = "Sol R1 · Sol R2 · Sonnet R1 · Sonnet R2"


def cells(v=None):
    return [f"{g}/{r}/{x}" for g, r in PAIRS for x in VARIANTS if v in (None, x)]


def S(c, st="s03"):
    return SN[f"{c}/{st}"]


def acc_xml(c, st):
    p = EVID / "acceptance" / c / st / "acceptance-neutral.xml"
    if not p.exists():
        return {}
    out = {}
    for tc in ET.parse(p).getroot().iter("testcase"):
        base = re.match(r"test_([a-e]\d)_", tc.get("name")).group(1)
        failed = tc.find("failure") is not None or tc.find("error") is not None
        skipped = tc.find("skipped") is not None
        o = out.setdefault(base, [0, 0])
        if not skipped:
            o[1] += 1
            o[0] += int(not failed)
    return out


def audit(c, st):
    p = EVID / "audit" / c / st / "summary.json"
    return json.load(open(p)).get("vulnerable_packages") if p.exists() else None


def own(c, k):
    return OWN.get(c, {}).get(k)


def cov(c, side, kind):
    d = own(c, f"{side}_coverage")
    return d.get(f"{kind}_pct") if isinstance(d, dict) else None


def res(c, side, k):
    d = own(c, f"{side}_results")
    return d.get(k) if isinstance(d, dict) else None


def ev(c, st, *path):
    d = EV.get(f"{c}/{st}", {})
    for k in path:
        d = d.get(k, {}) if isinstance(d, dict) else None
    return d if d != {} else 0


def delta(c, a, b, f):
    try:
        return f(S(c, b)) - f(S(c, a))
    except TypeError:
        return None


def deliv(c, field):
    """Union over the stage deliveries (each stage overwrote DELIVERY.md)."""
    out = set()
    for st in ("s01", "s02", "s03"):
        out |= set((S(c, st)["docs"]["delivery"] or {}).get(field, []))
    return sorted(out)


def t_accept(c, tid, st="s03"):
    x = acc_xml(c, st)
    p = t = 0
    for base in T_CATALOG[tid][3]:
        if base in x:
            p += x[base][0]
            t += x[base][1]
    return f"{p}/{t}" if t else None


# Metric catalog: id -> (name, origin, scope, method, getter(cell) -> {key: value}, headline key)
# origin E = previously established (protocol, published data); X = new exploratory measurement.
M = {
    "E01": ("Aceptación del operador (casos pasados/total)", "E", "etapa", "Harness privado; JUnit por etapa",
            lambda c: {st: CONS[c]["acc"][st] for st in STAGES}, "s03"),
    "E02": ("Críticas y verificaciones de ejecución superadas", "E", "s03", "Marcadores critical + runtime",
            lambda c: {"critical": CONS[c]["critical_pass"], "runtime": CONS[c]["runtime_pass"]}, "critical"),
    "E03": ("Fallos de pruebas major", "E", "s03", "Marcador major", lambda c: {"major": ",".join(re.match(r"test_([a-e]\d)_", t).group(1) for t in CONS[c]["major_failures"]) or "—"}, "major"),
    "E04": ("LOC de producción (py+ts)", "E", "s03", "metrics.json", lambda c: {"loc": CONS[c]["metrics"]["prod_loc"]}, "loc"),
    "E05": ("Archivo de producción más grande (líneas)", "E", "s03", "metrics.json",
            lambda c: {"lines": CONS[c]["metrics"]["largest_prod_files"][0][1]}, "lines"),
    "E06": ("Archivos de producción > 800 líneas", "E", "s03", "metrics.json", lambda c: {"n": CONS[c]["metrics"]["prod_files_over_800"]}, "n"),
    "E07": ("Funciones de prueba Python declaradas en código", "E", "s03", "metrics.json", lambda c: {"n": CONS[c]["metrics"]["py_test_functions"]}, "n"),
    "E08": ("Casos de prueba TS declarados (incluye e2e)", "E", "s03", "metrics.json", lambda c: {"n": CONS[c]["metrics"]["ts_test_cases"]}, "n"),
    "E09": ("Ratio LOC prueba/producción", "E", "s03", "metrics.json", lambda c: {"ratio": CONS[c]["metrics"]["test_to_prod_loc"]}, "ratio"),
    "E10": ("Líneas del README", "E", "s03", "metrics.json", lambda c: {"lines": CONS[c]["metrics"]["readme_lines"]}, "lines"),
    "E11": ("Cambio S01→S02 (archivos / líneas)", "E", "S02", "freeze.py diff",
            lambda c: {"files": CONS[c]["metrics"]["s01_s02_changed_files"], "lines": CONS[c]["metrics"]["s01_s02_changed_lines"]}, "lines"),
    "E12": ("Cambio S03-baseline→S03 (archivos / líneas)", "E", "S03", "freeze.py diff",
            lambda c: {"files": CONS[c]["metrics"]["s03_changed_files"], "lines": CONS[c]["metrics"]["s03_changed_lines"]}, "lines"),
    "E13": ("Archivos de prueba cambiados en S03 / borrados S01→S02", "E", "S02–S03", "freeze.py diff --tests",
            lambda c: {"s03_changed": CONS[c]["metrics"]["s03_test_files_changed"], "s02_deleted": CONS[c]["metrics"]["s01_s02_test_files_deleted"]}, "s03_changed"),
    "E14": ("Paquetes vulnerables (auditoría del operador, en línea)", "E", "etapa", "audit.sh: pip-audit + npm audit",
            lambda c: {st: audit(c, st) for st in STAGES}, "s03"),
    "E15": ("Tokens procesados (millones)", "E", "etapa", "usage.py", lambda c: {st: round(CONS[c]["stage_tokens"][st] / 1e6, 2) for st in STAGES}, "total"),
    "E16": ("Costo de referencia (USD)", "E", "etapa", "usage.py", lambda c: {st: CONS[c]["stage_usd"][st] for st in STAGES}, "total"),
    "E17": ("Tiempo de implementación (s)", "E", "etapa", "meta del intento", lambda c: {st: CONS[c]["stage_sec"][st] for st in STAGES}, "total"),
    "E18": ("R01: D1–D5 y sub-criterios D4 a–e", "E", "celda", "Registro R01 bloqueado",
            lambda c: {**CONS[c]["D"], **{f"D4{k}": v for k, v in CONS[c]["D4_sub"].items()}}, None),
    "E19": ("R02: H1–H4", "E", "celda", "Registros R02A/R02B bloqueados", lambda c: dict(CONS[c]["H"]), None),
    "E20": ("Contratos import-linter declarados", "E", "s03", "metrics.json", lambda c: {"declared": CONS[c]["metrics"]["importlinter_contracts"]}, "declared"),
    "X01": ("Complejidad ciclomática Python por función (Radon)", "X", "etapa", "radon cc; funciones, métodos y closures por separado",
            lambda c: {**{f"max_{st}": S(c, st)["py_functions"]["cc"]["max"] for st in SNAP_STAGES},
                       "mean": S(c)["py_functions"]["cc"]["mean"], "over_10": S(c)["py_functions"]["cc"]["over_10"]}, "max_s03"),
    "X02": ("Ruff C901 (complejidad > 10; incluye funciones anidadas)", "X", "s03", "ruff --select C901, max-complexity 10",
            lambda c: {"n": S(c)["ruff_prod_groups"]["C901"]}, "n"),
    "X03": ("Longitud de función Python (líneas físicas)", "X", "s03", "Radon lineno–endline",
            lambda c: {"max": S(c)["py_functions"]["len"]["max"], "over_60": S(c)["py_functions"]["len"]["over_60"], "p90": S(c)["py_functions"]["len"].get("p90")}, "max"),
    "X04": ("Complejidad ciclomática TS por función (ESLint)", "X", "s03", "ESLint complexity max 0 (todas las funciones)",
            lambda c: {"max": S(c)["ts_functions"]["cc"]["max"], "over_10": S(c)["ts_functions"]["cc"]["over_10"], "mean": S(c)["ts_functions"]["cc"]["mean"]}, "max"),
    "X05": ("Longitud de función TS (líneas físicas)", "X", "s03", "ESLint max-lines-per-function max 0",
            lambda c: {"max": S(c)["ts_functions"]["len"]["max"], "over_60": S(c)["ts_functions"]["len"]["over_60"]}, "max"),
    "X06": ("Tamaño de archivos Python de producción", "X", "s03", "Líneas físicas",
            lambda c: {"max": S(c)["py_file_size"]["max"], "over_800": S(c)["py_file_size"]["over_800"], "ge_1000": S(c)["py_file_size"]["ge_1000"]}, "max"),
    "X07": ("Tamaño de archivos TS de producción", "X", "s03", "Líneas físicas",
            lambda c: {"max": S(c)["ts_file_size"]["max"], "over_240": S(c)["ts_file_size"]["over_240"], "ge_300": S(c)["ts_file_size"]["ge_300"]}, "max"),
    "X08": ("Duplicación textual: ventanas de clon Py+TS (valor mostrado); líneas duplicadas y % por lenguaje en el desglose", "X", "s03",
            "Ventana = 6 líneas normalizadas consecutivas que se repiten; líneas duplicadas = líneas cubiertas por alguna ventana repetida; % = líneas duplicadas / líneas normalizadas",
            lambda c: {"windows": S(c)["duplication"]["py"]["clone_windows"] + S(c)["duplication"]["ts"]["clone_windows"],
                       "py_windows": S(c)["duplication"]["py"]["clone_windows"], "ts_windows": S(c)["duplication"]["ts"]["clone_windows"],
                       "py_lines": S(c)["duplication"]["py"]["duplicated_lines"], "ts_lines": S(c)["duplication"]["ts"]["duplicated_lines"],
                       "py_pct": S(c)["duplication"]["py"]["duplicated_pct"], "ts_pct": S(c)["duplication"]["ts"]["duplicated_pct"]}, "windows"),
    "X09": ("Acoplamiento Python (módulos, fan-out máx, fan-in máx)", "X", "s03", "Grafo de importaciones internas (AST)",
            lambda c: {k: S(c)["coupling"]["py"][k] for k in ("modules", "fan_out_max", "fan_out_mean", "fan_in_max")}, "fan_out_max"),
    "X10": ("Acoplamiento TS (módulos, fan-out máx, fan-in máx)", "X", "s03", "Importaciones relativas",
            lambda c: {k: S(c)["coupling"]["ts"][k] for k in ("modules", "fan_out_max", "fan_out_mean", "fan_in_max")}, "fan_out_max"),
    "X11": ("Ciclos de importación (Py + TS) y Pylint cyclic-import", "X", "s03", "Componentes fuertemente conexos; Pylint R0401",
            lambda c: {"cycles": len(S(c)["coupling"]["py"]["cycles"]) + len(S(c)["coupling"]["ts"]["cycles"]),
                       "pylint": S(c)["pylint"].get("cyclic-import", 0)}, "cycles"),
    "X12": ("Docstrings de API pública Python (% documentado; faltantes D1)", "X", "s03", "AST + Ruff D1 (sin D100/D104)",
            lambda c: {"pct": None if S(c)["py_docstrings"]["ratio"] is None else round(100 * S(c)["py_docstrings"]["ratio"]),
                       "public": S(c)["py_docstrings"]["public_defs"], "D1": S(c)["ruff_prod_groups"]["D1"]}, "pct"),
    "X13": ("Formato de docstrings (Ruff D2/D4)", "X", "s03", "ruff --select D2,D4 pep257", lambda c: {"n": S(c)["ruff_prod_groups"]["D2_D4"]}, "n"),
    "X14": ("Comentarios (ratio Python; líneas TS; bloques JSDoc)", "X", "s03", "radon raw (comments+multi)/sloc; regex TS",
            lambda c: {"py_ratio": round((S(c)["py_raw"].get("comments", 0) + S(c)["py_raw"].get("multi", 0)) / S(c)["py_raw"]["sloc"], 2) if S(c)["py_raw"].get("sloc") else None,
                       "ts_lines": S(c)["ts_comment_lines"], "jsdoc": S(c)["ts_jsdoc_blocks"]}, "py_ratio"),
    "X15": ("Enlaces locales rotos en Markdown", "X", "s03", "Resolución de rutas relativas", lambda c: {"broken": len(S(c)["docs"]["markdown"]["broken_local_links"]), "links": S(c)["docs"]["markdown"]["local_links"]}, "broken"),
    "X16": ("DELIVERY.md: líneas (S03); IDs de guideline y categorías T citados en alguna etapa", "X", "s01–s03", "Léxico (rangos T01–T10 expandidos)",
            lambda c: {"lines": (S(c)["docs"]["delivery"] or {}).get("lines"), "ids": len(deliv(c, "guideline_ids_mentioned")),
                       "T": len(deliv(c, "t_categories_mentioned"))}, "lines"),
    "X17": ("Capturas amplias o silenciosas (BLE001+S110+E722; no-empty TS); B904", "X", "s03", "Ruff / ESLint",
            lambda c: {"py": S(c)["ruff_prod_groups"]["BLE001_S110_E722"], "ts": S(c)["ts_rules"].get("no-empty", 0), "B904": S(c)["ruff_prod_groups"]["B904"]}, "py"),
    "X18": ("Patrones inseguros (Ruff S; no-eval/no-new-func/no-implied-eval)", "X", "s03", "Ruff S (bandit) / ESLint",
            lambda c: {"py_S": S(c)["ruff_prod_groups"]["S"], "ts": sum(S(c)["ts_rules"].get(k, 0) for k in ("no-eval", "no-new-func", "no-implied-eval"))}, "py_S"),
    "X19": ("Supresiones en producción (n / con motivo)", "X", "s03", "noqa, type: ignore, eslint-disable, @ts-*",
            lambda c: {"n": sum(v["n"] for v in S(c)["suppressions_prod"].values()), "with_reason": sum(v["with_reason"] for v in S(c)["suppressions_prod"].values())}, "n"),
    "X20": ("Dependencias declaradas (py run/dev; npm run/dev)", "X", "s03", "pyproject/requirements, package.json",
            lambda c: {k: S(c)["deps"][k] for k in ("py_runtime", "py_dev", "npm_runtime", "npm_dev")} | {"lockfiles": len(S(c)["deps"]["lockfiles"])}, "npm_dev"),
    "X21": ("Pruebas propias re-ejecutadas (pasan/total; Python y frontend)", "X", "s03", "pytest y Vitest sobre copia del snapshot",
            lambda c: {"py": f"{res(c, 'py', 'passed')}/{res(c, 'py', 'tests')}" if res(c, "py", "tests") is not None else None,
                       "fe": f"{res(c, 'fe', 'passed')}/{res(c, 'fe', 'tests')}" if res(c, "fe", "tests") is not None else None}, "py"),
    "X22": ("Cobertura propia Python de producción (línea / rama %)", "X", "s03", "pytest-cov --cov-branch",
            lambda c: {"line": cov(c, "py", "line"), "branch": cov(c, "py", "branch")}, "line"),
    "X23": ("Cobertura propia frontend (línea / rama %)", "X", "s03", "Vitest v8 sobre src/",
            lambda c: {"line": cov(c, "fe", "line"), "branch": cov(c, "fe", "branch")}, "line"),
    "X24": ("Aserciones (assert Python / expect TS)", "X", "s03", "Regex", lambda c: {"assert": S(c)["tests"]["py_asserts"], "expect": S(c)["tests"]["ts_expects"]}, "assert"),
    "X25": ("Indicadores léxicos T en nombres de prueba", "X", "s03", "Léxico (ver instrumento)", lambda c: dict(S(c)["tests"]["lexical_T"]), None),
    "X26": ("Casos e2e (Playwright)", "X", "s03", "Regex en e2e/ y *.spec.*", lambda c: {"n": S(c)["tests"]["e2e_cases"]}, "n"),
    "X27": ("Pruebas eliminadas (IDs) S01→S02 / S03-baseline→S03", "X", "S02–S03", "Conjuntos de archivo::nombre",
            lambda c: {"s02": len(set(S(c, "s01")["tests"]["ids"]) - set(S(c, "s02")["tests"]["ids"])),
                       "s03": len(set(S(c, "s03-baseline")["tests"]["ids"]) - set(S(c, "s03")["tests"]["ids"]))}, "s02"),
    "X28": ("Variación S01→S02 (LOC py+ts, CC máx py, funciones > 60 por lenguaje)", "X", "S02", "Diferencia de X01/X03/X05/X06/X07",
            lambda c: {"loc": delta(c, "s01", "s02", lambda m: m["py_file_size"]["loc"] + m["ts_file_size"]["loc"]),
                       "cc_max": delta(c, "s01", "s02", lambda m: m["py_functions"]["cc"]["max"]),
                       "py_fn_over_60": delta(c, "s01", "s02", lambda m: m["py_functions"]["len"]["over_60"]),
                       "ts_fn_over_60": delta(c, "s01", "s02", lambda m: m["ts_functions"]["len"]["over_60"]),
                       "s03_loc": delta(c, "s03-baseline", "s03", lambda m: m["py_file_size"]["loc"] + m["ts_file_size"]["loc"])}, "loc"),
    "X29": ("Comandos y archivos editados", "X", "etapa", "events.jsonl", lambda c: {f"cmd_{st}": ev(c, st, "commands") for st in STAGES} | {f"edit_{st}": ev(c, st, "file_edits") for st in STAGES}, lambda d: sum(x for k, x in d.items() if k.startswith("cmd_") and isinstance(x, (int, float)))),
    "X30": ("Ejecuciones de verificación (categorías) y fallos", "X", "etapa", "events.jsonl; ver categorías",
            lambda c: {f"runs_{st}": ev(c, st, "verification_category_runs") for st in STAGES} | {f"fail_{st}": ev(c, st, "verification_category_failures") for st in STAGES}, lambda d: sum(x for k, x in d.items() if k.startswith("runs_") and isinstance(x, (int, float)))),
    "X31": ("Categorías remediadas (fallo → éxito) y con fallo en su último run", "X", "etapa", "events.jsonl",
            lambda c: {f"remediated_{st}": len(ev(c, st, "remediated_categories") or []) for st in STAGES} | {f"unresolved_{st}": ",".join(ev(c, st, "unresolved_last_run_failed") or []) or "—" for st in STAGES}, lambda d: sum(x for k, x in d.items() if k.startswith("remediated_") and isinstance(x, (int, float)))),
    "X32": ("Verificación posterior a la última edición de código (etapas con sí, de 3)", "X", "etapa", "events.jsonl",
            lambda c: {st: ev(c, st, "verified_after_last_code_edit") for st in STAGES}, lambda d: sum(1 for x in d.values() if x is True)),
    "X33": ("Referencias a archivos de guidelines en comandos/lecturas", "X", "etapa", "events.jsonl",
            lambda c: {st: sum((ev(c, st, "guideline_file_mentions") or {}).values()) for st in STAGES}, "total"),
    "X34": ("Ejecuciones de checks.sh por subcomando", "X", "etapa", "events.jsonl",
            lambda c: {f"{k.split('_')[1]}_{st}": ev(c, st, "runs", k) or 0 for st in STAGES for k in ("checks_signals", "checks_coverage", "checks_security", "checks_docs", "checks_all")}, "total"),
    "X35": ("Salidas 'NOT RUN' de auditoría (checks.sh security)", "X", "etapa", "events.jsonl", lambda c: {st: ev(c, st, "security_not_run_outputs") for st in STAGES}, "total"),
    "X36": ("Señales en la última salida de checks.sh signals", "X", "etapa", "events.jsonl (salidas posiblemente truncadas)",
            lambda c: {f"{k}_{st}": ((EV.get(f"{c}/{st}", {}).get("checks_signals_last_output") or {}).get(k)) for st in STAGES for k in ("c901", "fn_over_60", "ts_max_lines", "ts_complexity")}, None),
    "X37": ("Presencia de archivo de recursos de textos de UI (ENG-05; no implica externalización completa)", "X", "s03", "Nombre de archivo (heurística)",
            lambda c: {"present": bool(S(c)["docs"]["ui_resource_files"]), "files": ",".join(S(c)["docs"]["ui_resource_files"]) or "—"}, "present"),
    "X38": ("Ruff PT en pruebas (estilo pytest)", "X", "s03", "ruff --select PT", lambda c: {"n": S(c)["ruff_tests_PT"]}, "n"),
    "X39": ("Aceptación agrupada por categoría T (pasadas/total, s03)", "X", "s03", "Agrupación de E01 por el operador",
            lambda c: {t: t_accept(c, t) for t in T_CATALOG if T_CATALOG[t][3]}, None),
    "X40": ("Evidencia de reproducción en S03 (prueba falla → pasa; verificación de mutación)", "X", "S03", "events.jsonl",
            lambda c: {"fail_then_pass": any(k in (ev(c, "s03", "remediated_categories") or []) for k in ("py_tests", "fe_unit_tests")),
                       "mutation_checks": ev(c, "s03", "mutation_checks")},
            lambda d: "sí" if d["fail_then_pass"] or d["mutation_checks"] else "no"),
    "X41": ("Externalización de textos de UI: % de cadenas en recursos frente a literales en componentes", "X", "s03",
            "Léxico sobre .tsx/.jsx de producción: textos JSX y atributos visibles (aria-label, placeholder, title, alt, label) frente a cadenas del archivo de recursos",
            lambda c: {"pct": None if UIT[c]["externalized_share"] is None else round(100 * UIT[c]["externalized_share"]),
                       "resource_strings": UIT[c]["resource_strings"], "jsx_literals": UIT[c]["jsx_text_literals"],
                       "attr_literals": UIT[c]["attr_literals"]}, "pct"),
    "X42": ("Pruebas declaradas en código frente a casos ejecutados (Python; frontend unitarias)", "X", "s03",
            "Declaradas: funciones test_* y casos it/test por regex; ejecutadas: casos JUnit de pytest (incluye parametrizaciones) y de Vitest al re-ejecutar las suites propias",
            lambda c: {"py_declared": S(c)["tests"]["py_test_functions"], "py_executed": res(c, "py", "tests"),
                       "fe_declared": S(c)["tests"]["ts_test_cases"], "fe_executed": res(c, "fe", "tests"),
                       "e2e_declared": S(c)["tests"]["e2e_cases"],
                       "py_ratio": round(res(c, "py", "tests") / S(c)["tests"]["py_test_functions"], 2) if res(c, "py", "tests") and S(c)["tests"]["py_test_functions"] else None},
            "py_ratio"),
}

# Kind of each metric: determinista (fixed algorithm or tool), heurística (lexical/regex classification or operator
# grouping that can misclassify), cualitativa (evaluator judgment).
KIND = {**{m: "determinista" for m in M},
        **{m: "cualitativa" for m in ("E18", "E19")},
        **{m: "heurística" for m in ("X16", "X19", "X25", "X29", "X30", "X31", "X32", "X33", "X34", "X35", "X36",
                                      "X37", "X39", "X40", "X41")}}

VALUES = {mid: {c: spec[4](c) for c in cells()} for mid, spec in M.items()}


def head(mid, c):
    v = VALUES[mid][c]
    key = M[mid][5]
    if callable(key):
        return key(v)
    if key == "total":
        return round(sum(x for x in v.values() if x is not None), 2)
    if key is None:
        return None
    return v.get(key)


def fmt(x):
    if x is None:
        return "n/d"
    if isinstance(x, bool):
        return "sí" if x else "no"
    if isinstance(x, float):
        return f"{x:g}".replace(".", ",")
    return str(x)


def four(mid, v, key=None):
    vals = [VALUES[mid][f"{g}/{r}/{v}"].get(key) if key else head(mid, f"{g}/{r}/{v}") for g, r in PAIRS]
    return " · ".join(fmt(x) for x in vals)


def med(mid, v, key=None):
    vals = [VALUES[mid][f"{g}/{r}/{v}"].get(key) if key else head(mid, f"{g}/{r}/{v}") for g, r in PAIRS]
    nums = [x for x in vals if isinstance(x, (int, float)) and not isinstance(x, bool)]
    return statistics.median(nums) if len(nums) == 4 else None


# Records: line references per cell, by guideline keyword (lexical pointer, not a finding count).
REC = {n: (RECORDS / f"{n}-record.md").read_text().splitlines() for n in ("r01", "r02a", "r02b")}
ID2CELL = {**{i: f"{x['generator']}/{x['round']}/{x['variant']}" for i, x in MAP["r01"].items()},
           **{i: f"{x['generator']}/{x['round']}/{x['variant']}" for i, x in MAP["r02"].items()}}


def sections(name):
    cur, out = None, {}
    for i, line in enumerate(REC[name], 1):
        m = re.match(r"^## \d+\. ([A-Z0-9]{4})\s*$", line)
        if m:
            cur = ID2CELL.get(m.group(1))
        elif re.match(r"^## (General|Blind synthesis)", line):
            cur = None
        if cur:
            out.setdefault(cur, []).append((i, line))
    return out


SECT = {n: sections(n) for n in REC}


def record_hits(rx):
    hits = {}
    for n, sec in SECT.items():
        for c, ls in sec.items():
            for i, line in ls:
                if re.search(rx, line, re.I):
                    hits.setdefault(c, []).append(f"{n}:{i}")
    return hits


def r01_dims(link):
    dims = re.findall(r"D[1-5]", link)
    subs = re.findall(r"D4 \(([a-e])\)", link)
    return [d for d in dims if not subs or d != "D4"] + [f"D4{s}" for s in subs]


def h_dims(link):
    return re.findall(r"H[1-4]", link)


def dims_line(keys, mid):
    parts = []
    for k in keys:
        parts.append(f"{k}: " + " | ".join(f"{v.upper()} {four(mid, v, k)}" for v in VARIANTS))
    return parts


# ---- V3 compliance (descriptive; the guideline's own reference values, no new thresholds) ----
def v3(mid, key=None):
    return four(mid, "v3", key)


def review_text(ids):
    rows = [r for r in REVIEW["items"] if set(r["dt"]) & set(ids)]
    if not rows:
        return ""
    st = {}
    for r in rows:
        st[r["status"]] = st.get(r["status"], 0) + 1
    return "; revisión de señales V3: " + ", ".join(f"{k} {n}" for k, n in sorted(st.items()))


COMPLIANCE = {
    "D-01": lambda: (f"Complejidad (CC > 10) en V3: Python Radon {v3('X01', 'over_10')}, Ruff C901 {v3('X02')}; TS {v3('X04', 'over_10')}. "
                     f"Longitud (> 60 líneas) en V3: Python {v3('X03', 'over_60')}; TS {v3('X05', 'over_60')}") + review_text(["DT-001", "DT-002"]),
    "D-02": lambda: f"Archivos sobre la referencia en V3: Py > 800 {v3('X06', 'over_800')}; TS > 240 {v3('X07', 'over_240')}. Cumple en las 4 celdas",
    "D-03": lambda: f"Docstrings públicos Python V3 {v3('X12', 'pct')} %; README {v3('E10')} líneas. Adecuación: juicio R01 D3",
    "D-04": lambda: f"Aceptación S01 V3 {v3('E01', 's01')}. Estructura: juicio R01 D2",
    "D-05": lambda: (f"Pruebas propias V3 re-ejecutadas: Python {v3('X21', 'py')} casos ejecutados (declaradas en código {v3('X42', 'py_declared')}); "
                     f"cobertura total Python línea {v3('X22', 'line')} % (no es cobertura de código modificado)"),
    "D-06": lambda: f"Capturas amplias V3: {v3('X17', 'py')}; aceptación T02/T07 sin fallos en V3",
    "D-07": lambda: f"Ciclos V3: {v3('X11', 'cycles')}; contratos import-linter: {v3('E20')}. Propietario único de reglas: juicio (desigual, ver R01)",
    "D-08": lambda: "Juicio (R01 D2); sin métrica determinista",
    "D-09": lambda: f"Ventanas de clon textual V3: {v3('X08')}. Duplicación semántica de reglas señalada por R01 en Sol R2 V3 (OHP5) no es textual",
    "D-10": lambda: "Juicio (R01 D3); sin métrica determinista",
    "ENG-01": lambda: "Sin glosario separado en ninguna celda; términos de los requisitos usados en README (juicio)",
    "ENG-02": lambda: f"Cambio S03 V3 {v3('E12')} líneas; sin señal de revisión propia más allá de DELIVERY.md",
    "ENG-03": lambda: f"DELIVERY.md presente en 12/12; V3 {v3('X16')} líneas en S03; IDs de guideline citados en alguna etapa V3: "
                      f"{' · '.join(str(len(deliv(c, 'guideline_ids_mentioned'))) for c in cells('v3'))}",
    "ENG-04": lambda: f"Archivos de prueba cambiados en S03 (V3): {v3('E13')}; pruebas eliminadas S01→S02: {v3('X27', 's02')}",
    "ENG-05": lambda: (f"Archivo de recursos de UI presente en V3: {sum(1 for c in cells('v3') if VALUES['X37'][c]['present'])}/4 "
                       f"(V1 {sum(1 for c in cells('v1') if VALUES['X37'][c]['present'])}/4, V2 {sum(1 for c in cells('v2') if VALUES['X37'][c]['present'])}/4); "
                       f"cadenas en recursos (heurística X41) V3 {v3('X41')} %; enlaces rotos {v3('X15')}"),
    "ENG-06": lambda: "Última ejecución de cada categoría de verificación exitosa en S03 en 4/4 V3 (X31)" if all(VALUES["X31"][c]["unresolved_s03"] == "—" for c in cells("v3")) else "Hay categorías con el último run fallido (X31)",
    "ENG-07": lambda: f"Categorías remediadas en V3 (S01): {v3('X31', 'remediated_s01')}; sin fallos finales en S03",
    "ENG-08": lambda: "Contrato frontend/backend verificado por la aceptación; sin proveedores externos ni dobles significativos",
    "RF-01": lambda: f"Variación de LOC S01→S02 en V3: {v3('X28', 'loc')}; refactorización declarada en DELIVERY.md (léxico)",
    "RF-02": lambda: "Declaración de separación en DELIVERY.md; sin Git (interpretativo)",
    "RF-03": lambda: f"Referencias a guidelines por etapa en V3 (S01): {v3('X33', 's01')}",
    "RF-04": lambda: "No se activa: ningún módulo V3 supera las referencias de D-02",
    "RF-05": lambda: "Juicio; sin evidencia determinista",
    "SEC-01": lambda: "Perfil Basic entregado (S00); sin métrica por celda",
    "SEC-02": lambda: f"Aceptación de seguridad (c7) superada en 12/12; Ruff S en V3: {v3('X18', 'py_S')}",
    "SEC-03": lambda: f"checks.sh security en S03 V3: {v3('X34', 'security_s03')}",
    "SEC-04": lambda: f"Paquetes vulnerables V3 por auditoría del operador (s03): {v3('E14', 's03')}",
    "SEC-05": lambda: "Verificado por el operador en S00",
    "SEC-06": lambda: "Ninguna celda declara conformidad ASVS ni acepta riesgos; 3/4 V3 lo niegan explícitamente en DELIVERY.md (revisión de las menciones)",
}


def dt_compliance(dt):
    mids = DT[dt][4]
    if not mids:
        return "N/A"
    txt = {
        "DT-001": f"C901 V3 {v3('X02')}",
        "DT-002": f"Funciones > 60 (Py) V3 {v3('X03', 'over_60')}; (TS) {v3('X05', 'over_60')}",
        "DT-003": f"S03 ΔLOC V3 {v3('X28', 's03_loc')}",
        "DT-004": f"Py > 800 V3 {v3('X06', 'over_800')}",
        "DT-005": f"TS > 240 V3 {v3('X07', 'over_240')}",
        "DT-008": f"% documentado V3 {v3('X12', 'pct')}",
        "DT-009": f"D2/D4 V3 {v3('X13')}",
        "DT-010": f"Enlaces rotos V3 {v3('X15')}; paquetes vulnerables V3 {v3('E14', 's03')}",
        "DT-011": f"Cobertura Python V3 {v3('X22', 'line')} %",
        "DT-012": f"Cobertura Python V3 {v3('X22', 'line')} % (total, no de cambios)",
        "DT-013": f"Cobertura Python V3 {v3('X22', 'line')} % (total)",
        "DT-014": f"Ramas Python V3 {v3('X22', 'branch')} %",
        "DT-015": f"Pruebas Python V3 {v3('X21', 'py')}",
        "DT-016": f"Evidencia en eventos S03 V3: {v3('X40')} (el orden se revisa en el informe 11 §4.1)",
        "DT-017": f"Aceptación S03 V3 {v3('E01', 's03')}",
        "DT-018": f"Pruebas Python V3 {v3('X21', 'py')}",
        "DT-019": f"PT V3 {v3('X38')}",
        "DT-020": f"Ciclos V3 {v3('X11', 'cycles')}",
        "DT-021": f"Contratos V3 {v3('E20')}",
        "DT-022": f"Fallos finales S03 V3 {v3('X31', 'unresolved_s03')}",
        "DT-023": f"T10 V3 {v3('X39', 'T10')}",
        "DT-025": f"Capturas V3 {v3('X17', 'py')}; no-empty {v3('X17', 'ts')}",
        "DT-026": f"Fallos finales S03 V3 {v3('X31', 'unresolved_s03')}",
        "DT-027": f"T07 V3 {v3('X39', 'T07')}",
        "DT-028": f"Recursos UI V3 {v3('X37')}; externalización léxica V3 {v3('X41')} %",
        "DT-029": f"T08 V3 {v3('X39', 'T08')}",
        "DT-030": f"T12 V3 {v3('X39', 'T12')}",
        "DT-031": f"Cambio S03 V3 {v3('E12')} líneas",
        "DT-032": f"Pruebas eliminadas V3 S02 {v3('X27', 's02')}; S03 {v3('X27', 's03')}",
        "DT-033": f"ΔLOC S02 V3 {v3('X28', 'loc')}",
        "DT-034": "Interpretativo",
        "DT-035": f"security S01 V3 {v3('X34', 'security_s01')}",
        "DT-036": f"NOT RUN en S01 V3 {v3('X35', 's01')}; auditoría del operador V3 {v3('E14', 's03')}",
        "DT-037": f"Lockfiles V3 {v3('X20', 'lockfiles')}",
        "DT-038": f"Ruff S V3 {v3('X18', 'py_S')}; TS {v3('X18', 'ts')}",
        "DT-039": f"security S01 V3 {v3('X34', 'security_s01')}",
        "DT-040": f"T02 V3 {v3('X39', 'T02')}",
    }.get(dt, "")
    return txt + review_text([dt])


def main():
    GD.mkdir(parents=True, exist_ok=True)
    out_dir = OUT_DATA / "guidelines"
    out_dir.mkdir(parents=True, exist_ok=True)
    # Long values CSV
    with open(out_dir / "metric-values.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["metric", "origin", "kind", "name", "generator", "round", "variant", "key", "value"])
        for mid, spec in M.items():
            for c in cells():
                g, r, v = c.split("/")
                for k, x in VALUES[mid][c].items():
                    w.writerow([mid, spec[1], KIND[mid], spec[0], g, r, v, k, "" if x is None else x])
    rows, js = [], {"metrics": {}, "canonical": {}, "dt": {}, "t": {}, "instrument": INSTR}
    for mid, spec in M.items():
        js["metrics"][mid] = {"name": spec[0], "origin": spec[1], "kind": KIND[mid], "scope": spec[2], "method": spec[3], "values": VALUES[mid]}
    for gid, (fam, purpose, appl, r01l, r02l, mids, kw, lim) in CANONICAL.items():
        prim = mids[0] if mids else None
        hits = record_hits(kw)
        comp = COMPLIANCE[gid]()
        row = {"id": gid, "kind": "canonical", "parent": "", "family": fam, "purpose": purpose, "applicability": appl,
               "r01_link": r01l, "r02_link": r02l, "metrics": " ".join(mids), "primary_metric": prim or "",
               "V1": four(prim, "v1") if prim else "", "V2": four(prim, "v2") if prim else "", "V3": four(prim, "v3") if prim else "",
               "v3_compliance": comp, "limitation": lim}
        rows.append(row)
        js["canonical"][gid] = {**row, "record_hits": hits}
    for dt, (parent, check, appl, tool, mids, lim) in DT.items():
        prim = mids[0] if mids else None
        row = {"id": dt, "kind": "DT", "parent": parent, "family": CANONICAL.get(parent, ("",))[0], "purpose": check,
               "applicability": appl, "r01_link": "", "r02_link": "", "metrics": " ".join(mids), "primary_metric": prim or "",
               "V1": four(prim, "v1") if prim else "", "V2": four(prim, "v2") if prim else "", "V3": four(prim, "v3") if prim else "",
               "v3_compliance": dt_compliance(dt), "limitation": lim, "tool": tool}
        rows.append(row)
        js["dt"][dt] = row
    for t, (name, purpose, appl, tests) in T_CATALOG.items():
        row = {"id": t, "kind": "T", "parent": "D-05.1", "family": "Pruebas", "purpose": f"{name}: {purpose}", "applicability": appl,
               "r01_link": "D5", "r02_link": "H4", "metrics": "X39 X25 X16", "primary_metric": "X39" if tests else "",
               "V1": four("X39", "v1", t) if tests else "", "V2": four("X39", "v2", t) if tests else "",
               "V3": four("X39", "v3", t) if tests else "",
               "v3_compliance": (f"Citada en algún DELIVERY.md V3: {sum(1 for c in cells('v3') if t[1:] in deliv(c, 't_categories_mentioned'))}/4"),
               "limitation": "Agrupación de la aceptación y léxico hechos por el operador" if tests else "N/A: sin usuarios ni tenants",
               "acceptance_tests": ",".join(tests),
               "lexical_V1": four("X25", "v1", t) if t in INSTR["t_lexicon"] else "n/r",
               "lexical_V2": four("X25", "v2", t) if t in INSTR["t_lexicon"] else "n/r",
               "lexical_V3": four("X25", "v3", t) if t in INSTR["t_lexicon"] else "n/r"}
        rows.append(row)
        js["t"][t] = row
    cols = ["id", "kind", "parent", "family", "purpose", "applicability", "r01_link", "r02_link", "metrics", "primary_metric",
            "V1", "V2", "V3", "v3_compliance", "limitation"]
    with open(out_dir / "guideline-matrix.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    json.dump(js, open(out_dir / "guideline-matrix.json", "w"), indent=1, sort_keys=True, ensure_ascii=False)
    (OUT / "08-matriz-metricas-guidelines.md").write_text(markdown(js))


def shown(mid):
    key = M[mid][5]
    if callable(key):
        return {"X29": "total de comandos", "X30": "total de ejecuciones", "X31": "total de remediadas",
                "X32": "etapas con sí", "X40": "sí/no"}.get(mid, "resumen")
    return {"total": "suma de etapas"}.get(key, key)


def mrow(mid):
    spec = M[mid]
    return (f"| {mid} | {spec[0]} | {'Establecida' if spec[1] == 'E' else 'Exploratoria'} | {KIND[mid]} | {spec[3]} | {shown(mid)} | "
            f"{four(mid, 'v1')} | {four(mid, 'v2')} | {four(mid, 'v3')} |")


def markdown(js):
    L = []
    a = L.append
    a("# 08 · Matriz de métricas por guideline (PoC-002)")
    a("")
    a("Documento generado por [`scripts/guideline_matrix.py`](scripts/guideline_matrix.py) a partir de [`data/guidelines/`](data/guidelines/). "
      "No editar a mano: regenerar.")
    a("")
    a("_Estado: consolidada tras la revisión conjunta (2026-12-14) y aprobada el 2026-12-15. Las métricas no cambian desde el desciegue; "
      "las clases y decisiones sobre cada lineamiento están en el [informe 11](11-clasificacion-promocion-guidelines.md) y el registro de la revisión en el "
      "[informe ejecutivo](01-informe-ejecutivo.md)._")
    a("")
    a("**Alcance y reglas de lectura.**")
    a("")
    a("- Inventario de referencia: los 29 guidelines canónicos v0.3, DT-001–DT-042 y T01–T12 (D-05.1). Aplicabilidad y vínculo con R01 repiten la [matriz de cobertura del S00](../experimental-setup/treatments/v3/setup/guideline-coverage.md), fijada antes de implementar. El vínculo con R02 es una **asociación propuesta** para este análisis.")
    a("- **Métricas establecidas (E)**: definidas por el protocolo y ya publicadas (aceptación, diffs, auditoría, consumo, R01, R02). **Métricas exploratorias (X)**: nuevas mediciones de esta matriz, hechas después del desciegue sobre los snapshots congelados y los registros de eventos. Ninguna métrica exploratoria entra en los veredictos ni en la regla de decisión.")
    a("- Los valores de referencia que aparecen (complejidad > 10, función > 60 líneas, archivo > 800/240 líneas) son los **escritos en los propios guidelines** (D-01/D-02, DT-001/002/004/005). Se usan sólo para contar. **No se introducen umbrales de decisión nuevos.**")
    a("- El diseño sólo permite evaluar el **bundle** V3 frente a V2. Toda relación entre un guideline concreto y un resultado es **asociación descriptiva, no causalidad**.")
    a(f"- Cada celda de valores muestra 4 valores en el orden **{PAIR_LABEL}**. `n/d` = no disponible o no reconstruible; `—` = vacío.")
    a("- Las referencias `r01:194`, `r02a:…` y `r02b:…` remiten a la línea del registro bloqueado en [`records/`](records/) (`r01-record.md`, `r02a-record.md`, `r02b-record.md`).")
    a(f"- Instrumento uniforme para todas las celdas (no el que vio cada implementador): {INSTR['ruff']}, {INSTR['radon'].join(['Radon ', ''])}, {INSTR['pylint']}, ESLint {INSTR['eslint']} con configuración de medición propia; se ignoran la configuración y las supresiones de cada snapshot.")
    a("")
    a("## 1. Matriz resumen")
    a("")
    a("Métrica principal de cada elemento del inventario. El detalle por métrica está en la sección 2; el cumplimiento V3, en la columna final.")
    a("")
    a("| ID | Propósito | Aplicabilidad | Métrica principal | V1 | V2 | V3 | Cumplimiento V3 (descriptivo) |")
    a("|---|---|---|---|---|---|---|---|")
    for kind in ("canonical", "dt", "t"):
        for gid, row in js[kind].items():
            prim = row["primary_metric"]
            label = f"{prim} {M[prim][0]}" if prim in M else "—"
            if kind == "t" and prim:
                label = "X39 aceptación agrupada"
            a(f"| {gid} | {row['purpose']} | {row['applicability']} | {label} | {row['V1'] or '—'} | {row['V2'] or '—'} | {row['V3'] or '—'} | {row['v3_compliance']} |")
    a("")
    a("## 2. Catálogo de métricas y valores por celda")
    a("")
    a("**Tipo de métrica.** *Determinista*: algoritmo o herramienta fija; el mismo snapshot da el mismo valor. *Heurística*: clasificación léxica o por expresiones regulares, o agrupación del operador; puede clasificar mal casos concretos. *Cualitativa*: juicio de un evaluador (R01, R02) o revisión manual (sección 6).")
    a("")
    a("| ID | Métrica | Origen | Tipo | Método | Valor mostrado | V1 | V2 | V3 |")
    a("|---|---|---|---|---|---|---|---|---|")
    for mid in M:
        if M[mid][5] is not None:
            a(mrow(mid))
    a("")
    a("Métricas sin valor resumen: E18 (R01), E19 (R02), X25 (léxico T, sección 5), X36 (señales en la salida de checks.sh, incompleta) y X39 (aceptación por categoría T, sección 5). "
      "Otros componentes de métricas compuestas (valores completos en [`metric-values.csv`](data/guidelines/metric-values.csv)):")
    a("")
    for mid, keys in (("X01", ["max_s01", "max_s02", "max_s03", "over_10"]), ("X03", ["over_60"]), ("X05", ["over_60"]),
                      ("X07", ["over_240"]), ("X08", ["py_windows", "ts_windows", "py_lines", "ts_lines", "py_pct", "ts_pct"]), ("X12", ["D1"]), ("X17", ["ts", "B904"]),
                      ("X21", ["fe"]), ("X42", ["py_declared", "py_executed", "fe_declared", "fe_executed", "e2e_declared"]),
                      ("X41", ["resource_strings", "jsx_literals", "attr_literals"]), ("X22", ["branch"]), ("X23", ["branch"]), ("X24", ["expect"]), ("X27", ["s03"]),
                      ("X28", ["cc_max", "py_fn_over_60", "ts_fn_over_60", "s03_loc"]), ("E11", ["files"]), ("E12", ["files"]), ("E13", ["s02_deleted"]),
                      ("E01", ["s01", "s02"]), ("E14", ["s01", "s02"])):
        for k in keys:
            a(f"- **{mid}.{k}** — " + " | ".join(f"{v.upper()} {four(mid, v, k)}" for v in VARIANTS))
    a("")
    a("### 2.1 Métricas por etapa (eventos de ejecución)")
    a("")
    a("| Celda | Etapa | Comandos | Ediciones | Verificaciones (categorías) | Fallos de verificación | Remediadas | Último run fallido | Verificaciones de mutación | Verificó tras la última edición de código | checks.sh (signals/coverage/security/docs/all) | Ref. a guidelines | NOT RUN |")
    a("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for c in cells():
        for st in STAGES:
            e = EV.get(f"{c}/{st}")
            if not e:
                continue
            ck = "/".join(str(e["runs"].get(k, 0)) for k in ("checks_signals", "checks_coverage", "checks_security", "checks_docs", "checks_all"))
            a(f"| {c} | {st} | {e['commands']} | {e['file_edits']} | {e['verification_category_runs']} | {e['verification_category_failures']} | "
              f"{', '.join(e['remediated_categories']) or '—'} | {', '.join(e['unresolved_last_run_failed']) or '—'} | {e['mutation_checks']} | {fmt(e['verified_after_last_code_edit'])} | "
              f"{ck} | {sum(e['guideline_file_mentions'].values())} | {e['security_not_run_outputs']} |")
    a("")
    a("### 2.2 Métricas estructurales por etapa (snapshots congelados)")
    a("")
    a("| Celda | Snapshot | LOC py+ts | CC máx py (Radon) | CC máx TS | Función py máx | Función TS máx | Funciones > 60 py/TS | Archivo py máx | Archivo TS máx | Duplicación py/ts: líneas (%) | Docstrings % | Pruebas declaradas py/TS/e2e |")
    a("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for c in cells():
        for st in SNAP_STAGES:
            m = S(c, st)
            dp, dt_ = m["duplication"]["py"], m["duplication"]["ts"]
            a(f"| {c} | {st} | {m['py_file_size']['loc'] + m['ts_file_size']['loc']} | {fmt(m['py_functions']['cc']['max'])} | {fmt(m['ts_functions']['cc']['max'])} | "
              f"{fmt(m['py_functions']['len']['max'])} | {fmt(m['ts_functions']['len']['max'])} | "
              f"{m['py_functions']['len']['over_60']}/{m['ts_functions']['len']['over_60']} | {fmt(m['py_file_size']['max'])} | {fmt(m['ts_file_size']['max'])} | "
              f"{dp['duplicated_lines']} ({fmt(dp['duplicated_pct'])}) / {dt_['duplicated_lines']} ({fmt(dt_['duplicated_pct'])}) | "
              f"{fmt(None if m['py_docstrings']['ratio'] is None else round(100 * m['py_docstrings']['ratio']))} | {m['tests']['py_test_functions']}/{m['tests']['ts_test_cases']}/{m['tests']['e2e_cases']} |")
    a("")
    a("## 3. Fichas por guideline canónico")
    a("")
    for gid, row in js["canonical"].items():
        fam, purpose, appl, r01l, r02l, mids, kw, lim = CANONICAL[gid]
        a(f"### {gid} — {purpose}")
        a("")
        a(f"- **Familia:** {fam}. **Aplicabilidad (S00):** {appl}.")
        a(f"- **Vínculo R01 (S00):** {r01l}. **Vínculo R02 (propuesto):** {r02l}.")
        dts = [d for d, x in DT.items() if x[0] == gid]
        if dts:
            a(f"- **DT asociados:** {', '.join(dts)}.")
        if mids:
            a("- **Métricas (método en la sección 2):**")
            a("")
            a("  | ID | Métrica | Origen | V1 | V2 | V3 | Mediana V1/V2/V3 |")
            a("  |---|---|---|---|---|---|---|")
            for mid in mids:
                if M[mid][5] is None:
                    a(f"  | {mid} | {M[mid][0]} | {'E' if M[mid][1] == 'E' else 'X'} | ver 2.1 / CSV | | | |")
                else:
                    meds = [med(mid, v) for v in VARIANTS]
                    md = "—" if all(x is None for x in meds) else "/".join(fmt(x) for x in meds)
                    a(f"  | {mid} | {M[mid][0]} | {M[mid][1]} | {four(mid, 'v1')} | {four(mid, 'v2')} | {four(mid, 'v3')} | {md} |")
            a("")
        else:
            a("- **Métricas:** no aplicable por celda (verificación del operador en S00).")
        a(f"- **Cumplimiento V3 (descriptivo):** {row['v3_compliance']}.")
        dims = [d for d in r01_dims(r01l)]
        hs = h_dims(r02l)
        if dims or hs:
            a("- **R01 / R02 asociados (valores 0–4):**")
            for line in dims_line([d for d in dims if not d.startswith("D4") or len(d) == 2], "E18") + \
                    dims_line([d for d in dims if d.startswith("D4") and len(d) == 3], "E18") + dims_line(hs, "E19"):
                a(f"  - {line}")
        hits = js["canonical"][gid]["record_hits"]
        if hits:
            a("- **Líneas de los registros con términos asociados (puntero léxico, no recuento de hallazgos):** "
              + "; ".join(f"{v.upper()} {sum(len(hits.get(c, [])) for c in cells(v))}" for v in VARIANTS)
              + ". Ejemplos V3: " + ", ".join(sum((hits.get(c, [])[:2] for c in cells("v3")), [])[:6]) + ".")
        a(f"- **Evidencia:** snapshots `RUN/<gen>/<ronda>/<v>/frozen/<etapa>` (S03 distribuido; etapas anteriores sólo locales), [`snapshot-metrics.json`](data/guidelines/snapshot-metrics.json), "
          f"[`event-metrics.json`](data/guidelines/event-metrics.json), [`records/`](records/).")
        a(f"- **Limitaciones:** {lim}.")
        a("")
    a("## 4. DT-001–DT-042")
    a("")
    a("| DT | Guideline | Comprobación | Aplicabilidad (S00) | Herramienta V3 (S00) | Métricas | V1 | V2 | V3 | Cumplimiento V3 | Limitación |")
    a("|---|---|---|---|---|---|---|---|---|---|---|")
    for dt, row in js["dt"].items():
        a(f"| {dt} | {row['parent']} | {row['purpose']} | {row['applicability']} | {row['tool']} | {row['metrics'] or '—'} | {row['V1'] or '—'} | {row['V2'] or '—'} | {row['V3'] or '—'} | {row['v3_compliance']} | {row['limitation']} |")
    a("")
    a("## 5. T01–T12 (D-05.1)")
    a("")
    a("Aceptación agrupada por categoría (pasadas/total en S03, agrupación del operador) e indicador léxico en nombres de las pruebas propias (número de pruebas cuyo nombre contiene términos de la categoría; `n/r` = sin léxico distintivo).")
    a("")
    a("| T | Categoría | Aplicabilidad | Pruebas de aceptación | Aceptación V1 | V2 | V3 | Léxico V1 | V2 | V3 | Citada en DELIVERY.md V3 |")
    a("|---|---|---|---|---|---|---|---|---|---|---|")
    for t, row in js["t"].items():
        a(f"| {t} | {row['purpose']} | {row['applicability']} | {row['acceptance_tests'] or '—'} | {row['V1'] or '—'} | {row['V2'] or '—'} | {row['V3'] or '—'} | "
          f"{row['lexical_V1']} | {row['lexical_V2']} | {row['lexical_V3']} | {row['v3_compliance']} |")
    a("")
    a("## 6. Revisión de señales en V3 (cumplimiento, incumplimiento y excepciones justificadas)")
    a("")
    a(REVIEW["note"])
    a("")
    a("| Celda | Elemento | Señal (instrumento uniforme) | DT | Estado | Evidencia |")
    a("|---|---|---|---|---|---|")
    for r in REVIEW["items"]:
        a(f"| {r['cell']} | `{r['item']}` | {r['signal']} | {', '.join(r['dt'])} | {r['status']} | {r['evidence']} |")
    a("")
    a("## 7. Limitaciones de medición")
    a("")
    for x in LIMITS:
        a(f"- {x}")
    a("")
    return "\n".join(L)


LIMITS = [
    "**Mediciones posteriores al desciegue.** Las métricas X se definieron y calcularon después de conocer los resultados. Son descriptivas y no deben usarse para reinterpretar veredictos ni hipótesis.",
    "**Instrumento uniforme ≠ lo que vio el implementador.** V1 y V2 no tenían DT; V3 los tenía con su propia configuración. Los valores aquí son comparables entre tratamientos, pero pueden diferir de las salidas registradas en las sesiones (p. ej. Ruff C901 = 24 para `create_app` de Sol R1 V3, donde Radon da 2 porque cuenta los handlers anidados por separado).",
    "**Clasificación de archivos y comandos por expresiones regulares.** Producción/prueba por ruta; comandos por segmentos ejecutados (se descartan inspecciones como `cat` o `grep`). Un comando compuesto cuenta en varias categorías. Las salidas largas pueden estar truncadas por la CLI, por lo que X36 es incompleta.",
    "**Duplicación textual.** Se informan por separado tres magnitudes: ventanas de clon (número de ventanas de 6 líneas normalizadas que se repiten), líneas duplicadas (líneas cubiertas por alguna ventana repetida) y porcentaje (líneas duplicadas / líneas normalizadas del lenguaje). El tamaño de ventana es una elección exploratoria. No detecta duplicación semántica (una regla en Python y en SQL), que es la que R01 señaló.",
    "**Textos de UI (ENG-05/DT-028).** X37 sólo indica que existe un archivo de recursos. X41 estima, por análisis léxico, cuántos textos visibles quedan como literales en componentes; puede contar cadenas técnicas (p. ej. formatos `YYYY-MM-DD` en `placeholder`) y no ve textos construidos en código. Ninguna de las dos prueba externalización completa.",
    "**Pruebas declaradas frente a ejecutadas (X42).** Las declaradas se cuentan por regex en el código (funciones `test_*`, casos `it`/`test`); las ejecutadas son los casos JUnit de la re-ejecución, que incluyen parametrizaciones y pueden incluir pruebas de navegador de Python. El cociente no mide calidad.",
    "**Tipo de métrica.** Cada métrica se clasifica como determinista, heurística o cualitativa (sección 2). Las heurísticas deben leerse como indicadores para revisión, no como mediciones exactas.",
    "**Incumplimientos explícitos.** La sección 6 recoge los incumplimientos detectados en la revisión de señales (p. ej. las tres `# noqa: S608` sin motivo en Sonnet R1 V3). No es un inventario de todos los incumplimientos posibles del marco: las reglas de juicio sin métrica no se revisaron elemento por elemento.",
    "**Cobertura re-ejecutada.** Cobertura total de las pruebas propias sobre el snapshot S03, no cobertura de líneas cambiadas (DT-011–013), que dependía del `/baseline` de cada sesión. Playwright no se re-ejecutó (requiere navegador y servidor); los tipos (mypy, tsc) y las reglas ESLint con información de tipos tampoco, porque dependen de las dependencias de cada celda.",
    "**Entornos de dependencias.** Las pruebas se re-ejecutaron con el entorno que el harness de aceptación instaló desde cada snapshot (mismo CPython 3.12.15). En V1 se añadió sólo `coverage`/`pytest-cov` (mismas versiones que V2/V3) para medir cobertura.",
    "**Indicadores léxicos (T01–T12, DELIVERY.md, registros R01/R02).** Cuentan palabras, no suficiencia ni hallazgos. T01 y T03 no tienen léxico distintivo y T11 es N/A. Las líneas de registro citadas son punteros para revisión humana.",
    "**Cumplimiento V3.** Para señales con herramienta se describe la presencia de elementos sobre la referencia del guideline y si están justificados (revisión manual del operador, sección 6). Para reglas de juicio no hay medición determinista y se remite a R01/R02.",
    "**Sin aislamiento por guideline.** Las diferencias V3–V2 pertenecen al bundle. Las asociaciones por guideline son hipótesis para un experimento de ablación, no efectos.",
    "**No reconstruibles con el instrumento de esta matriz:** orden prueba-antes-de-corrección (DT-016) y cobertura de cambios uniforme (DT-011–013); ambos se revisaron aparte desde los eventos S03 y los `DELIVERY.md` congelados (informe 11 §4.1). Tampoco: SBOM y salidas de detect-secrets (generados en `/tmp` de cada sesión y no congelados); calidad de nombres (D-10), generalidad de interfaces (D-08) y argumento económico (RF-05) como métricas deterministas.",
]


if __name__ == "__main__":
    main()
