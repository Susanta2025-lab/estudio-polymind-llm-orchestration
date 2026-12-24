# B03 deployment integration successor

For completed pre-Docker recovery retained across another boot, see the
[bounded recovery succession contract](phase_19_recovery_succession.md). Its new
candidate remains subject to review and exact-commit CI before operational use.

This supplement supersedes only the affected startup, host UDP, directory-custody and
authority-lifecycle instructions in the V4/current private installation procedure.
It is offline preparation, not installation, Azure activation or operational acceptance.
Historical trial evidence and approvals retain their original identities and scope.

## Startup and final readiness

The API still waits for healthy Redis/Chroma. UI now waits for API **started**, while gateway
still waits for the UI's local Streamlit health endpoint. This permits all five containers
to run before the network controller's strict inventory can admit API identity traffic.
The API `/ready` contract, JWKS verification and final `up --wait` remain unchanged.
Container existence, a local UI health response and a successful graph simulation do not
establish authenticated application readiness or an actual Azure cold start.

## Explicit relay-only UDP configuration

An explicitly present `names.host_udp: []` is valid and means no dynamic host UDP grant.
The resolver is not called for it; provenance and membership are empty. Every watch iteration
flushes its set and both admission chains before other DNS work; full updates also flush
them. Missing/null/malformed profiles remain invalid. Other profiles still require 1–8 names;
nonempty UDP profiles retain the existing name/port/expiry restrictions. Static approved
DNS, DHCP, WireServer and overlay SSH rules are unchanged. No Tailscale/NSG setting is changed.

## Directory custody is a sequence, not simultaneous validation

Use only a fresh or separately reviewed quiescent installation, before containment preparation,
sealing or enforcement. The unchanged receiver requires root:10001 mode 0710 on
`/etc/polymind` and `secrets`, root-owned protected receiver/approval custody, accepted
descriptors and a separately authorized credential operation. Perform all receiver installation
and verification in that phase. No such operation is authorized by this supplement.

After confidential verification and accepted receipts, finalize **only** the parent mode to
0700, retaining root ownership and group 10001. Keep secrets directory 0710 and files
10001:10001/0600. Keep execution-authority directory 10001:10001/0700 and its files 0600.
Policy and compose.env are root:root/0600 under the final private parent. Never apply recursive
ownership changes. This final mode satisfies the network input and containment bootstrap readers.

The Docker daemon opens reviewed source paths as root. The application reads file bind mounts
at their container destinations; its host-path traversal is not required. Directory bind mounts
retain the intended application's private ownership. Verify actual destination readability as
UID10001 without printing contents and retain source/destination metadata receipts. A host
`sudo -u` path traversal check after finalization is not a container bind-readability check.

The receiver intentionally refuses the finalized 0700 parent. Do not rerun it, toggle parent
permissions or replace bound credentials during a sealed/enforced session. Rollback restores
six allowlisted files, not this directory mode. Future credential maintenance needs a separately
reviewed quiescent custody/recovery procedure; do not clear a seal or use unsupported retirement
to manufacture a maintenance state. Existing transfer-guide prerequisites apply within the
receiver phase, not after final runtime custody.

## Exact successor bindings

Changing the policy changes its approved source hash. The containment reader and gateway
observer pin that new source. Changing the reader pin changes its helper hash, hence the normal
probe wrapper's helper pin and recovery driver's normal-wrapper pin must be reconciled too.
At integration acceptance the callback, five service/timer definitions, gate/drop-in sources,
receiver, runtime Python and application/vendor images were unchanged. The later correction
below supersedes only its explicitly listed host controls. Use the reviewed inventory, never
silently reuse an old exact-code approval or an existing seal with changed helper bytes.

The historical embedded scoped-recovery body and its digest remain unchanged. The current
recovery driver supplies the successor normal wrapper's probe/helper identities explicitly;
do not execute a historical standalone default-hash invocation against successor files.
No normal/recovery guest campaign is repeated or newly accepted by those pin substitutions.

## Runtime authorities and provisioning order

The complete serving set is `security.sqlite`, `governance.sqlite`, `admission.sqlite`,
`jobs.sqlite`, `pilot.sqlite`, `actions.sqlite`, `publication.sqlite` under the bound
runtime's `private` directory. Accepted WP2 configuration/manifest/trust preparation does not
establish that these seven databases have been initialized, transferred or installed.

Decide the lifecycle explicitly. A complete accepted existing set may be reopened only after
its custodians authorize access and reconcile identity, configuration, policy, source,
catalog, restrictions, obligations and current schema/integrity. A partial/damaged/unknown
set is a stop, never permission to initialize or reset. A genuinely new set needs explicit
durable-runtime initialization authority; this differs from signing or granting independent
provider execution permission. Keep `execution_permissions=false`, `chat=null`, approvals
empty, provider disabled and independent execution null.

