# PoC-002 — Execution plan

**Status:** Implementation executed under human authorization of the approved commits (2026-12-07 → 2026-12-08 UTC); authorized operational deviations and the closure are recorded in the [execution closure](execution-notes.md). R01, R02 and unblinding pending. Readiness: [preflight evidence](../experimental-setup/README.md).

## 1. Approved configuration

| Item | Value |
|---|---|
| Generators | GPT-6.1 Sol in Codex CLI (`gpt-6.1-sol`, `model_reasoning_effort="high"`); Claude Sonnet 5.5 in Claude Code (`claude-sonnet-5-5`, `--effort high`) |
| R01 | Claude Opus 5.5 in Claude Code (`claude-opus-5-5`, `--effort high`), one fresh session per neutral ID |
| R02 | Roberto Camacho (human), Phase A then Phase B |
| Design | 2 generators × 3 treatments × 2 complete rounds = **12 implementations**, 3 stages each = **36 stages** |
| Primary contrast | V3 vs V2 within each generator; V1 against the minimum verdict; V2 vs V1, V3 vs V1 and cross-generator consistency are secondary |
| Model policy | No automatic escalation, no fallback model, no substitution of model or effort. Every attempt is checked against the **effective** model and effort recorded by the CLI itself (Codex rollout `turn_context`; Claude transcript `api-request` parameters); a mismatch or an unobservable value makes the cell non-comparable (`usage.py`) |
| Human assistance | None during implementation. Operator actions are limited to staging, launching, infrastructure recovery, capture and freezing |

GPT-6.2 Sol was removed from the design at the preflight closure: the ChatGPT account cannot use it in Codex (`model_not_in_accessible_catalog`), as in PoC-001.

## 2. Frozen toolchain and environment (preflight host)

| Component | Version or identifier |
|---|---|
| Codex CLI | 0.160.1 |
| Claude Code | 2.1.332 |
| Host | Ubuntu 26.04.1 on WSL2 (kernel 6.18.58.1), bubblewrap 0.11.1 (unprivileged user namespaces, overlayfs) |
| socat (Claude Code sandbox) | 1.8.1.1-1ubuntu0.1 with libwrap0 7.6.q-36build2, installed in user space by `install-socat.sh` (pinned SHA-256; no root) |
| Python / uv | CPython 3.12.15 (uv-managed) / uv 0.12.23 |
| Node / npm | 22.23.3 / 10.9.9 |
| Engineering stacks | [V2 stack](../experimental-setup/treatments/v2/stack) and [V3 stack](../experimental-setup/treatments/v3/setup/configuration/stack), pinned by `uv.lock` and `package-lock.json` |
| Common dependency cache | Template `07b4d258…6185155` (14,964 files): V2 and V3 locks, the offline catalog resolved at warm time (122 Python and 920 npm packages), pip wheelhouse, Chromium 1255 (template.json) |
| Acceptance harness | httpx 0.28.1, pytest 9.0.3, Playwright 1.65.2 with Chromium build 1255 ([lock](../experimental-setup/acceptance/uv.lock)) |

## 3. Tariffs (frozen 2026-12-06, USD per million tokens)

| Model | Uncached input | Cache write | Cache read | Output | Source |
|---|---:|---:|---:|---:|---|
| `claude-sonnet-5-5` | 2.00 | 2.50 (5 min) · 4.00 (1 h) | 0.10 | 10.00 | platform.claude.com/docs/en/about-claude/pricing, read 2026-12-06 |
| `claude-opus-5-5` | 4.00 | 5.00 (5 min) · 8.00 (1 h) | 0.20 | 20.00 | same |
| `gpt-6.1-sol` (Standard, ≤ 272K input) | 2.00 | 2.50 (30 min) · 5.00 (12 h) | 0.10 | 10.00 | developers.openai.com/api/docs/pricing, read 2026-12-06 (page undated) |
| `gpt-6.1-sol` (Standard, > 272K input) | 4.00 | 5.00 · 10.00 | 0.20 | 15.00 | same |

Accounting in `usage.py`: Claude usage is summed over every turn of a session (a background-task notification can start another turn) and must match the CLI's cumulative `total_cost_usd` within 2 %. Claude cache writes use the reported 5-minute/1-hour split. Codex reports no cache writes, so Codex cost uses uncached input, cached input and output at short-context rates; per-request long-context pricing cannot be reconstructed from aggregated counters (stated limitation). Both providers are used through subscriptions (ChatGPT **Plus** for Codex; claude.ai **Pro** for Claude Code), so tariffs give a **reference API cost**, not the amount billed.

