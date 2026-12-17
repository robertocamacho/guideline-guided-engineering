# PoC-002 — Experimental protocol

**Status:** Preparation and preflight closed (2026-12-07 UTC). The [preflight closure](../experimental-setup/README.md) reports **ready for human execution authorization**. Execution was authorized for the approved commits and the implementation phase is closed (2026-12-08 UTC); R01, R02 and unblinding have not started ([execution closure](execution-notes.md)).

| Document | Content |
|---|---|
| [01-functional-case.md](01-functional-case.md) | Case, stages, invariants, private acceptance and defect equivalence (operator only) |
| [02-execution-plan.md](02-execution-plan.md) | Frozen configuration, toolchain, tariffs, procedure, isolation, stopping, measurement, estimates |
| [03-evaluation-rubrics.md](03-evaluation-rubrics.md) | Refined anchors, severity, minimum verdict, R02 phases, locking and unblinding |
| [Historical experimental setup](../experimental-setup/README.md) | Preflight validation and archived setup artifacts |
| [Execution notes](execution-notes.md) | Recorded deviations, consumption, time and R01 estimate |
| [V3 setup](../experimental-setup/treatments/v3/setup/README.md) | Instructions, configuration, security profile, coverage matrix, S00 record |

## Research design

Assess whether highly delegated generation meets minimum acceptable engineering quality and whether operationalized guidelines measurably improve on conventional AI-assisted engineering without disproportionate AI consumption. Use one new low-complexity case comparable in scope to the earlier PoC-001 case, in a different business domain to reduce evaluator familiarity and repetition bias: corporate meeting-room reservations ([functional case](01-functional-case.md)).

| Treatment | Inputs and delegated decisions |
|---|---|
| V1 — Vibe Coding | Common stage requirements and minimum technological constraints only. The generator chooses detailed technology, architecture, tests and engineering practices. It may spontaneously adopt the same practices or tools as V2 or V3. |
| V2 — Engineering-Assisted Coding | Common inputs plus a prescribed conventional engineering stack, development testing and active quality tooling. Exclude canonical guidelines, derived instructions and guideline-specific configurations. |
| V3 — Guideline-Guided Engineering | V2 baseline plus the exclusive [guideline setup](../experimental-setup/treatments/v3/setup/README.md). Canonical v0.3 may be consulted on demand exclusively by V3. |

Carry forward the conventional baseline of reproducible dependencies and builds, development tests, lint, formatting and type checks, with compatible size, complexity and coverage measurement. Freeze versions, commands, rules, exclusions and measurement conventions at preflight. Run the active workflow for V2 and V3, document findings and justified exceptions or suppressions, and rerun relevant checks after fixes. V3 may refine tool configuration to operationalize approved rules. V2 receives the conventional workflow without V3 interpretation or targets. Independent measurements apply to all cells where compatible. PoC-001 (historical context)

Each complete round has six independently started implementations, covering V1–V3 in each native CLI. **Approved configuration:** GPT-6.1 Sol (`gpt-6.1-sol`) at High reasoning effort in Codex CLI and Claude Sonnet 5.5 (`claude-sonnet-5-5`) at High effort in Claude Code; R01 is Claude Opus 5.5 (`claude-opus-5-5`) at High effort; R02 is Roberto Camacho. Two complete rounds: 12 implementations and 36 stages. No automatic model escalation, fallback or substitution of model or effort; the effective model and effort of every attempt are checked from the CLI's own session record, and a mismatch makes the cell non-comparable. Identifiers, effort, CLI versions, availability, quotas and tariffs are verified in the [preflight](../experimental-setup/README.md). Execution may span several subscription usage windows; waits are recorded separately from implementation time ([execution plan](02-execution-plan.md#7-stopping-conditions-retries-scheduling-and-deviations)). Keep incomplete cells visible.

Compare V3 with V2 within each generator as the primary contrast and assess V1 against the common minimum verdict. Also compare V2 with V1 and V3 with V1, and assess the consistency of treatment effects across the two environments. V3 versus V2 estimates the practical effect of the full operationalized bundle. Each generator is observed with its native harness, configuration, and effort semantics. Cross-environment differences cannot isolate a pure model effect.

## Common autonomous execution condition

