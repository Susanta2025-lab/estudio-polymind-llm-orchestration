# Local deployment rehearsal: operator sequence

Preparation only. Baseline `master`, `5c024b83d21b0c1b1b89581d143fd1c43884ebe2`.
Do not execute this sequence until a separate execution window is opened. Budget
90 minutes from the first checkpoint/VM action through evidence export and shutdown.
Stop troubleshooting at minute 60; reserve the final 30 minutes for cleanup/export.
No Azure command, provider inference, application edit, build or recovery scenario
is part of this sequence.

For the already running, operator-reported 4-vCPU/8-GiB lab guest (Docker 29.1.3,
Compose 2.40.3), staging does not require another checkpoint restoration, restart,
resource change or network change. Retain `Clean-Baseline` and `Default Switch`.
The fresh-baseline restoration instructions below apply only when starting a new
window from an Off guest; they are not staging prerequisites for this running guest.

## LR-04: update the already prepared guest only

Rehearsal `6607cd47e1c5` completed application probes but failed the first gateway
HTTPS connection (curl 7); scoped cleanup was verified. Preserve that evidence and
the loaded images. Do not repeat image staging, checkpoint restoration or VM setup.
The operator opens a new bounded execution window separately; the commands here
only update the kit. Use the existing pinned SSH alias as `LAB_SSH`.

On the workstation, from the repository:

```bash
set -euo pipefail
: "${LAB_SSH:?Set the existing pinned lab SSH alias}"
(cd maintenance/local_rehearsal && sha256sum compose.json seed.py probe.py rehearse.py) \
  > /tmp/polymind-rehearsal-kit.sha256
ssh -o StrictHostKeyChecking=yes "$LAB_SSH" 'umask 077; mkdir "$HOME/polymind-lr04-stage"'
scp -o StrictHostKeyChecking=yes maintenance/local_rehearsal/{compose.json,rehearse.py} \
  /tmp/polymind-rehearsal-kit.sha256 "$LAB_SSH:polymind-lr04-stage/"
```

In the existing authenticated guest SSH shell:

```bash
set -euo pipefail
KIT=/opt/polymind-local-rehearsal
STAGE="$HOME/polymind-lr04-stage"
sudo test -d "$KIT"
sudo install -o root -g root -m 0644 \
  "$STAGE"/{compose.json,rehearse.py,polymind-rehearsal-kit.sha256} "$KIT/"
(cd "$KIT" && sudo sha256sum --strict -c polymind-rehearsal-kit.sha256)
sudo python3 - "$KIT" <<'PY'
import os, sys
from pathlib import Path
os.setgroups([])
os.setgid(10001)
os.setuid(10001)
for name in ('compose.json', 'seed.py', 'probe.py', 'rehearse.py'):
    (Path(sys.argv[1]) / name).read_bytes()
print('Four kit files readable by UID 10001')
PY
```

Compare the source manifest with the current preparation report before transfer.
All four hashes must pass, including the unchanged guest `seed.py` and `probe.py`.
The two installed files retain root custody and UID-10001 readability; existing kit
ancestor custody was verified during initial preparation. Stop on any discrepancy.
No image load, tagging, VM/resource/network change or rehearsal run is needed for
this kit update. Retain `Clean-Baseline`, `Default Switch`, images and authenticated
SSH/SCP. Use section 3 only when the operator starts the next execution window.

## Expected result and scope

The public kit is [maintenance/local_rehearsal](../../maintenance/local_rehearsal).
It uses the production FastAPI, Streamlit and gateway commands, unchanged
healthchecks, resource limits, non-root users, read-only roots, capability drops,
private bind permissions and native authentication. It generates fresh synthetic
inputs inside the guest, initializes new authorities once, and grants no enrollment,
session approvals, Chat execution or provider execution permissions. The provider
credential is random disposable material; the provider URL ends in `.invalid`.

Both container networks are internal and project-scoped. No API/UI egress bridge,
fixed production network name, host firewall rule, systemd deployment unit, VM
NIC/switch change or host networking mode is used. No host port is published.
The Linux guest host reaches the gateway's dynamically validated private IPv4
on the internal frontend bridge. The guest keeps its virtual switch and SSH/SCP.

