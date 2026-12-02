# Phase 19B WP2.3 — consolidated financial preparation continuation

2 December 2026. **WP2.3 PARTIAL: actual Part 1 interrupted; original session closed
unsuccessfully (operator reported). Revised policy accepted; the authorized offline recovery
also stopped. Input diagnostic passed, precise prompt markers accepted and one fresh
instrumented offline session subsequently advanced to HISTORY_INSPECTION and stopped.
Actual diagnostics confirmed the admission SQL extraction defect; it is now corrected with
exact production schema validation retained. No recovery rerun is requested. Roadmap
simplification is next; recovery closure, Decision L and financial publication remain pending.**
Earlier sections are chronological evidence; the final confirmed-cause correction supersedes
earlier diagnostic-pending status and test totals. The blanket observation expiry remains
withdrawn. Operational Gate A remains
BLOCKED. WP2 Stage 1 remains **12/22**, reflecting the supplied actual WP2.1 completion;
no additional actual gate is closed by synthetic tests.

## Authorization and baseline

The operator explicitly authorized one Part 1 session of at most 30 minutes: specified
read-only management/billing queries, exact allowlisted historical databases and completed
WP2.1 package/reference reads, and one new object-only planning rehearsal. That is actual
**authorization evidence**, not evidence the session ran. Actual operations must run in the
operator's private terminal; Codex has opened no actual protected record or Azure account.
Decision L and Part 3 financial publication remain unapproved. The subsequent request for
a complete executable command is implemented in [the driver](../../../scripts/phase19_wp23_part1.py)
and [the operator guide](../../operations/phase_19_financial_preparation.md).

