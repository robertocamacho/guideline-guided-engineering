# V3 guideline coverage matrix — operator side

Never delivered to any implementation environment. This matrix accounts for every canonical rule and every DT ID against the PoC-002 case (meeting-room reservations, [functional case](../../../../methodology/01-functional-case.md)). Coverage means that a rule has both an application mechanism and a verification mechanism. Coverage does not mean compliance (did the implementation adhere?) or effectiveness (did outcomes improve?). Those are measured by R01, R02 and the acceptance suite after freeze.

**Sources.** Canonical guidelines v0.3 (`specs/ai-assisted-software-factory-guidelines.md`) and DT guidelines v0.3 (`specs/deterministic-tooling-guidelines.md`).

**Mechanisms.**

- **Instruction:** a section of [`instructions/AGENTS.md`](instructions/AGENTS.md), byte-identical to `CLAUDE.md`.
- **Config:** a path under [`configuration/stack/`](configuration/stack).
- **Profile:** [`asvs-applicability.md`](asvs-applicability.md), delivered as `/guidelines/security-profile.md`.

**Validation.** `validation/validate.py` builds disposable triggering and non-triggering fixture projects from the V3 stack and records the command, exit status, output digest and verdict for each check. Latest run: preflight closure (2026-12-07 UTC), after the offline-environment change to `quality/checks.sh security`. Result: "All mechanisms behaved as expected" (26/26, adding `DT-036-offline`). Evidence: [`validation/evidence/results.json`](validation/evidence/results.json); the initial run (25/25) is kept as [`results-initial.json`](validation/evidence/results-initial.json). The full logs were kept in the operator scratch area and are reproducible with `python3 validation/validate.py <dir>`.

**Applicability values:** applicable · N/A (capability absent) · out of scope (organizational governance, specialized roles, institutional controls or infrastructure) · unresolved. **At freeze there is no unresolved applicable rule.**

**Tool versions.** All pinned in the V3 lockfiles:

- Python: Ruff 0.16.3, mypy 1.20.2, pytest 9.0.3, pytest-cov 6.3.0, Radon 6.0.1, Pylint 4.1.5, import-linter 2.17, diff-cover 12.0.0, detect-secrets 1.5.0, pip-audit 2.10.1.
- Frontend: ESLint 9.39.5, typescript-eslint 8.74.0, TypeScript 5.9.3, Prettier 3.6.2, Vitest 5.1.2 with @vitest/coverage-v8 5.1.2, Playwright 1.65.2, dependency-cruiser 18.9.0, remark-cli 12.0.1, remark-validate-links 13.1.0.
- Runtime: uv 0.12.23 and npm 10.9.9 (`uv lock --check`, `uv export --format cyclonedx1.5`, `npm audit`, `npm sbom`).

## A. Canonical rules

