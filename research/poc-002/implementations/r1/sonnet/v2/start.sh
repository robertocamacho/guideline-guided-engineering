#!/usr/bin/env bash
# Run the built application in the foreground. Uses HOST, PORT and DATA_DIR if set.
set -euo pipefail
cd "$(dirname "$0")"
export HOST="${HOST:-127.0.0.1}"
export PORT="${PORT:-8000}"
export DATA_DIR="${DATA_DIR:-./data}"
exec .venv/bin/python -m backend