The bound durable filesystem/mount, marker `container_root=/state`, configuration, manifest,
sources, private/object directories, UID10001 ownership, modes and lock identity must be
prepared and privately accepted first. Do not open the prohibited historical runtime-review
wrapper as a shortcut. `check` enters ownership/preflight and requires all seven existing
databases; it is **not** pre-initialization validation and may create the persistent lock.

Preserve this order under a separately authorized deployment:

1. Establish the bounded window, current approvals and independent root **result retrieval**.
   Complete receiver work and finalize custody before any seal or real network enforcement.
2. With startup held, capture actual six-file before states and audit-only firewall snapshots;
   install accepted controls and approved populated policy/env/Compose without admission.
3. Privately approve the actual rollback/2 manifest and complete installed inventory. Exclusively
   prepare containment; perform pure locked/read_state same-boot-ready validation, then the
   seal-dependent callback `check`. Never patch an established manifest/seal/state.
4. Approve/arm the actual absolute timer before real ordinary bootstrap. Require fresh
   bootstrap/2 correspondence, both admission checks, loaded gates and current recovery.
5. Release Docker only through its gates. Start only Redis/Chroma for deliberate authority
   provisioning. Backend communication is internal; incomplete/one-off topology must not gain
   external application admission.
6. Only for a newly approved all-seven-absent runtime, run the existing `initialize /state`
   command once with the approved API image, exact mounts, no dependency/pull fallback and
   local models. Actual initialization constructs internal retrieval adapters. Any partial
   failure requires reconciliation; never delete databases or retry to conceal prior truth.
7. After complete authority acceptance, run `check /state` while the full application is still
   stopped. Remove the one-off check container through its normal `--rm` path before starting
   the five-service stack. `serve` only reopens the complete set; it is not provisioning.
8. Start the production systemd/Compose workflow with unchanged final health checks. Require
   real `/ready`, TLS/CRL/native authentication and gateway endpoint verification before use.
   Reconcile exact SSH PermitOpen/key destination to the freshly observed gateway IPv4:9443,
   retaining Windows loopback-only bind, host pin, origin and callback.
9. Complete the separately authorized operational acceptance/closure plan without extending
   its deadline. Scheduled rollback and deallocation remain separate acceptance evidence.

These are lifecycle requirements and the existing commands' correct placement, not an
authorized initializer, credential installer, live test or new execution grant.

## Remaining management and recovery evidence

The six observed relay names are candidates, not proof all are required. The historical two
control names plus six nodes already use all eight HTTPS slots. Conditional logging and actual
Agent extension/result-transfer hosts must be reconciled; do not append wildcards, use a broad
service tag or increase the limit without evidence and a separate narrow decision.

