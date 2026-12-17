"""Validate the DT-013 critical coverage measurement with several files of different coverage.

Usage: python3 validate.py          (needs uv and, the first time, network access)

It builds a disposable project whose coverage is known by construction and measures the same critical
scope in three ways, with every order of the declared paths:
  frozen          the loop of the frozen PoC-002 V3 setup, read from its checks.sh (never modified)
  single-include  every path in one quoted --include
  corrected       critical_coverage.py
It writes results.json and fails unless "corrected" meets every criterion of report 11, section 4.1,
and "frozen" does not.
"""

import itertools
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CHECKS = HERE.parents[1] / "experimental-setup/treatments/v3/setup/configuration/stack/quality/checks.sh"
DIFF_COVER = "uvx --from diff-cover==12.0.0 diff-cover"
TARGET = 90

# path -> (covered, missing) changed lines; None: changed, in the report, without measurable changed
# lines; "absent": changed, in no coverage report; "unchanged": in the report, not in the diff.
PROJECT = {
    "backend/app/overlap.py": (40, 0),
    "backend/app/pricing.py": (19, 1),
    "backend/app/queries.py": None,
    "backend/app/store.py": (12, 8),
    "backend/app/legacy.py": "unchanged",
    "backend/reports/export.py": (5, 5),
    "frontend/src/booking/[id].ts": (10, 0),
    "frontend/src/booking/cancel.ts": (17, 3),
    "frontend/src/booking/submit.ts": (23, 2),
    "frontend/src/booking/types.ts": "absent",
}
NOT_CRITICAL = {"backend/reports/export.py"}
# Two explicit paths and two wildcards. The files below the target come from different languages.
SCOPE = ["backend/app/store.py", "backend/app/*.py", "frontend/src/booking/cancel.ts", "frontend/src/booking/*.ts"]


def expected_rows():
    """Return the status and figure of each critical file, known by construction."""
    rows = {}
    for path, kind in PROJECT.items():
        if path in NOT_CRITICAL:
            continue
        if isinstance(kind, tuple):
            covered, total = kind[0], sum(kind)
            rows[path] = ["BELOW TARGET" if covered * 100 < TARGET * total else "ok", covered, total]
        else:
            rows[path] = [{None: "not measured: no measurable changed lines", "unchanged": "unchanged",
                           "absent": "not measured: the file is in no coverage report"}[kind], None, None]
    return rows


def build(root):
    """Write the source files, the diff and one coverage report per language."""
    diff, classes, lcov = [], [], []
    for path, kind in PROJECT.items():
        python = path.endswith(".py")
        if isinstance(kind, tuple):
            text = [f"x{i} = {i}" if python else f"export const x{i} = {i};" for i in range(1, sum(kind) + 1)]
            hits = {i: int(i <= kind[0]) for i in range(1, sum(kind) + 1)}
            hunk = [f"@@ -0,0 +1,{len(text)} @@", *(f"+{line}" for line in text)]
        else:
            # A multi-line SQL literal: line coverage only knows the line where its statement starts.
            text = ['QUERY = """', "SELECT id FROM bookings", "WHERE ends_at > :start", '"""'] if python \
                else ["export interface Booking {", "  id: string;", "}"]
            hits = {1: 1}
            hunk = ["@@ -2 +2 @@", "-old", f"+{text[1]}"]
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        (root / path).write_text("\n".join(text) + "\n")
        if kind != "unchanged":
            diff += [f"diff --git a/{path} b/{path}", f"--- a/{path}", f"+++ b/{path}", *hunk]
        if kind == "absent":
            continue
        if python:
            lines = "".join(f'<line number="{n}" hits="{h}"/>' for n, h in hits.items())
            classes.append(f'<class name="{Path(path).name}" filename="{path}"><lines>{lines}</lines></class>')
        else:
            lcov += [f"SF:{path}", *(f"DA:{n},{h}" for n, h in hits.items()), "end_of_record"]
    (root / "changes.diff").write_text("\n".join(diff) + "\n")
    (root / "python-coverage.xml").write_text(
        f'<?xml version="1.0" ?><coverage version="7"><sources><source>{root}</source></sources><packages>'
        f'<package name="backend"><classes>{"".join(classes)}</classes></package></packages></coverage>\n')
    (root / "frontend-lcov.info").write_text("\n".join(lcov) + "\n")


REPORTS = ["python-coverage.xml", "frontend-lcov.info"]


def stats(root, env, script, arguments=()):
    """Run a diff-cover command line for each report and return {file: [covered, measurable]}."""
    found = {}
    for report in REPORTS:
        output = root / "out.json"
        output.unlink(missing_ok=True)
        subprocess.run(["bash", "-c", script, "bash", *arguments], cwd=root, check=True, capture_output=True,
                       env={**env, "REPORT": report, "OUT": str(output)})
        for path, item in json.loads(output.read_text())["src_stats"].items():
            found[path] = [len(item["covered_lines"]), len(item["covered_lines"]) + len(item["violation_lines"])]
    return found


