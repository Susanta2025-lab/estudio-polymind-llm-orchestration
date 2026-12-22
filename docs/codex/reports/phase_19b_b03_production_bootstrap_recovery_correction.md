# Phase 19B B03 — production bootstrap and retained-state correction

21 December 2026 implementation; 22 December 2026 B1 successor.
Offline candidate for operator review; Gate A **BLOCKED**.

## Assessment

The four demonstrated source constraints now have bounded implementation paths and targeted
offline coverage. The original fifth-trial failed predicate and SSH reset cause remain **UNKNOWN**.
These corrections do not establish production compatibility, successful recovery or application
acceptance. The original seal, expired trial window and historical approvals cannot authorize a
later deployment. Actual retained state and pre-Docker eligibility remain pending observation.

Local `master` remains at accepted parent `ed41043100005c24bdec2c55e0409604b788d85b`.
Exact-commit CI `50757481797` SUCCESS is preserved historical evidence from diagnostic v2;
no new CI run was invoked. That run does not accept this uncommitted correction. Origin identity
is `Susanta2025-lab/estudio-polymind-llm-orchestration`. The two pre-existing untracked fifth-trial
diagnostic documents are unchanged, including their corrected historical initialization account.

## Requirement, implementation and limits

| Demonstrated requirement | Minimum implementation | Preserved boundary / limitation |
|---|---|---|
| Old-boot seal cannot prove new-boot ordinary inhibition | A fixed root-custodied, current-boot/window recovery approval binds original deployment/seal/manifest and corrected candidate pair. A supervised callback takes the existing lock, verifies original controls/snapshots and fresh inhibition/stop proof, and restores only installed-or-before target identities. | Original seal is never edited. Ordinary same-boot admission is unchanged. Wrong, partial or conflicting evidence stops recovery. No new issuer, signer or independent execution authority. |
| Restoration cannot grant subsequent startup | A separate readmission approval binds the recovered receipt and fresh deployment ID, actual manifest, current policy/window and old/new timer identities. `prepare-successor` archives original records intact, creates a fresh same-boot `handoff` seal and retains the guard. `finish-successor` verifies actual management-only enforcement, empty application membership, fresh callback/snapshots and exact future timer before ready. | Recovery and readmission are separate operator decisions. Guard deletion occurs only with the ordinary workload-denying baseline effective. Interrupted transactions remain denied; no reset/resume-by-hand. Only positively proven pre-Docker receipts currently support this fresh handoff. |
| Docker can be inhibited before workloads start | Explicit alternative proof: empty manifest container inventory; masked service/socket; terminal manager/cgroup state; reviewed daemon command/drop-ins; protected empty default container storage; no custom roots/runtime tasks; consistent host process evidence excluding survivors. Proof is repeated after restoration. | No Docker RPC or socket activation in this branch. Active containerd, unrelated/surviving tasks, unknown roots, churn or missing evidence STOP. Missing daemon alone is insufficient. Existing active-daemon rollback remains. Guest eligibility has not been established. |
| Initial dynamic HTTPS is empty until acknowledgement | Existing management resolver produces host-only timed entries; baseline and those entries commit atomically through the existing generator and nft transaction. | Approved destination names, port restrictions, DNS exclusions, TTL/window limits, empty UDP, static platform permissions and kernel comparison are unchanged. Application permissions remain empty. No permanent cache or broad established-flow grant. |
| Generic errors and automatic restarts hide the first failure | Fixed action/stage/reason/type identifiers and numeric metadata cover source/policy, reconciliation, clear, resolution, kernel apply, continuity, helper correspondence/publication, watch and withdrawal. `Restart=no` and a bounded journal burst preserve one terminal first attempt. | Nonzero exits and enforcement remain. No raw exception text, subprocess stderr, endpoint inventory, policy or credential output. Bootstrap and stop-post actions remain distinguishable. |

