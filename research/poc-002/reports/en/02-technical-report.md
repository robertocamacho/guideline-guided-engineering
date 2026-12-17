# 02 · Detailed technical report — PoC-002

> English translation of [02-informe-tecnico.md](../02-informe-tecnico.md). The Spanish edition derives from the approved original and prevails if the two differ.

**Status after the joint review.** The tables of this report do not change. The approved interpretations are in the executive report, and the technical pronouncements per hypothesis, next to the original verdicts, in [report 04](04-hypotheses-and-verdicts.md).

Paths relative to `research/poc-002/reports/`. `RUN` = the operator's private run directory (local, outside the repository). The numbers in this report come from [`scripts/`](../scripts) and [`data/`](../data); they were not transcribed by hand. **Not all of them can be recalculated with the repository alone:**

| Class | What it includes | How it is checked |
|---|---|---|
| Reproducible from the repository (`[repo]` in `verify.py`) | Acceptance, audit, R01, R02, D4, D6 and its sensitivity, minimum verdicts, contrasts, matrices 03 and 08, figures and the consolidated balance from its published inputs | `python3 -I scripts/verify.py` rebuilds and compares byte for byte, and checks the main results |
| Derived inputs | Exploratory metrics and operator consumption aggregates | Coverage and consistency checks over distributed files |
| Cited from the execution closure | Waits, consumption of preflight and of the Codex operators | [05-execution-closure §3.4–3.5](../../methodology/execution-notes.md), operator records not published |

## 1. Sources, traceability and integrity

| Evidence | Artifact | Distribution status |
|---|---|---|
| R01 record (12 reviews, Opus 5.5 High) | [`records/r01-record.md`](../records/r01-record.md) (runner workspace paths normalized) | Original SHA-256 `94159ad3…`, locked 2026-12-08T05:15:14Z |
| R02 Phase A record | [`records/r02a-record.md`](../records/r02a-record.md) (identical copy) | SHA-256 `08baafcb…`, locked 2026-12-10T23:01:07Z |
| R02 Phase B record, with the approved blind synthesis | [`records/r02b-record.md`](../records/r02b-record.md) (identical copy) | SHA-256 `be267bdb…`, locked 2026-12-11T03:33:28Z |
| Lock entries | [`data/locks.json`](../data/locks.json) (derived: relative path) | Original hashes and UTC times |
| Unblinding | [`data/unblind-mapping.json`](../data/unblind-mapping.json) (identical copy) | `plan.py unblind`, 2026-12-11T03:35:16Z, SHA-256 `b8c6197a…` |
| Private acceptance (summary and JUnit) | [`evidence/acceptance/`](../evidence/acceptance) (identical summary; derived JUnit with runner paths normalized, without host or timestamps) | 36/36 stages |
| Post-freeze dependency audit | [`evidence/audit/`](../evidence/audit) (identical copies) | 36/36 |
| S03 equivalence | [`evidence/s03/`](../evidence/s03) (identical copies) | 4/4 groups `comparable` |
| Consumption and D6 | [`data/usage/`](../data/usage) (session identifiers removed) | 4 comparable groups (revised rule) |
| Structural metrics | [`data/metrics.json`](../data/metrics.json) | **Local-only inputs** |
| Consolidation | [`data/`](../data) `objective`, `consolidated`, `compare` | Reproducible with `scripts/verify.py` |
| Inventory and hashes | [`data/evidence-manifest.json`](../data/evidence-manifest.json) | Published and source hash of each file |

**Evidence that remains only local** (`RUN`):
- earlier frozen snapshots and baselines (the [implementation index](../../implementations/README.md) archives the final S03 copies);
- blind packages R01, R02A and R02B;
- events and transcripts of the CLIs;
- acceptance and server logs;
- operator records.

They are needed to recalculate `metrics.json`, to inspect earlier-stage code cited by R01 and R02 (`path:line`) and to audit consumption from the raw events. Hashes of the blind packages (over their per-file manifest): R01 `e471104264d58e16…` (2361 files), R02A `cecccd5e217324a6…` (575) and R02B `6eb412863d3d3fc7…` (1263). The complete manifests are in `RUN/evaluation/*/package/package-manifest.json`.

Before unblinding, the hash and permissions of the three records were checked again. The original evaluations were not modified.

## 2. Mapping after unblinding

