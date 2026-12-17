# AI-Assisted Software Factory Guidelines

**Version:** 1.0 (derived from 0.3)
**Author:** Roberto Camacho — original research, formulation, adaptation and consolidation of these guidelines.
**Status:** Approved by the author on 2026-12-15 as the first reference version of GGE. The approval does not authorize production adoption, which each organization decides separately. Initial use in real projects must be controlled. Rule status per section 0.5, from the PoC-002 guideline classification ([report 11](../research/poc-002/reports/en/11-guideline-classification-promotion.md)).
**Scope:** software development and maintenance by AI assistants and human developers
**Reference technologies:** Python, TypeScript/JavaScript, SQL, infrastructure as code, YAML, shell scripts, CSS, and Markdown. Language-specific practices must be evaluated in their relevant environment.

## 0. Application, interpretation, and attribution

### 0.1 Normative vocabulary

- **Must:** required behavior when applying this guideline.
- **Must assess:** examine the issue and make a contextual judgment; not necessarily create a new artifact.
- **Should:** preferred behavior; justify departures proportionately.
- **May:** an optional solution justified by the particular problem.
- **Must not:** prohibited unless an exception is explicitly permitted.
- **Exception:** state the reason, alternatives, and consequences without manufacturing a justification merely to satisfy a metric.
- **Not applicable:** explain briefly when material; do not create paperwork for every trivial function.

Apply these instructions to the actual task, inspected repository, accepted requirements, contracts, and available architectural decisions. Never invent existing code or business rules. Examples are synthetic illustrations, not product requirements.

### 0.2 Intellectual attribution

These guidelines are original formulations by Roberto Camacho informed by external software-engineering foundations. John Ousterhout, Robert C. Martin and other cited authors provide technical foundations, not endorsement or authorship of the specific rules, thresholds and test taxonomy in this document.

### 0.3 Proportionality and decision ownership

> **v1.0 status: Normative (adjustment pending validation).** Sections 0.3–0.4 remain normative. PoC-002 showed partial compliance: V3 applied full scenario analysis, coverage and checks in a low-complexity case. Proposed adjustment, pending validation: a light proportional profile. See PoC-002 report 11.

For a routine change, apply the relevant guidelines without lengthy reports. For a significant design choice, contrast genuinely different alternatives and assess complexity, coupling, contracts, and human maintainability. Reassess consequential architectural, functional or recovery-policy changes autonomously. Choose a justified alternative within the authorized contract and restrictions; report unresolved limitations or proposed out-of-scope changes at delivery without silently altering requirements. Risk classifications do not by themselves authorize automated approval gates.

### 0.4 Development workflow

1. Inspect the relevant requirements, starting code, domain concepts, architecture, and existing decisions.
2. Identify responsibilities, likely change points, interfaces, and observable acceptance scenarios.
3. Compare meaningful alternatives where design impact warrants it; respect the authorized task boundaries and retain human authority over final acceptance.
4. Implement using applicable guidelines across the relevant domains; do not optimize for metrics alone.
5. Verify behavior in the two testing stages defined in D-05, including integration or end-to-end evidence when needed.
6. Report relevant results, assumptions, exceptions, residual risks, and costs without equating compliance with demonstrated effectiveness.

### 0.5 Rule status in this version

This version keeps the text of version 0.3 except where a status note or a correction says otherwise. Status comes from the PoC-002 classification (report 11, linked in the evidence table of the README):

| Status | Meaning | Source class |
|---|---|---|
| **Normative** | Apply as written. Rules without a status note have this status | P |
| **Normative (corrected)** | Apply as written; the text includes a correction made for this version | P-C |
| **Normative (adjustment pending validation)** | Apply as written; an adjustment is proposed for a later version and its validation is pending | P-A |
| **Experimental (non-normative)** | Guidance only; PoC-002 did not exercise it or gave no usable evidence. Its re-evaluation is pending | R, N/A |

**Pending validations.** "Pending" identifies an open line. It does not schedule the validation or commit to carrying it out, and the rule keeps its current status until a later version decides otherwise. Where the text of a rule says "candidate" (for example, the coverage targets), it marks a proposal of the author that has not been validated individually; it does not refer to the approval of this version.

PoC-002 evidence is bundle-level: it does not isolate the effect of individual rules. Consumption is reported as a reference factor versus conventional AI-assisted engineering, not as a condition: tokens ×1.48–×3.74, estimated cost ×1.39–×2.53, time ×1.28–×2.59 in PoC-002.

**Adoption and review in a real project.** The [adoption guide](adoption-guide.md) describes how to bring this document and the deterministic tooling guidelines into an existing or new project. It also describes a short review after each iteration: the observed impact of the rules and whether any of them merits revision, without penalizing the project. The guide is a suggested reference, new in this version and not evaluated in PoC-002.

---



**Common application.** Choose the simplest sufficient solution without weakening requirements, security, contracts or essential tests. Compare two genuinely viable alternatives for significant local, structural or architectural decisions when a choice exists; do not manufacture alternatives. Record significant rationale and consequences under ENG-05. Use identifiable states and diffs, not mandatory Git or CI/CD. The same implementer analyzes, designs, implements, verifies and corrects within authorization. Distinguish deterministic, interpretive and hybrid verification from independent evaluation. MUST and MUST NOT are obligations and prohibitions; MUST ASSESS requires judgment; SHOULD is preferred; MAY is optional. Review thresholds trigger assessment, targets admit permitted exceptions. No new institutional controls. 

## 1. Software design

### D-01 — Function complexity and size

**Decision.** Design cohesive functions around domain responsibilities. Use metrics as review signals, not automatic fragmentation rules. Cyclomatic complexity 10 and function length 60 lines are **review thresholds**, not universal hard limits.

**Problem.** Splitting a function to satisfy a numeric target can introduce shallow helpers, cross-file navigation, leaked internal state, and higher change cost.

**Operational rules**

1. Group related behavior by coherent responsibilities and meaningful domain concepts. Do not extract helpers solely to reduce line count or a complexity score.
2. If **cyclomatic complexity >10**, assess responsibility, alternative decompositions, and coupling. Improve the design where beneficial; otherwise explain why the cohesive function remains.
3. If **function length >60 lines**, review readability, cohesion, scope, and local complexity. Do not split mechanically.
4. For initial development and functional evolution, size and complexity may increase when required by the behavior. Assess significant increases and distinguish inherent problem complexity from accidental implementation complexity; justify material increases. For pure refactoring, preserve observable behavior and demonstrate a quantitative or qualitative internal-quality improvement without unjustified degradation in other dimensions (RF-03). Never fragment code, add unnecessary abstractions or manipulate tests solely to improve metrics. Hard limits and ratchets require explicit authorization and defined scope.
5. Distinguish cyclomatic complexity, cognitive complexity, and physical lines. Record tool and counting conventions when measurements are compared.
6. Preserve behavior and contracts when extracting functionality.

**Specification by example — fictional shipping calculation (Python)**

```python
def shipping_total(order: Order, pricing: ShippingPricing) -> Decimal:
    gross = pricing.base_fee + calculate_surcharges(order, pricing)
    discount = calculate_shipping_discounts(order, pricing, gross)
    return max(Decimal("0"), gross - discount)

# Weight-related rules can remain inside calculate_surcharges
# until independent complexity or change pressure justifies extraction.
```

A cohesive 75-line transformation can be preferable to eight tightly coupled 10-line wrappers. However, a long function combining unrelated policies should be separated even if its measured complexity is low.

**Scope and exceptions.** Cohesive algorithms, straightforward sequential transformations, and extraction that would leak internal state may justify exceeding a threshold. Generated files are not evaluated as if manually designed modules.

**Verification.** Measure complexity and length consistently; review cohesion, coupling and exceptions; run applicable regression checks.

**Effectiveness evaluation.** Independent navigation, modification effort and regressions; smaller size alone is not improvement.

**Foundational context.** Ousterhout's deep/shallow module discussion and Martin's preference for small functions motivate competing considerations; these thresholds and trade-offs are original formulations.


### D-02 — File organization and technology-specific size signals

**Problem.** Incorrect application of this design concern can increase accidental complexity, defects or change effort; assess the actual responsibilities and constraints.

**Decision.** Use technology-specific file-size references as preventive review triggers, not as claims about language limits or universal design quality.

| Files | Tool reference | Preventive review above 80% | 100% reference |
|---|---|---:|---:|
| Python `.py` | Pylint `max-module-lines` default: 1,000 | >800 lines | 1,000 |
| TypeScript `.ts`, `.tsx`; JavaScript `.mjs` | ESLint `max-lines` default: 300 (configure relevant tooling for TS) | >240 lines | 300 |
| `.astro`, SQL, HCL, YAML, Bash, CSS, Markdown/MDX | No general threshold prescribed | — | — |

**Operational rules**

1. Below the preventive trigger, organize for cohesion and responsibility; there is no additional size-based review requirement.
2. Above **80%**, assess mixed responsibilities, leaked implementation details, coupling, and the practical cost of navigating or changing the file.
3. At the **100% reference**, reassess the design and alternatives for decomposition with heightened attention. Assess cohesion, responsibilities, information hiding, coupling, navigation, modification effort, separable flows and the cost/risk of splitting. Retain cohesive files with a reasoned explanation when decomposition would worsen the design. Size alone does not establish structural debt; RF-04 governs confirmed structural problems and their non-growth reference.
4. Do not automatically refactor legacy modules already above a reference when performing an unrelated change.
5. Do not apply Python or ESLint thresholds to SQL, infrastructure code, shell, stylesheets, or documentation by analogy.
6. Evaluate generated code, migrations, tests, fixtures, and special-format files separately.
7. Record whether tools count physical lines, comments, or blanks; ensure comparable measurement. **The 80% preventive trigger is a candidate threshold, not an automatic default warning in the cited tools.**

**Specification by example.** A fictional `invoicing.py` containing 840 lines triggers responsibility review. A cohesive 1,040-line module may be retained with a documented explanation if splitting it would expose internal knowledge. A 900-line infrastructure file instead requires a resource/module-specific assessment, not the Python threshold.

**Scope.** File length is a maintainability signal, not a proxy for compilation speed, runtime performance, or bundle size; measure those properties directly when relevant.

**Verification.** Measure file-size distribution by technology; inspect cohesion, coupling, navigability and exceptions.

**Effectiveness evaluation.** Independent navigation, cohesion and change effort.

**Foundational context.** Pylint C0302 and ESLint `max-lines` provide tool references. The preventive percentages and discretionary handling are original formulations.


### D-04 — Product-oriented abstractions and early executable architecture

**Problem.** Incorrect application of this design concern can increase accidental complexity, defects or change effort; assess the actual responsibilities and constraints.

**Decision.** Derive significant boundaries from real product capabilities, responsibilities, canonical domain concepts, and components expected to change. Validate material architectural uncertainty early with executable evidence, using a representative vertical slice or focused validation where appropriate. Ensure reproducible build, execution and verification according to software nature. Distinguish conceptual boundaries from technology choices.

### Abstraction rules

1. Before introducing a significant abstraction, inspect real requirements, domain model, MVP scope, existing architecture decisions, and code.
2. Identify meaningful change-sensitive decisions, such as persistence, identity, external providers, and search; define contracts in product/domain terms.
3. Avoid layers, classes, or interfaces without an identified responsibility, isolation benefit, or evolutionary need. Do not anticipate universal frameworks without evidence.
4. A capability such as `SearchService` does not imply permanent use of a particular search engine or SDK.
5. Compare two viable alternatives for material design choices when a genuine choice exists. Persist significant decisions in the appropriate README decision section under ENG-05; a local rationale may be recorded in situ. Do not require a formal decision record for every function.
6. State the organizing criterion for a multi-module solution: responsibility, information hidden, and reasons to change. Product capabilities are a useful candidate, not a universal directory layout; technical layers within a capability require an identified benefit. Evaluate navigation and change localization, not file count.

