# Bounded recovery succession

This procedure supports a completed, restored, stopped, empty-inventory
pre-Docker deployment retained across a kernel reboot. It does not authorize
execution. Candidate review, exact-commit CI, current operator authority and the
private state-specific procedure are prerequisites. Existing Docker-backed
rollback and ordinary admission retain their existing contracts.

The callback refuses conflicting or repeated receipts before calling recovery.
A same-boot completion is not executed again. An expired prior-boot approval is
historical evidence, never authority for a new invocation. Moving a refusal
earlier alone cannot supply the new boot's recovery proof.

## Separate decisions

1. Observe the actual boot, settled jobs, retained controls, manifest, snapshots,
   six restored targets, old receipt and its exact approval. Verify independent
   management and returned root results. Do not expect another timer catch-up.
2. Separately approve the reviewed candidate pair, a current recovery descriptor
   and a succession descriptor. The latter binds prior receipt and approval
   bytes, new descriptor, actual boot and bounded validity. Stage only at the
   callback's fixed per-boot input location. Never replace an existing candidate
   or the old fixed approval manually.
3. Execute `prepare-recovery` once through the reviewed supervised sandbox. It
   preserves the predecessor and establishes denial only. It never stops a
   workload, starts Docker or changes a deployment seal. Independently verify
   guard ownership, exact application/updater inhibitions and returned results.
4. Apply only separately approved, observed-state-specific runtime actions.
   The existing pre-Docker supplement governs service/socket masks and conditional
   graceful containerd quiescence. Unknown workloads or consumers require STOP.
5. After preparation and a separate supervised execution decision, invoke
   `recover` once. The existing authoritative proof must pass before the old
   fixed receipt is retired. Only genuine successful recovery can publish a new
   fixed receipt. Independently verify all six targets, stopped state, retained
   guard, inhibition, mode, current boot and approval binding.
6. Fresh installation and readmission require a separate decision in the same
   boot. Preserve old sources, manifest, snapshots, inventory and timer before
   installing current bindings. The unchanged helper consumes only a matching
   same-boot pre-Docker receipt, then performs its ordinary history archive.
   Restoration never grants startup. A second reboot requires another expressly
   bound succession; it cannot preserve the previous boot's proof.

## Fixed transaction and interruption contract

The existing nonblocking host lock excludes callbacks and supervised recovery.
The callback also uses the existing containment lock in host-then-containment
order; no lock is held across human decisions. Open descriptors pin both lock
files and their directories, and identity checks detect replacement. A transient
invocation retains existing runtime-directory properties, sandbox, timeouts and
fallback engagement. Jobs must settle before a subsequent action.

A small protected per-deployment/per-boot journal sits outside containment and
the helper's reserved history directory. Durable intent precedes consequential
changes. Exclusive, bounded, no-follow, single-link copies preserve the exact old
receipt, approval and candidate sources; file and directory synchronization and
readback precede retirement. The old approval is retired within its own filesystem;
its durable private copy already exists if the two state roots differ. There is
no cross-device rename fallback.

Preparation leaves the predecessor receipt fixed in place. Recovery checks the
prepared journal, fresh authority, guard, inhibition and complete pre-Docker proof
before recording execution intent and retiring that receipt. After restoration,
proof and authority are checked again. A durable commit precedes exclusive atomic
publication of the normal receipt. Filesystem publication is not an atomic
transaction with systemd or the kernel.

An incomplete directory, partial file, missing counterpart, changed authority,
expired window, conflicting successor, replaced lock or uncertain publication
requires STOP. No automatic replay, deletion, reset, guessed rename, receipt
relabelling or cleanup command is supported. Preserve available denial and use
approved safety-first closure. A successful publication followed by transport
loss is observed, never submitted again as a diagnostic.

## Compatibility and acceptance

The containment helper and trusted-input ceiling remain unchanged. Candidate
and callback bytes must pass its actual bounded reader. Retained canonical
identities and historical approvals remain immutable. A future corrected callback
needs its own distinct candidate location, explicit hashes, review and successful
exact-commit CI; source changes do not authorize a guest migration.

Offline fixtures exercise genuine parsers, protected files and recovery/handoff
decisions with host effects replaced at their boundaries. They do not establish
actual kernel, systemd, filesystem crash durability, management continuity or
autonomous rollback acceptance. The historical bootstrap failure remains unknown.
