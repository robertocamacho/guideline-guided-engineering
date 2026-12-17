# R02 Phase A — human diagnosis record (one per neutral ID, in package order)

Package: `r02a` (S03 baseline source, `requirements/`, including `defect-report.md`). No corrected code, diffs, acceptance results or other evaluators' findings are available in this phase. AI assistance may help navigate and organize evidence; you own every judgment.

| Field | Record |
|---|---|
| Neutral ID | |
| Start / end time (UTC) and interruptions | |
| How you understood the rules (H1 evidence: files, README sections) | |
| Navigation path from the symptom to the suspected cause (files and lines) | |
| Diagnosis: cause and supporting evidence | |
| Change plan: what you would change and why it is minimal | |
| Verification plan: commands and tests you would use (H4) | |
| Confidence and open questions | |
| Provisional H1 and H2 (0–4 or NE) with comment | |
| Expected seniority and autonomy (independent, with guidance, specialist required, not applicable) | |

When all IDs are complete, the operator locks this record with `plan.py lock RUN r02a FILE`. Phase B starts only after the lock.
