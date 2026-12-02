# Phase 19B — risk-proportionate roadmap simplification

2 December 2026. **Assessment and proposal only. No operational authorization or gate closure.**

Proceed toward one private VM deployment using the existing five-service Compose stack,
then one tightly bounded synthetic-data AI validation. Consolidate the remaining work into
**three operator sessions within WP2–WP6**, with a conditional paid-execution checkpoint.
Do not make exact invoice reconciliation, repeated historical diagnostics, or a full
disaster-recovery campaign prerequisites for the first functional deployment.

## Evidence and complexity assessment

HEAD is `625d8a4cf9c26614bffdb2bcdeb3242a40dba3e3`. The five existing untracked
WP2.3 files were inspected and preserved. Phase 19A COMPLETE; 19B ACTIVE; 19C
NOT_STARTED; WP1/A–J and WP2.1/K COMPLETE; WP2.2 engineering preparation COMPLETE,
actual configuration pending; WP2.3 PARTIAL; Stage 1 **12/22**; Decision L PENDING.
The operator-supplied passing diagnostics for all three historical databases and the
corrected admission SQL extractor are accepted evidence. Recovery is still incomplete;
passing diagnostics do not establish current financial headroom or finish the actual plan.

The principal sources are the [remaining roadmap and Gates A–E](phase_19b_comprehensive_live_validation_readiness_and_gap_assessment.md),
[Stage 1 P01–P22](phase_19b_wp2_stage_1_protected_configuration_preparation.md),
[latest WP2.3 correction/evidence](phase_19b_wp2_stage_1_wp2_3_consolidated_financial_preparation.md),
[configuration procedure](../../operations/phase_19_protected_configuration_preparation.md),
[financial procedure](../../operations/phase_19_financial_preparation.md),
[credential transfer](../../operations/phase_19_secure_credential_transfer.md), and
[recorded VM inventory/costs](phase_19b_post_vm_creation_verification.md).
Production runtime, storage, backup, permissions, ledger, pilot, Chat and Compose consumers,
plus their relevant existing tests, were read. No protected operational records or Azure
account were opened; public Microsoft documentation was checked. Resource state/costs below
are historical observations, not a fresh inventory or invoice.

The roadmap already has six work packages. Complexity comes from procedural layers inside
them: callable code blocks requiring private assembly, separate preparation/acceptance/
publication conversations, repeated confidential path entry, independent registers for
related packages, and treating missing price observations as a universal blocker. The SQL
extraction incident demonstrates a procedure defect rather than failed database integrity.
More diagnostic campaigns would not solve the remaining configuration and deployment work.

## Production requirements versus operator procedure

| Actual requirement and source | Proportionate treatment |
|---|---|
| `deployment/phase19/runtime.py:configuration/build` requires production Entra authentication, governance, approved catalog/model coverage, mounted provider credential, HTTPS v1 endpoint, stable paths and source/enrollment bindings | Retain. A disabled startup still needs valid financial configuration and secrets; finance cannot simply be omitted until WP5. |
| `RuntimeManifest` allows execution disabled, approvals empty and Chat absent | Use this initial lane. It allows deployed identity/workflow validation with zero inference; an empty session list is expected. |
| `runtime.configuration` requires a subset of Settings and fills defaults | Reviewing/serializing every Settings field is an additional operator rule. Batch review the effective configuration and security/provider/resource values once; reuse accepted inert defaults. Do not feed an incomplete record into the current stricter WP2 helper. |
| `governance/ledger.py:PricingCatalog/Price/reserve` requires approved unique catalog, valid effective date, model coverage and owner/tenant limits | It does not require invoice evidence, a specific FX source, or monthly catalog renaming. Adopt explicit prospective budgeting as described below, through a reviewed procedure update. |
| `security/execution.py` requires current read-only trust/revocations, exact principal/configuration/resource, independent live signature, time/call bounds, durable consumption, and no unsettled execution liabilities | Retain every check. Login, a flag, old CLI permission or an expired signature cannot replace them. |
| `documents/pilot/models.py:ExecutionSessionApproval` requires external mode and genuine consent/exposure/privacy/quality records; `service._quality` requires two accepted reviews before digest presentation/questions and separately for generated answer release | Retain for paid Documents even though the source is synthetic. Batch decisions and reviewer work; never relabel a synthetic fixture or waive reviews. Chat has its own permission boundary; its reviewer hold is an operator acceptance rule, not this Documents two-review implementation. |
| `storage.py`, authority implementations, private-file guards and Compose enforce stable local durable storage, complete seven-database lifecycle, one writer, ownership/modes and read-only mounts | Retain. `check` acquires the lifecycle lock and requires existing databases; use pure models for offline preparation. No partial-set reset or historical DB cloning. |
| Full-field helper checks, additional integrity/allocation registers, per-artifact conversational sessions, exact December invoice matching, repeated broad regression runs | These are not new production enforcement. Consolidate or defer as below, retaining provenance, independent approvals and existing evidence. Existing helper contracts remain unchanged until a narrow reviewed update. |

