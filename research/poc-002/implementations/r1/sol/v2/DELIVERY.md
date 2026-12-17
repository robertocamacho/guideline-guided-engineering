# Delivery

Corrected adjacent booking rejection with a single comparison change in `backend/storage.py`. Added API regression coverage for booking and rescheduling. The UI, API contracts, dependencies and lockfiles are unchanged.

## Reproduction, cause and correction

Using FastAPI TestClient with a fresh temporary database initialized from the seed, posted:

```json
{"room_id":"andes","date":"2027-03-15","start":"10:00","end":"10:30","title":"Client call","attendees":4}
```

Before correction this returned `409 reservation_conflict`, even though availability listed Andes as free. The active neighbors were Weekly sync (09:00–10:00) and Design review (10:30–11:30).

The shared booking/rescheduling SQL predicate used `start < :end AND end >= :start`. The inclusive second comparison incorrectly counted an existing reservation ending exactly at the requested start as overlapping. Changed it to `end > :start`, implementing half-open intervals consistently with availability. Room/date/status filters, rescheduling self-exclusion and transactional locking are preserved.

The same fresh-seed request now returns `201` with an active Client call reservation. Before correction, the new regression selection produced **3 failures and 1 pass**; after correction, **all 4 cases pass**.

## Requirement verification

| Requirement | Evidence |
| --- | --- |
| Reported adjacent booking succeeds without disturbing neighbors | `test_book_seed_gap_between_adjacent_reservations` checks availability, the exact reported request and response, retrieval, unchanged neighboring reservations, remaining free intervals and rejection of a duplicate booking. |
| Half-open boundaries also apply when rescheduling | `test_reschedule_adjacent_to_seed_reservations` covers 08:30–09:00, 10:00–10:30 and 11:30–12:00 against seeded neighbors, checking persisted values and preserved identity/title/status. |
| Initial room, reservation, validation, capacity, overlap and cancellation rules | Retained `tests/test_api.py` coverage passes, including true overlap shapes, exact boundaries, rejection without mutation and simultaneous booking serialization. |
| Weekly schedules, exceptions, effective openings and atomic rescheduling | Retained `tests/test_evolution.py` coverage passes, including opening conflicts, rollback, self-exclusion, cancelled reservations and persistence. |
| Browser workflows, accessibility feedback and responsive layout | Vitest and Playwright suites pass for registration, search, booking/cancellation, schedule/exception management, rescheduling, keyboard use, mobile width and error recovery. |
| Build, local runtime, SQLite seed/persistence/reset | `./setup.sh` and production build pass; `tests/test_runtime.py` verifies built assets, launcher, restart persistence and reset. Seed SHA-256 matches the read-only baseline: `4d2325ee967053134427a46fd09367dd1a42a554d98a2997fa805e036a2814f0`. |

## Commands and results

- `./setup.sh`: locked dependency installation and production build passed.
- `uv run pytest -q tests/test_api.py::test_book_seed_gap_between_adjacent_reservations tests/test_evolution.py::test_reschedule_adjacent_to_seed_reservations`: 4 passed after correction (3 failed, 1 passed before correction).
- `uv run pytest --cov=backend --cov-report=term-missing`: final run **153 passed**, **99%** backend coverage; storage coverage **100%**.
- `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy .`: passed.
- `uv run radon cc -s .`: completed; backend complexity at most **9 (B)**. This command also scans dependency Python files under node_modules.
- `npm run build --prefix frontend`: TypeScript and production build passed.
- `npm test --prefix frontend`, `npm run coverage --prefix frontend`: **13 passed** each; coverage **95.95% statements**, **86.27% branches**, **98.13% lines**.
- `npm run lint --prefix frontend`, `npm run typecheck --prefix frontend`, `npm run format:check --prefix frontend`: passed.
- `npm run measure --prefix frontend`: completed with **0 errors**, **202 intentional measurement warnings**, maximum reported complexity **9**.
- `npm run e2e --prefix frontend`: **5 Playwright tests passed** against the built application.

An initial full pytest run timed out waiting for the runtime test's restart. The isolated retry (`uv run pytest tests/test_runtime.py -q`) passed, followed by the successful full coverage run above. No timeout-related code change was made.

## Limitations

No unresolved check failures or requirement deviations. Existing scope remains local SQLite operation without authentication or live updates; databases from the earlier seed still require the documented reset.
