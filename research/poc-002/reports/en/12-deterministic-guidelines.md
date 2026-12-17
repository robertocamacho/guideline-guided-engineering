# 12 · Deterministic guidelines: applicability, operationalization, effectiveness and consumption

> English translation of [12-lineamientos-deterministas.md](../12-lineamientos-deterministas.md). The Spanish edition derives from the approved original and prevails if the two differ.

**What it answers.** Four questions about [`deterministic-tooling-guidelines.md`](../../experimental-setup/guidelines-v0.3/deterministic-tooling-guidelines.md) (DT-001–DT-042) that the previous reports left scattered or open:
1. which DTs were applicable to the case and how they were operationalized in S00 (§1);
2. what is concluded about each DT after the execution, separating the text of the rule from the configuration chosen in S00 (§2);
3. how much it cost to prepare V3 (S00), separated from the cost of applying the guidelines during the implementation (§3);
4. what the extra cost of V3 compared with V2 is spent on during the implementation (§4).

§5 indicates what changes in the figures already published.

**What it is not.**
- It does not modify the v0.3 DTs, the S00 record or the coverage matrix, which are frozen.
- It does not change D6, H-04 or any verdict.
- The figures in §3 and §4 are **estimates with a declared method**, not measurements.

**Status after the joint review.** The joint review approved this analysis. Only the references to the closure were updated: the 31/33 reconciliation of the DTs, the review of DT-011, DT-013 and DT-016 and correction 8 of v1.0. The consumption figures do not change. A single class changes: DT-013 moves from P to P-C, approved by the researcher on 2026-12-15.

