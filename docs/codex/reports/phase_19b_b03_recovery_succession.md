# Phase 19B B03 recovery succession correction

N1 is implemented for offline operator review. It does not establish a new
accepted release or operational acceptance. The accepted parent remains
`59ea1ac4b9635c7cf2108e5ae9763f53183aa413`; CI `51022896928` covers that parent.
No commit, push, VM, cloud, credential, image or application operation occurred.

## Demonstrated problem and bounded change

The original callback called recovery before refusing a conflicting completion
receipt. A red regression observed that execution, then verified the corrected
preflight prevents it. Moving that refusal alone would still leave no supported
route to a new boot's proof.

The callback now classifies fixed receipt/journal state under the existing host
lock before recovery side effects. Exact same-boot completion is refused without
replay. A prior-boot completion requires distinct current authority bound to the
exact old receipt/approval, deployment/seal/manifest, candidate pair, boot, mode
and bounded window. The old approval is evidence, never renewed implicitly.

One new `prepare-recovery` action supports only a stopped, fully restored,
empty-inventory pre-Docker predecessor with absent restored application/updater
fragments. It preserves evidence and restores denial through the existing helper,
exact inhibitors and app/updater masks. It performs no workload stop, Docker
start, socket probe or application admission. Runtime preparation and final
supervised recovery remain separate human decisions.

Exclusive bounded copies, no-follow directory traversal, ownership/mode/link
checks, readback and file/directory synchronization preserve predecessor bytes
outside containment and the helper's reserved history path. Approval retirement
stays within its filesystem. There is no cross-device fallback or overwrite.
Durable intent precedes consequential changes; incomplete or conflicting
transactions stop without automatic replay, reset or cleanup.

After independently accepted preparation, the genuine authoritative pre-Docker
proof precedes receipt retirement. Successful real recovery and repeated context
checks precede the normal receipt's final no-clobber publication. The existing
receipt format and fixed-path readers remain unchanged. The helper alone performs
the later separately authorized history/readmission transition.

The existing host-then-containment lock order is retained. Descriptors pin both
lock files and directories; replacement, including immediate inode reuse, is
detected. No lock is held across human decisions. Late authority, guard or
restoration changes prevent final receipt publication. Filesystem publication
does not make kernel and systemd changes atomic; interrupted states remain denied.

## Preserved contracts and source compatibility

The containment helper is unchanged at 65,253 bytes. The callback is 57,255 bytes;
both pass the genuine 65,536-byte bounded reader. No limit or unpinned import was
introduced. The only new import facility is Python's standard-library interface
to Linux no-clobber rename. Normal rollback, Docker-backed recovery, same-boot
admission, bootstrap, profiles, empty host UDP, shutdown assertions, credentials,
WP2 source identity and application images remain preserved.

An existing recovery candidate must not be overwritten. Prospective migration
uses a distinct reviewed callback/helper pair and separately approved bindings;
old canonical controls, seal, manifest and snapshots remain retained. Successful
CI on the eventual exact new commit is required before operational use.

## Verification and limits

The final affected-module selection passed **728 tests**, with **18 existing
privileged integration cases skipped** and the privileged fixture unset. This
includes **104 succession cases**. The first failing parent regression was an
expected red result; final succession verification passed. Scoped compilation,
shell syntax-only checking and whitespace checking passed. The wider mixed
legacy-probe selection was interrupted without a completion verdict; it is not
reported as PASS or FAIL. The separately selected legacy mask/lifecycle/source-pin
checks passed **50 tests**, with **133 deselected**, in 951.04 seconds. The
completed selections therefore total **778 passed and 18 skipped**; trace capture
rechecks two included cases and is not added to that total.

Fixtures use real parsers, protected temporary files, no-clobber publication and
decision paths. Host effects and ownership/kernel facts are modeled at boundaries.
Coverage includes missing barriers, failed terminal units, first use, duplicates,
current-boot recovery, ordinary history handoff, second reboot, Docker-backed
recovery, changed/expired inputs, locks, partial writes and interrupted stages.
Self-review corrected empty-journal interruption handling, lock inode reuse and
late guard/publication checks within N1 before final verification.

These are synthetic crash-boundary tests, not actual power-loss, guest filesystem,
kernel, systemd or transport acceptance. They do not prove autonomous rollback or
application readiness. The historical bootstrap failure remains unknown.

## Operational disposition

The private successor contains separate proposed approvals, candidate migration,
manual commands, evidence checkpoints, failure/closure rules and timing. Full
manual validation still exceeds the existing duration and financial proposal.
Any longer session or reduced objective needs a separate operator decision; no
window, spending or execution authority was issued. A receipt becomes historical
after another reboot, so splitting the work cannot assume preserved same-boot
eligibility. Gate A remains blocked.

## Upstream principles used

Canonical snapd distinguishes unchanged and changed kernel boot IDs in its
[restart manager blob](https://api.github.com/repos/canonical/snapd/git/blobs/560587860a3232716161cf4f23c3df744d5a2825)
and [verification test blob](https://api.github.com/repos/canonical/snapd/git/blobs/5f00c9a1a30a9b4ce3b3b11475ab35310d177b92).
PolyMind additionally requires its own current authority and complete proof.
[systemd boot assessment](https://systemd.io/AUTOMATIC_BOOT_ASSESSMENT/) and
[Mender transitions](https://docs.mender.io/overview/customize-the-update-process)
illustrate separating verification, commit and rollback. [Kured locking](https://kured.dev/docs/configuration/)
illustrates maintenance exclusion; no Kubernetes component is used.
[SQLite atomic commit, section 8](https://sqlite.org/atomiccommit.html#_testing_atomic_commit_behavior)
informs interrupted-write tests and durable ordering. None of these references
establishes PolyMind operational safety or contributes imported implementation.
