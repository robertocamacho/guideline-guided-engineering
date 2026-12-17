# 10 · Resolution of review findings REV-01–REV-08 — PoC-002

> English translation of [10-resolucion-hallazgos-revision.md](../10-resolucion-hallazgos-revision.md). The Spanish edition derives from the approved original and prevails if the two differ.

This document records how each finding of the external review of the technical review was resolved and with what evidence. It does not change locked results, thresholds or protocol verdicts: it corrects statements in the reports, turns calculations into checks and documents classifications with the evidence that already existed.

## Resolution matrix

| ID | Finding | Disposition | What was done | Evidence |
|---|---|---|---|---|
| REV-01 | Explicitly verify the absence of critical defects identified by R01 in the minimum verdict | **Resolved** | `verify.py` §4b reads the defect table and the minimum verdict inputs of the 12 R01 reviews. It fails if any critical row does not correspond to the defect injected in S03-baseline and fixed, or if the review does not state "none" in the delivered product. It also checks that the R02 records do not classify defects as critical. The minimum verdict is recalculated per cell with the four conditions of the rubric | Output of `verify.py`: 12/12 without residual critical defects. Critical rows: only the injected defect (8 reviews classify it as critical and 4 as major: 2LT8, 4L5J, HPHE and LOMF; report 02 said 9 and 3, and is corrected). DI53 marks e3 as "critical if e3 were critical"; the harness marks it `major`, so it does not count |
| REV-02 | Verify that all the expected critical tests were executed and passed | **Resolved** | `verify.py` §4a derives from the harness the `critical` tests that apply to each stage: 15 marked, of which 5 are S02-only and 1 S01-only. It checks in the 36 stages that the executed set is exactly the expected one (10 in S01; 14 in S02 and S03), that the skipped ones are the planned ones, that none fails and that the 7 runtime checks pass | 12/12 cells. Sources: `evidence/acceptance/*/*/*/s0?/acceptance-neutral.xml` and `../orchestrator/acceptance/test_acceptance.py` |
| REV-03 | Distinguish reproducibility from the repository from that which requires local evidence | **Resolved** | The distributed verifier uses `[repo]` for reconstruction and integrity and `[derived]` for consistency checks on the distributed derivatives. Some measurements still require the underlying operator records. | [Evidence and verification](../evidence/README.md), [02 §1](02-technical-report.md#1-sources-traceability-and-integrity), output of `verify.py` |
| REV-04 | Correct the attribution of the 17 h 22 min of interruptions | **Resolved** | Reports 01, 02 and 06 attributed the whole wait to quota and token. It is replaced with the breakdown of the closure: quota 7:23:29, authentication (token validity below the launch threshold) 1:29:57 and other reasons 8:29:07. The latter are 6:59:35 without resuming after the Codex quota reset, 1:05:33 of host suspension and 0:23:59 of sequence change (D-006) and driver restart. 1:26:55 were due to rules relaxed later | [05-execution-closure §3.4](../../methodology/execution-notes.md), [`data/economics/balance.json`](../data/economics/balance.json) |
| REV-05 | Classify the e3 failure: functional breach, insufficiently specified demand or limitation of the harness | **Resolved without modifying results** | Classification per cell with the JUnit, the text of the requirements, the R01 causes and the frozen code. See the following table | [02 §3](02-technical-report.md#3-objective-results) |
| REV-06 | Adjust the statements on individual effectiveness of guidelines | **Resolved** | Report 05 distinguishes in separate columns compliance (measured), association (descriptive, within the bundle) and causality (cannot be evaluated with this design). The sentences of 05, 06 and 07 that suggested an individual effect were reworded | [05 §2–§3](05-guideline-effectiveness.md), [06](06-lessons-learned.md), [07](07-recommendations.md) |
| REV-07 | Distinguish the autonomy and seniority estimated by the evaluators from that demonstrated in real tasks | **Resolved** | The seniority and autonomy of R01 (D4 d) and R02 are **estimates** by the evaluators. The only real task done by a person was the blind diagnosis of Phase A: the evaluator located the defect in 12/12 and the time was measured. The evaluator did not act as a reference junior developer, no person implemented fixes or evolutions, and Phase B was not timed. H-10 remains "not supported" only as an estimate; demonstrated junior autonomy is **not determinable** | [04 H-10](04-hypotheses-and-verdicts.md), [02 §5](02-technical-report.md#5-r02-human-phase-a--phase-b), [01 §1](01-executive-report.md) |
| REV-08 | Turn the D6 sensitivity and the primary contrasts into checks of the verifier | **Resolved** | `verify.py` §4d compares, per group, the attempts with a refused tool and the revised D6 points with report 04. §4e compares the four V3–V2 contrasts (ΔR01, ΔD4, ΔR02, ratio and protocol band) with `data/compare.json` and with the values of 01/04. It also checks that no pair reaches the provisional adoption band. Before, they were only printouts | Output of `verify.py` |

## REV-05 · Classification of the e3 failure

**Applicable requirements:**
- S01: "Use visible labels exactly as written (case-sensitive) so they are the accessible names".
- S02: "Field `Schedule room` (selection of a room)…; Fields `Exception date`, `Exception opening`… and a button `Save exception`".

**Tolerance of the harness.** The harness accepts an accessible name that starts with the label and continues after a space, because a control nested in its `<label>` appends its value. That tolerance is only recorded in operator documentation ([01-functional-case.md](../../methodology/01-functional-case.md), "Label matching"); the generators did not receive it.

| Cell | R01 ID | Failing step (JUnit) | Cause (R01 and frozen code) | Classification |
|---|---|---|---|---|
| Sol R1 V3 | 829B | `select_option` on `Schedule room` | `<label>` with the text and the `<select>` nested without a separator: the accessible name becomes "Schedule room" joined to the option text | **A. Breach of the accessible name requirement** |
| Sol R2 V3 | OHP5 | Same | Same (`<span>` + `<select>` inside the `<label>`) | **A** |
| Sol R2 V2 | LOMF | Same | Same (`Field` component) | **A** |
| Sonnet R2 V2 | DI53 | Same | Same (text and `<select>` on different lines; JSX removes the space) | **A** |
| Sonnet R1 V2 | C96N | Same | Same, and in addition the options say "Atacama (atacama)" | **A + B** |
| Sonnet R1 V1 | NDF2 | Same | Correct label (`htmlFor`), but the options say "Name (id)" and the test chooses "Atacama" | **B. Insufficiently specified demand (text of the options)** |
| Sol R1 V2 | 4L5J | `fill` on `Exception date` | The exceptions form only exists after `Show schedule` and disappears when the room changes | **C. Insufficiently specified demand (availability of the form)** |
| Sol R2 V1 | 2LT8 | Same | Same (`setSchedule(null)` unmounts the form) | **C** |

**Reading of the classification:**
- **A (5 cells)** is a real and literal breach of the accessibility requirement. Its impact is low for a sighted user: a screen reader announces the label joined to the option. The boundary between passing and failing depends on a space, because of the tolerance of the harness.
- **B and C (3 cells)** are specification gaps. The requirement does not say what text the options carry or whether the exceptions form must always be available, and the harness assumed a specific answer.
- **Limitation of the harness:** in no cell did the harness malfunction with respect to its documented design. Its path and its tolerance were not in the delivered requirements.
- **Results unchanged:** e3 remains a `major` failure in 8/12 and the minimum verdict does not change, because e3 is not critical.
- **Decision of the joint review:** this classification is accepted and the results are kept.
- **For the primary contrast:** the two V3 of Sol fail because of cause A (real breach); the V3 of Sonnet pass. Among the V2, 3/4 fail because of A and 1/4 because of C.

## Associated corrections in the reports

| Report | Change |
|---|---|
| 01 | Minimum verdict with an explicit check (REV-01/02); waits broken down (REV-04); estimated versus demonstrated seniority (REV-07); classification of e3 (REV-05); consolidated economic balance |
| 02 | Reproducibility (REV-03); e3 (REV-05); autonomy (REV-07); validity of the harness; §12 replaced with the consolidated balance and the breakdown of waits |
| 04 | H-01/H-02 with the explicit check; H-10 separated into estimated and demonstrated; sensitivities checked by `verify.py` |
| 05 | Compliance, association and causality separated; D-01 by language; duplication in three magnitudes; UI texts with an n/4 denominator per treatment and presence separated from externalization; declared and executed tests; total coverage versus coverage of changes; test maintainability; explicit versus total breaches |
| 06, 07 | Lessons and recommendations reworded or withdrawn when they lost support (see the final note of each document) |
| 08 | Type of each metric (deterministic, heuristic, qualitative); new exploratory metrics X41 (UI texts) and X42 (declared and executed tests) |
