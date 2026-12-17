# PoC-002 — Functional case: corporate meeting-room reservations

**Status:** Frozen with the preflight revision for review. Operator-side document: it lists private test identifiers and must not be given to implementations or to R02 before the Phase A lock.

## Scope and constraints

A small local web application for office staff to register meeting rooms, find free rooms, and book, cancel and (from S02) reschedule reservations. Python with FastAPI, TypeScript with React, SQLite, local execution, synthetic data. There is no authentication, multitenancy, payments, notifications or external integration. No architecture, skeleton or design template is supplied. The requirement documents are the only functional input:

| Stage | Released to implementations | Private to the operator |
|---|---|---|
| S01 Initial | [`case/s01/requirements.md`](case/s01/requirements.md) as `requirements/initial.md`; [`case/s01/seed.json`](case/s01/seed.json) as `fixtures/seed.json` | S02 and S03 inputs; acceptance suite |
| S02 Evolution | Adds [`case/s02/requirements.md`](case/s02/requirements.md) as `requirements/evolution.md`; [`case/s02/seed.json`](case/s02/seed.json) replaces the seed | S03 inputs; acceptance suite |
| S03 Defect | Adds [`case/s03/symptom.md`](case/s03/symptom.md) as `requirements/defect-report.md`; the S03 baseline snapshot | [`case/defect-protocol.md`](case/defect-protocol.md), injection diff, equivalence results |

Future requirements, private tests and the reference app stay in the research repository, which no implementation or evaluator session can mount.

## Runtime contract (all treatments)

`setup.sh` installs offline from the common package cache (the frozen template the implementation used, mounted copy-on-write) and builds; `start.sh` serves `http://$HOST:$PORT` (defaults `127.0.0.1:8000`) offline, with every piece of mutable data under `$DATA_DIR`. A missing database is initialized from the seed; deleting `$DATA_DIR` resets. The private runtime check mounts the project **read-only** while it runs, so writing outside `$DATA_DIR` fails the start check.

## Domain invariants

| ID | Invariant | Critical |
|---|---|---|
| I1 | Two active reservations of the same room never overlap; intervals are half-open (touching is allowed on both sides) | Yes |
| I2 | Attendees never exceed room capacity | Yes |
| I3 | A reservation lies within opening hours (S01: 08:00–20:00; S02: the room's effective opening on that date), lasts 15 min–4 h, uses 15-minute times | Yes |
| I4 | A rejected request changes nothing; reads change nothing | Yes |
| I5 | Cancellation is idempotent; cancelled reservations block nothing and cannot be rescheduled | Yes |
| I6 | A schedule or exception change never strands an active reservation (`opening_conflict`) | Yes (S02) |
| I7 | Data survives restarts; deleting `$DATA_DIR` resets to the seed | Yes |
| I8 | The error body and codes follow the contract; `invalid_request` precedes other errors | No (major) |

## Private acceptance suite

[`orchestrator/acceptance/test_acceptance.py`](../experimental-setup/acceptance/test_acceptance.py) is the black-box API and browser (Playwright, Chromium) suite. The same file serves every stage through `P2_STAGE`: S01-only and S02-only tests are skipped by stage. Mutating tests use their own rooms and dates, so order does not matter. `critical` tests are the essential scenarios of the minimum verdict.

| Group | Tests | Covers |
|---|---|---|
| A Rooms | a1–a5 | listing, registration, trimming, validation and duplicates (I4, I8) |
| B Seed reads | b1–b7 | sorted listings, free intervals, availability with capacity, overlap and cancelled reservations, query validation (I1–I3, I8) |
| C Booking | c1–c9 | creation, overlap on every side, adjacency both sides, cancellation idempotency, capacity and duration boundaries, validation, quoting/injection text, six concurrent identical requests, id uniqueness (I1–I5) |
| D S02 | d1–d8 | default and seeded schedules, effective opening for booking, availability and free intervals, touching intervals, schedule validation, `opening_conflict`, exceptions lifecycle, rescheduling and its rejections (I1–I6) |
| E UI | e1–e3 | register, find, book and cancel by accessible labels; seed reservations, empty states and alerts; S02 schedule, exception and reschedule (labels matched by prefix, see below) |

`runtime.sh` adds the runtime checks: setup, start, served UI root, seed initialization against the official seed (logical, through the API), read-only persistence after the `readonly` subset, restart persistence and reset. Byte hashes of `$DATA_DIR` around the read-only subset are recorded as informational evidence.

**Label matching.** Controls are found by accessible names that **start with** the required label, because a control nested in its `<label>` appends its own value (for example the selected option) to the accessible name. Requirements still demand the exact visible labels.

## S03 defect and equivalence

The S03 symptom is the one-sided adjacency fault: an existing reservation whose end equals the requested start is treated as overlapping. [Defect protocol](case/defect-protocol.md): use a natural defect only when every compared cell of the generator shows it; otherwise inject it at the single comparison of the creation path. [`test_equivalence.py`](../experimental-setup/acceptance/test_equivalence.py) implements E1 (mandatory symptom), C1–C4 (controls) and F1–F3 (footprint). C5 runs the S02 suite without the `adjacency`-marked tests; C6 is the runtime check. Mode `equivalence-baseline` expects the defect; mode `equivalence-corrected` expects the fix.

## Harness validation (disposable reference app, unscored)

The restricted reference artifact is a minimal FastAPI + vanilla-JS implementation used **only** to validate the harness. It is not a solution template and never enters an implementation or evaluation package. `validate_harness.sh` checks that the reference passes every stage, that the injected baseline meets E1 + C1–C6, and that five mutants are detected. Results: [preflight evidence](../experimental-setup/README.md).

## Critical code for D-05 coverage (V3 judgment)

V3 implementations choose their own `CRITICAL_PATHS`. Evaluators expect overlap detection, opening and schedule resolution, capacity and duration validation, and reservation persistence to be treated as critical.
