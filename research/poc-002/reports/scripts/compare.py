import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
from paths import *  # noqa: E402,F403
import json, re, sys, statistics
from pathlib import Path
R = json.load(open(OUT_DATA / "consolidated.json"))
def pct(a, b): return None if not b else round(100 * (a - b) / b, 1)
out = {"pairs": {}, "stage": {}}
for g in ("sol", "sonnet"):
    for r in ("r1", "r2"):
        c = {v: R[f"{g}/{r}/{v}"] for v in ("v1", "v2", "v3")}
        for cmp_, ref in (("v3", "v2"), ("v2", "v1"), ("v3", "v1")):
            a, b = c[cmp_], c[ref]
            out["pairs"][f"{g}/{r}/{cmp_}-{ref}"] = {
                "dQ90": a["q90"] - b["q90"], "dD4": a["D4_pts"] - b["D4_pts"], "dR02": a["r02_100"] - b["r02_100"],
                "dR01_100": a["r01_100"] - b["r01_100"],
                "tok_ratio": round(a["tokens"] / b["tokens"], 3), "usd_ratio": round(a["usd"] / b["usd"], 3),
                "time_pct": pct(a["sec"], b["sec"]), "dH": {h: a["H"][h] - b["H"][h] for h in a["H"]},
                "dD": {d: a["D"][d] - b["D"][d] for d in a["D"]},
                "stage_time_pct": {s: pct(a["stage_sec"][s], b["stage_sec"][s]) for s in ("s01", "s02", "s03")},
                "stage_tok_ratio": {s: round(a["stage_tokens"][s] / b["stage_tokens"][s], 2) for s in ("s01", "s02", "s03")},
                "stage_usd_ratio": {s: round(a["stage_usd"][s] / b["stage_usd"][s], 2) for s in ("s01", "s02", "s03")}}
json.dump(out, open(OUT_DATA / "compare.json", "w"), indent=1)
for k, p in out["pairs"].items():
    print(k, {kk: p[kk] for kk in ("dQ90", "dD4", "dR02", "dR01_100", "tok_ratio", "usd_ratio", "time_pct")}, "dD", p["dD"], "dH", p["dH"])
    print("     stage time%", p["stage_time_pct"], "tok", p["stage_tok_ratio"], "usd", p["stage_usd_ratio"])
# rank agreement R01 q90 vs R02 (descriptive)
keys = list(R)
def ranks(xs):
    s = sorted(range(len(xs)), key=lambda i: xs[i]); r = [0] * len(xs); i = 0
    while i < len(s):
        j = i
        while j + 1 < len(s) and xs[s[j + 1]] == xs[s[i]]: j += 1
        for k in range(i, j + 1): r[s[k]] = (i + j) / 2 + 1
        i = j + 1
    return r
x = ranks([R[k]["q90"] for k in keys]); y = ranks([R[k]["r02_100"] for k in keys])
mx, my = statistics.mean(x), statistics.mean(y)
rho = sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y)) ** .5
print("spearman q90 vs r02 (n=12, descriptive):", round(rho, 3))
x = ranks([R[k]["D4_pts"] for k in keys]); y = ranks([R[k]["H"]["H2"] for k in keys])
mx, my = statistics.mean(x), statistics.mean(y)
print("spearman D4 vs H2:", round(sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y)) ** .5, 3))
for v in ("v1", "v2", "v3"):
    sel = [R[k] for k in keys if k.endswith(v)]
    print(v, "q90 mean", statistics.mean(s["q90"] for s in sel), "r02 mean", statistics.mean(s["r02_100"] for s in sel),
          "phaseA min mean", statistics.mean(s["phaseA_min"] for s in sel), "tok mean", round(statistics.mean(s["tokens"] for s in sel)/1e6,2),
          "usd mean", round(statistics.mean(s["usd"] for s in sel),3), "sec mean", round(statistics.mean(s["sec"] for s in sel)))
# rounds
for g in ("sol","sonnet"):
    for v in ("v1","v2","v3"):
        a,b=R[f"{g}/r1/{v}"],R[f"{g}/r2/{v}"]
        print("repro",g,v,"q90",a["q90"],b["q90"],"r02",a["r02_100"],b["r02_100"],"tok",round(b["tokens"]/a["tokens"],2),"D",list(a["D"].values()),list(b["D"].values()),"e3",bool(a["major_failures"]),bool(b["major_failures"]))