The armed callback can engage from `handoff`; a failure before final readmission therefore does
not disable autonomous rollback. Final readmission requires more than five minutes to the exact
approved rollback deadline. Ready-state operation does not require the recovery approval, while
recovery never bypasses ordinary ready/admission gates.

The pre-Docker proof intentionally supports a positively established subset. It does not claim
that the fifth guest's containerd/process/storage condition meets it. An ineligible actual state
requires a specific disposition, not a bypass, blanket reinstall or a claim that more engineering
is already necessary. Normal Docker-backed restoration does not dispose of retained container
records for a fresh deployment; that later handoff remains a separate decision boundary.

## Affected source and hash reconciliation

The shared boundary is the three existing host controllers. No application interfaces, runtime
initializer, Docker images, credentials, trust material, network profiles or external software
changed. Changes to callback service, engagement service, timer and Docker/application persistent
gate bytes are unnecessary; they remain accepted originals.

| Current candidate | SHA-256 |
|---|---|
| `deployment/phase19/network_policy.py` | `464e6faef180d845fe4f2b7636e8d6107c28b08f7878fb1817ea13ae9fda37bf` |
| `deployment/phase19/network_containment.py` | `1084bfec6e25cf0d48bd4f34cbf831114b424a6d45305e597ce2dd398ae881ab` |
| `deployment/phase19/network_rollback.py` | `bd6828db8e622115615d02ad5fcad9f5549ee5f71754ab3be79048c0d1c8a4e8` |
| `deployment/phase19/polymind-network.service` | `98b1e58842811a06b6eb3ee07d8b120298087d1b2792cc095642e8f3430fbb94` |
| `maintenance/phase19/gateway_endpoint.py` | `a20f3be2d85548aa3c711790211501f1cac53f49b037ac8b6bb4274d597e10e9` |
| `tests/phase19_shutdown_trial.py` | `069930fef8d3ba103b65d5dfd531e2ba3057b94dd13a06d895afb01902793ac5` |
| `tests/phase19_shutdown_recovery_trial.py` | `35bdf1801695630374d5c8284ec3a970b17a9c037296e23868d45ca6d0894227` |

Policy source -> helper and gateway observer -> helper wrapper -> recovery driver pins were
reconciled. The embedded historical recovery body and digest remain unchanged. The source probe
itself is unchanged. Pin substitutions are prospective bindings, not a repeated or extended
Hyper-V acceptance. Historical source tables/approvals retain their original scope and hashes.

The WP2 preparation identity is unchanged:
`45a22d1651be76fcb03a9065323667492baf0a1b2e2ee6bd32fb7d617cd389d1`.
All seven fingerprint inputs were compared with HEAD and are unchanged. The coordinator was not
run. Host-controller attachment approvals, actual guest inventory, policy/window and rollback
bindings nevertheless need successor review; the old manifest is not rewritten to fit new code.

The complete 15-file change inventory consists of the seven files above; the integration operating
supplement; this report and its prompt; the new focused correction tests; and updates to existing
containment, review-remediation, guest-probe pin and rollback integration test fixtures. The private
inventory records exact hashes of all 15, their HEAD predecessors where applicable, unchanged
controls, evidence bindings and the two preserved untracked diagnostics. Report self-hash is
recorded there to avoid a self-referential public artifact.

## Targeted verification and review

**Historical v1 verification: 662 tests passed in 4.71 seconds.** Selected existing policy, containment, review-remediation
and gateway unit suites; the new bounded correction suite; two wrapper/source-pin checks; and
rollback integration `OfflineDefaults` were run. All kernel, PID1, process and daemon interactions
in the new tests are synthetic. Cases exercise wrong authority/identity/boot/window, immutable
history, partial/conflicting handoff, interrupted publication, complete pre-Docker proof and
survivor denial, normal Docker-backed rollback, same-boot ordinary denial, guarded handoff and
timer margin, atomic management-only transactions, expiry/DNS denial and safe first-failure stages.
The existing full expected/current kernel semantic tests remain in that selection.

