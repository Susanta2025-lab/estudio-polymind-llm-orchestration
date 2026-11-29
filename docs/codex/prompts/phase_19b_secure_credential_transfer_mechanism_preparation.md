# CODEX MASTER PROMPT — PHASE 19B

## Secure Azure Credential Transfer — Mechanism Preparation and Synthetic Verification

Clean record of the supplied engineering task, 29 November 2026. Repeated requirements are
consolidated; no operational authorization is added. Project: Estudio PolyMind — Multi-LLM
Orchestration Platform. Repository: `Susanta2025-lab/estudio-polymind-llm-orchestration`.
Branch `master`; Phase 19B Azure Deployment, Live Integration and Validation.

## 1. Objective

Investigate, prepare, implement where genuinely needed, and synthetically verify an
operator-controlled secure credential transfer/installation mechanism. Reuse the prepared
interactive encrypted-file design where appropriate. Resolve mechanism readiness without
accessing credentials, transferring operational material, activating Azure or introducing an
application service, secret platform or unnecessary dependency. Continue through safe offline
implementation/testing; do not stop at design alone.

## 2. Established baseline

Expected HEAD `fd5cffd2539ddf5b14ab38e7f51fe55a16283423`, latest commit
`docs: consolidate Phase 19B local identity bootstrap operational evidence`.
Read-only independently verify Estudio PolyMind CI run `46242468289`, master/push,
success, reported duration 12m18s, exact SHA and job results. Trigger/rerun nothing.
Historical regression: 3418 passed, zero failures/errors/skips, 163 warnings; distinguish
it from new task verification.

Local Identity Bootstrap, security readiness, local preparation, controlled authentication,
enrollment evidence review and operational consolidation/checkpoint are COMPLETE. Actual
Entra/API-token/canonical derivation PASS; protected enrollment candidate VERIFIED. Do not
repeat identity/PKI/credential preparation/authentication. Production enrollment NOT_PERFORMED,
execution NO, 19A COMPLETE, 19B ACTIVE, 19C NOT_STARTED, operational Gate A BLOCKED.

## 3. Mandatory investigation

Read applicable AGENTS.md. Verify branch/HEAD, tracked/untracked/index state, existing maintenance
tools/security/deployment contracts and historical document-preservation baselines. Inspect:

```text
README.md
docs/security/entra_v2.md
docs/operations/phase_19_vm.md
docs/operations/phase_19_identity_bootstrap.md
docs/evaluation/phase_19_deployment_architecture.md
docs/evaluation/phase_19_implementation_plan.md
docs/codex/reports/phase_19b_streamlit_oidc_configuration_preparation.md
docs/codex/reports/phase_19b_operational_evidence_reconciliation_and_gate_a_readiness_review.md
docs/codex/reports/phase_19b_local_identity_bootstrap_utility.md
docs/codex/reports/phase_19b_identity_bootstrap_ci_portability_correction.md
docs/codex/reports/phase_19b_local_identity_bootstrap_operational_evidence_consolidation.md
docker-compose.phase19.yml
deployment/phase19/
config/runtime_secrets.py
security/execution.py
```

Read the complete proposed encrypted-TOML receiver and Windows interactive SCP/SSH procedure
in the Gate A report. Discover tests/helpers from the repository. Do not access operational
files outside it.

## 4. Investigation and security design

Legacy BatchMode=yes/noninteractive SSH/assumed sudo -n is incompatible with native Windows
OpenSSH, a dedicated passphrase-protected key, disabled agent, interactive authentication,
private Tailscale and strict host-key checking. Do not remove key protection, enable an agent
or grant unrestricted sudo.

Review the proposed encrypted artifact → interactive SCP → independently verified VM host →
protected ciphertext staging → existing interactive maintenance → fixed root receiver →
in-memory decryption/validation → no-overwrite installation → metadata/reconciliation design.
Compilation was not functional security verification.

Investigate traversal/symlink/ancestor substitution/TOCTOU, digest provenance/cipher substitution,
ownership/modes/hard links, replacement/partial/concurrent/interrupted installs, bounded GPG
time/input/output/decompression/resources, passphrase TTY/echo, temporary GPG home/agent cleanup,
leakage through errors/stdout/stderr/argv/env, executable/interpreter trust, root receiver
custody and privilege scope. Record findings, reuse and necessary improvements without an
unjustified architectural redesign.

Threat model: trusted operator/workstation/WSL, independently verified VM, authorized maintenance
custodian, application UID/GID 10001; malformed incoming artifacts, substituted staging paths,
unauthorized local users, accidental duplicates/interruption. Exclude compromised trusted root
or fully compromised workstation. Establish artifact contracts, synthetic strategy and future
operator-only prerequisites.

