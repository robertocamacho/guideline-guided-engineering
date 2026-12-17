#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
uv sync --frozen --offline
npm --prefix frontend ci --offline --no-audit --no-fund
npm --prefix frontend run build
