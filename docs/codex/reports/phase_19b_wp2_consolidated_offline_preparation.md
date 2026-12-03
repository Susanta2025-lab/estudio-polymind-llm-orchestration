# Phase 19B WP2 — consolidated offline preparation implementation

2 December 2026. **Engineering complete; actual protected preparation NOT RUN.**
Phase 19B ACTIVE, Phase 19C NOT_STARTED, Stage 1 **12/22**, operational Gate A BLOCKED.
Decision L and actual financial publication remain pending. No new operational gate closes
from the synthetic results below.

## Final targeted operational correction

Focused independent review accepted the architecture, prospective budget and validator
reuse; the operator reported that actual `--review` returned the preceding expected
identity `23b1f9d8a61a08b4ae0268089eb6e54691976d14cc71b7d0333463d7c6bf42ff`.
That is retained operator evidence, not actual preparation. The updated identity below
supersedes it; use the updated script and both operational guides together.

Only the requested usability corrections were made:

- `review-RUNTIME_TRUST.json` now includes the full effective configuration and manifest
  under `runtime_candidates`, alongside their fingerprints. It is a private 0600 candidate
  available before RUNTIME_TRUST acceptance; published runtime files still appear only
  after acceptance. No candidate values are printed to the terminal.
- The existing financial state/bounds checks are shared between the unapproved preview
  and publication. Current-period ledger expenditure versus declared aggregate exposure,
  historical binding, obligations, admission, allocations, contingencies and forecast now
  validate before Decision L. The preview retains `operator_approved=false`; no false
  invoice-applicability flag or approved catalog is constructed to obtain this preview.
  Publication repeats the checks rather than bypassing a later genuine change/failure.
- Separate-custodian coordinator entries explicitly require only `output`, external
  `ciphertext` and `accepted_descriptor_sha256`. Producer-only metadata/plaintext is no
  longer required there. The exact minimal mapping and existing-versus-missing input
  checklist are in the updated configuration guide. All path isolation checks remain;
  missing ciphertext or a ciphertext inside any output directory is rejected. Previously
  generated ciphertext is copied through existing authorized custody to an external input
  directory, preserving originals and accepted hashes, not re-encrypted or hard-linked.

Focused correction verification actually run:

| Scope | Result |
|---|---|
| Affected runtime review, declared exposure, minimal/invalid custody mappings, independent acceptance and interrupted-output reuse | **14 passed, 34 deselected in 21.37s**, exit 0 |
| Existing financial end-to-end candidate, rejected financial inputs and UTC normalization compatibility cases | **16 passed, 181 deselected in 3.44s**, exit 0 |
| Changed script/test compilation with external cache; financial/runtime documentation callable syntax | PASS, exit 0 |

The first elevated test launch did not start because automatic approval review timed out;
its single permitted retry was approved and produced the 14-case result above. Financial
compatibility cases ran in the ordinary sandbox. No production guard was weakened.
No broad regression, terminal/Docker rerun, actual database diagnostic, protected operation,
Azure query, inference, staging, commit or push was performed for this correction. Earlier
implementation test results below remain historical, not newly repeated acceptance.

Self-review and separate pre-commit review covered the shared-check refactor, unchanged
approval/publication order, exact candidate/final runtime equivalence, disclosure prevention
and unchanged custody isolation. No production API, monetary limit, new framework or
integrity register was introduced. Actual WP2 completion/Decision L/publication remain
pending; Gate A remains BLOCKED at 12/22.
All five incrementally changed files pass whitespace/secret-pattern checks and all 12
relative links resolve. Final Git status remains three modified tracked files and four
untracked files, with an empty index. Current `git diff --stat` is **3 files changed,
318 insertions, 19 deletions**; it excludes the four untracked files. No commit/push occurred.

## Readiness and retained baseline

Local read-only checks confirmed `master` at exactly
`cc17bd846dc2d3b31a4d0842e36a1cf620b1cc2c`, initially clean with an empty index.
The directly relevant committed procedures, production models and tests were available.
The old driver still expected `625d8a4…` and five untracked WP2.3 files, although that work
is now committed. Its baseline now recognizes the exact new SHA and only this named,
unstaged engineering change set. A whitespace-trimming defect in Git porcelain parsing
was corrected: leading status columns must be preserved for tracked modifications.