## 5. Maintenance implementation

Use a dedicated offline-testable utility, separate from API/Chat/Documents, bootstrap execution,
runtime initialization/providers/Docker entrypoints. Justify paths; inspect Docker exclusions;
do not automatically package the receiver into the app image. Standalone code or explicit
already available trusted host dependencies only.

Fixed host contracts:

| Destination | Owner / mode |
|---|---|
| `/etc/polymind/secrets/streamlit.toml` | 10001:10001 / 0600 |
| `/etc/polymind/secrets/tls.crt` | 10001:10001 / 0600 |
| `/etc/polymind/secrets/tls.key` | 10001:10001 / 0600 |
| `/etc/polymind/secrets/provider` | 10001:10001 / 0600 |
| `/etc/polymind/execution-authority` | 10001:10001 / 0700; records 0600 |
| `/etc/polymind/compose.env` | Root-custodied / 0600; no inline credentials |

Preserve protected root-owned ancestor/traversal policy. No caller-controlled privileged
destination or operational arbitrary-root test bypass.

Prioritize encrypted TOML: exact approved callback, tenant metadata/browser client/API delegated
scope/access-only exposure/confidential secret and independent unchanged production cookie.
Reject extra providers/fields/scopes/custom endpoints/placeholders/wrong identity/malformed TOML.
Original historical artifact sizes are **474 encrypted / 516 plaintext bytes**, not general
schema limits. Bind exact approved sizes/digests with a trusted protected descriptor/reference;
rotated/changed artifacts require renewed approval. A digest supplied with untrusted ciphertext
does not authenticate it. Synthetic fixtures only.

TLS: encrypted-only key boundary; valid parsing, SAN polymind.test, serverAuth EKU, dates,
key match, approved public CA/CRL and expected public fingerprint, fixed custody/no replacement.
Never require/transfer CA private key. Address pair consistency, non-atomic failure states,
startup prevention and reconciliation without regenerating existing materials.

Provider: inspect consumption, implement applicable fixed installation/local synthetic format
checks conditionally. No selected-provider assumption, key retrieval/generation, real validation,
provider requests or auth/inference changes. Format pass is not provider acceptance.

Execution material: inspect existing trust/schema/RSA public verification keys/operator binding,
revocation/permission/read-only mounts. Preserve independent signer; accept no signing private
key, trust replacement, revocation rollback or record overwrite. No operational signed JWTs or
authority population. Use test-purpose records where feasible. If final set/approval is unknown,
document conditional design and remaining inputs rather than inventing records.

Common receiver requirements: fail closed; fixed artifact types; bounded sizes/time/resources;
trusted ciphertext integrity before decryption; descriptor-relative paths; reject unsafe
ancestors/symlinks/hard links; protected ownership/modes; no arbitrary outputs; no secrets in
argv/env/logging; protected interactive passphrase without echo fallback; isolated GPG home,
trusted executables/clean environment, bounded subprocesses and agent/runtime cleanup; no
plaintext staging; complete no-overwrite publication/readback/metadata/fsync where feasible;
preserve uncertainty, no automatic retry/deletion; sanitized status; document SIGKILL/hardware/
secure-erasure/memory limits. Existing authorized maintenance only: no sudoers/NOPASSWD changes,
new privileges, agent enablement or arbitrary remote command facility. Stop future use if
maintenance authority is unavailable.

## 6. Synthetic environment

Only synthetic TOML/GPG passphrases/CA/certs/keys/provider/execution records and dedicated
temporary staging/destinations, controlled env and no external/cloud/configuration discovery.
Use installed tools only. No privileged tests against real WSL/Windows `/etc/polymind`.
Investigate a cached network-none disposable container with no host secrets/socket/operational
mounts for real root transitions; do not pull/install. If unavailable, record limitation and
do not present mocked ownership as actual root installation.

## 7. Required tests

Success: real synthetic GPG, approved size/hash, artifact validation/publication/readback,
UID/GID/modes/links, app readability/unauthorized denial where safely possible, preserved cookie,
TLS match, staging and isolated agent/runtime cleanup.

Negative: wrong digest/size/corruption/passphrase, empty/missing/noninteractive passphrase,
malformed/extra/wrong tenant/client/callback/scope/placeholder TOML, overlarge cipher/plaintext,
timeout/GPG/agent failure; missing/unsafe/writable parents, source/ancestor/destination symlink,
hard links, existing/concurrent/partial/interrupted publication; bad TLS SAN/EKU/dates/revocation/
chain/key; unauthorized type/arbitrary destination, signing-key material/unapproved trust/
revocation overwrite; stdout/stderr leakage. Preserve valid existing files. Label deterministic
failure injection separately from real integration.