Private ingress and approved outbound destinations remain infrastructure requirements.
Compose internal networks and NAT do not enforce an HTTPS destination allowlist. Resolve
the recorded broad-443 egress gap with a narrow host/network control verification or scoped
correction in WP3; do not mark it passed from NAT presence. No new firewall service or
security framework is proposed.

## Classification of every remaining WP2–WP6 activity

F = essential before functional deployment; P = essential before paid inference;
C = consolidate; D = defer after live validation; R = redundant for this scope.
Combined labels distinguish the required outcome from its simplified procedure.
Rows describing actual paid execution are retained WP5 validation deliverables; they are
not additional tasks to execute before opening the paid checkpoint.

| Remaining activity | Class | Treatment |
|---|---|---|
| WP2: reconcile interrupted preparation and consume preserved evidence | F/C | Retain partial records; review only unresolved outputs/closure. Do not rerun diagnostics or all Part 1 acquisition. Actual owner-bound plan/financial closure is still owed. |
| WP2: actual settings, manifest, profiles, source binding and disabled-startup acceptance | F/C | One assembly/readback using existing models and approved WP2.1 bytes; no reissuance or new login. |
| WP2: actual owner-bound source plan and complete forecast | P/C | Compute once during WP2, using production intake/planning/sizing. Reuse unless source, profile, model or relevant binding changes. |
| WP2: approved prospective catalog, owner/tenant policy, provider key, historical continuity and exclusive-use allocation | F/C | Minimum valid inputs needed by startup; definitive paid-use headroom/coordination rechecked at WP5. One Decision L, one existing protected decision record. |
| WP2: exact December subscription FX/invoice-rate proof; tiny historical price difference final reconciliation | D | Keep estimates and the unresolved EUR 0.000381017280900446 difference explicit and conservatively covered. An unknown dispatch/liability still blocks paid work. |
| WP2: public trust/revocation completeness and named emergency custodian | F/P/C | Compose needs an existing mount path at startup; prepare the accepted trust set in WP2. Execution-specific trust/revocation currency is mandatory before enabling paid use. No private signing key on VM. |
| WP2: provider, native OIDC and TLS artifact descriptors/encryption/independent acceptance | F/C | One local custody session, three separate descriptors and permissions; batch protected input entry. Preserve encrypted originals and receiver contracts. |
| WP2: Compose inputs, image/vendor pins, package publication and readback | F/C | One complete handoff after producer work and independent review. Reuse existing references; no extra integrity register. |
| WP2: review every inert default separately; new registers and new work-package subdivisions | R | Replace with one effective-configuration review and references in existing decision/closure records; retain existing registers as evidence. |
| WP3: current resource/cost/window/cutoff and host/access verification | F/C | One scoped inventory and trusted host comparison at activation. No default replay of bootstrap/A9/identity setup. |
| WP3: destination controls, private ingress, retained AKS isolation, current certificate/CRL | F/C | Verify affected controls once; repair only a concrete gap under the same bounded authority. |
| WP3: disk provenance/UUID/filesystem/mount/owners | F/C | If still absent, explicitly authorize exact-disk preparation after confirming no required state; never format on assumption. |
| WP3: pinned artifacts/model availability, credentials/config installation and UID access | F/C | Reuse staged image/cache and existing receiver; one remote maintenance connection, with artifact-specific validation. |
| WP3: Redis/Chroma persistence, complete authority initialize or reopen | F/C | Data services first; one explicit lifecycle choice honoring accepted historical restrictions/consumption. Partial or incompatible state stops work. |
| WP4: one API/runner, UI, gateway readiness and actual private browser/API login | F/C | Single zero-inference deployment smoke; no provider readiness/model-list probe required. |
| WP4: unauthenticated, wrong-role/tenant/owner, expiry/logout, source/workflow/intent denial | F/C | One compact deployed acceptance matrix; reuse unit/CI coverage for permutations and parser edges. Never simulate another user's real credential. |
| WP4/WP5: resource/latency monitoring | F/P/C | Check startup capacity, then observe the actual five-call workload. No separate stress campaign. |
| WP5: final paid session, source/provider/finance currency, frozen binding and independent permissions | P/C | Conditional checkpoint inside the deployment window; distinct data, money and execution decisions retained. Two resource-specific permissions, prepared together, not a single overbroad JWT. |
| WP5: hierarchical digestion, structural/domain/provenance checks, settlement and COMPLETE | P | Three managed calls for the expected shape; stop on invalid output, UNKNOWN usage or capacity/deadline failure. No retry/probe/fallback. |
| WP5: digest quality review, publication/retrieval, one Documents Q&A and answer review | P/C | Two genuine accepted digest findings before presentation/question; two separate accepted findings for the new answer before release. Local validation/review adds no inference. |
| WP5: one governed RAG Chat, streaming/memory and accepted replay | P/C | One approved answer; use actual published source and bounded query/history. Observe NDJSON/usage and replay without regeneration. |
| WP5: unused two permitted questions, other worksheet questions, exploratory model probes | R | Capacity is not permission. Do not execute extra calls to fill seven forecast slots. |
| WP6: stop admission, usage/action reconciliation, orderly writers stop and complete off-disk backup | F/P/C | Recovery plan/destination before deployment; verified baseline recovery before paid work; final reconciled backup after work or safe abort. Never refund UNKNOWN. |
| WP6: one isolated backup restore/integrity proof and disabled restart | P/C | Use existing backup/restore/lifecycle tools once before paid use; prevent a concurrent live clone. Final backup readback still required. |
| WP6: full reboot/missing-mount/rollback/Serial Console/disk-repair campaign and recovery-time benchmarking | D | After initial live validation, before claiming those recovery capabilities or broader operational acceptance. Retain one-writer/mount guards and a tested basic restore. |
| WP6: deallocation proof, residual-cost owner and delayed billing reconciliation | F/C then D | Cutoff/closure plan before activation; prove deallocation at end; review delayed charges offline later. No allocated VM waiting for billing or reviewers. |
| Across WP2–WP6: unchanged full regression/build/diagnostic campaigns, repeated completed WP1/WP2.1 | R | Reuse existing results. Future changed procedure gets focused tests; deployment gets actual smoke checks. New failure or changed relevant input justifies a targeted recheck. |

