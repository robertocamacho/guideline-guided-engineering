# Delivery — defect correction: adjacent booking rejected

## Scope
`requirements/defect-report.md`: booking `andes` on 2027-03-15 10:00–10:30 right after `Weekly sync` (09:00–10:00) and right before `Design review` (10:30–11:30) returned `409 reservation_conflict` instead of `201`. Nothing else was changed.

## Reproduction (unchanged code)
- New regression test `tests/test_api_reservations.py::test_booking_between_two_seed_reservations_touching_both_is_created` (the exact scenario from the report, on a fresh seeded database) failed with `409` instead of `201`.
- The existing suite was already red before the fix, with 5 failures that all concern touching intervals: `test_domain.py::test_touching_intervals_do_not_overlap`, `::test_is_free_ignores_touching_bookings_and_detects_overlap`, `test_api_reservations.py::test_touching_reservations_do_not_conflict`, `::test_new_reservation_ids_are_unique_and_do_not_collide_with_seed_ids`, and `test_api_availability.py::test_adjacent_reservation_does_not_block`.

## Cause
`Interval.overlaps` (`meeting_rooms/domain.py`, the single definition of overlap) compared `self.start <= other.end`. This is not a half-open comparison and it is asymmetric. For a new interval that starts exactly when an existing one ends (`[10:00,10:30)` vs `[09:00,10:00)`), `10:00 <= 10:00` is true, so the two were reported as overlapping. A new interval that ends exactly when an existing one starts was not rejected. That is why the existing 09:00–10:00 → 10:00-start case failed while the opposite side did not. Evidence: the failing tests above, and `Interval(600,660).overlaps(Interval(540,600))` was `True` while `Interval(540,600).overlaps(Interval(600,660))` was `False`.

## Correction
One-line change: `self.start < other.end and other.start < self.end`. Because every caller (booking, rescheduling, availability search, free intervals) goes through this definition, no other code changed.

## Verification
| Check | Result |
| --- | --- |
| Regression test above | fails before, passes after |
| `uv run pytest` | 452 passed (before: 5 failed, 447 passed incl. new test failing) |
| `uv run ruff check .`, `ruff format --check .`, `mypy .`, `lint-imports` | clean (ruff prints a harmless permission error for the unreadable `.claude/loop.md`) |
| `CRITICAL_PATHS=meeting_rooms/domain.py quality/checks.sh coverage` | total 100%, changed lines 100% |
| Frontend: `npm run lint`, `typecheck`, `format:check`, `npm test` (51 tests) | clean / passed |
| `npm run e2e` (after `bash setup.sh`) | 24 passed |
| `quality/checks.sh security` | secrets and lock consistency fine; pip-audit/npm audit **not run** (offline) |
| `quality/checks.sh docs` | one error, caused by the unreadable `.claude/loop.md`; project Markdown not affected |

## Change sets
1. Test-only: add the regression test (fails on the unchanged code).
2. Functional fix: `meeting_rooms/domain.py` `Interval.overlaps`.

## Residual risks and notes
- No remaining failures. Vulnerability audits could not run offline.
- `frontend/node_modules` and `frontend/dist` were created locally by `npm ci` and `setup.sh` to run the frontend checks.
