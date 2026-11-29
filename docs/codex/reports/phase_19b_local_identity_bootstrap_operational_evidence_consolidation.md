# Phase 19B — Local Identity Bootstrap operational evidence consolidation

29 November 2026. Estudio PolyMind; operator: Susanta Hazra. Evidence period:
26–29 November 2026. Documentation checkpoint on `master` at
`a4d3531f93486d651487d37d522a0de115cf3748`.
The [historical task record](../prompts/phase_19b_local_identity_bootstrap_operational_evidence_consolidation.md)
preserves the supplied requirements and sanitized operational evidence.

## 1. Executive outcome

**Local Identity Bootstrap is COMPLETE in its bounded local operational scope.** The supplied
operator evidence records security readiness, protected local preparation, one successful
actual Microsoft Entra browser authentication with independent API access-token verification,
protected candidate export, shutdown/cleanup and read-only enrollment evidence review.
These are **OPERATOR_SUPPLIED_TERMINAL_EVIDENCE**, **OPERATOR_REPORTED_BROWSER_EVIDENCE** and
**OPERATOR_ATTESTATION** conclusions, reconciled with the committed implementation rather than
repeated operationally during this task.

**REPOSITORY_VERIFIED / INDEPENDENT_GITHUB_CI_VERIFICATION / HISTORICAL_ENGINEERING_EVIDENCE:** the clean starting repository
matches the requested baseline; hosted CI succeeded for that exact revision. The final
historical engineering regression is 3,418 passed, zero failures/errors/skips. Documentation
verification and a separate pre-commit review establish the documentation checkpoint only.

The startup dependency preventing acquisition of the real API-token subject before production
initialization has been resolved locally. The retained candidate is unsigned, owner-editable
historical identity evidence, with documented provenance limitations. No production enrollment,
runtime initialization or execution grant follows. **Operational Gate A remains BLOCKED;
Phase 19A COMPLETE; Phase 19B ACTIVE; Phase 19C NOT_STARTED.**

## 2. Task scope and authorization boundaries

**REPOSITORY_VERIFIED:** this task inspected public repository contracts/history, consolidated
the supplied evidence, retrieved read-only GitHub Actions metadata and changed only the eight
documentation files listed in section 17. No application, test, workflow, dependency, deployment
configuration or historical prompt/report was changed. No dependencies were installed and no
full regression, Docker build or cloud validation was rerun.

**PENDING_OPERATIONAL_AUTHORIZATION:** this task grants no further authentication, credential
transfer, protected identity mapping, enrollment, authority initialization, execution signing,
Azure activation, provider request or inference. No bootstrap check/serve or preparation script
was executed here. No operational token, JWKS, OAuth discovery or code exchange was requested.
No SSH/Tailscale connection, Compose startup or production image rebuild occurred.

**DOCUMENTED_LIMITATION:** private candidate/evidence directories, native secrets/encrypted
OIDC configuration, CA/server/SSH private keys, GPG passphrases, Google Drive archives, actual
tokens/cookies/profiles, operational dotenv, private runtime configuration and production
authorities were not searched, opened, hashed, decrypted, copied or modified. No such materials
were requested from the operator. All operational metadata below came from the supplied task.

## 3. Reviewed repository baseline

**REPOSITORY_VERIFIED:** root AGENTS.md was read; repository instruction discovery found no
nested AGENTS.md and no additional ancestor instruction file. The repository contains the
existing API/UI, graph/RAG, provider infrastructure, security/governance, document services,
deployment profiles, tests and documentation. Relevant contracts were located by repository
inspection, including `deployment/phase19/runtime.py` and `security/execution.py`.

Initial branch was `master`; HEAD and local `origin/master` both resolved to
`a4d3531f93486d651487d37d522a0de115cf3748`. Initial tracked/untracked status, staged names,
diff and whitespace diagnostics were empty. Local tracking-reference agreement is not a new
fetch or proof of current remote branch state; the independently read CI SHA is recorded below.
Final HEAD is identical and the index remains empty. No branch/history/remote mutation occurred.

The inspected five-commit sequence is:

| Checkpoint | Full revision | Recorded purpose |
|---|---|---|
| `e0ad729` | `e0ad729e96934167e616bb63e37efe195f75a43f` | Private HTTPS origin and deployment integration |
| `f5343e4` | `f5343e46054d1ef2110307bdf941ebce6a3fd9a4` | Streamlit OIDC preparation and secure provisioning |
| `b5f1692` | `b5f16926100ca1712f85c39f5fc579fbad88829d` | Operational evidence and Gate A review |
| `94c13e6` | `94c13e6fed46b306087bd92bd2b8061cc6e7d878` | Local Identity Bootstrap Utility |
| `a4d3531` | `a4d3531f93486d651487d37d522a0de115cf3748` | Integration-test CI portability correction |

Before edits, SHA-256 baselines were recorded for all **221 existing tracked historical
prompt/report files**, solely repository documents. Their final bytes match those baselines
and committed content. The actual operational candidate was never part of this comparison.

## 4. Source inventory and evidence classification

The following classifications apply to the material claims in their labeled sections,
tables and status blocks. A contract, a historical test and a reported live observation are
different kinds of evidence; none is silently promoted to another.

| Category | Meaning in this report |
|---|---|
| REPOSITORY_VERIFIED | Source, tests, configuration contracts, Git state or static documentation checks directly inspected during this task |
| HISTORICAL_ENGINEERING_EVIDENCE | Prior recorded engineering/test/procedure results inspected, without rerunning them |
| INDEPENDENT_GITHUB_CI_VERIFICATION | Read-only hosted run/job/step metadata retrieved during this task |
| OPERATOR_SUPPLIED_TERMINAL_EVIDENCE | Sanitized executed preflight, file/process/listener or candidate-validation results supplied in the task |
| OPERATOR_REPORTED_BROWSER_EVIDENCE | Supplied browser verification/export status; no new browser session here |
| OPERATOR_ATTESTATION | Custody, backup verification, authorization/risk decisions and browser cleanup confirmed by the operator |
| ARCHITECTURAL_CONTRACT | Implemented trust, identity, enrollment, runtime and execution boundaries established by source inspection |
| DOCUMENTED_LIMITATION | Explicit limit of evidence, implementation or assurance |
| NOT_INDEPENDENTLY_VERIFIED | An external detail was not independently retrieved/repeated during this task |
| PENDING_OPERATIONAL_AUTHORIZATION | A future action needs its own review and authorization |

