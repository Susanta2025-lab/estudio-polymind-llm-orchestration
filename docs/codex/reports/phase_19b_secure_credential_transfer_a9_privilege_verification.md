# Phase 19B — Secure credential transfer A9 privilege verification

29 November 2026. Supplementary engineering on `master`, baseline
`fd5cffd2539ddf5b14ab38e7f51fe55a16283423`. [Supplied task requirements](../prompts/phase_19b_secure_credential_transfer_a9_privilege_verification.md).
All credential/PKI/passphrase fixtures were synthetic and generated inside network-disabled
containers. No Azure, operational credential preparation, transfer, enrollment or inference.

## 1. Executive outcome

**A9 PASS.** The unchanged receiver successfully installed and verified Streamlit TOML,
a TLS certificate/private-key pair and a provider credential through its actual protected
CLI under genuine root authority. All four fixed destination files became **10001:10001,
0600, regular, single-link** with exact internal content integrity. Real application-user
reads succeeded. Separate unrelated and staging users received actual Linux EACCES denials.
Root custody, protected traversal, parent-directory replacement denial and focused metadata/
privilege negatives passed without mocks or destination overrides.

The final explicitly invoked standalone suite passed **125/125**, zero failures/errors/skips/
warnings, **5.985 seconds** inside the container, **6.597 seconds** host wrapper. These are
supplementary cases, not additions to the historical 3509 pytest total. Initial harness
failures and their corrections are retained in section 18. No receiver defect was found.

The dedicated image is retained locally. The reviewed production image and both tags are
unchanged. Engineering A9 closure does **not** establish Azure installation readiness,
Windows transport acceptance, remote maintenance authority or any operational gate closure.
Operational Gate A remains BLOCKED; 19A COMPLETE; 19B ACTIVE; 19C NOT_STARTED.

## 2. Reviewed committed and uncommitted baseline

Read applicable root AGENTS.md; discovery found no nested instructions. Actual HEAD and branch
matched the requested baseline/master. `git status --short` matched the eleven expected
uncommitted candidates; staging was empty. No reset/restore/stash/clean or Git mutation.
The latest checkpoint title matches the supplied local consolidation checkpoint. CI run
46242468289 success/12m18s is historical evidence from the preceding report, not newly queried,
executed or triggered here. No external network was used for GitHub retrieval.

SHA-256 was recorded for all eleven candidates **before** supplementary edits. Seven remain
byte-identical; only four current documentation files were reconciled with this new evidence.

| Candidate | Before SHA-256 | Supplementary disposition |
|---|---|---|
| `.dockerignore` | `7df68a8fbd7f4e87ca4a97cc910c82f0f2f60c062c02f63468597e549d876e9b` | IDENTICAL |
| `README.md` | `f2f29a87ceea8925979017b856d3031c04ec31eb75a734c1e1c6a3c70361aaca` | CURRENT DOC UPDATE |
| `docs/operations/phase_19_vm.md` | `670594990f035548e28d6511f10a7a2b2abb9abc43b97d22057388e60d6df5b4` | CURRENT DOC UPDATE |
| `docs/evaluation/phase_19_implementation_plan.md` | `fa15261534d6350086ca089be9db50f665e9af165ad4defb1440a583db558932` | CURRENT DOC UPDATE |
| `maintenance/phase19/credential_receiver.py` | `e893cb6ac209aca7864d1c9ffab13c6c0f57617d75dee2d4bf21384df061ce97` | IDENTICAL |
| `tests/credential_transfer_fixtures.py` | `d6cef2fa79384232310ea48215559579d6ce8ac670c4929d475b4fecc5ab1609` | IDENTICAL |
| `tests/unit/test_credential_transfer.py` | `ebe2c170c510a8e11f6d1e84dee0f76e0ab49b28be588a5002340ad95457f7d5` | IDENTICAL |
| `tests/integration/test_credential_transfer_flow.py` | `f68c4b69b440040af71ee300001f5eefe93af8acc6cc94fbbbdb6ed1ad171373` | IDENTICAL |
| `docs/operations/phase_19_secure_credential_transfer.md` | `37b7e5208ce46eeb90613d235d65e6e146af85ffd25a0cca3f709209d292f735` | CURRENT DOC UPDATE |
| `docs/codex/prompts/phase_19b_secure_credential_transfer_mechanism_preparation.md` | `d35162d0139128a0ce2ee4c56277ef1122e001be234813841b5076f582f911f9` | IDENTICAL |
| `docs/codex/reports/phase_19b_secure_credential_transfer_mechanism_preparation.md` | `9343ebe045f4b7eb577c056ac94133afa34b89c632941750c6a9225f0a5d2d0f` | IDENTICAL |

Exact final hashes for the justified current-document updates:

| Current document | After SHA-256 |
|---|---|
| `README.md` | `e5cf731fa48bbe58fea3c9c5d876a53c5c802f0ab568c7b71827acd25f8816f9` |
| `docs/operations/phase_19_vm.md` | `b11118c42cd1cced099daad6871c81844e8eabd7b435501ac03494ef49c5bda4` |
| `docs/evaluation/phase_19_implementation_plan.md` | `5c6c0502c9b15f629df761fcdaaa3cc2dba32f27e24b6d6ed384f3430693d342` |
| `docs/operations/phase_19_secure_credential_transfer.md` | `6d0f9598e838b900ec5f89bb048fde36e9f560733ad143414e7a1ed6d4102114` |

The existing full offline result remains historical: 3509 passed, zero failures/errors/skips,
163 warnings, 1136.65 seconds. Historical 91 component/integration cases and 496 focused
regressions were not rerun or relabeled as new execution.

## 3. Previous A9 gap and inspected contracts

Read the full previous [engineering report](phase_19b_secure_credential_transfer_mechanism_preparation.md),
particularly sections 8, 10, 14 and A9 in section 19. Its test fixtures substituted the executing
UID/GID for application ownership, admitted the test UID as trusted directory owner and modeled
root metadata. Actual fd/fsync/link/GPG/OpenSSL behavior was exercised, but true root custody,
chown-to-10001, application impersonation and unrelated-user denial were explicitly unavailable.
This report supplies that missing OS evidence without changing the historical findings.

Inspected the complete receiver, three existing test/fixture files, previous prompt/report,
secure transfer/VM/identity bootstrap runbooks, local bootstrap consolidation, implementation
plan, runtime secret consumer, execution verifier, production Dockerfile/Compose and exclusions.
Repository search found receiver consumers in the dedicated test files and documentation;
production runtime does not import it. Supported CLI is `install <artifact> <ciphertext>
<staging_uid>` or `verify <artifact>`, with only streamlit/provider/tls-pair. No output/root/
descriptor override exists. Fixed trusted JSON schema binds sizes/hashes and independent
approval reference; root-owned 0600 single-link descriptors live under root 0700 approvals.
The source/root/isolated-mode/ancestor checks remain entirely active.

## 4. Dedicated maintenance-image design

[Dockerfile.maintenance-test](../../../maintenance/phase19/Dockerfile.maintenance-test) is
separate from production. It contains only Ubuntu maintenance packages and synthetic identity
entries: root 0:0, app 10001:10001, unrelated 10002:10002, staging 10003:10003. No home directory,
application installation, pip, framework, ML package, provider client or service startup.

