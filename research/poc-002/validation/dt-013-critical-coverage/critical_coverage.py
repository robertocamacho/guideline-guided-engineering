"""Report the changed-line coverage of every file in a declared critical scope (DT-013).

Run it from the project root, after the coverage reports exist:

    python3 critical_coverage.py --diff changes.diff --report coverage.xml --report lcov.info \
        'backend/app/overlap.py' 'frontend/src/booking/*.ts'

Each path is a file or a glob pattern relative to the project root (``**`` is recursive). Quote the
patterns. The diff needs Git-style headers and the reports need paths that match it, as diff-cover
requires.

diff-cover runs once per report without path filters, and the critical files are selected from its
per-file breakdown. A filter would silently leave out the files that it does not match or cannot
measure, so the declared scope is reconciled with the breakdown and every file in it is reported.

The result is a review signal: files below the target are warnings and the exit status is 0.
The exit status is 2 when the measurement itself cannot run; that is never a clean result.
"""

import argparse
import glob
import json
import os
import shlex
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

OK = "ok"
BELOW = "BELOW TARGET"
NOT_MEASURABLE = "not measured: no measurable changed lines"
NOT_IN_REPORT = "not measured: the file is in no coverage report"
UNCHANGED = "unchanged"


def resolve_scope(patterns):
    """Return the files that the patterns declare and the patterns that match no file."""
    files, unmatched = set(), []
    for pattern in patterns:
        # A literal path wins over its reading as a pattern: "[id].tsx" is a legal file name.
        found = [pattern] if os.path.isfile(pattern) else glob.glob(pattern, recursive=True)
        found = [Path(os.path.normpath(path)).as_posix() for path in found if os.path.isfile(path)]
        if not found:
            unmatched.append(pattern)
        files.update(found)
    return sorted(files), sorted(unmatched)


def changed_files(diff_text):
    """Return the paths that the diff adds or modifies."""
    paths, previous = set(), ""
    for line in diff_text.splitlines():
        if line.startswith("+++ b/") and previous.startswith("--- "):
            paths.add(line[len("+++ b/"):].split("\t")[0])
        previous = line
    return paths


def files_in_report(report):
    """Return the project-relative paths that a Cobertura XML or LCOV report contains."""
    if report.endswith(".xml"):
        tree = ET.parse(report)
        sources = [node.text or "" for node in tree.iter("source")] or [""]
        names = [node.get("filename", "") for node in tree.iter("class")]
        candidates = [os.path.join(source, name) for source in sources for name in names] + names
    else:
        with open(report, encoding="utf-8") as lines:
            candidates = [line[3:].strip() for line in lines if line.startswith("SF:")]
    return {Path(os.path.relpath(path)).as_posix() for path in candidates}


def diff_cover(command, report, diff):
    """Return the per-file breakdown of diff-cover for one report."""
    with tempfile.TemporaryDirectory() as folder:
        output = os.path.join(folder, "diff-cover.json")
        run = subprocess.run([*command, report, f"--diff-file={diff}", "--format", f"json:{output}"],
                             capture_output=True, text=True)
        if run.returncode or not os.path.isfile(output):
            raise RuntimeError(f"diff-cover failed on {report} (exit {run.returncode}): {run.stderr.strip()}")
        with open(output, encoding="utf-8") as handle:
            return json.load(handle)["src_stats"]


def measure(patterns, diff, reports, target, command):
    """Classify every file of the declared scope."""
    scope, unmatched = resolve_scope(patterns)
    changed = changed_files(Path(diff).read_text(encoding="utf-8", errors="replace"))
    breakdown = [(report, files_in_report(report), diff_cover(command, report, diff)) for report in reports]
    rows = []
    for path in scope:
        if path not in changed:
            rows.append({"file": path, "status": UNCHANGED})
            continue
        measured = False
        for report, _, stats in breakdown:
            covered = len(stats.get(path, {}).get("covered_lines", []))
            missing = len(stats.get(path, {}).get("violation_lines", []))
            if covered + missing:
                measured = True
                low = covered * 100 < target * (covered + missing)
                rows.append({"file": path, "status": BELOW if low else OK, "report": os.path.basename(report),
                             "covered": covered, "measurable": covered + missing})
        if not measured:
            present = any(path in files for _, files, _ in breakdown)
            rows.append({"file": path, "status": NOT_MEASURABLE if present else NOT_IN_REPORT})
    return {"target": target, "files": rows, "patterns_without_files": unmatched}


def percent(covered, measurable):
    """Format a percentage rounded down, so that 100.00 % always means zero missing lines."""
    hundredths = covered * 10000 // measurable
    return f"{hundredths // 100}.{hundredths % 100:02d} %"


def render(result):
    """Return the text of the report."""
    figures = [row for row in result["files"] if "measurable" in row]
    gaps = [row for row in result["files"] if row["status"] in (NOT_MEASURABLE, NOT_IN_REPORT)]
    lines = [f"Critical changed-line coverage (target >= {result['target']} %; warning, not a gate)"]
    for row in result["files"]:
        figure = f"{percent(row['covered'], row['measurable'])} ({row['covered']}/{row['measurable']})  " \
            if "measurable" in row else ""
        lines.append(f"  {row['file']}: {figure}{row['status']}")
    lines += [f"  {pattern}: matches no file, check the declared scope" for pattern in result["patterns_without_files"]]
    if figures:
        covered, total = sum(row["covered"] for row in figures), sum(row["measurable"] for row in figures)
        lines.append(f"Critical scope: {percent(covered, total)} ({covered}/{total} lines in {len(figures)} files), "
                     f"{sum(row['status'] == BELOW for row in figures)} below target, {len(gaps)} changed but not measured")
    else:
        lines.append(f"Critical scope: NOT MEASURED ({len(gaps)} changed but not measured)")
    return "\n".join(lines)


def main():
    """Parse the arguments, measure and print the report."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("paths", nargs="+", help="critical files or quoted glob patterns")
    parser.add_argument("--diff", required=True)
    parser.add_argument("--report", action="append", required=True, help="repeat it for each coverage report")
    parser.add_argument("--target", type=int, default=90)
    parser.add_argument("--json", help="also write the result to this file")
    parser.add_argument("--diff-cover", default="diff-cover", help="command that runs diff-cover")
    args = parser.parse_args()
    try:
        result = measure(args.paths, args.diff, args.report, args.target, shlex.split(args.diff_cover))
    except (OSError, RuntimeError, ET.ParseError) as error:
        print(f"Critical scope: NOT MEASURED, the measurement failed: {error}", file=sys.stderr)
        return 2
    if args.json:
        Path(args.json).write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(render(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
