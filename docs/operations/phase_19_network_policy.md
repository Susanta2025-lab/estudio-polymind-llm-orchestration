# Phase 19 B03 IP containment candidate

This is the current B03 acceptance definition for the approved, bounded, single-operator
synthetic pilot. It supersedes the earlier hostname/SNI contract only within that scope.
No Azure installation, activation, inference, signing or spending is authorized here.
B03 remains UNRESOLVED; Operational Gate A remains BLOCKED; the VM remains operator-reported
DEALLOCATED. Exact validity bounds, decision records and separate operational windows remain
in operator custody outside Git. Scope expansion requires a new security decision.

## Acceptance contract

- Preserve the existing private VM, NSG, iptables-nft backend, Docker iptables driver,
  private management, internal services, Tailscale marks and Azure platform functionality.
- Enforce independent default-deny API, UI and host IP/port profiles. API may reach its
  approved identity addresses on TCP443. A separate current execution scope is required
  to add provider TCP443. UI may reach only its own identity addresses on TCP443.
  Gateway, Redis and Chroma have no direct Internet lane. Initial startup denies provider
  access. No unrestricted Internet443 exception is permitted.
- Root-controlled sets derive only from exact approved names using Azure recursive DNS.
  Validate A/AAAA, CNAME chains, TTLs and prohibited address ranges. Require provider
  addresses disjoint from the union of API/UI identity addresses at activation and every
  refresh. Failure to establish separation closes all application HTTPS profiles.
- Replace exact network hostname/original-destination validation with address provenance,
  actual destination membership and bounded validity. Network SNI/ECH rejection is deferred
  for this scope. This is IP/port containment, with no equivalent hostname assurance claim.
  Exact normal application endpoint validation and end-to-end TLS verification remain required.
- Retain identity, RBAC, provenance, independent execution permissions, credential custody,
  financial limits and UNKNOWN handling. This policy grants none of those authorities.
- Restrict DNS paths, alternative resolvers, DoT, QUIC, metadata, unauthorized private/AKS
  destinations and alternate interfaces. External application IPv6 remains denied.
- Kernel expiry must revoke permissions independently of updater survival, including both
  directions of established application flows. No established-flow forwarding shortcut may
  bypass destination membership. Failed updates and unknown attribution must deny.
- Default deny precedes Docker/application startup and persists through restarts. Require
  independent recovery, timed scoped rollback, fresh private access and persistence acceptance.
  Rollback to earlier networking leaves application workloads stopped.

## Implemented offline mechanism

The root-only `deployment/phase19/network_policy.py` owns only `table inet polymind19` and
is excluded from the application image. Its nftables hooks at priority -10 use the existing
nf_tables backend before iptables filter hooks; Docker remains on its iptables driver.
No vendor chain is changed. Its accepts still require later Docker/vendor permission;
its drops cannot be overridden by later accepts. Bootstrap rejects flow offload.

Compose gives API and UI separate named egress bridges, retaining internal backend/frontend
bridges. The root updater selects Docker topology fields without environment/credential
contents, validating reviewed images, labels, running state, users, capabilities, read-only
roots, routing restrictions, attachments and exact endpoint inventories. Bindings combine
bridge, source MAC and source IPv4, independently of the shared UID. Unknown or additional
endpoints close admission; recreation/readdressing requires new validated bindings. This
assumes trusted root/Docker custody, retained capability restrictions and no workload access
to Docker or host management sockets.

The program uses system Python and supported `nft`, `docker` and `dig` binaries. `dig` parses
DNS wire data; the program validates bounded records including negative TTLs. DNS question
content is not inspected. No proxy, TLS intermediary or new Azure infrastructure is added.
No host packages were installed by offline engineering. The maintained DNS-client dependency
must be verified or separately installed under the future installation authorization.

Sets and profile chains update in one nft transaction. Timed entries have at most 60 seconds'
freshness, shortened by TTL/window bounds and a transaction margin. Kernel absolute deadline
checks prevent delayed updates from extending DNS/window authority. Trusted UTC/PHC0 remains
required. Application permissions are withdrawn before resolution, with no last-known-good
renewal on failure. Private root-only provenance lives under `/run/polymind-network`.
Kernel denial logging is rate limited to connection metadata; updater logs are fixed status
messages. No credential, payload or DNS question logging is introduced.

## Independent rollback containment

`network_containment.py` owns only `inet polymind19_rollback`, independently of the
updater's `inet polymind19`. Its terminal drops cover both directions of workload forwarding,
existing flows, DNS and workload-to-host input on the root-controlled `pm19-*` bridges.
Same-bridge internal IPv4 shutdown traffic remains subject to other applicable rules;
workload IPv6 remains denied. A later accept or stale permission-set transaction cannot undo
a terminal drop in the independent table. Root/Docker custody and reviewed bridge naming
remain trust assumptions; this does not constrain arbitrary privileged host manipulation.