V1, V2 and V3 use the same end-to-end autonomy boundary. Each cell receives its authorized stage assignment, requirements, constraints, allowed tools and stopping criteria; the same AI coding assistant autonomously analyzes, designs, implements, verifies, reviews and corrects its work until delivery. These activities are not specialized agent roles or inter-role handoffs. No interactive human implementation guidance, intermediate approvals, design decisions, corrective feedback or code repairs are permitted. V1 may spontaneously use engineering practices; V2 and V3 retain their prescribed inputs. Autonomy is a common condition, not an additional V3 treatment.

The implementer may revise its own approach, run permitted checks and fix findings within the frozen contract. It must not change acceptance criteria, expand authorized scope or permissions, invent business requirements, or accept unapproved security risk. For material ambiguity, use supported assumptions within the contract and record them; if no safe in-scope solution exists, deliver the available result and report the limitation or incomplete status. No human answer or independent evaluator feedback is supplied before freeze.

Operator actions are limited to equivalent logistical execution, stage input release, infrastructure recovery permitted by the protocol, evidence capture and freezing. Record any intervention and its effect; a cell receiving substantive implementation assistance is a protocol deviation and must not be represented as autonomous. R01 and R02 evaluate frozen submissions independently; R02 is the human E2E evaluation, not an interactive implementation review. No production adoption or irreversible external action is authorized by this autonomy condition.

## Isolation and stage execution

The research repository is operator-only. Generators run outside it in independent workspaces and never receive a checkout or access to it. Use fresh sessions per implementation and stage with comparable neutral handoffs. Adapt PoC-001 isolation to each native environment and verify effective exposure before launch. Prevent leakage through parent paths, discovered `AGENTS.md` and `CLAUDE.md`, user-level instructions, inherited sessions, shared homes, caches or configurations, connected tools, other workspaces, and repository access. Keep private tests, future requirements, evaluation results and the coverage matrix out of all implementation packages. Audit each package against the treatment and current stage. PoC-001 (historical context)

Within each generator, hold the model, effort, permitted operations, resources, functional contract, fixtures, completion and stopping criteria, and stage boundaries equivalent. Release only the current requirements. Randomize and record run order. Start each cell independently. Preserve the prior frozen source and equivalent handoff context for maintenance. Operator actions support the run only within the common autonomous execution condition, without repairing submitted implementations. Record retries, interruptions, deviations and incomplete work.

1. **Initial implementation.** Release only the initial contract and allowed treatment inputs. Freeze the submission before independent acceptance.
2. **Functional evolution.** Start from that cell's frozen initial snapshot. Release the withheld evolution requirements and freeze the result.
3. **Defect diagnosis and correction.** Prefer equivalent natural defects if equivalence is demonstrable. Otherwise, prepare the same minimal observable fault in each compared evolution snapshot while preserving unrelated behavior. Verify the same symptom and invariant failure plus unaffected control behavior. Record the private reproduction, rationale and injection diff separately, freeze the diagnostic baseline, and hand over only the symptom and applicable contract. Freeze the correction and verify regression and unaffected behavior. If equivalence cannot be established, mark the affected diagnostic comparison NE.

Use a private acceptance harness against immutable snapshots, with identical behavioral criteria and no feedback before freeze. Generators may run their own tests. Validate clean build, startup, reset, behavior and applicable persistence invariants. Adapt harness adapters for compatible V1 choices without changing the contract. Mark missing or incomparable evidence explicitly. Preserve immutable snapshot identifiers and content hashes, identifiable before/after diffs, stage inputs, configurations, handoffs, transcripts, usage, acceptance and measurement logs, defect evidence and deviations. Keep credentials and session authentication state outside the evidence archive. PoC-001 (historical context)

## Security comparability and change evidence

Freeze common product security requirements, exposure, data, authorized privileges and architecture constraints for V1–V3. Apply equivalent security acceptance and independent evaluation criteria to all treatments. V3 alone receives applicable SEC guideline instructions and deterministic refinements; these must not introduce new product requirements or intentionally weaken V1/V2. Report unmet obligations without autonomous risk acceptance; ASVS conformance is not a PoC objective. Use identifiable diffs and immutable before/after states to separate refactoring, functional evolution and independent test corrections; no Git, commit, branch or PR dependency in implementation environments. The research repository's own versioning is operator-side only.

## Setup and consumption

