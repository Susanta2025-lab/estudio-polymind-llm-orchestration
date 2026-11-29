# CODEX MASTER PROMPT — PHASE 19B

## Local Identity Bootstrap — Operational Evidence Consolidation and Engineering Closure Report

**Project:** Estudio PolyMind — Multi-LLM Orchestration Platform

**Repository:** `Susanta2025-lab/estudio-polymind-llm-orchestration`

**Branch:** `master`

**Phase:** 19B — Azure Deployment, Live Integration and Validation

**Task:** Documentation-only operational evidence consolidation

**Operator:** Susanta Hazra

**Operational evidence period:** 26–29 November 2026

**Expected baseline commit:** `a4d3531f93486d651487d37d522a0de115cf3748`

Clean Markdown record of the supplied task. Repeated instructions are consolidated without
changing their scope or the supplied sanitized evidence. This record grants no operational
authorization. The four local stages below are subdivisions of Local Identity Bootstrap
within Phase 19B, not new project phases or closure of Gate A/Phase 19B.

## 1. Objective and mission

Consolidate the successfully completed Phase 19B Local Identity Bootstrap operational
activities into a formal, source-grounded, security-conscious engineering report. The utility
has already been implemented, tested, committed and independently exercised through actual
Microsoft Entra authentication. All four local operational stages are complete: security
readiness, local preparation, controlled authentication and enrollment evidence review.

Document these achievements, reconcile them with repository contracts and operational
requirements, and establish an auditable documentation checkpoint before remaining Phase 19B
work. Do not implement functionality, authenticate, modify production configuration, enroll
the verified identity or activate Azure. Documentation completion does not close Gate A or 19B.

## 2. Mandatory repository investigation

Before editing, read all applicable AGENTS.md instructions; inspect repository structure,
branch, HEAD, worktree and index; establish the exact reviewed baseline; inspect relevant
historical prompts/reports and security/deployment/identity/enrollment/operational contracts.
At minimum inspect:

```text
README.md
docs/security/entra_v2.md
docs/operations/phase_19_vm.md
docs/operations/phase_19_identity_bootstrap.md
docs/evaluation/phase_19_deployment_architecture.md
docs/evaluation/phase_19_implementation_plan.md
docs/codex/reports/phase_19b_private_https_origin_configuration_and_integration_verification.md
docs/codex/reports/phase_19b_streamlit_oidc_configuration_preparation.md
docs/codex/reports/phase_19b_operational_evidence_reconciliation_and_gate_a_readiness_review.md
docs/codex/reports/phase_19b_local_identity_bootstrap_utility.md
docs/codex/reports/phase_19b_identity_bootstrap_ci_portability_correction.md
deployment/phase19/identity_bootstrap/
security/identity.py
security/models.py
documents/models.py
```

Inspect implementation contracts without executing operational functionality. Discover other
relevant files from the repository. Do not inspect operator private directories, operational
credentials or actual identity evidence. Preserve historical reports/prompts unchanged.

## 3. Established engineering baseline

| Commit | Description |
|---|---|
| `e0ad729` | Configure Phase 19B private HTTPS origin and verify deployment integration |
| `f5343e4` | Prepare Streamlit OIDC configuration and secure credential provisioning |
| `b5f1692` | Reconcile Phase 19B operational evidence and review Gate A readiness |
| `94c13e6` | Implement Phase 19B local identity bootstrap utility |
| `a4d3531` | Resolve identity bootstrap integration test CI portability |

Expected full HEAD: `a4d3531f93486d651487d37d522a0de115cf3748`.

Final engineering verification:

```text
FULL_OFFLINE_REGRESSION: PASS
TESTS_PASSED: 3418
TEST_FAILURES: 0
TEST_ERRORS: 0
TEST_SKIPS: 0
WARNINGS: 163
DURATION_SECONDS: 1377.69

IDENTITY_BOOTSTRAP_UNIT_TESTS: 85_PASS
IDENTITY_BOOTSTRAP_INTEGRATION_TESTS: 4_PASS
PHASE19_DEPLOYMENT_TLS_RUNTIME_REGRESSIONS: 134_PASS
HELM_REGRESSION: 13_PASS
```