Persistent state resides under root:root 0700 `/var/lib/polymind-network-rollback/containment`.
The lock, seal and state are root:root 0600 regular single-link files. Strict schemas bind
the deployment identity, installed helper, both admission gates and the provisioning boot.
Exclusive preparation never overwrites an established or partial deployment. Missing,
corrupt or incorrectly owned state cannot authorize admission. Durable filesystem intent
and kernel installation are separate operations; success requires their acknowledgement.

| Phase | Meaning |
|---|---|
| `ready` | Exclusively provisioned, reviewed state in the provisioning boot. |
| `active` | Rollback containment engaged or required. |
| `stopped` | Successful shutdown/restoration proof; independent guard retained. |
| `retired` | Conservative retirement tombstone; normal admission remains prohibited. |

There is no automatic transition back to `ready`. Any boot identity change requires
supervised recovery and restores denial before normal workload admission, including a
reboot before the first rollback. A reboot test can therefore terminate the usable deployment.
Do not clear state or bypass a gate to continue acceptance testing.

Install the same reviewed `docker-containment.conf`, root:root 0644, at both
`/etc/systemd/system/docker.service.d/polymind-containment.conf` and
`/etc/systemd/system/polymind.service.d/polymind-containment.conf`. These persistent
`ExecStartPre` checks differ from the ordinary Docker dependency drop-in
`docker.service.d/polymind-network.conf`. Both persistent gates survive normal restoration.

The helper retries lock acquisition for up to five seconds. Ordinary contention denies the
attempt without inventing rollback intent; it never grants admission without a state check.
Explicit engagement that exhausts this wait attempts independent kernel denial but reports
failure until persistent engagement can be acknowledged. External helper operations share
an eight-second budget; callers allow 15 seconds. The independent engagement job and exit
hooks provide recovery attempts. Filesystem persistence and an nft transaction are not atomic.

All three network/rollback units retain `ProtectSystem=strict` and use the optional exact
write path `ReadWritePaths=-/var/lib/polymind-network-rollback/containment`. This lets a
missing directory reach the recovery helper without making its parent broadly writable.
The helper may establish volatile denial while reporting persistent-state failure. It does
not manufacture a fresh `ready` state. Other namespace/setup failures can still prevent
execution. An unsatisfied callback `ConditionPathExists` skips execution and its exit hook.
Actual PID1 behaviour remains an installation acceptance requirement.

## Future installation and rollback

This sequence is conditional on the operator-custodied successor procedure and supplemental
artifact approval. It authorizes no activation, transfer, installation, signing or spending.
Earlier procedures retain their historical scope; use this ordering for corrected controls.

1. Review the corrected host-control identities, both gates, rollback v2 requirements and
   changed documentation. Preserve unrelated accepted image, credential, source and financial
   approvals within their validity. Complete the manual Git checkpoint and exact-commit CI,
   then obtain separate A1/A2 scope, UTC cutoff, cost and recovery authorization.
2. Before enforcement, verify fresh independent Azure Agent/root recovery, pinned private
   SSH access, narrow management/platform dependencies, routes, free bridge/CIDR allocations,
   Docker driver, nft support, no offload, DNS tools, storage, clock and Compose support.
   Preflight complete service-stop proof on the actual systemd/cgroup implementation.
   Require `inactive`/`failed`, `MainPID=0`, `ControlPID=0`, `TasksCurrent=0`; missing or unknown
   task counts are a STOP condition, including `[notset]`, `[not set]`, `n/a` and `infinity`.
   Test missing-state recovery only through a separately reviewed isolated negative-test
   procedure; never delete established containment state to reproduce it.
3. Transfer only separately approved artifacts through the private authenticated route.
   Verify archive and destination image identity mapping, source continuity and installed
   helper hashes. Use the approved vendor-pinned Compose attachment; repository template tags
   alone are not runtime image identity proof. The archive and historical layers remain
   restricted, including contents hidden from the effective filesystem. Do not publish the
   archive or transfer the complete private evidence directory.
4. Keep application workloads and dedicated Docker/socket admission stopped and inhibited
   during installation. Verify no unrelated Docker workloads or automatic start source can
   interfere. Capture the six allowlisted before-states and audit-only vendor snapshots.
   Install the reviewed controllers, units, both persistent gates and private configuration
   without starting services. The ordinary Docker dependency must be absent in the first-install
   before-state; an existing dependency or established containment requires separate recovery.
5. Assemble the actual rollback v2 manifest with current callback/helper/engagement-unit/gate
   hashes, six installed hashes, protected snapshots, audit hashes and actual container inventory.
   Exclusively prepare containment from that reviewed manifest; verify its seal/state and gate
   identities. Only then can callback `check` validate its seal-dependent binding. Approve and
   arm the absolute rollback timer before ordinary firewall bootstrap or workload admission.
   Do not infer permission from a template, an empty directory or a self-consistent old manifest.
