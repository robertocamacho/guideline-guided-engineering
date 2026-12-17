# Licenses and attribution

Copyright © 2026 Roberto Camacho for the original contributions to Guideline-Guided Engineering and PoC-002.

| Scope | License |
|---|---|
| Author-owned documentation, figures, research data, reports, prompts, and related text artifacts | [CC BY 4.0](licenses/CC-BY-4.0.txt), subject to the third-party exceptions below |
| Author-owned material in the twelve frozen S03 implementation trees | [MIT](research/poc-002/implementations/LICENSE), preserving the existing MIT notice for the six R2 copies |
| Author-owned research, measurement, acceptance and verification code | [Apache-2.0](licenses/Apache-2.0.txt), covering the scripts in the PoC-002 reports and DT-013 validation, research evaluation code and experimental setup code outside the twelve implementation trees |
| Third-party material | Its original license and notices apply |

## OWASP material

The [Engineering Guidelines](guidelines/engineering-guidelines.md) and [historical v0.3 security guidance](research/poc-002/experimental-setup/guidelines-v0.3/ai-assisted-software-factory-guidelines.md) refer to the OWASP Application Security Verification Standard (ASVS) 5.0.0 and the OWASP Cheat Sheet Series. Their ASVS capability mappings and critical-zone mapping in Security §§6–7, and the [historical V3 security profile](research/poc-002/experimental-setup/treatments/v3/setup/asvs-applicability.md), include adaptations. The adapted material is under [CC BY-SA 4.0](licenses/CC-BY-SA-4.0.txt). The adaptations select requirements, abridge descriptions, group anchors by capability and zone, and add case-specific applicability and verification notes.

- OWASP Application Security Verification Standard (ASVS) 5.0.0, © 2008–2025 The OWASP Foundation and its contributors. [Source release](https://github.com/OWASP/ASVS/releases/tag/v5.0.0_release) · [Original license](https://github.com/OWASP/ASVS/blob/v5.0.0/LICENSE.md)
- OWASP Cheat Sheet Series and its ASVS index, The OWASP Foundation and project contributors. [Official ASVS index](https://cheatsheetseries.owasp.org/IndexASVS.html) · [Original license](https://github.com/OWASP/CheatSheetSeries/blob/master/LICENSE.md)

The GGE tiers, own rules and study judgments are authored by Roberto Camacho. Bibliographic citations and requirement identifiers identify their respective sources. OWASP marks belong to The OWASP Foundation. The mappings and profile represent the author's tailoring and do not imply OWASP endorsement or certification.

## Other third-party material

- The [post-freeze npm audit evidence](research/poc-002/reports/evidence/audit/) includes advisory identifiers, titles and links from the GitHub Advisory Database as returned by npm. Those advisory fields retain the database's CC BY 4.0 terms. GitHub and advisory contributors are credited through the included advisory links. The audit outputs select and structure records by dependency. [GitHub Advisory Database license](https://github.com/github/advisory-database/blob/main/LICENSE.md)
- Dependency manifests and lockfiles identify third-party packages and retain their original notices where present. Installed packages are not bundled. Each dependency keeps its own license.
- The SonarQube Cloud and Snyk results are available only as described by the [external analysis report](research/poc-002/reports/en/13-external-analysis-sonarcloud-snyk.md). Linked provider content is governed by its source terms. The repository includes original protocol, inputs and wrapper exit statuses, author interpretations, and integrity fingerprints.
