# Office rooms

A local meeting-room reservation app using FastAPI, SQLite, React and TypeScript. The Python server serves both the built browser application at `/` and the JSON API at `/api`. No external services are used.

## Set up and start

Requires Python 3.12+, `uv`, Node.js 22.12+ and npm. Dependencies are pinned in `uv.lock` and `frontend/package-lock.json`. In the supplied environment, package managers install from the offline cache.

```bash
./setup.sh
./start.sh
```

Open **http://127.0.0.1:8000**. Setup installs runtime and test dependencies and builds the frontend. Start runs the built application in the foreground; press Ctrl+C to stop it. Node is only needed for installation, building and browser tests.

To change the bind address, port or storage location:

```bash
HOST=127.0.0.1 PORT=8080 DATA_DIR=/tmp/my-office-rooms ./start.sh
```

Defaults are `HOST=127.0.0.1`, `PORT=8000`, and `DATA_DIR=./data`. Relative storage paths are resolved from the project root. Runtime database files are stored entirely inside `DATA_DIR`.

## Use

- **Find a room:** choose Date, Start time, End time and Attendees, then select Find rooms. Choose Book beside a room, enter a Title and select Confirm booking.
- **Reservations:** select Reservations date and Show reservations. Cancel releases an active booking and keeps its cancelled record in the table. Reschedule opens New date, New start time and New end time; Confirm reschedule moves the booking and displays the destination date. Rejected changes preserve the booking.
- **Rooms:** enter Room ID, Name and Capacity, then select Register room. Room details cannot be edited or deleted.
- **Room schedule:** choose Schedule room and Show schedule to see all seven weekdays and saved exceptions. Weekly schedules are configured through the API.
- **Exceptions:** choose the room, enter Exception date and Exception opening, then Save exception. Use comma-separated intervals such as `09:00-12:00, 14:00-18:00`; leave the text empty to close the room. Saving again replaces that date’s exception. Exception removal is available through the API.

The page starts on **2027-03-15**, a fixed date with seeded examples, regardless of the machine's clock. Every booking uses office-local time in **America/Lima (UTC−05:00)**. Native browser date/time controls may display in the browser's locale; values sent to the API are ISO dates and 24-hour `HH:MM`. Tables display 24-hour times. Rooms without a configured schedule open 08:00–20:00 daily. Room schedules and date exceptions may open between 06:00 and 22:00, including split hours and closed days. Exceptions override weekly hours. Touching intervals behave as one continuous opening. The entire booking must fit within effective opening hours; availability and free intervals use the same rule. Bookings use 15-minute increments and last at most four hours. An ending time can equal the next booking's starting time.

All controls work with the keyboard. Selecting Book focuses Title. Wide tables scroll horizontally on small screens; their containers are keyboard focusable. Pending requests, successful actions and empty results appear in a live status region, and server errors appear in an alert.

## Persistence and reset

On first start, `fixtures/seed.json` is copied into `DATA_DIR/rooms.sqlite3`. The fixture is never modified. Room registration, bookings, cancellations, rescheduling, weekly schedules, date exceptions and the reservation ID counter survive server restarts. Reads do not mutate the database. SQLite write transactions serialize room registration, bookings, rescheduling and opening-hour changes, including across concurrent server processes. A schedule or exception change (including deletion) that would strand an active reservation fails atomically with `opening_conflict`; cancelled reservations are ignored.

**Upgrading from the initial version:** old databases are not migrated or reseeded. Reset the data directory to load the new seed, including schedules and exceptions. Startup reports a clear error if the old schema is detected.

To reset the default data, stop the server, remove the storage directory, then restart:

```bash
rm -rf ./data
./start.sh
```

For a custom `DATA_DIR`, remove that directory instead while the server is stopped. This removes all locally added records and restores the seed on the next start.

## API

API responses are JSON except successful exception deletion (204, empty body). POST, PUT and PATCH bodies use `Content-Type: application/json`. Unknown fields, repeated JSON keys and unknown, empty or repeated query parameters are rejected. Errors have the form:

```json
{"error":{"code":"reservation_conflict","message":"This room is already booked during the requested time.","field":null}}
```

| Endpoint | Purpose |
| --- | --- |
| `GET /api/rooms` | List rooms by ID |
| `GET /api/rooms/{room_id}` | Get a room |
| `POST /api/rooms` | Register `{id,name,capacity}` |
| `GET /api/availability?date=2027-03-15&start=10:00&end=10:30&attendees=4` | Find available rooms |
| `GET /api/rooms/{room_id}/free-intervals?date=2027-03-15` | Get maximal free intervals within opening hours |
| `GET /api/reservations?date=2027-03-15` | List both statuses, optionally filtered by `room_id` |
| `GET /api/reservations/{reservation_id}` | Get a reservation |
| `POST /api/reservations` | Book `{room_id,date,start,end,title,attendees}` |
| `POST /api/reservations/{reservation_id}/cancel` | Cancel idempotently; no body or `{}` |
| `PATCH /api/reservations/{reservation_id}` | Change one or more of `{room_id,date,start,end,attendees}`; preserve ID, title and status |
| `GET /api/rooms/{room_id}/schedule` | Get the full weekly schedule, including defaults |
| `PUT /api/rooms/{room_id}/schedule` | Store `{weekly:{monday:[{start,end}],…,sunday:[]}}` with exactly all seven weekdays |
| `GET /api/rooms/{room_id}/exceptions` | List calendar exceptions by date |
| `PUT /api/rooms/{room_id}/exceptions/{date}` | Create/replace `{intervals:[{start,end},…]}`; `[]` closes the room |
| `DELETE /api/rooms/{room_id}/exceptions/{date}` | Remove the override and restore weekly hours; 204 with no body |

The precise domain and response contracts are in `requirements/initial.md` and `requirements/evolution.md`. Opening lists must be ordered, non-overlapping quarter-hour intervals within 06:00–22:00. Touching entries are stored separately but evaluated continuously. An empty or unknown-field PATCH is invalid; cancelled bookings return `reservation_cancelled`. There are intentionally no users, authentication or administrative permissions; run this as a local office tool.

## Build and test

After setup:

```bash
npm --prefix frontend run build
.venv/bin/pytest -q
PLAYWRIGHT_BROWSERS_PATH=/home/runner/cache/ms-playwright npm --prefix frontend test
```

The build type-checks all TypeScript and produces `frontend/dist`. Backend tests use isolated temporary SQLite databases. They cover exact response shapes, strict validation, time and capacity rules, overlaps, cancellation, free intervals, concurrent writes and read purity. Evolution tests cover seeded/default weekly hours, calendar overrides, touching intervals, split/closed days, strict validation, transactional opening conflicts (including exception deletion), partial rescheduling, self-overlap exclusion, immutable fields and competing writes. A process-level test runs `start.sh`, changes data, restarts it, and checks persistence and directory reset with custom HOST/PORT/DATA_DIR.

Browser tests launch the real built Python application with a disposable database through Playwright's web-server option. They cover keyboard booking/cancellation, registration, server errors, race conflicts, loading/empty states, mobile layout, schedule selection, calendar exception validation/persistence, and keyboard rescheduling with error recovery. Screenshots are written to `frontend/test-results`. Chromium is already provided at the cache path above in this environment. Outside it, use a locally installed Playwright-compatible Chromium and adjust `PLAYWRIGHT_BROWSERS_PATH`; setup never downloads browsers.

Tests do not use or change your normal application data. Backend tests expect the frontend to have been built first. To rebuild after editing frontend code, rerun the build command and restart the server.
