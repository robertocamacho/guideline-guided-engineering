# Meeting-room reservations

A small local web application for registering meeting rooms, finding free rooms and booking or
cancelling them. FastAPI + SQLite backend, React + TypeScript frontend (built to static files and
served by the backend; Node.js is only needed to build). All times are local to `America/Lima`.

## Set up

Requires Python 3.12, [uv](https://docs.astral.sh/uv/) and Node.js 22 with npm.

```sh
./setup.sh      # uv sync --frozen, npm ci, and builds the UI into frontend/dist
```

Dependencies are installed from the configured (offline) package cache.

## Start

```sh
./start.sh      # serves http://127.0.0.1:8000
```

Environment variables: `HOST` (default `127.0.0.1`), `PORT` (default `8000`), `DATA_DIR`
(default `./data`, created if missing). Every piece of mutable data lives in `$DATA_DIR`
(`meeting_rooms.sqlite3`). On first start the database is created from `fixtures/seed.json`.

## Reset

Stop the server and delete the data directory (`rm -rf ./data`, or your `$DATA_DIR`). The next
start re-creates the database from the seed.

## Test

```sh
uv run pytest                          # backend tests
uv run ruff check . && uv run ruff format --check .
uv run mypy .
cd frontend
npm test                               # Vitest component tests
npm run coverage                       # same, with coverage
npm run lint && npm run typecheck && npm run format:check
npm run e2e                            # Playwright; starts ../start.sh on a temporary data dir
```

`npm run e2e` needs the Playwright Chromium browser from the offline cache and a built UI
(`./setup.sh`).

## API summary

`GET/POST /api/rooms`, `GET /api/rooms/{id}`, `GET /api/availability`,
`GET /api/rooms/{id}/free-intervals`, `GET/POST /api/reservations`,
`GET/PATCH /api/reservations/{id}` (PATCH reschedules), `POST /api/reservations/{id}/cancel`,
`GET/PUT /api/rooms/{id}/schedule`, `GET /api/rooms/{id}/exceptions`,
`PUT/DELETE /api/rooms/{id}/exceptions/{date}`. Errors have the shape
`{"error": {"code", "message", "field"}}`.

Rooms have a weekly opening schedule (default `08:00-20:00` every day) and optional per-date
exceptions; both are used for booking, rescheduling, availability and free intervals.
A data directory created by an older version is not migrated: delete it to load the current seed.

Layout: `backend/` (API, validation, SQLite store), `tests/` (pytest), `frontend/` (React app,
Vitest tests in `src/`, Playwright tests in `e2e/`), `fixtures/seed.json` (seed data).
