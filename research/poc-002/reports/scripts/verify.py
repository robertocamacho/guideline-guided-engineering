"""Reconstruct and check the PoC-002 evidence and derived results (Python 3.10+)."""
import hashlib, json, os, re, subprocess, sys, tempfile
import xml.etree.ElementTree as ET
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
REP = HERE.parent
EXP = REP.parent
sys.path.insert(0, str(EXP / "methodology/evaluation"))
from d4 import aggregate  # noqa: E402
sys.path.insert(0, str(HERE))
from english import FIGURES, GENERATED, NAMES, NUM, note, number, target  # noqa: E402

sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
if len(sys.argv) != 1:
    sys.exit("usage: verify.py")
fails, passed = [], {"repo": 0, "derived": 0}
def check(ok, label):
    print(("PASS " if ok else "FAIL ") + label)
    if ok:
        passed[re.match(r"\[(\w+)\]", label).group(1)] += 1
    if not ok:
        fails.append(label)

# 1. locked records
locks = {l["evaluation"]: l for l in json.loads((REP / "data/locks.json").read_text())}
for k in ("r01", "r02a", "r02b"):
    check(sha(REP / f"records/{k}-record.md") == locks[k]["published_sha256"] and (locks[k]["redacted"] == (locks[k]["sha256"] != locks[k]["published_sha256"])), f"[repo] {k} distribution digest matches lock descriptor ({locks[k]['sha256'][:12]}…, {locks[k]['locked_utc']})")

# 2. evidence manifest
man = json.loads((REP / "data/evidence-manifest.json").read_text())
bad = [m["path"] for m in man if sha(REP / m["path"]) != m["sha256"] or (not m["transformed"] and m["sha256"] != m["pre_distribution_sha256"])]
check(not bad, f"[repo] evidence manifest: {len(man)} files ({sum(m['transformed'] for m in man)} transformed) hash-consistent" + (f"; bad: {bad[:3]}" if bad else ""))

# 3. rebuild into a temporary folder and compare
with tempfile.TemporaryDirectory() as tmp:
    env = dict(os.environ, POC002_OUT=tmp)
    for st in ("objective", "consolidate", "compare", "matrix_md", "figures", "guideline_matrix", "economics", "english"):
        r = subprocess.run([sys.executable, "-B", "-I", str(HERE / f"{st}.py")], env=env, capture_output=True, text=True)
        if r.returncode:
            print(r.stdout + r.stderr, file=sys.stderr)
            sys.exit(r.returncode)
        check(r.returncode == 0, f"[repo] rebuild step {st}.py")
    for f in ("objective", "consolidated", "compare"):
        check(json.loads((Path(tmp) / f"data/{f}.json").read_text()) == json.loads((REP / f"data/{f}.json").read_text()), f"[repo] data/{f}.json reproduced")
    check((Path(tmp) / "03-matriz-consolidada.csv").read_bytes() == (REP / "03-matriz-consolidada.csv").read_bytes(), "[repo] 03-matriz-consolidada.csv reproduced")
    check((Path(tmp) / "03-matriz-consolidada.md").read_bytes() == (REP / "03-matriz-consolidada.md").read_bytes(), "[repo] 03-matriz-consolidada.md reproduced")
    for f in sorted((REP / "figures").glob("*.svg")):
        check((Path(tmp) / "figures" / f.name).read_bytes() == f.read_bytes(), f"[repo] figures/{f.name} reproduced")
    for f in ("08-matriz-metricas-guidelines.md", "data/guidelines/guideline-matrix.json", "data/guidelines/guideline-matrix.csv",
              "data/guidelines/metric-values.csv", "data/economics/balance.json", "data/economics/balance.csv"):
        check((Path(tmp) / f).read_bytes() == (REP / f).read_bytes(), f"[repo] {f} reproduced")
    for f in [f"en/{NAMES[g]}" for g in GENERATED] + [f"en/figures/{g}" for g in FIGURES.values()]:
        check((Path(tmp) / f).read_bytes() == (REP / f).read_bytes(), f"[repo] {f} reproduced from the Spanish version")

# 3b. per-guideline inventory and exploratory inputs: coverage only (values need the local run directory)
gm = json.loads((REP / "data/guidelines/guideline-matrix.json").read_text())
check((len(gm["canonical"]), len(gm["dt"]), len(gm["t"])) == (29, 42, 12), "[repo] guideline inventory: 29 canonical, DT-001-DT-042, T01-T12")
sm = json.loads((REP / "data/guidelines/snapshot-metrics.json").read_text())["snapshots"]
em = json.loads((REP / "data/guidelines/event-metrics.json").read_text())["stages"]
ot = json.loads((REP / "data/guidelines/own-tests.json").read_text())
ut = json.loads((REP / "data/guidelines/ui-text.json").read_text())["cells"]
check(len(sm) == 48 and len(em) == 36 and len(ot) == 12 and len(ut) == 12,
      f"[derived] exploratory inputs: {len(sm)} snapshots, {len(em)} stages, {len(ot)} own-test runs, {len(ut)} UI-text cells")