## 4. Treatment inputs

| Input | V1 | V2 | V3 |
|---|---|---|---|
| Prompt ([common](../experimental-setup/prompts/common.md) + stage + treatment paragraph) | [v1](../experimental-setup/prompts/v1.md) | [v2](../experimental-setup/prompts/v2.md) | [v3](../experimental-setup/prompts/v3.md) |
| Requirements and seed | Same | Same | Same |
| Workspace at S01 | Empty | [V2 stack](../experimental-setup/treatments/v2/stack) | [V3 stack](../experimental-setup/treatments/v3/setup/configuration/stack) incl. `quality/checks.sh` |
| Session instructions | None | None | `AGENTS.md` in `CODEX_HOME` / `CLAUDE.md` in `CLAUDE_CONFIG_DIR` (byte-identical) |
| `/guidelines` (read-only) | Absent | Absent | Canonical guidelines, DT guidelines, [security profile](../experimental-setup/treatments/v3/setup/asvs-applicability.md) |
| `/baseline` (read-only) | Previous frozen snapshot of the same cell (empty at S01) | Same | Same |
| Dependency cache and catalog | Same frozen template, copy-on-write per stage; `catalog.md` lists every available package and version | Same | Same |

**Offline dependency constraint (all treatments, both generators).** Shell commands have no external network. Dependencies come only from the common frozen cache. V1 keeps its freedom of choice within it: the catalog adds the common FastAPI, SQLAlchemy/SQLModel, testing, linting, React, Vite, testing-library, Playwright, Jest, Tailwind and similar packages, resolved to their newest releases at warm time, to the V2 and V3 locks; uv, pip and npm work unpinned against it, as do `npm create vite`, `uv init` and `python -m venv` (closure checks O1–O9). A package or version outside the catalog is unavailable to every treatment alike. The catalog does not label which packages come from which stack.

## 5. Procedure

All operator commands run outside the research checkout. `RUN` is a private directory (mode 0700) on a disk with room for 36 stage overlays (not a small tmpfs).

