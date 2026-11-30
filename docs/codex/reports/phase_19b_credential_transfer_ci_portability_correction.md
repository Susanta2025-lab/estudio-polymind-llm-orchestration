# Phase 19B — Credential transfer integration test CI portability correction

30 November 2026. [Task requirements](../prompts/phase_19b_credential_transfer_ci_portability_correction.md).
Narrow test correction against clean master `931b55f32688a25a252327d66a32337ececa9d81`.
No deployment or new project phase. Local regression results are newly executed evidence; hosted acceptance remains pending
a new operator checkpoint. The separate post-regression review is recorded below.

## 1. Executive outcome

The isolated CI failure came from an integration test assuming coreutils aliases were regular
executables. The receiver correctly rejected an executable path with O_NOFOLLOW before any
subprocess started. The correction uses a resolved, explicitly validated regular system Python
interpreter and synthetic programs for the same four subprocess behaviors. The production
receiver and security policy remain byte-identical.

One new integration test explicitly verifies executable-symlink rejection. Exactly three files
are changed: the integration file and two new historical documents. Local regression results
are recorded in sections 11–14. Hosted CI acceptance is PENDING_NEW_COMMIT; no subsequent run
was triggered. A9 remains PASS on preserved historical evidence. Gate A remains BLOCKED.

## 2. Reviewed baseline and investigation

Initial `git status --short` was empty. Actual master HEAD matched
`931b55f32688a25a252327d66a32337ececa9d81`, title
`feat: prepare and verify Phase 19B secure credential transfer mechanism`. Root AGENTS.md was
read; no nested instruction file was found. No reset, restore, stash, clean or Git mutation.
Before editing, recorded SHA-256 for **228 existing historical prompt/report files**, receiver,
maintenance Dockerfile/two harnesses, shared synthetic fixture and credential unit/integration
files. Temporary baseline: `/tmp/phase19-ci-portability/baseline.json`.

Inspected the complete receiver, credential tests/fixtures, maintenance image definition and
harnesses, pytest.ini, tests/conftest.py, settings isolation, CI workflow and preceding
mechanism/A9 reports. Existing executable consumers in the receiver remain fixed GPG/GPGConf/
OpenSSL paths. Existing symlink tests cover sources/directories rather than trusted executable
leaf opening, which justifies one additional integration case. No production interface changes.

## 3. Independent CI run and job verification

