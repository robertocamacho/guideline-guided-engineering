# Deterministic Tooling Guidelines

**Author:** Roberto Camacho — original research, formulation, adaptation and consolidation.
**Status:** Version 0.3; approved for experimentation, not experimentally validated.
**Scope:** Companion to the [engineering guideline corpus](README.md). Specifies candidate deterministic operationalization through existing tools, independently of language, stack and provider where possible. Concrete V3 tool selection and configuration are deferred to S00. Use native build/run/smoke checks where applicable; deployment only when required; reuse DT-037 and existing contract checks. No new tools required.

## Application and evidence

Implement applicable checks wherever supported by existing authorized tools; preserve the conventional baseline. Review signals are warnings, not hard limits. Record actual tool severity and any limitations; do not turn warnings into blockers merely because a tool returns a nonzero exit code. Required behavioral verification is evidence of delivery readiness, not authorization to create a new institutional gate. Baseline comparisons use consistent tool versions, scope and counting conventions. No new specialized tooling, ratchet infrastructure, mandatory architecture model or speculative external testing infrastructure is authorized. Use contextual AI instructions where automation is unsupported or requires judgment. Do not treat mechanical compliance as proof of effectiveness.

For each DT ID, record applicability, tool/version, configuration path and exact rule/key, threshold and scope, expected/actual severity, command, result/evidence reference, status (implemented, partial, unsupported, not applicable), reason and fallback. Verify triggering and non-triggering behavior where feasible. The PoC uses the existing operator-side V3 guideline-coverage matrix, not a duplicate report. Freeze validated artifacts at S00. No guideline-derived configuration is distributed to V1/V2.

## Specifications

| ID / origin | Check and scope | Threshold / severity | Evidence and fallback |
|---|---|---|---|
| DT-001 · CN-01 / D-01 | Cyclomatic complexity of applicable functions | >10; warning | Tool result; AI assesses cohesion and alternatives |
| DT-002 · CN-01 / D-01 | Function length | >60 lines; warning | Counting convention and result; AI assesses design |
| DT-003 · CN-01 / RF-03, ENG-06 | Compare complexity, size, duplication and coverage with comparable baseline when available | Material regressions trigger review; no universal hard limit | Before/after metrics; AI justifies functional increases or refactoring trade-offs |
| DT-004 · CN-02 / D-02 | Python file size | >800 lines preventive warning; 1,000-line higher reference (at or above: heightened review) | File counts; AI structural assessment |
| DT-005 · CN-02 / D-02 | TypeScript .ts/.tsx and JavaScript .mjs file size | >240 lines preventive warning; 300-line higher reference (at or above: heightened review) | File counts; AI structural assessment |
| DT-006 · CN-02 / RF-04 | Growth of modules already identified with structural problems | Non-growth reference; review warning; hard ratchet only explicitly authorized | Scoped before/after evidence; AI justifies material growth or records debt |
| DT-007 · CN-02 / D-02 | Other technologies and special-format/generated files | No general threshold; technology-specific signal only when justified | Record counting/exclusions; contextual assessment |
| DT-008 · CN-03 / D-03, ENG-05 | Applicable public API docstring presence | Warning where tool can identify scope; no blanket module/package presence requirement | Linter result; AI assesses contract adequacy |
| DT-009 · CN-03 / ENG-05 | Documentation format | Existing applicable convention; warning for candidate refinement | Formatter/linter result; manual review if unsupported |
| DT-010 · CN-03 / ENG-05 | Documentation reference validity | Warning for broken references where supported | Link/reference checker output; AI checks context and does not invent tickets |
| DT-011 · CN-04 / D-05 | Coverage of new/changed executable lines | Measure consistently, not historical whole-repo coverage | Coverage and diff denominator; record unavailable comparison |
| DT-012 · CN-04 / D-05 | Ordinary changed code line coverage at T2 | ≥80% target; warn below; justified exception permitted | Scoped coverage report; AI explains exception |
| DT-013 · CN-04 / D-05 | Critical changed code line coverage at T2 | ≥90% target; warn below where scoping supported | Criticality scope and report; AI interprets available data and explains gaps |
| DT-014 · CN-04 / D-05 | Relevant branch coverage | Measure when supported; no numeric branch target | Branch results; AI reviews critical branches/invariants |
| DT-015 · CN-04 / D-05, ENG-04 | T1/T2 test execution and results | Required applicable verification; essential failures prevent claiming satisfactory delivery | Commands/results; disclose missing evidence; AI assesses T01–T12 and sufficiency |
| DT-016 · CN-05 / ENG-04 | Regression reproduction before fix | Prefer automated test failing for expected reason; evidence required or justified alternative | Before-fix result; AI explains alternative or inability to reproduce |
| DT-017 · CN-05 / ENG-04 | Regression test after fix | Pass for verified automated reproduction | After-fix result; alternative verification where justified; no unverified success claim |
| DT-018 · CN-05 / ENG-04 | Related regression suite | Execute applicable tests and preserve results | Suite result; AI assesses impacted behavior and limitations |
| DT-019 · CN-05 / ENG-04 | Test naming and conventions | Existing supported linter/convention warning; behavioral meaning requires judgment | Tool result and AI review |
| DT-020 · CN-06 / D-07, ENG-08 | Circular dependencies | Detect/review actual cycles; use existing authorized checks | Static analysis output; AI assesses dependency design |
| DT-021 · CN-06 / ENG-08 | Prohibited imports across defined components/logical layers | Check actual authorized boundaries, not a prescribed generic architecture; report violations | Config and static analysis output; AI checks relevant boundaries if unsupported |
| DT-022 · CN-06 / ENG-08 | Type compatibility | Existing type checker; preserve authorized baseline severity | Type-check output; AI reviews uncheckable semantic contracts |
| DT-023 · CN-06 / ENG-08 | Schema and contract compatibility / behavior | Applicable schema validation and contract tests; no invented integration infrastructure | Validation/test result; AI identifies missing real evidence |
| DT-024 · CN-06 / ENG-08 | Fake/real contract correspondence | Shared tests for significant contracts where authorized real environment exists | Fake and real results separately; disclose unavailable real-service evidence |

