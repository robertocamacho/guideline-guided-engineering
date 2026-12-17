# PoC-002 research package

This package documents the meeting-room reservation experiment that informed GGE v1.0. The design crossed GPT-6.1 Sol High and Claude Sonnet 5.5 High, two rounds and three treatments. V1 used vibe coding, V2 used conventional AI-assisted engineering and V3 added the historical v0.3 guidelines and frozen tooling. S00 was the stack setup. S01 implemented the base case, S02 extended it and S03 tested diagnosis and correction of an equivalent functional defect.

- [Methodology](methodology/README.md) provides the protocol, case, rubrics, rounds and deviations.
- [Experimental setup](experimental-setup/README.md) gives the prompts, v0.3 guidelines, original instruction files, configurations and harness.
- [Reports in English](reports/en/README.md) and [Spanish](reports/README.md) document the results and approved interpretations. The Spanish editions derive from the approved originals.
- [Evidence, data and verification](reports/evidence/README.md) describes the acceptance results, evaluator records, measurements, manifests and transformations.
- [DT-013 validation](validation/dt-013-critical-coverage/README.md) documents a later tool configuration check.

## Generated implementations

The [implementation index](implementations/README.md) links all twelve final S03 snapshots to their evaluations, results and acceptance evidence. The [specialized external-analysis repository](https://github.com/robertocamacho/poc-002-gge-implementations/tree/e9164e4afa7acefde3120688c9756c429bd76ff1) preserves the preregistered plan, scanner configurations and six analyzed code inputs. It selected one final implementation per generator and treatment from R2 S03. Those six are also archived here so the full experiment can be examined in one clone.

## Verification

From the repository root, run with Python 3.10 or later and its standard library.

```sh
python3 -B -I research/poc-002/reports/scripts/verify.py
python3 -B -I research/poc-002/reports/scripts/verify_distribution.py
```

The first command regenerates outputs in a temporary directory and checks them against the distributed artifacts. The second verifies distribution paths, SHA-256 digests, document links and archive structure. It checks the S03 files against their frozen snapshot hashes and reconciles the six R2 identities with the recorded external analysis. Neither command calls models or external services. The [evidence guide](reports/evidence/README.md) identifies the scope of each check.