1. **Tools.** `bash orchestrator/install-socat.sh` when the host has no `socat` (fail-closed otherwise: Claude stages refuse to start).
2. **Cache template.** Use the frozen template (`P2_CACHE_TEMPLATE`), or rebuild it with `bash orchestrator/warm-cache.sh TEMPLATE` and record its new digest in `offline-catalog/template.json` before authorization. Every launch verifies it against its manifest; scored launches also against the frozen digest.
3. **Plan.** `python3 orchestrator/plan.py create RUN` writes the randomized order (`RUN/run-order.json`) and private R01/R02 key files. The order randomizes generator order per round and interleaves the three cells of a generator, keeping S01→S02→S03 within a cell. An S03 drawn before the third S02 in its generator and round is deferred until immediately after that S02. Deferred stages retain their original relative order, and the original random draws and blind ID generation use the same seed. For an existing run, retain the original order privately, preserve the completed prefix and the seed and blind ID files, and record the corrected order, changed positions and experimental deviation before obtaining authorization for the revised commit.
4. **Approval.** The human writes `RUN/approval.txt` with `authorize=POC-002` and `approved_commit=<commit>`. `run-stage.sh` refuses scored rounds otherwise, or when the PoC-002 or specs tree is dirty.
5. **Launch-time checks, before each stage.** Claude access token valid for at least 30 minutes (enforced by `run-stage.sh` before each stage; lowered from 6 hours to 60 minutes and then to 30 minutes by authorized operational deviations during the run (2026-12-07) to use available capacity without disproportionate preventive waits; an authentication failure during an attempt is handled as an infrastructure failure under section 7; `P2_CLAUDE_CREDENTIALS` must be the operator's real credential file so rotated tokens are kept); `python3 orchestrator/usage.py quota RUN` shows the latest window state per tool (section 7, scheduling).
6. **Each stage, in plan order.** `P2_CACHE_TEMPLATE=… stage.py RUN GEN ROUND VARIANT STAGE` → `run-stage.sh STAGE_DIR 1` → `usage.py attempt` (issues must be empty; observations, such as a non-existent tool name the CLI refused without executing it, do not block and do not affect comparability) → `freeze.py freeze RUN GEN ROUND VARIANT STAGE` → private acceptance `acceptance/runtime.sh SNAPSHOT STAGE RUN/acceptance/GEN/ROUND/VARIANT/STAGE` (offline `setup.sh` against the same template; after freeze, never shown to the implementation) → `acceptance/audit.sh SNAPSHOT RUN/audit/GEN/ROUND/VARIANT/STAGE` (dependency vulnerability audit with advisory access, all treatments alike).
7. **S03 preparation per generator and round.** Run the equivalence suite in mode `equivalence-baseline` on every frozen S02 snapshot. If every cell shows E1 and passes C1–C6, freeze each as `s03-baseline` unchanged (`--source` = exported copy). Otherwise `freeze.py export`, inject per the [defect protocol](case/defect-protocol.md), rerun the equivalence suite, store `injection.diff` and the rationale privately, and freeze `s03-baseline`. Then stage S03. The scored launcher requires all three S02 snapshot directories and manifests in that generator and round before starting S03. After S03, run the acceptance suite and `equivalence-corrected`.
8. **Diffs.** `freeze.py diff` for `s01→s02` and `s03-baseline→s03` (change size, deleted or changed tests as review signals; headers without file times).
9. **Evaluation.** Build `plan.py package RUN r01 OUT` (blind: section 6 of the [rubrics](03-evaluation-rubrics.md#locking-and-unblinding)); for each neutral ID in manifest order run `run-review.sh OUT ID EVIDENCE` and check its effective model and effort with `usage.py attempt EVIDENCE`; lock with `plan.py lock`. Then R02 Phase A (`r02a`), lock; Phase B (`r02b`), lock. `plan.py unblind` only after all three locks. D4 is recomputed from the sub-ratings with `evaluation/d4.py`.
10. **Consumption and time.** `usage.py cell RUN GEN ROUND` per generator and round after unblinding (D6, cost, retries, elapsed and interruption seconds per stage).

## 6. Isolation

`namespace.sh` (bubblewrap, adapted from PoC-001) exposes only `/usr`, a few `/etc` files, the CLI binary, Python, Node, uv and (Claude only, when the host has none) the user-space socat; the stage workspace (`/work`), the session home, `/baseline` (read-only) and, for V3 only, `/guidelines` (read-only). The research checkout, the operator home and other stages are never mounted; `namespace.sh` refuses them.

**Dependency cache.** `/home/runner/cache` is an overlay: the frozen template is the read-only lower layer and each stage has its own upper and work directories. Writes, deletions and renames by one stage never reach the template or another stage (closure check C1–C5). The earlier per-stage hard-link copy (`cp -al`) was replaced because a write through a hard link changes the shared file.

**Network.** The CLI process keeps its provider connection; shell commands run inside the CLI's native sandbox with no external network:

| | Codex CLI ([config](../experimental-setup/cli/codex-config.toml)) | Claude Code ([settings](../experimental-setup/cli/claude-settings.json)) |
|---|---|---|
| Mechanism | Permission profile `p2` with the managed network proxy (`features.network_proxy = true`): each command in its own network namespace, empty domain allowlist, `allow_local_binding = true` | Sandbox (bubblewrap nested in the namespace, socat bridge): `allowedDomains: []`, `strictAllowlist: true`, `allowLocalBinding: true`, `failIfUnavailable: true`, `allowUnsandboxedCommands: false` |
| External network | Direct: unreachable; DNS: fails; through the proxy: blocked, and Codex ends the command at the first blocked domain | Direct: unreachable; DNS: fails; through the proxy: `403 host is not on the allow list` |
| Loopback | Within one command | Within one command |

Both CLIs give each shell command its own network namespace, so a server is reachable only from the command that starts it; the common prompt states this for every treatment. Without `strictAllowlist`, Claude Code's `bypassPermissions` mode allowed a non-listed domain through its proxy (closure smoke `sonnet/attempt-1`).

**Credentials.** The CLI needs its credential file in its session home; shell commands cannot read it. Codex denies `/home/runner/codex` in the permission profile; Claude Code's sandbox masks `/home/runner/claude` (`denyRead`). Both were verified with a harmless marker and by opening the credential files, including through `/proc/1/root` (closure check N2). Credentials are copied in per attempt and removed afterwards; evidence directories are scanned for token material (`credential-scan`).

**Other tool restrictions.** Codex runs `--ignore-rules --strict-config` with apps, plugins, subagents, skills, browser, computer use, image generation and worktrees disabled and web search off. Claude Code runs with `--setting-sources user --strict-mcp-config --disable-slash-commands --tools Bash,Read,Edit,Write,Glob,Grep`, `WebFetch`, `WebSearch` and `Agent` denied, the operator's user-level `CLAUDE.md` never loaded, and background models pinned to the generator model. Both keep their session record (Codex rollout, Claude transcript) inside the attempt's session home, unreadable to the shell, as evidence of the effective model and effort.

## 7. Stopping conditions, retries, scheduling and deviations

| Condition | Action |
|---|---|
| Normal completion (exit 0) | Freeze |
| Wall-clock limit (`P2_TIMEOUT`, default 14,400 s per stage attempt) | Freeze what exists; mark the stage incomplete |
| Infrastructure failure before any workspace change (CLI or API error, quota) | Retry as attempt N+1 in the same stage; all attempts count toward usage and time |
| Infrastructure failure after workspace changes | Restage from the same frozen input, record a deviation, count the failed attempt |
| Subscription limit reached (`usage.py` issue `quota: …`) | Stop launching; wait for the window reset; continue with attempt N+1 (or a restaged stage) in a fresh session; record the wait in `RUN/interruptions.jsonl` |
| Model or effort mismatch, or effective values not observable | Stop; the cell is non-comparable; no substitution |
| Isolation mechanism unavailable (socat, sandbox, overlay, template digest) | The launcher refuses to start (fail closed); fix the host, then launch |
| Implementation asks a question or stalls | No answer is given; the attempt ends at completion or limit |
| Credential material found in evidence | Quarantine the evidence; record the deviation |

**Scheduling across usage windows.** The run need not finish in one day. Both plans have a 5-hour and a 7-day window (closure readings: Codex Plus 0–2 % and 3 % used; Claude Pro 5–10 % and 28–29 %, shared with the operator's own Claude use). Their absolute capacity is not published to the CLI, so it cannot be computed in advance. Rules: launch a stage only when the tool's 5-hour window is at most 90 % used and its 7-day window at most 80 %; otherwise wait for the reset shown by `usage.py quota`. The 5-hour limit was 50 % until an authorized operational deviation during the run (2026-12-07), which raised it to 90 % for both generators and all remaining stages so that available quota is used before waiting; a limit actually reached during an attempt is still handled by the subscription-limit row above. Keep the plan order; waiting never reorders stages. Every wait between stages or attempts is recorded in `RUN/interruptions.jsonl` (`generator`, `round`, `variant`, `stage`, `reason`, `from_utc`, `to_utc`) and reported separately from implementation elapsed time. Model, effort, CLI versions, template and settings stay frozen for the whole run; the effective model and effort checks detect provider-side changes.

## 8. Measurement

Per attempt (`RUN/.../evidence/attempt-N/`): raw CLI events, the CLI session record (Codex rollout or Claude transcript), `meta` (tool version, model, effort, UTC start and end, elapsed seconds, exit, work-tree hashes before and after), settings hash, credential scan, cache overlay upper layer. `usage.py attempt` reports tokens, reference cost, effective model and effort per request, the latest quota state, issues and observations. Only issues make a cell non-comparable for D6. A credential-scan match that contains no credential material (an identifier in product code) is verified and recorded by the operator as a false positive; it is not credential exposure. Per stage: frozen snapshot id (SHA-256 of the per-file manifest), handoff deviations, acceptance summary and JUnit XML, dependency audit. Implementation elapsed time is measured from launch to process end of each stage attempt, summed per stage; interruptions are reported separately. S00 time is reported separately ([S00 record](../experimental-setup/treatments/v3/setup/s00-record.md)).

## 9. Estimated consumption and reference cost

Basis: PoC-001 actual totals (GPT-6.1 Sol, Medium, simpler case, three stages): V2 1.62 M and V3 3.10 M processed tokens per cell. PoC-002 has a larger evolution stage and uses High effort; Claude Code re-reads its cache on every turn. GPT-6.1 Sol has the same Standard tariffs as GPT-6.2 Sol, so the reference cost range is unchanged. Ranges are planning estimates, not targets.

| Item | Processed tokens per cell (3 stages) | Reference cost per cell | Cells | Reference cost |
|---|---|---|---:|---:|
| Codex, GPT-6.1 Sol High | 2–8 M | USD 2–10 | 6 | USD 12–60 |
| Claude Code, Sonnet 5.5 High | 5–25 M (mostly cache reads) | USD 5–25 | 6 | USD 30–150 |
| R01, Opus 5.5 High, per neutral ID | 0.3–1.5 M | USD 2–10 | 12 | USD 24–120 |
| S03 equivalence, acceptance, audits, packaging | No model use | — | — | — |
| **Total** | | | | **USD 66–330** |

Calendar time depends on subscription windows (section 7): expect several 5-hour windows per generator and round, and possibly more than one 7-day window for Claude Pro, where the operator's other use shares the quota.
