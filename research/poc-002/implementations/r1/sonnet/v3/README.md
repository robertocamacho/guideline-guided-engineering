# Meeting-room reservations

A small local web application for office staff to register meeting rooms, find free rooms and book
or cancel them. Backend: Python 3.12, FastAPI, SQLite. Frontend: TypeScript, React, built with Vite
and served by the backend (Node.js is only needed to build). All times are local to the office
(`America/Lima`, UTC−05:00, no daylight saving); nothing depends on the machine's clock or time
zone.

## Set up, start, reset

```bash
bash setup.sh   # uv sync (Python deps) + npm ci + build of the UI into frontend/dist; offline
bash start.sh   # serves http://127.0.0.1:8000 in the foreground
```

| Variable   | Default     | Meaning                                                      |
| ---------- | ----------- | ------------------------------------------------------------ |
| `HOST`     | `127.0.0.1` | Listen address                                               |
| `PORT`     | `8000`      | Listen port                                                  |
| `DATA_DIR` | `./data`    | Directory holding **all** mutable data (created if missing)  |

On the first start with an empty `DATA_DIR` the SQLite database
(`$DATA_DIR/meeting-rooms.sqlite3`) is created from `fixtures/seed.json`. Data survives restarts.
**To reset to the seed, stop the server and delete `$DATA_DIR`**; the next start re-seeds. The
fixture itself is never modified.

## Test

```bash
uv run pytest                      # backend: unit, API/contract and persistence tests (real SQLite in a temp dir)
uv run ruff check . && uv run ruff format --check . && uv run mypy . && uv run lint-imports

cd frontend
npm test                           # component and client tests (Vitest, Testing Library)
npm run lint && npm run typecheck && npm run format:check
npm run e2e                        # Playwright end-to-end tests; starts ./start.sh on port 8123 with a fresh data dir
                                   # (requires the UI to be built: bash setup.sh)

bash quality/checks.sh signals|coverage|security|docs   # engineering checks
```

## Where things are

| Responsibility | Location |
| --- | --- |
| Domain vocabulary and rules: intervals (single definition of "overlaps"), `RoomCalendar` (single definition of a room's effective opening: weekly schedule + exceptions), opening/duration/capacity checks, free intervals, date/time formats | `meeting_rooms/domain.py` |
| Controlled error vocabulary (`ErrorCode`, `AppError`) | `meeting_rooms/errors.py` |
| Input validation at the API boundary (query strings, JSON bodies) → typed commands | `meeting_rooms/parsing.py` |
| Use cases and transactions | `meeting_rooms/service.py` |
| SQLite schema, SQL, row mapping, transactions | `meeting_rooms/repository.py` |
| First-start seeding | `meeting_rooms/seed.py` |
| HTTP routes (rooms, reservations, calendars) / exchange contract / error rendering / foreign-origin guard | `api.py` / `schemas.py` / `http_errors.py` / `origin_guard.py` |
| Application assembly, static UI | `meeting_rooms/main.py` |
| UI: sections, API client, feedback regions, user-facing text | `frontend/src/components`, `src/api`, `src/feedback.tsx`, `src/i18n/en.ts` |

Import direction is enforced by an import-linter contract in `pyproject.toml`
(`main` → `api`/`origin_guard` → `service`/`seed` → `http_errors` → `parsing`/`repository`/`schemas` → `domain` → `errors`).

Likely change points: a rule such as the default opening hours, the 06:00–22:00 schedule window or
the maximum duration (`domain.py` constants, `check_bookable`, `check_query_window`,
`RoomCalendar`); new error codes (`errors.py` + `http_errors.STATUS_BY_CODE`); a new field (parsing,
schema, repository mapping, UI types); another UI language (implement `Messages` in a new file under
`frontend/src/i18n/` and select it in `i18n/index.ts`).

## API summary and validation rules

`GET /api/rooms`, `GET /api/rooms/{id}`, `POST /api/rooms`, `GET /api/availability`,
`GET /api/rooms/{id}/free-intervals`, `GET /api/reservations`, `GET /api/reservations/{id}`,
`POST /api/reservations`, `POST /api/reservations/{id}/cancel`, as specified in
`requirements/initial.md`; and, from `requirements/evolution.md`, `GET|PUT /api/rooms/{id}/schedule`,
`GET /api/rooms/{id}/exceptions`, `PUT|DELETE /api/rooms/{id}/exceptions/{date}` and
`PATCH /api/reservations/{id}` (reschedule). Every error is `{"error":{"code","message","field"}}`.

Rules enforced by the API regardless of the UI:

- Query parameters: all required ones present, none repeated, empty or unknown. `attendees` is
  digits only, 1 to 999,999,999. Bodies: one JSON object, no duplicate keys, no unknown fields, no
  `NaN`/`Infinity`; booleans and floats are not integers.
- Dates `YYYY-MM-DD` (real calendar dates, 2000–2099); times `HH:MM` on 00/15/30/45; `start` before
  `end` (else `invalid_request` on `end`).
- Room `id`: 2–32 of `a-z`, `0-9`, single hyphens, starting and ending alphanumeric; `name` 1–80 and
  reservation `title` 1–120 characters after trimming (stored trimmed); `capacity` 1–200.
- Opening hours are the room's effective opening on the date: the exception of that date if there is
  one, else the weekly schedule of its weekday, else the default `08:00–20:00`. A reservation must lie
  within it (it may span touching intervals). Duration 15 minutes to 4 hours, attendees ≤ capacity,
  no overlap with an active reservation of the same room.
- Schedules and exceptions: all seven weekdays and nothing else; intervals inside 06:00–22:00,
  ordered by start, not overlapping (touching allowed), errors on field `weekly` / `intervals` /
  `date`. A change that would leave an active reservation outside the new opening is rejected with
  `409 opening_conflict` and stores nothing; cancelled reservations are ignored.
- Availability queries must lie within 06:00–22:00 (and the duration rule); a room is available only
  if it is open for the whole interval on that date.
- Rescheduling (`PATCH`): one or more of `room_id`, `date`, `start`, `end`, `attendees`; the result is
  checked like a new reservation, ignoring the reservation's own previous time; a cancelled
  reservation gives `409 reservation_cancelled`.
- Order of checks for a booking: syntax (`invalid_request`) → room exists → hours/duration → capacity → conflict.
  Rescheduling: syntax → reservation exists → `end` after `start` → not cancelled → room exists → hours/duration → capacity → conflict.
- A data directory created before the evolution (without schedule tables) is not migrated: delete
  `$DATA_DIR` to reset it to the new seed.
- `POST` requests that carry a foreign `Origin` (host different from `Host`) or
  `Sec-Fetch-Site: cross-site` are rejected with `403 foreign_origin`; requests without those
  headers (scripts, curl) are accepted. No CORS headers are ever sent.

## Architecture Decisions

**AD-1 — Preventing overlapping reservations: transactional check vs. database constraint.**
Chosen: a `BEGIN IMMEDIATE` transaction that reads the active intervals of the room and date,
applies `domain.is_free` and inserts. SQLite serializes writers, so concurrent or repeated requests
cannot both pass the check, and the "overlaps" rule has exactly one definition (`Interval.overlaps`).
Alternative: encode overlap in SQL (trigger or exclusion-like constraint) — enforced even for rogue
writers, but duplicates the rule in SQL and is harder to evolve. Verified by concurrent-booking tests.

**AD-2 — Reservation ids.** Chosen: `r-NNN` derived from the table's `AUTOINCREMENT` sequence (never
reused by SQLite, even after deletes), not stored separately; the seed's `r-001`…`r-009` map to
sequence 1…9. Alternative: random UUIDs — no coordination needed but unreadable and inconsistent
with the seed. Only canonical ids (`r-001`, not `r-1`) resolve.