| Source inspected | Use and evidence scope |
|---|---|
| [AGENTS.md](../../../AGENTS.md), [README](../../../README.md) | Repository constraints and current status reconciliation; REPOSITORY_VERIFIED |
| [Entra security contract](../../security/entra_v2.md) | Access-token versus ID-token, scope/role and authorization boundaries; ARCHITECTURAL_CONTRACT |
| [VM runbook](../../operations/phase_19_vm.md), especially [Gates A–E](../../operations/phase_19_vm.md#next-authorized-session--gates-ae) | Full input matrix, ordering, provisioning, recovery and approval obligations; ARCHITECTURAL_CONTRACT |
| [Bootstrap runbook](../../operations/phase_19_identity_bootstrap.md) | Separate session/evidence/preparation custody, future authorization, native OAuth and cleanup; ARCHITECTURAL_CONTRACT |
| [Deployment architecture](../../evaluation/phase_19_deployment_architecture.md), [implementation plan](../../evaluation/phase_19_implementation_plan.md) | Five services, separate approval gates, deployment boundaries and phase status; ARCHITECTURAL_CONTRACT |
| [Private HTTPS report](phase_19b_private_https_origin_configuration_and_integration_verification.md) and [prompt](../prompts/phase_19b_private_https_origin_configuration_and_integration_verification.md) | Selected origin, TLS contract, image provenance and historical offline validation |
| [OIDC preparation report](phase_19b_streamlit_oidc_configuration_preparation.md) and [prompt](../prompts/phase_19b_streamlit_oidc_configuration_preparation.md) | Native configuration contract, credential preparation and original transfer assumptions |
| [Operational reconciliation report](phase_19b_operational_evidence_reconciliation_and_gate_a_readiness_review.md) and [prompt](../prompts/phase_19b_operational_evidence_reconciliation_and_gate_a_readiness_review.md) | Historical local encryption/integrity evidence, PKI policy, complete Gate A matrix and conditional transfer alternative |
| [Bootstrap utility report](phase_19b_local_identity_bootstrap_utility.md) and [prompt](../prompts/phase_19b_local_identity_bootstrap_utility.md) | Implemented isolation/lifecycle, identity/export contracts and initial 3,417-test result |
| [CI portability report](phase_19b_identity_bootstrap_ci_portability_correction.md) and [prompt](../prompts/phase_19b_identity_bootstrap_ci_portability_correction.md) | Corrected test assumptions and final 3,418-test regression; HISTORICAL_ENGINEERING_EVIDENCE |
| [Bootstrap core](../../../deployment/phase19/identity_bootstrap/core.py), [files](../../../deployment/phase19/identity_bootstrap/files.py), [UI](../../../deployment/phase19/identity_bootstrap/ui.py), [launcher](../../../deployment/phase19/identity_bootstrap/__main__.py) and package initializer | Trust anchors, schema, fresh verification, protected publication and 900-second serving lifecycle; REPOSITORY_VERIFIED |
| [OIDC verifier](../../../security/identity.py), [Principal](../../../security/models.py), [stable_id](../../../documents/models.py), [runtime manifest/build](../../../deployment/phase19/runtime.py), [security runtime](../../../security/runtime.py) | Production cryptographic checks, canonical domains and owner-bound runtime prerequisites; REPOSITORY_VERIFIED |
| [Source/session contracts](../../../documents/pilot/models.py), [execution verifier](../../../security/execution.py) | Independent source/privacy/session and signed execution restrictions; ARCHITECTURAL_CONTRACT |
| [Unit tests](../../../tests/unit/test_identity_bootstrap.py), [integration tests](../../../tests/integration/test_identity_bootstrap_flow.py), [CI workflow](../../../.github/workflows/ci.yml) | Contract coverage and portability branches inspected, not executed/changed |
| Supplied task evidence, preserved in the [new prompt](../prompts/phase_19b_local_identity_bootstrap_operational_evidence_consolidation.md) | All new operational outcomes, timestamps, sanitized metadata and operator decisions; classified individually below |
| [Hosted run](https://github.com/Susanta2025-lab/estudio-polymind-llm-orchestration/actions/runs/45966945635) and [build job](https://github.com/Susanta2025-lab/estudio-polymind-llm-orchestration/actions/runs/45966945635/job/140397773823) | Newly retrieved run/job metadata; INDEPENDENT_GITHUB_CI_VERIFICATION |

Historical dated findings remain intact. Statements that the actual API subject/login or
independent backup custody were unknown describe their earlier checkpoints; sections 6–9
supersede those pending descriptions only within the newly supplied local operational scope.

## 5. Engineering and CI verification

**HISTORICAL_ENGINEERING_EVIDENCE:** the portability report records the final full offline
invocation, after restoring discovery of the already installed Helm executable:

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

Counts overlap and must not be summed. The initial utility report's 3,417-test result and
the portability report's initial 3,414-pass/four-Helm-skip run are preserved historical results,
not the final regression. The final run has zero skips. Its warnings were 156 existing
pytest record-property/xunit2 advisories and seven existing aiohttp AppKey advisories.

The final runner had a CI-compatible parent environment without `PYTHONPATH`, an independent
Python-startup parent/child offline socket guard, restricted environment and synthetic inputs.
Both present/absent parent-path native lifecycle cases are covered. **DOCUMENTED_LIMITATION:**
Python-process test isolation does not establish operational destination-level egress
enforcement, a host firewall or an OS filesystem sandbox. None was added by this task.

**INDEPENDENT_GITHUB_CI_VERIFICATION:** GitHub connector GETs of the run and its `/jobs`
subresource confirmed:

| Metadata | Retrieved result |
|---|---|
| Workflow / run / attempt | Estudio PolyMind CI / `45966945635` / 1 |
| Branch / event | `master` / `push` |
| HEAD | `a4d3531f93486d651487d37d522a0de115cf3748` |
| Run state / conclusion | `completed` / `success` |
| Run start | `2026-11-27T08:36:13Z` |
| Run update | `2026-11-27T08:48:12Z` |
| Start-to-update interval | 719 seconds / 11m59s, matching the supplied duration |
| Jobs returned | One: `build`, ID `140397773823`, `completed` / `success` |
| Job start / completion | `2026-11-27T08:36:16Z` / `2026-11-27T08:48:11Z` |

Run `updated_at` is not relabeled as a distinct run-completion timestamp. The job exposes its
own completion timestamp. Every returned step succeeded, including repository checkout,
Python setup, dependency installation, import validation, automated tests, Helm setup/security
validation, Compose configuration validation and Docker build, plus setup/post-job cleanup.
No CI log, artifact download, rerun or workflow trigger was needed. Metadata verifies stage
conclusions; this task does not claim to have independently recounted hosted test cases.

**DOCUMENTED_LIMITATION:** CI success is build/test evidence. It does not deploy or replace
the Azure-staged application image. The historically staged image/source checkpoint and pinned
Azure Compose/vendor artifacts retain their earlier provenance and acceptance limits. Native
bootstrap needs no image rebuild; no new image equivalence or Azure image inspection is claimed.

## 6. Stage 1 — Security readiness

**OPERATOR_SUPPLIED_TERMINAL_EVIDENCE:** the operator verified these existing encrypted files;
neither was accessed during this documentation task:

| Artifact basename | Bytes | Mode | Ownership |
|---|---:|---|---|
| `streamlit.toml.gpg` | 474 | `0600` | Operator |
| `phase19-private-ca-20261126.tar.gpg` | 8473 | `0600` | Operator |

**HISTORICAL_ENGINEERING_EVIDENCE:** the earlier operational reconciliation records supplied
AES-256 GPG encryption, local decrypt/content comparison for the OIDC configuration and local
decrypt/archive-source comparison for the PKI backup. Those are previously documented local
cryptographic/integrity observations, not newly executed checks or a disaster-recovery rehearsal.

**OPERATOR_ATTESTATION:** the operator subsequently archived the encrypted recovery backups,
uploaded the archive to independent Google Drive storage and confirmed final backup verification.
Independent off-device recovery custody and backup verification are therefore
**OPERATOR_CONFIRMED**. Google Drive is off-device storage; it is not offline storage.
**NOT_INDEPENDENTLY_VERIFIED:** no downloaded-copy checksum comparison or recovery-test output
was supplied for independent review; cloud access controls, decryption/recovery details and
passphrase custody verification are not inferred. No Drive access or archive retrieval occurred.

**OPERATOR_ATTESTATION:** on **27 November 2026**, the operator explicitly accepted all four
manual PKI conditions for bounded private development:

1. Manual certificate renewal and revocation management.
2. CRL generation does not guarantee browser-level revocation enforcement.
3. Operator responsibility for renewal, CRL refresh and protected CA custody.
4. Immediate suspension of affected services on compromise, followed by necessary revocation,
   trust withdrawal or certificate replacement and revalidation before resumption.

**HISTORICAL_ENGINEERING_EVIDENCE / OPERATOR_ATTESTATION:** established policy and obligations:

| Parameter | Policy |
|---|---|
| Root / server / CRL validity | 1825 days / 90 days / 7 days |
| Root / leaf renewal lead | 180 days / 30 days |
| CRL refresh lead | 1 day |
| CRL refresh target | `2026-12-02T12:49:29Z` |
| Server renewal target | `2027-01-25T12:43:03Z` |
| Root renewal target | `2031-05-29T12:23:59Z` |

These are manual operator maintenance deadlines, not automatically scheduled jobs.
**DOCUMENTED_LIMITATION:** no automatic renewal, CRL distribution or enforced browser
revocation checking is implemented. Risk acceptance records responsibility, not mitigation
automation or a universal security approval.

```text
STAGE_1_SECURITY_READINESS: COMPLETE
ENCRYPTED_RECOVERY_ARTIFACTS: PREPARED
INDEPENDENT_BACKUP_CUSTODY: OPERATOR_CONFIRMED
BACKUP_VERIFICATION: OPERATOR_CONFIRMED
MANUAL_PKI_RISK_ACCEPTANCE: EXPLICITLY_ACCEPTED
AUTOMATED_REVOCATION_ENFORCEMENT: NOT_IMPLEMENTED
```

## 7. Stage 2 — Local preparation

**OPERATOR_SUPPLIED_TERMINAL_EVIDENCE:** successful preflight recorded:

| Area | Supplied observation |
|---|---|
| Git | `master`, exact `a4d3531f93486d651487d37d522a0de115cf3748`, clean tree, local/remote synchronization PASS |
| Versions | Python 3.10.13; Streamlit 1.58.0; Authlib 1.9.5 |
| WSL | NAT networking |
| Listeners | WSL 9443/8503 and Windows 9443 AVAILABLE at preflight |
| Resolution | `polymind.test` → `127.0.0.1` |
| Windows trust | Current-user public CA trust PRESENT; CA private key present NO |

Version, network, listener and trust observations were not repeated here. Port availability is
time-specific. The approved origin remains `https://polymind.test:9443`, gateway loopback
`127.0.0.1:9443`, native worker `127.0.0.1:8503`, exact callback
`https://polymind.test:9443/oauth2callback` (**ARCHITECTURAL_CONTRACT**).

**OPERATOR_SUPPLIED_TERMINAL_EVIDENCE:** public-certificate and CRL preflight:

| Public object | Supplied dates / properties |
|---|---|
| Root CA | Not before `2026-11-26T12:23:59Z`; not after `2031-11-25T12:23:59Z` |
| Server | Not before `2026-11-26T12:43:03Z`; not after `2027-02-24T12:43:03Z` |
| Server extensions | TLS Web Server Authentication; SAN `DNS:polymind.test` |
| CRL | Last update `2026-11-26T12:49:29Z`; next update `2026-12-03T12:49:29Z` |

Root/server fingerprints MATCH; certificate validity, serverAuth EKU, SAN, CRL signature,
chain, OpenSSL hostname verification and explicit OpenSSL revocation checking all PASS.
Actual fingerprints need not be republished. **DOCUMENTED_LIMITATION:** this explicit OpenSSL
check does not prove a browser performed or will enforce revocation checking.

**OPERATOR_SUPPLIED_TERMINAL_EVIDENCE:** the operator created three separate protected areas:
session inputs, retained evidence and preparation script. Directories were operator-owned
`0700`. Preparation and evidence were distinct; the retained candidate was not placed among
temporary credentials. Existing designated leaf/key materials were identified; the reviewed
script was extracted directly from the committed runbook, syntax-checked and created with
protected access. The operator decrypted existing OIDC TOML through stdin, generated an
independent temporary cookie secret, and created protected temporary native/TLS inputs.

**OPERATOR_ATTESTATION:** original encrypted configuration and the production cookie secret
were preserved; `PRODUCTION_COOKIE_CHANGED: NO`. The non-operational bootstrap `check`
reported configuration/port readiness without starting authentication. No operational script
or check was repeated during documentation.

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

## 8. Stage 3 — Controlled authentication

### Authorization and freshness

**OPERATOR_SUPPLIED_TERMINAL_EVIDENCE:** on 29 November, the operator rechecked exact reviewed
revision, clean tree, existing private inputs, ownership, modes, single-link regular files,
configuration preflight and local startup readiness. **OPERATOR_ATTESTATION:** protected
temporary credential custody and documented local isolation limitations were accepted.
Authorization covered **one local session**, including explicit protected candidate export,
within the implemented 15-minute serving window. Azure VM activation, production enrollment
and model inference were explicitly excluded. This was a bounded authorization; it is not a
standing authorization for another session or a future-use runbook grant.

### Architecture and token verification

**REPOSITORY_VERIFIED / ARCHITECTURAL_CONTRACT:** the committed flow is:

```text
Windows private browser <-> Microsoft Entra authorization/login
          |
          | approved local HTTPS origin and OAuth callback
          v
127.0.0.1:9443 local TLS gateway
          |
          v
127.0.0.1:8503 native Streamlit/Authlib worker
          | server-side metadata and authorization-code exchange with Entra
          v
API access-token selection from native access slot
          |
          v
Production OIDCVerifier (configured HTTPS JWKS verification)
          |
          v
Bootstrap-only approved browser-client check of signed azp
          |
          v
Production Principal canonical tenant/owner scope
          |
          v
Explicit operator export -> fresh verification -> protected candidate publication
```

Browser-facing redirects/login traffic and worker-side metadata/code exchange/JWKS traffic
are separate. Native Streamlit/Authlib handles OAuth; the bootstrap does not implement a new
issuer or select the ID token. The API access token passes the existing production verifier
before the same verified token's `azp` is compared with the approved browser client. Production
OIDCVerifier itself does not add that client check; it is bootstrap-specific.

The implemented requirements are:

| Verification boundary | Committed requirement |
|---|---|
| Cryptography/trust | RS256; bounded trusted RSA keys/headers; configured tenant-specific HTTPS JWKS, no token-selected trust URL |
| Issuer / tenant | Exact approved public-cloud v2 issuer and tenant UUID |
| API audience | Exact scalar API client UUID, distinct from browser client, Graph or scope URI |
| Token profile | Entra `ver=2.0`, delegated user identity, no conflicting ID/app-token discriminator |
| Delegated scope | Space-delimited `access_as_user` required |
| Roles | Exact role set `PolyMind.L1Operator`, mapped to `PUBLICATION_MANAGE`; no tenant-admin or execution grant |
| Times | Integer `iat`, `nbf`, `exp`; validity/order checks without clock leeway |
| Subject | Nonempty API access-token `sub`, consumed by the sealed production Principal |
| Authorized party | Bootstrap exact approved browser-client `azp`, checked after successful signature/production validation |

**DOCUMENTED_LIMITATION:** these are inspected requirements, not independently extracted raw
claim observations from the operational session. No individual live claims were manually
inspected, dumped or separately obtained during this task. Supplied browser PASS is consistent
with successful traversal of these checks in the reviewed implementation. No SecurityAuthority
enrollment, production runtime state initialization or model provider participates in this path.

### Live result and protected export

**OPERATOR_SUPPLIED_TERMINAL_EVIDENCE:** startup command time was
`2026-11-29T07:29:00Z`; output was `BOOTSTRAP_HTTPS: READY; EXECUTION_AUTHORIZED: NO`.
That command timestamp is not a separately supplied HTTPS readiness timestamp.
**OPERATOR_REPORTED_BROWSER_EVIDENCE:** `IDENTITY_VERIFICATION: PASS` and
`CANONICAL_OWNER_DERIVATION: PASS` confirmed actual Entra authentication and API-token
verification in this local session. Protected export UI status was PASS with execution NO;
the operator subsequently confirmed export (**OPERATOR_ATTESTATION**).

Later read-only local review supplied exact candidate acquisition time
`2026-11-29T07:30:59.270923Z` (**OPERATOR_SUPPLIED_TERMINAL_EVIDENCE**). No exact login,
readiness, logout or shutdown timestamp is inferred.

| Candidate metadata | Supplied result |
|---|---|
| Basename / type | `enrollment-candidate.json` / regular file |
| Size / mode / hard links | 606 bytes / `0600` / 1 |
| Owner / evidence-directory mode | Operator / `0700` |
| Pending evidence file | Absent |

The candidate was not accessed or reproduced. File metadata does not authenticate contents.

### Shutdown and temporary cleanup

**OPERATOR_REPORTED_BROWSER_EVIDENCE / OPERATOR_ATTESTATION:** export UI PASS, browser logout
COMPLETE, polymind.test site data cleanup COMPLETE and all private browser windows CLOSED.
**OPERATOR_SUPPLIED_TERMINAL_EVIDENCE:** WSL 9443/8503 and Windows 9443 RELEASED; remaining
bootstrap processes NONE_OBSERVED. This supports scoped process shutdown and listener release,
not global activity monitoring or revocation of a previously issued API token.

Operator cleanup removed temporary native Streamlit TOML, leaf certificate/key copies,
preparation script and temporary session/preparation directories. The separate evidence
directory/candidate remained intact. Post-cleanup directory `0700`, candidate `0600`, 606 bytes,
one hard link and clean Git tree were supplied (**OPERATOR_SUPPLIED_TERMINAL_EVIDENCE**).
Original encrypted recovery artifacts and original PKI materials remain in operator custody
(**OPERATOR_ATTESTATION**).

**DOCUMENTED_LIMITATION:** logout, local session cleanup and token revocation are distinct.
No global provider-session logout/revocation or API-token revocation is established. Ordinary
unlinking does not guarantee secure storage deletion, process-memory erasure or browser-profile
erasure. Native signed token cookies are not encrypted; dedicated cookie/site/window cleanup
remains necessary. The production cookie secret was not changed.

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

## 9. Stage 4 — Enrollment evidence review

### Exact candidate contract

**REPOSITORY_VERIFIED:** `core.candidate` emits exactly eleven fields; `files.export` verifies
the current token again before forming the candidate and publishing it. The schema below
describes semantics and types only; no sensitive operational identity values are included.

| Field | Type and meaning |
|---|---|
| `schema_version` | String, `phase19b-enrollment-candidate/1` |
| `purpose` | String, `phase19b_identity_bootstrap` |
| `issuer` | String, approved verified issuer |
| `tenant_id` | String, verified directory tenant UUID |
| `subject` | String, verified API access-token subject; sensitive |
| `canonical_tenant_id` | UUID string from production canonical tenant derivation; sensitive |
| `canonical_owner_id` | UUID string from production canonical owner derivation; sensitive |
| `api_audience` | String, approved API client UUID |
| `verified_at_utc` | UTC timestamp string recording candidate acquisition after verification |
| `token_expires_at_utc` | UTC timestamp string from the verified token expiry |
| `execution_authorized` | Boolean, always `false` |

**ARCHITECTURAL_CONTRACT:** the exact identity tuple is
`[issuer, tenant UUID, API access-token sub]`. `Principal` in `security/models.py` computes:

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

`documents/models.py::stable_id` uses UUIDv5 with `NAMESPACE_URL` over the ordered JSON tuple,
`ensure_ascii=True` and compact separators, avoiding ambiguous delimiter concatenation.
The bootstrap exports the production Principal scope directly. `runtime.build` uses the same
domains and ordered inputs for manifest enrollment and requires matching source ownership.
The directory object ID, email, display name, management-object IDs and ID-token subject
must never substitute for API access-token `sub`. No derivation was executed against real
identity data during documentation.

### Operator-executed validation

**OPERATOR_SUPPLIED_TERMINAL_EVIDENCE:** read-only validation used committed production helpers
without authenticating again, accessing Azure, initializing authorities or enrolling anything:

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

Recorded timestamps were `VERIFIED_AT_UTC: 2026-11-29T07:30:59.270923Z` and
`TOKEN_EXPIRES_AT_UTC: 2026-11-29T08:42:45Z`. The supplied status at operator review was
UNEXPIRED. **DOCUMENTED_LIMITATION:** that historical status is not carried forward as a
claim about validity at documentation time or future enrollment time. Expiry is historical
acquisition evidence, not renewable enrollment or execution authority. No original token was
retained for documentation or independently reverified in Stage 4.

**OPERATOR_SUPPLIED_TERMINAL_EVIDENCE:** the operator generated a SHA-256 comparison baseline:
`EVIDENCE_SHA256_BASELINE: ESTABLISHED_BY_OPERATOR`. The actual checksum remains in the protected
operational record. It was not retrieved, republished or regenerated by this task.

### Provenance and assurance limits

**ARCHITECTURAL_CONTRACT / DOCUMENTED_LIMITATION:** successful Stage 3 cryptographic API-token
verification precedes candidate production, and export performs fresh verification before
publication. Stage 4 schema/type/anchor checks establish internal consistency; canonical
recomputation establishes compatibility with the committed production algorithm. They do not
independently reverify the original token signature or reconstruct the live session.

The candidate is **unsigned and editable by its owner**. A checksum establishes an integrity
comparison baseline, not authenticity or independent approval. It is neither an independently
signed enrollment authority nor an execution permission. Protected custody and the recorded
acquisition provenance matter; schema consistency alone cannot establish them.

**PENDING_OPERATIONAL_AUTHORIZATION:** any enrollment requires a separately authorized protected
provenance/configuration review. Another bounded authentication session may be required if a
future enrollment decision cannot rely on this recorded acquisition evidence. The completed
session and this documentation do not preauthorize that session or guarantee enrollment readiness.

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

## 10. Operational timeline

Dates/times below are supplied historical evidence unless explicitly identified as fresh
repository/CI observations. No missing event time has been reconstructed.

| Date / UTC time | Event | Classification |
|---|---|---|
| 26 November, `12:23:59Z` / `12:43:03Z` / `12:49:29Z` | Root/leaf not-before and initial CRL update timestamps respectively; not login/session times | OPERATOR_SUPPLIED_TERMINAL_EVIDENCE; consistent with historical PKI report |
| 27 November | Explicit acceptance of all four manual PKI conditions | OPERATOR_ATTESTATION |
| 27 November, `08:36:13Z`–`08:48:12Z` | Hosted run start-to-update interval; build job completed `08:48:11Z` | INDEPENDENT_GITHUB_CI_VERIFICATION retrieved during documentation |
| Within 26–29 November; finer event times not supplied | Recovery custody/backup confirmation and protected local preparation | OPERATOR_ATTESTATION / OPERATOR_SUPPLIED_TERMINAL_EVIDENCE |
| 29 November, before startup; exact time not supplied | Freshness checks and one-session authorization | OPERATOR_SUPPLIED_TERMINAL_EVIDENCE / OPERATOR_ATTESTATION |
| 29 November, `07:29:00Z` | Startup command; later output HTTPS READY, with no separate readiness timestamp | OPERATOR_SUPPLIED_TERMINAL_EVIDENCE |
| 29 November, `07:30:59.270923Z` | Candidate verification/acquisition timestamp, obtained in later local evidence review | OPERATOR_SUPPLIED_TERMINAL_EVIDENCE |
| After export; exact times not supplied | Logout/site-data/window cleanup, process shutdown, port release and temporary-file cleanup | OPERATOR_ATTESTATION / OPERATOR_SUPPLIED_TERMINAL_EVIDENCE |
| Later local review; exact time not supplied | Read-only candidate validation and checksum baseline; token reported UNEXPIRED at that review | OPERATOR_SUPPLIED_TERMINAL_EVIDENCE |
| 29 November, `08:42:45Z` | Recorded token expiry, distinct from logout/shutdown or review timestamp | OPERATOR_SUPPLIED_TERMINAL_EVIDENCE |
| 29 November documentation task | Git/code/document inspection, hosted metadata retrieval and documentation review only | REPOSITORY_VERIFIED / INDEPENDENT_GITHUB_CI_VERIFICATION |

Static arithmetic confirms the reported acquisition follows the startup command by
119.270923 seconds and precedes the recorded token expiry. The supplied operator validation
reports authorized-session-window PASS. The serving timer starts after gateway readiness in
code; without a supplied readiness time, this task does not reconstruct its precise deadline
or claim an exact observed serving duration. Renewal targets in section 6 precede expiry by
the established one/30/180-day lead times.

## 11. Architecture and identity dependency resolution

**ARCHITECTURAL_CONTRACT:** the earlier dependency was production runtime startup requiring a
real enrollment tuple and owner-bound source configuration, while ordinary browser identity
acquisition depended on a running UI. Standard production Compose gates UI on API health;
API construction needs the runtime manifest first. Initial login could not legitimately
supply that missing subject through the ordinary production path.

The isolated maintenance UI now supplies actual approved-browser Entra authentication,
independent API-token verification, production-compatible identity derivation and explicit
protected candidate acquisition without starting production API/runtime, Redis/Chroma,
authorities, providers or model inference. **OPERATOR_REPORTED_BROWSER_EVIDENCE /
OPERATOR_SUPPLIED_TERMINAL_EVIDENCE:** the one completed local operation exercised that path
successfully and closed its local acquisition/lifecycle evidence gap.

It separates authentication evidence from enrollment and execution. Candidate provenance and
configuration approval, protected mapping to RuntimeManifest, owner-bound source permissions,
financial/admission policy, independent execution signatures and Azure/private deployment
acceptance remain separate dependencies. **DOCUMENTED_LIMITATION:** no production operator
enrollment or live Azure application integration is established. Five-service deployment,
one API/runner, seven authorities, provider-neutral inference and upstream SSE → provider tokens
→ PolyMind NDJSON remain unchanged. The four completed stages are local activity subdivisions
within 19B; this report is not Phase 19C or Phase 19B closure.

## 12. Protected evidence custody

**OPERATOR_SUPPLIED_TERMINAL_EVIDENCE:** the retained external evidence directory is `0700`,
operator-owned; its regular 606-byte candidate is `0600`, operator-owned, one hard link, with
no pending evidence file. Stage 4 validated directory contents and recorded metadata.
**OPERATOR_ATTESTATION:** it remained intact through temporary input cleanup; original encrypted
OIDC/PKI recovery remains protected and independent off-device backups were confirmed.

**ARCHITECTURAL_CONTRACT:** session credentials, preparation script and retained evidence have
separate custody/lifecycles. Export uses protected descriptor-relative traversal, exclusive
pending creation, file fsync and no-overwrite atomic publication, followed by pending cleanup
and directory fsync. Existing or uncertain publication requires trusted reconciliation, not
blind retry. None of this signs the artifact or protects against its trusted owner/root.

**DOCUMENTED_LIMITATION:** private directory names/absolute paths, actual subject, canonical
IDs, candidate checksum, credentials and full claims are deliberately absent. These metadata
and custody assertions were not independently reproduced by reading private files here.

## 13. Credential and session cleanup

The supplied terminal evidence supports deletion of temporary native OIDC configuration,
temporary leaf/key copies and preparation script, removal of session/preparation directories,
clean Git state and released loopback listeners. Operator browser attestations support logout,
site-data cleanup and closure of all private windows. Original production cookie and encrypted
recovery artifacts were preserved; retained evidence was separate from removed session inputs.
These are **OPERATOR_SUPPLIED_TERMINAL_EVIDENCE / OPERATOR_ATTESTATION** findings, not fresh
filesystem/process/browser observations by Codex.

**DOCUMENTED_LIMITATION:** no secure-erasure or global session/token-revocation guarantee is
made. Native cookies, memory and prior storage copies have different lifetimes; ordinary
unlinking does not prove their erasure. Future authentication still requires a newly reviewed
bounded authorization, fresh port/trust/input checks, new temporary cookie and complete cleanup.

## 14. Security decisions and residual limitations

| Decision / limit | Consequence and evidence classification |
|---|---|
| Manual PKI accepted on 27 November | Operator owns deadlines, CRL refresh, CA custody and compromise suspension; OPERATOR_ATTESTATION |
| No automatic browser revocation | OpenSSL PASS cannot establish browser enforcement; DOCUMENTED_LIMITATION |
| Independent Google Drive recovery confirmed | Off-device custody/verification are operator-confirmed; downloaded-copy checksum/recovery output and access settings NOT_INDEPENDENTLY_VERIFIED |
| Native application isolation | Separate environment/HOME/private inputs and loopback are not an OS sandbox or destination firewall; trusted UID/root and local device remain trusted; DOCUMENTED_LIMITATION |
| Operational egress limitations accepted for one session | Browser needs Entra authorization resources; worker needs metadata/code exchange and configured JWKS HTTPS. Offline guards do not prove destination-level operational controls; OPERATOR_ATTESTATION / DOCUMENTED_LIMITATION |
| Signed native cookies are not encrypted | Dedicated temporary cookie and site/window cleanup limit reuse; no guaranteed revocation/erasure; ARCHITECTURAL_CONTRACT / DOCUMENTED_LIMITATION |
| Candidate unsigned and owner-editable | Schema/ID/checksum passes do not establish independent authenticity, enrollment approval or execution authority; DOCUMENTED_LIMITATION |
| Acquisition timestamp/expiry historical | No current validity/future enrollment assurance inferred; another separately authorized login may be needed; DOCUMENTED_LIMITATION |
| Local success only | VM host authenticity, secure transfer, deployed TLS/OIDC/negative tests, destination egress and recovery/capacity acceptance remain open; PENDING_OPERATIONAL_AUTHORIZATION |
| No secret access in documentation | Review used supplied sanitized outputs and repository code only; REPOSITORY_VERIFIED task boundary |

No implementation defect requiring a production change was identified in this contract
review. Remaining limitations are retained explicitly rather than converted into readiness PASS.

## 15. Remaining Gate A requirements

The authoritative [Gate A input table and Gates A–E](../../operations/phase_19_vm.md#operator-supplied-non-secret-configuration-decisions)
and [complete historical matrix](phase_19b_operational_evidence_reconciliation_and_gate_a_readiness_review.md#10-complete-gate-a-readiness-matrix)
remain the governing contracts. This reconciliation updates completed local evidence only.
The plan's [independent approval gates](../../evaluation/phase_19_implementation_plan.md#independent-approval-gates)
are separate from operational Gates A–E and this task's A1–A14 documentation checks.

| Requirement | Current reconciliation | Remaining evidence / authorization |
|---|---|---|
| Approved native browser/API authentication | Actual local Entra login and API verification PASS; OPERATOR_REPORTED_BROWSER_EVIDENCE | Deployed Azure browser/API acceptance, expiry/reauthentication/cookie behavior and safe negative tests remain unestablished |
| Real API subject acquisition / canonical IDs | Protected candidate and local recomputation PASS; OPERATOR_SUPPLIED_TERMINAL_EVIDENCE | Separately approved protected provenance review/mapping; unsigned evidence is not enrollment |
| Production enrollment / RuntimeManifest | NOT_PERFORMED; PENDING_OPERATIONAL_AUTHORIZATION | Exact tuple and canonical owner binding, reviewed manifest and actual eligible source; no placeholder/oid/ID-token substitution |
| Owner-bound source approval | PENDING_OPERATIONAL_AUTHORIZATION | Immutable source identity, bytes/hash/size, ownership/approver, native-text eligibility, current approval window |
| Classification / rights / retention / transmission | PENDING_OPERATIONAL_AUTHORIZATION | Existing supported synthetic/licensed_public and approved_retained_nonpersonal contracts, rights and provider-processing approval; no unsupported personal/erasure promise |
| Consent / exposure / privacy / quality | PENDING_OPERATIONAL_AUTHORIZATION | Actual independent references, consent date and approved retention; no fixture approval substitution |
| Semantic / session / Chat approvals | PENDING_OPERATIONAL_AUTHORIZATION | Independent review plan/owners, artifact-specific reviews when outputs exist, proper Documents v1/v2 session and separate Chat scopes/policy. Historical 0/2 reviews remain deferred |
| Provider resource / endpoint / deployment | PENDING_OPERATIONAL_AUTHORIZATION | Approved HTTPS v1 dispatch endpoint, deployment/model/version/type/region and all logical role/response aliases |
| Provider credential custody / capabilities | PENDING_OPERATIONAL_AUTHORIZATION | Mounted valid credential and header choice, model/context/input/output/deadline/schema/usage limits, prompt11/azure-strict/1 and separate analysis/Chat streaming capability evidence |
| Tariffs / currency / budgets | PENDING_OPERATIONAL_AUTHORIZATION | Current approved catalog/aliases/fees/FX where applicable; explicit tenant/owner and request/time/expenditure bounds; historical pricing is not current approval |
| Shared quota / consumers / obligations | PENDING_OPERATIONAL_AUTHORIZATION | Current RPM/TPM/concurrency/interactive policy, shared quota identity, named consumers/exclusivity, reconciled reservations/UNKNOWN/other obligations; no ledger reset |
| Independent execution authority | PENDING_OPERATIONAL_AUTHORIZATION | Independent signer, read-only trust/public key IDs/operator binding/revocation, frozen configuration/resource/scope/window/call bounds and financial approval; signer private key never enters runtime |
| Local private TLS / manual risk | Local preflight/login PASS and explicit manual risk acceptance; operator evidence | Fresh maintenance/date/CRL/trust checks before reuse; browser revocation remains unimplemented; deployed acceptance separate |
| Recovery custody / verification | OPERATOR_CONFIRMED independent off-device backup and verification | Preserve passphrase/custodian/recoverability decisions; no independent downloaded-copy checksum or disaster-recovery output claimed |
| VM host trust / credential transfer | PENDING_OPERATIONAL_AUTHORIZATION | Trusted-channel host fingerprint and reviewed mechanism; old BatchMode recipe remains incompatible; proposed interactive encrypted receiver is not installed/validated remotely |
| New/reused authority set / infrastructure window | PENDING_OPERATIONAL_AUTHORIZATION | Deliberate storage/obligation inventory and fresh resource/cost/window/cutoff/start-stop/deallocation/residual owners; expired windows grant nothing |

**Operational Gate A is BLOCKED.** Completed acquisition, local TLS, backup attestations and
manual-risk acceptance remove their earlier local evidence gaps; enrollment, owner-bound
sources, current policy/provider/financial/shared-admission inputs and independent execution
authority are still unresolved. Some actual deployed acceptance belongs to Gates B–E and is
not retroactively labeled complete in Gate A.

`RuntimeManifest.execution_permissions=false`, `chat=null` and empty approvals support denied
execution only after legitimate full enrollment/source/configuration/provider/finance inputs
exist. They do not bypass initialization requirements or supply missing approvals. Authentication
and the candidate's `execution_authorized=false` neither configure nor authorize a runtime.

## 16. Remaining Phase 19B activities

All following work is **PENDING_OPERATIONAL_AUTHORIZATION**. This is the existing operational
sequence, not a new phase scheme or authority to execute it.

**Before infrastructure work / Gate A:** operator review should freeze remaining inputs and
separately authorize protected provenance/enrollment preparation. Review and synthetically
verify an operator-controlled secure transfer mechanism for applicable native Streamlit TOML,
designated server certificate/key, subsequently authorized provider credential and independently
approved execution-verification material. Keep preparation, synthetic mechanism verification
and actual Azure provisioning separate. Existing encrypted-only interactive SSH alternative
still needs custodian/maintenance/host-trust validation; do not reuse the incompatible old
noninteractive recipe. Transfer no CA archive/private key, Windows SSH key or signer private
key. No transfer or sensitive manifest generation occurs in this task.

**Gate B — fresh infrastructure authorization/revalidation:** obtain named subscription/resource,
cost ceiling, allocated window, cutoff and owners. Independently verify current VM identity/power
state before activation; revalidate private SSH host authenticity/Tailscale, actual outbound
destination controls, existing UUID-mounted filesystem/owners and staged image/Compose/vendor
identities. The VM was historically operator-reported deallocated; this task made no current
cloud-state query. Preserve existing storage and pinned artifacts; no reformat/replacement.

**Gate C — secure provisioning and deliberate authority lifecycle:** privately provision reviewed
configuration/secrets with protected traversal, UID 10001 access/0600 and read-only authority
mounts. Review exact manifest enrollment/source ownership and explicit execution-disabled
configuration where applicable. Decide genuine new state versus approved reuse, preserving
obligations/runtime lock. Start only Redis/Chroma and validate health/persistence before actual
runtime construction. Initialize only a separately approved new set with all seven databases
absent; verify all seven distinct authorities and bindings afterward. Partial failure requires
reconciliation, not deletion/reset. No enrollment or authority initialization is performed here.

**Gate D — controlled deployment/live verification:** under lifecycle authorization, start one
API/runner, then UI/gateway in existing health order with loopback-only 9443 and exclusive
browser tunnel. Revalidate installed TLS/OIDC/WebSockets, safe wrong-user/tenant/role and
cross-owner denial, expiry/logout/reauthentication, readiness and real host resource limits.
Local bootstrap acceptance does not substitute for Azure application acceptance. No provider
traffic, even synthetic-content transmission, occurs until separate provider/data approval.
Paid work additionally needs current model financial authority and a fresh independently signed
configuration/resource/scope/call/window-bound permission. No automatic retry on uncertainty.

**Gate E — shutdown, reconciliation and recovery:** stop new intent/admission, finish bounded
work or preserve UNKNOWN/reservations without replay; stop writers and preserve complete
quiesced state with off-disk custody. Isolated restore/restart needs separate approval and
must retain newer security/financial/revocation/consumption truth. Record capacity/recovery/cost
evidence; deallocate within the authorized window and independently verify deallocation,
retained-resource charges, owners and review dates. Earlier infrastructure reboot does not
prove application recovery/RPO/RTO. Only after remaining 19B evidence/review may a separate
decision begin 19C; public exposure and deferred independent acceptance remain separately gated.

Recommended next activity is operator review of this checkpoint and remaining Gate A inputs,
starting with preparation and synthetic verification of the secure credential-transfer mechanism
and a separate protected enrollment/provenance authorization decision. It is not an instruction
to transfer credentials, enroll or activate Azure now.

## 17. Changed-file inventory

**REPOSITORY_VERIFIED:** exact recommended future staging inventory is eight Markdown files:

| File | Change and factual justification |
|---|---|
| [New historical prompt](../prompts/phase_19b_local_identity_bootstrap_operational_evidence_consolidation.md) | Clean supplied task/evidence record; existing historical records untouched |
| [This new report](phase_19b_local_identity_bootstrap_operational_evidence_consolidation.md) | Formal four-stage evidence, provenance, verification, Gate A and handoff checkpoint |
| [README.md](../../../README.md) | Replace current pending-bootstrap milestone with completed local acquisition; keep Gate A blocked and older status dated |
| [docs/security/entra_v2.md](../../security/entra_v2.md) | Correct current pending actual-login/unknown-sub status while preserving production authentication/enrollment boundaries |
| [docs/operations/phase_19_vm.md](../../operations/phase_19_vm.md) | Reconcile latest local results with remaining transfer/enrollment and unchanged Gates A–E |
| [docs/operations/phase_19_identity_bootstrap.md](../../operations/phase_19_identity_bootstrap.md) | Record one completed session/latest reviewed checkpoint while retaining separate authorization for every future use |
| [docs/evaluation/phase_19_deployment_architecture.md](../../evaluation/phase_19_deployment_architecture.md) | Reconcile operational resolution of local acquisition dependency without claiming Azure acceptance |
| [docs/evaluation/phase_19_implementation_plan.md](../../evaluation/phase_19_implementation_plan.md) | Advance current next action from first login to remaining Gate A review/mechanism preparation; preserve sequence/approvals |

Each current document had an active reference or latest addendum presenting actual local Entra
acceptance/acquisition as pending. Minimal current pointers/addenda prevent misleading guidance;
older dated content is identified as historical rather than rewritten as a new observation.
No other document required editing. Existing historical prompts/reports remain byte-identical.

## 18. Documentation verification

**REPOSITORY_VERIFIED:** final verification results are recorded here after execution of the
documentation-only checker and complete candidate review. No operational embedded command was
executed; all checks use existing tools/stdlib and repository documentation/source text only.

Command `python /tmp/phase19b-doc-consolidation-verify.py` exited **0**. The helper is a
temporary task-local stdlib checker outside the repository; it imports no application modules
and reads only approved repository files and the task's document-baseline record.

| Check | Observed result |
|---|---|
| Baseline / branch / index | PASS; exact unchanged `a4d3531f93486d651487d37d522a0de115cf3748`, `master`, empty index |
| Exact scope | PASS; six modified current Markdown documents plus the two new prompt/report files, no other candidates |
| Production / tests / workflow / dependencies | PASS; all 700 tracked blobs outside the six approved current-document edits byte-identical to committed content |
| Historical record preservation | PASS; all 221 existing prompt/report SHA-256 baselines match; committed-blob comparison also matches |
| Schema | PASS; exact ordered eleven fields and fixed schema/purpose/false flag checked against `core.candidate` AST and report table |
| Canonical identity | PASS; source AST checks match Principal/runtime domains and ordered inputs plus UUIDv5/JSON implementation; no operational derivation |
| Links / paths | PASS; 191 local Markdown links/anchors across all eight candidates valid; zero pre-existing link findings; listed deliverable/source paths reconciled |
| Chronology | PASS; supplied acquisition/expiry order, 119.270923-second command-to-acquisition interval, certificate/CRL periods, maintenance lead times and 719-second CI interval |
| Embedded snippets | PASS; both new Python algorithm blocks parse and match production expressions; no new shell blocks, no operational snippet executed |
| Sensitive content | No automated private-key/JWT/credential/private-path/checksum-payload pattern findings in complete new documents and added current content; manual review also completed |
| Whitespace | PASS; `git diff --check` and separate no-index whitespace checks for each new document, no diagnostics |

The first checker invocation correctly found seven Markdown hard-break lines with trailing
spaces in the new prompt. They were changed to blank-line-separated metadata. A subsequent
checker assertion incorrectly expected zero from a clean no-index new-file comparison; the
temporary helper was corrected to accept its ordinary difference exit 1 **only with empty
stdout/stderr**, retaining whitespace-failure detection. The corrected complete checker exited
0. No production/test/workflow change or relaxed content/whitespace requirement was involved.
Repository search found no consumers of the two README heading anchors relabeled historical.
Hosted run/job/step conclusions and exact SHA were directly retrieved as detailed in section 5;
no unavailable-CI-evidence limitation remains.

The full regression was **NOT_REQUIRED_DOCUMENTATION_ONLY** and was not rerun. No compileall,
Docker build/Compose startup, cloud validation or dependency installation was needed. Historical
engineering evidence is preserved as historical; hosted CI metadata was independently obtained.

## 19. Independent pre-commit review

The separate review pass inspects the full tracked diff and both untracked documentation
candidates, apart from the initial drafting/static verification pass. It is an independent
review step in this task, not a claim of an external human review or a new independent signer.
No staging or commit is performed.

**Verdict: PASS for this documentation checkpoint.** Complete tracked diff and complete new
prompt/report were read in the separate review pass. The review reconciled all four stages,
live authentication/export evidence, exact schema/production derivation, original-cookie
preservation, temporary cleanup and evidence custody with their stated sources. Historical
engineering results, new CI metadata and operator observations remain distinct.

The review found no sensitive identity values, operational candidate checksum, private paths,
credential/token/cookie/key payloads, operational `.env`, debug artifacts, unfinished-work/dead-code
claims, accidental dependencies or unrelated changes. No runtime/API/security/provider contract
was changed. The candidate remains unsigned historical evidence; checksum/consistency provide
no independent authenticity, enrollment or execution grant. Browser/token revocation, secure
erasure, native OS/egress isolation, manual PKI enforcement and off-device backup verification
limits remain explicit. Gate A blockers and 19B ACTIVE/19C NOT_STARTED remain visible.

Review corrected one wording ambiguity: the final status explanation now distinguishes
documentation-only absence of new authentication from zero cloud/provider/inference activity
in the bounded bootstrap operation. The historical-regression classification was also made
explicit in the executive evidence label. These are documentation clarifications, not changes
to the supplied operational conclusions. Final static checks were repeated after recording
the review, as recorded by the final handoff. No unresolved material documentation finding.

The documentation acceptance gates below refer solely to this task. They cannot close
operational Gate A or supply missing independent source/execution/semantic approvals.

| Task gate | Result | Supporting evidence |
|---|---|---|
| A1 | PASS | Section 3 and unchanged-HEAD/branch/index checks |
| A2 | PASS | Sections 4–5; 221 historical records preserved, counts not summed |
| A3 | PASS | Section 5; exact hosted run/SHA, one successful job and all successful steps retrieved |
| A4 | PASS | Sections 6–9 document every completed local stage |
| A5 | PASS | Section 8 attributes actual Entra/login/API/export observations without replay or raw-claim claims |
| A6 | PASS | Section 9; schema table and production algorithm AST comparisons |
| A7 | PASS | Sections 9, 12 and 14 preserve unsigned/editable/checksum/provenance limits |
| A8 | PASS | Section 2 and task action review; no private evidence/credential access requested or performed |
| A9 | PASS | Sections 2, 8–9, 15–16; no production enrollment or execution authority |
| A10 | PASS | Sections 15–16 reconcile full input categories and authoritative Gates A–E |
| A11 | PASS | Section 18; all 700 out-of-scope tracked blobs identical, exact eight-document inventory |
| A12 | PASS | Section 18; complete static checker exit 0, links/chronology/snippets/whitespace/content review |
| A13 | PASS | This separate complete-diff/new-file pre-commit review, no unresolved material finding |
| A14 | PASS | Final staged-name check empty; no staging/commit/push |

## 20. Final status contract

Operational COMPLETE/PASS fields below summarize the supplied, attributed evidence in
sections 6–9; they are not new authentication/private-file observations during documentation.
Historical regression and new hosted-CI/static checks have the distinct provenance in section 5
and sections 18–19. NEW_ENTRA_AUTHENTICATION_PERFORMED refers to this documentation task only.
Zero Azure/provider/inference activity also applies to the bounded bootstrap operation;
these statements do not attest to unrelated processes or all tenant activity.

```text
TASK_TYPE: DOCUMENTATION_ONLY
REVIEWED_BASELINE_COMMIT: a4d3531f93486d651487d37d522a0de115cf3748
REPOSITORY_BASELINE_VERIFIED: PASS
HISTORICAL_ENGINEERING_EVIDENCE_RECONCILED: PASS
HOSTED_CI_VERIFICATION: PASS_EXACT_HEAD_RUN_45966945635_JOB_140397773823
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
OPERATIONAL_EVIDENCE_CONSOLIDATION: COMPLETE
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
DOCUMENTATION_VERIFICATION: PASS
HISTORICAL_RECORD_PRESERVATION: PASS_221_BYTE_IDENTICAL
PRE_COMMIT_REVIEW: PASS
CHANGED_FILE_INVENTORY: 8_MARKDOWN_FILES_SECTION_17
GIT_STAGED: NO
GIT_COMMITTED: NO
GIT_PUSHED: NO
PHASE19A_STATUS: COMPLETE
PHASE19B_STATUS: ACTIVE
PHASE19C_STATUS: NOT_STARTED
GATE_A_OPERATIONAL_CLOSURE: BLOCKED
```

## 21. Proposed Git checkpoint

After operator review, proposed future commit message:

```text
docs: consolidate Phase 19B local identity bootstrap operational evidence
```

Recommended staging inventory, **not executed**:

```text
README.md
docs/security/entra_v2.md
docs/operations/phase_19_vm.md
docs/operations/phase_19_identity_bootstrap.md
docs/evaluation/phase_19_deployment_architecture.md
docs/evaluation/phase_19_implementation_plan.md
docs/codex/prompts/phase_19b_local_identity_bootstrap_operational_evidence_consolidation.md
docs/codex/reports/phase_19b_local_identity_bootstrap_operational_evidence_consolidation.md
```

Final Git inventory and tracked-diff statistics (the two untracked documents are listed by
status but intentionally absent from ordinary `git diff --stat`):

```text
$ git status --short --branch
## master...origin/master
 M README.md
 M docs/evaluation/phase_19_deployment_architecture.md
 M docs/evaluation/phase_19_implementation_plan.md
 M docs/operations/phase_19_identity_bootstrap.md
 M docs/operations/phase_19_vm.md
 M docs/security/entra_v2.md
?? docs/codex/prompts/phase_19b_local_identity_bootstrap_operational_evidence_consolidation.md
?? docs/codex/reports/phase_19b_local_identity_bootstrap_operational_evidence_consolidation.md

$ git diff --stat
 README.md                                          | 32 ++++++++++++++++++----
 .../evaluation/phase_19_deployment_architecture.md | 20 +++++++++++++-
 docs/evaluation/phase_19_implementation_plan.md    | 26 +++++++++++++++++-
 docs/operations/phase_19_identity_bootstrap.md     | 11 +++++++-
 docs/operations/phase_19_vm.md                     | 25 ++++++++++++++++-
 docs/security/entra_v2.md                          | 22 +++++++++++++--
 6 files changed, 124 insertions(+), 12 deletions(-)

$ git diff --check
(no output; exit 0)

$ git diff --cached --name-only
(no output; exit 0)
```

No staging, commit or push occurred. Stop at this documentation handoff; do not proceed into
credential transfer, protected enrollment, Azure activation, provider integration or inference.