## Simplified roadmap and acceptance mapping

These are sessions in existing packages, not new phases or additional WP subdivisions.

1. **WP2, one offline preparation session.** Close only missing continuity/plan facts;
   accept Decision L's prospective basis, explicit effective settings and disabled manifest;
   prepare existing trust/credential/configuration handoff with independent review. Enter
   approved paths once per custody boundary, retain bounded in-memory references, read back
   at handoff. No new secret aggregation file, universal archive or cross-custodian access.
2. **WP3–WP6, one bounded Azure session with two checkpoints.** Accept infrastructure,
   spend, access and shutdown scope first. Revalidate/install/start with execution disabled;
   pass deployed identity/denial checks and basic isolated recovery. Then, only if current
   finance/source/trust facts and remaining runway pass, accept A3/A4 and independently
   sign/verify the final exact A5 permissions off VM. Enable paid execution through the
   explicit configuration transition and restart; recheck readiness/denials/binding. Run
   synthesis, required digest reviews, publication, one document question and one Chat.
   Reconcile, stop, back up and deallocate within the same cutoff. If reviews or signing
   cannot fit, preserve state and deallocate; a later bounded window needs fresh approval.
3. **WP6, offline closure.** Finish held answer/Chat reviews and delayed billing review,
   retain deferrals, confirm residual-cost decisions, and report actual acceptance. Do not
   call 19B complete while mandatory deployed or output gates remain open. 19C stays
   NOT_STARTED until the applicable 19B closure is accepted.

