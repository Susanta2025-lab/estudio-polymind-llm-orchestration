# Phase 19B B03 — focused authenticated recovery compatibility correction

## Baseline and accepted integration

The starting master HEAD was 525ec113dd1edc86f10fd985e0e7a9a6d211244b. All nine
file identities in the consolidated remediation report matched, including the four
explicitly frozen sources. The historical report itself matched SHA-256
431bb31353a8a8230246880254b4c992e9b3f3d4c5c19ce15d4c032a72beb067.
Existing uncommitted changes were preserved.

Operator-supplied Trial 2 evidence establishes all fourteen normal stages, the
mandatory pause, masked restoration, cleanup and persistent export: exit 0,
LOCAL_STAGES_COMPLETE, approximately 141 seconds on systemd 255.4/Python 3.12.3.
That acceptance is retained. The archive identity is
2de90c0f448d1149e0e5db411a44409c4aa036b726a9ec9c4f536129fb0040a2.
The failed recovery archive is
3968e506d9d9ef8f0dac7020a999724064c52fb7cdf316b5ef1d53ebb63ca4f8.
Custody is accepted at the operator-supplied archive-transfer level. Neither the VM
nor Windows archives were accessed. No production firewall/Azure acceptance follows.

## Root cause and remaining uncertainty

The confirmed defect was recovery's equality comparison of every manager identity
field against its pre-removal snapshot. After the first persistent drop-in was
authenticated, journaled and removed, DropInPaths became empty. The next directory
intent revalidation rejected the change caused by the transaction's own progress.

Systemd's unit documentation permits GC of unreferenced inactive units. v255.4's
dbus-unit.c exposes DropInPaths from the unit object; client reference disappearance
queues units for GC. A subsequent named observation can encounter a newly loaded
identity reflecting current files. The zero-loaded-unit observation supports this
explanation; without an object-lifetime trace, GC/reloading is strongly supported,
not conclusively established as the exact observed mechanism.

References were evaluated and not adopted. The manager's RefUnit path validates
UNIT_LOADED, and references are tracked by client connection. A short-lived busctl
call would not hold authority across exit. A persistent D-Bus client would add work
without solving interruption/resumption, which still needs journal-derived proof.
No additional dependency or reference-lifetime assumption was introduced.

Authoritative sources consulted:

- https://www.freedesktop.org/software/systemd/man/255/systemd.unit.html#Unit%20Garbage%20Collection
- https://raw.githubusercontent.com/systemd/systemd-stable/v255.4/src/core/dbus-unit.c
- https://raw.githubusercontent.com/systemd/systemd-stable/v255.4/src/core/dbus-manager.c
- https://raw.githubusercontent.com/systemd/systemd-stable/v255.4/src/systemctl/systemctl-show.c
- https://raw.githubusercontent.com/systemd/systemd-stable/v255.4/src/shared/bus-get-properties.c

The last source confirms that a null invocation ID is exported as an empty array;
the recovery path accepts an empty ID after collection, while rejecting new nonempty
IDs that differ from the post-stop snapshot. No extensive Ubuntu-patch investigation
or real-systemd experiment was performed in this implementation task.

## Exact correction and invariants

Only the operations document's embedded recovery changes recovery behavior. It
derives missing nodes from the authenticated removed prefix and a known missing
pending intent. Every remaining node keeps its exact original identity/content;
removed/originally absent paths must remain absent. Directory contents and fixed
fixture leaves across manager lookup roots are checked, including definitions that
could otherwise hide behind an old cached object.

For each manager observation, all remaining owned drop-ins must still be reported.
Only already journaled removed drop-ins may disappear or remain in cache. Unchanged
cached identities and fresh loaded identities must retain the transaction description,
exact fragment, Id/Names and non-transient state. Fresh masks require their recorded
filesystem identity. Not-found is accepted only when the corresponding definition
and mask were removed by this transaction or authenticated absent originally, with
no remaining drop-ins and the expected empty fragment/default description. A missing
identity with a remaining definition is refused. This is not a blanket property bypass.

Every transition still requires terminal service state, zero PIDs, no pending jobs,
independent empty/removed cgroup proof, same boot/owner/source and verified journal,
archive and transcript custody. Service snapshots now include InvocationID; different
nonempty IDs are refused. Incomplete legacy snapshots missing that evidence are not
automatically upgraded or used to resume the failed trial.

Journal-before-removal, no overwrite/adoption, foreign-file preservation, archive and
transcript limits, final eight-name absence and the 60-second recovery deadline remain.
Fully journaled final removal can now be re-proven after reload/interruption without
old cached objects. Resumption issues no second name-based stop. No production helper,
probe, normal integration wrapper, manifest/seal or approval record was changed.

## Model, tests and review

The execution model has retained-cache, current-drop-in and aggressive collect/reload
modes. Recovery defaults to collection/reloading on inactive observations and records
cleared/new invocation IDs. This is a stress model, not a claim about real GC timing.
The normal dispatch lane retains its accepted behavior. A negative control explicitly
shows that the former immutable comparison rejects the supplied first-drop-in change.

Coverage includes all authenticated checkpoints under the three cache policies,
first-removal empty DropInPaths, collection/new-process resumption, foreign fragments,
descriptions, transient units, drop-ins and aliases, unexpected missing identities,
activity/PIDs/jobs/populated groups/new invocations, unrecorded deletion/recreation,
foreign directory/alternate-root entries, legacy journal refusal and final absence.
Existing evidence-size, transcript, archive-publication, journal-corruption, interruption
and foreign-data tests remain. Driver tests cover all four scenarios, failure authority,
source pins and tar/receipt integrity.

Local environment: Python 3.10.13 / pytest 8.4.2. No dependencies were installed.
No test executed guest lifecycle operations or contacted a VM/cloud/provider.

