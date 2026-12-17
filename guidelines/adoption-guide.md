# Adopting the Guidelines in a Real Project

**Author:** Roberto Camacho — original research, formulation, adaptation and consolidation.
**Version:** 1.0
**Status:** Approved by the author on 2026-12-15 as a suggested reference of GGE v1.0. **New in this version and not evaluated in PoC-002**, which used a new project prepared in a controlled environment. It is adaptable to the engineering framework of each organization, not a mandatory process. Its validation in real projects is pending.
**Scope:** how a team brings the [engineering guidelines](engineering-guidelines.md) and the [deterministic tooling guidelines](deterministic-tooling-guidelines.md) into an existing or new project and starts working with them. It covers software built by AI assistants and human developers.

## 1. Principles

1. **Start from the project as it is.** Adoption does not rewrite existing code to comply. Existing debt becomes a recorded baseline, and the rules apply to new and changed code. Refactoring follows RF-01–RF-05 when a change justifies it, never for compliance alone.
2. **Reuse before adding.** Map each rule to the tools, conventions and checks the project already has. Add a tool only when a rule is applicable and nothing existing covers it. Every added tool, dependency and script passes the setup security audit before it is frozen (Step 5): in PoC-002, a link checker added for DT-010 brought in 9 dependencies with advisories, and the checks script carried supply-chain findings.
3. **Warnings stay warnings.** Review signals inform judgment and do not block delivery. Only the blocking checks of ENG-06 block, and only where the project already enforces them or explicitly decides to.
4. **No new institutional controls.** No approval gates, mandatory tickets or governance processes are added.
5. **Decisions belong to people.** A named human owner approves applicability, exceptions and the frozen setup. The AI assistant may draft the inventory, the matrix and the configuration.
6. **Adoption is reversible.** The setup lives in instructions, configuration and a checks entry point. Product code does not depend on it, so removing it removes the adoption.

## 2. Roles

| Role | Responsibility |
|---|---|
| Adoption owner (human) | Decides scope, applicability and exceptions; approves the frozen setup; fills in or approves the iteration review (Step 7) |
| Implementers (AI assistants and developers) | Apply the guidelines to their changes; record accepted signals and exceptions (ENG-03) |
| Reviewer (human, optional) | Reviews deliveries as the project already does; the guidelines add no review step |

## 3. Procedure

The procedure corresponds to the S00 stage of PoC-002. In a real project it runs once per project or stack, and again only when the stack or the guideline version changes. PoC-002 estimated its cost at about USD 8.4–8.6 of AI consumption for a small stack (bounds 4.9–16.0). It is a one-time cost, not a per-change cost.

### Step 1 — Scope

- Name the repository, modules or services in scope, and the adoption owner.
- Define an **iteration**: the project's own cadence (sprint, milestone or release). The log is filled once per iteration.
- Agree on the length of the pilot, for example three iterations, before deciding whether to continue.

### Step 2 — Inventory of the current state

Record, briefly:
- the stack, languages and the versions in use;
- the existing linters, formatters, type checkers, test frameworks, coverage tools, dependency and secret scanners;
- where checks run: local, pre-commit, CI, and whether CI has network access;
- existing conventions and decisions: style guides, architecture decisions, error contracts, documentation rules;
- the organization's security policies and their precedence;
- the AI assistants in use and their instruction files.

### Step 3 — Applicability decision

Decide applicability rule by rule, in one table: the **adoption record**.

| Column | Content |
|---|---|
| Rule or check | Canonical ID (D-xx, ENG-xx, RF-xx, SEC-xx) or DT ID |
| v1.0 status | From section 0.5 or the DT table |
| Applicability | Applicable, not applicable (with a reason), or deferred |
| Mechanism | Existing tool and rule key, new tool, AI instruction, or tests |
| Severity | Expected severity, and the actual tool behavior |
| Where it runs | Local, CI, or both |
| Baseline | Current count for signals (Step 4), or "none" |
| Fallback and limits | What covers the rule when the tool cannot |

Rules for filling it in:
- **Normative rules** apply unless the record states why they do not apply.
- **Experimental rules** are guidance. Adopt them only when the owner chooses to, and mark them as experimental in the record.
- **Conflicts with existing project decisions:** record the conflict and resolve it before work starts. Keep the project decision or adopt the rule, and note which. Report the conflict in the first iteration review.
- **Security:** the organization's mandatory policies take precedence, and the guidelines supplement them. The status is set per rule, not for the whole section:
  - **Normative:** SEC-03 (verification moments), SEC-06 (exceptions and conformance claims) and the checks DT-035, DT-036, DT-037, DT-038 and DT-040.
  - **Experimental:** SEC-01 (tier), SEC-02 (applicable requirements), SEC-04 (critical zones), SEC-05 (precedence of sources) and the checks DT-039, DT-041 and DT-042. They are guidance, and the owner decides whether to adopt them.
  - An experimental status says that PoC-002 did not give enough evidence to make the rule normative. It does not mean that the project can leave a security risk unattended.

  Record the application of this section in the product's own security profile (below).

The PoC-002 coverage matrix, linked in the evidence table of the README, is a worked example for every DT ID.

#### Security profile of the product

The guidelines do not include a `security-profile.md`, because its content depends on the product. If the project adopts Security §5–§7 (SEC-01, SEC-02 and SEC-04, experimental), it writes its own, concisely and in the place and with the name it prefers:

| Section | Content | Rule |
|---|---|---|
| Classification | F1–F4, each with its value and evidence; resulting tier; product stage; applicable ASVS level | §5.1–§5.3 |
| Obligations | Legal, contractual and organizational norms that apply, with their source; data classes | §5.3, §6.3 |
| Capabilities | Capabilities present and the ASVS sections they activate; the absent ones | §6.2 |
| Applicable requirements | Versioned requirement ID, status (Applies, N/A, Delegated, Own) and its verification or justification | §6.3 |
| Critical zones | Zones present, elevated requirements and minimum evidence | §7 |
| Uncertainty and limits | What could not be determined, exceptions (§9) and the events that force a reclassification | §5.3, §9 |