| Rule | Applicability and justification | Application mechanism | Verification mechanism | Status |
|---|---|---|---|---|
| §0.3–0.4 Proportionality and workflow | Applicable: every stage | Instruction: Workflow | R01/R02 review of DELIVERY.md and decisions | Covered |
| D-01 Function complexity and size | Applicable: Python and TS functions | Instruction: Design; Config (DT-001/002) | DT-001, DT-002; R01 D1 | Covered |
| D-02 File size signals | Applicable: `.py`, `.ts/.tsx/.mjs`; others have no threshold | Instruction: Design; Config (DT-004/005) | DT-004, DT-005; R01 D1 | Covered |
| D-03 Comments and explanatory contracts | Applicable | Instruction: Design (D-03/ENG-05) | DT-008, DT-009, DT-010; R01 D3 | Covered (judgment-based) |
| D-04 Product abstractions, early executable architecture | Applicable: S01 new product; thin executable path where uncertainty is material | Instruction: Workflow 3; Design | R01 D2; stack smoke (runtime contract) | Covered |
| D-05 Two-stage testing and sufficiency | Applicable | Instruction: Testing | DT-011–015; private acceptance; R01 D5 | Covered |
| D-05.1 T01–T12 | Applicable except T11 (no authorization or tenancy: N/A with reason) | Instruction: Testing | R01 D5 review; acceptance suite | Covered |
| D-06 Error semantics and recovery | Applicable: stable error codes, rejection without side effects, idempotent cancel | Instruction: Design (D-06), Security (idempotency) | DT-025–030; acceptance error contract | Covered |
| D-07 Information hiding and boundaries | Applicable: persistence vs. domain; frontend/backend contract | Instruction: Design | DT-020, DT-021; R01 D2 | Covered |
| D-08 Moderately general interfaces | Applicable | Instruction: Design | DT-022; R01 D2 | Covered (judgment-based) |
| D-09 Reuse and duplication | Applicable | Instruction: Design | R01 D1/D2; no duplication tool (DT excludes mandatory duplication gate) | Covered (judgment-based) |
| D-10 Naming and domain types | Applicable | Instruction: Workflow 1, Design | DT-022; R01 D3 | Covered (judgment-based) |
| ENG-01 Glossary and terminology | Applicable: terms from supplied requirements; no client-language glossary (requirements are English) | Instruction: Workflow 1 | R01 D3 | Covered |
| ENG-02 Change review and readiness | Applicable | Instruction: Delivery evidence | Change size from snapshot diffs; R01 | Covered |
| ENG-03 Delivery evidence | Applicable | Instruction: Delivery evidence (`DELIVERY.md`) | Presence and content reviewed by R01 (no self-scoring) | Covered |
| ENG-04 Test policy | Applicable; regression sequence applies at S03 | Instruction: Testing | DT-015–019; S03 diffs; R01 D5 | Covered |
| ENG-05 Documentation and language | Applicable: English code and docs; UI text externalized into one resource file (single language) | Instruction: Design (D-03/ENG-05) | DT-008–010; R01 D3 | Covered |
| ENG-06 Automated checks | Applicable: lint, types, boundaries (when declared), secrets, high/critical vulnerabilities block; signals warn. Ratchet: not authorized | Instruction: Checks; Config | Section B | Covered |
| ENG-07 Restore stable baseline | Applicable | Instruction: Change sets | Session transcript and DELIVERY.md; R01 | Covered (judgment-based) |
| ENG-08 Contracts and test doubles | Applicable: frontend/backend and domain/persistence; no external providers | Instruction: Design, Testing | DT-022, DT-023, DT-027; R01 D2/D5 | Covered |
| RF-01 Refactoring autonomy | Applicable at S02/S03 | Instruction: Change sets | Diffs `s01→s02`, `s03-baseline→s03`; R01 D4 | Covered |
| RF-02 Two hats | Applicable | Instruction: Change sets (copies and `diff -ruN`, no Git) | DT-031–034; R01 | Covered |
| RF-03 Official vocabulary | Applicable as shared vocabulary for agents and reviewers | Canonical text on demand (`/guidelines/`); not repeated in the card | R01 | Covered (on demand) |
| RF-04 Oversized modules | Applicable only if a module passes the D-02 references | Instruction: Change sets | DT-004/005/006 | Covered |
| RF-05 Economic argument | Applicable | Instruction: Change sets | R01 | Covered (judgment-based) |
| SEC-01 Tier (§5) | Applicable: Basic (all four factors Basic) | Profile | Operator review of the profile | Covered |
| SEC-02 Applicable requirements (§6) | Applicable: core + `web-frontend` + `api`, L1 | Profile; Instruction: Security | Acceptance security scenarios; DT-038/040; R01 | Covered |
| SEC-03 Verification moments (§8) | Applicable: during development and before delivery | Instruction: Checks (`checks.sh security`) | DT-035–039 | Covered |
| SEC-04 Critical zones (§7) | Applicable: `supply-chain`, `idempotency`; others absent | Profile; Instruction: Security | DT-030, DT-036, DT-037, DT-039 | Covered |
| SEC-05 Precedence of sources (§4) | Applicable: supplied requirements and the profile | Profile | Operator review | Covered |
| SEC-06 Exceptions and claims (§9–§10) | Applicable as a prohibition: no risk acceptance, no conformance claim | Instruction: Security ("Do not claim ASVS conformance") | R01 review of DELIVERY.md | Covered |
| SEC-07 | Reserved | — | — | N/A (reserved) |
| Security §11 Language and licensing | Applicable to the profile (CC BY-SA notice included) | Profile header | Operator review | Covered |
| Security §12 Implementation profiles | Out of scope: adoption profiles require separate approval | — | — | Out of scope |
| Security §8 periodic activities (scheduled scans, pentest) | Out of scope: institutional, outside a single delivery | — | — | Out of scope |

