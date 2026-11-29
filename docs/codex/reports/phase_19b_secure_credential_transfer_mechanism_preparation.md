# Phase 19B — Secure credential transfer mechanism preparation

29 November 2026. Estudio PolyMind. This is offline maintenance engineering, not Azure
provisioning, credential transfer or Phase 19B closure. The [task record](../prompts/phase_19b_secure_credential_transfer_mechanism_preparation.md)
preserves the supplied scope; the [future runbook](../../operations/phase_19_secure_credential_transfer.md)
contains prerequisites, exact commands, stop conditions and reconciliation.

## 1. Executive outcome

Implemented a standalone fixed-purpose Linux receiver for encrypted native Streamlit TOML,
an encrypted TLS certificate/key pair and a conditionally approved provider credential.
It retains native Windows interactive SCP/SSH and existing authorized root maintenance;
it grants no new privilege. Trusted root-owned descriptors bind exact ciphertext/plaintext
sizes and hashes before bounded decryption and protected no-overwrite publication.

New receiver verification passed **91 synthetic tests, zero failures/errors/skips/warnings**.
Focused maintenance/deployment/identity/TLS/execution regressions passed **496 tests**, zero
failures/errors/skips, seven existing aiohttp warnings. The full offline regression result is
recorded in section 13 after completion, separately from historical 3,418-test evidence.

Engineering readiness is **bounded by explicit verification limits**. Real root/UID 10001
transition was unavailable because no Docker daemon was reachable; tests model UID policy
and exercise actual descriptors/fsync/linking without claiming privileged installation.
Native Windows PowerShell syntax parsing passed; actual Windows SCP/SSH, VM host trust and
maintenance privileges are unverified. Execution-material provisioning remains conditional design, not an installer.
No operational credential/candidate was accessed; no cloud, real SSH, transfer, enrollment,
signing, provider request or inference occurred. Gate A BLOCKED; 19A COMPLETE; 19B ACTIVE;
19C NOT_STARTED.

## 2. Baseline and independently verified CI

**REPOSITORY_VERIFIED:** complete root AGENTS.md was read; discovery found no nested instruction
file. Initial branch `master`, HEAD/local origin/master
`fd5cffd2539ddf5b14ab38e7f51fe55a16283423`; tracked/untracked status and staging index empty.
Latest checkpoint is `docs: consolidate Phase 19B local identity bootstrap operational evidence`.
No branch/history/index/remote mutation occurred. Before edits, SHA-256 baselines were recorded
for **223 existing tracked historical prompt/report documents**; preservation is checked below.