| DT-025 · CN-07 / D-06 | Broad exception catches and silently ignored failures | Existing linter/static-analysis warning where supported; legitimate boundary catches allowed | Tool output; AI reviews cause, responsibility and semantic correctness |
| DT-026 · CN-07 / D-06 | Unchecked error results or equivalent | Type checker/linter where language supports it | Tool result; AI checks error paths |
| DT-027 · CN-07 / D-06, ENG-08 | Outcome/error contract shape and common mapping | Reuse DT-023 schema and contract verification; correct protocol status, codes and safe details | Contract tests across relevant boundaries |
| DT-028 · CN-07 / D-06, ENG-05 | Declared outcome codes and localized message resources | Existing types/enums, resource validation or tests; stable codes independent of language | Catalog/resource check and tests; AI reviews consistency |
| DT-029 · CN-07 / D-06 | Error semantics and recovery behavior | Applicable tests for validation, rejection, failure, timeout, retry, fallback, compensation, partial execution and safe exception mapping | Results and diagnostic evidence; AI assesses policy suitability |
| DT-030 · CN-07 / D-06, SEC-04 | Safe repetition and duplicate/concurrent effects | Applicable repeat, concurrency and uncertain-outcome tests; no mandatory key for natural/equivalent idempotency | State/effect evidence; no unsafe automatic retries |
| DT-031 · CN-08 / RF-02 | Behavioral baseline and after-state | Reuse DT-015/018; before/after applicable test evidence including characterization where needed | Snapshot IDs, commands/results, limitations |
| DT-032 · CN-08 / RF-02, ENG-04 | Modified assertions, deleted or disabled tests | Diff review signal, not automatic prohibition | Diffs and evidence that guarantees remain or improve |
| DT-033 · CN-08 / RF-02 | Coverage variation and verification loss | Reuse DT-003/011–014; comparable metrics, no equivalence claim from counts | Before/after reports and AI assessment |
| DT-034 · CN-08 / RF-02 | Separation of functional, refactoring and test-correction changes | Existing diff tools and separately identifiable change sets; no Git requirement | Diffs, purpose and evidence; AI assesses semantic separation |
| DT-035 · CN-09 / SEC-03/04 | Exposed secrets and sensitive diagnostic data | Existing secret scanning and applicable response/log redaction tests; no new institutional gate | Scan and test results; disclose residual limitations |
| DT-036 · CN-09 / SEC-03/04 | Vulnerable dependencies | Existing SCA; preserve authorized policy and report unresolved risk | SCA results; no autonomous risk acceptance |
| DT-037 · CN-09 / SEC-04 | Declared dependencies, registries and lockfiles | Existing manifest/lockfile checks where applicable | Validation and dependency evidence |
| DT-038 · CN-09 / SEC-03 | Insecure code patterns | Existing static analysis where supported | Findings and contextual review |
| DT-039 · CN-09 / SEC-04 | SBOM/inventory | Existing tools where applicable | Inventory evidence or documented gap |
| DT-040 · CN-09 / SEC-02/04 | Input validation and authorization/isolation | Reuse DT-023/029; applicable negative, role/action, IDOR, cross-tenant tests | Requirement-linked test results |
| DT-041 · CN-09 / SEC-04 | Payment protection | Applicable tampered-amount, invalid-signature and duplicate-effect tests; reuse DT-030 | Contract and negative test results |
| DT-042 · CN-09 / SEC-04 | LLM output validation and least-privilege boundaries | Applicable schema and behavior tests using existing tools; no new infrastructure | Verification evidence; comprehensive SEC-07 remains pending |

## Excluded mechanical obligations

No mandatory README per package, blanket module docstring requirement, independent ADR per dependency, empty decision sections, fixed test count or test-type ratio, automatic splitting by size, port/adapter/fake per dependency, or institutional ratchet rollout. No mandatory Git history, commits, branches or pull requests for implementation evidence. Assess error semantics, recovery policy, security risk/tier/scope, semantic assertion equivalence, documentation quality, necessity of abstraction, structural debt, behavior coverage, meaningful test names and qualitative maintainability through AI judgment and independent review, not mechanical presence checks. Existing separately authorized conventional V2 checks remain unchanged. Additional candidate specifications may be added only through reviewed guideline decisions.
