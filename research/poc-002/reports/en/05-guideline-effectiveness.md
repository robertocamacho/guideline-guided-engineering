# 05 · Effectiveness of the guidelines (v0.3) in PoC-002

> English translation of [05-efectividad-guidelines.md](../05-efectividad-guidelines.md). The Spanish edition derives from the approved original and prevails if the two differ.

**Scope of the judgment.** V3 received the complete bundle: instruction card (`AGENTS.md`/`CLAUDE.md`, 8.9 KB), security profile (8.1 KB), deterministic configuration (DT) and the canonical guidelines on demand (106 KB + 11 KB). The design **only isolates the effect of the bundle** (V3 vs V2). No individual contribution was isolated experimentally.

**Three levels that this report keeps separate:**

| Level | What it states | How it is measured here | What it does not allow one to say |
|---|---|---|---|
| **Compliance** | V3 did what the guideline asks | V3 snapshots, `DELIVERY.md` and events; metrics of [08](08-guideline-metrics-matrix.md) and signal review (08 §6) | That this improves the result |
| **Association** | Where it is complied with, the results (R01, R02, acceptance, consumption) are different | Descriptive comparison of the 4 V3 cells with V1/V2, within the bundle | That the guideline is the cause: other rules of the bundle vary at the same time and n = 4 |
| **Causality** | The guideline produces the effect | **Cannot be evaluated with this design**; only for the complete bundle (V3 vs V2) | — |

**Status after the joint review.** The measurements in this report do not change. The review approved the interpretations on local and global complexity, test maintainability, build environment security, visual style, the scope of deterministic tools, and promotion criteria. The [executive report](01-executive-report.md) summarizes these conclusions. The resulting classification is in [report 11](11-guideline-classification-promotion.md).

The S00 coverage matrix already warned that "coverage does not mean compliance or effectiveness". The detail per guideline (29 canonical, DT-001–DT-042 and T01–T12) is in [08](08-guideline-metrics-matrix.md); section 7 summarizes its results. Section 8 records an observation outside the framework: the visual style of the interface. Those metrics are **exploratory**: they were measured after unblinding, do not change verdicts or thresholds, and do not isolate the effect of any guideline.

## 1. Effect of the set (attributable to the bundle)

| Result | V3 vs V2 (4 pairs) | Assessment |
|---|---|---|
| R01 quality /90 | +6.25, +6.25, +22.5, +11.25 | Favorable |
| D4 maintainability | +6.25, +6.25, +6.25, 0 | Favorable |
| R02 human perception | +18.75, +25, +31.25, +6.25 | Favorable with reservation (unblinding) |
| Functional acceptance | Equal in critical tests; `e3` fails in 2/4 V3 (Sol, because of the accessible name) and 4/4 V2 | Neutral to slightly favorable |
| Product security | No difference: 0 defects in all of them | Inconclusive (low-risk case) |
| Development supply chain | 9 moderate advisories in V3, 0 in V2 | **Unfavorable** |
| **Estimated** autonomy and seniority (R02) | "independent": V3 2/4, V2 3/4; semi senior in all of them | No improvement; demonstrated autonomy not measured |
| Reproducibility | V3 the most stable between rounds | Favorable |
| Consumption (D6) | ×1.48 to ×3.74 in tokens; ×1.39 to ×2.53 in USD | **Unfavorable** (outside the adoption band) |
| Time | +28 % to +159 % | Unfavorable |

## 2. Guidelines: compliance, association and candidacy

Values in the order Sol R1 · Sol R2 · Sonnet R1 · Sonnet R2 when four are given. "Association" is always descriptive and within the bundle; individual causality cannot be evaluated and is not repeated in each row.

