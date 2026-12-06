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

## Future installation and rollback

These are prerequisites for a separately authorized window; none were executed on Azure.

1. Reapprove candidate source/image, rendered Compose/environment, root program/units and
   affected package-integrity references. Preserve accepted WP2 packages and authority state.
   Recheck credential, source, financial and independent execution validity separately.
   Keep execution and Chat disabled.
   Existing WP2 environment outputs lack the new API/UI egress CIDR variables; prepare a
   separately reviewed supplement/replacement with new integrity references, without rerunning
   financial or credential preparation. The WP2 procedure fingerprint includes Compose but
   is not a complete application-image or host-policy attestation.
2. Verify actual private access, NSG/AKS isolation, Docker driver, nft support, absence of flow
   offload, free subnets/bridge names and Compose `gw_priority` support (2.33.1 or later).
   Preserve protected vendor rule snapshots. No broad service-tag or Internet443 fallback.
3. Before any guard, prove fresh independent Azure Agent recovery and arrange a root-owned
   timed rollback. Exact Agent extension/result-storage, Tailscale control/DERP, peer/UDP-port
   and platform-interface dependencies are installation prerequisites, unverified offline.
   Prove recovery when the updater dies and management addresses expire. Stop if dependencies
   cannot be closed narrowly; a conditional template does not demonstrate recovery.
4. With application workloads stopped, install reviewed root-owned code/units and a 0700
   policy directory with a 0600 single-link non-symlink policy. The example is deliberately
   invalid. Supply approved names, image IDs, exclusions, enrolled peer, actual interface,
   policy validity and a shorter authorized window. Match the provider name to its separately
   approved application endpoint; leave provider access false. Keep private records outside Git.
5. Install `polymind-network.service`, its Docker drop-in and the updated `polymind.service`.
   Verify dependencies before enabling. Bootstrap installs empty default deny before Docker;
   missing DNS or workload identities cannot open a startup interval. Validate actual DNS
   separation, then start disabled services. Cancel timed rollback only after fresh SSH and
   independent recovery pass. A provider lane still needs separate execution authorization.
6. At cutoff, stop application services, withdraw sets and deallocate under the separate
   operational authorization. Policy expiry does not deallocate the VM or settle costs.

Rollback uses the independent root-only `network_rollback.py`, service and timer under
`deployment/phase19`. Install the callback under root custody, outside the application image,
with a 0700 snapshot directory and a 0600 manifest derived from the deliberately invalid
`network-rollback.example.json`. Record callback identity, protected before-state snapshots,
exact installed hashes, captured container IDs and audit-only vendor-rule snapshots. The
allowlist covers only PolyMind units/drop-in, Compose/environment and network policy; never
credentials, authorities, Tailscale or Azure files. `check` validates custody and hashes without
changing services or rules. Arm only after it passes, before the first enforcement change.

The timer defaults to ten minutes after activation. For reboot acceptance, install a separately
reviewed private timer drop-in clearing `OnActiveSec`, setting an absolute approved UTC
`OnCalendar` deadline and `Persistent=true`. Reboot must not extend the deadline. The callback
timer uses explicit local-filesystem/shutdown ordering without automatic time-sync waits;
trusted PHC0/UTC correctness remains a prerequisite. The callback
has a 180-second command budget and a 210-second service timeout. It has no SSH, network,
Docker-service or updater startup dependency; Docker control uses the local Unix socket.

The callback masks/disables application startup, disables project-container restart policies,
stops and verifies all selected workloads (including PID/restarting state), then removes the
owned Docker dependency before stopping/verifying the updater. It withdraws the owned timed
sets, restores only hash-verified PolyMind before-state files, and removes only the owned
`inet polymind19` table after stop proof. Runtime masks remain and the application stays
disabled. Vendor snapshots are audit evidence and are never globally replayed. Docker,
Tailscale and Azure-owned rule tables are preserved. No application restart is performed.

If the local Docker daemon is unavailable, ownership/stop/restart-disable proof fails, new
workloads appear, snapshots change, or the updater cannot be stopped, retain the guard and
use independent recovery. The callback does not detach Docker's guard dependency or start
an unavailable daemon without workload stop proof. At error it attempts updater stop and
set withdrawal; it never deliberately removes the owned guard on the error path. Local
service/kernel control failure may require the separately proven recovery authority.
Verify private access and retain protected incident/update metadata.
During normal operation, loss of the required guard service also stops dependent Docker and
application services; kernel rules remain installed. Treat that event as a supervised recovery,
not an automatic application restart. The dedicated host must have no unrelated Docker workloads.

## Verification boundaries

The opt-in wire tests run in a cached maintenance image with `--network none`, child network
namespaces, synthetic DNS/origins and read-only public source/tool mounts. Only the fixture
receives NET_ADMIN, SYS_ADMIN (child namespaces) and NET_BIND_SERVICE (mock ports). Application
privileges are unchanged. No host firewall or existing Docker network is modified.
`maintenance/phase19/run_network_verification.py` accepts explicit cached tools/image and
performs no downloads or installations.

Wire coverage includes separation, initial provider denial, direct sockets, internal paths,
wrong bridge/MAC/source and readdressing, host/metadata isolation, DNS/DoT/QUIC/IPv6 paths,
CNAME rotation, overlap/failure, updater death, relative/absolute expiry, established-flow
revocation, repeated bootstrap, vendor-chain preservation and scoped rollback. Topology
validation uses synthetic Docker records. These fixtures do not prove production Docker
identity, Azure connectivity/recovery, reboot ordering or Tailscale restart behavior.

B03 operational acceptance requires actual reviewed containers and recreation, images/mounts,
both IP families and alternate routes, allowed/denied destinations, real TTLs and separation,
updater/Docker/Tailscale restart, established-flow expiry, disabled provider lane, private UI/SSH,
Agent recovery, targeted reboot ordering and scoped rollback. Keep Gate A blocked on failure.

Focused rollback checks use `maintenance/phase19/run_rollback_verification.py` with the cached
maintenance image/tools and a disposable network-none namespace. Snapshot/file/nft behavior
is executable; Docker/systemd state is synthetic. They do not prove real guest stop state,
timer firing, persistence or recovery. Actual arming, cancellation, updater failure, Docker
availability and reboot/cutoff behavior remain mandatory operational acceptance checks.