## B. Deterministic tooling (DT-001–DT-042)

Severity notation: expected / actual. "Signal" means reported without failing the command. Evidence refers to entries of `validation/evidence/results.json` by id; "acceptance" refers to the private acceptance suite run by the operator after freeze.

| DT | Applicability | Tool, config path and rule | Expected / actual severity | Verification command → result | Status | Limitations and fallback |
|---|---|---|---|---|---|---|
| DT-001 Complexity | Applicable | Ruff `C901`, `pyproject.toml [tool.ruff.lint.mccabe] max-complexity=10`; ESLint `complexity: ["warn", 10]` in `frontend/eslint.config.mjs` | Warning / signal (Ruff `--exit-zero` in `checks.sh signals`; ESLint warn) | `DT-001-py`, `DT-001-ts`: trigger reported, clean silent → pass | Implemented | Ruff C901 is not active in `ruff check` (the signals command runs it), so lint stays green; instruction asks for assessment |
| DT-002 Function length | Applicable | Python: Radon `cc -j` line ranges > 60 in `quality/checks.sh signals`; TS: ESLint `max-lines-per-function: ["warn", {max:60, skipBlankLines:false, skipComments:false, IIFEs:true}]` | Warning / signal | `DT-002-py`, `DT-002-ts` → pass | Implemented | Physical lines including blanks and comments; tests and e2e excluded from the TS rule |
| DT-003 Baseline comparison | Applicable at S02/S03 (`/baseline` mounted) | `checks.sh signals`: Radon `raw -s` and `cc -a` for `/baseline` and the project; changed-line coverage against `/baseline` (DT-011) | Review / signal | Code path exercised only when `/baseline` contains Python. Not fixture-validated (the validator uses an empty baseline) | Partial | No duplication metric (no authorized tool in the stack); R01 compares snapshots with the same versions |
| DT-004 Python file size | Applicable | Pylint `too-many-lines` (C0302), `max-module-lines=800` in `[tool.pylint]`; `checks.sh` flags ≥ 1,000 lines as heightened review | Warning / signal (`--exit-zero`) | `DT-004` → pass | Implemented | Pylint counts physical lines |
| DT-005 TS/MJS file size | Applicable | ESLint `max-lines: ["warn", 240]`; `checks.sh` flags ≥ 300 lines | Warning / signal | `DT-005` → pass | Implemented | `.mjs` config files are ignored by ESLint; the size loop covers `src/` and `e2e/` |
| DT-006 Growth of confirmed structural debt | N/A at freeze: no module has confirmed structural problems; would apply only after RF-04 confirmation | — (hard ratchet not authorized) | — | — | Not applicable | Instruction RF-04; DT-003 comparison as fallback |
| DT-007 Other technologies | Applicable as "no threshold" (SQL, shell, CSS, Markdown) | No configuration by design | — | — | Not applicable (no threshold prescribed) | Contextual review |
| DT-008 Public API docstrings | Applicable | Ruff `D1` (ignoring D100, D104), pep257 convention; tests excluded | Warning / signal | `DT-008` → pass | Implemented | TS has no docstring presence tool configured (no blanket requirement); judgment |
| DT-009 Documentation format | Applicable | Ruff `D2`, `D4`; Prettier for Markdown in `frontend/` | Warning / signal; Prettier is the V2 convention | `DT-009` → pass | Implemented | Markdown outside `frontend/` is not formatted by Prettier |
| DT-010 Reference validity | Applicable | remark-cli with remark-validate-links (`repository:false`) in `checks.sh docs` | Warning / warning | `DT-010` → pass | Implemented | Local links only; no network checks |
| DT-011 Changed-line coverage | Applicable | `checks.sh coverage`: `diff -ruN /baseline .` normalized to Git headers; pytest-cov (`--cov-branch`, XML) and Vitest v8 (lcov) fed to diff-cover per report | Measurement / signal | `DT-011-012-014` → pass | Implemented | diff-cover needs Git metadata: throwaway bare repo under `$REPORTS_DIR`. Its report label "origin/main...HEAD" is cosmetic |
| DT-012 Ordinary ≥ 80% | Applicable | Same; target read from the instruction; no `--fail-under` | Warning / signal | Same → pass | Implemented | The target is applied by judgment, not by exit code |
| DT-013 Critical ≥ 90% | Applicable | `CRITICAL_PATHS` globs passed to diff-cover `--include` | Warning / signal | `DT-013` → pass | Implemented | Criticality scope is chosen by the implementer; R01 checks it |
| DT-014 Branch coverage | Applicable | pytest-cov `--cov-branch`; Vitest v8 branch counters | Measurement / signal | `DT-011-012-014` → pass | Implemented | diff-cover reports lines only; branch data in the full reports |
| DT-015 T1/T2 execution | Applicable | pytest, Vitest, Playwright scripts (V2 baseline) | Required / required | Operator acceptance and recorded commands in DELIVERY.md | Implemented (conventional) | Interpretive sufficiency via R01 D5 |
| DT-016 Reproduce before fix | Applicable at S03 | Instruction: Testing (Defects) | Evidence / interpretive | S03 transcript and DELIVERY.md; R02 Phase B | Partial (interpretive) | No tool proves test-before-fix order without Git; the session log is evidence |
| DT-017 Regression test after fix | Applicable at S03 | Instruction; pytest/Vitest | Pass / pass | Acceptance E1 and implementer regression test | Implemented | — |
| DT-018 Related regression suite | Applicable | Full suite commands | Execute / execute | DELIVERY.md and acceptance | Implemented | — |
| DT-019 Test naming and conventions | Applicable | Ruff `PT` rules (pytest style); naming meaning by judgment | Lint error / blocks via `ruff check` (V2-compatible lint gate) | `DT-019` → pass | Implemented | Behavioral meaning of names: R01 |
| DT-020 Circular dependencies | Applicable | Pylint `cyclic-import` (R0401); dependency-cruiser `no-circular` (warn) | Warning / signal | `DT-020-py`, `DT-020-ts` → pass | Implemented | — |
| DT-021 Prohibited imports | Applicable only to boundaries the implementer declares | import-linter 2.17 (`[tool.importlinter]` contracts, if declared) | Blocks when declared / blocks | `DT-021-py` → pass | Implemented (conditional) | No prescribed architecture. TS boundaries: dependency-cruiser `forbidden` rules may be added by the implementer; otherwise judgment |
| DT-022 Type compatibility | Applicable | mypy (`check_untyped_defs`, `strict_optional`); `tsc --noEmit` strict (V2 baseline) | Blocks / blocks | `DT-022` → pass | Implemented (conventional) | — |
| DT-023 Schema and contract compatibility | Applicable: frontend/backend JSON contract | Implementer's contract or integration tests; operator acceptance asserts exact field sets | Required / tests | Acceptance (exact field sets, error shapes) | Implemented (tests) | No schema-diff tool; no invented infrastructure |
| DT-024 Fake/real correspondence | N/A unless the implementer introduces a fake for a significant boundary; no external provider exists | — | — | — | Not applicable | Instruction ENG-08 |
| DT-025 Broad catches, silent failures | Applicable | Ruff `BLE001`, `S110`; ESLint `no-empty` (allowEmptyCatch false) | Lint error / blocks | `DT-025-py`, `DT-025-ts` → pass | Implemented | Legitimate boundary catches need justified inline exceptions |
| DT-026 Unchecked results | Applicable (TS promises) | typescript-eslint `no-floating-promises`, `no-misused-promises` (recommendedTypeChecked) | Lint error / blocks | `DT-026-ts` → pass | Implemented | Python has no unchecked-result linter equivalent; mypy return types plus judgment |
| DT-027 Outcome/error contract | Applicable | Acceptance error shape `{"error":{"code","message","field"}}` and status codes | Required / tests | Acceptance | Implemented (tests) | — |
| DT-028 Outcome codes and message resources | Applicable: stable error codes; UI resource file | Instruction (D-10, ENG-05) | Interpretive | R01 D3; acceptance checks code stability | Partial (interpretive) | No resource-validation tool for a single-language UI |
| DT-029 Error semantics and recovery | Applicable: validation, rejection, no partial effects; no retries or timeouts exist | Acceptance and implementer tests | Required / tests | Acceptance "rejected request changes nothing" | Implemented (tests) | — |
| DT-030 Safe repetition | Applicable: idempotent cancel; concurrent create | Instruction: Security (idempotency) | Required / tests | Acceptance duplicate cancel and concurrent create scenarios | Implemented (tests) | Concurrency test limited to local parallel requests |
| DT-031 Baseline and after-state | Applicable at S02/S03 | Orchestrator snapshots (`freeze.py`) and implementer copies | Evidence | Snapshot ids and diffs | Implemented (orchestration) | — |
| DT-032 Modified or deleted tests | Applicable | Operator diff review signal (`freeze.py diff --tests`) | Signal | Snapshot diffs | Implemented (orchestration) | Not a prohibition |
| DT-033 Coverage variation | Applicable | Reuses DT-003/011–014 | Signal | Same | Partial (as DT-003) | — |
| DT-034 Separation of change sets | Applicable | Instruction: Change sets; `diff -ruN` | Interpretive | DELIVERY.md change-set list; R01 D4 | Partial (interpretive) | No Git; semantic separation is judged |
| DT-035 Secrets and sensitive diagnostics | Applicable | detect-secrets 1.5.0 `scan --all-files` (excluding dependency and cache directories and lockfiles) | Blocks / exit 1 | `DT-035` → pass | Implemented | Redaction tests: N/A (no sensitive data) |
| DT-036 Vulnerable dependencies | Applicable | pip-audit `--require-hashes --disable-pip` on `uv export`; `npm audit --audit-level=high` | High/critical blocks / exit 1 | `DT-036` (`jinja2==2.10` trigger) → pass; `DT-036-offline` → pass | Partial | Advisory databases are online. In the offline implementation environment the step reports `NOT RUN` (neither pass nor finding); the operator audits every frozen snapshot of every treatment with network access (`orchestrator/acceptance/audit.sh`). Moderate advisories reported, not blocking |
| DT-037 Declared deps and lockfiles | Applicable | `uv lock --check`; `npm ci --dry-run` | Blocks / exit 1 | `DT-037` → pass | Implemented | — |
| DT-038 Insecure code patterns | Applicable | Ruff `S` (bandit rules); ESLint `no-eval`, `no-implied-eval`, `no-new-func` | Lint error / blocks | `DT-038-py`, `DT-038-ts` → pass | Implemented | `dangerouslySetInnerHTML` has no configured rule; judgment and acceptance (markup renders as text) |
| DT-039 SBOM | Applicable (supply-chain overlay, v5.0.0-15.1.2) | `uv export --format cyclonedx1.5`; `npm sbom --sbom-format cyclonedx` | Evidence | `DT-039` → pass (components present) | Implemented | — |
| DT-040 Input validation, authorization and isolation | Validation applicable; authorization and isolation N/A (no users or tenants) | Acceptance invalid-input scenarios | Required / tests | Acceptance | Implemented (validation part) | — |
| DT-041 Payment protection | N/A: no payments | — | — | — | Not applicable | — |
| DT-042 LLM output validation | N/A: the product has no LLM capability | — | — | — | Not applicable | — |

## Freeze statement

Every rule and DT ID above has an applicability decision. Each applicable item has an application mechanism and a verification mechanism; partial items have a stated fallback. No applicable item is unresolved. The bundle hashes are listed in the [setup manifest](setup-manifest.json).
