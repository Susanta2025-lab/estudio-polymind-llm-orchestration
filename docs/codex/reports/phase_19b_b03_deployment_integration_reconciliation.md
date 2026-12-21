# B03 deployment integration correction and configuration reconciliation

21 December 2026. Accepted baseline: master / fb6dc26b328567b85afebc5bef58b854e79b329a;
accepted exact-commit CI50617492195 SUCCESS. The checkout and index were initially clean.
Current changes are uncommitted successor candidates with no new exact-release CI claim.
The fourth-trial VM remains operator-reported deallocated; no Azure query was performed.
This report is sanitized. Protected configuration identities and evidence remain in private custody.

## Root causes and implemented corrections

The supplied independent-review findings were verified against source. Its full separate
conversation was not supplied as a file and is not represented as independently inspected.

### Startup topology and JWKS

The unchanged network inventory requires exactly five running services. API `/ready` includes
OIDCVerifier JWKS readiness. UI previously waited for API health, while gateway waited for UI
health: the inventory needed to admit API identity traffic could never form during a cold start.

Only `services.ui.depends_on.api.condition` changes to `service_started`. Redis/Chroma health
dependencies and gateway's local UI health prerequisite remain. Streamlit's configured
`/_stcore/health` is server/browser availability, not API/JWKS readiness. Final API `/ready`,
all healthchecks, systemd `up --wait`, identity verification and strict topology admission
are unchanged. No unhealthy API is declared ready and no unidentified workload is admitted.

The graph regression interprets actual Compose conditions, models the complete-running inventory
and initial JWKS dependency, shows the predecessor cannot form the topology, and shows the
successor can form it while final readiness remains false until identity becomes available.
The actual inventory regression still rejects a missing gateway. These are modeled contracts,
not an Azure cold-start result. Runtime Python did not change.

### Explicitly empty management UDP

The operator explicitly approved relay-only management with `names.host_udp = []` in this
conversation. The policy now permits 0–8 names only for that explicitly present profile.
Other profiles retain 1–8 names and all existing grammar/uniqueness/inventory checks.

Snapshot generation skips UDP DNS resolution, records empty provenance/membership and an
already-current deadline. The watch loop flushes the empty UDP set and both admission chains
before any other DNS work. Full atomic updates also flush them and emit no UDP grant. Missing,
null, non-list, wildcard, duplicate and oversized UDP profiles still fail. Nonempty UDP behavior,
static platform lanes, provider/independent-execution restrictions and permission expiry remain.

Changing the policy requires exact successor pins in containment and the gateway observer.
Containment logic changes only its policy source pin. The normal probe wrapper's helper pin,
recovery driver's normal-wrapper pin and corresponding exact-source tests follow transitively.
The probe predicates, callback, all five service/timer definitions, gate/drop-in sources and
historical embedded recovery body remain byte-identical. The driver passes successor identities
explicitly into that body; no historical approval or standalone default-hash invocation is extended.
No accepted Hyper-V or actual-guest campaign was repeated.

### Directory custody

The receiver requires root/application-group0710; policy input readers require a0700 immediate
parent. A sequential procedure satisfies both without source changes: finish all separately
authorized receiver work and confidential verification in0710 custody, finalize only the parent
mode to0700 before any containment preparation/seal/enforcement, then use Docker root-resolved
file/directory binds retaining application ownership and private modes. Policy/env remain root0600.

The receiver deliberately refuses final runtime mode; future maintenance cannot toggle it in a
sealed/enforced session. Rollback restores six files, not directory permissions. No receiver,
network custody validator or production directory was weakened or changed.

A synthetic unit case confirms the receiver mode distinction. The separately and explicitly
authorized local Docker fixture confirms UID10001 reads file/directory binds under a root-owned
0700 host parent. It uses only an immutable cached maintenance image, no network, synthetic files
and one uniquely named disposable volume; its cleanup removes its synthetic tree and volume.
This is Docker Desktop file-bind evidence, not actual credential installation or Azure acceptance.

## Configuration and approval correspondence

New private candidates comprise the corrected vendor-pinned Compose, canonical inert rendered
Compose, final environment references, and a policy successor with explicitly empty UDP.
Approved predecessors and both fourth-trial operator transcripts remain immutable. The private
record binds their exact hashes to the successor inventory, WP2 fingerprint, image/reference
mapping, receiver/TLS/CRL continuity and pending actual guest/rollback bindings.

The final environment carries the accepted immutable application repository digest and supplied
API/UI network allocations; nine accepted path/origin references remain unchanged. No credential
or protected runtime payload is opened. Original WP2 closure/approvals are not overwritten.
The WP2 fingerprint changes only through its Compose input; the coordinator is not rerun.

Policy preparation is **incomplete and not installable**: actual Agent extension/result-return
hosts and a minimum justified control/relay/failover/logging set remain unresolved. The existing
eight HTTPS slots must not be expanded or filled with invented dependencies. Empty UDP is now
resolved by explicit decision/implementation. Canonical VNet/AKS exclusions are proposed;
existing public_address rejection already covers private/reserved/overlay/metadata destinations.
Retained guest route/Docker observations are reused without pretending they prove Azure fabric
or all possible future pool configurations. Final inventory continuity remains an operator decision.

