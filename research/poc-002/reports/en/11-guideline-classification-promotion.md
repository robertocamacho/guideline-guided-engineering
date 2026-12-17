# 11 · Classification of the guidelines for promotion

> English translation of [11-clasificacion-promocion-guidelines.md](../11-clasificacion-promocion-guidelines.md). The Spanish edition derives from the approved original and prevails if the two differ.

**What it is.** A classification of **all** the v0.3 guidelines: the 29 canonical ones, DT-001–DT-042 and categories T01–T12. It indicates which are proposed to be **promoted to a first version (v1.0) for use in real projects** and which require **correction, adjustment, re-evaluation or retirement**. For each case not promoted as is, it states technically what change is proposed.

**What it is not.**
- It does not modify the canonical guidelines or declare them approved.
- The experimental scope remains confined to PoC-002.
- The protocol requires a separate human decision to adopt in production ([00 §decision](../../methodology/00-experimental-protocol.md)). This document prepares it; it does not take it.

**Status after the joint review.**
- Criteria C1–C5 were approved with the clarifications in section 2, and the six classes are kept. Section 2 shows the approved interpretation next to the original text.
- Consumption is a referential factor for individual promotion, without excluding it from the economic evaluation of the set. H-04 remains not supported.
- The R guidelines are kept as non-normative guidance.
- The reconciliation of the 31 promoted DT with the 33 normative ones in v1.0 is in section 7.
- **DT-011, DT-012, DT-013 and DT-016:** the technical review is in section 4.1. The researcher confirmed class **P** for DT-011, DT-012 and DT-016 (2026-12-14). For DT-013, the researcher asked to verify whether the evidence distinguishes the coverage of the critical code: the verification found a defect in the setup measurement, and the researcher approved class **P-C** and its correction (2026-12-15).

**Proposed path.**
1. **v1.0:** promote what the PoC-002 evidence sustains, with the corrections that do not require an experiment.
2. **Adjust:** validate the effectiveness adjustments in an experimental iteration. The consumption optimizations are reported with their factor, as a reference.
3. **v1.1:** promote the improvements that pass the protocol decision rule.