check(all(gm["metrics"][m]["origin"] in ("E", "X") for m in gm["metrics"]), "[repo] every metric is marked established (E) or exploratory (X)")
check(all(gm["metrics"][m].get("kind") in ("determinista", "heurística", "cualitativa") for m in gm["metrics"]),
      "[repo] every metric is classed as deterministic, heuristic or qualitative")
ou = json.loads((REP / "data/economics/operator-usage.json").read_text())
check(len(ou["phases"]) == 10 and ou["r01_reviews"]["reviews"] == 12 and all(p["model_calls"] > 0 for p in ou["phases"].values()),
      f"[derived] operator usage: {len(ou['phases'])} session phases, {ou['r01_reviews']['reviews']} R01 reviews, checkpoint {ou['checkpoint_utc']}")
vs = json.loads((REP / "data/guidelines/visual-style.json").read_text())
check(len(vs["snapshots"]) == 36, f"[derived] visual style: {len(vs['snapshots'])} snapshots (S01-S03 of 12 cells)")
sys.path.insert(0, str(HERE))
from guideline_visual import spearman  # noqa: E402
REPORTED_VIS = {("sol", "css_rules"): -0.96, ("sol", "colors"): -0.96, ("sonnet", "css_rules"): -0.55, ("sonnet", "colors"): -0.73}
vis_ok = all(spearman([int(v[1]) for r in ("r1", "r2") for v in ("v1", "v2", "v3")],
                      [vs["snapshots"][f"{g}/{r}/{v}/s03"][k] for r in ("r1", "r2") for v in ("v1", "v2", "v3")]) == rho
             == vs["rank_correlation_s03"][g][k] for (g, k), rho in REPORTED_VIS.items())
check(vis_ok, "[derived] visual style rank correlations (report 05 §8) recomputed from visual-style.json")

# 3c. report 11: every guideline classified exactly once, with a valid class, and the summary counts match the rows
r11 = (REP / "11-clasificacion-promocion-guidelines.md").read_text()
CLASSES = ("P", "P-C", "P-A", "R", "X", "N/A")
rows = {}
for line in r11.splitlines():
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cells) > 3 and re.fullmatch(r"(D|ENG|RF|SEC)-\d\d|DT-\d{3}|T\d\d", cells[0]):
        cls = [m for c in cells[1:] for m in re.findall(r"^\*\*(P-C|P-A|N/A|P|R|X)\*\*$", c)]
        rows.setdefault(cells[0], []).append(cls[0] if len(cls) == 1 else None)
expected = {"canonical": set(gm["canonical"]), "dt": set(gm["dt"]), "t": set(gm["t"])}
all_ids = set().union(*expected.values())
check(set(rows) == all_ids and all(len(v) == 1 and v[0] in CLASSES for v in rows.values()),
      f"[repo] report 11 classifies {len(rows)} of {len(all_ids)} guideline IDs exactly once with a valid class")
summary = {m.group(1): [int(x) for x in m.groups()[1:]]
           for m in re.finditer(r"^\| (P|P-C|P-A|R|X|N/A) \| (\d+) \| (\d+) \| (\d+) \|", r11, re.M)}
counted = {c: [sum(1 for i in expected[f] if rows.get(i, [None])[0] == c) for f in ("canonical", "dt", "t")] for c in CLASSES}
check(summary == counted, f"[repo] report 11 summary counts match the classified rows: {counted}")

