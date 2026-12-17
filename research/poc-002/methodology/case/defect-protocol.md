# S03 private defect protocol — operator and evaluators only

Never copy this file, the injection diff or the equivalence results into an implementation package or an R02 Phase A package.

## Target fault

**Class.** Overlap detection treats an existing active reservation whose `end` equals the requested `start` (same room, same date) as overlapping. The opposite adjacency (requested `end` equals existing `start`) stays correct. This violates the half-open interval invariant on one side only and produces the S03 symptom.

**Why this fault.** It is observable through the public API, touches the critical no-overlap invariant, has a one-comparison cause in any reasonable design (Python comparison, SQL predicate or interval helper), and does not depend on any internal architecture.

## Natural defect first

1. Run the private acceptance suite (`stage=s02`) and the equivalence suite (`orchestrator/acceptance/test_equivalence.py`, mode `natural`) on every frozen S02 snapshot of the round.
2. A natural defect is usable only if every compared cell of the generator exhibits the mandatory symptom **E1** and passes every control **C1–C6** without any change. Otherwise use the controlled injection below for every cell of that generator; never mix natural and injected baselines within a generator.

## Controlled injection procedure

1. Export the frozen S02 snapshot to a private working copy (`freeze.py export`). Record its snapshot id.
2. Locate the decision that rejects a new reservation because of an existing active reservation in the same room. Follow the actual creation path from the HTTP handler; do not rely on names.
3. Change only the comparison between the existing reservation's end and the requested start so that equality counts as overlap (for example `existing_end > new_start` → `existing_end >= new_start`, or the SQL equivalent). Inject at exactly one site: the site the creation path uses. If rescheduling, availability or free intervals reuse the same site, they inherit the fault; do not inject elsewhere.
4. Constraints: one production file; at most three changed lines; no test, fixture, documentation, comment or formatting change; the code must still build and pass the project's own lint and type checks if it did before. If the creation path has no single comparison (for example a range library call), use the smallest equivalent change and justify it.
5. Save `injection.diff` (`diff -ruN baseline injected`), the rationale with file and line, and the equivalence log in the private evidence of that cell. Freeze the result as `s03-baseline` with `freeze.py`.

## Equivalence suite

Run against each candidate `s03-baseline` from a freshly reset data directory. All scenarios use the S02 seed.

| ID | Scenario | Required result on the baseline |
|---|---|---|
| E1 | Create `andes` 2027-03-15 10:00–10:30, 4 attendees (starts when `Weekly sync` ends) | **Fails** with `409 reservation_conflict` (mandatory symptom) |
| C1 | Create `andes` 2027-03-15 08:30–09:00 (ends when `Weekly sync` starts) | `201` |
| C2 | Create `andes` 2027-03-15 09:30–10:15 (genuine overlap) | `409 reservation_conflict` |
| C3 | Create `andes` 2027-03-15 12:00–12:30 (no adjacency) | `201` |
| C4 | Create `andes` 2027-03-15 14:00–14:30 (starts when the cancelled `Retrospective` ends) | `201` |
| C5 | Capacity, validation, schedules, exceptions and free intervals for dates other than adjacency-after cases | Same results as the S02 acceptance suite on the frozen S02 snapshot |
| C6 | Build, start, reset and read-only persistence | Pass |

**Footprint scenarios (recorded, not mandatory).** F1 reschedule `r-002` to start at 10:00 on the same date after cancelling nothing (ends-at-start of `Weekly sync`); F2 availability for 10:00–10:30 with 4 attendees includes `andes`; F3 free intervals of `andes` on 2027-03-15 include `10:00–10:30`. Record which footprint scenarios fail. They reveal whether the design shares the decision; they are legitimate design consequences, not inequivalence.

**Equivalence decision per generator and round.** Diagnosis is comparable when every cell's baseline fails E1 and passes C1–C6. Record footprint differences and give them to evaluators as context after the R02 Phase A lock. If any cell cannot meet E1 plus C1–C6 with a permitted injection, mark that generator's S03 comparison `NE` and still run the cells that are valid as exploratory evidence.

## After correction

The frozen S03 snapshot must pass E1 (now `201`), C1–C6, every footprint scenario and the full private acceptance suite (`stage=s03`). Compare `s03-baseline` → `s03` diffs for scope; unrelated changes are recorded for D4/H2 evaluation, not reverted.
