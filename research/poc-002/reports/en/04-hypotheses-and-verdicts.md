# 04 · Matrix of hypotheses and verdicts — PoC-002

> English translation of [04-hipotesis-y-veredictos.md](../04-hipotesis-y-veredictos.md). The Spanish edition derives from the approved original and prevails if the two differ.

**Origin of the hypotheses.** The protocol ([00-experimental-protocol.md](../../methodology/00-experimental-protocol.md), "Research design" and "Decisions and reporting") states questions and decision rules, not numbered hypotheses. The hypotheses in this matrix are derived literally from that text. The thresholds applied are those frozen in the protocol and in [03-evaluation-rubrics.md](../../methodology/03-evaluation-rubrics.md); **none has been redefined** after seeing the results.

**Verdict categories:**
- **Supported:** the evidence meets the criterion in all the applicable pairs or cells.
- **Not supported:** the evidence does not meet it.
- **Inconclusive:** mixed or discordant evidence.
- **Not determinable:** evidence is missing, or a component is NE.

No verdict implies statistical significance. With n = 2 rounds per cell, a rule applied in 4 pairs out of 4 is a descriptive consistency, not an inference.

**Verdicts and pronouncements.** The matrix separates two judgments:
- the **experimental verdict** applies the frozen thresholds and is the result of the PoC. None has been changed;
- the **technical pronouncement** was approved by the joint review. It expresses the real scope of the evidence, its implications and the improvement opportunities.

The pronouncement is not a new rule applied retroactively to the PoC, nor does it replace the verdict. Where they differ (H-05 to H-13), the experimental verdict is the one cited as the result of the PoC. In the secondary contrasts (H-05, H-06), the threshold of +5 on R01 /90 is a reference taken from the primary contrast; the pronouncement keeps that reading and also points out the specific improvements observed.

## Matrix