### Early executable v0 — candidate design practice

1. Build a representative vertical path through the important integration boundaries.
2. Use the simplest authorized reproducible environment; CI/CD, deployment and additional environments only when product needs and authorization justify them. A separate v0 is unnecessary if initial implementation supplies sufficient evidence.
3. Use stubs, fakes, and synthetic data for business logic that is not yet under test, **without faking the risky capability whose feasibility is being investigated**.
4. Run focused spikes when uncertainty is material, existing evidence insufficient, wrong decisions risk substantial rework or harm, and experimentation feasible within authorization. Retain evidence and limitations; do not implement every alternative or retain disposable code unnecessarily.
5. After confirming the critical technical boundaries, progressively implement representative domain components and deeper business logic.
6. A successful fake does not establish real-provider behavior, security, data compatibility, latency, or operational reliability; verify those separately when relevant.
7. Treat architecture and canonical contracts as hypotheses open to refinement based on executable evidence.

**Specification by example — synthetic application.** `Web UI → API → domain service → fake persistence adapter` runs in a suitable authorized environment and returns synthetic records. An independent authentication spike exercises the **actual** login integration if identity feasibility is uncertain. This validates a bounded part of feasibility, not production capacity, concurrency, availability, or final domain correctness.

**Exceptions.** Routine edits do not require a new v0, spike, or design decision record. Early executable validation applies when uncertainty is material; direct implementation may suffice.

**Verification.** Verify reproducible build and execution as applicable, actual boundaries and focused spike results. Deployment evidence only if required.

**Effectiveness evaluation.** Substitution cost, complexity and maintenance effort; distinguish abstraction from executable validation.

**Foundational context.** Information hiding and deep modules inform the design discussion; the early executable slice is an original candidate engineering practice, not a direct prescription from APoSD or Clean Code.


### D-07 — Information hiding and dependency boundaries

> **v1.0 status: Normative (adjustment pending validation).** Proposed adjustment, pending validation: a single, explicit owner for each central business rule, declared in the main README and verified by a test or signal. See PoC-002 report 11.

**Problem.** Incorrect application of this design concern can increase accidental complexity, defects or change effort; assess the actual responsibilities and constraints.

**Decision.** Encapsulate knowledge or dependencies when exposure would harm independent evolution, contracts, or maintenance. Do not create general-purpose wrappers merely because an external package is used.

**Operational rules**

