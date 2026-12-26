# Phase 19B B03 — fixed recovery approval parent correction

Offline implementation passes scoped validation and is ready for source review. No live operations, credential access, infrastructure ownership changes, commit or push occurred.

## Baseline and authority

HEAD is cf0dbfc2caf3cf21540f809f717179f78fb57da5. GitHub run51543954171 was independently read with gh: completed/success for that exact SHA. The initial index was clean. Two pre-existing untracked fifth-trial diagnostic Markdown documents remain untouched. Candidate CI has NOT run and no candidate commit exists.

The private deployment integration predecessor reconciliation explicitly finalizes /etc/polymind to mode0700 while retaining root:10001. The trial-six/manual-seventh and succession runbooks were inspected. No independent authority for a root:root fixed parent was established; the correction accepts only root:10001/0700 for the exact fixed approval. The file remains root:root0600, regular and single-link. Frozen references are hash-bound and reverified in the new private successor b03_fixed_recovery_parent_correction_v1.

## Implementation and reproduction

The existing fixture projected both UID and GID to zero. It now independently projects them for lstat and fstat, assigns only the fixed parent GID10001 by default, and leaves files and all other directories under the existing root custody model. Before source correction, the real preparation-to-recovery regression failed at prepare_recovery's old approval read with recovery private parent custody (1 failed). Evidence: /tmp/b03-parent-before.log.

The narrow _private_parent predicate applies only to APPROVAL and checks absolute, single-root, traversal-free path identity and exact root:10001/0700 custody. _owned is unchanged. Read and publication check named and descriptor parent custody; readback rechecks named custody. Fixed approval retirement rereads the protected file and checks descriptor parent custody before the existing no-clobber rename. Existing initial old-approval preflight therefore refuses invalid custody before durable entry creation, approval retirement or receipt mutation. Readers of siblings, staged authorities, snapshots, journals, locks and state retain their original rules. Application/provider architecture and public interfaces are unchanged.

Tests exercise real prior-boot preparation, current fixed approval readback/publication, one supervised recovery and receipt verification, genuine first recovery, same-boot replay refusal, historical records and interruption refusal using isolated fixtures. Added denial coverage includes parent GID0/other GID, independent wrong UID/GID, modes, file symlink/hard link, unrelated same filenames, sibling exclusion, descriptor-only group mismatch, parent replacement and publication/retirement preflight. Denial assertions retain predecessor bytes and prove no retired approval or entry journal exists.

## Validation

With POLYMIND_ROLLBACK_FIXTURE explicitly unset:

- Succession, rollback integration, containment unit and bootstrap/recovery correction: 469 passed, 18 skipped (disposable network-none namespace required), /tmp/b03-targeted.log.
- Review/remediation and relevant source pin checks: 276 passed, /tmp/b03-additional.log.
- Directory custody and authority lifecycle integration: 22 passed, 1 skipped (explicit isolated Docker custody fixture required), /tmp/b03-custody.log.

Total: 767 passed, 19 skipped. No live fixture was enabled. One attempted additional command referenced a nonexistent integration containment filename and collected no tests; the existing containment unit suite and actual custody/lifecycle suites above were run successfully instead. Changed Python compileall passed with external cache /tmp/b03-parent-pycache. git diff --check passed. Callback58368 bytes and unchanged helper65253 bytes both satisfy the65536-byte source bound. Full repository tests and Docker builds were not run for this scoped correction.

## Review, bindings and limits

Implementation self-review and separate pre-commit review inspected the complete source/test diff: no global ownership broadening, provider leakage, dependency/API change, secret, debug output, runtime artifact or unrelated tracked change was introduced. Trusted ancestors, identity checks, locks, independent guard, no-follow/exclusive creation, no-clobber rename, fsync, interruption refusal and historical evidence remain intact. Existing fixture ownership tuple indexing was corrected to return GID independently. The generic bounded-input test now uses the state directory rather than the newly modeled non-root-group fixed parent, preserving its original test purpose.

Private successor inventory binds the changed callback and tests, unchanged helper, predecessor callback hash and five frozen references. The accompanying manual binding requires recomputing only prospective callback/core-descriptor/succession-dependent hashes; no historical approval, receipt, seal, manifest or snapshot is repinned. Candidate transfer/installation remains a separate reviewed action with conflict refusal and preservation of the trial-six pair. No timing or operational authority changed.

Callback SHA256: 66341e4b95830f2e14b31129ded51b7a23820dea930b9ad92ac065a5c86596d9.
Test SHA256: 2984501e9a2e12a5d39e4998b382980e3aa5d0f60e9313994bcc312b3939f4c9.

Remaining gates are user review, separately authorized publication, exact candidate CI, and all existing operational approvals. The private successor is outside the repository. Changes remain unstaged; no commit or push occurred.