The actual policy has no future execution window assigned. A separate memory-only synthetic
window is permitted only for isolated schema/render validation; no expired fourth-trial window,
synthetic approval, ready state, installed hash, seal or deployment timestamp is manufactured.

## Authority lifecycle and recovery blockers

Accepted WP2 metadata establishes prepared disabled configuration/trust and explicitly records
that production runtime authorities were not initialized. Its accepted package has no `private`
authority directory or any of the seven required databases. This does not claim that no unrelated
historical database exists elsewhere. No accepted complete compatible production set is established,
and the fourth trial ended before production installation/startup. Historical CLI/source/financial
authorities are not automatically a serving runtime set.

The operator must authorize either reopening an identified complete accepted set after reconciliation,
or deliberate initialization of a genuinely new all-seven-absent runtime. The implementation refuses
partial/recreated initialization; retain source/config/identity/financial obligations. `check` requires
the existing complete set and may create the persistent lock, so it cannot be used before init.
The [consolidated handoff](../../operations/phase_19_b03_deployment_integration.md) places lifecycle
work after containment/timer/bootstrap and data-service health, before full production startup.
No production database was opened, initialized, reset, migrated or overwritten during this task.

Exact Agent result-return dependencies remain unavailable in retained observations. Microsoft
documents that scripts can execute while results fail to return without outbound connectivity.
[Action Run Command prerequisites](https://learn.microsoft.com/en-us/azure/virtual-machines/linux/run-command).
Timed host HTTPS permission and default-deny OUTPUT do not establish return availability after
updater failure/expiry. WireServer and a network-independent local callback do not prove that
remote return channel. This is a material source/operational blocker; no recovery permission is
broadened to hide it. Reconcile actual destinations and restrictive-state results through one
future separately authorized bounded lane, reusing completed observations.

## Targeted verification and limits

| Check | Result |
|---|---|
| Initial focused startup/empty-UDP/topology/local-kit selection | 14 passed,150 deselected in0.52s. |
| Affected unit/contract suites and exact recovery-pin case | 659 passed,3 failed in7.85s in the managed sandbox. The failures were loopback listener restrictions and modeled private-directory ancestry. |
| Exactly those three outside-sandbox cases after explicit operator authorization | 3 passed,1 existing aiohttp NotAppKeyWarning in0.31s. |
| Explicit isolated Docker custody fixture, final corrected run | 1 passed in1.82s; synthetic cleanup required by the fixture. |
| Public example Compose parser | config --quiet passed; no daemon workload started. |

The final selected inventory covers **663 distinct passing cases**, a union of executed targeted
runs, not one full-suite invocation. The initial14 are included in the unit inventory. The Docker
fixture's preparation was corrected for maintenance-image Python, embedded imports and Desktop
host-path/capability handling; failed fixture attempts are not presented as custody evidence and
their synthetic volumes were removed. Only the final successful fixture is the bind-readability result.

Automatic approval review initially rejected the Docker fixture and later the three local reruns,
citing the earlier scope boundary. The operator then explicitly authorized each exact scope and
the approval mechanism permitted the recorded executions. No rejection was bypassed indirectly.
No broader outside-sandbox suite, historical guest campaign or production operation was run.

Scoped compilation and diff/Markdown/confidentiality checks form the final static validation.
Candidate schema/render and private readback outcomes are bound in the private successor record.
No real DNS/identity/provider/cloud call or actual production readiness is inferred from them.

## Image continuity, inventory and review

The accepted application uses the reviewed source-only allowlisted context, not a fresh generic
Dockerfile build. Changed runtime application inputs: none. Network controllers/maintenance/tests/
docs are excluded host artifacts; Compose is external and absent from the accepted application
manifest. Generic broad COPY context bytes do change, which is not a reason to rebuild this
already-approved image. The changed paths must be checked against that accepted manifest in the
private binding record. No application/vendor image was rebuilt, exported, pulled or replaced.

The repository changes comprise Compose; policy plus its two consumer pins; two wrapper pins;
affected contract tests; the synthetic custody fixture; this prompt/report and consolidated
operations supplement; and short supersession links in existing operations guides. Exact file
hashes are carried in the final private inventory, including the report's final external identity.
Private configuration/evidence identities are deliberately omitted from public documentation.

Self-review checks scope, final readiness, strict topology, empty-profile failures/stale withdrawal,
pin closure, custody stages, initialization/reopen separation and recovery limitations. Separate
pre-commit review checks the complete diff, private/credential paths, secrets, generated artifacts,
unrelated changes and historical preservation. No new dependency or application API is introduced.

Offline engineering is ready for narrow artifact review. Configuration preparation is partial;
operator approval of exact successors, final HTTPS/recovery evidence, future populated/window/
rollback bindings, durable authority lifecycle permission and actual production acceptance remain
open. Final Git status/stat and all exact private artifact paths/hashes are supplied in the handoff.
No staging, commit, push or Azure activation is authorized or performed. Gate A remains BLOCKED.