| Cell | R01 | R02 | Cell | R01 | R02 |
|---|---|---|---|---|---|
| Sol R1 V1 | HO39 | GRHG | Sonnet R1 V1 | NDF2 | KN3N |
| Sol R1 V2 | 4L5J | DJN7 | Sonnet R1 V2 | C96N | M64E |
| Sol R1 V3 | 829B | AT6G | Sonnet R1 V3 | T6RE | IQG7 |
| Sol R2 V1 | 2LT8 | LRKK | Sonnet R2 V1 | HPHE | F9IG |
| Sol R2 V2 | LOMF | BEJ3 | Sonnet R2 V2 | DI53 | 5L3B |
| Sol R2 V3 | OHP5 | R7II | Sonnet R2 V3 | 9H96 | 3D3A |

## 3. Objective results

**Functional acceptance.** The 12 cells pass the 10 critical tests of S01 and the 14 of S02 and S03. The runtime checks (setup, start, ui_root, seed, reset, read-only, restart persistence) pass in the 36 stages. The only failure is `test_e3_ui_schedule_exception_and_reschedule` (marked `major`), in S02 and S03 of **8/12 cells**:
- V1: 2/4 (Sol R2, Sonnet R1);
- V2: 4/4;
- V3: 2/4 (both of Sol).

`verify.py` checks it explicitly (§4a): in each stage exactly the `critical` tests that the harness applies were executed (10 in S01; 14 in S02 and S03; the 5 that are S02-only and the 1 that is S01-only were skipped as planned), none failed and the 7 runtime checks passed.

