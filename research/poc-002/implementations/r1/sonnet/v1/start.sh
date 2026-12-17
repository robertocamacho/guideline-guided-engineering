#!/usr/bin/env bash
# Runs the built application in the foreground.
set -euo pipefail
cd "$(dirname "$0")"

export HOST="${HOST:-127.0.0.1}"
export PORT="${PORT:-8000}"
export DATA_DIR="${DATA_DIR:-./data}"
mkdir -p "$DATA_DIR"

if [ ! -f frontend/dist/index.html ]; then
  echo "Frontend is not built; run ./setup.sh first." >&2
  exit 1
fi

PY=.venv/bin/python
[ -x "$PY" ] || PY=python3
export PYTHONPATH="backend${PYTHONPATH:+:$PYTHONPATH}"
exec "$PY" -m uvicorn --factory app.main:create_app --host "$HOST" --port "$PORT" --no-access-log
