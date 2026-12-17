# Meeting rooms

A local meeting-room reservation app for shared office staff. FastAPI serves a React and TypeScript page and a JSON API from the same origin. SQLite stores rooms, weekly schedules, calendar exceptions and the complete reservation history. No accounts or external services are used.

## Set up and run

Requires the supplied Python 3.12/uv and Node.js 22/npm toolchains and their configured offline package caches.

```sh
./setup.sh
./start.sh
```

Open `http://127.0.0.1:8000`. Setup installs locked dependencies, generates the shared browser contract and builds the frontend. Start runs the built app in the foreground; Node.js is not used at runtime.

Environment overrides:

```sh
HOST=127.0.0.1 PORT=8080 DATA_DIR=/tmp/office-data ./start.sh
```

Defaults are `HOST=127.0.0.1`, `PORT=8000`, and `DATA_DIR=./data`. Relative data paths resolve from the project root. SQLite and its temporary transaction journal live inside that directory. On first start, schema creation and loading [the unchanged seed](fixtures/seed.json) run atomically. Existing databases from this version are retained across restarts. **Databases created by the previous version must be reset**; startup reports that a reset is required and does not migrate or replace them.

To reset, stop the process and delete the selected data directory, then start again. For the default directory:

```sh
rm -rf ./data
./start.sh
```

## Use and API contract

The page registers immutable rooms, searches availability, books a selected room and lists, reschedules or cancels reservations. Select a `Schedule room` and choose `Show schedule` to view the seven weekdays. `Exception opening` accepts comma-separated ranges such as `09:00-12:00, 14:00-18:00`; empty text closes that date. Exceptions replace the entire date's opening. Weekly editing and exception listing/deletion are available through the API. Active reservation rows offer `Reschedule`; changes to date and times update the row, including its date. A moved row stays visible until the next listing request. All controls have visible labels and native keyboard interaction. The initial date is the seed's example date, `2027-03-15`, rather than the machine's current date. Results show the submitted date and interval; editing a search field requires another search.

All dates and times are office-local in **America/Lima (UTC−05:00)**. Dates use `YYYY-MM-DD`, years 2000–2099; times use `HH:MM` on quarter hours. Unconfigured and newly registered rooms open daily from 08:00 to 20:00. Each room can have a seven-day schedule, with an empty weekday meaning closed. A calendar exception takes precedence over that weekday, including explicit closure. Opening intervals are ordered, non-overlapping quarter-hour ranges within 06:00–22:00; touching ranges behave as one continuous opening. A reservation must fit entirely within its room's effective opening. Availability queries use the 06:00–22:00 window and filter rooms by effective opening; free intervals stay inside those openings and merge touching free time. Bookings last 15–240 minutes, fit in one day and cannot exceed room capacity. Occupancy is half-open: `[start, end)`, so touching bookings are permitted. Cancelled reservations remain in history and release their occupied time; repeated cancellation changes nothing. Reads never change stored data.

Room IDs use lowercase letters/digits separated by single hyphens, 2–32 characters. Names are trimmed to 1–80 characters, capacities are integers 1–200, titles are trimmed to 1–120 characters, and attendees are positive integers. The server validates every request and rejects unknown, empty or repeated fields and query parameters. JSON numbers are subject to Python's standard parser range.

