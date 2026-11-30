# CODEX MASTER PROMPT — PHASE 19B

## Runtime Enrollment and Owner-Bound Configuration Preparation

Clean engineering task record of the supplied Phase 19B requirements, 30 November 2026.
No operational identity values, private candidate location or private digest are included.

Project: Estudio PolyMind — Multi-LLM Orchestration Platform.
Repository: `Susanta2025-lab/estudio-polymind-llm-orchestration`.
Branch: `master`. Phase 19B — Azure Deployment, Live Integration and Validation.
Task: Runtime enrollment and canonical ownership preparation.
Expected HEAD: `ba1ca57db8db56cca29ffcbaadbabd955d6348b0`; clean tree and empty index.
Scope: offline contract investigation, synthetic verification and protected operator procedure.

## 1. Objective and mission

Prepare mapping of the previously verified Microsoft Entra API access-token identity to
existing runtime enrollment and canonical source ownership. Local identity bootstrap,
secure credential-transfer engineering, dedicated maintenance testing, supplementary A9
verification and subsequent CI portability correction are complete; do not repeat them.

Establish a minimal secure reproducible operator procedure for candidate provenance review,
acceptance of historical acquisition evidence, exact issuer/tenant/API-subject mapping,
canonical tenant/owner recomputation and future approved-source owner scope. Preserve separate
enrollment, source ownership, consent, financial governance and independent execution authority.
Prefer existing contracts and protected local procedures; no new service, identity system,
database, production component or generic enrollment framework. Actual protected processing
belongs to a separately authorized operator session.

## 2. Established baseline

Latest commit: `fix: resolve credential transfer integration test CI portability`.
Independently retrieve read-only GitHub evidence for CI run `46379073291`, job `141713530715`,
reported success/12m23s at the expected HEAD. All stages reportedly passed. Verify actual
HEAD/branch/tree/index and read all applicable AGENTS.md. No reset, restore, stash, clean,
history/index/remote mutation or disturbance of operator work.

Historical evidence, not new test execution:

```text
FULL_OFFLINE_REGRESSION: PASS_3510
FAILURES: 0
ERRORS: 0
SKIPS: 0
WARNINGS: 163
DURATION_SECONDS: 1282.19
CREDENTIAL_TRANSFER_REGRESSION: PASS_92
FOCUSED_REGRESSION: PASS_497
SUPPLEMENTARY_PRIVILEGE_VERIFICATION: PASS_125
ACCEPTANCE_GATE_A9: PASS
HOSTED_CI_REVALIDATION: PASS
```

Keep the 125 supplementary cases separate from ordinary pytest counts. The four completed
local bootstrap stages covered OIDC/PKI custody, local preparation, controlled Entra/API-token
verification/export, then candidate validation/canonical comparison/closure. Candidate acquired
29 November 2026; session ended and token expired. Candidate is unsigned operator-held historical
evidence, not enrollment or execution authority. Do not authenticate or access it in this task.

```text
PHASE19A_STATUS: COMPLETE
PHASE19B_STATUS: ACTIVE
PHASE19C_STATUS: NOT_STARTED
LOCAL_IDENTITY_BOOTSTRAP: COMPLETE
SECURE_TRANSFER_MECHANISM_ENGINEERING: COMPLETE
ACCEPTANCE_GATE_A9: PASS
PRODUCTION_ENROLLMENT: NOT_PERFORMED
SECURE_TRANSFER_OPERATIONAL_ACCEPTANCE: PENDING
EXECUTION_AUTHORIZED: NO
GATE_A_OPERATIONAL_CLOSURE: BLOCKED
```

## 3. Mandatory investigation

Read complete relevant implementations:

```text
deployment/phase19/runtime.py
deployment/phase19/storage.py
deployment/phase19/identity_bootstrap/core.py
deployment/phase19/identity_bootstrap/files.py
security/models.py
security/identity.py
security/runtime.py
security/execution.py
security/chat.py
documents/models.py
documents/pilot/models.py
documents/operator/service.py
config/settings.py
config/runtime_secrets.py
```

Discover examples, Phase 19 runtime/enrollment/source-ownership tests, source lifecycle and
approval validation, authority registration/authorization, and synthetic fixture conventions.
Read `docs/operations/phase_19_identity_bootstrap.md`,
`docs/operations/phase_19_secure_credential_transfer.md`, `docs/operations/phase_19_vm.md`,
`docs/security/entra_v2.md`, `docs/evaluation/phase_19_deployment_architecture.md` and
`docs/evaluation/phase_19_implementation_plan.md`. Read preceding consolidation, secure
transfer preparation, A9 verification and credential-transfer portability reports.
Record historical prompt/report preservation baselines. No operator-home/evidence searches.

## 4. Task stages