1. Identify the owner of each decision: business rule, vendor format, persistence schema, identity mapping, search engine, or technical configuration.
2. Shield significant external dependencies when their details should not be known to consuming domain components. Design interfaces from domain needs, not SDK methods.
3. Use stable libraries and established standards directly when another layer would add no meaningful isolation or policy.
4. Avoid leaking vendor DTOs, raw persistence rows, or external identity claims through domain contracts when this restricts evolution.
5. Centralize truly shared invariants without creating a cross-domain god object.
6. For significant changes, evaluate which consumers ought to remain unaffected. Some configuration or migration changes are legitimate; zero changed files is not an absolute goal.
7. When provider replacement matters, distinguish **encapsulation**, **substitutability**, and **migration of data, configuration, and indexes**.
8. Apply the proportional boundary and test-double policy in [ENG-08](#eng-08-contracts-and-test-doubles-at-significant-boundaries). Use direct dependencies, module encapsulation or ports/adapters as justified by isolation, testability and evolution needs. Significant contracts include interactions between components, modules, logical layers (e.g. frontend and backend), services and external providers. Do not create speculative wrappers, interfaces or fakes.

**Specification by example — synthetic decisions**

| Situation | Preferred boundary | Rationale |
|---|---|---|
| Multiple external API providers | Encapsulate provider-specific details | Consumers depend on domain operations, not vendor SDKs |
| Relational persistence | Encapsulate schema/driver | Do not expose raw rows or demand a repository class per table |
| Validation library | Usually call directly | Avoid wrappers without additional domain policy |
| Federated identity | Translate external claims to an application principal | Limit identity-provider coupling |
| Frontend component library | Usually use directly | Wrap only when meaningful product policy or isolation is added |
| Notifications | Context dependent | Encapsulate when workflow/policy/evolution warrants it |
| Search and retrieval engine | Encapsulate engine-dependent details behind domain search contracts | Replacement or scaling needs should not leak engine semantics |
| Domain workflow and state | Encapsulate domain transitions | Do not preemptively introduce a generic workflow engine |
| Backend/frontend interchange | Share exchange contracts; allow internal models to differ | Preserve layer-specific responsibilities |
| Telemetry | Use standards directly; encapsulate local policy if needed | Avoid reimplementing instrumentation SDKs |
| Shared invariants | Consolidate only genuinely shared knowledge | Do not mix independent business rules |
| Shared UI library | Keep generic functionality reusable; product-specific behavior local | Avoid dependencies on individual applications |

**Specification by example.** `SearchService.search(SearchRequest)` accepts domain-level criteria and returns domain-level results. One implementation uses a relational full-text engine; another may use a dedicated search service. The boundary alone does **not** establish equivalent ranking, index migration, throughput, or data portability. Test each property when it is a requirement.

Infrastructure-as-code can make resource provisioning reproducible, but **does not itself remove cloud-provider coupling**.

**Verification.** Inspect significant dependency boundaries, coupling, contract compatibility and applicable integration tests.

**Effectiveness evaluation.** Change propagation, replacement effort and abstraction overhead.

**Foundational context.** Information hiding is the external principle. The applicability judgments above are synthetic examples of contextual design judgment.


**Scope and exceptions.** Apply to relevant responsibilities and authorized changes, proportionate to impact and risk.

### D-08 — Moderately general interfaces and evolvable contracts

**Problem.** Incorrect application of this design concern can increase accidental complexity, defects or change effort; assess the actual responsibilities and constraints.

**Decision.** Express interfaces around meaningful product/domain capabilities. Use typed, cohesive **parameter objects** where they simplify evolution. Distinguish preserving a method signature from preserving behavior.

**Operational rules**

1. Identify consumers and justified MVP/roadmap requirements; choose a moderately general contract rather than a single-vendor operation or universal future-proof API.
2. Group request/response parameters into typed objects when they represent a cohesive concept likely to evolve.
3. Add optional fields/defaults only where the **existing behavior remains unchanged** for current consumers.
4. Avoid indiscriminate `Any`, unstructured option dictionaries, vendor settings, and arbitrary callbacks masquerading as extensibility.
5. Group conceptually meaningful options into types such as `RankingOptions` or `SearchFilters`.
6. Add capabilities when their requirements are justified; do not implement speculative operations.
7. When semantics, guarantees, or required fields change incompatibly, introduce an explicit version/migration path and validate existing consumers.

**Specification by example (Python, conceptual)**

```python
@dataclass(frozen=True)
class SearchRequest:
    text: str
    limit: int = 10
    filters: SearchFilters | None = None

class SearchService(Protocol):
    async def search(self, request: SearchRequest) -> list[SearchResult]: ...

# Later, if a genuine new requirement arises:
@dataclass(frozen=True)
class SearchRequest:
    text: str
    limit: int = 10
    filters: SearchFilters | None = None
    mode: SearchMode = SearchMode.SEMANTIC
    ranking: RankingOptions | None = None
```

The extension is compatible **only if** the default mode and ranking preserve previously observed behavior. Keeping `search(request)` unchanged does not prove semantic compatibility. Avoid `UniversalSearch.execute(query: Any, vendor: str, settings: dict) -> Any` without a compelling requirement.

**Exception.** Not every function with several parameters requires a parameter object.

**Verification.** Verify consumer contracts, backward compatibility and typing clarity.

**Effectiveness evaluation.** API usability, consumer change and abstraction cost.

**Foundational context.** Moderately general modules and the parameter-object concept provide references; the decision's compatibility and evolvability requirements are original formulations.


## 2. Implementation practices

### D-09 — Reuse, duplication, and domain autonomy

> **v1.0 status: Normative (adjustment pending validation).** Proposed adjustment, pending validation: a single-owner check that detects a central rule reimplemented in another layer (for example, in Python and in SQL). Textual duplication metrics do not detect it. See PoC-002 report 11.

**Problem.** Incorrect application of this design concern can increase accidental complexity, defects or change effort; assess the actual responsibilities and constraints.

**Decision.** **Syntactic similarity is not evidence of shared knowledge.** Preserve independently evolving domain responsibilities over mechanical DRY. Share an implementation, invariant, or contract according to the actual semantics and expected change.

**Operational rules**

1. Before consolidating similar code, determine whether it expresses the **same knowledge** or coincidentally similar operations.
2. Keep implementations separate where rules belong to domains with different reasons for change, even when their current bodies are identical.
3. Consolidate a truly common invariant with a recognizable owner, without inventing a universal service.
4. When interoperability is required, share a versioned specification and conformance tests; runtime implementations may remain independent.
5. Reuse genuinely stable technical utilities when the benefit outweighs the dependency cost.
6. Evaluate release coupling, versioning, dependency cycles, and change blast radius before adding shared libraries.
7. Do not make the “third duplication” an automatic extraction threshold.

**Specification by example — entirely fictional contexts**

- **Keep separate:** `CustomerDisplayName` and `CatalogItemName` both allow 3–100 characters today; next year, catalog items allow 150. Their identical validators originally represented independent business rules.
- **Share domain knowledge:** two queries selecting active subscriptions must apply the same definition of “active” within the subscription domain. Keep the rule in its responsible component rather than duplicating it in each query.
- **Share a critical policy:** multiple services enforce a common authorization/tenant-isolation invariant. A shared policy is useful **only if every relevant access path actually applies it**.
- **Share a contract, not code:** an `InvoiceIssued` event has a versioned JSON Schema/OpenAPI contract. Separate Python and TypeScript implementations verify conformance while preserving their own internal models.

A comparison between unrelated reusable libraries is not sufficient grounds for creating a shared utility simply because a few lines look alike.

**Verification.** Review duplication of knowledge, domain invariants and applicable regression evidence.

**Effectiveness evaluation.** Domain autonomy, divergence and independent change cost.

**Foundational context.** DRY, coupling, and information hiding are references; the domain-first balancing rule is an original formulation.


**Scope and exceptions.** Apply to relevant responsibilities and authorized changes, proportionate to impact and risk.

### D-10 — Naming, domain types, and semantic abstractions

**Problem.** Incorrect application of this design concern can increase accidental complexity, defects or change effort; assess the actual responsibilities and constraints.

**Decision.** Names and types should accurately convey domain behavior and constraints. Avoid unnecessary primitive wrappers, centralize finite domain values, and validate invariants at the responsible boundary.

**Operational rules**

1. Prefer precise meaning over superficial brevity; a name must match the actual behavior (`not_completed` is not necessarily `pending`).
2. Maintain consistent terminology **within each domain**, without imposing a global `Status` over unrelated lifecycles.
3. Represent meaningful finite sets using restricted types; refer to their named members rather than scattering string literals throughout conditions.
4. Make units, scales, currencies, and thresholds explicit where ambiguous (`discount_fraction` vs. `discount_percent`, milliseconds vs. seconds).
5. Validate invariants at the responsible input boundary **even when using primitive types**; a value object is not always necessary.
6. Introduce value objects when they protect recurring or critical invariants or prevent invalid states; not for every primitive value.
7. Avoid repeated internal validation when a strong contract already guarantees the invariant; validate again at a new untrusted boundary.
8. Name semantic operations according to their real responsibilities. A query such as `is_publishable` should not conceal unexpected side effects or external work.
9. When a glossary exists, derive business terminology from it and the supplied requirements before coding; reuse canonical English names consistently in design and implementation. For a missing term, use an evidence-based interpretation, record material assumptions and avoid inventing business rules. Tooling may warn on forbidden synonyms; assess semantic correctness during self-review and report unresolved ambiguity.

**Specification by example — TypeScript**

```typescript
export const PublicationStatus = {
  DRAFT: "draft",
  READY: "ready",
  PUBLISHED: "published",
  ARCHIVED: "archived",
} as const;

export type PublicationStatus =
  (typeof PublicationStatus)[keyof typeof PublicationStatus];

function canPublish(status: PublicationStatus): boolean {
  return status === PublicationStatus.READY;
}
```

Static typing does **not** validate untrusted JSON at runtime; validate external values at the application boundary.

**Specification by example — Python, without a value object**

```python
def calculate_discount(subtotal: Decimal, discount_fraction: Decimal) -> Decimal:
    if not subtotal.is_finite() or subtotal < 0:
        raise ValueError("Invalid subtotal")
    if (
        not discount_fraction.is_finite()
        or not Decimal("0") <= discount_fraction <= Decimal("1")
    ):
        raise ValueError("Discount fraction out of range")
    return subtotal * discount_fraction
```

An immutable `DiscountRate` may be justified if the same constraint is needed at multiple boundaries. `Decimal("0")` is an explicit mathematical bound, not necessarily a magic value requiring a named constant.

**Verification.** Review domain terms, names, literals, state and boundary validation.

**Effectiveness evaluation.** Comprehension, ambiguity-related mistakes and value-object cost.

**Foundational context.** Precise naming and semantic abstraction are supported by external design literature; the typing, constants, and boundary-validation policies are original formulations.


**Scope and exceptions.** Apply to relevant responsibilities and authorized changes, proportionate to impact and risk.

### D-06 — Error semantics and explicitly designed recovery

**Problem.** Incorrect application of this design concern can increase accidental complexity, defects or change effort; assess the actual responsibilities and constraints.

**Decision.** Where semantics permit, design contracts that avoid unnecessary exceptional paths while preserving real failures. Recovery behavior is a **deliberate component or architectural policy**, not an improvised default introduced by an AI assistant.

**Operational rules**

1. Classify outcomes: (a) normal alternative result, (b) invalid input, (c) domain rejection, (d) transient infrastructure failure, (e) permanent/configuration failure, or (f) unexpected bug.
2. Distinguish controlled outcomes from exceptional failures. Prefer explicit typed results for normal alternatives (not necessarily errors), input validation and domain rejections; use stable error codes, messages and applicable details for controlled errors. Prefer appropriately typed exceptions for transient infrastructure failures, permanent/configuration failures and unexpected defects, retaining cause and diagnostic context; use native exceptions or language-idiomatic equivalents where appropriate. Do not create an error for a valid empty result. In exception-oriented languages favor a common abstraction and meaningful specializations when needed for differentiated handling; do not create one subclass per code or wrap native exceptions without benefit.
3. Handle errors where the component has enough information and responsibility to recover, translate, or propagate; avoid repetitive catches across layers.
4. Do not silently invent retries, fallbacks, compensating actions, or degraded responses. Apply existing approved policies when relevant.
5. Select recovery autonomously within the authorized contract. Assess alternatives and material architectural/functional consequences before introducing a previously unspecified policy; persist significant decisions under ENG-05. Retry only potentially transient failures when repetition is safe; justify timeouts; fallback, compensation and degradation must be compatible with the authorized behavior and integrity guarantees. Otherwise propagate or translate the failure. Do not silently change the contract.
6. Do not return empty data or success-shaped responses for real outages. Retain safe diagnostic context without leaking secrets.
7. Identify relevant internal and external side effects, repetition, concurrency and partial execution risks. Ensure idempotency where repetition and duplicate effects would violate the contract; use natural idempotency, keys, unique identifiers or equivalent deduplication as justified. For financial operations explicitly protect against duplicates and concurrent retries. For uncertain external outcomes reconcile state before repeating or use an equivalent safe mechanism. Never automatically retry when safe repetition cannot be guaranteed. Apply T02/T07/T08/T12 as appropriate; verify validation, domain invariants, dependency failure, recovery, duplication/concurrency, partial execution and safe diagnostic output.

### Common outcome and error contracts

Define consistent conventions across relevant component and logical-layer boundaries for successful results, controlled outcomes and errors. Use stable machine-readable codes where meaningful, comprehensible consumer messages, result data or structured error details, correlation identifiers where needed, and correct transport status. Field names and envelope shape are protocol-specific: prefer established compatible standards (e.g. RFC 9457 for HTTP errors) rather than inventing an incompatible wrapper. Map internal exceptions to safe contractual responses; do not expose stack traces, secrets or internal details. Maintain a logical catalog of stable codes and messages, organized by domain/capability where useful; avoid duplicate definitions. Externalize user-facing messages into language resources (ENG-05), keep codes language-independent, never branch on translated text, and separate technical diagnostics from consumer messages. A centralized message service is not required. Verify contract shape, declared codes, language-resource mapping, cross-component consistency and safe exception mapping. The exact code taxonomy, catalog structure and exception hierarchy are candidate project conventions, not universal external standards.

**Specification by example — synthetic third-party lookup**

```python
# Avoid: a provider outage is disguised as a legitimate empty result.
async def lookup(key: str) -> list[Record]:
    try:
        return await provider.lookup(key)
    except Exception:
        return []

# Prefer: translate a known technical failure while preserving its cause.
async def lookup(key: str) -> list[Record]:
    try:
        return await provider.lookup(key)
    except ProviderTimeout as exc:
        raise LookupUnavailable("Provider timed out") from exc
```

A method named `delete_if_exists(id)` may regard an already-absent record as success **when the contract's goal is to ensure absence**. A command that must detect a missing record must not silently suppress that information.

**Exception.** Implementing recovery already specified by an accepted contract does not require a new design decision for every `try/except`. New policies with material consequences do.

**Verification.** Verify error semantics, permitted recovery, diagnostic safety, idempotency and applicable failure scenarios.

**Effectiveness evaluation.** Defect prevention, diagnosis and recovery complexity.

**Foundational context.** Ousterhout's *define errors out of existence* and established error-handling practices inform the rule; its recovery-governance boundary is an original formulation.


### ENG-01: non-automatable rules and glossary

**Decision.** Use consistent domain terminology.

**Problem.** Mechanical checks cannot establish design quality.

Retain judgment-based rules when relevant, actionable, evidence-verifiable, proportionate and experimentally evaluable.

**Glossary rule** (applied before coding, not only at review):

1. Derive business terms from the supplied requirements and existing glossary.
2. Reuse those terms consistently for modules, classes, endpoints and tests. Record material assumptions for missing terminology; do not invent business rules.
3. Assess semantic correctness during self-review and report unresolved ambiguity.

- A product glossary, when applicable, maps each term in the client's language to one canonical English name (e.g. "cliente" → `Account`, if that is the business meaning).
- Existing tooling may warn on forbidden synonyms.

**Scope and exceptions.** Apply to the authorized task and relevant capabilities; common proportionality and explicit exceptions apply.

**Verification.** Inspect domain names and meaning.

**Effectiveness evaluation.** Assess semantic errors and comprehension.

**Foundational context.** Google engineering practices and design/testing literature inform the rule; the operational policy is original.

## 3. Testing and verification

### D-05 — Cohesive design, two-stage testing, and risk-based sufficiency

> **v1.0 status: Normative (adjustment pending validation).** Proposed adjustment, pending validation: test sufficiency over volume (suites organized by rule), T01–T12 applied to the changed rules, and UI contract verification by exact accessible name. See PoC-002 report 11.

**Problem.** Incorrect application of this design concern can increase accidental complexity, defects or change effort; assess the actual responsibilities and constraints.

**Decision.** The candidate workflow favors cohesive design and implementation followed by systematic, thorough testing. TDD remains a legitimate alternative methodology, but is **not required by this guideline**. Developer-authored tests and independent product acceptance answer different questions.

### Two testing stages

- **T1 — Essential behavioral viability:** identify and run the positive, negative, and invariant scenarios essential to the behavior and its risks. All essential scenarios must pass. No numeric coverage target is required at this stage.
- **T2 — Extended verification:** rerun and refine T1 tests; add applicable boundaries, combinations, error paths, integration, regression, and other technical cases. Optimize redundant or fragile tests without sacrificing defect detection.

### Candidate coverage targets — not universal guarantees

- **Ordinary new or changed code:** target **≥80% line coverage** by the end of T2.
- **Critical new or changed code:** target **≥90% line coverage**, with explicit attention to critical branches and invariants.
- These **80%/90% targets are project proposals**, informed by coverage literature and awaiting validation. High coverage does not excuse missing essential scenarios.
- Measure and document the denominator for new/changed lines; do not substitute historical whole-repository coverage for evidence on the change.
- Identify critical code by responsibility and risk, and examine uncovered relevant branches and invariants; measure branch coverage when supported. Mutation testing may be evaluated where its cost is justified; it is not initially mandatory.
- **Report critical coverage separately (DT-013).** Measure every path of the declared critical scope and report each critical file with its figure, or the reason why it has none. If the tooling cannot bound the scope, report "not measured" with the reason; do not invent measurements. Deduce critical coverage from the ordinary measurement only when all of these hold, and say so in the delivery:
  1. both refer to the same language, baseline and state of the code;
  2. every changed critical file appears in the coverage report;
  3. ordinary coverage is exactly 100%, with zero missing lines and not a rounded figure;
  4. the critical scope has at least one measurable changed line.

  Below 100%, use the per-file breakdown of the same report, because the missing lines may be concentrated in the critical code. The deduction is valid for lines only, not for branches or assertion quality.
- Do not impose a fixed number of tests or test-to-production-code ratio.

### D-05.1 Scenario analysis catalog

**Consider all categories T01–T12** and exercise all applicable ones with as many cases as the risk requires. Mark a category not applicable when justified. These are **twelve analysis categories, not twelve mandatory unit tests**. This project taxonomy is informed by established test-design methods; it is not an official ISTQB catalog.

| ID | Category | Minimum consideration when applicable |
|---|---|---|
| T01 | Primary successful path | Representative valid, observable result |
| T02 | Invalid inputs | Contractual rejection and no unintended effects |
| T03 | Equivalence partitions | Representative values for meaningful input/behavior classes |
| T04 | Boundary values | At, immediately below, and immediately above thresholds as appropriate |
| T05 | Rule combinations | Relevant interactions, precedence, conflicts |
| T06 | States and transitions | Valid, invalid, and state-dependent transitions |
| T07 | Errors and exceptions | Known failures, propagation, and permitted recovery |
| T08 | Invariants and effects | Persistent properties and required/forbidden side effects |
| T09 | Regression | Reproduce a defect or preserve behavior during evolution |
| T10 | Contract and integration | Data exchange, semantics, cross-component behavior |
| T11 | Authorization and isolation | Permissions, privacy, and tenant separation where relevant |
| T12 | Concurrency and idempotency | Duplicate requests, retry races, competing operations |

> **v1.0 status of the categories:** T06 and T10 are normative with an adjustment pending validation (verify UI states and contracts by exact accessible name, not by substring). T11 was not exercised in PoC-002 and is experimental. The other categories are normative.

**Specification by example — fictional shipping fee.** Test a normal order (T01), invalid subtotal (T02), discount tiers (T03), thresholds 99.99/100/199.99/200 (T04), coupon plus volume discount (T05), and the invariant that shipping cannot be negative (T08). T06 is not applicable to a stateless calculation. T10 applies only if the calculation integrates another component. A critical boundary in T04 can belong to T1 immediately.

### Test-suite structure and human maintenance

1. Place behavior tests where a maintainer can find them from the capability and acceptance scenario. Use observable contracts where appropriate; internal tests are justified when they offer a clearer and more reliable signal.
2. Name scenarios by behavior and use explicit values. Prefer readable repetition to shared test abstractions that obscure expected behavior; fixtures/builders are useful only when they improve clarity.
3. Document one command that runs the relevant suite, and make it possible to identify which tests protect a changed rule. Assess the effort of understanding, locating, changing, and verifying without the generating AI.
4. Scale the number and depth of cases to risk. T01–T12 remain analysis categories, not twelve required unit tests. Do not optimize for test count, coverage, or test-to-code ratio at the expense of defect detection and maintainability.

### T2 sufficiency and defect correction

1. All applicable agreed scenarios pass, with no essential scenario failing.
2. Critical unresolved defects and risks are explicitly addressed; residual risks are reported.
3. Meet the candidate coverage target **or explain a reviewable exception**. Coverage is never a substitute for a missing essential test.
4. Prefer a lean and effective suite; do not reduce test count at the expense of relevant fault detection.
5. Distinguish local correctness, integration, product acceptance, and overall product quality. Link each acceptance criterion to verification evidence; one scenario may cover multiple criteria. Verify relevant contracts and interactions between modules, components, logical layers and external services (ENG-04, ENG-08). Execute applicable T2 verification; disclose any incomplete checks or residual defects, and do not claim satisfactory completion without evidence.
6. For a defect, establish evidence of incorrect versus expected behavior and a supported causal hypothesis before correction; follow the regression sequence and justified alternatives in ENG-04. Preserve automated regression tests. If reproduction is infeasible even by alternative means, a supported correction may be attempted but must not be reported as a verified resolution.
7. Never silently change expected results merely to make an incorrect implementation pass. During pure refactoring, preserve or strengthen the relevant verification guarantees; changes to test syntax, structure, fixtures and semantically equivalent assertions are permitted under RF-02 and ENG-04. Establish baseline evidence and use characterization tests where coverage is insufficient.

**Verification.** Run applicable T1/T2 scenarios; inspect coverage, uncovered branches, flaky tests and actual results; record limitations.

**Effectiveness evaluation.** Defect detection, independent acceptance, time and consumption.

**Foundational context.** This design-and-test sequence is the candidate design-and-test approach, not a general claim that TDD is ineffective. External context includes Ousterhout–Martin discussions, Google's coverage guidance, ISTQB techniques, and Fowler's testing discourse.


**Scope and exceptions.** Apply to relevant responsibilities and authorized changes, proportionate to impact and risk.

### ENG-04: test policy

**Decision.** Test observable behavior.

**Problem.** Brittle tests create false confidence.

Tests check observable behavior. Test implementation, assertions, organization and coverage may improve without changing expected behavior; preserve or strengthen verification guarantees during refactoring (RF-02). Correct erroneous expectations against authorized requirements in distinct diffs; never relax tests to hide regressions. There are no test-to-code ratio targets; there are minimums per test type.

1. **Behavior and state.** Check the outcome (returned values, state changes, visible behavior), not internal interactions or call counts. Example: the saved record contains the expected status, not "`save_record()` was called once".
2. **Real object → fake → stub → mock.** Prefer real objects when fast, deterministic, safe and controllable. Choose fakes or stubs when justified; restrict mocks to boundary tests for interactions or effects not adequately observable otherwise (ENG-08).
3. **Structure and names.** Given/When/Then, names that describe the behavior (`test_saves_order_when_order_is_valid`), explicit values, no loops or conditionals. DAMP over DRY: some repetition is fine if it keeps the scenario clear.
4. **Regression.** Before changing code, establish evidence of incorrect versus expected behavior and a supported causal hypothesis; avoid unguided trial and error. Reproduce on the original code, preferably with an automated regression test that fails for the intended reason, implement the scoped correction, rerun the test to demonstrate it passes, and run related tests plus applicable T1/T2 verification. Preserve the regression test in the repository with descriptive behavioral naming and traceability. When automated reproduction is infeasible, document why, preserve alternative before/after evidence (e.g. controlled execution, traces, requests/responses, stress tests or fixtures) and its limitations; document a reusable manual procedure in the relevant README when useful. If no reproduction is feasible, a supported correction may be attempted but must not be claimed as a verified resolution.
5. **Flaky tests.** Rerun a failed test once, only to detect flakiness, never to hide it. If it passes on the rerun, identify it as flaky, preserve the failure evidence and fix or isolate it without concealing missing essential coverage. Isolation must be justified without concealing essential coverage; deadlines and recurring tracking are contextual.
6. **Tests of doc or workflow text.** They move out of the unit suite to a separate check. Use narrow authorized structural checks; no blanket presence checks or new institutional blockers.
7. **Ratio.** The test-to-code ratio and the 80/15/5 mix (unit/integration/e2e) are guides, not targets. Treat production changes without test changes as a review signal.

**Minimums per test type:**

| Type | Minimum |
| --- | --- |
| Unit | Every module with business logic has tests of its behavior |
| Integration / contract | Verify relevant interactions and contracts between components, modules, logical layers (e.g. frontend and backend) and external services; significant boundaries require proportionate integration or contract evidence |
| End-to-end | Every applicable critical flow has one test |
| Acceptance | Every applicable acceptance criterion links to verification evidence (ENG-03); a single scenario may cover multiple criteria |

Apply D-05's T1/T2 workflow, T01–T12 scenario analysis and changed-line coverage targets (ordinary ≥80%, critical ≥90% at T2, or justified exceptions). These are candidate targets, not substitutes for behavioral sufficiency. The 80/15/5 distribution remains illustrative, not mandatory. Use deterministic warnings where supported; see [deterministic tooling guidelines](deterministic-tooling-guidelines.md).

**Test execution:** run relevant tests during implementation and the required verification suite before delivery. Optimize evidenced bottlenecks proportionately without weakening defect detection; orchestration and scheduling are contextual. Do not defer essential acceptance evidence beyond delivery.

**Scope and exceptions.** Apply to the authorized task and relevant capabilities; common proportionality and explicit exceptions apply.

**Verification.** Run applicable tests and regression checks.

**Effectiveness evaluation.** Assess defect detection and test maintenance.

**Foundational context.** Google engineering practices and design/testing literature inform the rule; the operational policy is original.

### ENG-08: Contracts and test doubles at significant boundaries

**Decision.** Use proportionate boundaries and representative contract evidence.

**Problem.** Simulated-only tests can hide integration defects.

Protect domain knowledge from significant infrastructure and provider details; choose the simplest abstraction providing required isolation, testability and evolvability (D-04/D-07). Do not add speculative integrations, wrappers, interfaces, ports, adapters or test doubles solely to follow a pattern.

1. **Dependency classification:** use technical utilities (dates, mathematics, collections) directly when appropriate; encapsulate specialized libraries when they hide meaningful technical knowledge or policy; isolate persistence, storage and messaging decisions from business logic; establish explicit, verifiable boundaries for external services (payments, identity, third-party APIs, LLMs). Classify by responsibility, impact and risk rather than local versus remote alone.
2. **Proportional encapsulation:** choose direct use for stable simple dependencies with no meaningful isolation benefit; module encapsulation for provider configuration, translation, errors and details without unnecessary abstract classes/interfaces; ports and adapters with a fake and contract tests when separation, substitution, testing isolation or criticality justify them. These are alternatives, not maturity levels. The domain must not depend on significant provider-specific implementation details; enforce actual defined boundaries, not a generic architecture.
3. **Contracts:** significant boundaries between components, functional modules, logical layers (frontend/backend are examples), domain/infrastructure, independent services and external providers require understandable, verifiable inputs, outcomes, errors, guarantees and relevant invariants. Express them with signatures, types, schemas, protocols or interface documentation; no mandatory separate file or abstract interface. Verify relevant interactions under ENG-04.
4. **Test doubles:** prefer real objects when fast, deterministic, safe and controllable; use a fake when relevant contractual behavior must be substituted; use a stub for predetermined responses; use mocks only in boundary tests when interactions or effects cannot adequately be observed otherwise. Do not create a fake for every dependency or reproduce all provider internals. Reuse a faithful fake per contract where appropriate instead of proliferating per-test variants.
5. **Contract verification:** when a fake represents a significant contract, verify signature/schema compatibility and relevant behavioral correspondence through shared contract tests against the fake and real implementation when authorized representative environments and credentials permit. A passing fake does not prove real integration; disclose unavailable real-service evidence without fabrication. For LLM providers, scripted fake responses and real structural/schema tests do not establish model output quality; separate quality evaluations remain outside this policy.
6. **Decision persistence:** explain significant encapsulation choices, alternatives and consequences at the appropriate in-situ or README location (ENG-05). Existing static analysis, type/schema validation and contract tests may verify actual boundaries, but proportionality requires judgment and independent assessment. See [deterministic tooling guidelines](deterministic-tooling-guidelines.md).

**Running tests against real services:**

- A failure does not automatically trigger a revert: it may come from outside (service outage, API change). Rerun once; if it still fails, record the failure, distinguish provider drift (including fake drift where applicable) from implementation defects, and report unresolved integration evidence.
- Choose the simplest authorized representative environment; local, simulated, sandbox and integration environments are alternatives, not mandatory stages. Production requires express authorization. Control test independence, initial states, credentials, privileges and external side effects through proportionate mechanisms. Optimize cost without compromising representativeness; use the required model for model-specific verification. No mandatory cloud accounts, budget alerts or scheduled cleanup.

**Scope and exceptions.** Apply to the authorized task and relevant capabilities; common proportionality and explicit exceptions apply.

**Verification.** Verify significant contracts and disclose missing real evidence.

**Effectiveness evaluation.** Assess isolation and integration reliability.

**Foundational context.** Google engineering practices and design/testing literature inform the rule; the operational policy is original.

## 4. Refactoring and evolution

### RF-01 — Refactoring autonomy

**Decision.** Refactor within authorized scope.

**Problem.** Unbounded cleanup creates unrelated changes.

**Rules**

1. Perform **Litter-Pickup, Comprehension and Preparatory** refactoring autonomously, in files directly related to the authorized task, including initially unanticipated files where necessary; never unrelated components.
2. **Planned and Long-Term** refactoring must have identifiable purpose and scope; no ticket system required. Perform a bounded planned refactoring autonomously if it is necessary to the authorized task; otherwise record it as future work. Record significant decisions affecting module or dependency boundaries using the persistent README or in-situ locations in ENG-05.
3. Litter-Pickup does not authorize splitting an oversized legacy module during an unrelated change (RF-04).
4. Reassess the design before a change that would leave task scope, change a public interface or contract, cross module boundaries, or affect a critical component. Compare alternatives and verify behavior, compatibility and risk. Proceed only if the change is within the authorized contract and restrictions; otherwise choose an in-scope alternative or report an unresolved limitation. Do not request an interactive approval or alter acceptance criteria to obtain a pass.
5. For material decisions, record the **trigger, finding, options and rationale**, with relevant file and line references. Persist the decision at the appropriate location under ENG-05; summarize evidence in the final delivery rather than requiring a separate reviewer or workflow.
6. Identify technical and business criticality from requirements, available architecture and actual code. Record affected components or paths and the reason in an appropriate existing artifact or concise decision note. No architecture modeling tool, tags or separate role are prerequisites. Do not extract a class merely to classify criticality.


**Scope and exceptions.** Apply to the authorized task and relevant capabilities; common proportionality and explicit exceptions apply.

**Verification.** Inspect scope and rationale.

**Effectiveness evaluation.** Assess change effort and collateral regressions.

**Foundational context.** Fowler's workflows and catalog inform terminology; autonomy and evidence policy are original.

### RF-02 — Two hats

> **v1.0 status: Experimental (non-normative).** PoC-002 had no refactoring to separate. Re-evaluation pending, in a case with an explicit refactoring task. See PoC-002 report 11.

**Decision.** Separate pure refactoring from behavioral changes.

**Problem.** Mixed changes obscure regressions.

**Rules**

1. Separate pure refactoring, functional changes and independent test corrections into identifiable, verifiable change sets (diffs) with stated purposes. No Git, commit, branch or pull request is required. Use existing version-control facilities only when available.
2. Preserve observable functionality, public contracts, state transitions, error semantics, required/forbidden side effects, security and explicit nonfunctional guarantees; demonstrate internal-quality improvement (RF-03).
3. Establish a before-state with passing applicable tests; where evidence is insufficient, add characterization tests that pass against the original code and protect existing contractual behavior, not known defects. Execute applicable tests against the after-state and retain before/after results and diffs. Report baseline failures or missing evidence rather than claiming equivalence.
4. Tests may change imports, names, organization, fixtures, doubles and assertions if relevant verification guarantees are preserved or strengthened. Add assertions or tests for existing guarantees with prior evidence; remove redundant tests only with evidence that relevant fault detection is retained. Do not change expected contractual behavior, weaken assertions, or disable tests to hide regressions.
5. If a test expectation contradicts the authorized requirement, correct it in a distinct change set with contractual evidence. If the implementation is wrong, apply ENG-04 defect correction; if both are wrong, correct both against the authorized requirement. Report ambiguity without inventing behavior. A change to observable behavior or contract is not pure refactoring.
6. Sequence baseline verification, test strengthening where needed, refactoring, necessary test adaptation and equivalence/quality verification. Keep independently reviewable diffs and test evidence for the relevant states. The implementer may perform the entire sequence autonomously; no prescribed number of change sets for tasks that do not contain these distinct changes.


**Scope and exceptions.** Apply to the authorized task and relevant capabilities; common proportionality and explicit exceptions apply.

**Verification.** Compare states, diffs and tests.

**Effectiveness evaluation.** Assess preservation and internal improvement.

**Foundational context.** Fowler's workflows and catalog inform terminology; autonomy and evidence policy are original.

### RF-03 — Official vocabulary

> **v1.0 status: Experimental (non-normative).** Use of the vocabulary was not measurable. Re-evaluation pending, together with instruction card alone versus card plus canonical guidelines. See PoC-002 report 11.

**Decision.** Use shared vocabulary and evidence.

**Problem.** Metric gaming hides deterioration.

**Rules**

1. The catalog below is the shared vocabulary for agents and reviewers.
2. Each trigger is a **code smell** that can be detected in the code, not a domain situation.
3. **Local** refactorings are the implementer's decision. **Structural** ones require reassessment when they reach an RF-01 limit. Split Phase appears in both levels, depending on its scope.
4. Other refactorings from Fowler's catalog are allowed and reviewed with the same criteria.
5. The vocabulary guides work and review; it is not required in a change-set description (RF-02).
6. **Measurement:** distinguish functional changes from pure refactoring. Functional changes may increase size or complexity when justified by the requirements; assess material increases under D-01/D-02. Pure refactoring preserves observable behavior and demonstrates an identifiable internal-quality improvement, quantitative or qualitative (cohesion, encapsulation, coupling, clarity, navigation or modification effort), without unjustified degradation of other dimensions, including complexity, size, duplication and test coverage. A better numeric score with worse design is not an improvement. Hard limits or ratchets apply only when explicitly authorized and scoped.

**Local — autonomous decision**

| Refactoring | Trigger |
|---|---|
| Inline Variable | A variable whose name says no more than the expression |
| Decompose Conditional | A conditional that is hard to read; condition and branches become named functions |
| Consolidate Conditional Expression | Several conditions lead to the same result |
| Replace Magic Literal | A literal with business meaning and no name |
| Remove Flag Argument | A boolean argument decides which behavior a function runs |
| Remove Dead Code | Unused code; delete it, do not comment it out |
| Replace Loop with Pipeline | A loop that filters or transforms a collection |
| Move Statements into Function | The same lines repeat around every call to a function |
| Parameterize Function | Several functions differ only by a value and express the same knowledge |
| Replace Inline Code with Function Call | Code that repeats what an existing function or library already does |
| Split Phase (within a module) | Code that does two things in sequence, such as parsing and then computing |

**Structural — reassess within RF-01 boundaries**

| Refactoring | Trigger |
|---|---|
| Introduce Parameter Object | The same group of values travels together through several functions |
| Extract Class | A class has two responsibilities |
| Inline Class | A class does too little to justify itself |
| Combine Functions into Class | Several functions operate on the same data |
| Move Function | A function depends more on another module than on its own |
| Pull Up Constructor Body / Field / Method | Subclasses repeat the same code |
| Encapsulate Record | A mutable record or dictionary is exposed instead of a type |
| Change Value to Reference | Several copies of the same entity must be updated together |
| Remove Middle Man | A class only forwards calls to another |
| Replace Error Code with Exception | Errors returned as codes or special values, when truly exceptional; use typed exceptions or idiomatic equivalents when they clarify handling, preserve observable contracts, and fit the language (D-06). Contract-changing error representation is not pure refactoring |
| Split Phase (across modules) | As above, with the phases placed in different modules |


**Scope and exceptions.** Apply to the authorized task and relevant capabilities; common proportionality and explicit exceptions apply.

**Verification.** Inspect changes and metrics.

**Effectiveness evaluation.** Assess maintainability.

**Foundational context.** Fowler's workflows and catalog inform terminology; autonomy and evidence policy are original.

### RF-04 — Oversized modules

> **v1.0 status: Experimental (non-normative).** Not triggered: no module exceeded the D-02 references. Re-evaluation pending, in a case with an oversized module. See PoC-002 report 11.

**Decision.** Decompose confirmed structural problems proportionately.

**Problem.** Mechanical splitting creates shallow modules.

**Rules**

1. A size threshold triggers mandatory structural assessment under D-02, not automatic splitting. Retain a cohesive large module when splitting would worsen design, with a reasoned explanation. If structural problems are confirmed, split through **Planned refactoring**, never merely because an unrelated change touches the module. Record out-of-scope debt without implementing unauthorized work.
2. Split it **by flow or responsibility, one at a time**, each with identifiable purpose; execute only authorized work.
3. Prioritize separable flows or responsibilities using evidence of size, complexity and change frequency when available, balanced against the cost and risk of splitting.
4. Apply a non-growth reference only to modules with confirmed structural problems awaiting remediation. Assess and justify material growth within the authorized functional task; a hard ratchet requires explicit authorization and its approved baseline may only decrease. A large but cohesive module is not automatically subject to this policy.
5. Flows that already have a natural home are moved there (Move Function) rather than into new
   modules.
6. What remains in the original module is its genuine responsibility; no mandatory thin entry point.
7. Re-evaluate each split before delivery; record any future reassessment needed.


**Scope and exceptions.** Apply to the authorized task and relevant capabilities; common proportionality and explicit exceptions apply.

**Verification.** Inspect structure and equivalence.

**Effectiveness evaluation.** Assess navigation and change effort.

**Foundational context.** Fowler's workflows and catalog inform terminology; autonomy and evidence policy are original.

### RF-05 — Economic argument

> **v1.0 status: Experimental (non-normative).** Judgment only, no evidence. Re-evaluation pending, with a refactoring task whose cost is measured. See PoC-002 report 11.

**Decision.** Prioritize internal quality by change cost.

**Problem.** Refactoring without benefit consumes resources.

Internal quality is pursued because it lowers the cost of
future change, not to satisfy metrics. Use this argument to prioritize necessary refactoring within the task and recommend out-of-scope work alongside functional priorities.


**Scope and exceptions.** Apply to the authorized task and relevant capabilities; common proportionality and explicit exceptions apply.

**Verification.** Review rationale.

**Effectiveness evaluation.** Compare future change effort.

**Foundational context.** Fowler's workflows and catalog inform terminology; autonomy and evidence policy are original.

## 5. Documentation and maintainability

### D-03 — Comments, documentation, and explanatory contracts

**Problem.** Incorrect application of this design concern can increase accidental complexity, defects or change effort; assess the actual responsibilities and constraints.

**Decision.** Prefer comments that communicate missing conceptual information, meaningful public contracts, and the structure of medium- or high-complexity logic. Do not impose a comment-density quota.

**Operational rules**

1. Document meaningful public interfaces where names/types alone do not communicate inputs, outcomes, guarantees, errors, or relevant effects.
2. Explain non-obvious formats, regular expressions, intervals, and thresholds with representative valid and invalid examples when this reduces ambiguity.
3. Introduce conceptual comments for complex blocks: intent, strategy, precedence, invariants, or rationale. Avoid narrating each instruction.
4. Use clear names and code structure rather than redundant comments for trivial internal operations.
5. Prefer version history and decision records for historical context; keep historical explanation inline only if it explains a current constraint.
6. Update comments and docstrings whenever related behavior changes.
7. Use idiomatic Python docstrings and TypeScript JSDoc/TSDoc where helpful; avoid empty descriptions of self-evident fields.
8. Make module responsibilities and boundaries discoverable through the appropriate existing README, architecture documentation, module docstring or public contracts. Keep a short change map where multiple modules make the likely change point unclear. Apply the proportional information minimums and persistent decision locations in [ENG-05](#eng-05-minimum-documentation-and-language-rule); do not require a README per package or use comment density as a proxy for comprehension.

**Specification by example — fictional promotional code**

```python
def apply_promotion(price: Decimal, code: str | None) -> Decimal:
    """Return a nonnegative price after applying a promotion.

    Code format: SALE-[0-9]{4}.
    Valid: SALE-1234. Invalid: SALE-12A4.
    No code means no promotion.
    """
    # A free-item promotion takes precedence over percentage reductions;
    # applying further discounts after the price reaches zero has no effect.
    ...
```

The block comment explains policy. A comment such as `# increment counter` next to `counter += 1` does not.

**Limit.** Comments complement, rather than substitute for, executable tests and debugging evidence.

**Verification.** Inspect contracts, comments, decision records and applicable documentation checks.

**Effectiveness evaluation.** Independent contract comprehension and documentation usefulness.

**Foundational context.** Ousterhout's interface and implementation comments and Martin's emphasis on expressive code are references; these operational choices are original formulations.


**Scope and exceptions.** Apply to relevant responsibilities and authorized changes, proportionate to impact and risk.

### ENG-05: minimum documentation and language rule

**Decision.** Preserve meaningful contracts and decisions.

**Problem.** Missing intent impedes maintenance.

Document the what and the why; the code explains the how. Decision rule for agents and reviewers: "if I remove this comment, would a new developer still understand why this code exists and what it guarantees?" If not, document it.

**Required information, proportional format:**

- **Code:** document public API behavior, restrictions, guarantees, errors and effects not evident from signatures. Do not require redundant docstrings or comments on trivial internal functions. Explain complex logic, invariants, precedence and non-obvious strategies. Link business rules to existing requirement references when available and use behavioral test names. Record workaround reasons and removal conditions; mark pending work with a clear TODO. Use existing issue references when available (e.g. `WORKAROUND(#issue): reason, remove when X`, `TODO(#issue): text`); never invent tickets. Do not narrate obvious code.
- **Module/package:** make responsibilities, boundaries, relevant interfaces, run/test instructions where applicable, principal rules and likely change points discoverable. Use the main or relevant README, existing architecture documentation, module docstrings or public contracts as appropriate. No README or docstring per package is mandatory solely by convention.
- **Persistent technical decisions:** local implementation decisions belong in conceptual comments in situ. Component-relevant decisions belong in `Design Decisions` in the relevant README; significant architecture, public contracts or system evolution decisions belong in `Architecture Decisions` in the main README. Include context, meaningful alternatives, chosen solution, rationale and consequences for significant decisions. Evaluate new runtime dependencies, but do not require an independent ADR for each. An independent ADR is exceptional only when length or complexity warrants segregation. Delivery reports do not replace persistent technical documentation. Avoid empty sections created solely for checks.

**Language, by audience:**

| Layer | Language | Includes |
| --- | --- | --- |
| Code (developers and agents) | English, always | Identifiers, comments, docstrings, commits, READMEs, ADRs, test names, logs |
| Product (client) | The client's language | Requirements, acceptance criteria, product documentation, client-facing delivery evidence |
| User interface | Resource files, one per language | User-facing text, externalized from day one even with a single language |

**Candidate enforcement profile (only if authorized):** use existing tools for applicable public API docstring warnings, documentation formats and reference validity, when supported. Do not enforce blanket module docstrings, README-per-package or independent ADR presence. Preserve optional applicable TODO/workaround and glossary convention checks without requiring invented ticket references. Assess documentation quality, relevance, adequacy and explanation through self-review; independent evaluation determines actual human comprehensibility. Presence checks stay narrow; no filler solely to satisfy a tool. See [deterministic tooling guidelines](deterministic-tooling-guidelines.md).

**Scope and exceptions.** Apply to the authorized task and relevant capabilities; common proportionality and explicit exceptions apply.

**Verification.** Inspect applicable documentation and language resources.

**Effectiveness evaluation.** Assess independent comprehension.

**Foundational context.** Google engineering practices and design/testing literature inform the rule; the operational policy is original.

## 6. Application security

Security § references are local to this domain. Verify applicable ASVS identifiers and levels against the official v5.0.0 release before experimental freeze. This is a candidate tailored profile, not a conformance claim. SEC-07 remains reserved.

**The status is set per rule, not for the section.** SEC-03 (verification moments, §8) and SEC-06 (exceptions and conformance claims, §9–§10) are normative. SEC-01 (§5), SEC-02 (§6), SEC-04 (§7) and SEC-05 (§4) are experimental: guidance only. The deterministic security checks have their own status in the [tooling guidelines](deterministic-tooling-guidelines.md).

### Security §1 — Purpose and scope

This standard defines how security is incorporated into AI-assisted software development, using OWASP ASVS 5.0.0 as the verification reference. It is a **tailored ASVS profile**: requirements are selected by product risk and architecture, never imposed indiscriminately on every project.

It applies to products that adopt this guideline. The implementer assesses applicable risk, designs and verifies the necessary safeguards, and records evidence within the authorized task. No specialized agents or interactive approval steps are required. Human authority over accepted risk, external claims and final acceptance remains outside autonomous implementation.

Following these rules is not the same as proving ASVS conformance. Conformance is only claimed under §10, with a defined scope and evidence per requirement.

**Product application:** each product records how this standard applies to it (factors, tier, data classes, capabilities, zones, norms) in the supplied requirements, available design or a concise security profile (§5.3). The profile is written by each product and is not part of these guidelines; the [adoption guide](adoption-guide.md#security-profile-of-the-product) lists its contents. Product-specific adoption plans belong in that profile, never in this standard.

### Security §2 — Normative references

| Reference | Pinned version | Location |
|---|---|---|
| OWASP ASVS (requirements CSV) | `v5.0.0` | https://github.com/OWASP/ASVS/releases/tag/v5.0.0_release |
| OWASP Cheat Sheet Series (only the sheets used by §7 mapping) | Official Cheat Sheet Series | https://cheatsheetseries.owasp.org/ |

Local copies are optional and not present in this research repository. Verify applicable identifiers and levels against the official v5.0.0 release before S00 freeze; do not silently substitute anchors.

**Requirement citation format:** `v5.0.0-<chapter>.<section>.<requirement>` (e.g. `v5.0.0-8.4.1`). The version prefix is mandatory because ASVS renumbers requirements between major releases.

### Security §3 — Terms

| Term | Meaning |
|---|---|
| **Tier** | Product security classification: Basic, Standard or High (§5) |
| **Data class** | Category of information that makes a component critical: `secrets`, `personal-data`, `tenant-data` |
| **Capability** | Architectural feature identified in the requirements or actual design that activates ASVS sections (§6.2) |
| **Critical zone** | Component or operation requiring requirements beyond its tier, specific evidence and focused security self-review (§7) |
| **Overlay** | Set of requirements elevated above the tier for a critical zone |
| **Requirement status** | Applies, N/A, Delegated or Own (§6.3) |
| **Scope** | Generated list of applicable requirements per component (§6.5) |
| **Conformance report** | Generated per release: scope × evidence (§8) |

### Security §4 — Precedence of sources (SEC-05)

> **v1.0 status: Experimental (non-normative).** Applied by the operator during setup, not by the implementer; no per-implementation evidence. Re-evaluation pending, in a case with a material security surface. See PoC-002 report 11.

**Decision.** Apply obligations without relaxing them.

**Problem.** Conflicting implementation guidance may weaken protections.

**Operational rules.** Apply the provisions below.

**Scope and exceptions.** Relevant risk, capabilities and obligations; SEC-06 governs exceptions.

**Verification.** Inspect obligations and decision records.

**Effectiveness evaluation.** Assess protection effectiveness and guidance usefulness.

**Foundational context.** OWASP ASVS informs security verification; tailoring and Own rules are project formulations.

1. This standard and **Own** requirements (product or organizational norms).
2. OWASP ASVS 5.0.0 — **what** is verified.
3. Organization-specific stack guidelines (project-defined stack guideline directory) — **how**, for the specific stack. Written on demand, only when a cheat sheet is not enough.
4. OWASP Cheat Sheets — generic **how**.

Rules:
- No guideline or cheat sheet relaxes a requirement.
- A stack guideline may depart from a cheat sheet only when a persistent technical decision under ENG-05 justifies it without relaxing requirements.

### Security §5 — Security tier per product (SEC-01)

> **v1.0 status: Experimental (non-normative).** Applied by the operator during setup; the Basic-tier case gave no contrast. Re-evaluation pending, in a case with a material security surface. The security profile of each product needs its own approval. See PoC-002 report 11.

**Decision.** Classify risk by highest factor and stage.

**Problem.** Averaging risk can omit material protections.

**Operational rules.** Apply the provisions below.

**Scope and exceptions.** Relevant risk, capabilities and obligations; SEC-06 governs exceptions.

**Verification.** Verify factor classification, stage and overlays.

**Effectiveness evaluation.** Assess classification accuracy and proportionality.

**Foundational context.** OWASP ASVS informs security verification; tailoring and Own rules are project formulations.

#### 5.1 Factors

Each product is assessed on four factors. **The highest factor determines the tier.** Factors are never added or averaged.

| Factor | Basic | Standard | High |
|---|---|---|---|
| **F1 Exposure** | Internal network or organization users only | Internet, authenticated users | Internet with transactional functions or open registration |
| **F2 Data** | Synthetic or public | Personal | Sensitive under applicable law, financial, or third-party credentials |
| **F3 Incident impact** | Operational nuisance | Relevant reputational or operational impact | Financial, legal or contractual impact |
| **F4 Architecture and privileges** | Single-tenant, no privileged integrations | Third-party integrations with own tokens | Multitenant with third-party data, or agents acting on customer systems in production |

#### 5.2 Target level by product stage

| Tier | Before production launch | From production launch |
|---|---|---|
| Basic | Applicable L1 | Applicable L1 |
| Standard | Applicable L1 | L2 for transversal chapters and security-critical components; L1 elsewhere |
| High | L2 for transversal chapters and security-critical components; L1 elsewhere | L2 throughout applicable scope |
| Normative or contractual obligation | Required level (never lower mandatory protections) | Required level (never lower mandatory protections) |

This is a candidate tailored project matrix, not an official OWASP tier classification. Apply applicable critical-zone overlays at every tier and stage. L3 applies only when explicitly required by a norm or contract; record its source.

**Transversal chapters** (product-wide L2 when the tier/stage matrix specifies transversal L2): V12, V13, V15, V16, and V3 when the product has a web frontend.

**Component-scoped chapters** (L2 in security-critical components when the matrix specifies critical-component L2; throughout applicable scope when the matrix specifies full L2): V1, V2, V4, V5, V6, V7, V8, V9, V10, V11, V14, V17.

**Security-critical component or operation:** one that stores, processes or transmits a critical data class (`secrets`, `personal-data`, `tenant-data`), or whose privileges, irreversible effects or ability to compromise other components materially affect confidentiality, integrity, availability or isolation. Distinguish security criticality from functional criticality (essential business capability) and technical criticality (stability, evolution or reliability). They may overlap; record the relevant reasons without mandatory tags or new components. Apply the relevant classification to risk-based testing, encapsulation, error handling and refactoring (D-05, D-06, D-07, RF-02).

#### 5.3 Rules

1. **Scope:** the tier is set per product and inherited by its repositories. A component may be raised (critical zone), never lowered.
2. **Granularity:** identify criticality at the relevant component or operation level. Do not create a new component solely to classify risk.
3. **Proofs of concept:** Basic only with synthetic data and when all four risk factors support Basic. A PoC using real customer data is at least Standard; synthetic data does not lower a higher exposure, impact or privilege classification. Stage does not reduce assessed risk.
4. **Mandatory reclassification** when any of these occurs: new data class, exposure to the Internet, becoming multitenant, a new privileged-token integration, or a contract that requires a level. Periodic reconfirmation follows authorized product policy.
5. **Assessment:** derive F2 and F3, applicable legal, regulatory, contractual, organizational and technical norms (e.g. ISO, PCI DSS), and data classes from authorized inputs. Assess F1 and F4, actual capabilities and criticality, and translate applicable obligations into requirements (§6). Record the resulting tier and supporting evidence. Do not invent obligations or lower risk to avoid checks; report uncertainty and any decision outside authorization.
6. **External wording:** "Standard" is an internal category. Externally it is described only as defined in §10.

### Security §6 — Applicable requirements (SEC-02)

> **v1.0 status: Experimental (non-normative).** No contrast in a low-risk case, and its verification is an ASVS review rather than a deterministic check. The deterministic rules that implement it (DT-038, DT-040) are normative. See PoC-002 report 11.

**Decision.** Derive applicable requirements from actual capabilities and risk.

**Problem.** Indiscriminate or incomplete profiles produce false assurance.

**Operational rules.** Apply the provisions below.

**Scope and exceptions.** Relevant risk, capabilities and obligations; SEC-06 governs exceptions.

**Verification.** Verify scope, versioned IDs, delegation and gaps.

**Effectiveness evaluation.** Assess omitted or irrelevant requirements.

**Foundational context.** OWASP ASVS informs security verification; tailoring and Own rules are project formulations.

#### 6.1 Unit of applicability

Applicability is decided per **ASVS section**. If a capability is absent, its sections are N/A and the absent capability is the justification. A written justification is required only when a single requirement is N/A inside an active section.

#### 6.2 Capability profile

| Capability | Sections activated |
|---|---|
| *Core — always* | V1.1–1.3, V1.5 · V2 · V8.1–8.3 · V11.3–11.5 · V12.1–12.2 · V13.1, V13.3, V13.4 · V14.1–14.2 · V15.1–15.3 · V16 |
| `web-frontend` | V3, V14.3 |
| `api` | V4.1–4.2 |
| `graphql` | V4.3 |
| `websocket` | V4.4 |
| `file-handling` | V5 |
| `local-auth` | V6.1–6.7 |
| `external-idp` | V6.1, V6.3, V6.8, V7.6 |
| `stateful-session` | V7.1–7.5 |
| `self-contained-tokens` | V9 |
| `oauth-client` | V10.1, V10.2 |
| `oidc-client` | V10.1, V10.5 |
| `resource-server` | V10.1, V10.3 |
| `authorization-server` | V10.4, V10.6, V10.7 — discouraged; prefer delegation |
| `multitenant` | V8.4 |
| `service-to-service` | V12.3, V13.2 |
| `custom-crypto` | V11.1–11.2, V11.6–11.7 |
| `unmanaged-code` | V1.4 |
| `webrtc` | V17 |
| `llm-agent` | No ASVS section; activates the `llm-agent` zone (§7) |

Apply the tier and stage matrix (§5) to activated sections, then applicable critical-zone overlays and own obligations. Absent capabilities exclude only their specific requirements, not applicable core obligations. Delegated capabilities require configuration evidence; an applicable unmet requirement is never N/A. Own or mandatory normative/contractual requirements cannot be relaxed by the matrix. Record the resulting applicable scope and verification evidence.

#### 6.3 Requirement status

| Status | Meaning | Evidence |
|---|---|---|
| **Applies** | Applicable to the product; verification status recorded separately | Per §8 |
| **N/A** | Capability absent, or justified exception inside an active section | Capability profile or written justification |
| **Delegated** | Fulfilled by a provider (IdP, PSP, cloud platform) | Evidence that the provider is **correctly configured**, reviewed on material changes and according to authorized policy (§9). Delegated is never N/A |
| **Own** | Required by a product or organizational norm and not covered by ASVS | Verified like an ASVS requirement; cites the norm |

Example: with an external IdP, password-policy requirements (V6.2) are Delegated, assertion-signature validation (V6.8) Applies, and SAML-specific requirements are N/A when only OIDC is used.

#### 6.4 Documentation requirements

Use existing artifacts, or concise evidence proportional to the task:

| ASVS section | Artifact |
|---|---|
| V2.1 | Requirements and acceptance criteria |
| V14.1 | Data classes and technical protection |
| V5.1, V6.1, V7.1, V8.1, V11.1, V13.1, V15.1, V16.1 | Relevant design specification or decision records |

#### 6.5 Sources and derived artifacts

Distinguish versioned standards and references, authorized requirements and data classes, actual capabilities and risk classification, exception records, applicable requirement scope, and verification evidence. Use existing repository conventions; no mandatory file names, repository topology or architecture model. Derive the scope and focused checklist from source facts. A conformance report, when required, is a versioned or immutable delivery artifact.

#### 6.6 Maintenance rules

1. Correct erroneous derived scope at its source and regenerate it when automated derivation is available.
2. Update affected scope and evidence with the corresponding change.
3. Reassess material scope changes and record their rationale.
4. Link evidence to versioned requirement IDs (for example, an existing test marker).
5. Record the implementation snapshot, guideline version and ASVS version in any conformance report.

#### 6.7 Scope determination

Determine applicable scope manually or with existing authorized tooling. A scope generator is not a prerequisite; do not build one merely to apply these guidelines. Automated generation may be adopted separately.

### Security §7 — Critical zones (SEC-04)

> **v1.0 status: Experimental (non-normative).** Idempotency passed, but in the supply-chain zone the setup itself introduced dependencies with advisories and did not detect them, and a later third-party analysis found supply-chain findings in its scripts (PoC-002 report 13). Re-evaluation pending, after the DT-010, DT-036 and DT-038 corrections. See PoC-002 report 11.

**Decision.** Enforce critical-zone guarantees using suitable mechanisms.

**Problem.** Critical operations need targeted evidence.

**Operational rules.** Apply the provisions below.

**Scope and exceptions.** Relevant risk, capabilities and obligations; SEC-06 governs exceptions.

**Verification.** Verify applicable zone safeguards and minimum evidence.

**Effectiveness evaluation.** Assess security defects, residual risk and effort.

**Foundational context.** OWASP ASVS informs security verification; tailoring and Own rules are project formulations.

Identify affected critical zones from actual requirements and code. Apply each zone's overlay and own rule when that zone exists, regardless of product tier or stage; absent zones do not trigger unrelated controls. Perform focused self-review and collect the specified minimum evidence; no tags or approval gate are required.

| Zone id | ASVS anchor | Elevated regardless of tier | Own rule | Minimum evidence |
|---|---|---|---|---|
| `authn` (incl. sessions) | V6, V7, V9, V10 client roles | — | Prefer an external IdP when it reduces risk and complexity; no mandatory integration | Test: invalid or expired token rejected; logout invalidates applicable sessions |
| `authz` | V8.1–8.3, V15.3.3 | V15.3.3 | Deny by default; object-level checks at a trusted non-bypassable boundary | Role × action test; IDOR test |
| `tenancy` | V8.4.1 | **V8.4.1 in every tier** | Resolve and validate authorized tenant context at a trusted boundary; client identifiers are requests, never authority. Enforce isolation on every relevant access path using filters, row-level security, separate stores or equivalent mechanisms. applicable organizational multitenancy norms apply as Own | **Cross-tenant test:** tenant A cannot read or modify tenant B data |
| `secrets` | V13.3.1–13.3.2, V13.4.1 | **V13.3.x in every tier** | Secure secret management and least-privilege authentication using vaults, managed identity or equivalent mechanisms. No secret values in code, configuration, logs or prompts; safe references permitted. Customer-provided keys are customer secrets, isolated per tenant | Secret scanning + configuration evidence |
| `sensitive-data` | V14, V15.3.1, V16.5.1 | V14.2.x | Data minimization. No sensitive data in logs or LLM prompts unless declared | Response-shape test; log-redaction test |
| `payments` | V2.3.2–2.3.4, V16.3 | V2.3.3, V2.3.4 | **A PSP is mandatory; card data is never handled.** Amounts computed server-side; webhook signatures validated where present and required by provider contract | Tampered-amount test; invalid-signature webhook test |
| `idempotency` | None | — | Minimal rule: assess relevant internal and external effects, duplicate/concurrent execution and partial failure; ensure safe repetition where required by contract (D-06). Use natural idempotency, keys, unique identifiers or equivalent deduplication as appropriate; explicitly protect financial operations. Reconcile uncertain external outcomes or avoid unsafe retries. A comprehensive reliability standard is outside this guideline | Duplicate-request test |
| `supply-chain` (transversal) | V15.1.1, V15.2.1, V15.1.2 | V15.1.2 (SBOM) | Use verified reproducible dependencies and ecosystem-appropriate declared sources and lockfiles or equivalents. Any package suggested by AI is verified to exist and be maintained before it is added | SCA report + applicable dependency reproducibility evidence |
| `llm-agent` | None (see SEC-07) | V1 and V2 applied **to LLM output** | Interim until SEC-07: model output is untrusted input; agent tokens follow least privilege; irreversible external actions require explicit prior human authorization; absent authorization, do not execute them and report the limitation | Test showing model output is validated |

**Cheat sheet mapping:** the official OWASP index (ASVS 5.0-based) is the base. Gaps are filled explicitly: *Business Logic Security* for V2.1/V2.3, *Third Party Payment Gateway Integration* for `payments`. `idempotency` uses its own rule; `llm-agent` remains interim pending SEC-07.

### Security §8 — Verification moments (SEC-03)

**Decision.** Verify relevant safeguards during development and before delivery.

**Problem.** Unsupported self-declaration conceals failures.

**Operational rules.** Apply the provisions below.

**Scope and exceptions.** Relevant risk, capabilities and obligations; SEC-06 governs exceptions.

**Verification.** Inspect actual checks and requirement-linked evidence.

**Effectiveness evaluation.** Assess defect detection, correction and effort.

**Foundational context.** OWASP ASVS informs security verification; tailoring and Own rules are project formulations.

| Moment | Verification | Candidate ongoing control profile |
|---|---|---|
| Design | Identify affected capabilities, zones and security acceptance criteria | Record applicable scope |
| Development | Apply relevant requirements; run available secret scanning | Existing authorized secret scanning |
| Pre-delivery | Self-review critical zones, run authorized secret scanning and dependency checks, collect requirement-linked evidence | Secret scanning and SCA block introduced findings under the approved policy; tuned SAST and evidence-presence checks may be added |
| Release, if applicable | Report scope × evidence and validity of Delegated evidence | Informative report; extended profile blocks production release when applicable critical requirements lack evidence and no approved exception exists |
| Periodic, for ongoing products | Assess dependency alerts, risk review, tier reconfirmation and penetration testing according to authorized policy and risk | Formal schedule if authorized |

At delivery, list applicable critical zones, requirement IDs and actual evidence. Self-declaration is not evidence. Do not claim success for an unmet security requirement. No production release, institutional gates, periodic process or penetration-testing infrastructure is required for a bounded implementation unless explicitly authorized.

### Security §9 — Exceptions (SEC-06)

**Decision.** Keep exceptions and claims under human authority.

**Problem.** Unapproved risks and unsupported claims create false assurance.

**Operational rules.** Apply the provisions below.

**Scope and exceptions.** Relevant risk, capabilities and obligations; SEC-06 governs exceptions.

**Verification.** Inspect authorization, expiry and supporting evidence.

**Effectiveness evaluation.** Assess accuracy and reviewability of risk decisions.

**Foundational context.** OWASP ASVS informs security verification; tailoring and Own rules are project formulations.

Record exceptions using the existing project convention or a concise delivery record.

| Type | Meaning | Approval | Validity |
|---|---|---|---|
| **N/A (single requirement)** | Requirement does not apply inside an active section | Evidence-based applicability determination; report it for final review | No expiry; revisited if the component changes |
| **Delegated** | Fulfilled by a provider | Evidence of correct configuration; report for final review | Evidence reviewed whenever the provider or its configuration changes and according to authorized product policy |
| **Accepted risk** | Requirement *Applies* and is **not met** | **The human only.** Use only previously authorized risk acceptance; otherwise report unmet requirements and proposed mitigation without accepting risk | Explicit expiry based on risk, obligations and authorized policy; renew or close only with human authorization |

**Accepted-risk record fields:** requirement ID, component, reason, compensating control, risk (high / medium / low), closure plan, human authorization and expiry date (mandatory).

**Not eligible for accepted risk in production:** `secrets` (V13.3.x), `tenancy` (V8.4.1), and the PSP rule in `payments`.

**Vulnerability-gate exceptions** follow the same policy and are recorded in existing authorized SCA configuration or delivery evidence.

**Ongoing review:** follow authorized product policies using existing processes; no universal schedule.

### Security §10 — Conformance claims (SEC-06)

OWASP does not certify vendors or software. Only the following claims are allowed. English and Spanish wording below are project-permitted claim formulations, not OWASP-issued official translations.

| Official claim (EN) | Official translation (ES) | Condition |
|---|---|---|
| Developed following OWASP ASVS 5.0.0 guidelines | Desarrollado siguiendo lineamientos de OWASP ASVS 5.0.0 | This standard applied; no report required |
| Aligned with OWASP ASVS 5.0.0 Level 1 (self-assessment) | Alineado con OWASP ASVS 5.0.0 L1 (autoevaluación) | Release report with every applicable L1 requirement evidenced; exceptions listed |
| Aligned with OWASP ASVS 5.0.0 Level 1 plus selected Level 2 requirements (self-assessment) | Alineado con OWASP ASVS 5.0.0 L1 + requisitos L2 seleccionados (autoevaluación) | Standard tier; the selected L2 requirements are listed |
| Verified against OWASP ASVS 5.0.0 Level 2 (self-assessment) | Verificado contra OWASP ASVS 5.0.0 L2 (autoevaluación) | Release report with the full applicable L2 scope evidenced |
| … with independent verification | … con verificación independiente | Additionally, a third-party assessment (penetration test or audit) |

Rules:
1. Every claim states version, level, scope (product or components), date and verification type.
2. **Only the human authorizes external claims.**
3. "Certified" and "OWASP compliant" are never used.
4. Contracts offer the conformance report (under NDA if needed), never a certification.
5. A credible report includes scope, every requirement checked, exceptions and N/A items.

### Security §11 — Language and licensing

#### 11.1 Language

| Plane | Language |
|---|---|
| Standards and reference content | Language of the original source. This standard is an ASVS profile, so it is written in English |
| Product plane (conformance report, external claims) | Product language (the customer's), using the project-approved wording of Security §10 |
| Code layer | English |
| Requirement IDs and ASVS excerpts | Never translated |

#### 11.2 Licensing

- OWASP ASVS and the OWASP Cheat Sheet Series are licensed under **CC BY-SA 4.0**.
- Copies in the versioned OWASP reference directory are **verbatim and unmodified**, accompanied by the license text and an `ATTRIBUTION.md` stating source, version or commit, retrieval date and "unmodified".
- If derived scope reproduces or adapts ASVS text, its header carries attribution, the CC BY-SA 4.0 notice and a statement of changes. It travels with that notice when shared with third parties (e.g. a customer's canonical repository).
- Keep redistributed OWASP material separate from original guidelines; reference by identifier and official source.

#### 11.3 Embedded copies

A platform or agent may embed a copy of this standard (e.g. as agent knowledge) so it can apply it to the products it works on. An embedded copy:

1. Pins an exact version of this standard and is never modified locally.
2. Is updated only through a deliberate, human-approved change when a new version is published.
3. Carries the OWASP references and attribution it depends on (§11.2).
4. Feeds improvements back to this source standard; it never diverges from it.

### Security §12 — Candidate implementation profiles

| Milestone | Included |
|---|---|
| Initial adoption profile | Tier classification; capability profile; applicable zones; delivery evidence; authorized secret scanning and SCA; informative release report if applicable; manual scope when generation is unavailable |
| Extended automated control profile | Optional scope automation and stale-scope check; tuned SAST; automatic evidence-existence check; blocking release gate for critical components; formal periodic schedule |

These implementation profiles require explicit adoption approval. This document does not activate controls or establish ASVS conformance. The interim `llm-agent` rules apply; a comprehensive LLM risk and idempotency policy is not specified here.


**Decision.** Apply risk-based security requirements and effective guarantees, not technology mandates.

**Problem.** Uniform controls can omit material risks or impose irrelevant complexity.

**Scope and exceptions.** Relevant risk, capabilities and obligations; SEC-06 governs exceptions. No autonomous risk acceptance.

**Verification.** Confirm applicable versioned ASVS identifiers and level, verify safeguards and retain evidence. Distinguish Own rules and external obligations.

**Effectiveness evaluation.** Independently assess security defects, protection effectiveness and effort; no PoC conformance claim.

**Foundational context.** ASVS and OWASP Cheat Sheets inform verification; tiers, stage matrix and overlays are original formulations.

## 7. Engineering workflow and delivery

### ENG-02: Change review and delivery readiness

**Decision.** Perform focused self-review.

**Problem.** Unreviewed changes increase risk.

Apply Google's code-health principle: prefer changes that improve overall code health rather than demanding perfection. The implementer reviews its own work and corrects findings before delivery.

**Focused review:** identify technical and functional criticality from requirements, code and available design. Review affected critical components, public contracts, module boundaries and material metric regressions. Record findings, alternatives and rationale when significant; do not require a specific architecture model, labels, approval gate or role.

| Type | Content | Review focus |
| --- | --- | --- |
| Technical | Refactoring, infrastructure, internal change | Behavior preservation, design impact, applicable checks |
| Functional | Implements or changes acceptance criteria | Acceptance evidence, behavior, design impact, applicable checks |

- Keep changes small and cohesive; a large change warrants review of decomposition and scope.
- Classify changes by actual content, not to evade verification.
- Approximately 400 changed lines is a review warning, not an automatic limit or reason to fragment coherent work.
- Complete self-review and applicable checks before delivery. No interactive human or separate agent approval is required for authorized decisions; final acceptance is external to implementation.

**Scope and exceptions.** Apply to the authorized task and relevant capabilities; common proportionality and explicit exceptions apply.

**Verification.** Inspect critical paths and evidence.

**Effectiveness evaluation.** Assess code health.

**Foundational context.** Google engineering practices and design/testing literature inform the rule; the operational policy is original.

### ENG-03: Delivery evidence and focused self-review

> **v1.0 status: Normative (corrected).** Correction: accepted signals and decisions are kept in a persistent record. In PoC-002 their only copy was in the per-delivery evidence, which later deliveries overwrote. See PoC-002 report 11.

**Decision.** Provide concise evidence proportionate to the task.

**Problem.** Fixed templates and self-declarations impose overhead without proving quality.

**Operational rules.** State scope, affected changes and purpose, acceptance criteria linked to actual evidence, verification results and material limitations, risks or deviations. Mark unverified criteria pending. Include relevant build/run instructions, evolution impact, diagnosis and before/after evidence, refactoring diffs, architecture decisions and critical-zone evidence as applicable. Reference persistent documentation without duplicating it. Assess functionality, complexity, behavioral testing, readability, scope and maintainability; correct findings before delivery. A developer should understand, diagnose, verify and modify the software independently of its generating AI with proportionate effort. No fixed 30-minute limit, binary checklist or mandatory sections.

**Persistent record of accepted signals and decisions.** Keep accepted review signals (DT-001, DT-002, DT-004, DT-005), justified exceptions and significant design decisions in a persistent location that later deliveries extend instead of replacing, such as a section of the main README or a decisions file. Delivery evidence references that record; it is never the only copy of a justification.

**Scope and exceptions.** Any suitable concise format; no PR required.

**Verification.** Inspect requirements, diffs and actual checks; disclose gaps.

**Effectiveness evaluation.** Independent R01/R02 after freeze, no self-scoring.

**Foundational context.** Google code-health guidance informs review; delivery policy is original.

### ENG-07: Restore a stable baseline

**Decision.** Recover stable states safely.

**Problem.** Failures contaminate later changes.

When a change breaks a previously passing build or required test suite, identify the cause, revert the offending change or fix forward if the correction is trivial and safe. Re-run relevant checks before continuing. Preserve evidence of the failure and recovery, including outstanding work if the change cannot be safely restored.

Avoid unstable baselines where feasible. Restore a prior stable state or correct directly using authorized mechanisms; preserve unrelated valid work. Shared integration requires authorization. No Git or additional recovery infrastructure required.

**Exceptions:** diagnose flaky tests under ENG-04 and external service drift under ENG-08 rather than automatically attributing every failure to the code change.

**Scope and exceptions.** Apply to the authorized task and relevant capabilities; common proportionality and explicit exceptions apply.

**Verification.** Re-run affected checks and retain evidence.

**Effectiveness evaluation.** Assess recovery effort.

**Foundational context.** Google engineering practices and design/testing literature inform the rule; the operational policy is original.

## 8. Deterministic operationalization

### ENG-06: Candidate automated quality checks

> **v1.0 status: Normative (corrected).** Correction: the blocking rule for vulnerabilities now states where the audit runs and what an environment without advisory access reports. In PoC-002 the rule could not be met offline. Before the setup is frozen, its own scripts and dependencies pass static and dependency analysis: a third-party analysis found supply-chain findings in the setup's checks script (PoC-002 report 13). Suppressions must carry a verifiable reason. Optional consumption optimization: run the full battery and coverage once before delivery. See PoC-002 report 11.

**Decision.** Use authorized existing tools.

**Problem.** Mechanical compliance is not proof of quality.

Use existing deterministic tools for mechanical rules when authorized. The following blocking/warning classification is a candidate profile for ongoing integration, not a requirement to build new gates. In autonomous implementation, run applicable authorized checks, correct findings and report unresolved failures; never suppress a check merely to claim success.

| Check | Level |
| --- | --- |
| Lint | Blocks |
| Types | Blocks |
| Architecture boundaries | Blocks |
| Secrets | Blocks |
| Ratchet regression | Blocks only if explicitly authorized and scoped |
| High or critical vulnerabilities | Blocks, with conditions (below) |
| Formatting | Warns (drift) |
| Function length, baseline debt | Warns |
| Flakiness | Warns (metric) |

- **Ratchet:** where explicitly authorized, freeze current violations in the defined scope; the count may only decrease. For size, scope only confirmed structural debt (RF-04). Otherwise use baseline comparisons and threshold warnings as review signals, not mandatory blocks (D-01/RF-03).
- **Vulnerabilities:** Identify applicable vulnerabilities using authorized tools; assess impact, exposure and scope, correct within authorization and report unresolved findings. No vendor fix does not imply acceptable risk. Risk acceptance follows SEC-06. Recurring scans, tickets, deadlines and blocking policies require separate authorization.
- **Where the vulnerability audit runs:** run it where advisory data is reachable, at least when preparing or freezing the project setup or template and in continuous integration when available. The blocking level applies there. An environment without advisory access reports the audit as `NOT RUN`, never as clean, and does not block on the missing data; the next audit with access covers it. Before the setup is frozen, it passes this audit and a static analysis of what it adds: every dependency, including those of the tools added for any DT check (DT-036), and every script or configuration file, such as the checks entry point or an installation script (DT-038). Each finding is corrected or recorded with a reason before the freeze.
- **Suppressions:** every inline suppression of a check names the rule and states a written reason on the same line. An automated check reports suppressions without a reason (DT-025, DT-038).

- **Duplication:** duplication checks exclude tests, so they don't fight DAMP (ENG-04).

**Scope and exceptions.** Apply to the authorized task and relevant capabilities; common proportionality and explicit exceptions apply.

**Verification.** Apply companion DT checks and record limitations.

**Effectiveness evaluation.** Assess incremental benefit and cost.

**Foundational context.** Google engineering practices and design/testing literature inform the rule; the operational policy is original.

See [Deterministic Tooling Guidelines](deterministic-tooling-guidelines.md) (same version). Use deterministic, interpretive or hybrid mechanisms; no new institutional gates. S00 derives and verifies configurations after case selection.

## 9. Foundations and attribution

These references provide technical foundations. **They are not the authors of D-01–D-10 or of the author's original candidate thresholds.**

- John Ousterhout, *A Philosophy of Software Design*; [Talks at Google](https://www.youtube.com/watch?v=bmSAYlu0NcY); [APoSD vs. Clean Code discussion](https://github.com/johnousterhout/aposd-vs-clean-code).
- Robert C. Martin, *Clean Code*, and contributions to the APoSD/Clean Code discussion.
- Python [PEP 8](https://peps.python.org/pep-0008/) and [PEP 257](https://peps.python.org/pep-0257/); [Pylint `too-many-lines`](https://pylint.readthedocs.io/en/stable/user_guide/messages/convention/too-many-lines.html).
- [ESLint `max-lines`](https://eslint.org/docs/latest/rules/max-lines); [TypeScript Handbook](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html).
- Google Testing Blog, [Code Coverage Best Practices](https://testing.googleblog.com/2020/08/code-coverage-best-practices.html).
- [ISTQB CTFL v4.0](https://www.istqb.org/certifications/certified-tester-foundation-level-ctfl-v4-0/) — test-design techniques.
- Martin Fowler, [Mocks Aren't Stubs](https://martinfowler.com/articles/mocksArentStubs.html) and [Refactoring Catalog](https://refactoring.com/catalog/) — technical background.
- OWASP [Web Security Testing Guide](https://owasp.org/www-project-web-security-testing-guide/) — relevant security-testing guidance.

**Attribution note.** D-01–D-10, T01–T12, the preventive 80% file-review trigger, the 80%/90% testing targets, and the early executable architecture approach are original formulations by Roberto Camacho. Respect applicable licenses; precise references only where implementation or verification requires them.


Additional foundations: [Fowler workflows](https://martinfowler.com/articles/workflowsOfRefactoring/), [Google Engineering Practices](https://google.github.io/eng-practices/), [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457), [Google AIP-193](https://google.aip.dev/193), [ASVS 5.0.0](https://github.com/OWASP/ASVS/releases/tag/v5.0.0_release).
