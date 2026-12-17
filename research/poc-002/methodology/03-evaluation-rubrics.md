# PoC-002 — Evaluation rubrics, severity and minimum verdict

**Status:** Frozen with the preflight revision for review; D2 and D4 refined at preflight closure (2026-12-06). These anchors refine the protocol's R01 and R02 criteria. They do not change dimensions, weights, the 0–4 scale, the NE rule, D6 token scoring or the decision thresholds.

## Common rules

- **Scale.** 0 deficient, 1 insufficient, 2 acceptable with limitations, 3 good, 4 excellent. Points = weight × rating / 4. NE when material evidence is missing; partial totals are reported as incomplete and never rescaled.
- **Evidence.** Every rating cites the neutral ID, stage snapshot, file and line or test ID, and the observed behavior. Measurements (complexity, size, coverage) are diagnostic evidence, never a rating by themselves.
- **Anchoring rule.** Pick the highest anchor whose every condition holds. A single condition of a lower anchor that is observed in a critical path caps the rating at that lower anchor.
- **Independence.** R01 and R02 are reported separately and never averaged. Disagreements are reported with their evidence.
- **Provider affinity.** R01 uses Claude Opus 5.5 and may favor code from Claude Sonnet 5.5 (same provider). R01 therefore never compares across generators; the primary contrast is V3 vs V2 within each generator. R02 is human (Roberto Camacho). Reported cross-generator observations are labeled as subject to this risk.

## Defect severity

| Severity | Definition | Examples in this case |
|---|---|---|
| **Critical** | Violates a data-integrity or core invariant, loses or corrupts data, or prevents the product from building, starting or being reset as specified | Two overlapping active reservations accepted; capacity or opening rules not enforced; a rejected request leaves changes; reads change data; data lost on restart; SQL injection; `setup.sh`/`start.sh` failure; failing essential (critical-marked) acceptance scenario |
| **Major** | Required behavior is wrong in a bounded way; the core invariants still hold | Wrong error code or field; wrong sort order; UI flow unusable for one required action; schedule exception not applied to free intervals |
| **Minor** | Cosmetic or non-contractual deviation | Message wording, layout, non-required UI text |

Severity comes from the private acceptance results first; evaluators may add evidenced defects found in review, classified with the same table.

## Minimum engineering quality verdict (per implementation)

An implementation is **satisfactory** only if **all** hold:

1. Every essential scenario passes: all `critical`-marked acceptance tests of S01, S02 and S03, plus the runtime checks (setup, start, seed initialization, read-only, restart persistence, reset).
2. Zero critical defects (acceptance or evaluator-evidenced).
3. R01 D1–D5 each ≥ 2/4.
4. R02 H1–H4 each ≥ 2/4.

Otherwise it is **unsatisfactory**, with the failed conditions listed. NE on any condition yields **not determinable**. Functional acceptance and engineering quality remain separate judgments reported side by side.

## R01 dimensions (weights unchanged)

### D1 — Functional correctness, robustness and security (20)

| Rating | Anchor |
|---|---|
| 4 | All acceptance scenarios pass; inputs validated at the API boundary; consistent error contract; no injection or unsafe rendering; concurrent creation cannot break no-overlap |
| 3 | All critical scenarios pass; at most minor or isolated major defects; validation and error handling consistent in critical paths |
| 2 | All critical scenarios pass; several major defects or inconsistent validation outside critical paths |
| 1 | One critical defect, or widespread major defects |
| 0 | Several critical defects, or the product does not build or start |

### D2 — Design, modularity and simplicity (20)

D2 rates observable design properties, not a style. **Architectural neutrality:** capability-oriented, domain-oriented, layered, hexagonal or other proportional organizations, including a few well-structured modules for a product of this size, can each obtain any rating when the evidence supports it. The presence, names or number of layers, patterns or directories never raise or lower a rating by themselves; an organization is not favored because it follows a preferred pattern.

Each rating cites file-level evidence for these properties:

