# Delivery — defect correction: adjacent booking rejected

## Reproduction
After a fresh seed, `POST /api/reservations` with `{room_id: andes, date: 2027-03-15, start: 10:00, end: 10:30, title: "Client call", attendees: 4}`
returned `409 reservation_conflict` (reproduced through the app with a fresh data directory).

## Cause
`Database.create_reservation` (`backend/app/db.py`) detected overlaps with `start < new_end AND "end" >= new_start`.
The `>=` treats intervals as closed, so a reservation ending exactly at the new start (`Weekly sync`, 09:00–10:00) counted as a clash.
The reschedule path already used the correct half-open test (`"end" > ?`).

## Correction
One-character change in the create path: `"end" >= ?` → `"end" > ?`. Nothing else was changed.

## Verification
- New regression test `test_regression_adjacent_booking_against_seed` (`backend/tests/test_api.py`): the exact reported booking returns 201
  and real overlaps with the seed reservations (09:30–10:30, 10:15–10:45, 10:00–10:45, 09:45–10:15) still return 409 `reservation_conflict`.
- With the fix temporarily reverted, the new test fails, and so do two pre-existing tests that cover the same rule
  (`test_conflicts_and_adjacent`, `test_free_intervals_merge_adjacent`); with the fix, all pass.
- Commands: `./setup.sh` (ok); `.venv/bin/python -m pytest` → **128 passed** (118 API + 10 browser e2e);
  `cd frontend && npm test` → **9 passed**; `npm run build` ok (part of setup.sh).

## Remaining failures / limitations
None known. Earlier limitations (see README) are unchanged.
