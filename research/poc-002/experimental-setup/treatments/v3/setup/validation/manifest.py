"""Write ../setup-manifest.json: SHA-256 of every V3 setup file and of the delivered bundle."""

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP = {"node_modules", ".venv", "__pycache__"}


def main():
    files = {}
    for path in sorted(ROOT.rglob("*")):
        relative = path.relative_to(ROOT)
        if path.is_file() and not set(relative.parts) & SKIP and relative.name != "setup-manifest.json":
            files[relative.as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    bundle = {k: v for k, v in files.items()
              if k.startswith(("instructions/", "configuration/")) or k == "asvs-applicability.md"}
    manifest = {
        "description": "V3 setup bundle. bundle_sha256 = SHA-256 of the sorted JSON of the delivered entries "
                       "(instructions, configuration, security profile).",
        "bundle_sha256": hashlib.sha256(json.dumps(bundle, sort_keys=True).encode()).hexdigest(),
        "instructions_identical": files["instructions/AGENTS.md"] == files["instructions/CLAUDE.md"],
        "files": files,
    }
    (ROOT / "setup-manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(manifest["bundle_sha256"])


if __name__ == "__main__":
    main()
