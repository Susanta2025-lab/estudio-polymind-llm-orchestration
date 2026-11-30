# Phase 19B WP2 Stage 1 — protected configuration preparation

30 November 2026. [Requirements record](../prompts/phase_19b_wp2_stage_1_protected_configuration_preparation.md).
[Consolidated confidential operator handoff](../../operations/phase_19_protected_configuration_preparation.md).

## 1. Executive outcome

**WP2 Stage 1 is PARTIAL. Actual protected configuration is not complete.** The permitted
engineering preparation is implemented and tested, the exact public source has a production-
derived three-call managed plan under isolated synthetic identities, and nonsecret pinned
Compose inputs parse successfully. No actual SourceApproval, manifest, Settings, catalog,
allocation, public trust, revocation register, encrypted credential or descriptor has been
issued or accessed. Missing genuine decisions and protected inputs remain precise operator
boundaries, not configuration defaults that Codex can fill.

No material production implementation blocker was established. Existing serving code,
dependencies, authority schemas, provider boundary, deployment topology and security policies
remain unchanged. The new guide covers only previously unsupported integrated configuration
validation, fixed-set local publication, profile reconciliation and custodian handoff. Existing
source preparation and credential receiver implementations remain byte-identical.

Two details change the preparation proposal without changing production: managed stage input
is **24600**, so 100 overhead plus 100 safety stays inside the pilot's inclusive **24800** cap;
and the fixed evaluation overlay must not be used to express a reduced prospective budget.
It replaces the selected scope's base allowance with EUR 5. A separately accepted ordinary
QuotaPolicy without that overlay can express a narrower allocation.

The ordered handoff consolidates source issuance/enrollment continuity, applicable finance,
runtime approval, independent public trust/revocations, three artifact-specific custody lanes
and independent descriptor approval. No actual preparation authorization or resulting receipt
has been supplied during this task. Stage 2 has not started. Gate A remains BLOCKED.

## 2. Exact baseline and independent hosted evidence

Root AGENTS.md was read. Repository discovery found no nested AGENTS.md; explicit checks for
ancestor instructions found no additional file. Initial branch `master`, exact HEAD
`3dff0234f48cb50dc9c3d998f6bc8f811d7381d0`, clean tracked/untracked worktree and empty index.
The expected baseline exists locally and was not replaced. `git merge-base --is-ancestor`
returned 0 for each of the reviewed image revision `7bf82dc2da4a9f29561a5f493b690502c0090eb0`,
enrollment consolidation `3863c9500b1d713ed126820265f9ebc619eab3a6`, and source checkpoint
`b1f722f3c2da21ee0f9db531672eea2d8bea2805`. Local Python is **3.10.13**.

Read-only GitHub connector retrieval independently returned:

