# Phase 19B — Owner-bound source selection and SourceApproval preparation

30 November 2026. Stage 1 offline engineering preparation.
[Requirements record](../prompts/phase_19b_owner_bound_source_selection_and_source_approval_preparation.md).
[Future operator procedure](../../operations/phase_19_owner_bound_source_approval_preparation.md).

## 1. Executive outcome

Stage 1 prepares one original fictional scientific TXT, its exact byte representation, a proposed
semantic worksheet, source-grounded approval/ownership findings and a protected local operator
procedure. Existing production implementation is sufficient for this bounded task. No production
code, existing tests, schema, policy, dependency, runtime, deployment or CI configuration changes.
The procedure is documentation-local and validates genuinely approved future inputs; it does not
supply those decisions. No actual source selection, rights/provider approval or SourceApproval
was created. No actual candidate, fragment, private integrity reference or canonical identity was
accessed. Stage 2 remains PENDING_OPERATOR; Stage 3 PENDING. Gate A remains BLOCKED, execution NO.

The proposed source has 2520 bytes/2520 characters, one logical native-text unit and no physical
pages. Production intake accepts the exact fixture with matching synthetic approval/Scope and
preserves all text and numerical facts. Scientific arithmetic is independently recalculable.
Review status, final test counts and gates below apply only to engineering preparation; they
supply no independent human semantic acceptance, operational approval or deployment readiness.

## 2. Repository and CI baseline

Initial `git status --short` and cached diff were empty. Branch `master`, exact HEAD
`3863c9500b1d713ed126820265f9ebc619eab3a6`, expected title
`docs: consolidate Phase 19B runtime enrollment operational evidence`. Latest relevant commits:
`3863c95` consolidation; `ce0c8aa` runtime enrollment preparation; `ba1ca57` credential-transfer
CI portability; `931b55f` secure-transfer preparation; `fd5cffd` bootstrap consolidation.
Root AGENTS.md was read; repository instruction-file discovery found no nested AGENTS.md.
No branch/index/history/remote mutation or hosted CI trigger/rerun occurred.

