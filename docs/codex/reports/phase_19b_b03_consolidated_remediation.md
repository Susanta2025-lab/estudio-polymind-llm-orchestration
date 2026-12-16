# Phase 19B B03 consolidated remediation — 2026-12-16

## Scope and baseline

The operator authorized implementation of DIAG-01/DIAG-02 and simplified local
integration only. Branch master, HEAD 525ec113dd1edc86f10fd985e0e7a9a6d211244b,
the three expected dirty/untracked paths and all four supplied starting SHA-256
identities matched before editing. Existing uncommitted context/lifetime corrections
were preserved. The prompt scope record is in the corresponding prompts directory.

No failed-VM, Windows archive, cloud, protected credential or operational approval
access occurred. Operator-supplied evidence establishes Trial 1's off-VM custody.
That transaction remains isolated and unrecovered. Its twelve successful stages
and mandatory pause remain accepted observations, not a claim of full acceptance.

## DIAG-01 implementation and rationale

Only deployment/phase19/network_containment.py changes production behavior.
effective_inhibition keeps NeedDaemonReload=no for ordinary loaded units. A masked
unit first requires an approved absent definition and prior proof context; the
outer proof_context still authenticates boot, containment identity, sealed controls
and guard state. The masked branch allows only the two recognized reload-boolean
values and proves inhibition independently through the exact trusted runtime mask,
matching manager fragment, definition absence, terminal lifecycle, zero PIDs/no
jobs, exact retained drop-in paths/bytes, Restart=no and persistent gate integrity.

check_inhibited performs two masked observations and compares mask device/inode,
manager properties and inhibition identity. It grants no shutdown acknowledgement:
quiet still requires independent recursive-empty/verified-removed kernel proof and
revalidation. Its terminal-first rejection order remains. Unbound masked units
report UNBOUND_MASKED_UNIT before reload/status faults; loaded configuration-error
and existing unsafe-success-status precedence remain intact. No context/seal schema,
command acknowledgement, role/provider boundary or authority is broadened.

Production rollback caller ordering was inspected and left unchanged: prior stop
proof precedes restoration, then final inhibition and shutdown proofs precede policy
table removal/completion. Tests now include both mixed original-definition cases.
No exact Ubuntu patch attribution is required to interpret the reload flag as
insufficient evidence; the independent mask proof is deliberately state-specific.

## DIAG-02 implementation and rationale

The reviewed public guest probe now owns reusable bounded evidence functions. The
documented recovery authenticates the unchanged fixed transaction before preserving
its quiescent terminal.log separately on verified local persistent storage. A full
copy and small transaction-bound size/SHA-256 receipt are fsynced and reverified.
The transcript limit is 1 MiB, roughly eight times the observed 120,335 bytes;
existing control limits (65,536 bytes/file, 48 files, 4 MiB/archive) remain unchanged.
Oversized transcripts are refused intact, never truncated. A changing transcript,
failed persistence or mismatched receipt cannot authorize lifecycle operations.

Control evidence is validated before reload/stop and revalidated afterward. Only
the expected post.jsonl append may change; its prefix and inode must remain bound.
Archive members come from verified bounded snapshots, not a concurrently growing
terminal stream. The exclusive staging tar is fsynced, read back and checked for
exact regular members/content before no-overwrite publication. The initial durable
journal still precedes every removal. Staging leftovers, orphan archives, pending
publication, malformed journals and lost manager identities retain explicit STOP
semantics; no ambiguous transaction is automatically adopted or retried. The
60-second recovery deadline remains unchanged.

The exporter reuses the same pinned public evidence implementation and reports
missing/unreadable artifacts. Its fresh private export manifest binds the entire
bounded transcript size/hash. The manifest is evidence, never recovery authority.
Manual recording instructions now require closing terminal.log before recovery;
recovery output/status is retained separately.

## Simplified second local integration

tests/phase19_shutdown_trial.py is a standard-library wrapper with run/export only.
After separately approved transfer/hash/prerequisite checks on a fresh transaction,
the normal command is:

```sh
timeout --kill-after=2s 900s python3 -I /run/b03-shutdown-proof-v2/trial.py run
```

It preserves all fourteen original stage deadlines and the 125-second pause under
130 seconds, writes UTC/elapsed/exit rows, captures nonpaged bounded output, stops
before every later stage after failure and never invokes recovery. Fixed read-only
failure diagnostics and a 30-second persistent export are the only follow-up actions.
The recorder closes before export. Output exhaustion is an explicit incomplete
capture STOP; killing clients does not prove PID1 jobs cancelled. Outer interruption
can prevent export and requires separately authorized evidence preservation.

Authenticated recovery trials remain separate, fresh, identifiable and authorized.
No command from these procedures was executed against a guest in this task.

## Regression evidence