# 3d. GGE v1.0 (specs/v1.0, approved on 2026-12-15): statuses follow the report 11 classes.
V1 = EXP.parent.parent / "guidelines"
check(V1.is_dir(), "[repo] GGE v1.0 is present in guidelines")
if V1.is_dir():
    DT_STATUS = {"P": "Normative", "P-C": "Normative (corrected)", "P-A": "Normative (adjustment pending validation)",
                 "R": "Experimental", "N/A": "Experimental (not exercised in PoC-002)"}
    X_STATUS = {"DT-003": "Normative (substituted: absorbs DT-033)", "DT-010": "Normative (corrected)",
                "DT-033": "Retired (merged into DT-003)"}
    cand_dt = {m.group(1): m.group(2).strip() for m in re.finditer(
        r"^\| (DT-\d{3}) · .*\| ([^|]+) \|$", (V1 / "deterministic-tooling-guidelines.md").read_text(), re.M)}
    want = {i: X_STATUS[i] if rows[i][0] == "X" else DT_STATUS[rows[i][0]] for i in expected["dt"]}
    check(cand_dt == want, f"[repo] GGE v1.0: the 42 DT statuses follow the report 11 classes ({len(cand_dt)} rows)")
    canon = (V1 / "engineering-guidelines.md").read_text()
    notes = {k: canon.count(f"> **v1.0 status: {k}.**") for k in
             ("Experimental (non-normative)", "Normative (corrected)", "Normative (adjustment pending validation)")}
    check(notes == {"Experimental (non-normative)": counted["R"][0] + counted["N/A"][0], "Normative (corrected)": counted["P-C"][0],
                    "Normative (adjustment pending validation)": counted["P-A"][0] + 1},
          f"[repo] GGE v1.0: canonical status notes match report 11 (R/N/A, P-C, P-A + sections 0.3-0.4): {notes}")
    # DT-013: recorded validation of the corrected critical coverage measurement (report 11 §4.1). It reads the recorded result;
    # research/validation/dt-013-critical-coverage/validate.py repeats it.
    dt13 = json.loads((EXP / "validation/dt-013-critical-coverage/results.json").read_text())
    setup_loop = (EXP / "experimental-setup/treatments/v3/setup/configuration/stack/quality/checks.sh").read_text()
    check(dt13["passed"] and dt13["frozen_defect_reproduced"] and all(dt13["corrected"]["criteria"].values())
          and dt13["frozen_loop"] in setup_loop,
          f"[repo] DT-013 validation: the recorded result meets the {len(dt13['corrected']['criteria'])} criteria and reproduces the "
          f"defect of the frozen setup in {dt13['frozen']['orders']} path orders")

# 3e. report 12: S00 estimate within the preparation session, and implementation consumption by layer
sa = json.loads((REP / "data/economics/s00-attribution.json").read_text())
prep = ou["phases"]["prep_s00_preflight"]
est = sa["s00_estimate"]
check(sa["model_calls"] == prep["model_calls"] and sa["session_processed_tokens"] == prep["processed_tokens"]
      and sa["session_usd"] == prep["usd"] and sum(v["calls"] for v in sa["by_evidence"].values()) == prep["model_calls"]
      and sum(v["processed_tokens"] for v in sa["by_evidence"].values()) == prep["processed_tokens"],
      f"[derived] S00 attribution covers the preparation session: {sa['model_calls']} calls, {sa['session_processed_tokens']} tokens")
check(all(est["lower_bound"]["processed_tokens"] <= est[k]["processed_tokens"] <= est["upper_bound"]["processed_tokens"]
          for k in ("carry_forward", "proportional")), "[derived] S00 estimates lie within their bounds")
r12 = (REP / "12-lineamientos-deterministas.md").read_text()
fmt = lambda x: f"{x:.2f}".replace(".", ",")
s00_cited = all(f"| {fmt(est[k]['processed_tokens'] / 1e6)} | {fmt(est[k]['usd'])} |" in r12
                for k in ("carry_forward", "proportional", "lower_bound", "upper_bound"))
check(s00_cited, "[derived] report 12 §3 cites the four S00 estimates of s00-attribution.json")
rl = json.loads((REP / "data/economics/runtime-layers.json").read_text())
PAIRS = ("sol/r1", "sol/r2", "sonnet/r1", "sonnet/r2")
check(len(rl["cells"]) == 8 and set(rl["summary"]) == set(PAIRS), f"[derived] runtime layers: {len(rl['cells'])} V2/V3 cells")
d6 = {p: float(json.loads((REP / f"data/usage/usage-cell-{p.replace('/', '-')}.json").read_text())["d6"]["v3"]["ratio"]) for p in PAIRS}
check(sorted(PAIRS, key=d6.get) == sorted(PAIRS, key=lambda p: rl["summary"][p]["context_ratio_v3_v2"]),
      "[derived] runtime layers: the estimated V3/V2 context ratio keeps the order of D6 (report 12 §4)")
LAYER_ROW = {"card": "Tarjeta", "guideline_reads": "Lectura de guidelines", "dt_tooling": "Herramientas DT",
             "verification": "Verificación convencional", "other": "Resto"}
tab = r12.split("**Reparto del aumento", 1)[1].split("**Resultados", 1)[0]
rows12 = {m.group(1): [int(x) for x in m.groups()[1:]] for m in re.finditer(r"^\| ([^|*]+?) \| (-?\d+) \| (-?\d+) \| (-?\d+) \| (-?\d+) \|$", tab.replace("−", "-"), re.M)}
check(all(rows12.get(name) == [rl["summary"][p]["delta_share_pct"][k] for p in PAIRS] for k, name in LAYER_ROW.items()),
      "[derived] report 12 §4 layer shares of the V3 - V2 increase equal runtime-layers.json")

