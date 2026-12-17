# PoC-002 execution notes

Historical summary of the implementation phase closed on 8 December 2026. The reported values and deviations come from the approved execution record. Operator records are outside the distribution.

### Deviations, justification and methodological impact

| ID | What changed | Justification | Possible methodological impact |
|---|---|---|---|
| D-001 | Run order: blocked S03 stages deferred until after their third S02. 11 positions moved; the 4-stage completed prefix was kept | S03 preparation needs all three S02 snapshots of the generator and round | Small. The same seed reproduces both orders, and the blind mapping is byte-identical. The randomized interleaving is limited by a deterministic rule |
| D-002 | Claude Code 2.1.332 (frozen at preflight) → **2.1.337**. It was installed on the host at 2026-12-07 14:43:55Z, before any Sonnet stage | The new binary was already in place when the first Sonnet stage was due. The changelog for 2.1.333–2.1.337 was reviewed and one incremental smoke was run (USD 0.06) | All 18 Sonnet stages ran under 2.1.337, so comparisons within Sonnet are unaffected. The Sonnet toolchain is not the preflight toolchain. One change (auto-compaction in `-p` mode, 2.1.334) applies to all Sonnet cells. **R01 also runs under 2.1.337 and has not been revalidated** (section 4.3) |
| D-003 | 5-hour limit 90 %. A refused non-existent tool becomes an observation | Use the available quota before waiting. A tool name that never executed cannot breach isolation | Scheduling: higher risk of hitting a real limit during an attempt. This did not happen (0 retries). **Analysis rule (material):** 3 Sonnet attempts in both Sonnet rounds contain such a refused call. Under the original rule, both Sonnet rounds would be non-comparable for D6 (NE). The rule was changed during the run, after the first occurrence (position 10). Report D6 for Sonnet under both rules as a sensitivity analysis |
| D-004, D-005 | Token validity at launch 6 h → 60 min → 30 min | Avoid preventive waits that were out of proportion to stage length (median stage 6 min) | Higher risk of a token expiring during an attempt. This did not happen: 0 authentication failures, 0 retries. No effect on inputs or measurement |
| D-006 | Sequence: Sol R2 positions 28–36 ran before Sonnet R2 positions 25–27 (Sonnet R2 S03) | The Sonnet 5-hour window was at 93 % (> 90 %) after position 24. Codex had capacity | The randomized order was not kept across generators. The generators share no inputs, accounts or sandboxes. The Sonnet R2 S03 baselines were frozen (22:44:58Z) before the change. Remaining exposure is about 3 h of possible provider-side drift between the two groups |

## 3. Execution balance (operational, no per-treatment figures)

Tariffs and accounting: [execution plan §3](02-execution-plan.md). **Processed** means uncached input + cache read + cache write + output. Costs are reference API prices; subscriptions are what was billed.

### 3.1 Tokens, cost and time per generator and round (all attempts)

| Generator | Round | Attempts | Uncached input | Cache read | Cache write | Output | of which reasoning | Processed | Reference USD | Implementation elapsed |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| GPT-6.1 Sol High (Codex) | R1 | 9 | 626,240 | 13,299,968 | n/r | 227,571 | 47,211 | 14,153,779 | 4.86 | 1:33:32 |
| GPT-6.1 Sol High (Codex) | R2 | 9 | 581,944 | 11,951,232 | n/r | 208,545 | 43,104 | 12,741,721 | 4.44 | 1:23:50 |
| Sonnet 5.5 High (Claude Code) | R1 | 9 | 468 | 15,731,551 | 639,921 (1 h) | 371,534 | n/r | 16,743,474 | 7.85 | 0:50:48 |
| Sonnet 5.5 High (Claude Code) | R2 | 9 | 486 | 16,568,894 | 620,272 (1 h) | 344,547 | n/r | 17,534,199 | 7.58 | 0:57:33 |
| **Total** | | **36** | 1,209,138 | 57,551,645 | 1,260,193 | 1,152,197 | 90,315 | **61,173,173** | **24.74** | **4:45:43** |

n/r: not reported by the CLI. Codex reports no cache writes. Claude Code reports no separate reasoning count; reasoning is included in output. Codex reasoning is a subset of output.

By stage, summed over the three treatments:

| Generator | Round | S01 processed / USD / time | S02 processed / USD / time | S03 processed / USD / time |
|---|---|---|---|---|
| Sol | R1 | 5,084,671 / 2.07 / 0:47:58 | 7,006,012 / 2.10 / 0:35:29 | 2,063,096 / 0.69 / 0:10:05 |
| Sol | R2 | 4,930,527 / 1.84 / 0:40:31 | 6,172,119 / 1.94 / 0:33:58 | 1,639,075 / 0.67 / 0:09:21 |
| Sonnet | R1 | 8,769,378 / 4.14 / 0:28:05 | 7,229,650 / 3.33 / 0:18:47 | 744,446 / 0.38 / 0:03:56 |
| Sonnet | R2 | 8,805,154 / 3.85 / 0:34:46 | 8,076,210 / 3.33 / 0:19:37 | 652,835 / 0.41 / 0:03:10 |

### 3.2 R1 versus R2

| Generator | Processed R2/R1 | Cost R2/R1 | Elapsed R2/R1 |
|---|---:|---:|---:|
| Sol | 0.900 | 0.915 | 0.896 |
| Sonnet | 1.047 | 0.966 | 1.133 |

The two rounds are within about ±13 % of each other for each generator. Against the plan's estimates (§9), actual use per cell was 4.5 M processed and USD 1.55 for Sol (estimate 2–8 M, USD 2–10), and 5.7 M processed and USD 2.57 for Sonnet (estimate 5–25 M, USD 5–25). Both are at or below the low end of the cost range.