The guest model now retains masked DropInPaths, reports NeedDaemonReload=yes and
the runtime FragmentPath, and supplies explicit cache-loss injection without claiming
real cache lifetime. A frozen-helper negative control rejects the observed legitimate
state; the corrected predicates accept it only with authenticated context and proof.
Coverage includes both services, mixed originals, compound precedence, wrong context,
definition/mask/gate/drop-in faults, PIDs/jobs/populated groups and identity races.

Recovery tests cover control boundaries 65,536/65,537, the complete 120,335-byte
transcript, changing evidence/custody failure, archive member/write/fsync/publication
failure, orphan refusal, durable-journal continuity, foreign data and no early removal.
Wrapper tests execute real probe dispatch against the filesystem/manager model and
verify order, pause, failure stop, export, output budget and exact source bindings.
A small real local Python child tests capture/exit handling; no guest service runs.

Local environment: Python 3.10.13, pytest 8.4.2. The guest's Python 3.12 and
systemd integration were not run. No dependencies were installed.

| Check | Result | Elapsed |
|---|---|---|
| Focused new DIAG/model/evidence/wrapper selection | 67 passed, 42 deselected | 322.75 s |
| Pinned export-loader/evidence checks | 6 passed, 112 deselected | 17.09 s |
| Complete containment, review-remediation, guest-execution, rollback and policy integration modules | 580 passed, 57 skipped, 0 failures | 476.00 s |
| Final wrapper/export custody checks | 12 passed, 111 deselected, 0 failures | 22.37 s |
| Full applicable local suite outside filesystem sandbox | 4,530 passed, 67 skipped, 163 warnings, 0 failures | 1,729.69 s |
| Full repository compilation with external cache | PASS | Exit 0 |
| Embedded recovery/export syntax | PASS | Exit 0 |
| git diff --check | PASS | Exit 0 |

The 57 affected-module skips require explicitly enabled disposable network-none
fixtures. They were not activated. No mocked count establishes guest acceptance.
The affected-module command was:

```sh
python -m pytest -q tests/unit/test_phase19_containment.py tests/unit/test_phase19_review_remediation.py tests/unit/test_phase19_guest_probe_execution.py tests/integration/test_phase19_network_rollback.py tests/integration/test_phase19_network_policy_integration.py --junitxml=/tmp/b03-remediation-affected.xml
```

The focused selection used `-k 'masked or loaded_reload or control_file_boundary
or full_observed or transcript_preservation or changed_evidence or publication_failures
or read_evidence or trial_ or export_transcript'` on the guest-execution module.
The final wrapper selection uses `-k 'trial_ or prospective_source'`; it also covers
the four export-gate cases added after the full run collected its original test set. Full-suite and
compilation commands and final outcomes are appended below.

Development iterations exposed and corrected generated import-cache classification,
direct-proof test instrumentation, and existing unsafe-status error precedence. The
first combined development run had 64 failures/204 passes (425.59 s); a direct-probe
iteration then had 1 failure/41 passes (132.75 s), and an existing precedence check
had 4 failures/272 passes (4.94 s). These are superseded diagnostic runs, not final
acceptance results. After corrections, the precedence/binding check passed 278 tests
in 3.80 s; complete affected modules subsequently passed as recorded above.

A sandbox full-suite attempt exposed existing synthetic credential-fixture refusal:
the sandbox presents `/` as UID 65534, while the tests require root/current-user
custody. The first-failure diagnostic had 1 failure/17 passes in 15.60 s. That
superseded full attempt was deliberately interrupted; it was not a recovery command.
The full local suite was rerun through execution approval outside that filesystem
sandbox; no unrelated ownership checks or test security predicates were changed.

## Artifact and application-image reconciliation

Prospective helper SHA-256:
f5c1aa389349ba29ce0b9a060e4123db5a52c9a1d4ce6cedef521399f23ccb04.
Probe SHA-256: 930aa258dae46a736f0815b873d0ad5de31d2b92d7f442e7dc9d737dbca06cca.
Trial wrapper SHA-256: e1211bd82c64d3447ae99a2fe931df4baa6d496629a23a220b68fa475041226e.
The operations document, recovery/export loader and wrapper pins agree with these
public artifacts. Historical approvals and existing seals were not amended.

Production installation requires prospective package/inventory approval and matching
manifest containment_sha256 and new-seal program_sha256. The unchanged callback,
engage/rollback units and admission gates reference the helper and must be reconciled
as a package; their contents and rollback ordering need no change. Never amend an
established seal merely to accept the replacement helper.

.dockerignore excludes docs, tests, network_containment.py and network_rollback.py.
All changes are within those exclusions; Dockerfile, requirements and application
serving inputs are unchanged. No demonstrated application-image build-input change
exists and no rebuild was performed. Reconcile the existing approved candidate
identity prospectively; this task does not assert a new image or deployment approval.