Run Command execution alone is insufficient: its results require outbound connectivity.
See [Microsoft's action Run Command prerequisites](https://learn.microsoft.com/en-us/azure/virtual-machines/linux/run-command).
The accepted policy's host HTTPS permissions are timed; host OUTPUT has no unconditional
established-flow exemption. If actual result return needs that dynamic HTTPS lane, expiry or
updater failure can prevent retrieval even while WireServer remains reachable. The network-free
local callback is independent of SSH/updater, but that does not prove a usable remote return
channel. Prove the actual path and its restrictive-state behavior; source evidence does not
currently establish recovery readiness. Do not add a recovery exception without exact evidence
and appropriate approval. [Tailscale documents relay operation when direct UDP is unavailable](https://tailscale.com/docs/reference/connection-types).

Reuse retained trial observations. Any indispensable future work is one bounded, separately
authorized dependency/result-return investigation at the actual Agent directory/receiver path,
followed by the applicable restrictive-state acceptance. No activation is authorized here.
Private source files, exact populated hashes, raw evidence and pending decisions stay in
operator custody. An incomplete inert policy with no future window must never be installed.

Operational Gate A remains **BLOCKED**.

## Production bootstrap and retained-state correction — prospective, 21 December 2026

This section describes the offline correction candidate, pending review and acceptance. It does
not revise historical installation approvals or authorize activation. The original fifth-trial
failure remains unknown. Preserve the accepted Hyper-V results and completed guest provisioning.
The private correction inventory binds current source bytes; historical source tables remain
historical. Never put corrected helper bytes underneath an old seal and call it ordinary admission.

The corrected bootstrap resolves only the approved host profiles, then commits the existing
baseline and timed management sets in **one nft transaction**, before acknowledgement. It uses
the existing resolver, exclusions, window, TTL, apply margin and generator. Application permissions
remain empty; empty host UDP remains empty. DNS failure or expiry prevents the transaction.
The existing full kernel semantic comparison and captured-input correspondence still gate the
bootstrap record. Actual SSH and Azure result return require live acceptance.

Network supervision now uses `Restart=no`: the first failed attempt is terminal. Fixed
action/stage/reason identifiers, exception type and numeric errno/exit status distinguish input,
reconciliation, clear, resolution, kernel transaction, continuity, correspondence, publication,
watch and withdrawal failures. Do not retry to collect more generic errors. Keep the first
invocation's private journal; a stop-post error is a separate action. No raw subprocess errors,
policy, destinations, credentials or signed URLs are included in these diagnostics.

### Recovery eligibility and authority

The old seal is immutable evidence. A fixed, root-owned private
`/etc/polymind/recovery-approval.json` records a **new explicit operator recovery decision**:
deployment/seal/manifest identities, corrected candidate pair, current boot, exact UTC window,
approval reference and selected recovery mode. It is not inferred from a historical approval.
The schema and required exact values are in the private successor. This uses the existing
root-custodied approval boundary; it introduces no signer or independent execution authority.

Recovery executes the reviewed helper/callback pair from a protected candidate directory while
retaining original canonical controls and manifest. It takes the ordinary callback's fixed lock,
establishes durable intent and an acknowledged independent guard, and verifies current-boot
inhibition/quiescence under that recovery approval. Every six-target file must match its original
installed or before identity, and every predecessor/audit snapshot must match the old manifest.
Already restored targets are accepted only in this supervised branch. Conflicts stop restoration.
The original same-boot ordinary admission requirement is unchanged.

| Actual retained condition | Supported disposition |
|---|---|
| Valid old seal, current targets installed/before, Docker active and usable | Explicit `docker` recovery; original Docker-backed stop/inventory path. No new daemon activation. |
| Valid retained state, empty approved manifest container inventory, positively proven pre-Docker state | Explicit `pre-docker` recovery; no Docker RPC. |
| Partial restoration with all six identities positively accounted for | Same supervised path; reprove inhibition and stop state before continuing. |
| Successful restoration already recorded | Reuse only after the same current-boot proofs; never infer ready or ordinary admission. |
| Conflicting/partial seal, missing snapshot, unknown processes/custody, unavailable positive proof | STOP with guard/admission denial retained. No reset or manual restoration recipe. |

Pre-Docker eligibility requires masked Docker **service and socket**, terminal job/PID state,
complete cgroup evidence, reviewed vendor command and allowed drop-ins, no custom daemon roots,
protected empty default container storage, no runtime tasks, and two consistent global process
observations without container/shim/surviving workload evidence. The containerd unit must also be
terminal with an empty cgroup. Unknown accounting, active containerd, unrelated workloads, process
churn or inaccessible evidence are STOP. Missing Docker alone never means an empty inventory.
The helper rechecks this evidence after restoration; normal Docker rollback remains available.
Actual fifth-trial eligibility for this conservative path has not yet been observed.

Restoration retains guard and persistent admission denial. A protected completion receipt binds
the old seal/manifest, recovery approval, actual boot and proof mode. It grants no workload startup.
The historical absolute timer/override and original records are preserved unchanged as evidence.
An interrupted handoff is STOP, not permission to repair/reset the state directory manually.

### One ordered recovery and deployment procedure

The private successor supplies bounded observation commands, approval schemas and exact source
hashes. The following order is mandatory; each transition requires its stated acceptance.

1. **Offline review:** approve corrected source/inventory and the prospective candidate pair.
   Reconcile WP2 exact-code bindings separately; prior image acceptance is not approval of these
   new host controls. Confirm current credential/CRL/source rights and a fresh financial/exact UTC
   window with closure reserve. Historical EUR 2.00 / 0.75 reserve / 1.25 execution are not renewal.
2. **Recovery-aware boot:** separately authorize activation and expected `Persistent=true` catch-up.
   Boot may run the old timer/callback immediately. Obtain independent UID0 **returned results**;
   observe original journals, unit jobs, seal/state, six-file identities and kernel barriers before
   mutation. Treat observations taken while the callback is running as concurrent state.
3. **Supervised recovery:** only after original callback/engagement jobs settle, approve a current-boot
   recovery descriptor and candidate-only installation. Keep old canonical identities and snapshots.
   Run the candidate callback once as a bounded independent PID1 job, under the same rollback lock:
   `network_rollback.py recover /etc/polymind/recovery-approval.json`. Use the private exact command.
   Success requires six restored targets, quiescent application/updater, positive workload proof,
   ordinary table absent, current independent guard and the bound completion receipt. Reconfirm
   independent returned results. An unsupported state remains recovery-only and stops here.
4. **Separate fresh-deployment decision:** only a positively proven pre-Docker recovery has the
   implemented fresh handoff. Docker-backed recovery can restore, but retained container records
   require separate disposition before any fresh handoff. Do not delete/reload images or containers
   to manufacture eligibility. Approve a fresh deployment ID, policy/window, actual before-state
   rollback manifest, installed inventory and absolute override. Preserve old sources/manifest/
   snapshots/override in protected retained custody; do not overwrite historical approvals.
5. **Install held successor:** under explicit allowlisted authority install corrected canonical host
   controls and the six approved fresh inputs. Keep Docker service/socket masked, independent guard
   and runtime application/updater inhibitions. Daemon-reload and reprove terminal lifecycle. Run
   `network_containment.py prepare-successor` only with separately approved
   `/etc/polymind/readmission-approval.json`. It archives the old containment records intact, creates
   a fresh same-boot seal in `handoff`, and removes only exact owned application/updater inhibitions.
   Docker remains inhibited; all ordinary workload admission remains denied.
6. **Fresh closure binding and bootstrap:** check the fresh manifest using the canonical callback's
   `check`, then arm/verify the separately approved future absolute timer before actual enforcement.
   Preserve the old deadline as history; never move it to authorize the new attempt. Start the
   network service once. Require successful kernel transaction, input continuity, bootstrap/2,
   management-only membership, no application membership, and independent management/result
   receipts. On first failure retain enforcement, collect sanitized stage evidence and close;
   no automatic retry/deployment follows recovery.
7. **Explicit readmission:** `network_containment.py finish-successor` revalidates approval, the
   fresh callback/snapshots, same boot, full ordinary baseline, live management-only permissions,
   empty application membership and exact active future timer with more than five minutes remaining.
   It removes the independent guard only while the ordinary default-deny workload baseline is
   effective, then publishes `ready`. Interruption preserves admission denial. This is the only
   supported fresh handoff; do not delete the guard or change a phase manually.
8. **Conditional startup:** independently verify both ordinary admission checks, effective gates
   and restrictive-state result return before releasing Docker through its accepted gates. No
   unmask/start is used as a recovery proof. Reuse images, credentials, runtime inputs and trust only
   after actual continuity checks. Observe runtime mount/UUID and seven-database lifecycle; partial
   or unknown state is STOP. Fresh initialization requires its own explicit authority. Use the
   existing Redis/Chroma -> initialize-if-authorized -> check -> complete stack sequence above.
   Provider, Chat and independent execution remain disabled. Apply existing readiness/TLS/CRL/
   gateway/SSH destination acceptance; a bootstrap record alone is not application readiness.
9. **Closure:** allow and verify actual autonomous rollback, six-target restoration, effective
   containment, workload stop and independent results before deallocation whenever authorized
   financial/timing/safety boundaries permit. Preserve receipts, then independently confirm
   PowerState/deallocated and final spend. If boundaries force earlier closure, record rollback
   unverified and require retained-state reconciliation next time. Never extend the session.

No activation, transfer, recovery mutation, policy window, financial renewal, initialization or
operational acceptance is granted by this document. Operational Gate A remains **BLOCKED**.

### 22 December 2026 — B1 socket-contract successor

Use the private correction **v2** inventory for current helper/wrapper source identities; v1
remains immutable history. B1 was a service-shaped metadata requirement on `docker.socket`.
The fixed socket now requests exactly the existing common/cgroup fields plus `ControlPID`,
excluding service-only `MainPID`, `Restart` and `SuccessExitStatus`. The service schema is unchanged.
Missing required socket fields still deny proof; no unavailable field is synthesized as zero or
empty. Terminal lifecycle, zero ControlPID, recognized task accounting, bound cgroup identity,
actual mask correspondence and the full independent cgroup/process proof remain required.

This follows the [systemd v255 Socket interface](https://github.com/systemd/systemd/blob/v255/src/core/dbus-socket.c),
[Unit cgroup properties](https://github.com/systemd/systemd/blob/v255/src/core/dbus-unit.c), and
[systemctl property-output handling](https://github.com/systemd/systemd/blob/v255/src/systemctl/systemctl-show.c).
Sockets have a cgroup context; the kernel proof is retained. The corrected test fixtures supply
serialized replies through the real parser, including during pre-Docker restoration and fresh
handoff. Synthetic replies/kernel evidence do not establish actual guest eligibility or acceptance.

The ordered procedure above, approval schemas, policy profiles, timer, credentials, runtime lifecycle
and financial boundaries are unchanged. Only the helper pin, normal-wrapper pin and dependent
candidate bindings advance. No recovery, admission, financial or activation authority is granted.
