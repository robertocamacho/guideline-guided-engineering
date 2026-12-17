# 13 · External analysis with SonarQube Cloud and Snyk (independent report)

> English translation of [13-analisis-externo-sonarcloud-snyk.md](../13-analisis-externo-sonarcloud-snyk.md). The Spanish edition derives from the approved original and prevails if the two differ.

The study used the final S03 snapshots from R2, one per generator and treatment. The descriptive comparison of six implementations complements the functional acceptance tests, the independent AI assessment and the human assessment of a single case.

## 1. Procedure and traceability

| Item | Recorded evidence |
|---|---|
| Registered protocol | [Plan](https://github.com/robertocamacho/poc-002-gge-implementations/blob/1c12a5c4a119f27e77a7568ef7ec3a1e95f63df1/ANALYSIS-PLAN.md), fixed before the external analysis |
| Code and effective workflows | [Analysis commit](https://github.com/robertocamacho/poc-002-gge-implementations/tree/e9164e4afa7acefde3120688c9756c429bd76ff1), checked against the frozen file hashes |
| SonarQube Cloud | [Historical workflow run](https://github.com/robertocamacho/poc-002-gge-implementations/actions/runs/48915282697), 2026-12-12 01:49–01:55 UTC |
| Snyk | [Historical workflow run](https://github.com/robertocamacho/poc-002-gge-implementations/actions/runs/48916019024), 2026-12-12 02:02 UTC |
| Versions and dates by cell | [Tool metadata](../data/external/tools.json) |

SonarQube Cloud used the default Sonar way profile and gate, with identical exclusions and test classifications. It ran sonarqube-scan-action v8.5.1 with SonarScanner CLI 8.5.0.16571, without importing coverage. Snyk CLI 1.1309.1 used Open Source for locked npm and Python dependencies including development dependencies, and Code with default settings. The recorded runner was Ubuntu 24.04.

## 2. Deviations and observations

The [recorded deviations](https://github.com/robertocamacho/poc-002-gge-implementations/blob/1fef01509ecfc721132d55323463ba713cc55cc3/DEVIATIONS.md) describe a lockfile lookup fix and workflow hardening before the scans, manual project setup in SonarQube Cloud, unavailable SonarQube metrics, and the absence of Snyk Code files where the CLI recorded zero findings. The first SonarQube Cloud analysis had no new-code period for evaluating the gate. The Snyk commands returned results to the CLI without creating a hosted project report. The frozen code, selection and decision rules were retained.

## 3. Public evidence and access limits

| Generator | V1 SonarQube Cloud | V2 SonarQube Cloud | V3 SonarQube Cloud |
|---|---|---|---|
| GPT-6.1 Sol | [Project](https://sonarcloud.io/project/overview?id=poc002_sol-v1) | [Project](https://sonarcloud.io/project/overview?id=poc002_sol-v2) | [Project](https://sonarcloud.io/project/overview?id=poc002_sol-v3) |
| Claude Sonnet 5.5 | [Project](https://sonarcloud.io/project/overview?id=poc002_sonnet-v1) | [Project](https://sonarcloud.io/project/overview?id=poc002_sonnet-v2) | [Project](https://sonarcloud.io/project/overview?id=poc002_sonnet-v3) |

The hosted SonarQube Cloud projects show the provider's available metrics. Their state can change, so the study date and workflow link identify the historical run. The public Snyk workflow run documents execution. Access to the historical artifacts depends on provider and GitHub availability.

This repository distributes the study's dependency inputs and wrapper exit statuses. Provider JSON, SARIF, CSV exports and detailed findings remain private. The [export fingerprints](../data/external/export-manifest.json) and [Snyk artifact fingerprints](../data/external/raw-manifest.json) document provenance. A public clone can verify code identity and the retained inputs. Independently recomputing the historical E1 and E2 from provider output requires the retained evidence.

## 4. Preregistered expectations

The plan supports an expectation if the specified direction holds in both generators, partly supports it if it holds in one, and otherwise leaves it unsupported. Each cell contains one implementation.

| Expectation | Decision rule | Approved interpretation |
|---|---|---|
| E1 · Snyk Open Source | For each generator, V3 has more distinct vulnerable npm development packages, counted by package and version, than both V1 and V2 | Supported in both generators. The V3 documentation tooling explains the additional dependency exposure. |
| E2 · SonarQube Cloud | For each generator, V3 has at most as many maintainability findings per 1,000 lines as V2 | Supported in both generators, with a minimal magnitude. |

## 5. Exploratory observations

- The review attributed part of the V3 exposure to the shared setup script and to dependencies introduced by the setup. The independent post-freeze dependency audit in PoC-002 observed the same direction for the documentation tools, using its own advisory source and counting method.
- In the review, the remaining V3 findings after accounting for the shared setup script were comparable to the other treatments. Some Python dependency exposure also came from the shared V2/V3 stack. The dependency classifications depend on how each project declares its test tools.
- Lower cognitive complexity per function coexisted with higher code volume. Total cognitive complexity did not fall in both generators. Text-block duplication and comment density capture limited aspects of maintainability.
- The review identified findings requiring engineering judgment, including false positives for SQLite row access by column name. It did not establish a functional effect for observations about button markup.

## 6. Interpretations

### 6.1 Conclusions of the joint review

The external evidence complements the experiment and applies to this case. Lower per-function complexity and the small E2 difference offer limited evidence about overall maintainability. The tooling, configuration, scripts and dependencies used to operationalize GGE form part of the treatment and its observed risks. Auditing them before freezing the setup became correction 8 of GGE v1.0. Tool evidence supplements engineering judgment, including when evaluating semantic duplication and possible false positives.

## 7. Closure and limits

The comparison covers one case, two generators and one final implementation per treatment and generator in R2. Default rules measure static and dependency properties. PoC-002 evaluated functional correctness separately. The author knew the original study results when registering the external plan, which fixed its configuration and decision rules before the scans. These interpretations reflect the versions and dates of the analyses. The external analysis is closed. The PoC-002 verdicts, D6 and guideline classes remain as approved.
