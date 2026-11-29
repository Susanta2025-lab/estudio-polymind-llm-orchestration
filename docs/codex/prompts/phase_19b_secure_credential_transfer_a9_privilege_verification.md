# CODEX MASTER PROMPT — PHASE 19B

## Secure Credential Transfer — Dedicated Maintenance Testing Image and A9 Privilege Verification

Project: Estudio PolyMind — Multi-LLM Orchestration Platform. Repository:
`Susanta2025-lab/estudio-polymind-llm-orchestration`, branch `master`.
Task: supplementary security engineering and isolated privilege verification within Phase 19B,
not a new project phase. Primary objective: close outstanding A9 with actual Linux privileges.
This is a clean, normalized preservation of the operator's supplied requirements; the original
full prompt remains in the task conversation. No operational inputs belong in this record.

## 1. Mission

Docker Desktop is now operational. Build a dedicated official Ubuntu 24.04 amd64 maintenance
testing image, rather than adapting/rebuilding production. Exercise the existing reviewed
receiver unchanged, through its real CLI, to establish root custody, actual chown to
10001:10001, authorized reads, unrelated-user denial, protected traversal, fixed destinations
and genuine interaction between filesystem permissions and process privileges. No Azure or
operational credential transfer is authorized.

## 2. Exact engineering baseline and preservation

Expected HEAD: `fd5cffd2539ddf5b14ab38e7f51fe55a16283423`, branch master, latest commit
`docs: consolidate Phase 19B local identity bootstrap operational evidence`. Historical CI
`46242468289`: success, 12m18s. Do not present this as newly executed CI.

Before supplementary changes, establish SHA-256 for all eleven existing uncommitted candidates:

```text
.dockerignore
README.md
docs/operations/phase_19_vm.md
docs/evaluation/phase_19_implementation_plan.md
maintenance/phase19/credential_receiver.py
tests/credential_transfer_fixtures.py
tests/unit/test_credential_transfer.py
tests/integration/test_credential_transfer_flow.py
docs/operations/phase_19_secure_credential_transfer.md
docs/codex/prompts/phase_19b_secure_credential_transfer_mechanism_preparation.md
docs/codex/reports/phase_19b_secure_credential_transfer_mechanism_preparation.md
```

Preserve them except justified current-document status updates. Previous prompt/report must
remain byte-identical. Do not reset/restore/stash/clean/discard existing changes.
Receiver expected SHA-256:
`e893cb6ac209aca7864d1c9ffab13c6c0f57617d75dee2d4bf21384df061ce97`.
It must remain byte-identical throughout. Investigate discrepancies before relying on history.

Historical evidence, not rerun results: 91 new tests (68 unit/component, 23 integration),
496 focused, 3509 full offline passes, zero failures/errors/skips, 163 warnings, 1136.65 s.
PowerShell static parsing, real synthetic GPG, TLS correspondence, no-overwrite and failure
reconciliation passed. Real privilege transitions were NOT_VERIFIED; A9 PARTIAL.

## 3. Production image preservation

`polymind:phase19-candidate-7bf82dc` and `polymind:phase19-reviewed` both identify
`sha256:9f386acf8bddcb5d01bb028151caae24b5df604f8a56c00b7b39c7e0f8298c02`.
Operator evidence: amd64, configured/runtime 10001:10001, Python 3.10.22, OpenSSL present,
GPG/GPGConf absent. Do not rebuild, retag, replace or modify this image; preserve both tags.
Do not investigate unrelated images. Verify identities before and after this task.

## 4. Mandatory inspection

Read applicable AGENTS.md, receiver, all three existing credential-transfer test/fixture files,
secure transfer/VM/identity bootstrap runbooks, previous secure-transfer prompt/report,
local identity bootstrap operational consolidation report, implementation plan,
`config/runtime_secrets.py`, `security/execution.py`, `docker-compose.phase19.yml`, production
Dockerfile and `.dockerignore`. Inspect all relevant consumers/conventions without searching
actual operational configuration. Read previous A9 findings fully; identify modeled assertions.
Discover the actual CLI, descriptor schema, root custody, filesystem assumptions, subprocess
dependencies and supported artifact contracts. Do not implement a second receiver.

## 5. Three stages

