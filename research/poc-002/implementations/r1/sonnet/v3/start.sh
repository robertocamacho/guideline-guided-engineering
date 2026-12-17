#!/usr/bin/env bash
# Runs the built application in the foreground (no network access needed).
#   HOST      listen address (default 127.0.0.1)
#   PORT      listen port (default 8000)
#   DATA_DIR  directory for all mutable data (default ./data, created if missing); deleting it
#             resets the application to the seed data on the next start
set -euo pipefail
root=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)

export DATA_DIR="${DATA_DIR:-./data}"
exec uv run --project "$root" --no-sync --offline uvicorn \
  meeting_rooms.main:create_app_from_environment --factory \
  --host "${HOST:-127.0.0.1}" --port "${PORT:-8000}"