| Existing gates | Location in simplified roadmap |
|---|---|
| P01–P06, P11, P15, P17, P20–P22: accepted 12/22 | Retain with original evidence/provenance. No re-execution. |
| P07–P09: actual manifest/settings/profiles | WP2 assembly and pure validation. |
| P10, P12: finance/admission/owner-bound plan | WP2 Decision L/forecast; current headroom again only at paid checkpoint if needed. |
| P13–P14: trust/revocations | WP2 accepted public verification set; execution currency at WP5. |
| P16: three actual credential artifacts/descriptors | WP2 local batch; Gate C-01 retains installed access/readback. |
| P18–P19: complete publication and actual positive acceptance | WP2 package closure; unresolved deployed evidence stays in WP3/WP4. Do not equate synthetic results with actual acceptance. |
| Gate A: A-01–A-13 | Completed items retained; missing configuration inputs close in WP2. A-11/A-12 paid session/signature particulars finalize at WP5. |
| B-01–B-04 and C-01–C-04 | One WP3 infrastructure/provisioning sequence. |
| D-01–D-03; D-08 | WP4 zero-call deployed smoke; monitor capacity throughout WP4/WP5. |
| D-04–D-07 | WP5 conditional paid checkpoint and five intended calls, with output-specific reviews. |
| E-01–E-02 | Baseline recovery preparation and final reconciled stopped/off-disk backup. |
| E-03 | Retain basic isolated restore/disabled restart; defer extended reboot/rollback/fault campaign. Original E-03 remains PARTIAL until its full criteria are met; any revised 19B completion criterion needs explicit owner acceptance. |
| E-04 | End-of-window deallocation/residual inventory; delayed invoice reconciliation in offline closure. |
| A0–A6 independent approval gates | A0 scope unchanged; A1/A2 activation checkpoint; A3/A4/A5 paid checkpoint with separate meanings; A6 output release and eventual scope acceptance, no public launch. |

The assessment recommends reducing procedural acceptance requirements, not retrospectively
marking old gates PASS. This report does not supersede an existing executable procedure or
authorize operations. Reconcile only the affected runbook/acceptance text in the next task.

## Estimated operator effort

These are bottom-up planning estimates of **manual shell command launches**, not observed
counts or subprocess totals. The baseline is the remaining fragmented handoff applied once;
it excludes completed WP1/WP2.1, historical diagnostics, broad regression reruns and optional
infrastructure deletion. Browser actions and reviewers' work are additional in both cases.
The simplified target needs a thin consolidated handoff; it is not an existing complete CLI.

| Remaining work | Before | Target after |
|---|---:|---:|
| Missing input/plan/config assembly | 8 | 3 |
| Financial acceptance/calculation/publication | 9 | 3 |
| Public trust/revocation handoff | 4 | 1 |
| Three credential preparations/transfers | 8 | 3 |
| Infrastructure/disk/artifact/data/authority provisioning | 15 | 7 |
| Deployed zero-call smoke and basic recovery | 10 | 5 |
| Final binding/two permission artifacts/paid transition | 8 | 5 |
| Reconciliation/backup/deallocation/offline closure | 10 | 5 |
| **Total** | **72** | **32** |

Central estimate: **40 fewer launches, about 56% reduction**; allow roughly ±25% for
environment-specific command granularity and a required storage/egress correction. This is
an engineering target, not a demonstrated saving. Batching actually removes repeated entry,
sessions and checking of unchanged inputs; merely hiding the same work in a shell loop
does not count as simplification. Failure/repair or a second activation can increase counts.

Authorization interactions can fall from an estimated **12–16 separate handoffs to three
bounded sessions**, including the two explicit checkpoints in the Azure session. At least
**nine core approval groups remain before and after**: configuration/custody publication,
Decision L finance preparation, credential descriptor acceptance, trust/revocation acceptance,
A1 infrastructure spend, A2 access/network, A3 processing, A4 paid spend, and A5 execution.
A5 still produces **two** distinct signed artifacts: Documents synthesis+question (at most
four calls) and Chat (one). Four Documents quality findings (two digest, two answer) remain;
Chat output also gets the accepted operator review. Independence and genuine acceptance
are preserved even when several approvals occur in one session. Budget preparation and
spending approval may share reviewed evidence but are not the same decision.

## Financial simplification

**Conservative prospective budgeting is proportionate; exact invoice matching is not a
precondition to these few calls.** Production can consume an honestly approved prospective
EUR catalog: specify its budget basis, model/category/unit, approval/effective date, source
quote, FX/rate uncertainty allowance and expiry/change triggers in the existing decision
record. Mark it explicitly as a budgeting estimate, including the resulting local settlement
amounts. Preserve historical settlements/catalogs unchanged. Never assert the estimate is
a verified invoice tariff or set `pricing_applicable=true` under the old meaning merely to
satisfy the current operator helper. The runbook's invoice-specific applicability condition
needs a small explicit revision; no production schema change is demonstrated necessary.