Totals overlap and must not be added. The final regression used Python-process offline
network isolation and a CI-compatible parent environment without `PYTHONPATH`. Distinguish
offline test isolation from operational destination-level network enforcement.

Hosted CI checkpoint:

```text
WORKFLOW: Estudio PolyMind CI
RUN_ID: 45966945635
BRANCH: master
EVENT: push
CONCLUSION: success
DURATION: 11m59s
```

Expected successful stages: checkout, Python setup, dependency installation, import validation,
automated tests, Helm setup/security validation, Compose configuration validation and Docker
build. Independently verify metadata/job results using an existing read-only GitHub mechanism
if available; record inability explicitly. Do not trigger/rerun CI. A CI Docker build does not
deploy or replace the Azure-staged image.

## 4. Operational Stage 1 — Security readiness

The operator verified existing AES-256 GPG encrypted recovery artifacts:

| Artifact | Size | Permissions | Ownership |
|---|---:|---|---|
| `streamlit.toml.gpg` | 474 bytes | `0600` | Operator-owned |
| `phase19-private-ca-20261126.tar.gpg` | 8473 bytes | `0600` | Operator-owned |

The operator subsequently archived the encrypted backups, uploaded that archive to independent
Google Drive storage and confirmed final backup verification. Describe Google Drive as
independent off-device storage, not offline storage. Distinguish historical local cryptographic/
integrity verification, current supplied metadata, operator-confirmed independent backup
verification and the absence of independently supplied downloaded-copy checksum/recovery-test
output. Invent no checksum comparison, decryption, cloud access setting or recovery details.
Do not access Google Drive/retrieve archives or publish private paths/passphrases/accounts.

Record explicit operator acceptance dated 27 November 2026 of all four conditions:

1. Manual certificate renewal/revocation management for bounded private development.
2. CRL generation does not guarantee browser-level revocation enforcement.
3. Operator responsibility for renewal, CRL refresh and protected CA custody.
4. Immediate suspension of affected services on compromise, followed by necessary revocation,
   trust withdrawal or certificate replacement and revalidation.

Do not claim automatic lifecycle management, CRL distribution or browser revocation checking.

| Parameter | Established policy |
|---|---|
| Root CA validity | 1825 days |
| Server certificate validity | 90 days |
| CRL validity | 7 days |
| Leaf renewal lead time | 30 days |
| Root renewal lead time | 180 days |
| CRL refresh lead time | 1 day |

```text
CRL_REFRESH_TARGET_UTC: 2026-12-02T12:49:29Z
SERVER_CERTIFICATE_RENEWAL_TARGET_UTC: 2027-01-25T12:43:03Z
ROOT_CA_RENEWAL_TARGET_UTC: 2031-05-29T12:23:59Z
```

These are operator obligations, not automatically scheduled jobs.

```text
STAGE_1_SECURITY_READINESS: COMPLETE
ENCRYPTED_RECOVERY_ARTIFACTS: PREPARED
INDEPENDENT_BACKUP_CUSTODY: OPERATOR_CONFIRMED
BACKUP_VERIFICATION: OPERATOR_CONFIRMED
MANUAL_PKI_RISK_ACCEPTANCE: EXPLICITLY_ACCEPTED
AUTOMATED_REVOCATION_ENFORCEMENT: NOT_IMPLEMENTED
```

## 5. Operational Stage 2 — Local preparation

Operator-supplied successful preflight:

```text
GIT_BRANCH: master
GIT_HEAD: a4d3531f93486d651487d37d522a0de115cf3748
WORKING_TREE: CLEAN
LOCAL_REMOTE_SYNCHRONIZATION: PASS
PYTHON_VERSION: 3.10.13
STREAMLIT_VERSION: 1.58.0
AUTHLIB_VERSION: 1.9.5
WSL_NETWORKING_MODE: NAT
WSL_PORT_9443: AVAILABLE
WSL_PORT_8503: AVAILABLE
WINDOWS_PORT_9443: AVAILABLE
PRIVATE_HOSTNAME: polymind.test
HOSTNAME_RESOLUTION: 127.0.0.1
WINDOWS_CURRENT_USER_CA_TRUST: PRESENT
WINDOWS_CA_PRIVATE_KEY_PRESENT: NO
```

Listener availability is a time-specific observation. Approved origin remains
`https://polymind.test:9443`; native worker remains `127.0.0.1:8503`; exact callback remains
`https://polymind.test:9443/oauth2callback`.

Operator verified existing public certificates and CRL:

```text
ROOT_CA_NOT_BEFORE: 2026-11-26T12:23:59Z
ROOT_CA_NOT_AFTER: 2031-11-25T12:23:59Z
SERVER_NOT_BEFORE: 2026-11-26T12:43:03Z
SERVER_NOT_AFTER: 2027-02-24T12:43:03Z
SERVER_EXTENDED_KEY_USAGE: TLS Web Server Authentication
SERVER_SUBJECT_ALTERNATIVE_NAME: DNS:polymind.test
CRL_LAST_UPDATE: 2026-11-26T12:49:29Z
CRL_NEXT_UPDATE: 2026-12-03T12:49:29Z

ROOT_CA_FINGERPRINT: MATCH
SERVER_CERTIFICATE_FINGERPRINT: MATCH
CERTIFICATE_VALIDITY: PASS
SERVER_AUTHENTICATION_EKU: PASS
SAN_HOSTNAME: PASS
CRL_SIGNATURE: PASS
CERTIFICATE_CHAIN: PASS
OPENSSL_HOSTNAME_VERIFICATION: PASS
OPENSSL_REVOCATION_CHECK: PASS
```

Do not equate OpenSSL revocation checking with browser enforcement.

The operator created separate private session, evidence and preparation directories, verified
operator ownership/0700, identified existing designated server certificate/key, extracted the
reviewed preparation script from the committed runbook, and verified syntax/protected creation.
Existing OIDC configuration was decrypted through stdin; an independent temporary bootstrap
cookie was generated; original encrypted configuration/production cookie were preserved;
protected temporary TLS/OIDC files were created; the non-operational bootstrap `check` ran.
Keep preparation and evidence directories architecturally separate; publish no randomized names
or operator-specific absolute paths.

```text
REVIEWED_PREPARATION_SCRIPT: PASS
PRIVATE_SESSION_PREPARATION: PASS
PRODUCTION_COOKIE_CHANGED: NO
BOOTSTRAP_PREFLIGHT: PASS
AUTHENTICATION_STARTED: NO

STAGE_2_LOCAL_PREPARATION: COMPLETE
ENVIRONMENT_PREFLIGHT: PASS
NETWORKING_PREFLIGHT: PASS
PKI_PREFLIGHT: PASS
BOOTSTRAP_CONFIGURATION_VALIDATION: PASS
```

## 6. Operational Stage 3 — Controlled authentication

On 29 November 2026, operator reverified reviewed revision, clean tree, existing temporary
private inputs, ownership, directory/file permissions, single-link regular private files,
successful preflight and startup readiness. Operator explicitly authorized **one** controlled
local Entra session with protected candidate export within the defined 15-minute serving window,
confirmed temporary credential custody and accepted documented local network-isolation limits.
Azure activation, production enrollment and inference were excluded. This bounded authorization
is not standing authorization for future sessions.

Reconcile the implemented architecture:

```text
Windows private browser
    -> Local HTTPS gateway 127.0.0.1:9443
    -> Native Streamlit bootstrap worker 127.0.0.1:8503
    -> Microsoft Entra browser authentication
    -> Native authorization-code exchange
    -> API access-token selection
    -> Production OIDC verification
    -> Bootstrap-specific authorized-client verification
    -> Canonical tenant and owner derivation
    -> Explicit protected candidate export
```