Sources:
- the [S00 coverage matrix §B](../../experimental-setup/treatments/v3/setup/guideline-coverage.md#b-deterministic-tooling-dt-001dt-042) and the [S00 record](../../experimental-setup/treatments/v3/setup/s00-record.md);
- the classification of [report 11 §4](11-guideline-classification-promotion.md#4-dt-001dt-042);
- the per-DT metrics of [report 08](08-guideline-metrics-matrix.md);
- [`data/economics/s00-attribution.json`](../data/economics/s00-attribution.json);
- [`data/economics/runtime-layers.json`](../data/economics/runtime-layers.json).

## 1. Applicability and operationalization in S00

The protocol asked to operationalize in S00 each applicable DT with existing tools, validate its behavior with a case that triggers and another that does not, and freeze the result before implementing ([00, S00](../../methodology/00-experimental-protocol.md)). The coverage matrix records one decision for each DT.

| Status in S00 | DT | N |
|---|---|---:|
| Implemented | DT-001, 002, 004, 005, 008–015, 017–027, 029–032, 035, 037–040 | 31 |
| Partial | DT-003 and DT-033 (without a duplication metric), DT-016, DT-028 and DT-034 (interpretive), DT-036 (no network in the implementation) | 6 |
| Not applicable | DT-006 (no confirmed structural debt), DT-007 (no prescribed threshold), DT-024 (no boundary fakes), DT-041 (no payments), DT-042 (no LLM capability) | 5 |

**How each one was applied.** The 37 applicable DTs are distributed over six mechanisms:

| Mechanism | DT | N | Tool and effect |
|---|---|---:|---|
| Non-blocking signal | DT-001, 002, 003, 004, 005, 008, 009, 010, 011, 012, 013, 014, 020, 033 | 14 | Ruff C901/D, Radon, Pylint, ESLint (`complexity`, `max-lines*`), dependency-cruiser, remark, pytest-cov/Vitest with diff-cover. `checks.sh signals\|coverage\|docs` reports without failing; the AI assesses and justifies |
| Blocking lint or types | DT-019, 021, 022, 025, 026, 038 | 6 | Ruff `PT`, `BLE`, `S`; typescript-eslint; mypy/tsc; import-linter only if the implementer declares boundaries |
| Security and supply chain | DT-035, 036, 037, 039 | 4 | detect-secrets, pip-audit and `npm audit`, `uv lock --check` and `npm ci --dry-run`, CycloneDX SBOM |
| Tests and acceptance | DT-015, 017, 018, 023, 027, 029, 030, 040 | 8 | Suites of the implementer and private acceptance of the operator |
| Orchestration | DT-031, 032 | 2 | Snapshots and diffs of `freeze.py` |
| Interpretive | DT-016, 028, 034 | 3 | Instruction and session evidence; judged by R01 and R02 |

**What S00 added on top of the V2 stack:**
- tools: Radon, Pylint, import-linter, diff-cover, detect-secrets, pip-audit, dependency-cruiser, remark-cli and remark-validate-links;
- additional Ruff and ESLint rules;
- `quality/checks.sh`, with modes `signals`, `coverage`, `security`, `docs` and `all`;
- a validator with 26 trigger and clean checks (`validation/validate.py`);
- one instruction card per CLI (`instructions/AGENTS.md`, `instructions/CLAUDE.md`).

Following the protocol, warnings remained warnings and no institutional controls were added.

**Reading for a real project.** The text of the DTs does not name tools. What is taken to a project is the rule and an **operationalization per stack**: tool, configuration, severity, command, and trigger and clean test. In PoC-002, 31 of the 37 applicable DTs could be fully operationalized with existing tools. The 6 partial ones are due to three limits:
- the tool does not exist in the authorized stack (duplication);
- the rule is interpretive;
- the environment has no network (vulnerability audit).

## 2. Pronouncement per DT after the execution

The complete classification, with evidence per ID, is in [report 11 §4](11-guideline-classification-promotion.md#4-dt-001dt-042): **P 23 · P-C 6 · P-A 2 · R 3 · X 3 · N/A 5**. GGE v1.0 incorporates the classifications as approved. The **31 promoted DT** (P, P-C and P-A) give **33 normative DT** in v1.0, because corrected DT-010 and replaced DT-003 are added; the reconciliation is in [report 11 §7](11-guideline-classification-promotion.md). DT-016, interpretive in S00, and the coverage of changes of DT-011 were reviewed afterwards with the events and the frozen `DELIVERY.md` files ([11 §4.1](11-guideline-classification-promotion.md#41-technical-review-of-dt-011-dt-013-and-dt-016)); the researcher confirmed P for DT-011, DT-012 and DT-016. The same review found a configuration problem in DT-013, which is added to the table; the researcher approved P-C for it (2026-12-15).

Here a distinction is added that report 11 does not make explicit: **whether the problem is in the text of the rule or in how S00 configured it**. The distinction matters because a correction of the text changes the guideline, while a correction of the configuration changes only the template of a stack.

| DT | Class | Where the problem is | Evidence | Correction in v1.0 |
|---|---|---|---|---|
| DT-010 | X → corrected | **S00 configuration.** The rule worked: 0 broken links in V3. The tool chosen in S00 (remark-cli + remark-validate-links) added 9 moderate dependency advisories in 4/4 V3 | [02 §3](02-technical-report.md); operator's audit | The text requires that the checker does not add vulnerable dependencies and that it is audited before freezing the setup |
| DT-036 | P-C | **S00 configuration and environment.** Without network, the audit reported `NOT RUN` and did not detect what DT-010 introduced; the operator's audit, with network, did | S00 matrix; [02 §3](02-technical-report.md) | Run the audit where advisory data is available (setup preparation and CI); without access, `NOT RUN`, never clean. Correction 8 extends the audit prior to the freeze to the scripts, configuration and dependencies of the setup |
| DT-013 | P-C | **S00 configuration.** The critical coverage pass of `checks.sh` passes each path in its own `--include`, and diff-cover 12.0.0 keeps only the last one: with several paths it measures one file. Specific measurement in 6 of 12 stages, deducible from the ordinary report in 3 and no measurement in 3; in 1 stage the figure reported as "critical" was that of a single file | [11 §4.1](11-guideline-classification-promotion.md#41-technical-review-of-dt-011-dt-013-and-dt-016) | The critical measurement covers all the paths of the scope and is reported separately from the ordinary one. The setup is validated with several critical files of different coverage, including one below the objective |
| DT-001, DT-002 | P-C | **Recording practice**, not the rule. The signals were justified, but `DELIVERY.md` was overwritten in each stage. In addition, Radon and Ruff C901 count differently | [11 §4](11-guideline-classification-promotion.md#4-dt-001dt-042) | Persistent record of accepted signals (ENG-03) and a single counting convention per language |
| DT-025, DT-038 | P-C | **Text of the rule.** It did not require a reason in suppressions: there was 1 suppression without a reason and 3 `noqa` S608 without a reason | [08](08-guideline-metrics-matrix.md) | Mandatory and verifiable reason in each suppression |
| DT-003, DT-033 | X | **Text of the rule.** They repeated metrics of DT-011–014 without a threshold that guides an action | S00 matrix (both partial) | DT-003 absorbs DT-033; the ID DT-033 is retired |
| DT-015, DT-023 | P-A | **Text of the rule**, effectiveness adjustment. Test volume ×1.3–×4.7 compared with V2; the e3 failure of the two V3 of Sol (accessible name) | [05](05-guideline-effectiveness.md), [10](10-review-findings-resolution.md) | Sufficiency over volume; UI contract by exact accessible name. It is validated in an experimental iteration |
| DT-021, DT-034, DT-039 | R | **Conditional applicability without sufficient exercise**: boundaries declared in 1/4 V3, no refactoring to separate and an SBOM generated but not kept | [11 §4](11-guideline-classification-promotion.md#4-dt-001dt-042) | They are kept as experimental in v1.0 |

**Conclusion about the DT document:**
- **23 DT** are sustained as they are (P). They are the deterministic core of v1.0.
- **No observed harm is due to the text of a rule.** The only adverse effect on the product, the dependency advisories, came from the tool chosen in S00 for DT-010, and the audit foreseen by DT-036 did not detect it because it had no network. The loss of evidence of DT-013 also comes from the S00 configuration, not from the text.
- That is why the corrections of DT-010, DT-013 and DT-036 are written as **conditions on the operationalization**, without changing the intention of the rules.
- **That the harm does not come from the text does not take it out of the result.** According to the joint review of [report 13 §6.1](13-external-analysis-sonarcloud-snyk.md#61-conclusions-of-the-joint-review), the risks introduced by the tools, dependencies and scripts of the setup are part of the experimental result of GGE, and the operationalization of the setup requires its own quality and security evaluation before being frozen. The joint review decided it as correction 8 of v1.0.

## 3. Preparation cost of V3 (S00), separated from the implementation cost

**Declared deviation.** The protocol asks to record the consumption and time of S00 separately ([00, S00](../../methodology/00-experimental-protocol.md)). S00 was done in the same autonomous session as the shared preparation: functional case, V2 stack, harness, orchestration, evaluation and preflight. The session did not label its turns by activity, so the S00 record only gave an approximate chronological proportion ("about half"). This section replaces that approximation with a reproducible estimate. **The time of S00 remains unseparated**: the joint session had 2 h 06 min of active time.

**S00 attribution method**:
- the 362 model calls of the session are taken, after deduplicating the local operator records;
- each call is labeled by the files and commands of the tools it invoked:
  - **S00** if it touches the V3 setup or the sources of the guidelines;
  - **shared** if it touches the case, the V2 stack, the harness, the orchestration, the evaluation or the preflight;
  - **mixed** if it touches both; it counts half and half;
- the calls without evidence (reasoning or responses) are distributed with two rules:
  - **carry-forward:** they take the label of the last labeled call;
  - **proportional:** they are distributed in the proportion of the labeled calls;
- the outer and inner bounds delimit the result.

| Evidence | Calls | Processed tokens (M) |
|---|---:|---:|
| S00 | 52 | 12.37 |
| Shared | 199 | 48.00 |
| Mixed | 41 | 9.64 |
| Without evidence | 70 | 13.99 |
| **Session** | **362** | **83.99** (USD 36.72) |

| Estimate of S00 | Tokens (M) | USD | Share of the session |
|---|---:|---:|---:|
| Carry-forward | 19.75 | 8.36 | 23.5 % |
| Proportional | 20.05 | 8.58 | 23.9 % |
| Lower bound (S00 evidence only) | 12.37 | 4.92 | 14.7 % |
| Upper bound (S00 + mixed + without evidence) | 36.00 | 15.99 | 42.9 % |

**Reading:**
- S00 cost **about 20 M tokens and USD 8.4–8.6**, with bounds of USD 4.9 to 16.0. The shared preparation remains at about 64 M tokens and USD 28.1–28.4.
- The observable human effort of S00 was writing the assignment; there was no intervention during the preparation.
- **It is a fixed cost per stack, not per implementation.** In PoC-002 it would be distributed over 4 V3 implementations (about USD 2.1 each). In a real project it is distributed over all the changes that use the same template and is repeated only when the stack or the version of the guidelines changes.
- **The S00 record is not wrong, but it was misread.** Its "about half" referred to the session up to the moment of the record (≈ USD 19.7), which gives about USD 9.9, compatible with this estimate. [Report 01](01-executive-report.md) applied that half to the complete session (USD 36.72), which doubled the figure.

## 4. Consumption of the guidelines during the implementation, by layer

**Question.** D6 measures the total consumption of V3 compared with V2, but not what it is spent on. This section breaks it down into layers.

**Method for attributing consumption by layer.** The events of the generators are read in the three stages of each V2 and V3 cell, and each tool output is assigned to a layer:

| Layer | What it includes | Exists in |
|---|---|---|
| Card | V3 instructions loaded at the start of each session: +1,911 tokens (Codex) and +3,189 (Claude), measured in the S00 smokes | V3 |
| Guideline reading | Reading of the canonical, DT or security profile documents | V3 |
| DT tools | Output of `checks.sh`, Radon, Pylint, import-linter, dependency-cruiser, detect-secrets, audits and lockfile check | mainly V3 |
| Conventional verification | Tests, Ruff, ESLint, mypy, tsc, formatting and build | V2 and V3 |
| Rest | Reading code, searching, editing, running the application | V2 and V3 |

Each output is counted as characters / 4 tokens. Since it stays in the context, it is multiplied by the later calls of the same session (**carried context**). Codex does not expose its model calls, so its later items are used as an approximation.

**Validity check.** The V3/V2 ratio of the estimated context preserves the order of D6 in the 4 pairs. It does not coincide in absolute value, because the estimate omits the system prompt, the cache and the compaction:

| Pair | D6 (measured) | Estimated context V3/V2 | Calls V2 → V3 |
|---|---:|---:|---|
| Sol R1 | ×1.48 | ×1.79 | 131 → 205 (+56 %) |
| Sol R2 | ×1.94 | ×2.22 | 119 → 186 (+56 %) |
| Sonnet R2 | ×2.75 | ×2.94 | 77 → 118 (+53 %) |
| Sonnet R1 | ×3.74 | ×4.14 | 62 → 115 (+85 %) |

**Distribution of the V3 − V2 increase of the estimated context, in %:**

| Layer | Sol R1 | Sol R2 | Sonnet R1 | Sonnet R2 |
|---|---:|---:|---:|---:|
| Card | 8 | 7 | 19 | 21 |
| Guideline reading | 47 | 30 | 11 | 25 |
| DT tools | 7 | −1 | 5 | 1 |
| **Direct from the guidelines** | **62** | **36** | **35** | **47** |
| Conventional verification | −28 | −4 | 18 | 8 |
| Rest | 66 | 68 | 47 | 45 |

**Results:**
1. **The direct layers of the guidelines (card, readings and output of DT tools) explain between one third and two thirds of the increase (35–62 %).** The rest is indirect: V3 makes 53–85 % more calls, with more code read, more tests and more verification iterations.
2. **The DT tools are cheap in context: 0–7 % of the increase.** When there are no findings, their output is almost empty; Sol R2 ran 24 DT tool commands and their output adds up to less than 1 % of the context. Their real cost is in two other places:
   - the preparation (S00, §3), which is fixed;
   - the iterations they cause: verification runs ×1.5–×2.2 and test cases ×1.3–×4.7 compared with V2 ([11 §1](11-guideline-classification-promotion.md#1-limit-of-the-evidence-and-consumption-as-a-reference)).
3. **In Sol, the largest direct layer is reading complete documents** (30–47 % of the increase). Sol ran `cat` on the complete DT document and security profile, up to 57 KB in a single combined reading, and carried them through the rest of the session.
4. **In Sonnet the card weighs more** (19–21 %), because it is processed in each call.
5. In Sol, conventional verification drops in V3 because `checks.sh` absorbs runs that were individual in V2. In Sonnet it rises.

**Optimizations that follow.** They are consumption improvements for v1.1, comparable by their factor; none of them conditions v1.0:
- a **summary per stage** of the applicable guidelines instead of the complete documents;
- a **shorter card** for Claude Code;
- **measuring the coverage only once before the delivery** (DT-011–014), as report 11 already proposes.

**Limits:**
- characters / 4 is not the tokenizer of any model;
- neither compaction nor the cache is modeled: cache reads cost less, so the distribution in tokens is not the distribution in USD;
- in Codex the number of calls is approximate;
- the "rest" layer mixes work that the guidelines induce with work that V2 would also do.

The result **locates** the consumption; it does not attribute it to individual guidelines.

## 5. Impact on the figures already reported

| Figure | Does it change? | Reason |
|---|---|---|
| D6, sensitivity and verdict H-04 ([04](04-hypotheses-and-verdicts.md)) | **No** | The protocol leaves S00 out of D6. §4 breaks down the same implementation tokens; it neither adds nor removes any |
| Factors of the set and of activity of [report 11](11-guideline-classification-promotion.md) | **No** | They are calculated on the implementation, without S00 |
| Classification of the DTs (report 11) and v1.0 | **No** | §2 explains the classes of report 11; it does not change them. The change of DT-013 to P-C comes from the technical review ([11 §4.1](11-guideline-classification-promotion.md#41-technical-review-of-dt-011-dt-013-and-dt-016)), not from this analysis |
| Implementation extra cost V3 − V2 (USD 5.95; USD 1.49 per implementation) | **No** | It is implementation, without S00 |
| Total balance of the cycle (323 M tokens, USD 142) ([02 §12](02-technical-report.md)) | **Not in the total** | The row "Preparation and S00" (84.0 M, USD 36.72) is broken down into S00 ≈ 20 M and USD 8.4–8.6, and shared preparation ≈ 64 M and USD 28.1–28.4 |
| "S00 ≈ half of the USD 36.72" ([01](01-executive-report.md)) | **Yes: it is corrected** | It becomes about one quarter (USD 8.4–8.6; bounds 4.9–16.0). Report 01 applied to the complete session a proportion that the S00 record gave for an intermediate point of the session |
| "The S00 part is not separable" ([02 §12](02-technical-report.md)) | **It is qualified** | It is not separable by measurement, but it can be estimated from activity evidence (§3) |
| S00 record (frozen) | **It is not modified** | Its "about half" is compatible with the estimate at the date of the record |

**For the cost-benefit decision.** The cost of V3 is made up of two parts:
- a **fixed preparation part**: USD 8.4–8.6 in this case, amortizable per stack;
- a **variable implementation part**: the D6 factor per implementation, of which between one third and two thirds is the direct load of the guidelines and the rest, additional work that they induce.

The optimizations of §4 act on the direct part. The amortization of the S00 template acts on the fixed part.

**Protocol improvement for the next iteration:** do S00 in a session of its own, or label its turns, to measure its consumption and its time without estimating them.
