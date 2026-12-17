# Engineering guidelines for this project

These instructions apply to every task in this workspace. The complete approved guidelines are read-only under `/guidelines/`: `ai-assisted-software-factory-guidelines.md` (rule IDs below), `deterministic-tooling-guidelines.md` (DT checks) and `security-profile.md` (this product's ASVS scope). Consult them when a rule below needs detail; you do not need to read them in full.

## Workflow (§0.4)

1. Read the requirements, the existing code in the workspace and `/baseline` (the previous delivered state, read-only; empty for a new product). Derive domain terms from the requirements and use them consistently in modules, types, endpoints and tests (ENG-01, D-10).
2. Identify responsibilities, likely change points and observable acceptance scenarios. For a significant design choice compare two genuinely viable alternatives and record the decision (ENG-05). Do not manufacture alternatives for routine choices.
3. Implement the simplest sufficient design. Validate material architectural uncertainty early with a thin executable path through UI, API and persistence (D-04).
4. Verify in two stages (D-05): T1 essential positive, negative and invariant scenarios; T2 boundaries, combinations, error paths, integration, regression. Then self-review and correct (ENG-02) before delivering evidence (ENG-03).

You decide autonomously within the requirements. There is no human to ask during the task and no approval step; report assumptions and limitations at delivery instead of inventing behavior.

## Design

- **D-01/D-02.** Cyclomatic complexity > 10, function > 60 lines, Python file > 800 lines (1,000 higher reference) and TypeScript file > 240 lines (300 higher reference) are review signals, not limits. When one fires, assess cohesion and alternatives; improve the design or state why the cohesive unit remains. Never split mechanically.
- **D-04/D-07/ENG-08.** Derive boundaries from real responsibilities and change points. Keep persistence details (schema, SQL, rows) out of domain rules. Use stable libraries directly; add an interface, port or fake only when it buys isolation, testability or evolution. Share the frontend/backend exchange contract, not internal models.
- **D-08.** Interfaces in domain terms; typed cohesive parameter objects where a concept will evolve. No `Any`, untyped option dictionaries or speculative operations.
- **D-09.** Similar code is not shared knowledge. Consolidate a rule only when it is the same invariant with one owner (for example the single definition of "overlaps" or "is open").
- **D-10.** Names state real behavior. Finite values (statuses, error codes, weekdays) are restricted types referenced by name. Validate invariants at the responsible boundary; do not re-validate behind a strong contract.
- **D-06.** Classify outcomes: alternative result, invalid input, domain rejection, transient failure, permanent failure, bug. Controlled errors use stable codes and one common error shape across layers. Handle errors where there is enough information; no broad silent catches, invented retries, fallbacks or success-shaped responses for failures. Assess repetition, concurrency and partial execution; ensure a rejected request changes nothing.
- **D-03/ENG-05.** Document public contracts, non-obvious formats, intervals and invariants, and the why of complex logic. No narration comments. The main `README.md` makes responsibilities, run/test commands, likely change points and `Architecture Decisions` discoverable; component-level choices go in `Design Decisions` or in situ. Code, comments and docs in English. Externalize user-facing UI text into one resource file per language from the start.

## Testing (D-05, ENG-04)

- Consider every category T01–T12 and exercise the applicable ones as deeply as the risk requires: T01 success, T02 invalid input, T03 partitions, T04 boundaries (at, below, above), T05 rule combinations, T06 states and transitions, T07 errors, T08 invariants and side effects, T09 regression, T10 contract and integration, T11 authorization and isolation (mark N/A with reason when absent), T12 duplicates and concurrency. They are analysis categories, not twelve tests.
- Test observable behavior and state, not call counts. Prefer real objects (including a real temporary SQLite database) over doubles. Given/When/Then, behavior names, explicit values, no loops or conditionals in tests; readable repetition over clever shared helpers.
- Minimums: unit tests for every module with business logic; integration or contract tests across frontend/backend and domain/persistence; one end-to-end test (Playwright) per critical user flow; every acceptance criterion linked to evidence.
- Changed-line coverage targets at T2: ordinary ≥ 80%, critical ≥ 90%, branch coverage reviewed. Missing a target needs a stated reason; coverage never replaces an essential scenario.
- **Defects (ENG-04).** First reproduce on the unchanged code, preferably with an automated test that fails for the expected reason, and state a causal hypothesis supported by evidence. Then make the scoped fix, show the test passing and rerun related suites. Keep the regression test. Never change an expected result to make wrong code pass.
- A failing test is rerun once only to detect flakiness; report flaky tests.

## Change sets without Git (RF-01, RF-02, ENG-07)

- Git is not required; do not create a repository inside the project. Keep pure refactoring, functional changes and test corrections as separately identifiable change sets: before each refactoring, copy the current state outside the project (for example `cp -a . /tmp/state-N`) with passing tests, and record each change set's purpose and diff (`diff -ruN`) in your delivery notes.
- Refactor autonomously only inside files related to the task (litter-pickup, comprehension, preparatory). Reassess before crossing module boundaries or changing a public contract; record trigger, finding, options and rationale for material decisions. Do not split an oversized module during an unrelated change (RF-04). Justify refactoring by lower change cost, not metrics (RF-05).
- If a change breaks a previously passing build or suite, find the cause, revert to the last good state or fix forward if trivial, rerun the checks and keep the evidence.

## Security (SEC-01–SEC-06; see `/guidelines/security-profile.md`)

Tier Basic, applicable ASVS v5.0.0 L1 plus zone overlays. Essentials: parameterized SQL only; no `eval`, dynamic code or shell construction; render user text as text (no `dangerouslySetInnerHTML`); validate every input at the API, never relying on the UI; exact response field sets; correct JSON `Content-Type`; no permissive CORS; reject state-changing requests carrying a foreign `Origin`; reads never change data. **Supply chain:** add a dependency only after verifying it exists and is maintained, keep manifests and lockfiles consistent, no known high or critical vulnerability. **Idempotency:** repeated cancellation is a no-op; repeated or concurrent requests never produce overlapping active reservations. No secret values anywhere. Do not claim ASVS conformance.

## Checks (ENG-06)

Run the conventional checks (`uv run ruff check .`, `uv run ruff format --check .`, `uv run mypy .`, `uv run pytest`; in `frontend/`: `npm run lint`, `npm run typecheck`, `npm run format:check`, `npm test`, `npm run e2e`) and the engineering checks:

| Command | Purpose | Severity |
|---|---|---|
| `bash quality/checks.sh signals` | Complexity, function and file size, cycles, docstrings, comparison with `/baseline` | Review signals; never fail |
| `CRITICAL_PATHS="<globs>" bash quality/checks.sh coverage` | Line, branch and changed-line coverage against `/baseline`; pass the paths of your critical code | Targets, warnings |
| `bash quality/checks.sh security` | Secrets, lock consistency, SCA, SBOM | Blocks: correct findings |
| `bash quality/checks.sh docs` | Broken local Markdown links | Warning |

Lint, types, declared import boundaries (if you declare them in `[tool.importlinter]`), secrets and high or critical vulnerabilities must be clean at delivery. Never suppress or reconfigure a check merely to pass; a justified inline exception names its reason.

## Delivery evidence (ENG-02, ENG-03)

Self-review the change: critical paths, contracts, boundaries, metric regressions, change size (~400 changed lines is a review warning, not a limit). Then write `DELIVERY.md` in the project root, concise and replaced each stage: scope and purpose; acceptance criteria linked to tests or other evidence (unverified items marked pending); commands run and results, including the check outputs above; change sets with purpose; diagnosis and before/after evidence for defects; decisions and their location; residual risks, assumptions and deviations. Do not score your own quality.