Distinguish browser-facing authorization traffic from server-side token exchange/JWKS
verification. Native Streamlit/Authlib handles OAuth; utility selects API access token, not ID
token; production verifier performs existing cryptographic/claim checks; bootstrap additionally
validates signed `azp` against the approved browser client; canonical IDs use production
derivation. No SecurityAuthority enrollment, production runtime initialization or model provider.

Document implemented contracts: RS256 signature, exact issuer/tenant/API audience, Entra v2,
delegated scope, required role mapping, token validity times, API subject and approved authorized
party. Distinguish requirements from independently observed raw claims; do not claim manual claim
inspection/extraction.

Operator-reported startup and supplied browser evidence:

```text
SESSION_START_COMMAND_UTC: 2026-11-29T07:29:00Z
BOOTSTRAP_HTTPS: READY
EXECUTION_AUTHORIZED: NO
IDENTITY_VERIFICATION: PASS
CANONICAL_OWNER_DERIVATION: PASS
PROTECTED_EVIDENCE_EXPORT: PASS
VERIFIED_AT_UTC: 2026-11-29T07:30:59.270923Z
```

Export was subsequently operator-confirmed; the precise candidate timestamp came from later
local review. Startup command time is not a separately supplied HTTPS readiness timestamp.
Invent no login/logout/readiness/shutdown timestamp.

Operator-supplied candidate metadata:

```text
FILENAME: enrollment-candidate.json
FILE_TYPE: REGULAR
FILE_SIZE_BYTES: 606
FILE_MODE: 0600
HARD_LINK_COUNT: 1
OWNER: OPERATOR
EVIDENCE_DIRECTORY_MODE: 0700
PENDING_EVIDENCE_FILE_PRESENT: NO
```

Do not access/reproduce actual candidate. Shutdown/browser cleanup:

```text
PROTECTED_EXPORT_UI_STATUS: PASS
BROWSER_LOGOUT: COMPLETE
POLYMIND_SITE_DATA_CLEANUP: COMPLETE
PRIVATE_BROWSER_WINDOWS_CLOSED: YES
WSL_PORT_9443_RELEASED: YES
WSL_PORT_8503_RELEASED: YES
WINDOWS_PORT_9443_RELEASED: YES
REMAINING_BOOTSTRAP_PROCESSES: NONE_OBSERVED
```

Distinguish observed process/listener checks from operator-confirmed browser cleanup and from
global provider-session/API-token revocation, which are not established.

Operator removed temporary native Streamlit configuration, certificate/key copies, preparation
script, session/preparation directories; evidence directory/candidate remained intact:

```text
EVIDENCE_DIRECTORY_MODE: 0700
CANDIDATE_FILE_MODE: 0600
CANDIDATE_FILE_SIZE_BYTES: 606
CANDIDATE_HARD_LINK_COUNT: 1
GIT_WORKING_TREE: CLEAN
```

Ordinary unlinking does not guarantee secure storage/process-memory/browser-profile erasure.
Original encrypted recovery and PKI materials remain operator-held.

```text
STAGE_3_CONTROLLED_AUTHENTICATION: COMPLETE
LOCAL_HTTPS_STARTUP: PASS
ACTUAL_ENTRA_AUTHENTICATION: PASS
API_ACCESS_TOKEN_VERIFICATION: PASS
CANONICAL_OWNER_DERIVATION: PASS
PROTECTED_ENROLLMENT_CANDIDATE_EXPORT: PASS
BROWSER_SESSION_CLEANUP: OPERATOR_CONFIRMED
BOOTSTRAP_PROCESS_SHUTDOWN: PASS
LOOPBACK_PORT_RELEASE: PASS
TEMPORARY_CREDENTIAL_CLEANUP: PASS
PROTECTED_EVIDENCE_PRESERVED: PASS
PRODUCTION_ENROLLMENT: NOT_PERFORMED
EXECUTION_AUTHORIZED: NO
```

