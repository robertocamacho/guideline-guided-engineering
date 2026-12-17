#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
uv sync --frozen
npm ci --prefix frontend --no-audit --no-fund
npm run build --prefix frontend
