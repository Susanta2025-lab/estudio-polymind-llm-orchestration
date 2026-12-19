# LR-04 — local rehearsal gateway connectivity correction

Baseline: `master` / `5c024b83d21b0c1b1b89581d143fd1c43884ebe2`.
The local kit now addresses the gateway through its validated dynamic private
IPv4 from the Linux guest host. The ineffective local host-port request is removed.
Real gateway validation remains pending; API readiness remains unresolved.
Production artifacts, accepted image/archive identities, authentication, both
internal networks and bounded execution are preserved. No Docker operation,
transfer, VM action, provider call, Azure operation, staging, commit or push occurred.

## Preserved execution evidence and diagnosis

The existing `local-rehearsal-6607cd47e1c5.tar` was located through WSL and verified
read-only, without extraction. Its SHA-256 is
`cb9f6f0dec5b0824193661d63be80b9fd5a09dfe6445f0605ff6ea1d841533ad`.
All six included payload receipts verify; seven regular evidence files are present.
No private archive location or runtime secret is reproduced here.

The recorded 56.4-second run failed at `gateway_verification` / `https_gateway` /
`connection_failed`, curl 7, with cleanup `VERIFIED`. All five containers were
running, without restarts or OOM; gateway/Redis/Chroma/UI health was healthy and API
health was still starting. Successful API/UI, Redis/Chroma read/write, authority
integrity, authentication denial, native login-boundary and zero-execution
observations remain preserved. API `/ready` was 503, overall readiness unresolved.
No successful guest-host HTTPS observation exists in that run.