## 7. Operational Stage 4 — Enrollment evidence review

Document the exact eleven-field schema and field semantics only:

```text
schema_version
purpose
issuer
tenant_id
subject
canonical_tenant_id
canonical_owner_id
api_audience
verified_at_utc
token_expires_at_utc
execution_authorized
```

```text
SCHEMA_VERSION: phase19b-enrollment-candidate/1
PURPOSE: phase19b_identity_bootstrap
EXECUTION_AUTHORIZED: false
```

Never include actual API subject, canonical tenant/owner IDs, tokens, complete claims, cookies
or credentials. Reconcile the committed algorithm without executing against operational data:

```python
tenant = stable_id(
    "polymind-identity/1/tenant",
    issuer,
    tenant_identity,
)

owner = stable_id(
    "polymind-identity/1/owner",
    issuer,
    tenant_identity,
    subject,
)
```

Exact verified tuple is `[issuer, tenant UUID, API access-token sub]`; directory object ID,
email, display name and ID-token subject must not substitute.

Operator independently ran read-only candidate validation using committed production helpers,
without reauthentication, Azure, authority initialization or enrollment. Supplied sanitized results:

```text
REVIEWED_REVISION: PASS
CLEAN_WORKING_TREE: PASS
EVIDENCE_DIRECTORY_CONTENTS: PASS
RECORDED_FILE_SIZE: PASS
PROTECTED_FILE_CUSTODY: PASS
EXACT_JSON_FIELDS: PASS
JSON_FIELD_TYPES: PASS
SCHEMA_VERSION: PASS
EVIDENCE_PURPOSE: PASS
ISSUER_MATCH: PASS
TENANT_MATCH: PASS
API_AUDIENCE_MATCH: PASS
API_SUBJECT_STRUCTURE: PASS
CANONICAL_TENANT_MATCH: PASS
CANONICAL_OWNER_MATCH: PASS
UTC_TIMESTAMP_FORMAT: PASS
AUTHORIZED_SESSION_WINDOW: PASS
VERIFICATION_TIME_NOT_FUTURE: PASS
TOKEN_VALID_AT_EXPORT: PASS
EXECUTION_DISABLED: PASS
ENROLLMENT_EVIDENCE_VALIDATION: PASS
PRODUCTION_ENROLLMENT_PERFORMED: NO
```

Historical acquisition timestamps:

```text
VERIFIED_AT_UTC: 2026-11-29T07:30:59.270923Z
TOKEN_EXPIRES_AT_UTC: 2026-11-29T08:42:45Z
TOKEN_TIME_STATUS_AT_OPERATOR_REVIEW: UNEXPIRED
EVIDENCE_SHA256_BASELINE: ESTABLISHED_BY_OPERATOR
```

Do not infer token status at documentation time from earlier status. Expiry is acquisition
evidence, not enrollment/execution authority. Actual checksum stays protected; do not retrieve
candidate or independently regenerate it.

Explicit provenance limitations: candidate follows successful live verification; export
reverifies before publication; candidate is unsigned and owner-editable; schema validation
establishes internal consistency; ID recomputation establishes production compatibility; checksum
is an integrity baseline, not authenticity. Candidate is neither independent signed enrollment
authority nor execution permission. Original token signature was verified in Stage 3, not
independently reverified in Stage 4; token deliberately not retained for documentation. Future
enrollment needs separate provenance/configuration authorization; another authorized
authentication may be needed if acquisition evidence is insufficient. Do not weaken limitations
for an unconditional readiness claim.

```text
STAGE_4_ENROLLMENT_EVIDENCE_REVIEW: COMPLETE
CANDIDATE_SCHEMA_VALIDATION: PASS
APPROVED_IDENTITY_ANCHOR_VALIDATION: PASS
CANONICAL_TENANT_RECOMPUTATION: PASS
CANONICAL_OWNER_RECOMPUTATION: PASS
ACQUISITION_TIMESTAMP_VALIDATION: PASS
TOKEN_VALID_AT_EXPORT: PASS
EVIDENCE_INTEGRITY_BASELINE: ESTABLISHED
EVIDENCE_PROVENANCE_REVIEW: COMPLETE_WITH_DOCUMENTED_LIMITATIONS
PRODUCTION_ENROLLMENT: NOT_PERFORMED
```