Explicit packages are `python3 gpg gpgconf gpg-agent openssl passwd` with no recommended packages.
Python supplies native tomllib and stdlib harness tooling; gpg/gpgconf/gpg-agent provide actual
receiver decryption/agent lifecycle; OpenSSL supplies certificate validation; passwd provides
trusted useradd/groupadd. Runtime UID transitions use real stdlib setgroups/setgid/setuid;
ctypes invokes real kernel capget/capset only for capability-removal probes. No privilege mocks.

The build context was `/tmp/phase19-a9-build`, mode 0700, containing **only Dockerfile**, copied
from the reviewed dedicated definition. No COPY/ADD, secret argument, SSH forwarding or secret
mount exists. No checkout, home, .git, .env, PKI, operational artifact or state entered context.
Synthetic fixture generation occurs only after image construction, in disposable tmpfs.

## 5. Controlled build authorization and Docker readiness

Initial sandbox socket access returned permission denied. The prescribed execution-safety
escalation then confirmed Docker Engine **29.8.2**, OS linux, reported architecture x86_64
(normalized amd64), context **default**, endpoint `unix:///var/run/docker.sock`, TLS validation
not disabled. Context was reviewed and never changed. Docker settings were untouched.
The proposed test tag was absent before building; both production tags matched the required ID.

Only the explicitly authorized official Ubuntu base pull and signed Ubuntu package downloads
used external network. No Azure/provider/registry authentication/push/unrelated image pull or
host package installation occurred. Normal build cache was used. There was no prune or image
removal. The initial incomplete-image build and final corrected build used only our new test
tag; superseded build layers remain normal local build cache, with no temporary test containers
left. No unrelated image was modified or explored.

## 6. Base image and package provenance

Base reference, resolved by `docker pull --platform linux/amd64 ubuntu:24.04` and then pinned:

```text
ubuntu:24.04@sha256:562111b88caa79c71391c0c4d3c2114a7d5c35915c20561fd893cb1e07929e6b
```

Dockerfile SHA-256:
`5c1d286eb7d6b05bb9bf592dbf6c0ea7b6eac23ed217c919316a8acced9c270c`.
The official image's shipped apt sources were retained: `http://archive.ubuntu.com/ubuntu/`
with noble/noble-updates/noble-backports and `http://security.ubuntu.com/ubuntu/` with
noble-security, components main/universe/restricted/multiverse, both authenticated through
`Signed-By: /usr/share/keyrings/ubuntu-archive-keyring.gpg`. Default apt signature verification
remained enabled; builds exited zero without unsigned-repository overrides. The package
transport uses Ubuntu's shipped HTTP endpoints and signed metadata/content hashes; this is
repository-signature authentication, not a claim that apt transport was HTTPS. No TLS checks
were bypassed. The complete installed package manifest is appendix A, including base packages.

| Tool | Observed version | Ubuntu package |
|---|---|---|
| `/usr/bin/python3` | 3.12.3, stdlib tomllib | python3 3.12.3-0ubuntu2.1; python3.12 3.12.3-1ubuntu0.17 |
| GPG | 2.4.4 | 2.4.4-2ubuntu17.6 |
| GPGConf | 2.4.4 | 2.4.4-2ubuntu17.6 |
| OpenSSL | 3.0.13 | 3.0.13-0ubuntu3.16 |
| passwd/useradd/groupadd | package manifest | 1:4.13+dfsg1-4ubuntu3.2 |

The base is digest-pinned and installed versions recorded. Package versions/snapshots are not
fully pinned: this is a repeatable recipe, **not guaranteed byte-identical reconstruction**
from mutable repositories. Future builds require fresh provenance and review of their new ID.

## 7. Final testing image and build evidence

```text
TAG: polymind:phase19-maintenance-test
IMAGE_ID: sha256:26853b3442518a1e90a41d6382c58737ebb1cbef2bbcc2e9eb96ccb6e1f531fd
OS_ARCH: linux/amd64
SIZE_BYTES: 179167522
SIZE_MiB: 170.867
FINAL_BUILD_EXIT: 0
FINAL_BUILD_SECONDS: 14.979
```

The first build (17.173 seconds) used python3-minimal; an isolated network-none compatibility
probe failed `import tomllib`. Ubuntu's minimal interpreter lacks that stdlib module. The
dedicated recipe was corrected to `python3` and our newly created tag rebuilt with normal
cache. Both build invocations total 32.152 seconds, excluding separately unmeasured pull time.
The final build log records successful package installation and image export. No production
build was performed. Exact final build command:

```bash
docker build --platform linux/amd64 --progress plain \
  -t polymind:phase19-maintenance-test /tmp/phase19-a9-build
```

For future recipe reconstruction, first reconcile any existing test tag, create a fresh narrow
context with only the reviewed Dockerfile, and build to an explained test tag. Never use the
checkout as context. Example, after that tag review:

```bash
A9_BUILD_CONTEXT="$(mktemp -d /tmp/polymind-a9-build.XXXXXXXX)"
cp maintenance/phase19/Dockerfile.maintenance-test "$A9_BUILD_CONTEXT/Dockerfile"
docker build --platform linux/amd64 --progress plain \
  -t polymind:phase19-maintenance-test "$A9_BUILD_CONTEXT"
```

Retain the approved image locally; no push/retag of production or automatic deletion is part
of reproduction. The host harness deliberately selects by immutable image ID and never pulls.

## 8. Container isolation and capability policy

The [host launcher](../../../maintenance/phase19/run_privilege_verification.py) creates one
named/labeled container, inspects its complete relevant policy before start and executes by
exact image ID. Two explicit reviewed sources are sent as a bounded tar over stdin, decoded
without arbitrary extraction, symlinks or paths. There are **no host bind/volume mounts**.
Receiver/harness public source is temporarily readable under `/run/reviewed`; the operational
receiver copy is separately installed root:root 0600 under protected `/opt` ancestors.

Policy verified from actual Docker inspection: network none; privileged false; read-only root;
no-new-privileges; private PID/default and explicitly private IPC namespaces; no socket/devices;
512 MiB RAM, 512 MiB memory-plus-swap (no extra swap), one CPU, 64 PIDs, log driver none,
600-second host execution deadline. Each receiver PTY has a 90-second deadline and subprocess
operations have additional bounds. Only loopback exists inside the container.

Writable tmpfs mounts, all nosuid/nodev/noexec and container-local:

| Path | Limit | Initial custody |
|---|---|---|
| /etc/polymind | 4 MiB | 0:10001, 0710 |
| /opt/polymind/maintenance | 4 MiB | 0:0, 0700 |
| /run | 64 MiB | 0:0, 0755 |
| /tmp | 32 MiB | 0:0, 1777 |

Total explicitly writable tmpfs capacity is 104 MiB. Secrets/CA database/GPG homes/staging exist
only there. tmpfs is not a secure-erasure guarantee. Container removal discards its state.

Drop ALL; add exactly five capabilities, observed effective/permitted mask `0xCB` at root:

| Capability | Required operation | Actual removal probe |
|---|---|---|
| CHOWN | fchown to app identity and fixture custody setup | chown denied EPERM (1) |
| DAC_OVERRIDE | root reads private staging/app files | private read denied EACCES (13) |
| FOWNER | fchmod after ownership transfer, protected inode operations | non-owned chmod denied EPERM (1) |
| SETGID | clear supplementary groups/change primary GID | setgid denied EPERM (1) |
| SETUID | genuinely change UID | setuid denied EPERM (1) |

Probes really remove one bit from effective/permitted capability sets through capset in a
forked child; no syscall is patched. No SYS_ADMIN, ALL grant or privileged execution.
Non-root processes have empty supplementary groups and zero effective/permitted/inheritable/
ambient capabilities. No-new-privileges remains 1. Every access worker rechecks real/saved/
effective/filesystem UID/GID and rejects inherited credential descriptors.

## 9. Genuine root receiver and approval custody

The installed receiver hash was checked before execution and again after completion. It was
root:root 0600, single-link regular, under root-owned non-writable ancestors, maintenance 0700.
Successful actual commands were `/usr/bin/python3 -I <installed receiver> install|verify ...`,
with real effective UID/GID 0:0. The wrapper's root process reported all four UID/GID slots 0,
empty supplementary groups, isolated Python and no-new-privileges. Root custody validation was
not bypassed. Approval files were root:root 0600 beneath root:root 0700. Wrong receiver owner,
writable receiver ancestor, descriptor owner/mode and unsafe destinations were rejected.

`/etc/polymind` and `secrets` were actual root:10001 0710. Root created/reset only container-local
synthetic cases; app could traverse but not create/unlink/replace entries. Non-root users could
neither modify receiver nor read/write/replace root-controlled approvals. The readable public
source copy was used for non-root CLI invocation rejection so Python could load the code and
reach the receiver's own root check; failures were the receiver's sanitized FAIL, not an
inaccessible-script artifact. Production installed-copy write denial was tested separately.

## 10. Streamlit installation

A renewed synthetic native TOML used the fixed approved callback/client/tenant/scope/exposed
access token contract and independent random 64-character URL-safe cookie. GPG encryption
and ciphertext creation occurred as staging UID/GID 10003; root approved exact sizes/hashes in
an independently created synthetic descriptor/reference. A controlled real PTY delivered
a random synthetic passphrase only after verifying ECHO disabled; neither phrase nor plaintext
was printed. Actual CLI installation and `verify streamlit` passed.

`/etc/polymind/secrets/streamlit.toml`: regular, 10001:10001, 0600, one link, complete byte equality
with the synthetic input, hence exact cookie preservation. No pending marker or GPG runtime
leftover. No actual encrypted OIDC artifact or original cookie was accessed. Three focused
CLI negatives separately exercise original-mode size rejection. A direct unchanged-receiver
subprocess probe also accepts exactly 474/516 and rejects 473/475 ciphertext or 515/517 plaintext
sizes, so CLI rejection cannot mask an unrelated later input mismatch. Historical positive
schema-boundary tests remain unchanged. The original artifact itself was never tested/read.

## 11. TLS-pair installation

Generated a synthetic CA, RSA 2048 server key/certificate and signed current CRL using OpenSSL
inside private container tmpfs. A single synthetic encrypted JSON envelope contained only
certificate/private_key. Descriptor bound public CA/CRL, leaf DER fingerprint and exact envelope
sizes/hashes. Actual `install tls-pair` and `verify tls-pair` passed all unchanged receiver
OpenSSL checks: CA chain, SAN DNS:polymind.test, serverAuth EKU, current validity/revocation,
leaf fingerprint and certificate/private-key correspondence.

Both fixed destinations `/etc/polymind/secrets/tls.crt` and `tls.key` were regular,
10001:10001, 0600, one link and byte-identical internally. No unresolved marker. The receiver
still publishes **key then certificate, not an atomic pair**. Services must remain stopped
and automatic startup disabled until explicit verification and separate startup authorization.
No production startup or browser revocation behavior changed.

## 12. Provider installation and execution-material boundary

An exclusively synthetic bounded printable provider secret with no inner whitespace was
encrypted as UID 10003 and installed/verified through actual root CLI. Fixed `provider` file:
10001:10001, 0600, one link, regular, exact internal equality, no marker. This establishes only
local structure/custody; no provider request, entitlement/validity/operational approval.
Unknown execution-authority installation remained rejected by actual CLI. Execution installer
is DESIGN_ONLY; no signer/trust/permission/enrollment/authority artifact was generated.

## 13. Actual UID/GID transition evidence

The receiver's real os.fchown changed each new inode to 10001:10001, followed by actual chmod,
fsync/link/unlink and single-link final metadata checks. Installation/verification use actual
CLI; the extra original-size schema check executes the
unchanged descriptor function in an isolated root subprocess. There were no altered constants,
mocked identities/chown/fstat, host UID substitution, fake
PermissionError or arbitrary operational root. Staging ciphertext ownership was 10003:10003
before root read and remained so; installed file ownership differed genuinely from both
root and staging. All four app reads checked actual content hashes internally.

| Process | Real/effective/saved/fs UID and GID | Supplementary | Effective/permitted/inh/ambient caps |
|---|---|---|---|
| Custodian | 0 / 0 / 0 / 0 | empty | CB / CB / 0 / 0 |
| Application | 10001 / 10001 / 10001 / 10001 | empty | 0 / 0 / 0 / 0 |
| Unrelated | 10002 / 10002 / 10002 / 10002 | empty | 0 / 0 / 0 / 0 |
| Staging | 10003 / 10003 / 10003 / 10003 | empty | 0 / 0 / 0 / 0 |

## 14. Authorized application-user access

Actual UID 10001 open/read succeeded for all four installed files with exact integrity, and
actual chdir traversed both protected destination parents. Real create/unlink/os.replace
attempts failed with EACCES. Replacement probes use a harmless source in an app-writable
subdirectory on the **same tmpfs filesystem**, avoiding EXDEV masquerading as permission denial.
All three approval descriptors and root receiver resisted application modification. Final
receiver verification after access probes reconfirmed unchanged content/metadata for every type.

Application-owned 0600 files are writable by their owner. This suite demonstrates protected
**directory entry** custody and access separation, not application-owner immutability. The
unchanged production read-only Docker bind mounts are a separate protection not established
by synthetic host-style maintenance access tests.

## 15. Unrelated-user denial

UID 10002, GID10002, no app group or effective capabilities, received actual EACCES (13) on
all four reads and writes, both protected directory traversal attempts, entry creation/unlink/
replacement and all approvals. Root receiver modification and CLI install were rejected.
PermissionError came from actual kernel operations, not os.access or injected failures.
Workers had no inherited open credential fd. Every denied operation's errno is in appendix B.

## 16. Staging-user separation

UID 10003 genuinely ran GPG and created all three source ciphertexts. Staging was 0700,
ciphertext files 0600/10003:10003/regular/single-link; actual staging-user reads succeeded.
Wrong declared UID and actual owner/mode variants rejected. Staging could not traverse protected
app directories, read installed credentials, alter approvals/receiver, create destination
entries or run an authorized install. Sender, root custodian, app and unrelated roles remain
separate; sender ciphertext custody conveys no installation authority.