**AD-3 — One page-wide `status` and one `alert` region.** All sections report through a single pair of
live regions, so assistive technology and tests see exactly one of each and the latest outcome wins.
Alternative: a region per section — closer to the data but ambiguous for the required roles.

**AD-4 — Storing room calendars: JSON aggregates vs. one row per interval.** Chosen: one
`room_schedules` row per configured room (weekly schedule as JSON of minute pairs; no row = default
schedule) and one `calendar_exceptions` row per room and date. A schedule or an exception is always
read and replaced whole, never queried by interval, and an empty list (closed date) needs no marker
row. Alternative: child tables with one row per interval — queryable in SQL, but needs marker rows
for "configured but closed", multi-row replacement and re-assembly, for queries nobody makes.

**AD-5 — Guarding existing reservations on calendar changes.** Chosen: inside the same `BEGIN IMMEDIATE`
transaction as the change, load the room's active reservations and check each against the *proposed*
`RoomCalendar` with `fits_opening` (one definition of "within opening"). A reservation and a calendar
change therefore cannot interleave. Alternative: only check the dates the change touches — cheaper
for exceptions but needs per-weekday date arithmetic for schedules; the full scan is simpler and
rooms hold few reservations.

## Design Decisions

- The UI shows exceptions only through the `status` message after saving and the effect on searches
  (the requirements ask for the weekly table only). `Reschedule` fields start empty and show the
  current values as placeholders; blank fields are not sent, so they keep their value. A rescheduled
  row stays in the list in place (with its new values) until the list is shown again.
- A reschedule may change the room only through the API; the UI offers date and times.

- Validation lives in `parsing.py` (hand-written, strict) rather than pydantic request models, because
  the contract needs its own error codes, field names and strictness (e.g. `true` is not an integer).
  Pydantic is used for response shapes (`schemas.py`) so field sets are exact.
- The store is a concrete SQLite module, not an interface: there is one persistence technology and
  tests use a real temporary database.
- SQLite runs with the default rollback journal (no WAL) so a read never writes to `$DATA_DIR`.
- Date and time inputs in the UI are plain text fields with `YYYY-MM-DD` / `HH:MM` placeholders, so
  every value reaches the API, which is the single authority on validity and returns the message shown
  in the alert region.
- After a booking the UI removes the booked room from the displayed results and silently reloads the
  reservations list if it shows that date.
- Interactive API docs and the OpenAPI schema are disabled; the server exposes only `/api` and the built UI.
