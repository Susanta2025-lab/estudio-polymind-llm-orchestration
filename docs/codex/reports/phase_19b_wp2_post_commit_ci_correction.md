# Phase 19B WP2 — post-commit CI regression correction

Documentation recorded 3 December 2026. Narrow test correction against initially clean
`master` at `c3d1ade24dc8393d07122663b8b4ef2b3207b3c3`
(`feat: complete Phase 19B consolidated WP2 preparation and closure`).
The [task prompt](../prompts/phase_19b_wp2_post_commit_ci_correction.md) is preserved.
**Local requested regressions pass. Hosted CI success remains pending a subsequent
user-managed commit/push and successful run.** No workflow was triggered or rerun.

## Root cause and evidence

Read-only GitHub job metadata and decoded logs independently confirm that
[CI run 47222609894](https://github.com/Susanta2025-lab/estudio-polymind-llm-orchestration/actions/runs/47222609894),
[build job 144668517283](https://github.com/Susanta2025-lab/estudio-polymind-llm-orchestration/actions/runs/47222609894/job/144668517283),
failed at automated tests with **3802 passed, 1 failed, 4 skipped, 7 warnings in
349.38 seconds**, exit 1. Import compilation succeeded; subsequent Helm, Compose and
Docker build validation steps were skipped. The single failing test was
`tests/unit/test_phase19_wp2_prepare.py::test_new_committed_baseline_and_exact_review_integrity`.

Before editing, that exact test reproduced locally: **1 failed in 0.73 seconds**, exit 1,
raising `ValueError: part1 stopped` from `old.baseline()` at the historical HEAD check.
The test called real Git against the checkout. The intentionally fixed operational
baseline is `cc17bd846dc2d3b31a4d0842e36a1cf620b1cc2c`; the post-commit checkout is
`c3d1ade24dc8393d07122663b8b4ef2b3207b3c3`. The real validator therefore correctly
rejected that state, before the test reached its code-identity assertion. Its actual
working-tree dependency would also make it sensitive to unrelated checkout changes.

This is a test isolation defect. The operational baseline remains a historical review
boundary, rather than a value to advance automatically whenever the repository changes.
Changing that validator or its constants would weaken the contract and is unnecessary.
The accepted [actual WP2 closure evidence](phase_19b_wp2_actual_execution_closure.md)
remains unchanged and is independent of this post-commit test failure.

Inspection covered repository instructions, the coordinator's baseline/code-identity
interfaces, the legacy baseline implementation, the three relevant preparation test
modules, shared fixtures/settings isolation, pytest configuration and the CI workflow.
No production interface change or additional dependency is required.

## Test correction and coverage

The [WP2 test module](../../../tests/unit/test_phase19_wp2_prepare.py) now provides a
`baseline_git` fixture with explicit byte responses for all four Git commands: current
branch, HEAD, staged filenames and porcelain working-tree status. It substitutes only
the freshly loaded legacy module's subprocess namespace. Global `subprocess.run`, the
validator function, its historical constant and the real checkout are unchanged.
Unexpected commands or subprocess options fail the fixture, and positive cases assert
that the validator actually queried all four expected responses.

The original test still checks the exact historical constants, calls the real baseline
validator and detects a code-identity change when the reviewed file inventory expands.
Its accepted synthetic status contains both an allowed tracked modification and an
allowed untracked file, preserving coverage of leading spaces in porcelain output.
A second positive case accepts a clean synthetic historical checkout.

Six parameterized negative cases exercise the real validator's rejection of an incorrect
branch, incorrect HEAD, staged change to an otherwise allowed file, unauthorized tracked
modification, unauthorized untracked file and deletion of an allowed file. Each case
asserts that the affected command was reached and the expected rejection occurred.

An additional identity test copies the existing public reviewed files into a disposable
temporary tree. Identical bytes produce the same identity; changing one byte without
changing file size produces a different identity; restoring the byte restores the original
identity. This strengthens exact content detection without altering operational files.
The correction adds eight test cases and preserves the original named test.

## Verification actually performed

| Check | Result |
|---|---|
| Original failing test before correction | Reproduced: 1 failed in 0.73s; exit 1. |
| Corrected original test plus clean-baseline, negative-state and byte-identity cases | **9 passed in 0.48s**; exit 0. |
| Complete WP2 module, ordinary sandbox attempt | 13 failed, 42 passed, 1 skipped in 39.12s; exit 1. Failures occurred at unchanged executable-owner guards under sandbox ownership mapping. |
| Complete WP2 module, execution-policy-approved rerun outside sandbox | **55 passed, 1 skipped in 46.43s**; exit 0. |
| Complete financial and protected preparation modules | **246 passed, 3 skipped in 40.69s**; exit 0 in ordinary sandbox. |
| Changed test compilation with external bytecode cache | PASS; exit 0. |
| Tracked and new-document whitespace checks | PASS; no errors. |

Commands for the passing test scopes:

```bash
python -m pytest -q \
  tests/unit/test_phase19_wp2_prepare.py::test_new_committed_baseline_and_exact_review_integrity \
  tests/unit/test_phase19_wp2_prepare.py::test_clean_historical_baseline_is_accepted \
  tests/unit/test_phase19_wp2_prepare.py::test_historical_baseline_rejects_unreviewed_git_state \
  tests/unit/test_phase19_wp2_prepare.py::test_exact_review_identity_detects_file_byte_changes
python -m pytest -q tests/unit/test_phase19_wp2_prepare.py
python -m pytest -q tests/unit/test_phase19_financial_preparation.py tests/unit/test_phase19_protected_preparation.py
PYTHONPYCACHEPREFIX=/tmp/phase19b-wp2-ci-correction-pycache python -m py_compile tests/unit/test_phase19_wp2_prepare.py
git diff --check
```

The focused nine tests overlap the full WP2 result and are not added to it. The two
complete passing scopes total **301 passed, 4 skipped**. Existing skips are the WP2
private-directory/TTY container case and three financial private-filesystem/TTY cases;
no new skip or xfail was introduced. The dedicated container cases were not rerun.

The initial WP2 sandbox failures reflect mapped ownership of trusted system executable
paths, as documented in the preceding engineering report. The execution-policy-approved
rerun exposes actual system ownership; it does not change guards, ownership, permissions
or credentials. Existing synthetic test fixtures exercise preparation functions and
GPG/OpenSSL/TOML validation with disposable fictional data. No operator coordinator command,
private preparation run, actual credential handling, private workspace access, Azure
request, VM startup, provider inference or production authority initialization occurred.
No full repository regression, Docker build or hosted CI rerun was performed.

## Self-review and separate pre-commit review

The complete test diff was reviewed for isolation, positive/negative assertions, exact
byte sensitivity, fixture cleanup, subprocess scope and compatibility with Python 3.10.
It retains the existing test style and dependencies. The transport fixture does not
replace `old.baseline()` with a no-op, relax its allowlist or use the current Git HEAD
as accepted historical evidence. Temporary copies are confined to pytest's temporary
directory. There is no application/provider/configuration behavior change.

A separate pre-commit review checks the three-file inventory, documentation links,
whitespace, private-key/token patterns, confidential fingerprints, temporary artifacts,
debug output, new dependencies and unintended operational/API changes. No such finding
remains. Byte comparisons confirm that both operational scripts, both financial/protected
procedures, the accepted WP2 closure prompt/report, README and both current evaluation
documents are unchanged. Git's tracked diff is confined to the named test module.

## Exact changed-file inventory and retained status

Exactly three files are changed by this task:

| File | Change |
|---|---|
| `tests/unit/test_phase19_wp2_prepare.py` | Synthetic Git fixture, corrected baseline test, positive/negative baseline cases and exact byte-change detection. |
| `docs/codex/prompts/phase_19b_wp2_post_commit_ci_correction.md` | Clean supplied task prompt. |
| `docs/codex/reports/phase_19b_wp2_post_commit_ci_correction.md` | Root cause, correction, regression results and retained authorization boundary. |

Final `git status --short`:

```text
 M tests/unit/test_phase19_wp2_prepare.py
?? docs/codex/prompts/phase_19b_wp2_post_commit_ci_correction.md
?? docs/codex/reports/phase_19b_wp2_post_commit_ci_correction.md
```

`git diff --stat`: **1 file changed, 65 insertions(+), 1 deletion(-)**; the two untracked
documents are excluded from that command. The index is empty. No staging, commit or push
occurred; no remote state was modified.

**Phase 19A COMPLETE; Phase 19B ACTIVE; WP1 COMPLETE; actual WP2 preparation COMPLETE;
WP3 PREPARED — PENDING CI SUCCESS AND SEPARATE AUTHORIZATION; WP4–WP6 PENDING;
Operational Gate A BLOCKED; Phase 19C NOT_STARTED.** The next dependency is successful
post-correction CI under user-managed Git actions, followed by separate WP3 authorization.
Passing local tests grants no deployment or paid-inference authority.