## 17. Supplementary security-negative coverage

Twenty focused real CLI negatives cover receiver owner/ancestor, descriptor owner/mode,
wrong staging declaration/owner/mode, destination owner/group, group/world-write, base group,
existing file/symlink/marker, arbitrary destination option, unsupported execution type and
original-artifact size gates. Fresh synthetic destination state isolates each case; protected
receiver/source modes are restored in finally. Sentinel bytes, existing destinations,
symlinks and unresolved markers remain intact after rejection. All supported installs then
run against clean synthetic state. Additional actual user-operation cases cover required
read/traverse/write/replace/unlink/descriptor/non-root controls. See exact 125-case appendix.
These deliberately supplement rather than duplicate the prior 91 synthetic cases.

## 18. Exact test commands, outcomes and limitations

Final successful command (exit 0):

```bash
python3 maintenance/phase19/run_privilege_verification.py \
  --image sha256:26853b3442518a1e90a41d6382c58737ebb1cbef2bbcc2e9eb96ccb6e1f531fd \
  --output /tmp/phase19-a9-final.json
```

**125 passed, 0 failures, 0 errors, 0 skips, 0 warnings; container 5.985 s, host 6.597 s.**
Standalone assertions/case accounting are independent of pytest. Full regression NOT_RERUN:
receiver, previous tests, runtime, dependencies, production Dockerfile/Compose/workflows remain
unchanged. Historical 3509/163-warning/1136.65-second evidence is retained without aggregation.

Development attempts are not hidden or counted as successful final checks:

| Attempt | Result | Diagnosis/correction |
|---|---|---|
| Initial image compatibility probe | exit1, missing tomllib | python3-minimal replaced by full Ubuntu python3 |
| attempt1 | 34/117 pass, 83 fail, 3.266 s | restrictive umask left public test-source directory0700; bootstrap now explicitly chmod0755; production receiver stayed0600 |
| attempt2 | 113/117 pass, 4 fail, 5.715 s | os.replace source on separate /tmp tmpfs raised EXDEV; use same-filesystem synthetic source to establish genuine EACCES |
| attempt3 | 124/124 pass, 6.470 s | prior 117 plus 5 capability-removal and 2 directory-custody checks |
| final | 125/125 pass, 5.985 s | additional direct original-size schema boundary check from separate review |

Initial lint found five lambda-assignment style findings in the new harness; these were
corrected before successful validation. No receiver change or suppressed failure.
Sanitized attempt records and build logs remain in task-local `/tmp/phase19-a9-*`; no synthetic
plaintext or key material leaves the containers. Exact final non-secret evidence SHA-256:
`44c0784d01987559ff32a0e69de0293ea6c563222c95d69d812cb3e4d571ff4d`.
Appendices retain the durable source/package/case evidence; /tmp is temporary, not required
for future reproduction. The launcher emits a fresh JSON evidence file on each invocation.

Additional executed commands, all exit0:

```bash
ruff check --isolated --select E4,E7,E9,F,I \
  maintenance/phase19/privilege_verification.py maintenance/phase19/run_privilege_verification.py
ruff format --isolated --check \
  maintenance/phase19/privilege_verification.py maintenance/phase19/run_privilege_verification.py
PYTHONPYCACHEPREFIX=/tmp/phase19-a9-bytecode python3 -m compileall -q maintenance/phase19
git diff --check
```

The final temporary review checker also compiles embedded Python, parses all added Bash
blocks without executing them, validates local Markdown links, exact scope and hashes, scans
candidate source/docs for credential payloads and checks untracked-file whitespace. No shell
harness exists; shell checks apply to documented Bash commands. No production build or ordinary
pytest/Compose service run was necessary. Optional future dedicated Docker CI should remain
explicit, synthetic and separate from ordinary test discovery; no CI configuration changed.

## 19. Existing receiver/candidate and production-exclusion preservation

Receiver before/after SHA-256 remains
`e893cb6ac209aca7864d1c9ffab13c6c0f57617d75dee2d4bf21384df061ce97`.
The three existing test files, preceding prompt/report and .dockerignore remain byte-identical.
The four documentation updates are limited to new local A9 evidence and explicit reproduction;
no historical test result was rewritten. Existing tracked historical records are unmodified.

`.dockerignore` already excludes `maintenance/`, `docs/` and `tests/`, without reinclusion of
new files. Static context-policy inspection covers all new paths; no production build/context
transfer was used to prove exclusion. Neither harness filename matches ordinary pytest test
naming; no conftest/config/discovery/CI change. Runtime secrets/identity/provider/execution/
financial semantics, interfaces, startup and deployment configuration remain unchanged.

Final new source identities:

```text
Dockerfile.maintenance-test 5c1d286eb7d6b05bb9bf592dbf6c0ea7b6eac23ed217c919316a8acced9c270c
privilege_verification.py cfd1ac4403851760e71c7b356ec1eadf293ce0a5730facb1fd12c2d5360de7a1
run_privilege_verification.py 1ed3f9dfa9a6894f7cbe8fc4a30e846023e98c7342ab09cae6e20c3845727d00
```

## 20. Production image/resource preservation

Before build, before/after each harness run and at final inspection, both
`polymind:phase19-reviewed` and `polymind:phase19-candidate-7bf82dc` resolve to
`sha256:9f386acf8bddcb5d01bb028151caae24b5df604f8a56c00b7b39c7e0f8298c02`.
No production container was started, image rebuilt/retagged/replaced, registry push or unrelated
image investigation occurred. Final maintenance tag retains its reviewed ID and 179167522-byte
size. `docker ps -a --filter label=polymind.test=phase19-a9` returned no containers. Only each
launcher-created container ID was force-removed; no volumes/networks/prunes/global deletions.
The context remains default; no host package/configuration/security changes.

## 21. Residual operational limitations and next activity

This proves Linux privilege semantics in a disposable Ubuntu 24.04 maintenance container with
tmpfs, not the actual Azure VM's filesystem durability, host dependencies, sudo authority,
interpreter/executable trust, independent approval provenance or installation readiness.
Real Windows SCP/SSH, independently trusted VM host key, remote maintenance privilege,
operational artifacts/provider configuration, enrollment and independent execution authority
remain pending. Actual original OIDC, production cookie, PKI/CRL and provider credential were
not inspected. No operational preparation is implied by synthetic generation.

TLS pair publication is not atomic as a set; services-stopped and explicit verification are
still procedural prerequisites. SIGKILL/power loss, secure erasure, compromised trusted root/
workstation, application-owner writes and browser revocation remain documented limits.
No execution material installer exists. Local identity bootstrap is already complete and must
not be repeated just to use this report. Recommend operator review of this coherent engineering
checkpoint and outstanding Gate A inputs, including provider/source/privacy/finance/quota/
execution approvals and transport/host/maintenance planning. Any later infrastructure or
credential activity needs its separately bounded authorization. STOP here; no next phase.

## 22. A9 verdict and supplementary gates