State the ASVS version and that the profile is not a conformance claim (§10). Update it when a reclassification event of §5.3 occurs. The [PoC-002 profile](../research/poc-002/experimental-setup/treatments/v3/setup/asvs-applicability.md) is a worked example for a local, single-tenant application with synthetic data and no authentication (Basic tier). **Do not copy its classification or its N/A decisions:** they hold only for that case.

### Step 4 — Baseline of existing debt

- Run the signal checks once over the whole scope: complexity, size, docstrings, coverage, dependency vulnerabilities and suppressions without a reason. Record the counts and the date in the adoption record.
- Existing findings are the **baseline, not defects of the adoption**. They are not fixed for compliance. They are fixed when a change touches the code and the rules call for it.
- Scope the signals to new and changed code during normal work. DT-003 compares a change against the baseline, and DT-011–DT-014 measure coverage of changed lines. This keeps the noise of legacy code out of each delivery.
- High or critical vulnerabilities found at baseline follow the project's existing vulnerability policy (ENG-06, SEC-06).

### Step 5 — Operational setup

1. **Instruction file for each AI assistant** (for example `AGENTS.md` or `CLAUDE.md`):
   - keep it short;
   - point to the applicable rules and to the adoption record instead of copying the documents into it;
   - state the checks entry point and the persistent record location.

   In PoC-002, this card and full-document reads accounted for a large part of the extra consumption.
   If the project keeps its own copy of the guidelines (for example in `governance/`), copy together the README, the two guidelines documents and this guide, and keep their names. They link only to each other and to web addresses, so no relative link breaks in the copy. The evidence links need access to the research repository; the guidelines can be applied without it.
2. **One checks entry point,** for example `checks.sh` or a task-runner target. It wraps the existing tools, separates signals (report only) from blocking checks, and includes the check for suppressions without a reason (ENG-06).
3. **Persistent record** (ENG-03): a decisions file or a README section where accepted signals, justified exceptions and significant decisions accumulate across deliveries.
4. **Validation:** for each configured check, show one case that triggers it and one clean case where feasible, and record the result.

   For critical coverage (DT-013), one file is not enough: the PoC-002 setup passed that test and still measured only the last path of a list. Use a trigger case with:
   - several critical files, from each language in scope, declared with explicit paths and with wildcards;
   - different coverage levels, with at least one file below 90% that is not the last in the list;
   - a critical file without measurable changed lines.

   It passes if the report lists **every** file in the scope with its figure, flags the ones below the target, declares those that cannot be measured, and gives the same result when the paths are reordered. A [worked validation with a reference measurement script](../research/poc-002/validation/dt-013-critical-coverage/README.md) is available in the research repository.
5. **Security audit of the setup itself, with network access,** before freezing:
   - dependency audit (DT-036) of everything the setup adds: tools, their dependencies and lockfiles;
   - static analysis (DT-038) of the scripts and configuration the setup adds, such as the checks entry point and installation scripts;
   - prefer commands that cannot install or build packages implicitly: the project's locally installed binaries (for example `node_modules/.bin`) instead of `npx`, which can download a package, and flags that rule out builds, such as `uv run --no-build`;
   - correct each finding, or record it with a reason in the adoption record.

   Offline environments report `NOT RUN`, never clean. In PoC-002, a third-party analysis found 6 supply-chain findings in the frozen checks script of the setup (report 13).
6. **Freeze:**
   - record the guideline version (`1.0`) and an identifier of the setup, such as a commit or a hash of the instruction and configuration files;
   - the owner approves;
   - later changes to the setup are recorded as a new setup version.

### Step 6 — Start working

For each change, follow the workflow of section 0.4:
- inspect the code and requirements;
- design proportionately;
- implement;
- verify in the two testing stages (D-05);
- run the checks entry point before delivery;
- deliver concise evidence (ENG-03).

Routine changes need no lengthy reports (section 0.3).

### Step 7 — Review the guidelines after each iteration

Close each iteration with a short review of the guidelines, not of the project, the team or the deliveries. Use evidence the project already produces:
- note only the rules with something to report, with their observed impact: positive, neutral, negative or unknown;
- say whether the cause was the text of the rule, the tool or configuration chosen in the setup, or the context;
- decide whether any rule merits revision. A rule that causes harm may be set aside with a recorded reason (section 0.1).

The review never blocks or delays a delivery, and missing data counts as "not recorded", never as negative.

## 4. Adoption checklist

- [ ] Scope, owner and iteration cadence defined
- [ ] Inventory of the current state recorded
- [ ] Adoption record: every canonical rule and DT ID has an applicability decision; conflicts resolved
- [ ] Baseline of existing debt recorded with date
- [ ] Instruction files, checks entry point and persistent record in place
- [ ] Security profile of the product written, if the project adopts Security §5–§7
- [ ] Trigger and clean cases validated, including critical coverage with several files; setup security audit (dependencies and scripts) done with network access, findings corrected or recorded
- [ ] Guideline version and setup identifier recorded; owner approval
- [ ] First iteration review scheduled

## 5. Consumption reference

PoC-002 measured the 0.3 bundle against conventional AI-assisted engineering. These factors are references, not limits:
- tokens ×1.48–×3.74;
- estimated cost ×1.39–×2.53;
- time ×1.28–×2.59.

To compare against them, the project records its own consumption per iteration where the tools expose it. The first iterations under the guidelines, or earlier comparable work, serve as its reference.