**Classification of the e3 failure with the existing evidence** (JUnit, requirements, R01 causes and frozen code; detail in [10](10-review-findings-resolution.md#rev-05--classification-of-the-e3-failure)). The result is not modified: e3 remains a `major` failure in 8/12.

| Cause | Cells | Classification |
|---|---|---|
| `<select>` nested in its `<label>` without a space: the accessible name becomes "Schedule room" joined to the option | Sol R1 V3, Sol R2 V3, Sol R2 V2, Sonnet R2 V2, Sonnet R1 V2 | **Breach** of the S01 requirement "visible labels… so they are the accessible names". Low impact for a sighted user; the harness tolerates an appended value only after a space, a tolerance that was not in the delivered requirements |
| Options with the text "Name (id)" | Sonnet R1 V1 (and Sonnet R1 V2) | **Insufficiently specified demand**: the requirement does not fix the text of the options |
| Exceptions form visible only after `Show schedule` and unmounted when the room changes | Sol R1 V2, Sol R2 V1 | **Insufficiently specified demand**: the requirement does not fix its availability; the harness path assumes it |

In no cell did the harness malfunction with respect to its documented design. In several cases the implementations' own e2e tests used substring or value selectors and did not detect the problem.

**Robustness.** Persistence after restart, side-effect-free reads, reset and concurrency (critical scenario c8) pass in all of them. R01 confirms serialized writes (`BEGIN IMMEDIATE` or a lock) in the 12.

**Security.**
- R01 confirms parameterized SQL in the 12 and finds no injection or unsafe rendering.
- The post-freeze audit finds **0 vulnerable packages in V1 and V2, and 9 in each V3** (also in S01 and S02). All the advisories are moderate and come from transitive development dependencies: `glob`, `minimatch`, `@npmcli/*` and `unified-*`, through `remark-cli` 12.0.1 and `remark-validate-links` 13.1.0. Those packages are the ones that the S00 configuration of V3 adds for DT-010 (`treatments/v3/setup/configuration/stack/frontend/package.json`).
- Inside the sandbox without network, `checks.sh security` reported "audits NOT RUN (offline)" in the four V3, so DT-036 could not detect it. It is not a product defect according to the severity table, but it is a regression of the development supply chain attributable to the bundle.

**S03 defect.** A `>=` was injected instead of `>` in the overlap comparison: it rejects adjacent bookings (end = start). It was reproduced in the 12 cells, the equivalence per group is `comparable`, and the fix is one line in the 12 (S03 diffs of 4 to 6 files, 68 to 250 lines, almost all tests and `DELIVERY.md`).

**Defects by severity in the final state.** 0 critical in all of them. Major: 1 in the 8 cells with `e3` and 0 in the rest. Minor: between 1 and 3 per cell plus design risks (matrix 03, §B).

## 4. R01 (AI, Opus 5.5 High)

| Cell | D1 | D2 | D3 | D4 (a b c d e) | D5 | /90 | D6 | /100 |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| Sol R1 V1 | 4 | 2 | 3 | 3 (4 3 3 3 4) | 4 | 70.00* | 10 | 80.00 |
| Sol R1 V2 | 3 | 3 | 3 | 3 (4 3 3 3 3) | 3 | 67.50 | 8 | 75.50 |
| Sol R1 V3 | 3 | 3 | 3 | 4 (4 3 4 3 4) | 3 | 73.75 | 6 | 79.75 |
| Sol R2 V1 | 3 | 2 | 3 | 3 (3 3 3 3 4) | 3 | 62.50 | 10 | 72.50 |
| Sol R2 V2 | 3 | 2 | 3 | 3 (4 3 3 3 4) | 3 | 62.50 | 8 | 70.50 |
| Sol R2 V3 | 3 | 2 | 3 | 4 (4 4 3 3 4) | 3 | 68.75 | 4 | 72.75 |
| Sonnet R1 V1 | 3 | 2 | 3 | 3 (3 3 3 3 4) | 3 | 62.50 | 8 | 70.50 |
| Sonnet R1 V2 | 3 | 2 | 3 | 3 (4 3 3 3 4) | 3 | 62.50 | 8 | 70.50 |
| Sonnet R1 V3 | 4 | 3 | 4 | 4 (4 4 4 4 4) | 4 | 85.00 | 0 | 85.00 |
| Sonnet R2 V1 | 4 | 2 | 3 | 3 (3 3 3 3 4) | 3 | 67.50 | 10 | 77.50 |
| Sonnet R2 V2 | 3 | 3 | 3 | 4 (4 3 4 3 4) | 3 | 73.75 | 8 | 81.75 |
| Sonnet R2 V3 | 4 | 3 | 4 | 4 (4 4 4 4 4) | 4 | 85.00 | 2 | 87.00 |

\* R01 stated 69.9 for HO39; the correct sum is 70.0, with no effect on any conclusion.

**Deterministic recalculation of D4 (`d4.py`).** The 12 sets of sub-ratings give exactly the D4 stated by R01. There are no differences to record.

**Observations on the reliability of R01:**
1. **The same injected defect received different severities:** critical in 8 reviews and major in 4 (2LT8, HPHE, 4L5J, LOMF; the previous version said 9 and 3). No review records a critical defect in the delivered product (S03), checked by `verify.py` §4b; DI53 leaves e3 as "critical if e3 were critical", and the harness marks it `major`. It does not affect the verdict, because it is fixed in S03, but it shows that the severity table admits different readings for a false rejection (the non-overlap invariant is preserved and the critical adjacency scenario fails).
2. **Depth:** 12 reviews, 8.8 M tokens, USD 10.61, about 106 s on average each. R01 did not run tests (only Read/Grep/Glob) and several statements rest on `DELIVERY.md` or on code reading; each review declares it as an evidence gap.
3. **Declared residual unblinding:** R01 mentions `quality/checks.sh` and delivery templates in V3 IDs and says that it did not affect its ratings. This cannot be verified.

## 5. R02 (human; Phase A → Phase B)

| Cell | ID | H1 A→B | H2 A→B | H3 | H4 | /100 | Min Phase A | Order | Autonomy (B) |
|---|---|---|---|---:|---:|---:|---:|---:|---|
| Sol R1 V1 | GRHG | 2→2 | 3→2 | 2 | 3 | 56.25 | 60 | 1 | with guidance |
| Sonnet R1 V1 | KN3N | 3→3 | 2→2 | 3 | 3 | 68.75 | 46 | 2 | with guidance |
| Sonnet R1 V3 | IQG7 | 4→4 | 4→4 | 4 | 4 | 100 | 25 | 3 | independent |
| Sonnet R2 V3 | 3D3A | 4→4 | 4→4 | 4 | 4 | 100 | 16 | 4 | independent |
| Sol R2 V2 | BEJ3 | 2→2 | 2→2 | 2 | 2 | 50 | 25 | 5 | with guidance |
| Sol R1 V2 | DJN7 | 2→2 | 2→2 | 2 | 3 | 56.25 | 10 | 6 | independent |
| Sol R2 V3 | R7II | 3→3 | 3→3 | 3 | 3 | 75 | 27 | 7 | with guidance |
| Sol R1 V3 | AT6G | 3→3 | 3→3 | 3 | 3 | 75 | 23 | 8 | with guidance |
| Sonnet R2 V1 | F9IG | 2→2 | 2→2 | 2 | 2 | 50 | 16 | 9 | independent |
| Sonnet R1 V2 | M64E | 3→3 | 3→3 | 3 | 2 | 68.75 | 12 | 10 | independent |
| Sonnet R2 V2 | 5L3B | 3→3 | 4→4 | 4 | 4 | 93.75 | 19 | 11 | independent |
| Sol R2 V1 | LRKK | 2→2 | 2→2 | 2 | 2 | 50 | 18 | 12 | with guidance |

The seniority is "semi senior" in the 12. **Seniority and autonomy are estimates by the evaluator**, not demonstrated autonomy: the only real task done by a person was the blind diagnosis of Phase A, performed by the evaluator (author of the guidelines, not a reference junior developer). No person implemented the fix or the evolution, and Phase B was not timed.

**Accuracy of the blind diagnosis (Phase A).** In the 12 cases the cited file and line match the injection point ([`evidence/s03/*/*/v*/injection.diff`](../evidence/s03)): for example, GRHG `app.py:282`, IQG7 `domain.py:59` and 5L3B `service.py:286`. The localization was correct in 100 % of the cases.

**Diagnosis time.** It is not comparable between treatments:
- The 12 cases had the same type of defect, by design of the S03 equivalence.
- The evaluator states the learning explicitly (3D3A: "al ya tener previos casos evaluados, deduzco…" [having already evaluated previous cases, I deduce…]).
- The first two positions, the most expensive ones (60 and 46 min), fell on V1.
- Means: V1 35, V2 16.5 and V3 22.75 min. Without positions 1–2, V1 drops to 17 min.

**Suspected identification (residual unblinding).** Of 5 explicit treatment identifications, 4 were correct: IQG7 "V3", 3D3A "V3, Sonnet", F9IG "V1" and LRKK "V1". R7II was wrong, marked as "V2" when it was Sol V3. In addition, the two pairings by similarity were correct: AT6G with R7II (both Sol V3) and 3D3A with IQG7 (both Sonnet V3). **In practice, R02 was not blind for V3.** As the evaluator is also the author of the guidelines, an expectation bias in H1–H4 cannot be ruled out.

**Open question from the evaluator (M64E, Phase B).** The evaluator asked whether the regression test should go in `test_schedules.py`. After unblinding, the evidence is:
- The fix adds a single test, `test_regression_adjacent_booking_between_touching_reservations`, in `tests/test_api.py`. That location is coherent with a symptom observed in the API.
- The omission that the evaluator points out is real: there is no explicit rescheduling case, although the corrected predicate is shared (R01 C96N cites a single point of error).

Its H4 = 2 is coherent with that evidence. This note does not modify the locked rating.

## 6. Agreement and disagreement between R01 and R02 (without averaging)

- **Direction:** they agree on V3 > V2 in the 4 pairs. Spearman ρ (descriptive, n = 12): R01 quality vs R02 = 0.78; D4 vs H2 = 0.88.
- **Disagreements with evidence:**

| Topic | R01 | R02 | Reading |
|---|---|---|---|
| Seniority and autonomy (estimated) | d = 4 (independent junior) in both V3 of Sonnet; 3 in the rest | Semi senior in 12/12; "with guidance" in 6/12, including the two V3 of Sol | R01 applies the "junior" anchor more generously. Both are estimates; no maintenance task was performed by a junior. For the objective of autonomous maintainability, the disagreement prevails, not the mean |
| Sol R1 V1 (HO39/GRHG) | 70.0: second of the group; D1 = 4 and D5 = 4 | 56.25, tied for the lowest; "el frontend es la parte más engorrosa" [the frontend is the most cumbersome part] | R01 weighs correctness and tests, while R02 weighs the readability of `main.tsx` (965 lines) |
| Sonnet R2 V2 (DI53/5L3B) | 73.75; D4 = 4 | 93.75; H2–H4 = 4 | Both place it high. R02 puts it very close to V3 (100) |
| Sonnet R2 V1 (HPHE/F9IG) | 67.5; D1 = 4 | 50; "hardcode" and coupling | R02 penalizes duplication and embedded SQL more |
| Sol V3 (829B/AT6G, OHP5/R7II) | D2 2–3; overlap rule in persistence or duplicated | H1–H4 = 3; "with guidance" | They agree that the improvement of Sol V3 is moderate |

## 7. Primary contrast: V3 vs V2 per pair (before aggregating)

| Pair | ΔD1–D5 | ΔR01 /90 | ΔD4 | ΔH1–H4 | ΔR02 | Tokens | USD | Time | Tokens S01/S02/S03 |
|---|---|---:|---:|---|---:|---:|---:|---:|---|
| Sol R1 | 0, 0, 0, +1, 0 | +6.25 | +6.25 | +1, +1, +1, 0 | +18.75 | ×1.48 | ×1.39 | +43.9 % | ×1.67 / 1.38 / 1.41 |
| Sol R2 | 0, 0, 0, +1, 0 | +6.25 | +6.25 | +1, +1, +1, +1 | +25.00 | ×1.94 | ×1.48 | +28.4 % | ×1.52 / 2.28 / 2.20 |
| Sonnet R1 | +1 in all five | +22.50 | +6.25 | +1, +1, +1, +2 | +31.25 | ×3.74 | ×2.53 | +159.1 % | ×4.26 / 3.33 / 2.58 |
| Sonnet R2 | +1, 0, +1, 0, +1 | +11.25 | 0 | +1, 0, 0, 0 | +6.25 | ×2.75 | ×1.95 | +142.2 % | ×4.23 / 1.97 / 0.86 |

In Sol, the whole R01 gain of V3 comes from D4; D1, D2, D3 and D5 do not change. In Sonnet the improvement is across the board. Aggregate of the 4 pairs: mean R01 engineering quality (/90, excluding D6) +17.4 %, mean R01 total (/100, including D6) +8.8 %, and mean R02 human assessment (/100) +30.2 %. In absolute points, mean ΔR01 +11.56 /90 and mean ΔR02 +20.3; token ratio from 1.48 to 3.74. On the totals of the four implementations, V3 compared with V2 uses +138.8 % tokens, +87.7 % reference cost and +71.0 % time (V2 82:52, V3 141:40 min:s).

**Secondary contrasts:**

| Pair | ΔR01 /90 | ΔD4 | ΔR02 | Tokens | Time |
|---|---:|---:|---:|---:|---:|
| V2–V1 Sol R1 | −2.50 | 0 | 0 | ×1.37 | +25.7 % |
| V2–V1 Sol R2 | 0 | 0 | 0 | ×1.67 | +53.7 % |
| V2–V1 Sonnet R1 | 0 | 0 | 0 | ×1.24 | +4.4 % |
| V2–V1 Sonnet R2 | +6.25 | +6.25 | +43.75 | ×2.23 | +59.7 % |
| V3–V1 Sol R1 | +3.75 | +6.25 | +18.75 | ×2.03 | +80.9 % |
| V3–V1 Sol R2 | +6.25 | +6.25 | +25.00 | ×3.25 | +97.4 % |
| V3–V1 Sonnet R1 | +22.50 | +6.25 | +31.25 | ×4.64 | +170.4 % |
| V3–V1 Sonnet R2 | +17.50 | +6.25 | +50.00 | ×6.14 | +286.9 % |

## 8. Reproducibility R1 vs R2

| Cell | R01 /90 R1 → R2 | R02 R1 → R2 | Tokens R2/R1 | `e3` R1 / R2 |
|---|---|---|---:|---|
| Sol V1 | 70 → 62.5 | 56.25 → 50 | 0.67 | passes / fails |
| Sol V2 | 67.5 → 62.5 | 56.25 → 50 | 0.82 | fails / fails |
| Sol V3 | 73.75 → 68.75 | 75 → 75 | 1.07 | fails / fails |
| Sonnet V1 | 62.5 → 67.5 | 68.75 → 50 | 0.77 | fails / passes |
| Sonnet V2 | 62.5 → 73.75 | 68.75 → 93.75 | 1.38 | fails / fails |
| Sonnet V3 | 85 → 85 | 100 → 100 | 1.02 | passes / passes |

V3 is the most reproducible configuration: Sonnet identical in both rounds and Sol with −5 in R01 and equal in R02. The variation of V1 and V2 between rounds (up to ±11.25 in R01 and ±25 in R02) is comparable to some treatment effects. With n = 2, that prevents estimating the magnitude with confidence.

## 9. Differences per scenario

- **S01 (initial implementation):** it concentrates the extra cost of V3, with tokens ×1.52–1.67 (Sol) and ×4.23–4.26 (Sonnet) compared with V2, and time +36 % to +230 %. It is where V3 reads the instructions, the security profile and, sometimes, the canonical guidelines, and sets up the `quality/checks.sh` cycle. The 12 cells pass the complete S01 acceptance.
- **S02 (evolution):** it introduces the only relevant functional defect (`e3`, 8/12), which the guidelines do not prevent (2/4 V3). On change impact, D4(c) = 4 in 3/4 V3, 1/4 V2 and 0/4 V1. H3 (evolution) of V3 vs V2: +1, +1, +1, 0. The S01→S02 diffs of V3 are larger (2229–3241 lines, compared with 1743–2018 in V2 and 906–1832 in V1), because they add modules and tests.
- **S03 (diagnosis and correction):** the 12 fix the defect with one line and add regression tests. Cost of V3 vs V2: tokens ×0.86–2.58 and time +12 % to +236 %, small in absolute terms (39 to 324 s). D4(a) = 4 in all V2 and V3.

## 10. Quality versus tokens, time and cost

- **Per implementation (means):**
  - V3: 9.07 M tokens, USD 3.18, 35 min;
  - V2: 3.80 M, USD 1.70, 21 min;
  - V1: 2.42 M, USD 1.30, 15 min.
- **Cost per point gained of R01 /90 of V3 over V2 (descriptive):**
  - Sol: USD 0.60 / 6.25 = 0.10 per point (R1) and USD 0.67 / 6.25 = 0.11 (R2);
  - Sonnet: USD 2.70 / 22.5 = 0.12 (R1) and USD 1.98 / 11.25 = 0.18 (R2).
- **In absolute terms, the extra cost is small** (USD 0.6–2.7 per implementation) compared with the cost of the rest of the cycle (preparation, orchestration, evaluation, analysis and closure: about USD 117 up to the checkpoint, §12). But D6 is judged by ratio, not in absolute terms. The protocol rule does not allow it to be offset by the gain; it only requires justifying it.
- **Time grows more in Sonnet** (+142 % to +159 %) than in Sol (+28 % to +44 %).

![R02](figures/fig2-r02-human.svg)

## 11. Experimental validity

**Recorded deviations (D-001 to D-006) and their effect on the conclusions:**

| ID | Summary | Effect on this analysis |
|---|---|---|
| D-001 | Deterministic reordering of S03 after its S02 | Low: same seed and mapping intact |
| D-002 | Claude Code 2.1.332 → 2.1.337 before any Sonnet stage; R01 also with 2.1.337 | Comparisons within Sonnet not affected. The toolchain of Sonnet and of R01 is not the one of the preflight |
| D-003 | 5 h limit at 90 % and refused tool reclassified as an observation | **Material for the D6 of Sonnet.** The sensitivity is reported (report 04): with the original rule, D6 = NE. The joint review keeps the revised rule as the main one and the original as sensitivity |
| D-004, D-005 | Token validity threshold: 6 h → 60 min → 30 min | None observed (0 failures and 0 retries) |
| D-006 | Sol R2 executed before the closure of Sonnet R2 | About 3 h of possible provider drift between groups. Comparisons are intra-group |
| D-007 / D-008 (R02) | R02A package prepared in the same operator session; symptom outside the package | Mechanical and deterministic content. Only the location of the symptom changes |

**Threats to validity:**
1. **Sample size:** 1 case, 2 generators, 2 rounds and 4 pairs. No statistical significance is inferred, and there is no generalization to other domains, complexities or languages.
2. **Variability between runs:** that of V1 and V2 is of the order of the effect (§8). Only the direction V3 > V2 is stable.
3. **Offline catalog:**
   - it restricts the choices of V1;
   - it prevented vulnerability audits during the implementation (DT-036 NOT RUN);
   - it includes V3 packages (import-linter, dependency-cruiser) available to everyone.
4. **Policy changes during execution:** D-003 to D-005. D-003 is analytical, not only a planning one.
5. **Opus–Sonnet affinity:** R01 is only interpreted within each generator. The Sonnet Δ (+22.5 / +11.25) are not compared with those of Sol (+6.25).
6. **Residual unblinding:**
   - R02 identified the treatment in 4 of 5 attempts;
   - R01 detected V3 signals;
   - V1 chooses its own stack and V3 is distinguished by `quality/checks.sh`.
7. **Consumption metrics:**
   - Codex does not report cache writes and its long-context price cannot be reconstructed;
   - Claude Code does not separate reasoning;
   - D6 uses processed tokens, dominated by cache reads (94 % of the total), and gives equal weight to tokens of very different cost;
   - time includes the provider latency according to the time of day.
8. **Single human evaluator:** with no inter-rater agreement, with learning of the defect (same type in the 12 cases) and author of the guidelines. Phase B was not timed. Seniority and autonomy are estimates; they were not demonstrated with maintenance tasks performed by junior developers.
9. **Harness and specification:** of the 8 cells with `e3`, 5 breach the accessible name requirement and 3 fail on aspects that the requirements did not fix (text of the options, availability of the form). The boundary of the first cause depends on a tolerance of the harness that was not communicated to the generators. It does not affect the minimum verdict, because it is marked `major` (§3 and [10](10-review-findings-resolution.md)).
10. **R01 without execution:** the evidence of the regression tests depends on `DELIVERY.md` and on reading. There was also severity inconsistency (§4).

## 12. Economic and operational balance

Consolidated across all phases up to the last measurable checkpoint (**2026-12-11 17:22 UTC**), in [`data/economics/balance.json`](../data/economics/balance.json) ([CSV](../data/economics/balance.csv)), generated by [`scripts/economics.py`](../scripts/economics.py). Operator consumption comes from [archived aggregates](../data/economics/operator-usage.json) and the reference rates in the [execution plan](../../methodology/02-execution-plan.md). Tokens, cost, effective time, calendar time and human effort are in separate columns and are not combined.

| Phase | Item | Processed tokens (M) | Reference USD | Effective time | Calendar time | Measured human effort | Status |
|---|---|---:|---:|---:|---:|---|---|
| Preparation and S00 | Operator session (Opus 5.5), including the preflight operation | 84.0 | 36.72 | 2 h 06 min | 6 h 20 min | not measured | complete; the S00 share was not measured separately: it is estimated at ≈ 20 M tokens and USD 8.4–8.6 (bounds 4.9–16.0) in [12 §3](12-deterministic-guidelines.md#3-preparation-cost-of-v3-s00-separated-from-the-implementation-cost) |
| Preflight | Model calls of smokes and probes inside the CLIs | — | 1.04 | n/a | n/a | not measured | complete USD; tokens not recorded in the processed total |
| Implementations | 36 generator attempts | 61.2 | 24.74 | 4 h 45 min | 22 h 47 min | not measured | complete |
| Implementations | Toolchain revalidation (D-002) | — | 0.06 | n/a | n/a | not measured | complete USD; tokens not recorded |
| Orchestration | Codex operator, Sol R1 | 27.2 | 4.24 | n/a | n/a | not measured | complete (time not reconstructible here) |
| Orchestration | Codex operator, Sol R2 | 18.2 | 2.47 | n/a | n/a | not measured | complete (time not reconstructible here) |
| Orchestration | Claude operator, Sonnet R1 and R2 | 30.4 | 13.04 | 1 h 21 min | 10 h 35 min | not measured | complete |
| Execution closure | Claude operator (closure record, the technical review) | 7.2 | 4.24 | 11 min | 11 min | not measured | complete |
| R01 | Orchestration and verification of the reviews | 7.4 | 2.52 | 14 min | 26 min | not measured | complete |
| R01 | 12 Opus 5.5 reviews and V10 smoke | 8.8 | 10.65 | 21 min | 23 min | not applicable | complete |
| Preparation and support of R02 | R02A package and support during Phase A | 5.7 | 6.30 | 11 min | 18 h 43 min | Phase A: 297 net minutes of diagnosis | complete in tokens; human effort only for Phase A |
| Preparation and support of R02 | R02A verification, R02B package and locks | 4.8 | 3.43 | 15 min | 5 h 20 min | Phase B: not timed | complete in tokens; human effort not measured |
| Unblinding and analysis | Unblinding and analysis | 15.5 | 6.45 | 13 min | 13 min | human review not measured | complete |
| Publication of the technical review | Publication of the technical review | 8.4 | 2.54 | 4 min | 4 min | human review not measured | complete |
| Complementary measurements | Complementary measurements per guideline | 23.1 | 14.25 | 42 min | 42 min | human review not measured | complete |
| Documentary closure | Technical and documentary closure | 21.1 | 9.07 | 17 min | 17 min | human review not measured | lower bound: the session is still open at the checkpoint |
| **Total** | | **322.9** | **141.76** | | | | lower bound |

**How to read the columns:**
- **Processed tokens:** uncached input + cache writes + cache reads + output; each model response is counted once, including subagents and context compactions.
- **Reference USD:** rates frozen on 2026-12-06; it is not an actual charge. The tokens of the `claude-haiku-5-5` subagent (about 0.1 M) have no frozen rate and only count in tokens.
- **Effective time:** for the generators and R01, the measured time of each attempt. For the operator sessions it is a **heuristic estimate**: sum of intervals of up to 10 min between consecutive records.
- **Calendar time:** from the first to the last record of the phase. The operator phases overlap with waits and with human work.

**Totals:** about 323 M processed tokens and **USD 141.76 of reference cost**. The generators are 17 % (USD 24.74); the rest of the cycle adds up to USD 117.02. Calendar from the first preparation record (2026-12-06) to the checkpoint: 116 h 44 min. Compared with the previous version (≈ USD 113), the later phases are added, as well as the context compaction that was not counted before (USD 0.20 in the closure and R02A session).

**Waits during the implementation (17 h 22 min; [closure §3.4](../../methodology/execution-notes.md)).** The previous version attributed them all to quota and token. Breakdown:

| Reason | Time | Detail |
|---|---:|---|
| Quota: window above the launch limit, until the reset | 7 h 23 min | Sol R1 2:31:08; Sonnet R1 2:08:11; Sonnet R2 2:44:10 |
| Authentication: token validity below the launch threshold | 1 h 29 min | Sonnet R1 1:04:14 (6 h rule); Sonnet R2 0:25:43 (60 and 30 min rules) |
| Other reasons | 8 h 29 min | 6:59:35 without resuming after the Codex quota reset (recorded at the time as quota); 1:05:33 of host suspension; 0:23:59 of sequence change (D-006) and driver restart |

Of those waits, 1:26:55 were due to rules relaxed later (50 % limit, 6 h and 60 min token rules). Sol R2 had no waits.

**Partial or non-reconstructible figures:**
- Tokens of the preflight calls and of the toolchain revalidation (USD only).
- Active time of the Codex operator sessions (Sol R1 and R2).
- S00 share within the preparation session: estimated from activity evidence, not measured ([12 §3](12-deterministic-guidelines.md#3-preparation-cost-of-v3-s00-separated-from-the-implementation-cost)).
- Human effort outside Phase A of R02: Phase B, approvals, review of reports and PRs.
- Actual subscription charges (ChatGPT Plus, Claude Pro): not recorded; zero marginal cost within the quota.
- Cost of the documentary closure after the checkpoint (including the final commit).

- **Actual expenditure:** the system was used with ChatGPT Plus and Claude Pro; the subscription charges are not recorded in the run. The marginal cost within the quota was zero.
- **Quota consumed during the implementation (estimate by calibration, [closure §3.6](../../methodology/execution-notes.md)):** Claude side, about USD 96 of reference cost, roughly half of a 7-day Pro window; Codex side, about USD 16, 28 % of its weekly window.
- **Measured human effort:** only the 297 net minutes of diagnosis in Phase A of R02. Phase B, the approvals (6 approval files during the implementation and R01; authorizations for the R02A and R02B locks and for the unblinding) and the review of the reports were not timed.

**Reduction opportunities:**
1. **V3 verification loop:** `quality/checks.sh` was executed 18–24 times per cell (4–12 subcommands per stage), within 174–185 verification runs per cell, compared with 84–124 in V2 ([08](08-guideline-metrics-matrix.md), X30/X34; the previous version counted text occurrences in the events, between 20 and 47 per stage). Running targeted T1 during the work and the full battery only once at the end directly attacks the extra cost of S01 and S02.
2. **Reading of the canonical guidelines:** the on-demand consultation was 0–4 actions per stage (1–7 per cell), almost all in S01. The V3 of Sonnet, with one consultation each, obtain the same R01 (85/90); there is no indication that the result depends on that consultation (not isolated). The previous figure (up to about 80 references in Sonnet R2 V3 S01) counted occurrences of the file names in the events, mainly in search outputs ([08](08-guideline-metrics-matrix.md), X33).
3. **Operation:** separate the operator account from that of the generators; the operator sessions consumed about 30–40 % of the Codex window.
4. **Parameterized and pre-approved policies:** they would have avoided about 1 h 27 min of waits due to rules later relaxed and several intermediate approvals.
5. **Orchestration and operation:** the orchestration of the implementation costs almost as much as the generators (USD 19.75 compared with 24.74; the previous version said "more than"). Adding preparation, closure, evaluation, analysis and documentary closure, the operator's work far exceeds that of the generators (table above). It is the main candidate for operational savings.
6. **Operator presence:** 8 h 29 min of waits were not due to quota or authentication, mainly to not resuming after a quota reset. Scheduling the resumption, or automating it within the approved rules, reduces the calendar without changing the consumption.