The supplied latest hosted checkpoint is [Estudio PolyMind CI run 46909634150](https://github.com/Susanta2025-lab/estudio-polymind-llm-orchestration/actions/runs/46909634150),
`master`, push, matching SHA, completed/success, **2026-12-02T15:02:02Z–15:15:20Z,
13m18s**. Remote SHA/CI verification is operator-reviewer-supplied evidence, not a new
Codex remote observation. Retain the supplied earlier successful checkpoints: 46522759607
(8m42s), 46458178732 (12m22s), 46431666550 (8m30s), 46412852456 (8m29s).
No hosted workflow was triggered.

WP1/A–J, WP2.1/K, original management observations, interrupted workspaces and the actual
historical diagnostic results are retained. The corrected literal-preserving admission
extractor is unchanged. No actual historical database, credential or protected record was
opened. No new comprehensive readiness assessment was needed.

## Implementation and operational handoff

The primary command is [scripts/phase19_wp2_prepare.py](../../../scripts/phase19_wp2_prepare.py):

```bash
python -I -B scripts/phase19_wp2_prepare.py --review
python -I -B scripts/phase19_wp2_prepare.py
```

**Do not run the second command on actual inputs without separate explicit operator
authorization.** Full ordered instructions, exact input mapping, metadata schemas and
approval checkpoints are in the [updated existing configuration guide](../../operations/phase_19_protected_configuration_preparation.md#consolidated-handoff--2-december-2026).
The master prompt is preserved [here](../prompts/phase_19b_wp2_consolidated_offline_preparation.md).

Exact reviewed code identity for this delivered implementation:

```text
1c3fecc8bc666d3497ba6ad9bb92b60736edf149996a52b8aa20e3fae32aff0c
```

Compare this independently reviewed identity with `--review`; it covers the fixed
executable/documented procedures, unchanged receiver, Compose file and exact baseline.
The private session also requires the independently reviewed input-mapping digest.
Neither current HEAD nor an arbitrary code inventory is accepted. A subsequent commit or
code change requires an explicit reviewed baseline/identity update. Public code checksums
are distinct from confidential operator identities and record hashes.

The coordinator calls the existing source/financial/runtime procedures rather than
reimplementing SQL inspection, planning, forecast, runtime validation or fixed-set publishers.
It uses the original receiver's descriptor, bounded subprocess and credential validators;
its root installer and production lifecycle are never invoked. No production module,
dependency, security framework, authority database or extra integrity register was added.

The session performs the following work:

1. Require a private non-root TTY, reviewed code/input identities and explicit bounded
   authorization. Clear inherited application configuration; install/verify kernel network
   denial before application imports and protected reads. Children inherit network denial.
2. Verify existing source/fragment references, accepted owner tuple and SourceApproval.
   Reuse management records at their acquisition times; check retained model/version/SKU/
   allocation and genuine change review. No fresh account query or blanket observation
   expiry. Read current quiescent historical bindings/obligations through the existing
   read-only validator, preserving bytes/metadata. UNKNOWN/active work or incompatible
   identity/admission stops before financial acceptance.
3. Reconstruct the one owner-bound plan using production intake/planning/sizing. Calculate
   actual owner/tenant headroom and the seven-call production capacity forecast using an
   unapproved price-only snapshot port. The private Decision L proposal contains these
   results before approval is requested.
4. Require the exact independently accepted proposal digest, genuine Decision L reference
   and explicit publication instruction. Only then construct the approved catalog and
   publish the existing eight-file financial set using its existing separate reference.
5. Materialize effective Settings once from production-supported defaults and fixed
   security/provider/storage values; validate the disabled manifest and accepted public
   trust/revocations together. Require runtime/trust acceptance before publishing their
   existing two-file sets. Execution is false, approvals empty, Chat null.
6. Prepare three independently accepted credential descriptors, with artifact-specific
   encryption/decryption/validation and no decoded secret output. Reuse existing encrypted
   artifacts. Newly authorized encryption uses GPG AES-256; one private passphrase entry
   is reused only within that artifact. Different custodians can use `--artifact TYPE`
   with minimal separate mappings. The coordinator then consumes approved descriptors and
   ciphertext references without decrypting another custodian's secret.
7. Prepare the accepted pinned Compose copy/inputs, check all final sets/ciphertexts again,
   require independent closure, and write `closure.json` referencing actual acceptance
   records. The closure is a receipt, not another trust or integrity register.

Each review file is a private candidate, never approval. Each checkpoint requires a
reviewer-supplied matching digest, genuine reference and literal `ACCEPT AND PUBLISH LABEL`.
There is no approval on timeout/silence and no generated approval reference. Final fixed
JSON failure output contains only stage, artifact type where applicable and actionable
next-check hints, never raw exceptions, paths, records, hashes or decoded secrets.

Completed plan objects and exact financial/runtime/verification outputs survive a later
non-destructive interruption and can be verified/reused after renewed authorization.
No-replace publication remains mandatory; partial/pending/two-link or mismatching sets
stop for private reconciliation. A materially changed input/review requires reconciliation,
not overwriting the old set. Financial decisions remain separate from paid authority.

The project Python is 3.10; native TOML requires 3.11+. The unchanged standalone receiver
is therefore called with the already installed trusted OS Python 3.12 for that validation.
No dependency installation or parser fallback was introduced. GPG/OpenSSL remain trusted
existing executables, with bounded output/time and private TTY passphrases.

## Proposed Decision L values — not approved

The source basis is the retained Microsoft GPT-5.4 mini Standard Global quote in the prior
WP2.3 evidence: USD 0.75 uncached input / USD 4.50 output per million tokens. The input
mapping supplies the genuine retained quotation reference and Microsoft source URL; no
new subscription price or FX observation is claimed. A known model/category/price change
or uncertain deployment/allocation change history stops the offline proposal.

| Item | Proposed value/basis |
|---|---|
| EUR conversion | **1.10 EUR/USD**, conservative assumption versus retained 0.897706360249562; not a verified Microsoft invoice rate |
| Additional pricing uncertainty | **25%**, explicitly recorded and applied to quoted token prices |
| Prospective EUR prices per million | **1.03125 input / 6.1875 output** |
| Intended workload / capacity | **5 calls / 7 forecast calls**, no extra calls authorized |
| Input/output/context caps | Managed/question 24,800 inclusive input; Chat 25,000; output 3,000; context 28,000 |
| Forecast token capacity | **194,800** input+reserved output tokens |
| Five-call model maximum | **EUR 0.22089375** |
| Seven-call model maximum | **EUR 0.30916875** |
| Owner / tenant model allocation | **EUR 0.50 each for the same activity**, not additive |
| Model headroom before other applicable scoped use | **EUR 0.19083125** |
| Tax / network contingency | **EUR 0.115** assumed tax allowance (23% of allocation), plus **EUR 0.10** network |
| Operational ceiling excluding infrastructure | **EUR 0.715** |
| Historical exposure reserve | Proposed **EUR 0.10 minimum**, increased if observed history requires; unresolved difference **EUR 0.000381017280900446** preserved |
| Aggregate authority | **Same EUR 5**, less applicable exposure, history reserve, other allocations and the prospective expenditure; no duplicated allowance |
| Validity | At most seven days; stop/review on price/model/category/terms/FX-bound, consumer/exclusivity, liability or expiry change |

The catalog version and decision label identify local settlements as
`PROSPECTIVE_ESTIMATE_NOT_INVOICE`. Prospective callers omit the old invoice-specific
`pricing_applicable`/`tariff_reference`; falsifying those fields is rejected. Legacy
invoice-backed callers retain their original contract. Production `Price`, `PricingCatalog`,
ordinary `QuotaPolicy`, impact and forecast validation remain in force. No evaluation
override can substitute a second EUR 5. UNKNOWN execution, missing usage, unexplained
active obligations and unbounded exposure cannot be converted into a pricing cushion.
Infrastructure requires separate A1 authority; exact invoice reconciliation remains later
work. The software caps estimated catalog exposure, not a guaranteed provider invoice.

## Acceptance mapping and remaining operator effort

| WP2/gates | Engineering result | Actual status |
|---|---|---|
| WP2.1/K; P01–P06, P11, P15, P17, P20–P22 | Accepted baseline preserved | Existing 12/22 retained; no repeated work |
| WP2.2; P07–P09 | Effective Settings/disabled manifest/profiles integrated and tested | Actual configuration pending |
| WP2.3; P10/P12 | Retained evidence/current read-only checks, actual-plan mechanism, headroom/forecast, prospective Decision L and financial publication integrated | Overall PARTIAL; actual plan, Decision L and publication pending |
| WP2.4; P13/P14 | Public trust/reference/revocation completeness and named-custodian handoff integrated | Actual protected preparation pending |
| WP2.5; P16 | Existing receiver contracts, three custody domains, encrypted-artifact reuse and descriptors integrated | Actual protected preparation pending |
| WP2.6; P18/P19 | Integrated pure validation, final readback/approval and closure tested | Actual integrated acceptance pending |
| Gate A / Gates B–E | Required preparation mechanism available; original deployed/paid/recovery deferrals retained | A BLOCKED; B–E not executed here |

Target **3 launches** for a prepared single-custodian session (public review, private
mapping edit, primary command), typically **6–9** with separate custodians and metadata
preparation, assuming already available references/editor sessions. Reviewer editor actions
or genuine failure reconciliation may add launches; no mandatory repeated history or
management acquisition is counted. Estimate **45–75 minutes active effort**, bounded by a
**90-minute** session. A later session requires renewed explicit authorization; completed
compatible outputs are reused rather than reset. The remaining three-session roadmap is
unchanged: WP2 offline preparation, bounded Azure deployment/live-validation window, and
offline closure.

No engineering blocker remains. Operational prerequisites are the exact approved private
mapping/references, quiescent current obligations and coordinated consumers, authoritative
revocation custody, existing trusted tools, artifact-specific custody/independent reviewers,
genuine Decision L/runtime/trust/descriptor/closure acceptances, and separate authorization
of the private offline session. The immediate next action is to review this handoff and
then separately authorize that session; do not activate Azure or infer paid permission.

## Verification, self-review and separate pre-commit review

| Check actually run | Result |
|---|---|
| Final changed-behavior suite: `python -m pytest -q tests/unit/test_phase19_wp2_prepare.py` | **40 passed, 1 skipped in 34.92s**, exit 0; skip is the dedicated-container terminal case below |
| Final isolated real hidden-terminal coordinator rehearsal | **1 passed in 4.57s**, exit 0; unchanged private-file/kernel guards, actual CLI, non-root UID/GID 10001, no network/capabilities, read-only public source and dedicated synthetic tmpfs |
| Earlier combined handoff/direct financial compatibility scope, excluding diagnostic and separate terminal names | **211 passed, 2 skipped, 18 deselected in 63.53s**, exit 0; overlapping results are not added to final counts |
| Real credential crypto case inside focused host suite | All three artifacts: actual GPG encryption/decryption and ciphertext reuse, TLS/OpenSSL validation and native OS Python TOML validation |
| Compilation with external bytecode cache | `compileall -q scripts tests/unit/test_phase19_wp2_prepare.py`, exit 0; all three changed documentation callable blocks also parse successfully |
| Public `--review` | Exact baseline/change-set check passed and emitted the code identity above; no private read |

Host synthetic filesystem fixtures model only their disposable directory boundary; the
container terminal test uses the unchanged production guards. The sandbox maps installed
root-owned tool files to `nobody`, so the focused host suite ran through execution-policy
approval to exercise real executable-owner checks. No production owner guard was weakened.
The terminal test uses a fake Git transport and already accepted synthetic ciphertext/
descriptor fixtures; actual GPG/TLS/TOML behavior is covered separately on the host. This
is not deployed Azure authentication, actual credential acceptance or live inference.

Self-review checked the complete implementation diff, approval boundaries, source/owner/
financial/trust cross-bindings, deadlines, subprocess cleanup, encrypted artifact handling,
resume behavior and final readback. It moved target/quota/change-review and capacity checks
ahead of Decision L, retained independent references in closure, and removed a redundant
second passphrase entry within each artifact. Equivalent quota intervals and unrelated SKU
metadata are accepted; contradictory quota/model observations stop.

Separate pre-commit review covers whitespace, public-safe documentation/relative links,
private-key/token patterns, debug output, dependencies, temporary artifacts, unrelated changes
and unintended API changes. No production implementation or historical roadmap/report is
changed. No full repository regression, unchanged deployment campaign, image build, hosted
workflow, actual diagnostics/recovery, cloud query/mutation or provider request ran.
Final whitespace/link/Git checks are recorded in the handoff; no staging/commit/push occurred.

The initial delivery's final checks passed for all **seven changed files**, including untracked-file diff checks;
all **12 relative links** resolve and the private-key/token-pattern scan found no matches.
Its `git status --short` showed **three modified tracked files and four untracked files**.
Its `git diff --stat` reported **3 files changed, 225 insertions, 12 deletions**; that command
excludes the four new untracked files listed below. The staged diff remains empty.

Exact changed-file inventory:

- `scripts/phase19_wp2_prepare.py` — primary coordinator/artifact entry point.
- `scripts/phase19_wp23_part1.py` — exact committed baseline/change inventory and porcelain parsing.
- `docs/operations/phase_19_financial_preparation.md` — prospective pricing branch, opt-in 90-minute timer ceiling and immutable object reuse.
- `docs/operations/phase_19_protected_configuration_preparation.md` — one integrated handoff, exact input mapping/checkpoints and remaining operational work.
- `tests/unit/test_phase19_wp2_prepare.py` — focused independent fixtures, orchestration/crypto/approval/failure and terminal coverage.
- `docs/codex/prompts/phase_19b_wp2_consolidated_offline_preparation.md` — clean supplied master prompt.
- `docs/codex/reports/phase_19b_wp2_consolidated_offline_preparation.md` — this evidence/report.

```text
MINIMAL_READINESS_VERIFICATION: PASS
CONSOLIDATED_WP2_IMPLEMENTATION: COMPLETE
PROSPECTIVE_BUDGET_OPTION: IMPLEMENTED_NOT_APPROVED
WP2_2_ENGINEERING_PREPARATION: COMPLETE
WP2_3_ENGINEERING_PREPARATION: COMPLETE
WP2_4_ENGINEERING_PREPARATION: COMPLETE
WP2_5_ENGINEERING_PREPARATION: COMPLETE
WP2_6_SYNTHETIC_INTEGRATION: PASS
FOCUSED_VERIFICATION: PASS
CONSOLIDATED_OPERATOR_HANDOFF_READY: YES_FOR_REVIEW_AND_SEPARATE_AUTHORIZATION
ACTUAL_WP2_OPERATIONAL_COMPLETION: NO
DECISION_L: PENDING
FINANCIAL_PACKAGE_PUBLICATION: PENDING_ACTUAL_NOT_PERFORMED
OPERATIONAL_GATE_A: BLOCKED
ESTIMATED_REMAINING_OPERATOR_COMMANDS: 3_TYPICAL_6_TO_9_SEPARATE_CUSTODIANS
REAL_PROVIDER_REQUESTS: 0
AZURE_RESOURCE_CHANGES: 0
GIT_STAGING: NO
GIT_COMMIT: NO
GIT_PUSH: NO
NEXT_REQUIRED_ACTION: REVIEW_HANDOFF_THEN_SEPARATELY_AUTHORIZE_PRIVATE_OFFLINE_WP2_SESSION
PHASE_19B: ACTIVE
PHASE_19C: NOT_STARTED
WP2_STAGE_1: 12_OF_22
```