# 3f. Public external-analysis evidence and fingerprints of the withheld exports.
EXT = REP / "data/external"
em = json.loads((EXT / "export-manifest.json").read_text())
withheld_exports = {
    name: row for group in ("sonarcloud", "snyk") for name, row in em[group]["withheld_files"].items()
}
check(
    len(withheld_exports) == 14
    and all(not (EXT / name).exists()
            and all(re.fullmatch(r"[0-9a-f]{64}", row[key])
                    for key in ("archive_copy_sha256", "pre_distribution_sha256"))
            for name, row in withheld_exports.items()),
    "[repo] fourteen withheld external exports have valid fingerprints and are absent from the public tree",
)
raw_manifest = json.loads((EXT / "raw-manifest.json").read_text())
raw_dir = EXT / raw_manifest["path_base"]
raw_files = raw_manifest["files"]
included = {name: row for name, row in raw_files.items() if row["distribution"] == "included"}
withheld = {name: row for name, row in raw_files.items() if row["distribution"] == "withheld"}
check(
    set(included) | set(withheld) == set(raw_files)
    and set(included) == {p.relative_to(raw_dir).as_posix() for p in raw_dir.rglob("*") if p.is_file()}
    and all(sha(raw_dir / name) == row["distributed_sha256"] == row["original_sha256"]
            for name, row in included.items())
    and all(row["reason"] and "distributed_sha256" not in row
            and all(re.fullmatch(r"[0-9a-f]{64}", row[key])
                    for key in ("original_sha256", "archive_copy_sha256"))
            for row in withheld.values()),
    f"[repo] Snyk artifact manifest: {len(included)} identical inputs/statuses and {len(withheld)} withheld scanner outputs",
)
print("SKIP [external] historical E1 and E2 recomputation requires withheld provider outputs")

# 3h. Approved technical conclusions: original verdicts preserved, DT reconciliation, DT-011/013/016 review, time
ORIGINAL_VERDICTS = {
    "H-01": "**Respaldada** (en este caso; margen mínimo)", "H-02": "**Respaldada**",
    "H-03": "**Respaldada** (4/4; R02 con reserva por descegado)", "H-04": "**No respaldada**",
    "H-04s": "Sol: **No respaldada**. Sonnet: **No determinable**", "H-05": "**No respaldada** (1/4)",
    "H-06": "**Inconclusa** (3/4 en R01; 4/4 en R02)",
    "H-07": "Dirección: **Respaldada**. Magnitud: **No determinable** por diseño",
    "H-08": "Dirección: **Respaldada**. Magnitud: **Inconclusa**",
    "H-09": "**Respaldada con reserva** (un evaluador; descegado residual 4/5)",
    "H-10": "Estimación: **No respaldada** según R02; R01 y R02 **discordantes**. Autonomía junior demostrada: **No determinable** (no medida)",
    "H-11": "Dificultad: **Inconclusa**. Efecto en el tiempo: **No determinable**",
    "H-12": "**Inconclusa** (producto equivalente; regresión en la cadena de suministro de desarrollo introducida por V3)",
    "H-13": "**No determinable** frente a un umbral (se informa como costo)",
    "H-14": "**Respaldada** en dirección; con discrepancias documentadas"}
h04 = {m.group(1): [c.strip() for c in m.group(0).strip().strip("|").split("|")]
       for m in re.finditer(r"^\| (H-\d\ds?) \|.*$", (REP / "04-hipotesis-y-veredictos.md").read_text(), re.M)}
check(set(h04) == set(ORIGINAL_VERDICTS) and all(len(c) == 6 and c[4] == ORIGINAL_VERDICTS[h] and c[5] for h, c in h04.items()),
      "[repo] report 04: the 15 original experimental verdicts are unchanged and each has a technical pronouncement")
cls = {i: rows[i][0] for i in expected["dt"]}
n = lambda *c: sum(1 for v in cls.values() if v in c)
RECON = {"Normativo": n("P"), "Normativo (corregido)": n("P-C") + 1, "Normativo (ajuste en validación)": n("P-A"),
         "Normativo (sustituido)": 1, "**Subtotal normativo**": n("P", "P-C", "P-A") + 2, "Experimental": n("R", "N/A"),
         "Retirado": 1, "**Total**": len(cls)}