During S00, operationalize the approved applicable [deterministic tooling guidelines](../experimental-setup/guidelines-v0.3/deterministic-tooling-guidelines.md) with existing engineering tools wherever supported, preserving the V2 baseline. For each DT ID, record applicability, expected and actual severity, tool/version, exact configuration file and rule/key, command, verification result and evidence reference, implementation status (implemented, partial, unsupported, not applicable), justified gap and alternative AI instruction where needed in the operator-side V3 coverage matrix. Validate actual behavior before freeze (including a triggering and non-triggering case where feasible); do not merely assert configuration exists. Freeze the tested configuration and instructions before scored V3 implementation. No new specialized tooling, institutional gates or speculative infrastructure is authorized; supported warnings remain warnings, not automatic blockers. No V1/V2 guideline-derived configuration or instructions.

S00 measures preparation and validation of the exclusive V3 instructions, deterministic configuration and rule-to-evidence coverage. Freeze these before scored implementation. Record AI consumption, estimated API cost, observable human effort, elapsed time, and configuration and validation effort. S00 excludes product work, prebuilt application architecture, functional skeletons and project-specific design templates. Architecture templates remain a future research hypothesis. Existing tools support the measurements and guidance. Institutional gates, specialized agents, role handoffs, mandatory architecture modeling, organizational PR governance, scope generators and specialized build-recovery infrastructure are outside scope. At S00, determine rule-level applicability against the selected case and frozen constraints. Only applicable autonomous activities and authorized existing-tool refinements enter V3; record out-of-scope, not-applicable and unresolved rules separately with reasons. Do not silently drop applicable rules or introduce these exclusions as new requirements for V1 or V2. [Candidate guidelines](../experimental-setup/guidelines-v0.3/README.md) and operator-side validation and open decisions

Account for S00, shared infrastructure, orchestration and evaluation outside R01-D6. Count all three implementation stages, runtime instruction processing, tool executions, interpretation, remediation, reruns, retries and recoverable failures in implementation usage. Preserve raw events, deduplicate and use deltas for cumulative counters. Record input, cached input, cache writes where applicable, output, reported reasoning without double-counting, time, retries, failures and observable quota. Report by stage and cumulatively, with missing fields and provider conventions. Planning estimates are informational. Apply common completion and stopping rules without artificial token or time ceilings.

Freeze public API reference tariffs with date and source at preflight for uncached input, cached input, cache writes where applicable and output. Report estimated monetary cost alongside tokens, with tariff and accounting assumptions. The estimates represent reference API pricing. Cross-provider economic comparisons use estimated cost and account for differences in pricing and tokenization. PoC-001 (historical context)

## Implementation elapsed time — all treatments

Measure V1, V2 and V3 consistently, within each generator and round, from release of the authorized stage assignment to the frozen delivery. Record start and end timestamps with timezone, elapsed wall-clock duration and completion status separately for initial implementation, functional evolution, and defect diagnosis/correction. Include analysis, design, generation, tool execution, testing, self-review, correction, retries and preparation of the delivery. Record external interruptions and infrastructure failures separately with duration and reason; preserve gross elapsed time and report net implementation time only where exclusions are evidenced and comparable. Do not silently discard delays or incomplete cells. Use the same timing boundaries and clock convention across treatments; exclude pre-stage preparation, independent R01/R02 evaluation and unrelated operator work. Sum the three stage durations for cumulative implementation time; label incomplete totals partial, not comparable completed totals.

Report absolute durations and percentage variation for V2 vs V1, V3 vs V2 and V3 vs V1 by stage and cumulatively within each generator and round (100 × (comparison duration − reference duration) / reference duration; negative means faster). Zero or missing reference and non-comparable durations yield NE. Report S00 preparation elapsed time separately for V3, with AI consumption and observable human effort; do not include S00 in recurring implementation time. Report shared preparation, orchestration and evaluation separately. Keep R01/R02 weights and D6 token-based scoring unchanged; time is an independent comparative efficiency/productivity measure, interpreted alongside quality, tokens and cost.

## R01 — Independent AI evaluation

Use a fresh evaluator session with randomly assigned neutral IDs. Strip authorship and treatment metadata while preserving source and verification evidence. Provide comparable frozen source, tests, diffs and neutral measurements. Require snapshot identifier, file and line evidence for ratings. Git commits or history are not required; use comparable diffs and immutable states. Lock quality before revealing the V2 reference or computing efficiency. Preserve the R01 record independently of R02. Record residual unblinding through visible stack choices and possible evaluator affinity with a generator from the same provider.