Docker's explanation in [Moby discussion 53256](https://github.com/moby/moby/discussions/53256)
states that internal-only containers lack the default-gateway network used for
port publishing; Linux hosts can instead reach their internal bridge addresses.
The retained failure is strongly consistent with this behavior, but the original
receipt contains only requested `HostConfig.PortBindings`, not actual
`NetworkSettings.Ports` or host routes. It does not independently prove the runtime
mechanism on Engine 29.1.3. Direct guest-host HTTPS validation is still pending.

Before curl, the runner verifies the Compose gateway ID, project/service labels,
accepted image ID/reference, running/healthy state, sole frontend membership,
matching network ID/labels, internal IPv4 bridge with default NAT gateway mode,
RFC1918 IPv4/subnet and matching container/network endpoint receipts. Requested
and effective host bindings must both be absent. No fixed container address,
extra network, proxy or firewall change is introduced. Failed inspection stops
gateway verification, retains partial observations and preserves prior summaries.

**Overall readiness remains unresolved.** Production `OIDCVerifier.ready()` needs
current Entra JWKS; synthetic tenant identifiers and no container egress cannot supply
them. This is an expected limitation, not proof that identity is the sole failure.
`/ready` also checks security/governance/admission authorities, pilot control,
actions, publication and worker liveness/heartbeat. Its `worker: IDLE` value is an
outcome label, not a thread-liveness measurement; file integrity checks do not prove
all authority semantics. FastAPI `/health` should return 200 and `/ready` 503. Normal
Compose dependency gating would prevent UI/gateway startup. The diagnostic runner
explicitly uses `up --no-deps` for these services after starting dependencies and
initializing state. This changes startup sequencing only; API readiness stays
unresolved/unready and all authentication controls stay enabled. Never use `up --wait` across
all five services or replace the API healthcheck to manufacture a healthy result.

The runner checks native unauthenticated Documents/Chat rendering with AppTest,
401 responses without credentials and with a malformed bearer token, UI↔API
connectivity, Redis ping/read/write/delete, Chroma heartbeat and an explicit-vector
scratch collection, verified HTTPS proxying and foreign Host/Origin rejection.
It checks empty provider-call/reservation/operation ledgers. AppTest is not a real
authenticated browser session. No local IdP, token injection, verifier substitution,
access-token creation, authentication disabling or TLS-verification bypass is used.

## 1. Inventory, restore and resources (minutes 0–10)

Use **elevated Windows PowerShell**. Preparation queries were denied by Windows;
current VM/checkpoint/allocation values remain unverified. Inventory only the exact
VM and retain the output privately. In this elevated PowerShell session, set
the `POLYMIND_LAB_VM_NAME` environment variable to the exact dedicated lab VM
name; do not use wildcards. Retain `$LabVmName` in the same session for the
later checkpoint steps:

```powershell
$LabVmName = $env:POLYMIND_LAB_VM_NAME
if ([string]::IsNullOrWhiteSpace($LabVmName) -or
    [System.Management.Automation.WildcardPattern]::ContainsWildcardCharacters($LabVmName)) {
    throw 'STOP: supply one exact dedicated lab VM name in POLYMIND_LAB_VM_NAME'
}
$vm = Get-VM -Name $LabVmName -ErrorAction Stop
$vm | Select-Object Name, State, ProcessorCount, MemoryStartup, DynamicMemoryEnabled
Get-VMMemory -VM $vm
Get-VMSnapshot -VM $vm | Select-Object Name, CreationTime, SnapshotType
$adapters = @(Get-VMNetworkAdapter -VM $vm)
if ($adapters.Count -ne 1 -or $adapters[0].SwitchName -ne 'Default Switch') { throw 'STOP: unexpected switch' }
$originalSwitchId = $adapters[0].SwitchId
$adapters | Select-Object SwitchName, SwitchId, Status
Get-VMHardDiskDrive -VM $vm | ForEach-Object {
    $disk = Get-VHD -Path $_.Path
    $disk | Select-Object Path, FileSize, Size, VhdType
    Get-PSDrive -Name ([IO.Path]::GetPathRoot($disk.Path).Substring(0, 1)) |
        Select-Object Name, Free, Used
}
```