### 3.3 Attempts and retries

36 attempts, 0 retries, 0 restages, 0 wall-clock stops, 0 authentication failures during an attempt, and 0 subscription limits reached during an attempt. One attempt (position 10) was verified twice by the operator. That is the same attempt and evidence; no new model call was made.

### 3.4 Interruptions (not part of implementation time)

The two generic entries are split using the operator-log annotations and the reset times the providers reported.

| Category | Sol R1 | Sonnet R1 | Sonnet R2 | Total |
|---|---:|---:|---:|---:|
| Quota: window above the launch limit, until reset | 2:31:08 | 0:11:58 (55 % > former 50 % limit) + 1:56:13 (91 % > 90 %) | 2:44:10 (93 % > 90 %) | **7:23:29** |
| Authentication: token below the launch threshold | — | 1:04:14 (former 6 h rule) | 0:10:43 (former 60-min rule) + 0:15:00 (30-min rule) | **1:29:57** |
| Other | 6:59:35 (after the Codex reset at 07:11:53Z, before the operator resumed; recorded as quota) | 1:05:33 (host suspended) | 0:23:59 (after the 01:30Z reset: sequence change D-006, Sol R2 close-out, driver restart) | **8:29:07** |
| **Total** | 9:30:43 | 4:17:58 | 3:33:52 | **17:22:33** |

Sol R2 recorded no wait. The waits caused only by rules that were later relaxed (50 % limit, 6 h and 60-min token rules) total 1:26:55.

Not recorded as interruptions: operator time between stages (freeze, acceptance, audit, S03 preparation) and the 12-minute toolchain block before the first Sonnet stage (D-002).

The calendar span from the first launch (2026-12-07 03:13:01Z) to the last stage end (2026-12-08 02:00:01Z) was 22:47:00. Sol R2 ran during the Sonnet R2 wait.

### 3.5 Cumulative consumption by phase (reference USD)

| Phase | Item | Processed tokens | Reference USD |
|---|---|---:|---:|
| Preparation (S00 + shared) and preflight operation | Operator session, Claude Opus 5.5 (2026-12-06 20:37 → 12-07 02:58Z) | 83.9 M | 36.72 |
| Preflight | Model calls (smokes, probes) inside the CLIs: initial 0.69 + probes 0.06 + closure 0.29 ([evidence](../experimental-setup/README.md)) | — | 1.04 |
| Implementation: toolchain revalidation | Incremental smoke, Claude Code 2.1.337 (D-002) | — | 0.06 |
| **Implementation: generators** | 36 attempts (section 3.1) | 61.2 M | **24.74** |
| Implementation: orchestration | Codex operator, Sol R1 (session 2026-12-07 03:11 → 14:53Z): `gpt-6.2-sol` medium + auto-review | 27.2 M | 4.24 |
| Implementation: orchestration | Codex operator, Sol R2 | 18.2 M | 2.47 |
| Implementation: orchestration | Claude operator, Sonnet R1 and R2: Opus 5.5 | 30.4 M | 13.04 |
| Execution closure (this record) | Claude operator, Opus 5.5 (2026-12-08), still running at commit: lower bound | ≥ 5.5 M | ≥ 3.66 |
| **Total to date** | | **≈ 226 M** | **≈ 86.0** |

The S00 share of the preparation session cannot be separated exactly ([S00 record](../experimental-setup/treatments/v3/setup/s00-record.md)). Operator-session figures are computed from the local session records at the frozen tariffs. Preflight smoke tokens are not included in the processed total. The Codex auto-review model is priced at `gpt-6.1-sol` rates, an assumption. Operator sessions count against the same subscription windows as the generators. During the Codex rounds they used about 30–40 % of the 5-hour quota consumed.

### 3.6 Observed subscription capacity (calibration)

These are approximate: quota-window deltas divided by the reference cost spent in the same interval, including operator sessions.

| Plan | 5-hour window ≈ | 7-day window ≈ | Latest reading |
|---|---|---|---|
| Claude Pro (Sonnet + Opus) | USD 11–16 | USD 180 (39 % → 55 % for about USD 28.5) | 5 h 12 %, 7 d **55 %**, 7-day reset 2026-12-08 22:00Z (reading 02:00Z) |
| ChatGPT Plus (Codex) | USD 8–9 | USD 57 | 5 h 88 %, 7 d 31 % (reading 01:17Z) |

### 3.7 Updated R01 estimate (12 reviews, Opus 5.5 High)

| Basis | Value |
|---|---|
| Package | 12 IDs, 2,361 files, 19.9 MB (about 1.66 MB per ID, half of it lock files) |
| Observed Claude stage profile | about 1.9 M processed per Sonnet stage, mostly cache reads. A review reads more and writes nothing |
| Per review | **2–8 M processed, USD 1.5–5** (central about 4 M, USD 3), cache-read dominated at Opus rates |
| R01 total | **24–96 M processed, USD 18–60** (central about USD 36), plus R01 orchestration of about USD 5–10 |
| Quota | About 3–4 reviews per Claude 5-hour window at the 90 % limit, so 3–5 windows. The central estimate uses about 20 points of the 7-day window, which is at 55 % with an 80 % limit. **Start R01 after the 7-day reset (2026-12-08 22:00Z)**, or expect a wait in the middle of R01 |
| Assumption to verify | Opus and Sonnet are assumed to consume quota in proportion to reference price. Recalibrate after the first review (decision point, section 4.3) |

The plan's earlier figure was USD 24–120 (0.3–1.5 M tokens per ID). That token range is too low for Claude Code's cache-read pattern.

