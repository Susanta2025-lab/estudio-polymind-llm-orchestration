# B03 deployment integration successor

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
The callback, five service/timer definitions, gate/drop-in sources, receiver, runtime Python,
and accepted application/vendor images are unchanged. Use the new reviewed inventory, never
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