| # | Hypothesis (derived from the protocol) | Pre-established criterion | Evidence (see report 02 and matrix 03) | Experimental verdict (original) | Technical pronouncement of the joint review |
|---|---|---|---|---|---|
| H-01 | Highly delegated generation (V1) reaches minimum engineering quality | Minimum verdict: essential scenarios, 0 critical, D1–D5 ≥ 2, H1–H4 ≥ 2 | 4/4 V1 satisfactory, with the four conditions checked by `verify.py` (expected critical tests executed and passed, no critical defect from R01 or R02 in the delivered product, D and H ≥ 2). V1 is at the threshold in D2 (4/4) and in H (4/4 with some H = 2); 2/4 have the major defect `e3` | **Supported** (in this case; minimal margin) | Supported within the scope. Being functional is not the same as being sustainable for enterprise use |
| H-02 | All the implementations reach minimum quality | Same | 12/12 satisfactory (same checks as H-01) | **Supported** | Supported: 12/12 satisfactory according to the experimental minimum; it is not an enterprise certification |
| H-03 | V3 materially improves on V2 (primary contrast) | ≥ +5 in R01 /90, without deterioration ≥ 5 in D4 /25 or in R02 /100 | Pairs: +6.25 / +6.25 / +22.5 / +11.25. ΔD4 ≥ 0 and ΔR02 > 0 in the 4 | **Supported** (4/4; R02 with reservation due to unblinding) | Supported: material improvement in 4/4 contrasts, without deterioration of D4 or R02 |
| H-04 | The V3 improvement does not require disproportionate consumption | With a material gain: D6 r ≤ 1.10 supports provisional adoption | r = 1.48 / 1.94 / 3.74 / 2.75. No pair ≤ 1.10 | **Not supported** | Not supported with the experimental thresholds. Optimize consumption and evaluate cost-benefit over the full cycle |
| H-04s | Same as H-04, with the original D-003 rule (refused tool = incident) | D6 NE if the group is not comparable | Sonnet R1 and R2: NE. Sol: same as H-04 | Sol: **Not supported**. Sonnet: **Not determinable** | Kept in full as sensitivity |
| H-05 | V2 improves on V1 | Secondary contrast. The same material rule (≥ 5 /90) is applied as a reference | ΔR01: −2.5 / 0 / 0 / +6.25. ΔR02: 0 / 0 / 0 / +43.75. Tokens ×1.24–2.23 | **Not supported** (1/4) | **Partially supported:** it improves specific properties and verification discipline, without a material and consistent overall improvement |
| H-06 | V3 improves on V1 | Same | ΔR01: +3.75 / +6.25 / +22.5 / +17.5 (3/4 ≥ 5). ΔR02: +18.75 / +25 / +31.25 / +50. Tokens ×2.03–6.14 | **Inconclusive** (3/4 in R01; 4/4 in R02) | **Supported:** material improvement of overall quality in 3/4 and of D4 and R02 in 4/4 |
| H-07 | The V3 vs V2 effect is consistent across generators | Same direction within each generator. Magnitudes not comparable (affinity, native environments) | Positive direction in both generators (4/4) | Direction: **Supported**. Magnitude: **Not determinable** by design | **Supported:** consistent effectiveness in the two environments studied; equal magnitudes are not required |
| H-08 | The results are reproduced between R1 and R2 | Same direction of the contrasts and descriptive stability | V3 > V2 in both rounds of each generator. V3 stable (Sonnet 85/85; Sol 73.75/68.75). V1 and V2 vary more (Sonnet V2: 62.5 → 73.75 in R01; 68.75 → 93.75 in R02). Consumption R2/R1 per cell between 0.67 and 1.38 | Direction: **Supported**. Magnitude: **Inconclusive** | **Supported:** the favorable effect is reproduced in independent runs; the magnitude varies |
| H-09 | V3 improves the maintainability perceived by humans (R02) | Without deterioration ≥ 5 in R02; direction | ΔR02 V3–V2: +18.75 / +25 / +31.25 / +6.25 | **Supported with reservation** (one evaluator; residual unblinding 4/5) | **Supported**, with its methodological limitations explicit and as a complement to R01 and the objective measures |
| H-10 | The implementations can be maintained autonomously by a junior developer | Rubric: expected seniority (junior objective) and autonomy | **Estimated** by the evaluators. R02: semi senior in 12/12; "independent" in V1 1/4, V2 3/4, V3 2/4. R01 (d): 4 only in the two V3 of Sonnet. **Demonstrated:** no junior developer performed maintenance tasks. The only real task was the Phase A diagnosis, done by the evaluator (correct localization in 12/12) | Estimate: **Not supported** according to R02; R01 and R02 **discordant**. Demonstrated junior autonomy: **Not determinable** (not measured) | **Favorable potential, pending validation** through directed training and real tasks |
| H-11 | V3 reduces the difficulty of diagnosis | R01 D4(a) and H2; diagnosis time of Phase A | D4(a) = 4 in 4/4 V3, 4/4 V2 and 1/4 V1. H2 V3 > V2 in 3/4. The fault was located in 12/12 cases. Time is confounded by order and learning (same type of defect; V1 occupied positions 1 and 2) | Difficulty: **Inconclusive**. Effect on time: **Not determinable** | **Partially supported:** favorable understanding, localization and diagnosis, without demonstrating time savings |
| H-12 | V3 does not deteriorate security or robustness | 0 critical defects and essential scenarios; dependency audit | 0 critical and correct runtime in 12/12. V3: 9 moderate advisories in development dependencies; V1 and V2: 0 | **Inconclusive** (equivalent product; regression in the development supply chain introduced by V3) | **Satisfactory robustness; security of the engineering environment can be improved**, with identified corrections (correction 8 among them) whose effectiveness remains to be verified |
| H-13 | V3 does not disproportionately penalize implementation time | No threshold in the protocol (only reported) | +28 % to +159 % compared with V2 | **Not determinable** against a threshold (reported as a cost) | **Time efficiency can be improved:** time increases (aggregate V3/V2 +71.0 %) without a threshold that would allow disproportion to be judged |
| H-14 | R01 and R02 agree | Report agreements and disagreements, without averaging | ρ = 0.78 (R01 quality vs R02) and ρ = 0.88 (D4 vs H2), descriptive. They agree on the direction V3 > V2 in 4/4. They disagree on seniority and on specific cells (report 02, §6) | **Supported** in direction; with documented disagreements | Supported in direction. The evaluators are not averaged and the disagreements are not hidden |