The accepted aggregate remains **EUR 5**, shared across historical/current domains, with
no second allowance. Assign only a prospective suballocation to BOTH owner and tenant;
use ordinary `QuotaPolicy`, not the evaluation overlay that substitutes EUR 5. In the
existing decision record subtract applicable spend, conservatively bounded unresolved
differences/exposure and other allocations before assigning the remainder. Owner/tenant
limits cover the same activity, not two additive allocations. Exclusivity/coordination
across domains is necessary because separate SQLite ledgers do not share an atomic cap.
Known unpriced uncertainty can receive an accepted conservative reserve; unknown execution,
missing usage, unexplained active obligations or unbounded exposure cannot be waived.

Keep the current source-derived **five intended calls** and the production pilot's
**seven-call capacity forecast**, 194,800 reserved input+output tokens. Chat's inclusive
input bound is 25,000, other calls 24,800, outputs 3,000 each. The old conditional seven-call
model maximum is EUR 0.2018492751022784; proposed EUR 0.202 has only about 0.075% margin
and is unsuitable as an uncertainty cushion. It was never approved. Recalculate with the
accepted prospective upper rates and use deliberate headroom inside the same EUR 5;
this assessment approves no new rate, policy or ceiling. Tax/network/fixed contingencies
remain explicitly itemized, not silently described as token charges. The proposed EUR
0.34846 total is likewise conditional and unapproved; infrastructure has separate authority.

Production caps estimated catalog cost and tokens/calls, not the provider invoice itself.
To protect the real aggregate, require a credible conservative exposure bound for this
model/category, coordinated consumers and no further calls after an unknown result. If no
defensible bound exists, the paid checkpoint stays closed. Delayed billing review remains
necessary, but can happen offline. Microsoft's [Retail API documentation](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices)
also distinguishes non-USD budgeting estimates from USD retail pricing.

## Azure cost and minimum infrastructure

Minimum for this implementation: existing private D2s_v4 VM during the window, OS and
durable local data disk, private SSH/Tailscale/TLS ingress, explicit outbound connectivity
for identity/provider traffic, the pinned five containers (API/runner, UI, gateway, Redis,
Chroma), baked CPU embedding/reranking models, and one protected off-disk recovery copy.
Use the existing Foundry deployment; no GPU VM, local vLLM, AKS, managed Redis/Chroma,
new Bastion/load balancer or second inference platform is required. Existing providers,
LangGraph, RAG and streaming boundaries remain unchanged.

The 24 November retail observations were USD 0.107/hour VM, USD 0.045/hour NAT,
USD 0.005/hour NAT public IP, and USD 4.80/month for each 64-GiB disk. At 730 hours,
**NAT+IP ≈ USD 36.50/month; disks ≈ USD 9.60/month; retained idle subtotal ≈ USD
46.10/month**, excluding operations, traffic, backups and other existing resources.
An always-allocated VM adds about USD 78.11/month. These are arithmetic illustrations
using dated retail rates, not December account costs, tax/FX or invoices.

