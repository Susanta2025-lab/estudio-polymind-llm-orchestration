# Phase 19B — Runtime enrollment and owner-bound configuration preparation

30 November 2026. [Supplied task record](../prompts/phase_19b_runtime_enrollment_owner_bound_configuration_preparation.md).
Offline investigation, synthetic verification and protected procedure preparation only.
No actual candidate, private digest, operational identity or credential was accessed.

## 1. Executive outcome

**Stage 1 preparation is COMPLETE. Existing production implementation is sufficient.**
The [operator runbook](../../operations/phase_19_runtime_enrollment_preparation.md) supplies
a reviewed local program for exact candidate validation, historical-evidence review,
canonical recomputation and exclusive protected fragment publication. No production code,
test implementation, dependency, configuration, authority schema or startup contract changes.
The script is documentation for a future local session, not an installed runtime helper.

The exact mapping is `[issuer, tenant UUID, verified API access-token sub]`, with owner scope
from the existing production `stable_id` and `Scope`. The candidate remains unsigned historical
evidence from an expired-token session. Provenance/age acceptance is an explicit operator
decision. The procedure never manufactures a verified Principal or uses the candidate as
current authentication, enrollment approval or execution permission.

New task-local synthetic checks passed **95 cases**; existing focused regression results and
final static review are recorded below. The historical 3510-test full regression and separate
125-case A9 result are not relabeled as new tests. Stage 2 actual protected mapping and Stage 3
operational evidence consolidation remain **PENDING_OPERATOR**. No actual output fragment,
SourceApproval, complete manifest, production enrollment or runtime initialization occurred.
Phase 19A COMPLETE; 19B ACTIVE; 19C NOT_STARTED; operational Gate A BLOCKED; execution NO.

## 2. Reviewed repository and CI baseline

Initial branch `master`, HEAD `ba1ca57db8db56cca29ffcbaadbabd955d6348b0`, empty tracked/untracked
status and empty staging index exactly matched the request. Latest commit is
`fix: resolve credential transfer integration test CI portability`. Root AGENTS.md was read;
ancestor and repository discovery found no other applicable instruction file. No reset,
restore, stash, clean, history, branch, index or remote mutation was performed.