1. Verify Docker, design/build dedicated image, record provenance/environment compatibility.
2. Generate exclusively synthetic credentials, invoke unchanged real CLI, verify actual
   privileges/ownership/access/security negatives and evaluate A9.
3. Consolidate evidence, preserve prior checkpoint, minimally reconcile current docs, conduct
   a separate pre-commit review and return the status contract/staging inventory.

## 6. Narrow network authorization

Network is permitted only for official Ubuntu 24.04 image retrieval, required packages from
signature-authenticated official Ubuntu repositories and dedicated image building; read-only
GitHub evidence retrieval is the only other allowed external network activity. Do not bypass
repository signatures or TLS validation. Stop/report if approved sources are unavailable.
After build, all security containers use network none. No Azure, provider authentication,
ACR/ECR authentication, registry pushes, unrelated pulls, host package installation,
Windows/Desktop/system-wide Docker changes or configuration bypasses.

## 7. Image requirements and provenance

Verify engine available, Linux, amd64 and reviewed context; do not change contexts automatically.
Use separate `maintenance/phase19/Dockerfile.maintenance-test`, official Ubuntu 24.04,
`/usr/bin/python3` 3.12/native tomllib, GPG/GPGConf, OpenSSL 3 and trusted Linux privilege tools.
Use root:root administrator, app 10001:10001, distinct non-root unrelated and staging users.
Install minimal necessary OS packages only; no application, ML/framework/development stack.

Use a Dockerfile-only or similarly narrow explicitly reviewed build context. Never the full
working tree. No .env, home, Git, operational configuration/evidence/state, real encrypted
artifacts/private keys/backups/browser/credential stores. No secret build args, SSH forwarding
or BuildKit secrets. Generate synthetic fixtures during execution, not image layers.

Record official base reference/resolved immutable digest, prefer pinned digest; Dockerfile
checksum, build command, package manifest, Python/GPG/GPGConf/OpenSSL versions, image ID,
architecture, size, build duration and authorized network scope. Distinguish pinned recipe
from byte-identical reconstruction: mutable package repositories remain a limitation.
Check proposed tag `polymind:phase19-maintenance-test` before building; do not overwrite an
unexplained image. Retain reviewed test image locally, never push. Use normal cache, no global
prune or unrelated resource deletion. Remove only clearly scoped task-temporary resources.

## 8. Test execution architecture

No mocks of geteuid/getegid/chown/fchown/permission failures, no host-UID substitution,
root-custody bypass, destination-root override or receiver patches. Use actual root, app,
staging and unrelated user processes.

Every security container: network none, privileged false, no host PID/IPC, Docker socket,
host devices or operational directories, no-new-privileges enabled. Prefer read-only root
and bounded container-local tmpfs at `/etc/polymind`, `/opt/polymind/maintenance`, `/run`, `/tmp`
and staging as needed. Supply only reviewed non-secret sources, root-install protected copy.

Drop all capabilities; add only demonstrated necessities (evaluate CHOWN, SETUID, SETGID,
DAC_OVERRIDE or narrower equivalent, FOWNER). Record exact justification. No ALL, SYS_ADMIN
or privileged mode. Non-root probes genuinely drop UID/GID/supplementary groups/effective
capabilities and verify identity/capabilities before access; no inherited credential fds or
unintended app group. Bound RAM, CPU, PIDs, writable filesystems and execution time. Do not
start Redis, Chroma, API, Streamlit or production gateway.

## 9. Synthetic fixture and approval custody

Generate all fixtures inside the isolated container: native OIDC TOML/client/cookie secret,
GPG passphrases, CA/server certificate/private key/CRL, provider and trusted descriptors.
Reuse existing format conventions without importing ownership mocks. Independently construct
approval references and valid ciphertext under actual root-controlled descriptor schema at
`/etc/polymind/transfer-approvals/`. Renewed synthetic descriptors allowed. Separately preserve
and verify original 474-encrypted/516-plaintext size gate without accessing actual artifact.
No operational approval/enrollment/execution permission. Never report secret values or keys.

## 10. Root and staging custody