recon = {m.group(1): int(m.group(2).strip("*")) for m in re.finditer(r"^\| (Normativo[^|]*?|\*\*Subtotal normativo\*\*|Experimental|Retirado|\*\*Total\*\*) \| (\**\d+\**) \|", r11, re.M)}
check(cls["DT-003"] == cls["DT-010"] == cls["DT-033"] == "X" and recon == RECON and RECON["**Subtotal normativo**"] == 33
      and n("P", "P-C", "P-A") == 31, f"[repo] report 11 §7: {n('P', 'P-C', 'P-A')} promoted DT reconcile with the 33 normative DT of GGE v1.0")
dr = json.loads((REP / "data/guidelines/dt011-dt016.json").read_text())
cov = dr["dt011_v3_changed_line_coverage"]
check(len(dr["dt016_s03_order"]) == 12 and len(cov) == 12 and all(c["matches_frozen_snapshot"] for c in cov.values()),
      "[derived] DT-011/DT-016 review: the JSON covers 12 S03 event logs and 12 frozen V3 DELIVERY.md files, recorded as matching their snapshots")
bv, cnt = dr["dt016_failing_test_before_fix_by_variant"], dr["dt011_status_counts"]
check(f"| **Total** | **{bv['v1']}/4** | **{bv['v2']}/4** | **{bv['v3']}/4** |" in r11 and f"{cnt['medida']} de 12 etapas" in r11
      and f"no calculable en {cnt['no calculable']} " in r11 and f"parcial en {cnt['parcial']}" in r11,
      f"[derived] report 11 §4.1 cites the DT-016 order by variant {bv} and the DT-011 stage counts {cnt}")
crit, c13, w13 = dr["dt013_v3_critical_coverage"], dr["dt013_status_counts"], dr["dt013_wrapper_multi_path"]
check(len(crit) == 12 and sum(c13.values()) == 12 and w13["multi_path_passes"] > 0
      and w13["multi_path_passes_measuring_at_most_one_file"] == w13["multi_path_passes"],
      f"[derived] DT-013 review: 12 V3 stages; {w13['multi_path_passes']} distinct critical-path passes with several paths, "
      f"each measured at most one file")
# the stage read per file: the ordinary pass of the same run lists every declared critical file, all above the 90 % target
one = crit["sonnet/r2/s01"]
listed = {f: pct for p in one["ordinary_passes"] if "python" in p["report"] for f, pct in p["measured"]}
scope = [f for p in one["wrapper_passes"] if "python" in p["report"] for f in p["declared"].split()]
check([k for k, c in crit.items() if c["status"] == "por archivo"] == ["sonnet/r2/s01"] and len(scope) == 6
      and all(listed.get(f, 0) >= 90 for f in scope),
      f"[derived] DT-013 sonnet/r2/s01: the ordinary pass lists the 6 declared critical files, lowest {min(listed[f] for f in scope)} %")
SETUP = EXP / "experimental-setup/treatments/v3/setup/configuration/stack"
check('for pattern in $CRITICAL_PATHS; do include+=(--include "$pattern"); done' in (SETUP / "quality/checks.sh").read_text()
      and '{ name = "diff-cover", specifier = "==12.0.0" }' in (SETUP / "uv.lock").read_text(),
      "[repo] frozen V3 setup: checks.sh passes each critical path as its own --include, with diff-cover pinned to 12.0.0")
check(f"específica en {c13['específica']} de 12 etapas, por inclusión en {c13['por inclusión']}, por archivo en "
      f"{c13['por archivo']} y sin medida en {c13['sin medida']}" in r11
      and f"{w13['multi_path_passes']} pasadas distintas con varias rutas ({w13['stages_with_multi_path_scope']} etapas)" in r11,
      f"[derived] report 11 §4.1 cites the DT-013 stage counts {c13} and the multi-path wrapper passes")
# The balanced design makes the ratio of score totals equal the ratio of means.
consolidated = json.loads((REP / "data/consolidated.json").read_text())
headlines = {
    "q90": "R01 engineering quality (/90, excluding D6)",
    "r01_100": "R01 total score (/100, including D6)",
    "r02_100": "R02 human assessment (/100)",
    "tokens": "Tokens",
    "usd": "Estimated cost",
    "sec": "Implementation time",
}
readme = (EXP.parent.parent / "README.md").read_text()
headline_changes = {}
for key in headlines:
    v2, v3 = (
        sum(Decimal(str(consolidated[f"{g}/{r}/{v}"][key])) for g in ("sol", "sonnet") for r in ("r1", "r2"))
        for v in ("v2", "v3")
    )
    headline_changes[key] = f"{(v3 / v2 - 1) * 100:+.1f}"
check(
    all(f"| {label} | {headline_changes[key]}% |" in readme for key, label in headlines.items()),
    f"[repo] the six README indicators equal the V3/V2 changes recomputed from consolidated.json: {headline_changes}",
)
pct = f"{headline_changes['sec']} %".replace(".", ",")
check(all(pct in (REP / f).read_text() for f in ("01-informe-ejecutivo.md", "04-hipotesis-y-veredictos.md")),
      f"[repo] aggregate V3/V2 implementation time {pct} cited in reports 01 and 04")

