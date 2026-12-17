import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
from paths import *  # noqa: E402,F403
"""PoC-002 consolidated matrix. Reads only locked records, unblind output, objective/usage/metrics JSON."""
import json, re, sys, statistics
from pathlib import Path
sys.path.insert(0, str(EXP / "methodology/evaluation"))
from d4 import aggregate  # noqa: E402
m = json.load(open(DATA / "unblind-mapping.json"))
cellkey = lambda c: f"{c['generator']}/{c['round']}/{c['variant']}"
r01id = {cellkey(c): i for i, c in m["r01"].items()}
r02id = {cellkey(c): i for i, c in m["r02"].items()}
obj = json.load(open(OUT_DATA / "objective.json")); met = json.load(open(DATA / "metrics.json"))
use = {f"{g}/{r}": json.load(open(DATA / "usage" / f"usage-cell-{g}-{r}.json")) for g in ("sol", "sonnet") for r in ("r1", "r2")}
# ---- R01: parse the final "Summary" line of each ID section
rec = (RECORDS / "r01-record.md").read_text()
r01 = {}
for sec in re.split(r"\n## \d+\. (?=[A-Z0-9]{4}\n)", rec)[1:]:
    rid = sec[:4]
    line = [l for l in sec.splitlines() if "Summary" in l and "D1" in l][-1]
    d = {f"D{k}": int(v) for k, v in re.findall(r"D([1-5])\s*[=:]?\s*\**(\d)", line)}
    sub = dict(re.findall(r"\b([a-e])\s*=?\s*(\d)\b", line.split("D4", 1)[1].split("D5")[0]))
    if len(sub) < 5:  # fall back to the D4 table row / sub-rating bullets
        sub = dict(re.findall(r"\(([a-e])\)[^0-9\n]{0,25}?(\d)\b", sec))
    sub = {k: int(v) for k, v in sub.items()}
    stated = re.search(r"([\d.]+)\s*/\s*90", line)
    r01[rid] = {"D": d, "D4_sub": sub, "stated_q90": float(stated.group(1)) if stated else None}
W = {"D1": 20, "D2": 20, "D3": 15, "D4": 25, "D5": 10}
# ---- R02: parse locked Phase A and Phase B records
def sections(t):
    out = {}
    for s in re.split(r"\n## \d+\. ", t)[1:13]:
        sid = s.split("\n")[0].strip(); out[sid] = dict(re.findall(r"- \*\*(.+?):\*\* ?(.*)", s))
    return out
ra = sections((RECORDS / "r02a-record.md").read_text())
rb = sections((RECORDS / "r02b-record.md").read_text())
get = lambda d, p: next(v for k, v in d.items() if k.startswith(p)).strip()
rat = lambda v: int(re.match(r"\s*(\d)", v).group(1))
rows = {}
for key in sorted(r01id):
    g, r, v = key.split("/")
    i1, i2 = r01id[key], r02id[key]
    x = r01[i1]
    d4calc, trace = aggregate({k: x["D4_sub"][k] for k in "abcde"})
    D = dict(x["D"]); q_reported = sum(W[k] * D[k] / 4 for k in W)
    D_re = dict(D, D4=d4calc); q90 = sum(W[k] * D_re[k] / 4 for k in W)
    d6 = use[f"{g}/{r}"]["d6"][v]
    H = {h: rat(get(rb[i2], h)) for h in ("H1", "H2", "H3", "H4")}
    sen = get(rb[i2], "Expected")
    if re.search(r"se mantiene a", sen, re.I):
        sen = get(ra[i2], "Expected").split(".")[0] + " (=A)"
    u = use[f"{g}/{r}"]["variants"][v]
    o = obj[key]
    rows[key] = {
        "generator": g, "round": r, "variant": v, "r01_id": i1, "r02_id": i2,
        "acc": {s: f"{o[s]['passed']}/{o[s]['tests']-o[s]['skipped']}" for s in ("s01", "s02", "s03")},
        "critical_pass": all(o[s]["critical_failed"] == 0 for s in ("s01", "s02", "s03")),
        "runtime_pass": all(o[s]["runtime_all_pass"] for s in ("s01", "s02", "s03")),
        "major_failures": sorted({t.split(" [")[0] for s in ("s02", "s03") for t in o[s]["failed_tests"]}),
        "vuln_s03": o["s03"]["vulnerable_packages"],
        "D": D, "D4_sub": x["D4_sub"], "D4_recomputed": d4calc, "D4_trace": trace,
        "q90_reported_by_r01": x["stated_q90"], "q90": q90, "q90_from_r01_ratings": q_reported,
        "D4_pts": 25 * d4calc / 4, "d6_ratio": float(d6["ratio"]), "d6_pts": d6["points"],
        "r01_100": q90 + d6["points"],
        "H": H, "r02_100": sum(25 * h / 4 for h in H.values()),
        "phaseA_H1H2": (rat(get(ra[i2], "Provisional H1")), rat(get(ra[i2], "Provisional H2"))),
        "phaseA_min": int(re.match(r"\s*(\d+)", get(ra[i2], "Net time")).group(1)),
        "seniority_autonomy": sen,
        "tokens": u["processed_tokens"], "usd": float(u["cost_usd"]),
        "stage_tokens": {s: u["stages"][s]["processed_tokens"] for s in ("s01", "s02", "s03")},
        "stage_usd": {s: float(u["stages"][s]["cost_usd"]) for s in ("s01", "s02", "s03")},
        "stage_sec": {s: u["stages"][s]["elapsed_seconds"] for s in ("s01", "s02", "s03")},
        "sec": sum(u["stages"][s]["elapsed_seconds"] for s in ("s01", "s02", "s03")),
        "refused_tool_obs": sum(1 for s in u["stages"].values() for a in s["attempts"].values() if a.get("observations")),
        "metrics": met[key]}
    rr = rows[key]
    rr["min_verdict"] = ("satisfactory" if rr["critical_pass"] and rr["runtime_pass"] and min(D_re.values()) >= 2 and min(H.values()) >= 2
                         else "unsatisfactory")
json.dump(rows, open(OUT_DATA / "consolidated.json", "w"), indent=1)
for k, x in rows.items():
    print(k, x["r01_id"], x["r02_id"], "D", x["D"], "sub", x["D4_sub"], "D4calc", x["D4_recomputed"], "q90", x["q90"], "stated", x["q90_reported_by_r01"],
          "D6", x["d6_ratio"], x["d6_pts"], "R01/100", x["r01_100"], "H", list(x["H"].values()), "R02", x["r02_100"], "A", x["phaseA_H1H2"], x["phaseA_min"],
          "|", x["seniority_autonomy"][:40], "|", x["min_verdict"], x["major_failures"], "vuln", x["vuln_s03"], "tok", x["tokens"], "usd", x["usd"], "sec", x["sec"], "refused", x["refused_tool_obs"])
