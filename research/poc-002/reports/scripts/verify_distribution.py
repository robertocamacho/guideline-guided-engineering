"""Verify paths, document links and file digests for the distribution."""

from collections import Counter
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[4]
POC = ROOT / "research/poc-002"
MANIFEST = POC / "reports/data/distribution-manifest.json"
IMPLEMENTATIONS = POC / "implementations"
INLINE = re.compile(r"\]\((<[^>]+>|[^()\s]+)\)")
HEADING = re.compile(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$")
PUBLIC_REPOSITORIES = {"poc-002-gge-implementations", "guideline-guided-engineering"}


def visible_lines(document):
    fence = None
    for line in document.read_text(encoding="utf-8").splitlines():
        marker = re.match(r"^\s*(`{3,}|~{3,})", line)
        if marker:
            token = marker[1]
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence):
                fence = None
            continue
        if fence is None:
            yield line


def anchors(document):
    seen = Counter()
    result = set()
    for line in visible_lines(document):
        result.update(re.findall(r'<(?:a|span)\s+(?:id|name)="([^"]+)"', line))
        match = HEADING.match(line)
        if match:
            title = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", match[1]).lower()
            slug = re.sub(r"[^\w\- ]", "", title).replace(" ", "-")
            count = seen[slug]
            result.add(f"{slug}-{count}" if count else slug)
            seen[slug] += 1
    return result


def archive_files():
    return {path.relative_to(ROOT).as_posix(): path for path in ROOT.rglob("*")
            if (path.is_file() or path.is_symlink())
            and ".git" not in path.relative_to(ROOT).parts}


def implementation_digests():
    manifest = json.loads((IMPLEMENTATIONS / "manifest.json").read_text())
    external = json.loads((POC / "reports/data/external/export-manifest.json").read_text())
    expected_cells = set(product(("r1", "r2"), ("sol", "sonnet"), ("v1", "v2", "v3")))
    seen = []
    errors = []
    file_digests = {}
    r2_ids = {}
    if manifest["stage"] != "s03":
        errors.append("Implementation manifest stage must be S03")
    for row in manifest["snapshots"]:
        cell = (row["round"], row["generator"], row["variant"])
        seen.append(cell)
        directory = IMPLEMENTATIONS.joinpath(*cell).relative_to(ROOT)
        files = row["files"]
        snapshot_id = sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()
        if snapshot_id != row["snapshot_id"]:
            errors.append(f"Frozen snapshot ID mismatch: {directory}")
        excluded = row["excluded"]
        if excluded.keys() - files.keys() or any(not reason for reason in excluded.values()):
            errors.append(f"Undocumented snapshot exclusion: {directory}")
        for name in files.keys() - excluded.keys():
            file_digests[(directory / name).as_posix()] = files[name]
        if row["round"] == "r2":
            r2_ids[f"{row['generator']}-{row['variant']}"] = snapshot_id
            if excluded:
                errors.append(f"R2 snapshot has excluded files: {directory}")
    if len(seen) != len(expected_cells) or set(seen) != expected_cells:
        errors.append("Implementation manifest must contain each of the twelve cells exactly once")
    for tool in ("sonarcloud", "snyk"):
        if r2_ids != external[tool]["snapshots"]:
            errors.append(f"R2 snapshot IDs differ from the recorded {tool} inputs")
    return errors, file_digests


def check_archive():
    actual = archive_files()
    relative_manifest = MANIFEST.relative_to(ROOT).as_posix()
    actual.pop(relative_manifest)
    manifest = json.loads(MANIFEST.read_text())
    digests = {row["path"]: row["sha256"] for row in manifest}
    errors, snapshots = implementation_digests()
    errors.extend(f"Manifest repeats {name}" for name, count in Counter(x["path"] for x in manifest).items() if count > 1)
    errors.extend(f"Snapshot file also listed in distribution manifest: {name}" for name in sorted(digests.keys() & snapshots.keys()))
    digests.update(snapshots)
    errors.extend(f"Unlisted or missing path: {name}" for name in sorted(digests.keys() ^ actual.keys()))
    for name in sorted(digests.keys() & actual.keys()):
        path = actual[name]
        if path.is_symlink() or sha256(path.read_bytes()).hexdigest() != digests[name]:
            errors.append(f"Digest mismatch or symbolic link: {name}")
    setup = ROOT / "research/poc-002/experimental-setup/treatments/v3/setup"
    frozen = json.loads((setup / "setup-manifest.json").read_text())
    found = {row["path"]: row for row in manifest}
    for name, digest in frozen["files"].items():
        path = setup / name
        if name == "validation/validate.py" and not path.exists():
            continue
        entry = found.get(path.relative_to(ROOT).as_posix(), {})
        if entry.get("pre_distribution_sha256") != digest:
            errors.append(f"Frozen V3 digest mismatch: {name}")
    instruction_digest = frozen["files"]["instructions/AGENTS.md"]
    for name in ("AGENTS.md", "CLAUDE.md"):
        if sha256((setup / "instructions" / name).read_bytes()).hexdigest() != instruction_digest:
            errors.append(f"Frozen V3 instructions changed: {name}")
    return errors, len(digests)


def check_links():
    errors = []
    documents = sorted(path for path in archive_files().values() if path.suffix == ".md")
    fragments = {document: anchors(document) for document in documents}
    count = 0
    for document in documents:
        for line in visible_lines(document):
            for raw in INLINE.findall(line):
                count += 1
                parsed = urlsplit(raw.strip("<>"))
                if parsed.scheme or parsed.netloc:
                    continue
                archive = ROOT / "research/poc-002/reports/records/r02b-record.md"
                if document == archive and parsed.path.startswith(("../package/", "../../r02a/record/")):
                    continue
                target = (document.parent / unquote(parsed.path)).resolve() if parsed.path else document
                fragment = unquote(parsed.fragment)
                if not target.is_relative_to(ROOT) or not target.exists():
                    errors.append(f"{document.relative_to(ROOT)} -> {raw}")
                elif fragment and target in fragments and fragment not in fragments[target]:
                    errors.append(f"{document.relative_to(ROOT)} -> {raw} (unknown section)")
    return errors, count


def check_references():
    errors = []
    for name, path in sorted(archive_files().items()):
        if path.suffix == ".png":
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            errors.append(f"Unexpected binary file: {name}")
            continue
        repos = set(re.findall(r"https?://github\.com/robertocamacho/([\w.-]+)", content))
        if repos - PUBLIC_REPOSITORIES:
            errors.append(f"Non-public repository reference: {name}")
    return errors


def main():
    hashes, file_count = check_archive()
    links, link_count = check_links()
    references = check_references()
    for error in hashes + links + references:
        print(f"FAIL {error}")
    if hashes or links or references:
        return 1
    print(f"PASS {file_count} file digests and {link_count} Markdown links checked")
    print("PASS 12 frozen S03 snapshot IDs and 6 R2 matches to the external analysis")
    print("PASS repository references and distribution layout")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
