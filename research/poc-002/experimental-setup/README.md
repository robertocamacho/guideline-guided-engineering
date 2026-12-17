# Historical experimental setup

These materials describe the setup used in PoC-002 with v0.3. The archived scripts, configuration and dependency versions document the conditions of execution, including observed limitations.

| Artifact | Evidence |
|---|---|
| Guidelines used in V3 | [Engineering and deterministic guidelines v0.3](guidelines-v0.3/README.md) |
| Stage prompts and model settings | [Prompts](prompts/) and [CLI configuration](cli/) |
| Conventional stack | [V2 configuration](treatments/v2/stack/) |
| Guideline-specific stack | [V3 setup](treatments/v3/setup/README.md), [coverage matrix](treatments/v3/setup/guideline-coverage.md), [S00 record](treatments/v3/setup/s00-record.md) |
| Instructions actually delivered | [AGENTS.md](treatments/v3/setup/instructions/AGENTS.md) and [CLAUDE.md](treatments/v3/setup/instructions/CLAUDE.md) |
| Acceptance and equivalence | [Harness tests](acceptance/) and [preflight harness summaries](preflight/harness/) |
| Setup validation and freeze | [Initial results](treatments/v3/setup/validation/evidence/results-initial.json), [closure results](treatments/v3/setup/validation/evidence/results.json) and [historical manifest](treatments/v3/setup/setup-manifest.json) |

The original setup manifest records the full bundle at freeze, including the historical fixture validator whose recorded results are included here. The distribution manifest records the subset in this package, including documentation adapted for navigation. One third-party contact address was removed from npm deprecation metadata. Dependency versions and integrity fields are unchanged. Historical instruction files contain virtual paths from the isolated execution environment.

Preflight validated 26 trigger or clean checks at closure, versus 25 in the initial check. It also checked acceptance against a synthetic reference, including read-only persistence, restart persistence and equivalence for S03. During scored execution, the offline dependency-advisory lookup was unavailable. See [execution notes](../methodology/execution-notes.md) for the toolchain change and other deviations, and [report 12](../reports/en/12-deterministic-guidelines.md) for setup effort and limitations.
