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

After each relevant daemon-reload, the helper checks Id, loaded fragment, NeedDaemonReload=no,
the exact allowlisted DropInPaths, trusted file bytes and effective Restart=no. Unexpected global,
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
proof. Unexpected not-found is always refused. Loaded originals must match their approved before
hash. No stopped token is persisted. Repeating rollback after definitions were restored refuses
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
or delete files a service could still use. Partial preparation deliberately refuses automated cleanup. Do not clear production containment or use retirement. No fixture or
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