The exact endpoint, field and error definitions are in [the initial API requirements](requirements/initial.md#http-api) and [the evolution requirements](requirements/evolution.md). JSON requests use `Content-Type: application/json`; cancellation accepts no body or `{}`. Error responses always use `{"error":{"code","message","field"}}`. Clients should use stable codes, not message matching. Additional operational codes are `origin_not_allowed` (403), `http_error` (404/405), `storage_unavailable` (503 for SQLite lock contention), and `internal_error` (500, safe message with server-side exception logging). Schedule/exception changes that would exclude any active reservation return `409 opening_conflict` without writing. `PATCH /api/reservations/{id}` accepts one or more of `room_id`, `date`, `start`, `end`, `attendees`; identity, title and status are retained. A cancelled reservation returns `409 reservation_cancelled`; rejected moves retain every previous value. Exception deletion returns an empty 204, or `404 exception_not_found` for an absent override. There are no application retries. Foreign `Origin` headers and `Sec-Fetch-Site: cross-site` are rejected for state-changing requests; no CORS access is enabled. Command-line requests without those headers are accepted.

Example availability query:

```sh
curl 'http://127.0.0.1:8000/api/availability?date=2027-03-15&start=10:00&end=10:30&attendees=4'
```

## Responsibilities and likely change points

| Location | Responsibility |
| --- | --- |
| [contracts.py](meeting_rooms/contracts.py) | Exact exchange models, formats, booking time rules and maximal free intervals |
| [validation.py](meeting_rooms/validation.py) | Strict JSON/query boundary parsing and repeated-key detection |
| [service.py](meeting_rooms/service.py) | Atomic registration, booking, rescheduling, cancellation and opening-change decisions |
| [openings.py](meeting_rooms/openings.py) | Default schedule, exception precedence and whole-interval containment |
| [persistence.py](meeting_rooms/persistence.py) | SQLite schema, row mapping, initialization and transaction ownership |
| [api.py](meeting_rooms/api.py) | HTTP routes, error serialization, origin checks and static serving |
| [export_contracts.py](meeting_rooms/export_contracts.py) | Generate response types and finite error codes for the browser |
| [frontend/src](frontend/src) | One component per user flow; shared request feedback and native input controls |
| [en.ts](frontend/src/en.ts) | English UI resource, including accessible names and fallback messages |

Change room/time rules in the contracts and service, storage queries in persistence, and UI flows in their respective panels. Regenerate browser types with `uv run python -m meeting_rooms.export_contracts`; the contract test detects drift. The generator intentionally handles only the JSON Schema subset used by these contracts. No third-party runtime dependency was added to the supplied manifests.

## Architecture Decisions

1. **Direct SQLite versus an ORM.** Both fit this product. Direct `sqlite3` keeps the small fixed schema and explicit queries visible without adding an ORM dependency or migrations framework. A concrete `Store` owns connections and a `Session` owns row operations; service code contains no SQL. This evolution deliberately requires resetting databases from the previous seed, as specified.
2. **Write transactions versus database overlap triggers.** Either can prevent concurrent overlaps. `BEGIN IMMEDIATE` is acquired before checking room capacity and occupancy and held through insertion or update, including schedule and exception replacements. Rescheduling checks overlap with other active ids, excluding its own id. This keeps booking rejection decisions in the service and shares one parameterized half-open occupancy predicate between booking and search. SQLite coordinates writers across connections and processes; readers use consistent read transactions. Ten-second lock contention results in a classified 503, without retry. Initialization also takes the writer lock before inspecting the schema.
3. **Generated exchange types versus maintaining parallel definitions.** Python response models generate browser TypeScript types. This avoids contract drift while keeping internal persistence rows out of the browser. Real API tests assert exact fields and a generation test checks the committed declarations.

4. **Opening documents versus normalized interval rows.** Both support the small fixed calendar model. Validated JSON documents in SQLite match whole-week and whole-date reads/replacements and preserve touching intervals exactly. A primary key owns each room/week or room/date document. A stored empty exception differs from absence. Domain code consumes typed schedules and exceptions; it never handles JSON or SQL. All conflict checks happen before writes under the same writer lock as bookings.
5. **Update versus cancel and recreate for rescheduling.** Updating editable columns in place keeps the required identity, title and status, preserves history semantics, and makes rejected moves atomic. Creating a replacement would require another identity/history policy and does not fit the contract.

### Design Decisions

Each UI panel owns its request and local results; no global state library is needed. Booking uses the successful search's immutable details and displays them beside the results. React renders room names and titles as text. UUID identities and retained cancellation history prevent reusing reservation identities.

Metric review: the application factory is a cohesive route-composition unit, and its reported complexity includes nested route handlers. The factory now composes fifteen API endpoints and static serving; nested route handlers account for the complexity signal. A router split remains viable if independent route ownership emerges; the current route declarations remain short and contain no domain policy. The main UI panels and schedule panel exceed the 60-line function signal because they keep each form, feedback and table together in JSX; each remains below the 240-line file signal. The rescheduling form is separate because it owns a distinct edit interaction; the reservation panel owns the listing and mutation results. The existing 300-line App test file receives only a scoped table selector correction; unrelated test reorganization is deferred. SQLite's `Session` class is reported by the function-length scanner as a class, though its individual methods are short. These signals were reviewed without disabling checks.

## Tests and engineering checks

Run setup first so the built UI exists. Playwright uses the browser already installed in the supplied cache and starts its own real FastAPI server with disposable seeded SQLite.

```sh
uv run ruff check .
uv run ruff format --check .
uv run mypy .
uv run pytest
cd frontend
npm run lint
npm run typecheck
npm run format:check
npm test
npm run build
npm run e2e
cd ..
bash quality/checks.sh signals
CRITICAL_PATHS='meeting_rooms/*.py frontend/src/*.tsx frontend/src/api.ts' bash quality/checks.sh coverage
bash quality/checks.sh security
bash quality/checks.sh docs
```

T1 covers essential positive, rejection and invariant cases with real temporary SQLite. T2 expands calendar/time boundaries, overlap shapes, strict parsing, duplicate and concurrent requests, storage errors, durability, reset, HTTP contracts and frontend error recovery. Evolution tests add document validation, exception precedence, conflict rollback, cancelled moves, self-overlap exclusion, smaller destination rooms, extended opening boundaries and concurrent booking/opening/move races. Byte comparisons verify that reads and rejected changes leave the database unchanged. Browser tests cover registration, finding/booking/cancellation, viewing schedules, saving exceptions and rescheduling with error recovery. Frontend unit tests substitute only the network boundary; browser and backend integration tests use the real app and database. Runtime tests start and stop the delivered script, verify the built page, restart against the same directory, then reset it. No users, authorization or tenant-isolation features exist, so authorization testing is not applicable; origin protections are tested.

Coverage reports, change diffs and CycloneDX inventories are written to `/tmp/quality-reports` by the checks. In this offline environment advisory databases are unavailable: vulnerability audits are explicitly **not run**, rather than reported as clean. See [DELIVERY.md](DELIVERY.md) for the recorded commands, acceptance evidence and limitations. This product makes no ASVS conformance claim.

The adjacent-booking regression in [test_adjacent_booking.py](tests/test_adjacent_booking.py) checks the seeded Andes gap at 10:00–10:30 through booking, availability and rescheduling, plus touching and overlapping occupancy boundaries. The browser suite books that same gap. Occupancy requires both `existing.start < requested.end` and `existing.end > requested.start`.

The supplied coverage wrapper's critical-path filtering expands globs and retains only its final repeated include. To inspect the full critical subset, use the same reports and pass all file names to one `diff-cover --include` option, as recorded in the delivery evidence. The ordinary full coverage reports are unaffected.