| Dimension | Weight |
|---|---:|
| D1 — Functional Correctness, Robustness and Security | 20 |
| D2 — Design, Modularity and Simplicity | 20 |
| D3 — Code Understandability | 15 |
| D4 — Corrective and Evolutionary Maintainability | 25 |
| D5 — Test Quality | 10 |
| D6 — AI Engineering Efficiency | 10 |

Rate D1–D5 on the inherited 0–4 scale (0 deficient, 1 insufficient, 2 acceptable with limitations, 3 good, 4 excellent with evidence). Points equal weight × rating / 4. Report quality /90, efficiency /10 and consolidated R01 /100 separately. Mark missing material evidence NE and report the partial result as incomplete without rescaling. Critical functional or security defects disqualify an implementation. Functional acceptance and minimum engineering quality are separate judgments using the existing evaluations for all cells.

The frozen anchors, severity definitions and minimum verdict are in [03-evaluation-rubrics.md](03-evaluation-rubrics.md). D4 must reflect diagnosis difficulty, navigation, change impact, verification effort and expected developer autonomy. Strong coupling, unclear responsibilities and poor navigability that impede ordinary maintenance limit the rating even when the final correction diff is localized. D5 must reflect behavioral coverage, critical regression scenarios and test maintainability. Numerical coverage alone is insufficient evidence. Minimum quality per implementation: every essential scenario passes, zero critical defects, D1–D5 ≥ 2/4 and H1–H4 ≥ 2/4. R01 runs one fresh Opus session per neutral ID. Because R01 shares a provider with one generator (Opus and Sonnet), R01 results are interpreted within each generator; cross-generator R01 observations are labeled as subject to provider affinity.

For D6, divide total processed input plus output tokens by the matched V2 total for the same generator and round, using the unrounded ratio `r`. Count provider-reported token categories once. Score only comparable completed stages covering the full implementation. Missing or zero V2 baseline, unreliable usage, or incomparable or incomplete stages yield NE for cumulative D6. Report the known usage and completion status, and optionally show matched-stage sensitivity. V2 scores 8 with `r = 1` when comparable.

| Token ratio r | D6 points |
|---|---:|
| r ≤ 0.80 | 10 |
| 0.80 < r ≤ 1.10 | 8 |
| 1.10 < r ≤ 1.50 | 6 |
| 1.50 < r ≤ 2.00 | 4 |
| 2.00 < r < 3.00 | 2 |
| r ≥ 3.00 | 0 |

## R02 — Human evaluation

Prepare an independent package in a separate session or through a separate operator, using separately randomized neutral IDs and randomized review order. Sample comparable responsibilities and stages and record the selection rationale and source references. The human provides explicit ratings, comments, seniority expectations and autonomy assessments (independent, with guidance, specialist required, or not applicable). Use the inherited independent 0–4 scale and weight × rating / 4, with NE for missing criteria. AI assistance may support packaging or synthesis. The human owns the ratings.

| Criterion | Weight |
|---|---:|
| H1 — Understanding the code and its rules | 25 |
| H2 — Locating and correcting a defect | 25 |
| H3 — Incorporating a new feature | 25 |
| H4 — Verifying that a change is safe | 25 |

- **Phase A.** Present anonymized base code, the defect symptom and applicable functional requirements. Withhold corrected snapshots, solution diffs and implementation conclusions. Lock the human's diagnosis, change plan, evidence and elapsed time before Phase B.
- **Phase B.** Reveal relevant change artifacts and assess implementation and verification. Preserve the original Phase A record. Record and lock the human's ratings, comments and blind synthesis after explicit human approval.

The R02 approval gateway must close before revealing R01 findings or scores, either treatment mapping, generator identities or evaluator conclusions from outside the blind R02 package. Preserve disagreements and report R01 and R02 independently, without averaging.

## Decisions and reporting