**INDEPENDENT_GITHUB_CI_VERIFICATION:** read-only GitHub connector GETs of run `46242468289`
and its `/jobs` subresource confirmed [Estudio PolyMind CI](https://github.com/Susanta2025-lab/estudio-polymind-llm-orchestration/actions/runs/46242468289),
master/push, attempt 1, completed/success and exact baseline SHA. Run start
`2026-11-29T08:24:42Z`, update `2026-11-29T08:37:00Z`: 738 seconds/12m18s. Update time is
not relabeled as a separately supplied completion time. The single
[build job 141282149954](https://github.com/Susanta2025-lab/estudio-polymind-llm-orchestration/actions/runs/46242468289/job/141282149954)
started `08:24:46Z`, completed `08:36:59Z`; all returned setup/checkout/Python/dependency/import/
test/Helm/security/Compose/Docker/post-job steps succeeded. No workflow was triggered or rerun.
This validates the starting checkpoint, not these uncommitted maintenance changes or Azure.

**HISTORICAL_ENGINEERING_EVIDENCE:** [portability verification](phase_19b_identity_bootstrap_ci_portability_correction.md)
records 3,418 passed, zero failures/errors/skips, 163 warnings. The completed
[local operational consolidation](phase_19b_local_identity_bootstrap_operational_evidence_consolidation.md)
records all four local identity stages complete on attributed operator evidence, no enrollment
or execution authority. None was repeated or promoted to current deployment acceptance.

## 3. Existing mechanism investigation and sources

Read current README, [Entra contract](../../security/entra_v2.md), [VM runbook](../../operations/phase_19_vm.md),
[bootstrap runbook](../../operations/phase_19_identity_bootstrap.md),
[architecture](../../evaluation/phase_19_deployment_architecture.md),
[plan](../../evaluation/phase_19_implementation_plan.md), deployment package/Compose, Dockerfile
and exclusions, [runtime secret consumer](../../../config/runtime_secrets.py),
[provider consumer](../../../llm/provider_factory.py), [execution verifier](../../../security/execution.py),
related tests/settings isolation and historical OIDC/bootstrap/portability/consolidation reports.
Read the complete [interactive alternative and receiver](phase_19b_operational_evidence_reconciliation_and_gate_a_readiness_review.md#gate-c--secure-configuration-and-deliberate-state-lifecycle),
not only its earlier compilation verdict.

The old [OIDC transfer driver](phase_19b_streamlit_oidc_configuration_preparation.md) relies on
BatchMode=yes and assumed sudo -n. It is incompatible with the established passphrase-protected
Windows identity and disabled agent. Changing key protection/agent/sudo policy is unnecessary
and outside scope. The prepared interactive alternative already chose the right custody
boundary; its code needed functional hardening before reliance.

| Finding in the compilation-only proposal | Implemented response / residual limit |
|---|---|
| Source ancestors lstat-checked then path-opened | Walk/open each ancestor with no-follow directory descriptors; read from held inode and compare metadata before/after plus trusted hash |
| Ciphertext hash arrives in receiver argv | Root-owned fixed approval descriptor supplies reviewed hash/size and independent provenance reference; sender cannot choose that file/destination |
| Captured GPG stdout has no general decompression bound | Incrementally bound output before accumulation; 64-KiB ceiling, exact approved size, time/CPU/address-space/file-size limits |
| Original known artifact implicitly supplies memory bound | Preserve original 474/516 size contract explicitly; renewed artifacts need separately approved exact sizes/digests |
| Final file exists while writing | Write/readback/fsync a pending inode, set protected metadata, then atomic no-replace link |
| Interruption cleanup can erase ambiguous final state | Persistent artifact marker and retained uncertain files; no rollback/delete/force/resume feature |
| Agent cleanup only return-code checked | Kill isolated runtime, wait for agent socket removal, retain home on cleanup failure; forced termination still requires reconciliation |
| No equivalent TLS/provider implementation | Fixed TLS-pair and provider branches with artifact-specific validation; provider use conditional |
| Privileged destination/receiver trust assumed procedurally | Root/isolated Python/script/ancestor/descriptor/destination checks; executable ownership/modes and clean child environment; existing root custodian still trusted |

## 4. Threat model

Trusted: reviewed operator, Windows/WSL environment, independently authenticated VM, guest
interpreter/stdlib/system executables, authorized root maintenance custodian, protected
approval-reference channel, and the application UID/GID 10001 after provisioning. These
assumptions do not establish that the actual remote system has passed them.

Threats addressed: malformed/corrupted/substituted ciphertext and paths; unsafe ancestors,
symlink/hard-link tricks, concurrent/duplicate installation, partial writes/link/fsync failure,
timeout/decompression resource exhaustion, unintended credential output and interrupted sessions.
Unauthorized local users must not obtain secret read access or privileged path selection.
An application-owned final file can be modified by that trusted UID; verification rechecks
its approved content. A compromised trusted root or fully compromised workstation defeats this
mechanism; neither is claimed protected. No OS/network sandbox or generic root upload service.

## 5. Security design decisions

Keep ciphertext-only interactive Windows transfer and fixed authorized maintenance. No new
service/dependency/sudo rule/agent policy. Root approves independently held descriptors at fixed
`/etc/polymind/transfer-approvals/<type>.json`; no CLI descriptor, output, command or root override.
Exact approved plaintext hash binds unchanged content/cookie, not merely parseable credentials.
A sender-supplied hash alone provides no authenticity. Descriptor replacement/rotation requires
separate custodian authorization; the receiver never provisions its own trust.

Use already available Linux/Python 3.11+ tomllib, GPG/gpgconf, OpenSSL 3 and memfd/procfs. No
application imports, provider/JWKS discovery, JWT acquisition, signer or runtime construction.
The maintenance implementation is excluded by the narrow `.dockerignore` addition. Production
runtime, Compose, Dockerfile, dependencies, workflow and image entrypoints remain unchanged.
The exclusion metadata changes future build context policy, not the staged Azure image; no
exact binary equivalence for a hypothetical fresh source-snapshot build is claimed.

## 6. Receiver implementation

[maintenance/phase19/credential_receiver.py](../../../maintenance/phase19/credential_receiver.py)
is one standalone file, matching the prior host-maintenance convention without importing the
production package. Future host path is proposed `/opt/polymind/maintenance/credential_receiver.py`,
root-owned 0600 under protected root-owned ancestors. It is not deployed by this task.
Invoke only through trusted `/usr/bin/python3 -I`; root, isolated mode, Python 3.11+, script
custody and fixed descriptor/parent policies are checked before credential processing.

Commands are `install <type> <ciphertext-path> <numeric-staging-owner>` and `verify <type>`.
Types are only streamlit/provider/tls-pair. Unknown options/types are sanitized failures;
neither argparse nor infrastructure exceptions echo supplied values. No secret is an argv/env
value. Verify checks installed content/metadata and rejects pending state, without prompting,
decryption or runtime initialization. Ciphertext remains untouched for operator reconciliation.

Reviewed receiver SHA-256:

```text
e893cb6ac209aca7864d1c9ffab13c6c0f57617d75dee2d4bf21384df061ce97
```

This is a public source identity, not an operational credential checksum. Recheck it and the
eventual reviewed Git checkpoint before future provisioning.

## 7. Artifact-specific handling

| Artifact | Implemented mechanism / readiness |
|---|---|
| Streamlit TOML | Fixed streamlit.toml; exact native contract, confidential secret structure and 64-character independent cookie; untouched bytes; real synthetic encrypted round trip PASS |
| Original TOML | Descriptor `revision=original` enforces exactly 474 encrypted/516 plaintext; renewed mode needs fresh trusted descriptor. Actual original never read; original-size gate is synthetic/unit verified |
| TLS pair | One encrypted JSON envelope with certificate/private_key; approved public CA/CRL and DER fingerprint; OpenSSL SAN/serverAuth/dates/chain/hostname/revocation/key match; both fixed destinations; real synthetic PASS |
| Provider | Fixed provider file; existing consumption inspected, bounded printable/no-inner-whitespace format locally checked. Actual provider/header/credential/capability approval and acceptance PENDING |
| Execution verification material | Conditional design only; receiver rejects this type. No trust/permission/revocation records installed or generated |
| compose.env | Existing root 0600/no-inline-secret contract preserved; not an arbitrary file-install route |

Production provider consumption strips outer whitespace, rejects empty/internal whitespace
and bounds file size to 16384. This maintenance lane additionally rejects controls/non-ASCII/
obvious placeholders. It does not validate entitlement, expiry or remote acceptance and must
be reviewed if a later provider needs another encoding. Provider inference/auth logic unchanged.

Execution contract inspection confirms independently controlled RSA public trust/schema/key ID,
operator binding, live read-only filesystem, revocation list, exact signed permission claims,
configuration/resource/scope/time/call bounds and durable action consumption. Later complete-set
provisioning must preserve independent signer/replay custody, prohibit private signer keys,
trust replacement/revocation rollback/permission overwrite and retain read-only mounts. Unknown
operational record sets and approvals are not invented here. Rejecting all execution installs
preserves the boundary; it is not evidence of a verified execution-material installer.

## 8. Filesystem and privilege controls

Source read: absolute no-traversal path, component-by-component O_DIRECTORY/O_NOFOLLOW,
root/staging-owner ancestors without group/other write, final staging directory 0700; regular
single-link operator-owned 0600 input, bounded read, before/after size/mtime/ctime checks and
independent approved digest. Descriptor pins prevent ancestor substitution from redirecting
later opens. Root remains trusted; filesystem access is not delegated to arbitrary uploaders.

Destination: pre-existing root:10001 0710 `/etc/polymind` and `secrets`; root 0700 approvals,
root 0600 single-link descriptors. No parent creation/repair. Files become 10001:10001 0600,
one link, checked by fd and readback. The application can traverse the protected parents;
actual impersonated UID access/unauthorized-user denial remain remote validation requirements.

Publication: exclusive marker, fsync directory, exclusive pending file, complete write/fsync/
readback, chown/chmod/metadata/fsync, atomic hard-link no-replace publication, directory fsync,
pending unlink/fsync and final metadata check. Concurrent callers cannot replace a target or
claim the same marker. Existing files, symlinks, pending state and uncertain post-link states
are preserved. No automatic rollback or hidden cleanup of unexplained destinations.

TLS key/certificate are **not atomically committed as a set**. Key publishes first; certificate
second. Interruption may leave a key alone, complete pair plus marker, or a two-link final file.
Missing/mismatched inputs already fail gateway TLS loading. The runtime does not inspect this
new marker: services must remain stopped/automatic startup disabled until explicit receiver
verify succeeds and separately authorized startup is approved. A complete pair plus marker is
still blocked for procedural acceptance. No production startup guard was silently added.

## 9. Encryption/decryption lifecycle

Integrity/size checks precede prompting. Protected `/dev/tty` getpass rejects missing/empty/
oversized/newline/NUL passphrases and echo fallback. Passphrase travels through an inherited
anonymous fd, not argv/env. GPG uses no personal options/home, no symmetric cache or auto key
retrieval, discarded stderr and fixed trusted executable/environment. Only approved ciphertext
is fed through stdin. Plaintext never enters a temporary disk staging file.

Child limits: 60-second default, 15 CPU seconds, 256 MiB address space, 1 MiB file-size bound,
zero core dumps, at most approved plaintext bytes/65536 total stdout bytes. Excess output fails
before unbounded capture. Timeout/errors kill/reap the child process group. OpenSSL uses fixed
subcommands, trusted public CA/CRL, no network/ambient CA fallback and private anonymous memfd
inputs, ten-second bounds and bounded output.

Isolated `/run/polymind-transfer-*` home is root-only; gpgconf kills only that runtime, sockets
must disappear within three seconds, then the home is removed. Cleanup failure blocks
publication and leaves the home for trusted reconciliation. SIGTERM enters cleanup; SIGKILL,
repeated termination, hardware/power failure and process-memory/secure-erasure guarantees remain
limits. Final secret destinations are intended persistent plaintext for existing consumers.

## 10. Synthetic environment and actual limitations

All new fixtures are generated synthetic TOML/passphrases/provider text/CA/leaf/keys/CRLs in
private task/test storage. No operational path/candidate/key/env/authority discovery. New tests
load the standalone file directly; production execution modules are not initialized.
Tests use existing installed pytest/toml/cryptography, GPG/OpenSSL and stdlib only; no package
install/pull/build. Project Python 3.10 unit tests adapt tomllib to the existing toml parser;
a clean isolated `/usr/bin/python3` 3.12 subprocess separately tests actual stdlib tomllib and
the absence of application imports. No claim that the receiver operates on guest Python 3.10.

Sandbox metadata maps root ownership incompatibly with production checks. After the initial
failure, approved execution outside the sandbox supplies actual host metadata. Test-only
adaptation treats the dedicated `/tmp` ancestor as trusted and maps expected application UID
to the executing test UID; real descriptor/fsync/link/0600 behavior is exercised, but real
root custody/chown-to-10001/application impersonation is **NOT_VERIFIED**. No system destination
is installed into or modified. No operational root override exists in CLI/environment.

Docker inspection first failed sandbox access; the required outside-sandbox retry found no
`/var/run/docker.sock` daemon. Read-only context inspection found only that default socket
and a Docker Desktop Windows named-pipe context; explicitly reading the latter failed with
`protocol not available` from this Linux client. A subsequently discovered native Windows
Docker client also failed outside the sandbox because the Desktop engine pipe did not exist.
No context or Docker setting was changed and no daemon was started.
No disposable image environment could be used, no image pulled,
and no host sudo installation substituted. This is a material verification limit, not a PASS
for root transitions. Linux pwsh is absent, but the existing Windows PowerShell executable
was subsequently found and used for safe native syntax parsing, as recorded in section 12.

## 11. Synthetic success and negative-path evidence

Final new suite command:

```bash
python /tmp/phase19-transfer/run.py final-new tests/unit/test_credential_transfer.py tests/integration/test_credential_transfer_flow.py
```

Exit 0; **91 passed, zero failures/errors/skips/warnings, pytest 2.03 s** (wrapper 2.84 s).
The new inventory is 68 unit/component cases and 23 integration cases.
Counts overlap focused/full regression and must not be added. Tests cover:

| Area | Evidence |
|---|---|
| Successful encryption/validation/publication | Real AES-256 GPG synthetic streamlit/provider/TLS-pair round trips, exact sizes/hashes/content, cookie preservation, 0600/link count and modeled UID/GID, no pending/runtime leftovers |
| Ciphertext/plaintext failures | Wrong hash/size before prompt, corrupted GPG data, wrong passphrase, 500000-byte compressed expansion denied at 128 bytes, plaintext hash mismatch |
| Native TOML contract | Wrong metadata/tenant endpoint/client/callback/scope/token exposure, extra fields/providers, placeholders/key-ID/weak/equal credentials, malformed UTF-8/TOML |
| Paths/metadata | Source symlink/hard link/FIFO/mode/size/owner, unsafe/missing/writable/symlink/traversal ancestors, descriptor-pinned ancestor substitution, existing final/symlink/marker, arbitrary destination/type refusal |
| Publication/interruption | One winner among four concurrent callers; injected write/fsync/link/post-link interruption; preserved complete final and marker; injected second TLS-file failure blocks retry |
| TLS | Actual OpenSSL valid public CA/leaf/CRL/key; wrong SAN, missing EKU, expiry, revocation, untrusted signing chain, mismatched key, wrong fingerprint; private key rejected as public CA material |
| Passphrase/output | Real controlling PTY observes ECHO disabled and no passphrase in output; actual no-terminal refusal; empty/newline/NUL/oversized and simulated getpass echo fallback rejection; generic CLI errors never echo untrusted argv |
| Process/runtime | Real bounded stdout/timeout/nonzero stderr-discard tests; real scoped test-agent startup/PID shutdown and runtime removal; injected GPG timeout/error/cleanup failure retains expected custody |

Injections are explicitly unit/component failure models, not hardware crashes or network
transfers. Real GPG/OpenSSL/PTY tests are integrations; ownership assertions are modeled and
do not establish another user's readability. Ciphertext is deliberately retained; safe staging
removal is future operator work after successful installation/reconciliation.

Intermediate evidence retained in separate logs/XML: sandbox attempt 63 passed/26 failed/
one fixture assertion-rewrite warning (metadata mapping); outside-sandbox initial 89 passed/
one fixture warning; security review added CLI/agent cases and removed warning through early
assertion rewrite registration; first agent observation assumed symmetric decryption launched
an agent (90 passed/one failed). The corrected test explicitly starts a real isolated agent
with a short socket path before observing cleanup; final 91 pass. Ruff caught an initially
missing test import/import order before execution; corrected without weakening assertions.
No failed full regression has been hidden or composed from partial runs.

## 12. Windows/SSH compatibility assessment

The reviewed future PowerShell preserves selected native Windows identity,
IdentitiesOnly=yes, StrictHostKeyChecking=yes and BatchMode=no; interactive SSH uses `-tt`
for sudo/GPG TTY. Review `ssh -G` effective configuration privately. Independent trusted-channel
host-key verification precedes network use; existing TOFU alone is insufficient. No real VM
SSH/SCP/Tailscale or Windows hosts/trust change occurred.

Linux pwsh was absent. Discovery of the existing Windows PowerShell executable enabled
**native static validation PASS for both future runbook PowerShell blocks**. A subprocess
launched it with `-NoProfile -NonInteractive -Command`, fed only those source blocks through
stdin and called `System.Management.Automation.Language.Parser.ParseInput`, refusing any parse
error. It returned exit 0 / `POWERSHELL_PARSE: PASS`; no parsed command was executed. The
initial sandbox invocation failed WSL interoperability socket access; the required approved
retry succeeded. No dependency or Windows configuration changed.

Real local POSIX PTY success proves passphrase terminal behavior only. SCP can
overwrite user staging: a new approved filename/absence check and protected custody are
required, with root-side digest verification independent of transfer success. Root receiver
installation/privileges, guest dependencies/filesystem and UID readability remain operator
acceptance steps, not consequences of synthetic tests.

## 13. Regression and static verification

The temporary existing-dependency runner creates a fresh whitelist environment with synthetic
HOME, offline/telemetry flags, OMP=1, installed Helm discovery and **no parent PYTHONPATH**.
A temporary stdlib venv without pip reuses installed dependencies via `.pth`; its independent
startup socket guard blocks external DNS/connect/connect_ex/public bind in parent and native
Python children. Existing tests/conftest prevents implicit dotenv before collection.
No dependency was downloaded/installed. This is Python-process test isolation, not an operational
firewall. Explicit standalone 3.12/GPG/OpenSSL children execute only bounded synthetic commands,
not an assertion that the temporary Python 3.10 guard is a system-wide non-Python sandbox.

A supplemental guard check with no parent PYTHONPATH confirmed installed socket wrappers reject
documentation-range connect/connect_ex, external-name resolution and public bind before their
underlying syscalls, in both parent and a child with the controlled repository PYTHONPATH.
Its outside-sandbox command exited 0 with `OFFLINE_GUARD_PARENT_AND_CONTROLLED_CHILD: PASS`.
The initial sandbox attempt could not construct sockets and was not counted as a guard pass.
No real external request was used to test denial; this supplemental check is not an added
pytest case or part of the full-suite count.

Focused command (exact file groups):

```bash
python /tmp/phase19-transfer/run.py focused tests/unit/test_credential_transfer.py tests/integration/test_credential_transfer_flow.py tests/unit/test_phase19_deployment.py tests/unit/test_phase19_tls.py tests/unit/test_phase19_oidc_template.py tests/unit/test_phase19_chat_view.py tests/unit/test_identity_bootstrap.py tests/integration/test_identity_bootstrap_flow.py tests/unit/test_security_entra.py tests/unit/test_foundry_approval.py tests/integration/test_phase19_operator.py tests/integration/test_phase19_execution_bridge.py tests/integration/test_phase19_authority_lifecycle.py tests/unit/test_helm_chart.py
```

Exit 0; **496 passed, zero failures/errors/skips, seven existing aiohttp NotAppKeyWarning,
115.01 s** (wrapper 118.42 s). Covers deployment/secret-file security, OIDC/identity bootstrap,
TLS/runtime/authority lifecycle, independent execution and existing Helm regressions.

Fresh full suite command:

```bash
python /tmp/phase19-transfer/run.py full
```

Exit **0**; **3,509 passed, zero failures, zero errors, zero skipped, 163 warnings** in
**1,136.65 seconds (18m56s)**; wrapper duration 1,140.22 seconds. JUnit independently confirms
all 3,509 cases and zero failures/errors/skips, including all 68 new unit/component and 23 new
integration cases. This is one fresh full invocation over the unchanged 3,418-case baseline
plus 91 new cases; focused/targeted counts overlap and are not added. Existing warning categories
remain the 156 record_property/xunit2 advisories and seven aiohttp NotAppKeyWarning instances.
No new warning category, suppression, weakened assertion or unexplained skip. No full rerun
was needed; maintenance/test bytes remained frozen through the full invocation.
JUnit's separately recorded suite duration is 1,136.583 seconds; pytest's printed duration
above is 1,136.65 seconds.

The wrapper invokes its existing-dependency interpreter with `-m pytest -q`, task-local
JUnit/log/cache/state paths and the whitelist/guard above; no incidental parent PYTHONPATH.
No duplicate full suite is required absent a material correction. Production source/test
baseline remains unchanged; all new tests are in dedicated files.

Additional executed checks:

```bash
ruff check --isolated --select E4,E7,E9,F,I maintenance/phase19/credential_receiver.py tests/credential_transfer_fixtures.py tests/unit/test_credential_transfer.py tests/integration/test_credential_transfer_flow.py
ruff format --isolated --check maintenance/phase19/credential_receiver.py tests/credential_transfer_fixtures.py tests/unit/test_credential_transfer.py tests/integration/test_credential_transfer_flow.py
PYTHONPYCACHEPREFIX=/tmp/phase19-transfer/bytecode python -m compileall -q .
git diff --check
```

All exited 0. No application Docker build is required: maintenance is explicitly excluded,
tests/docs already excluded, and runtime/Compose/Dockerfile/dependencies are unchanged. The
staged Azure image and pinned vendor/Compose provenance are not replaced by this work.

Daemonless `docker compose --env-file /tmp/phase19-transfer/compose.env -f docker-compose.phase19.yml config --quiet`
exited 0 through a fresh PATH/HOME-only environment and exclusively synthetic file paths/image
values; no populated operational dotenv or Docker credential store was used. No service was
started or image pulled. Existing topology/security tests and committed-byte preservation
independently cover the unchanged Compose contract.

Temporary checker `python /tmp/phase19-transfer/review.py` exited 0: exact eleven-file scope,
unchanged HEAD/empty index, 223 historical records and 704 out-of-scope tracked blobs identical,
150 valid local Markdown links, eleven new Bash blocks parsed without execution, embedded
Python syntax, receiver hash/exclusion/no-app-import checks, sensitive-payload scan without
findings and whitespace checks including all untracked files. Native Windows PowerShell syntax
parsing additionally passed, separately from manual flag/quoting review. The final checker
is repeated after final report fields are populated.

## 14. Known engineering and operational limitations

Real root/file-owner transition/app-versus-unrelated-user access tests remain unverified;
Docker was unavailable through both clients. Native syntax parsing passed; actual Windows/remote
transport, independent VM host authenticity, maintenance privileges, guest dependencies and real storage
durability need later verification. These prevent an unconditional operational-ready verdict.

Individual file publication is atomic/no-replace; the TLS pair is not atomic as a set.
The services-stopped/startup-verify prerequisite is procedural; no production service was
modified to inspect pending markers. SIGKILL/power loss, memory/secure erasure, trusted-root/
workstation compromise and future descriptor provenance remain explicit limits. Installed
application-owned files are not immutable against their owner.

Actual original OIDC/cookie/credential validity, designated PKI/current CRL/trust, approved
provider/credential format and independently approved execution record set are not independently
accessed/validated. Execution-material handling is design-only and accepts no operational
records. Synthetic schema/hash/format/crypto passes confer no enrollment, execution, provider
entitlement, financial authority, deployment acceptance or browser revocation enforcement.

## 15. Future operator procedure

Use the dedicated runbook's five distinct sections: reviewed offline mechanism; protected
artifact/independent descriptor custody; fresh infrastructure/host trust/privileges/dependencies/
root receiver provisioning; interactive ciphertext SCP/SSH/fixed installation/metadata/access
checks; controlled cleanup/reconciliation. No actual endpoint, private path, fingerprint,
credential or approval is invented. The guide makes missing prerequisites stop conditions.
It contains no general root upload option, operational secrets or executable signed approvals.

No command in that future guide was executed against an operator artifact or actual VM.
Successful installation later still authorizes no service startup or model execution.

## 16. Remaining Gate A dependencies

Local identity acquisition is already COMPLETE; the protected candidate remains unsigned
historical evidence. Separate provenance/enrollment mapping, canonical source-owner/runtime
configuration, immutable approved source/rights/classification/retention, consent/privacy/
exposure/quality/independent semantic/session/Chat approvals remain pending.

Provider endpoint/deployment/model/region/header/credential/capabilities/input-output limits,
current pricing/currency/tenant-owner budgets, shared RPM/TPM/concurrency/consumers/exclusivity/
obligations and independent signed execution trust/revocation/configuration/scope/resource/
call/window/financial bounds remain pending. Transfer mechanism engineering supplies none of
those approvals. Original encrypted backups and accepted manual PKI duties remain operator-held.

After review and unresolved verification, actual transfer requires fresh bounded Gate B
infrastructure/host/egress/filesystem/image/cost revalidation; Gate C protected provisioning and
deliberate authority new-state/reuse; Gate D controlled private app/identity/negative/capacity/
separately approved provider validation; Gate E settlement/quiesced backup/recovery/deallocation
and residual cost reconciliation. No expired window, ledger reset or placeholder enrollment.
Gate A BLOCKED; 19B ACTIVE; 19C NOT_STARTED. No new phase numbering or automatic continuation.

## 17. Exact changed-file inventory

| File | Justification |
|---|---|
| [maintenance/phase19/credential_receiver.py](../../../maintenance/phase19/credential_receiver.py) | New standalone fixed-purpose receiver, no application imports |
| [tests/credential_transfer_fixtures.py](../../../tests/credential_transfer_fixtures.py) | Synthetic-only crypto/artifact/filesystem fixtures, explicit ownership-model boundary |
| [tests/unit/test_credential_transfer.py](../../../tests/unit/test_credential_transfer.py) | Descriptor/native format/path/publication/concurrency/injected failure/TTY boundary tests |
| [tests/integration/test_credential_transfer_flow.py](../../../tests/integration/test_credential_transfer_flow.py) | Real synthetic GPG/OpenSSL/PTY/clean stdlib/agent integrations |
| [.dockerignore](../../../.dockerignore) | Exclude maintenance from future application build contexts; no image build |
| [New future runbook](../../operations/phase_19_secure_credential_transfer.md) | Complete custody, command, verification, stop/reconciliation procedure |
| [New historical prompt](../prompts/phase_19b_secure_credential_transfer_mechanism_preparation.md) | Preserve supplied engineering requirements without operational data |
| [This new report](phase_19b_secure_credential_transfer_mechanism_preparation.md) | Source-grounded decisions, actual tests, limits, acceptance and handoff |
| [README](../../../README.md) | Current maintenance status/link and explicit unverified operational boundaries |
| [VM runbook](../../operations/phase_19_vm.md) | Direct supported types to implemented guide rather than compilation-only historical receiver |
| [Implementation plan](../../evaluation/phase_19_implementation_plan.md) | Reconcile mechanism progress and next unresolved verification/approval work |

Only these eleven files are candidates. No current authentication/architecture/bootstrap guide
required changes: their contracts and future authorization boundaries remain accurate. Existing
historical prompts/reports remain unchanged, including compilation-only earlier findings.

## 18. Separate engineering and pre-commit review

**Verdict: PASS for scope/source/security/documentation review, with the explicit A9 real
privilege-verification limitation retained.** A separate pass read the complete tracked diff,
standalone receiver, all three new test/fixture files, new runbook/prompt/report and current
documentation changes. It traced source/destination descriptors, fail-closed errors, bounds,
fd/process cleanup, no-overwrite/fsync/uncertain states, cookie preservation and TLS partial
pair handling against the inspected contracts and actual evidence. No production implementation
defect or unrelated change was identified; runtime/identity/provider/financial/execution
semantics remain unchanged.

Security review improvements before the frozen final tests included sanitized argparse failures,
SIGTERM handling, explicit no-auto-key retrieval and observable scoped-agent socket shutdown.
The separate documentation review made staging creation, Windows ciphertext ACL/hash review
and safe non-root 0600 normalization explicit, then native PowerShell parsing validated both
future command blocks without executing them. These documentation refinements did not change
the frozen executable or test snapshot. One ignored native-Python bytecode cache generated by
the synthetic module loader was removed by exact path after the full suite; no generated
artifact is a Git candidate.

Pre-commit inspection found no operational secret, private key/JWT/cookie payload, sensitive
identity tuple/candidate checksum, private operator path, actual dotenv/authority, temporary
runner/artifact, hidden dependency, arbitrary privileged installer, stale unfinished code,
unrelated refactor or historical edit in the candidate set. Synthetic keys are generated only
in isolated test storage; literal schema/PEM markers are not private-key payloads. Approval
descriptors are a documented future custody input, not operational approvals generated here.
Root/UID transition and real transport/host/maintenance/provider/execution acceptance remain
unverified/conditional, rather than being converted to PASS by modeled tests or native parsing.

Final checker verifies unchanged exact HEAD, empty index, exact eleven-file inventory,
223 preserved historical records, 704 unchanged out-of-scope blobs, source hash, links/syntax,
whitespace and no sensitive-payload scan findings. No staging, commit or push occurred.

## 19. Acceptance gates

These are task engineering gates, separate from operational Gate A–E. No unavailable
verification is labeled an unconditional PASS.

| Gate | Result | Evidence / boundary |
|---|---|---|
| A1 | PASS | Exact baseline and independently retrieved run/job/steps; section 2 |
| A2 | PASS | Complete historical receiver and interactive/legacy procedure reviewed; section 3 |
| A3 | PASS | Trust/threat/design decisions and residual limits; sections 4–5 |
| A4 | PASS | Fixed three-type standalone receiver, no CLI root/output override; sections 6–8 |
| A5 | PASS_SYNTHETIC | Real GPG TOML round trip/negative cases and original-size gate; sections 7/11 |
| A6 | PASS_SYNTHETIC | Real encrypted pair/OpenSSL CA/CRL/fingerprint/key tests; section 11 |
| A7 | PASS_CONDITIONAL | Provider consumer reviewed and fixed local format/publication verified; actual provider decisions pending |
| A8 | PASS_DESIGN_BOUNDARY | Existing execution contracts preserved; unknown set documented, all execution installs rejected; no signed operational records/private signer transfer |
| A9 | PARTIAL | Actual descriptor/mode/link/path tests PASS; UID policy modeled; real root/10001 and unrelated-user access unavailable through either Docker client |
| A10 | PASS_SYNTHETIC | Concurrent, duplicate, partial write/link/fsync/TLS-pair interruption tests; retained uncertainty |
| A11 | PASS_SYNTHETIC | PTY no echo, bounded/discarded subprocess output and sanitized CLI; no operational data accessed |
| A12 | PASS | 496 focused and 3,509 full, zero failures/errors/skips; lint/format/compile/Compose/guard checks |
| A13 | PASS_DOCUMENTATION | Dedicated future guide, Bash/Python static checks and native Windows PowerShell parse; actual use requires authorization |
| A14 | PASS | 223 historical records/704 out-of-scope tracked blobs identical, original runtime/tests/workflow/dependencies preserved |
| A15 | PASS_WITH_LIMITS | Separate complete review and final checker, explicit A9 limitation, empty index |
| A16 | PASS | No operational credential/candidate/cloud/SSH/transfer/enrollment/provider/inference action |

Engineering handoff is **WITH_LIMITATIONS**, not unconditional operational readiness. A9 remains
partially verified; execution-material handling is conditional design, not a tested installer.

## 20. Final status contract

These fields distinguish synthetic engineering from unverified root/remote and conditional
execution-material handling. Historical completed identity status does not describe a new login.

```text
TASK_TYPE: OFFLINE_MAINTENANCE_MECHANISM_ENGINEERING
REVIEWED_BASELINE_COMMIT: fd5cffd2539ddf5b14ab38e7f51fe55a16283423
REPOSITORY_BASELINE_VERIFIED: PASS
HOSTED_CI_BASELINE_VERIFIED: PASS_RUN_46242468289_JOB_141282149954
EXISTING_TRANSFER_MECHANISM_REVIEW: COMPLETE
LEGACY_NONINTERACTIVE_TRANSFER_COMPATIBILITY: UNSUITABLE
INTERACTIVE_TRANSFER_DESIGN: PREPARED_NOT_EXECUTED
THREAT_MODEL: DOCUMENTED
SECURITY_DESIGN_REVIEW: COMPLETE
MAINTENANCE_RECEIVER_IMPLEMENTATION: STREAMLIT_TLS_PAIR_PROVIDER_FIXED_TYPES
STREAMLIT_ENCRYPTED_TRANSFER_SYNTHETIC_VERIFICATION: PASS
TLS_CERTIFICATE_TRANSFER_SYNTHETIC_VERIFICATION: PASS
TLS_PRIVATE_KEY_TRANSFER_SYNTHETIC_VERIFICATION: PASS_ENCRYPTED_PAIR_ONLY
TLS_CERTIFICATE_KEY_MATCH_VALIDATION: PASS_SYNTHETIC
PROVIDER_CREDENTIAL_MECHANISM: SYNTHETIC_PASS_OPERATIONAL_USE_CONDITIONAL
PROVIDER_OPERATIONAL_CONFIGURATION: PENDING
EXECUTION_VERIFICATION_MATERIAL_MECHANISM: CONDITIONAL_DESIGN_ONLY_INSTALL_REJECTED
INDEPENDENT_OPERATIONAL_EXECUTION_AUTHORITY: PENDING
REAL_GPG_SYNTHETIC_VERIFICATION: PASS
PASSPHRASE_HANDLING_VERIFICATION: PASS_REAL_PTY_AND_FAILURE_CASES
CIPHERTEXT_INTEGRITY_VERIFICATION: PASS_TRUSTED_DESCRIPTOR
PLAINTEXT_SIZE_BOUND_VERIFICATION: PASS_REAL_EXPANSION_DENIAL
PROTECTED_PATH_VERIFICATION: PASS_SYNTHETIC_DESCRIPTOR_TESTS
SYMLINK_HARDLINK_REJECTION: PASS
FIXED_DESTINATION_ENFORCEMENT: PASS_NO_CLI_ROOT_OR_DESTINATION
OWNERSHIP_PERMISSION_VERIFICATION: PARTIAL_REAL_MODES_LINKS_MODELED_UID_POLICY
REAL_PRIVILEGE_TRANSITION_VERIFICATION: UNAVAILABLE_LINUX_DOCKER_TRANSPORT
NO_OVERWRITE_VERIFICATION: PASS
ATOMIC_PUBLICATION_VERIFICATION: PASS_PER_FILE_NOT_ATOMIC_PAIR
FAILURE_RECONCILIATION_VERIFICATION: PASS_RETAINED_UNCERTAIN_STATE
GPG_RUNTIME_CLEANUP_VERIFICATION: PASS_REAL_AGENT_AND_INJECTED_FAILURE
SECRET_OUTPUT_LEAKAGE_VERIFICATION: PASS_SYNTHETIC_PTY_CLI_STDERR
WINDOWS_POWERSHELL_STATIC_VERIFICATION: PASS_NATIVE_WINDOWS_PARSEINPUT_2_BLOCKS
NATIVE_WINDOWS_SCP_SSH_OPERATIONAL_VERIFICATION: PENDING
INDEPENDENT_AZURE_VM_HOST_KEY_VERIFICATION: PENDING
ACTUAL_REMOTE_MAINTENANCE_PRIVILEGES: PENDING
FOCUSED_REGRESSION: PASS_496_0_FAILURES_ERRORS_SKIPS_7_WARNINGS
FULL_OFFLINE_REGRESSION: PASS_3509_0_FAILURES_ERRORS_SKIPS_163_WARNINGS_1136_65_SECONDS
LINT_FORMAT_COMPILATION: PASS
OPERATIONAL_RUNBOOK: COMPLETE_FUTURE_USE_REQUIRES_AUTHORIZATION
DOCUMENTATION_VERIFICATION: PASS
PRE_COMMIT_REVIEW: PASS_WITH_DOCUMENTED_A9_LIMITATION
SECURE_TRANSFER_MECHANISM_ENGINEERING_READINESS: WITH_LIMITATIONS_REAL_PRIVILEGE_PENDING_EXECUTION_DESIGN_ONLY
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
PRODUCTION_RUNTIME_CODE_CHANGED: NO
PRODUCTION_IMAGE_REBUILD_REQUIRED: NO_MAINTENANCE_EXCLUDED
WORKFLOW_CHANGED: NO
DEPENDENCIES_CHANGED: NO
HISTORICAL_RECORD_PRESERVATION: PASS_223_BYTE_IDENTICAL
CHANGED_FILE_INVENTORY: 11_FILES_SECTION_17
GIT_STAGED: NO
GIT_COMMITTED: NO
GIT_PUSHED: NO
PHASE19A_STATUS: COMPLETE
PHASE19B_STATUS: ACTIVE
PHASE19C_STATUS: NOT_STARTED
GATE_A_OPERATIONAL_CLOSURE: BLOCKED
```

## 21. Proposed Git checkpoint and next activity

After user review only, proposed commit:

```text
feat: prepare and verify Phase 19B secure credential transfer mechanism
```

Recommended exact staging inventory (not executed):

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

Next: review engineering evidence and close unavailable isolated root/UID-transition and native
Windows operational acceptance before approving reliance, while separately resolving remaining
Gate A inputs and authority/provenance decisions. Do not activate Azure or transfer credentials
under this task. No staging, commit or push occurred. Stop at the engineering handoff.

Final Git commands returned unchanged `master`/HEAD, four modified tracked files and seven
untracked files (ordinary short status collapses the new maintenance file to its directory).
The exact flattened eleven-file inventory is above. Ordinary tracked statistics:

```text
$ git diff --stat
 .dockerignore                                   |  3 +++
 README.md                                       |  7 +++++++
 docs/evaluation/phase_19_implementation_plan.md | 17 +++++++++++++++++
 docs/operations/phase_19_vm.md                  | 20 ++++++++++++++++++++
 4 files changed, 47 insertions(+)

$ git diff --check
(no output; exit 0)

$ git diff --cached --name-only
(no output; exit 0)
```

These statistics exclude the seven untracked candidates and do not substitute for complete
new-file review. Final documentation checker exited 0 with 150 valid links, eleven Bash blocks,
223 historical records and 704 out-of-scope tracked blobs preserved; receiver source hash still
matches the reviewed identity. All results/status fields are populated; no Git write occurred.