| Field | Verified value |
|---|---|
| [Run](https://github.com/Susanta2025-lab/estudio-polymind-llm-orchestration/actions/runs/46458178732) | 46458178732; Estudio PolyMind CI; attempt 1; push |
| Branch / SHA | master / 3dff0234f48cb50dc9c3d998f6bc8f811d7381d0 |
| Status / conclusion | completed / success |
| Run start / update | 2026-11-30T16:07:21Z / 2026-11-30T16:19:43Z |
| [Job](https://github.com/Susanta2025-lab/estudio-polymind-llm-orchestration/actions/runs/46458178732/job/141986798106) | 141986798106; build; same run, full SHA and master; completed / success |
| Job start / completion | 2026-11-30T16:07:26Z / 2026-11-30T16:19:42Z |
| Returned steps | setup, checkout, Python/dependencies, imports, automated tests, Helm security, Compose, Docker build and cleanup all success |

Generic fetch rejected the direct job endpoint; supported run-jobs retrieval then the raw
run `/jobs` subresource supplied matching job identity/SHA/branch. No hosted logs were downloaded
and no new test count is inferred from metadata. Run update is not relabeled completion.
This historical CI does not validate new actual configuration or deploy an image. No CI trigger,
Git fetch/staging/commit/push/branch/history/remote mutation occurred.

## 3. Historical integrity and architecture preservation

Before the first edit, **276 tracked documents** across prompts, reports, operations, security,
governance and evaluation were compared byte-for-byte with `git show HEAD:<path>`. Each SHA-256
was recorded in a sorted, indented JSON mapping plus LF. Inventory SHA-256:
`57f99f03d1bbfbb9b8105169672abf80e51f1270560640e187921c753daabd5f`.
The task-local nonsecret inventory is `/tmp/phase19-wp2-preintegrity.json`; the durable baseline
is the named committed tree and the reproducible path/hash algorithm, not a private artifact.
Final comparison preserves every one of those 276 files. README and all tracked files remain
unchanged. No historical operational file was opened, hashed, copied, reset or initialized.

| Committed artifact | Byte verification |
|---|---|
| Source guide | 26437 bytes; SHA-256 025d89bf7091eb31b3059a9bc796c493ff4277fe1d18887ae801ff2da4a2f03e |
| Credential receiver | 20217 bytes; SHA-256 e893cb6ac209aca7864d1c9ffab13c6c0f57617d75dee2d4bf21384df061ce97; exact requested value |
| Selected public source | 2520 bytes; SHA-256 f900db844a2fb6d05ad02506852a86f1034c8bf852116e31e950563937e3d2b3 |

Git comparison from the reviewed image source revision through HEAD has no changes in config,
the Phase 19 runtime/storage/CLI, llm/security/governance/documents/graph/rag/memory, Dockerfile
or the two requirements files. This supports reuse of the reviewed image as a candidate;
it is not a fresh remote image/model-filesystem check. No image was pulled, built or started.

## 4. Source-grounded contract inventory

The following are technical contracts inspected for this preparation, not new operational
approvals. Existing documentation's dated pending statements retain their historical scope;
the supplied WP1 decisions govern accepted operator evidence for this task.

| Sources / consumers | Preparation conclusion |
|---|---|
| README; Phase 19 VM, identity bootstrap, enrollment, source and secure transfer guides; deployment architecture/implementation plan | Reuse existing five-service VM architecture and separately gated lifecycle. Completed bootstrap/mapping/A9 are not repeated. |
| Comprehensive assessment; source preparation; enrollment and bootstrap operational consolidation; transfer and A9 reports and corresponding prompts | Existing engineering suffices for bounded preparation; private facts remain attributed and actual issuance remains separate. No filename for missing records was invented. |
| Entra v2, Phase 17G security/design/report, evaluation policy/reusable governance, operator approval and v11 preparation/execution evidence | Exact access-token identity, fixed evaluation overlay, Decimal accounting, historical consumption and separate web/CLI signature contracts. |
| config/settings.py, runtime_secrets.py, model_artifacts.py | Settings schema/default inventory, mounted credential, offline pinned CPU models. Importing the ordinary singleton can read dotenv; validation isolation is explicit. |
| deployment/phase19/runtime.py, storage.py, __main__.py; bootstrap core/files; configuration/Compose/Streamlit examples | Manifest permits defaults that do not alone prove startup acceptance. build constructs authorities. check takes runtime.lock and requires seven existing databases; neither is a pure pre-initialization validator. |
| security/identity.py, runtime.py, authority.py, execution.py, chat.py | Fixed Entra anchors/scope/role, canonical owner, normalized errors, public RSA trust, live read-only mount requirement, actions.sqlite permission consumption and separate prompt-streaming ChatPolicy. |
| governance/ledger.py, evaluation.py, execution.py, migration.py; llm/admission.py | Effective limits depend on select(scope), not base settings alone; money rejects floats; uncertainty survives periods. Constructors/migration routines are not operational read-only loaders. |
| llm/structured.py, provider_factory.py, openai_compatible.py, openai_streaming.py, bounded_http.py | Exact json_schema/output parameter/usage aliases, bounded transport, readiness GET behavior, no fallback needed. No production provider was constructed for actual configuration. |
| pilot models/service/intake/execution/scheduling; extraction/config/storage/serialization; digestion managed/models/planning/sizing/workflow/wire/validation | Source model vs genuine decisions, inclusive pilot caps, deterministic structure/chunk DAG, full-child sizing, G1/G2 and no retry. |
| operator workflow/actions/app; publication service/retrieval/analysis | One runner, durable intent/replay, deterministic publication/retrieval, per-answer review, grounded analysis, actual readiness behavior. |
| Existing deployment/lifecycle/bridge/operator/OIDC/TLS/v11/governance/pilot/transfer fixtures and tests | Offline scope selected explicitly; socket and root-ownership limits documented below. |

SourceApproval uses version pilot-source/1, Token approval/source/rights identifiers (1–128,
`[a-zA-Z0-9_./:-]+`), document UUID, owner Scope, lowercase SHA, approved filename, MIME/class,
true rights/native/provider decisions, retained nonpersonal retention, erasure false, canonical
owner approver, aware approval/expiry and nullable retained digest. Its model checks chronology,
not provenance/current validity/owner authority. Intake checks bytes/owner/hash but does not
check source expiry; session/control/execution boundaries check lifecycle. The retained fragment
is preparation-only, not a Principal, manifest, enrollment or permission.

Production OIDCSettings requires canonical tenant and scalar API client UUID, exact tenant
v2 issuer and JWKS, no custom role mapping/service role. Verification requires delegated
access_as_user and exactly PolyMind.L1Operator, mapping PUBLICATION_MANAGE while ordinary
owner authorization still applies. API access-token sub cannot be replaced with ID-token sub,
directory oid, email or display name. Actual private tuple comparison remains operator-only.

## 5. WP1 evidence consumed and authorization inventory

All decisions A–J are consumed as **OPERATOR_SUPPLIED / OPERATOR_ATTESTED**, not newly observed.
This includes exact source selection and processing/retention conditions; prior Foundry target
and 30 RPM/30000 TPM; historical finance/security/admission continuity; deliberately separate
Phase 19 domain; retained fragment and separate forward checkpoint; RSA public inspection,
12 complete historical markers and no-known-compromise/revocation attestation; existing PKI,
CRL/backup custody; historical VM/image/private network posture. No decision is reissued.

The accepted new forward checkpoint is not relabeled a historically retained digest. No
current identity, directory state, cloud power state, credential acceptance, budget balance or
revocation inventory was independently re-observed. The expired bootstrap token remains expired.
The operator-supplied November financial difference remains unresolved. Backup custody remains
operator-confirmed; independent downloaded-copy verification is not established.

| Action | Authorization now / actual result |
|---|---|
| Repository inspection, public CI GETs, synthetic offline planning/tests, public procedure/report | Authorized; performed |
| Nonsecret Compose candidate assembly and parse | Authorized; performed in task-local temporary custody only |
| Source issuance, actual fragment/reference reads, actual package publication | Requires bounded operator authorization/decisions; not performed |
| Actual runtime Settings/manifest, applicable catalog/allocation/key binding | Requires genuine accepted inputs and confidential operator assembly; not performed |
| Historical public trust/reference reads, Phase 19 trust/revocation publication | Requires execution/security custodian authorization and authoritative inventory decision; not performed |
| Each credential's authorized local handling and independently accepted descriptor | Separate artifact-specific producer/custodian/approver process; not performed |
| Remote installation, production authorities/services, authentication, signing or paid calls | Explicitly deferred/forbidden in WP2; none performed |

One non-sensitive asynchronous handoff question offered operator-only preparation authorization.
No protected input or actual-record result has been supplied. It does not merge independent
financial/credential/execution roles or request private values in chat.

## 6. WP2.1 — source issuance and protected packaging

Exact committed bytes are verified: strict UTF-8/ASCII, LF, 2520 bytes/characters. Existing
intake in an isolated synthetic Scope produces one native accepted unit, no PDF pages and
22 text blocks, including blank lines. Exact source data is preserved. No new source publisher
or competing SourceApproval implementation was created.

The handoff requires genuine rights/provenance reference, legitimate owner approver, actual
aware approval time, explicit expiry/use window and retention review arrangement before issuance.
Only its authorized operator may allocate actual source/document/approval IDs and use the exact
reviewed source guide. Fragment continuity comparison must use separately accepted checksum and
tuple, production stable_id derivation, exact canonical owner and before/after preservation.
No actual private fragment was opened. Package/source decision gates remain BLOCKED.

## 7. WP2.2 — execution-disabled runtime and explicit Settings

The guide supplies a pure additional acceptance helper plus fixed runtime/verification-set
publication functions. They are documentation-local, exercised with synthetic records; they
do not issue genuine decisions or change production validators. The helper requires all Settings
and RuntimeManifest fields explicitly, duplicate-rejecting JSON, the exact approved endpoint/
api-key/mounted credential/complete four-role map, stable paths, exact bootstrap OIDC defaults,
source/owner/approver/manifest agreement, accepted pricing/policy/key/admission references,
bound v11 planning, public RSA reference and accepted canonical revocation list. It rejects
the evaluation overlay for the proposed reduced-allocation lane.

Required startup contract is approvals [], execution_permissions false, execution authority
/run/secrets/execution-authority, Chat null, one genuine source, explicit managed/analysis/
planning. No actual manifest exists. Blank session approvals deliberately prevent creating an
authorized new pilot session; no temporary session/permission identity is substituted.

Explicit production fields include DEPLOYMENT_ENV production, oidc_jwt, disabled API docs,
governance enabled, openai_compatible and exact Foundry /openai/v1 base, all four roles mapped
to epolymind-gpt-54-mini, api-key header, /run/secrets/provider and no inline key. Paths are
/state/private/security.sqlite, governance.sqlite and admission.sqlite. Redis is redis:6379/0;
Chroma HTTP is chroma:8000, collection phase19. Offline models are /opt/polymind/models using
the existing pinned embedding and reranker inventory; no download or actual model loading.

Connection/generation/resource values are an explicit review proposal in the guide, not
operational acceptance: 5/60 transport timeouts, 3/0/0 readiness timeout/retries/backoff, empty
global generation overrides, bounded API/memory/vector/retrieval settings and explicitly
reviewed retained-memory TTL. Every other Settings field remains in the confidential review
inventory. No shell/dotenv default is accepted as an actual decision.

Provider readiness always GETs `<base>/models` if invoked, including model-check false and
retries zero. False changes model membership checking only. Current Phase 19 Documents /ready
does not call that method; it checks local authorities/worker/publication and verifier.ready,
which can fetch Entra JWKS. Future JWKS/browser/Redis/Chroma traffic and any explicit provider
model-list request require later applicable authorization. No readiness request happened here.

## 8. WP2.2/WP2.3 — managed, analysis and planning contract reconciliation

| Bound | Correct scope / preparation proposal |
|---|---|
| Managed generation / template | managed-generation/2; exactly chunk/intermediate/structural/root, all managed-prompt/11 |
| Capability | gpt54mini-30k/2; json_schema, azure-strict/1, streaming false, usage true |
| Output controls | max_completion_tokens; low reasoning; temperature null; aliases gpt-5.4-mini and gpt-5.4-mini-2026-03-17 |
| Context / output | 28000 / 3000 |
| Managed input | Pilot max_input 24800 **including** overhead/safety; StageProfile input 24600, overhead/safety 100/100 |
| Complete child | child_input_bytes 7000; full result+metadata+escaping contribution, not bare output allowance |
| Raw / canonical / HTTP | max_response_bytes 10000; max_result_characters 10000 canonical ASCII bytes; max_response_envelope_bytes 26192 |
| Managed request/evidence/time | max_request_bytes 256000; max_evidence 256; total_seconds 60 |
| Planning | chunk 3200 characters, template 64, fan-in 4, claims 8, claim characters 256, annotations 8, depth 32, no partial, coverage 1; full inventory in guide |
| Analysis | Separate gpt54mini-30k/1 json_object, nonstreaming, usage true, same caps/margins/aliases/output parameter; 12000-byte DocumentAnalysis output, derived 80192-byte HTTP envelope |
| Future Chat | Separate prompt text capability, streaming true/usage true, explicitly bounded policy and resource; not enabled or allocated |

Historical launcher profiles with StageProfile.input_tokens 24800 would fail the pilot
constructor's additional 200-token margin check. The narrowed 24600 field is therefore required
for this pilot proposal. It preserves all historical outer limits and leaves background quota
margin. ManagedSettings alone does not impose every pilot condition; additional procedural
acceptance and pilot consumers matter.

The planning profile is bound through ManagedSynthesisInference.profile using a non-dispatching
model-ID adapter; no provider credentials/factory. The validator recomputes this binding rather
than accepting a hand-filled inference_config. The committed v11 generation inventory is
`c9e1ea9d3be00e8f459be9f3a0693ab11429813b355d1f341b63510d41fa6b2c`.
Its existing contract tests pass. No actual enrollment/source-bound plan hash has been created.

## 9. Source-specific execution-plan bounds

**EXACT_PUBLIC_SOURCE / SYNTHETIC_IDENTITY / CANDIDATE_PROFILE REHEARSAL**, not actual protected
owner-bound evidence. The task-local driver uses existing production intake, build_plan,
ManagedSynthesisInference.profile/render and ManagedDigestionHandler.request, with a disposable
object-only store, fixed synthetic Scope/document UUID and no authorities, jobs or provider.
It raises on any provider execute and instruments network denial before application imports.

| Derived result | Observed value |
|---|---|
| Logical extraction / pages / blocks | 1 unit / no physical PDF pages / 22 text blocks |
| Structure | document root plus canonical-text fallback, empty structural paths |
| Chunks | 1, all 22 pieces, all 2520 characters |
| Reducers | structural one-child level 1; root one-child level 2 |
| Managed sequence | chunk → structural → root; **3 provider requests maximum** |
| Intermediate stage | Profile required; no corresponding call in this DAG |
| Durable computation steps | 5: deterministic anchor, three managed stages, deterministic finalization |
| Leaf | Rendered conservative input 11457; planner check estimate 14726; these measure different envelopes |
| Structural/root | Each 13990 conservative planning units, 14190 including overhead/safety |
| Sizing budget | input_bytes 24600, base_bytes 6990, child_bytes 7000 |
| Output reservation | 3000 per call; 9000 for managed synthesis |
| Managed derived input upper sum | 39837; conditional November token cost 0.063178553795095356 at those bounds plus 9000 output |
| Instrumented planning network attempts | 0 |

The estimates are conservative serialization units, not generic tokenizer predictions or actual
provider usage. Unknown reducer content is bounded through complete-child sizing; no invented
model output is used to establish reducer capacity. Actual runtime G1/G2/byte/capability gates
can still reject output. Real identity-bound construction must be rederived confidentially.

Proposed controlled evaluation is three managed calls, one selected grounded document question
and one separately governed Chat/RAG answer: **at most five actual calls**. The proposed question
asks what change in Solute Q removal is reported and which limitations prevent a broader conclusion.
Deterministic extraction, strict request construction/G1/G2/provenance, publication, local
embedding/retrieval and independent review add no provider calls. Strict response acceptance
is observed on the authorized managed calls; it is not a separate probe. Missing relevant
retrieval can produce a deterministic insufficient-evidence document answer without inference.

Pilot.start forecasts all three allowed questions even when the independent plan selects one.
It therefore requires capacity for **six** pilot calls; reserve separate Chat headroom as well:
**seven-call capacity envelope**, not authorization for seven calls. Inclusive cap arithmetic:

| Envelope | Input / output / combined reserved tokens | November conditional model cost EUR |
|---|---|---|
| Three full-cap managed calls | 74400 / 9000 / 83400 | 0.0864491224921032 |
| Proposed five actual calls | 124000 / 15000 / 139000 | 0.1440818708201720 |
| Pilot's six-call forecast | 148800 / 18000 / 166800 | 0.1728982449842064 |
| Forecast plus one separate Chat | 173600 / 21000 / 194600 | 0.2017146191482408 |

Serial admission is one exclusive pilot request, one background RPM/slot, latest start+61
seconds and no active call; 28000 background TPM after reserving 2000 interactive TPM.
A capped 24800+3000 request is 27800, leaving 200 background tokens. Total local quota is
2 RPM/30000 TPM/2 slots, per job 1 RPM/1 slot; no expansion or cross-database atomicity claim.

The mathematical minimum call-completion envelope is `(N-1)*61+60`: three 182 seconds,
five 304 seconds, seven 426 seconds. These are **not wall-clock completion guarantees**:
the runner also schedules deterministic steps and local work, and output review can dominate.
The unchanged pilot workflow is 600 seconds, provider 60, default session 3600, job lease 120,
one attempt. Genuine future source/session/permission/authentication/credential windows must
cover actual remaining work and an independently accepted review/recovery runway. No actual
run window, authentication lifetime or review-runway decision exists; sufficient headroom is
BLOCKED. External-mode digest presentation/question and each new answer require their separate
two accepted independent reviews. No retry/fallback/probe/refund/new permission after failure.

## 10. WP2.3 — financial applicability and prospective allocation

Authoritative arithmetic uses Decimal at precision 60, never float. Historical November input/
output rates are 0.673279770188/4.039678621124 EUR per million. All costs above are **conditional
historical reference calculations**, excluding taxes/network/fixed contingencies and never a
current approved catalog. No December rate/FX/effective date or financial authority is invented.
The historical October dotenv catalog was not read or used.

The supplied local settled amount EUR 0.096622438888586624 and provider model cost
EUR 0.09700345616948707 differ by EUR **0.000381017280900446**. That unresolved difference
is retained. On those dated inputs alone, subtracting the larger observation from EUR 5 gives
**4.90299654383051293**, before other/uncertain obligations and contingencies. This is not a
fresh balance, allocation, refund or reconciliation. Historical request/token headroom is
dated; November consumption cannot be silently discarded at a December preparation boundary.

The prospective financial custodian must accept tariff/currency/date/FX/reasoning accounting,
tax/contingencies/fixed exclusions, every consumer and current/uncertain obligations, then
approve owner and tenant ceilings and exclusivity. money() accepts at most twelve fractional
places; conservative allocations must not be rounded upward. No actual monetary ceiling was
chosen. The synthetic EUR 0.30 test policy is explicitly not an operational proposal/approval.

Production tests demonstrate that an allowlisted EvaluationBinding returns fixed EUR 5 for
both scopes even when base owner/tenant limits are smaller. The proposed ordinary-policy lane
rejects evaluation entirely and proves selected limits equal the accepted base limits. Existing
QuotaPolicy can express a smaller allocation; this is not a demonstrated implementation blocker.
Financial acceptance, current catalog and actual policy/key binding remain BLOCKED.

## 11. Authority continuity and future Gate C

The guide provides an explicit Gate C checklist for security identities/disabled status/
grants/revocations/epochs, all financial obligation states and windows, provider accounting
difference, admission ownership/shared quota, historical permissions and exclusive consumers.
Independent review precedes new-domain initialization. Existing databases and 12 consumed
permission markers were not accessed or changed; preservation of their operational contents
is inherited operator evidence plus non-access here, not a new independent checksum result.

New empty databases must not reactivate a restriction or reset cost/request/token obligations.
No historical SQLite copying, migration or new ledger was used. A common provider key across
independent SQLite domains does not create shared atomic admission or finance; prospective
allocation and execution exclusivity remain operational controls requiring acceptance. No
unrestricted additional EUR 5 allowance, authority file or runtime.lock was created.

## 12. WP2.4 — independent public trust and authoritative revocation register

Actual public trust was not read. The pure helper checks live purpose, RSA-3072 public key,
accepted key ID/DER fingerprint and exact enrollment tuple, and preserves separately accepted
historical replay_directory metadata. That field is required by ApprovalTrust but unused by
the web verifier; no CLI replay directory was created or migrated. Web consumption later uses
the existing actions.sqlite. The signer private key was never accessed and no actual permission
UUID/JWT/signature was created.

An actual revoked.json requires the custodian's authoritative complete inventory decision,
historical security continuity, no-known-compromise/withdrawal acceptance, responsible updater
and emergency suspension procedure. WP1's no-known-revocation attestation and empty inspected
paths are not independent completeness proof. No actual [] was fabricated or published.

The guide separates local complete-set publication from future root provisioning. Initial
verification set is exactly trust.json and revoked.json, no JWT, application UID/GID 10001,
directory 0700/files 0600, read-only mount separate from writable /state. Versioned complete
staging and separately reviewed no-replace provisioning/revocation-update procedures are
required; no generic root installer or symlink-active-pointer scheme was introduced.

Later web JWT contract is documented precisely: exact RS256/polymind-execution+jwt/kid header,
independent-execution issuer/execution audience, canonical jti, integer dates/max_calls, live,
server-computed final fingerprint, exact scopes/resource. Its 24-hour/1–32-call schema ceilings
are not chosen approvals. Historical CLI JWTs use a different contract and are not reusable.

## 13. WP2.5 — encrypted artifacts and independent descriptors

Receiver code hash matches the supplied reference exactly. Existing guide's full receiver
schemas/custody/install/recovery rules and supplementary A9 evidence are retained unchanged.
The new handoff specifies artifact-specific confidential producer sessions and a distinct
independent approver's trusted provenance check. No actual ciphertext/plaintext metadata,
private checksum, credential source or descriptor was requested from or disclosed to Codex.

Native Streamlit original artifact remains operator-custodied; historical original 474/516
sizes alone do not prove current byte identity. Exact TOML/callback/client/scope/access-token
exposure/cookie/client secret must be privately validated without rewriting/rotation. TLS
transfer is only certificate/private_key envelope with designated certificate/key correspondence,
approved public CA/current CRL and actual envelope bindings; never CA private key/full backup.
Provider credential needs explicit approved-source authorization, confidential format/encryption
handling and independent descriptor acceptance, with no `.env` discovery or provider request.

Descriptors require exact phase19-transfer/1 fields/type/approval reference/actual byte counts/
trusted ciphertext+plaintext hashes and supported type extras. Producer matching hashes are
not independent approval. Current applicable CRL material must be rechecked at future install;
the reported refresh deadline is 2026-12-06T19:48:10Z, expiry 2026-12-07T19:48:10Z, not a newly
observed validity result. No CRL/certificate/key was issued/refreshed/accessed here.

All three actual artifact/descriptor lanes remain BLOCKED. Future fixed destinations and root
descriptor custody are documented in the guide; remote transfer/privileged provisioning/install
are WP3. The TLS pair receiver remains atomic per file, not as a pair; services stay stopped
until accepted verify under a later authorization.

## 14. WP2.5 — nonsecret Compose and future destination mapping

Explicit nonsecret compose.env is assembled at `/tmp/phase19-wp2-compose/compose.env`, with
reviewed app **local image ID** sha256:9f386acf8bddcb5d01bb028151caae24b5df604f8a56c00b7b39c7e0f8298c02,
/srv/polymind/operator, redis and chroma roots, exact /etc/polymind/secrets files, approved
HTTPS origin and /etc/polymind/execution-authority. It is not a root-provisioned or protected
operational package. The complete values are reproducible from the guide's nonsecret block.

A separate operational Compose candidate changes exactly the two vendor image references:
Redis to redis@sha256:7f7d30b7fdd09467bac58198a1f166dd69789d348d4fe859cccb20e0cf287fbe and
Chroma to chromadb/chroma@sha256:1e0b73a187a28757c572acba508c46f48c9e8b0acaf5c20e6d95cdedce1acdf6.
Tracked Compose is unchanged. No mutable vendor tag silently replaces an accepted pin.

| Task-local nonsecret artifact | SHA-256 |
|---|---|
| compose.env | eed6e76519218a19ade41d2eff516984ff33814cc0652c32ee8bb801d4c725b5 |
| Operational Compose candidate | b3b7cc3e92f82f6b9db5b97a7c295efa95f71e9d53cfff009966932fd929f668 |

`env -i PATH="$PATH" docker compose --env-file /tmp/phase19-wp2-compose/compose.env -f
/tmp/phase19-wp2-compose/docker-compose.phase19.yml config --quiet` exited 0. Resolved JSON
verification passed five services, all three app image identities, both vendor pins,
loopback-only 9443, one API command, read-only roots/credential/authority mounts, no automatic
host-path creation, unchanged resource limits and health configuration. No daemon startup,
pull/build or mount/read test was performed. WP3 must compare remote platform-specific image
identity, staged pinned Compose hash and actual host paths; this local parse proves none of them.

Future state/credential/authority mappings are documented fully, including exact deployment
marker phase19-state/1 with container_root /state, source hash path, private objects and seven
database names. No marker, database, actual state root or runtime.lock was created in WP2.

## 15. Protected configuration completeness and evidence classes

| Component | Actual operational preparation | Available evidence / precise dependency |
|---|---|---|
| Source approval and two-file package | BLOCKED | Exact source and reviewed publisher verified; owner issuance decisions/window/reference and confidential execution missing |
| Enrollment continuity | BLOCKED for fresh WP2 comparison | WP1 accepted fragment/checkpoint; authorized exact-record comparison not performed |
| Runtime manifest / complete Settings | BLOCKED | Additional pure validation/publication functions tested; actual source/identity/financial/profile decisions missing |
| Catalog / prospective financial policy | BLOCKED | Conditional Decimal bounds and overlay limitation; financial custodian acceptance missing |
| Admission/key binding | BLOCKED actual | Candidate constraints/capacity fit; accepted real shared key/continuity/exclusivity missing |
| Source-derived execution plan | REHEARSED; actual binding BLOCKED | Exact public bytes with synthetic identity and candidate profiles; actual protected Scope/source decision/window not supplied |
| Public execution trust | BLOCKED | WP1 supplied inspection; fresh authorized public-reference read/comparison/publication missing |
| Authoritative revoked.json | BLOCKED | Custodian completeness/update/emergency decision and actual publication missing |
| Three artifacts / descriptors | BLOCKED | Existing receiver and pure format/schema tests; artifact authorizations/actual custody/independent references/approvals missing |
| Compose | PREPARED_NONSECRET / PARSE_PASS | Explicit local values and vendor pins; actual protected/root provisioning deferred |
| Gate C continuity plan | PREPARED | Checklist only; independent actual security/financial reconciliation must precede initialization |
| Custody/completeness register | BLOCKED actual | Required inventories/roles/permissions/readbacks defined; no actual receipts fabricated |

Repository verification, independently retrieved historical CI, current synthetic test evidence,
operator-supplied historical observations, explicit WP1 attestations and unverified time-sensitive
conditions are kept separate throughout. No synthetic record or valid template closes an actual gate.

## 16. Positive/negative verification and network isolation

New durable tests in tests/unit/test_phase19_protected_preparation.py execute the exact
documentation Python blocks and reuse the unchanged source procedure. Final preparation-only
run: **52 passed in 1.50s**, no warnings/failures/skips. It includes valid explicit synthetic
runtime serialization; wrong source/owner/approver/enrollment/issuer/expiry/rights reference;
changed continuity/public fingerprint/key/replay metadata; duplicate JSON/approvals; missing
fields; placeholder provider URL/wrong header/inline credential/missing roles; mixed v11 and
incorrect bound profile; invalid strict capability/usage; mismatched prices/policy/quota/key;
fixed-overlay duplicate allowance; test trust/invalid or unaccepted revocations; enabled
execution/non-null Chat; unauthorized publication/unexpected JWT/existing/symlink destination;
readback/fsync/link failure and second-file failure retaining first-file/marker/pending evidence.

Safe-path policy is not relaxed in production. Publication tests substitute only an isolated
fixture directory boundary so /tmp can hold synthetic files; the unchanged actual safe reader's
rejection is separately asserted. Actual kernel file/link/fsync/readback behavior is used
inside that boundary. These tests do not establish protected-path acceptance in this sandbox.
Human truth, named authority, independent descriptor provenance, revocation completeness and
current financial applicability remain **procedural**, not properties proven by schema tests.

The task-local runner `/tmp/phase19-wp2-run-tests.py` clears application environment before
collection, uses existing test dotenv isolation, disables model downloads, installs an audit
hook denying/counting inet connect, DNS and inet bind, and loads the already installed system
libseccomp filter denying AF_INET/AF_INET6 socket creation. Filter inheritance was verified in
a subprocess by **two deliberate denied socket-creation probes** per run. AF_UNIX fixture IPC
remains allowed. No new dependency was installed. Final preparation, selected regression and
descriptor runs each report connect=0, DNS=0, bind=0. Deliberate isolation probes are distinct
from test traffic and are not provider requests. The planning rehearsal's audit count is also 0.

## 17. Existing regression evidence and local limitations

The final selected current regression result is recorded in section 21 after final validation.
Its scope comprises the new preparation tests plus existing Phase 19 deployment static/lifecycle,
OIDC template, non-listener TLS negatives, managed v11 contract, governance/evaluation, managed
inference and pilot-control tests. Six socket-dependent cases are deselected explicitly:
two gateway tests and two TLS test functions each parameterized for two hostnames. No production
behavior or test assertion was changed to obtain this result.

The separate selected credential schema/format group passed **44 in 0.17s**, no warnings/skips/
failures, using unchanged original/renewed descriptor, malformed/duplicate/type/size/hash/
native-auth/provider/TTY/CLI checks. It is not the historical complete 92-case transfer suite.
The new 52-case group overlaps the selected regression; these totals are not added.

Exploratory runs and limitations are retained, not relabeled green:

| Invocation / evidence | Actual outcome and interpretation |
|---|---|
| Initial new-helper run, before final binding/recovery cases | 47 passed in 1.06s; superseded by final 52, not additive |
| First broader bounded batch including execution bridge and TLS listeners | Stalled after partial progress on the known TestClient/AnyIO path; explicitly interrupted, process exit 130; partial log has four failures and no final count. No rerun of the bridge. |
| Focused diagnosis of TLS under complete socket prohibition | 20 passed, 1 failed, 2 deselected in 1.54s; socket-dependent TLS handshake cannot run with inet creation denied |
| Subsequent non-bridge batch with transfer filesystem tests | 301 passed, 30 failed, 4 deselected in 28.92s; two remaining socket-dependent TLS cases plus 28 receiver/privilege-fixture failures |
| Focused transfer diagnosis | 40 passed, 1 failed in 2.06s; confirms fail-closed ancestor ownership, not a descriptor schema defect |

Public system metadata here reports `/`, `/usr`, `/usr/bin` and `/tmp` owned by UID/GID **65534**.
The unchanged receiver requires trusted root/operator ancestors, and its existing fixtures model
/tmp but do not model those sandbox root/usr ownership values. Successful root-custodied file/
GPG/executable tests therefore cannot establish their intended assertions here. These are local
test-environment incompatibilities; they do not justify weakening receiver policy or editing
existing production/test implementation. The passing format subset and historical A9 have
their narrower stated scope. No broad repeat of the known hang or filesystem failures follows.

Preserved historical evidence, not rerun or aggregated: **3510** full offline cases, **92** complete
credential-transfer cases, **125** supplementary A9 cases. Historical CI success is independent
of newly prepared configuration. Current actual-record acceptance remains unresolved regardless
of synthetic regression results.

## 18. Self-review and separate pre-commit review

Implementation review corrected the following preparation issues before handoff: inclusive
pilot input versus stage field mapping; fixed evaluation overlay replacing reduced base limits;
all-three-question forecast versus selected-call authorization; binding the actual planning
profile instead of trusting an arbitrary inference_config; preserving the exact historical
replay_directory as inactive web metadata; keeping complete-set publication separate from
source-only publication and the credential receiver; and preserving a first published file
when a later publication fails. No production correction was needed or authorized.

Separate pre-commit review checks the complete new-file diff for credentials/keys/private paths/
identities/digests, dotenv/debug/temp/generated artifacts, dependencies, unrelated changes,
broken local links and unintended API/security claims. Only public source/code/Compose/inventory
hashes and the explicitly supplied public key reference appear. Synthetic keys are ephemeral
test fixtures, not operational keys; no JWT is signed by the new tests. No actual protected
input, credential, trust record, financial policy or manifest is in the repository. No inherited
tracked document is changed, and README does not claim WP2 completion.

## 19. Mandatory Stage 1 gates

PASS here is scoped to the concrete evidence stated. PENDING_OPERATOR in operational inventory
is represented as BLOCKED, never as actual preparation success.

| Gate | Result | Evidence / boundary |
|---|---|---|
| P01 | PASS | Exact baseline, clean start, empty index, ancestry and read-only hosted run/job evidence |
| P02 | PASS | 276 historical documents unchanged; no operational historical file accessed |
| P03 | PASS | A–J accepted as supplied facts/attestations, with chronology and limitations preserved |
| P04 | BLOCKED | Actual issuance window/expiry/rights-reference/review arrangement and authority decision missing |
| P05 | BLOCKED | Fresh confidential fragment/checkpoint/tuple comparison not authorized/executed |
| P06 | BLOCKED | No genuine SourceApproval or protected source package published |
| P07 | BLOCKED | No actual complete manifest; disabled contract verified only synthetically |
| P08 | BLOCKED | Actual explicit runtime inputs/financial/key bindings not supplied |
| P09 | BLOCKED | Candidate v11/strict/analysis/bound-profile validation passes; actual accepted configuration absent |
| P10 | BLOCKED | Applicable approved tariff, contingencies and prospective allocation absent |
| P11 | PASS | Future continuity checklist prepared; no new allowance, authority or historical mutation; independent Gate C reconciliation still required |
| P12 | BLOCKED | Admission constraints/three-call rehearsal pass; actual shared key, headroom and owner-bound plan await acceptance |
| P13 | BLOCKED | No authorized actual public trust comparison/publication |
| P14 | BLOCKED | Authoritative complete revocation/custodian decision/publication absent |
| P15 | PASS | No marker access/mutation; 12-marker preservation remains WP1 evidence, not a new independent rehash |
| P16 | BLOCKED | All three actual encrypted artifacts/descriptors await custody and independent approvals |
| P17 | PASS | Complete nonsecret local Compose inputs/pins parse; future host mapping specified, WP3 revalidation deferred |
| P18 | BLOCKED | Publication mechanism rehearsed; no actual protected permission/readback/completeness receipt |
| P19 | BLOCKED | Scoped synthetic checks pass; actual positive acceptance missing and broader local HTTP/privilege limitations retained |
| P20 | PASS | No actual authority initialization, cloud activation, key access/signature, source transmission or provider request |
| P21 | PASS | Time-sensitive and independent approval/authorization gates explicitly handed off |
| P22 | PASS | Public-safe Stage 1 report, requirements, durable tests and ordered Stage 2 handoff prepared |

**9 PASS, 0 FAIL, 13 BLOCKED. Stage 1 cannot COMPLETE.** Local exploratory test failures above
remain reported; no mandatory actual gate is marked PASS on their basis.

## 20. Precise operator actions and Stage 2 handoff

Use the guide's single ordered packet. First authorize the bounded confidential local session
and source/enrollment inputs, genuinely choose source approval dates/reference/review arrangement
and run the unchanged reviewed source procedure. Return only sanitized source/continuity/
publication/readback/closure results. Continue this same Stage 1 when results are available.

The financial custodian separately supplies current applicability/provenance/contingencies,
historical obligation and consumer continuity, prospective owner/tenant allocations and exact
key/policy acceptance. The runtime operator accepts complete Settings and profiles; the guide's
pure helper and fixed-set publisher can then prepare real records under approved custody.
The execution/security custodian accepts actual public trust/replay metadata and authoritative
revocations; each credential lane independently receives artifact-specific handling authority
and genuine descriptor approval. No protected values belong in chat.

Stage 2 independently consolidates actual per-component receipts, protected permissions,
independently retained references, unchanged-input checks, cross-bindings, complete inventories,
source-specific bounds, financial select()/headroom and all P01–P22 evidence. It must not infer
actual acceptance from this report's synthetic results. It has not started.

Refresh later: calendar/pricing/FX/tax/obligations/shared consumers/exclusivity, source current
window/nonwithdrawal/identity change, trust/revocations, CRL validity and refresh deadline,
credential custody/use window, VM/image/filesystem/platform facts and actual reviewer runway.
No fresh external query/authentication is authorized by listing these requirements. WP3 waits
for final WP2 acceptance and fresh infrastructure/security authorization. Deployed no-inference
acceptance precedes distinct WP5 A3/A4/A5 signing/transmission/paid execution gates. Gates B–E
remain PENDING; Phase 19C remains NOT_STARTED.

## 21. Final validation receipt

Final current selected regression: **240 passed, 6 deselected in 26.14s**, no warnings,
failures or skips. This includes all **52** final preparation cases. The separate descriptor
scope remains **44 passed in 0.17s**. Results overlap diagnostic/earlier runs and are not summed.
The immediately preceding selected run was 239 passed/6 deselected in 25.93s before the final
second-file-interruption regression was added; the new test justified the final repeat.

Selected scope was run through the network-denying task-local runner, with a bounded
`timeout -k 5 120`, against:

```text
tests/unit/test_phase19_protected_preparation.py
tests/unit/test_phase19_deployment.py
tests/unit/test_phase19_oidc_template.py
tests/unit/test_phase19_tls.py
tests/integration/test_phase19_authority_lifecycle.py
tests/integration/test_managed_prompt11_contract.py
tests/unit/test_governance.py
tests/unit/test_evaluation_governance.py
tests/unit/test_evaluation_activation.py
tests/unit/documents/test_managed_inference.py
tests/unit/documents/test_pilot_controls.py
```

The exact `-k` exclusions are test_gateway_host_origin_cookie_and_forwarded_headers,
test_gateway_websocket_requires_exact_origin,
test_production_context_completes_hostname_verified_tls_handshake and
test_selected_origin_verified_https_callback_and_websocket. Final current log:
`/tmp/phase19-wp2-final-regression-current.log`; final procedure log:
`/tmp/phase19-wp2-final-preparation-tests.log`; descriptor log:
`/tmp/phase19-wp2-descriptors.log`. These contain synthetic/nonsecret evidence only.
Earlier failed/partial logs remain separately retained, not used as success receipts.

| Check actually run | Outcome |
|---|---|
| Final targeted pytest | 240 passed/6 intentional deselections; exit 0 |
| Final new preparation-only pytest | 52 passed; exit 0 |
| Selected credential descriptor/format pytest | 44 passed; exit 0 |
| Network audit for accepted runs | connect 0, DNS 0, bind 0; inherited inet-socket denial verified separately |
| Source planning rehearsal | production extraction/plan/render, 3 managed calls, network attempts 0 |
| Explicit pinned Compose `config --quiet` and resolved JSON invariants | exit 0; five services and accepted mappings |
| `PYTHONPYCACHEPREFIX=/tmp/phase19-wp2-bytecode python -m compileall -q .` | exit 0; external bytecode cache, no ownership changes |
| `git diff --check` | exit 0 |
| New untracked-file `git diff --no-index --check /dev/null <file>` | no whitespace diagnostics; new-file difference exit 1 is expected |
| Markdown local links and documentation Python-block AST parsing | PASS |
| Final historical document comparison | 276/276 unchanged |
| Production/dependency/topology/schema comparison | unchanged |
| Docker build / production stack / hosted CI rerun | not run; outside authorized scope |

Exactly four new untracked files comprise the complete change:

| File | Reason |
|---|---|
| docs/codex/prompts/phase_19b_wp2_stage_1_protected_configuration_preparation.md | Clean consolidated requirements record, explicitly not a verbatim replacement for supplied conversation |
| docs/codex/reports/phase_19b_wp2_stage_1_protected_configuration_preparation.md | Public-safe actual/synthetic evidence, gates and unresolved operational handoff |
| docs/operations/phase_19_protected_configuration_preparation.md | Missing integrated acceptance/publication and ordered protected custodian procedure |
| tests/unit/test_phase19_protected_preparation.py | Durable meaningful tests of exact documentation-local functions and safety boundaries |

Final `git status` reports master, local tracking reference unchanged, four untracked files,
and nothing added to commit. `git diff --stat` is **empty** because there are no tracked edits
and the four additions remain untracked. `git diff --cached --stat` is empty. This does not
mean no work was produced. Final short status:

```text
?? docs/codex/prompts/phase_19b_wp2_stage_1_protected_configuration_preparation.md
?? docs/codex/reports/phase_19b_wp2_stage_1_protected_configuration_preparation.md
?? docs/operations/phase_19_protected_configuration_preparation.md
?? tests/unit/test_phase19_protected_preparation.py
```

No staging, commit or push occurred. No protected operational record is present in any of
these files. Stage 1 remains PARTIAL; these engineering checks cannot close its actual gates.

## 22. Machine-readable operational status

Startup fields below state the mandatory disabled preparation contract. They are not a claim
that an actual manifest has been produced; its status remains BLOCKED.

```text
PHASE_19A: COMPLETE
PHASE_19B: ACTIVE
PHASE_19C: NOT_STARTED
WP1: COMPLETE
WP1_OPERATOR_DECISIONS_A_TO_J: ACCEPTED
WP2_STAGE_1: PARTIAL
WP2_1_ACTUAL_SOURCE_APPROVAL: BLOCKED_PENDING_OPERATOR
WP2_1_PROTECTED_SOURCE_PACKAGE: BLOCKED_PENDING_OPERATOR
WP2_2_RUNTIME_MANIFEST: BLOCKED_PENDING_ACTUAL_INPUTS
WP2_2_EXPLICIT_RUNTIME_SETTINGS: BLOCKED_PENDING_ACTUAL_INPUTS
WP2_3_APPLICABLE_PRICING_CATALOG: BLOCKED_PENDING_FINANCIAL_APPROVAL
WP2_3_FINANCIAL_ALLOCATION: BLOCKED_PENDING_FINANCIAL_APPROVAL
WP2_3_AUTHORITY_CONTINUITY_PLAN: PREPARED_ACTUAL_GATE_C_REVIEW_PENDING
WP2_3_ADMISSION_POLICY: CANDIDATE_VALIDATED_ACTUAL_BINDING_PENDING
WP2_3_SOURCE_DERIVED_EXECUTION_PLAN: REHEARSED_ACTUAL_OWNER_BINDING_PENDING
WP2_4_PUBLIC_EXECUTION_TRUST: BLOCKED_PENDING_CUSTODIAN
WP2_4_AUTHORITATIVE_REVOCATION_REGISTER: BLOCKED_PENDING_CUSTODIAN
WP2_5_STREAMLIT_TRANSFER_ARTIFACT_AND_DESCRIPTOR: BLOCKED_PENDING_CUSTODY_AND_APPROVAL
WP2_5_TLS_TRANSFER_ARTIFACT_AND_DESCRIPTOR: BLOCKED_PENDING_CUSTODY_AND_APPROVAL
WP2_5_PROVIDER_TRANSFER_ARTIFACT_AND_DESCRIPTOR: BLOCKED_PENDING_CUSTODY_AND_APPROVAL
WP2_5_COMPOSE_CONFIGURATION: NONSECRET_PREPARED_PARSE_PASS_PROVISIONING_DEFERRED
ACTUAL_PROTECTED_CONFIGURATION_COMPLETE: NO
ACTUAL_RECORDS_INDEPENDENTLY_APPROVED: NOT_ESTABLISHED
OPERATOR_ACTIONS_REMAINING: YES_ORDERED_HANDOFF_PREPARED
TIME_SENSITIVE_REVALIDATION_REQUIREMENTS: PRICING_OBLIGATIONS_QUOTA_IDENTITY_SOURCE_TRUST_CRL_CREDENTIALS_INFRASTRUCTURE_WINDOWS
STARTUP_EXECUTION_PERMISSIONS: FALSE
STARTUP_SESSION_APPROVALS: EMPTY
STARTUP_CHAT_POLICY: NULL
HISTORICAL_AUTHORITY_RECORDS_PRESERVED: YES_NO_ACCESS_OR_MUTATION
HISTORICAL_PERMISSION_CONSUMPTION_PRESERVED: YES_NO_ACCESS_WP1_ATTESTATION
ADDITIONAL_MONTHLY_BUDGET_CREATED: NO
PRODUCTION_AUTHORITY_DATABASES_INITIALIZED: NO
SIGNER_PRIVATE_KEY_ACCESSED: NO
LIVE_EXECUTION_PERMISSION_ISSUED: NO
LIVE_EXECUTION_SIGNATURE_CREATED: NO
PROVIDER_CREDENTIAL_DISCLOSED: NO
PRIVATE_IDENTITIES_DISCLOSED: NO
PROTECTED_CONFIGURATION_COMMITTED: NO
AZURE_VM_ACTIVATION_PERFORMED: NO
AZURE_REMOTE_TRANSFER_PERFORMED: NO
PRODUCTION_STACK_STARTED: NO
EXTERNAL_SOURCE_TRANSMISSION_PERFORMED: NO
REAL_PROVIDER_REQUESTS: 0
PAID_INFERENCE_AUTHORIZED: NO
PRODUCTION_CODE_CHANGED: NO
REGRESSION_VERIFICATION: TARGETED_PASS_WITH_DOCUMENTED_LOCAL_EXCLUSIONS_AND_LIMITATIONS
ACCEPTANCE_GATES_PASSED: 9
ACCEPTANCE_GATES_FAILED: 0
ACCEPTANCE_GATES_BLOCKED: 13
WP2_STAGE_2: NOT_STARTED
WP2_FINAL_ACCEPTANCE: PENDING
OPERATIONAL_GATE_A: BLOCKED
OPERATIONAL_GATES_B_TO_E: PENDING
GIT_STAGING_PERFORMED: NO
GIT_COMMIT_PERFORMED: NO
GIT_PUSH_PERFORMED: NO
HOSTED_CI_TRIGGERED: NO
NEXT_REQUIRED_ACTION: REVIEW_HANDOFF_AND_AUTHORIZE_BOUNDED_OPERATOR_ONLY_ACTUAL_PREPARATION_WITH_SEPARATE_INDEPENDENT_APPROVALS
```
