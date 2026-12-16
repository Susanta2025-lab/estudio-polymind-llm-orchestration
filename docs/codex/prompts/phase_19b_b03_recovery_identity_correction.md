# Phase 19B B03 — focused authenticated recovery identity correction

Operator task scope, 2026-12-16. Preserve all prior uncommitted changes and the
accepted normal integration; implement recovery-specific correction only.

## Accepted baseline

Branch master, HEAD 525ec113dd1edc86f10fd985e0e7a9a6d211244b. Verify against the
consolidated remediation report and these reviewed source identities:

| Source | SHA-256 |
|---|---|
| network_containment.py | f5c1aa389349ba29ce0b9a060e4123db5a52c9a1d4ce6cedef521399f23ccb04 |
| phase19_shutdown_guest_probe.py | 930aa258dae46a736f0815b873d0ad5de31d2b92d7f442e7dc9d737dbca06cca |
| phase19_shutdown_trial.py | e1211bd82c64d3447ae99a2fe931df4baa6d496629a23a220b68fa475041226e |
| phase_19_network_policy.md | 9d38153f994977c06fc7c6b99280ddb7b8ee6069e8454c74bc8923ad16fb8099 |

Operator evidence establishes Trial 2 acceptance: fourteen stages, mandatory
125-second pause, masked restoration, cleanup and persistent export all passed;
LOCAL_STAGES_COMPLETE, wrapper exit 0, approximately 141 seconds. Environment:
Ubuntu 24.04.5, systemd 255.4-1ubuntu8.18, Python 3.12.3, unified cgroup v2,
Hyper-V, authenticated SSH retained. No production firewall or Azure acceptance.
Trial 2 off-VM archive: 2de90c0f448d1149e0e5db411a44409c4aa036b726a9ec9c4f536129fb0040a2.

## Failure and required correction

Fresh Clean-Baseline transaction passed prepare/reload/dependency/start. Recorder
closed before recovery. Recovery failed after 1.575 seconds, exit 1, with manager
identity changed. The first owned persistent application drop-in was journaled
removed; its directory was the pending intent; complete remained false. Saved
DropInPaths contained that removed file, current DropInPaths was empty, and later
inventory listed zero loaded units. Export was IDENTITIES_MATCH_INCOMPLETE.
Recovery off-VM archive: 3968e506d9d9ef8f0dac7020a999724064c52fb7cdf316b5ef1d53ebb63ca4f8.
Custody is established at archive-transfer level; do not retrieve either archive.

Investigate expected filesystem-derived identity changes, GC, reloading and foreign
replacement. Treat collection as strongly supported, not conclusively established.
Evaluate references versus journal-aware validation without assuming references
survive process interruption or client disconnection. Choose a minimal reliable fix.

Keep exact initial authentication, same boot, terminal/kernel proof, durable
journal-before-removal, archive/transcript integrity, exact remaining ownership,
foreign data, activation/replacement refusal, final absence and 60-second deadline.
Never blanket-ignore changed drop-ins/missing identities or stop unauthenticated names.

Test first drop-in removal/empty paths, collection and expected transitions,
foreign/recreated units, activity/jobs/populated groups, interruption/resumption,
unrelated data and final absence. Retain all evidence/journal regressions. Run
affected modules and syntax checks; do not unnecessarily repeat the full repository suite.

Prepare concise automated recovery validation for startup, inhibition, valid
restoration and journaled interruption/resumption. Each uses a fresh transaction
from AI-Integration-Lab's existing Clean-Baseline checkpoint and existing SSH/SCP,
not a newly installed VM. Automate stages, timing, evidence and reporting.

## Boundaries and report

Preserve accepted production helper and normal wrapper unless an essential concrete
defect requires otherwise. No VM/Windows archive access, failed-transaction retry,
cloud/provider operations, private approval/seal changes, Git staging/commit/push/reset,
unrelated changes, new frameworks or speculative security expansion. Return one
report with root cause/uncertainty, correction, regression, hashes, normal acceptance
impact, procedure and blockers. Real recovery validation remains PENDING; fourth
Azure trial readiness NO; Operational Gate A BLOCKED. Stop after the report.