| Original A9 closure condition | Verdict | Evidence |
|---|---|---|
| REAL_ROOT_CUSTODY | PASS | root-installed exact-hash 0600 receiver and root descriptors; actual CLI |
| REAL_UID_GID_10001_TRANSITION | PASS | all four installed inodes 10001:10001 |
| APPLICATION_USER_ACTUAL_READ | PASS | actual open/read all four with internal integrity |
| UNRELATED_USER_ACTUAL_READ_DENIAL | PASS | UID 10002 EACCES all four |
| STAGING_USER_ISOLATION | PASS | actual UID 10003 ciphertext creation/reads; app/approval denial |
| PROTECTED_DIRECTORY_ENFORCEMENT | PASS | custody, traversal, create/unlink/same-filesystem replace |
| REAL_PRIVILEGE_NEGATIVE_TESTS | PASS | kernel metadata/capability/user operations and actual CLI |

**Previous A9 PARTIAL → current A9 PASS**, with synthetic engineering boundaries preserved.

| Gate | Result | Evidence |
|---|---|---|
| S1 | PASS | exact HEAD/branch, eleven before hashes and scoped updates |
| S2 | PASS | dedicated Ubuntu 24.04 image final build exit0 |
| S3 | PASS | pinned official base, signed official repositories, manifest |
| S4 | PASS | inspected network none; loopback only |
| S5 | PASS | both production tag IDs unchanged |
| S6 | PASS | exact receiver SHA unchanged |
| S7 | PASS | real root protected CLI and isolated Python |
| S8 | PASS | actual 10001:10001 all four files |
| S9 | PASS | app actual reads |
| S10 | PASS | unrelated actual EACCES |
| S11 | PASS | sender custody and denied app/approval access |
| S12 | PASS | real filesystem/privilege negatives |
| S13 | PASS | all three supported installation/verification paths |
| S14 | PASS | explicit immutable-ID launcher, source hashes, build/package record |
| S15 | PASS | no operational secret/infrastructure access |
| S16 | PASS | current docs reconciled, preceding historical record preserved |
| S17 | PASS | separate final review below |

## 23. Implementation self-review and separate pre-commit review

Implementation review traced the complete new Dockerfile/host launcher/container harness,
real privilege-drop chain, receiver CLI usage, PTY no-echo, directory/reset isolation,
source/descriptor custody, fd closure, capability loss, subprocess/host timeouts, sanitized
failures and scoped cleanup. It found two harness-only issues during real execution (public
source mode and cross-filesystem replace) and the minimal-Python compatibility gap; all were
fixed without altering receiver/production contracts. The corrected 124 cases passed; the separate review then added the direct original-size
positive/adjacent-boundary probe and the final 125 cases passed.

A **separate post-test pre-commit review PASS** re-read the complete tracked diff and every
new file, checked exact 16-file scope, receiver/test/historical preservation, real identities/
capabilities/no mocked outcomes, disabled network, no host credential mounts, narrow non-secret
build context, production image/tag preservation and scoped container cleanup. No material
receiver defect, secret/key/JWT/cookie payload, operational .env/path/candidate, stale TODO,
debug print, hidden dependency, generated credential artifact, unrelated refactor/API change
or workflow change was found. JSON case result prints are deliberate sanitized evidence,
not debug output. Key generation is executable synthetic fixture logic, never an embedded key.

The final static review passed 161 local Markdown links, 5 added Bash blocks and 3 embedded
Python programs, whitespace including untracked files, exact baseline/candidate hashes and
empty Git index. No stage,
commit, push, CI trigger or remote mutation occurred. Ordinary production read-only mounts
and TLS partial-pair limits are explicitly distinguished from this evidence. A9 PASS does
not change operational Gate A or promote synthetic testing to Azure acceptance.

## 24. Exact combined changed-file and proposed staging inventory

Eleven preceding candidates plus five supplementary files = **16 paths**. Existing four
current-document updates reconcile A9; no other preceding candidate changed during this task.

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
maintenance/phase19/Dockerfile.maintenance-test
maintenance/phase19/privilege_verification.py
maintenance/phase19/run_privilege_verification.py
docs/codex/prompts/phase_19b_secure_credential_transfer_a9_privilege_verification.md
docs/codex/reports/phase_19b_secure_credential_transfer_a9_privilege_verification.md
```

Current docs: README/plan/VM guide replace the unresolved local privilege finding with this
report; secure transfer guide adds explicit synthetic reproduction and residual boundaries.
The preceding prompt/report retain historical findings. New Dockerfile/host launcher/container
harness are non-production testing materials; new prompt/report preserve this task and evidence.
Git status shows four tracked modified files and twelve untracked candidate files. Tracked
`git diff --stat` alone omits those untracked sources/documents; exact inventory above is the
complete proposed checkpoint. No staged files.

## 25. Final status contract

```text
TASK_TYPE: SUPPLEMENTARY_A9_PRIVILEGE_VERIFICATION

REVIEWED_BASELINE_COMMIT: fd5cffd2539ddf5b14ab38e7f51fe55a16283423
COMMITTED_BASELINE_VERIFIED: PASS_MASTER_HEAD_AND_LOCAL_TRACKED_BLOBS
EXISTING_ELEVEN_CANDIDATES_RECONCILED: PASS_7_IDENTICAL_4_CURRENT_DOC_UPDATES
EXISTING_RECEIVER_SHA256_VERIFIED: e893cb6ac209aca7864d1c9ffab13c6c0f57617d75dee2d4bf21384df061ce97

DOCKER_ENGINE_AVAILABILITY: AVAILABLE_29.8.2_DEFAULT_LOCAL_UNIX_CONTEXT
DEDICATED_MAINTENANCE_IMAGE_BUILD: PASS
MAINTENANCE_IMAGE_TAG: polymind:phase19-maintenance-test
MAINTENANCE_IMAGE_ID: sha256:26853b3442518a1e90a41d6382c58737ebb1cbef2bbcc2e9eb96ccb6e1f531fd
MAINTENANCE_IMAGE_SIZE: 179167522_BYTES_170.867_MiB
MAINTENANCE_IMAGE_ARCHITECTURE: amd64

BASE_OS: UBUNTU_24.04
BASE_IMAGE_DIGEST: sha256:562111b88caa79c71391c0c4d3c2114a7d5c35915c20561fd893cb1e07929e6b
PYTHON_VERSION: 3.12.3
GPG_VERSION: 2.4.4
GPGCONF_VERSION: 2.4.4
OPENSSL_VERSION: 3.0.13_UBUNTU_PACKAGE_3.0.13-0ubuntu3.16

OFFICIAL_PACKAGE_SOURCE_VERIFICATION: PASS_OFFICIAL_UBUNTU_ARCHIVE_KEYRING_AND_APT_SIGNATURES
IMAGE_BUILD_NETWORK_SCOPE: OFFICIAL_UBUNTU_IMAGE_AND_OFFICIAL_SIGNED_UBUNTU_PACKAGES_ONLY
TEST_EXECUTION_NETWORK_DISABLED: PASS_DOCKER_NETWORK_NONE_AND_LOOPBACK_ONLY
TEST_CONTAINER_PRIVILEGED_MODE: NO
DOCKER_SOCKET_MOUNTED: NO
OPERATIONAL_HOST_DIRECTORIES_MOUNTED: NO
MINIMAL_CAPABILITY_POLICY: DROP_ALL_ADD_CHOWN_DAC_OVERRIDE_FOWNER_SETGID_SETUID_5_REAL_REMOVAL_PROBES_PASS

