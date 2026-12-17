#!/usr/bin/env bash
# Installs the declared dependencies from the configured (offline) package managers and builds the
# browser UI into frontend/dist. Non-interactive.
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)

cd "$root"
uv sync --locked

cd "$root/frontend"
npm ci --no-audit --no-fund
npm run build
