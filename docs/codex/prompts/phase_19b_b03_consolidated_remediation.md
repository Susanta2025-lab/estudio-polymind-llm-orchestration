# Phase 19B B03 — consolidated production compatibility and recovery remediation

Operator implementation scope, 2026-12-16. This records the supplied implementation
prompt's operative requirements; it grants no guest or cloud execution authority.

Implement the minimum defensible corrections for DIAG-01 and DIAG-02, preserving
the previously accepted diagnostic findings and twelve successful Trial 1 stages.
Do not repeat the forensic investigation or retrieve the failed VM/Windows archive.

## Frozen starting baseline

Branch `master`, HEAD `525ec113dd1edc86f10fd985e0e7a9a6d211244b`.
Preserve existing uncommitted operations documentation, guest probe corrections
and the untracked guest execution test module. Verify before implementation:

| File | SHA-256 |
|---|---|
| deployment/phase19/network_containment.py | 7658d5759735533d73aba81d475d19120dbb588be61c270b62878c7c707ac56f |
| tests/phase19_shutdown_guest_probe.py | 08200a476f559db3aa3077f6bc79bac39dc3ee2421b075b38b5fc3b6b3e56b82 |
| docs/operations/phase_19_network_policy.md | d6f38af8ff81a54dff3fcfa0c32582abe587212b62d018d65b268a2d4206fe27 |
| tests/unit/test_phase19_guest_probe_execution.py | 54c2fecc2fde88963dc84601b15d3daa4a0f6f9a5e8937927ab21a2bc159cc8b |

## Authorized changes

1. Prove approved absent-original masked restoration despite the observed v255
   `NeedDaemonReload=yes` with retained drop-ins. Keep strict loaded-unit checks,
   transaction/boot/prior proof, trusted absence/mask/gates/drop-ins, terminal PIDs,
   no jobs, stable identity, independent cgroup proof and existing rollback authority.
   Preserve and explicitly test `UNBOUND_MASKED_UNIT` and compound precedence.
2. Correct guest/production models and add both-service, mixed-original and fault
   coverage. Demonstrate that the frozen helper rejects the legitimate new model.
   Model no guarantee about real manager cache lifetime or systemd acceptance.
3. Validate bounded control evidence before lifecycle actions; revalidate afterward.
   Separately preserve the full 120,335-byte transcript with bounded size/hash custody.
   Stage and verify archives, retain journal-before-removal, no overwrite/adoption,
   explicit ambiguous-publication STOP and the original 60-second recovery deadline.
4. Provide a bounded fourteen-stage local wrapper with unchanged stage timeouts,
   the 125-second pause, UTC/elapsed/exit records, concise nonpaged diagnostics,
   immediate failure stop, no cleanup after failure and automatic bounded export.
   Recovery trials remain separately authorized; no automatic recovery/cloud action.

Reconcile new public hashes and prospective production manifest/seal/package approval
bindings without changing private approvals, existing seals or historical evidence.
Assess application build-context continuity; do not rebuild absent changed inputs.

Perform focused tests, complete affected modules, full applicable local regression,
syntax/compilation, diff checks, implementation self-review and separate pre-commit
review. Report actual outcomes, counts, skips and timing, changed-file identities,
artifact reconciliation, simplified trial procedure and remaining material blockers.

## Operational boundary

No new dependencies/frameworks, unrelated changes, weakened acceptance, VM/Windows
evidence access, guest lifecycle/recovery execution, Azure/AWS/inference operations,
private credentials/approvals, Git staging/commit/push/reset. Never use `path` as a
shell loop variable. Trial 1 remains isolated and unrecovered. Operator-supplied
evidence establishes off-VM custody; do not recertify it by accessing its archive.

Finish implementation and the consolidated report, then stop. Real systemd validation
remains pending, fourth Azure trial readiness is NO and Operational Gate A is BLOCKED.