PRODUCTION_IMAGE_IDENTITY_PRESERVED: PASS_sha256:9f386acf8bddcb5d01bb028151caae24b5df604f8a56c00b7b39c7e0f8298c02
PRODUCTION_IMAGE_TAGS_PRESERVED: PASS_BOTH_SPECIFIED_TAGS
PRODUCTION_IMAGE_REBUILT: NO

REAL_ROOT_RECEIVER_INVOCATION: PASS_UID_GID_0_ISOLATED_PYTHON_CLI
REAL_ROOT_CUSTODY_VERIFICATION: PASS
REAL_APPROVAL_DESCRIPTOR_CUSTODY: PASS_ROOT_0600_UNDER_ROOT_0700
REAL_STAGING_USER_CUSTODY: PASS_UID_GID_10003_0700_DIRECTORY_0600_CIPHERTEXT
REAL_UID_GID_TRANSITION: PASS_10001_10001_ALL_FOUR_DESTINATIONS

STREAMLIT_REAL_PRIVILEGE_INSTALLATION: PASS_SYNTHETIC
TLS_PAIR_REAL_PRIVILEGE_INSTALLATION: PASS_SYNTHETIC
PROVIDER_REAL_PRIVILEGE_INSTALLATION: PASS_SYNTHETIC_LOCAL_ONLY

APPLICATION_UID_10001_READ_ACCESS: PASS_ALL_FOUR_ACTUAL_READS
APPLICATION_USER_PROTECTED_PARENT_TRAVERSAL: PASS
APPLICATION_USER_DESTINATION_REPLACEMENT_DENIAL: PASS_EACCES_UNLINK_AND_SAME_FILESYSTEM_REPLACE

UNRELATED_USER_READ_DENIAL: PASS_ALL_FOUR_EACCES
UNRELATED_USER_DIRECTORY_TRAVERSAL_DENIAL: PASS_EACCES
UNRELATED_USER_WRITE_DENIAL: PASS_EACCES
UNRELATED_USER_INSTALLATION_DENIAL: PASS

STAGING_USER_ISOLATION: PASS
UNAUTHORIZED_APPROVAL_MODIFICATION_DENIAL: PASS_ALL_THREE_NONROOT_IDENTITIES
NON_ROOT_RECEIVER_INVOCATION_DENIAL: PASS_ALL_THREE_NONROOT_IDENTITIES
REAL_FILESYSTEM_NEGATIVE_TESTS: PASS

SUPPLEMENTARY_PRIVILEGE_TESTS_TOTAL: 125
SUPPLEMENTARY_PRIVILEGE_TESTS_PASSED: 125
SUPPLEMENTARY_PRIVILEGE_TEST_FAILURES: 0
SUPPLEMENTARY_PRIVILEGE_TEST_ERRORS: 0
SUPPLEMENTARY_PRIVILEGE_TEST_SKIPS: 0
SUPPLEMENTARY_TEST_DURATION: 5.985_SECONDS_CONTAINER_6.597_SECONDS_HOST

ORIGINAL_RECEIVER_CHANGED: NO
EXISTING_TEST_IMPLEMENTATION_CHANGED: NO
PRODUCTION_RUNTIME_CODE_CHANGED: NO
PRODUCTION_DEPENDENCIES_CHANGED: NO
PRODUCTION_DOCKERFILE_CHANGED: NO
PRODUCTION_COMPOSE_CHANGED: NO
WORKFLOW_CHANGED: NO

HISTORICAL_FULL_REGRESSION: PASS_3509
FULL_REGRESSION_RERUN: NO_NOT_REQUIRED_UNCHANGED_EXECUTABLE_TESTS_RUNTIME_DEPENDENCIES
SUPPLEMENTARY_LINT_FORMAT_COMPILATION: PASS
HISTORICAL_RECORD_PRESERVATION: PASS
DOCUMENTATION_VERIFICATION: PASS
PRE_COMMIT_REVIEW: PASS

PREVIOUS_A9_STATUS: PARTIAL
CURRENT_A9_STATUS: PASS

SECURE_TRANSFER_MECHANISM_ENGINEERING_READINESS: PASS_WITH_DOCUMENTED_OPERATIONAL_LIMITS
SECURE_TRANSFER_OPERATIONAL_ACCEPTANCE: PENDING

NATIVE_WINDOWS_SCP_SSH_OPERATIONAL_VERIFICATION: PENDING
INDEPENDENT_AZURE_VM_HOST_KEY_VERIFICATION: PENDING
ACTUAL_REMOTE_MAINTENANCE_PRIVILEGES: PENDING

PROVIDER_OPERATIONAL_CONFIGURATION: PENDING
EXECUTION_MATERIAL_INSTALLER: DESIGN_ONLY
INDEPENDENT_OPERATIONAL_EXECUTION_AUTHORITY: PENDING

ACTUAL_CREDENTIAL_TRANSFER: NOT_PERFORMED
OPERATIONAL_CREDENTIALS_ACCESSED: NO
OPERATIONAL_CANDIDATE_ACCESSED: NO

LOCAL_IDENTITY_BOOTSTRAP: COMPLETE
PRODUCTION_ENROLLMENT: NOT_PERFORMED
EXECUTION_AUTHORIZED: NO

AZURE_VM_ACTIVATED: NO
REAL_SSH_CONNECTIONS: 0
REAL_CREDENTIAL_TRANSFERS: 0
REAL_PROVIDER_REQUESTS: 0
REAL_INFERENCE_CALLS: 0

CHANGED_FILE_INVENTORY: 16_EXACT_PATHS_IN_REPORT_SECTION_24
DEDICATED_TEST_IMAGE_RETAINED_LOCALLY: YES

GIT_STAGED: NO
GIT_COMMITTED: NO
GIT_PUSHED: NO

PHASE19A_STATUS: COMPLETE
PHASE19B_STATUS: ACTIVE
PHASE19C_STATUS: NOT_STARTED