Require exactly the intended `Clean-Baseline` checkpoint and an Off guest before
restoration. If running or ambiguous, stop and resolve its current use first.
Record the existing attached switch; do not disconnect or replace it. Later,
within the execution window only, in the same elevated PowerShell session:

```powershell
if ([string]::IsNullOrWhiteSpace($LabVmName)) { throw 'STOP: retain the operator-supplied LabVmName in this session' }
$vm = Get-VM -Name $LabVmName -ErrorAction Stop
$checkpoint = @(Get-VMSnapshot -VM $vm -Name 'Clean-Baseline' -ErrorAction Stop)
if ($vm.State -ne 'Off' -or $checkpoint.Count -ne 1) { throw 'STOP: baseline/state ambiguous' }
Restore-VMSnapshot -VMSnapshot $checkpoint[0] -Confirm:$false
Get-VM -Name $LabVmName | Select-Object Name, State, ProcessorCount, MemoryStartup
$after = @(Get-VMNetworkAdapter -VMName $LabVmName)
if ($after.Count -ne 1 -or $after[0].SwitchName -ne 'Default Switch' -or
    $after[0].SwitchId -ne $originalSwitchId) { throw 'STOP: switch changed' }
```

Assess resources **after restore**, since checkpoint restoration can restore old
allocation. Recommend 4 vCPU and fixed 8 GiB; minimum for this idle rehearsal is
2 vCPU and 8 GiB. Compose CPU caps total 3.75 cores (caps, not reservations), and
memory caps total 5.625 GiB, leaving roughly 2.4 GiB for the OS/Docker at 8 GiB.
Any resource adjustment must affect only this Off VM; retain its existing disks,
checkpoint and switch. No GPU is required.

The local containerd-backed cache reports about 3.66 GiB of image disk usage,
including content blobs and snapshots; do not double that number. Allow roughly
0.9–1.4 GiB for staged archives (format-dependent), 2 GiB for import transients and
1 GiB for this bounded synthetic runtime/evidence. Estimated incremental peak is
about 7.5–8.5 GiB; the operator-reported 19.5 GiB free before staging is adequate
on that planning basis. These are allowances, not measured guest import peaks.

The local-only runner now requires **8 GiB available after image loading** on each
actual filesystem backing state, Docker and an active containerd image store.
Shared mounts do not require three times the reserve. It reads Docker's data root,
then resolves the running system containerd's PID, actual command-line/configured
root and gRPC endpoint. The endpoint must match Docker's selected containerd.
It uses `findmnt` and actual available bytes at each resolved path; it never assumes
that Docker's `data-root` relocates containerd. Unresolved daemon/root/store identity
or low space stops preflight. This supports the dedicated system-managed Ubuntu
containerd setup; another deployment layout must not silently use a guessed root.
Do not resize/repartition disks or prune images to force a pass in this window.

Start the inventoried VM only after these checks. Reconfirm its original switch
attachment, recover its current address through Hyper-V/DHCP, and use existing
pinned SSH host keys and SSH/SCP credentials. Do not copy SSH private keys into
the guest or weaken host-key checking. Record `hostname`, `nproc`, `free -h`,
`sudo docker compose version` and clock time. After installing the reviewed kit as
below, use its read-only preflight to check CPU/RAM and all active backing filesystems:

```bash
sudo --preserve-env=SSH_CONNECTION python3 "$KIT/rehearse.py" preflight \
  --guest-hostname "$GUEST_HOSTNAME"
```

This command creates no run directory or containers. Run it before loading for
early diagnosis and again after loading for the operative 8-GiB check. `run` repeats
the checks and saves numeric free bytes, mount targets, filesystem types and device
identities in root-private `storage.json`. Cleanup remains available under low space.
The current preparation did not query the guest; actual guest roots/free space are
established by these commands in the operator's execution window.
The runner needs root via sudo, Python 3 standard library, curl, findmnt, systemctl,
the existing system containerd binary and Docker Compose supporting this rendered
configuration. No Python package installation is
needed on the guest; application dependencies come from the accepted image.