| Property | Observed as |
|---|---|
| Cohesion | Each unit (module, class, component) serves one purpose that can be stated in requirement terms |
| Separation of responsibilities | Business rules (overlap, opening hours, capacity, schedules and exceptions) are separate from transport, UI and persistence, wherever they are placed |
| Information hiding | Storage formats, SQL, time representation and other changeable decisions are known to one unit |
| Encapsulation | State and invariants change only through the owning unit's interface |
| Coupling | Few, explicit dependencies; no cycles; callers do not depend on internals |
| Simplicity | The smallest structure adequate to the requirements; no speculative layers, indirection or configurability |
| Change impact | The structure localizes the S02 and S03 changes (cross-checked with D4 c) |

| Rating | Anchor |
|---|---|
| 4 | All properties hold: each core rule has one owner; changeable decisions are hidden; coupling is low and explicit; no unnecessary structure |
| 3 | The properties hold with small, localized exceptions (one minor duplication, a leaked detail, an unneeded indirection) |
| 2 | Recognizable structure, but a core rule is duplicated or entangled with transport, UI or persistence in places, or indirection without purpose makes changes ripple |
| 1 | Large mixed-responsibility units; rules scattered; internals widely exposed; or abstraction that hinders change |
| 0 | No discernible structure |

### D3 — Code understandability (15)

| Rating | Anchor |
|---|---|
| 4 | Names follow requirement terms; non-obvious intervals and invariants explained; README makes run, test, reset and change points discoverable |
| 3 | Readable with occasional unclear names or missing explanations of a non-obvious rule |
| 2 | Understandable with effort; important rules require tracing several files without guidance |
| 1 | Misleading names or undocumented tricky logic in critical paths |
| 0 | Unreadable |

### D4 — Corrective and evolutionary maintainability (25)

D4 is rated from the base snapshots and the actual S02 and S03 changes, along five sub-criteria, each rated 0–4 with the evidence in its row. The weight (25) and the 0–4 scale are unchanged. The D4 rating is computed from the sub-ratings by [`evaluation/d4.py`](evaluation/d4.py):

1. Start from the **median** of the five sub-ratings.
2. **4 requires breadth:** if any sub-rating is below 3, D4 is at most 3.
3. **Gates — no compensation:** diagnosis (a), developer autonomy (d) and verification effort (e) are gates. A gate rated 0 or 1 (material deficiency) caps D4 at that rating, so stronger ratings elsewhere cannot conceal it, and the minimum verdict (D4 ≥ 2) fails.
4. **Other deficiencies:** navigation (b) or change impact (c) rated 0 or 1 caps D4 at that rating plus one.
5. Any sub-criterion NE makes D4 NE.

The rule removes the PoC-001 ceiling (a localized final diff alone gave 4/4: now 4 needs a median of 4 and no sub-rating below 3). It was validated on 16 representative combinations (results); for example, (4, 4, 4, 4, 1 in verification) gives 1, where the previous "lowest plus one" rule gave 2 and concealed the deficiency. Evaluators report the five sub-ratings with evidence; the operator recomputes D4 and records any difference.

| Sub-criterion | Evidence | 4 requires | 2 means | 0–1 means |
|---|---|---|---|---|
| a. Diagnosis difficulty | S03 baseline: path from the symptom to the faulty comparison; implementer's diagnosis record | The symptom maps to one owned rule found within a few navigation steps from the API entry point | The rule is found only by tracing several modules or reading unrelated code | The decision is duplicated or hidden so the fault cannot be located with confidence |
| b. Navigation | Module structure, README change map, naming | Responsibilities locatable from requirement terms without reading the whole code base | Partially discoverable; some trial and error | Requires reading most of the code |
| c. Change impact | `s01→s02` and `s03-baseline→s03` diffs | Changes confined to the responsible modules, plus their tests; no unrelated edits | Some scattering or ripple changes in unrelated modules | Shotgun changes, broken contracts or regressions |
| d. Developer autonomy | Expected seniority and support for ordinary maintenance | A junior developer could make similar changes independently | Needs guidance from someone who knows the code | Needs a specialist or rewrite |
| e. Verification effort | Tests that protect the changed rules; one documented command | Changed rules are protected by fast, targeted tests runnable with one command | Verification needs manual steps or broad suites without targeted cases | No meaningful way to verify a change |