## Protocol decision rule, applied pair by pair

| Pair | Material gain? | D4 or R02 deterioration ≥ 5? | D6 r | Protocol result |
|---|---|---|---:|---|
| Sol R1 | Yes (+6.25) | No | 1.48 | Material gain with 1.10 < r ≤ 1.50 → **requires cost-benefit justification** |
| Sol R2 | Yes (+6.25) | No | 1.94 | 1.50 < r < 3.00 → **targeted review** |
| Sonnet R1 | Yes (+22.5) | No | 3.74 | r ≥ 3.00 → **unsuitable for general adoption** absent exceptional justification. Original D-003 rule: **D6 NE → conditional or inconclusive finding** |
| Sonnet R2 | Yes (+11.25) | No | 2.75 | **Targeted review**. Original D-003 rule: **NE → conditional or inconclusive** |

**Aggregate reading**, presented after the pairs and without new rules: the four pairs have a material gain and none meets the consumption condition for provisional adoption. Three out of four fall in targeted review or worse. The evidence points to a **targeted review of the V3 bundle to reduce consumption**, not to its adoption. With the original D-003 rule, half of the pairs remains conditional or inconclusive.

## D6 sensitivity for Sonnet

**Decision of the joint review.** The revised D-003 rule is the main one and the original rule is reported as sensitivity. D-003 remains recorded as a material analytical deviation: it was changed during the execution, after the first occurrence, and it does not become a preregistered rule.

| Cell | Ratio r | D6 revised rule (applied) | D6 original rule | R01 /100 revised | R01 /100 original |
|---|---:|---:|---|---:|---|
| Sonnet R1 V1 | 0.806 | 8 | NE | 70.5 | NE (quality 62.5 /90) |
| Sonnet R1 V2 | 1.000 | 8 | NE | 70.5 | NE (62.5 /90) |
| Sonnet R1 V3 | 3.745 | 0 | NE | 85.0 | NE (85 /90) |
| Sonnet R2 V1 | 0.448 | 10 | NE | 77.5 | NE (67.5 /90) |
| Sonnet R2 V2 | 1.000 | 8 | NE | 81.75 | NE (73.75 /90) |
| Sonnet R2 V3 | 2.752 | 2 | NE | 87.0 | NE (85 /90) |

Basis of the original rule: calls to a non-existent tool (`bash`), refused without being executed, in Sonnet R1 V3 (S01, S02) and Sonnet R2 V2 (S02). The rule was changed during the execution (D-003), after the first occurrence.

**Informative sensitivities, which do not replace the rule:**
- **By cost (USD):** the band of Sonnet R1 V3 would move from "≥ 3.00" to "1.50–3.00" (ratio 2.53).
- **By stage:** in S03 the V3/V2 ratio of Sonnet R2 is 0.86, because the extra cost is concentrated in S01 (4.2 to 4.3 times).

None of these variants changes the conclusion: there is no provisional adoption.

**Check.** `verify.py` (§4d–4e) recalculates the D6 sensitivity and the four V3 vs V2 contrasts from the published data. It fails if they do not match this matrix or `data/compare.json`: attempts with a refused tool per group, D6 points, ΔR01, ΔD4, ΔR02, ratio and protocol band. It also fails if any pair reached the provisional adoption band.