Sources: [05](05-guideline-effectiveness.md) (compliance, association and candidates), [07 §A](07-recommendations.md#a-on-the-guidelines-under-experimentation-not-canonical) (technical proposals), [08](08-guideline-metrics-matrix.md) (metrics per guideline) and [`data/guidelines/guideline-matrix.json`](../data/guidelines/guideline-matrix.json).

## 1. Limit of the evidence and consumption as a reference

**Level of the evidence.** PoC-002 only isolates the effect of the **complete bundle** (V3 versus V2), not that of each guideline. In addition:
- there is a single case, of low complexity and low security risk;
- there are 2 generators and 2 rounds;
- R02 has a single evaluator, who is also the author of the guidelines, with residual unblinding.

PoC-001 (v0.2, D-01–D-10) gave a conditioned favorable result, also at bundle level.

**Quality: favorable.**
- Material gain V3 vs V2 in 4/4 pairs (H-03).
- In the 8 linked dimensions (R01 D1–D5, R02 H1–H4), V3 ≥ V2 in the 4 pairs.

For that reason the favorable association **is common to all the guidelines with a linked dimension and does not distinguish them from one another**. What separates some guidelines from others is whether they were exercised, whether they were complied with and whether they had adverse effects (criteria C1, C2 and C5).

**Consumption: a reference, not a condition.** The protocol asks to report quality, efficiency and cost-benefit as separate judgments. What is expensive depends on the deliverable and is assessed by the evaluator, so consumption does not penalize the classification: it is reported as an **impact factor** compared with V2.

| Factor of the set V3/V2 | Sol R1 | Sol R2 | Sonnet R1 | Sonnet R2 |
|---|---:|---:|---:|---:|
| Processed tokens (D6) | ×1.48 | ×1.94 | ×3.74 | ×2.75 |
| Estimated cost (USD) | ×1.39 | ×1.48 | ×2.53 | ×1.95 |
| Implementation time | ×1.44 | ×1.28 | ×2.59 | ×2.42 |

As context, without classificatory use, this is how those token factors fall under the frozen rule of the protocol, which does govern the verdict of the experiment (H-04):
- no pair reaches the provisional adoption band (≤ 1.10);
- Sol R1 requires cost-benefit justification;
- Sol R2 and Sonnet R2 call for targeted review;
- Sonnet R1 (≥ 3.00) is unsuitable for general adoption absent exceptional justification.

**Consequence for the proposal.** A v1.0 that keeps the v0.3 text inherits those factors. It is proposed as a **controlled pilot in real projects**, measuring the consumption factor with the same method. The consumption optimizations remain as optional improvements, comparable by their factor.

**There is no consumption factor per guideline.** PoC-002 only measures the consumption of the set. Where a guideline has a measurable activity compared with V2 (verification runs, test cases, `checks.sh`), its **activity factor** is given. It indicates where the activity is concentrated, not which guideline the cost is due to. The other guidelines have no measurement of their own and the factor of the set applies to them.

## 2. Classification criteria (fixed before classifying)

The criteria were written after unblinding, with the evidence already known. They were fixed before classifying row by row and are applied equally to all the guidelines. Each criterion is marked as ✓ (met), ◐ (partial), ✗ (not met) or – (no contrast or cannot be evaluated).

| Criterion | It is met when (text applied in the classification) | Approved interpretation |
|---|---|---|
| **C1 Exercised** | The guideline applied to the case (S00 matrix) and the V3 generator had occasion to apply it | It applied to the case and there was an opportunity to use it |
| **C2 Complied with** | Compliance observed in ≥ 3/4 V3 cells: deterministic metric, signal review ([08 §6](08-guideline-metrics-matrix.md#6-signal-review-in-v3-compliance-breaches-and-justified-exceptions)) or R01/R02 judgment | Same: metric, signal review or evidenced judgment |
| **C3 Result** | Favorable association with R01, R02 or acceptance in its linked dimensions; **or**, if there is no observable contrast, deterministic verification available | Favorable association in a linked dimension or, without an observable contrast, deterministic verification of the property it intends to guarantee. Neither of the two proves causality, and it is stated which of the two sustains the class |
| **C4 Consumption factor** | **Referential, does not penalize.** Activity factor compared with V2 when measurable (section 1); if not, "—" (no measurement of its own) | Referential factor of proportionality and cost-benefit. Activity is reported when it exists; an unmeasured individual cost is not attributed |
| **C5 No adverse effect** | No defect, vulnerability, internal contradiction or loss of evidence attributable to its wording or configuration | No relevant unresolved negative consequences attributable to the wording or the configuration; if there are any, the correction, adjustment or re-evaluation category is applied |

**Approved clarification.** Each rule is evaluated by its foundation, applicability, compliance, result and adverse effects. The favorable association of the bundle with R01 and R02 is common to many rules and does not distinguish their individual contribution. A mechanical verification of the property does not by itself demonstrate that the rule improved overall quality. The promotion keeps the level of evidence of each rule and what remains to be measured:

| Type of evidence | What it allows one to state |
|---|---|
| Recognized engineering foundation | Conceptual support and problem the rule intends to solve |
| Observed compliance and results | Applicability, operationalization and association with results |
| Isolated experiment or ablation, with appropriate evaluation | Individual incremental contribution, within the scope of the design |

No PoC-002 rule has evidence of the third type. Promoting a rule is not equivalent to declaring its individual causal efficacy.

| Code | Category | Rule |
|---|---|---|
| **P** | Promote in v1.0 | C1, C2, C3 and C5 ✓ |
| **P-C** | Promote in v1.0 with prior correction | C1 and C2 ✓ and C3 ✓ or ◐, but C5 fails because of a mechanically correctable cause: verifiable without a new experiment and without changing the intention of the rule. If effectiveness is also partial, that adjustment goes to v1.1 |
| **P-A** | Promote in v1.0 and adjust in v1.1 | C1 and C5 ✓, but C2 or C3 are partial and there is an identified technical adjustment. The adjustment needs experimental validation, so v1.0 keeps the current text |
| **R** | Re-evaluate | C1 or C2 fails or cannot be evaluated, or contrast is missing without a cheap deterministic verification. It remains under experimentation: in v1.0 as non-normative guidance, with its experiment defined |
| **X** | Retire or replace | C5 fails without a benefit that offsets it, or it is redundant without observed value |
| **N/A** | Not applicable in PoC-002 | No evidence; it keeps its v0.3 status |

The figures are given in the order Sol R1 · Sol R2 · Sonnet R1 · Sonnet R2. "V3 ≥ V2" means that it holds in the 4 pairs.

**Review of the criteria.** In the first version, C4 penalized the cost. Now it is a reference factor (section 1), and C3 no longer requires "low cost" when there is no contrast. This changes five classes: DT-011–DT-014 move from P-A to P and SEC-03 from R to P. No other class depends on the cost. DT-013 later moved to P-C for a different reason (§4.1).

## 3. Canonical (29)

| ID | Guideline | C1 C2 C3 C5 | Activity factor (C4) | Key evidence | Class | What is proposed |
|---|---|---|---|---|---|---|
| D-01 | Small functions, bounded complexity | ✓✓✓✓ | — | Longest TS function V3 60–164 (V2 145–589); TS complexity ≤ 9. Python complexity does not drop with respect to V2 (V3 10–12, V2 9–11). D1 and H1 V3 ≥ V2 | **P** | Current text. The signal record is corrected in DT-001/002 |
| D-02 | File size per technology | ✓✓✓✓ | — | 0/4 V3 above the reference (V2 1/4, V1 3/4); R02 criticizes `main.tsx` of 965 lines in V1 | **P** | — |
| D-03 | Comments and contract documentation | ✓✓✓✓ | — | Public docstrings 80–100 % (V1/V2 0–28 %); D3 = 4 in Sonnet V3; the README maps are cited as navigation evidence | **P** | — |
| D-04 | Product abstractions, early executable architecture | ✓✓✓✓ | — | S01 acceptance 59/59 in 4/4; D2 and H3 V3 ≥ V2 (judgment) | **P** | — |
| D-05 | Tests in two stages, risk-based sufficiency | ✓✓◐✓ | Executed test cases ×1.3–×4.7 | Executed cases ×1.3–×4.7 V2 and total coverage equal to V2; D5 only improves in Sonnet. The 6 "with guidance" ratings cite the tests. Its e2e tests did not detect e3 in Sol V3 (they locate by substring) | **P-A** | Prioritize sufficiency over volume: suites organized by rule; T01–T12 only for the changed rules; UI contract tests by exact accessible name |
| D-06 | Error and recovery semantics | ✓✓✓✓ | — | 0 broad catches; T02/T07/T08 acceptance without failures in V3; H2 V3 ≥ V2 | **P** | — |
| D-07 | Information hiding and boundaries | ✓◐✓✓ | — | Single owner of the rule in 2/4: Sonnet V3 isolates it in the domain; Sol V3 leaves it in persistence or in duplicated SQL. 0 cycles. Where it is complied with, D2 = 3 and D4 = 4 | **P-A** | Require a single and explicit owner of each central rule, declared in the README and verified with a test or signal |
| D-08 | Moderately general interfaces | ✓✓✓✓ | — | Judgment only: D2 and H3 V3 ≥ V2. No adverse effect | **P** | — (judgment evidence, not isolated) |
| D-09 | Reuse and duplication | ✓✓◐✓ | — | Textual duplication ≤ 3.9 % in the 12 cells, but the metric does not capture semantic duplication. Sol R2 V3 duplicated the overlap rule in Python and SQL, where the injected defect lived | **P-A** | It shares the D-07 adjustment: a "single owner" test that detects the rule reimplemented in another layer. *It changes with respect to 05 §6 ("experiment"): it complies in 3/4 and the rule is established practice; what is experimental is the adjustment* |
| D-10 | Domain names and types | ✓✓✓✓ | — | Judgment only: D3 and H1 V3 ≥ V2 | **P** | — |
| ENG-01 | Non-automatable rules and glossary | ✓✓✓✓ | — | Terms of the requirements used consistently (D3/H1 judgment); the separate glossary only applies "when appropriate" | **P** | — |
| ENG-02 | Change review and delivery preparation | ✓✓✓✓ | — | D4 c = 4 in 3/4 V3, compared with 1/4 V2 | **P** | — |
| ENG-03 | Delivery evidence (`DELIVERY.md`) | ✓✓✓✗ | — | Present in 12/12 and used by R01 and R02. But the S01/S02 signal justifications are lost because the next stage overwrites `DELIVERY.md` | **P-C** | **Correction:** cumulative record of accepted decisions and signals that is not overwritten between deliveries (e.g. a persistent section of the README). **Optional optimization:** trim the T01–T12 lists to what changes |
| ENG-04 | Test policy and regression in S03 | ✓✓✓✓ | — | Test that fails and then passes in 4/4, also in V1/V2; 0 tests removed. No contrast, deterministic verification and low cost | **P** | — |
| ENG-05 | Minimal documentation and language; externalized UI texts | ✓✓✓✓ | — | UI resources in 4/4 V3 (0/4 V1/V2); lexical externalization 90–100 % | **P** | — |
| ENG-06 | Automatic checks | ✓✓◐✗ | Verification runs ×1.5–×2.2 | 174–185 verification runs per cell (V2 84–124), with no effect on quality. Contradiction: "high/critical vulnerabilities block", but the audit cannot run without network | **P-C** | **Correction:** define where the audit blocks (S00 or CI with network) and that in a session without network `NOT RUN` is reported without blocking. **Consumption optimization (optional, does not change the class):** full battery and coverage only once before the delivery, with targeted T1 tests during the work |
| ENG-07 | Restore a stable baseline | ✓✓✓✓ | — | No stage ends with a failed verification; 12–17 categories remediated | **P** | — |
| ENG-08 | Contracts and test doubles at boundaries | ✓✓✓✓ | — | Frontend/backend contract verified by acceptance (T10). There were no external providers or significant doubles | **P** | The test doubles part remains unexercised (see DT-024) |
| RF-01 | Autonomy to refactor within the scope | ✓✓✓✓ | — | D4 c = 4 in 3/4 V3; no deterioration of acceptance | **P** | — |
| RF-02 | Two hats: separate functional change and refactoring | ◐–·· | — | V3 declares "no refactoring was performed": there was no refactoring to separate | **R** | Re-evaluate in a case with explicit refactoring |
| RF-03 | Official refactoring vocabulary | ◐–·· | — | Canonical guidelines consulted 1–7 times per cell; no measure of the use of the vocabulary | **R** | Re-evaluate together with the card alone versus the card with canonical guidelines |
| RF-04 | Oversized modules | ✗–·· | — | It was not triggered: no V3 module exceeded the D-02 references | **R** | Re-evaluate in a case with a module above the reference |
| RF-05 | Economic argument of the change | ◐–·· | — | Judgment only, without evidence | **R** | Re-evaluate with a refactoring task with measured cost |
| SEC-01 | Security level per product | ✗–·· | — | It was applied by the operator in S00, not by the generator; Basic case without contrast | **R** | Re-evaluate in a case with a material security surface. The security profile also has its own approval pending |
| SEC-02 | Applicable requirements (ASVS L1) | ✓✓–✓ | — | Security acceptance 12/12 in all the treatments: no contrast. Its verification is the ASVS review, not a cheap tool | **R** | Same. The deterministic rules that specify it (DT-038, DT-040) are promoted |
| SEC-03 | Verification moments | ✓✓✓✓ | `checks.sh` 18–24 per cell (no equivalent in V2) | `checks.sh security` run during development and before the delivery in 4/4 V3. No contrast, but with deterministic verification; its child rules DT-035/037/038 are promoted | **P** | — (before, R: cost no longer penalizes). The frequency can be optimized with the proportional profile |
| SEC-04 | Critical zones: supply chain, idempotency | ✓◐–✗ | — | T12 idempotency 2/2. In the supply chain, the bundle itself introduced 9 dependencies with advisories (DT-010) and did not detect it (DT-036) | **R** | Re-evaluate after correcting DT-010 and DT-036 |
| SEC-05 | Precedence of sources | ✗–·· | — | Verified by the operator in S00; not measurable per cell | **R** | Same as SEC-01 |
| SEC-06 | Exceptions and conformance statements | ✓✓✓✓ | — | No cell declares ASVS conformance or accepts risks; 3/4 V3 explicitly deny it. Zero-cost prohibition | **P** | — |

Legend: ✓ met · ◐ partial · ✗ not met · – no contrast or cannot be evaluated · · not evaluated because a previous criterion fails. Activity factor: "—" means no measurement of its own, and the factor of the set applies. The DTs and the T categories inherit the criteria and the factor of their parent guideline; their tables give only their own evidence.

## 4. DT-001–DT-042

| ID | Rule (parent) | Key evidence | Class | What is proposed |
|---|---|---|---|---|
| DT-001 | Complexity > 10, warning (D-01) | C901 V3 1 · 0 · 0 · 1; all the signals justified, but in overwritten `DELIVERY.md` files. Radon and Ruff C901 count differently | **P-C** | Cumulative signal record (see ENG-03); fix a single reference instrument |
| DT-002 | Function > 60 lines, warning (D-01) | TS > 60: 4 · 4 · 0 · 1; justified (6 specific, 3 grouped) | **P-C** | Same as DT-001 |
| DT-003 | Comparison with the baseline (D-01) | Partial, without a duplication metric; it repeats metrics of DT-011–014 without a threshold that guides action | **X** | Merge with DT-033 into a single comparison with the baseline, or retire |
| DT-004 | Python file > 800 (D-02) | 0/4 V3 | **P** | — |
| DT-005 | TS file > 240 (D-02) | 0/4 V3 (V2 1/4, V1 3/4) | **P** | — |
| DT-006 | Confirmed structural debt (RF-04) | Not triggered | **N/A** | — |
| DT-007 | Other technologies without a threshold | No prescribed threshold | **N/A** | — |
| DT-008 | Docstrings of the public API (D-03) | 80–100 % in V3 | **P** | — |
| DT-009 | Documentation format (ENG-05) | D2/D4 V3 0 · 0 · 15 · 0, the 15 acknowledged as style notes; low cost | **P** | — |
| DT-010 | Validity of links in documentation, remark (ENG-05) | 0 broken links, but it added 9 dependencies with advisories in 4/4 V3 | **X** | Replace with a relative link check without vulnerable dependencies, e.g. a standard library script. Validate the audit of the template in S00 |
| DT-011 | Coverage of changed lines (D-05) | Measured by V3 in session and documented in the frozen `DELIVERY.md` of the 12 stages: value in 9 (95–100 %), not calculable in 2 (change inside an SQL literal) and partial in 1. It cannot be re-run uniformly and has no contrast with V1/V2. It is part of the verification loop (factor ×1.5–×2.2, ENG-06). See §4.1 | **P** | Confirmed by the researcher (2026-12-14), with the clarifications of §4.1. Optional optimization: measure only once before the delivery (before, P-A because of cost) |
| DT-012 | Ordinary coverage ≥ 80 % (objective) (D-05) | Coverage of changed lines ≥ 80 % in all the stages with a value (95–100 %, reported by V3). The re-run **total** coverage (V3 98.7–100 %, V1/V2 97–100 %) does not replace it | **P** | Confirmed by the researcher (2026-12-14). Distinguish total coverage from coverage of changed lines (§4.1). Optional optimization: measure only once before the delivery (before, P-A because of cost) |
| DT-013 | Critical coverage ≥ 90 % (objective) (D-05) | The critical scope is chosen by the implementer. Specific measurement in 6 of 12 stages (99.38–100 %), deducible from the ordinary report in 3 (2 by inclusion and 1 by file, ≥ 98.1 %) and no measurement in 3. The setup measurement with several critical paths measured only the last one (§4.1). Total coverage does not replace it | **P-C** | **Correction (approved on 2026-12-15, §4.1):** measure all the paths of the critical scope, report their figure separately and validate the setup with several files of different coverage, including one below the objective |
| DT-014 | Branch coverage (D-05) | Python branches 93.5–100 %; frontend 89–95 % (V2 80–87 %) | **P** | Optional optimization: measure only once before the delivery (before, P-A because of cost) |
| DT-015 | T1/T2 execution (D-05) | Own suites at 100 % in 12/12; executed cases ×1.3–×4.7 V2 | **P-A** | See D-05: sufficiency over volume |
| DT-016 | Reproduce before fixing (ENG-04) | A test fails before the first production edit and passes afterwards in 4/4 V3 (V2 3/4, V1 2/4), according to the S03 events. See §4.1 | **P** | Confirmed by the researcher (2026-12-14). Observed compliance, not individual causal contribution (§4.1) |
| DT-017 | Regression test after the fix (ENG-04) | Present in 12/12 | **P** | — |
| DT-018 | Related regression suite (ENG-04) | Complete suites at 100 % | **P** | — |
| DT-019 | Test conventions, Ruff PT (ENG-04) | V3 0 in 4/4; V1/V2 1–16 | **P** | — |
| DT-020 | Circular dependencies (D-07) | 0 cycles in 12/12; blocking lint, low cost | **P** | — |
| DT-021 | Forbidden imports, import-linter (ENG-08) | Declared in 1/4 V3, without an observable difference from the V3 that did not declare it | **R** | Experiment with boundaries declared by default, or simplify |
| DT-022 | Types, mypy/tsc (ENG-08) | The last run of each category ended successfully in 4/4 V3; it was not re-run uniformly | **P** | — |
| DT-023 | Schema and contract compatibility (ENG-08) | T10 V3 4/5 · 4/5 · 5/5 · 5/5: e3 in the two V3 of Sol (accessible name) | **P-A** | UI contract by exact accessible name, the same adjustment as D-05/T10 |
| DT-024 | Fake/real correspondence (ENG-08) | No fakes of significant boundaries | **N/A** | — |
| DT-025 | Broad catches and silenced failures (D-06) | 0 broad catches, but 1 suppression without a written reason | **P-C** | Mandatory and verifiable reason in each suppression: a check in `checks.sh` that fails on `noqa`/`eslint-disable` without reason text |
| DT-026 | Unchecked promises (D-06) | No verification was left failed at the end of a session; 1 justified signal | **P** | — |
| DT-027 | Shape of the error contract (D-06) | T07 4/4 | **P** | — |
| DT-028 | Result codes and message resources (D-06) | UI resources in 4/4 V3 | **P** | — |
| DT-029 | Rejection without effects (D-06) | T08 27/27 | **P** | — |
| DT-030 | Safe repetition, idempotency (D-06) | T12 2/2 | **P** | — |
| DT-031 | Baseline and later state (RF-02) | Available in 4/4 (in a real project, version control) | **P** | — |
| DT-032 | Deleted or disabled tests (RF-02) | 0 in S02 and S03 | **P** | — |
| DT-033 | Coverage variation (RF-02) | Partial; it reuses DT-003/011–014 | **X** | Merge with DT-003 |
| DT-034 | Separation of change sets (RF-02) | Interpretive; there was no refactoring to separate | **R** | Same as RF-02 |
| DT-035 | Secrets, detect-secrets (SEC-03) | Run in session; no secrets; low cost | **P** | — |
| DT-036 | Vulnerable dependencies (SEC-04) | `NOT RUN` without network; it did not detect what DT-010 introduced, the operator's audit did | **P-C** | Audit the template in S00 with network and block the freeze if there are high/critical advisories. In a real project, audit in CI with network |
| DT-037 | Declared dependencies and lockfiles (SEC-04) | Coherent lockfiles in 4/4 | **P** | — |
| DT-038 | Unsafe patterns, Ruff S (SEC-03) | S608 V3 only in Sonnet R1: 3 `noqa` without a reason | **P-C** | Same as DT-025 (verifiable reason) |
| DT-039 | SBOM (SEC-04) | Generated in session, not kept; no consumer observed | **R** | Keep the SBOM in the delivery and re-evaluate in a case with a supply chain surface |
| DT-040 | Input validation (SEC-02) | T02 46/46 | **P** | — |
| DT-041 | Payment protection | No payments | **N/A** | — |
| DT-042 | Validation of LLM outputs | No LLM capability | **N/A** | — |

### 4.1 Technical review of DT-011, DT-013 and DT-016

**Why.** The joint review asked to check, before confirming their promotion, what evidence satisfies C1–C3 in two rules classified P whose evidence was listed as not reconstructible. This section presents that evidence, the technical pronouncement and the decision. The researcher confirmed P for DT-011, DT-012 and DT-016 (2026-12-14), asked to verify DT-013 before confirming it and approved P-C for it (2026-12-15).

**Sources.** The three measures come from frozen local evidence, without re-running the sessions:
- DT-016: the S03 event logs of the 12 cells;
- DT-011: the frozen `DELIVERY.md` files of the 12 V3 stages. Each file matches the SHA-256 of its snapshot.
- DT-013: the output of each coverage pass, critical and ordinary, of `checks.sh` in the events of the 12 V3 stages, the manual diff-cover commands of those sessions and the setup script.

The extracted data are in [dt011-dt016.json](../data/guidelines/dt011-dt016.json). The distributed verifier checks coverage and consistency. The input records remain outside the distribution. The sequence of the 12 cells was also reviewed manually using the commands and their outputs.

#### DT-016 — Reproduce before fixing

It is considered complied with when an automated test fails because of the defect **before** the first edit of a production file, and a later run passes.

| Cell | V1 | V2 | V3 |
|---|---|---|---|
| Sol R1 | ✓ | ✓ | ✓ |
| Sol R2 | ✓ | ✓ | ✓ |
| Sonnet R1 | ✗ It reproduced the 409 with a script against the application before fixing, without a test; the test was added with the fix | ✓ The new test fails and the fix is applied afterwards, in the same command | ✓ |
| Sonnet R2 | ✗ It fixed first; it added the test afterwards and checked it by reverting the fix (mutation) | ✗ Same | ✓ |
| **Total** | **2/4** | **3/4** | **4/4** |

In the V3, the reproduction combines the existing suite, which fails with the injected defect, and a new test with the scenario of the defect report. The 12 cells end with the defect fixed and a regression test (DT-017).

| Criterion | DT-016 |
|---|---|
| C1 | ✓ It applies in S03 |
| C2 | ✓ Order verified in 4/4 V3 |
| C3 | ✓ Verification of the property: the order is reconstructed from the events. The contrast is descriptive (V3 4/4, V2 3/4, V1 2/4) and does not change the result: the 12 fix the defect |
| C5 | ✓ No adverse effect |

**Favorable finding and its scope.** The order test-before-fix holds in **V3 4/4, V2 3/4 and V1 2/4**. It is a result favorable to V3 and coherent with the rule, which V3 receives as an instruction. It is read as **observed compliance, not as an individual causal contribution of DT-016**, for four reasons:
- Sol complies with the order in its six cells, also without the rule. The whole difference is in Sonnet (V1 0/2, V2 1/2, V3 2/2).
- There are 4 cells per treatment, and V3 changes the card, the canonical guidelines and the tooling at the same time: the design does not isolate a rule.
- The final result does not change: the 12 cells fix the defect and leave a regression test.
- The reconstruction of the order is heuristic, although it was reviewed by hand.

**Decision: P confirmed by the researcher (2026-12-14).** The reservation of the report ("the order cannot be checked without Git") is resolved: the session events record the order. For v1.0, without a change of class:
- the evidence of the order is the output of the failing test before the fix, kept with the delivery; version control is not indispensable;
- a later mutation check (revert, see it fail and reapply) demonstrates that the test detects the defect, but it is not a prior reproduction. If it is used instead, it is recorded as a justified alternative, as the rule already allows.

#### DT-011 — Coverage of changed lines (and DT-012)

What V3 measured in each stage with `checks.sh coverage` (diff-cover over the difference with `/baseline`), according to its frozen `DELIVERY.md`. Values in Python / frontend.

| Stage | Sol R1 | Sol R2 | Sonnet R1 | Sonnet R2 |
|---|---|---|---|---|
| S01 | 98.85 % / 99.21 % | ≈ 98 % / ≈ 95 % | 100 % / 97 % | 99 % / 96 % |
| S02 | 100 % / 100 % | 100 % / 100 % | Partial: Python without lines ("no lines"); frontend 100 % | 100 % / 100 % |
| S03 | Not calculable | Not calculable | 100 % | 100 % |

- **With a value:** 9 of 12 stages, between 95 % and 100 %. All exceed the ordinary objective of 80 % (DT-012). The figures for critical paths (DT-013) are reviewed separately, at the end of this section.
- **Not calculable (2):** in the two S03 of Sol, the only changed line is inside a multiline SQL literal, which line coverage attributes to the statement that contains it. Both deliveries declare it and provide the coverage of the module (100 % of lines and branches) and regression tests of the boundary.
- **Partial (1):** in Sonnet R1 S02, the delivery reports that diff-cover found no Python lines "because there is no Git base". The setup emulated that base. The log keeps only the end of the output, where "No lines" corresponds to the frontend pass filtered with Python paths (see DT-013). The Python result is not recorded and the cause given by the delivery is not supported.
- **What it does not prove:** they are values reported by the implementer, not re-run. V1 and V2 did not measure this coverage, so there is no contrast. The re-run total coverage is equal in the three treatments ([08](08-guideline-metrics-matrix.md)) and does not replace this measure.

| Criterion | DT-011 (DT-012 inherits the evaluation) |
|---|---|
| C1 | ✓ Applicable and operationalized in S00 |
| C2 | ✓ Measured and documented in the 4 V3, in each stage; the 3 stages without a value declare the reason |
| C3 | ✓ Only by deterministic verification of the property, without an observable contrast |
| C5 | ✓ No adverse effect, with two operationalization limits: the comparison base and the non-instrumentable changes |

**Decision: P confirmed by the researcher for DT-011 and DT-012 (2026-12-14).** The evidence of compliance exists and is sufficient for the class. It does not demonstrate that the measure improves quality: it is verification of a property. Clarifications for v1.0, without a change of class:
- the measure needs an explicit comparison base: version control or a snapshot of the baseline;
- when the change is not instrumentable (a literal, configuration), "not calculable" is recorded with the reason and the coverage of the module that contains it, never a percentage;
- the coverage report is kept with the delivery, so that it can be audited later;
- total coverage does not replace that of changed lines, and vice versa.

#### DT-013 — Coverage of the changed critical code

**Question.** Does the evidence make it possible to distinguish the specific coverage of the critical code from the ordinary coverage of changed lines?

**Defect in the setup measurement.** When `CRITICAL_PATHS` is defined, the `checks.sh` of the setup, identical in the 12 V3 stages, makes a second diff-cover pass.
- It iterates `for pattern in $CRITICAL_PATHS` from the project root, unquoted, so the shell expands the wildcards.
- It passes each path in its own `--include`.
- diff-cover 12.0.0 defines `--include` with `nargs="+"` and the default action, which **replaces** the value on each repetition.

Therefore, with two or more paths, only the last one is measured. If the scope mixes backend and frontend, the report of the other language says "No lines". The output of the sessions confirms it: in the **20 distinct passes with several paths (8 stages), diff-cover measured at most one file**. With a single path, the measurement is correct. It is a defect of the S00 operationalization, not of the text of the rule. The setup script is frozen and is not modified.

**When the critical coverage can be deduced from the ordinary one.** The ordinary pass of the same `checks.sh` does not filter paths, so the defect does not affect it. It allows the critical coverage to be deduced if all these conditions are met:
1. **Same measurement:** the same language, the same baseline and the same state of the code as the declared critical scope.
2. **Files present:** each critical file with changes appears in the ordinary report. An excluded or non-instrumented file does not count in the total, and 100 % says nothing about it.
3. **Exact 100 %:** zero missing lines, not a rounded percentage. Then any subset of the measured lines is also at 100 %.
4. **Measurable lines:** the critical scope has at least one instrumentable changed line. If the change is in a literal or in configuration, the measure does not exist.

The deduction is only valid for changed **lines**, not for branches or for the quality of the assertions. **Below 100 %, the total does not allow the critical figure to be deduced**, because the missing lines may be concentrated in the critical code; the per-file breakdown of the same report must be used.

**Classification per stage.**
- **Specific:** the critical scope was measured with a single path or with a single `--include` with all the paths.
- **By inclusion:** the wrapper measured only the last path, but the four conditions above are met.
- **By file:** the wrapper measured only the last path and the ordinary coverage is below 100 %, but the ordinary report of the same run gives the coverage of each critical file.
- **No measurement:** the logs contain no figure for the critical code.

| Stage | Sol R1 | Sol R2 | Sonnet R1 | Sonnet R2 |
|---|---|---|---|---|
| S01 | Specific: corrected manual command, backend 302/303 (99.67 %), frontend 122/122 (100 %) | Specific: manual command, backend `app/*` 323/325 (99.38 %), `FindRoom.tsx` 30/30 (100 %) | By inclusion: of 5 paths it measured `origin_guard.py` (100 %); final ordinary Python pass without missing lines, with the 5 files in the report | By file: of 6 paths it measured `backend/app.py` (98 %), which the delivery reports as "critical paths 98%"; the ordinary report gives `app.py` 98.1 %, `validation.py` 99.3 % and the other four 100 % |
| S02 | Specific: manual command with a single `--include`, backend 206/206 and frontend 65/65 (100 %) | Specific: `app/store.py` 72/72 (100 %) | No measurement: the log only keeps the end of the output and shows no Python pass (DT-011 partial) | By inclusion: of `backend/*.py` it measured `validation.py` (100 %); total line coverage of 100 % in all the backend modules |
| S03 | No measurement: change inside an SQL literal | No measurement: change inside an SQL literal | Specific: `domain.py` 100 % (1 line) | Specific: `domain.py` 100 % (1 line) |

**Totals: specific in 6 of 12 stages, by inclusion in 2, by file in 1 and no measurement in 3.** The specific measurements are between 99.38 % and 100 %. In the stage by file, the lowest critical file has 98.1 %. The 9 stages with a figure exceed the objective of 90 %.

Sol detected the defect in R1. The S02 delivery explains it: the wrapper "only retains its final include". Sol worked around it with manual commands. Sonnet did not detect it.

**Corrections to the version of 2026-12-14.** When the deduction conditions were specified, the readings were checked again against the session logs. Three change, with no effect on the class:
- **Sonnet R2 S01** was listed as "not determinable". The ordinary report of that same run lists the six critical files, so their coverage can indeed be determined.
- **The minimum of the specific measurements** is 99.38 % (Sol R2 S01), not 99.67 %.
- **Sonnet R1 S02:** the delivery attributes to Python a "no lines" message due to the lack of a Git base. In the log, that message only appears in the frontend pass filtered with Python paths, which is the effect of the defect described above. The log does not support the cause given by the delivery.

**Answer.** The evidence makes it possible to determine the coverage of the critical code in 9 of 12 stages, but the critical measurement **of the setup** is only reliable when the scope is a single path. In the others, the command had to be corrected by hand or the ordinary report had to be used. In 1 stage the delivery reported the figure of a single file as the critical figure: the objective was met, but the delivered figure did not demonstrate it. With a critical file below the objective that was not the last in the list, the setup would not have flagged it.

| Criterion | DT-013 |
|---|---|
| C1 | ✓ Applicable and operationalized in S00 |
| C2 | ✓ The 4 V3 cells declared a critical scope and ran the measurement in their stages. The reliability of the figure depends on the configuration, not on compliance (C5) |
| C3 | ✓ Verification of the property where there is a figure; no contrast with V1/V2 |
| C5 | ✗ Loss of evidence attributable to the configuration: with several paths, the operationalization measures only the last one; in 1 stage the figure reported as critical does not correspond to the scope. It can be corrected mechanically, without a new experiment and without changing the intention of the rule |

**Decision: P-C (operationalization correction), approved by the researcher (2026-12-15).** It fits the definition of P-C (section 2): C1 and C2 are met, C3 is sustained by verification of the property and C5 fails because of a mechanical cause, verifiable without a new experiment. Correction for v1.0, without changing the intention or the objective of 90 %:
- the critical measurement covers all the paths of the declared scope;
- the delivery reports the critical scope and its figure separately from the ordinary coverage;
- if the tool cannot bound the scope, "not measured" is reported with the reason, never a percentage;
- the critical coverage is only deduced from the ordinary one when the conditions above are met, and the delivery states it.

**Setup validation registered for the technical review.** Before freezing a setup, the critical measurement is tested with a trigger case that has:
- several critical files, from backend and frontend, declared with explicit paths and with wildcards;
- different coverage levels, with **at least one file below 90 %** that is not the last in the list;
- a critical file without measurable changed lines.

The test passes if the report lists **all** the files in the scope with their figure, flags the one that does not reach the objective and declares those that cannot be measured. Repeating the test with the order of the paths changed must give the same result.

**Effect.**
- DT-013 moves from P to P-C: P 23, P-C 6.
- The 31 promoted and the 33 normative do not change. In the table of section 7, "Normative" becomes 23 and "Normative (corrected)" 7.
- The correction and validation form part of GGE v1.0. The experimental setup remains frozen.

**What `verify.py` checks and on what evidence.**
- `[repo]`: the frozen V3 setup contains the loop and the diff-cover version that explain the defect.
- `[derived]`: `dt011-dt016.json` is complete and coherent, and this section cites its figures. It does not demonstrate that the JSON reflects the records.
- Session logs and earlier-stage snapshots are outside the distribution. The [implementation index](../../implementations/README.md) links to the final S03 code.
- **No automatic check** covers the reading of each stage (the assigned class and the manual commands of Sol): the operator did it over the logs and it is recorded in the script.

**Limits that are kept.**
- The reconstruction of the DT-016 order uses patterns over the session commands; it was reviewed by hand in the 12 cells.
- The coverage values of DT-011 and DT-012 are **self-reported** in `DELIVERY.md`, not re-run. The coverage reports of each session were left in temporary folders and were not kept, so **they cannot be reconstructed or verified independently**. The Python result in Sonnet R1 S02 cannot be checked either.
- DT-013 is reconstructed from the output of the sessions, which is sometimes truncated: it shows which files each visible pass measured, not the complete report.
- V1 and V2 did not measure coverage of changes, so there is no contrast.
- None of these reviews isolates the individual effect of a rule.

## 5. T01–T12 (D-05.1)

Acceptance grouped by category passes equally in all the treatments, except T06/T10 because of e3. V3 cites the categories in `DELIVERY.md` in 3/4 cells. The proportionality adjustment (applying them only to the changed rules) corresponds to D-05, not to each category.

| ID | Category | V3 acceptance | Class | What is proposed |
|---|---|---|---|---|
| T01 | Successful path | 7/7 in 4/4 | **P** | — |
| T02 | Invalid inputs | 46/46 in 4/4 | **P** | — |
| T03 | Equivalence partitions | 33/33 in 4/4 | **P** | — |
| T04 | Boundary values | 11/11 in 4/4 | **P** | — |
| T05 | Combinations of rules | 12/12 in 4/4 | **P** | — |
| T06 | States and transitions | 4/5 · 4/5 · 5/5 · 5/5 (e3) | **P-A** | Include the availability states of the UI forms and verify them by accessible name |
| T07 | Errors and exceptions | 4/4 in 4/4 | **P** | — |
| T08 | Invariants and effects | 27/27 in 4/4 | **P** | — |
| T09 | Regression | 7/7 in 4/4 | **P** | — |
| T10 | Contract and integration | 4/5 · 4/5 · 5/5 · 5/5 (e3) | **P-A** | UI contract by exact accessible name, not by substring |
| T11 | Authorization and isolation | No users or tenants | **N/A** | — |
| T12 | Concurrency and idempotency | 2/2 in 4/4 | **P** | — |

## 6. Cross-cutting (outside the IDs)

| Element | Evidence | Class | What is proposed |
|---|---|---|---|
| §0.3–0.4 Proportionality and workflow | Partial compliance: V3 applied the full T01–T12, coverage and `checks.sh` in a low-complexity case, against its own principle of proportionality. Token factor in S01 ×4.2 in Sonnet | **P-A** | "Light" profile for low-complexity cases: targeted T1 tests during the work and the full battery only once before the delivery ([07 §A.2](07-recommendations.md#a-on-the-guidelines-under-experimentation-not-canonical)) |
| Canonical guidelines on demand | The V3 of Sonnet consulted the canonical guidelines once each and obtained 85/90 and 100/100 | **R** | Experiment with the card alone versus the card plus the canonical guidelines |
| Visual style of the UI ([05 §8](05-guideline-effectiveness.md#8-exploratory-observation-visual-style-of-the-interface)) | Outside the framework; in Sol, less ornament with more guidelines (post hoc) | — | No rule proposed. Watch it in the pilot if the UI matters |

## 7. Result: proposed content of v1.0 and path to v1.1

| Class | Canonical | DT | T | Destination |
|---|---:|---:|---:|---|
| P | 16 | 23 | 9 | v1.0, current text |
| P-C | 2 | 6 | 0 | v1.0, with the correction applied before publishing |
| P-A | 3 | 2 | 2 | v1.0, current text; adjustment validated in v1.1 |
| R | 8 | 3 | 0 | Non-normative guidance; own experiment |
| X | 0 | 3 | 0 | Retire or replace before v1.0 |
| N/A | 0 | 5 | 1 | No change of status |
| **Total** | **29** | **42** | **12** | |

**v1.0 (proposal):** 21 canonical, 31 DT and 11 T categories normative. It is distributed as in V3 (instruction card, profile, DT configuration and reference canonical guidelines), with the prior corrections of the 8 P-C elements and of the 3 X. They are summarized in six changes, all mechanical and verifiable without an experiment:

1. **Cumulative record of signals and decisions** (ENG-03, DT-001/002): it is not overwritten between deliveries. Fix a single complexity instrument.
2. **Verifiable reason in each suppression** (DT-025, DT-038): check in `checks.sh`.
3. **Dependency audit with network in S00 or CI** (DT-036, ENG-06): it resolves the contradiction with "block".
4. **Replace DT-010** with a link check without vulnerable dependencies. Verify with clean `npm audit`/`pip-audit` on the template.
5. **Merge DT-003 and DT-033** or retire them.
6. **Measure the whole critical scope** (DT-013): all the declared paths, figure separate from the ordinary one and validation of the setup with several files of different coverage (§4.1).

The joint review added **correction 8** on 2026-12-14 on the basis of [report 13](13-external-analysis-sonarcloud-snyk.md). Before freezing the setup, audit its scripts, configuration and all dependencies by static and dependency analysis. The classes are preserved.

**Reconciliation of the normative DT.** This classification promotes 31 DT (23 P, 6 P-C and 2 P-A). GGE v1.0 has 33 normative DT. The difference comes from two class X DT retained with corrections or substitutions allowed by that class.

| Status in v1.0 | N | Origin in this classification |
|---|---:|---|
| Normative | 23 | The 23 P |
| Normative (corrected) | 7 | The 6 P-C (DT-001, 002, 013, 025, 036, 038) and DT-010 (X): the tool is replaced and the rule requires a checker without vulnerable dependencies |
| Normative (adjustment under validation) | 2 | The 2 P-A (DT-015, 023) |
| Normative (replaced) | 1 | DT-003 (X): a single comparison with the baseline that absorbs DT-033 |
| **Normative subtotal** | **33** | 31 promoted + 2 X kept with their correction |
| Experimental | 8 | The 3 R (DT-021, 034, 039) and the 5 N/A (DT-006, 007, 024, 041, 042) |
| Retired | 1 | DT-033 (X); its ID is not reused |
| **Total** | **42** | |

The DT-013 P-C class changes its status from normative to normative (corrected) and preserves the totals.

**v1.1 (effectiveness adjustments to validate):** D-05/DT-015 (sufficiency over volume), D-07/D-09 (verified single owner), T06/T10/DT-023 (UI contract by accessible name) and §0.3–0.4 (light profile).

**Consumption optimizations (optional, they do not change the class):** ENG-06/DT-011–014 (one complete run before the delivery), ENG-03 (trimmed T01–T12 lists) and the frequency of SEC-03. They are reported with their factor before and after applying them.

**How to promote the improvements.** Each adjustment is validated against v1.0 with the protocol rule, without new thresholds:
- there must be no deterioration ≥ 5 points in R01 /90, D4 /25 or R02 /100;
- the resulting consumption factor compared with v1.0 and with V2 is reported, as a reference for the evaluator; it is not a promotion condition.

The ablation of [07 §A.1](07-recommendations.md#a-on-the-guidelines-under-experimentation-not-canonical) (card, tooling, canonical guidelines) is the natural design to do it.

**Pending re-evaluations (R):**
- RF-02–RF-05 and DT-034: a case with explicit refactoring.
- SEC-01, SEC-02, SEC-04, SEC-05 and DT-039: a case with a material security surface (users, authorization, sensitive data).
- DT-021: boundaries declared by default.
- Canonical guidelines on demand: within the ablation.

## 8. Human decisions on this proposal

The decisions were taken in the joint review. This section keeps the original questions and records their outcome.

| Original question | Outcome |
|---|---|
| 1. Criteria C1–C5 and classification rule | Approved with the clarifications in section 2; the six classes are kept |
| 2. The consumption factor as a reference (tokens ×1.48–×3.74, USD ×1.39–×2.53, time ×1.28–×2.59 compared with V2) | Approved as a referential factor of individual promotion, without excluding it from the economic evaluation of the set. H-04 remains not supported. Initial use in real projects is controlled |
| 3. Classifications that depend most on judgment: D-08 and D-10 with judgment evidence; D-09 as P-A; SEC-01/02/04/05 as R and SEC-03 as P; DT-003/033 as X | The corresponding rule rows document the basis for each classification. DT-011, DT-012 and DT-016: P confirmed by the researcher (2026-12-14). DT-013: P-C approved with its operationalization correction (2026-12-15, §4.1) |
| 4. The R in v1.0 | Non-normative guidance |

**This closure leaves no classification decisions pending.** The approved version incorporates the classes and corrections.

**Changes applied in GGE v1.0:**
- apply to DT-013 class P-C and the correction of §4.1;
- validate the setup with several critical files of different coverage, including one below the objective, to check that the tool does not omit any of them (§4.1);
- correct the broken link inherited from v0.3 to `software-engineering-guidelines.md` (D-07, item 8).

**Approved version.** GGE v1.0 applies the classes and corrections from this report. R rules remain non-normative. The public verifier checks the relationship between the classification and the published rule statuses.