Install exact-hash receiver at `/opt/polymind/maintenance/credential_receiver.py`, actual root
ownership/protected mode/ancestors. Invoke `/usr/bin/python3 -I`, effective UID/GID 0:0.
Unprivileged users cannot modify receiver/descriptors. Reconcile exact implementation:
`/etc/polymind` and `secrets` root:10001 0710, approvals root-controlled 0700. Root manages;
app traverses but cannot replace parent entries; unrelated user cannot traverse.

Actual staging user creates ciphertext, directory 0700, file 0600, staging-owned, regular,
one link. Supply its numeric owner argument; incorrect declarations must reject. Do not use
root-owned ciphertext while claiming genuine staging-user custody.

## 11. Supported artifact installs

Exercise real interactive passphrase input through a controlled PTY and actual CLI:
`install streamlit <ciphertext> <numeric-staging-owner>` and supported TLS-pair/provider lanes.
Verify `/etc/polymind/secrets/streamlit.toml`, `tls.crt`, `tls.key`, `provider`: regular,
10001:10001, 0600, single link, exact internal content integrity, no pending markers.
Preserve production-style cookie; never print plaintext. Run actual `verify` for every type.
TLS checks: key correspondence, approved public CA, SAN, serverAuth EKU, applicable CRL.
Preserve non-atomic TLS-pair publication limitation and unchanged startup behavior.
Provider success is local structure only, never entitlement/credential validity/provider call.
Unsupported execution material must remain rejected; do not implement its installer.

## 12. Access checks

App UID/GID10001, no supplementary/elevated capabilities: actual open/read all four credentials;
no receiver/descriptor modification, protected-parent create/unlink/replace. App-owned 0600
files are not immutable to their owner; separate production read-only mounts remain distinct.
Unrelated distinct UID/GID: actual reads/writes/traversal/replacement/descriptor access/receiver
modification/credential install denied with genuine OS failures. No inherited descriptors.
Staging user reads its ciphertext but cannot read installed credentials or change approvals.
Distinguish sender/root custodian/app/unrelated responsibilities.

## 13. Required security negatives

Actual CLI/filesystem cases: non-root invocation; wrong receiver owner; unsafe receiver
ancestor; wrong descriptor owner/mode; wrong staging owner/mode; unsafe destination parent;
wrong destination group; group/world-writable protected parent; existing destination not
overwritten; destination symlink; unresolved marker; app reads allowed; unrelated reads denied;
app/unrelated replacement denied; unauthorized descriptor modification denied. Isolate/reset
synthetic cases. Do not duplicate all historical 91 cases unnecessarily. Every A9 conclusion
requires genuine privilege evidence.

## 14. Explicit harness

Use maintenance/phase19 standalone harness, selecting/building reviewed dedicated image by exact
ID, only synthetic network-disabled containers, real transitions, sanitized output, scoped
cleanup and sufficient non-secret failure evidence. Keep outside ordinary pytest, production
build context and CI. Verify existing maintenance exclusion. No CI workflow changes; optional
future CI recommendation belongs in documentation only.

## 15. Validation and defect rule

No full 3509-case rerun is required if receiver/tests/runtime/dependencies/production Dockerfile/
Compose remain unchanged and harness remains isolated from ordinary discovery. Run all new
privilege checks, relevant lint/format, compilation/shell syntax, production exclusion,
receiver/candidate preservation, whitespace and full changed-scope inspection. Record exact
commands/counts/durations/failures/warnings/limits, never add standalone count to historical
3509. If receiver defect discovered, report reproduction/recommended correction separately;
do not change/suppress under this scope. A correction would require new checksum/regression.

## 16. Documentation

Create this prompt and corresponding report at
`docs/codex/reports/phase_19b_secure_credential_transfer_a9_privilege_verification.md`.
Report sections: executive outcome; baseline; previous A9 gap; image design; build authorization;
base/packages; image identity/size; isolation/capabilities; root custody; Streamlit; TLS; provider;
UID transition; app reads; unrelated denial; staging isolation; negatives; commands/results;
receiver/candidate preservation; production preservation; residual limits; A9 verdict; separate
pre-commit; exact inventory; full status contract; proposed checkpoint. Minimally update current
runbook/README/plan if needed. Preserve previous prompt/report and historical test outcomes.

## 17. Supplementary gates and A9 verdict

