# CODEX MASTER PROMPT — PHASE 19B

## Secure Credential Transfer Integration Test — CI Portability Correction

Project: Estudio PolyMind — Multi-LLM Orchestration Platform.
Repository: `Susanta2025-lab/estudio-polymind-llm-orchestration`, branch master.
Task: narrowly scoped corrective engineering within Phase 19B, not a new phase or deployment.
This clean task record preserves the supplied requirements in normalized Markdown; the full
operator prompt remains in the conversation. No operational inputs belong in this document.

## 1. Objective

Investigate, reproduce and correct the isolated GitHub Actions credential-transfer integration
failure. Preliminary diagnosis: assumptions about regular system executable paths/symbolic
links. Preserve receiver security, production/identity/credential-transfer/privilege separation
and independent execution-authority contracts. No production executable-path correction.

## 2. Established baseline

Expected clean master HEAD `931b55f32688a25a252327d66a32337ececa9d81`, commit
`feat: prepare and verify Phase 19B secure credential transfer mechanism`.
Verify actual state and applicable AGENTS.md before editing. Never reset/restore/stash/clean
or discard operator changes. Historical evidence: 3509 offline passes, zero failures/errors/
skips, 163 warnings; 91 credential-transfer passes; 496 focused passes; 125 supplementary privilege
passes and 17 supplementary gates; A9 PASS. These are historical, separate counts.

Receiver `maintenance/phase19/credential_receiver.py` must remain byte-identical:
`e893cb6ac209aca7864d1c9ffab13c6c0f57617d75dee2d4bf21384df061ce97` before and after.
Preserve maintenance image `polymind:phase19-maintenance-test` at
`sha256:26853b3442518a1e90a41d6382c58737ebb1cbef2bbcc2e9eb96ccb6e1f531fd` and production
`polymind:phase19-reviewed` plus existing candidate tag at
`sha256:9f386acf8bddcb5d01bb028151caae24b5df604f8a56c00b7b39c7e0f8298c02`.
No pull/build/retag/removal/registry action is required.

## 3. Independent failed CI verification

