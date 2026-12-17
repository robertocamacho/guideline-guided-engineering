# Gather — meeting-room reservations

A local office tool for registering rooms, finding available space, booking and rescheduling meetings, managing opening hours and cancelling reservations. Built with Python 3.12, FastAPI, SQLite, React and TypeScript. FastAPI serves the built browser UI at `/` and JSON endpoints under `/api` from the same origin. No external services or runtime network access are needed.

## Set up and start

From the project root, using the supplied offline package cache:

```sh
./setup.sh
./start.sh
```

Setup installs the locked Python and npm dependencies and builds the frontend. It is non-interactive. Open `http://127.0.0.1:8000`. The launcher runs in the foreground; stop it with Ctrl+C. Node is needed for setup and frontend checks, but Python serves the application.

The launcher accepts environment variables:

```sh
HOST=127.0.0.1 PORT=9000 DATA_DIR=/absolute/path/to/office-data ./start.sh
```

Defaults are `HOST=127.0.0.1`, `PORT=8000`, and `DATA_DIR=./data`. Relative data paths resolve from the project root. The directory is created automatically. All mutable application records and SQLite journal files live there, in or alongside `reservations.sqlite3`.

## Data and behavior

The first start initializes a database from the unchanged `fixtures/seed.json`. Subsequent starts preserve registered rooms, weekly schedules, calendar exceptions, reservations and cancellations. Databases created by the previous product version are not migrated; reset the data directory to load the new seed and schema. To reset, stop the server and delete the chosen `DATA_DIR`, or move it aside (for example, `mv ./data ./data-backup`); the next start loads the seed again.

Dates and times represent office-local time in `America/Lima` (UTC−05:00). No current-date defaults or clock-based restrictions are used. The page initially selects **2027-03-15** to make the seed examples easy to explore. Browser date/time controls may display the browser's preferred format; HTTP values always use ISO dates and 24-hour `HH:MM` times.

Rooms without a configured schedule open every day from 08:00 to 20:00. Each room can instead have its own weekly intervals between 06:00 and 22:00, including closed weekdays. A calendar exception replaces the weekly hours on its date; an empty list closes the room. Touching opening intervals count as continuous opening. Bookings, availability and free intervals use these effective hours. Schedule and exception changes (including deletion) reject any change that would exclude an active booking. Bookings use 15-minute steps, last 15 minutes to 4 hours, and must fit the room's capacity. Endpoints use half-open intervals, so consecutive bookings may share an endpoint. Cancelled bookings remain visible and release their time. Cancellation is idempotent.

Use **Find rooms**, choose **Book** next to a result, then enter a **Title** and confirm. The selected result keeps the date, time and group size from its search, even if search controls are subsequently edited. Use **Show reservations** to refresh the selected day's list. An active row's **Reschedule** action lets you change the date and times; successful changes remain visible with their explicit date until the next refresh. The API also supports moving rooms and changing attendees while preserving the reservation's ID, title and status. Cancelled reservations cannot be rescheduled.

Choose **Schedule room** and **Show schedule** to see all seven weekdays and existing exceptions. Enter an **Exception date** and **Exception opening** such as `09:00-12:00, 14:00-18:00`, then **Save exception** to create or replace that date. Leave opening empty for a closure. **Remove exception** restores weekly hours. Weekly schedules are updated through the API. Requests announce loading, empty results, success and server errors. Every form and action supports keyboard navigation.

## API

The exact contracts are in `requirements/initial.md` and `requirements/evolution.md`. Available endpoints:

- `GET /api/rooms`, `GET /api/rooms/{room_id}`, `POST /api/rooms`
- `GET /api/availability?date=2027-03-15&start=10:00&end=10:30&attendees=4`
- `GET /api/rooms/{room_id}/free-intervals?date=2027-03-15`
- `GET /api/reservations?date=2027-03-15` (optional `room_id`)
- `GET /api/reservations/{reservation_id}`, `POST /api/reservations`
- `POST /api/reservations/{reservation_id}/cancel` (no body or `{}`)
- `GET` / `PUT /api/rooms/{room_id}/schedule`; PUT body `{"weekly":{"monday":[{"start":"08:00","end":"20:00"}], …}}` contains exactly all seven lowercase weekdays
- `GET /api/rooms/{room_id}/exceptions`
- `PUT /api/rooms/{room_id}/exceptions/{date}` with `{"intervals":[{"start":"09:00","end":"12:00"}]}`; `DELETE` at the same path returns an empty 204 response
- `PATCH /api/reservations/{reservation_id}` with one or more of `room_id`, `date`, `start`, `end`, `attendees`

POST, PUT and PATCH bodies must use `application/json`. Validation rejects unknown, repeated, empty, missing and malformed fields/parameters. Errors contain `{"error":{"code","message","field"}}`. Clients should use stable error codes rather than message text. SQLite write transactions serialize conflict checks and writes, preventing double bookings across simultaneous requests. Reservation IDs use a persistent, increasing sequence and are never reused within a database. Reads do not update stored records.

## Build, test and measure

Run setup before tests, because runtime and browser tests exercise the production build:

```sh
./setup.sh
uv run pytest --cov=backend --cov-report=term-missing
uv run ruff check .
uv run ruff format --check .
uv run mypy .
uv run radon cc -s .

cd frontend
npm run build
npm test
npm run coverage
npm run lint
npm run typecheck
npm run format:check
npm run measure
npm run e2e
```

Playwright uses the locally cached Chromium supplied by the environment (`PLAYWRIGHT_BROWSERS_PATH`), starts its own FastAPI server on port 8123, and creates an isolated temporary data directory. Pytest runtime tests start and stop their own servers on available local ports. Tests do not use the normal `./data` directory. Browser screenshots are written to `frontend/test-results/`. On an environment without cached Chromium, provide a compatible locally installed Playwright browser before running e2e tests.

Measurement ESLint rules intentionally report every function's complexity and size as warnings; normal `npm run lint` is the separate correctness check. Coverage reports go to `frontend/coverage/` and the Python coverage database. The application is designed for one local office and uses SQLite write serialization; it has no live push updates, authentication, room editing or deletion.