Read-only GitHub tools retrieved run metadata, job/step summaries and complete decoded job logs.
[Run 46321598175](https://github.com/Susanta2025-lab/estudio-polymind-llm-orchestration/actions/runs/46321598175)
is Estudio PolyMind CI, master/push, attempt 1, completed/failure, exact reviewed SHA.
Start `2026-11-29T23:07:51Z`, update `23:17:11Z`: **560 seconds / 9m20s**. Update time is not
relabeled as a separately supplied completion timestamp.

The single [build job 141530734662](https://github.com/Susanta2025-lab/estudio-polymind-llm-orchestration/actions/runs/46321598175/job/141530734662)
logs identify Ubuntu **26.04.1 LTS**, runner image ubuntu-26.04 version 20261122.9.1, Python
**3.10.22**, pytest **8.4.2**. Pytest collected **3509**, passed **3508**, failed **1**, with
**7 warnings**, **466.12 seconds**, exit **1**. No other test failure or error was reported.

Checkout, Python setup, dependency installation and import compilation succeeded. Subsequent
Setup Helm, Validate Helm security controls, Validate Compose configuration, Docker build and
Post Setup Python were skipped. Post Checkout and Complete job succeeded. The logs also contain
a Node20-to-24 action-runtime deprecation warning, separate from pytest's seven aiohttp warnings.
No workflow rerun, dispatch, commit, push or remote mutation occurred.

## 4. Complete failure and root cause

The failure section, preserving traceback content with timestamp prefixes omitted:

```text
=================================== FAILURES ===================================
_________________ test_bounded_real_timeout_output_and_stderr __________________

receiver = <module 'synthetic_receiver' from '/home/runner/work/estudio-polymind-llm-orchestration/estudio-polymind-llm-orchestration/maintenance/phase19/credential_receiver.py'>

    def test_bounded_real_timeout_output_and_stderr(receiver):
>       assert receiver.bounded(["/usr/bin/printf", "synthetic"], limit=9) == b"synthetic"

tests/integration/test_credential_transfer_flow.py:150:
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _
maintenance/phase19/credential_receiver.py:200: in bounded
    trusted_executable(argv[0])
_ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _ _

path = '/usr/bin/printf'

    def trusted_executable(path):
        with directory(Path(path).parent) as parent:
>           fd = os.open(Path(path).name, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=parent)
E           OSError: [Errno 40] Too many levels of symbolic links: 'printf'

maintenance/phase19/credential_receiver.py:178: OSError
```

The first exact-output assertion calls bounded, which calls trusted_executable before Popen.
The directory walk succeeds, but os.open of the leaf with O_NOFOLLOW raises ELOOP. This is the
intended executable trust boundary rejecting an incompatible test input, not a stdout-bounding
failure. That hosted invocation never reaches the later output-limit, timeout or stderr cases.

## 5. Local metadata and reproduction before editing

Initial sandbox metadata maps root ownership to UID 65534. The prescribed execution-safety
retry outside that sandbox exposed actual Linux ownership without changing any file or process
identity. Execution remained ordinary UID/GID 1000; no sudo, chown, host chmod or /usr/bin change.

| Path | Local leaf type | Canonical target | Actual owner / mode |
|---|---|---|---|
| `/usr/bin/printf` | regular | `/usr/bin/printf` | 0:0 / 0o755 |
| `/usr/bin/sleep` | regular | `/usr/bin/sleep` | 0:0 / 0o755 |
| `/usr/bin/ls` | regular | `/usr/bin/ls` | 0:0 / 0o755 |
| `/usr/bin/gpg` | regular | `/usr/bin/gpg` | 0:0 / 0o755 |
| `/usr/bin/gpgconf` | regular | `/usr/bin/gpgconf` | 0:0 / 0o755 |
| `/usr/bin/openssl` | regular | `/usr/bin/openssl` | 0:0 / 0o755 |
| `/usr/bin/python3` | symlink | `/usr/bin/python3.12` | 0:0 / 0o755 |

Every canonical target above has root-owned 0755 ancestors `/usr/bin`, `/usr`, `/`. Local
printf/sleep/ls are distinct regular inodes and report GNU coreutils 9.4, rather than symlinks
to a shared multi-call executable. GPG/GPGConf report 2.4.4; OpenSSL reports 3.0.13. All six
fixed non-Python paths pass the unchanged trusted_executable validation locally.

Before implementing, the original targeted pytest case passed locally: **1 passed in 0.22s**,
exit 0. Direct bounded regular printf returned exact `b'synthetic'`. This local pass is not
claimed as reproduction of the hosted failure. The actual security mechanism was reproduced
with the existing `/usr/bin/python3` symlink, which resolves to `/usr/bin/python3.12`:

```bash
python3 - <<'PY'
import errno, importlib.util
spec = importlib.util.spec_from_file_location('receiver', 'maintenance/phase19/credential_receiver.py')
receiver = importlib.util.module_from_spec(spec)
spec.loader.exec_module(receiver)
try:
    receiver.bounded(['/usr/bin/python3', '-c', "print('synthetic')"])
except OSError as failure:
    assert failure.errno == errno.ELOOP
    print(repr(failure))
else:
    raise AssertionError('expected symlink rejection')
PY
```

Outside the metadata-remapping sandbox, the unchanged receiver raised actual
`OSError(40, 'Too many levels of symbolic links')` at the same trusted executable leaf open.
There was no fixture adaptation, executable mutation or receiver patch in that reproduction.

## 6. Facts versus historical runner inference

Confirmed: exact hosted failure/errno/path/control flow, job environment, sole failing case,
local regular coreutils and actual interpreter-symlink rejection. A symlink at the hosted
printf leaf fits the O_NOFOLLOW/ELOOP traceback. Its exact target, chain and possible multi-call
implementation were **not independently inspected**. Hosted sleep/ls types remain unknown
because the first assertion aborted. This is a reproduced kernel rejection mechanism, not an
assertion that the historical runner filesystem was recreated or directly examined.

## 7. Chosen test-only correction

Only [test_credential_transfer_flow.py](../../../tests/integration/test_credential_transfer_flow.py)
changes executable test logic. Resolve the existing `/usr/bin/python3` strictly, validate that
regular canonical interpreter through the unchanged receiver, then use `-I -c` stdlib programs.
Every bounded call retains its own production trusted-executable validation. Do not use a
potentially user-owned project/virtualenv interpreter as a substitute trusted executable.

Each child first writes its actual PID to a distinct synthetic tmp_path marker. Markers are
required for all four behaviors. Thus trust/startup/compile/import rejection cannot masquerade
as successful negative-path coverage. The timeout also verifies its child PID no longer exists.
No trusted_executable, subprocess, output, clock or permission error is mocked.

## 8. Multi-call compatibility and operational prerequisites

Canonical coreutils substitution is avoided: aliases can dispatch according to argv0, so a
resolved target need not preserve printf/sleep/ls behavior. Python is explicitly invoked as
an interpreter with `-I -c`, with exact real output proving that invocation contract. The new
test does not depend on a specific coreutils layout or any multi-call command entrypoint.

Diagnostic inspection found local `/usr/bin/gpg`, `/usr/bin/gpgconf`, `/usr/bin/openssl` regular
and trusted. The receiver will continue rejecting a symlink at these operational paths or
unsafe ancestor/owner/mode. Actual guest prerequisite verification remains pending. This task
adds no fallback, path resolution or production executable handling. Historical Ubuntu 24.04
maintenance-image/A9 evidence remains separately preserved.

## 9. Preservation of all four subprocess behaviors

| Behavior | Actual subprocess evidence |
|---|---|
| Successful bounded stdout | os.write emits exactly 9 synthetic bytes; result equals b'synthetic' |
| Excess output | Actual 16-byte write exceeds limit 3; receiver.Rejected; child marker exists |
| Timeout/cleanup | Actual 10-second sleep hits 1-second deadline; marker exists; PID no longer exists |
| Nonzero exit/stderr | Actual stderr sentinel and exit 7; receiver.Rejected; capfd captures no stdout/stderr |

The timeout is increased from 0.03 to 1 second to permit interpreter startup under variable CI
load before the deliberate 10-second sleep. The receiver algorithm/defaults remain unchanged,
and explicit child kill/reap evidence is stronger than the preceding test. Markers contain only
synthetic PIDs; no secret/passphrase or operational fixture is read or logged. Output limits,
resource bounds, stderr discard and process cleanup remain real receiver operations.

## 10. Explicit symlink regression

New exact identity:
`tests/integration/test_credential_transfer_flow.py::test_trusted_executable_rejects_symlink`.
Accept a verified regular system interpreter, create a real alias under existing private_fs,
then require **OSError errno.ELOOP** from trusted_executable. A generic ownership Rejected
cannot satisfy this assertion. No chmod/chown/root privilege is necessary.

Existing private_fs adapts test-directory custody: it treats the actual /tmp ancestor descriptor
as protected and admits the executing UID for directory walking. Its additional APP_UID/GID/RUN
mappings are unused by this executable check. Actual leaf open, O_NOFOLLOW, symlink behavior
and regular target ownership/mode remain unchanged; no executable validation is bypassed.
No new fixture or unit-file edit. Exactly one case is added: 68 unit + 24 integration = 92;
focused 496→497; full 3509→3510. Historical standalone A9's 125 cases remain separate.

## 11. Independent targeted verification

```bash
python3 /tmp/phase19-ci-portability/run.py targeted-alone tests/integration/test_credential_transfer_flow.py::test_bounded_real_timeout_output_and_stderr
python3 /tmp/phase19-ci-portability/run.py symlink-alone tests/integration/test_credential_transfer_flow.py::test_trusted_executable_rejects_symlink
```

Corrected test: **1 passed in 1.22s**, wrapper 2.17s, exit 0, no warnings.
Symlink regression: **1 passed in 0.10s**, wrapper 1.04s, exit 0, no warnings.
Each was independently invoked. An earlier combined sanity run also passed 2 in 1.21s; it
overlaps and is not aggregated. Actual regular-target execution and symlink rejection are
both demonstrated without reproducing unobserved hosted coreutils target details.

## 12. Complete credential-transfer regression

```bash
python3 /tmp/phase19-ci-portability/run.py credential tests/unit/test_credential_transfer.py tests/integration/test_credential_transfer_flow.py
```

**92 passed, zero failures/errors/skips/warnings, 3.34s**, wrapper 4.37s, exit 0. The historical 91
increases by the one explicit executable-symlink regression. The other tests, shared fixtures
and unit tests are unchanged. Synthetic GPG/OpenSSL/PTY/format/path/publication coverage remains
intact. JUnit independently records all 92 and zero failures/errors/skips.

## 13. Focused Phase 19 regression

Exact preceding engineering groups:

```bash
python3 /tmp/phase19-ci-portability/run.py focused tests/unit/test_credential_transfer.py tests/integration/test_credential_transfer_flow.py tests/unit/test_phase19_deployment.py tests/unit/test_phase19_tls.py tests/unit/test_phase19_oidc_template.py tests/unit/test_phase19_chat_view.py tests/unit/test_identity_bootstrap.py tests/integration/test_identity_bootstrap_flow.py tests/unit/test_security_entra.py tests/unit/test_foundry_approval.py tests/integration/test_phase19_operator.py tests/integration/test_phase19_execution_bridge.py tests/integration/test_phase19_authority_lifecycle.py tests/unit/test_helm_chart.py
```

**497 passed, zero failures/errors/skips, 7 warnings, 136.92s**, wrapper 141.05s, exit 0. The seven
warnings are existing aiohttp NotAppKeyWarning at ui/tls_gateway.py:18 for the same deployment/
TLS/identity tests. No filter, assertion weakening or omitted test. Exactly one new integration
case explains 496→497. JUnit independently records the 497 cases and zero failures/errors/skips.

## 14. Fresh full offline regression

One fresh complete invocation after correction, using ordinary discovery:

```bash
python3 /tmp/phase19-ci-portability/run.py full
```

**3510 collected / 3510 passed, 0 failures, 0 errors, 0 skips, 163 warnings, 1282.19 seconds pytest, exit 0.** Wrapper duration 1286.32 seconds. JUnit independently records all 3510 cases, zero failures/errors/skips and suite time 1282.118 seconds. This is one fresh complete invocation, not an aggregate. The sole added executable-symlink case explains 3509→3510.

The 163 warnings comprise 156 existing record_property/xunit2 advisories and 7 existing aiohttp NotAppKeyWarning advisories; no new warning category or suppression.

JUnit SHA-256: `0460c426e57f74b86f50c56e0af6d722630e38fb07b011459d5bf6ec8cc7ca7d`. Full log SHA-256: `2a97748953590d018434dfab292c3950a2e1bdb7c1518cd18b80f68759fb9457`.

No test/file is excluded or deselected. pytest.ini retains `testpaths=tests`. Subset counts are
not summed into this result. JUnit/log: `/tmp/phase19-ci-portability/full.xml` and `full.log`.
Expanded command executed by the temporary runner:

```bash
/tmp/phase19-transfer/python/bin/python -m pytest -q \
  --junitxml=/tmp/phase19-ci-portability/full.xml \
  --basetemp=/tmp/phase19-ci-portability/full-state \
  -o cache_dir=/tmp/phase19-ci-portability/full-cache
```

The runner reuses the preceding reviewed no-pip stdlib venv and installed dependencies through
its existing .pth; **no package installation**. Actual local project Python 3.10.13, pytest 8.4.2;
system child Python 3.12.3. Historical hosted Python 3.10.22/Ubuntu 26.04.1 is not recreated.
Fresh whitelist environment: PATH, private task-local HOME, LANG, no bytecode writing,
HF/Transformers offline and telemetry-disabled flags, OMP_NUM_THREADS=1 and disabled tokenizer
parallelism. No parent PYTHONPATH or operator configuration is inherited. Controlled test
children may set their own synthetic repository PYTHONPATH as expected by existing tests.
Existing conftest/settings isolation suppresses omitted operational dotenv before collection.
All state/home/cache/markers/log/JUnit evidence is outside Git.

The reused startup guard rejects non-loopback connect/connect_ex, external DNS and public bind
before underlying syscalls. An independent probe with no parent PYTHONPATH passed in parent
and a controlled child before full execution: OFFLINE_GUARD_PARENT_AND_CONTROLLED_CHILD: PASS.
Loopback fixture servers remain allowed. This is Python-process isolation, not a system-wide
firewall; explicit isolated system Python/GPG/OpenSSL children perform only fixed synthetic
offline operations. No Azure/provider/credential/production state access.

JUnit introduces the established record_property/xunit2 advisories, explaining the warning
category absent from hosted CI without JUnit. The exact new full warning count is taken from
its log. Historical 3509/163 warnings and 125 standalone A9 passes are not relabeled as fresh
execution or added to the new pytest result.

## 15. Receiver and protected source preservation

Receiver before and after:
`e893cb6ac209aca7864d1c9ffab13c6c0f57617d75dee2d4bf21384df061ce97`.
Actual bytes remain identical to HEAD and recorded baseline. No O_NOFOLLOW, protected ancestor,
root owner/mode, stdout bound, timeout, cleanup, stderr, trust or destination contract changes.

| Preserved file | Before and after SHA-256 |
|---|---|
| `maintenance/phase19/credential_receiver.py` | `e893cb6ac209aca7864d1c9ffab13c6c0f57617d75dee2d4bf21384df061ce97` |
| `maintenance/phase19/Dockerfile.maintenance-test` | `5c1d286eb7d6b05bb9bf592dbf6c0ea7b6eac23ed217c919316a8acced9c270c` |
| `maintenance/phase19/privilege_verification.py` | `cfd1ac4403851760e71c7b356ec1eadf293ce0a5730facb1fd12c2d5360de7a1` |
| `maintenance/phase19/run_privilege_verification.py` | `1ed3f9dfa9a6894f7cbe8fc4a30e846023e98c7342ab09cae6e20c3845727d00` |
| `tests/unit/test_credential_transfer.py` | `ebe2c170c510a8e11f6d1e84dee0f76e0ab49b28be588a5002340ad95457f7d5` |
| `tests/credential_transfer_fixtures.py` | `d6cef2fa79384232310ea48215559579d6ce8ac670c4929d475b4fecc5ab1609` |

Integration before:
`f68c4b69b440040af71ee300001f5eefe93af8acc6cc94fbbbdb6ed1ad171373`;
after: `dfc3db032d3867248237fe5494cccd0b814e2853b6787602ee349ca7931928cf`.
All application code, dependencies, production Dockerfile/Compose/Helm/workflows remain unchanged.

## 16. Image and A9 evidence preservation

Read-only image inspection confirms:

```text
polymind:phase19-maintenance-test
sha256:26853b3442518a1e90a41d6382c58737ebb1cbef2bbcc2e9eb96ccb6e1f531fd

polymind:phase19-reviewed
polymind:phase19-candidate-7bf82dc
sha256:9f386acf8bddcb5d01bb028151caae24b5df604f8a56c00b7b39c7e0f8298c02
```

No pull/build/run/retag/remove/push occurred. Image inspection is preservation evidence,
not a prerequisite introduced into pytest. Maintenance Dockerfile and both harness hashes
match the [A9 report](phase_19b_secure_credential_transfer_a9_privilege_verification.md).
Historical 125 privilege checks/17 supplementary gates remain applicable and were not rerun.
A9 stays PASS. TLS pair non-atomicity, application-owner writes versus read-only mounts,
pending remote privileges/storage/transport and execution-authority limitations are preserved.

## 17. Historical records and documentation

All 228 existing prompt/report SHA-256 values are preserved. The mechanism/A9 reports retain
historical outcomes and limitations. Current README/runbooks/plan require no change for this
isolated correction and remain untouched. Only the new prompt and this report are added.
Temporary runner/guard/state/markers/JUnit/logs are outside Git and contain no operational data.
The reports record public executable/source identities rather than credential fingerprints.

## 18. CI portability and remaining limits

The correction needs trusted regular system Python, stdlib, pytest and existing fixtures;
no root/sudo, Docker daemon/image, package installation, coreutils alias layout, additional
Python dependency, workflow change or operational credential. Tests execute as ordinary UID 1000.
Canonical interpreter validation and exact real synthetic output retain a meaningful boundary.

Local WSL Ubuntu 24.04.4 LTS/project Python 3.10.13 execute successfully. Historical hosted
Ubuntu 26.04.1/Python 3.10.22 is verified through logs, not its live filesystem. No hosted rerun
or new commit was created: **HOSTED_CI_REVALIDATION=PENDING_NEW_COMMIT**. Missing or untrusted
system prerequisites must fail, not silently weaken validation or skip. Actual guest GPG/
GPGConf/OpenSSL paths remain subject to unchanged operational trust checks.

## 19. Static verification and implementation self-review

Installed tools, no dependency installation:

```bash
ruff check --isolated --select E4,E7,E9,F,I tests/integration/test_credential_transfer_flow.py
ruff format --isolated --check tests/integration/test_credential_transfer_flow.py
PYTHONPYCACHEPREFIX=/tmp/phase19-ci-portability/bytecode python3 -m compileall -q .
git diff --check
```

All exited 0. The external cache avoids unrelated filesystem ownership changes. Self-review
traced canonical executable selection, genuine child behavior/markers, PID cleanup, fd-level
capture, errno-specific real symlink rejection, fixture boundaries and exact case increments.
No receiver defect or API/architecture change was found. Test bytes remain frozen throughout
full regression. No Docker/Compose build, dependency/workflow or CI alteration is required.

## 20. Exact changed-file inventory

```text
tests/integration/test_credential_transfer_flow.py
docs/codex/prompts/phase_19b_credential_transfer_ci_portability_correction.md
docs/codex/reports/phase_19b_credential_transfer_ci_portability_correction.md
```

Exactly 3 justified paths: one tracked integration change, two new documents; no unit edit.
`git diff --stat`: 1 file changed, 49 insertions, 5 deletions; it excludes untracked documents.
Staging stays empty. No commit/push/branch/history/remote operation was executed.

## 21. Separate pre-commit review and acceptance gates

**Verdict: PASS.** After the fresh full regression, a separate pass inspected the complete
tracked diff and both new documents. The only source edit replaces the failing test and adds
one symlink test plus errno import; prefix/suffix comparison verifies the rest of the file is
unchanged. Each real child leaves startup evidence, the timeout child is gone, fd capture is
empty, and executable symlink rejection remains actual errno.ELOOP with O_NOFOLLOW intact.

The final checker verifies exactly three changed paths, unchanged HEAD/master, empty index,
all 228 historical SHA-256 values and six protected-source hashes. It validates three local
Markdown links and eight Bash blocks, whitespace including untracked documents, and scans all
three candidates for key/JWT/token payloads. No operational secret, temporary fixture/runner,
hard-coded operator path, debug statement, stale TODO, new dependency, unrelated source or
API change was found. Public CI traceback/system executable paths and synthetic markers are
intentional evidence, not operational configuration. Final image inspection reconfirms both
reviewed image identities and the production candidate tag; no image operation beyond inspect.

JUnit independently confirms targeted 1, symlink 1, credential 92, focused 497 and full 3510 with
zero failures/errors/skips. Counts overlap and are not added. Ruff/format/full compilation and
whitespace passed. No security assertion was weakened, test was excluded, warning suppressed,
receiver defect concealed or historical hosted CI success invented. No staging, commit, push
or workflow trigger occurred.

| Gate | Result | Evidence |
|---|---|---|
| C1 | PASS | Exact clean starting master/HEAD/title; section 2 |
| C2 | PASS | Read-only run/job/full-log retrieval and complete traceback; sections 3–4 |
| C3 | PASS | Actual unchanged-receiver ELOOP; historical filesystem inference bounded; sections 5–6 |
| C4 | PASS | One test file, no production edits; section 7 |
| C5 | PASS | Exact receiver SHA before/after; section 15 |
| C6 | PASS | O_NOFOLLOW and trust policy unchanged; sections 9–10 |
| C7 | PASS | Four real programs, startup markers, PID cleanup and empty capture; section 9 |
| C8 | PASS | New dedicated real executable-symlink regression; section 10 |
| C9 | PASS | 92 credential tests; section 12 |
| C10 | PASS | 497 focused tests; section 13 |
| C11 | PASS | One fresh 3510-test ordinary-discovery run; section 14 |
| C12 | PASS | A9 sources/images/evidence preserved; sections 15–16 |
| C13 | PASS | Only allowed integration file changed among tracked files |
| C14 | PASS | 228 historical records preserved; three justified candidates |
| C15 | PASS | Separate post-regression review and final checker |
| C16 | PASS | Offline synthetic tests and read-only GitHub evidence; no operational actions |

All sixteen **local** gates pass. Hosted revalidation remains PENDING_NEW_COMMIT.

## 22. Final status contract

```text
TASK_TYPE: CREDENTIAL_TRANSFER_CI_PORTABILITY_CORRECTION

REVIEWED_BASELINE_COMMIT: 931b55f32688a25a252327d66a32337ececa9d81
REPOSITORY_BASELINE_VERIFIED: PASS_CLEAN_MASTER

FAILED_CI_RUN: 46321598175
FAILED_CI_JOB: 141530734662
FAILED_CI_COMMIT: 931b55f32688a25a252327d66a32337ececa9d81
FAILED_CI_LOG_INDEPENDENTLY_VERIFIED: PASS_READ_ONLY_GITHUB_RUN_JOB_FULL_LOGS

HISTORICAL_CI_COLLECTED: 3509
HISTORICAL_CI_PASSED: 3508
HISTORICAL_CI_FAILED: 1

FAILED_TEST: tests/integration/test_credential_transfer_flow.py::test_bounded_real_timeout_output_and_stderr
FAILED_EXCEPTION: OSError_ERRNO_40_ELOOP_PRINTF_AT_O_NOFOLLOW_LEAF_OPEN
ROOT_CAUSE: TEST_ASSUMED_REGULAR_COREUTILS_EXECUTABLE_BEFORE_SUBPROCESS_START
ROOT_CAUSE_REPRODUCTION: PASS_UNCHANGED_RECEIVER_EXISTING_SYSTEM_PYTHON_SYMLINK_ELOOP
RUNNER_FILESYSTEM_DETAIL_VERIFICATION: NOT_INDEPENDENTLY_INSPECTED_PRINTF_SYMLINK_INFERRED_TARGET_UNKNOWN

TEST_PORTABILITY_CORRECTION: VERIFIED_CANONICAL_SYSTEM_PYTHON_WITH_REAL_SYNTHETIC_CHILD_PROGRAMS
MULTICALL_EXECUTABLE_COMPATIBILITY: COREUTILS_ALIAS_SUBSTITUTION_AVOIDED_EXPLICIT_PYTHON_BEHAVIOR_VERIFIED

REAL_BOUNDED_STDOUT_VERIFICATION: PASS_EXACT_9_BYTES_AND_STARTUP_MARKER
REAL_EXCESS_OUTPUT_REJECTION: PASS_16_BYTES_LIMIT_3_AND_STARTUP_MARKER
REAL_TIMEOUT_REJECTION: PASS_1_SECOND_DEADLINE_REAL_SLEEP_MARKER_AND_CHILD_PID_GONE
REAL_NONZERO_EXIT_AND_STDERR_SUPPRESSION: PASS_EXIT_7_MARKER_AND_EMPTY_FD_CAPTURE

EXECUTABLE_SYMLINK_REJECTION_REGRESSION: PASS_NEW_REAL_FILESYSTEM_ERRNO_ELOOP_CASE
O_NOFOLLOW_SECURITY_POLICY_PRESERVED: PASS

RECEIVER_SHA256_BEFORE: e893cb6ac209aca7864d1c9ffab13c6c0f57617d75dee2d4bf21384df061ce97
RECEIVER_SHA256_AFTER: e893cb6ac209aca7864d1c9ffab13c6c0f57617d75dee2d4bf21384df061ce97
RECEIVER_BYTE_IDENTICAL: YES

TARGETED_REGRESSION: PASS_1_CORRECTED_TEST_1.22_SECONDS_AND_1_SEPARATE_SYMLINK_TEST_0.10_SECONDS
CREDENTIAL_TRANSFER_REGRESSION: PASS_92_3.34_SECONDS_0_FAILURES_ERRORS_SKIPS_WARNINGS
FOCUSED_REGRESSION: PASS_497_136.92_SECONDS_7_EXISTING_WARNINGS

FULL_OFFLINE_REGRESSION_COLLECTED: 3510
FULL_OFFLINE_REGRESSION_PASSED: 3510
FULL_OFFLINE_REGRESSION_FAILED: 0
FULL_OFFLINE_REGRESSION_ERRORS: 0
FULL_OFFLINE_REGRESSION_SKIPPED: 0
FULL_OFFLINE_REGRESSION_WARNINGS: 163
FULL_OFFLINE_REGRESSION_DURATION: 1282.19_SECONDS_PYTEST
FULL_OFFLINE_REGRESSION_EXIT_CODE: 0

MAINTENANCE_IMAGE_PRESERVED: PASS_EXACT_REVIEWED_ID_AND_TAG
PRODUCTION_IMAGE_PRESERVED: PASS_EXACT_REVIEWED_ID_AND_BOTH_TAGS
A9_HARNESS_PRESERVED: PASS_BOTH_HARNESSES_AND_IMAGE_DEFINITION_BYTE_IDENTICAL
HISTORICAL_A9_PRIVILEGE_VERIFICATION: PASS_125
ACCEPTANCE_GATE_A9: PASS

PRODUCTION_RECEIVER_CHANGED: NO
PRODUCTION_RUNTIME_CHANGED: NO
DEPENDENCIES_CHANGED: NO
WORKFLOW_CHANGED: NO
PRODUCTION_IMAGE_REBUILT: NO
MAINTENANCE_IMAGE_REBUILT: NO

LINT_FORMAT_COMPILATION: PASS
HISTORICAL_RECORD_PRESERVATION: PASS_228_SHA256_IDENTICAL
DOCUMENTATION_VERIFICATION: PASS_LOCAL_LINKS_AND_BASH_SYNTAX
PRE_COMMIT_REVIEW: PASS_SEPARATE_POST_REGRESSION_REVIEW

LOCAL_CI_PORTABILITY_CORRECTION: PASS_ALL_16_LOCAL_GATES
HOSTED_CI_REVALIDATION: PENDING_NEW_COMMIT

CHANGED_FILE_INVENTORY: EXACTLY_3_PATHS_LISTED_IN_REPORT_SECTION_20

OPERATIONAL_CREDENTIALS_ACCESSED: NO
OPERATIONAL_CANDIDATE_ACCESSED: NO
AZURE_VM_ACTIVATED: NO
REAL_SSH_CONNECTIONS: 0
REAL_CREDENTIAL_TRANSFERS: 0
REAL_PROVIDER_REQUESTS: 0
REAL_INFERENCE_CALLS: 0

LOCAL_IDENTITY_BOOTSTRAP: COMPLETE
SECURE_TRANSFER_OPERATIONAL_ACCEPTANCE: PENDING
PRODUCTION_ENROLLMENT: NOT_PERFORMED
EXECUTION_AUTHORIZED: NO

GIT_STAGED: NO
GIT_COMMITTED: NO
GIT_PUSHED: NO

PHASE19A_STATUS: COMPLETE
PHASE19B_STATUS: ACTIVE
PHASE19C_STATUS: NOT_STARTED

GATE_A_OPERATIONAL_CLOSURE: BLOCKED
```

## 23. Proposed checkpoint and stop boundary

After operator review, proposed checkpoint covering exactly section 20's three paths:

```text
fix: resolve credential transfer integration test CI portability
```

No staging/commit/push/Actions trigger occurred. Next: operator review, its own Git checkpoint
and independent hosted CI verification. **Do not proceed into Runtime Enrollment and Owner-Bound
Configuration Preparation until the corrected checkpoint passes hosted CI.** This task performs
no Azure activation/query, SSH/SCP, credential transfer, operational enrollment/runtime, provider
request or inference. Phase 19A COMPLETE; 19B ACTIVE; 19C NOT_STARTED; operational Gate A BLOCKED.