Read-only GitHub connector retrieval independently confirmed
[run 46379073291](https://github.com/Susanta2025-lab/estudio-polymind-llm-orchestration/actions/runs/46379073291):
Estudio PolyMind CI, master/push, attempt 1, exact HEAD, completed/success. Start
`2026-11-30T08:07:59Z`, update `2026-11-30T08:20:22Z`: **743 seconds / 12m23s** start-to-update.
Update time is not relabeled as a distinct run-completion timestamp. The run-jobs tool returned
the matching [build job 141713530715](https://github.com/Susanta2025-lab/estudio-polymind-llm-orchestration/actions/runs/46379073291/job/141713530715),
completed/success. All returned steps succeeded, including checkout, Python/dependencies,
imports, automated tests, Helm setup/security, Compose configuration, Docker build and cleanup.
The generic fetch tool rejected the direct job endpoint; the supported read-only run-jobs
tool supplied the job and step evidence. No logs, artifacts, CI rerun or trigger were needed.
These metadata confirm stage outcomes, not an independent recount of hosted test cases or
deployment/replacement of the historically staged Azure image.

Before editing, SHA-256 baselines were recorded for **229 tracked historical prompt/report
files** at `/tmp/phase19-enrollment-preparation/history-baseline.json`. Only repository
documentation was hashed. The actual candidate and private comparison reference were never
part of this baseline. Historical preservation and final index checks are recorded in section 16.

Historical evidence inspected, not executed again:

| Prior engineering evidence | Recorded outcome |
|---|---|
| Full ordinary offline regression | 3510 passed; 0 failures/errors/skips; 163 warnings; 1282.19 seconds |
| Credential-transfer regression | 92 passed |
| Previous focused regression | 497 passed |
| Supplementary privilege verification | 125 passed, separate standalone suite; A9 PASS |
| Four local identity-bootstrap stages | COMPLETE on attributed operator evidence; no production enrollment |

Read complete relevant runtime/storage/bootstrap core/files, Principal/OIDC/security runtime/
execution/Chat, canonical document models, source/session models, operator service and settings/
runtime-secret contracts. Also inspected security authority/API registration, pilot service/
control/intake/execution/retained-digest consumers, production configuration example, existing
runtime/security/source tests and synthetic fixtures, test settings isolation and CI workflow.
The six requested current guides/architecture/plan and four preceding consolidation/transfer/
A9/portability reports were reviewed. No operator-home or operational-evidence search.

## 3. Existing enrollment architecture and mapping

[RuntimeManifest](../../../deployment/phase19/runtime.py) defines enrollment as exactly three
strings, consumed as issuer, tenant identity, subject. `build` validates explicit private
configuration, parses the manifest, derives canonical scope, then requires issuer/tenant to
match the reviewed OIDC settings and **every** source owner to equal that scope. It checks
source bytes/hash/size, capabilities and pricing before constructing SecurityRuntime.
No enrollment database, candidate importer or identity-management framework is needed.

The approved bootstrap [settings](../../../deployment/phase19/identity_bootstrap/core.py)
select tenant-specific public-cloud Entra v2 issuer/JWKS and bare API-client UUID audience.
Browser client, API registration and directory tenant are different identities. Audience
is required by the verifier, but is not a fourth enrollment element or canonical-ID input.
Future production OIDC settings must be independently compared to these approved anchors.
Bootstrap verifies the API access token cryptographically, then checks the signed browser
`azp` on that exact verified token; it does not use browser ID-token `sub` or directory `oid`.

[OIDCVerifier](../../../security/identity.py) requires trusted RS256 keys/headers, exact issuer/
scalar API audience/tenant, Entra v2, delegated user `access_as_user`, exact role set
`PolyMind.L1Operator`, valid token chronology and a production-valid subject. That role maps
only to `PUBLICATION_MANAGE`, not tenant administration or execution. A sealed
[Principal](../../../security/models.py) is emitted only through the existing verification
boundary; it requires nonempty strings of at most 2048 characters and an unexpired token.

API [middleware](../../../api/security.py) verifies a current token before authority
registration. [SecurityAuthority](../../../security/authority.py) registers its exact identity,
scope, roles/kind and audit; refuses disabled or inconsistent identity; role changes advance
epochs. Resource authorization still checks tenant/owner/grants/tombstones/expiry and revalidates
snapshots. [OperatorWorkflow](../../../documents/operator/service.py) and
[AuthorizedChat](../../../security/chat.py) independently require exact enrollment and user
kind, then the existing owner/action authority. A matching fragment is none of these actions.

## 4. Candidate schema, custody and historical provenance

`core.candidate` exports exactly eleven fields: `schema_version`, `purpose`, `issuer`,
`tenant_id`, `subject`, `canonical_tenant_id`, `canonical_owner_id`, `api_audience`,
`verified_at_utc`, `token_expires_at_utc`, `execution_authorized`. All are strings except
the final JSON boolean. Required constants are `phase19b-enrollment-candidate/1`,
`phase19b_identity_bootstrap`, and false. The runbook's complete field table and executable
validator establish exact-field/type/duplicate/anchor/subject/UTC/UUID checks without changing
the exporter or claiming that its unsigned output independently verifies itself.

The [exporter](../../../deployment/phase19/identity_bootstrap/files.py) freshly verifies the
token before constructing candidate evidence. It exclusively creates `.enrollment-candidate.pending`,
fsyncs a complete file and publishes `enrollment-candidate.json` by no-replace hard link.
The retained candidate must be operator-owned 0600/single-link/regular in protected 0700
custody, no symlinks or unsafe ancestors, with no unresolved pending marker. The runbook uses
the existing descriptor-relative `directory`, `read_private` and `regular` utilities; it
does not substitute path-based reads or weaken those policies. The candidate directory must
contain only the original candidate; unexpected entries require reconciliation.

The operator must compare its exact bytes to a **previously retained independently protected
private digest**, not a new digest computed to approve today's file. The program uses hidden
input and constant-time digest comparison, emits no private path/digest/identity, and preserves
the candidate read-only. Protected integrity comparison is conditional on reference provenance;
it is not a signature, cryptographic proof of identity or independent enrollment approval.

The acquisition was on 29 November 2026 and the original token has expired. Historical
cryptographic authenticity, current file integrity, trusted acquisition provenance, current
token validity, preparation authorization and future runtime authentication are distinct.
No candidate cryptography can reconstruct the original verification. Operator review must
establish the authorized reviewed session/device/revision, unchanged bytes/custody, successful
export/closure, no known relevant account/role/tenant/trust changes, and adequate recency/
reliability. An offline procedure cannot prove current directory state. Any material uncertainty
requires stopping and a separately authorized fresh authentication session, not automatic login.

There is no source-defined universal historical TTL. The runbook requires an operator-approved
acquisition window and positive maximum evidence age for the mapping session, checked against
UTC now, and a separate qualitative provenance decision. It checks token expiry strictly after
verification while permitting expiry before now when historical evidence is accepted. This
does not relax the verifier's current-token validity rules or confer continuing authorization.

## 5. Production canonical identity reuse

[documents.models.stable_id](../../../documents/models.py) uses
`uuid5(NAMESPACE_URL, json.dumps(parts, ensure_ascii=True, separators=(",", ":")))`.
Ordered JSON serialization preserves field boundaries/escaping; manual delimiter concatenation
or another UUID namespace is incompatible. The production expressions are:

```python
tenant = stable_id("polymind-identity/1/tenant", issuer, tenant_identity)
owner = stable_id("polymind-identity/1/owner", issuer, tenant_identity, subject)
scope = Scope(tenant=tenant, owner=owner)
```

The runbook calls these functions directly, compares canonical UUID strings exactly, preserves
the exact subject, and emits `scope.model_dump(mode="json")`. It rejects a candidate canonical
mismatch. No actual canonical ID was computed or displayed here. Synthetic checks prove
same-tuple determinism; changed-subject owner separation; changed-tenant/issuer tenant and
owner separation; exact case, whitespace, Unicode composed/decomposed and 2048-character subject
preservation. The actual Principal limit is nonempty length, not a trimming/normalization rule.
Unexpected subject provenance is an operator stop condition, never a normalization request.

## 6. Owner-bound source approval and lifecycle

[SourceApproval](../../../documents/pilot/models.py) is frozen, extra-forbid, version
`pilot-source/1`. `owner` is canonical Scope; `document_id` is an independent document UUID;
`source_id` and `approval_id` are bounded 1–128 character Tokens (`[a-zA-Z0-9_./:-]+`), not
canonical owner IDs or filesystem paths. Runtime approval IDs must be unique. `sha256` is
lowercase 64-hex for exact approved source bytes, staged under `sources/<sha256>` rather than
using source_id as a path. Source/document/approval identifiers require genuine source review;
none is generated from the candidate in this task.

Filename/MIME restrictions, supported classification, rights reference and true approval,
native-text review, provider-processing approval, `approved_retained_nonpersonal`, false erasure
requirement, approver UUID, timezone-aware increasing approval dates and optional retained digest
are inventoried in runbook section D. Model validity does not establish those approvals' truth,
current validity, source rights or source-byte acceptance. Intake checks owner/hash/size before
parsing or storage, bounds pages/characters and requires native-accepted content without images,
graphics or unresolved OCR. Retained-digest association pins an already accepted same-owner job,
digest/source/document/profile/receipts, not a new inference permission. Physical erasure is
not promised by withdrawal/retention records.

Runtime and pilot construction both require matching publication/source scope.
`SupervisedPilot.create_session` also requires source owner to match the authenticated scope,
source and session `approved_by` to match its canonical owner, current source/session windows,
and policy-bounded session duration. **Owner identity is not automatically approver authority.**
The operator must establish a genuine approval compatible with that rule. If the actual
approver differs, stop for separate workflow review; do not relabel approval identity or change
the rule to make preparation pass. This is an existing workflow limitation, not a new defect.

Classification is a separate decision. Synthetic session mode requires a synthetic source.
External session mode does **not** require `licensed_public` exclusively; either supported
classification can be used only with genuine rights/provider/retention and external session
consent/exposure/privacy/quality approvals. Production assembly sets `synthetic=False`, and
production Settings forbids the synthetic application profile. Valid synthetic test records
do not supply operational source acceptance, real consent or quality review. Canonical ownership
supplies no copyright/transmission/privacy/consent/retention/session/finance/execution authority.
No actual SourceApproval was created.

## 7. Partial configuration and execution-disabled design

The actual RuntimeManifest required fields are `enrollment`, `sources` (minimum one), `managed`,
`analysis`, `planning`. Defaults are `version="phase19-runtime/1"`, `approvals=()`,
`execution_permissions=False`, `execution_authority_root="/run/secrets/execution-authority"`,
`chat=None`. Extra fields are forbidden; after-validation checks the exact version, nonempty
enrollment elements and duplicate source approvals. The tuple type alone is not OIDC verification.
Build adds approved issuer/tenant/owner, bytes, capability and price checks. No validation was
weakened to accept incomplete inputs.

The future output is `enrollment-owner-fragment.json`, schema
`phase19b-enrollment-owner-fragment/1`, purpose `preparation_only_not_runtime_manifest`.
It contains enrollment, canonical tenant/owner, owner_scope, and false production-enrollment/
execution flags. It is outside Git and production storage, never `manifest.json`, contains
no source/provider/finance/managed/analysis/planning configuration, is not a RuntimeManifest
and is not consumed by startup. Actual generation is reserved for the operator.

For future separately approved disabled startup, `execution_permissions=false`, `approvals=[]`,
`chat=null` keep the bridge absent, retain `deny_external_execution` and disable workflow
start/question. Chat with no permission bridge is rejected. Empty approvals supply no selectable
session. This is a conditional configuration contract, not deployment readiness. Build still
requires explicit production Entra/provider/role mapping and mounted provider credential,
reviewed tariffs/owner-tenant budgets/shared quota/obligations, usage/strict-schema/prompt11
capabilities, offline retrieval artifacts, Redis/Chroma, protected durable local state and
complete deliberately initialized/reopened authorities. Compose still inventories an independent
execution-authority mount; this task does not create an operational trust directory or file.

[ExecutionPermissions](../../../security/execution.py) independently enforces live read-only
trust/revocations, current signature, operator and frozen configuration/resource/scope/call/time
bindings, revalidation and durable consumption. Version-1 zero-paid session approvals remain
distinct from version-2 execution sessions. Missing independent permission denies dispatch
before reservations/provider calls in existing tests. No operational signing key, trust,
permission, revocation or runtime authority artifact was generated, accessed or initialized.

## 8. Minimal implementation decision and operator procedure

No production helper is required. The existing models supply identity/configuration contracts;
existing filesystem utilities supply protected access. Only the documentation-local program
combines strict unsigned-candidate parsing, private integrity comparison, reviewed historical
age and canonical mapping. It imports neither `config.settings` nor startup, invokes no verifier,
constructs no Principal and opens no authority/provider. A fresh-process synthetic test confirms
no settings import, so operational dotenv loading is not needed or used.

Runbook A–C specifies separate authorization/revision/provenance decisions, a private Linux
non-root session, existing dependencies, reviewed 0600 script, original 0700 candidate custody,
private prior digest, approved acquisition window/age and a separate new empty 0700 output.
Every path is supplied locally; sensitive inputs use hidden TTY prompts with echo-fallback
rejection. No candidate/output path, private digest or identity is printed or included in
command arguments.

Publication uses existing directory/regular validators, exclusive 0600 pending creation,
file/directory fsync, complete write, atomic no-overwrite hard link, pending unlink/fsync and
protected final readback. The original candidate is checked before and after. Incomplete or
uncertain output is retained for private reconciliation, including errors after a complete
final link; no automatic cleanup, overwrite, retry or authentication. A new output directory
with any entry is refused. Trusted same-UID/root/workstation, power-loss and secure-erasure
limitations remain explicit. This is not a general file publisher or production dependency.

## 9. New synthetic verification

The exact embedded Python program was extracted from the runbook to
`/tmp/phase19-enrollment-preparation/prepare_enrollment.py`. Task-local pytest harness
`test_preparation.py` uses exclusively generated synthetic tokens/candidates/private temporary
files and existing fixtures/models; it is not added to ordinary repository discovery.
Synthetic Principal comparisons go through the real verifier with ephemeral keys and fake
JWKS, not a hand-fabricated Principal. No operational inputs are searched or read.

Final command:

```bash
python /tmp/phase19-enrollment-preparation/run.py synthetic-complete -p tests.conftest /tmp/phase19-enrollment-preparation/test_preparation.py
```

**95 passed, 0 failures/errors/skips/warnings, 16.17 seconds pytest, exit 0**; wrapper 19.25s.
JUnit independently records all cases in `synthetic-complete.xml`; corresponding log is
`synthetic-complete.log`, both under the task-local temporary directory. These cases do not
increase the ordinary historical 3510 baseline and are not operational enrollment evidence.

| Required verification | Actual mechanism/evidence |
|---|---|
| Correct exact eleven-field schema | Real exporter candidate from synthetic verified token; validator accepts |
| Missing required field | Each of eleven fields removed; exact-set rejection |
| Unexpected field | Added oid field rejected before mapping |
| Duplicate field | Each field duplicated in raw JSON, even same value; unique-pairs parser rejects |
| Wrong issuer/tenant/API audience | Individually changed; fixed bootstrap settings comparison rejects |
| Missing/invalid subject | Missing, empty, null, object and 2049 characters rejected; real limit boundary accepted |
| Execution-authorized candidate | true, numeric zero and string false rejected by exact false check |
| Invalid chronology | Equal/before expiry, future/outside acquisition, excessive age and zero age rejected |
| Canonical tenant/owner mismatch | Independently modified UUID rejected by production derivation comparison |
| Exact tuple/owner mapping | Exact order and Scope match the real synthetic verified Principal |
| Identity domain separation | Same tuple stable; changed subject/tenant/issuer change relevant UUIDs |
| Matching SourceApproval owner | Existing external fixture constructs complete real model/runtime with matching scope |
| Cross-owner/cross-tenant binding | Otherwise-valid RuntimeManifest with only one Scope field changed; exact `Enrollment/source binding unavailable` before a constructor sentinel |
| Incomplete manifest | Each required field removed individually; exact missing-field error asserted; empty sources gives exact too_short error |
| Fragment cannot execute | Real RuntimeManifest rejects missing sources/managed/analysis/planning and preparation-only extra fields |
| Historical expiry distinct | Old acquisition accepted inside reviewed age; current verifier rejects expired synthetic token |
| Disabled defaults | Complete fixture verifies false execution/empty approvals/null Chat and default authority root |
| Protected output | Actual 0600/owner/single-link/readback, no overwrite, one concurrent winner |
| Protected candidate | Pending/dangling-link, symlink, hardlink, mode, directory-mode and extra-entry rejection |
| Interrupted output | Injected write/link/directory sync/post-link/post-unlink failures retain evidence and refuse retry |
| Integrity and privacy | Main path accepts correct prior synthetic digest; wrong digest/authorization/age/existing-output reject; original bytes unchanged; no private inputs in status |
| Safe imports/errors | Fresh process imports no application settings; no-TTY CLI error is sanitized; getpass echo fallback rejected |

Existing source/security lifecycle and missing-independent-permission coverage are reused in
section 10 rather than duplicating their extensive tests. Runtime cross-scope tests assert the
exact binding failure with a complete manifest and a fail-if-reached authority constructor;
they cannot pass merely because a later prerequisite is absent.

Initial sandbox invocation returned **70 passed / 18 failed**: thirteen filesystem-related
cases encountered root ownership remapped to UID 65534; five subject-preservation checks used
a test-window end sampled before creating their later candidate. The test harness window was
corrected, and execution-safety escalation exposed actual Linux metadata without changing
filesystem policy/ownership. The next run passed 88/88 in 18.14s. Self-review then added seven
integrity/privacy/import/CLI checks, producing the final 95-case run above. No failure is
hidden, production policy relaxed or historical evidence relabeled.

## 10. Existing focused regression and offline isolation

Selected groups follow the inspected contracts: identity and Entra verification, authority
registration/ownership, security configuration, bootstrap custody/lifecycle, Phase19 deployment,
pilot source intake/ownership, production assembly, independent execution, authority lifecycle,
supervised pilot and operator workflow. The command is:

```bash
python /tmp/phase19-enrollment-preparation/run.py focused tests/unit/test_security_identity.py tests/unit/test_security_entra.py tests/unit/test_security_authority.py tests/unit/test_security_configuration.py tests/unit/test_identity_bootstrap.py tests/integration/test_identity_bootstrap_flow.py tests/unit/test_phase19_deployment.py tests/unit/documents/test_pilot_controls.py tests/integration/test_phase19_operator.py tests/integration/test_phase19_execution_bridge.py tests/integration/test_phase19_authority_lifecycle.py tests/integration/test_supervised_pilot.py tests/integration/test_document_operator.py
```

**449 passed, 0 failures/errors/skips, 5 warnings, 328.40 seconds pytest, exit 0**;
wrapper 332.30s. JUnit independently confirms all 449 cases in `focused.xml`, with full
output in `focused.log` under the task-local directory. The five existing warnings are
aiohttp `NotAppKeyWarning` from `ui/tls_gateway.py:18` in bootstrap/deployment loopback tests.
No warning was suppressed. Counts overlap earlier historical groups and must not be summed
with them or the new procedure checks.

The task-local runner reuses the already installed, previously reviewed no-pip stdlib venv
and startup socket guard from the preceding engineering task. No dependency installation.
Fresh whitelist environment: task-private HOME, installed PATH, LANG, no bytecode writes,
HF/Transformers offline and telemetry-disabled settings, OMP=1 and tokenizer parallelism off;
no inherited parent PYTHONPATH or operational credential/configuration variables. Existing
`tests/conftest.py` installs application settings isolation before collection. The independent
startup guard blocks external Python DNS/connect/connect_ex/public bind in parent and controlled
Python children while allowing synthetic loopback tests. This is test-process isolation, not
an operational host firewall or OS filesystem sandbox. Non-Python children run existing bounded
synthetic parser commands only; no operational authentication or provider connection occurs.

Reused exact denial tests include `test_pilot_intake_rejects_unapproved_hash_type_rights_and_limits_before_parse_or_provider`,
`test_pilot_forged_call_scope_is_denied_without_reservation_or_provider[owner/tenant]`,
`test_pilot_selection_cannot_reach_foreign_owner_tenant_source_or_digest[False/True]`,
`test_isolation_sharing_and_tombstone_matrix`, and
`test_non_fixture_http_identity_and_denied_execution`. Independent document/chat permission
denial cases exercise missing/expired/revoked/configuration/scope/resource/signature failures
with no synthetic HTTP calls or financial reservations. Lifecycle tests cover source/session
expiry, principal disablement and reopen behavior. No fixture approval is promoted operationally.

## 11. Regression scope and static verification decision

Only Markdown changes, including a reviewed operator procedure. No repository executable,
existing test, dependency, workflow, manifest, Dockerfile or Compose edit. The prompt explicitly
permits focused synthetic verification for this scope. Therefore **no full offline regression
rerun**, no additional ordinary test count and no Docker build/pull, maintenance-image rebuild,
A9 rerun, Compose startup or cloud action. Historical full regression remains PASS_3510 and
the separate A9 historical result remains PASS_125. Repeating them adds no relevant evidence
for these unchanged implementations.

Validation covers Python compilation of every new embedded program, Bash syntax without
execution, local Markdown links/anchors, exact extraction of the tested script, historical
document hashes, file inventory, content/security review and whitespace including untracked
files. Whole-repository compileall/lint/Compose builds are not needed for documentation-only
changes; the embedded Python is compiled and inspected directly. Final exact results are
recorded in section 18. No check is claimed from historical evidence as fresh execution.

## 12. Remaining operational inputs and blockers

Next is an explicitly authorized **local protected operator review and preparation session**:
accepted revision/script, named operator/window, original protected candidate and prior private
digest, approved historical provenance/age/no-known-change decision, trusted existing Linux
environment and new protected output custody. If evidence is insufficient, stop for a separately
authorized authentication session. Do not repeat login as an automatic fallback.

Actual enrollment/full configuration still needs legitimate immutable sources and all source
rights/classification/native/provider/retention/approver approvals; external consent/privacy/
exposure/quality/session and independent semantic review; reviewed provider endpoint/models/
capabilities/credentials; financial tariffs/budgets/shared quota/consumers/obligations; and
independent execution custody/trust/revocations/current frozen-binding permissions. None can
be inferred from owner UUIDs. Secure-transfer operational acceptance, actual remote privileges/
host trust and deployed private browser/API/TLS/capacity/recovery remain separate.

Fresh Azure lifecycle/cost/window/cutoff/deallocation and Gates B–E authorizations remain required
before cloud/provisioning/startup/recovery work. No current VM state was queried. Preserve
historically staged images/Compose/storage and all existing authorities. Phase19C does not
start here. No actual candidate review/mapping/source approval/runtime deployment is claimed.

## 13. Stage 3 evidence inventory and report structure

Prepared, not populated operationally: authorized scope/operator window and reviewed revision;
attributed provenance/age/no-known-change decision; candidate custody/marker/integrity/schema/
canonical outcomes; exact original-preservation and protected-output checks; any uncertainty,
stop/reconciliation and retention decision. Keep private identity, paths, digest, tuple and
local custody records outside ChatGPT/Git. Public consolidation must contain status-only
results, limitations and unchanged authority boundaries, not private payloads or an enrollment
receipt. The runbook supplies status fields and invariant NO values.

The future report should separate prerequisites, operator attestations, observed local status,
output completeness, limitations, no operational enrollment/source/manifest/runtime/execution,
remaining approvals and next authorized action. Stage 2/3 remain pending until their actual
separate session and sanitized outcomes are available. This report grants no such authorization.

## 14. Exact changed-file inventory

Exactly six Markdown files, with no other candidates:

| File | Change |
|---|---|
| `docs/codex/prompts/phase_19b_runtime_enrollment_owner_bound_configuration_preparation.md` | New clean supplied-task requirements record |
| `docs/codex/reports/phase_19b_runtime_enrollment_owner_bound_configuration_preparation.md` | New source-grounded findings, verification, review and status report |
| `docs/operations/phase_19_runtime_enrollment_preparation.md` | New protected operator guide and reviewed embedded script |
| `README.md` | Current 30 November preparation status/link; 29 November status retained as historical |
| `docs/operations/phase_19_vm.md` | Current link/scope preventing production-startup use for mapping |
| `docs/operations/phase_19_identity_bootstrap.md` | Subsequent-enrollment guide link; completed bootstrap not repeated |

Current architecture/plan/Entra/transfer guides need no implementation-contract changes;
their dated findings remain historical. Only the three current pointers above are needed
to make the new next-action procedure discoverable. All existing historical prompts/reports
are unchanged. Temporary checks/logs/XML/synthetic files remain outside Git under `/tmp`.

## 15. Implementation self-review

Traced source-to-candidate-to-tuple/Scope inputs, protected read/marker/digest checks,
historical expiry versus verifier authentication, hidden prompts/no-echo fallback, no startup
imports, exclusive publication/flush/fsync/readback, no-overwrite/concurrency and retained
uncertainty. Compared actual required/default manifest fields and source/approver/classification/
lifecycle behavior against the runbook. No production defect requiring expansion was found.

Self-review changed the documented write wrapper to `closefd=False` around the held file
descriptor, avoiding a duplicated descriptor if stream construction fails, then tested the
exact resulting snippet. It added main-path digest/privacy/original-preservation and fresh
import/CLI checks; final 95 cases passed. It retained the current single-operator approver
limitation and all remaining startup prerequisites explicitly. Provider-neutral architecture,
existing SSE/provider-token/NDJSON boundaries and deny_external_execution remain unchanged.

## 16. Separate pre-commit review

**Verdict: PASS for the offline preparation checkpoint.** A separate post-test pass read the
complete tracked diff and all three new documents, tracing the exact production tuple and
canonical derivation, source/approver/classification rules, candidate provenance/expiry,
protected filesystem operations and incomplete-output handling. It checked for private
identity data, operational digests/paths, secrets/keys/tokens/cookies/dotenv, fabricated Principal
or SourceApproval, executable incomplete manifest, runtime initialization/authority grant,
new dependency, debug/stale TODO/generated artifacts, unrelated changes and historical edits.
None was found. No production defect or unresolved implementation finding requires expansion.

The review clarified that the invocation is Bash (the workspace default is zsh), preserves
failure status with `set -eu`, distinguishes candidate/output paths from the public script
argument, and escapes a regex pipe in the Markdown field table. These affect documentation
and shell invocation only; the tested Python program remains byte-identical. Final static
checks were repeated after these corrections. The exact six-file scope and empty index were
rechecked. This separate pass is not an independent human signer, source approval or operational
grant. No staging, commit, push, CI trigger or operational action occurred.

## 17. Preparation acceptance gates

R1–R16 assess only offline preparation, never operational Gate A. All pass within that scope:

| Gate | Result / evidence |
|---|---|
| R1 | PASS; exact clean master/HEAD/index and read-only CI run/job/steps, section 2 |
| R2 | PASS; source/runtime/authority investigation, sections 2–3 |
| R3 | PASS; exact schema, protected provenance procedure, section 4 |
| R4 | PASS; issuer/tenant/API-sub tuple order, section 3 and synthetic assertion |
| R5 | PASS; production stable_id/Scope reused, section 5 |
| R6 | PASS; source fields, approver/classification/lifecycle requirements, section 6 |
| R7 | PASS; exact runtime binding rejection for foreign owner and tenant, section 9 |
| R8 | PASS; historical expiry accepted only as reviewed acquisition, current-token rejection unchanged |
| R9 | PASS; protected runbook and exact tested embedded procedure, section 8 |
| R10 | PASS; fragment and incomplete-source manifest rejected by existing model, sections 7/9 |
| R11 | PASS; disabled bridge and missing independent permission denial, sections 7/10 |
| R12 | PASS; 95 procedure checks and 449 existing focused cases, sections 9–10 |
| R13 | PASS; six Markdown files, no production code/dependency/startup change |
| R14 | PASS; all 229 historical prompt/report hashes and committed bytes preserved |
| R15 | PASS; separate post-test complete review, section 16 |
| R16 | PASS; no protected operational access or unauthorized actions; status below |

Actual candidate provenance review, mapping and output preparation remain pending.

## 18. Final validation and status contract

New evidence: **95 procedure cases PASS**, zero failures/errors/skips/warnings; **449 focused
regression cases PASS**, zero failures/errors/skips, five existing aiohttp warnings. These are
two separate invocations, not a full suite or operational result. The ordinary historical
3510 and supplementary 125 counts remain separate and unchanged.

Final static command `python /tmp/phase19-enrollment-preparation/review.py` verifies the
six-file inventory, unchanged branch/HEAD/empty index, all 229 historical records against both
the pre-edit SHA-256 baseline and committed bytes, local links/anchors, embedded Python/Bash
syntax, exact source schema/tested-script identity, sensitive-payload patterns, and whitespace
including every untracked file. `ruff check --isolated --select E4,E7,E9,F` passes for the
extracted operator program. No embedded operational shell command was executed. Temporary
tests and checks use repository/engineering inputs only, never actual operator evidence.

Final checker: **30 local links/anchors, four embedded Python programs, three Bash blocks,
229 preserved historical records, exact six-file inventory and empty staging index PASS**.
Ruff and tracked/new-file whitespace checks exited 0. The new Python snippet remains exactly
the version used in the final synthetic run. No ordinary repository test was added or changed.

```text
TASK_TYPE:
RUNTIME_ENROLLMENT_OWNER_BOUND_CONFIGURATION_PREPARATION

REVIEWED_BASELINE_COMMIT: ba1ca57db8db56cca29ffcbaadbabd955d6348b0
REPOSITORY_BASELINE_VERIFIED: PASS_CLEAN_MASTER_EMPTY_INITIAL_INDEX
HOSTED_CI_BASELINE_VERIFIED: PASS_RUN_46379073291_JOB_141713530715

EXISTING_ENROLLMENT_ARCHITECTURE_REVIEW: COMPLETE
CANDIDATE_SCHEMA_CONTRACT: ESTABLISHED_EXACT_11_FIELDS
CANDIDATE_PROVENANCE_PROCEDURE: PREPARED_OPERATOR_DECISION_REQUIRED
CANDIDATE_FRESHNESS_POLICY: OPERATOR_APPROVED_WINDOW_AGE_AND_CHANGE_REVIEW_REQUIRED

RUNTIME_ENROLLMENT_MAPPING_DESIGN: EXACT_ISSUER_TENANT_API_ACCESS_TOKEN_SUB
CANONICAL_TENANT_DERIVATION_SYNTHETIC: PASS_PRODUCTION_STABLE_ID
CANONICAL_OWNER_DERIVATION_SYNTHETIC: PASS_PRODUCTION_STABLE_ID
OWNER_SCOPE_MAPPING_SYNTHETIC: PASS_PRODUCTION_SCOPE

SOURCE_APPROVAL_CONTRACT_REVIEW: COMPLETE_WITH_SINGLE_OPERATOR_APPROVER_REQUIREMENT
CROSS_OWNER_REJECTION: PASS_EXACT_RUNTIME_BINDING_ERROR
CROSS_TENANT_REJECTION: PASS_EXACT_RUNTIME_BINDING_ERROR

PARTIAL_CONFIGURATION_DESIGN: PROTECTED_PREPARATION_ONLY_FRAGMENT
COMPLETE_RUNTIME_MANIFEST_GENERATED: NO

EXECUTION_DISABLED_CONTRACT_REVIEW: COMPLETE_FULL_PREREQUISITES_STILL_REQUIRED
INDEPENDENT_EXECUTION_AUTHORITY_PRESERVED: PASS_UNCHANGED_FAIL_CLOSED

NEW_PRODUCTION_CODE_REQUIRED: NO
IMPLEMENTATION_SCOPE_JUSTIFICATION: EXISTING_MODELS_AND_PRIVATE_UTILITIES_SUFFICIENT_DOCUMENTED_OPERATOR_SCRIPT_ONLY

SYNTHETIC_VERIFICATION: PASS_95_ZERO_FAILURES_ERRORS_SKIPS_WARNINGS
FOCUSED_REGRESSION: PASS_449_ZERO_FAILURES_ERRORS_SKIPS_5_EXISTING_WARNINGS
FULL_OFFLINE_REGRESSION_RERUN: NO
REGRESSION_SCOPE_JUSTIFICATION: DOCUMENTATION_AND_REVIEWED_PROCEDURE_ONLY_NO_REPOSITORY_EXECUTABLE_OR_TEST_CHANGES

PROTECTED_OPERATOR_RUNBOOK: docs/operations/phase_19_runtime_enrollment_preparation.md
DOCUMENTATION_VERIFICATION: PASS_LINKS_PYTHON_BASH_SCHEMA_WHITESPACE_AND_SCOPE
HISTORICAL_RECORD_PRESERVATION: PASS_229_SHA256_AND_COMMITTED_BYTES_IDENTICAL
PRE_COMMIT_REVIEW: PASS_SEPARATE_POST_TEST_REVIEW

RUNTIME_ENROLLMENT_PREPARATION: COMPLETE_OFFLINE_STAGE_1_ONLY
ACTUAL_CANDIDATE_PROVENANCE_REVIEW: PENDING_OPERATOR
ACTUAL_CANDIDATE_ACCESSED: NO
ACTUAL_ENROLLMENT_MAPPING: NOT_PERFORMED
ACTUAL_OWNER_SCOPE_PREPARED: NO

PRODUCTION_ENROLLMENT_PERFORMED: NO
SOURCE_APPROVAL_CREATED: NO
PRODUCTION_MANIFEST_CREATED: NO
PRODUCTION_RUNTIME_INITIALIZED: NO

OPERATIONAL_CREDENTIALS_ACCESSED: NO
AZURE_VM_ACTIVATED: NO
REAL_SSH_CONNECTIONS: 0
REAL_CREDENTIAL_TRANSFERS: 0
REAL_PROVIDER_REQUESTS: 0
REAL_INFERENCE_CALLS: 0

LOCAL_IDENTITY_BOOTSTRAP: COMPLETE
SECURE_TRANSFER_MECHANISM_ENGINEERING: COMPLETE
ACCEPTANCE_GATE_A9: PASS
SECURE_TRANSFER_OPERATIONAL_ACCEPTANCE: PENDING

PROVIDER_OPERATIONAL_CONFIGURATION: PENDING
FINANCIAL_AND_QUOTA_APPROVALS: PENDING
INDEPENDENT_OPERATIONAL_EXECUTION_AUTHORITY: PENDING

EXECUTION_AUTHORIZED: NO

CHANGED_FILE_INVENTORY:
README.md
docs/operations/phase_19_vm.md
docs/operations/phase_19_identity_bootstrap.md
docs/operations/phase_19_runtime_enrollment_preparation.md
docs/codex/prompts/phase_19b_runtime_enrollment_owner_bound_configuration_preparation.md
docs/codex/reports/phase_19b_runtime_enrollment_owner_bound_configuration_preparation.md

GIT_STAGED: NO
GIT_COMMITTED: NO
GIT_PUSHED: NO

PHASE19A_STATUS: COMPLETE
PHASE19B_STATUS: ACTIVE
PHASE19C_STATUS: NOT_STARTED

GATE_A_OPERATIONAL_CLOSURE: BLOCKED
```

Next handoff is only the separately authorized protected local review and fragment preparation
in runbook A–C, followed by sanitized operator evidence consolidation. No current authorization
to execute that session, approve a source, complete a manifest, initialize production state,
activate Azure or call a model is inferred. Stop at this offline preparation checkpoint.

Final Git inventory, with HEAD unchanged and no staging/commit/push:

```text
$ git status --short --branch
## master...origin/master
 M README.md
 M docs/operations/phase_19_identity_bootstrap.md
 M docs/operations/phase_19_vm.md
?? docs/codex/prompts/phase_19b_runtime_enrollment_owner_bound_configuration_preparation.md
?? docs/codex/reports/phase_19b_runtime_enrollment_owner_bound_configuration_preparation.md
?? docs/operations/phase_19_runtime_enrollment_preparation.md

$ git diff --stat
 README.md                                      | 16 +++++++++++++++-
 docs/operations/phase_19_identity_bootstrap.md |  6 ++++++
 docs/operations/phase_19_vm.md                 |  9 ++++++++-
 3 files changed, 29 insertions(+), 2 deletions(-)

$ git diff --cached --name-only
(empty)

$ git diff --check
(no diagnostics; exit 0)
```

Ordinary tracked statistics exclude the three untracked new documents. Section 14 is the
complete six-file inventory. Historical documents, production/test/configuration files and
all operational artifacts remain unchanged; no Git history or remote state was modified.