| Verification | Result | Elapsed |
|---|---|---|
| Initial authenticated checkpoint/resumption selection | 11 passed, 112 deselected | 43.22 s |
| First-removal/collection/foreign-state/legacy selection | 20 passed, 130 deselected | 61.56 s |
| Recovery/evidence/journal selection | 62 passed, 88 deselected | 192.07 s |
| Four-scenario driver, refusal and source-pin selection | 9 passed, 150 deselected | 27.08 s |
| Complete affected execution-model and review-remediation modules | 435 passed, zero failures/skips | 561.67 s |
| Embedded recovery/export syntax and changed Python syntax | PASS | Exit 0 |
| Changed Python compilation with external cache | PASS | Exit 0 |
| git diff --check | PASS | Exit 0 |

The consolidated affected command was:

```sh
python -m pytest -q tests/unit/test_phase19_guest_probe_execution.py tests/unit/test_phase19_review_remediation.py --junitxml=/tmp/b03-recovery-compat-affected.xml
PYTHONPYCACHEPREFIX=/tmp/b03-recovery-compat-pycache python -m compileall -q tests/phase19_shutdown_recovery_trial.py tests/unit/test_phase19_guest_probe_execution.py
git diff --check
```

Temporary log: /tmp/b03-recovery-compat-affected.log. JUnit records 435 tests with
zero errors/failures/skips. The affected guest module has 159 cases; review-remediation
has 276. No development test failure required another correction cycle. The full
repository regression suite was deliberately not repeated for this recovery-local task.

Implementation self-review checked expected transition derivation, saved/current
identity constraints, both pending-intent cases, namespace/remaining-file custody,
new invocation refusal, source pinning, descriptor cleanup, bounded output/bundles,
worker deadlines and failure authority. It retained the strict legacy-journal refusal.
Separate pre-commit review found no introduced secrets, credentials, private keys,
dependencies, developer-local paths, debug leftovers or unrelated changes. Structured
operator output is intentional. All seven unchanged identities from the prior report
and the historical report identity itself remain intact.

## Operational simplification

The separate recovery driver reuses the accepted normal wrapper's capture and source
verification. Its recovery-body SHA-256 pin authenticates the exact documented Python
procedure without changing accepted source hashes. Its four arguments are startup,
inhibited, restored and interrupted. Each requires a fresh Clean-Baseline transaction
on the same AI-Integration-Lab VM; none requires a new installation.

The operations document consolidates public-file transfer/root custody and one command
per scenario under an outer 600-second ceiling. Preparation uses original stage
deadlines through start, inhibit or restored-status. The accepted 125-second normal
survival trial is not repeated. Every recovery invocation is independently bounded
by 60 seconds. Interrupted mode exits 75 only after the first completed removal record
is durable, then resumes in a new worker process. Any other unexpected exit/timeout
stops without retry or normal cleanup.

The driver closes terminal.log before recovery; places live recovery output outside
the control workspace; verifies completion/final absence; preserves fixed evidence;
and packages source, timing/status rows and custody data into one fresh private tar
per scenario (48 files, 16 MiB ceiling). It prints the archive path/hash and a JSON
result. The operator transfers/verifies that archive before the next checkpoint reset.
No SSH credential, checkpoint or VM control is automated by the driver itself.

## Acceptance impact and remaining blockers

The production containment helper remains f5c1aa389349ba29ce0b9a060e4123db5a52c9a1d4ce6cedef521399f23ccb04;
the probe remains 930aa258dae46a736f0815b873d0ad5de31d2b92d7f442e7dc9d737dbca06cca;
the normal wrapper remains e1211bd82c64d3447ae99a2fe931df4baa6d496629a23a220b68fa475041226e.
Trial 2 normal acceptance is unaffected; no reapproval of changed production bytes or
application-image rebuild is required by this recovery-local change. The new recovery
procedure/driver identities need prospective review and separate execution authority.
Existing seals/private approvals and historical reports are untouched.

Real recovery validation of the four fresh scenarios and actual 60-second timing
remain pending. Mock tests do not establish guest acceptance or the precise collection
mechanism. The failed transaction is untouched and not retried. Fourth Azure trial
readiness remains NO and Operational Gate A BLOCKED. No staging, commit, push,
VM mutation, Windows evidence access or cloud/provider operation occurred.

## Current-task file inventory and identities

The working tree already contained six tracked modifications and four untracked files.
This task changes only the operations document and existing untracked execution-model
test module, and adds the recovery driver plus this prompt/report pair. Prior production,
probe, normal-wrapper, integration-test and historical artifact bytes are preserved.

| File | SHA-256 |
|---|---|
| docs/operations/phase_19_network_policy.md | dade2d5105a884c1792415b49aecbed025d747e1b629cb8a1db233b17bd50f0c |
| tests/unit/test_phase19_guest_probe_execution.py | 437760023db13476eea6eaf2a4fa5aebd5ec3b10bf567b1b8b1e44066eef5118 |
| tests/phase19_shutdown_recovery_trial.py | 32b2762b1f3bd5a2977db577f8a23584b1e1d6a9931966dc3fcdf01a8f7a2755 |
| docs/codex/prompts/phase_19b_b03_recovery_identity_correction.md | 132b412295aa3b3bb02eac2864e1570ad4add7507e794b183a8976a78583a735 |

This report's own SHA-256 is supplied in the Codex response to avoid self-reference.
The pinned recovery Python body is
cae8e3b4b59b23c03449d0ff8c22755106f8c25275cff01d8feb631fbdbf770c.
Normal integration acceptance is retained; corrected real recovery validation is
PENDING. No Git staging/commit/push/reset, VM mutation or cloud operation occurred.