Stage 1: investigate existing contracts and prepare offline schema/mapping/derivation/source
ownership/protected validation/partial configuration and synthetic rejection verification.
Stage 2: prepare instructions only for subsequent separately authorized protected provenance
review and actual local mapping. Stage 3: prepare evidence inventory/report structure only;
record actual operational outcomes after that session. Do not claim Stage 2/3 completion.

## 5. Exact enrollment contract

Inspect `RuntimeManifest.enrollment: tuple[str, str, str]`: exact
`[issuer, tenant UUID, API access-token subject]`. Never substitute email, display name,
directory object ID, browser ID-token subject, invented subject or registration ID. Establish
approved issuer/tenant/API audience/verified subject/manifest/Principal/canonical IDs/SourceApproval
relationships. Never fabricate a verified Principal or bypass OIDC verification.

## 6. Protected candidate contract

Verify source-defined exact eleven-field schema:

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

Required constants: `phase19b-enrollment-candidate/1`, `phase19b_identity_bootstrap`, false
execution authorization. Review exact fields/types, duplicate JSON rejection, approved
issuer/tenant/audience, subject presence/production length, UTC chronology, canonical consistency,
owner/modes/link count/protected directory, absent unresolved export markers, privately retained
prior digest equality and historical provenance. Reuse existing protected filesystem utilities;
no weaker parallel file reader. Access neither actual candidate nor checksum.

## 7. Historical provenance and freshness

Distinguish historical token authenticity, current candidate integrity, trusted acquisition
provenance, current token validity, operator preparation approval and future runtime authentication.
Expiry does not automatically invalidate historical evidence or grant current/continuing
authorization. Require review of authorized acquisition, unchanged content, custody, known
identity/role/tenant/trust changes, recency and reliability. Insufficient evidence means stop
and require separate authentication authorization. Never auto-authenticate or equate a checksum
with cryptographic identity proof/independent enrollment approval.

## 8. Canonical derivation

Reuse `documents.models.stable_id` with exact domains and inputs:

```python
tenant = stable_id("polymind-identity/1/tenant", issuer, tenant_identity)
owner = stable_id("polymind-identity/1/owner", issuer, tenant_identity, subject)
scope = Scope(tenant=tenant, owner=owner)
```

Verify source namespace/serialization. No alternative algorithm, manual concatenation,
normalization, trimming, case conversion or substitution. Synthetically prove deterministic
same tuple, changed-subject owner separation, changed-tenant tenant/owner separation,
changed-issuer effects and canonical mismatch rejection. Print no actual IDs/tuples.

## 9. Owner-bound source contract

Inspect exact SourceApproval owner/document_id/source_id/approval_id/sha256 contracts,
filename/MIME, classification, rights reference/approval, native review, provider-processing,
retention/erasure, approver, dates and optional retained digest. Both supported classifications
are `synthetic` and `licensed_public`; establish actual production treatment rather than
assuming valid synthetic fixtures qualify operationally.

Ownership supplies no rights/copyright/transmission/privacy/consent/quality/retention/session/
financial/execution approval. No actual SourceApproval without separate genuine source selection
and approvals. Do not assume enrolled owner is automatically the document approver.

## 10. Partial configuration

Verify actual required/default/validated fields: version, enrollment, sources, approvals,
execution_permissions, execution_authority_root, chat, managed, analysis, planning.
Production requires nonempty approved sources and additional reviewed provider/finance/capability
inputs. No invented complete manifest, fake approvals, placeholder credentials, guessed tariff/
budget/quota, synthetic operational bypass or weakened validation.

Prepare minimal protected enrollment/owner-scope fragment instructions using existing models
and a short reviewed local script. Fragment must be explicitly non-executable as RuntimeManifest,
never named `manifest.json` and never auto-consumed. Actual generation is separately authorized.
No production enrollment, source registration or authority initialization now.

## 11. Execution-disabled design

Investigate `execution_permissions: false`, `approvals: []`, `chat: null`, fail-closed denial
and remaining legitimate sources/provider/credential/finance/models/authority prerequisites.
Do not claim these fields alone establish readiness. Generate no operational trust/signing/
permission/revocation artifact; preserve deny_external_execution.

## 12. Minimal implementation strategy

Determine existing sufficiency first. Prefer documentation, existing model validation,
protected utilities, synthetic fixtures and reproducible operator procedure. Add no production
milestone code without need. Any standalone helper needs material justification, protected
I/O/rejection/cleanup contracts, no state/authority capability and startup/dependency exclusion.
Keep narrow and separate. Report any production defect and stop before broadening.

## 13. Synthetic verification

Use exclusively synthetic candidate/source data and real production models/derivation.
Required matrix: accept correct schema and tuple/owner mapping; reject missing/extra/duplicate
fields, wrong issuer/tenant/audience, missing/invalid subject, execution-authorized evidence,
bad chronology, canonical tenant/owner mismatches, cross-owner/cross-tenant bindings and
incomplete operational manifest. Missing independent authority must deny execution.
Reuse existing coverage; demonstrate exact rejection, not unrelated missing prerequisites.
Separate expired historical acquisition from current authentication; no synthetic enrollment
is operational evidence.