[Moby discussion 53256](https://github.com/moby/moby/discussions/53256) explains
that an internal-only container lacks the default-gateway network used to publish
ports. On Linux, direct host access to an internal bridge container IP is available
with the default bridge gateway mode. This strongly supports the diagnosis, but
the retained `ports` data is requested `HostConfig.PortBindings`, not actual
`NetworkSettings.Ports`. Effective publication, IPs and host routes were not captured;
the precise Engine 29.1.3 runtime mechanism was not independently reproduced.

## Minimal local correction

Only the local gateway's `ports` entry is removed from Compose. Production
entrypoints, service healthchecks, image pins, hardening, mounts and both internal
IPv4 networks remain intact. The unnecessary guest-loopback bind precheck is removed.

Before HTTPS, the runner resolves one full gateway container ID through its exact
Compose project and verifies container/project/service identity, the preflight
accepted image ID and immutable reference, running/healthy state, no restart/OOM,
and sole frontend membership. It checks matching network IDs/project/frontend
labels, internal bridge/default NAT mode with IPv6 disabled, an RFC1918 IPv4 in
the actual subnet, and matching endpoint ID/address in container and network
receipts. Requested/effective host publication must both be absent. Any mismatch
stops that stage; no public address, fixed IP or alternate topology is substituted.

curl resolves `polymind.test` to that validated IPv4, retaining its original TLS
hostname/SNI, generated certificate verification, Host/Origin checks and proxy
bypass. `gateway.json` is written before curl and also on partial inspection failure,
with fixed checks and allowlisted endpoint/topology metadata only. Container
evidence adds actual `published_ports` alongside historical requested `ports`.
No raw inspection environment, configuration, logs, body, key or token is exported.
Earlier successful summaries and private evidence receipts survive later failure.

The optional SSH tunnel targets the validated active container IPv4; its operator
bind, browser URL, Host and Origin remain loopback / `polymind.test:9443`. No new
proxy, external attachment, firewall rule or production control is introduced.
Vendor staging documentation records exact-ID/platform verification and local
repository tag reconciliation only if qualified pins fail after an existing load.
The immutable Redis/Chroma pins are unchanged. The prepared VM keeps its already
loaded/reconciled images; neither image staging nor tagging is needed for LR-04.

## Separate production Azure finding — source review only

Unchanged [production Compose line 91](../../../docker-compose.phase19.yml#L91)
requests guest-loopback publication; [line 103](../../../docker-compose.phase19.yml#L103)
attaches the gateway only to frontend, and
[line 175](../../../docker-compose.phase19.yml#L175) makes that bridge internal.
The intended Azure path in [the operations guide, line 784](../../operations/phase_19_vm.md#L784)
and [SSH command, line 818](../../operations/phase_19_vm.md#L818) relies on remote
VM loopback `127.0.0.1:9443`. Thus the same material access-path assumption exists.
It requires separate production disposition; this local-only patch does not fix it
or claim an Azure runtime reproduction. Azure activation remains unauthorized and
Operational Gate A remains blocked.

The approved Compose proposal was read in private custody; its SHA-256 remains
`0aee22f8b327c9a023dba197c44e5fbbd5719124e026ab84474139409540ec00` and its gateway
has the same internal-only frontend and loopback port request. Tracked production
Compose SHA-256 remains
`a82e84a2afc1dec4070e48a2a16e84c82d5a5ee39e8c088726d7aa39f491f9de`.

## Archive confidentiality disposition

The completed bounded 14-layer inspection is reused, not repeated. It covered
61,747 entries, 55,127 regular files, 2,151,294,897 payload bytes, earlier/hidden
contents and 37 whiteout markers, plus small nested package archives. The one
remaining material finding was the token-shaped `TOKEN` constant in the installed
Transformers testing utility and its compiled representation.

The earlier credential-disposition continuation fetched the exact published
[Transformers v5.9.0 source](https://github.com/huggingface/transformers/blob/v5.9.0/src/transformers/testing_utils.py)
into memory and read only the corresponding two archived file payloads from the
existing dependency layer for comparison. No extracted file or token value was
written or displayed. The source was parsed as data; the archived bytecode was
deserialized/disassembled for its `LOAD_CONST` / `STORE_NAME TOKEN` assignment,
never executed or imported. No authentication was attempted.

| Comparison | Verified result |
| --- | --- |
| Entire archived source versus published v5.9.0 source | Byte-for-byte identical |
| Source SHA-256 | `2ed0f542c7f4bffcb5e5bdbe5b470de36df1052b007adc16d0d0b41a445f4e89` |
| Archived compiled-file SHA-256 | `3c523be004ca90e8770670dcf92fd4d39f04b8bc619632ae2426ce59d18259a8` |
| Compiled `TOKEN` assignment versus published source literal | Exact match |
| Adjacent published documentation | Identifies sandboxed CI testing use |

Disposition: **documented upstream testing credential, not a PolyMind production
credential**. Token inactivity is **not independently verified**. This does not
claim byte-for-byte correspondence to an upstream-distributed compiled file; the
compiled-file hash identifies the archived file, and its literal was compared to
the published source. No other material confidentiality finding remains unresolved
within the reused bounded inspection. That evidence supports the
no-PolyMind-production-credentials/state boundary for this dedicated local transfer.
It is not a universal proof against arbitrary undiscovered encodings or a change
to the archive's restricted-private handling classification.

The existing archive remains 741,450,752 bytes, SHA-256
`fab334b19eba870a2dd99d5ade9f59ddfbcae443108536fe1c1e02539070153d`.
The accepted OCI index remains
`sha256:28573c9b7b8e05bab9431811a93b0d070cacc8432f929a0f3952446b1812e0a8`;
platform/configuration and all layer identities remain unchanged. The archive is
not rebuilt, flattened, re-exported, published or copied to a public/synced location.

## Local-only storage correction

`LOCAL_FREE_BYTES = 8 * 1024**3` applies only to the excluded local rehearsal
runner. It replaces both former 16-GiB guards. The cheap guest check still enforces
root identity, expected Hyper-V hostname/vendor, retained SSH connection, CPU/RAM
floors and prerequisites. After confirming the three images are local, `run`
checks the actual state path, Docker's reported data root and the active
containerd image store's root before creating containers or synthetic inputs.

For containerd, the helper reads the running system service PID/command line,
uses that process's selected configuration, honors explicit root/address overrides
and checks the effective gRPC endpoint against Docker's reported endpoint. It
refuses inactive/unresolved/wrong-process/wrong-endpoint identities instead of
assuming `/var/lib/containerd` or placing it under Docker's data root. A verified
legacy `overlay2` store checks state/Docker only; unknown store types fail.

Each path is resolved to its actual `findmnt` backing mount/filesystem and available
bytes. Each distinct backing filesystem needs the 8-GiB reserve; shared mounts do
not add three reserves. `storage.json` records roles, resolved paths, mount targets,
filesystem types, device identities, available bytes and the floor, without dumping
containerd configuration or secrets. The new read-only `preflight` subcommand
performs the same checks without creating a run directory or containers. Cleanup
still bypasses capacity checks and retains its exact project scope and deadlines.

The observed source-cache image disk-usage sum is about 3.66 GiB, including content
blobs and snapshots; it must not simply be doubled for containerd. Archive format
variation gives a roughly 3.7–4.2-GiB installed-data planning range and 0.9–1.4 GiB
of private staging copies. With 2 GiB import and 1 GiB bounded runtime/evidence
margin, the estimated incremental peak is about 7.5–8.5 GiB. Against the
operator-reported 19.5 GiB free before staging, about 14–15 GiB should remain after
loading with copies retained. The 8-GiB post-load allowance is justified for this
single synthetic, no-inference, 90-minute rehearsal, not production capacity or
an independently measured minimum. Disk expansion/repartitioning is unnecessary
on this planning basis; actual post-load filesystem checks remain authoritative.

The operator reports the lab already running with 4 vCPU, 8 GiB allocated RAM,
Docker 29.1.3 and Compose 2.40.3. This LR-04 source correction does not query the
guest or change its resources; the existing preflight rechecks actual backing
filesystems before any new run. A nonstandard containerd layout
that cannot be resolved is an explicit stop condition, not permission to guess.

## Controls preserved

Earlier LR-01/LR-02/LR-03 behavior remains: verified observations are distinct from
unresolved API readiness; a 503 does not establish identity as the sole failure;
native authentication is not substituted or bypassed. The diagnostic success label
is still `STARTUP_CONNECTIVITY_VERIFIED_READINESS_UNRESOLVED`. Sanitized failure
categories, partial summaries, private evidence and immediate failure on command
timeout/launch errors remain. The 25-minute supervisor, five-minute forced-stop
reserve, 180-second verification window, maximum five-minute hold, scoped cleanup,
90-minute operator budget, `Clean-Baseline`, Default Switch and pinned SSH/SCP
remain. `seed.py`, `probe.py` and every production artifact are unchanged; local
Compose changes only the gateway port request described above.

## Focused verification and file identities

`python -m pytest -q tests/unit/test_local_deployment_rehearsal.py`:
**83 passed, zero warnings, zero failures**. All 47 prior cases remain. The 36
additional cases cover identity/image/project/network/address and endpoint
mismatches, publication refusal, sanitized partial network diagnostics, actual
versus requested port evidence, direct-IP curl with TLS verification retained,
and successful summaries/cleanup surviving endpoint or connection failure.
No test invokes Docker, SSH, a VM, Azure or inference; fixtures remain in the
existing unit-test file. Neither full regression nor R1–R4 was repeated.

Runner/test syntax compilation, local Compose JSON parsing, all eleven runbook
Bash blocks (`bash -n`) and all four embedded Python blocks passed. Staging commands
were parsed, not executed. `git diff --check` and explicit whitespace checks for
the untracked kit/documentation/test files passed. Docker Compose execution and
live networking were deliberately not attempted under this task's boundaries.

Only these four files and this existing report changed during LR-04:

| Historical LR-04 file | Original SHA-256 |
| --- | --- |
| `maintenance/local_rehearsal/compose.json` | `cbcc29aa7ee019c0f2649076acc1ccc456a18323f2ecb48f91859f68fdd3a7d6` |
| `maintenance/local_rehearsal/rehearse.py` | `dcd62c9ea88a11ef1c52ddef13a17621564fb6351bda671e7dcff55e4b9b6f9a` |
| `tests/unit/test_local_deployment_rehearsal.py` | `ca0b671b26b8b33363d83720486d6bf86d56a37eb31507efd5ff7c2108ed27d2` |
| `docs/operations/local_deployment_rehearsal.md` | `b751687c8c2993eb6bb668f2ea5f5f5742e536ab2c1bbe875f62854a8ab10db5` |

### Publication confidentiality reconciliation

The preparation prompt and operator runbook were subsequently sanitized for
publication to remove a specific VM identity. The prompt now describes an
operator-supplied dedicated guest; the runbook uses an operator-supplied
`POLYMIND_LAB_VM_NAME` and `$LabVmName`, preserving the PowerShell procedure.
The LR-04 table above retains original historical identities. Current
publication identities are distinguished below:

| Document | Original historical SHA-256 | Sanitized publication SHA-256 |
| --- | --- | --- |
| `docs/codex/prompts/local_deployment_rehearsal_preparation.md` | `019ada30d12f825be8aece47e756572d57641fada11efc815f27198ef24c02f3` | `83174fc6ef65f1257af3293a747a34e32d29b0f9c0e205394723d2a08c0cdc62` |
| `docs/operations/local_deployment_rehearsal.md` | `b751687c8c2993eb6bb668f2ea5f5f5742e536ab2c1bbe875f62854a8ab10db5` | `f0ac90e2bb7c69c7d50191860d631abd285472f283eae83daaf53ffad9935c21` |

This preparation report originally had SHA-256
`75dd9bde7b32fd0aecd451ab2f63874fa1e0e00f3cd5220f85eb03d56970ba90` before this publication-only
hash-reference reconciliation. Its current SHA-256 is supplied in the final
handoff, avoiding self-reference. Runtime kit/test hashes, successful rehearsal
evidence and historical acceptance records remain unchanged. No deployment
step or regression was executed for this sanitization.

The unchanged public kit identities remain:

| File | SHA-256 |
| --- | --- |
| `maintenance/local_rehearsal/probe.py` | `45baf3ce1a17fd26c665f530cb5e9e4d383fccab82db2664fa661785c15568dc` |
| `maintenance/local_rehearsal/seed.py` | `5d9b454d14443f89ed124260d864b02d80aa42acf7ee70f2a36fb5a4d7b14eb4` |

All 790 baseline tracked files remain byte-identical. Their sorted compact JSON
path-to-SHA-256 manifest remains
`e9f69276d534c04f8a7641dd1e3bb639201fa1e10f26b4de75eaece61eb51dd7`.
Every modified path is excluded from application builds by unchanged `.dockerignore`
entries (`maintenance/`, `docs/`, `tests/`). Production artifacts, application build
inputs and the accepted image pins are unchanged; no rebuild is required. The
existing accepted application archive's SHA-256 was also rechecked and remains
`fab334b19eba870a2dd99d5ade9f59ddfbcae443108536fe1c1e02539070153d`.
The earlier 14-layer confidentiality inspection was not repeated.

Implementation self-review covered endpoint provenance, strict project/network
scope, TLS hostname verification, sanitized failures, partial evidence and cleanup.
Separate pre-commit review found only the five scoped updates, no sensitive values,
new dependency, generated runtime state or unrelated artifact. No production
endpoint/configuration or authentication predicate changed.

## Minimal operator update and remaining prerequisites

The [LR-04 update-only commands](../../operations/local_deployment_rehearsal.md#lr-04-update-the-already-prepared-guest-only)
transfer only `compose.json`, `rehearse.py` and the regenerated four-file hash
manifest over existing pinned SSH/SCP. In the existing guest shell they install
those public files root:root mode 0644, verify all four kit hashes (including the
unchanged seed/probe), and drop to numeric UID 10001 in Python to verify readability
without requiring a corresponding guest login account. No repeated image staging,
checkpoint restoration, new VM, disk change or network change is required.

Stop after the kit update for operator control. In a separately opened bounded
window, the existing runner rechecks guest/image/storage identity, exercises direct
container-IP HTTPS and collects the new endpoint/publication receipts before scoped
cleanup. Optional browser forwarding uses only the printed validated active-run
`GATEWAY_IPV4`; never an old address. Preserve the prior evidence, loaded images,
`Clean-Baseline`, Default Switch and authenticated SSH/SCP. Real guest-host gateway
connectivity is the remaining runtime validation; overall readiness/authenticated
browser access remain restricted as previously documented. The separate production
Azure topology issue also remains unresolved.

Final Git status: eight inherited untracked preparation files, five updated in
LR-04. Tracked files/index/HEAD are unchanged; `git diff --stat` is empty because
the kit remains untracked. No Git staging, commit or push occurred.

```text
LOCAL_REHEARSAL_CORRECTION: IMPLEMENTED
REAL_GATEWAY_VALIDATION: PENDING
AZURE_ACTIVATION: NOT AUTHORIZED
OPERATIONAL_GATE_A: BLOCKED
```