# 3i. English translation (en/): same documents, and line by line the same structure, figures, classes, verdicts and links
VERDICTS = {"Respaldada con reserva": "Supported with reservation", "No respaldada": "Not supported", "Respaldada": "Supported",
            "Inconclusa": "Inconclusive", "No determinable": "Not determinable"}
FULL_LINK = re.compile(r"\]\(([^)\s]+)\)")
SHAPE = lambda l: (re.match(r"\s*(#+ |- |> |\d+\. |```|\|)?", l).group(0), len(re.findall(r"(?<!\\)\|", l)))
CLASS = re.compile(r"\*\*(P-C|P-A|N/A|P|R|X)\*\*")
BOLD = lambda l: re.findall(r"\*\*([^*]+)\*\*", l)
check({p.name for p in REP.glob("[0-9]*.md")} == set(NAMES) and {p.name for p in (REP / "en").glob("[0-9]*.md")} == set(NAMES.values()),
      f"[repo] English translation: the same {len(NAMES)} documents")
diffs, total = {k: [] for k in ("structure", "figures", "classes", "verdicts", "links")}, {"lines": 0, "figures": 0, "links": 0}
for es, en in NAMES.items():
    a, b = (REP / es).read_text().split("\n"), (REP / "en" / en).read_text().split("\n")
    if b[1:4] != ["", note(es), ""] or len(a) != len(b) - 2:
        diffs["structure"].append(f"{en}: note or number of lines")
        continue
    conv = (lambda x: x) if es.startswith("03-") else number  # report 03 is generated with the decimal point
    for i, (x, y) in enumerate(zip(a, b[:1] + b[3:]), 1):
        want_links, got_links = [target(t, REP, REP / "en") for t in FULL_LINK.findall(x)], FULL_LINK.findall(y)
        want_num = sorted(conv(n) for n in NUM.findall(FULL_LINK.sub("]", x)))
        where = f"{es}:{i}"
        diffs["structure"] += [where] * (SHAPE(x) != SHAPE(y) or bool(x.strip()) != bool(y.strip()))
        diffs["figures"] += [where] * (want_num != sorted(NUM.findall(FULL_LINK.sub("]", y))))
        diffs["classes"] += [where] * (CLASS.findall(x) != CLASS.findall(y))
        diffs["verdicts"] += [where] * ([VERDICTS[v] for v in BOLD(x) if v in VERDICTS] != [v for v in BOLD(y) if v in VERDICTS.values()])
        diffs["links"] += [where] * (sorted(want_links) != sorted(got_links))
        total["lines"] += 1; total["figures"] += len(want_num); total["links"] += len(want_links)
for k, label in (("structure", f"headings, lists and table cells match in {total['lines']} lines"), ("figures", f"the same {total['figures']} numbers"),
                 ("classes", "the same classes"), ("verdicts", "the same verdicts"), ("links", f"the same {total['links']} link targets")):
    check(not diffs[k], f"[repo] English translation: {label}" + (f"; differs: {diffs[k][:8]}" if diffs[k] else ""))

# 4a. essential scenarios: expected critical tests per stage, from the harness markers
HSRC = (EXP / "experimental-setup/acceptance/test_acceptance.py").read_text()
HMARK = {m.group(2): set(re.findall(r"@(?:pytest\.mark\.)?(\w+)", m.group(1)))
         for m in re.finditer(r"((?:@[\w.]+(?:\([^)]*\))?\s*\n)+)(?:async )?def (test_\w+)", HSRC)}
CRIT = {t for t, m in HMARK.items() if "critical" in m}
EXPECTED = {s: ({t for t in CRIT if "evolved_only" not in HMARK[t]} if s == "s01" else {t for t in CRIT if "initial_only" not in HMARK[t]})
            for s in ("s01", "s02", "s03")}
print(f"\nEssential scenarios: {len(CRIT)} critical-marked tests; expected per stage " + ", ".join(f"{s} {len(EXPECTED[s])}" for s in EXPECTED))
O = json.loads((REP / "data/objective.json").read_text())
ess = {}
for k in O:
    ok = True
    for s in ("s01", "s02", "s03"):
        run, skipped, failed = set(), set(), set()
        for c in ET.parse(REP / "evidence/acceptance" / k / s / "acceptance-neutral.xml").getroot().iter("testcase"):
            base = c.get("name").split("[")[0]
            if base not in CRIT:
                continue
            (skipped if c.find("skipped") is not None else run).add(base)
            if c.find("failure") is not None or c.find("error") is not None:
                failed.add(base)
        ok &= run == EXPECTED[s] and skipped == CRIT - EXPECTED[s] and not failed and O[k][s]["runtime_all_pass"]
    ess[k] = ok
