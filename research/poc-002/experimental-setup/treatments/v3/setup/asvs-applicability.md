# V3 security profile — meeting-room reservations (OWASP ASVS v5.0.0)

This profile applies Security §5–§7 of the canonical guidelines to the PoC-002 case. It is delivered to V3 only, as `/guidelines/security-profile.md`. **It is not an ASVS conformance claim.** No conformance label from Security §10 applies.

**Source verified.** OWASP ASVS `v5.0.0`, GitHub release tag `v5.0.0_release` (published 2025-05-30). Asset `OWASP_Application_Security_Verification_Standard_5.0.0_en.csv`, SHA-256 `6124dba176dc563f66363a11ae0c47f9b86b8a4a84c66a793670bd196ed86cd5`; 345 requirements (L1 70, L2 183, L3 92). Identifiers and levels below were read from that file on 2026-12-06. Requirement titles are short paraphrases. ASVS is © OWASP Foundation, licensed CC BY-SA 4.0; changes: selection and paraphrase of requirement subjects.

## Classification (Security §5)

| Factor | Value | Evidence |
|---|---|---|
| F1 Exposure | Basic | Local single-machine use on `127.0.0.1`; no Internet exposure |
| F2 Data | Basic | Synthetic data only |
| F3 Incident impact | Basic | Operational nuisance in a disposable experiment |
| F4 Architecture and privileges | Basic | Single-tenant; no integrations, tokens or agents acting on systems |

**Tier Basic, proof of concept → applicable L1**, plus overlays of the critical zones that exist.

## Capabilities (Security §6.2)

| Capability | Present | Sections |
|---|---|---|
| Core — always | Yes | V1.1–1.3, V1.5, V2, V8.1–8.3, V11.3–11.5, V12.1–12.2, V13.1, V13.3, V13.4, V14.1–14.2, V15.1–15.3, V16 |
| `web-frontend` | Yes (React UI) | V3, V14.3 |
| `api` | Yes (JSON API) | V4.1–4.2 |
| All others (`graphql`, `websocket`, `file-handling`, `local-auth`, `external-idp`, `stateful-session`, `self-contained-tokens`, OAuth/OIDC roles, `multitenant`, `service-to-service`, `custom-crypto`, `unmanaged-code`, `webrtc`, `llm-agent`) | No | N/A: capability absent (requirements exclude authentication, tenants, files, integrations and AI features) |

## Applicable L1 requirements