| Guideline | Compliance in V3 (measured) | Descriptive association with results | Reading | Candidacy |
|---|---|---|---|---|
| **D-01** function complexity and length (DT-001/002) | **Complexity.** Python (Radon): maximum V3 10 · 10 · 12 · 12, compared with V2 9 · 11 · 9 · 9 and V1 12–14. TS: maximum V3 8 · 8 · 9 · 9, compared with V2 8–14 and V1 11–22. **Length.** Longest Python function V3 34–138 (V2 34–149; V1 164–319), with > 60 lines in V3 1 · 0 · 0 · 1. Longest TS function V3 60–164 (V2 145–589; V1 144–868), with > 60 lines in V3 4 · 4 · 0 · 1 (V2 6 · 2 · 4 · 4). The signals above the reference were recorded and justified (08 §6) | R02 H1 of V3 is 3–4, compared with 2–3; the evaluator criticizes the large files and functions of V1. R01 D2 only improves in Sonnet R1 | Compliance: clear in TS length (mainly Sonnet) and in the upper bound; there is **no** lower Python complexity than in V2. Favorable association in length | **Keep** the length rule. **Adjust** the signal record: the justification is lost when `DELIVERY.md` is overwritten; a cumulative record is advisable |
| **D-02** file size (DT-004/005) | No V3 production file exceeds the reference (Py > 800, TS > 240): 0/4. V2 1/4 and V1 3/4 in TS. The largest V3 production file has 265–367 lines | The human evaluator criticizes `main.tsx` of 965 lines (Sol R1 V1) | High compliance; favorable association | **Keep** |
| **D-03/ENG-05** documentation, README and change map | Public Python docstrings 80–100 % (V1/V2: 0–28 %). README of 90–155 lines (V2: 62–78) with "where to change" tables. **UI resource file present**: V3 4/4, V2 0/4, V1 0/4. **Externalization** (heuristic X41): in V3 no visible texts remain as literals in components, except 8 format `placeholder` in Sonnet R2; in V1/V2, 52–93 literals per cell remain | R01 D3 = 4 in Sonnet V3; R01 and R02 cite the README maps as navigation evidence (D4 b = 4 in 3/4 V3) | High compliance; favorable association | **Keep** |
| **D-07** information hiding and boundaries | Uneven. Sonnet V3 isolates the rule in the domain (`Slot.overlaps`, `domain.py`); Sol V3 leaves it in persistence (`Session.occupied`) or in duplicated SQL. No import cycles in any cell | Where it is complied with, R01 gives D2 = 3 and D4 = 4 with a–e = 4; where it is not, D2 = 2 (OHP5) | Irregular compliance (R01 judgment); favorable association where it is complied with | **Adjust**: require a single and explicit owner of each central rule, declared in the README |
| **D-09** reuse and duplication | Without a tool; it is a judgment rule. Low **textual** duplication in the 12 cells: 0–4 clone windows, 0–24 duplicated lines and 0–3.9 % per language (section 7). It does not detect the **semantic** duplication of OHP5 (overlap and capacity in Python and SQL), where the injected defect lived | R01 points it out in V1, V2 and Sol R2 V3 | It was not reliably complied with in Sol R2 V3; the textual metric does not inform about the relevant duplication | **Experiment with** a "single owner" test for each rule |
| **D-05/T01–T12/ENG-04** tests | Volume: **declared** in code 66–251 Python functions per V3 (V2: 38–76) and 19–51 frontend cases (V2: 8–31); **executed** with parameterizations 196–452 Python cases (V2: 97–169; V1: 45–174). Test/production LOC ratio 1.10–1.25 (V2: 0.80–0.99). S03 regression present in the 12. When re-run, the own suites pass in 12/12. **Total** Python **coverage** equally high in the three treatments (97–100 %); frontend branches somewhat higher in V3 (89–95 % compared with 80–87 %) | R01 D5 = 4 in Sonnet V3 and 3 in Sol V3, the same as V2. It did not detect `e3` in Sol V3: their e2e tests locate the label by substring | High compliance in volume; weak association with quality; high cost | **Adjust**: UI contract tests by exact accessible name; prioritize sufficiency over volume |
| **Maintainability of the test code** (D-05, DT-019) | Ruff PT in tests: V3 0 in 4/4, V1/V2 1–16. Python assertions ×2 (V3 249–343, V2 109–150) | The 6 "with guidance" ratings of R02 cite the need for AI support for the tests, also in the two V3 of Sol | Consistent style, but more volume to understand. Possible unfavorable association with the estimated autonomy | **Experiment with** smaller suites organized by rule |
| **ENG-03** delivery evidence (`DELIVERY.md`) | Present in 12/12; V3 uses it to justify signals, NOT RUN and limitations | R01 and R02 use it as evidence: paths, commands, limitations (e.g. audit NOT RUN) | High compliance; favorable association with evaluability | **Keep**, trimming the T01–T12 lists to what changes |
| **ENG-06/DT-011–014** coverage and automatic checks | `checks.sh` was executed 18–24 times per cell (4–12 subcommands per stage). There were 174–185 verification runs per cell (V2: 84–124; V1: 15–32). No stage ended with a failed verification. **Coverage of modified code:** it is recorded, reported by the implementer, in the frozen `DELIVERY.md` of the four V3 (value in 9 of 12 stages, 95–100 %; [11 §4.1](11-guideline-classification-promotion.md)). It was not re-run uniformly; the measure in this table is total coverage | Coverage does not raise ratings (by design of the rubric). Probable driver of the extra cost of S01/S02, not isolated | High compliance; no association with quality and unfavorable with cost | **Adjust**: full battery and coverage only once before the delivery |
| **DT-010** validity of references (remark) | Implemented | It introduced 9 dependencies with moderate advisories in the 4 V3. The link is mechanical: they are the packages added by the S00 configuration of DT-010 | Adverse effect traceable to its configuration | **Retire or replace** with a check without vulnerable dependencies. Validate `npm audit` of the template in S00 |
| **DT-036** vulnerable dependencies | Partial by design: NOT RUN without network, reported as the instruction requires | It did not detect what DT-010 introduced; the operator's post-freeze audit did | The bundle cannot comply with its own rule in the frozen environment | **Adjust**: audit the template in S00 with network and keep the operator's audit as a control |
| **DT-021** import-linter (conditional) | Declared only in 1/4 V3 (Sonnet R1) | No observable difference from Sonnet R2 V3, which did not declare it and obtained the same result | Inconclusive | **Simplify** (optional) or **experiment** with boundaries declared by default |
| **DT-020/025/026/038** cycles, catches, promises, unsafe patterns | Blocking lint. No cycles or broad catches in any cell. SQL built by string formatting (Ruff S608): V1 2 · 0 · 6 · 4, V2 0/4 and V3 only Sonnet R1, with 3 suppressions without a written reason | No defects of those classes were observed in any treatment (injection acceptance passes in 12/12) | No observable contrast | **Keep** (low cost); require the reason for each suppression in a verifiable way |
| **SEC-01…06** security profile | Read in S01 | V1/V2 equally secure in this Basic-level case | No observable contrast | **Experiment** in a case with a material security surface |
| **RF-01…05, ENG-07, DT-034** refactoring and separation of changes | Declared in `DELIVERY.md` ("no refactoring was performed") | D4 c = 4 in 3/4 V3, compared with 1/4 V2 | Weak favorable association | **Keep** |
| **§0.3–0.4 proportionality and flow** | Followed | The extra cost of V3 in S01 (×4.2 in Sonnet) contradicts the principle of proportionality in a low-complexity case | Unfavorable in cost | **Adjust**: profiles proportional to complexity (e.g. a light mode) |
| **Canonical guidelines on demand (RF-03 and others)** | Consulted 0–4 times per stage (1–7 per cell: 5 · 7 · 1 · 1), almost all in S01. Their names appear up to 91 times in the events of one stage, mainly in search outputs | The V3 of Sonnet, with 1 consultation each, obtain 85/90 and 100/100 | Low use; nothing indicates that the result depends on consulting them (not isolated) | **Experiment**: card only versus card plus canonical guidelines |

