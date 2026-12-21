# Phase 19 B03 IP containment candidate

Current gateway correction: see the [20 December compatibility assessment and accepted targeted
wire result](#production-gateway-correction--targeted-wire-validation). Historical acceptance
and recovery procedures below remain unchanged in scope.

This is the current B03 acceptance definition for the approved, bounded, single-operator
synthetic pilot. It supersedes the earlier hostname/SNI contract only within that scope.
No Azure installation, activation, inference, signing or spending is authorized here.
The targeted Hyper-V namespace component is PASS; B03 production/Azure operational acceptance
remains UNRESOLVED. Operational Gate A remains BLOCKED; the Azure VM retains its historical
operator-reported DEALLOCATED status, without a fresh query. Exact validity bounds, decision
records and separate operational windows remain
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
freshness, shortened by TTL/window bounds and a transaction margin. External HTTPS profiles use
kernel absolute deadlines against delayed DNS/window permission updates. Trusted UTC/PHC0 remains
required. External application permissions and API/UI bindings are withdrawn before resolution, with no
last-known-good renewal on failure. The gateway set retains its existing short kernel timeout
until the complete replacement transaction; it is not withdrawn at the beginning of each cycle.
Private root-only provenance lives under `/run/polymind-network`.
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
   Require terminal inactive/dead or failed/failed, zero MainPID/ControlPID, no pending job,
   verified inhibition and independent recursive cgroup absence. Exactly `[not set]` can use
   this kernel proof; it is never zero. Positive, malformed, missing or duplicate accounting
   fails closed. Follow the guest preflight below before production archive transfer.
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
   before releasing Docker admission; it installs empty default deny before Docker. This is the
   separate REAL firewall stage, after harmless systemd preflight. Require successful bootstrap,
   actual policy-derived immutable table validation and a fresh version-2 acknowledgement before
   `admit-network` can return `bootstrapped`. Record exact installed policy/program identities and
   validated enforcement identity in private trial evidence. Run the unchanged admission checks
   while Docker/application remain stopped; a successful ready check alone is insufficient. Verify
   missing/altered-table and stale-input rejection only through the separately approved isolated
   firewall validation plan, never by dismantling production protection. Require correct gate checks and current DNS/profile/attribution proof before any disabled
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
It publishes exact runtime inhibition drop-ins for both services and a persistent updater gate,
retains runtime masks for later approved absence, disables both services, reloads and verifies
PID1's loaded configuration. It then requests asynchronous application stop, validates Docker
inventory/ownership, suppresses restart policies, and stops/verifies containers. It then joins
the application stop job synchronously and obtains the shared complete service proof **before
any restoration**, including files used by Compose `ExecStop`.

After that proof it restores only the ordinary Docker dependency and reloads the graph before
stopping/proving the updater. It repeats application withdrawal, restores the remaining reviewed
files, and rechecks workload inventory and both application/updater stop proofs. Only then may it remove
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

Explicit retirement is currently refused as `UNSUPPORTED_RETIREMENT_PROOF`: the compatibility
proof covers only the application and updater, not the callback/engagement/Docker/socket
lifecycle needed to remove the last independent barrier. Retirement remains deferred and
requires a separate reviewed implementation and authorization. Normal deallocation retains
containment. Do not remove the last barrier to force successful acceptance.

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


## Systemd 255 lifecycle and shutdown evidence

The runtime mask command alone cannot inhibit a definition installed in `/etc/systemd/system`.
Rollback therefore atomically publishes root-owned 0644 files at:

- `/run/systemd/system/polymind.service.d/99-polymind-rollback.conf`.
- `/run/systemd/system/polymind-network.service.d/99-polymind-rollback.conf`.

Each contains a non-trigger `ConditionPathExists=!/var/lib/polymind-network-rollback/containment/state.json`
and `Restart=no`. The marker is the existing sealed persistent state file. It survives callback
success, failure, timeout, RuntimeDirectory cleanup and daemon-reload. No new persistent containment
state or seal/manifest schema is introduced. No existing foreign file is overwritten. A partial failure keeps containment and
prevents restoration; the callback's exit hook remains independent.

The updater main unit uses the helper's read-only `admission-condition`. Only valid same-boot
ready state with no independent guard permits admission. Every normal denial exits 1, so systemd
skips bootstrap/watch without marking condition failure as a service failure. Systemd also invokes
ExecStopPost on condition denial: `updater-stop-post` skips withdrawal for SERVICE_RESULT=exec-condition;
on normal shutdown it execs the existing policy withdrawal command. Abnormal infrastructure
failures can still be failed service starts; ordinary systemd rate limits remain applicable.

Rollback also publishes `/etc/systemd/system/polymind-network.service.d/polymind-containment.conf`,
containing the same admission condition and `Restart=no`. This deliberately survives ordinary unit
restoration: a loaded original updater may lack the new condition. The persistent gate denies
active/stopped/retired, invalid/missing state, boot mismatch and lock contention even after runtime
files disappear on reboot. Its exact bytes are checked by the sealed helper; they are generated
by the reviewed callback, outside the restored-file inventory, without a manifest/seal schema change.
The generated gate resets inherited ExecCondition and SuccessExitStatus lists before installing
one unprefixed condition and Restart=no. Original restored fragment bytes remain unchanged;
the supported restoration contract deliberately normalizes these effective settings. Earlier
failure-ignore conditions or successful-denial statuses cannot bypass the generated condition.
Unexpected later drop-ins are refused before restoration. The helper also requires PID1's loaded
SuccessExitStatus list to be empty. This generated control requires prospective approval; never
remove it to resume work.

Ready containment alone does not establish ordinary firewall bootstrap. The persistent Docker
and application gates retain `admit` and additionally require `admit-network` as an unprefixed
ExecStartPre. They reset SuccessExitStatus so restored settings cannot reclassify either failure.
Before an attempted bootstrap, the policy program captures bounded trusted policy bytes and parses
that exact snapshot. Its entrypoint compiles and executes captured root-owned program bytes, so
application and generation use the recorded program source, independent of a later pathname read.
It clears the old acknowledgement, obtains a deployment/boot context and checks input continuity
before and after applying the captured policy. Applied hashes travel only over bounded stdin to
recording; a late read cannot silently substitute another policy/program identity.

The helper requires its embedded reviewed program SHA-256 BEFORE compiling any program snapshot.
That binding is protected by the helper's existing seal identity; an unrelated replacement module
is never executed as authority. It reconstructs expected enforcement with that program's existing
`rules(doc)` generator. It compares the complete observed table from `nft -s -t -y -T list table`
against that authority before recording or admitting. This single generator supplies policy-derived
hooks, chain types/priorities/policies, set types/flags/default timeouts, all 51 immutable rules,
management peers, interfaces, ports and window guards. Every chain's immutable rule ordering is
preserved. Missing, duplicate, altered, additional or unsupported objects/rules refuse proof.
Observed kernel data never becomes its own unvalidated reference.

The bounded text parser normalizes only printer equivalents: whitespace/statement separators,
known quoted interface/log values, UTC versus numeric timestamps, duration units, unordered literal
sets/conntrack states, numeric handle suffixes and counter values. Rule actions, log levels and all
other expression tokens remain checked. Terse output omits mutable set elements; DNS/topology and
element TTL validation remain the existing updater's responsibility. A live/reply chain is variable
ONLY when empty or containing exactly the COMPLETE rule generated by `replace_sets`, with the
correct profile set, direction, protocol, ports, state, action and bounded absolute time guard.
Comments, chain names or partial matches cannot exempt an accept bypass. Disabled-provider,
overlong/out-of-window or extra dynamic permissions fail closed. Unknown nft printer dialects
remain unsupported pending guest observation; verification does not call nft check/apply.

The volatile record remains `/run/polymind-network/bootstrap.json`, root:root 0600 below the existing
0700 RuntimeDirectory. Its version is now `phase19-bootstrap/2`, with the same id/boot/policy/program/
baseline fields. Version 1 is explicitly rejected; it did not establish the required correspondence.
Only a fresh successful validated bootstrap may publish version 2. Recording and admission recheck
current protected bytes, pinned-file identities and containment/boot context after kernel observation.
Publication failure removes the attempted partial record. A missing/foreign table, changed baseline,
stale/partial record, unavailable lock or changed input/state denies admission without withdrawal.
A skipped updater cannot manufacture the acknowledgement, even if its lock later becomes available.
The standalone `admit` and both gate bytes are unchanged by this correction.

There is no supported hot publication of policy or program inputs. Operators must retain independent
containment, stop the updater/application and follow reviewed replacement and successor admission
procedures. The rollback writer restores policy only after the existing terminal phase and complete
shutdown checks. The parent never holds the containment lock while invoking a child; the child holds
it through validation/publication. Stable snapshots and repeated identity/byte checks detect observed
changes, but do not claim atomic exclusion of an independently malicious root performing arbitrary
replace-and-restore races. The reviewed installed policy program is an existing trusted host control,
not a caller-selected imported module. Its helper use is bound to the exact snapshot and applied hash;
program replacement requires a matching reviewed helper digest plus prospective inventory/installation approval. Manifest/seal schemas and
generated controls remain unchanged; helper/program identities and the volatile version must be
reconciled prospectively.

For ordinary loaded units after each relevant daemon-reload, the helper checks Id, loaded fragment,
NeedDaemonReload=no, the exact allowlisted DropInPaths, trusted file bytes and effective Restart=no. Unexpected global,
higher-precedence, later-ordered or reset-capable drop-ins are refused rather than guessed safe.
The known application gate contains no condition reset. The runtime condition is an ANDed false
start condition; stopping an already-running service still invokes its legitimate stop hooks.
Already-running or queued activation is superseded by the scoped stop request and synchronous
join. Terminal proof refuses every pending Job and every nonterminal substate. No unrelated jobs
are canceled. `systemctl show --all` in version 255 prints `Job=` for D-Bus job ID zero; a numeric
job is not accepted. The explicit `--all` is required so empty fields cannot disappear.

`check-stopped` remains restricted to the two service names and prints exactly `stopped` on success.
It uses strict duplicate-free complete properties and two identical lifecycle snapshots. It does
not require TasksAccounting as evidence: enabled accounting is not a measurement. Exactly zero
or `[not set]` still requires a trusted kernel proof; all positive counts block acceptance.
The fixed canonical paths are `/system.slice/<allowlisted service>`, bound to Id, Slice,
PID1's unified hierarchy and the trusted loaded definition. This also covers a oneshot whose
cgroup was already pruned before stop. The masked approved-restoration case may have lost Slice;
only its preceding transaction context can supply that binding.

The reader opens only its own PID, cgroup and user namespace descriptors. It verifies nsfs magic,
NS_GET_NSTYPE and Linux's reserved initial-namespace inode identities (Linux 7.0 UAPI nsfs.h).
Private namespaces have dynamically allocated identities and are refused. No PID1 namespace
symlink is dereferenced, so commoncap ptrace restrictions do not require CAP_SYS_PTRACE. It also
requires real root-mounted procfs, an unambiguous single NSpid, no substituted evidence submount,
PID1 systemd in `/init.scope`, cgroup2 magic, root-mounted unified hierarchy and matching manager
cgroup device. Different mount namespaces are allowed; nested mounts, hybrid/v1, unknown reserved
identities, unsupported procfs views or unreadable interfaces refuse proof. It pins no-follow directory FDs, validates mount IDs/device/inodes and
uses bounded reads. Existing groups require recursive cgroup.events populated=0 and no contradictory
pids.current when available. Only final-component ENOENT below a verified accessible system.slice
can establish removal. Parent/mount failures, symlinks, permission errors, disappearance during a
proof or recreation fail closed. Final lifecycle, cgroup and containment context are revalidated.
No host scan or cgroup write occurs. Independently malicious root/task migration remains outside
the trusted-root/privileged-Docker custody assumption; two snapshots alone do not eliminate races.

Before any restoration, both relevant services must have their synchronous stop joined and proven
at their respective existing ordering points. The helper's internal stdin context binds deployment,
boot and expected definition; the callback sets prior=true only after exact successful acknowledgement.
Approved absent originals require a verified effective runtime mask, actual absence of the installed
local definition, the prior proof in the same callback transaction, terminal lifecycle and kernel
proof. On this narrowly bound masked path only, NeedDaemonReload=yes is not used as configuration
loading evidence: systemd v255.4 can recommend reload for a mask with retained drop-ins. The helper
instead requires the trusted /dev/null runtime mask and matching PID1 fragment, exact retained
expected drop-ins/bytes, persistent gate integrity and Restart=no. Two inhibition observations pin
the mask identity; shutdown still requires quiet() and its independent kernel proof. Unbound masked
units reject with UNBOUND_MASKED_UNIT before reload/status faults; quiet() still rejects nonterminal
state first. Malformed restoration contexts fail before either predicate. Loaded units retain their
configuration-error precedence. No general reload bypass or new rollback authority is introduced.
Unexpected not-found is always refused. Loaded originals must match their approved before hash. No stopped token is persisted. Repeating rollback after definitions were restored refuses
without recreating files; use supervised recovery. Independent containment remains terminal.

Helper filesystem and command observations share eight seconds after lock acquisition; lock wait
remains five seconds, internal context-pipe readiness is bounded to 0.5 seconds and the outer helper
ceiling remains 15 seconds. The Runner retains its cumulative 180 seconds, 60-second clipped app
join and 210-second callback timeout. There are six inhibition and four shutdown helper calls on
normal success; maximum individual waits are not additive new authority. Exhaustion stops safely.
No sandbox capability, address-family, filesystem or privilege restriction was relaxed.

## Non-executed guest compatibility preflight

This procedure is **not authorization to activate Azure**. Run only after independent implementation
review, prospective artifact reconciliation and a newly authorized guest window with independent
recovery. Complete it before production archive transfer or firewall installation. No production
state, containers or nft rules are used. Only the reviewed public helper and
`tests/phase19_shutdown_guest_probe.py` are transferred first. Verify their approved SHA-256 values
and root custody before execution; do not transfer the private report or protected payloads.

The probe uses eight fixed dedicated names, private synthetic state and actual kernel/manager reads.
Before creating anything, it checks PID1's UnitPath, vendor/generated/transient/alias identities,
loaded units and pending jobs. Ambiguous responses or occupied names abort. A same-boot random
transaction binds exact definition bytes, file device/inode, descriptions, FragmentPath and loaded
drop-ins. Every lifecycle operation authenticates all fixture identities first; cleanup cannot stop
foreign or partially authenticated units. The final reload occurs only after authenticated cleanup.
It injects independent-firewall presence and a harmless enforcement representation, and captures
policy-withdrawal exec requests. No production firewall or containment state is used. It tests real
systemd dependency/admission ordering and reader compatibility. The fixture explicitly substitutes
both input validation/semantic authority and enforcement fingerprinting; it cannot close R05 or attest
actual nft correspondence. Real firewall installation must later use the UNMODIFIED production
reader, reviewed inputs, a fresh version-2 acknowledgement and both dependent gates.
An empty systemd-owned slice and a harmless child service test existing empty/recursive-populated
kernel evidence without direct cgroup creation/writes. Production CLI unit allowlisting is unchanged.

Use a new empty `/run/b03-shutdown-proof-v2`, root:root 0700, created exclusively. Place the reviewed
probe there as `probe.py` and helper as `network_containment.py`, both root:root 0644. Refuse existing
workspace, fixture unit, drop-in or mask names; never overwrite or use --force. Keep the two input
files' hashes in private trial evidence. Execute the following small blocks individually, recording
UTC, outputs, return codes and elapsed times. Any unexpected result is a STOP condition.

```sh
timeout 5s systemctl --version
timeout 5s systemctl show -p DefaultTasksAccounting
timeout 5s findmnt -rn -t cgroup2 -o TARGET,FSROOT,FSTYPE,MAJ:MIN
```

Require the expected package/hierarchy and record actual accounting. The probe additionally verifies
PID1/namespace/mount correspondence, cgroup filesystem identity and the exact no-job rendering.
Run from an authorized root shell:

```sh
timeout 30s python3 -I /run/b03-shutdown-proof-v2/probe.py prepare
timeout 30s python3 -I /run/b03-shutdown-proof-v2/probe.py reload
timeout 40s python3 -I /run/b03-shutdown-proof-v2/probe.py dependency
timeout 30s python3 -I /run/b03-shutdown-proof-v2/probe.py start
```

The dependency stage first holds the synthetic lock until the prerequisite is skipped, then releases
it before dependent admission. A harmless Requires/After dependent must fail without executing
its startup marker. It then verifies ready-state bootstrap permits that marker. Both subsequent
fixture starts must actually produce their bootstrap markers. Then:

```sh
timeout 30s python3 -I /run/b03-shutdown-proof-v2/probe.py active
timeout 60s python3 -I /run/b03-shutdown-proof-v2/probe.py exec-condition
timeout 30s python3 -I /run/b03-shutdown-proof-v2/probe.py inhibit
```

The active stage records actual pre-stop ControlGroup/Slice/InvocationID and requires active rejection.
Exec-condition tests actual ready admission followed by denied active/stopped/retired fixture
starts before runtime inhibition is installed, captures SERVICE_RESULT=exec-condition and verifies
that the real helper wrapper requests no withdrawal, bootstrap or watch operation. Only private
synthetic fixture phases are changed; no production state is initialized or reset.
Inhibit installs exact runtime drop-ins against local `/etc` fixture definitions, retains masks,
suppresses restart and verifies loaded configuration. It uses synthetic active containment only.

```sh
timeout 30s python3 -I /run/b03-shutdown-proof-v2/probe.py stop
timeout 30s python3 -I /run/b03-shutdown-proof-v2/probe.py stopped
```

Require successful synchronous stops and actual complete acceptance; preserve printed TasksCurrent,
Job, ControlGroup and classification for each service. In particular capture actual `[not set]`
in at least one fixture; the probe stops if the unavailable-accounting branch was not reproduced.
The stopped reader must report verified empty or removed groups, never an unknown-as-zero result.

```sh
timeout 30s python3 -I /run/b03-shutdown-proof-v2/probe.py restored-status
timeout 60s python3 -I /run/b03-shutdown-proof-v2/probe.py kernel
timeout 60s python3 -I /run/b03-shutdown-proof-v2/probe.py lifetime
```

Restored-status adds SuccessExitStatus=1 42 255 SIGTERM and an ignored ExecCondition to the owned
fixture fragment, temporarily removes only its owned runtime false-condition, reloads and requires
the persistent gate to deny startup with an empty effective success-status list and no bootstrap
marker. It then restores exact owned bytes and inhibition. No production before-state is read.
Kernel creates only systemd-owned dedicated slice/child fixtures, requires an existing empty group,
then rejects populated descendants and accepts emptiness after child stop. Lifetime runs the reader
under the exact CAP_NET_ADMIN bounding set and NoNewPrivileges, verifies CapEff/CapPrm/CapBnd,
and uses the real corrected reader with a separate exact fixture-state write path. Production
write paths absent before installation are marked optional in this fixture; no production sandbox
is weakened. It tests successful, failing and timed-out RuntimeDirectory cleanup, then requires the
marker/drop-ins to survive. It requests starts again: systemctl may return success for skipped units,
but no new bootstrap marker, watch process, PID or lifecycle activity may appear. This is the actual
activation-rejection gate, not a command-return shortcut.

```sh
timeout 40s python3 -I /run/b03-shutdown-proof-v2/probe.py absent
```

This obtains preceding successful proofs in one process, removes only approved fixture definitions,
reloads, verifies effective masks and bound absence, and rejects an unbound masked recheck. The real
unchanged helper cannot accept arbitrary fixture names; only the private test harness binds its
internal constants to the fixed dedicated fixture names. Unknown/duplicate/malformed/positive and
race evidence is tested by the permanent offline suite; do not induce host mount/cgroup races.

```sh
timeout 30s python3 -I /run/b03-shutdown-proof-v2/probe.py cleanup
```

Cleanup is allowed only after the complete probe succeeds. It authenticates all eight manager
identities and file identities BEFORE issuing any stop, then checks zero service PIDs and no jobs,
revalidates owned bytes and removes only owned fixture definitions/drop-ins/masks before reload.
Private synthetic evidence remains in the workspace. If any stage fails or ownership is uncertain,
retain evidence and require scoped operator recovery; do not issue name-only stop/cleanup commands
or delete files a service could still use. Partial preparation deliberately refuses automated cleanup. The authenticated failure recovery below is separate from normal cleanup; never fabricate the complete marker. Do not clear production containment or use retirement. No fixture or
procedure has been executed on the guest during this local implementation task.

## Real firewall correspondence gate — not executed

This gate belongs to the separately authorized installation stage, after harmless preflight and
approved archive/control installation. It is not part of the diagnostic fixture and grants no Azure
or installation authority. Keep Docker/socket and application startup held under the reviewed
installation procedure. Verify matching approved helper/program identities, actual private policy,
ready containment, timer and independent recovery before the ordinary updater bootstrap in step 6.

After that real bootstrap completes, run the UNMODIFIED production admission helpers, individually:

```sh
timeout 15s /usr/bin/python3 -I /usr/local/lib/polymind/network_containment.py admit
timeout 15s /usr/bin/python3 -I /usr/local/lib/polymind/network_containment.py admit-network
```

Require exit zero with exactly `ready` and `bootstrapped`, respectively. The second command validates
the actual kernel baseline from the actual policy using the reviewed generator; it must never use
the probe's injected authority. Preserve the approved input identities and version-2 acknowledgement
metadata in private trial evidence. Any denial, timeout, malformed acknowledgement or unsupported
listing is a STOP with startup still held. Only the separately approved startup procedure may then
release dependents; their persistent gates repeat the checks. Never remove terminal rollback
inhibition to manufacture ready admission. No real firewall or admission operation was executed here.


## Disposable systemd 255 integration — not executed

Use a dedicated disposable Ubuntu 24.04 VM, never the existing WSL workstation. Require real systemd
255 as PID1, unified host cgroup v2, initial PID/user/cgroup namespace identities, Python 3.12 and
an installed docker.service unit for discovery's positive control. The Docker daemon need not be
started by this test. No production credentials, protected payloads, real containment state or
firewall controls belong in this VM. Keep its independent recovery and hard shutdown/deallocation
boundaries. Provisioning or executing this VM is NOT authorized by this document.

Install only the reviewed candidate helper and probe under the exclusive root:root 0700 workspace
specified above, mode 0644. The updater now sleeps indefinitely until an authenticated stop; this
avoids clean expiry during interactive pauses. Restart=on-failure is unchanged and is not used as
a lifetime extension. The separately tested descendant fixture retains sleep 120; do not pause
inside the kernel stage. Existing outer deadlines and callback capability restrictions are unchanged.

After verifying versions, accounting, hierarchy and exact public file hashes, execute ALL fourteen
outer stages individually from the authorized root shell. Record UTC, exit status, printed accounting,
no-job representation, cgroup classifications and elapsed time. The deliberate pause is part of this
integration test only and must fit the independently authorized VM window:

```sh
timeout 30s python3 -I /run/b03-shutdown-proof-v2/probe.py prepare
timeout 30s python3 -I /run/b03-shutdown-proof-v2/probe.py reload
timeout 40s python3 -I /run/b03-shutdown-proof-v2/probe.py dependency
timeout 30s python3 -I /run/b03-shutdown-proof-v2/probe.py start
```

```sh
timeout 130s /usr/bin/sleep 125
timeout 30s python3 -I /run/b03-shutdown-proof-v2/probe.py active
timeout 60s python3 -I /run/b03-shutdown-proof-v2/probe.py exec-condition
timeout 30s python3 -I /run/b03-shutdown-proof-v2/probe.py inhibit
```

```sh
timeout 30s python3 -I /run/b03-shutdown-proof-v2/probe.py stop
timeout 30s python3 -I /run/b03-shutdown-proof-v2/probe.py stopped
timeout 30s python3 -I /run/b03-shutdown-proof-v2/probe.py restored-status
```

```sh
timeout 60s python3 -I /run/b03-shutdown-proof-v2/probe.py kernel
timeout 60s python3 -I /run/b03-shutdown-proof-v2/probe.py lifetime
timeout 40s python3 -I /run/b03-shutdown-proof-v2/probe.py absent
timeout 30s python3 -I /run/b03-shutdown-proof-v2/probe.py cleanup
```

Require the actual unavailable-accounting branch, an existing empty slice, rejection of recursively
populated descendants, complete stopped acceptance, loaded false-condition inhibition, the exact
restricted reader CapEff/CapPrm/CapBnd, RuntimeDirectory cleanup after success/failure/timeout and
transaction-bound masked absence. The absent stage alone creates the normal completion marker.
Cleanup requires that marker and never acts as failure recovery. The four internal dispatch choices
condition/bootstrap/prerequisite/post execute via the fixture units; operator calls must not emulate
admission by fabricating their results. The synthetic authority cannot establish real firewall
correspondence. No fourth Azure trial readiness is established by offline models.

For controlled recovery verification, use a fresh Clean-Baseline transaction in AI-Integration-Lab
with the fixed exclusive workspace and names; preserve failed transactions and their evidence.
Restore the reviewed checkpoint between scenarios; do not reinstall a VM or repurpose a failed workspace. Execute prepare,
reload, dependency and start, then intentionally stop the procedure (no fault injection into host
mounts/cgroups). Run the reviewed recovery block below instead of cleanup; do not create complete.
Repeat isolated transactions after inhibit and at a valid restored-status/absent checkpoint to test
those ownership states. Integration must also verify a bounded interruption after a journaled
removal checkpoint, resumption using journal-derived manager identity, evidence archive hash,
final absence and preservation of foreign data. Do not induce ambiguous byte/ledger or manager
changes on a shared host. Any failed prerequisite or unproven timing is a STOP, not Azure acceptance.

Measure the actual recovery wall time, including timeout exit status, within the unchanged 60-second
deadline. Capture manager Id/Names, FragmentPath, DropInPaths, Description, LoadState and Job before
recovery and at the controlled interruption/resumption checkpoint. Require terminal state and
authenticated remaining files at every checkpoint, then full fixture absence. PID1 may collect and
reload inactive units; no cache or client reference is assumed to survive process exit. The model
establishes neither actual guest timing nor the precise collection mechanism.
Keep the recovery command under `timeout 60s`; use the authorized root shell's `TIMEFORMAT`/`time`
and the separate recovery transcript to record elapsed time. Timeouts, unverified transitions, foreign
identities or lost journal/custody are STOP conditions.

## Normal local integration procedure — Trial 2 acceptance retained

Use a fresh dedicated authorized VM transaction with the same prerequisites as above. Trial 1 remains
isolated and unrecovered. Operator-supplied evidence establishes off-VM custody of its 17 verified
exported files and full transcript; the Windows trial1.tar SHA-256 is
0716ea21f2ee2b785cc51a47ac8a34ea3b91b4b90338bbed4106d59f59ee7100.
This record does not authorize modifying that VM or accessing the Windows archive.

Transfer only the reviewed public helper, probe and wrapper to a fresh root:root 0700
/run/b03-shutdown-proof-v2 directory as network_containment.py, probe.py and trial.py, each root:root
0644. Verify the three prospective SHA-256 identities listed below, versions, initial namespaces,
unified cgroup v2 and the independent execution/custody window before starting. The wrapper checks
its pinned probe/helper hashes again. No owner.json or previous terminal.log/stages.jsonl may exist.
Do not start a script/terminal recorder around the wrapper; it owns its bounded transcript.

After separate operator authorization, one command executes the established normal trial:

```sh
timeout --kill-after=2s 900s python3 -I /run/b03-shutdown-proof-v2/trial.py run
printf 'wrapper_exit_status=%s utc=%s\n' "$?" "$(date -u +%FT%TZ)"
```

The fourteen outer timeouts remain 30,30,40,30,30,60,30,30,30,30,60,60,40,30 seconds, with a
125-second sleep under its original 130-second ceiling between start and active. Every result is
recorded in stages.jsonl and terminal.log with stage, start UTC, elapsed seconds and exit status.
Only concise status rows and the final evidence location/hash need operator capture. Probe output
and fixed-field nonpaged failure diagnostics go to the transcript. Output exhaustion is an explicit
incomplete-capture STOP and terminates the client; it does not prove PID1 jobs cancelled. No later
stage, including cleanup, follows a failure. The closed transcript and fixed evidence are exported
under their own 30-second ceiling on either path. An export failure prevents wrapper acceptance.
An outer interruption can prevent export: retain the VM and run only the separately authorized
pinned export command, never resume stages or infer cleanup. No automatic recovery or cloud action
exists. LOCAL_STAGES_COMPLETE establishes local stages/export only, never production acceptance.

Authenticated recovery trials require separate authorization and fresh separately identifiable
transactions. Keep their 60-second bound; do not invoke recovery on a failed transaction or automatically
from this normal wrapper. Use the separate recovery-validation procedure below. Close any recorder
before recovery and retain recovery output/exit status separately. The model establishes no actual
guest timing or collection-mechanism guarantee.

Prospective diagnostic identities (not approval):

| File | SHA-256 |
|---|---|
| network_containment.py | f5c1aa389349ba29ce0b9a060e4123db5a52c9a1d4ce6cedef521399f23ccb04 |
| probe.py | 930aa258dae46a736f0815b873d0ad5de31d2b92d7f442e7dc9d737dbca06cca |
| trial.py | e1211bd82c64d3447ae99a2fe931df4baa6d496629a23a220b68fa475041226e |

A production helper change requires new approved containment_sha256/program_sha256 bindings,
manifest/package inventories and operator installation approval. Never patch established seals or
historical approvals. The callback and persistent gates are unchanged. Docs/tests and these host
helpers are excluded from the application Docker context; reconcile the approved candidate identity
and unchanged build inputs prospectively, without rebuilding solely for these host corrections.

## Authenticated fixture failure recovery — not executed

This fixed-scope procedure is ONLY for a fully prepared same-boot transaction owned by the exact
probe/helper identities below, after startup, inhibition publication or a valid restoration/removal
checkpoint. The candidate probe identity below is not operator approval. Independent review,
artifact reconciliation and explicit execution authority are still required. Execute the entire block
with a 60-second outer timeout; never remove/disable that bound to force progress. It authenticates
all eight targets before reload/stop, proves terminal state, zero PIDs/no jobs and empty/removed
cgroups, stages and verifies bounded control evidence, then journals each intended and completed removal. It never
creates complete, calls production containment retirement, recursively deletes a directory or stops
an unauthenticated name. Private source/state evidence remains in the workspace.

For a real VM root shell, execute this exact bounded block. Its Python body is executed directly
by the offline filesystem/model tests; the shell wrapper itself is not executed locally.

Do not edit hashes or ownership checks to recover a different transaction. Close the terminal recorder
before this block; capture recovery output separately, for example in an exclusive persistent file,
and record its exact exit status and elapsed time. The fixture terminal.log must remain quiescent.
Recovery first preserves its full bytes (up to 1 MiB) on verified persistent local storage, verifies the
copy and fsyncs a small same-transaction transcript-receipt.json. It checks every control file's type,
custody and 64-KiB size bound before reload/stop, then revalidates after lifecycle actions. Only the
expected post.jsonl append may change. The transcript is never a control tar member. Failure to
establish transcript custody stops before lifecycle actions; existing receipts cannot be overwritten.
The 1-MiB transcript bound is about eight times Trial 1's 120,335 bytes and limits memory/disk use
without expanding any control-file or 4-MiB archive limit. Larger files are refused intact, never
truncated; separately reviewed custody is required. Do not copy these sources into Trial 1's workspace.

<!-- B03_SCOPED_RECOVERY_BEGIN -->
```sh
timeout 60s python3 -I - <<'PY'
import hashlib
import io
import json
import os
import stat
import tarfile
from pathlib import Path


def verified_source(workspace, name, expected):
    root=workspace.lstat()
    assert stat.S_ISDIR(root.st_mode) and root.st_uid==root.st_gid==0 and stat.S_IMODE(root.st_mode)==0o700
    for parent in workspace.parents:
        info=parent.lstat()
        assert stat.S_ISDIR(info.st_mode) and info.st_uid==0 and not info.st_mode & 0o022
    path=workspace/name
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
    try:
        info=os.fstat(fd)
        assert stat.S_ISREG(info.st_mode) and info.st_uid==info.st_gid==0 and info.st_nlink==1 and stat.S_IMODE(info.st_mode)==0o644 and info.st_size<=65536
        raw=os.read(fd,65537)
        assert len(raw)==info.st_size and hashlib.sha256(raw).hexdigest()==expected
        assert (path.lstat().st_dev,path.lstat().st_ino)==(info.st_dev,info.st_ino)
        return raw
    finally:os.close(fd)


def implicit_slice(p, d):
    # Fixed fixture only: v255 slice_load uses an optional fragment and supplies
    # this description. A named lookup can construct it even without dependents.
    return (p.SLICE=='system-b03proofempty.slice' and
            d['Id']==p.SLICE and d['Names'].split()==[p.SLICE] and
            tuple(d[k] for k in ('LoadState','ActiveState','SubState','FragmentPath',
                                'DropInPaths','Job','InvocationID','Transient','Description'))==
            ('loaded','inactive','dead','','','','','no','Slice /system/b03proofempty') and
            d['NeedDaemonReload'] in {'no','yes'})


def recovery_terminal(p, c, unit):
    d={}
    try:
        raw=p.systemctl_raw('show',unit,'--all','--property='+','.join(p.MANAGER_FIELDS))
        d=c.pairs(line.split('=',1) for line in raw.splitlines())
        assert set(d)==set(p.MANAGER_FIELDS), 'missing/unknown manager properties'
        assert d['Id']==unit and d['Names'].split()==[unit] and d['Job']=='', 'foreign/aliased/queued identity'
        assert (d['ActiveState'],d['SubState']) in {('inactive','dead'),('failed','failed')}, 'nonterminal state'
        fields=('MainPID','ControlPID','InvocationID') if unit.endswith('.service') else ('InvocationID',)
        raw=p.systemctl_raw('show',unit,'--all','--property='+','.join(fields))
        v=c.pairs(line.split('=',1) for line in raw.splitlines());d.update(v)
        assert set(v)==set(fields), 'missing/unknown execution properties'
        if unit.endswith('.service'):assert v['MainPID']==v['ControlPID']=='0', 'nonzero PID'
        assert not v['InvocationID'] or c.re.fullmatch(r'[0-9a-f]{32}',v['InvocationID']), 'invalid invocation'
        with c.CgroupProof(unit,c.Operations(c.command)) as group:group.revalidate()
        return d
    except (AssertionError,ValueError) as exc:
        raise AssertionError('recovery manager rejected '+unit+': '+str(exc)+'; properties='+json.dumps(d,sort_keys=True)) from exc


def recovery_final_absence(p):
    # Recovery-specific final predicate. No installed fixture, alias, drop-in,
    # job or populated kernel cgroup may remain. An implicit inactive slice
    # object is not an installed fixture; it may appear/disappear between reads.
    c=p.helper()
    roots=p.systemctl_raw('show','--property=UnitPath','--value').split()
    assert 0<len(roots)<=32 and all(n.startswith('/') and '..' not in Path(n).parts for n in roots)
    assert {str(p.SYSTEM),str(p.RUNTIME)}<=set(roots)
    seen=0
    for root in roots:
        directory=Path(root)
        if not directory.exists():continue
        for unit in p.UNITS:
            for leaf in (directory/unit,directory/(unit+'.d')):
                assert not leaf.exists() and not leaf.is_symlink(), 'fixture lookup entry remains: '+str(leaf)
        with os.scandir(directory) as scan:entries=list(p.islice(scan,4097-seen))
        seen+=len(entries);assert seen<=4096, 'lookup inspection bound exceeded'
        for entry in entries:
            assert not (entry.is_symlink() and Path(os.readlink(entry.path)).name in p.UNITS), 'alias targets fixture'
            if entry.name in {'service.d','slice.d'} and entry.is_dir():
                assert not any(Path(entry.path).iterdir()), 'global drop-ins make identity ambiguous'
    for command in ('list-unit-files','list-jobs','list-units'):
        patterns=('docker.service',*p.UNITS) if command=='list-unit-files' else p.UNITS
        output=p.systemctl_raw(command,'--all','--full','--plain','--no-legend','--no-pager',*patterns)
        rows=[line.split() for line in output.splitlines()]
        if command=='list-unit-files':
            assert len(rows)==1 and len(rows[0])==3 and rows[0][0]=='docker.service', 'fixture unit-file conflict/discovery control'
            assert rows[0][1] in {'enabled','enabled-runtime','linked','linked-runtime','alias','masked','masked-runtime','static','disabled','indirect','generated','transient'}
            assert rows[0][2] in {'enabled','disabled','ignored','-'}
        elif command=='list-jobs':assert not rows, 'fixture job remains: '+output
        else:
            # Enumeration need not retain the object that the next show creates.
            assert not rows or rows==[[p.SLICE,'loaded','inactive','dead','Slice','/system/b03proofempty']], 'unexpected final manager inventory: '+output
    for unit in p.UNITS:
        d=recovery_terminal(p,c,unit)
        valid=implicit_slice(p,d) if unit==p.SLICE else (
            tuple(d[k] for k in ('LoadState','ActiveState','SubState','FragmentPath','DropInPaths','Description','Transient','InvocationID'))==
            ('not-found','inactive','dead','','',unit,'no','') and d['NeedDaemonReload'] in {'no','yes'})
        assert valid, 'recovery final manager rejected '+unit+'; properties='+json.dumps(d,sort_keys=True)


class RecoveryCheckpoint(Exception):
    """Deliberate journaled boundary for a separately authorized validation trial."""


def recover(p, expected_probe, expected_helper, *, interrupt_after=None):
    """Fixed fixture transaction only. Never creates a normal completion marker."""
    assert interrupt_after in {None,1}
    verified_source(p.WORK,'probe.py',expected_probe)
    verified_source(p.WORK,'network_containment.py',expected_helper)
    c = p.helper()
    assert c.digest(c.trusted(p.WORK/'probe.py', 0o644)) == expected_probe
    assert c.digest(c.trusted(p.WORK/'network_containment.py', 0o644)) == expected_helper
    transaction = p.owner()  # Exact source hashes, private custody and same boot.
    plan_path = p.WORK/'recovery-plan.json'
    archive = p.WORK/'recovery-evidence.tar'
    pending = p.WORK/'.recovery-plan-pending'
    staging = p.WORK/'.recovery-evidence-staging.tar'
    core = {str(p.SYSTEM/u) for u in p.UNITS} | {str(c.APP_GATE), str(c.DOCKER_GATE), str(c.POLICY_PROGRAM)}
    optional = {str(c.UPDATER_GATE)} | {str(p.RUNTIME/(u+'.d')/c.INHIBIT_NAME) for u in (p.APP,p.UPDATER)}
    mask_paths = {str(p.RUNTIME/u) for u in (p.APP,p.UPDATER)}

    def fingerprint(path):
        s=path.lstat()
        assert s.st_uid == s.st_gid == 0
        assert stat.S_ISLNK(s.st_mode) or not s.st_mode & 0o022
        for parent in path.parents:
            info=parent.lstat()
            assert stat.S_ISDIR(info.st_mode) and info.st_uid==0 and not info.st_mode & 0o022
        return [s.st_dev,s.st_ino]

    def terminal(unit):
        return recovery_terminal(p,c,unit)

    def save(plan, *, first=False):
        assert not pending.exists() and not pending.is_symlink()
        with pending.open('x') as stream:
            os.fchmod(stream.fileno(),0o600)
            json.dump(plan,stream,sort_keys=True);stream.flush();os.fsync(stream.fileno())
        if first:
            os.link(pending,plan_path,follow_symlinks=False)  # No overwrite.
            pending.unlink()
        else:
            os.replace(pending,plan_path)
        fd=os.open(p.WORK,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        try:os.fsync(fd)
        finally:os.close(fd)

    def present(path):
        try:return path.lstat()
        except FileNotFoundError:return None

    def verify_node(node, *, missing=False):
        path=Path(node['path']);s=present(path)
        if s is None:
            assert missing, 'unrecorded removal: STOP'
            return
        assert not missing, 'removed path recreated: STOP'
        assert fingerprint(path) == node['identity']
        if node['kind']=='file':
            assert c.trusted(path,0o644).decode() == node['raw']
        elif node['kind']=='mask':
            assert stat.S_ISLNK(s.st_mode) and path.readlink() == Path('/dev/null')
        else:
            assert node['kind']=='directory' and stat.S_ISDIR(s.st_mode)

    def inventory(ledger):
        # Authenticate all masks and directory contents BEFORE lifecycle actions.
        nodes=[]
        masks=p.control_json('masks.json') if present(p.WORK/'masks.json') is not None else {}
        assert set(masks) in (set(),{p.APP,p.UPDATER})
        # Drop-ins/directories/masks FIRST, definition LAST for each unit.
        # The journal authenticates remaining files; manager caches may be collected.
        # Remove the owned descendant before its slice; lookup may still create
        # an implicit slice, so ordering alone cannot establish manager absence.
        order=[u for u in p.UNITS if u!=p.SLICE]+[p.SLICE]
        for unit in order:
            for base in (p.SYSTEM,p.RUNTIME):
                directory=base/(unit+'.d')
                names={n for n,e in ledger.items() if Path(n).parent==directory and e['present']}
                info=present(directory)
                if info is not None:
                    assert stat.S_ISDIR(info.st_mode), 'foreign fixture directory: STOP'
                    assert {str(f) for f in directory.iterdir()} == names, 'unexpected fixture-directory contents: STOP'
                    for name in sorted(names):
                        entry=ledger[name]
                        nodes.append(dict(path=name,kind='file',identity=[entry['device'],entry['inode']],raw=entry['raw']))
                    nodes.append(dict(path=str(directory),kind='directory',identity=fingerprint(directory)))
                else:
                    assert not names, 'owned fixture directory disappeared: STOP'
            mask=p.RUNTIME/unit
            if present(mask) is not None:
                assert unit in masks and mask.is_symlink() and mask.readlink()==Path('/dev/null'), 'unrecorded/foreign runtime mask: STOP'
                assert fingerprint(mask)==masks[unit], 'replaced runtime mask: STOP'
                nodes.append(dict(path=str(mask),kind='mask',identity=masks[unit]))
            else:
                assert unit not in masks, 'recorded mask disappeared: STOP'
            entry=ledger[str(p.SYSTEM/unit)]
            if entry['present']:
                nodes.append(dict(path=str(p.SYSTEM/unit),kind='file',identity=[entry['device'],entry['inode']],raw=entry['raw']))
        return nodes

    if not plan_path.exists():
        assert not pending.exists() and not pending.is_symlink()
        assert not archive.exists() and not archive.is_symlink(), 'archive without plan: STOP'
        assert not staging.exists() and not staging.is_symlink(), 'interrupted archive staging: STOP'
        ledger=p.verify_files()
        assert core <= set(ledger) <= core | optional, 'partial/foreign preparation: STOP'
        c.read_state()  # Includes the original, still-present fixture gate binding.
        nodes=inventory(ledger)
        p.preserve_transcript()  # Closed recorder; full persistent bytes + small bound receipt.

        def evidence():
            files=set()
            for base in (p.WORK,c.DIRECTORY,c.BOOTSTRAP.parent):
                entries=list(p.islice(base.iterdir(),49));assert len(entries)<=48
                for item in entries:
                    if item==p.WORK/'terminal.log':continue  # Separately verified custody, never a tar member.
                    if item in {c.DIRECTORY,c.BOOTSTRAP.parent,p.WORK/'__pycache__'}:continue  # Generated import cache is not control evidence.
                    files.add(item)
            files |= {Path(n['path']) for n in nodes if n['kind']=='file'}
            assert len(files)<=48
            return {f:p.read_evidence(f) for f in sorted(files)}

        before=evidence()  # Every control-file bound/custody check precedes reload/stop.
        for unit in p.UNITS:p.authenticate(unit,reloading=True)
        p.run('daemon-reload')
        assert nodes==inventory(p.verify_files()), 'inventory changed before stop: STOP'
        p.run('stop',*p.UNITS)  # Every target and path authenticated before first stop.
        snapshots={u:terminal(u) for u in p.UNITS}
        assert nodes==inventory(p.verify_files()), 'inventory changed during stop: STOP'
        p.preserve_transcript()  # Refuse continued recording or lost persistent custody.
        after=evidence()
        assert set(before)<=set(after) and set(after)-set(before)<={p.WORK/'post.jsonl'}, 'evidence inventory changed: STOP'
        for item,record in before.items():
            if item==p.WORK/'post.jsonl':
                assert after[item][0].startswith(record[0]) and after[item][1][:2]==record[1][:2], 'post evidence changed rather than appended: STOP'
            else:assert after[item]==record, 'control evidence changed: STOP'
        members={}
        with staging.open('xb') as stream:
            os.fchmod(stream.fileno(),0o600)
            with tarfile.open(fileobj=stream,mode='w',dereference=False) as bundle:
                for item,(raw,identity) in after.items():
                    assert p.read_evidence(item)==(raw,identity), 'evidence changed before archive: STOP'
                    name=next(prefix+'/'+str(item.relative_to(base)) for prefix,base in (('work',p.WORK),('system',p.SYSTEM),('runtime',p.RUNTIME)) if item.is_relative_to(base))
                    header=tarfile.TarInfo(name);header.size=len(raw);header.mode=stat.S_IMODE(item.lstat().st_mode)
                    members[name]=raw;bundle.addfile(header,io.BytesIO(raw))
            stream.flush();os.fsync(stream.fileno())
        archived,_=p.read_evidence(staging,4*1024*1024)
        with tarfile.open(fileobj=io.BytesIO(archived),mode='r:') as bundle:
            entries=bundle.getmembers()
            assert len(entries)==len(members) and {n.name for n in entries}==set(members)
            for entry in entries:
                assert entry.isfile() and bundle.extractfile(entry).read()==members[entry.name]
        # Complete verified archive only. A crash between this and save is an
        # explicit orphan STOP, never automatic adoption or historical overwrite.
        os.link(staging,archive,follow_symlinks=False);p.sync_directory(p.WORK)
        staging.unlink();p.sync_directory(p.WORK)
        plan=dict(version='b03-scoped-recovery/1',owner=transaction,ledger=ledger,snapshots=snapshots,
                  archive_sha256=hashlib.sha256(archived).hexdigest(),nodes=nodes,removed=[],intent=None,complete=False)
        save(plan,first=True)
    assert not pending.exists() and not pending.is_symlink(), 'interrupted plan publication: STOP'
    assert not staging.exists() and not staging.is_symlink(), 'interrupted archive publication: STOP'
    plan=p.control_json('recovery-plan.json')
    assert set(plan)=={'version','owner','ledger','snapshots','archive_sha256','nodes','removed','intent','complete'}
    assert plan['version']=='b03-scoped-recovery/1' and plan['owner']==transaction
    assert plan['ledger']==p.control_json('owned.json')
    info=archive.lstat()
    assert stat.S_ISREG(info.st_mode) and info.st_uid==info.st_gid==0 and info.st_nlink==1 and stat.S_IMODE(info.st_mode)==0o600 and info.st_size<=4*1024*1024
    assert hashlib.sha256(archive.read_bytes()).hexdigest()==plan['archive_sha256']
    nodes=plan['nodes'];paths=[n['path'] for n in nodes]
    allowed={n for n in core | optional if Path(n).parent!=p.WORK} | mask_paths | {str(Path(n).parent) for n in core | optional if Path(n).parent.name.endswith('.d')}
    assert len(paths)==len(set(paths))<=24 and set(paths)<=allowed
    assert set(plan['snapshots'])==set(p.UNITS) and plan['removed']==paths[:len(plan['removed'])]
    assert plan['intent'] in {None,paths[len(plan['removed'])] if len(plan['removed'])<len(paths) else None}

    roots=p.systemctl_raw('show','--property=UnitPath','--value').split()
    assert 0<len(roots)<=32 and all(n.startswith('/') and '..' not in Path(n).parts for n in roots)
    assert {str(p.SYSTEM),str(p.RUNTIME)}<=set(roots), 'unverified manager lookup roots: STOP'
    p.preserve_transcript()  # Recheck original closed transcript and durable receipt on resumption.

    def missing(node):
        return node['path'] in plan['removed'] or (node['path']==plan['intent'] and present(Path(node['path'])) is None)

    def manager_identity(unit,d,absent):
        saved=plan['snapshots'][unit]
        definition=str(p.SYSTEM/unit);mask=str(p.RUNTIME/unit)
        owned={name for name,entry in plan['ledger'].items() if entry['present'] and
               any(Path(name).parent==base/(unit+'.d') for base in (p.SYSTEM,p.RUNTIME))}
        saved_paths=saved['DropInPaths'].split();current_paths=d['DropInPaths'].split()
        assert len(saved_paths)==len(set(saved_paths)) and set(saved_paths)==owned, 'unverified saved drop-ins: STOP'
        remaining=owned-absent
        assert len(current_paths)==len(set(current_paths)) and remaining<=set(current_paths)<=owned, 'manager identity changed: unexpected drop-ins'
        assert saved['Id']==d['Id']==unit and saved['Names'].split()==d['Names'].split()==[unit]
        assert saved['Transient']==d['Transient']=='no', 'manager identity changed: transient unit'
        assert saved['NeedDaemonReload'] in {'no','yes'} and d['NeedDaemonReload'] in {'no','yes'}
        description='PolyMind B03 diagnostic '+transaction['transaction']
        original=plan['ledger'][definition]['present']
        if original:
            assert (saved['LoadState'],saved['FragmentPath'],saved['Description'])==('loaded',definition,description)
        else:
            assert unit in {p.APP,p.UPDATER} and saved['LoadState']=='masked' and saved['FragmentPath'] in {mask,'/dev/null'}
            assert saved['Description'] in {'',unit}
        assert 'InvocationID' in saved, 'legacy recovery snapshot lacks incarnation evidence: STOP'
        assert not saved['InvocationID'] or c.re.fullmatch(r'[0-9a-f]{32}',saved['InvocationID'])
        assert not d['InvocationID'] or d['InvocationID']==saved['InvocationID'], 'manager identity changed: new invocation'
        # A cached owned object or a freshly read owned definition may survive.
        cached=(d['LoadState'],d['FragmentPath'],d['Description'])==(saved['LoadState'],saved['FragmentPath'],saved['Description'])
        if cached:return
        if definition not in absent and original:
            raise AssertionError('manager identity changed: remaining definition not loaded')
        if mask in paths and mask not in absent:
            assert d['LoadState']=='masked' and d['FragmentPath'] in {mask,'/dev/null'} and d['Description'] in {'',unit}, 'manager identity changed: mask'
        else:
            # Missing identities are supported only after this transaction's
            # recorded definition/mask removals, never merely because PID1 forgot.
            assert definition in absent or not original
            if unit==p.SLICE:
                assert original and definition in absent and not remaining and implicit_slice(p,d), 'manager identity changed: unverified implicit slice'
            else:
                assert not remaining and not current_paths and (d['LoadState'],d['FragmentPath'],d['Description'])==('not-found','',unit), 'manager identity changed: unverified absence'

    def revalidate():
        assert p.owner()==transaction
        absent={node['path'] for node in nodes if missing(node)}
        for name,entry in plan['ledger'].items():
            if not entry['present']:
                assert present(Path(name)) is None, 'originally absent fixture recreated: STOP'
        for node in nodes:
            verify_node(node,missing=node['path'] in absent)
            if node['kind']=='directory' and node['path'] not in absent:
                children={n['path'] for n in nodes if Path(n['path']).parent==Path(node['path']) and n['path'] not in absent}
                assert {str(f) for f in Path(node['path']).iterdir()}==children, 'foreign directory entry: STOP'
        remaining=set(paths)-absent
        # Observe fixed fixture leaves across PID1's lookup roots, including
        # alternate definitions hidden by an old cached object. No host cleanup.
        for root in roots:
            for unit in p.UNITS:
                for leaf in (Path(root)/unit,Path(root)/(unit+'.d')):
                    assert present(leaf) is None or str(leaf) in remaining, 'foreign fixture lookup entry: STOP'
        for unit in p.UNITS:
            d=terminal(unit)
            try:manager_identity(unit,d,absent)
            except (AssertionError,ValueError) as exc:
                raise AssertionError('recovery manager rejected '+unit+': '+str(exc)+'; properties='+json.dumps(d,sort_keys=True)) from exc

    if not plan['complete']:
        revalidate()
        for node in nodes[len(plan['removed']):]:
            plan['intent']=node['path'];save(plan)
            revalidate()
            path=Path(node['path'])
            if present(path) is not None:
                path.rmdir() if node['kind']=='directory' else path.unlink()
            plan['removed'].append(node['path']);plan['intent']=None;save(plan)
            if interrupt_after==len(plan['removed']):
                print('RECOVERY_JOURNALED_CHECKPOINT',len(plan['removed']),flush=True)
                raise RecoveryCheckpoint('authorized validation interruption')
        revalidate()
        p.systemctl_raw('daemon-reload')  # All targets were just authenticated terminal.
        recovery_final_absence(p)  # Files/jobs absent; exact inactive implicit slice permitted.
        plan['complete']=True;save(plan)
    else:
        for node in nodes:verify_node(node,missing=True)
        recovery_final_absence(p)  # Repeat only verifies; never stops by name.
    print('SCOPED_RECOVERY_COMPLETE',plan['archive_sha256'],flush=True)
    return plan


if __name__ == '__main__':
    workspace=Path('/run/b03-shutdown-proof-v2')
    probe_sha='930aa258dae46a736f0815b873d0ad5de31d2b92d7f442e7dc9d737dbca06cca'
    helper_sha='f5c1aa389349ba29ce0b9a060e4123db5a52c9a1d4ce6cedef521399f23ccb04'
    source=verified_source(workspace,'probe.py',probe_sha)
    verified_source(workspace,'network_containment.py',helper_sha)
    import types
    probe=types.ModuleType('approved_guest_probe');probe.__file__=str(workspace/'probe.py')
    exec(compile(source,probe.__file__,'exec'),probe.__dict__)
    recover(probe,probe_sha,helper_sha)
PY
```
<!-- B03_SCOPED_RECOVERY_END -->

Recovery limits are deliberate. STOP on incomplete preparation, modified/replaced files, unknown
or queued manager identities, mismatched source/boot, a foreign drop-in/mask or a malformed/truncated
journal. An unjournaled deletion between the probe's unlink and owned-ledger update is ambiguous
and is NOT inferred safe from ENOENT. An archive without its plan, leftover archive staging file or pending plan file
also requires retained evidence and separately reviewed recovery; no automatic overwrite occurs.

An interrupted journaled removal may resume only after the same boot/source/transaction, archive,
transcript receipt, exact remaining filesystem nodes and terminal/kernel proofs are reverified.
DropInPaths must retain every remaining owned drop-in; only journaled removed paths may disappear
or remain cached. Loaded definitions still require the transaction description and exact fragment.
A refreshed mask must match its recorded identity; not-found is supported only after the corresponding
definition and mask removals are recorded or were authenticated absent originally. New invocation
IDs, foreign definitions/drop-ins/aliases, activity, jobs and populated cgroups are refused. Fixed
fixture leaves are checked across PID1's lookup roots, including entries hidden by a stale cache.
A recreated removed node or a missing remaining node is never inferred safe from a manager response.
No name-only stop occurs on resumption. Fully journaled removal can be re-proven after final reload
interruption without retaining the old cached objects. Incomplete legacy snapshots without
InvocationID evidence for all eight units are refused, never automatically upgraded or used to resume
the failed trial.
Once the completed recovery receipt exists, repeating recovery only verifies absence. A foreign
file introduced into a fixture directory is never deleted; rmdir refuses nonempty directories.
Successful recovery requires full eight-name filesystem/unit-file/job absence and independent
terminal/kernel proofs. Seven service identities must be not-found after final reload. The sole
allowed loaded object is the exact inactive, fragmentless implicit slice described below; neither
an installed slice fixture nor a populated cgroup is accepted. If final verification fails, keep the
archive, plan and remaining evidence and close the VM under separately authorized recovery authority. Do not broaden this procedure or claim the normal probe completed.

## Focused recovery validation on AI-Integration-Lab — prepared, not executed

The operator reports that Trial 2 passed all fourteen stages, the 125-second pause, normal cleanup
and automatic export (LOCAL_STAGES_COMPLETE, exit 0, approximately 141 seconds). Its off-VM archive
SHA-256 is 2de90c0f448d1149e0e5db411a44409c4aa036b726a9ec9c4f536129fb0040a2.
That normal real-systemd acceptance is retained. The subsequent recovery trial failed after its
first journaled persistent drop-in removal; its off-VM archive SHA-256 is
3968e506d9d9ef8f0dac7020a999724064c52fb7cdf316b5ef1d53ebb63ca4f8.
Both custody statements are operator-supplied; this task did not access either archive or VM.
Neither observation establishes production firewall acceptance or Azure authorization.

The defect was an immutable pre-removal manager comparison. Expected configuration-derived fields
can change after owned removals. Upstream v255.4 exposes cached DropInPaths, permits collection of
unreferenced inactive units, and may load a unit when it is queried again. Collection/reloading is
strongly supported by the empty loaded-unit inventory, but not conclusively established without
an object-lifetime trace. The correction validates journal-derived states, not a particular cause.
RefUnit was considered: the v255 manager path requires a loaded unit, and references are tracked
by client connection and dropped when the client disappears. A short-lived busctl call cannot hold
resumption authority. Adding a persistent D-Bus client would still require journal-aware resumption
and is unnecessary here. References: [unit collection](https://www.freedesktop.org/software/systemd/man/255/systemd.unit.html#Unit%20Garbage%20Collection),
[v255.4 reference tracking and DropInPaths](https://raw.githubusercontent.com/systemd/systemd-stable/v255.4/src/core/dbus-unit.c),
[manager RefUnit validation](https://raw.githubusercontent.com/systemd/systemd-stable/v255.4/src/core/dbus-manager.c).

The subsequent R1 startup recovery passed five journaled removals before rejecting the removed
slice as "unverified absence". Its off-VM archive SHA-256 is
a8a1824834a1503befcff0e5d95e4db751364d2b35df65fee81d057f62b41795
(operator-supplied custody; not accessed). The seven fixed service units require fragments;
the one slice does not. Upstream [v255.4 slice_load](https://raw.githubusercontent.com/systemd/systemd-stable/v255.4/src/core/slice.c)
uses an optional fragment and generates Description=Slice /system/b03proofempty;
[unit_load_fragment_and_dropin](https://raw.githubusercontent.com/systemd/systemd-stable/v255.4/src/core/unit.c)
sets an optional fragmentless unit loaded, whereas
[service_load](https://raw.githubusercontent.com/systemd/systemd-stable/v255.4/src/core/service.c)
requires a fragment. This explains the supplied loaded/inactive/dead, empty FragmentPath,
DropInPaths, Job and InvocationID response. The precise cache collection timing remains unproven.

Recovery now accepts that exact implicit slice identity only after its owned definition has a
journaled removal (or durable removal intent with verified absence), all remaining filesystem
identities are checked, and terminal and independent kernel proofs pass. The descendant definition
is removed before the slice to reduce dependency retention; a later named query can still construct
the implicit object without any descendant. Drop-ins, fragments, aliases, invocations, activity and
jobs are never excused by the slice rule. Final verification checks all lookup roots, aliases,
global drop-ins, unit-file discovery and jobs, then re-proves all eight manager/kernel states.
Its enumeration may contain only that exact inactive implicit slice, or no rows if collected.
The parent validation driver reuses this predicate; normal prepare/cleanup remain unchanged.
Manager rejection diagnostics include the failing unit and exact returned property values.
All eight types were reviewed: seven services keep PID/incarnation and mandatory-fragment checks;
the sole slice is queried for InvocationID without assuming service-only PID properties.
Archive, transcript, source custody, journal durability, foreign-data refusal and the 60-second
worker deadline are unchanged. Retain the failed R1 transaction; use fresh checkpoint transactions
for the four validations below, never resume it using the newly reviewed procedure.

Use the separate tests/phase19_shutdown_recovery_trial.py driver. It reuses the unchanged accepted
trial.py capture and source verification. It authenticates the recovery Python body by SHA-256
before execution. Keep the driver and this operations document OUTSIDE the fixture workspace: the
document exceeds the 64-KiB control-file bound and the live recovery log must not enter that archive.
No new dependency, VM provisioning, checkpoint manipulation or SSH credential handling is added.

After separate operator authorization, perform this same short sequence for each row below:

1. In Hyper-V restore AI-Integration-Lab's existing Clean-Baseline checkpoint and start the same VM.
   Verify the existing authenticated SSH host identity/connectivity. Do not disable SSH host-key
   checking. Do not restore or dispose of an evidence disk until off-VM custody has been verified.
2. SCP the five reviewed public files as network_containment.py, probe.py, trial.py,
   recovery-trial.py and operations.md into the SSH user's private b03-recovery-kit directory.
   Verify the accepted helper/probe/normal-wrapper hashes above and the new driver hash below.
3. In the authenticated SSH shell install the fixed files with their reviewed root custody:

```sh
sudo -n install -d -o root -g root -m 0700 /run/b03-shutdown-proof-v2 /run/b03-recovery-validation
for artifact in network_containment.py probe.py trial.py; do
  sudo -n install -o root -g root -m 0644 "$HOME/b03-recovery-kit/$artifact" "/run/b03-shutdown-proof-v2/$artifact"
done
for artifact in recovery-trial.py operations.md; do
  sudo -n install -o root -g root -m 0644 "$HOME/b03-recovery-kit/$artifact" "/run/b03-recovery-validation/$artifact"
done
```

4. Execute ONE scenario command, retaining SSH stdout/exit status as a text file on the operator host:

```sh
sudo -n timeout --kill-after=2s 600s python3 -I /run/b03-recovery-validation/recovery-trial.py startup
```

| Argument | Automatic preparation endpoint | Recovery invocations and expected exits |
|---|---|---|
| startup | prepare, reload, dependency, start | one: 0 |
| inhibited | established stage order through inhibit | one: 0 |
| restored | established stage order through restored-status | one: 0 |
| interrupted | established stage order through inhibit | deliberate journal checkpoint: 75; fresh-process resume: 0 |

Repeat steps 1-4 for each argument; never run two rows in the same transaction. The 125-second
normal survival test is already accepted and is not repeated by these focused recovery scenarios.
Every prerequisite keeps its existing individual timeout. Each recovery worker has its own unchanged
60-second deadline. Exit 75 is reserved for the explicitly selected interruption scenario, after the
first completed removal record has been fsynced. Unexpected exits/timeouts stop without retry,
additional stop, normal cleanup or automatic recovery. The normal integration wrapper is unchanged.

The driver records stage/recovery UTC, elapsed time and exact exits; closes terminal.log before
recovery; captures recovery output separately on persistent storage; applies the same recovery-specific
final absence predicate as the worker;
exports evidence; and prints RECOVERY_SCENARIO_COMPLETE only for valid complete recovery/custody.
It bundles result.json, both bounded transcripts, the reviewed recovery source and the unchanged
export/journal/archive evidence into a fresh root-private tar (48 files, 16 MiB maximum). Normal
control-file and recovery archive limits are unchanged. A STOP bundle is evidence, not acceptance.
An outer interruption/export failure requires retaining the VM and separately preserving evidence.
The driver neither resets checkpoints nor connects to SSH/SCP, so it cannot overwrite prior trials.

5. SCP the printed tar path through the existing approved root transfer channel, or first copy it
   with sudo into the authenticated user's private staging directory (mode 0600, that user's UID/GID).
   Compare the destination SHA-256 with archive_sha256 from the final JSON. Do this before the next
   checkpoint restore. Keep one archive and the console log per scenario; result.json supplies the
   stage timing/exit report, eliminating per-stage screenshots. No installation of a new VM is needed.

Prospective driver SHA-256: 7cf446fdbca01f5949eb152a5092c505fba97fc8e4713514d436aae704f906a7.
Pinned recovery Python-body SHA-256: 4ae9d4f10b43d67e5a24f34b2444cfd07eaa456c138912526d05a83f26ddf92d.
These identities require procedure review/authorization; the accepted production helper, probe,
normal-wrapper and their normal integration acceptance are unchanged. Real recovery validation
for these four scenarios remains pending. Operational Gate A remains blocked.

## Persistent fixture evidence before shutdown — not executed

Use this export after normal cleanup, completed recovery, or refused/incomplete recovery, BEFORE
shutdown/deallocation. It copies only fixed synthetic fixture evidence, never production paths or
credentials. It loads only the pinned public probe evidence functions; it never dispatches fixture
stages, stops services or alters the recovery journal. Quiesce fixture commands first. A refusal is evidence to retain, not permission to broaden cleanup.

Before the fixture session, exclusively create its private transcript, then run only authorized
fixture commands in the recorded shell. Never enter credentials in that shell. Exit it before export;
retain UTC, exit statuses, the recovery `time` measurement and any STOP message in its output.
The separate transcript bound is 1 MiB; control files remain limited to 64 KiB. Never truncate a
transcript to conceal failure. Recovery cannot run inside a recorder still writing terminal.log.

```sh
umask 077
(set -C; : > /run/b03-shutdown-proof-v2/terminal.log) &&
script --quiet --flush --return --append --log-out /run/b03-shutdown-proof-v2/terminal.log --command '/bin/bash --noprofile --norc'
```

For manual stages, record each exit status and UTC before issuing another command. The transcript
contains output only; command exit status must be printed explicitly. Exit the recorded shell before
recovery. In the outer authorized Bash shell set TIMEFORMAT='recovery_elapsed_seconds=%R' and
prefix the unchanged timeout-60-second recovery block with time. Retain recovery output separately
in a new exclusive persistent file and capture its exact exit status immediately; never append it
to terminal.log. This logging does not extend any stage or recovery deadline.

```sh
printf 'exit_status=%s utc=%s\n' "$?" "$(date -u +%FT%TZ)"
```

The export below requires a trusted local ext4/xfs/btrfs disk at the fixed persistent destination.
Each invocation creates a new 0700 directory and 0600 copies/manifest (including transcript size/hash),
flushes them, verifies copied hashes and prints the manifest identity. Missing, unreadable or malformed artifacts are reported;
an invalid journal/archive binding remains invalid while its readable raw bytes are preserved.
The export manifest is evidence, never a recovery receipt, completion marker or approval.

<!-- B03_PERSISTENT_EVIDENCE_BEGIN -->
```sh
timeout 30s python3 -I - <<'PY'
import hashlib
import os
import stat
import types
from pathlib import Path
def load_evidence(workspace):
    info=workspace.lstat()
    assert stat.S_ISDIR(info.st_mode) and info.st_uid==info.st_gid==0 and stat.S_IMODE(info.st_mode)==0o700
    for parent in (workspace,*workspace.parents):
        info=parent.lstat()
        assert stat.S_ISDIR(info.st_mode) and info.st_uid==info.st_gid==0 and not info.st_mode & 0o022
    fd=os.open(workspace/'probe.py',os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
    try:
        info=os.fstat(fd)
        assert stat.S_ISREG(info.st_mode) and info.st_uid==info.st_gid==0 and info.st_nlink==1 and stat.S_IMODE(info.st_mode)==0o644 and info.st_size<=65536
        raw=os.read(fd,65537)
        assert len(raw)==info.st_size and hashlib.sha256(raw).hexdigest()=='930aa258dae46a736f0815b873d0ad5de31d2b92d7f442e7dc9d737dbca06cca'
    finally:os.close(fd)
    probe=types.ModuleType('reviewed_evidence');probe.__file__=str(workspace/'probe.py')
    exec(compile(raw,probe.__file__,'exec'),probe.__dict__)
    return probe

if __name__=='__main__':
    workspace=Path('/run/b03-shutdown-proof-v2')
    load_evidence(workspace).preserve(workspace,Path('/var/lib/b03-shutdown-proof-evidence'))
PY
```
<!-- B03_PERSISTENT_EVIDENCE_END -->

Check the manifest and transcript for missing/unreadable evidence and invalid bindings; export
success does not resolve them. Keep partial export directories after a timeout/error and create a
fresh export on retry, never overwrite or delete historical evidence. `/var/lib` survives shutdown
and deallocation only while its disk is retained. Before VM/disk disposal, separately authorized
operator custody must preserve this directory off the disposable VM and verify every manifest file
hash plus the printed manifest hash. If durable/off-VM custody cannot be verified, STOP disposal and
retain the disk under the separately authorized lifecycle procedure. This document performs no
transfer, provisioning, shutdown or deallocation.


<a id="production-gateway-correction--bounded-pending-wire-check"></a>

## Production gateway correction — targeted wire validation

The production gateway no longer requests a host port. Host-originated TCP9443 on `pm19-front`
already uses `ip daddr @gateway`; replies require `ip saddr @gateway`, TCP source port 9443 and
established state before the workload-bridge deny. Other destinations/ports remain denied.
The gateway stays exclusively on the internal frontend network. `network_policy.py`,
`network_containment.py`, `network_rollback.py` and every accepted systemd unit/drop-in are
byte-identical to the accepted baseline. No new firewall exception is required by this route.

Source/model compatibility is now supported by the accepted real namespace/nftables `test_40`
execution below. It is not complete production Docker/SSH/TLS or Azure operational acceptance.
The [host observer](../../maintenance/phase19/gateway_endpoint.py) uses existing full Docker
inventory and bootstrap admission, verifies the gateway identity, health, private endpoint and
absence of publication, validates kernel policy semantics, then checks the exact timed gateway
set member. The [VM guide](phase_19_vm.md#20-december-2026--production-gateway-correction-pending-operational-acceptance)
requires current exact SSH destination authorization. It never uses an arbitrary inspected IP.

On refresh the full set transaction flushes/replaces the old gateway address. No valid topology
means no replacement gateway permission; a previously admitted entry can persist until replacement
or its original kernel timeout. The watcher intentionally omits `gateway` from the early pre-DNS
withdrawal. Fresh bindings receive at most `MAX_AGE - APPLY_MARGIN` (normally 50 seconds), shortened
by remaining window and preparation time. The gateway rule uses set timeout, not the external
HTTPS profile's absolute-deadline chain. A delayed transaction is therefore not a new absolute
window proof: the observer additionally rejects an expired policy/window and a kernel lifetime
beyond the remaining window. Do not retain prepared transactions, freeze/replay updates or infer
instantaneous revocation of recycled addresses. Trusted root/Docker custody and the existing
bounded freshness contract remain assumptions. Any stronger freshness requirement needs separate
assessment; this patch does not change accepted enforcement or claim an atomic Docker/SSH lease.

Bootstrap installs empty sets. Active/stopped containment removes application admission, while
the independent priority -50 INPUT drop on `pm19-*` prevents gateway replies even if a stale
policy writer restores `@gateway` or the managed policy table is later removed. This denies usable
TCP/TLS access; it does not assert that every outgoing SYN is stopped by an OUTPUT rollback hook
(the independent guard has no OUTPUT hook). The callback withdraws `gateway` with other application
sets and stops workloads before deleting its managed table, retaining independent containment.
No automatic restart/recovery or old-loopback forwarding fallback is permitted.

Existing `WirePolicy.test_02` has a real host-to-gateway exchange in isolated network namespaces.
Its address/MAC rotation and established-flow expiry cases (`test_03`, `test_04`, `test_08`) concern
API egress. The stale-writer/rollback cases enforce real nftables drops with synthetic manager and
Docker state; they are not actual Docker publication, TLS, SSH or full systemd proofs. The separate
rollback fixture also models service/Docker state. Accepted real-systemd normal/R1–R4 evidence is
retained and need not be repeated for unchanged controls.

### Accepted Hyper-V run — 20 December 2026

The operator completed only `test_40_host_gateway_lifetime_readdressing_and_containment`:
**PASS**, exactly **1 test**, **7.402 seconds**, completion **2026-12-20T09:41:50Z**.
Exit **0** and scoped container absence **VERIFIED** are recorded as operator closure evidence.
The Hyper-V guest is operator-reported **OFF**; no fresh power-state query is part of reconciliation.

The private `gateway-wire-20261220.tar` is **10240 bytes**, freshly verified as
`378d39f7102feca4bd45c928a7a80dfff18b13673376848a85d064964db78b05`, matching the operator's
guest/Windows SHA-256. It contains only:

| Member | Bytes | SHA-256 |
|---|---:|---|
| `gateway-wire.log` | 377 | `65884a9d243a67e4a24133bbbf70ff17083f23b07bd84afbe036fe69c8551d21` |
| `gateway-wire-closure.txt` | 163 | `d782fd2afa340107b3cf9747bb593cd8229d757f295beb9edf518383eac65963` |

Both members are regular files with archived mode 0600. The archive stays in existing private
operator custody; no raw payload, VM identity, address or custody path is published. The
[production correction report](../codex/reports/phase_19b_b03_production_gateway_correction.md#41-accepted-hyper-v-gateway-wire-execution)
records the result, historical staging correspondence, confidentiality review and evidence limits.

The passing assertions cover positive listener controls, empty-set bootstrap denial, exact host
gateway TCP9443 access, other port/destination denial, the observer's live/expired nft JSON parser,
kernel expiry of new and established gateway traffic, stale/changed address membership, independent
containment despite stale writes and retained denial after managed-table removal. All traffic and
nftables changes were confined to the network-none maintenance container and child namespaces.
The alternate-address test is not actual Docker recreation; PID1/cgroup/Docker lifecycle are fixtures.

The run archive does not include runtime source/tool/image inventories, packet traces or a raw
Docker absence query. Source correspondence relies on the retained authenticated staging records,
unchanged six public source hashes and operator execution attribution. The log proves the named
unittest result; the closure attests exit/cleanup. It does not independently establish VM power state.

The separately authorized preparation reconstructed successor test tools in private persistent
custody without system installation. Maintenance admission used the exact canonical OCI index and
its platform/config/ordered layer graph: default image enumeration had hidden the untagged image,
and workstation/guest `Image.Size` equality was not portable. The historical refusals and corrected
admission receipt remain intact. Those corrections did not change production enforcement or
the public test sources; no staging, package download or image operation was repeated for this update.

The bounded `--gateway-only` procedure is now a completed evidence lane, not a pending instruction
or authorization to run again. Any future repeat needs its own operator scope, verified guest
identity, immutable inputs, bounded runner and evidence/cleanup closure; it must not disconnect
management or restore a checkpoint merely to repeat accepted proof. No repeat, checkpoint restore,
VM start/rebuild, image reload or additional engineering is authorized by this reconciliation.

Accepted evidence supplies **gateway-specific real namespace wire behavior**. Actual production
Docker endpoint admission/no-publication, effective SSH destination restrictions, TLS/CRL/native
authentication, full production readiness and scheduled Azure rollback remain separate gates.
Existing normal real-systemd/R1–R4 acceptance is retained. Artifact review may now use this targeted
receipt, but successor artifact/private configuration approvals and operational currency still
require their existing reconciliation. Operational Gate A remains **BLOCKED**.


## 21 December 2026 — Deployment integration supersession

The [integration successor](phase_19_b03_deployment_integration.md) defines explicitly empty
`names.host_udp`, pre-DNS withdrawal, the required successor policy/helper/observer pins and
corrected startup/custody/lifecycle order. The eight-name HTTPS limit is unchanged.
Historical pin tables and the embedded recovery body above retain their frozen identities.
The successor recovery driver supplies current wrapper probe/helper pins explicitly; do not
run the historical standalone default-hash invocation against new source bytes. No accepted
normal/R1–R4/Hyper-V/Azure campaign is repeated or newly extended by those pin substitutions.
Exact Agent result-return dependencies and recovery after timed host permission withdrawal
remain unresolved. Keep that operational blocker visible; neither an empty UDP profile nor
WireServer reachability establishes independent return-channel availability. Gate A BLOCKED.
