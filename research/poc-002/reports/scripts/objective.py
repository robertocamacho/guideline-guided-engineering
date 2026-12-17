import sys as _s, os as _o; _s.path.insert(0, _o.path.dirname(_o.path.abspath(__file__)))
from paths import *  # noqa: E402,F403
"""Objective per-cell results: acceptance (JUnit + runtime checks), dependency audit, S03 equivalence."""
import json, re, sys, xml.etree.ElementTree as ET
from pathlib import Path
src = HARNESS.read_text()
sev = {}
for m in re.finditer(r'((?:@[\w.]+(?:\([^)]*\))?\s*\n)+)(?:async )?def (test_\w+)', src):
    marks = re.findall(r'@pytest\.mark\.(\w+)', m.group(1))
    sev[m.group(2)] = next((x for x in marks if x in ("critical", "major", "minor")), "unmarked")
RUNTIME = ("setup", "start", "ui_root", "seed_initialization", "reset", "read_only_persistence", "restart_persistence")
out = {}
for g in ("sol", "sonnet"):
    for r in ("r1", "r2"):
        for v in ("v1", "v2", "v3"):
            cell = {}
            for s in ("s01", "s02", "s03"):
                a = EVID / "acceptance" / g / r / v / s
                summ = json.loads((a / "summary.json").read_text())
                root = ET.parse(a / "acceptance-neutral.xml").getroot()
                cases = root.iter("testcase")
                tot = fail = skip = 0; failed = []; crit_total = crit_fail = 0
                for c in cases:
                    tot += 1
                    base = c.get("name").split("[")[0]
                    sv = sev.get(base, "unmarked")
                    is_skip = c.find("skipped") is not None
                    is_fail = c.find("failure") is not None or c.find("error") is not None
                    skip += is_skip; fail += is_fail
                    if sv == "critical" and not is_skip:
                        crit_total += 1; crit_fail += is_fail
                    if is_fail: failed.append(f"{c.get('name')} [{sv}]")
                audit = json.loads((EVID / "audit" / g / r / v / s / "summary.json").read_text())
                cell[s] = {"tests": tot, "passed": tot - fail - skip, "failed": fail, "skipped": skip,
                           "critical_run": crit_total, "critical_failed": crit_fail, "failed_tests": failed,
                           "acceptance_exit": summ.get("acceptance"), "readonly_suite_exit": summ.get("readonly_suite"),
                           "runtime": {k: summ.get(k) for k in RUNTIME},
                           "runtime_all_pass": all(summ.get(k) == "pass" for k in RUNTIME),
                           "vulnerable_packages": audit.get("vulnerable_packages"), "audit_errors": audit.get("errors")}
            eqp = EVID / "s03" / g / r / "round-equivalence.json"
            cell["s03_equivalence"] = json.loads(eqp.read_text()).get("comparison_status")
            out[f"{g}/{r}/{v}"] = cell
OUT_DATA.mkdir(parents=True, exist_ok=True); json.dump(out, open(OUT_DATA / "objective.json", "w"), indent=1)
for k, c in out.items():
    print(k, " | ".join(f"{s}: {c[s]['passed']}/{c[s]['tests']-c[s]['skipped']} crit {c[s]['critical_run']-c[s]['critical_failed']}/{c[s]['critical_run']} rt {'ok' if c[s]['runtime_all_pass'] else 'FAIL'} vuln {c[s]['vulnerable_packages']} fail {c[s]['failed_tests']}" for s in ("s01","s02","s03")), c["s03_equivalence"])