## 3. Associations per guideline: hypotheses for an ablation (not effects)

1. **The clearest coincidence**: single owner of the rule, change map in the README, and small TS files and functions (D-07, D-03, D-01/02). In the V3 of Sonnet they are complied with together and all the indicators are at their maximum. In those of Sol the single owner fails and the improvement is limited to D4. With n = 4 cells and rules that vary at the same time, it is a hypothesis to isolate, not an effect.
2. **More tests and more checks are not accompanied by more quality** in the same proportion, but they are by more cost. D5 of V3 is equal to V2 in Sol.
3. **Tools added by the DTs** (remark, import-linter): little observable effect and, in one case, harm traceable to their configuration in the development supply chain.

## 4. Contradictions, redundancies and unnecessary costs

- **Contradiction:** ENG-06 says that "high/critical vulnerabilities block", but DT-036 reports NOT RUN without network. The bundle cannot comply with its own rule in the frozen environment and also adds dependencies with advisories. The v1.0 corrects it (corrections 4, 5 and 8 of the technical review).
- **Contradiction:** proportionality (§0.3–0.4) clashes with applying the full T01–T12, coverage and `checks.sh` in each iteration of a small case.
- **Redundancy:**
  - coverage of changed lines (DT-011–014), plus T01–T12, plus the `DELIVERY.md` evidence on the same matter;
  - DT-003/DT-033, partial, which repeat metrics without a threshold that guides action.