## 2. Stage only allowlisted artifacts (minutes 10–30)

Use the existing authenticated SSH alias as `LAB_SSH`. On the source workstation,
produce the four-file manifest and transfer exactly those files plus their public
manifest. Compare the source hashes with the corrected preparation report first.
The following are future operator commands, not preparation-time execution:

```bash
set -euo pipefail
(cd maintenance/local_rehearsal && sha256sum compose.json seed.py probe.py rehearse.py) \
  > /tmp/polymind-rehearsal-kit.sha256
ssh "$LAB_SSH" 'umask 077; mkdir "$HOME/polymind-rehearsal-stage"'
scp maintenance/local_rehearsal/{compose.json,seed.py,probe.py,rehearse.py} \
  /tmp/polymind-rehearsal-kit.sha256 "$LAB_SSH:polymind-rehearsal-stage/"
ssh "$LAB_SSH" 'cd "$HOME/polymind-rehearsal-stage" && sha256sum --strict -c polymind-rehearsal-kit.sha256'
```

In that same pinned SSH session, install the verified public files under root
custody. The private staging directory is not a suitable bind source for UID 10001:

```bash
set -euo pipefail
STAGE="$HOME/polymind-rehearsal-stage"
KIT=/opt/polymind-local-rehearsal
sudo install -d -o root -g root -m 0755 "$KIT"
sudo install -o root -g root -m 0644 \
  "$STAGE"/{compose.json,seed.py,probe.py,rehearse.py,polymind-rehearsal-kit.sha256} "$KIT/"
(cd "$KIT" && sudo sha256sum --strict -c polymind-rehearsal-kit.sha256)
sudo python3 - "$KIT" <<'PY'
import hashlib, os, stat, sys
from pathlib import Path
kit = Path(sys.argv[1])
names = {'compose.json', 'seed.py', 'probe.py', 'rehearse.py'}
for path in (kit, *kit.parents):
    info = path.lstat()
    assert stat.S_ISDIR(info.st_mode) and info.st_uid == info.st_gid == 0
    assert not info.st_mode & 0o022, 'STOP: writable kit ancestor'
for name in names | {'polymind-rehearsal-kit.sha256'}:
    info = (kit / name).lstat()
    assert stat.S_ISREG(info.st_mode) and info.st_nlink == 1
    assert info.st_uid == info.st_gid == 0 and not info.st_mode & 0o022
expected = {name: digest for digest, name in
            (line.split() for line in (kit / 'polymind-rehearsal-kit.sha256').read_text().splitlines())}
assert set(expected) == names, 'STOP: unexpected manifest file set'
os.setgroups([])
os.setgid(10001)
os.setuid(10001)
for name, digest in expected.items():
    assert hashlib.sha256((kit / name).read_bytes()).hexdigest() == digest, 'STOP: hash/readability mismatch'
print('Four kit files: root custody, UID 10001 readability and SHA-256 verified')
PY
```

Retain the source manifest and verification output with private operator evidence.
Do not use the older temporary kit bundle from the previous preparation: its two
corrected Python files have different identities. No private input is in this handoff.

Use the **existing accepted restricted application archive**, never a new build,
registry push or re-export of historical layers. Its historical receipt is:

| Identity | Value |
| --- | --- |
| Archive size | 741450752 bytes |
| Archive SHA-256 | `fab334b19eba870a2dd99d5ade9f59ddfbcae443108536fe1c1e02539070153d` |
| Application OCI index | `sha256:28573c9b7b8e05bab9431811a93b0d070cacc8432f929a0f3952446b1812e0a8` |
| linux/amd64 manifest | `sha256:5aff057bb510df1dbe515b9de6ed6ad23be7fa41231d5a5b72fbf28b1f109d49` |
| Configuration digest | `sha256:071804b7d662fb632e27dea1fdb734b844dfd03bca06eecc54be878496c1b748` |