Read-only Git checks established master at exactly
`625d8a4cf9c26614bffdb2bcdeb3242a40dba3e3`, clean initial working tree and empty staging
index. Repository AGENTS.md was read. The GitHub connector independently retrieved
[Actions run 46522759607](https://github.com/Susanta2025-lab/estudio-polymind-llm-orchestration/actions/runs/46522759607):
master, matching SHA, completed/success, started 2026-11-30T22:01:14Z, updated
2026-11-30T22:09:56Z, elapsed 8m42s. No workflow was triggered.

WP1 A–J and Decision K are retained as accepted operator evidence. The supplied WP2.1
session ran from 2026-12-01T00:19:17.621983Z to completion at 00:19:18.129483Z,
before its 00:49:17.621983Z deadline. Enrollment/owner/source validation, exclusive
publication, package readback, separate integrity register/readback and unchanged inputs
passed; the pending marker was removed. SourceApproval expiry is 2026-12-31T23:59:59Z;
retention review remains Phase 19C closure or approval expiry, whichever is first. This
continuation neither reissues that approval nor repeats enrollment/source publication.
The retained register establishes local continuity, not independent off-device signing.

## Focused current pricing evidence and its limits

Microsoft's [Foundry model announcement](https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/introducing-openai%E2%80%99s-gpt-5-4-mini-and-gpt-5-4-nano-for-low-latency-ai/4500569)
publishes Standard Global GPT-5.4 mini USD rates per million tokens of **0.75 input,
0.075 cached input and 4.50 output**. The current [Azure OpenAI pricing page](https://azure.microsoft.com/en-us/pricing/details/azure-openai/)
identifies GPT-5.4 mini Global separately from Data Zone, batch and priority categories;
the retrieved page renders numerical prices as placeholders. No published USD change was
found. The launch table itself is not a dated December subscription price sheet.
The previously observed Spain Central GlobalStandard/model-version binding remains
historical until the operator's current management receipt confirms it.

Microsoft's [reasoning documentation](https://learn.microsoft.com/en-us/azure/ai-foundry/openai/how-to/reasoning)
includes reasoning in billed output and in max_completion_tokens. Production adapters
validate reasoning as a subset of completion usage, so it is not added twice. Reservations
assume full uncached input; cached rates do not reduce the worst-case envelope.

The [Retail Prices API documentation](https://learn.microsoft.com/en-us/rest/api/cost-management/retail-prices/azure-retail-prices)
distinguishes USD retail prices from non-USD budgeting estimates. Actual public queries
were attempted, without account access: the filter serviceName='Azure OpenAI' plus
meterName containing '5.4' returned Count=0/no next page for USD and EUR. That establishes
no matched meter under that filter, not missing pricing. A narrower Spain Central/5.4
query received HTTP 429; its loop stopped before the EUR request. No successful exact
meter/effective-date response was obtained. No retail EUR figure is promoted to billing.

The [MCA FAQ](https://learn.microsoft.com/en-us/azure/cost-management-billing/microsoft-customer-agreement/microsoft-customer-agreement-faq)
explains the upcoming month's Microsoft conversion using rates captured before the prior
month ends, and warns that Retail API conversions need not reconcile to invoices. An
actual December Microsoft conversion, applicable agreement/discounts and subscription
terms are therefore still missing. A generic FX quote was not substituted. The November
catalog can remain unchanged if genuine current applicability and prospective acceptance
are established; no calendar-only catalog rename is proposed.

The Part 1 command checks December usage records for exact model/category/unit/USD/EUR/
Microsoft exchange-rate date evidence. Empty or unsupported records yield NOT_ESTABLISHED
or an explicit ambiguity, never a manufactured rate. If the record is unavailable, the
financial custodian must supply separately authorized applicable billing evidence before
Decision L can close pricing. No actual approved catalog was created here.

## Historical obligations and calendar reconciliation

The supplied historical aggregate observations remain 21 settled reservations, zero
outstanding/active admissions, 37,960 input and 17,686 output tokens, local settlement
EUR 0.096622438888586624 and Azure observation EUR 0.09700345616948707. The historical
EUR 0.000381017280900446 difference remains unresolved; it is not erased or called a
reconciliation. These values are not December observations.

Production GovernanceLedger.reserve, governance.evaluation.impact and pilot forecast
use UTC day/month boundaries from the reservation's created timestamp. November settled
rows remain historical; they do not consume December's monthly bucket. Released rows
still count against rolling requests. RESERVED/ADMITTING/STARTED/UNKNOWN obligations
survive periods and retain tokens/cost. Rolling 86,400-second requests can cross midnight.
Provider billing arrival time does not rewrite a November local reservation date. Delayed
November charges remain November exposure subject to final reconciliation, rather than a
fictional new December token debit or refund.

Current actual counts, owner/tenant headroom, rolling/daily/monthly consumption and provider
activity remain **not observed**. The operator command opens only existing approved files
with mode=ro/immutable=1 and query_only=ON, verifies committed SQL/user_version/integrity,
rejects journal sidecars and requires quiescent custody. It reuses production impact and
forecast on snapshot ports, never production constructors or migration functions. Complete
input bytes and metadata are checked before/after inspection; pinned inputs/references are
rechecked throughout the session. UNKNOWN or unfinished work is reported as a blocker;
no automatic release or refund occurs. The exact existing evaluation binding verifies the
historical paths/provider key/policy, not a new domain allowance.

Azure queries are bounded GETs against only the named subscription/account/deployment,
its deployments collection, and exact-resource November/December Usage Details. Each
CLI invocation is limited to 30 seconds with a bounded 2 MiB pipe reader; collections
permit at most 10 pages/10,000 rows, rejecting scope/filter changes and incomplete
continuations. The committed historical report establishes Consumption API 2024-08-01;
it does not retain the old literal URL. Resource/date filter acceptance is therefore
verified operationally, not falsely described as a reproduced old request. Unsupported
filters remain blockers, with no silent broadening/export. Raw responses remain private.

[Microsoft's ingestion guidance](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/understand-cost-mgt-data)
reports typical MCA/EA availability within 8–24 hours and PAYG up to 72 hours; current
costs remain estimates. An empty December response is explicitly EMPTY_NOT_ZERO_NOT_FINAL.
Other clients can share one deployment; deployment inventory alone is not exclusivity proof.
Current consumer coordination and prospective exclusive use require custodian acceptance.

## Production workload and financial findings

Inspected the directly relevant source/configuration/source-approval/VM guides, evaluation
policy, Stage 1/readiness reports, Phase 17G and v11 governance/execution evidence and
existing preparation tests. Consumers inspected include governance ledger/evaluation/
execution/migration; admission/structured/provider/streaming boundaries; Phase 19 runtime
and private file utilities; pilot models/intake/service/scheduling/execution; extraction,
object storage, structural/chunk planning, sizing, managed rendering/workflow, analysis;
and governed Chat, graph/routing/prompts/memory/publication retrieval. No application,
policy/schema, dependency or deployment implementation was changed.

The exact-source synthetic reconstruction uses production intake/build_plan, managed
profile binding, actual leaf rendering and complete-child sizing. It derives one native
unit, 22 blocks, one analysis chunk, one structural and one root reducer, three managed
calls and five durable steps. Leaf input estimate is 11,457; each reducer's conservative
input bound is 14,190. Each managed stage still has a 24,800 inclusive input cap
(24,600 canonical envelope plus 100 overhead and 100 safety), 3,000 output, 28,000 context,
7,000 complete-child bytes, 10,000 raw/canonical response bytes, 26,192 HTTP-envelope bytes,
256,000 managed request bytes and 60 seconds. All four stages explicitly use prompt 11,
generation/2 and Azure strict JSON schema. These are **synthetic** results. The actual
owner/document plan is not reconstructed until the operator runs the command.

Pilot.start forecasts planned synthesis plus all three permitted questions: six calls
for this shape, although only one question is intended. Separate Chat adds a seventh
capacity slot. Seven capacity calls authorize no unused questions or extra Chat attempt.
Document analysis independently caps its complete canonical request to 24,600 +200 input,
3,000 output, JSON-object contract and 12,000 response bytes/80,192 derived HTTP envelope.
No retrieved citations can produce a deterministic answer without a provider call.

Chat's prior 24,800 inclusive-input assumption is not enforced by production. ChatProvider
creates a request with the trusted literal system string, graph prompt data and empty
schema. GovernedExecution estimates complete canonical JSON bytes plus margins, and
rejects estimate+output above context before ledger reservation/provider dispatch. With
28,000 context/3,000 output this permits **25,000 inclusive input**, or <=24,800 canonical
envelope bytes. Tests prove 25,000 reaches reservation and 25,001 is denied. A separate
test invokes actual ChatProvider streaming construction and observes exactly one bounded
answer request, without a provider. The graph selects one terminal branch; keyword model
selection/local embeddings/reranking do not add answer inference. The additive streaming
adapter is distinct from managed and analysis contracts and has no inference retry loop.

Retrieval returns <=8 hits; generation includes <=3 records, each <=4,096 characters.
History bounds message count (candidate six), not aggregate bytes, and Chat query lacks a
separate character field limit beyond the request-body boundary. Unicode escaping and
all system/history/retrieval/query/schema overhead count in the final estimate. Oversize
fails; content is not silently shortened. A later empty allowed history and reviewed RAG
query should be verified before use. No such Chat session/permission is created now.
Chat claims permission before the context check; a rejected oversize attempt may consume
permission with zero provider calls. No automatic replacement is permitted. Using 25,000
avoids depending on an unavailable tighter production input cap.

At Decimal precision 60, **conditional on the existing November EUR tariff**:

| Workload/envelope | Input / reserved output | Maximum model EUR |
|---|---:|---:|
| Managed stage or document question | 24,800 / 3,000 | 0.0288163741640344 |
| Separate Chat | 25,000 / 3,000 | 0.0289510301180720 |
| Three managed calls | 74,400 / 9,000 | 0.0864491224921032 |
| Five intended calls | 124,200 / 15,000 | 0.1442165267742096 |
| Six-call mandatory pilot forecast | 148,800 / 18,000 | 0.1728982449842064 |
| Seven-call capacity | 173,800 / 21,000 | 0.2018492751022784 |

Proposed **unapproved** dedicated allocation is EUR 0.202 for both owner and tenant;
model margin without other applicable scoped consumption is EUR 0.0001507248977216.
Ordinary policy proposal: seven requests/86,400s, interactive/background concurrency one
each, 28,000 outstanding tokens, 194,800 daily/monthly tokens and EUR 0.202 monthly model
cost. Production policy.select must return the approved base limits; no evaluation overlay.
The historical overlay replaces base limits with fixed EUR 5 and cannot express this cap.

The SAME aggregate EUR 5 subtracts current-period conservative exposure, other accepted
allocations and this new prospective suballocation. The candidate validator rejects another
EUR 5, aggregate over-allocation, uncertain obligations and inadequate scoped forecast
headroom. No second allowance is created. Current real exposure remains unknown. Limits
are not reset, cloned or activated. The separate register/exclusive use are operational
controls; identical provider keys across SQLite domains do not create shared atomicity.

Proposed conservative extras are 23% of the EUR 0.202 model allocation (EUR 0.04646),
EUR 0.10 tax-inclusive network contingency and zero incremental fixed cost **in this
packet**, totaling EUR 0.34846. These are assumptions awaiting actual custodian acceptance,
not verified tax treatment or a statement that infrastructure is free. Infrastructure
expenditure remains separately authorized. No contingency is hidden in token prices.
No historical EUR 0.242439068182 ceiling was reused. Money accepts <=12 fractional places;
an over-precision ceiling is rejected, never rounded upward into permission.

## Timing, stop and execution boundaries

(N-1)*61+60 is an assumed scheduled call envelope with exact serial starts and full
60-second calls: synthesis 182s, five intended 304s, six forecast 365s, seven capacity 426s.
It is not a minimum, guaranteed completion time or full evaluation deadline. Runner pilot
admission requires idle plus last start+61; Chat spacing remains an explicit operator
requirement. Deterministic work/scheduling can extend elapsed time.

Keep synthesis budget 600s, job lease 120s, one attempt and default pilot session 3,600s.
Independent digest reviews (two accepted), answer review, question and Chat authorization/
authentication lifecycles and recovery runway are separate. Before each future call require
60 seconds plus remaining admitted work/runway in every applicable source/session/permission/
authentication/workflow window. Final windows remain WP4/WP5 acceptance; none were invented.
Stop on identity/integrity mismatch, quota/money breach, unknown usage/reservation, invalid
or oversize/schema response, extra unapproved call or insufficient remaining window. No
retry, fallback, probe, automatic refund/replacement permission or extra attempt.

## Protected procedure and evidence classification

The complete executable command is:

```bash
python -I -B scripts/phase19_wp23_part1.py
```

Its hidden local confirmation restates the bounded authorization, quiescence/trusted custody,
new evidence directory and sanitized aggregate disclosure. Private prompts request only
existing allowlisted paths and the exact subscription; owner identities, quota keys and
integrity references are derived locally, never requested in chat. Network denial is
installed/verified before local protected record reads. Management evidence remains a
separate deliberately authorized lane. The command emits one fixed sanitized receipt and
retains private evidence/plan references in the new 0700 directory. Error output is closed,
with a fixed stage label; no raw exception, account response or path is printed. Partial
results retain a pending marker. No financial approval/publication is performed by Part 1.

The separate tested Part 3 publisher supports exactly eight financial filenames, not an
extension of the runtime/source publishers: pricing.json, quota.json, admission.json,
binding.json, decision.json, continuity.json, plan.json and bounds.json. It requires a
genuinely accepted complete-set fingerprint/reference and separate publication authorization,
revalidates production schemas, uses no-replace links, file/directory-descriptor fsync,
exact readback and separate integrity.json custody. Pending/partial/two-link results are
preserved. It claims no multi-file atomicity. Final independent closure and unchanged-input/
deadline acceptance remain mandatory even if a marker was removed. It has run on synthetic
records only; no actual financial package or protected publication receipt exists.

Actual evidence here: baseline/GitHub reads, public Microsoft research and operator's
Part 1 authorization. Prior WP2.1 completion is operator-supplied actual evidence, preserved
with its provenance. Current plan, schema, publication, quota/cost and command test results
are synthetic. No actual current account observation, private identity/hash, actual plan
reference, financial configuration or custodian acceptance was supplied to Codex.

## Verification, self-review and separate pre-commit review

The new automated scope has 72 cases. A compatible non-root disposable container tests
all 72, including the actual `python -I -B` command through a pseudo-terminal, hidden
confirmation/path inputs, fake executable Git/ARM transports, real protected file checks,
actual directory fsync, kernel socket denial and automatically printed receipt. This is
not a live Azure test. Fake only the external account/Git responses for that subprocess;
the normal working-tree baseline was verified independently as described above.

The host sandbox intentionally fails production ancestor checks; ordinary host fixtures
substitute only a disposable synthetic directory boundary and separately assert production
rejection. The container uses unchanged production guards at UID/GID 10001, read-only
public-only source, no network/capabilities/new privileges, dedicated 0700 tmpfs for synthetic
records and a separate executable fixture mount for fake Git/CLI binaries. No dotenv,
operational record, credential or Git metadata is copied/mounted. No image is rebuilt or
removed; the accepted local immutable application image is reused. This proves supported
local preparation filesystem behavior; it does not prove a future remote durable state disk.

Coverage includes approved production financial schemas, Decimal precision, effective ordinary
policy selection, duplicate allowance/aggregate budget/overlay rejection, UTC rollover and
released/UNKNOWN behavior, owner/source/register/key/active/recent-call mismatches, private
input preservation, timer expiry/rollback, exact planning/sizing, missing financial/publication
authority, duplicate JSON and ambiguous pricing, bounded CLI timeout/output/page/scope behavior,
empty/incomplete billing, safe destination/reuse rejection, partial publication/reference/fsync/
readback faults, closed error projection, inherited configuration removal and no source reissue
or production constructors. The real command's receipt excludes private identity/path/key/hash
strings and reports zero local connect/DNS/bind attempts and zero provider calls.

The aggregate container pytest harness separately encounters **one denied urllib3 IPv6
capability bind probe** while importing an existing provider-factory dependency. This was
identified by its public source stack, not hidden or called an inference request. It made no
connection; Docker networking is disabled and the audit raises before bind. The actual command
subprocess's post-management kernel-isolated phase reports all three counters zero. Host runs
also deny AF_INET/AF_INET6 socket creation with inherited seccomp and deny/count DNS/connect/
bind; their audit counters are zero, with two separately identified denied isolation self-checks.

Exploratory results are not final success claims: the first new driver fixture had eight
setup errors from an SQL placeholder-count typo (59 other cases passed); correcting that
fixture produced eight passing driver cases. The first container attempt including executable
fixtures had two failures/70 passes because its protected-record tmpfs was no-exec. Executable
stand-ins were moved to a separate dedicated executable fixture mount, preserving the no-exec
record mount and all production file/network checks. A subsequent complete container run
passed 72. Earlier overlapping 47/52/58/59-case and 99/172/173-case runs are not added.
Final command outcomes are recorded below.

Implementation self-review corrected complete-envelope Chat bounds, preserved strict provider
boundaries, scoped UTC conversion in financial calculation, effective headroom after actual
consumption, monotonic/deadline/unchanged-input checks, current versus historical rate evidence,
partial result preservation and test umask restoration. New financial files have their own fixed
publisher; source/runtime inventories are not extended. No production correction was necessary.

Separate pre-commit review covers every new file for secrets, dotenv/key material, private
identities/hashes/paths, debug/temp artifacts, stale TODOs, dead code, dependencies, links and
unintended API/security claims. All fixture identities/keys/hashes are explicitly synthetic;
the public historical catalog/source/commit identifiers originate in supplied evidence. No
actual protected value is in Git. Existing historical documents and application files are
unchanged. No dependency, production policy/schema, architecture, Dockerfile or Compose change
was made. No production/VM/cluster/service test or hosted CI run is required for this procedure.

## WP2.3 acceptance gates

| Gate | Result | Actual evidence / limitation |
|---|---|---|
| F01 | PASS | Exact baseline/CI independently verified; supplied actual WP2.1 evidence preserved |
| F02 | BLOCKED | Public USD evidence researched; actual December EUR applicability/acceptance missing |
| F03 | BLOCKED | Part 1 authorized; actual current account/authority receipt not supplied |
| F04 | BLOCKED | Production rollover semantics tested; current actual rows/period reconciliation pending |
| F05 | BLOCKED | No Decision L or genuine prospective allocation acceptance |
| F06 | BLOCKED | Ordinary selection proven synthetically; no actual accepted QuotaPolicy prepared |
| F07 | BLOCKED | Admission/binding implementation tested; actual protected binding receipt pending |
| F08 | BLOCKED | Actual command ready; actual owner-bound source-plan receipt not returned |
| F09 | BLOCKED | Production workload/Chat bound verified, actual plan/profile acceptance still missing |
| F10 | BLOCKED | Corrected conditional envelopes fit proposal; actual current selected limits not accepted |
| F11 | BLOCKED | Costs/contingencies/timing proposed, not genuinely accepted |
| F12 | BLOCKED | Synthetic publisher/readback proven; actual publication neither authorized nor performed |
| F13 | BLOCKED | No history mutation; current actual continuity/obligation evidence still pending |
| F14 | PASS | No prohibited production initialization, VM activation, signing, source transmission or inference |
| F15 | BLOCKED | Operational financial receipt and actual WP2.2 financial handoff incomplete |

**2 PASS, 0 FAIL, 13 BLOCKED.** Passing synthetic tests does not close actual gates.

## Updated WP2 Stage 1 gates

This reconciles the old committed report's 9/22 with the supplied WP2.1 operational
completion, without editing that historical report or inventing a new session.

| Gate | Status | Current interpretation |
|---|---|---|
| P01 | PASS | Exact current baseline/empty index and read-only hosted evidence |
| P02 | PASS | Existing historical documents preserved; no actual protected historical mutation |
| P03 | PASS | Accepted WP1 A–J retained |
| P04 | PASS | Genuine WP2.1 source decision/expiry/retention supplied by operator |
| P05 | PASS | WP2.1 actual enrollment/tuple/canonical-owner continuity operator receipt |
| P06 | PASS | WP2.1 actual source publication/readback/separate register operator receipt |
| P07 | BLOCKED | Actual complete RuntimeManifest not prepared |
| P08 | BLOCKED | Actual complete explicit runtime settings/bindings not assembled |
| P09 | BLOCKED | Candidate profiles verified; actual accepted configuration absent |
| P10 | BLOCKED | Current approved tariff/financial allocation and package absent |
| P11 | PASS | Continuity checklist retained; independent future Gate C review still mandatory |
| P12 | BLOCKED | Actual shared binding/headroom/owner-bound plan receipt pending |
| P13 | BLOCKED | Actual public execution trust comparison/publication pending |
| P14 | BLOCKED | Authoritative revocation inventory/custodian/publication pending |
| P15 | PASS | No historical consumption-marker access/mutation |
| P16 | BLOCKED | Actual credential artifacts/descriptors/independent acceptances pending |
| P17 | PASS | Previously accepted nonsecret Compose preparation retained; no redundant parse/deployment |
| P18 | BLOCKED | Complete actual protected package/permissions/readback not established |
| P19 | BLOCKED | Actual positive operational/integrated acceptance absent |
| P20 | PASS | No initialization/activation/signing/transmission/provider execution |
| P21 | PASS | Time-sensitive refresh and independent authorization boundaries retained |
| P22 | PASS | Public-safe report, tested executable handoff and explicit unresolved gates |

**12 PASS, 0 FAIL, 10 BLOCKED.** P10/P12 can advance only on actual operational evidence;
14/22 is not claimed. P07/P08/P09/P18/P19 remain independent incomplete requirements.

## Next operator action and WP2.2 dependencies

Run the single command in the private existing environment and return only its printed
sanitized JSON. Do not send private evidence files or paste paths/hashes. Part 1 authorization
is already granted; the driver's local phrase confirms its bounded scope rather than asks
for renewed conversational permission. No actual completion is inferred from that grant.

After reviewing the actual receipt, present Decision L using actual applicability, exposure,
headroom and source plan, plus prospective allocation, contingencies and exclusivity. Missing
current billing/FX, ambiguous consumers or unresolved obligations remain blockers. Obtain
genuine financial acceptance and separately bounded publication authorization before Part 3.
No automatic passage from the receipt to approved financial records or paid authorization.

WP2.2 still needs the actual accepted financial set, explicit Settings/profiles/source-plan
cross-bindings and disabled RuntimeManifest; public trust/revocations, artifact-specific
credential/descriptor custody and integrated completeness remain their existing lanes. No
full runtime configuration or authority initialization occurs here. WP2 Stage 2 has not
started. Later refresh pricing/FX/calendar, delayed charges, all obligations/shared consumers,
source validity/identity/nonwithdrawal, exact provider policy/binding and remaining review/
recovery windows. Gate C independently reviews continuity before future initialization.
WP4 and distinct final A3/A4/A5 still precede any paid source transmission. No next phase starts.

## Final validation and exact changed-file inventory

| Check actually run | Result |
|---|---|
| Final targeted host pytest | **185 passed, 1 skipped in 22.43s**, exit 0 |
| Complete compatible container procedure scope | **72 passed in 11.63s**, exit 0; includes the real hidden-input CLI subprocess |
| Host network audit | connect=0, DNS=0, bind=0; inherited socket denial verified separately |
| Actual command's synthetic isolated local phase | connect=0, DNS=0, bind=0; two deliberate socket-denial checks verified |
| Aggregate container harness | connect=0/DNS=0; one denied urllib3 import capability bind, explained above |
| External-cache `python -m compileall -q .` | exit 0; no ownership changes |
| Tracked `git diff --check` | exit 0 |
| All five new files `git diff --no-index --check /dev/null <file>` | no diagnostics; expected new-file difference codes only |
| New Python/documentation-block AST and Markdown local links | PASS |
| Production/historical tracked diff | empty; all application and existing evidence files unchanged |
| Full pytest / Docker build / Compose / live Azure / hosted CI | not run; unnecessary or unauthorized for this scoped preparation |

The host skip is the full terminal/production-filesystem subprocess test that requires the
compatible container. That same test passes there, without substituting filesystem safety
functions. Overlapping host/container totals are not summed. Final selected host scope:

```text
tests/unit/test_phase19_financial_preparation.py
tests/unit/test_phase19_protected_preparation.py
tests/unit/test_governance.py
tests/unit/test_evaluation_governance.py
tests/unit/documents/test_pilot_controls.py
tests/unit/test_phase19_bounded_stream.py
```

Exactly five new untracked files are the complete implementation:

| File | Purpose |
|---|---|
| docs/codex/prompts/phase_19b_wp2_stage_1_wp2_3_consolidated_financial_preparation.md | Concise master-prompt/authorization/executable-handoff continuation record |
| docs/codex/reports/phase_19b_wp2_stage_1_wp2_3_consolidated_financial_preparation.md | Current evidence, contracts, calculations, tests, gates, limitations and status |
| docs/operations/phase_19_financial_preparation.md | One ordered session, exact tested callable preparation/publication functions and executable usage |
| scripts/phase19_wp23_part1.py | Operator-only Part 1 command, bounded reads/isolation/planning and automatic sanitized receipt |
| tests/unit/test_phase19_financial_preparation.py | Synthetic regression and real isolated command/TTY/filesystem verification |

Final Git state: master still at the expected SHA, empty staging index, no tracked-file
changes, precisely the five untracked files above. `git diff --stat` and `git diff --cached
--stat` are empty because the additions are untracked; this does not mean no work exists.
Exact short status:

```text
## master...origin/master
?? docs/codex/prompts/phase_19b_wp2_stage_1_wp2_3_consolidated_financial_preparation.md
?? docs/codex/reports/phase_19b_wp2_stage_1_wp2_3_consolidated_financial_preparation.md
?? docs/operations/phase_19_financial_preparation.md
?? scripts/phase19_wp23_part1.py
?? tests/unit/test_phase19_financial_preparation.py
```

No staging, commit, push or remote mutation occurred.

## Required operational status contract

Values distinguish the tested proposal from actual operator preparation. No actual Part 1
receipt has been returned; source-call numbers below are candidate bounds, not actual calls.

```text
PHASE_19A: COMPLETE
PHASE_19B: ACTIVE
PHASE_19C: NOT_STARTED

WP1: COMPLETE
WP2_1: COMPLETE
WP2_3: PARTIAL

DECEMBER_PRICING_APPLICABILITY: BLOCKED_PENDING_ACTUAL_SUBSCRIPTION_EVIDENCE
USD_MODEL_RATES_CHANGED: NO_PUBLISHED_CHANGE_FOUND_SUBSCRIPTION_TERMS_UNVERIFIED
EUR_MODEL_RATES_CHANGED: UNKNOWN
ACTUAL_PRICING_CATALOG_PREPARED: NO
CURRENT_PROVIDER_QUOTA_VERIFIED: NO_ACTUAL_RECEIPT
CALENDAR_ROLLOVER_RECONCILED: PRODUCTION_SEMANTICS_TESTED_ACTUAL_RECONCILIATION_PENDING
HISTORICAL_OBLIGATIONS_PRESERVED: YES_NO_ACTUAL_ACCESS_OR_MUTATION_BY_CODEX
CURRENT_OWNER_TENANT_HEADROOM_VERIFIED: NO_ACTUAL_RECEIPT

FINANCIAL_ALLOCATION_APPROVED: NO
ACTUAL_QUOTA_POLICY_PREPARED: NO
EVALUATION_OVERLAY_PRESENT: NO_IN_PROPOSAL_ACTUAL_DEDICATED_POLICY_NOT_PREPARED
ACTUAL_ADMISSION_POLICY_PREPARED: NO
SHARED_PROVIDER_BINDING_PREPARED: NO_ACTUAL_RECEIPT
ADDITIONAL_MONTHLY_ALLOWANCE_CREATED: NO

ACTUAL_OWNER_BOUND_PLAN_RECONSTRUCTED: NO_ACTUAL_RECEIPT
MANAGED_PROVIDER_CALLS: 3_CANDIDATE_ZERO_ACTUAL
DOCUMENT_QUESTION_CALLS: 1_INTENDED_ZERO_ACTUAL
CHAT_PROVIDER_CALLS: 1_INTENDED_ZERO_ACTUAL
MAXIMUM_INTENDED_CALLS: 5_NOT_AUTHORIZED
REQUIRED_CAPACITY_FORECAST_CALLS: 7_NOT_AUTHORIZED
CHAT_INPUT_BOUND_VERIFIED: YES_25000_PRODUCTION_ESTIMATE_WITH_28000_CONTEXT_3000_OUTPUT
FINANCIAL_MODEL_RESERVATION_CEILING: NOT_APPROVED_CONDITIONAL_SEVEN_CALL_EUR_0.2018492751022784
TOTAL_PROSPECTIVE_EXPENDITURE_CEILING: NOT_APPROVED_PROPOSED_EUR_0.34846
TIMING_REQUIREMENTS_VALIDATED: CODE_SEMANTICS_YES_ACTUAL_WINDOWS_AND_RUNWAY_PENDING

PROTECTED_FINANCIAL_PACKAGE_PUBLISHED: NO
PROTECTED_PACKAGE_READBACK: NOT_RUN_ACTUAL
OPERATIONAL_SESSION_CLOSED: NOT_OBSERVED_ACTUAL_PART_1_AUTHORIZED
HISTORICAL_INPUTS_UNCHANGED: NO_ACTUAL_CODEX_ACCESS_OR_MUTATION_OPERATOR_VERIFICATION_PENDING
PRIVATE_IDENTITIES_DISCLOSED: NO
PRIVATE_DIGESTS_DISCLOSED: NO

PRODUCTION_AUTHORITY_DATABASES_INITIALIZED: NO
AZURE_VM_ACTIVATION_PERFORMED: NO
PRODUCTION_STACK_STARTED: NO
LIVE_EXECUTION_PERMISSION_ISSUED: NO
EXTERNAL_SOURCE_TRANSMISSION_PERFORMED: NO
REAL_PROVIDER_REQUESTS: 0
PAID_INFERENCE_AUTHORIZED: NO

PRODUCTION_CODE_CHANGED: NO_OPERATOR_PROCEDURE_DOCUMENTATION_AND_TESTS_ONLY
TARGETED_VERIFICATION: HOST_185_PASSED_1_CONTAINER_ONLY_SKIP_CONTAINER_72_PASSED
WP2_3_GATES_PASSED: 2
WP2_3_GATES_BLOCKED: 13
WP2_STAGE_1_ACCEPTANCE_GATES_PASSED: 12_OF_22

WP2_2: PENDING
WP2_STAGE_2: NOT_STARTED
OPERATIONAL_GATE_A: BLOCKED

GIT_STAGING_PERFORMED: NO
GIT_COMMIT_PERFORMED: NO
GIT_PUSH_PERFORMED: NO

NEXT_REQUIRED_ACTION: OPERATOR_RUN_TESTED_PART_1_COMMAND_RETURN_ONLY_SANITIZED_RECEIPT_THEN_REVIEW_DECISION_L
```

## Targeted independent-review corrections — before actual operator execution

The operator identified three defects in the initial handoff. This correction supersedes
its driver implementation and test totals above, without reopening WP1/WP2.1 or changing
any operational acceptance gate. No actual protected operation or Azure account query ran.
Only the existing driver, its synthetic test file, the operational guide and this report
changed in this review; the prompt record and all tracked production/historical files remain
unchanged. Branch/HEAD and empty index still match the accepted baseline.

1. Billing acquisition now supports properties.resourceId, properties.instanceId and
   properties.resourceUri. At least one must be present; every supplied value must be a
   string equal to the exact authorized account ID, case-insensitively. Conflicting,
   malformed/null and unrelated identifiers fail the entire query. Top-level usage row.id
   is not an alias. Original date checks, resource-filtered requests, pagination bounds
   and private evidence retention remain intact.
2. A ready receipt now requires the explicit successful historical-capacity forecast status
   and the explicit recognized current-subscription observation status. A denied forecast
   or recent inactive admission yields PARTIAL_WITH_BLOCKERS even when the target, historical
   continuity and tariff observation otherwise pass. The additive CURRENT_TARIFF_ACCEPTED
   field is false in success and error receipts: Part 1 collects observations; genuine
   prospective tariff acceptance remains Decision L. Historical catalog approval is preserved.
3. Management acquisition now uses only standard-library code plus the existing Azure CLI.
   Application-procedure imports and protected local I/O follow successful kernel network
   isolation and its verification. The original 30-minute UTC/monotonic check is maintained
   throughout acquisition, isolation and imports; it does not restart. Consequently the
   new private evidence directory/pending marker is created after isolation/imports, and
   management responses remain in memory until that protected write. Isolation failure or
   an expired/backward clock prevents application imports and protected filesystem access.

Twenty-eight regression cases cover single/agreeing legacy and modern identifiers,
conflicts/malformed/missing IDs, both monthly date boundaries for every alias, blocked
forecasts, observation-versus-acceptance, unrecognized tariff statuses, import ordering,
isolation failure and UTC/monotonic expiry/rollback. Existing successful receipt and closed
error tests also assert that current tariff acceptance is not granted.

| Targeted check actually run on the corrected driver | Result |
|---|---|
| Exact procedure pytest scope on host | **99 passed, 1 skipped in 21.43s**, exit 0 |
| Same complete scope in compatible isolated container | **100 passed in 17.02s**, exit 0 |
| Actual unchanged command through hidden-input pseudo-terminal | PASS within the 100; fake ARM/Git responses, real filesystem checks and kernel isolation |
| Command's isolated local-phase network counters | connect=0, DNS=0, bind=0 |
| Host inherited socket-denial/audit | verified; connect=0, DNS=0, bind=0 |
| Changed Python files compile with external bytecode cache | exit 0 |
| Complete incremental diff self-review and separate pre-commit review | three requested corrections only, associated tests/docs; no protected inputs or dependencies |

The host skip is again the compatible-container terminal test, which passes in the container.
Totals overlap and are not added. The aggregate container test harness still records the
previously explained single denied urllib3 IPv6 capability bind during an unrelated import;
no connection occurs. This is separate from the actual corrected command's verified zero
local-phase counters. No broad readiness assessment or production regression campaign was
repeated. Syntax, links and whitespace checks pass; Git reports the same five pre-existing
untracked WP2.3 files, no tracked differences and an empty index. `git diff --stat` remains
empty because the files are untracked. No staging, commit or push occurred.

The operator command and hidden authorization phrase are unchanged:

```bash
python -I -B scripts/phase19_wp23_part1.py
```

Part 1 is authorized but its actual receipt remains pending. Decision L, financial package
publication and paid inference remain unapproved. WP2.3 remains PARTIAL; F01/F14 only are
PASS (2/15) and WP2 Stage 1 remains 12/22.

## Interrupted actual Part 1 — offline recovery preparation

This continuation consumes the operator's reported actual stop and subsequent diagnostic
results. It does not repeat those protected diagnostics in Codex. The original, independently
reviewed corrected driver stopped at EXISTING_SOURCE_AND_REFERENCE_CONTINUITY; ownership/
permissions, source inventory, all eight reads, source/fragment reference continuity,
canonical owner binding, SourceApproval validity/expiry, and isolated zero network counters
subsequently passed independent read-only reconciliation. The original partial directory
retains management.json (344565 bytes) and .part1.pending, with no reported modification or
retry. The original session is closed unsuccessfully. Its cause remains unexplained.

The existing uncommitted prompt, report, guide, driver and regression tests were inspected.
Read-only Git checks reconfirmed master and baseline
625d8a4cf9c26614bffdb2bcdeb3242a40dba3e3 with the same five untracked files and empty index.
The [committed previous master prompt](../prompts/phase_19b_wp2_stage_1_protected_configuration_preparation.md)
was read directly from that Git object to recover accepted WP1 evidence:

| Decision | Accepted scope, retained as operator-supplied evidence |
|---|---|
| A | Source rights, privacy, local processing, retention and owner authority |
| B | Bounded prior Foundry management inspection |
| C | Source-specific processing |
| D | Read-only historical security, finance and admission inspection |
| E | Exact identity and path continuity comparison |
| F | Dedicated Phase 19 domain, historical continuity and shared-budget safeguards |
| G | Separate forward integrity checkpoint |
| H | Execution trust inspection |
| I | Signer custody, no known revocation and separate signing/verification |
| J | Transition acceptance |

None is reopened or treated as a fresh operational grant. WP2.1 and Decision K remain
complete under the subsequent supplied source-publication evidence; the older master
prompt's pre-WP2.1 absence of SourceApproval does not undo that completion. The prompt
record now also preserves the supplied interruption/recovery constraints.

### Additional failure conditions and evidentiary limits

Individual readability and correct permissions do not prove combined pinning. pin_inputs
checks authorization/mapping cardinality and tuple shape, unique Path values across roles,
role-specific exact integer limits and the filename `.env` exclusion. The driver coalesces
only intentionally shared source/fragment register paths. Other duplicated role paths fail
before any pinning read. It then reads every file again and compares full bytes before
returning, and repeats preservation checks throughout subsequent work. A transient I/O/
permissions change or concurrent byte modification can therefore pass an independent
later diagnostic and still have failed the original invocation. No diagnostic supplied
here proves the combined call's outcome at that earlier moment.

The timer begins after the original local confirmation, before hidden path entry and all
Azure acquisition, isolation and application imports. UTC rollback/deadline and monotonic
negative or >=1800-second elapsed time can fail inside that same stage despite a valid
month-long SourceApproval. The original coarse receipt contains no failed expression.
management.json contains per-page acquisition/completion UTC times but no original start,
deadline or monotonic trace. It cannot prove the original timer passed or explain the
failure retrospectively. Output/input separation, exact register/record parsing and
stage-local I/O/interruption remain other possibilities where independent implementations
or observations at a later time differ. These are conditions to cover, not diagnosed causes.
Later historical SQL/schema/binding/principal/quota/obligation and object-plan checks had
not yet run; their outcomes must still be established by the actual recovery session.

### Narrow implementation and recovery authorization

The existing operator driver now accepts the explicit --recover mode. Original execution
remains the no-argument mode; its management acquisition and application boundaries remain
intact. The shared usage-resource/date validation was extracted without changing accepted
semantics so retained observations use the same checks. No application, provider, API,
runtime, database schema, deployment, dependency or production module changed.

Failure JSON adds a fixed STOP_SUBCHECK. Combined pinning distinguishes authorization/
mapping, duplicate paths, each role's limit/filename, first read, preservation read and
byte inequality. Session rollback, UTC expiry and monotonic expiry have distinct codes;
reference, owner, approval and recovery gates also have fixed codes. The callable procedure
adds an optional observer with the original default behavior, arguments and return contract
preserved for existing callers. The driver filters phase/role names through static public
allowlists; main also filters the final code. Raw exceptions, tracebacks, paths, private
identities, digests and response bodies remain suppressed. This cannot identify the old
missing sub-check after the fact.

The [operator recovery procedure](../../operations/phase_19_financial_preparation.md)
requires review of this changed revision and **fresh explicit bounded authorization**:
one offline local session <=30 minutes, the same exact approved local inputs, read-only
access to the original pending directory under unchanged trusted custody, one different
absent output directory and the fixed sanitized projection. It separately confirms the
proposed conservative 30-minute maximum management-observation age. This age bound is a
new recovery policy for review, not previously accepted authority or a vendor freshness
promise. Authorization for queries, refresh, SourceApproval issuance, finance/publication,
VM work and inference is excluded. No actual recovery was run or authorized in this turn.

After that authorization, only the private unrecorded operator terminal may run:

```bash
python -I -B scripts/phase19_wp23_part1.py --recover
```

Its distinct hidden confirmation is documented in the guide. Kernel denial and its
verification precede application imports and all protected reads. The mode cannot call
the management transport and has no refresh fallback. It requires the exact two-file
pending inventory and validates original marker bytes and bounded private reads. Each of
the six expected retained sets must be complete, with bounded original CLI JSON agreeing
with the serialized response, matching rows, valid continuation chains and terminal page,
exact target identities and usage resource/date scope. Numeric original JSON is compared
using the original driver's Decimal-to-exact-string storage semantics. Timestamps must be
aware UTC, in acquisition order, <=30 seconds per recorded request, completed by now and
acquired on the current UTC date in December 2026. The oldest acquisition plus 30 minutes
limits the whole recovery independently of its new local deadline.

Stale/incomplete/changed/unsupported evidence stops without transport or automatic retries.
It is not discarded, silently repaired or treated as zero. Only separately authorized
necessary collection refreshes could address such a stop; this mode cannot perform them.
The retained format does not save initial request URLs or an independent signature, so
trusted unchanged operator custody remains required. Recorded completeness and timestamp
checks do not establish historical request provenance by themselves. Actual suitability
of the reported 344565-byte file remains unknown until authorized private validation.

Successful validation writes a byte-for-byte management copy to the new workspace, then
uses the original local inspection, source validation, object-only reconstruction and
conditional forecast/receipt path. It checks retained file bytes/inventory/freshness along
with protected input preservation through closure. Original files are never opened for
writing, and the original pending marker is never removed. Its private lineage records
the reused management digest and observation interval. The sanitized receipt differentiates
original unsuccessful closure from the new local session, reports reuse/zero management
queries, and supplies observation times and the expiry bound. Only the new marker may be
removed under the existing final checks. Late failures still require withholding closure
even if that new marker was already removed. No whole-directory atomicity is claimed.

Self-review found an additional preservation issue in the original destination guard:
it rejected the source directory itself and its ancestors, but not a child of that directory.
The guard now rejects that child before queries or output creation; a regression test
verifies the completed source package is untouched. All other changes serve recovery,
precise error classification or direct regression coverage. No source issuance path is
called, and source/authority inputs remain read only.

### Recovery validation, self-review and separate pre-commit review

All new operational behavior was exercised with isolated synthetic inputs. The selected
host scope used the same six directly relevant test files listed above. The dedicated
container ran the complete financial preparation test file as non-root UID/GID 10001,
with the existing immutable 9f386acf8bdd application image, no network/capabilities/new
privileges, read-only public source and separate private-record/executable-fixture tmpfs.
No production image was pulled, built, changed or deleted. No credential, actual protected
input or Git directory was mounted into the test container. The existing public validation
harness was reused; no dependencies were installed.

| Final check actually run for this continuation | Result |
|---|---|
| Six-file selected host pytest scope | **249 passed, 2 skipped in 43.65s**, exit 0 |
| Complete financial procedure pytest in isolated non-root container | **137 passed in 28.50s**, exit 0 |
| Actual no-argument and --recover commands through hidden-input pseudo-terminals | Both PASS within the 137; real file guards and kernel denial, fake external Git/ARM |
| Actual recovery command management transport calls | **0**; fake Azure executable invocation marker absent |
| Actual command local network counters, both modes | connect=0, DNS=0, bind=0 |
| Original synthetic pending file bytes and inode/mtime/ctime after recovery | Unchanged; original marker retained |
| Complete repository `python -m compileall -q .` with external bytecode cache | exit 0 |
| `git diff --check` | exit 0; tracked differences empty |
| Incremental untracked-file `git diff --no-index --check` against preserved pre-edit snapshots | No whitespace errors in all four existing files edited before the prompt continuation |
| Added prompt continuation whitespace and changed-document relative links | PASS |
| Separate pre-commit review | No introduced secrets, actual protected values, dependency changes, generated repository artifacts, unrelated changes or production API changes |

The two host skips are the original and recovery real-terminal cases; both pass in the
container. Counts overlap and are not summed. The aggregate pytest harness still reports
one denied urllib3 IPv6 capability bind during an unrelated import, with zero connections
and DNS attempts; this is the same explained pre-existing harness event, separate from
the actual commands' verified zero local counters. Docker networking was disabled.

New cases cover combined-pin duplicate/name/read/reread/byte failures; original-session
UTC/monotonic stops inside pinning; separately confirmed recovery; full successful local
completion and original preservation; stale/future/naive or overlong evidence;
missing/incomplete/extra sets/pages, missing/raw-conflicting/duplicate JSON, mismatched
rows, wrong target and date/resource scope; valid multi-page continuations and cycle/
truncation rejection; exact numeric Decimal storage compatibility; mid-recovery freshness
expiry and externally changed retained files; original-output alias rejection; sanitized
unknown-code fallback; and completed source issuance remaining forbidden.

Implementation self-review inspected the complete incremental driver/procedure/test diff,
resource cleanup, error paths, provider independence, no-refresh control flow, original
marker preservation, fresh-vs-original timing, and backward compatibility. Separate
pre-commit review checked the five-file uncommitted scope, public links and added-text
private-key/credential patterns in addition to manual review. The first untracked whitespace
check harness incorrectly treated Git's ordinary no-index difference exit 1 as an error
although output was empty; its exit interpretation was corrected and the check passed.
No application implementation changed to accommodate tests. Full pytest, Compose validation,
Docker build and live Azure/VM/inference checks were not run for this scoped operator-only
change; relevant production regressions and the entire-repository compile check were run.

Final Git state still has exactly the same five untracked WP2.3 files, no tracked diff and
an empty index. `git diff --stat` is empty because these files are untracked. Against the
pre-turn private snapshots, changes are limited to the existing driver, its regression
file, the guide and report, plus the requested prompt continuation. No staging, commit,
push, remote modification, actual protected operation, Azure query or actual retry occurred.

### Actual readiness and next authorized boundary

Phase 19A COMPLETE; 19B ACTIVE; 19C NOT_STARTED. WP1 A–J and WP2.1 K COMPLETE; WP2
Stage 1 **12/22**, unchanged. WP2.3 Part 1 actual execution remains interrupted; original
session CLOSED_UNSUCCESSFULLY_OPERATOR_REPORTED. Decision L PENDING; financial publication
and paid inference NOT_AUTHORIZED. No acceptance count is raised by these tests.

Next required action is review and fresh bounded operator authorization for the prepared
offline procedure, followed by its private-terminal execution and **only the printed
sanitized receipt**. The protected format/custody and freshness of the actual retained
management evidence remain unobserved by Codex. If that validation fails, the receipt's
fixed sub-check identifies the recovery stop without a refresh or retry. Actual receipt
review, current-tariff applicability/acceptance and all remaining Decision L judgments stay
pending; preparing this recovery does not supply or approve them.

## Evidence-specific freshness correction — shortest Part 1 completion path

This correction supersedes the earlier proposed uniform observation expiry. The operator
reports that management.json was retained at approximately 09:19 UTC on 1 December and is
already older than 30 minutes. That does not invalidate its historical observations. The
blanket rule was an unnecessary new restriction: Part 1 neither authorizes spending nor
calls inference, and local history/plan generation does not require current cloud billing.
The original failed session stays closed unsuccessfully; a fresh <=30-minute recovery
work window is still required. Its duration is independent of evidence age.

This was a narrow review of the recovery gates, directly relevant tests, guide and existing
query builder. There was no comprehensive assessment, repeat of successful protected
continuity diagnostics, WP1/WP2.1 activity or actual operation. Public research was limited
to Microsoft billing/assigned-quota guidance. The original unexplained failure remains
unexplained; no newly proposed policy is presented as its cause.

### Evidence-specific judgment

Stable subscription/resource/model/version/SKU/location observations remain reusable at
their actual acquisition times. They are conditionally useful planning facts, not immutable
current configuration. A known change or uncertain change history is the trigger for
selective resource revalidation before later reliance. Assigned RPM/TPM and deployment
inventory likewise remain usable observations, but assigned limits are not unused capacity,
exclusive use or financial headroom. Any current reliance needs deployment/allocation and
consumer coordination review; the exact deployment GET can resolve allocation/model
uncertainty without re-querying every resource. No provider quota mutation is proposed.
Microsoft's [quota guide](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/quota)
describes deployment-assigned TPM/RPM; the change-review policy is our engineering judgment.

November billing is historical estimated evidence. Its value for the recorded comparison
does not expire every half-hour. Retain the unresolved reconciliation and final-invoice
qualification; a later actual correction/period-close review is a separate reason to refresh,
not a prerequisite for local Part 1 completion. December billing is different: preserve the
old cutoff and receipt times, but do not infer later exposure, zero cost or accepted current
tariff from it. Missing December tariff records remain a Decision L financial blocker, not
a local filesystem/planning blocker.

Microsoft's [billing-data guidance](https://learn.microsoft.com/en-us/azure/cost-management-billing/costs/understand-cost-mgt-data)
describes ingestion delay, estimated charges and revision until invoice closure. Inference
for this procedure: even a very recent Usage Details query cannot establish complete
instantaneous exposure. Re-querying at a 30-minute threshold cannot repair that evidentiary
gap. Financial acceptance needs applicable tariff/terms and coordinated exposure evidence,
including conservative treatment of unbilled activity and other consumers/allocations.
Unresolved exposure must remain unknown rather than being represented as an unused budget.

Local reservations/admissions and owner/tenant headroom are read afresh during this recovery,
with quiescence and full-byte preservation checks through closure. These are current local
findings independent of retained remote observations, and do not account for untracked
cloud consumers. Source/approval/owner/reference/expiry validation and protected filesystem
rules remain mandatory. No source issuance or historical authority constructor is introduced.
The full per-evidence use/refresh table is in the updated operator guide.

### Implemented bounded correction

The existing --recover mode has no age-only stop. It retains original time/shape/identity/
raw-byte/pagination checks for complete observations, and adds a fixed
RECOVERY_OBSERVATION_TIME classification for future/out-of-original-period timestamps.
December pagination and row bounds replay against the original acquisition-date cutoff,
not today's later date, so crossing a UTC date does not reinterpret old coverage. Initial
request URLs were not retained, so the exact historical filter cannot be independently
proven from raw responses alone; inconsistent continuation/cutoff reconstruction still stops.

Explicitly INCOMPLETE_OR_UNAVAILABLE collections are preserved with their raw partial pages
and marked UNAVAILABLE_NOT_USED. They do not feed pricing, usage totals or identity-match
findings and do not block independent local activities. Missing/corrupted result entries,
false completeness, mismatched original JSON, wrong complete identities, unsafe files,
changed pinned bytes or invalid current source/session authority still stop. No integrity
check was replaced with a blanket acceptance of old evidence.

The recovery receipt now reports each collection's original acquisition/completion times,
observed age at receipt generation, purpose and availability, with no age expiry. Target
and quota matches are explicitly scoped by MANAGEMENT_MATCH_BASIS to retained acquisition
times. A recognized retained December rate is labeled
RETAINED_SUBSCRIPTION_OBSERVATION_REQUIRES_APPLICABILITY_REVIEW; it is not promoted to a
verified current tariff. The fresh local obligation/headroom basis is stated separately.

Successful terminal verification closes the local session with LOCAL_PART1_STATUS=COMPLETE,
OPERATIONAL_SESSION_CLOSED=true and PART1_STATUS=PARTIAL_WITH_BLOCKERS. Current deployment/
quota verification and complete December exposure remain false, and Decision L review
requirements are listed explicitly. CURRENT_TARIFF_ACCEPTED, financial publication and paid
authority remain false. Removed MANAGEMENT_VALID_UNTIL/MANAGEMENT_MAXIMUM_AGE_SECONDS fields
belonged only to the unexecuted proposed recovery format; the original no-argument command
and production contracts are unchanged. The original bytes and pending marker remain
untouched; the new workspace receives an exact copy and its own completion artifacts.

### Optional refresh scope and shortest safe path

The updated guide prepares explicit selective GET scopes using the existing query_packet
builder and unchanged bounded GET transport. It is not a new refresh CLI or authorization.
The only likely financial refresh is **december** Usage Details for the exact existing
account, December 1 through the newly authorized UTC date, the existing api-version,
filter/top/expand, exact pagination and resource/date checks. Do one separately authorized
acquisition only when newer data is expected or Decision L needs a later cutoff. Do not
poll a missing tariff, widen billing discovery or repeat November for this Part 1.

Add **deployment** only if model/allocation change cannot be excluded before reliance;
**deployments** only for a relevant inventory concern, and exact account/subscription reads
only for specific identity/state concerns. A deployment inventory is still not all-consumer
coordination. All refreshes need their own bounded approval, original management-before-
isolation boundary, separate new private evidence/readback and no retry. They must never
edit/merge into the original or recovered evidence directories.

The shortest path is therefore: fresh bounded offline-recovery authorization; the same
private `python -I -B scripts/phase19_wp23_part1.py --recover` command; complete fresh local
inspection and owner-bound reconstruction; return only its sanitized closed partial receipt;
then resolve only its actual Decision L financial/current-applicability gaps. No Azure call
is needed before that local completion. No actual recovery or refresh was authorized or
executed in this continuation. Phase 19A COMPLETE, 19B ACTIVE, 19C NOT_STARTED, WP1 A–J and
WP2.1 K COMPLETE, Stage 1 12/22 and Decision L PENDING remain unchanged.

### Focused verification and final state for this correction

| Check actually run | Result |
|---|---|
| Same six-file directly relevant host pytest scope | **266 passed, 2 skipped in 52.62s**, exit 0 |
| Complete financial preparation scope in existing isolated non-root container | **154 passed in 43.49s**, exit 0 |
| Hidden-terminal original and --recover commands | Both PASS within the 154; original real file/network guards retained |
| Entire repository compileall with external bytecode cache | exit 0 |
| Tracked and incremental untracked whitespace, five-file documentation links | PASS |
| Complete incremental self-review and separate pre-commit review | Narrow recovery/report/test scope; no production edits, protected values, dependency changes or repository-generated artifacts |

New regression evidence covers retained observations aged 31 minutes, four hours, one day
and 14 days; correct retained-vs-current receipt labels; a new local session deadline
independent of evidence age; unavailable collections with zero or partial pages; unavailable
December pricing while owner-bound planning and local history still complete; no complete
management collections at all; private unsupported partial JSON excluded from receipts;
and replaying original December pagination on a later UTC day. Existing wrong-identity,
raw/derived mismatch, future/naive timestamps, source expiry, byte preservation, no issuance
and sanitized-error tests remain in the passing scope.

The two host terminal skips pass in the container. Overlapping totals are not added.
The same pre-existing aggregate harness urllib3 capability probe was denied once at bind;
connections/DNS were zero, Docker network disabled, and both actual command local counters
were zero. No image was built/pulled/removed and no live service or account was accessed.
No full pytest/Compose/build or additional broad campaign was needed for this operator-only
policy correction. The implementation and review preserve the management-before-isolation
boundary of the original mode, the fully offline recovery mode, unchanged private inputs,
late-failure withholding and no automatic refresh/retry/cleanup.

Only the five already untracked WP2.3 files changed: existing prompt, report, operator guide,
driver and regression tests. No production module or existing completed activity changed.
Final `git status --short` lists those same five untracked paths; tracked `git diff --stat`
is empty and the index is empty. No staging, commit, push or remote change occurred.
Actual protected inputs/workspaces were not read or modified in Codex. The original workspace
and every actual evidence file remain untouched. This is a prepared and synthetically
tested correction; actual local completion still awaits fresh bounded operator authorization
and its private-terminal receipt. It is not a Decision L approval or Stage 1 gate increase.

## Offline recovery authorization received — 1 December 2026

The operator has accepted the evidence-specific freshness correction and explicitly
authorized one offline Part 1 recovery session of at most 30 minutes: reuse the retained
management evidence, preserve the original interrupted workspace, read the approved
historical authorities and reconstruct the actual owner-bound plan. This supersedes earlier
statements that fresh recovery authorization is pending. No further conversational approval
is required for that one session. Azure refresh, financial approval/publication, production
initialization and provider inference remain unauthorized. Decision L remains pending.

The protected execution boundary is unchanged. The accepted guide states, “No actual
protected operation is to run inside Codex or a recorded terminal.” The existing driver
requires private hidden interactive inputs, which have intentionally not been supplied
in chat or argv. Codex will not discover protected paths or open those actual records.
The authorized session therefore runs in the operator's private unrecorded terminal using
the existing --recover command and hidden confirmation. The new 30-minute UTC/monotonic
window begins at that confirmation; authorization in chat has not consumed or started it.
The grant covers one attempt, not an automatic second recovery after failure.

Only authorization/status text in the existing prompt, guide and report changed in this
handoff. Driver and test bytes remain the already validated revision: host 266 passed/
2 container-only skips, isolated container 154 passed. Tests were not repeated for this
prose-only update. Baseline master/HEAD and the five untracked paths are unchanged; index
and tracked diff remain empty. Whitespace/link checks passed. No actual recovery session
was started or executed by Codex, no protected evidence was read/changed, and no completion
receipt is claimed. No staging, commit or push occurred. Next evidence is only the actual
printed sanitized receipt after the authorized private-terminal run; Stage 1 remains 12/22
and WP1/WP2.1 remain complete.

## Recovery input-stage instrumentation — targeted correction

The operator reports that the authorized recovery stopped at
LOCAL_AUTHORIZATION_AND_ALLOWLIST / STAGE_OPERATION. A separate read-only diagnostic
completed successfully: the inspected driver phrase matches the documented recovery
phrase, the re-entered phrase matches recovery mode, --recover was reported present,
non-root and stdin/stderr TTY checks passed. LAST_PROMPT_REPORTED is unknown. These facts
are accepted as supplied diagnostic evidence; they do not recover the earlier exception
or identify the last prompt reached during that failed execution. The original cause
remains unexplained. No actual protected file or evidence workspace was accessed by Codex.

The reporting gap was narrow: the exact confirmation assertion and hidden prompt sequence
had no individual markers, so an input/terminal exception retained STAGE_OPERATION. Later
query-packet UUID/month failures could inherit the destination-separation label. This
correction changes reporting at those existing boundaries; it does not change validation
criteria, prompt wording/order, the exact phrase, timer allowance, evidence-age policy,
filesystem restrictions, architecture or the offline execution path.

Each of the eleven fixed prompt roles now has INPUT_<ROLE>_READ and the existing per-read
STDIN_TTY/STDERR_TTY/NON_ROOT checks have their own suffix. Path conversion has _PATH.
AUTHORIZATION_CONFIRMATION_MATCH distinguishes successfully reading an incorrect phrase
from failing to read it. Initial CLI/operator/umask preconditions and clock setup/read/
comparison operations have fixed markers too. SUBSCRIPTION_UUID_VALIDATION and
SESSION_QUERY_MONTH distinguish existing query-packet validation gates. Successful clock
and query checks restore the enclosing marker; subsequent failures do not inherit an
unrelated successful check. The same receipt allowlist suppresses arbitrary names, raw
exceptions, entered values, paths and digests. No credentials or diagnostic persistence
were added, and no new operational restriction or implicit retry was introduced.

Focused verification only:

| Check actually run | Result |
|---|---|
| New input-marker cases plus existing success, preservation, fallback and timer cases | **30 passed, 148 deselected in 1.95s**, exit 0 |
| Actual original and --recover commands through hidden pseudo-terminals in existing isolated non-root container | **2 passed, 176 deselected in 4.35s**, exit 0 |
| Changed Python files compile with external bytecode cache | exit 0 |
| Tracked/incremental untracked whitespace and public relative links | PASS |
| Complete incremental self-review and separate pre-commit review | Marker-only driver changes and associated tests/docs; no production modules, dependencies, protected values or generated repository artifacts |

The focused cases inject EOF at every prompt, interruption and echo-warning failures,
wrong-mode confirmation, each terminal/root precondition and invalid UUID/query month.
They assert precise receipt markers, unchanged fail-closed fields and absence of synthetic
private strings/paths. Existing successful original/recovery fixtures, original-file
preservation, unchanged timer failures and untrusted-code fallback also pass. The two
real-terminal cases keep the real filesystem and kernel isolation guards, using fake
Git/ARM and no Docker network. Both commands retain zero local connect/DNS/bind counters;
the recovery command invokes no Azure CLI. These are synthetic tests, not actual recovery.

The first new fixture attempts stopped early at OPERATOR_STDERR_TTY because pytest capture
replaced the patched stderr object between setup and test execution. An attempted fixture
ordering adjustment did not resolve that test-harness issue. The fixture now uses local
terminal-flag proxies for unit injection, while the separate real-terminal tests pass
without replacing production terminal/file/network guards. No driver condition was weakened
to accommodate the fixture. The initial focused attempts had 6 passing cases then one
fixture failure; the isolated prompt-only debug attempts failed at that same fixture
precondition. The final focused run above passes all selected cases. No broad regression
campaign, full suite, image build or live-service test was repeated.

Technical readiness for one fresh, explicitly authorized offline attempt of <=30 minutes
is YES. This establishes fail-closed diagnostic readiness, not a guarantee of successful
completion or an explanation of the historical failures. The previous grant covered the
stopped attempt; this instrumentation request does not execute or automatically renew it.
The private command and confirmation remain unchanged. Preserve every original and partial
workspace; review only the next printed sanitized receipt. No Azure query, provider
inference, financial acceptance/publication, production initialization or actual retry ran.
Decision L remains pending; Stage 1 stays 12/22, WP1/WP2.1 complete.

Final Git state: the same five untracked WP2.3 paths, empty index and no tracked differences.
`git diff --stat` is empty because those files remain untracked. Changes this turn are
limited to the existing driver, its regression file and matching guide/prompt/report.
No staging, commit or push occurred.

## Fresh instrumented recovery authorization — 2 December 2026

The operator has accepted the targeted instrumentation correction and explicitly authorized
one fresh offline WP2.3 Part 1 recovery session of at most 30 minutes under the accepted
evidence-specific policy and protected input allowlist. All existing evidence and interrupted
workspaces must remain preserved. Azure refresh, financial approval/publication, production
initialization and provider inference remain unauthorized. Decision L stays pending.

This new grant is authorization evidence, not execution or completion evidence. It is not
a resumption of either stopped session and permits no automatic repeat after another stop.
No further conversational approval is needed for the one fresh session. The private-
unrecorded-terminal boundary remains binding: actual protected paths and records must not
enter Codex, argv, terminal recordings or chat. The existing --recover command and exact
hidden confirmation remain unchanged, and the new UTC/monotonic window begins at that
confirmation. Reuse the retained December 1 observations at their recorded cutoff; crossing
the UTC date does not impose a new observation-age expiry or authorize a refresh.

Only authorization/status prose in the existing prompt, guide and report changed here.
Driver/test bytes remain the targeted validated revision (30 focused cases and two isolated
real-terminal command cases passed). Those tests were not repeated for this prose-only
handoff. Whitespace/link checks pass. Read-only Git checks confirm master at baseline
625d8a4cf9c26614bffdb2bcdeb3242a40dba3e3, the same five untracked paths, no tracked diff and
an empty index. No staging, commit or push occurred. No actual recovery was started by
Codex and no protected workspace/evidence was read or modified. Next evidence is only the
printed sanitized receipt after the authorized private-terminal run. Stage 1 remains 12/22;
WP1/WP2.1 remain complete and Decision L remains pending.

## Historical-inspection stop — read-only diagnostic and remaining-marker audit

The operator reports that the latest authorized offline recovery passed authorization,
retained management validation and source/enrollment continuity, then stopped at
READ_ONLY_HISTORICAL_AUTHORITY_INSPECTION / HISTORY_INSPECTION. This is progress evidence
supplied by the operator, not a successful historical inspection or Part 1 closure. All
interrupted workspaces must remain preserved. No actual protected database or partial
workspace was opened in Codex for this investigation.

### Exact inspected implementation and reproducible extraction defect

The callable inspect_history in the operational guide first checks its authorization,
quiescence and distinct three-path mapping. It obtains admission SQL through
ast.parse(textwrap.dedent(inspect.getsource(SQLiteInferenceAdmission.__init__))) and
ast.literal_eval of the assignment named schema. Security uses security.authority.SCHEMA;
finance uses governance.ledger.SCHEMA. Production security/governance Database and admission
constructors both require user_version 1 and exact sqlite_master name/SQL mappings, rather
than semantic SQL equivalence. The diagnostic never executes those constructors.

The extraction step has a demonstrated defect: dedent removes method indentation from
lines **inside the multiline inference_calls SQL literal**. That is different from the
literal retained by the production method. Whole-module AST extraction preserves it.
A public-source-only reproduction, using a synthetic in-memory SQLite database created
from the unmodified production literal, gave:

```json
{
  "ADMISSION_SOURCE_LITERAL_CONTINUITY": "FAIL",
  "ADMISSION_PRODUCTION_LITERAL_SCHEMA_MATCH": "PASS",
  "ADMISSION_CURRENT_EXTRACTOR_SCHEMA_MATCH": "FAIL"
}
```

A regression test additionally compares the unmodified AST result with the actual compiled
production method's constant tuple. Both agree. Existing history fixtures instead created
their synthetic databases from the same dedented extraction as the inspector, so the
previous success tests did not represent a production-created admission SQL string.
This is a confirmed procedure/test-fixture defect, and a plausible explanation for the
reported stop. The failed historical sub-check is not yet established: the actual security
or governance database could have failed first, and no private original exception/snapshot
was supplied. The independent all-three diagnostic is the next required evidence.

Inside the existing loop, inspect_history calls the shared preservation/time/source check,
checks absolute paths and absence of -wal/-shm/-journal, captures <=16 MiB private bytes
and stat metadata, connects with mode=ro&immutable=1, enables/verifies query_only, requires
version 1 and exactly ['ok'] from integrity_check, then compares the full schema dict.
It materializes <=10001 rows from every expected CREATE TABLE and requires <=10000.
After closure it repeats sidecar/private-byte reads and exact device/inode/mtime_ns/
ctime_ns comparisons, followed by another shared check. Shared pin/time/source failures
already carry their own codes; ordinary failures inside this function retain
HISTORY_INSPECTION. A later read-only probe cannot prove byte stability at the earlier stop.

### One diagnostic command, no recovery or repair

The existing operator script adds only the separate --diagnose-history entrypoint and
supporting read probes. The no-argument and --recover bodies, operational inspect_history,
production modules and schema SQL are unchanged by this continuation. There is deliberately
no extractor repair, SQL normalization, schema migration or fallback acceptance here.
The original validator still rejects the synthetic production-literal mismatch, as tested.

The [operator diagnostic guide](../../operations/phase_19_financial_preparation.md) specifies:

```bash
python -I -B scripts/phase19_wp23_part1.py --diagnose-history
```

Run only in the private unrecorded terminal for the existing approved, quiescent historical
security, governance and admission paths. Those are its only hidden inputs. The command
needs no source/approval, subscription, evidence-workspace path or output directory. It
checks the existing baseline and terminal conditions, disables bytecode generation and
installs/verifies kernel network denial before application imports and protected reads.
No transport/recovery function, authority constructor, initializer, migration, lock, write,
financial operation or inference is called. No result file is created; one sanitized JSON
projection is printed. The statement PRAGMA query_only=ON modifies connection state only.

Every result value is PASS or FAIL under a fixed public identifier. There are no protected
records, identities, paths, hashes, SQL definitions, unknown schema-object names, numeric
database versions or row counts. Global extraction checks separately identify current and
literal-preserving admission extraction and their continuity. Each database independently
reports path/private reads, all three sidecars before/after, read-only immutable connect,
row factory, query-only set/verification, version, integrity, exact current/production schema,
trusted table reads/limits, close and byte/metadata preservation. A failed database does
not mask results for the other two. Unsafe prerequisites block dependent probes, which are
omitted rather than misreported as executed; the prerequisite identifier reports FAIL.

Exact current comparison remains FAIL when the alternate exact production comparison
passes. Table probes can continue diagnostically only when the unmodified production
schema, version, integrity and query-only checks pass, using fixed public table names and
the original 10001/10000 bounds. No failed operational gate becomes accepted. Preservation
runs even after failed SQL probes. An interruption leaves the exact active fixed identifier
as FAIL, then closes/withholds diagnostic completion as applicable; no exception text escapes.

Exit 1 is expected if any check fails, including the already known public-source literal
continuity check. HISTORY_DIAGNOSTIC_COMPLETED=PASS means probe execution finished, not that
the databases passed. On actual inputs, SCHEMA_OBJECT_SET_CURRENT=PASS,
SCHEMA_EXACT_CURRENT=FAIL and SCHEMA_EXACT_PRODUCTION=PASS for admission would establish
that exact mismatch on the currently inspected bytes. Other flags may identify an earlier
failure too. Do not edit the database to match an altered literal or repeat recovery.

### Remaining Part 1 generic-marker audit, before any further recovery

The remaining code and production planning/storage dependencies were inspected in the same
pass. The table records the residual ambiguity completely within the remaining Part 1
path. It is an audit, not a broad platform assessment or an automatic instrumentation/retry.

| Current marker/status group | Operations and possible failures grouped together |
|---|---|
| HISTORY_INSPECTION | Admission source extraction; each database's safe reads/sidecars/connect/query-only/version/integrity/schema/table limits/close/preservation. The new separate diagnostic resolves these independently. |
| HISTORY_BINDING | Configuration singleton; catalog/quota parsing and EUR; evaluation scope/key/shared policy, authority path and admission-policy validation; enabled principal/tenant/enrollment identity; reservation-state validity; active counts, headroom and historical Decimal/count reconciliation. Creating objects/ also inherits this marker, so a filesystem error can look like binding failure. |
| OBJECT_PLAN | Managed/planning profile construction/encoding; reconstruction authorization and continuity; owner/source approval/time validation; exact managed/planning profile fields; model-ID-only binding; empty object directory/store; intake, extraction, DAG construction; object publication/readback; leaf rendering, reducer sizing, expected shape/steps and private object-file checks. No dispatch occurs. |
| OBJECT_PLAN inherited after reconstruction | Subsequent target/model/limit parsing and derived calculations can still throw under OBJECT_PLAN even though reconstruction completed. Shared time/pin/source callbacks retain their precise codes. |
| Pricing/billing/forecast statuses | rate_observation and usage_summary catch exceptions into ambiguity/unsupported statuses; the capacity block groups price lookup, Decimal model costs, spacing/recent activity and forecast errors. These are sanitized PARTIAL blockers, not precise per-expression failure identifiers. |
| EVIDENCE_WRITE | Private payload construction/JSON/size, evidence exclusive write, file safety, flush/fsync/readback; receipt construction and encoding/write, plus the zero-network-count assertion. Failures are not distinguished per filename or operation. |
| FINAL_INVENTORY | Exact final inventory, removal of only the new pending marker and directory fsync. Unlink/fsync failure inherits the inventory label. Final shared preservation/time/source failures are already independently tagged. |
| Final receipt versus terminal closure | Receipt bytes and an absent new marker alone cannot establish closure: later shared checks can still fail. Preserve all artifacts and require successful terminal completion; no cleanup/retry is inferred. |

No additional deterministic planning/storage defect was established in this source-only
pass; broad labels remain a reporting limitation, not evidence that those gates will fail
or pass on actual inputs. Before another recovery, reconcile this diagnostic's actual
findings and handle the remaining marker groups in one scoped operator-procedure correction
if needed. The natural fix for a confirmed admission mismatch is a literal-preserving
extractor with production-faithful fixtures, not a database change or weaker comparison.
This continuation does not apply that recovery change or grant another attempt.

### Targeted verification and final state

| Check actually run | Result |
|---|---|
| Focused host diagnostic/dependency/entrypoint and existing success tests | **25 passed, 1 skipped, 170 deselected in 3.23s**, exit 0 |
| Original, --recover and --diagnose-history real hidden-terminal cases in existing isolated non-root container | **3 passed, 193 deselected in 5.04s**, exit 0 |
| Changed Python files compile with external bytecode cache | exit 0 |
| Incremental untracked and tracked whitespace; public relative links | PASS |
| Complete incremental self-review and separate pre-commit review | Diagnostic-only operator code/tests/docs; no production modules, operational schema changes, credentials, actual protected data or repository-generated artifacts |

The new fixtures use the actual unmodified production schema literals. Cases cover the
extraction discrepancy, independent per-database version failures, all sidecar types,
unknown schema-object suppression, row-limit breach, corrupt database integrity, exact
ro/immutable URI use and connect failure, byte/metadata preservation failures, extraction
unavailability, interruption, the existing dotenv filename exclusion and fixed PASS/FAIL-only
JSON. The inspector remains strict. The complete execute_part1 body and inspect_history
implementation were also compared to pre-turn snapshots and confirmed byte-for-byte unchanged.
The initial targeted run had 10 passes and one test-spy failure because its positional
parameter was named uri and collided with sqlite3.connect's uri=True keyword. Renaming
that test-only parameter fixed the spy; no operational validation changed. Later focused
and real-terminal cases passed. Tests overlap and counts are not added.

The real diagnostic command used unpatched private-file/ancestor guards and kernel denial,
with synthetic files under dedicated tmpfs, no Docker network/capabilities/new privileges
and read-only public source. All before/after database bytes, original four-field metadata
and directory inventories matched; no result/sidecar/lock appeared. The command correctly
exited 1 for the diagnosed literal discrepancy while reporting completed probes and exact
production schema PASS. Its network-zero flag passed; original/recovery terminal cases
retain their zero local counters. No live query, constructor or protected actual operation
ran. No full test suite, broad regression campaign, image build or dependency installation
was required.

Final Git state still lists exactly the five pre-existing untracked WP2.3 paths; tracked
diff/stat and index are empty. No staging, commit, push or remote change occurred. Actual
original/partial evidence and historical databases remain untouched by Codex. The latest
recovery is stopped, not complete; actual diagnostic results are pending. Decision L and
financial publication remain pending/unapproved. Phase 19B remains active, 19C not started,
Stage 1 12/22, WP1 and WP2.1 complete. No automatic retry is authorized or performed.

## Confirmed admission extraction correction — 2 December 2026

The operator supplied the actual historical diagnostic result: every check passed except
HISTORY_ADMISSION_LITERAL_CONTINUITY and HISTORY_ADMISSION_SCHEMA_EXACT_CURRENT. In
particular HISTORY_ADMISSION_SCHEMA_EXACT_PRODUCTION passed, and all three databases
passed integrity, exact production schema, table inspection, read-only access and byte/
metadata preservation. This is actual operator-supplied diagnostic evidence, recorded
without opening protected databases or exposing records, identities, paths or hashes in
Codex. The original sanitized evidence and all interrupted workspaces remain preserved.

The root cause of the latest HISTORY_INSPECTION stop is now **confirmed**: the operator
procedure dedented constructor source before AST parsing, altering whitespace inside the
multiline admission SQL literal. Production's SQL and database were correct. The exact
comparison was doing its intended job against an incorrectly extracted expected string.
This conclusion concerns the latest historical-inspection failure, not the separate earlier
authorization/source-stage interruptions. No historical database correction is required.

### Narrow implementation

The tested admission_schema callable now parses the original public module source as a
whole, selects SQLiteInferenceAdmission.__init__, and literal-evaluates its schema
assignment. It neither dedents nor normalizes SQL, and it executes no constructor.
inspect_history uses those unchanged literals as its expected admission definition.
Security and governance definitions are unchanged. The diagnostic's current-extractor
probe calls that same corrected callable; its separate production-source comparison stays
intact. Therefore it reports the actual current implementation rather than retaining the
obsolete failure artificially. No actual diagnostic rerun was performed or requested.

The positive history, operator and diagnostic fixtures now build synthetic databases from
the compiled production constructor's original SQL constant tuple. This is independent of
the extractor under test. Previously, fixture construction used the same dedented method
source and reproduced the extraction error in its expected database, masking the defect.
The new direct equality test checks the extracted tuple byte-for-byte against the producer's
unmodified definition, and the negative fixture deliberately reproduces legacy dedented SQL.
That fixture has version 1, integrity PASS and identical schema object names, but still fails
exact SQL validation. It is not accepted through semantic equivalence or whitespace cleanup.

All downstream inspect_history code was compared with the pre-correction snapshot and is
unchanged: exact full schema mapping equality, immutable read-only URI, query-only/version/
integrity requirements, private-file/sidecar controls, row limits and byte/metadata checks.
Authorization, quiescence, allowlist keys and distinct-path checks are unchanged too. No new
security procedure, marker framework, production module, schema, dependency or API contract
was introduced. The execution driver and remaining-stage audit were not expanded. The
operational guide and prompt record now distinguish actual pre-correction diagnostic
confirmation from synthetic post-correction regression evidence.

### Focused verification and review

| Check actually run | Result |
|---|---|
| Focused extraction/history/diagnostic cases plus existing synthetic operator success paths | **21 passed, 1 skipped, 175 deselected in 3.36s**, exit 0 |
| Strengthened legacy-SQL negative case, proving only exact SQL fails | **1 passed, 196 deselected in 0.76s**, exit 0; overlaps the scope above |
| Corrected diagnostic through a real hidden terminal and unpatched private-file/kernel guards in existing isolated non-root container | **1 passed, 196 deselected in 1.94s**, exit 0 |
| Changed Python files compile with external bytecode cache; callable block exercised by focused tests | exit 0 |
| Tracked/incremental untracked whitespace and public relative links | PASS |
| Implementation self-review and separate pre-commit review | Narrow extractor/fixture/diagnostic-consumer/docs changes; exact downstream inspection preserved, no actual protected data or production changes |

The host skip is the same diagnostic terminal case that passed in the container. Overlapping
counts are not added. The container used the existing local image, no network/capabilities/
new privileges, read-only public source and dedicated synthetic tmpfs. With fixtures made
from the independent production literal, the corrected command exited 0 with all PASS
flags, including both admission comparisons and zero network attempts. Database bytes,
checked metadata and directory inventory stayed unchanged. This was an isolated synthetic
regression, not another actual historical diagnostic or recovery session. No broad suite,
live integration, Azure query, provider request, image build or dependency installation ran.

Self-review checked the complete incremental diff, public-source extraction and resource/
error behavior. Missing/unparseable public source still fails closed; no parser fallback or
SQL normalization was added. Existing negative sidecar/version/integrity/schema/row-limit/
preservation tests in the focused diagnostic scope passed. Pre-commit review checked for
secrets, actual protected values, generated artifacts, dead imports, unrelated changes,
broken links and unintended interface changes; none were introduced. The obsolete textwrap
imports were removed outside the deliberately retained negative reproduction test.

### Completion boundary

This extractor correction is complete. It does **not** close actual Part 1, accept finance,
issue authority or authorize another attempt. The next separate work is the operator's
requested strategic simplification of the remaining Phase 19B roadmap before further
execution. That roadmap work was not started here. No actual protected database/evidence
was read or changed by Codex, no recovery or diagnostic was rerun on actual inputs, and
no historical schema was changed or migrated. Decision L and publication remain pending;
Phase 19B ACTIVE, 19C NOT_STARTED, Stage 1 12/22 and completed WP1/WP2.1 remain unchanged.

Final Git state remains the same five pre-existing untracked WP2.3 paths, no tracked diff
and an empty index. `git diff --stat` is empty because those files are untracked. No
staging, commit, push or remote change occurred. All implementation remains uncommitted
for user review; all original and partial actual evidence remains preserved.