Windows commands must retain IdentitiesOnly=yes, StrictHostKeyChecking=yes, BatchMode=no,
selected existing identity and independently trusted VM host fingerprint, never TOFU alone.
No actual VM connection. Perform native PowerShell static parsing if available; otherwise
record pending validation. PTY or receiver tests do not prove real network transfer.

## 8. Regression and validation

Run all new tests and focused deployment/TLS/OIDC/bootstrap/runtime-secret/execution/configuration
regressions. Fresh full offline suite required: historical 3418 plus justified new cases;
zero failures/errors/unexplained skips. No credentials/dotenv discovery, accidental provider
traffic or incidental PYTHONPATH reliance. Existing tool discovery/independent offline guard;
no installs. Record exact commands/counts/durations/warnings/limits; no duplicate full runs
without material correction. Ruff correctness/import/format, compilation, Bash and available
PowerShell syntax, Compose preservation and whitespace checks. No production image rebuild
solely for excluded standalone maintenance tooling; inspect actual COPY/exclusion rules.

## 9. Future runbook

Create `docs/operations/phase_19_secure_credential_transfer.md` separating:

- Offline preparation: reviewed revision/utility/hash/synthetic results/limits.
- Future protected artifacts: original custody, approved metadata, independent digest,
  encrypted TLS key, Windows ciphertext staging, no plaintext and separate approvals.
- Infrastructure prerequisites: lifecycle/resource/financial window, VM/Tailscale/independent
  host-key identity, Windows key/interactive auth/existing maintenance authority, guest tools,
  root receiver checksum and target filesystem/owners.
- Exact future native SCP/staging/integrity/interactive SSH/receiver/metadata/app access/type
  validation/cleanup commands and stop conditions, without invented endpoints/keys/paths.
- Closure: installed state confirmation, original encrypted backups retained, redundant staging
  removed only after reconciliation, runtime cleanup, no unauthorized service startup/retry.

## 10. Prohibited data/actions and production preservation

Never read/search/hash/decrypt/copy/modify actual OIDC, TLS/CA/SSH/signing private keys, full PKI,
provider credentials, candidate/evidence directories, execution permissions, Drive archive,
production dotenv/authorities, cookies or tokens. Do not request them. No VM/cloud/SSH/SCP/
Tailscale, real transfer/auth/enrollment/authority startup/Compose, firewall/hosts/trust changes,
provider/inference/signing/financial changes or dependency installation. Only read-only GitHub
evidence retrieval permitted. Preserve production architecture/identity/authorities/provider/
financial/admission/execution/state/image/configuration and historical records. Report production
defects separately; stop before expanding runtime scope.

## 11. Documentation deliverables

```text
docs/codex/prompts/phase_19b_secure_credential_transfer_mechanism_preparation.md
docs/codex/reports/phase_19b_secure_credential_transfer_mechanism_preparation.md
docs/operations/phase_19_secure_credential_transfer.md
```

Report must cover executive/baseline+CI/investigation/threat/design/implementation/artifact/
filesystem+privilege/encryption/test environment/success+failure/Windows/regression/limits/
operator procedure/Gate A/inventory/separate pre-commit/acceptance/status/proposed Git checkpoint.
Minimal necessary current-document updates only; historical records unchanged.

## 12. Acceptance gates

| Gate | Evidence required |
|---|---|
| A1 | Baseline/CI reconciled |
| A2 | Existing receiver/incompatibility reviewed |
| A3 | Threat/security design |
| A4 | Fixed-destination implementation |
| A5 | Synthetic encrypted TOML |
| A6 | Synthetic TLS cert/key |
| A7 | Conditional provider mechanism |
| A8 | Execution verification boundaries |
| A9 | Filesystem/privilege security tests |
| A10 | Failure/interruption/no overwrite |
| A11 | No plaintext leakage |
| A12 | Focused/full offline regression |
| A13 | Future runbook |
| A14 | Historical/production preservation |
| A15 | Separate pre-commit |
| A16 | No unauthorized operations |

Do not mark unsupported PASS; distinguish engineering, partial verification, unavailable tests
and operational acceptance.

## 13. Final status contract

Populate the final contract with these fields:

```text
TASK_TYPE: OFFLINE_MAINTENANCE_MECHANISM_ENGINEERING
REVIEWED_BASELINE_COMMIT:
REPOSITORY_BASELINE_VERIFIED:
HOSTED_CI_BASELINE_VERIFIED:
EXISTING_TRANSFER_MECHANISM_REVIEW:
LEGACY_NONINTERACTIVE_TRANSFER_COMPATIBILITY:
INTERACTIVE_TRANSFER_DESIGN:
THREAT_MODEL:
SECURITY_DESIGN_REVIEW:
MAINTENANCE_RECEIVER_IMPLEMENTATION:
STREAMLIT_ENCRYPTED_TRANSFER_SYNTHETIC_VERIFICATION:
TLS_CERTIFICATE_TRANSFER_SYNTHETIC_VERIFICATION:
TLS_PRIVATE_KEY_TRANSFER_SYNTHETIC_VERIFICATION:
TLS_CERTIFICATE_KEY_MATCH_VALIDATION:
PROVIDER_CREDENTIAL_MECHANISM:
PROVIDER_OPERATIONAL_CONFIGURATION: PENDING
EXECUTION_VERIFICATION_MATERIAL_MECHANISM:
INDEPENDENT_OPERATIONAL_EXECUTION_AUTHORITY: PENDING
REAL_GPG_SYNTHETIC_VERIFICATION:
PASSPHRASE_HANDLING_VERIFICATION:
CIPHERTEXT_INTEGRITY_VERIFICATION:
PLAINTEXT_SIZE_BOUND_VERIFICATION:
PROTECTED_PATH_VERIFICATION:
SYMLINK_HARDLINK_REJECTION:
FIXED_DESTINATION_ENFORCEMENT:
OWNERSHIP_PERMISSION_VERIFICATION:
REAL_PRIVILEGE_TRANSITION_VERIFICATION:
NO_OVERWRITE_VERIFICATION:
ATOMIC_PUBLICATION_VERIFICATION:
FAILURE_RECONCILIATION_VERIFICATION:
GPG_RUNTIME_CLEANUP_VERIFICATION:
SECRET_OUTPUT_LEAKAGE_VERIFICATION:
WINDOWS_POWERSHELL_STATIC_VERIFICATION:
NATIVE_WINDOWS_SCP_SSH_OPERATIONAL_VERIFICATION: PENDING
INDEPENDENT_AZURE_VM_HOST_KEY_VERIFICATION: PENDING
ACTUAL_REMOTE_MAINTENANCE_PRIVILEGES: PENDING
FOCUSED_REGRESSION:
FULL_OFFLINE_REGRESSION:
LINT_FORMAT_COMPILATION:
OPERATIONAL_RUNBOOK:
DOCUMENTATION_VERIFICATION:
PRE_COMMIT_REVIEW:
SECURE_TRANSFER_MECHANISM_ENGINEERING_READINESS:
SECURE_TRANSFER_OPERATIONAL_ACCEPTANCE: PENDING
ACTUAL_CREDENTIAL_TRANSFER: NOT_PERFORMED
LOCAL_IDENTITY_BOOTSTRAP: COMPLETE
PRODUCTION_ENROLLMENT: NOT_PERFORMED
EXECUTION_AUTHORIZED: NO
OPERATIONAL_CREDENTIALS_ACCESSED: NO
OPERATIONAL_CANDIDATE_ACCESSED: NO
AZURE_VM_ACTIVATED: NO
REAL_SSH_CONNECTIONS: 0
REAL_CREDENTIAL_TRANSFERS: 0
REAL_PROVIDER_REQUESTS: 0
REAL_INFERENCE_CALLS: 0
PRODUCTION_RUNTIME_CODE_CHANGED:
PRODUCTION_IMAGE_REBUILD_REQUIRED:
WORKFLOW_CHANGED:
DEPENDENCIES_CHANGED:
HISTORICAL_RECORD_PRESERVATION:
CHANGED_FILE_INVENTORY:
GIT_STAGED: NO
GIT_COMMITTED: NO
GIT_PUSHED: NO
PHASE19A_STATUS: COMPLETE
PHASE19B_STATUS: ACTIVE
PHASE19C_STATUS: NOT_STARTED
GATE_A_OPERATIONAL_CLOSURE: BLOCKED
```

## 14. Git and review

No staging/commit/push/branch/history/remote changes. Separately review full tracked diff and
all new files for exact scope, sensitive data, privileges, app regression/hidden dependencies,
arbitrary root installation, historical preservation, honest synthetic/operational status,
inventory and empty index. Proposed future commit:

```text
feat: prepare and verify Phase 19B secure credential transfer mechanism
```

Provide exact recommended staging inventory.

## 15. Final handoff

Return outcome, selected mechanism/findings/utilities/artifact readiness/synthetic and full
regression evidence/limitations, exact runbook/report/prompt paths/inventory/gates/pre-commit/
final contract/proposed checkpoint/next 19B action. STOP after engineering and documentation.
No actual credential preparation, Azure/SSH/transfer/enrollment or inference continuation.
