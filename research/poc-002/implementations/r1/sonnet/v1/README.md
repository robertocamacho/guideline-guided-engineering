# Meeting-room reservations

A small local web application for registering meeting rooms, finding free rooms and
booking or cancelling them. Backend: Python + FastAPI + SQLite. Frontend: TypeScript +
React (built with Vite; Node.js is only used at build time, FastAPI serves the built files).

All dates and times are office-local (`America/Lima`, UTC−05:00). Each room has a weekly
opening schedule (default 08:00–20:00 every day) plus optional per-date calendar exceptions;
reservations must lie within the room's effective opening on their date, last 15 minutes to
4 hours and use half-open intervals. Reservations can be rescheduled.

## Set up

Requires Python 3.12+ and Node.js with npm. Dependencies are installed from the configured
(offline) package managers:

    ./setup.sh

This creates `.venv/`, installs the Python and npm dependencies and builds the UI into
`frontend/dist/`.

## Start

    ./start.sh

Serves the UI at `http://127.0.0.1:8000/` and the JSON API under `/api`. Environment
variables: `HOST` (default `127.0.0.1`), `PORT` (default `8000`), `DATA_DIR` (default
`./data`, created if missing). All mutable data (the SQLite file `reservations.sqlite3`) lives
in `$DATA_DIR`.

## Reset

Stop the server and delete the data directory (`rm -rf data`, or your `$DATA_DIR`). The next
start recreates the database from `fixtures/seed.json` (rooms, reservations, schedules, exceptions).
The seed file itself is never modified. A data directory created from an older seed is not migrated:
reset it to pick up the current seed.

## Test

    ./setup.sh                      # once (installs test dependencies too)
    .venv/bin/python -m pytest      # backend API tests + browser end-to-end tests
    cd frontend && npm test         # React component tests (Vitest)

- `backend/tests/` — API tests (validation, error codes, domain rules, schedules, exceptions,
  rescheduling, persistence, reset).
- `e2e/` — Playwright (Chromium) tests that launch `./start.sh` on a free port with a
  temporary data directory and drive the real UI. They need the Playwright Chromium browser
  from the local browser cache (`PLAYWRIGHT_BROWSERS_PATH`).
- `frontend/src/App.test.tsx` — component tests with a mocked `fetch`.

## Layout

    backend/app/      FastAPI app (main.py routes, validation.py, db.py SQLite store, errors.py)
    frontend/src/     React UI (App.tsx, api.ts, feedback.tsx status/alert regions)
    fixtures/         seed.json (supplied data)
    setup.sh start.sh

## API summary

`GET /api/rooms`, `GET /api/rooms/{id}`, `POST /api/rooms`, `GET /api/availability`,
`GET /api/rooms/{id}/free-intervals`, `GET /api/reservations`, `GET /api/reservations/{id}`,
`POST /api/reservations`, `POST /api/reservations/{id}/cancel`, `PATCH /api/reservations/{id}`
(reschedule), `GET|PUT /api/rooms/{id}/schedule`, `GET /api/rooms/{id}/exceptions`,
`PUT|DELETE /api/rooms/{id}/exceptions/{date}`. Errors have the shape
`{"error":{"code","message","field"}}`.