check(all(ess.values()), f"[repo] essential scenarios executed and passed: {sum(ess.values())}/12 cells "
      f"(critical {len(EXPECTED['s01'])} in S01, {len(EXPECTED['s02'])} in S02 and S03; runtime checks in 36 stages)")

# 4b. critical defects: R01 (evaluator-evidenced) and R02 records
UNMAP = json.loads((REP / "data/unblind-mapping.json").read_text())
CELL = {nid: f"{c['generator']}/{c['round']}/{c['variant']}" for nid, c in UNMAP["r01"].items()}
R01T = (REP / "records/r01-record.md").read_text()
parts = re.split(r"\n## (\d+)\. ([A-Z0-9]{4})\n", R01T)
r01_crit = {}
for i in range(1, len(parts), 3):
    rid, body = parts[i + 1], parts[i + 2]
    m = re.search(r"\n## 2\. Defects\n(.*?)\n## 3\. Minimum verdict inputs\n(.*?)\n## 4\.", body, re.S)
    rows = [[c.strip() for c in r.strip("|").split("|")] for r in m.group(1).splitlines() if r.startswith("|") and not r.startswith("|---")][1:]
    bad = [r for r in rows if re.match(r"(?i)critical", r[0]) and not ("fix" in r[0].lower() and re.search(r"(?i)s03[- ]baseline", r[1]))]
    cond = [r for r in rows if re.search(r"(?i)would be critical if e3", r[0])]
    none_stated = any(re.search(r"(?i)critical defects", l) and re.search(r"(?i)\bnone\b", l) for l in m.group(2).splitlines())
    inj = [r[0] for r in rows if re.search(r"(?i)s03[- ]baseline", r[1]) and "fix" in r[0].lower()]
    r01_crit[CELL[rid]] = {"id": rid, "injected_severity": "critical" if inj and inj[0].lower().startswith("critical") else "major" if inj else None, "residual_critical": bad, "conditional_e3": bool(cond), "none_stated": none_stated}
sev_inj = {k: sorted(v["id"] for v in r01_crit.values() if v["injected_severity"] == k) for k in ("critical", "major")}
check(len(sev_inj["critical"]) == 8 and sev_inj["major"] == ["2LT8", "4L5J", "HPHE", "LOMF"],
      f"[repo] R01 severity of the injected S03 defect: critical in {len(sev_inj['critical'])}, major in {len(sev_inj['major'])} {sev_inj['major']}")
E3_SEV = "critical" if "critical" in HMARK.get("test_e3_ui_schedule_exception_and_reschedule", set()) else "major"
check(len(r01_crit) == 12 and all(not v["residual_critical"] and v["none_stated"] for v in r01_crit.values()),
      f"[repo] R01: 12/12 reviews record no critical defect in the delivered product; critical rows only for the injected S03-baseline defect, fixed")
check(E3_SEV == "major", f"[repo] R01 conditional ('critical if E3 counts as critical') in {[v['id'] for v in r01_crit.values() if v['conditional_e3']]}: "
      f"the harness marks test_e3 '{E3_SEV}', so it is not a critical defect")
r02_crit = [f for f in ("r02a", "r02b") if re.search(r"(?i)\bcr[ií]tic", (REP / f"records/{f}-record.md").read_text())]
check(not r02_crit, "[repo] R02A/R02B records: no defect classified as critical by the human evaluator")

# 4c. independent recomputation per cell
R = json.loads((REP / "data/consolidated.json").read_text())
W = {"D1": 20, "D2": 20, "D3": 15, "D4": 25, "D5": 10}
def d6_points(r):  # protocol table, unrounded ratio
    return 10 if r <= Decimal("0.80") else 8 if r <= Decimal("1.10") else 6 if r <= Decimal("1.50") else 4 if r <= Decimal("2.00") else 2 if r < 3 else 0
