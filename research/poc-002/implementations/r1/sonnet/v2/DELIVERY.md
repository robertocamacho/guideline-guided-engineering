# Delivery — defect correction: adjacent booking rejected

## Reproduction
Seed data, `POST /api/reservations` for `andes`, `2027-03-15`, `10:00`–`10:30`, "Client call", 4 attendees returned `409 reservation_conflict`. Reproduced with the new regression test before the fix (it failed with that 409).

## Cause
`Store._check_rules` in `backend/store.py` detected overlaps with `start < new_end AND end >= new_start`. The `>=` treated a reservation that ends exactly when the new one starts (`Weekly sync` ends 10:00) as overlapping, contradicting the half-open interval rule. A reservation starting exactly at the new end (`Design review`, 10:30) was already handled by the strict `start < new_end`.

## Correction
One character: `end >= ?` became `end > ?` in that query. Create and reschedule share `_check_rules`, so both are fixed. Availability search (`/api/availability`) and free intervals already used strict comparisons and were not touched. No other behaviour changed.

## Verification
- New test `test_regression_adjacent_booking_between_touching_reservations` in `tests/test_api.py`. It checks the reported booking returns 201, a booking starting at another reservation's end returns 201, and a real overlap (09:30–10:15) still returns 409. It failed before the fix and passes now.
- `uv run pytest --cov=backend`: 97 passed, 98% coverage (only `__main__.py` uncovered).
- `uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy .`: clean.
- Frontend lint run; no frontend code changed, so the frontend and Playwright suites were not re-run.

## Remaining failures / limitations
None known. `ruff` prints a harmless "Failed to read .claude/loop.md: Permission denied" notice in this sandbox.