| Recommendation, in priority order | Consequence and restoration effort estimate |
|---|---|
| Keep VM deallocated until WP2 and reviewers/custodians are ready; verify at next authorized inventory and every closure | Stops compute billing; preserves disks. Restart/access/health typically 10–30 minutes, subject to Azure capacity. Guest shutdown alone is insufficient. [Azure billing states](https://learn.microsoft.com/en-us/azure/virtual-machines/states-billing). |
| If deployment will remain paused, separately approve removal of exact dedicated NAT and its public IP after dependency review; recreate only for a booked window | Largest identified idle saving, about USD 36.50/month at dated rates. Detaching NAT alone saves no resource-hours. Private subnet has `defaultOutboundAccess=false`: removal breaks identity/provider and potentially Tailscale/management connectivity. Recreate/associate/verify egress and access: allow 30–60 minutes; replacement IP may require allowlist review. [NAT pricing](https://azure.microsoft.com/en-us/pricing/details/azure-nat-gateway/), [explicit outbound connectivity](https://learn.microsoft.com/en-us/azure/virtual-network/ip-services/default-outbound-access). |
| For a near-term deployment, retain NAT through that window and remove afterward if idle time warrants | Avoids a network redesign on the critical path. No assumption that public IP removal or default outbound access is an acceptable shortcut. A cheaper egress design is a later separately assessed option, not required now. |
| Retain the two existing disks through first validation and essential backup; review retention by the existing 24 December deadline | About USD 9.60/month capacity at dated rates. Deallocation does not eliminate storage charges. SKU downgrade can reduce I/O performance and needs measured workload review; deleting/recreating OS/data could take hours and risks state loss. Do neither before verified off-disk recovery and specific approval. |
| Keep AKS stopped and exclude it from deployment; inspect its residual dependencies only in the later scoped cost inventory | Assess node disks, load balancers/public IPs, private endpoints, snapshots, registry/log storage and any managed cache charges independently. Do not assume stopped AKS makes associated resources free. Start may take tens of minutes; deleting/rebuilding may take hours and requires retained IaC/state. [AKS start/stop constraints](https://learn.microsoft.com/en-us/azure/aks/start-stop-cluster). |
| Retain required networking, identity/provider service and minimal backup; identify genuinely unused managed Redis/private endpoints and other legacy services for separate disposition | VM uses local Redis/Chroma, but other users/dependencies must be excluded before removal. Savings unquantified without current meters. Recovery can require service recreation, private DNS/access repair and data restore: hours rather than minutes. |

Restoration times are planning allowances, not measured recovery claims. No Azure resource
was queried or modified in this assessment; no deletion authorization is implied. NAT
resource-hours continue even without attachments or traffic, per the cited current pricing
FAQ. If postponement is likely to outlast the preparation work, prioritize a separate scoped
NAT/IP disposition decision rather than spending more days refining sub-euro token forecasts.

## Explicit deferrals, risks and immediate next task

Defer exact invoice/FX reconciliation (risk: final cost variance; retain conservative reserve
and delayed review), extended recovery/fault campaigns (risk: reboot/rollback/repair behavior
not fully proven; retain basic tested restore and stop on state uncertainty), load/concurrency/
long-run evaluation (risk: capacity known only for the selected workload), external-user
study and historical Phase 17 review closure (risk: no broader usability/semantic acceptance),
public/multi-tenant launch/compliance expansion (risk: no such readiness claim), infrastructure
redesign and GPU/vLLM/AKS deployment (risk: scale/portability beyond this VM remains unvalidated).
None is a reason to waive the active production guards or required reviews of new outputs.
Broader 19B completion claims must either satisfy original criteria or explicitly accept the
specified reduced scope; this assessment does not silently amend them.

**Immediate next implementation task: consolidate the existing WP2 handoff into one thin
operator entry point, with a prospective-budget Decision L option and one final configuration
readback.** Reuse production models/planning/forecast and existing protected-file/receiver
validators; consume accepted evidence instead of restarting history acquisition. Preserve
current restrictive validation and error handling; explicitly revise only the procedural
invoice-proof/full-default-review requirements discussed here. Keep existing custody
domains/references, independent acceptance and partial-output reconciliation; introduce no
new register, framework, dependency or WP subdivision. Add focused tests only for changed
handoff behavior. Actual protected execution remains a later explicitly authorized activity.

The shortest practical path is **accepted consolidated WP2 package → one private deployment
and zero-call acceptance → basic recovery proof → final finance/source/signature checkpoint
→ three synthesis calls → digest reviews/publication → one document question and one RAG
Chat → settlement/backup/deallocation → offline held-output and billing closure**. Have
reviewers available before activation; deallocate rather than extend a window while waiting.

## Assessment validation and review

Only this report and its clean supplied-prompt copy are added. No production code, existing
WP2.3 file, dependency, test or operational record is changed. Review checked gate coverage,
startup versus paid prerequisites, forecast versus permission, cross-domain allocation,
signature/resource separation, real review guards, egress and recovery consequences. A
separate final content review checked public-safe content, relative links, scope and Git
state. Both new documents pass whitespace checks; all seven relative links resolve; a
private-key/token-pattern scan found no matches. SHA-256 comparison confirms all five
pre-existing untracked files are byte-for-byte unchanged. `git status --short` shows seven
untracked files (the original five plus these two documents). `git diff --stat` and the
staged diff are empty; untracked documents were reviewed with `git diff --no-index`.
No pytest, compilation, Docker build or regression campaign was run: this is a documentary
assessment, and the task explicitly excludes broad testing. Prior test counts are not new
validation. No diagnostics, recovery execution, activation, inference, resource mutation,
financial-limit change, staging, commit or push occurred. Operational status remains the
accepted baseline; proposed simplification is not an operational PASS.