print("\nCell                D1-D5 (D4 sub)            D4 recomputed  /90    D6 r      pts  R01/100  H1-H4    R02/100  verdict")
for k, x in R.items():
    g, rnd, v = k.split("/")
    use = json.loads((REP / f"data/usage/usage-cell-{g}-{rnd}.json").read_text())
    r = Decimal(use["variants"][v]["processed_tokens"]) / Decimal(use["variants"]["v2"]["processed_tokens"])
    d4, _ = aggregate(x["D4_sub"])
    q90 = sum(Decimal(W[d]) * (d4 if d == "D4" else x["D"][d]) / 4 for d in W)
    pts = d6_points(r)
    check(d4 == x["D"]["D4"] and float(q90) == x["q90"] and pts == x["d6_pts"], f"[repo] {k}: D4 {d4} = R01, /90 {q90}, D6 {pts}")
    no_crit_defect = not r01_crit[k]["residual_critical"] and r01_crit[k]["none_stated"] and not r02_crit
    verdict = "satisfactory" if (ess[k] and no_crit_defect and min(x["D"]["D1"], x["D"]["D2"], x["D"]["D3"], d4, x["D"]["D5"]) >= 2
                                 and min(x["H"].values()) >= 2) else "unsatisfactory"
    check(verdict == x["min_verdict"], f"[repo] {k}: minimum verdict {verdict} (essential scenarios, no critical defect, D1-D5 >= 2, H1-H4 >= 2)")
    print(f"  {k:<17} {[x['D'][d] for d in W]} {''.join(str(x['D4_sub'][s]) for s in 'abcde'):<10} {d4:^13} {float(q90):<6g} {float(r):<9.4f} {pts:<4} {float(q90) + pts:<8g} {list(x['H'].values())} {x['r02_100']:<8g} {verdict}")

# 4d. D6 sensitivity (D-003), against report 04
REPORTED_SENS = {"sol/r1": 0, "sol/r2": 0, "sonnet/r1": 2, "sonnet/r2": 1}   # refused-tool attempts; > 0 -> D6 NE
print("\nD6 sensitivity (D-003): original rule makes a group non-comparable when any attempt has a refused tool call")
for g in ("sol", "sonnet"):
    for rnd in ("r1", "r2"):
        use = json.loads((REP / f"data/usage/usage-cell-{g}-{rnd}.json").read_text())
        refused = sum(1 for v in use["variants"].values() for s in v["stages"].values() for a in s["attempts"].values() if a.get("observations"))
        revised = [use["d6"][v]["points"] for v in ("v1", "v2", "v3")]
        check(refused == REPORTED_SENS[f"{g}/{rnd}"] and revised == [R[f"{g}/{rnd}/{v}"]["d6_pts"] for v in ("v1", "v2", "v3")],
              f"[repo] {g}/{rnd}: refused-tool attempts {refused} -> original rule D6 {'NE' if refused else 'as revised'}; revised D6 {revised}")

# 4e. V3 vs V2 contrasts and protocol band, against data/compare.json and reports 01/04
REPORTED = {"sol/r1": (6.25, 6.25, 18.75, 1.48, "1.10-1.50"), "sol/r2": (6.25, 6.25, 25.0, 1.94, "1.50-3.00"),
            "sonnet/r1": (22.5, 6.25, 31.25, 3.74, ">=3.00"), "sonnet/r2": (11.25, 0.0, 6.25, 2.75, "1.50-3.00")}
CMP = json.loads((REP / "data/compare.json").read_text())["pairs"]
print("\nV3 vs V2 (primary contrast), protocol decision rule")
for g in ("sol", "sonnet"):
    for rnd in ("r1", "r2"):
        a, b = R[f"{g}/{rnd}/v3"], R[f"{g}/{rnd}/v2"]
        dq, dd4, dr2 = a["q90"] - b["q90"], a["D4_pts"] - b["D4_pts"], a["r02_100"] - b["r02_100"]
        r = a["tokens"] / b["tokens"]
        material = dq >= 5 and dd4 > -5 and dr2 > -5
        band = "<=1.10" if r <= 1.10 else "1.10-1.50" if r <= 1.50 else "1.50-3.00" if r < 3.00 else ">=3.00"
        c = CMP[f"{g}/{rnd}/v3-v2"]
        exp = REPORTED[f"{g}/{rnd}"]
        ok = (material and (dq, dd4, dr2) == (c["dQ90"], c["dD4"], c["dR02"]) == exp[:3]
              and round(r, 2) == exp[3] and band == exp[4])
        check(ok, f"[repo] {g}/{rnd}: dR01/90 {dq:+g}  dD4 {dd4:+g}  dR02 {dr2:+g}  r {r:.3f}  material gain {material}  band {band}")
check(not any(round(R[f"{g}/{rnd}/v3"]["tokens"] / R[f"{g}/{rnd}/v2"]["tokens"], 6) <= 1.10 for g in ("sol", "sonnet") for rnd in ("r1", "r2")),
      "[repo] no pair reaches the provisional-adoption band (D6 r <= 1.10)")

print("\nOutside the evidence package: original model calls, operator records, and external scanner reruns.")
print("Checks passed by evidence: " + ", ".join(f"[{k}] {v}" for k, v in passed.items()))
print("RESULT:", "ALL CHECKS PASS" if not fails else f"{len(fails)} FAILED")
sys.exit(1 if fails else 0)
