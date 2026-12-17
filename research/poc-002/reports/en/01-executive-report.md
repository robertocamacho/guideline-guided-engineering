# PoC-002 · Executive report

> English translation of [01-informe-ejecutivo.md](../01-informe-ejecutivo.md). The Spanish edition derives from the approved original and prevails if the two differ.

**Date:** 2026-12-11; consolidated on 2026-12-14 with the joint review · **Status:** approved by the researcher on 2026-12-15. This edition preserves the approved technical conclusions and decisions. 
**Scope:** one low-complexity case (meeting-room bookings), two generators (GPT-6.1 Sol High in Codex; Claude Sonnet 5.5 High in Claude Code), three treatments (V1 vibe coding, V2 conventional assisted engineering, V3 guided by the guidelines), two rounds: **12 implementations, 36 stages**. Evaluations: R01 (Opus 5.5, blind) and R02 (human, blind in two phases), locked before unblinding (R01 2026-12-08T05:15:14Z; R02A 2026-12-10T23:01:07Z; R02B 2026-12-11T03:33:28Z; unblinding 2026-12-11T03:35:16Z).

## Conclusions approved by the joint review (read first)

These are approved technical interpretations of the evidence, not new verdicts. The experimental verdicts in [report 04](04-hypotheses-and-verdicts.md) do not change; report 04 shows the approved technical pronouncement next to each one. The linked reports document their basis and limits.

| Topic | Approved conclusion |
|---|---|
| Scope | Material and consistent improvements of GGE over conventional assisted engineering in low-complexity web applications in Python and TypeScript, within the experimental scope. This is not equivalent to statistical significance or to a demonstration for general adoption |
| PoC-001 and PoC-002 | PoC-002 confirms and extends the favorable result of PoC-001: five accumulated contrasts with a material quality improvement and better human ratings. They are not aggregated into a single estimate |
| V1 (Vibe Coding) | Generates low-complexity functional software quickly and cheaply, but with recurring deficiencies in modularity, encapsulation, rule duplication, documentation and maintainability. That is not enough for sustainable enterprise software |
| V2 (formal stack) | Improves structure, function complexity, diagnosis and verification discipline over V1, but the tools do not guarantee an overall improvement of the design |
| V3 (GGE) | On top of a formal stack, mean R01 engineering quality (/90, excluding D6) rises 17.4 %, the mean R01 total (/100, including D6) rises 8.8 %, and the mean R02 human assessment (/100) rises 30.2 %, with a material improvement in all four contrasts. The clearest improvements: understandability, corrective and evolutionary maintainability, localization of impact, interface documentation and code organization |
| Models | GGE guides models from different providers, with different intensity, stability and consumption |
| Complexity | Lower complexity per function, with no guarantee of lower global complexity. Encapsulation and single ownership of rules need attention |
| Evaluation | AI and human evaluation complement each other; the AI evaluation does not replace the human one |
| Human autonomy | GGE improves the conditions to understand and evolve the code, but does not guarantee maintaining it without assistance; the goal is a strategic use of AI |
| Security | The tools, configurations and scripts of the setup can introduce risks of their own. Correction 8 of v1.0 was decided |
| Visual style | The guidelines must be accompanied by a UX/UI specification of the product; a visual extension of GGE remains a future line |
| Deterministic tools | Objective and complementary evidence, with validated configuration and contextual review |
| Consumption | Better quality in exchange for more consumption: compared with V2, tokens +138.8 %, reference cost +87.7 % and time +71.0 % (exact totals of the four implementations). H-04 remains not supported; consumption is weighed against engineering value |
| Economics | Fixed preparation cost (S00, USD 8.4–8.6) amortizable per stack and variable cost of USD 1.49 per implementation: favorable indications that require an evaluation of the full life cycle |
| Operationalization | Effectiveness depends on the guidelines and on their operationalization per stack; separating them allows technological independence |
| Evolution | Optimize consumption with experimental validation; promote rules by rationale, compliance, outcome and adverse effects; evolve the standard incrementally |
| Definition | GGE is an instructive framework for AI-assisted engineering, with versioned and operationalized guidelines, oriented to software that humans can understand and sustain |
The consumption percentages are calculated on the exact totals in [`data/consolidated.json`](../data/consolidated.json). The calculation uses the four V3/V2 pairs and rounds the final result.