Scoped compilation and `git diff --check` passed. No full regressions, VM probes, DNS queries,
real nft operations, Hyper-V trials or image operations were run. An earlier broader mixed unit
selection containing guest-wrapper execution tests was interrupted without a completion verdict;
it is not counted as passing. That v1 selection completed; it was not rerun for B1. New fixture mistakes
found while authoring tests were corrected before that run.

Implementation review identified and corrected the `handoff`-to-rollback engagement edge case,
required the fresh callback snapshot check before final guard removal, preserved historical bytes
on interrupted archival, refused unreviewed Docker drop-ins and avoided dependence on systemctl
property output order. Pre-commit review found no protected payloads, private keys, endpoint
inventories, environment files, image or dependency changes in the correction. No commit/push,
Azure/Hyper-V activation, guest command, credential operation or runtime initialization occurred.

## Required approvals and shortest operational route

Use the [single operating sequence](../../operations/phase_19_b03_deployment_integration.md#one-ordered-recovery-and-deployment-procedure)
and the private successor `b03_production_bootstrap_recovery_correction_v1/runbook.md`.
It supersedes only affected v3 instructions and preserves its comparative external findings.
No additional vendor theory establishes the original failure's cause.

1. Operator review/acceptance of this source inventory; user-controlled commit/publication and
   exact-revision CI under the established acceptance procedure. No Git operation is authorized here.
2. Current rights/CRL/credential and financial reconciliation, fresh exact UTC recovery window,
   A1/A2, expected timer catch-up and explicit supervised recovery/candidate installation approval.
   Recovery-only activation must stay recovery-only.
3. Actual retained observation and independent root result receipt; original callback settlement;
   old manifest/inventory/seal/snapshots/controls correspondence; positive workload proof. Execute
   only the supported approved recovery branch, then verify restoration, guard and completion receipt.
4. Separate fresh-deployment/readmission authority, actual new before-state manifest/inventory,
   same approved management names with a current window, future absolute timer and source bindings.
   No stale seal/acknowledgement/window or historical financial approval is reused.
5. One actual bootstrap with sanitized first-failure checkpoint and immediate STOP on failure.
   Require real systemd sandbox/kernel correspondence, DNS/TTL and complete firewall-path acceptance,
   SSH relay continuity and independent result return during restrictive states. Offline success
   establishes none of these guest outcomes.
6. Only after admission/recovery pass: gated Docker, retained artifact/runtime continuity,
   separately approved initialization if genuinely all seven absent, existing application/TLS/CRL/
   gateway readiness, then scheduled rollback/restoration proof and verified deallocation/spend.

Successful credential installation, runtime input/trust provisioning, immutable image admission
and accepted Hyper-V/shutdown results should be reused after continuity checks. No blanket
reinstallation, image rebuilding, authority renewal or repeated campaign is justified. Historical
conditional initialization authority does not carry forward. Provider, Chat and independent
execution remain prohibited. Fresh spending/activation/runtime authority is not created here.

Acceptance readiness: **offline correction ready for operator review**. Retained guest recovery,
sixth-trial readiness and Operational Gate A remain **BLOCKED pending actual prerequisites and
acceptance**. No further development cycle is initiated automatically.


## 22 December 2026 — B1 resolution and bounded re-review

The consolidated pre-approval review correctly withheld approval: the new pre-Docker path required
Service-only `MainPID`, `Restart` and `SuccessExitStatus` from `docker.socket`. systemd v255 does
not export them for sockets; `--all` does not fabricate missing properties. The prior positive
fixture replaced the property reader with service-shaped data, concealing the deterministic refusal.
That review finding concerns this correction candidate, not the UNKNOWN original fifth-trial cause.

The B1 delta is limited to the exact property selection for `docker.socket` and its non-applicable
MainPID check. The original 16-field service schema remains required for service units; the socket
schema requires the 13 genuine fields. Socket `ControlPID=0`, terminal lifecycle, recognized task
accounting, slice/cgroup identity and actual mask correspondence remain mandatory. No missing field
receives a default. Duplicate, unknown, malformed or missing required properties retain denial.
The pre-Docker implementation body is unchanged (only its docstring was shortened); all existing
independent cgroup, process, storage and two-observation checks remain. No general unit abstraction,
network/authority expansion or change to the other three corrections was made.

Authoritative definitions examined: systemd **v255**
[Socket](https://github.com/systemd/systemd/blob/v255/src/core/dbus-socket.c),
[Unit/cgroup](https://github.com/systemd/systemd/blob/v255/src/core/dbus-unit.c),
[socket cgroup context](https://github.com/systemd/systemd/blob/v255/src/core/socket.c), and
[property serialization](https://github.com/systemd/systemd/blob/v255/src/systemctl/systemctl-show.c).
The Socket interface exports ControlPID; its common cgroup context supports TasksCurrent, Slice and
ControlGroup. Absent Service properties are omitted, while present empty values remain explicit
with --all. Those distinctions are exercised rather than replaced by synthetic zero fields.

Current B1 verification comprises **223 passing tests in two invocations**:

- Correction module selection: **154 passed in 0.75s**. Exact command:
  `python -m pytest -q --tb=short tests/unit/test_phase19_bootstrap_recovery_correction.py -k 'socket or predocker or daemon_absence or process_scan or callback or handoff or readmission or recovery or ordinary_workload or armed_rollback or service_property'`.
  The expression also matches the module name, so it selected all 154 cases of that correction
  module, including its unchanged cases. It did not repeat the 662-test selection or a full suite.
- Directly dependent service/cgroup/parser and pin checks: **69 passed in 0.81s**. The explicit nodes
  in `test_phase19_containment.py` were `test_missing_required_property`,
  `test_duplicate_positive_then_zero_and_malformed_records`,
  `test_shutdown_invalid_or_contradictory_properties`, `test_255_empty_cgroup_complete_proof`,
  `test_bound_masked_restoration_and_repeat_without_prior_refusal`, `test_bad_or_populated_events`,
  and `test_contradictory_pids_current`. The two guest-probe module nodes were
  `test_prospective_source_bindings_match_public_artifacts` and
  `test_recovery_validation_pins_preserve_the_accepted_sources`.

The pre-Docker and handoff fixtures now return serialized systemctl replies through the actual
`properties()` and `terminal()` implementations. A callback bridge invokes the actual pre-Docker
proof twice, and fresh handoff reaches that same proof/parser. Negatives cover every required socket
property, unwanted service fields, active/ambiguous state, invalid masks, changed observations,
surviving process/cgroup evidence, strict service requirements and unsupported retained states.
Kernel/PID1, outside-B1 authority/inhibition and filesystem observations still use documented
synthetic fixtures; these results are not live recovery or production acceptance.

Scoped compilation of the five changed Python files and `git diff --check` passed. No Hyper-V/Azure,
credential/runtime/image operation or broad regression ran. The historical broader selection still
has **INTERRUPTED_NO_COMPLETION_VERDICT**. A bounded source re-review confirmed the exact service
contract, positive socket parser/proof, restoration/handoff bridge, unchanged pre-Docker body and
other controls, current pin graph and unchanged WP2 fingerprint.

B1 advances **eight existing paths** within the same 15-file public inventory: the containment helper;
the correction test module; both shutdown wrappers; the guest-probe pin test; this report; its prompt;
and the integration operating supplement. No public path was added or removed. The current source
table above contains successor identities. The frozen v1 private records remain unchanged; v2
archives the eight predecessor public files byte-for-byte, binds the current complete 15-file
inventory and carries the prospective runbook. Old approvals/guest manifests are not rewritten.

Bounded re-review verdict: **READY_FOR_OPERATOR_APPROVAL**, with no remaining demonstrated B1
blocker or additional material concern. Operator approval remains PENDING; subsequent normal CI
must correspond to the actual user-committed revision. Actual retained state, current authority,
management/recovery/application and autonomous rollback acceptance remain pending. Gate A BLOCKED.