def corrected(root, env, scope):
    """Run critical_coverage.py and return its result, its text and its exit status."""
    output = root / "critical.json"
    output.unlink(missing_ok=True)
    run = subprocess.run([sys.executable, "-I", str(HERE / "critical_coverage.py"), "--diff", "changes.diff",
                          *(f"--report={report}" for report in REPORTS), "--diff-cover", DIFF_COVER,
                          "--json", str(output), *scope], cwd=root, env=env, capture_output=True, text=True)
    return json.loads(output.read_text()) if output.is_file() else None, run.stdout, run.returncode


def summary(runs, want):
    """Summarize the per-order results of a command that only returns measured files."""
    low = sorted(path for path, row in want.items() if row[0] == "BELOW TARGET")
    flagged = [[path for path in low if path in run] for run in runs]
    return {
        "orders": len(runs),
        "distinct_results": len({json.dumps(run, sort_keys=True) for run in runs}),
        "files_reported_min_max": [min(map(len, runs)), max(map(len, runs))],
        "orders_that_show_every_file_below_target": sum(found == low for found in flagged),
        "orders_that_show_no_file_below_target": sum(not found for found in flagged),
        "critical_files_never_reported": sorted(set(want) - {path for run in runs for path in run}),
    }


def main():
    """Run the three measurements, compare them with the criteria and write results.json."""
    loop = next(line.strip() for line in CHECKS.read_text().splitlines()
                if line.strip().startswith("for pattern in $CRITICAL_PATHS"))
    base = f'{DIFF_COVER} "$REPORT" --diff-file=changes.diff --format "json:$OUT"'
    want = expected_rows()
    orders = list(itertools.permutations(SCOPE))
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder).resolve() / "project"
        root.mkdir()
        build(root)
        meta = root.parent / "meta.git"
        subprocess.run(["git", "init", "--quiet", "--bare", str(meta)], check=True)
        env = {**os.environ, "GIT_DIR": str(meta), "GIT_WORK_TREE": str(root)}
        frozen = [stats(root, {**env, "CRITICAL_PATHS": " ".join(order)},
                        f'include=(); {loop}; {base} "${{include[@]}}"') for order in orders]
        single = [stats(root, env, f'{base} --include "$@"', order) for order in orders]
        fixed = [corrected(root, env, order) for order in orders]
        clean = corrected(root, env, ["backend/app/overlap.py", "backend/app/pricing.py", "frontend/src/booking/submit.ts"])
        nothing = corrected(root, env, ["backend/app/queries.py", "backend/app/missing.py"])
        (root / "python-coverage.xml").write_text("truncated")
        failed = corrected(root, env, SCOPE)

    rows = [{row["file"]: [row["status"], row.get("covered"), row.get("measurable")] for row in result["files"]}
            for result, _, _ in fixed]
    criteria = {
        "lists every file of the scope, with its figure or the reason why it has none": all(got == want for got in rows),
        "flags every file below the target, whatever its position": all(
            {path for path, row in got.items() if row[0] == "BELOW TARGET"}
            == {path for path, row in want.items() if row[0] == "BELOW TARGET"} for got in rows),
        "declares the changed files that cannot be measured": all(
            got["backend/app/queries.py"][0].startswith("not measured")
            and got["frontend/src/booking/types.ts"][0].startswith("not measured") for got in rows),
        "gives the same report for every order of the paths": len({text for _, text, _ in fixed}) == 1,
        "stays a warning: exit status 0 with files below the target": all(code == 0 for _, _, code in fixed),
        "clean case: no file flagged": "0 below target, 0 changed but not measured" in clean[1] and clean[2] == 0,
        "nothing measurable: NOT MEASURED without a percentage, and the unmatched path is reported":
            "NOT MEASURED" in nothing[1] and " % (" not in nothing[1] and "missing.py: matches no file" in nothing[1],
        "unreadable report: exit status 2, never a clean result": failed[2] == 2 and not failed[1],
    }
    frozen_summary, single_summary = summary(frozen, want), summary(single, want)
    reproduced = frozen_summary["files_reported_min_max"][1] <= 1 and frozen_summary["distinct_results"] > 1 \
        and frozen_summary["orders_that_show_every_file_below_target"] == 0
    results = {
        "tool": "diff-cover 12.0.0", "target": TARGET, "declared_scope": SCOPE,
        "critical_files": {path: {"status": row[0], "covered": row[1], "measurable": row[2]} for path, row in want.items()},
        "frozen_loop": loop, "frozen": frozen_summary, "single_include": single_summary,
        "corrected": {"orders": len(orders), "criteria": criteria, "report": fixed[0][1].splitlines()},
        "frozen_defect_reproduced": reproduced, "passed": all(criteria.values()) and reproduced,
    }
    (Path(sys.argv[1]) if len(sys.argv) == 2 else HERE / "results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({key: results[key] for key in ("frozen", "single_include", "frozen_defect_reproduced", "passed")}, indent=2))
    print(fixed[0][1])
    for name, passed in criteria.items():
        print("PASS" if passed else "FAIL", name)
    return 0 if results["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
