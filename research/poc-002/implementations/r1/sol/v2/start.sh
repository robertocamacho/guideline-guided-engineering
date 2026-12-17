#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
exec uv run --no-sync uvicorn backend.server:app --host "${HOST:-127.0.0.1}" --port "${PORT:-8000}"
