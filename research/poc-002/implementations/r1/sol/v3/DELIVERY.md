# Delivery — adjacent booking correction

Corrected half-open occupancy checks. A seeded Andes booking on 2027-03-15 from 10:00 to 10:30, title `Client call`, four attendees, now returns 201 and persists an active reservation. Weekly sync and Design review remain unchanged. No schema, API contract, seed, dependency or UI behavior changes were needed.

## Reproduction, cause and correction

Before changing production code, the exact reported request against a new temporary seeded database returned `409 {"error":{"code":"reservation_conflict","message":"This room is already booked for that time.","field":null}}`. The new exact-request regression and the existing adjacent booking/cancellation test failed with 409 instead of 201. Each was repeated once before the fix and failed identically; no flakiness was observed.

`Session.occupied` compared `existing.end >= requested.start`. Weekly sync ends at 10:00, so equality incorrectly counted it as occupied. The other comparison already used strict `<`. Changing `>=` to `>` restores the required predicate: `existing.start < requested.end AND existing.end > requested.start`. Booking, availability and rescheduling share this query. Room/date/status filters, self-exclusion, parameter binding and writer transactions are unchanged.

Before-fix evidence: `/tmp/defect-reproduction.log`, `/tmp/defect-before.log`, `/tmp/defect-before-repeat.log`. After-fix T1 evidence: `/tmp/defect-t1.log` (59 passed). The new regression remains in [test_adjacent_booking.py](tests/test_adjacent_booking.py).

## Acceptance evidence

| Requirement | Verification |
| --- | --- |
| Reported Client call succeeds with exact response fields and persists; neighbors unchanged | `test_reported_client_call_fits_between_seed_reservations` |
| Touching endpoints are free; actual overlaps remain blocked; cancelled history does not block | Twelve real-SQLite occupancy cases in `test_seed_occupancy_obeys_half_open_boundaries`; existing overlap/rejection tests in [test_boundaries.py](tests/test_boundaries.py) and [test_api.py](tests/test_api.py) |
| Search and free intervals agree about the gap; rescheduling supports adjacency and preserves identity | `test_adjacent_gap_is_both_free_and_available`; `test_reschedule_can_start_at_another_reservations_end` |
| Browser can find, book and cancel the seeded gap | New first flow in [flows.spec.ts](frontend/e2e/flows.spec.ts), including both unchanged neighbor intervals |
| Retained rooms, capacity, validation, duration, dates, exact HTTP contracts, cancellation and errors | Existing API, boundary and generated-contract tests; frontend unit tests and original browser flows |
| Retained weekly schedules, calendar exceptions, effective openings and atomic rescheduling | [test_evolution.py](tests/test_evolution.py), [test_evolution_boundaries.py](tests/test_evolution_boundaries.py), [test_openings.py](tests/test_openings.py), schedule/reschedule frontend tests and browser flows |
| Atomic rejection, concurrent overlap prevention, repeat safety, persistence, reset and runtime | [test_persistence.py](tests/test_persistence.py), [test_evolution_concurrency.py](tests/test_evolution_concurrency.py), [test_runtime.py](tests/test_runtime.py) |
| Seed unchanged; offline setup/build and same-origin security retained | Seed SHA-256 matches `/baseline`; setup, runtime, origin/error tests and security checks below |

T1 covered the essential booking, rejection and invariant cases before T2 full suites and coverage. T01–T10 and T12 apply: success, validation, partitions, boundaries, combinations, transitions, errors, side effects, regression, integration and duplicates/concurrency. T11 authorization/tenant isolation is N/A because neither exists; foreign-origin mutation protections remain tested.

## Commands and results

Logs: `/tmp/defect-*.log`. Engineering reports and inventories: `/tmp/quality-reports`.

| Command | Result |
| --- | --- |
| `./setup.sh` | Passed offline locked installation, contract generation and production build |
| `uv run pytest -q tests/test_adjacent_booking.py tests/test_api.py` | T1: 59 passed |
| `uv run ruff check .`; `uv run ruff format --check .`; `uv run mypy .` | Passed; 25 files formatted, no lint/type errors |
| `uv run pytest` | 196 passed, including the delivered runtime script |
| In `frontend/`: `npm run lint`; `npm run typecheck`; `npm run format:check` | Passed; four existing function-length warnings, zero errors |
| In `frontend/`: `npm test`; `npm run build`; `npm run e2e` | 23 unit tests passed; production build passed; seven Playwright flows passed |
| `bash quality/checks.sh signals` | Completed; existing factory complexity 24/function length 138, four panel lengths, class-length signals and 300-line App test reviewed; no import cycles/boundary violations. Production size and complexity unchanged |
| `CRITICAL_PATHS='meeting_rooms/persistence.py' bash quality/checks.sh coverage` | 196 backend and 23 frontend tests passed. Persistence: 100% line and branch coverage. Backend: 522/526 lines, 106/108 branches. Frontend: 132/133 lines, 74/78 branches |
| `bash quality/checks.sh security` | Passed secrets and lock consistency; both CycloneDX inventories generated. Advisory audits **not run** offline |
| `bash quality/checks.sh docs` | Passed; no broken local Markdown links |

The changed-line coverage report has no measurable executable lines: the sole production edit is inside a multiline SQL string, and tests are excluded from coverage. A changed-line percentage cannot be asserted. The containing persistence module has complete line/branch coverage, with explicit true/false occupancy cases and API/browser regressions exercising the changed comparison. Other uncovered branches are unchanged contract-export paths. Initial format checks identified wrapping in the new tests; the formatters corrected it and both checks then passed.

## Change sets and self-review

1. Functional fix: one SQL comparison in `meeting_rooms/persistence.py`; `/tmp/defect-change-sets/01-functional.diff`.
2. Regression protection: new backend regression file and one browser flow; `/tmp/defect-change-sets/02-tests.diff`. No existing assertions were removed or weakened.
3. Documentation: README regression reference and this replacement delivery report; `/tmp/defect-change-sets/03-docs.diff`.

No refactoring was performed. Existing [Architecture Decisions](README.md#architecture-decisions) remain applicable; this correction requires no new architectural choice. Self-review covered both endpoint equalities, true overlap shapes, cancelled reservations, room/date isolation, rescheduling self-exclusion, rejection rollback, concurrency, exact contracts and the full baseline diff. The changes remain below the 400-line review signal; no new complexity or source-size signal was introduced. Existing cohesive factory/panel signals are documented in README and were left outside this defect's scope.

## Limitations

No unresolved build or test failures remain. Dependency vulnerability advisory status is unverified because this environment has no advisory-service access; no dependencies were changed and no clean-audit or ASVS-conformance claim is made. Previous-seed databases still require the reset specified by the evolution requirements. New regression databases are always freshly seeded; no data migration is needed for this query correction.