## Review and remaining gate

Implementation self-review confirmed caller ordering, fixed service boundaries,
unchanged acknowledgement/context/seal schemas, bounded reads, descriptor cleanup,
no-follow custody, stage timeout preservation and explicit publication refusal.
It found and corrected a wrapper export gap: unreadable control records now prevent
success, core transaction files must be copied, and successful cleanup also requires
its masks/completion evidence. Four focused cases cover that final guard.

Separate pre-commit review found no introduced secrets, credentials, private keys,
workstation paths, TODOs, dead helpers, dependencies, accidental artifacts or unrelated
changes. Diagnostic status output is intentional; no production debug output was
added. Dockerfile, .dockerignore, both requirements files and network_rollback.py
remain byte-identical to HEAD. Only the containment helper changes production code.
There is no configured Python lint/format tool to run. Temporary logs/JUnit/bytecode
are outside the repository; no ownership changes were made.
Real systemd/Python 3.12 guest validation, actual callback timing/cache continuity,
prospective production approval and separately authorized local recovery trials remain
pending. No mocked test establishes them. The failed original transaction is not
ready for reuse. Fourth Azure trial readiness is NO; Operational Gate A is BLOCKED.
No Git staging, commit, push, VM mutation or Azure/AWS operation occurred.

## Final validation and inventory

```sh
python -m pytest -q --junitxml=/tmp/b03-remediation-full-host.xml
python -m pytest -q tests/unit/test_phase19_guest_probe_execution.py -k 'trial_ or prospective_source'
PYTHONPYCACHEPREFIX=/tmp/b03-remediation-pycache python -m compileall -q .
git diff --check
```

Full-suite execution exited 0: 4,530 passed, 67 skipped, 163 warnings in 1,729.69 s
(28m 49.69s). Its 4,597-test collection preceded the final four export-custody cases;
those passed in the final 12-test wrapper selection (22.37 s). Thus the full collected
suite and all four additional current tests were exercised. No untested code delta
remains. JUnit evidence is /tmp/b03-remediation-full-host.xml and
/tmp/b03-remediation-affected.xml; detailed temporary logs use the same prefixes.

The full-suite skips are 57 opt-in network-none tests, six opt-in isolated Noble
Squid tests and four tests requiring the dedicated non-root filesystem/TTY container.
None was force-enabled. The 163 warnings are pytest JUnit-property compatibility and aiohttp application-key
warnings; they were not silenced or changed by this task. The development sandbox ownership failure was not treated
as a passing check; the approved outside-sandbox full run replaced it.

Changed public file identities (this report's own final identity is supplied in the
Codex response, avoiding a self-referential digest):

| File | SHA-256 |
|---|---|
| deployment/phase19/network_containment.py | f5c1aa389349ba29ce0b9a060e4123db5a52c9a1d4ce6cedef521399f23ccb04 |
| docs/operations/phase_19_network_policy.md | 9d38153f994977c06fc7c6b99280ddb7b8ee6069e8454c74bc8923ad16fb8099 |
| tests/integration/test_phase19_network_policy_integration.py | 31e9d1dfab875a75135c4f4c99e346db915dc383e5cd3c8374356f35a8a98933 |
| tests/integration/test_phase19_network_rollback.py | 6fe5e07a51e57e2358fa9e0c4d8a9c323fbaacf8518f4ceb6439f943775221dc |
| tests/phase19_shutdown_guest_probe.py | 930aa258dae46a736f0815b873d0ad5de31d2b92d7f442e7dc9d737dbca06cca |
| tests/unit/test_phase19_containment.py | 4650b0fff5ab451364dac6f132c5ed1d0379812f999c847850a7bd2abb17a675 |
| docs/codex/prompts/phase_19b_b03_consolidated_remediation.md | 3d87286eaffac8ed6570fa3afa4f7fdff75ad82aad834f7e83a64677338cd110 |
| tests/phase19_shutdown_trial.py | e1211bd82c64d3447ae99a2fe931df4baa6d496629a23a220b68fa475041226e |
| tests/unit/test_phase19_guest_probe_execution.py | 8a942d6483dc9e379a2a0c729b5ae51711b3d26e51f13ef9b997f7f624f94268 |

Final scope is six tracked modified files and four untracked files, including the
preserved pre-existing dirty changes. git diff --stat covers tracked changes only.
Git remains on the frozen master HEAD; no staging, commit, push or history mutation
occurred. No VM, Windows evidence, Azure, AWS or provider inference operation occurred.
Real systemd validation is PENDING. Fourth Azure trial readiness is NO.
Operational Gate A remains BLOCKED until real guest validation and prospective
production artifact/installation approval are complete.