## 14. Protected operator runbook

Create `docs/operations/phase_19_runtime_enrollment_preparation.md` with prerequisites,
explicit local candidate location, no content display, private prior-digest comparison,
contract/ID checks and original preservation. Cover protected enrollment/canonical IDs/Scope
output outside repository and Windows filesystems, owner 0700/0600, no symlinks/overwrite,
safe incomplete output, no complete manifest/authority. Provide status-only evidence with
custody/provenance/integrity/schema/canonical/mapping/owner/output outcomes and invariants:
production enrollment NO, source approval NO, execution NO. No private identity/path/digest.
Stop for provenance/integrity/identity/custody/approval/existing-output/fresh-auth uncertainty;
never auto-regenerate/overwrite/reauthenticate/initialize.

## 15. Regression scope

Select relevant existing enrollment/security/ownership/Phase19 tests after inspection.
Use existing synthetic offline isolation: no operational dotenv, provider or auth.
For documentation plus reviewed procedure, run focused synthetic checks, Python/shell syntax,
links/consistency, without unnecessary full 3510 rerun. For repository executable/test changes,
run dedicated/focused and one full offline suite where warranted, reconcile baseline counts.
Explain scope and retain historical labels. No image rebuild/pull or repeated A9.

## 16. Strict boundaries

Never access actual candidate/checksum/API-subject/canonical owner, tokens/ID-tokens/cookies,
encrypted OIDC, production client/cookie secrets, TLS/CA/SSH private keys, provider credentials,
operational dotenv, independent signing/permission artifacts or production authority databases.
No Entra authentication, Azure queries/activation, SSH/SCP, transfers, production enrollment/
initialization, source approval/registration, provider requests/inference, finance/quota changes,
operational signing, dependency installation or Docker builds/pulls. Only permitted external
network activity is read-only GitHub evidence retrieval.

## 17. Documentation deliverables

Create this task record, sibling report with the same basename, and the dedicated runbook.
Update current docs only as required; preserve historical prompts/reports byte-for-byte.
Report executive outcome, repository/CI baseline, architecture, schema/provenance, canonical
derivation/mapping, source contract, authentication/authorization distinctions, partial/disabled
configuration, synthetic checks, procedure, blockers, regression justification, exact file
inventory, separate review, status and handoff.

## 18. Preparation acceptance gates

| Gate | Requirement |
|---|---|
| R1 | Exact repository/CI baseline |
| R2 | Enrollment architecture inspected |
| R3 | Candidate schema/provenance established |
| R4 | Exact tuple mapping |
| R5 | Production canonical derivation reused |
| R6 | Owner-bound source contract |
| R7 | Cross-owner/cross-tenant denial |
| R8 | Historical versus current authentication |
| R9 | Protected operator procedure |
| R10 | Partial versus complete configuration |
| R11 | Execution-disabled behavior preserved |
| R12 | Relevant synthetic verification passes |
| R13 | No unnecessary production architecture changes |
| R14 | Historical preservation |
| R15 | Separate pre-commit PASS |
| R16 | No unauthorized operational activity |

## 19. Final status requirements

Populate the supplied final status contract from observed evidence: task identity and reviewed
baseline/CI; architecture/schema/provenance/freshness; tuple/tenant/owner/Scope synthetic checks;
source/cross-owner/cross-tenant review; partial design/no complete manifest; disabled execution/
independent authority; code necessity/scope; synthetic/focused/full-rerun decisions and reasons;
runbook/docs/history/review/preparation; actual review PENDING_OPERATOR, candidate access NO,
actual mapping NOT_PERFORMED, owner scope NO; production enrollment/source/manifest/runtime NO;
credentials/VM NO; real SSH/transfers/provider/inference zero; bootstrap/transfer engineering
COMPLETE, A9 PASS, transfer operational acceptance PENDING; provider/financial/quota/independent
execution PENDING; execution NO; exact inventory; staged/committed/pushed NO; 19A COMPLETE,
19B ACTIVE, 19C NOT_STARTED; Gate A BLOCKED. Include every supplied field in the final report.

## 20. Separate pre-commit review

Independently review exact source-grounded tuple/no oid or ID-token substitution, production
derivation, no invented source approvals/Principal/incomplete executable manifest/private data/
credential access/runtime initialization/authority grant/unnecessary production changes;
correct synthetic/operational distinctions, historical preservation, regression scope,
exact inventory and empty index. Return a separate verdict. No staging/commit/push/CI trigger.

## 21. Final handoff and stop

Return outcome, source findings, existing sufficiency, exact fragment/Scope strategy,
synthetic results, runbook path, operator prerequisites, approval dependencies, exact inventory,
separate verdict and final status contract. Recommend the next separately authorized protected
local operator session; do not execute it. STOP after offline preparation. No actual source
approval/full manifest/Azure/production enrollment/live inference or next major phase.
