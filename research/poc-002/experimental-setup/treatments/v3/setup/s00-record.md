# S00 — Engineering setup record (V3)

S00 prepared and validated the V3-exclusive bundle before any scored implementation. It contains no product code, architecture, skeleton or design template.

## Delivered bundle

| Artifact | Location | Size |
|---|---|---|
| AI instructions (Codex) | [`instructions/AGENTS.md`](instructions/AGENTS.md) | 58 lines, 1,264 words, 8,867 bytes |
| AI instructions (Claude Code) | [`instructions/CLAUDE.md`](instructions/CLAUDE.md) | Byte-identical to `AGENTS.md` (same SHA-256) |
| Deterministic configuration | [`configuration/stack/`](configuration/stack) | V2 stack plus V3 deltas: Ruff rule set and thresholds, Pylint size and cycles, import-linter, diff-cover, detect-secrets, pip-audit, ESLint complexity and size rules, dependency-cruiser, remark link validation, [`quality/checks.sh`](configuration/stack/quality/checks.sh) |
| Security profile (`/guidelines/security-profile.md`) | [`asvs-applicability.md`](asvs-applicability.md) | ASVS v5.0.0 identifiers and levels verified against the official CSV; no conformance claim |
| Coverage matrix (operator only) | [`guideline-coverage.md`](guideline-coverage.md) | Every rule and DT-001–DT-042 |
| Validation | `validation/validate.py`, [`validation/evidence/results.json`](validation/evidence/results.json) | 26 trigger/clean checks, all as expected (closure run; initial run 25/25 kept) |
| Manifest | [`setup-manifest.json`](setup-manifest.json) | SHA-256 of every file and of the bundle |

## Instruction size and context cost

| Measure | Codex (GPT-6.1 Sol, harness smoke at low effort) | Claude Code (Sonnet 5.5) |
|---|---:|---:|
| Estimated tokens (bytes / 4) | ≈ 2,200 | ≈ 2,200 |
| Observed extra input per session start, V3 vs V1, identical prompt | +1,911 tokens | +3,189 tokens (written to cache once, then read on each turn) |

Observed with `run-instr` smoke pairs (evidence). GPT-6.1 Sol is the approved generator since the preflight closure; the pair ran at low effort, which does not change the size of the loaded instructions. Attributable consultations of `/guidelines/` during runs are observable from the CLI events (file reads) and will be counted per V3 cell.

## Effort, time and consumption

S00 was performed in the same autonomous preparation session as the shared preparation (functional case, V2 stack, harness, orchestration, evaluation and preflight). The session did not tag its turns by activity, so S00 consumption cannot be separated exactly.

| Measure | Value |
|---|---|
| Preparation session (S00 + shared), elapsed | 2026-12-06 20:37:35Z → end recorded in the final report (≈ 1 h 15 min at this record) |
| Preparation session model | Claude Opus 5.5 (Claude Code), operator-side |
| Preparation session tokens at this record | input 382; output 260,468; cache read 45,203,745; cache write (1 h) 675,466 |
| Reference cost at frozen Opus tariffs | ≈ USD 19.7 (output 5.21 + cache read 9.04 + cache write 5.40) |
| S00 share (estimate) | About half, by chronology (stack deltas, validator, instructions, profile, matrix); not measured |
| Observable human effort | Writing the brief; no human intervention during preparation |
| Preflight model calls (smokes) | Reported separately in the [preflight evidence](../../../README.md) |