## 8. Architectural and operational impact

Explain the resolved dependency: production startup needs verified identity/owner-bound
configuration; browser identity acquisition ordinarily needs an authentication interface.
Isolated bootstrap now acquires identity without production startup. Established capabilities
are actual approved-browser Entra login, independent API-token verification, production-compatible
derivation, protected candidate acquisition, controlled lifecycle and separation of identity
evidence from enrollment/execution. Describe remaining authorizations; claim no production
operator enrollment or validated live Azure integration.

## 9. Remaining Phase 19B activities

Reconcile authoritative runbook and Gates A–E, preserving ordering/approvals and Gate A BLOCKED:

1. **Secure Azure credential transfer:** verify an operator-controlled mechanism for native OIDC
   configuration, designated server certificate/key, provider credentials if subsequently
   authorized, and independently approved execution-verification material. Separate preparation,
   synthetic mechanism verification and actual provisioning. No transfer now.
2. **Enrollment/owner-bound runtime:** separate authorization; protected tuple mapping, canonical
   tenant/owner binding, RuntimeManifest preparation, explicit execution-disabled configuration
   where supported. No enrollment or sensitive manifest generation now.
3. **Source/privacy:** immutable identity/content integrity, ownership/classification/rights/
   retention, source approval, consent/exposure/privacy/quality, semantic/session approvals.
4. **Provider/finance/quota:** endpoint/deployment/model/capabilities/credential custody, context/
   input/output, RPM/TPM/concurrency, tariffs/currency, tenant/owner budgets, obligations/shared
   consumer exclusivity, authorized windows and bounded expenditure.
5. **Independent execution:** signer/trust anchors/key IDs, operator binding, scopes/resources,
   revocation/windows/call/financial bounds. Generate no keys, approvals or signatures.
6. **Subsequent deployment:** retain separately approved infrastructure revalidation, secure
   provisioning, authority initialization, controlled deployment/live verification, shutdown,
   reconciliation and recovery. Introduce no formal phase numbering system.

## 10. Required deliverables

Create this historical prompt and the formal report at:

```text
docs/codex/prompts/phase_19b_local_identity_bootstrap_operational_evidence_consolidation.md
docs/codex/reports/phase_19b_local_identity_bootstrap_operational_evidence_consolidation.md
```

Report sections required: executive outcome; scope/authorization; baseline; sources/evidence
classes; engineering/CI; all four stages; timeline; architecture/dependency; protected custody;
cleanup; security/residual limits; remaining Gate A; remaining 19B; changed files; documentation
verification; independent pre-commit review; final status; proposed Git checkpoint.

Inspect and minimally update only necessary current documents: README, security Entra guide,
VM and bootstrap runbooks, deployment architecture and implementation plan (paths in section 2).
Do not automatically modify every file; give a factual need/justification. Preserve future-use
authorization requirements and all historical prompts/reports unchanged.

## 11. Evidence classification

Classify every material claim appropriately:

```text
REPOSITORY_VERIFIED
HISTORICAL_ENGINEERING_EVIDENCE
INDEPENDENT_GITHUB_CI_VERIFICATION
OPERATOR_SUPPLIED_TERMINAL_EVIDENCE
OPERATOR_REPORTED_BROWSER_EVIDENCE
OPERATOR_ATTESTATION
ARCHITECTURAL_CONTRACT
DOCUMENTED_LIMITATION
NOT_INDEPENDENTLY_VERIFIED
PENDING_OPERATIONAL_AUTHORIZATION
```