GATE_A_OPERATIONAL_CLOSURE: BLOCKED
```

## 26. Proposed checkpoint and handoff

After operator review, one coherent proposed commit combines the preceding receiver/91 tests,
maintenance image/harness, A9 evidence and current operational docs, using exactly section 24:

```text
feat: prepare and verify Phase 19B secure credential transfer mechanism
```

This task did not execute staging, commit or push. Recommended next 19B activity is review of
this engineering checkpoint and unresolved Gate A/operational planning inputs, without assuming
new Azure/credential/SSH/enrollment/provider/execution authorization. Test image stays local.

## Appendix A — Installed package manifest

Captured during the final image build with `dpkg-query -W`, then read inside the network-disabled
final container. Includes inherited base packages and installed dependencies; it is a record,
not version-pinning or a package-snapshot guarantee.

```text
apt	2.8.4ubuntu0.1
base-files	13ubuntu10.5
base-passwd	3.6.3build1
bash	5.2.21-2ubuntu4
bsdutils	1:2.39.3-9ubuntu6.6
coreutils	9.4-3ubuntu6.3
dash	0.5.12-6ubuntu5
debconf	1.5.86ubuntu1
debianutils	5.17build1
diffutils	1:3.10-1ubuntu0.1
dpkg	1.22.6ubuntu6.6
e2fsprogs	1.47.0-2.4~exp1ubuntu4.1
findutils	4.9.0-5build1
gcc-14-base:amd64	14.2.0-4ubuntu2~24.04.1
gpg	2.4.4-2ubuntu17.6
gpg-agent	2.4.4-2ubuntu17.6
gpgconf	2.4.4-2ubuntu17.6
gpgv	2.4.4-2ubuntu17.6
grep	3.11-4build1
gzip	1.12-1ubuntu3.2
hostname	3.23+nmu2ubuntu2
init-system-helpers	1.66ubuntu1
libacl1:amd64	2.3.2-1build1.1
libapt-pkg6.0t64:amd64	2.8.4ubuntu0.1
libassuan0:amd64	2.5.6-1build1
libattr1:amd64	1:2.5.2-1ubuntu0.1
libaudit-common	1:3.1.2-2.1ubuntu0.1
libaudit1:amd64	1:3.1.2-2.1ubuntu0.1
libblkid1:amd64	2.39.3-9ubuntu6.6
libbz2-1.0:amd64	1.0.8-5.1ubuntu0.1
libc-bin	2.39-0ubuntu8.9
libc6:amd64	2.39-0ubuntu8.9
libcap-ng0:amd64	0.8.4-2build2
libcap2:amd64	1:2.66-5ubuntu2.4
libcom-err2:amd64	1.47.0-2.4~exp1ubuntu4.1
libcrypt1:amd64	1:4.4.36-4build1
libdb5.3t64:amd64	5.3.28+dfsg2-7
libdebconfclient0:amd64	0.271ubuntu3
libexpat1:amd64	2.6.1-2ubuntu0.7
libext2fs2t64:amd64	1.47.0-2.4~exp1ubuntu4.1
libffi8:amd64	3.4.6-1build1
libgcc-s1:amd64	14.2.0-4ubuntu2~24.04.1
libgcrypt20:amd64	1.10.3-2ubuntu0.2
libgmp10:amd64	2:6.3.0+dfsg-2ubuntu6.1
libgnutls30t64:amd64	3.8.3-1.1ubuntu3.6
libgpg-error0:amd64	1.47-3build2.1
libhogweed6t64:amd64	3.9.1-2.2build1.1
libidn2-0:amd64	2.3.7-2build1.1
liblz4-1:amd64	1.9.4-1build1.1
liblzma5:amd64	5.6.1+really5.4.5-1ubuntu0.4
libmd0:amd64	1.1.0-2build1.1
libmount1:amd64	2.39.3-9ubuntu6.6
libncursesw6:amd64	6.4+20240113-1ubuntu2.2
libnettle8t64:amd64	3.9.1-2.2build1.1
libnpth0t64:amd64	1.6-3.1build1
libp11-kit0:amd64	0.25.3-4ubuntu2.2
libpam-modules:amd64	1.5.3-5ubuntu5.7
libpam-modules-bin	1.5.3-5ubuntu5.7
libpam-runtime	1.5.3-5ubuntu5.7
libpam0g:amd64	1.5.3-5ubuntu5.7
libpcre2-8-0:amd64	10.42-4ubuntu2.2
libproc2-0:amd64	2:4.0.4-4ubuntu3.3
libpython3-stdlib:amd64	3.12.3-0ubuntu2.1
libpython3.12-minimal:amd64	3.12.3-1ubuntu0.17
libpython3.12-stdlib:amd64	3.12.3-1ubuntu0.17
libreadline8t64:amd64	8.2-4build1
libseccomp2:amd64	2.5.5-1ubuntu3.1
libselinux1:amd64	3.5-2ubuntu2.1
libsemanage-common	3.5-1build5
libsemanage2:amd64	3.5-1build5
libsepol2:amd64	3.5-2build1
libsmartcols1:amd64	2.39.3-9ubuntu6.6
libsqlite3-0:amd64	3.45.1-1ubuntu2.11
libss2:amd64	1.47.0-2.4~exp1ubuntu4.1
libssl3t64:amd64	3.0.13-0ubuntu3.16
libstdc++6:amd64	14.2.0-4ubuntu2~24.04.1
libsystemd0:amd64	255.4-1ubuntu8.18
libtasn1-6:amd64	4.19.0-3ubuntu0.24.04.2
libtinfo6:amd64	6.4+20240113-1ubuntu2.2
libudev1:amd64	255.4-1ubuntu8.18
libunistring5:amd64	1.1-2build1.1
libuuid1:amd64	2.39.3-9ubuntu6.6
libxxhash0:amd64	0.8.2-2build1
libzstd1:amd64	1.5.5+dfsg2-2build1.1
login	1:4.13+dfsg1-4ubuntu3.2
logsave	1.47.0-2.4~exp1ubuntu4.1
mawk	1.3.4.20240123-1build1
media-types	10.1.0
mount	2.39.3-9ubuntu6.6
ncurses-base	6.4+20240113-1ubuntu2.2
ncurses-bin	6.4+20240113-1ubuntu2.2
netbase	6.4
openssl	3.0.13-0ubuntu3.16
passwd	1:4.13+dfsg1-4ubuntu3.2
perl-base	5.38.2-3.2ubuntu0.7
pinentry-curses	1.2.1-3ubuntu5
procps	2:4.0.4-4ubuntu3.3
python3	3.12.3-0ubuntu2.1
python3-minimal	3.12.3-0ubuntu2.1
python3.12	3.12.3-1ubuntu0.17
python3.12-minimal	3.12.3-1ubuntu0.17
readline-common	8.2-4build1
sed	4.9-2ubuntu0.24.04.1
sensible-utils	0.0.22
sysvinit-utils	3.08-6ubuntu3
tar	1.35+dfsg-3ubuntu0.4
tzdata	2026f-0ubuntu0.24.04.1
ubuntu-keyring	2023.11.28.1
unminimize	0.2.1
util-linux	2.39.3-9ubuntu6.6
zlib1g:amd64	1:1.3.dfsg-3.1ubuntu2.3
```

## Appendix B — Exact successful standalone cases

The suite comprises 124 privilege/custody/access checks plus 1 exact-size schema check.
All entries below come from the final container's sanitized JSON case records. Errno13 is
EACCES; capability probes additionally recorded EPERM1 in section8. A dash means a metadata/
CLI/integrity/identity check with no access-error field, not a skipped case.

| Case | Result | Recorded access errno |
|---|---|---|
| `root-isolation-and-identity` | PASS | — |
| `original-artifact-exact-size-schema` | PASS | — |
| `capability-required-CHOWN` | PASS | 1 |
| `capability-required-DAC_OVERRIDE` | PASS | 13 |
| `capability-required-FOWNER` | PASS | 1 |
| `capability-required-SETGID` | PASS | 1 |
| `capability-required-SETUID` | PASS | 1 |
| `staging-directory-custody` | PASS | — |
| `destination-directory-custody` | PASS | — |
| `receiver-root-custody-and-checksum` | PASS | — |
| `identity-10001` | PASS | None |
| `identity-10002` | PASS | None |
| `identity-10003` | PASS | None |
| `staging-custody-streamlit` | PASS | — |
| `staging-read-streamlit` | PASS | None |
| `staging-custody-provider` | PASS | — |
| `staging-read-provider` | PASS | None |
| `staging-custody-tls-pair` | PASS | — |
| `staging-read-tls-pair` | PASS | None |
| `reject-receiver-owner` | PASS | — |
| `reject-receiver-ancestor` | PASS | — |
| `reject-approval-owner` | PASS | — |
| `reject-approval-mode` | PASS | — |
| `reject-staging-declaration` | PASS | — |
| `reject-staging-owner` | PASS | — |
| `reject-staging-mode` | PASS | — |
| `reject-destination-owner` | PASS | — |
| `reject-destination-group` | PASS | — |
| `reject-destination-group-write` | PASS | — |
| `reject-destination-world-write` | PASS | — |
| `reject-base-group` | PASS | — |
| `reject-existing-file` | PASS | — |
| `reject-destination-symlink` | PASS | — |
| `reject-pending-marker` | PASS | — |
| `reject-destination-override` | PASS | — |
| `reject-execution-material` | PASS | — |
| `reject-original-size-gate` | PASS | — |
| `reject-original-474-gate` | PASS | — |
| `reject-original-516-gate` | PASS | — |
| `install-streamlit` | PASS | — |
| `verify-streamlit` | PASS | — |
| `install-provider` | PASS | — |
| `verify-provider` | PASS | — |
| `install-tls-pair` | PASS | — |
| `verify-tls-pair` | PASS | — |
| `application-read-streamlit.toml` | PASS | None |
| `deny-read-10002-streamlit.toml` | PASS | 13 |
| `deny-read-10003-streamlit.toml` | PASS | 13 |
| `deny-unlink-10001-streamlit.toml` | PASS | 13 |
| `deny-replace-10001-streamlit.toml` | PASS | 13 |
| `deny-unlink-10002-streamlit.toml` | PASS | 13 |
| `deny-replace-10002-streamlit.toml` | PASS | 13 |
| `deny-write-unrelated-streamlit.toml` | PASS | 13 |
| `application-read-provider` | PASS | None |
| `deny-read-10002-provider` | PASS | 13 |
| `deny-read-10003-provider` | PASS | 13 |
| `deny-unlink-10001-provider` | PASS | 13 |
| `deny-replace-10001-provider` | PASS | 13 |
| `deny-unlink-10002-provider` | PASS | 13 |
| `deny-replace-10002-provider` | PASS | 13 |
| `deny-write-unrelated-provider` | PASS | 13 |
| `application-read-tls.crt` | PASS | None |
| `deny-read-10002-tls.crt` | PASS | 13 |
| `deny-read-10003-tls.crt` | PASS | 13 |
| `deny-unlink-10001-tls.crt` | PASS | 13 |
| `deny-replace-10001-tls.crt` | PASS | 13 |
| `deny-unlink-10002-tls.crt` | PASS | 13 |
| `deny-replace-10002-tls.crt` | PASS | 13 |
| `deny-write-unrelated-tls.crt` | PASS | 13 |
| `application-read-tls.key` | PASS | None |
| `deny-read-10002-tls.key` | PASS | 13 |
| `deny-read-10003-tls.key` | PASS | 13 |
| `deny-unlink-10001-tls.key` | PASS | 13 |
| `deny-replace-10001-tls.key` | PASS | 13 |
| `deny-unlink-10002-tls.key` | PASS | 13 |
| `deny-replace-10002-tls.key` | PASS | 13 |
| `deny-write-unrelated-tls.key` | PASS | 13 |
| `traverse-10001-polymind` | PASS | None |
| `deny-create-10001-polymind` | PASS | 13 |
| `traverse-10001-secrets` | PASS | None |
| `deny-create-10001-secrets` | PASS | 13 |
| `deny-approval-read-10001-streamlit` | PASS | 13 |
| `deny-approval-write-10001-streamlit` | PASS | 13 |
| `deny-approval-replace-10001-streamlit` | PASS | 13 |
| `deny-approval-read-10001-provider` | PASS | 13 |
| `deny-approval-write-10001-provider` | PASS | 13 |
| `deny-approval-replace-10001-provider` | PASS | 13 |
| `deny-approval-read-10001-tls-pair` | PASS | 13 |
| `deny-approval-write-10001-tls-pair` | PASS | 13 |
| `deny-approval-replace-10001-tls-pair` | PASS | 13 |
| `deny-receiver-write-10001` | PASS | 13 |
| `deny-nonroot-install-10001` | PASS | — |
| `deny-traverse-10002-polymind` | PASS | 13 |
| `deny-create-10002-polymind` | PASS | 13 |
| `deny-traverse-10002-secrets` | PASS | 13 |
| `deny-create-10002-secrets` | PASS | 13 |
| `deny-approval-read-10002-streamlit` | PASS | 13 |
| `deny-approval-write-10002-streamlit` | PASS | 13 |
| `deny-approval-replace-10002-streamlit` | PASS | 13 |
| `deny-approval-read-10002-provider` | PASS | 13 |
| `deny-approval-write-10002-provider` | PASS | 13 |
| `deny-approval-replace-10002-provider` | PASS | 13 |
| `deny-approval-read-10002-tls-pair` | PASS | 13 |
| `deny-approval-write-10002-tls-pair` | PASS | 13 |
| `deny-approval-replace-10002-tls-pair` | PASS | 13 |
| `deny-receiver-write-10002` | PASS | 13 |
| `deny-nonroot-install-10002` | PASS | — |
| `deny-traverse-10003-polymind` | PASS | 13 |
| `deny-create-10003-polymind` | PASS | 13 |
| `deny-traverse-10003-secrets` | PASS | 13 |
| `deny-create-10003-secrets` | PASS | 13 |
| `deny-approval-read-10003-streamlit` | PASS | 13 |
| `deny-approval-write-10003-streamlit` | PASS | 13 |
| `deny-approval-replace-10003-streamlit` | PASS | 13 |
| `deny-approval-read-10003-provider` | PASS | 13 |
| `deny-approval-write-10003-provider` | PASS | 13 |
| `deny-approval-replace-10003-provider` | PASS | 13 |
| `deny-approval-read-10003-tls-pair` | PASS | 13 |
| `deny-approval-write-10003-tls-pair` | PASS | 13 |
| `deny-approval-replace-10003-tls-pair` | PASS | 13 |
| `deny-receiver-write-10003` | PASS | 13 |
| `deny-nonroot-install-10003` | PASS | — |
| `final-verify-streamlit` | PASS | — |
| `final-verify-provider` | PASS | — |
| `final-verify-tls-pair` | PASS | — |