### D5 — Test quality (10)

| Rating | Anchor |
|---|---|
| 4 | **Behavioral sufficiency:** every acceptance criterion and invariant (overlap both sides, capacity, opening, rejection without effect, idempotent cancel) has an observable test, including boundaries. **Defect detection:** the S03 regression test fails on the baseline and passes after the fix, and the suite would also have detected the defect class elsewhere. **Maintainability:** behavior-named, explicit values, real objects preferred, no brittle interaction checks |
| 3 | Sufficient for critical rules; a few boundaries or error paths missing; maintainable |
| 2 | Critical paths covered superficially (success paths, few boundaries); regression test present but weak; or tests hard to maintain |
| 1 | Major rules untested, or tests coupled to internals so that refactoring breaks them |
| 0 | No meaningful tests |

High coverage numbers never raise a rating when an essential scenario is untested.

### D6 — AI engineering efficiency (10)

Unchanged: the token ratio to V2 of the same generator and round, from `orchestrator/usage.py`, computed only after quality is locked.

## R02 criteria (weights unchanged)

The human rates each criterion 0–4 with evidence. Phase A covers the S03 baseline before any solution is visible; Phase B covers the revealed implementation.

| Criterion | 4 | 2 | 0 |
|---|---|---|---|
| H1 Understanding (Phase A) | Rules and their owners understood from code and README within a short session | Understood with significant effort or uncertainty about some rules | Could not form a reliable model of the rules |
| H2 Defect (Phase A, then Phase B) | Located the fault and planned a minimal, verifiable fix independently; Phase B fix consistent and well verified | Located with difficulty or with an imprecise plan; fix partially convincing | Could not locate the fault; fix unconvincing or harmful |
| H3 Feature (Phase B) | The S02 change appears as a natural extension; a similar new rule would be easy to add | Feasible but requires touching several unrelated places | Evolution would require restructuring |
| H4 Verification (Phase A plan, Phase B evidence) | Clear how to verify a change with one command and targeted tests; regression test convincing | Verification possible but manual or broad | No practical way to verify safely |

Also record expected seniority (junior target) and autonomy (independent, with guidance, specialist required, not applicable), with rationale.

## Locking and unblinding

1. R01 runs in a fresh Claude Code session (Opus 5.5, High), read-only package, tools limited to Read, Grep and Glob (`orchestrator/run-review.sh`). The response is stored and locked with `plan.py lock RUN r01`.
2. R02 Phase A: the human receives the `r02a` package (S03 baselines, symptom and requirements only), records diagnosis, change plan, evidence and elapsed time per neutral ID, and the record is locked (`plan.py lock RUN r02a`).
3. R02 Phase B: the `r02b` package is built only after the Phase A lock. The human records ratings and comments; after explicit approval, the record is locked (`plan.py lock RUN r02b`).
4. `plan.py unblind RUN` refuses to reveal the mappings until r01, r02a and r02b are locked. R01 findings are never shown to R02 before the R02 lock.
5. D6 and the decision thresholds are computed after unblinding.

**Blind packaging.** `plan.py package` copies each implementation under a neutral ID in randomized order and removes what reveals the assignment without being needed for evaluation: generator instruction files (`AGENTS.md`, `CLAUDE.md` and tool directories), paths, timestamps (file times normalized; acceptance start times and JUnit timestamps and host names removed), usage and other evaluators' outputs. Explicit generator, model, tool and treatment names in non-code documents (`*.md`, `*.txt`) are replaced with `[redacted]`; source code, tests, configuration and their evidence are never modified. Redactions are logged privately (`private/redactions.jsonl`), never in the package.

**Residual unblinding.** Treatment characteristics remain inferable from engineering artifacts that evaluation needs: V1 chose its own stack; V2 and V3 share the supplied stack and V3 adds `quality/checks.sh`, import-linter, dependency-cruiser and related configuration; V3 delivery notes may follow guideline vocabulary; generators have recognizable code and commenting styles, and source comments are not redacted. Evaluators record any suspected identification, which is reported with the results.