| Gate | Requirement |
|---|---|
| S1 | Exact committed/uncommitted baseline reconciled |
| S2 | Dedicated Ubuntu24.04 image built |
| S3 | Trusted base/package provenance recorded |
| S4 | Network-disabled tests |
| S5 | Production image/tags preserved |
| S6 | Receiver byte-identical |
| S7 | Real root-controlled invocation |
| S8 | Actual 10001 ownership transition |
| S9 | App actual reads |
| S10 | Unrelated actual read denial |
| S11 | Staging separation |
| S12 | Genuine protected-filesystem/privilege negatives |
| S13 | All supported installations |
| S14 | Reproducible supplementary verification |
| S15 | No operational secrets/infrastructure |
| S16 | Docs/history preservation |
| S17 | Separate final review |

A9 PASS requires all: REAL_ROOT_CUSTODY, REAL_UID_GID_10001_TRANSITION,
APPLICATION_USER_ACTUAL_READ, UNRELATED_USER_ACTUAL_READ_DENIAL, STAGING_USER_ISOLATION,
PROTECTED_DIRECTORY_ENFORCEMENT, REAL_PRIVILEGE_NEGATIVE_TESTS. Otherwise PARTIAL/BLOCKED with
exact reason. Image build alone cannot close A9; A9 does not establish Azure readiness.

## 18. Strict boundaries

Do not access/search/read/decrypt/copy/modify real encrypted OIDC/TLS keys/CA/PKI archives,
Windows SSH keys/provider credentials/enrollment candidates/protected operational evidence,
execution signing keys/permissions/.env/Drive recovery/browser cookies/tokens/authority DBs.
Do not activate/query Azure, real SSH/SCP/Tailscale connections, actual transfer, Entra login,
enrollment/authority initialization/service startup/operational approvals/provider/inference,
financial configuration/host packages/Windows trust/network/security changes.

Preserve receiver, existing tests, production code/identity/runtime/provider/execution/financial
semantics, Dockerfile/Compose/Helm/Kubernetes/dependencies/workflows and existing historical
records. Do not rebuild production.

## 19. Required final status contract

Populate all fields from actual evidence (the completed contract is preserved in report section
25): task/baseline/candidate/receiver hashes; Docker/image tag/ID/size/arch/base/digest/version/
package/network provenance; network none/unprivileged/no socket/no operational mounts/capability
policy; production preservation; actual root/approval/staging custody and ownership; per-artifact
installations; app read/traversal/replacement denial; unrelated read/traversal/write/install denial;
staging/descriptor/non-root/filesystem negatives; exact test totals/pass/fail/error/skip/duration;
unchanged receiver/tests/runtime/dependencies/Dockerfile/Compose/workflow; historical3509/rerun/
lint/history/docs/review; previous/current A9/readiness; operational acceptance/Windows/host trust/
remote privileges/provider/execution authority pending; execution installer design-only;
no actual transfer/credential/candidate access; local identity complete/no enrollment/no execution;
no Azure/SSH/transfer/provider/inference; exact inventory/image retained/no Git mutations;
19A complete/19B active/19C not-started/GateA blocked. Do not invent any PASS.

## 20. Separate pre-commit review

After testing independently re-read exact scope, verify receiver preservation/real identities/
actual filesystem enforcement/no mocks/minimal caps/network disabled/no secret build context/
no mounts/privileged containers/production replacement/unrelated image changes/unexpected Docker
resources. Preserve eleven candidates except justified current docs and all historical records.
Verify exact inventory, empty index, honest A9 and synthetic-versus-Azure boundary. No staging,
commit, push or CI trigger.

## 21. Proposed Git checkpoint only

If A9 closes without material issue, recommend one coherent checkpoint combining preceding
receiver/91 tests, maintenance image/harness, A9 evidence and current docs:

```text
feat: prepare and verify Phase 19B secure credential transfer mechanism
```

Give exact combined staging inventory; do not execute it.

## 22. Final handoff and stop

Return outcome/image identity/OS/dependencies/size/build duration/security policy, genuine
ownership/read/denial evidence, test results/A9 verdict, receiver/production preservation,
document paths/exact inventory/operational limits/separate review/full contract/proposed
checkpoint/next19B activity. STOP after supplementary engineering and documentation. No Azure,
operational preparation/activation/connectivity/enrollment/inference continuation.
