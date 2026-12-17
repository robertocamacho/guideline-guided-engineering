#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
export DATA_DIR="${DATA_DIR:-$PWD/data}"
exec .venv/bin/uvicorn backend.app:app --host "${HOST:-127.0.0.1}" --port "${PORT:-8000}"