6. Verify timer conditions, next trigger and independent recovery. Start the network service
   before releasing Docker admission; it installs empty default deny before Docker. Require
   correct ready-state gate checks and current DNS/profile/attribution proof before any disabled
   application startup. Keep provider false, independent execution reference null, Chat and
   execution disabled. Populate API/UI CIDRs and old environment fields only through separately
   reviewed configuration; no broad DNS, HTTPS, private-network or service-tag fallback.
7. Complete nonterminal acceptance first: workload attribution/recreation, IP/port separation,
   provider denial, expiry, management and ordinary restart behaviour. Schedule terminal rollback
   and reboot checks explicitly. A retained-guard reboot and a ready-state reboot are different
   evidence; completing one does not prove the other. Further workload testing after a terminal
   transition can require fresh authorized provisioning. Never automatically reset state.
8. Begin closure early enough to prove shutdown, preserve evidence and achieve verified VM
   deallocation by the hard cutoff. The final 30 minutes of the maximum 150-minute allocation
   are reserved for closure/contingency. Kernel expiry and rollback do not deallocate the VM,
   settle charges or extend other approvals. Keep the independent guard through normal closure.

The callback starts the independent engagement job and requires containment acknowledgement
before withdrawing application sets. Host HTTPS/UDP profiles are not initially flushed.
It masks/disables application startup, requests asynchronous application stop, validates Docker
inventory/ownership, suppresses restart policies, and stops/verifies containers. It then joins
the application stop job synchronously and obtains the shared complete service proof **before
any restoration**, including files used by Compose `ExecStop`.

After that proof it restores only the ordinary Docker dependency and reloads the graph before
stopping/proving the updater. It repeats application withdrawal, restores the remaining reviewed
files, and rechecks workload inventory and application stop proof. Only then may it remove
`inet polymind19` and record `stopped`. `inet polymind19_rollback`, persistent state and both
gates remain. Normal success never restarts applications or clears containment.

The callback retains its 180-second command budget and 210-second service start timeout.
Its synchronous stop has a 60-second ceiling clipped to the remaining total; it is not another
unconditional 90-second wait. Incomplete proof preserves containment and files not yet eligible
for restoration. The failure path requests updater stop only after complete application proof,
avoiding a Docker dependency cascade while shutdown still needs its daemon/configuration.
Unknown ownership, recreation, failed restoration or unavailable Docker requires independent
recovery. Vendor snapshots are never globally replayed.

The source timer's relative ten-minute default is not an approved installed deadline. The
private override must clear `OnActiveSec`, set the approved absolute UTC `OnCalendar` and
`Persistent=true`; reboot must not extend it. Keep the original deadline during acceptance.
Independent engagement has 30-second start/15-second stop limits; the callback exit hook has
15 seconds. Budget for failed jobs and independent recovery, not just normal callback duration.

Explicit retirement is separate from rollback: it requires the completed state, stopped
application/updater/engagement/callback/Docker services with complete zero-task proof, inactive
Docker socket, no `pm19-*` interfaces and intact persistent gates. It retains a retired tombstone
and never reopens admission. It is not required for normal deallocation and needs separate
applicable authorization. Do not remove the last barrier to force a successful acceptance.

Management must be verified in each state. The independent guard adds no host OUTPUT
exceptions; existing host policy governs management before restoration. Removing the ordinary
table changes that boundary to the restored/vendor rules, so identical management restrictions
must not be assumed. Preserve narrow private access and independent Agent recovery throughout.

## Verification boundaries

Offline verification uses cached network-none maintenance fixtures, synthetic endpoints,
read-only source mounts and bounded temporary namespaces. Existing fixture-only capabilities
are NET_ADMIN, SYS_ADMIN (child namespaces), NET_BIND_SERVICE (mock ports) and CHOWN (negative
custody tests). No application privilege or host firewall change follows from these tests.
The verification runners perform no downloads or installations.

Coverage includes original policy/expiry/attribution cases, stale and late updater commits,
established-flow denial, interrupted callbacks, state custody, bootstrap/reboot models,
workload recreation, scoped cleanup, bounded real flock contention and missing-state recovery.
Rollback tests execute nft/file behaviour with synthetic Docker/systemd replies. Collection
is distinct from execution; independent static review is distinct from test execution.

Actual Azure acceptance still requires real systemd namespace/hook/task-accounting behaviour,
Docker identities and stop jobs, both gate admissions, absolute timer/reboot persistence,
real DNS TTLs and address disjointness, narrow management and independent Agent recovery.
A supported procedure or passing fixture does not establish those operational facts.
B03 remains UNRESOLVED; Gate A remains BLOCKED until separately authorized acceptance.
