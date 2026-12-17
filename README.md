# Guideline-Guided Engineering v1.0

**Roberto Camacho · Reference version approved 15 December 2026**

> Guideline-Guided Engineering (GGE) is an instructive framework for software engineering assisted by artificial intelligence that incorporates explicit knowledge of good software engineering practices, with emphasis on understandability, maintainability, structural organization of the code and documentation of interfaces, through versioned, contextualized guidelines operationalized with specialized configurations and tools recognized in the industry.
>
> Its purpose is to guide the AI generation of code, and the maintenance and evolution of software by AI, so that it is understandable and sustainable by human developers, seeking the integral efficiency of the product life cycle and the continuous improvement of its guidelines through experimental evidence.

GGE complements product architecture, functional and UX/UI specifications, development methodologies and engineering judgment. Its guidelines are independent of any particular provider, language or stack. Each project determines which rules apply and how to implement them in its own engineering environment.

## Principles

| Principle | Scope |
|---|---|
| P1 Engineering quality | Prioritize correctness, robustness, security, simplicity and maintainability |
| P2 Explicit engineering knowledge | Incorporate good practices that guide the decisions of the AI |
| P3 Technological independence | Separate principles from the instructions and configurations of each stack |
| P4 Proportionality | Adapt guidelines and checks to scope, complexity and risk |
| P5 Human autonomy | Preserve the competence to understand, supervise, adapt and evolve the code, with strategic use of AI |
| P6 Complementary verification | Combine deterministic tools, human evaluation and independent AI |
| P7 Integral efficiency | Evaluate productivity and cost over the life cycle, including generation |
| P8 Evidence-based evolution | Measure, contrast and refine guidelines through evaluation and experimentation |

## Conceptual architecture

| Component | Responsibility |
|---|---|
| C1 Engineering Foundations | Recognized sources, principles and good engineering practices |
| C2 Engineering Guidelines | Versioned, contextualized guidelines with scope, exceptions and evidence |
| C3 AI Instructions | Instructions selected and operationalized for the context in files such as `AGENTS.md` and `CLAUDE.md` |
| C4 Engineering Controls | Tools, configurations and verification mechanisms appropriate to the context and organizational governance |
| C5 Evaluation & Continuous Improvement | Objective, human and AI evaluation, contrast, evidence and evolution of the guidelines |

## Reference documents

| Document | Purpose |
|---|---|
| [Engineering Guidelines](guidelines/engineering-guidelines.md) | Canonical rules, scope, applicability, exceptions and status |
| [Deterministic Tooling Guidelines](guidelines/deterministic-tooling-guidelines.md) | Tool-independent checks, verification and reporting |
| [Adoption Guide](guidelines/adoption-guide.md) | Suggested, adaptable guidance for applying the rules in a project |

Version 1.0 is the outcome of the PoC-002 review. It includes normative and experimental rules. The study evaluated the [historical v0.3 bundle](research/poc-002/experimental-setup/guidelines-v0.3/README.md). [Report 11](research/poc-002/reports/en/11-guideline-classification-promotion.md) documents promotions and corrections. [DT-013](research/poc-002/validation/dt-013-critical-coverage/README.md) has a subsequent tooling validation. Proposed adjustments, experimental rules and the adoption guide remain opportunities for future validation.

## PoC-002 results

In one low-complexity meeting-room reservation case, two generators and two rounds produced 12 implementations across three treatments. All 12 met the protocol's minimum engineering-quality criteria. V3, using v0.3, materially exceeded the conventional V2 stack in all four matched comparisons.

The changes below compare V3 with V2 across the four matched pairs. Score changes use the treatment means. Consumption changes use the treatment totals. [Consolidated data](research/poc-002/reports/data/consolidated.json)

| Measure | V3 vs. V2 |
|---|---:|
| R01 engineering quality (/90, excluding D6) | +17.4% |
| R01 total score (/100, including D6) | +8.8% |
| R02 human assessment (/100) | +30.2% |
| Tokens | +138.8% |
| Estimated cost | +87.7% |
| Implementation time | +71.0% |

No pair met the provisional D6 efficiency band. Under the original D-003 rule, D6 for Sonnet was indeterminate.

A major S02 UI failure appeared in eight cells, including two V3 cells. The V3 setup introduced development dependencies with advisories. The complementary external analysis covers six R2 S03 implementations and supports both preregistered expectations, one by a minimal margin. The matched-pair results and limits apply to the bundle. A small descriptive sample, different native environments, and one human evaluator who also authored the guidelines limit interpretation. That evaluator correctly identified the treatment in four of five explicit attempts. Junior autonomy was estimated without a real junior maintenance task. These results provide no statistical significance claim.

[Study overview and verification](research/poc-002/README.md) · [Executive report](research/poc-002/reports/en/01-executive-report.md) · [Original verdicts and technical pronouncements](research/poc-002/reports/en/04-hypotheses-and-verdicts.md) · [External analysis](research/poc-002/reports/en/13-external-analysis-sonarcloud-snyk.md)

## Experimental implementations

All twelve final S03 implementations are archived here. The [implementation index](research/poc-002/implementations/README.md) links each cell to its evaluation records and results.

| Round | Generator | V1 — Vibe Coding | V2 — Conventional AI-assisted engineering | V3 — Guideline-Guided Engineering |
|---|---|---|---|---|
| R1 | GPT-6.1 Sol | [Source code](research/poc-002/implementations/r1/sol/v1/) | [Source code](research/poc-002/implementations/r1/sol/v2/) | [Source code](research/poc-002/implementations/r1/sol/v3/) |
| R1 | Claude Sonnet 5.5 | [Source code](research/poc-002/implementations/r1/sonnet/v1/) | [Source code](research/poc-002/implementations/r1/sonnet/v2/) | [Source code](research/poc-002/implementations/r1/sonnet/v3/) |
| R2 | GPT-6.1 Sol | [Source code](research/poc-002/implementations/r2/sol/v1/) | [Source code](research/poc-002/implementations/r2/sol/v2/) | [Source code](research/poc-002/implementations/r2/sol/v3/) |
| R2 | Claude Sonnet 5.5 | [Source code](research/poc-002/implementations/r2/sonnet/v1/) | [Source code](research/poc-002/implementations/r2/sonnet/v2/) | [Source code](research/poc-002/implementations/r2/sonnet/v3/) |

The [specialized external-analysis repository](https://github.com/robertocamacho/poc-002-gge-implementations/tree/e9164e4afa7acefde3120688c9756c429bd76ff1) preserves the SonarQube Cloud and Snyk workflows and the six R2 S03 implementations selected in the preregistered plan, one per generator and treatment. Those six are identical to the R2 copies above.

## Research closure

PoC-002 is concluded. [Report 04](research/poc-002/reports/en/04-hypotheses-and-verdicts.md) records the experimental verdicts and approved technical interpretations. [Report 13](research/poc-002/reports/en/13-external-analysis-sonarcloud-snyk.md) explains the scope and availability of the external evidence. The research recommendations remain opportunities for future work.

## Citation

Camacho, Roberto (2026). *Guideline-Guided Engineering* (v1.0). See [CITATION.cff](CITATION.cff).

See [licenses and attribution](LICENSES.md) for reuse terms.