## 1. Main experimental results

1. **The 12 implementations meet the minimum engineering quality verdict**, including the four V1. `verify.py` explicitly checks the four conditions of the rubric in each cell: all the critical tests that apply to each stage (10 in S01; 14 in S02 and S03) and the 7 runtime checks were executed and passed; no R01 review and no R02 record leaves a critical defect in the delivered product (the only critical one recorded is the defect injected in S03-baseline, fixed in S03); and no D1–D5 or H1–H4 falls below 2. Several are exactly at the threshold: D2 = 2 in 7 cells and some H = 2 in 7 cells (with overlap). In this case, highly delegated generation reaches the minimum, without a comfortable margin.
2. **V3 materially outperforms V2 in the four matched pairs** (generator × round), according to the protocol rule: at least +5 points of R01 quality /90, with no deterioration of 5 or more in D4 or in R02. The R01 Δ are +6.25, +6.25, +22.5 and +11.25. R02 goes in the same direction (+18.75, +25, +31.25, +6.25) and D4 does not deteriorate (+6.25 in three pairs and 0 in one).
3. **The gain is not efficient according to D6.** The V3/V2 token ratio is 1.48 (Sol R1), 1.94 (Sol R2), 3.74 (Sonnet R1) and 2.75 (Sonnet R2). No pair falls in the provisional adoption band (≤ 1.10). Under the decision rule, Sol R1 requires cost-benefit justification, Sol R2 and Sonnet R2 a targeted review, and Sonnet R1 is unsuitable for general adoption absent exceptional justification. With the original D-003 rule, the D6 of Sonnet is **not determinable**; the joint review keeps the revised rule as the main one and the original as sensitivity. The aggregate implementation time of V3 is +71.0 % compared with V2.
4. **V2 does not consistently improve on V1.** Its R01 Δ is −2.5, 0, 0 and +6.25, and R02 only improves in one pair (+43.75, Sonnet R2). It also consumes between 1.24 and 2.23 times more tokens. In this case, the prescribed conventional engineering shows no systematic benefit over V1. The experimental verdict is "not supported"; the technical pronouncement is "partially supported", because V2 does improve specific properties (maximum complexity, file size, diagnosis) without a consistent overall improvement ([04](04-hypotheses-and-verdicts.md)).
5. **The direction of the V3 effect is reproduced in both generators and both rounds.** Magnitudes are not compared across generators, because of the Opus–Sonnet affinity and because the native environments are different. V3 is the most stable across rounds (Sonnet 85/85; Sol 73.75/68.75), while V1 and V2 vary more.
6. **R01 and R02 agree on the direction**, with a Spearman ρ of 0.78 between R01 quality and R02 (descriptive, n = 12). They disagree on the **estimated seniority**: R01 gives junior-level autonomy (d = 4) to both V3 of Sonnet, while the human evaluator judges the 12 implementations as **semi senior**. According to the R02 estimate, none reaches the junior objective. These are estimates: no junior developer performed real maintenance tasks, so **demonstrated** junior autonomy is not determinable with this design. The only real task was the blind diagnosis of Phase A, in which the evaluator located the defect in 12/12.
7. **There is an adverse effect attributable to the V3 bundle.** The four V3 contain 9 development dependencies with moderate advisories, introduced by `remark-cli`/`remark-validate-links` (DT-010), while V1 and V2 have 0. The audit that should have detected them (DT-036) could not run without network during implementation. The v1.0 corrects both rules, and correction 8 extends the setup audit to its scripts, configuration and dependencies ([report 13 §6.1](13-external-analysis-sonarcloud-snyk.md#61-conclusions-of-the-joint-review)).
8. **The guidelines did not prevent the major functional defect either.** The S02 UI failure (`test_e3`, "Schedule room") appears in 8 of 12 cells, including the two V3 of Sol. With the existing evidence, 5 cells breach the accessible name requirement (including the two V3 of Sol) and 3 fail on aspects that the requirements did not fix (text of the options, availability of the exceptions form). The result is not modified and no cell has critical failures ([10](10-review-findings-resolution.md#rev-05--classification-of-the-e3-failure)).
9. **Compliance is not effectiveness.** The exploratory metrics per guideline ([08](08-guideline-metrics-matrix.md), [05 §7](05-guideline-effectiveness.md#7-metrics-per-guideline-exploratory-complement)) show that V3 clearly complies with what can be measured: public docstrings 80–100 % (V1/V2 0–28 %), UI texts in resources 4/4 (V1 0/4, V2 0/4) and fewer long TS functions in Sonnet. They also show that it verifies much more: 174–185 verification runs per cell compared with 84–124 in V2. A favorable result, reconstructed afterwards from the events: the order "failing test before the fix" (DT-016) holds in V3 4/4, V2 3/4 and V1 2/4 ([11 §4.1](11-guideline-classification-promotion.md#41-technical-review-of-dt-011-dt-013-and-dt-016)). It is observed compliance, not a causal contribution of the rule: Sol complies in its six cells, the difference is only in Sonnet and the 12 cells fix the defect. But the maximum complexity in Python is not lower than in V2, the total Python coverage is equal in the three treatments, and the design only allows the difference to be attributed to the bundle, not to each guideline.
10. **Validity.** The sample is very small (n = 2 per cell), so there is no basis for claiming statistical significance. There is a single human evaluator, who is also the author of the guidelines, with **demonstrated residual unblinding**: the treatment was correctly identified in 4 of 5 explicit identifications. The R02 evidence in favor of V3 must be read with that reservation. The joint review accepted it with these limitations, without repeating it, and recalls that the research does not rest on it alone: it is also supported by the independent R01, the objective acceptance, the metrics and the external analysis.
11. **Complementary external evidence.** An analysis with SonarQube Cloud and Snyk of six published implementations, with a preregistered plan, sustains the two registered expectations (E2 with a minimal magnitude). It is not an experimental replication and does not demonstrate generalized superiority, and it shows that the V3 setup brings its own risks from tools, dependencies and scripts ([13](13-external-analysis-sonarcloud-snyk.md)).

![R01 quality](figures/fig1-r01-quality.svg)
![V3 vs V2: gain and consumption](figures/fig3-gain-vs-consumption.svg)

## 2. V3 vs V2 pairs (primary contrast)

| Group | ΔR01 /90 | ΔD4 /25 | ΔR02 /100 | Token ratio (D6) | USD ratio | Δ time | Reading under the protocol |
|---|---:|---:|---:|---:|---:|---:|---|
| Sol · R1 | +6.25 | +6.25 | +18.75 | 1.48 | 1.39 | +43.9 % | Material gain; consumption 1.10–1.50 → **requires cost-benefit justification** |
| Sol · R2 | +6.25 | +6.25 | +25.00 | 1.94 | 1.48 | +28.4 % | Material gain; 1.50–3.00 → **targeted review** |
| Sonnet · R1 | +22.50 | +6.25 | +31.25 | 3.74 | 2.53 | +159.1 % | Material gain; ≥ 3.00 → **unsuitable for general adoption** absent exceptional justification (D6 NE with the original rule) |
| Sonnet · R2 | +11.25 | 0.00 | +6.25 | 2.75 | 1.95 | +142.2 % | Material gain; 1.50–3.00 → **targeted review** (D6 NE with the original rule) |

## 3. Means per treatment (descriptive; they do not replace the pairs)

| | V1 | V2 | V3 |
|---|---:|---:|---:|
| R01 quality /90 | 65.6 | 66.6 | 78.1 |
| R02 /100 | 56.3 | 67.2 | 87.5 |
| Tokens per implementation (M) | 2.42 | 3.80 | 9.07 |
| Reference USD per implementation | 1.30 | 1.70 | 3.18 |
| Implementation time (min) | 15.3 | 20.7 | 35.4 |
| "Independent" autonomy estimated by R02 | 1/4 | 3/4 | 2/4 |

## 4. Economic balance

Consolidated up to the last measurable checkpoint (2026-12-11 17:22 UTC); detail in [report 02 §12](02-technical-report.md#12-economic-and-operational-balance) and in [`data/economics/`](../data/economics).

- **Implementation (generators):** 61.2 M processed tokens and USD 24.74 of reference cost, in 4 h 46 min of stage time.
- **Total cost of the cycle:** about 323 M tokens and **USD 142 of reference cost** (lower bound). It includes preparation and S00, preflight, implementations, orchestration, R01, preparation and support of R02, unblinding, analysis, complementary measurements and documentary closure. The generators are about 17 % of the total.
- **Extra cost of V3 over V2:** USD 5.95 in the four implementations, about USD 1.49 per implementation. S00, exclusive to V3, was done in the same session as the shared preparation and was not measured separately. From activity evidence it is estimated at about a quarter of the USD 36.72 of preparation: USD 8.4–8.6, with bounds of 4.9 to 16.0. It is a fixed cost per stack, not per implementation ([12 §3](12-deterministic-guidelines.md#3-preparation-cost-of-v3-s00-separated-from-the-implementation-cost)).
- **Actual expenditure:** ChatGPT Plus and Claude Pro subscriptions. The marginal cost within the quota is zero, and the real constraint was **calendar time**: 22 h 47 min of implementation with 17 h 22 min of waits. Of these, 7 h 23 min were due to quota, 1 h 30 min to the validity of the authentication token and 8 h 29 min to other reasons (mainly 7 h without resuming after the Codex quota reset and 1 h of host suspension).
- **Measured human effort:** 297 net minutes of diagnosis in Phase A of R02. Phase B, the approvals and the review of the reports were not timed.
- **Partial figures:** preflight tokens, time of the Codex operators, the S00 share (estimated, not measured) and human effort outside Phase A (report 02 §12).

## 5. Decisions of the joint review

| Question raised in this report | Approved decision |
|---|---|
| 1. Read the decision rule pair by pair | The experimental verdicts are kept pair by pair and the technical pronouncements are added in [report 04](04-hypotheses-and-verdicts.md) |
| 2. D6 sensitivity for Sonnet | Revised rule as the main one and original as sensitivity; D-003 remains a material analytical deviation |
| 3. Weight of R02 | Accepted with its limitations, without repeating it; R01 and the complementary measurements are recognized |
| 4. Guideline adjustments | [Report 11](11-guideline-classification-promotion.md) documents the criteria and classes incorporated into GGE v1.0. The other opportunities remain open lines, with no new PoCs committed |

**Decisions of the researcher during consolidation ([11 §4.1](11-guideline-classification-promotion.md#41-technical-review-of-dt-011-dt-013-and-dt-016)):**
- **2026-12-14:** P confirmed for DT-011, DT-012 and DT-016.
- **2026-12-15:** P-C approved for DT-013, because the setup measurement with several critical paths measured only the last one. The correction is applied in the v1.0; the experimental setup remains frozen.
- **2026-12-15:** Spanish content of this set of reports approved; it is kept as the original of the English translation .

No decision is pending in this set of reports. Version v1.0 was approved separately, in the technical review (2026-12-15); its publication and its production adoption are separate decisions.

Documents: [02 technical](02-technical-report.md) · [03 matrix](03-consolidated-matrix.md) ([CSV](../03-matriz-consolidada.csv)) · [04 hypotheses](04-hypotheses-and-verdicts.md) · [05 guidelines](05-guideline-effectiveness.md) · [06 lessons](06-lessons-learned.md) · [07 recommendations](07-recommendations.md) · [08 metrics per guideline](08-guideline-metrics-matrix.md) · [10 findings resolution](10-review-findings-resolution.md) · [11 guideline classification](11-guideline-classification-promotion.md) · [12 deterministic guidelines](12-deterministic-guidelines.md) · [13 external analysis](13-external-analysis-sonarcloud-snyk.md)
