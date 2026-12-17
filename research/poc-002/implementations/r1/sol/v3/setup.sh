#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
uv sync --locked --offline
uv run --locked --offline python -m meeting_rooms.export_contracts
cd frontend
npm ci --offline --no-audit --no-fund
npm run build