Locate the existing custody receipt and archive; hash/size must agree at source
and destination before `docker load`. Retain the manifest/config/ordered diff-id
mapping from the existing transfer receipt. A loaded index ID is not a config
digest. The older `polymind:phase19-reviewed` (`9f386acf…`) is the parent, not the
accepted derived candidate for this run. Labels retain their historical revision;
do not relabel the image as newly built from the current baseline.

The completed bounded 14-layer inspection includes earlier/hidden files and 37
whiteout markers. Its sole outstanding credential-shaped finding is resolved:
the archived Transformers `testing_utils.py` is byte-identical to the exact
[v5.9.0 published release](https://github.com/huggingface/transformers/blob/v5.9.0/src/transformers/testing_utils.py),
and the compiled `TOKEN` assignment contains the identical published literal.
The upstream comments document sandboxed CI testing use. Classify it as an
upstream testing credential, not a PolyMind production credential. Neither its
value nor bytecode was executed, displayed or authenticated; inactivity is not
independently verified. The completed inspection is reused, not repeated. No other
material finding remains open within that bounded inspection, supporting the
no-PolyMind-production-credentials/state boundary for this dedicated local transfer.
The entire archive remains restricted private material; no registry/public/synced
copy, application re-export or confidentiality-boundary relaxation is permitted.

The vendor cache contains these exact usable local pins:

```text
redis@sha256:ff02b58f971e7d7d156a1267e283fcbbeee91773b6aa36c49dac28ecfe28eadf
chromadb/chroma@sha256:1e0b73a187a28757c572acba508c46f48c9e8b0acaf5c20e6d95cdedce1acdf6
```

If absent on the guest, stage only these cached vendor images with `docker image
save`, hash the vendor archive, transfer/hash/load it. Do not pull anything during
rehearsal. All three image references must resolve locally on the guest; inspect
their platform, reference/ID and size. Keep input archives private. Do not transfer
the repository, `.env`, private CA key, production TLS key, production state,
production Streamlit secrets, provider credentials or existing execution authority.

### Exact image staging commands (operator execution only)

Use the existing pinned `LAB_SSH` alias and recorded Linux `GUEST_HOSTNAME`.
The source commands below run from the repository on the workstation. The vendor
save applies only to the two public cached vendor images; the application archive
is reused unchanged. None of these commands was executed during preparation.

```bash
set -euo pipefail
: "${LAB_SSH:?Set the existing pinned lab SSH alias}"
: "${APP_DIR:?Set the recorded restricted application custody directory}"
LOCAL_STAGE=$(mktemp -d /tmp/polymind-images.XXXXXX)
chmod 700 "$LOCAL_STAGE"
umask 077
printf '%s  %s\n' fab334b19eba870a2dd99d5ade9f59ddfbcae443108536fe1c1e02539070153d \
  candidate.docker-save.tar | (cd "$APP_DIR" && sha256sum --strict -c -)
printf '%s  %s\n' 18712384a796656a0e4b0c187b03b0e275f5e73fde1fc83fe23a592f8de27ead \
  transfer_identity.json | (cd "$APP_DIR" && sha256sum --strict -c -)
docker --host unix:///var/run/docker.sock image save -o "$LOCAL_STAGE/vendors.tar" \
  redis@sha256:ff02b58f971e7d7d156a1267e283fcbbeee91773b6aa36c49dac28ecfe28eadf \
  chromadb/chroma@sha256:1e0b73a187a28757c572acba508c46f48c9e8b0acaf5c20e6d95cdedce1acdf6
(cd "$APP_DIR" && sha256sum candidate.docker-save.tar transfer_identity.json) > "$LOCAL_STAGE/application.sha256"
(cd "$LOCAL_STAGE" && sha256sum vendors.tar) > "$LOCAL_STAGE/vendors.sha256"
ssh -o StrictHostKeyChecking=yes "$LAB_SSH" 'umask 077; mkdir "$HOME/polymind-image-inbox"'
scp -o StrictHostKeyChecking=yes "$APP_DIR/candidate.docker-save.tar" "$APP_DIR/transfer_identity.json" \
  "$LOCAL_STAGE"/{vendors.tar,application.sha256,vendors.sha256} "$LAB_SSH:polymind-image-inbox/"
```

In the existing authenticated guest SSH shell, after the four-file kit custody
checks above, set `KIT=/opt/polymind-local-rehearsal` and the recorded hostname:

```bash
set -euo pipefail
: "${GUEST_HOSTNAME:?Set the recorded lab Linux hostname}"
KIT=/opt/polymind-local-rehearsal
cd "$HOME/polymind-image-inbox"
chmod 700 .
chmod 600 candidate.docker-save.tar transfer_identity.json vendors.tar application.sha256 vendors.sha256
sha256sum --strict -c application.sha256 vendors.sha256
printf '%s  %s\n' fab334b19eba870a2dd99d5ade9f59ddfbcae443108536fe1c1e02539070153d \
  candidate.docker-save.tar | sha256sum --strict -c -
printf '%s  %s\n' 18712384a796656a0e4b0c187b03b0e275f5e73fde1fc83fe23a592f8de27ead \
  transfer_identity.json | sha256sum --strict -c -
sudo docker --host unix:///var/run/docker.sock image load -i candidate.docker-save.tar
sudo docker --host unix:///var/run/docker.sock image load -i vendors.tar
sudo python3 - <<'PY'
import json, subprocess
from pathlib import Path
expected = json.loads(Path('transfer_identity.json').read_text())
references = [
 'polymind@sha256:28573c9b7b8e05bab9431811a93b0d070cacc8432f929a0f3952446b1812e0a8',
 'redis@sha256:ff02b58f971e7d7d156a1267e283fcbbeee91773b6aa36c49dac28ecfe28eadf',
 'chromadb/chroma@sha256:1e0b73a187a28757c572acba508c46f48c9e8b0acaf5c20e6d95cdedce1acdf6']
docker = ['docker', '--host', 'unix:///var/run/docker.sock', 'image']
def inspect(reference):
    return json.loads(subprocess.check_output(docker + ['inspect', reference], stderr=subprocess.DEVNULL))[0]
for i, reference in enumerate(references):
    try:
        record = inspect(reference)
    except subprocess.CalledProcessError:
        if i == 0:
            raise  # Never retag or substitute the accepted application.
        repo, identity = reference.split('@', 1)
        record = inspect(identity)
        assert (record['Id'], record['Os'], record['Architecture']) == (identity, 'linux', 'amd64'), 'STOP: vendor identity differs'
        subprocess.run(docker + ['tag', identity, repo + ':polymind-local-rehearsal'], check=True)
        record = inspect(reference)
    assert record['Os'] == 'linux' and record['Architecture'] == 'amd64', 'STOP: platform mismatch'
    assert record['Id'] == reference.split('@', 1)[1], 'STOP: image-store mapping differs'
    if i == 0:
        assert record['RootFS']['Layers'] == expected['diff_ids'], 'STOP: ordered layer identity mismatch'
        for field in ('User', 'Env', 'Cmd', 'Entrypoint', 'WorkingDir', 'ExposedPorts', 'Labels'):
            assert record['Config'].get(field) == expected['runtime_config'].get(field), 'STOP: runtime identity mismatch'
print('Three pinned linux/amd64 image identities and application runtime/layer mapping verified')
PY
sudo --preserve-env=SSH_CONNECTION python3 "$KIT/rehearse.py" preflight \
  --guest-hostname "$GUEST_HOSTNAME"
```

These commands load directly from existing archives, without extracting payloads
or re-exporting the application. Do not proceed on any failed checksum, identity
or filesystem check. Preserve the private source archive; no disk expansion,
repartitioning, image deletion or global pruning is needed for this staging plan.

### Vendor reference reconciliation after an existing load

In the recorded rehearsal, both vendor digest IDs were present after load while
the repository-qualified pins initially failed. Local tags on those exact verified
IDs restored both original pinned references. If this condition recurs, use this
narrow metadata reconciliation in the guest; do not reload/download images or
replace a Compose pin with a mutable tag. It is unnecessary if pins already resolve:

```bash
sudo python3 - <<'PY'
import json, subprocess
docker = ['docker', '--host', 'unix:///var/run/docker.sock', 'image']
vendors = [
 ('redis', 'sha256:ff02b58f971e7d7d156a1267e283fcbbeee91773b6aa36c49dac28ecfe28eadf', 'redis:polymind-local-rehearsal'),
 ('chromadb/chroma', 'sha256:1e0b73a187a28757c572acba508c46f48c9e8b0acaf5c20e6d95cdedce1acdf6', 'chromadb/chroma:polymind-local-rehearsal')]
def inspect(reference):
    return json.loads(subprocess.check_output(docker + ['inspect', reference], stderr=subprocess.DEVNULL))[0]
for repo, identity, tag in vendors:
    record = inspect(identity)
    assert (record['Id'], record['Os'], record['Architecture']) == (identity, 'linux', 'amd64'), 'STOP: vendor identity differs'
    try:
        pinned = inspect(repo + '@' + identity)
    except subprocess.CalledProcessError:
        subprocess.run(docker + ['tag', identity, tag], check=True)
        pinned = inspect(repo + '@' + identity)
    assert pinned['Id'] == identity, 'STOP: qualified pin still differs'
print('Both original repository-qualified vendor pins resolve to exact verified IDs')
PY
```

The fresh-staging identity check above implements the same conditional procedure
immediately after loading. This standalone block applies to an existing load only.
For the existing prepared guest, retain the successful
reconciliation; no tag or image operation is part of the LR-04 kit update.

## 3. Execute once, verify, collect (minutes 30–60)

From an authenticated SSH shell in the dedicated guest, set `GUEST_HOSTNAME` to
the exact hostname recorded in step 1 and `KIT` to the verified extracted kit.
These are operator-selected local values, not production paths. Use the same
shell so `SSH_CONNECTION` survives the sudo invocation:

```bash
sudo --preserve-env=SSH_CONNECTION timeout --signal=INT --kill-after=5m 25m \
  python3 "$KIT/rehearse.py" run --guest-hostname "$GUEST_HOSTNAME" --hold-seconds 300
```

The 25-minute supervisor plus at most five minutes of forced-stop reserve fits the
minute-60 troubleshooting cutoff when started by minute 30. The runner also has
individual subprocess deadlines, a 180-second verification polling window and a
five-minute maximum browser pause. It prints a unique
`REHEARSAL_ROOT=/var/lib/polymind-rehearsal-<12 hex digits>` before deployment.
Record it as `RUN_ROOT` and retain the terminal result. It refuses existing state,
uses fixed numeric owners, and never modifies production paths or VM networking.

For optional browser inspection during the pause, use a second authenticated
SSH session from the operator machine. Set `GW_IPV4` to the `GATEWAY_IPV4` printed
by the runner for this active rehearsal only (also in root-private `gateway.json`).
The address was validated against that run's gateway and frontend network before
HTTPS checks; use it only during that runner's hold, and close the tunnel on
cleanup. Never reuse an earlier run's address:

```bash
: "${GW_IPV4:?Use the validated GATEWAY_IPV4 from this active run}"
ssh -N -T -o ExitOnForwardFailure=yes -o StrictHostKeyChecking=yes \
  -L "127.0.0.1:9443:$GW_IPV4:9443" "$LAB_SSH"
```

Resolve `polymind.test` to operator loopback locally and trust only the generated
test certificate for this inspection; export only its public certificate if
needed. Open `https://polymind.test:9443`. Expect the native Log in boundary and
no protected content. External login is unavailable; do not inject tokens, change
auth mode, install a fake IdP or click through certificate warnings. The automated
curl probes already use the generated certificate with hostname verification and
explicit container-IP resolution of the same TLS hostname, without changing any
trust store. The browser's local loopback resolution and URL remain unchanged.

`STARTUP_CONNECTIVITY_VERIFIED_READINESS_UNRESOLVED` with cleanup `VERIFIED` means
only that the scripted startup/connectivity and denial assertions passed. It is
**not** an all-healthy or authenticated deployment acceptance. FastAPI retains its
503 readiness result; the other four services must report healthy. The successful
API summary lists observed fields separately from unverified readiness predicates.
Neither 503, `IDLE`, nor authority-file integrity proves that identity alone is
unavailable. The result always keeps `overall_readiness: UNRESOLVED`. Initialization,
permissions, model loading, dependency health, TLS, OOM, restarts or unexpected
responses are failures, not identity exceptions. Do not retry after partial state.

## 4. Cleanup, export, stop (minutes 60–90)

The runner always attempts scoped Compose down, then checks that its labeled
containers and networks are absent. It retains bind state and evidence; it never
deletes images. On interruption or `cleanup` other than `VERIFIED`, keep the
printed run root and invoke only this scoped retry from the same verified guest:

```bash
sudo --preserve-env=SSH_CONNECTION python3 "$KIT/rehearse.py" cleanup \
  --guest-hostname "$GUEST_HOSTNAME" --root "$RUN_ROOT"
```

Evidence is root-private under `$RUN_ROOT/evidence`: normalized probe summaries,
image identities, kit hashes, whitelisted container state, one resource sample,
result/failed-stage/timing, cleanup outcome and SHA-256 receipts. Completed API/UI
and individual gateway summaries are saved immediately, including when a later
check fails. `failure`, up to 16 `verification_failures`, and cleanup/evidence failure
fields identify stage, command category and an allowlisted reason (for example,
`synthetic_state_initialization` / `timeout`, or `probe_api` / `redis_read_write` /
`connection_or_io_failed`). No exception text or raw subprocess stderr is copied.
These sanitized diagnostics stay in the existing root-private evidence directory;
inspect them with `sudo cat "$RUN_ROOT/evidence/result.json"` and
`sudo cat "$RUN_ROOT/evidence/probes.json"`. `gateway.json` records validated
container/network/endpoint IDs, project, internal/bridge/IPv6 flags, private IPv4,
subnet, TLS hostname/port, requested/effective publication booleans and individual
validation checks. Partial observations survive inspection or curl failure.
`containers.json` keeps its historical `ports` field for requested bindings and
adds `published_ports` from actual `NetworkSettings.Ports`; neither a binding
request nor successful endpoint validation claims successful HTTPS. These local
topology details stay within existing private evidence custody. Raw inspect
environments, private inputs, logs, upstream bodies, state databases and keys are
not exported. If early failure prevents a particular evidence file, preserve the
failure/result rather than inventing the missing measurement.

Archive only `evidence` with `sudo tar -C "$RUN_ROOT"`, put that archive in a
private operator-readable staging location, and SHA-256 it. SCP it off the VM and
compare source/destination hashes and the included file receipts. Do not restore
the checkpoint until evidence is off-VM and verified. Confirm no project containers
or networks remain, close the optional tunnel, and gracefully shut down the guest
through the existing SSH session. Check Off in elevated Hyper-V. Keep the existing
switch attached and retain `Clean-Baseline`. After verified evidence export, the
operator may restore that same checkpoint while Off to discard rehearsal-only
state, input keys and staging files; verify Off and the original switch again.
Until then, bind state is deliberately retained and the guest is not claimed to
be pristine. No R1–R4 rerun, global Docker cleanup, image deletion or automatic
next rehearsal is authorized by this runbook.

## Separate production Azure cross-check (read-only)

The same assumption exists in unchanged production sources:
[gateway port and frontend membership](../../docker-compose.phase19.yml#L85),
[internal frontend definition](../../docker-compose.phase19.yml#L173), and
[intended Azure tunnel path](phase_19_vm.md#L784) with
[remote loopback target](phase_19_vm.md#L818). The approved Compose proposal in
private custody has the same topology. Its SHA-256 is
`0aee22f8b327c9a023dba197c44e5fbbd5719124e026ab84474139409540ec00`.
This is a material source-level Azure access-path issue requiring separate
production disposition; it has not been runtime-reproduced in Azure or corrected
by this local-only patch. No Azure operation is authorized; Gate A remains blocked.