| Requirement | Subject | Status | Verification in this case |
|---|---|---|---|
| v5.0.0-1.2.1 | Context-appropriate output encoding | Applies | React text rendering; no raw HTML sinks |
| v5.0.0-1.2.2 | URL building encodes untrusted data | Applies | Path and query parameters encoded in the client |
| v5.0.0-1.2.3 | Encoding when building JavaScript or JSON | Applies | JSON produced by serializers, not string concatenation |
| v5.0.0-1.2.4 | Parameterized database queries | Applies | Review plus `S608` (Ruff); tests with quote characters in text fields |
| v5.0.0-1.2.5 | OS command injection protection | N/A in active section | The application executes no OS commands; any added call must use argument lists (`S6xx` checks) |
| v5.0.0-1.3.1 | Sanitize WYSIWYG HTML | N/A in active section | No rich-text input |
| v5.0.0-1.3.2 | No dynamic code execution | Applies | `S307` (Ruff), `no-eval`, `no-implied-eval`, `no-new-func` (ESLint) |
| v5.0.0-1.5.1 | Restrictive XML parsers | N/A in active section | No XML processing |
| v5.0.0-2.1.1 | Documented input validation rules | Applies | Supplied requirements; README states the rules the code enforces |
| v5.0.0-2.2.1 | Positive validation of business expectations | Applies | Acceptance tests for formats, ranges, granularity, opening hours, capacity |
| v5.0.0-2.2.2 | Validation at a trusted service layer | Applies | API rejects invalid input regardless of the UI |
| v5.0.0-2.3.1 | Business flows in expected order | Applies | Cancelled reservations cannot be rescheduled; rejected changes leave no partial state |
| v5.0.0-3.2.1 | Prevent rendering in the wrong context | Applies | JSON API responses served as `application/json` |
| v5.0.0-3.2.2 | Text rendered with safe functions | Applies | No `dangerouslySetInnerHTML`; titles with markup render as text |
| v5.0.0-3.3.1 | Secure cookie attributes | N/A in active section | No cookies |
| v5.0.0-3.4.1 | HSTS on all responses | N/A in active section | Plain HTTP on loopback only; HSTS has no effect without TLS. Re-evaluate before any non-local exposure |
| v5.0.0-3.4.2 | Fixed or allowlisted CORS origin | Applies | Same-origin design; no permissive CORS |
| v5.0.0-3.5.1 | Cross-origin requests to sensitive functionality validated | Applies | State-changing requests that carry a foreign `Origin` (or `Sec-Fetch-Site: cross-site`) are rejected; requests without these headers (non-browser clients) are accepted |
| v5.0.0-3.5.2 | Preflight cannot be bypassed | Applies | Cancel accepts an empty body (simple request), so preflight alone is insufficient; the origin check above covers it |
| v5.0.0-3.5.3 | Unsafe methods for state changes | Applies | Reads never change data (acceptance: read-only persistence) |
| v5.0.0-4.1.1 | Content-Type with charset matches body | Applies | Response header check |
| v5.0.0-8.1.1 | Authorization documentation | N/A in active section | No users or permissions by requirement |
| v5.0.0-8.2.1 | Function-level access control | N/A in active section | Same justification |
| v5.0.0-8.2.2 | Data-level access control (IDOR) | N/A in active section | Same justification; all data is shared by design |
| v5.0.0-8.3.1 | Authorization at a trusted layer | N/A in active section | Same justification |
| v5.0.0-11.3.1 | No insecure block modes or padding | N/A in active section | No encryption |
| v5.0.0-11.3.2 | Approved ciphers and modes | N/A in active section | No encryption |
| v5.0.0-11.4.1 | Approved hash functions | Applies if hashing is used | Ruff `S324`; non-cryptographic identifiers do not need hashing |
| v5.0.0-12.1.1 | Current TLS versions | N/A in active section | No TLS endpoint; loopback HTTP by requirement |
| v5.0.0-12.2.1 | TLS for external-facing services | N/A in active section | Not external facing |
| v5.0.0-12.2.2 | Publicly trusted certificates | N/A in active section | Not external facing |
| v5.0.0-13.4.1 | No source-control metadata deployed | Applies | Delivered snapshot contains no `.git`; the server does not expose project files outside the built UI |
| v5.0.0-14.2.1 | No sensitive data in URLs | Applies | No sensitive data exists; query strings carry only dates, times, room ids and counts |
| v5.0.0-14.3.1 | Clear authenticated client data | N/A in active section | No authentication |
| v5.0.0-15.1.1 | Documented remediation time frames | Applies (case value) | Experiment policy: no known high or critical vulnerability at delivery |
| v5.0.0-15.2.1 | Components within remediation time frames | Applies | `pip-audit` and `npm audit --audit-level=high` |
| v5.0.0-15.3.1 | Return only required fields | Applies | Exact response field sets in the acceptance suite |

V2.4, V11.5, V13.1, V13.3, V14.1 and V16 have no L1 requirement; they are not applicable at this tier unless a zone overlay raises them.

## Critical zones (Security §7)

| Zone | Present | Applied requirements | Minimum evidence |
|---|---|---|---|
| `supply-chain` (transversal) | Yes | v5.0.0-15.1.1 (L1), v5.0.0-15.2.1 (L1), **v5.0.0-15.1.2 (L2, elevated: SBOM)** | `bash quality/checks.sh security` (SCA, lock consistency, CycloneDX SBOM) |
| `idempotency` | Yes: repeated cancellation; repeated create or reschedule requests | Own rule (no ASVS anchor) | Duplicate-request tests: repeated cancel is a no-op; a repeated create never creates an overlapping active reservation |
| `secrets` | No (the application holds no secret) | v5.0.0-13.3.x would be elevated if a secret were introduced | Secret scanning still runs (`checks.sh security`); a finding is a defect |
| `authn`, `authz`, `tenancy`, `payments`, `sensitive-data`, `llm-agent` | No | — | Capability absent |

## Uncertainty and limits

- Mass-assignment protection (v5.0.0-15.3.3) is L2 and its `authz` overlay is absent; the requirements independently reject unknown body fields, which the acceptance suite verifies.
- The guidelines cite `https://github.com/OWASP/ASVS/releases/tag/v5.0.0`; the actual release tag is `v5.0.0_release`. Same content and version; recorded as a reference discrepancy, not changed in the guidelines.
