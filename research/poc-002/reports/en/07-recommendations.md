# 07 · Recommendations for the next iteration — PoC-002

> English translation of [07-recomendaciones.md](../07-recomendaciones.md). The Spanish edition derives from the approved original and prevails if the two differ.

These recommendations capture the joint review decisions and the research opportunities that remain open.

**Status after the joint review.**
- The approved consolidation resulted in GGE v1.0.
- The recommendations of sections A, B and C are kept as **open lines** for future own evaluations or community contributions. They have no committed priority or roadmap of new PoCs, and they do not authorize executions.
- The consumption optimizations (A.1, A.2) are lines of future experimentation.
- The recommendations that already moved to the v1.0 are indicated in each item.
- Section D records the decisions taken.

## A. On the guidelines (under experimentation, not canonical)

1. **Ablation of the V3 bundle.** Compare four variants:
   - (a) only the instruction card;
   - (b) the card plus the DT tooling;
   - (c) the card plus the canonical guidelines on demand;
   - (d) the complete bundle.

   Objective: locate what produces the gain in D4 and R02 and what produces the consumption.
2. **"Light" proportional profile for low-complexity cases.** Three changes:
   - targeted T1 tests during the work;
   - full battery, coverage and `checks.sh` only once before the delivery;
   - T01–T12 only for the changed rules.

   Objective to verify with the frozen rule of the protocol: bring the D6 ratio closer to the 1.10–1.50 band, the one that requires cost-benefit justification.
3. **Single owner of each central rule.** It should be explicit, declared in the README and verified with a test or signal. In this case it coincides with the best results (V3 of Sonnet), but it is an association with n = 4 that should be isolated in the ablation (rec. 1).
4. **DT-010:** replace `remark-cli`/`remark-validate-links` or pin versions without advisories. **DT-036:** audit the template in S00 with network and block the freezing of the bundle if there are advisories. *Incorporated into v1.0 (corrections 4 and 5), and extended to the scripts, configuration and dependencies of the setup by correction 8.*
5. **UI contract tests by exact accessible name** in D-05/T-set. The e3 failure is the only recurring functional defect; in 5 of its 8 cells, including the two V3 of Sol, it is due to an accessible name that breaches the requirement. **In the design of the case** (not in the guidelines), fix in the requirements the text of the options and the availability of the forms, and communicate the tolerance of the harness: the other 3 cells failed on unspecified aspects.
6. **DT-001/002 signals and inline suppressions:** the four V3 justified all their signals, but in the `DELIVERY.md` of S01 or S02, which the next stage overwrites. A cumulative record of accepted signals and a verifiable reason in each suppression are advisable: Sonnet R1 V3 left three `# noqa: S608` without a reason ([08 §6](08-guideline-metrics-matrix.md#6-signal-review-in-v3-compliance-breaches-and-justified-exceptions)).
7. **Operational criterion of "maintainable by a junior"**, shared by the guidelines and the rubrics: for example, a guided change walkthrough in the README and a limit on the use of embedded SQL with business rules.
8. **Proportionate test suites.** The six "with guidance" ratings of R02 attribute the need for support to the tests. It is advisable to experiment with smaller suites, organized by rule, versus the current volume of V3 (executed cases ×1.3–×4.7 those of V2).

## B. On the experimental design

9. **More power:** at least 3 rounds per cell or a second case of medium complexity, to estimate the variability between runs. Today that of V1 and V2 is of the order of the effect.
10. **Independent human evaluation:** at least a second evaluator who is not an author of the guidelines, with measurement of inter-rater agreement. The author can continue as an additional evaluator, reported separately.
11. **Demonstrated autonomy:** measure autonomous maintainability with real tasks (diagnosis, correction and a small evolution) performed and timed by junior developers, separate from the evaluators' seniority estimate.
12. **Varied S03 defects equivalent in difficulty,** with counterbalanced order, so that diagnosis time can be interpreted. Phase B should also be timed.
13. **R01:**
    - calibrate severity with examples before evaluating;
    - allow test execution in a read-only sandbox;
    - keep the intra-generator interpretation.
14. **D6:** keep the token rule to compare with PoC-001 and report from the design stage, as sensitivity, the USD ratio and the ratio per stage.
15. **Freeze the outputs of the DTs** to be evaluated (coverage of changes, SBOM, detect-secrets) in each stage, so that their compliance can be measured later.
16. **Close all the analytical comparability rules before the execution** (e.g. refused tools). Parameterize only the planning ones, with pre-approved ranges.

## C. On the operation and the cost

17. Run the orchestration with an account or tool different from that of the evaluated generator, or budget it separately.
18. Pre-approve the change of generator when a quota window is full, keeping the order within each generator.
19. Automatically validate the completeness of the human records (mandatory fields) before asking the operator for verification.
20. Pin and hash the binaries of the generators and of R01, disable auto-update and record version and hash in each attempt.
21. Record the operator's presence and the host suspensions in the plan: 8 h 29 min of the implementation waits were not due to quota or authentication.

## D. Decisions proposed for the joint review

| Decision | Options |
|---|---|
| Reading of the decision rule | Accept the result pair by pair (targeted review predominant) or ask for additional analysis |
| D6 of Sonnet | Report the revised rule as the main one, with the original as sensitivity, or vice versa |
| Weight of R02 | Accept with an unblinding reservation or make it conditional on a second evaluator |
| Next step | Ablation on the same case, more rounds, or a new case (subject to a later decision) |
| Archive | Copy to the repository, in English and after approving the Spanish version, the report, the matrix, the analysis scripts and the fingerprints |

**Approved decisions**
- **Decision rule:** the experimental verdicts are kept pair by pair and technical pronouncements are added in [report 04](04-hypotheses-and-verdicts.md).
- **D6 of Sonnet:** the revised rule is the main one and the original, the sensitivity.
- **Weight of R02:** it is accepted with its limitations, without a second evaluator to close the PoC. Recommendation 10 remains an open line.
- **Closure.** PoC-002 is concluded. Ablation and a new case remain research options.
- **Archive:** approve the final Spanish version and then translate it faithfully into English, keeping the Spanish version . Done on 2026-12-15: Spanish approved and translation in `en/`.

**Reworded or withdrawn in this review:**
- Rec. 3 no longer states that the single owner is "the most associated factor"; it remains as an association to be isolated.
- Rec. 5 is limited to the cells with a real breach and adds the correction of the case specification.
- The goal "bring D6 towards ≤ 1.50" is expressed with the protocol band, without introducing a new threshold.
- New: 8, 11, 15 and 21.
- No previous recommendation was completely withdrawn: all of them remain supported with the new metrics.