- **Probable unnecessary cost:** repeating `checks.sh` (18–24 runs per cell) and verification in general (174–185 runs per cell in V3, compared with 84–124 in V2) without an observable differential effect on acceptance.

## 5. Gaps with respect to the objective of autonomous maintainability by humans

- **No implementation reaches the junior objective according to the R02 estimate**: semi senior in 12/12. It is an estimate by the evaluator. **Demonstrated** autonomy was not measured: no junior developer performed maintenance tasks, and the only real task (the Phase A diagnosis) was done by the evaluator.
- The guidelines do not contain an operational criterion of "readable by a junior", such as onboarding walkthroughs, guided change examples or an explanation of the domain model for beginners.
- The human evaluator recurrently penalizes **embedded SQL, hard-coded literals** and **dispersion between frontend and backend**, also in V3 of Sol. Those topics are poorly covered by verifiable rules. The UI texts were indeed externalized in V3 (section 7), so the "literals" that R02 points out in V3 are of another kind.
- The estimated autonomy ("independent") does not improve with V3: 2/4, compared with 3/4 in V2. The six "with guidance" ratings attribute the support needed to the tests. That suggests that extensive suites increase the understanding load.

## 6. Summary of candidates (without modifying the canonical guidelines)

| Action | Guidelines |
|---|---|
| Keep | D-01 (function length), D-02 (file size), D-03/ENG-05, ENG-03, RF/ENG-07, DT-020/025/026/038 |
| Adjust | D-07 (declared single owner); D-05/T01–T12 (accessible UI contract; sufficiency versus volume); ENG-06/DT-011–014 (one final run); DT-036 (audit in S00); §0.3–0.4 (proportional profile); DT-001/002 signals (cumulative record of the accepted signals, which is currently lost between stages); inline suppressions (verifiable reason) |
| Retire or replace | DT-010 as configured (remark-cli/remark-validate-links) |
| Experiment again | D-09 with a single-owner test for each rule; smaller test suites; DT-021 by default; card alone versus card with canonical guidelines; SEC in a case with material risk; card versus tooling ablation |

The complete classification to promote a v1.0, with all the guidelines and explicit criteria, is in [11](11-guideline-classification-promotion.md). There D-09 moves from "experiment" to P-A (promote and adjust).

**Reworded in this review:** "Keep D-01/D-02 (size and complexity)" becomes "Keep D-01 (length) and D-02". The Python complexity of V3 is not lower than that of V2, so there is no basis for attributing an improvement to it. The recommendation on ENG-06 is kept, but it no longer rests on the coverage of changes, which cannot be reconstructed. The later review of DT-011 found that measure documented, per stage, in the frozen `DELIVERY.md` files ([11 §4.1](11-guideline-classification-promotion.md)).

## 7. Metrics per guideline (exploratory complement)

Source: [08-guideline-metrics-matrix.md](08-guideline-metrics-matrix.md) and [`data/guidelines/`](../data/guidelines). Each cell shows 4 values in the order Sol R1 · Sol R2 · Sonnet R1 · Sonnet R2.

**How it was measured.**

- **Established metrics (E):** those of the protocol, already published: acceptance, diffs, audit, consumption, R01 and R02.
- **Exploratory metrics (X):** measured on the 48 frozen snapshots (S01, S02, S03-baseline and S03 of the 12 cells) and the 36 event logs. A single instrument was applied to all the treatments: Ruff 0.16.3, Radon 6.0.1, Pylint 4.1.5 and ESLint 9.39.5 (the versions pinned in V3), without the configuration or suppressions of each snapshot. The own test suites were re-run on copies of S03, with the environments that the acceptance harness installed from each snapshot.
- **Metric type:** *deterministic* (fixed algorithm or tool), *heuristic* (lexical or regex classification, or grouping by the operator) or *qualitative* (judgment of R01, R02 or the operator). It is given in the "Type" column and in the catalog of 08.
- **References, not thresholds.** The values > 10, > 60, > 240 and > 800 are those written in the guidelines themselves and are only used for counting. No new thresholds are introduced.
- **No individual causality.** The V3–V2 differences belong to the bundle.

### 7.1 Results per guideline

