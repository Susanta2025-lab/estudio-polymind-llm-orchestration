# CODEX MASTER PROMPT — PHASE 19B

**Task:** WP2 post-commit CI regression correction

**Failed CI run:** `47222609894`

**Commit:** `c3d1ade24dc8393d07122663b8b4ef2b3207b3c3`

## Objective

Resolve the single CI failure:

`tests/unit/test_phase19_wp2_prepare.py::test_new_committed_baseline_and_exact_review_integrity`

CI result: 3802 passed, 1 failed, 4 skipped.

## Required correction

The test invokes `old.baseline()` against the actual repository, although the operational validator intentionally pins the historical pre-commit baseline.

- Replace the test's dependency on actual Git HEAD and working-tree state with controlled synthetic Git responses or an isolated repository fixture.
- Preserve positive baseline validation and negative coverage for incorrect branch, HEAD, staged changes and unauthorized files.
- Preserve exact code-identity change detection.
- Do not weaken or modify the operational baseline validator, historical baseline constants or accepted WP2 execution evidence.

## Verification

Run the corrected test, the complete WP2 preparation test module and relevant financial/protected preparation regression tests.

Run `git diff --check`.

Document the root cause, correction, regression results and exact changed-file inventory in:

`docs/codex/reports/phase_19b_wp2_post_commit_ci_correction.md`

Preserve this prompt under the corresponding `docs/codex/prompts/` path.

## Constraints

Test correction and associated documentation only. No private workspace access, credential handling, coordinator execution, Azure requests, inference, Git staging, commit or push.

Preserve WP2 actual preparation as COMPLETE. WP3 remains pending CI success and separate authorization.
