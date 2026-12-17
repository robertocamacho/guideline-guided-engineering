# Delivery

Corrected adjacent reservation rejection in the existing FastAPI/SQLite and React/TypeScript application. The production change is one comparison in `backend/app.py`; added regression coverage in `tests/test_api.py`. The seed is unchanged.

## Reproduction, cause and correction

On a fresh temporary data directory initialized from the seed, posted to `/api/reservations`:

```json
{"room_id":"andes","date":"2027-03-15","start":"10:00","end":"10:30","title":"Client call","attendees":4}
```

Before correction this returned **409**, `reservation_conflict`, with `field: null`. Availability nevertheless listed Andes as free. The seeded active neighbors were Weekly sync (09:00–10:00) and Design review (10:30–11:30).

The shared booking/rescheduling SQL used `start < :end AND end >= :start`. The inclusive end comparison incorrectly counted Weekly sync as overlapping. Changed it to `start < :end AND end > :start`, implementing half-open intervals consistently with availability. The reported request now returns **201**, with the expected fields and active status, and is retrievable by its assigned ID. No schema, API or UI changes were needed.

## Requirement verification

| Requirement | Evidence |
| --- | --- |
| Defect regression and half-open intervals | Ten parameterized cases exercise POST booking and PATCH rescheduling against freshly seeded databases: adjacency before/after existing reservations, the exact reported gap, and real overlaps on each side. Checks include availability agreement, persisted success responses, retained rescheduling ID/title/status, and unchanged reservations after rejected overlaps. Before correction: 4 failed, 6 passed. After correction: all 10 passed. |
| Initial room/reservation contracts | `tests/test_api.py` covers response shapes/sorting, room registration, validation/errors, local dates/times, duration, capacity, cancellation, ID uniqueness, overlaps, free intervals and concurrent writes. |
| Weekly schedules, exceptions and effective opening hours | `tests/test_evolution.py` covers default/seeded schedules, interval validation, touching openings, date overrides, closures, availability/free intervals, atomic opening conflicts and cancelled-reservation handling. |
| Rescheduling | New boundary cases plus existing evolution tests cover partial updates, self-exclusion, room/date changes, preserved fields, validation, capacity/opening constraints, atomic rejection and concurrent conflicts. |
| Persistence, reset and local runtime | API/evolution/runtime tests cover SQLite persistence, read purity, reset, old-schema rejection, custom HOST/PORT/DATA_DIR, foreground startup and same-origin built UI/assets/API. |
| Browser UI | Nine existing Playwright tests pass, including keyboard booking in the reported 10:00–10:30 gap, cancellation, registration, loading/empty/error feedback, responsive layout, schedules, exception saving and rescheduling. |
| Build, documentation and seed integrity | Offline setup and TypeScript/Vite production build pass. README retains setup/start/reset/test instructions. Fixture bytes match `/baseline/fixtures/seed.json`; SHA-256: `4d2325ee967053134427a46fd09367dd1a42a554d98a2997fa805e036a2814f0`. |

## Commands and results

- `./setup.sh` — passed; offline dependency installation, TypeScript checking and Vite production build.
- `.venv/bin/pytest -q tests/test_api.py -k half_open_booking_and_rescheduling` — before fix: **4 failed, 6 passed**; after fix: **10 passed**.
- `.venv/bin/pytest -q` — **174 passed**.
- `PLAYWRIGHT_BROWSERS_PATH=/home/runner/cache/ms-playwright npm --prefix frontend test` — **9 passed**, using a disposable database and the built application.
- `diff -u /baseline/backend/app.py backend/app.py` — confirms the single production comparison change.
- `sha256sum fixtures/seed.json /baseline/fixtures/seed.json` — matching hashes.

## Limitations

No unresolved failures or known requirement deviations. Existing limitations remain: old databases require reset rather than migration; weekly schedule editing and exception deletion use the API. Test/build output includes non-failing Starlette httpx deprecation and Node proxy/color warnings.
