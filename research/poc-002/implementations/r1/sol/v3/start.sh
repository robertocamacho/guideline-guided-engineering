#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
export DATA_DIR="${DATA_DIR:-./data}"
export PYTHONDONTWRITEBYTECODE=1
mkdir -p -- "$DATA_DIR"
exec .venv/bin/uvicorn meeting_rooms.api:create_app --factory --host "${HOST:-127.0.0.1}" --port "${PORT:-8000}"
