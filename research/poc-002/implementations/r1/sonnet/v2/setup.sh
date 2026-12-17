#!/usr/bin/env bash
# Install dependencies (offline, from the configured package cache) and build the UI.
set -euo pipefail
cd "$(dirname "$0")"
uv sync --frozen
(cd frontend && npm ci && npm run build)