Distinguish prior evidence from task observations. Supplied evidence is sufficient; do not
reconstruct authentication operationally. Invent no timestamps, secret checks, authority/source
approvals or infrastructure state. Qualify claims as operator-confirmed, supplied terminal
evidence, consistent with committed implementation, historical acquisition, or not repeated here.

## 12. Strict security and execution boundaries

This is documentation-only. Do not access/search/read/hash/decrypt/copy/modify actual candidate,
operator evidence directories, encrypted OIDC/native secrets, CA/TLS/SSH private keys,
passphrases, Google Drive archives, provider credentials, operational dotenv, actual tokens,
cookies/profiles, production authorities or private runtime configuration. Do not request them.
Publish no sensitive identity, private path, actual candidate checksum or credential.

Do not run bootstrap `serve`, preparation scripts, Entra login/token/JWKS/discovery/exchange,
Azure activation/infrastructure/SSH/Tailscale, credential transfer, Compose startup, production
image rebuild, authority initialization/enrollment/source/execution approvals, provider/model
requests, cloud/financial changes or dependency installation. Only read-only CI metadata is
permitted externally for engineering reconciliation.

Do not modify application/test/identity/security/TLS code, Dockerfiles/Compose/Kubernetes/Helm,
dependencies/workflows/runtime manifests/configuration or existing historical prompts/reports.
If an implementation defect appears, document a separate finding and stop before code changes.
Do not stage/commit/push/merge/rebase/change branches/history or trigger CI; index stays empty.

## 13. Documentation verification

No repeat full 3,418-test suite, Docker build or cloud validation is required. Use existing tools:

1. Initial/final HEAD identical.
2. Production source unchanged.
3. Tests unchanged.
4. Workflow/dependencies unchanged.
5. All existing historical prompts/reports byte-identical.
6. Exact approved documentation-only inventory.
7. Markdown links/repository paths valid.
8. Consistent chronology/timestamps.
9. Exact eleven-field schema matches code.
10. Canonical algorithm matches production.
11. CI identifiers/available hosted evidence verified.
12. Credential/sensitive identity leak review.
13. Relevant code/command snippets statically validated.
14. Git whitespace checks.
15. Empty index.

Execute no operational commands embedded in the report. If non-documentation changes are
detected, stop and report scope violation.

## 14. Independent pre-commit review

Separately inspect complete diff plus untracked candidates. Check all four stages, actual
authentication/export/ID validation, evidence attribution, unchanged production cookie,
accurate cleanup, unsigned historical candidate, no enrollment/execution grant or sensitive
identity publication, explicit isolation/manual PKI limits, attributed backup custody, visible
Gate A blockers, 19B ACTIVE/19C NOT_STARTED and no unnecessary implementation/architecture
changes. Give exact file inventory/justifications.

## 15. Acceptance gates

| Gate | Requirement |
|---|---|
| A1 | Baseline reconciled |
| A2 | Historical engineering preserved |
| A3 | Hosted CI verified or inability explicit |
| A4 | All four stages documented |
| A5 | Actual authentication accurately consolidated |
| A6 | Schema/production derivation reconciled |
| A7 | Provenance/integrity limitations documented |
| A8 | Sensitive evidence/credentials unaccessed |
| A9 | Enrollment/execution unauthorized |
| A10 | Remaining Gate A obligations accurate |
| A11 | Production/tests/workflows unchanged |
| A12 | Documentation verification complete |
| A13 | Separate pre-commit review complete |
| A14 | Empty staging index |

Do not mark PASS without support. These task acceptance gates are distinct from operational
Gate A–E and the plan's independent approval gates.

## 16. Final status contract

Return this structure, populating documentation fields from actual verification and attributing
historical operational statuses:

```text
TASK_TYPE: DOCUMENTATION_ONLY
REVIEWED_BASELINE_COMMIT:
REPOSITORY_BASELINE_VERIFIED:
HISTORICAL_ENGINEERING_EVIDENCE_RECONCILED:
HOSTED_CI_VERIFICATION:
FULL_REGRESSION_HISTORICAL_RESULT: PASS_3418
STAGE_1_SECURITY_READINESS: COMPLETE
STAGE_2_LOCAL_PREPARATION: COMPLETE
STAGE_3_CONTROLLED_AUTHENTICATION: COMPLETE
STAGE_4_ENROLLMENT_EVIDENCE_REVIEW: COMPLETE
INDEPENDENT_BACKUP_CUSTODY: OPERATOR_CONFIRMED
BACKUP_VERIFICATION: OPERATOR_CONFIRMED
MANUAL_PKI_RISK_ACCEPTANCE: ACCEPTED
LOCAL_HTTPS_STARTUP: PASS
ACTUAL_ENTRA_AUTHENTICATION: PASS
API_ACCESS_TOKEN_VERIFICATION: PASS
CANONICAL_IDENTITY_DERIVATION: PASS
PROTECTED_ENROLLMENT_CANDIDATE_EXPORT: PASS
CANDIDATE_SCHEMA_VALIDATION: PASS
CANDIDATE_CANONICAL_ID_VALIDATION: PASS
CANDIDATE_INTEGRITY_BASELINE: ESTABLISHED
CANDIDATE_PROVENANCE: REVIEWED_WITH_DOCUMENTED_LIMITATIONS
CANDIDATE_INDEPENDENTLY_SIGNED: NO
BROWSER_CLEANUP: OPERATOR_CONFIRMED
BOOTSTRAP_PROCESS_SHUTDOWN: PASS
TEMPORARY_CREDENTIAL_CLEANUP: PASS
PROTECTED_EVIDENCE_PRESERVED: PASS
LOCAL_IDENTITY_BOOTSTRAP: COMPLETE
OPERATIONAL_EVIDENCE_CONSOLIDATION:
PRODUCTION_ENROLLMENT: NOT_PERFORMED
EXECUTION_AUTHORIZED: NO
SECURE_AZURE_CREDENTIAL_TRANSFER: PENDING
OWNER_BOUND_RUNTIME_CONFIGURATION: PENDING
SOURCE_AND_PRIVACY_APPROVALS: PENDING
PROVIDER_FINANCIAL_QUOTA_CONFIGURATION: PENDING
INDEPENDENT_EXECUTION_AUTHORITY: PENDING
PRODUCTION_CODE_CHANGED: NO
TEST_CODE_CHANGED: NO
WORKFLOW_CHANGED: NO
DEPENDENCIES_CHANGED: NO
OPERATIONAL_CANDIDATE_ACCESSED: NO
OPERATIONAL_CREDENTIALS_ACCESSED: NO
NEW_ENTRA_AUTHENTICATION_PERFORMED: NO
AZURE_VM_ACTIVATED: NO
PROVIDER_REQUESTS: 0
REAL_INFERENCE_CALLS: 0
FULL_REGRESSION_RERUN: NOT_REQUIRED_DOCUMENTATION_ONLY
DOCUMENTATION_VERIFICATION:
HISTORICAL_RECORD_PRESERVATION:
PRE_COMMIT_REVIEW:
CHANGED_FILE_INVENTORY:
GIT_STAGED: NO
GIT_COMMITTED: NO
GIT_PUSHED: NO
PHASE19A_STATUS: COMPLETE
PHASE19B_STATUS: ACTIVE
PHASE19C_STATUS: NOT_STARTED
GATE_A_OPERATIONAL_CLOSURE: BLOCKED
```

## 17. Proposed future Git checkpoint

After verification propose, without executing staging/commit/push:

```text
docs: consolidate Phase 19B local identity bootstrap operational evidence
```

Provide exact recommended staging inventory.

## 18. Final handoff

Provide executive outcome, exact report/prompt paths, changed inventory, documentation
verification, acceptance gates, independent pre-commit verdict, remaining security/operational
limits, final status contract, proposed commit and recommended next 19B operational activity.
STOP after consolidation/verification/handoff. Do not continue into credential transfer,
enrollment, Azure activation, provider integration or inference.
