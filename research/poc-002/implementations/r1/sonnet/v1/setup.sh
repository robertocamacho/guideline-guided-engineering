#!/usr/bin/env bash
# Installs backend and frontend dependencies from the configured (offline) package
# managers and builds the UI. Non-interactive.
set -euo pipefail
cd "$(dirname "$0")"

python3 -m venv .venv
.venv/bin/python -m pip install --disable-pip-version-check -q -r backend/requirements-dev.txt \
  -r e2e/requirements.txt

cd frontend
npm install --no-audit --no-fund
npm run build