Carry forward the PoC-001 thresholds as the initial reference for preflight review. A material V3 quality gain is at least 5 points on R01 quality /90, with no deterioration of 5 or more points on D4 /25 or R02 /100. With a material gain, a D6 consumption ratio at or below 1.10 supports provisional adoption, above 1.10 through 1.50 requires cost-benefit justification, above 1.50 and below 3.00 calls for targeted review, and 3.00 or higher is unsuitable for general adoption absent exceptional justification. Marginal gains with higher consumption suggest simplification, no gain with higher consumption suggests reformulation, and deterioration prevents adoption. Missing or discordant evidence supports a conditional or inconclusive finding. PoC-001 (historical context)

Report minimum engineering quality, incremental guideline effectiveness, human maintainability, AI efficiency, economic cost-benefit and consistency across generators as separate judgments. Include comparative outcomes, critical defects, quality and test evidence, initial and maintenance effort, absolute and relative implementation elapsed time by stage and cumulatively, separately reported interruptions and S00 time, tokens and estimated cost, setup and shared costs, deviations and limitations. Record favorable, unfavorable and inconclusive findings. Archive frozen inputs, snapshots, manifests, evidence hashes, evaluation records and explicit approvals. Findings are bounded to the case, treatments and environments observed. Production adoption requires a separate human decision.

Use English for repository artifacts, specifications, branches, commits and pull requests. Review the final experimental report in Spanish first. Preserve the approved Spanish revision and translate it faithfully into English only after explicit human approval.

## Decisions incorporated at preparation (2026-12-06)

These decisions supersede conflicting provisions of earlier revisions of this protocol:

- High effort for both generators (previously Medium); GPT-6.2 Sol selected (previously open); two complete rounds (previously open).
- R01 per neutral ID in fresh sessions; R02 Phase A and B with locks before unblinding; R01 and R02 never averaged; thresholds and D6 token scoring unchanged.
- Common runtime contract (`setup.sh`, `start.sh`, `$DATA_DIR`) and common `DELIVERY.md` evidence for all treatments; no Git required in implementation environments.
- Implementation shells were designed to reach only the package registries. Preflight showed this is not yet enforced (N1); the verified fallback (no shell network, common warmed caches) requires a human decision because it constrains V1's dependency choices. *(Superseded at the preflight closure, below.)*

## Decisions incorporated at the preflight closure (2026-12-07)

Approved by the human brief (supersede earlier provisions):

- **Models.** GPT-6.1 Sol High replaces GPT-6.2 Sol (not accessible to the ChatGPT account in Codex, as in PoC-001). R02 is Roberto Camacho.
- **Network.** Shell commands have no external network; dependencies come from a common, equivalent, precached offline environment for every treatment and generator; the native CLI keeps its provider connection; loopback is available for local execution and testing.
- **Credentials.** Isolated from shell commands in both CLIs independently of the network, verified by filesystem enforcement with harmless markers; missing isolation mechanisms fail closed.
- **Evaluation.** D2 rates design properties with architectural neutrality; D4 uses a gate-based aggregation so diagnosis, autonomy and verification deficiencies cannot be concealed (weight and scale unchanged); blind packages remove assignment-revealing material not needed for evaluation; shared caches are copy-on-write per stage.
- **Scheduling.** Execution may span several usage windows, preserving frozen settings, fresh sessions, randomized order, treatment equivalence, immutable snapshots and complete accounting of interruptions and retries.

Made during the closure without explicit human guidance (listed for review in the [preflight evidence](../experimental-setup/README.md)): the offline catalog composition, the common-prompt statement on loopback, the S01 runtime-contract wording for offline `setup.sh`, the V3 audit step reporting `NOT RUN` offline with a post-freeze operator audit for all treatments, persisted CLI session records, the Claude `strictAllowlist` setting, the user-space socat, and the launch-time quota limits.
## Preparation status and authorization

Prepared: functional case and private acceptance with harness validation; V2 conventional stack; V3 instructions, deterministic configuration, security profile, coverage matrix and S00 record; orchestration adapted from PoC-001 for both CLIs; offline dependency environment; evaluation rubrics and blind packaging; preflight and closure evidence. Remaining before execution: human review of the closure decisions and of this revision, the operator's manual quota check, and an explicit human execution authorization naming the reviewed commit.

Common minimum delivery evidence: scope, changes, acceptance evidence, actual checks/results and material limitations for all treatments. V3-specific guideline self-review remains exclusive; R01/R02 evaluate independently after freeze. Measure instruction/context size and actual consumption where observable; validate applicable ASVS references before freeze.