Read-only GitHub retrieval of workflow/run 46321598175 and job 141530734662:
[workflow](https://github.com/Susanta2025-lab/estudio-polymind-llm-orchestration/actions/runs/46321598175).
Expected Estudio PolyMind CI, master/push/failure, 9m20s; Python 3.10.22, pytest 8.4.2;
3509 collected, 3508 passed, 1 failed, 7 warnings, 466.12s. Independently verify exact commit,
failed test, complete exception/traceback, other failures and skipped subsequent stages.

Reported test:
`tests/integration/test_credential_transfer_flow.py::test_bounded_real_timeout_output_and_stderr`.
Reported first assertion at line 150: bounded `/usr/bin/printf synthetic`, limit 9, expected
`b"synthetic"`. Actual exception: `OSError: [Errno 40] Too many levels of symbolic links: 'printf'`
in trusted_executable's actual leaf `os.open(..., O_RDONLY | O_NOFOLLOW, dir_fd=parent)`.
Distinguish confirmed traceback from inferred historical runner filesystem/target details;
never claim independent inspection of that runner's actual files without evidence.

## 4. Mandatory source investigation

Read complete receiver, integration/unit/fixture credential-transfer files, dedicated test
Dockerfile, privilege_verification.py and run_privilege_verification.py, pytest.ini and
conftest, CI workflow and isolation conventions. Read both preceding mechanism-preparation
and A9 privilege reports without editing them.

The original failing test exercised four real subprocesses: printf success at limit 9;
printf excess output at limit 3; sleep 2 with timeout 0.03; ls nonexistent synthetic path with
limit 1024. Investigate all three coreutils path assumptions, and diagnostically inspect
operational GPG/GPGConf/OpenSSL fixed paths. Do not expand production behavior.

## 5. Reproduce before correction

Record local metadata for printf/sleep/ls: regular/symlink/multi-call alias, canonical path,
trusted ancestor ownership and permissions. Reproduce real symlink rejection through unchanged
receiver using isolated synthetic fixtures or suitable existing container. Do not alter system
executables, ownership, permissions or configuration; no symlink creation under /usr/bin.
Record exact command and exception. A passing local original test alone is not reproduction.
Establish whether intentional trust validation rejects before bounded subprocess behavior.

## 6. Narrow correction

Prefer minimal test-only explicitly verified regular system executables, or a verified regular
system Python interpreter implementing synthetic subprocess behavior. Do not blindly canonicalize
coreutils aliases: multi-call tools may depend on argv0. Verify all intended behavior.

Never remove O_NOFOLLOW, change trusted_executable or receiver checksum, allow receiver symlink
execution, relax ancestor/root-owner/mode checks, mock trusted_executable to bypass the issue,
mock subprocess output or change host executable permissions.

Preserve real exact bounded stdout, excess-output rejection, timeout/cleanup and nonzero exit
with stderr suppression. Every negative must reach its intended subprocess behavior; early
trust-validation rejection cannot prove output/timeout/stderr enforcement.

## 7. Explicit symlink regression

Inspect existing dedicated executable-symlink coverage. Preserve/reference it if adequate;
otherwise add the smallest real-filesystem regression accepting a trusted regular executable
and rejecting an executable symlink while keeping the boundary unchanged. Clearly identify
any test-directory custody adaptation; retain real O_NOFOLLOW and never hide bypasses.
Avoid unnecessary parametrization/duplicate tests.

## 8. Approved files

Prefer exactly three changes: `tests/integration/test_credential_transfer_flow.py`, this new
prompt and corresponding new report. A fourth file, `tests/unit/test_credential_transfer.py`,
is allowed only if separate unit coverage is genuinely necessary. Wider changes require a
reported blocker and separate approval. Baseline/hash all existing historical documents;
never edit existing prompts/reports.

## 9. Verification

Run corrected test independently and any new symlink regression independently. Demonstrate
regular and symlink-related conditions with controlled fixtures if needed; state limits on
reproducing exact hosted runner. Run full credential group (historical 91), established focused
Phase 19/TLS/identity/execution groups (historical 496), and **one fresh full offline pytest**
using ordinary discovery (historical 3509). Reconcile any new case counts explicitly.

Exact group command:

```bash
python -m pytest -q tests/unit/test_credential_transfer.py tests/integration/test_credential_transfer_flow.py
```

Use established synthetic configuration, disabled implicit operational dotenv, private controlled
HOME/temp state, existing external network-denial guard, no provider/Azure/operational credential
access or dependency installation. Exclude no failed test/file. Record exact commands, collected/
passed/failed/errors/skips/warnings, duration, exit and JUnit where supported. Do not sum subsets
into a fabricated full result or suppress warnings/assertions. Require no failures/errors/
unexplained skips.

Historical 125-case A9 remains applicable if receiver/image/harness unchanged; verify identities,
do not rebuild or unnecessarily repeat it. Investigate discrepancies. Run installed Ruff lint/
format, compilation, whitespace, Markdown links, history and exact-scope checks.

## 10. CI portability assessment

Correction must require no root/sudo, Docker/image availability, host installation, unverified
coreutils layout, new dependency, workflow environment change or operational credential. Review
local WSL Ubuntu 24.04, GitHub Linux, project Python 3.10 and independent execution compatibility.
Never claim hosted CI success before a new corrected commit is pushed and independently passes.

## 11. Strict boundaries

No access to actual encrypted OIDC, operational TLS/CA/provider/SSH/signing keys, identity/enrollment
evidence, .env, execution permissions or production persistent state. No Azure queries/activation,
SSH/SCP, transfer, Entra login, enrollment, operational runtime initialization, provider/inference,
financial/quota changes, package installation or image pull/build. Only read-only GitHub external
network is allowed; all correction/test execution otherwise offline and synthetic.

## 12. Protected implementation

Preserve receiver, maintenance Dockerfile/two harnesses, production Dockerfile/Compose/Helm,
workflows, dependencies and application code. Retain O_NOFOLLOW, root executable ownership,
ancestor trust, stdout bounds, timeouts, cleanup, stderr suppression, fixed destinations, A9 and
provider/execution boundaries. If a receiver defect is discovered, stop/report separately rather
than expanding scope.

## 13. Report

Create `docs/codex/reports/phase_19b_credential_transfer_ci_portability_correction.md` covering
outcome; baseline; independent failed CI evidence; complete diagnosis/reproduction; facts/inferences;
chosen correction and multi-call assessment; four subprocess behaviors; symlink regression;
targeted/credential/focused/fresh full results; receiver/image/A9/history preservation; CI
portability/limits; exact inventory; separate pre-commit; status contract; proposed checkpoint.
The failed historical hosted CI remains unresolved until a subsequent hosted run succeeds.

## 14. Acceptance gates

| Gate | Requirement |
|---|---|
| C1 | Exact baseline verified |
| C2 | Failed run/traceback independently reviewed |
| C3 | Root cause reproduced or precisely reconciled |
| C4 | Minimal test-only correction |
| C5 | Receiver byte-identical |
| C6 | Executable symlink rejection preserved |
| C7 | Four real subprocess behaviors verified |
| C8 | Explicit executable symlink coverage |
| C9 | Complete credential tests pass |
| C10 | Focused regressions pass |
| C11 | Fresh full offline regression passes |
| C12 | A9 implementation/evidence preserved |
| C13 | No production/workflow/dependency changes |
| C14 | History/docs preserved |
| C15 | Separate final review passes |
| C16 | No unauthorized operational activity |

Report PARTIAL/BLOCKED honestly if a material gate fails. Local and hosted acceptance differ.

## 15. Final status contract

Populate all of these from observed evidence:

```text
TASK_TYPE: CREDENTIAL_TRANSFER_CI_PORTABILITY_CORRECTION
REVIEWED_BASELINE_COMMIT:
REPOSITORY_BASELINE_VERIFIED:
FAILED_CI_RUN: 46321598175
FAILED_CI_JOB: 141530734662
FAILED_CI_COMMIT:
FAILED_CI_LOG_INDEPENDENTLY_VERIFIED:
HISTORICAL_CI_COLLECTED: 3509
HISTORICAL_CI_PASSED: 3508
HISTORICAL_CI_FAILED: 1
FAILED_TEST:
FAILED_EXCEPTION:
ROOT_CAUSE:
ROOT_CAUSE_REPRODUCTION:
RUNNER_FILESYSTEM_DETAIL_VERIFICATION:
TEST_PORTABILITY_CORRECTION:
MULTICALL_EXECUTABLE_COMPATIBILITY:
REAL_BOUNDED_STDOUT_VERIFICATION:
REAL_EXCESS_OUTPUT_REJECTION:
REAL_TIMEOUT_REJECTION:
REAL_NONZERO_EXIT_AND_STDERR_SUPPRESSION:
EXECUTABLE_SYMLINK_REJECTION_REGRESSION:
O_NOFOLLOW_SECURITY_POLICY_PRESERVED:
RECEIVER_SHA256_BEFORE:
RECEIVER_SHA256_AFTER:
RECEIVER_BYTE_IDENTICAL:
TARGETED_REGRESSION:
CREDENTIAL_TRANSFER_REGRESSION:
FOCUSED_REGRESSION:
FULL_OFFLINE_REGRESSION_COLLECTED:
FULL_OFFLINE_REGRESSION_PASSED:
FULL_OFFLINE_REGRESSION_FAILED:
FULL_OFFLINE_REGRESSION_ERRORS:
FULL_OFFLINE_REGRESSION_SKIPPED:
FULL_OFFLINE_REGRESSION_WARNINGS:
FULL_OFFLINE_REGRESSION_DURATION:
FULL_OFFLINE_REGRESSION_EXIT_CODE:
MAINTENANCE_IMAGE_PRESERVED:
PRODUCTION_IMAGE_PRESERVED:
A9_HARNESS_PRESERVED:
HISTORICAL_A9_PRIVILEGE_VERIFICATION: PASS_125
ACCEPTANCE_GATE_A9: PASS
PRODUCTION_RECEIVER_CHANGED: NO
PRODUCTION_RUNTIME_CHANGED: NO
DEPENDENCIES_CHANGED: NO
WORKFLOW_CHANGED: NO
PRODUCTION_IMAGE_REBUILT: NO
MAINTENANCE_IMAGE_REBUILT: NO
LINT_FORMAT_COMPILATION:
HISTORICAL_RECORD_PRESERVATION:
DOCUMENTATION_VERIFICATION:
PRE_COMMIT_REVIEW:
LOCAL_CI_PORTABILITY_CORRECTION:
HOSTED_CI_REVALIDATION: PENDING_NEW_COMMIT
CHANGED_FILE_INVENTORY:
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

## 16. Separate pre-commit review

After tests, re-read full diff/every new file. Check actual failure addressed, no weakened
subprocess/security assertions, negatives reach intended mechanisms, O_NOFOLLOW preserved,
receiver/A9 artifacts unchanged, no production/workflow/dependency edits, secrets/temp artifacts/
historical changes, accurate counts, justified exact scope, empty staging. Return verdict.

## 17. Proposed checkpoint only

If all local gates pass, propose exactly approved files and:

```text
fix: resolve credential transfer integration test CI portability
```

Do not stage, commit, push, rerun/trigger Actions. Hosted CI will be checked separately after
operator review/checkpoint.

## 18. Handoff and stop

Return root cause/reproduction/minimal change/security preservation, targeted/focused/full
results, receiver/A9 preservation, inventory/docs/limits/separate review/full status/commit
proposal. STOP after local corrective engineering. Do not start Runtime Enrollment and
Owner-Bound Configuration Preparation before the corrected checkpoint passes hosted CI.
