# DT-013 — validation of the critical coverage measurement

**Author:** Roberto Camacho
**Date:** 2026-12-15
**Result:** the corrected measurement meets every criterion; the defect of the PoC-002 setup is reproduced.

[Report 11 §4.1](../../reports/en/11-guideline-classification-promotion.md#41-technical-review-of-dt-011-dt-013-and-dt-016) classified DT-013 as P-C and registered this validation for GGE v1.0: check, with several critical files of different coverage and at least one below the 90 % target, that the measurement omits none of them. It is a check of a tool configuration, not a new experiment, and it does not change any PoC-002 result. The experimental setup stays frozen; its loop is only read.

## Case

A disposable project with two languages and coverage known by construction. The critical scope mixes explicit paths and wildcards:

`backend/app/store.py` · `backend/app/*.py` · `frontend/src/booking/cancel.ts` · `frontend/src/booking/*.ts`

| Critical file | Changed-line coverage | Expected |
|---|---:|---|
| `backend/app/overlap.py` | 40/40 (100 %) | ok |
| `backend/app/pricing.py` | 19/20 (95 %) | ok |
| `backend/app/store.py` | 12/20 (60 %) | **below target** |
| `backend/app/queries.py` | Change inside a multi-line SQL literal | not measured, with the reason |
| `backend/app/legacy.py` | Not changed | unchanged |
| `frontend/src/booking/[id].ts` | 10/10 (100 %) | ok |
| `frontend/src/booking/cancel.ts` | 17/20 (85 %) | **below target** |
| `frontend/src/booking/submit.ts` | 23/25 (92 %) | ok |
| `frontend/src/booking/types.ts` | Changed, in no coverage report | not measured, with the reason |

The same scope is measured with its four paths in all 24 possible orders.

## Result

| Measurement | Critical files reported | Orders that show both files below target | Orders that show neither | Same result in every order |
|---|---:|---:|---:|---|
| Loop of the frozen setup (one `--include` per path) | 0 or 1 of 9 | 0 of 24 | 6 of 24 | No (3 different results) |
| All paths in a single quoted `--include` | 6 of 9 | 24 of 24 | 0 of 24 | Yes |
| **Corrected: per-file breakdown reconciled with the declared scope** | **9 of 9** | **24 of 24** | **0 of 24** | **Yes** |

- **The defect is in the repeated option.** In diff-cover 12.0.0 each `--include` replaces the previous one, so only the last path counts.
- **A single `--include` is not enough.** It measures what it can, but leaves out the changed critical files without measurable lines and the ones missing from the coverage report, without saying so.
- **The corrected measurement does not filter.** It takes the per-file breakdown of the ordinary run and checks every declared file against it. It also reports a path that matches no file, gives "NOT MEASURED" instead of a percentage when nothing is measurable, and fails with exit status 2 if a report cannot be read. Files below the target remain a warning (exit status 0).
- **Why the setup validation of PoC-002 did not detect it:** its DT-013 case declared a single path, `app/core.py`.

[`results.json`](results.json) has the complete result and each criterion.

## Files and use

| File | Content |
|---|---|
| [`critical_coverage.py`](critical_coverage.py) | Reference measurement. Python standard library plus diff-cover. A project may use it, adapt it or use another tool that meets the same criteria |
| [`validate.py`](validate.py) | Builds the case, runs the three measurements and writes the result to the path supplied |

```bash
python3 -B -I validate.py /tmp/dt-013-results.json
cmp results.json /tmp/dt-013-results.json
```

The rerun requires Git and uv with diff-cover 12.0.0. uv can use a local cache or download this public dependency.

## Limits

- The coverage reports (Cobertura XML and LCOV) and the diff are written by the script in the format that diff-cover reads. The case checks the critical measurement, not pytest-cov or Vitest, nor how each project generates its diff.
- It covers diff-cover 12.0.0 and line coverage. It says nothing about branches or the quality of the assertions.
- Each project still validates its own setup ([adoption guide](../../../../guidelines/adoption-guide.md), step 5).