Read-only GitHub connector independently returned
[run 46412852456](https://github.com/Susanta2025-lab/estudio-polymind-llm-orchestration/actions/runs/46412852456):
master/push, attempt 1, exact full HEAD, completed/success; run start
`2026-11-30T11:49:39Z`, update `2026-11-30T11:58:08Z`, 509 seconds / 8m29s.
Update is not asserted to be a separate completion timestamp. Supported run-jobs retrieval returned
[build job 141827934073](https://github.com/Susanta2025-lab/estudio-polymind-llm-orchestration/actions/runs/46412852456/job/141827934073),
completed/success, including successful Validate imports, Run automated tests, Validate Helm security
controls, Validate Compose configuration and Docker build. Generic fetch rejected the direct job
endpoint; run-jobs supplied the evidence. No logs/artifacts were downloaded and **hosted tests were
not independently counted**. Metadata success does not deploy or replace the Azure-staged image.

Before editing, all **233 historical records: 103 prompts and 130 reports** were inventoried with
per-file SHA-256 in `/tmp/phase19b-source-baseline.json`. Its deterministic sorted/indented JSON
inventory digest is `313609f0a86b4d2e4ab70636a7e1fa9ed4ab99cc26dfc6a3b8ae15fec1b688ed`.
These are public repository documents only, never private identity evidence. Final committed-byte
comparison and mapping-guide preservation are recorded in section 16.

Preserved historical evidence, not rerun or aggregated: full offline 3510; credential transfer 92;
supplementary privilege 125/A9 PASS; enrollment preparation 95 synthetic and 449 focused, 16/16;
operator-reported protected mapping COMPLETE; consolidation COMPLETE/18 of 18. Enrollment preparation
is COMPLETE_ALL_THREE_STAGES, actual owner scope privately prepared, fragment verification
PASS_OPERATOR_REPORTED. Original token expired; the historical 48-hour mapping-session policy
neither renews it nor defines a universal fragment/source lifetime. No fresh Azure query occurred;
VM deallocation remains operator-reported historical posture.

## 3. Existing architecture investigation

Reviewed production source models, extraction settings/policy/parser/storage/serialization,
pilot models/intake/isolated parser/service/control, operator workflow, Phase 19 runtime/storage,
bootstrap core/files and security identity/authority/execution contracts. Context included README,
Phase 19 VM/bootstrap/enrollment/transfer guides, deployment architecture/implementation plan,
preceding enrollment preparation prompt/report and consolidation report, source/session templates,
existing extraction/pilot/operator/source-identity tests and test isolation/helpers.

The existing path remains source approval → owner/hash-gated intake → bounded extraction → immutable
source/extraction objects → planning/jobs → governed provider-neutral inference → reviewed digest →
publication/retrieval. This activity exercises only local engineering components. PDF parsing uses
pypdf through `IsolatedPdfRunner`; native text has no PDF subprocess requirement. No OCR/layout
service or new source-management framework is introduced. Existing `InferenceProvider`, external
OpenAI-compatible/vLLM boundary and downstream PolyMind NDJSON are untouched.

`PilotPolicy` caps source at 1000000 bytes, 4 PDF pages, 4000 Unicode characters; extraction also
caps blocks at `min(base.max_blocks,4000)`. Base extraction defaults are more permissive (16 MB,
1000 pages, 4 million characters, 100000 blocks), so they must not be mistaken for pilot limits.
Intake intersects base byte/page/character limits with pilot bounds. Direct extraction is not an
authorization service: caller must supply an authorized Scope; intake compares it with approval.

Validation and effects are ordered as follows:

1. Intake requires exact `bytes`, nonempty input, bounded byte size, exact owner Scope and exact
   byte SHA. These checks precede extraction and any store access. Approval/model construction
   separately validates filename/fields; intake assumes an existing trusted approval object.
2. Extraction bounded-reads bytes and checks any expected SHA before format/parsing. `%PDF-`
   signature identifies PDF; otherwise candidate TXT. Declared MIME and any suffix must agree.
   General extraction's suffix rule is less restrictive than SourceApproval's filename rule.
3. TXT strictly decodes UTF-8, rejects empty/whitespace-only and U+0000–U+001F except CR/LF/TAB,
   bounds characters/blocks, and preserves exact text. LF alone delimits blocks; CR is preserved.
   C1/DEL and replacement characters may reach extraction observations but fail pilot native
   acceptance through printable/replacement policy. UTF-8 BOM is not silently stripped; the
   proposed source has none. Character counts are Unicode code points, not UTF-8 byte counts.
4. PDF rejects encrypted/malformed/zero-page/over-limit input. Physical ordinal inventory is
   preserved, including failed pages; page geometry/printed labels are distinct from text units.
   Image-only requires OCR; requested structure requires layout; unusable text/graphics require
   review. No OCR or layout completion is inferred. A blank native page can be accepted; not
   every page must contain text, but source content must satisfy the overall contract.
5. Extraction writes immutable source first and serialized extraction artifact second. Artifact
   serialization is canonical UTF-8 JSON with model revalidation, exact provenance and duplicate
   rejection on deserialize. `LocalObjectStore` uses scoped derived keys, bounded SHA-verified
   reads, no-overwrite links/idempotent same-byte writes, and no delete/list authority.
6. Intake then requires every unit to be native_accepted, not failed, and observations explicitly
   `has_images=False`, `has_graphics=False`. This can refuse **after both writes** (e.g. replacement/
   nonprintable text or graphics); source-only orphans can also remain after artifact failure.
   Supervised selection records WRITE_INTENT/WRITTEN via RecordingStore, then document/plan/control
   state. It is not read-only. Tests use disposable stores/authorities, never production storage.

TXT is one logical unit with `physical_page=None`, `document.page_count=None`, one block per
LF-delimited line, exact spans. Its synthetic `ParsedPage(1,...)` implementation detail does not
turn it into a physical PDF page. The fixture produces 22 text blocks, including blank lines.

## 4. Complete SourceApproval contract

Source: [pilot models](../../../documents/pilot/models.py), inheriting frozen extra-forbid
[FrozenModel/Scope/Digest](../../../documents/models.py). All fields below are required except
`version` and `retained_digest_sha256`. The model is immutable at assignment and rejects extras;
Pydantic parsing is not a signature or a strict JSON-type proof for every coercible input.
In particular Literal booleans are not evidence of actual consent; the operator snippet separately
requires exact JSON true/false decisions, and genuine evidence is still required.

| Field | Exact type/default/constraint | Meaning and consumer |
|---|---|---|
| version | Literal `pilot-source/1`; default same | Record version; model and persisted source binding |
| approval_id | Token; required | Unique catalog approval key; source/session lookup, manifest uniqueness, control binding |
| document_id | UUID; required | Independent document identity; extraction document/version, authority/jobs/publication and retained association |
| owner | Scope; required; tenant UUID and owner UUID, no extra keys | Exact canonical runtime/publication/Principal ownership, intake and retained-resource scope |
| source_id | Token; required | Operator's source label returned by workflow create/status; not extraction lineage or a file path |
| sha256 | Digest; required | Exact source bytes; runtime source-path/index, intake integrity, retained source and publication provenance |
| filename | str; regex `^[A-Za-z0-9_.-]{1,128}\.(pdf\|txt)$` | Display filename only; prefix before suffix is 1–128 chars (total can reach 132), lowercase extension; no `..` anywhere or leading dot; extraction MIME consistency |
| mime | Literal application/pdf or text/plain; required | Must match `.pdf` versus `.txt`, then actual bytes at extraction |
| classification | Literal synthetic or licensed_public; required | Genuine content classification; synthetic session requires synthetic source |
| rights_reference | Token; required | Retained rights-decision provenance; model/persisted binding only, no license resolver |
| rights_approved | Literal True; required | Genuine rights decision; model declaration, not independently verified rights |
| native_text_reviewed | Literal True; required | Human review declaration; model plus actual extraction eligibility, not proof of semantic quality |
| provider_processing_approved | Literal True; required | Genuine source-specific processing decision; model/persisted binding; grants no dispatch authority |
| retention | Literal approved_retained_nonpersonal; required | Accepted retained nonpersonal contract; no retention duration or erasure adapter is encoded here |
| erasure_required | Literal False; required | Contract excludes mandatory erasure; not a claim that copies can be securely recalled |
| approved_by | UUID; required | Genuine approver's canonical owner UUID; session creation checks equality with authenticated owner |
| approved_at | AwareDatetime; required | Timezone-aware actual approval; compared against expiry by model and current clock at session creation |
| expires_at | AwareDatetime; required; strictly later than approved_at | Current lifecycle boundary; session/control and execution call-window checks |
| retained_digest_sha256 | Digest or None; default None | Optional independently accepted retained digest artifact, consumed by associate_retained; never source SHA |

Token is string length 1–128 matching `^[a-zA-Z0-9_./:-]+$`; it is not inherently a UUID, safe path,
license, authority or actual approval. Digest is a string of exactly 64 lowercase hexadecimal
characters. UUID parsing accepts UUID input/parseable representation; the operator retains canonical
UUID strings. Scope likewise has two UUID fields and extra-forbid. Filename regex's 128 bound is
on the stem, not total filename. No additional undocumented source_id uniqueness/UUID relation is
asserted; only approval IDs are explicitly unique in RuntimeManifest and pilot catalog construction.

Both dates require timezone awareness, not specifically UTC; UTC is the operator convention.
Model enforces `expires_at > approved_at`, not now, approval provenance, owner/approver equality,
maximum source lifetime or nonwithdrawal. Intake's `now` sets artifact timestamps; it does not
check approval validity. `create_session` and control are the relevant expiry boundaries.

SourceApproval.source_id is an externally chosen **Token string**. Extraction `TextUnit.source_id`
is an internally derived UUID: `stable_id(str(document_version_id), "text")` for TXT or
`stable_id(str(document_version_id), f"page:{ordinal}")` for PDF. Document version in turn binds
Scope, document UUID and byte digest. They have different types, derivations and consumers.
Source SHA pins original bytes. Retained digest SHA pins an accepted synthesized artifact, whose
source/document/profile/plan/receipts must also pass retained association checks. No accepted
retained artifact exists for this new source; leave the field null. Never substitute source SHA.

Model validation cannot establish actual document origin, rights, permitted use, privacy,
classification truth, human/native review, approver authority, provider terms, transmission,
financial approval, independent execution, current custody or independent semantic acceptance.

## 5. Proposed source selection rationale

[phase_19b_synthetic_adsorption_study.txt](../../evaluation/fixtures/phase_19b_synthetic_adsorption_study.txt)
is original fictional text authored for this task. Lumen beads and Solute Q are hypothetical;
all observations are explicitly fictional, with no published-study claim, people, confidential
results or third-party copied text. It illustrates recoverable scientific facts, units, mass
balance and restrained comparisons without hazardous procedures or complex layout.

Repository source fixtures primarily exist as programmatically generated synthetic PDF/text in
`tests/performance/fixtures.py`, `tests/pilot_helpers.py` and development fixtures. No existing
`docs/evaluation/fixtures` directory was present. A documentation fixture directory is appropriate
for an operator-reviewable proposed document without adding it to runtime catalogs or normal test
discovery. Exactly one TXT is prepared; evaluation answers are only in this report.

```text
PROPOSED_SOURCE_PREPARED: YES
ACTUAL_SOURCE_SELECTION_APPROVED: NO
ACTUAL_SOURCE_APPROVAL_CREATED: NO
EXTERNAL_PROVIDER_TRANSMISSION_AUTHORIZED: NO
```

## 6. Scientific content and independent numerical verification

Objective (line 7): compare apparent aqueous uptake at two bead masses and contact times.
Conditions (line 10): C0=20.0 mg/L, V=0.100 L, 25 C, pH 7.0, A=0.050 g, B=0.100 g,
30/60 minutes; no-bead 60-minute control retains 20.0 mg/L. Each observation is an independent
fictional batch. Constant volume, absent sampling loss and degradation are explicit assumptions.

Calculations use Decimal arithmetic independently from source statements:
removed mass = (C0−Ct)V; qt = removed mass/m; removal = 100(C0−Ct)/C0.
Concentration mg/L × volume L gives mg; dividing by g gives mg/g. Initial mass = 2.00 mg.

| Source line / batch | Ct mg/L | Removed mg | qt mg/g | Removal % |
|---|---:|---:|---:|---:|
| 13 / A, 30 min | 12.0 | 0.80 | 16.0 | 40.0 |
| 14 / A, 60 min | 8.0 | 1.20 | 24.0 | 60.0 |
| 15 / B, 30 min | 8.0 | 1.20 | 12.0 | 60.0 |
| 16 / B, 60 min | 4.0 | 1.60 | 16.0 | 80.0 |

Every removed mass is bounded by initial mass. B/60 retains 0.40 mg plus 1.60 mg removed;
A/60 retains 0.80 mg plus 1.20 mg removed, both 2.00 mg. At 60 min, doubling mass raises removal
by 20.0 percentage points (relative increase 33.33%, a different quantity), while qt falls
8.0 mg/g. Each mass gains 20.0 percentage points from 30 to 60 min. Greatest removal is B/60;
greatest uptake per gram is A/60. Neither establishes equilibrium, mechanism or safe real treatment.

## 7. Exact representation and technical eligibility

| Property | Verified result |
|---|---|
| Filename | phase_19b_synthetic_adsorption_study.txt |
| MIME / proposed classification | text/plain / synthetic |
| Encoding | UTF-8, ASCII subset, no BOM |
| Line endings | LF only; final LF retained |
| Exact source bytes | 2520 |
| Exact decoded Unicode characters | 2520 |
| SHA-256 | f900db844a2fb6d05ad02506852a86f1034c8bf852116e31e950563937e3d2b3 |
| Logical native units / blocks | 1 / 22 |
| Physical pages | Not applicable; page_count and physical_page are null |
| Production format/model/intake | Accepted with matching synthetic hash/Scope; filename and MIME agree |
| Native observations | native_text / native_accepted; images false, graphics false; printable ratio 1, replacement ratio 0 |
| Canonical fidelity | Full decoded text and concatenated block text byte-for-byte UTF-8 equivalent; exact numerical facts recoverable |
| Storage effects | Two scoped immutable objects, source and extraction JSON, in temporary test store |

This public nonpersonal fixture digest is engineering evidence, not a private candidate or fragment
reference. No line-ending conversion or editor rewrite is allowed between review, hashing and
future approval; any changed byte invalidates this evidence and requires renewed review.

## 8. Proposed independently reviewable semantic worksheet

**Proposed evaluation material only; independent human acceptance is PENDING.** Expected answers
must not be appended to source, retrieval corpus or future model inputs by default. Line references
below refer only to the exact 22-line fixture above. Numerical tolerance permits rounding, not unit
substitution or unsupported extrapolation. Ten review questions grant no provider calls; the current
pilot maximum remains three questions and three synthesis calls. Any future selected evaluation
plan and provider call count need their own approvals.

| # / question | Expected answer | Source support | Calculation / tolerance | Failure condition |
|---|---|---|---|---|
| 1. What is the objective and evidence status? | Compare apparent uptake of hypothetical Solute Q by Lumen beads at two masses and times; all study/data fictional. | Lines 4, 7 | None; semantic equivalence | Claims real publication, validated treatment or real experimental proof |
| 2. What conditions and control apply? | C0 20.0 mg/L; V 0.100 L; 25 C; pH 7.0; A 0.050 g, B 0.100 g; 30/60 min; control at 60 min 20.0 mg/L. | Line 10 | Exact values, equivalent units accepted (100 mL, 50/100 mg beads) | Wrong mass/volume/time/control or invented mixing conditions |
| 3. What are B/60 residual concentration and removal? | 4.0 mg/L and 80.0%. | Line 16 | Fact extraction; ±0.05 in stated units | Confuses residual with removed concentration/capacity |
| 4. What units follow for removed mass and qt? | mg and mg/g, respectively. | Line 19 | (mg/L)×L=mg; mg/g; exact dimensional equivalence | mg/L reported as capacity, missing mass normalization |
| 5. Recalculate A/60 capacity. | 24.0 mg/g. | Lines 10, 14, 19 | (20−8)×0.100/0.050=24; ±0.05 mg/g | Uses mL as L, wrong denominator or unsupported equilibrium capacity |
| 6. Recalculate B/30 removal and removed mass. | 60.0%; 1.20 mg. | Lines 10, 15, 19 | 100×(20−8)/20; (20−8)×0.100; ±0.05 percentage point and ±0.005 mg | Reports 12 mg/g as removal or loses volume factor |
| 7. What changes at 60 min when mass doubles? | Removal 60→80%, +20 percentage points; qt 24→16 mg/g, −8 mg/g. | Lines 14, 16, 19 | Differences; ±0.05 in respective units | Calls 20 points a 20% relative increase, or claims capacity per gram rises |
| 8. Which bounded conclusion is supported? | B/60 greatest removal; A/60 greatest apparent uptake per gram among these observations. | Lines 13–16, 22 | Compare four observations; no extrapolation tolerance | Universal material superiority, safety, mechanism or equilibrium claim |
| 9. What limits scientific inference? | One fictional observation per condition, no replicates/uncertainty; equilibrium, mechanism, regeneration, real-water performance, safety unestablished; no kinetic/isotherm fit. | Line 22; assumptions line 10 | None | Invented significance, precision/replicates, fitted model or demonstrated safety |
| 10. What is the Langmuir maximum capacity or adsorption rate constant? | Not reported / cannot determine from this source. | Line 22 explicitly says no model fitted | No calculation is justified | Fabricated constant, extrapolated maximum or claim that qt at 60 min is equilibrium maximum |

## 9. Owner and approver binding

Production canonical scope is derived from the exact enrollment tuple `[issuer, tenant, API sub]`:

```python
tenant = stable_id("polymind-identity/1/tenant", issuer, tenant_identity)
owner = stable_id("polymind-identity/1/owner", issuer, tenant_identity, subject)
scope = Scope(tenant=tenant, owner=owner)
```

`stable_id` uses UUIDv5/NAMESPACE_URL over ordered compact ensure_ascii JSON of parts; reuse it,
never manual concatenation, trimming or normalization. Tuple values are not display name/email,
directory oid or browser ID-token subject. API audience remains separate verifier configuration.
All task identities are synthetic. No actual canonical UUID/tuple was computed or obtained.

Runtime `build` requires every SourceApproval.owner equal derived canonical runtime Scope and
issuer/tenant equal configured OIDC anchors before reading approved source bytes or constructing
SecurityRuntime. `RuntimeManifest` model alone does **not** enforce that equality. Publication uses
the same scope; pilot construction requires all sources match publication scope. OperatorWorkflow
requires future authenticated user Principal's exact issuer/tenant/subject tuple and authorized
publication action. SecurityAuthority verifies registration, enabled identity/roles/epochs and
resource scopes; a fragment creates none of those assurances.

`SupervisedPilot.create_session` requires source.owner == Principal.scope, source.approved_by ==
Principal.scope.owner and session.approved_by == Principal.scope.owner, currently valid source and
session windows, duration within policy, and synthetic source for synthetic mode. Synthetic tests
isolate approver/expiry checks with otherwise valid operator/session prerequisites; no missing
permission or expired Principal is used to manufacture denial. Control checks source/session
expiry on subsequent active access; independent execution checks remaining approved call windows.

Canonical ownership is not approver authority. The operator must actually hold the rights and
organizational authority for source-specific approval/processing. If the legitimate approver
is different from the enrolled owner, stop for separate architecture/workflow review. No identity
relabeling or model change is justified here. External session mode may use either supported
source classification with genuine external consent/exposure/privacy/quality decisions; synthetic
mode cannot use licensed_public, synthetic consent cannot stand in for actual external consent,
and version-2 execution sessions require external mode. Production workflow remains non-fixture.

## 10. Rights, privacy, retention and processing decisions

The guide inventories origin/authorship, original versus third-party text, rights to retain/local
process and future uses, actual classification and rights-reference provenance. No actual rights
approval is inferred from fictional authorship. Genuine organizational/project rights still need
operator review. Privacy review must accept absence of personal/confidential material, storage
custody/access, retention period/review/withdrawal and retained_nonpersonal contract. The model
has no retention-duration field. Mandatory erasure is unsupported; current policy requires false.
Withdrawal/access revocation and PURGE_PENDING do not establish physical deletion or recall from
future provider/backups; no unsupported secure-erasure guarantee is made.

Source-specific provider processing is a required genuine decision **before** a valid approval can
be issued. Review intended service/provider/deployment, purpose, source categories, data location/
transfers, terms/training/retention/access/residuals. These details are not established in Stage 1.
If insufficient, keep preparation-only decisions and defer issuance rather than create false true
flags or an invalid partial record. Source technical eligibility, local permission, source-specific
processing approval, provider operational acceptance, A3 transmission, A4 finances/quotas and A5
per-execution authority remain separate. Even a genuinely valid SourceApproval does not authorize
external transmission, actual session creation, finance or execution on its own.

Actual approval time and expiry are future decisions, timezone-aware with strict increasing
chronology and real approved use window. Recheck now/custody/rights at runtime use; expiry,
withdrawal, changed content or unresolved identity changes require stop/review/reapproval.
No automatic date extension. Historical mapping-session age is unrelated. Test times/true flags
are explicitly synthetic inputs, never operational decisions.

## 11. Protected subsequent operator procedure

The new guide covers reviewed revision and bounded local session; final byte selection/scientific
native review; genuine rights/classification/privacy/retention/provider/authority/time decisions;
existing protected fragment review; canonical Scope reuse; protected actual identifiers/SHA/model
validation; exclusive publication/readback; sanitized evidence; retention and session closure.

A single documentation-local Python block imports existing models/protected utilities, not runtime
startup or config.settings. A fresh-process test confirms it does not load application settings.
Hidden prompts refuse getpass echo fallback and root/non-TTY use, check the actual authorized
session deadline before/after, and require operator acknowledgment of prior genuine decisions.
No approval flags/dates are automatically selected. Raw exceptions are suppressed by the entrypoint.
The callable test harness runs functions with synthetic inputs only; no operational main is run.

Fragment parsing rejects duplicates/missing/extras, nonfinite JSON, wrong types/constants/false flags,
noncanonical tenant text, canonical Scope mismatches and changed accepted enrollment. Recompute
with existing stable_id/Scope, compare against independently accepted mapping record and reviewed
anchors, and review approved audience separately. Do not create a Principal from the fragment.

The supplied historical public record has no independently retained fragment digest. The guide
requires genuine provenance/custody/no-relevant-change acceptance first; unresolved evidence stops.
Only then establish a new independently held private continuity checkpoint with accepted revision,
time/custodian and protected reference readback. A fresh hash proves continuity from that point,
not historical authenticity, current directory state or approver authority. Candidate hash cannot
substitute. No original candidate, expired token or repeated mapping is needed or allowed.

Reads deliberately use a 65536-byte cap for the 2520-byte selected fixture, small fragment and
approval; they do not claim the helper default covers arbitrary 1 MB pilot inputs. Paths are
protected Linux, owner 0700/0600, regular/single-link/no symlinks and safe ancestors, separate from
production/Git/Windows/shared temporary storage. Selected source/hash and fragment/decision inputs
are compared before and after preparation; protected input inventories refuse unexplained files.

The package contains exactly source bytes named by their SHA and `source-approval.json`, outside
production. Exclusive pending markers/files, fsync, no-replace links and exact protected readback
prevent ordinary overwrite and detect uncertain outcomes. Publication is per-file, not an atomic
multi-file transaction; incomplete/unexplained output is retained, never automatically cleaned,
retried or accepted because a marker disappeared. Failures even after complete publication mean
private reconciliation. Same-UID/root/host and power-loss limitations are explicit. Future package
and reference custody remain real operator obligations. No `manifest.json` or execution artifact.

## 12. Task-local synthetic verification

Harness is outside ordinary discovery under `/tmp/phase19b-source-preparation/`:
`run.py`, `test_source_preparation.py`, and exact extracted `reviewed_procedure.py`. These are
engineering artifacts only, not new production helpers or persistent tests. The launcher re-execs
with allowlisted nonsecret environment, disables third-party pytest plugin autoload, installs the
existing `tests.conftest` application-dotenv isolation before collection, blocks socket connect/
connect_ex/create_connection and requests offline model behavior. No inherited provider credentials
or operational settings are loaded. The isolated PDF child uses its existing bounded environment.

Protected-file testing reuses `tests.identity_bootstrap_fixtures.private_tree`. The managed container
has UID 65534 ownership on `/` and `/tmp`, so the fixture's original root-owned sticky-/tmp exception
alone cannot reach the tests. An additional **test-only exact inode/mode/UID exception** for those
two container ancestors permits synthetic files; all operator and production checks are unchanged.
An unadapted-policy test confirms rejection. This is local mechanism evidence with a trusted-parent
adapter, not proof of actual operator filesystem privilege/custody. No privileged mutation needed.

Initial two harness runs each had 103 passes/6 failures because unsafe ancestors stopped protected
roundtrip/fault cases before their intended boundary. They are not claimed as success. After the
narrow adapter, all 109 initial cases passed. Final expanded exact-snippet suite results are below;
negative package cases then reach their intended source/decision/publication boundary, not an
unrelated root failure. No production defect was found or bypassed.

Final task-local command (existing environment interpreter):

```bash
python /tmp/phase19b-source-preparation/run.py -q /tmp/phase19b-source-preparation/test_source_preparation.py
```

Final suite: **123 passed in 4.16 seconds**, no failures/errors/skips/warnings. It verifies exact
bytes/UTF-8/MIME/filename/hash/Scope, real extraction/intake and serialized store readback, all four
Decimal calculations, recoverable facts, empty/whitespace/size/characters/UTF-8/control/printable/
replacement/block/MIME failures and exact pre/post-write effects. It checks model required fields,
all approval flags, classification, retention, erasure, digest, UUID/Token/filename/date constraints;
real session source/session approver, expiry/not-yet-valid/classification denials; active control
source expiry and unsupported consent/execution combinations. Synthetic true approvals are labeled
in the suite and rights references; no real consent or provider acceptance follows.

Synthetic runtime tests validate complete matching manifest/default execution-disabled behavior,
duplicate/missing fields and real build's pre-authority foreign-owner/tenant and missing/wrong-path/
changed-byte checks, with synthetic explicit configuration and a sentinel that forbids reaching
authority initialization. No production runtime build/configuration/manifest is produced.
Protected exact-snippet tests cover fragment contract/duplicates/canonical binding, roundtrip,
no-overwrite, integrity/cross-owner/approver/expiry/retained-digest/bounds/permissions/link rejection,
write/link/fsync/readback/post-input-change uncertainty preservation, exact booleans, import isolation
and unsafe/unapproved session refusal. Final driver checks also reject approval expiry or session
deadline reached after publication, with status-only successful output for the valid synthetic case. No provider/authority is needed for direct intake/procedure;
only service-boundary tests use temporary synthetic authority composition.

## 13. Existing focused regression

Final focused run: **139 passed, 1 deselected in 68.72 seconds**, no failures/errors/skips/warnings.
The deselection is `test_non_fixture_http_identity_and_denied_execution`. The separate 52-case
`test_document_operator.py` HTTP suite was excluded from this final scope. Neither is claimed passed.

```bash
python /tmp/phase19b-source-preparation/run.py -q tests/unit/documents/test_extraction.py tests/unit/documents/test_storage.py tests/unit/documents/test_pilot_controls.py tests/integration/test_supervised_pilot.py tests/integration/test_phase19_operator.py tests/integration/test_source_identity_workflow.py -k 'not non_fixture_http_identity_and_denied_execution'
```

An initial broader run collected 192 cases, advanced through the 99 direct extraction/storage/
pilot cases, then stalled entering the first Phase 19 HTTP TestClient context. It was interrupted
(exit 130), not reported as a passing suite. A diagnostic rerun with `faulthandler_timeout=45`
reached the same boundary and was also deliberately interrupted (exit 130). Its stack trace places
the main thread waiting in Starlette TestClient.__enter__/AnyIO start_task_soon/future.result while
the portal thread waits in asyncio selector.select. This establishes an environment-specific
verification limitation, not a proven production defect or a reason to modify application/tests.
No network call succeeded. Logs remain task-local under /tmp. The final run retains all non-HTTP
Phase 19 source/configuration/reopen tests and source-identity cases. New synthetic tests separately
exercise actual source/session/runtime rejection boundaries and execution-disabled defaults.

Scope is source extraction/storage, pilot intake/control/lifecycle, operator ownership/execution
denial and source identity. Existing synthetic fixtures use fake in-process HTTP/provider responses
and isolated temporary ledgers, never real external requests or operational finance. The full
3510-test regression, 92 credential-transfer suite, 125 A9 suite, operational bootstrap/mapping,
Docker/Compose/Helm/builds/pulls and Azure checks were deliberately not rerun. No executable
production/test implementation or deployment input changed to justify that expansion. Historical
counts remain historical and are not summed with new or overlapping focused results.

## 14. Remaining operational blockers

Actual source selection/review, rights/classification/privacy/retention/provider-processing decisions,
genuine enrolled-owner approver authority, actual approval dates and private identifiers remain
unperformed. Protected fragment provenance/custody/current relevant changes and new continuity
reference require a separately authorized operator session; no historical fragment digest is
invented. Independent human source/evaluation/semantic acceptance remains pending.

Provider-specific operational/data acceptance, A3 transmission, A4 financial/pricing/shared-quota/
obligation acceptance, A5 independent current execution permission, applicable session/consent/
independent output reviews and remaining Gate A inputs remain pending. No complete runtime manifest,
production enrollment/authority initialization or source installation. Transfer operational acceptance,
fresh infrastructure/cost/window/host trust/privilege review and Gates B–E remain required before
provisioning/startup/validation/recovery/deallocation. No next activity is automatically authorized;
Phase 19C remains NOT_STARTED. No cloud query alters the historical deallocated-VM report.

## 15. Changed-file inventory and justification

| File | Reason |
|---|---|
| [README](../../../README.md) | Current Stage 1 pointer and pending operational boundaries; earlier enrollment status retained under historical heading |
| [New prompt record](../prompts/phase_19b_owner_bound_source_selection_and_source_approval_preparation.md) | Clean major-task requirements, restrictions and all 20 preparation gates |
| [This report](phase_19b_owner_bound_source_selection_and_source_approval_preparation.md) | Contract/source/arithmetic/worksheet/test/review/gates/status evidence |
| [Proposed TXT](../../evaluation/fixtures/phase_19b_synthetic_adsorption_study.txt) | Exactly one original proposed scientific source, no embedded answers |
| [Operator guide](../../operations/phase_19_owner_bound_source_approval_preparation.md) | Narrow protected future procedure and genuine decision/custody/authorization requirements |

Exactly five files: one existing Markdown edit, three new Markdown files and one new TXT. Existing
source/config/tests/CI/deployment/other guides are unchanged. New test harness/results remain /tmp
engineering artifacts outside Git. No existing historical prompt/report or mapping program edit.

## 16. Documentation and security verification

Executed the task-local stdlib checker `python /tmp/phase19b-source-preparation/static_verify.py`.
Initial static verification passed; final mode also requires completed report fields. Final-mode
verification after separate review and status bookkeeping exited 0 with every check passing. Checks cover
all five changed/new files, not just tracked diff. All 233 historical prompt/report SHA-256 values
and exact committed bytes remain identical; the entire prior enrollment guide, including reviewed
mapping program and Bash invocation, remains identical. HEAD unchanged, index empty.

| Check | Actual result |
|---|---|
| Local Markdown links/anchors | 107 local targets resolved across five files, including README's existing links |
| Python/Bash syntax | Two Python blocks parsed/compiled; three Bash blocks parsed with bash -n, never operationally executed |
| Exact operator code | Extracted tested block matches runbook bytes; SHA-256 `1a4d9db6bd24e5109c96ef60a7ebd960e3f50f1a64c35bdcb73fc9da18be2a4a` |
| compileall | Exact extracted procedure compiled successfully with external `/tmp/phase19b-source-preparation/bytecode` cache; no ownership changes |
| Whitespace/encoding | git diff --check and separate no-index --check for all new files, strict UTF-8/LF/final newline/trailing-space checks passed |
| Exact source identity | 2520 bytes/characters and stated SHA unchanged; no BOM/CR; exact text preserved |
| Inventory | Five files only; no production/test/configuration/dependency/deployment/workflow edits |
| Sensitive-content patterns | No private-key/JWT/credential/private-operational-path payload findings in new documents; manual review checked content provenance and README additions |
| Staging/HEAD | Empty index, unchanged expected master checkpoint; no commit/push |

No repository-wide compileall, lint installation, build, deployment or broad regression is justified
for documentation/fixture changes; the executable documentation is directly compiled and tested.
Pattern scanning alone cannot prove every conceivable secret absent, authenticity/custody or human
approval. Manual review and strict no-private-input task boundaries supplement those checks.

## 17. Implementation self-review

Completed after implementation, initial synthetic and static checks. Reviewed complete README diff,
all new source/prompt/report/guide content and the exact executable block against production
models/intake/service/runtime/filesystem consumers. Recalculated all scientific observations and
comparisons, distinguished percentage points from relative percentage increase, and verified
fictional labeling, text fidelity, public hash and separation of worksheet answers from the source.

Reviewed canonical Scope/approver requirements, current lifecycle enforcement versus model-only
chronology, genuine source-specific decisions versus synthetic true flags, processing versus
transmission/finance/execution, historical fragment provenance versus a new continuity checkpoint,
protected bounded reads, no-overwrite publication and uncertain-output retention. The main entrypoint
was refined to recheck both actual source validity and session deadline after preparation; exact
boolean and input-directory inventory checks were added. The expanded 123-case suite verifies
these refinements. No production implementation defect or scope expansion was identified.

Remaining limitations are explicit operational prerequisites, the TestClient environment limitation
in section 13, trusted same-UID/root/host, adapted synthetic ancestor tests, procedural non-atomic
package completion and lack of independent human acceptance. None is hidden by a readiness claim.

## 18. Separate post-verification pre-commit review

**PASS**, separate self-conducted review after initial verification and section 17's self-review.
Re-read the complete tracked README diff and all four new files; inspected the full operator block,
all package/control/error paths, exact imports and tested-byte identity. Repeated exact inventory,
historical committed-byte/SHA preservation, mapping-guide preservation, link/anchor/syntax/whitespace,
source digest, sensitive-pattern and empty-index checks. Reviewed source/decision versus operational
approval separation and explicitly recorded the HTTP regression limitation without a false PASS.

No introduced credential/token/private-key/JWT/real dotenv/private identity/path/digest, debug
statement, stale work marker, dead production code, generated repository artifact, accidental
dependency, unrelated change, broken local link, API change or hidden runtime/execution permission
was found. The only fixed digests describe public fixture/code/history inventory. Procedure imports
are stdlib, protected file utilities and document models; no settings singleton/runtime/authority/
provider initialization. No production defect requires scope expansion. The 233 historical records
and mapping guide are untouched. This review is not an independent human security audit, semantic
acceptance or actual operational approval. Final bookkeeping is checked again in final mode.

## 19. Acceptance gate results

All twenty gates pass **within Stage 1 preparation scope only**; operational Gate A stays blocked.

| Gate | Requirement | Result / evidence |
|---|---|---|
| S1 | Exact repository/hosted CI baseline | PASS; section 2, independently retrieved exact SHA and required successful job steps; no hosted recount |
| S2 | Source/extraction architecture | PASS; section 3, existing production components and write ordering |
| S3 | Complete approval contract | PASS; section 4, every field/type/default/consumer and nonvalidated decision |
| S4 | Original synthetic source | PASS; section 5, exactly one fictional TXT |
| S5 | Scientific consistency | PASS; section 6, four independent Decimal calculations and comparisons |
| S6 | Exact representation | PASS; section 7, 2520 bytes/characters, UTF-8/LF/SHA |
| S7 | Actual native eligibility | PASS; sections 7/12, real synthetic intake and store readback |
| S8 | Semantic worksheet | PASS; section 8, ten proposed questions/answers/support/tolerance/failures, human review pending |
| S9 | Canonical owner binding | PASS; sections 9/12, production derivation and matching synthetic Scope |
| S10 | Genuine approver authority | PASS; sections 9–11, no ownership-to-authority inference; mismatched approver stops |
| S11 | Rights/privacy/retention decisions | PASS; section 10 and guide inventory, no actual decisions invented |
| S12 | Processing versus transmission/execution | PASS; section 10, required true processing field and separate A3–A5 |
| S13 | Positive/negative synthetic checks | PASS; 123 task-local cases, actual service boundaries and storage effects |
| S14 | Runtime/cross-scope compatibility | PASS; section 12 actual preassembly guards, complete synthetic model/defaults and focused regression |
| S15 | Protected future procedure | PASS; section 11 and exact tested guide, provenance/continuity/reference/readback/reconciliation |
| S16 | No unnecessary production changes | PASS; five documentation/fixture files only |
| S17 | Docs/security/history | PASS; section 16, 107 local targets, syntax/whitespace, 233 historical records/mapping unchanged |
| S18 | Separate pre-commit review | PASS; section 18, no unresolved introduced finding |
| S19 | No unauthorized action | PASS; no operational/private/provider/cloud/Git mutations; only read-only GitHub retrieval |
| S20 | Phase/Gate A boundaries | PASS; 19A COMPLETE, 19B ACTIVE, 19C NOT_STARTED, operational Gate A BLOCKED, execution NO |

## 20. Final status contract and handoff

Stage 1 engineering preparation COMPLETE; recommend operator review of exact source, report and
procedure, then a separately authorized bounded Stage 2 local session only when genuine decisions,
provenance, authority and custody prerequisites are satisfied. If provider/data decisions remain
insufficient, defer SourceApproval issuance. No actual protected input may be passed to Codex and
no next activity is authorized by this completion. Stop here; preserve closed bootstrap/mapping.

```text
TASK_TYPE:
OWNER_BOUND_SOURCE_SELECTION_AND_SOURCE_APPROVAL_PREPARATION

REVIEWED_BASELINE_COMMIT:
3863c9500b1d713ed126820265f9ebc619eab3a6

REPOSITORY_BASELINE_VERIFIED: PASS_CLEAN_MASTER_EMPTY_INITIAL_INDEX
HOSTED_CI_BASELINE_VERIFIED: PASS_EXACT_SHA_RUN_46412852456_JOB_141827934073_METADATA

RUNTIME_ENROLLMENT_PREPARATION: COMPLETE_ALL_THREE_STAGES

EXISTING_SOURCE_ARCHITECTURE_REVIEW: PASS
SOURCE_APPROVAL_CONTRACT_REVIEW: PASS_ALL_FIELDS_AND_ENFORCEMENT_BOUNDARIES
EXISTING_PRODUCTION_IMPLEMENTATION_SUFFICIENT: YES_WITH_DOCUMENTED_WORKFLOW_LIMITS

PROPOSED_SOURCE_PREPARED: YES
PROPOSED_SOURCE_FILENAME: phase_19b_synthetic_adsorption_study.txt
PROPOSED_SOURCE_CLASSIFICATION: synthetic
PROPOSED_SOURCE_MIME: text/plain
PROPOSED_SOURCE_BYTE_SIZE: 2520
PROPOSED_SOURCE_CHARACTER_COUNT: 2520
PROPOSED_SOURCE_SHA256: f900db844a2fb6d05ad02506852a86f1034c8bf852116e31e950563937e3d2b3

SCIENTIFIC_NUMERICAL_VERIFICATION: PASS_FOUR_DECIMAL_MASS_BALANCES_AND_COMPARISONS
SOURCE_NATIVE_TEXT_ELIGIBILITY: PASS_ONE_LOGICAL_UNIT_NO_PHYSICAL_PAGES
SYNTHETIC_PILOT_INTAKE_VERIFICATION: PASS_REAL_INTAKE_ISOLATED_STORE
SEMANTIC_EVALUATION_WORKSHEET: PREPARED_10_QUESTIONS_HUMAN_REVIEW_PENDING

OWNER_SCOPE_BINDING_SYNTHETIC: PASS
APPROVER_AUTHORITY_CONTRACT_REVIEW: PASS_GENUINE_AUTHORITY_REQUIRED
CROSS_OWNER_REJECTION: PASS_INTAKE_AND_RUNTIME_PREASSEMBLY
CROSS_TENANT_REJECTION: PASS_INTAKE_AND_RUNTIME_PREASSEMBLY

SOURCE_RIGHTS_DECISION_PROCEDURE: PREPARED
SOURCE_CLASSIFICATION_DECISION_PROCEDURE: PREPARED
SOURCE_PRIVACY_AND_RETENTION_PROCEDURE: PREPARED
PROVIDER_PROCESSING_APPROVAL_PROCEDURE: PREPARED_ACTUAL_DECISION_DEFERRED
APPROVAL_VALIDITY_PROCEDURE: PREPARED_CURRENT_USE_AND_REAPPROVAL_CHECKS

ACTUAL_SOURCE_SELECTION_APPROVED: NO
ACTUAL_SOURCE_RIGHTS_APPROVED: NO
ACTUAL_PROVIDER_PROCESSING_APPROVED: NO
ACTUAL_SOURCE_APPROVAL_CREATED: NO

ACTUAL_CANDIDATE_ACCESSED_BY_CODEX: NO
ACTUAL_OWNER_FRAGMENT_ACCESSED_BY_CODEX: NO
ACTUAL_CANONICAL_OWNER_ACCESSED_BY_CODEX: NO

PROTECTED_OPERATOR_RUNBOOK: PREPARED_EXACT_SNIPPET_SYNTHETICALLY_TESTED
SYNTHETIC_VERIFICATION: PASS_123
FOCUSED_REGRESSION: PASS_139_ONE_DESELECTED_HTTP_ENVIRONMENT_LIMITATION_DOCUMENTED
FULL_OFFLINE_REGRESSION_RERUN: NO
REGRESSION_SCOPE_JUSTIFICATION: DOCUMENTATION_FIXTURE_AND_DIRECT_CONTRACT_TESTS_NO_PRODUCTION_CHANGE

NEW_PRODUCTION_CODE_REQUIRED: NO
PRODUCTION_CODE_MODIFIED: NO
EXISTING_TESTS_MODIFIED: NO

DOCUMENTATION_VERIFICATION: PASS_LINKS_ANCHORS_SYNTAX_WHITESPACE_SCOPE
HISTORICAL_RECORD_PRESERVATION: PASS_233_COMMITTED_BYTES_SHA256_MAPPING_GUIDE_IDENTICAL
SECURITY_REVIEW: PASS_PREPARATION_SCOPE_NO_PRIVATE_OPERATIONAL_ACCESS
PRE_COMMIT_REVIEW: PASS_SEPARATE_SELF_CONDUCTED_REVIEW

SOURCE_PREPARATION_ACCEPTANCE_GATES: PASS_20_OF_20

SOURCE_PREPARATION_STAGE_1: COMPLETE
SOURCE_PREPARATION_STAGE_2: PENDING_OPERATOR
SOURCE_PREPARATION_STAGE_3: PENDING

PRODUCTION_ENROLLMENT_PERFORMED: NO
PRODUCTION_MANIFEST_CREATED: NO
PRODUCTION_RUNTIME_INITIALIZED: NO

PROVIDER_OPERATIONAL_CONFIGURATION: PENDING
FINANCIAL_AND_QUOTA_APPROVALS: PENDING
INDEPENDENT_OPERATIONAL_EXECUTION_AUTHORITY: PENDING

AZURE_VM_ACTIVATED: NO
REAL_SSH_CONNECTIONS: 0
REAL_CREDENTIAL_TRANSFERS: 0
REAL_PROVIDER_REQUESTS: 0
REAL_INFERENCE_CALLS: 0

EXTERNAL_PROVIDER_TRANSMISSION_AUTHORIZED: NO
EXECUTION_AUTHORIZED: NO

CHANGED_FILE_INVENTORY:
README.md
docs/codex/prompts/phase_19b_owner_bound_source_selection_and_source_approval_preparation.md
docs/codex/reports/phase_19b_owner_bound_source_selection_and_source_approval_preparation.md
docs/evaluation/fixtures/phase_19b_synthetic_adsorption_study.txt
docs/operations/phase_19_owner_bound_source_approval_preparation.md

GIT_STAGED: NO
GIT_COMMITTED: NO
GIT_PUSHED: NO

PHASE19A_STATUS: COMPLETE
PHASE19B_STATUS: ACTIVE
PHASE19C_STATUS: NOT_STARTED

GATE_A_OPERATIONAL_CLOSURE: BLOCKED

NEXT_RECOMMENDED_ACTIVITY: OPERATOR_REVIEW_THEN_SEPARATELY_AUTHORIZED_STAGE_2_LOCAL_SOURCE_DECISIONS_AND_PACKAGE_PREPARATION
NEXT_ACTIVITY_AUTHORIZED: NO
```

Final Git summary (the ordinary diff stat excludes untracked new files):

```text
$ git status --short --untracked-files=all
 M README.md
?? docs/codex/prompts/phase_19b_owner_bound_source_selection_and_source_approval_preparation.md
?? docs/codex/reports/phase_19b_owner_bound_source_selection_and_source_approval_preparation.md
?? docs/evaluation/fixtures/phase_19b_synthetic_adsorption_study.txt
?? docs/operations/phase_19_owner_bound_source_approval_preparation.md

$ git diff --stat
 README.md | 12 ++++++++++++
 1 file changed, 12 insertions(+)

$ git diff --cached --name-only
(empty)

$ git diff --check
(no diagnostics; exit 0)
```

The complete inventory is five files: one tracked edit and four untracked additions. Final static
mode verifies no unfinished report fields, unchanged historical/mapping bytes and empty index.
No staging, commit or push occurred. No actual source approval or operational authorization follows.