| Guideline | Metric (origin; type) | V1 | V2 | V3 | Descriptive reading |
|---|---|---|---|---|---|
| D-01 / DT-001 | Maximum complexity per function, Python, Radon (X; deterministic) | 13 · 14 · 12 · 14 | 9 · 11 · 9 · 9 | 10 · 10 · 12 · 12 | V3 is not lower than V2 in Python; both below V1 |
| D-01 / DT-001 | Python functions with complexity > 10, Radon (X; deterministic) | 1 · 1 · 3 · 2 | 0 · 1 · 0 · 0 | 0 · 0 · 1 · 1 | One per cell in the V3 of Sonnet, none in those of Sol |
| D-01 / DT-001 | Maximum complexity per function, TS (X; deterministic) | 22 · 16 · 14 · 11 | 9 · 14 · 8 · 8 | 8 · 8 · 9 · 9 | V3 the narrowest range; no TS function > 10 in V3 |
| D-01 / DT-002 | Longest Python function, lines (X; deterministic) | 314 · 190 · 164 · 319 | 113 · 146 · 149 · 34 | 138 · 43 · 34 · 66 | V1 far above; V2 and V3 overlap |
| D-01 / DT-002 | Python functions > 60 lines (X; deterministic) | 2 · 1 · 1 · 1 | 1 · 1 · 1 · 0 | 1 · 0 · 0 · 1 | No clear V3–V2 difference |
| D-01 / DT-002 | Longest TS function, lines (X; deterministic) | 868 · 173 · 144 · 481 | 191 · 589 · 145 · 202 | 164 · 147 · 60 · 78 | The upper bound drops in V3 |
| D-01 / DT-002 | TS functions > 60 lines (X; deterministic) | 2 · 1 · 3 · 1 | 6 · 2 · 4 · 4 | 4 · 4 · 0 · 1 | Fewer in the V3 of Sonnet; in Sol V3 they are justified UI components |
| D-02 / DT-004/005 | Production file above the reference (X; deterministic) | TS > 240 in 3/4 | TS > 240 in 1/4 | 0/4 | V3 complies in all the cells |
| D-03 / DT-008 | Docstrings of the public Python API, % (X; deterministic) | 0 · 0 · 12 · 21 | 0 · 2 · 11 · 28 | 100 · 100 · 80 · 100 | The sharpest compliance difference of the bundle |
| ENG-05 / DT-028 | UI text resource file present (X; heuristic) | 0/4 | 0/4 | 4/4 | Presence, not complete externalization |
| ENG-05 / DT-028 | UI strings in resources, % versus literals in components (X; heuristic) | 0 · 0 · 0 · 0 | 0 · 0 · 0 · 0 | 100 · 100 · 100 · 90 | In V3 only 8 format `placeholder` remain (Sonnet R2); in V1/V2, 52–93 literals per cell |
| D-07 / DT-020 | Python / TS modules; cycles (X; deterministic) | 2–5 / 1–5; 0 | 5–8 / 5–11; 0 | 8–12 / 10–26; 0 | V3 decomposes more. No cycles in any cell |
| DT-021 | import-linter contracts declared (E; deterministic) | 0/4 | 0/4 | 1/4 | No observable difference between Sonnet R1 V3 (with contracts) and Sonnet R2 V3 (without them) |
| D-09 | Textual clone windows, Py + TS (X; deterministic) | 2 · 0 · 1 · 0 | 1 · 2 · 1 · 1 | 0 · 1 · 4 · 0 | Few in all of them |
| D-09 | Duplicated lines Py / TS (X; deterministic) | 0/24 · 0/0 · 18/0 · 0/0 | 0/18 · 0/24 · 0/12 · 0/12 | 0/0 · 0/12 · 16/12 · 0/0 | At most 24 lines per language |
| D-09 | Duplication Py / TS, % of normalized lines (X; deterministic) | 0/3.6 · 0/0 · 2.4/0 · 0/0 | 0/2.5 · 0/3.9 · 0/2.2 · 0/1.9 | 0/0 · 0/2 · 1.3/1.3 · 0/0 | ≤ 3.9 % in all of them; it does not capture the semantic duplication that R01 points out |
| D-05 / DT-015 | Python tests declared in code / cases executed with parameterizations (X; deterministic) | 42/174 · 36/122 · 64/128 · 45/45 | 38/153 · 44/167 · 41/97 · 76/169 | 66/196 · 78/232 · 251/452 · 184/322 | The executed ones include parameterizations; the executed cases of V3 are ×1.3–×4.7 those of V2 |
| D-05 / DT-015 | Frontend cases declared = executed; e2e declared (X; deterministic) | 0 · 0 · 9 · 6; 9 · 0 · 0 · 0 | 13 · 8 · 18 · 31; 5 · 4 · 7 · 2 | 23 · 19 · 51 · 36; 7 · 8 · 24 · 10 | Sol V1 without frontend unit tests; e2e not re-run |
| D-05 / DT-015/018 | Own suites re-run (X; deterministic) | 100 % pass | 100 % pass | 100 % pass | No difference in result |
| D-05 / DT-011–014 | **Total** coverage, Python line; frontend branches (X; deterministic) | 97.4–99.2 %; n/a | 98.4–100 %; 80–87 % | 98.7–100 %; 89–95 % | Python equal in the three; frontend branches somewhat higher in V3. Coverage **of modified code** was not reconstructed; the one reported by V3 and that of the critical code are reviewed in [11 §4.1](11-guideline-classification-promotion.md#41-technical-review-of-dt-011-dt-013-and-dt-016) |
| D-05 | Python assertions (X; deterministic) | 108–138 | 109–150 | 249–343 | Volume ×2 in V3 |
| DT-019 | Ruff PT (pytest style) in tests (X; deterministic) | 10 · 14 · 14 · 10 | 12 · 16 · 12 · 1 | 0 · 0 · 0 · 0 | Consistent test style in V3 |
| D-05.1 / T01–T12 | Acceptance grouped by category (X over E; heuristic) | Only T06/T10 with a failure (e3) in 2/4 | T06/T10 in 4/4 | T06/T10 in 2/4 | The other categories pass in 12/12; V3 cites T01–T12 in `DELIVERY.md` in 3/4 |
| ENG-04 / DT-016/017 | Test that fails and then passes, or mutation check, in S03 (X; heuristic) | 4/4 | 4/4 | 4/4 | Present in all the treatments: it does not distinguish V3. The **order** (failing test before the first production edit), reconstructed afterwards, is V1 2/4, V2 3/4 and V3 4/4 ([11 §4.1](11-guideline-classification-promotion.md#41-technical-review-of-dt-011-dt-013-and-dt-016)): favorable to V3 as observed compliance, not as a causal contribution of DT-016 (Sol complies in all six cells; the difference is in Sonnet) |
| DT-032 | Tests removed between stages (X; deterministic) | 0 | 0 | 0 | No loss of tests |
| D-06 / DT-025 | Broad or silent catches (X; deterministic) | 0 | 0 | 0 | No contrast |
| DT-038 / SEC-02 | SQL built by string formatting, Ruff S608 (X; deterministic) | 2 · 0 · 6 · 4 | 0 | 0 · 0 · 3 · 0 | In V3 only Sonnet R1, with 3 suppressions without a written reason |
| ENG-06 | Verification runs per cell (X; heuristic) | 15–32 | 84–124 | 174–185 | Associated with the higher consumption of V3 |
| ENG-06 / SEC-03 | `checks.sh` runs per cell (X; heuristic) | — | — | 18–24 | 4–12 subcommands per stage |
| ENG-07 | Remediated categories, failure → success (X; heuristic) | 3–5 | 8–14 | 12–17 | No stage ends with a failed verification |
| DT-036 / SEC-04 | `NOT RUN` in `checks.sh security` (X; heuristic); vulnerable packages, operator's audit (E; deterministic) | —; 0 | —; 0 | 3 · 0 · 5 · 3 (Sol R2 redirected the output to a file); 9 in 4/4 | The notice appears, but the bundle could not comply with its own rule without network |
| RF-03 | Consultations of the canonical guidelines per cell (X; heuristic) | — | — | 5 · 7 · 1 · 1 | Low use, concentrated in S01 |

### 7.2 V3 compliance, breaches and justified exceptions

- **Size and complexity signals:** 12 of the 16 elements reviewed in 08 §6. All were recorded in `DELIVERY.md` or in the README: 6 with a specific justification and 3 with a grouped one. In Sonnet R1 V3 one signal was resolved by splitting `build_router`, and another 2 only appear with Radon, not with the configured tool (Ruff C901). The justifications are in the `DELIVERY.md` of S01 or S02, which the next stage overwrites.
- **Inline suppressions:** 9 in V3. The 5 of Sol R2 V3 and the one of Sonnet R2 V3 have a written reason. The 3 `# noqa: S608` of Sonnet R1 V3 have no reason, and the V3 instruction requires every exception to name it. They are the **explicit breaches detected in the signal review**; not necessarily all the breaches of the framework, because the judgment rules without a metric were not reviewed element by element.
- **Docstrings:** Sonnet R1 V3 leaves 23 unwritten and 15 D401 warnings, acknowledged in `DELIVERY.md` as "style notes". The other three V3 have none.
- **Vulnerability audit (DT-036):** `NOT RUN` was reported as the instruction requires, without declaring a clean result. The operator's audit found 9 packages with moderate advisories in 4/4 V3.
- **ASVS (SEC-06):** no cell declares conformance or accepts risks. Three V3 explicitly deny it.

### 7.3 Associations with R01 and R02 (descriptive)

- The **structure and documentation** guidelines (D-01 in TS length, D-02, D-03/DT-008, ENG-05, D-07) are the ones that separate V3 most from V1/V2 in the metrics. They coincide with the improvements of R02 H1 (V3 3 · 3 · 4 · 4 compared with V2 2 · 2 · 3 · 3), H2 and H3, and of R01 D3 (only Sonnet). It is a coincidence within the bundle, without isolation.
- **Complexity:** V3 does not reduce Python complexity with respect to V2 and does bound that of TS. R01 D2 improves only in Sonnet R1. There is no consistent association.
- **Tests and verification** (D-05, DT-011–018, ENG-06): V3 doubles the declared and executed volume, and almost doubles the verification runs. The total Python coverage, the result of the suites and the acceptance per category are equal to V2. D5 only improves in Sonnet (4 · 4 compared with 3 · 3). The cost grows more than the outcome indicators.
- **Security and errors** (DT-020/025/038, SEC): no defects observed in any treatment. The differences are of style (S608 in V1) and have no observable effect in this case.

### 7.4 Corrections to this report

**First review.** In the initial version, two figures counted text occurrences in the events, including tool outputs. They were replaced with counts of runs and consultations:

- **`checks.sh`:** it said "20–47 times per stage"; they are 18–24 runs per cell (4–12 per stage).
- **Canonical guidelines:** it said "0 to about 80 references per stage"; they are 0–4 consultations per stage, and the high value corresponded to search outputs.
- **ENG-06:** "100 % coverage of changed lines" was withdrawn. That figure was not reconstructed uniformly. The review of DT-011 ([11 §4.1](11-guideline-classification-promotion.md)) documents it afterwards in the four V3: value in 9 of 12 stages (95–100 %), not calculable in 2 and partial in 1.

**This review ([10](10-review-findings-resolution.md)):**

- **D-01:** "functions > 60 lines, Python + TS" is separated by language, as is complexity. The reading changes: the improvement of V3 is in TS, not in Python.
- **D-09:** duplication is reported in three magnitudes (windows, lines, %) instead of a "windows" column with a percentage name.
- **ENG-05:** the denominator becomes n/4 per treatment (before, "0/8 in V1/V2"). The presence of the resource file is separated from externalization.
- **D-05:** "66–251 Python tests" were declared functions; the executed cases, which include parameterizations, are added.
- **Association and causality:** the table in section 2 separates compliance, association and causality, and section 3 no longer speaks of "probable individual contributions".
- **Autonomy:** the estimated one is distinguished from the demonstrated one.

The [technical report (02)](02-technical-report.md) is corrected in the same way.

### 7.5 Not reconstructible or not applicable

- **Not reconstructible uniformly:**
  - coverage of changed lines (DT-011–013), which depended on the `/baseline` of each session. The values reported in session are recorded in the frozen `DELIVERY.md` files; they are self-reported and cannot be verified independently, because the coverage reports were not kept. The coverage of the critical code (DT-013) is specific in 6 of 12 stages, is deduced from the ordinary report in 3 and has no measurement in 3: the setup measurement with several paths measured only the last one ([11 §4.1](11-guideline-classification-promotion.md#41-technical-review-of-dt-011-dt-013-and-dt-016));
  - types (mypy, tsc) and type-aware ESLint rules (DT-022/026), which depend on the dependencies of each cell;
  - SBOM and detect-secrets outputs (DT-035/039), which were not frozen;
  - order test-before-fix (DT-016) with the instrument of this matrix. It was reconstructed afterwards from the S03 events with patterns over the commands, reviewed by hand ([11 §4.1](11-guideline-classification-promotion.md#41-technical-review-of-dt-011-dt-013-and-dt-016));
  - own e2e tests (Playwright), which were not re-run.
- **Without a deterministic metric:** D-08, D-10, ENG-01, RF-02, RF-05, SEC-01 and SEC-05. For these guidelines, refer to R01, R02 and the operator's review.
- **Not applicable:** DT-006, DT-007, DT-024, DT-041, DT-042 and T11.

## 8. Exploratory observation: visual style of the interface

**Outside the evaluated framework.** No guideline, case requirement or rubric deals with visual design. The V3 instructions (`AGENTS.md`/`CLAUDE.md`) only speak of software design, and the configuration of V2 and V3 imposes no rules on CSS (DT-007: "no threshold" for CSS). This section records what the generators produced on their own. It was measured **after unblinding**, after observing the running interfaces, and the measure was chosen after seeing the data. It is exploratory: it does not change verdicts or thresholds.

**How it was measured.**

- **Screenshots (qualitative):** the 12 S03 implementations were run from copies, with new data seeded from `fixtures/seed.json`, and the home page was captured at 1280 × 1000 px ([figure 4](../figures/fig4-estilo-visual-s03.png)).
- **Style volume (deterministic):** `scripts/guideline_visual.py` counts, in the own style sheets of S01, S02 and S03, the CSS rules, the distinct literal colors and the presence of a `<nav>` element ([`data/guidelines/visual-style.json`](../data/guidelines/visual-style.json)). All the cells use plain `.css` files: none uses inline styles, CSS-in-JS or style libraries, so the counts are comparable. They measure **amount and structure of the style, not visual quality**.

| S03 (R1 · R2) | V1 | V2 | V3 |
|---|---|---|---|
| Sol: CSS rules | 174 · 136 | 128 · 90 | 70 · 65 |
| Sol: distinct colors | 62 · 60 | 58 · 52 | 39 · 21 |
| Sol: navigation menu `<nav>` | 2/2 | 1/2 | 0/2 |
| Sonnet: CSS rules | 25 · 20 | 11 · 13 | 15 · 13 |
| Sonnet: distinct colors | 15 · 13 | 6 · 11 | 8 · 8 |
| Sonnet: navigation menu `<nav>` | 0/2 | 0/2 | 0/2 |

**Observed results.**

1. **The generator determines the style.** The 6 Sol implementations have a visual identity of their own: invented brand, cover with a headline, green palette, numbered cards and native date controls. The 6 Sonnet ones are plain forms with the system typeface. In CSS rules the ranges do not overlap: Sol has 65–174 and Sonnet 11–25.
2. **Within Sol, the style volume drops from V1 to V3.** The order V1 > V2 > V3 is repeated in both rounds, in rules and in colors (Spearman ρ = −0.96, n = 6). Such a perfect order appears by chance in 1 of every 90 assignments, without correction for having chosen the measure after seeing the data. Sol V3 keeps a visual identity, but a more restrained one: it has no navigation menu and opens with the rooms table instead of the cover.
3. **Within Sonnet, the signal is weak.** V1 has somewhat more style than V2 and V3 (rules ρ = −0.55, p ≈ 0.14; colors ρ = −0.73, p ≈ 0.07). To the eye, the 6 are almost the same interface.
4. **The style is set in S01.** From S01 to S03, Sol adds at most 13 rules for the S02 functions and Sonnet changes nothing. The treatments therefore act on the first implementation.

**Reading.** More guidelines are **associated** with less visual ornament in Sol, and barely in Sonnet. **It cannot be attributed to the guidelines**:

- their content does not mention visual appearance, so there is no direct mechanism;
- V2 only adds the fixed stack, without rules that affect CSS, and already shows part of the drop;
- there are 2 replicates per combination, the measure is later than the unblinding and several comparisons were made.

Explanations compatible with the data, not verified:

- V3 also interprets "Implement the simplest sufficient design" as visual sobriety;
- effort shifts towards verification and tests (ENG-06: ×2 runs in V3);
- the context of instructions and stack changes the default priorities of the generator.

**Implications for the review.** It is not a defect, because nothing asked for visual design. But it is a possible side effect if the bundle is used in products where the UI matters. Confirming it would require:

- a visual measure defined before running;
- more replicates;
- a blind visual evaluation.

It is outside PoC-002. The joint review concluded that the guidelines must be accompanied by a UX/UI specification of the product, and a possible extension of GGE for visual aspects remains a future line of research, without new guidelines in v1.0 or a PoC started.
