# Phase 19B WP3 — source-grounded deployment readiness review

4 December 2026. **READY WITH EXPLICIT PRECONDITIONS.** The existing application,
accepted WP2 package and private VM foundation support a disabled private deployment.
No additional application engineering, dependency, image rebuild or infrastructure service
is justified by the inspected sources. Authorization and destination evidence remain
necessary: in particular, the recorded broad HTTPS egress rule is not an acceptable
destination control. Verify an effective existing host/network allowlist or correct that
specific control before provisioning the runtime. Its current presence cannot be established
offline. This conditional verdict does not mark any deployment gate PASS.

The immediate next action is operator acceptance of the bounded A1/A2 packet below, with
custodian confirmation of package validity, host identity, authority continuity and recovery
availability. Then perform one authorized infrastructure/provisioning session, stopping at
each unmet precondition. Do not rerun WP2, change its historical baseline or request final
paid-execution signatures before the deployed checks and final binding are ready.

| Phase, work package or gate | Retained status |
|---|---|
| Phase 19A | COMPLETE |
| Phase 19B | ACTIVE |
| WP1 | COMPLETE |
| WP2 | COMPLETE |
| WP3 | PREPARED — AUTHORIZATION REQUIRED |
| WP4–WP6 | PENDING |
| Operational Gate A | BLOCKED |
| Phase 19C | NOT_STARTED |

## Evidence basis and controlling sources

The checkout was clean on `master` at the expected
`270ef34ee4b2f0b0df1fee6eea5b4f9b800e7b14`. The task supplies
[CI run 47227689364](https://github.com/Susanta2025-lab/estudio-polymind-llm-orchestration/actions/runs/47227689364)
as SUCCESS. That result is reused as supplied evidence; no remote query, log retrieval or
new test count is claimed. The [post-commit correction](phase_19b_wp2_post_commit_ci_correction.md)
describes the resolved test-isolation defect and historical local results. Its then-pending
hosted-CI statement is superseded by the supplied successful run, within that scope only.

Evidence in this report has three distinct meanings: **source-verified** means public
repository implementation or history inspected here; **historical** means a dated report
or operator account; **activation verification** means a future current observation. No
Azure, Tailscale, SSH, private workspace, credential, certificate or production database
was accessed. No model request, initialization, container operation or broad regression ran.
The [preserved prompt](../prompts/phase_19b_wp3_readiness_review.md) defines this boundary.

| Reference | Inspected source and relevance |
|---|---|
| R1 | [README](../../../README.md), [architecture](../../evaluation/phase_19_deployment_architecture.md), [implementation plan](../../evaluation/phase_19_implementation_plan.md): current status and private single-VM direction; older dated proposals remain historical. |
| R2 | [Accepted simplification](phase_19b_strategic_simplification.md): controls the consolidated WP3–WP6 window, separate paid checkpoint, basic recovery and explicit deferrals. |
| R3 | [Actual WP2 closure](phase_19b_wp2_actual_execution_closure.md): operator-reported six checkpoints and `PREPARED_REQUIRES_AUTHORIZED_WP3`; disabled readback true, production initialization/deployment acceptance/paid authorization false. |
| R4 | [Comprehensive assessment](phase_19b_comprehensive_live_validation_readiness_and_gap_assessment.md): original B/C/D/E requirement definitions, contracts and historical limitations; later R2/R3 supersede its incomplete-WP2 findings. |
| R5 | [VM guide](../../operations/phase_19_vm.md), [post-VM verification](phase_19b_post_vm_creation_verification.md), [SSH repair](phase_19b_ssh_bootstrap_repair_and_revalidation.md), [post-Azure reconciliation](phase_19b_post_azure_readiness_offline_validation_evidence_reconciliation.md): resource, disk, image, isolation and cost history. |
| R6 | [Protected configuration guide](../../operations/phase_19_protected_configuration_preparation.md), [financial guide](../../operations/phase_19_financial_preparation.md), [coordinator](../../../scripts/phase19_wp2_prepare.py), [historical driver](../../../scripts/phase19_wp23_part1.py): accepted package producers, time/finance/continuity and publication contracts. |
| R7 | [Secure transfer guide](../../operations/phase_19_secure_credential_transfer.md), [receiver](../../../maintenance/phase19/credential_receiver.py), [A9 evidence](phase_19b_secure_credential_transfer_a9_privilege_verification.md): fixed installation paths, non-overwrite, real isolated privilege tests and remaining guest acceptance. Maintenance Dockerfile/launchers are test-only, not deployment services. |
| R8 | [Compose](../../../docker-compose.phase19.yml), [runtime](../../../deployment/phase19/runtime.py), [CLI](../../../deployment/phase19/__main__.py), [storage](../../../deployment/phase19/storage.py), [unit](../../../deployment/phase19/polymind.service), [backup](../../../deployment/phase19/backup.py), [model inventory](../../../config/model_artifacts.py): actual deployment consumers. |
| R9 | [Security runtime](../../../security/runtime.py), [identity](../../../security/identity.py), [security authority](../../../security/authority.py), [execution permissions](../../../security/execution.py), [ledger](../../../governance/ledger.py), [admission](../../../llm/admission.py), [pilot](../../../documents/pilot/service.py), [actions](../../../documents/operator/actions.py), [operator app](../../../documents/operator/app.py), [provider factory](../../../llm/provider_factory.py): lifecycle, binding, durable consumption and zero-inference startup. |
| R10 | [Deployment tests](../../../tests/unit/test_phase19_deployment.py), [authority lifecycle tests](../../../tests/integration/test_phase19_authority_lifecycle.py), [operator tests](../../../tests/integration/test_phase19_operator.py), [execution bridge tests](../../../tests/integration/test_phase19_execution_bridge.py), [WP2 tests](../../../tests/unit/test_phase19_wp2_prepare.py), [TLS tests](../../../tests/unit/test_phase19_tls.py), [CI workflow](../../../.github/workflows/ci.yml): existing meaningful coverage, inspected without rerunning. |
| R11 | [WP2 Stage 1 report](phase_19b_wp2_stage_1_protected_configuration_preparation.md), with [supplied PKI account](../prompts/phase_19b_wp2_stage_1_protected_configuration_preparation.md): later CRL 0x02, refresh deadline 6 December and expiry 7 December. |

## Readiness matrix and B/C mapping

READY means an engineering or accepted preparation requirement is satisfied within its stated
evidence scope. OPERATOR_VERIFICATION_REQUIRED means current destination/use-time evidence is
owed. BLOCKED identifies an authorization or known unclosed control prerequisite. ENGINEERING_GAP
would mean an evidenced missing/failing software contract; none was established here. DEFERRED
items are outside WP3 acceptance. These labels do not imply operational gate closure.

| WP3 requirement | Classification | Evidence and minimum remaining acceptance | Sequence / gate |
|---|---|---|---|
| Current reviewed source and successful CI baseline | READY | Local exact HEAD/clean tree; supplied CI SUCCESS. No replay of completed tests. R1/R10. | Before activation |
| WP1 decisions, WP2 six independent checkpoints and integrated readback | READY | R3 operator-reported preparation COMPLETE; consume accepted references under custodian control. | Before activation |
| Infrastructure spend and bounded lifecycle authority | BLOCKED | No current A1 grant; old window expired. Accept exact resources/window/ceiling/cutoff/owners below. R1/R2/R5. | 1; B01 |
| Current subscription, VM, disks, NAT/IP, cost and retained resources | OPERATOR_VERIFICATION_REQUIRED | One scoped inventory; historical deallocation is not current power-state proof. R5. | 1; B01 |
| Independent SSH host trust, private route, interactive privileges | OPERATOR_VERIFICATION_REQUIRED | Compare trusted endpoint-specific host key; passphrase-protected Windows key/agent posture retained. No TOFU shortcut. R5/R7. | 2; B02 |
| Private ingress, no VM public IP and retained AKS isolation | OPERATOR_VERIFICATION_REQUIRED | Current NIC/NSG/routes/host/Docker bindings; AKS stopped, existing deny intact. R5/R8. | 1–2; B03 |
| Destination-specific outbound restrictions | BLOCKED | Historical Internet TCP443 allow has no recorded allowlist closure. Inspect host OUTPUT and container forwarding enforcement; if absent, narrowly correct under A2 before C. NAT/internal networks are insufficient. R2/R4/R5. | 2; B03 |
| HTTPS name, native Entra registration and API verification contracts | READY | Exact origin/callback/tenant-v2/role/token-forwarding implemented; local identity acquisition already completed. R1/R8/R9. | Preserve; WP4 actual browser proof |
| Current leaf/root/CRL, manual revocation risk and Windows trust | OPERATOR_VERIFICATION_REQUIRED | Verify current approved public material and continuing custody/risk acceptance; respect R11 deadline. No default reissuance. | Before transfer; B02/C01 |
| Accepted disabled configuration, source approval/plan and prospective finance | READY | R3/R6 accepted producer outputs; identity/source/policy/path/plan bindings already prepared. Not installed proof or A4. | 3; C02 |
| Decision L/source/credential/trust applicability at use | OPERATOR_VERIFICATION_REQUIRED | Custodian compares actual expiry/change conditions and continuing restrictions; refresh only affected acceptance if changed. R6/R11. | Before C; again before WP5 |
| Persistent disk identity, filesystem, mount and service ownership | OPERATOR_VERIFICATION_REQUIRED | Known UUID/ext4/owners and reboot history retained; verify actual mount/free capacity/fstab, never format. R5/R8. | 2; B04 |
| Application serving-source compatibility and existing image suitability | READY | 135/135 old serving Python files and six build/runtime inputs unchanged; image remains candidate. R5/R8, audit below. | 2; B04 |
| Guest app/vendor image identities, architecture and pinned Compose bytes | OPERATOR_VERIFICATION_REQUIRED | Verify actual local image ID/label, vendor digests and accepted package bytes. Portable repository tags are not deployment pins. R5/R6. | 2–3; B04/C02 |
| Baked embedding/reranking inventory and loading contract | READY | R8 pinned revisions, offline CPU loading; historical network-disabled Azure model execution PASS. No download. | 2; B04 |
| Actual guest model files, Docker capacity and mount-aware startup | OPERATOR_VERIFICATION_REQUIRED | Check image artifacts, disk/host capacity, reviewed service unit and absence of competing/autostart processes. Full workload capacity belongs to WP4/WP5. R5/R8. | 2; B04 |
| Provider/Streamlit/TLS approved ciphertext and separate descriptors | READY | R3 six checkpoints include three artifact acceptances. Original cookie and encrypted originals retained. | 3; C01 |
| Receiver installation, real transfer, UID/GID access and no pending artifacts | OPERATOR_VERIFICATION_REQUIRED | Existing receiver+guide, trusted root descriptors, exact hashes, per-artifact verify, UID10001 read/unrelated user denial. R7. | 3; C01 |
| Config/source/Compose/public trust protected destination installation | OPERATOR_VERIFICATION_REQUIRED | Distinct custodies, exact approved bytes, root descriptors/env; verification mount read-only; no signer key or historical DB transfer. R6–R8. | 3; C02 |
| Redis/Chroma persistence, health and permissions | OPERATOR_VERIFICATION_REQUIRED | Start only two data services; verify AOF/noeviction and persistent Chroma paths before build. R8/R10. | 4; C03 |
| Historical identity/restriction/consumption/financial continuity decision | OPERATOR_VERIFICATION_REQUIRED | Retain accepted dedicated-domain decision and history; custodian verifies applicability, no lost restrictions, no old writer/shared quota conflict. R3/R6/R9. | 3–5; C04 prerequisite |
| Seven-authority lifecycle and one-writer implementation | READY | initialize refuses any existing DB; reopen requires complete schema/integrity; persistent POSIX lock. R8–R10. | 5; C04 |
| Actual deliberate initialize/reopen and post-lifecycle verification | OPERATOR_VERIFICATION_REQUIRED | Explicit lifecycle authorization, complete all-seven inventory, modes/integrity and actual compatible build; partial set stops. | 5; C04 |
| Disabled runtime handoff contract | READY | permissions false, approvals empty, Chat null; factory/build make no provider readiness call. Administrative JWKS access is distinct. R6/R8/R9. | 5–6; WP4 handoff |
| Off-disk backup destination, custodians and safe cutoff coverage | OPERATOR_VERIFICATION_REQUIRED | Confirm before activation; existing stopped whole-tree snapshot/restore utilities and protected secret custody. R2/R7/R8. | 1, then WP4/WP6 |
| Deployed browser/security/denial/capacity and basic isolated recovery acceptance | DEFERRED | Required WP4 and pre-paid dependencies in same window; none claimed by this review. R2/R4. | 6; D01–D03/D08, basic E03 |
| Provider compatibility, money and independent final execution permissions | DEFERRED | Separate conditional WP5 A3/A4/A5; no provider probes in WP3/WP4. R2/R9. | After WP4/recovery |
| Full reboot/fault/rollback/DR campaign and exact invoice reconciliation | DEFERRED | R2 deferral; original E03 stays PARTIAL until full criteria met; delayed billing remains explicit. | Later accepted closure scope |

Original IDs B-01–B-04 and C-01–C-04 in R4 are written B01–C04 here without renumbering.
B01 is current scope/cost/window; B02 trusted host/access; B03 network controls; B04 disk,
images/models/unit. C01 is credentials; C02 protected runtime/source/verification; C03 data
services; C04 deliberate authorities. They form one deployment sequence, not eight new
approval conversations. C04 does not close D01–D03 or authorize D04–D07 paid work.

## Infrastructure, access, TLS and genuine blockers

R5 records `rg-epolymind`, private `vm-epolymind-dev`, Spain Central,
Standard_D2s_v4, 2 vCPU/8 GiB, Ubuntu 24.04, 64-GiB OS and 64-GiB persistent data disks.
The recorded VNet is `vnet-epolymind-private-dev`, subnet `snet-polymind-vm`,
NSG `nsg-epolymind-vm-dev`, NAT `nat-epolymind-vm-dev` and NAT-only public IP
`pip-epolymind-nat-dev`. The VM NIC has no public IP; NAT's public IP does not expose
the application. Recorded custom denies isolate peered AKS CIDR `10.224.0.0/12` and
unsolicited ingress; the earlier cloud-init SSH failure was repaired. Later private access,
disk remount, images/models and deallocation are operator-reported historical outcomes.
None is a fresh resource observation today.

At activation observe only: approved subscription/resource identity and permissions;
current VM power/SKU/location/NIC/no-public-IP; both disks and attachments; subnet/NAT/IP,
effective NSG/routes and AKS isolation; applicable rates/residual owners; then guest host
trust/privileges, mount/images/available capacity and actual enforcement. Do not rediscover
West Europe SKUs, reprovision the VM, repeat bootstrap/A9 or query keys. A stopped AKS may
still have billable disks, endpoints, public IP/load-balancer or ancillary resources; its
existing services are excluded from this deployment, not asserted free.

The concrete unclosed security condition is destination enforcement. Priority-200 outbound
Internet TCP443 permits arbitrary HTTPS. An effective host control may already exist, but
the records do not prove one. Under A2 inspect both host-originated traffic and Docker
forwarded traffic, not just INPUT or a firewall status line. The minimum correction, if
absent, is a persistent narrow rule set in the existing host/network mechanism, covering
DNS, approved Entra discovery/JWKS/token destinations, required Tailscale control/relay
paths and the exact approved provider destination. Preserve private SSH, established
traffic, internal Redis/Chroma and platform routes needed by the VM. Include destination
resolution/change handling; a static stale IP list or a broad Azure/Internet TCP 443 exception
is not sufficient. No new firewall service, proxy platform or application adapter is
prescribed. Review exact rules and rollback with the network custodian before mutation;
there is no safe universal rule command without current interfaces/rules/destinations.
Prove applicable allow/deny paths without an inference/model-list/provider-readiness probe.
If the existing mechanism cannot enforce the accepted policy, stop for a narrowly reviewed
network correction; do not broaden this task into a redesign.

The private contract is `https://polymind.test:9443`, callback
`https://polymind.test:9443/oauth2callback`, SAN `DNS:polymind.test`, exact Host and
WebSocket Origin. Windows resolves the name to `127.0.0.1`; Windows-native SSH forwards
local loopback 9443 to VM loopback 9443 over the trusted Tailscale endpoint. No public
binding or direct API/UI/Redis/Chroma listener is allowed. Compare the host key to the
independent retained reference before authentication; `ssh-keyscan` or a first-use prompt
alone is insufficient. Keep the existing protected key and disabled agent. Native Entra
secrets require the accepted browser registration, tenant metadata, delegated
`access_as_user`, `expose_tokens=["access"]` and unchanged cookie. The API independently
requires tenant-v2 API access tokens, exact `PolyMind.L1Operator`, enrollment and ownership.
Configuration/local bootstrap acceptance does not prove the actual deployed login.

R11 reports CRL 0x02 last update `2026-11-30T19:48:10Z`, refresh deadline
**`2026-12-06T19:48:10Z`**, nextUpdate/expiry **`2026-12-07T19:48:10Z`**. This supersedes
the initial-CRL dates in R4, without asserting a new check. The proposed 5 December window
ends before the refresh deadline. Still verify the actual accepted CRL, signatures, chain,
hostname, serverAuth, leaf/key match and nonrevocation at installation. If rescheduled
across the refresh deadline, require separately accepted custodian maintenance and
re-review the TLS descriptor's public CRL material before relying on it; never extend
dates or overwrite the old approval silently. Root/leaf replacement is not required merely
because a CRL needs maintenance. Historical leaf renewal-by is 25 January 2027, expiry
24 February; browser credential reported expiry is 25 May 2027. Verify actual applicability.
Manual browser revocation/trust-withdrawal risk remains accepted procedurally, not automated.
CA and independent signer private keys remain off VM; only server key and required runtime
credentials are installed. Encrypted CA backup is not a TLS transfer artifact.

| Genuine remaining blocker | Consequence | Minimum action; engineering implication |
|---|---|---|
| A1/A2 absent | No activation, spending, connection, installation or lifecycle action permitted | Accept bounded packet; no software change. |
| Destination allowlist unclosed | Private ingress alone cannot satisfy deployment security | Verify effective rules or correct only the host/network control before C; operational correction may be necessary, application change not established. |
| Use-time expiry/change/custody or host/artifact/disk mismatch | Accepted package cannot safely be installed on assumptions | Verify affected fact once; stop and reconcile/obtain specific renewed acceptance if failed. Do not invalidate/reissue the whole WP2 package. |
| Historical restriction/obligation continuity cannot be honored, competing writer, partial/incompatible authority set | Initialization/reopen unsafe | Preserve state, reconcile with custodians; no reset, copying or implicit schema/policy migration. Existing accepted new-domain decision is reused if still applicable. |
| Missing receiver dependencies/privileges, unsafe mounts or partial credential installation | Installation cannot be accepted | Stop for scoped correction; no new dependencies/privilege grants by default and no automatic retry. |
| Insufficient reviewers/backup/runway/cost headroom | Remaining session unsafe | Preserve stopped state, back up as possible and deallocate; book a separately authorized window. |

No evidenced software ENGINEERING_GAP remains. Current destination proof and a possible
scoped operational network correction are real prerequisites, not reasons to rerun CI or
start a new implementation phase. A concrete failure at activation may warrant subsequent
targeted engineering; this report cannot prejudge its outcome.

## Accepted WP2 producer-to-consumer contracts and image compatibility

The coordinator's final receipt has `DISABLED_RUNTIME_READBACK=true`,
`INDEPENDENT_CHECKPOINTS_COMPLETED=true`, `ACTUAL_DEPLOYMENT_ACCEPTED=false`,
`PRODUCTION_AUTHORITIES_INITIALIZED=false` and `PAID_INFERENCE_AUTHORIZED=false`.
R3 accepts the actual preparation outcome on supplied operator evidence. No private bytes
were inspected here. Reuse its six accepted checkpoints: DECISION_L, RUNTIME_TRUST,
provider, streamlit, tls-pair and CLOSURE. Their reference custody and destination readback
are needed; their repeated production is not.

| Accepted producer output | WP3 consumer and destination contract | What remains to verify at destination |
|---|---|---|
| Financial set: approved pricing/quota/admission, decision, continuity/forecast | R6 `candidate/publish`; coordinator `assemble` embeds accepted policy/catalog/key in configuration; R9 SecurityRuntime/ledger/admission enforce those values | Exact accepted configuration and ordinary QuotaPolicy (`evaluation=None`), owner/tenant allocation, historical commitments and current applicability. Financial files/reference are custody evidence, not extra DBs to import. |
| Runtime set `configuration.json`, `manifest.json` | R8 `/state` under host `/srv/polymind/operator`; runtime requires production OIDC/governance, stable first-three authority paths and HTTPS v1 endpoint | Accepted bytes/modes, full effective settings; permissions false, approvals [], Chat null, provider file mount. Runtime defaults do not replace accepted WP2 values. |
| Approved source bytes and `source-approval.json`; owner-bound `plan.json`/objects | Approved source record is embedded in manifest; bytes go to `/state/sources/<approved SHA256>`. Runtime rehashes and derives canonical owner from issuer/tenant/sub | Retain genuine approval/plan and references separately; no direct plan-file import or preparation-object tree copy into production. Runtime creates its canonical objects through the actual workflow later. |
| `verification/trust.json`, `revoked.json` | R9 live ApprovalTrust, authoritative UUID revocations; `/etc/polymind/execution-authority` mounted read-only at `/run/secrets/execution-authority` | Current complete accepted set, UID10001 access/private modes, same operator/key/replay metadata, no JWT/signing key in disabled lane. Web consumption later lives in actions.sqlite; historical CLI markers stay in custody. |
| Three encrypted artifacts and independently accepted descriptors | R7 fixed root descriptor paths and `install/verify`; final `/etc/polymind/secrets/{provider,streamlit.toml,tls.crt,tls.key}` | Exact type/bytes/hashes/provenance, original cookie, TLS/current CRL and actual guest privileges/access; format acceptance does not establish provider entitlement or browser acceptance. |
| Pinned `docker-compose.yml`, populated `compose.env` | Coordinator replaces only two vendor tags; install accepted YAML bytes as `/opt/polymind/docker-compose.phase19.yml` and env as `/etc/polymind/compose.env` | Whole-byte comparison to independent closure references, paths/images/loopback origin; do not overwrite with tag-based repository Compose. Filename mapping changes no YAML bytes. |
| `closure.json`, review records, financial integrity reference | Custodian's integrated acceptance/readback chain | Keep outside application mount unless required as separately protected evidence; compare accepted outputs on handoff without exposing fingerprints or treating co-transferred hashes as authenticity. |

R6 coordinator and historical driver intentionally pin baseline
`cc17bd846dc2d3b31a4d0842e36a1cf620b1cc2c`. The latest test fix substitutes Git responses
only inside tests. Running WP2 again at current HEAD would encounter that deliberate baseline
guard; this is not a package-consumption failure. WP3 has no requirement to invoke the
coordinator or advance its constants. Preserve the accepted reviewed identity and original
reference records. Consume resulting schema/bytes with the reviewed unchanged production
runtime. A later relevant byte/schema change requires affected compatibility review, not
retrospective invalidation of the completed WP2 run.

The reviewed app identity is
`sha256:9f386acf8bddcb5d01bb028151caae24b5df604f8a56c00b7b39c7e0f8298c02`,
revision label `7bf82dc2da4a9f29561a5f493b690502c0090eb0`, historically linux/amd64 and
UID:GID10001:10001. A new read-only Git byte comparison here found **135/135 existing
serving Python files unchanged** across api/config/deployment-phase19/documents/governance/
graph/llm/memory/rag/security/tools/ui. Dockerfile, both requirements files,
config/model_artifacts.py, scripts/fetch_models.py and production Compose are unchanged.
Later additions are native identity-bootstrap/maintenance/preparation tools and tests/docs;
the bootstrap is not imported by the serving entrypoint. Inert origin/OIDC example changes
and `.dockerignore` maintenance exclusion mean global build contexts differ; no binary or
reproducible-build equality is asserted. The current successful CI build is not a transferred
replacement image. **Reuse the reviewed image after guest identity checks; no rebuild is
required by this task.** Failed identity or a later serving/dependency/model change would
require a separately reviewed replacement.

Accepted Azure vendor references are Redis
`redis@sha256:7f7d30b7fdd09467bac58198a1f166dd69789d348d4fe859cccb20e0cf287fbe`
and Chroma
`chromadb/chroma@sha256:1e0b73a187a28757c572acba508c46f48c9e8b0acaf5c20e6d95cdedce1acdf6`.
The historical different local Redis ID is not a substitute or evidence of equivalent
platform/manifest identity. Verify guest RepoDigests/platform privately. Do not pull/build
by default. Baked CPU models under `/opt/polymind/models` are all-MiniLM-L6-v2 revision
`1110a243fdf4706b3f48f1d95db1a4f5529b4d41` and ms-marco-MiniLM-L-6-v2 revision
`c5ee24cb16019beea0893ab7796b1df96625c6b8`. `validate_model_artifacts` checks config-file
presence, not complete model authenticity; reuse reviewed image provenance and historical
offline loading, then actual initialization/loading. No runtime model download is required.

## Financial bounds, proposed window and A1/A2 packet

| Accepted WP2 component | EUR |
|---|---:|
| Aggregate authority | 5.000 |
| Historical reserve | 0.140 |
| December exposure allowance | 0.100 |
| Model allocation | 0.500 |
| Tax contingency | 0.115 |
| Network contingency | 0.100 |
| Total accounted allocation | 0.955 |
| Remaining authority | 4.045 |

These are prospective bounds, not invoices or grants to spend. R3's historical settled
EUR0.136376926744977867 plus unresolved EUR0.000381017280900446 requires reserve
EUR0.136757944025878313, covered by EUR0.140. Owner/tenant caps cover the same activity
and are not additive. Preserve the difference and the EUR0.100 exposure allowance; an empty
December billing result does not imply zero exposure. Do not substitute the historical
evaluation overlay's EUR5 cap for the accepted ordinary EUR0.500 model allocation.

`budget()` creates Decision L's prospective basis from UTC midnight of its preparation
date for seven days; `validate_pricing_basis()` requires aware `valid_from <= now <
valid_until`, duration at most 604800 seconds, and accepted change conditions. R3 supplies
no exact private execution dates. A 2 December basis would expire 9 December 00:00 UTC;
a 3 December basis would expire 10 December 00:00 UTC. These are examples derived from
code, not observations of the accepted Decision L. Custodian must read its actual bound
before use and require the entire intended paid window to fit; no automatic date extension.
The accepted estimate uses USD0.75/4.50 per million input/output tokens, assumed
EUR1.10/USD and 25% price allowance, with separately itemized tax/network contingencies.
Stop on model/category/price/terms/FX-bound change, loss of coordinated exclusive use,
unknown liability or expiry. Review exact source approval expiry, identity/custody changes,
quota/consumer/obligation/headroom and trust changes as well. WP3 performs no paid dispatch,
but it cannot install knowingly invalid financial configuration as ready. Only affected
evidence/acceptance needs renewal; Decision L is preparation-only, not A4.

**Proposed session: 5 December 2026, 10:00–16:00 UTC, maximum six allocated hours.**
Begin closure no later than **15:15 UTC**; no new work after that point. Deallocation
must be confirmed by **16:00 UTC**. Do not start a paid plan after **14:15 UTC** or
without at least its reviewed end-to-end execution/review allowance plus the 45-minute
shutdown reserve; use the earlier limit when measured work needs longer. These dates and
amounts are proposals for acceptance, not authorization or a scheduled automation. If not
accepted/ready in time, keep deallocated and obtain a new specific window.

Propose a separate **EUR4.00 infrastructure ceiling** for attributable session compute,
network, disk operations/retention during the window and necessary backup/transfer charges,
with **EUR0.75 reserved inside it for closure**. This neither draws from nor increases the
WP2 EUR5 model authority. If incremental service charges overlap another accepted allocation,
identify the payer once; do not double count or silently use model reserves for Azure compute.
No new paid services, snapshots or capacity upgrades are included. Historical/residual
charges outside the window need explicit owners and separate retention acceptance.

R5's 24 November retail USD estimates are VM 0.107/hour, NAT 0.045/hour, NAT-IP 0.005/hour,
each 64-GiB disk 4.80/month, NAT processing 0.045/GB and disk operations 0.002/10,000.
Using illustrative 730-hour disk proration, six hours is USD0.642 compute +0.300 NAT/IP
+0.078904 disks = **USD1.020904 fixed**. Applying explicitly hypothetical EUR1.10/USD,
25% uncertainty and 23% tax gives about **EUR1.73 fixed**. These planning factors do not
establish current billing FX/tax or transfer charges. Forty-five minutes of the same fixed
resources is about EUR0.22 on that basis; the EUR0.75 reserve allows additional closure
transfer/operations uncertainty. Before activation accept current applicable rates and a
bounded backup/traffic allowance within EUR4.00; stop if the forecast cannot fit. Use elapsed
allocation and conservative known charges, not delayed billing as a real-time hard cap.
At EUR3.25 forecast consumption, use only the closure reserve and stop additional work.

Deallocation leaves NAT/IP about USD1.20/day (USD36.50/730-hour month) and two disks about
USD9.60/month on those dated rates, before traffic/operations/other legacy resources.
Retained idle subtotal is about USD46.10/month, not a current invoice. A1 must name residual
owners and review dates, including the recorded 24 December disk-retention review. Removing
NAT/IP may be worthwhile after the session but needs dependency review and separate explicit
deletion approval; detachment alone does not stop NAT resource-hours. No deletion is proposed
as a prerequisite or automatic closure action.

| Acceptance | Exact scope to fill/accept in the existing operator decision record |
|---|---|
| A1 resource/spend | Named approved subscription and operator; existing rg/VM/SKU/region, attached two disks/NIC/private network/NAT/IP only; one start, bounded operations and deallocation, proposed UTC window and EUR4.00 ceiling with EUR0.75 reserve; current-rate/traffic forecast and all retained-cost owners. Read-only inspection of existing AKS/isolation and agreed residual dependencies, no AKS activation. |
| A1 shutdown custody | Primary and backup cutoff/deallocation operator, independent authenticated management path, 15:15 closure/16:00 verified deallocation, emergency action on access loss, no reliance on guest shutdown. Confirm both operators are available; no unsupervised promise of future shutdown. |
| A2 access/network | Existing private Tailscale/SSH endpoint and independent host reference; existing interactive key/root-custodian rights; exact origin/callback/Windows trust; inspect destination rules and apply only separately reviewed concrete narrow correction with rollback preserving access/isolation. No public IP/listener, new Entra app, broad sudo, agent enablement or blanket firewall exception. |
| A2 protected installation/lifecycle | Accepted source/runtime/env/Compose/public verification sets and three separately authorized credentials; approved exact receiver identity/root descriptors; existing private paths/modes; deliberate all-seven lifecycle choice with historical continuity; no signer/CA private key transfer, history reset or migration. Installation and initialization must be explicit, not inferred from VM-start authority. |
| A2 disabled startup and same-session WP4/recovery scope | One API/runner, UI/gateway, zero-inference readiness/browser/security checks, stopped off-disk baseline snapshot/isolated restore and disabled restart; name backup destinations/custodians/retention. Accept existing manual PKI revocation limitations and current CRL. Enabling boot startup is a separate deliberate acceptance within this scope. |
| Conditional later checkpoint | A3 exact provider/data transmission, A4 current model spend/quota and A5 independent final resource-bound permissions remain separate WP5 decisions. Unavailable signer/reviewers, uncertainty or inadequate runway means close/deallocate without inference. |

No A1/A2 acceptance is recorded by this assessment. The packet adds no new approval
framework or register; it specifies the scope for the existing decisions.

## Consolidated proposed operator sequence

**Every command below is PROPOSED_NOT_EXECUTED.** Use only after the relevant explicit
authorization. Inspect output privately; return sanitized check names/status, not raw
JSON/configuration, tokens, private paths/fingerprints or logs. Stop at failed acceptance
points; a successful command alone does not establish the whole point. Variables represent
custodian-selected reviewed nonsecret identifiers/paths, never credential values. No complete
automated deployment CLI exists or is proposed. Referenced protected install actions remain
trusted custodian work under the existing guides.

### 1. Accept scope, verify current infrastructure, then start — B01

Before allocation, custodians confirm actual accepted package references/validity, source and
Decision L windows/change conditions, current CRL, known host reference, continuous operator
coverage and independently protected off-disk backup capacity. Reuse completed decisions and
artifacts; do not open old tokens, regenerate cookie/keys, run coordinator or initialize locally.
In an existing authenticated Azure CLI terminal, select the separately accepted subscription
explicitly for every command; no login/account switching is implied:

```bash
az account show --query '{subscription:id,state:state}' -o json --only-show-errors
az vm show --subscription "$WP3_SUBSCRIPTION" -g rg-epolymind -n vm-epolymind-dev --query '{id:id,location:location,sku:hardwareProfile.vmSize,disks:storageProfile,nics:networkProfile.networkInterfaces}' -o json --only-show-errors
az vm get-instance-view --subscription "$WP3_SUBSCRIPTION" -g rg-epolymind -n vm-epolymind-dev --query 'instanceView.statuses[].code' -o json --only-show-errors
az network nic show --subscription "$WP3_SUBSCRIPTION" -g rg-epolymind -n vm-epolymind-devVMNic --query '{ip:ipConfigurations,forwarding:enableIPForwarding,nsg:networkSecurityGroup}' -o json --only-show-errors
az network vnet subnet show --subscription "$WP3_SUBSCRIPTION" -g rg-epolymind --vnet-name vnet-epolymind-private-dev -n snet-polymind-vm --query '{nsg:networkSecurityGroup,nat:natGateway,defaultOutboundAccess:defaultOutboundAccess}' -o json --only-show-errors
az disk show --subscription "$WP3_SUBSCRIPTION" --ids "$WP3_OS_DISK_ID" --query '{id:id,state:diskState,owner:managedBy,size:diskSizeGb,sku:sku.name}' -o json --only-show-errors
az disk show --subscription "$WP3_SUBSCRIPTION" --ids "$WP3_DATA_DISK_ID" --query '{id:id,state:diskState,owner:managedBy,size:diskSizeGb,sku:sku.name}' -o json --only-show-errors
az network nat gateway show --subscription "$WP3_SUBSCRIPTION" -g rg-epolymind -n nat-epolymind-vm-dev --query '{state:provisioningState,ip:publicIpAddresses}' -o json --only-show-errors
az network public-ip show --subscription "$WP3_SUBSCRIPTION" -g rg-epolymind -n pip-epolymind-nat-dev --query '{sku:sku.name,allocation:publicIPAllocationMethod,attachment:ipConfiguration,nat:natGateway}' -o json --only-show-errors
az aks show --subscription "$WP3_SUBSCRIPTION" -g rg-epolymind -n epolymind-aks-dev --query '{power:powerState.code,state:provisioningState}' -o json --only-show-errors
az vm start --subscription "$WP3_SUBSCRIPTION" -g rg-epolymind -n vm-epolymind-dev --only-show-errors
```

Read disk IDs from the approved VM projection and compare with retained references before
the two disk calls. Confirm current cost inputs from the approved rate/financial source;
no subscription-wide discovery or repeated empty billing poll is required. If a VM already
runs, stop and reconcile allocation start/cost and any running services before proceeding;
do not restart or assume an unused window. Start only after scope/no-public-IP/disk/retained
resource checks pass. Effective NSG/routes may need the VM running; verify immediately in
step 2. Expected sanitized acceptance: `B01 scope/window/cost PASS; activation observed`.

### 2. Verify trusted guest, network, disk and cached artifacts — B02–B04

Use the existing interactive Windows OpenSSH options from R7, private approved endpoint,
`IdentitiesOnly=yes`, `StrictHostKeyChecking=yes`, `BatchMode=no`. Compare independently
trusted host fingerprint/known_hosts before connecting; preserve the key passphrase and
disabled agent. Once connected, reuse one maintenance terminal where custody permits:

```bash
sudo -l
date -u
findmnt -no SOURCE,UUID,FSTYPE,TARGET,OPTIONS --target /srv/polymind
lsblk -o NAME,SIZE,FSTYPE,UUID,MOUNTPOINTS
sudo stat -c '%F %u:%g %a %h' /srv/polymind /srv/polymind/operator /srv/polymind/operator/private /srv/polymind/operator/private/objects /srv/polymind/operator/sources /srv/polymind/redis /srv/polymind/chroma
df -h /srv/polymind
free -m
sudo docker version
sudo docker compose version
sudo docker ps --format '{{.Names}} {{.Status}} {{.Ports}}'
sudo ss -lntp
sudo systemctl is-enabled polymind.service
sudo docker image inspect sha256:9f386acf8bddcb5d01bb028151caae24b5df604f8a56c00b7b39c7e0f8298c02 --format '{{.Id}} {{.Os}}/{{.Architecture}} {{.Config.User}} {{index .Config.Labels "org.opencontainers.image.revision"}}'
sudo docker image inspect redis@sha256:7f7d30b7fdd09467bac58198a1f166dd69789d348d4fe859cccb20e0cf287fbe chromadb/chroma@sha256:1e0b73a187a28757c572acba508c46f48c9e8b0acaf5c20e6d95cdedce1acdf6 --format '{{.Os}}/{{.Architecture}} {{json .RepoDigests}}'
```

`is-enabled` may report absent/disabled with a nonzero exit; treat this as an observed state,
not an instruction to enable. Stop/resolve any unexpected automatic startup before installing.
Disk must be UUID **`c95e5fce-443b-4d90-9160-8b67758f12d9`**, ext4 at `/srv/polymind`;
check retained fstab/mount dependency. Never follow changing `/dev/sdX` names into formatting.
Operator/private/objects/sources and Chroma are 10001:10001, Redis 999:999, private directories
0700; `/srv/polymind` is the protected root-custodied backup domain. Require at least 20%
disk free and adequate host memory; repair only confirmed dedicated-path discrepancies.

From the management terminal, inspect NIC effective policy/routes, retaining original AKS
deny and no public ingress. In the guest inspect the existing firewall backend, for example:

```bash
az network nic list-effective-nsg --subscription "$WP3_SUBSCRIPTION" -g rg-epolymind -n vm-epolymind-devVMNic -o json --only-show-errors
az network nic show-effective-route-table --subscription "$WP3_SUBSCRIPTION" -g rg-epolymind -n vm-epolymind-devVMNic -o json --only-show-errors
```

```bash
sudo nft list ruleset
sudo iptables -S OUTPUT
sudo iptables -S DOCKER-USER
```

Use the installed applicable backend; command absence is not evidence that enforcement
passes. Inspect rule ordering, bridge forwarding, IPv4/IPv6 applicability, persistence and
approved destination coverage. If absent, apply only the network custodian's separately
reviewed narrow correction/rollback from the earlier security section, then verify the
affected allow/deny paths. Stop before C on unresolved broad egress or lost isolation.
Do not call the provider, scan AKS or pull images as a test. Accept `B02 host/access PASS;
B03 private ingress/isolation/destinations PASS; B04 mount/images/capacity PASS` only on
actual evidence. No such output has been obtained in this review.

### 3. Install accepted exact sets and credentials with services stopped — C01/C02

Confirm no API/runner/UI/gateway or competing maintenance writer; keep automatic startup
disabled. Under R7's existing root-custodied workflow verify guest Python 3.11+/tomllib,
GPG/GPGconf/OpenSSL 3, memfd/procfs/filesystem support and root privileges; absence stops.
Transfer the reviewed standalone receiver as protected root-owned code, not as app-image
content. Its source hash checked here is
`e893cb6ac209aca7864d1c9ffab13c6c0f57617d75dee2d4bf21384df061ce97`.
Compare to independent accepted custody before use. `/etc/polymind` and secrets are
root:10001 mode 0710; transfer-approvals root:root 0700, descriptor files root:root 0600;
receiver root:root 0600 under protected root ancestors. No sudoers change or root upload grant.

Provision each accepted descriptor through the authorized independent root custodian,
separate from unprivileged ciphertext staging. Use R7's reviewed Windows SCP/interactive
TTY procedure, new protected staging filename, and its exact install/verify commands for
provider, streamlit and tls-pair. Batch one maintenance session only where custodies allow;
keep three artifact-specific selections and approvals. Do not decrypt to disk/terminal,
put passphrases in argv/environment or run the 3.11 receiver in the Python 3.10 app image.
Representative guest commands after selecting each artifact's approved ciphertext/UID:

```bash
sudo /usr/bin/python3 -I /opt/polymind/maintenance/credential_receiver.py install provider "$WP3_PROVIDER_CIPHERTEXT" "$WP3_STAGING_UID"
sudo /usr/bin/python3 -I /opt/polymind/maintenance/credential_receiver.py verify provider
sudo /usr/bin/python3 -I /opt/polymind/maintenance/credential_receiver.py install streamlit "$WP3_STREAMLIT_CIPHERTEXT" "$WP3_STAGING_UID"
sudo /usr/bin/python3 -I /opt/polymind/maintenance/credential_receiver.py verify streamlit
sudo /usr/bin/python3 -I /opt/polymind/maintenance/credential_receiver.py install tls-pair "$WP3_TLS_CIPHERTEXT" "$WP3_STAGING_UID"
sudo /usr/bin/python3 -I /opt/polymind/maintenance/credential_receiver.py verify tls-pair
```

Expected receiver output is exactly `PASS: approved artifact verified; fixed destinations;
private metadata checked` on one line per successful command. Already installed files require
verify/reconciliation, not another install. Any pending marker/two-link file/partial pair
stops startup; receiver has no force/resume/overwrite operation. Pair publication is per-file,
not atomic as a pair. Retain encrypted originals and independent passphrase custody.

The trusted custodian separately installs accepted runtime/source/env/pinned Compose and
the complete public trust/revocation set by the existing protected file-custody process.
The receiver intentionally cannot install these. Verify source hashes and independent
references, exact final bytes, safe ancestors/no symlinks, durability and no pending state;
do not use generic overwrite commands on existing files. Create deployment.json with exact
accepted `/state` marker only for the approved production root; its content is
`{"version":"phase19-state/1","container_root":"/state"}`. Runtime/source/state files are
10001-owned 0600, private dirs 0700; env remains root 0600. Trust directory10001:10001 mode0700,
files 0600 and later read-only mount. No historical SQLite, fragment, token, signing key or
CA archive belongs in this installation. Maintain separately protected metadata/recovery
copies; hashes delivered with files are not independent authorization.

In `/opt/polymind`, a temporary shell abbreviation keeps the exact reviewed inputs visible
through the remaining commands; it is not a new saved script:

```bash
p19() { sudo docker compose --env-file /etc/polymind/compose.env -p polymind19 -f /opt/polymind/docker-compose.phase19.yml "$@"; }
p19 config --quiet
sudo stat -c '%F %u:%g %a %h' /etc/polymind/secrets/provider /etc/polymind/secrets/streamlit.toml /etc/polymind/secrets/tls.crt /etc/polymind/secrets/tls.key
sudo -u '#10001' test -r /etc/polymind/secrets/streamlit.toml
```

Repeat non-content readability tests for all four secrets and required config/trust/source
paths, plus denial for an existing authorized unrelated unprivileged identity; no account
creation. Inspect resolved Compose/mount metadata privately against the accepted inputs
(five services, immutable IDs, API state writable, secret/trust mounts read-only, no automatic
host-path creation, correct UID/GID, loopback 9443 only). Check UI/TLS mounts from their
own UID10001 containers if host tests cannot establish bind access, using only bounded
`run --rm --no-deps` non-content tests. Do not dump Compose/env/secrets or import authority
constructors as a pre-initialization test. Sanitized acceptance: `C01 three artifacts/access
PASS; C02 exact installed disabled package/verification PASS`.

If the mount-aware service unit is still absent as historically reported, the root custodian
installs the reviewed `deployment/phase19/polymind.service` bytes through the same protected
workflow, verifies its `/opt/polymind` working directory and `/srv/polymind` prerequisites,
and reloads systemd. Reconcile any existing unit rather than overwrite it. Keep boot enablement
disabled unless explicitly accepted; installing a unit does not authorize startup. Manual
Compose starts below must also recheck the UUID mount immediately before use; they do not
automatically invoke the unit's mount guard.

### 4. Start persistent data services, check installed inputs — C03

```bash
sudo mountpoint --quiet /srv/polymind
findmnt -no UUID,FSTYPE,TARGET --target /srv/polymind
p19 up -d --no-build --pull never --wait --wait-timeout 240 redis chroma
p19 ps
p19 exec -T redis redis-cli ping
p19 exec -T redis redis-cli CONFIG GET appendonly appendfsync maxmemory-policy
```

Expect Redis PONG/AOF yes/everysec/noeviction and both data services healthy; inspect
actual `/data` bind sources/owners and Chroma persistence/heartbeat through its existing
healthcheck. No user vectors/memory content readout. API/UI/gateway remain stopped.
Use the same image and mounts for a bounded pure installed configuration/source/model-file
check before any lifecycle construction:

```bash
p19 run --rm --no-deps --pull never -T api python - <<'PY'
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from config.model_artifacts import validate_model_artifacts
from deployment.phase19.runtime import configuration, RuntimeManifest
from deployment.phase19.storage import private_path
root = Path('/state')
cfg = configuration(root)
m = RuntimeManifest.model_validate_json(private_path(root/'manifest.json', directory=False).read_text())
assert m.execution_permissions is False and not m.approvals and m.chat is None
assert m.execution_authority_root == '/run/secrets/execution-authority'
now = datetime.now(timezone.utc)
for source in m.sources:
    raw = private_path(root/'sources'/source.sha256, directory=False).read_bytes()
    assert len(raw) <= 1_000_000 and sha256(raw).hexdigest() == source.sha256
    assert source.approved_at <= now < source.expires_at
validate_model_artifacts(cfg.MODEL_ARTIFACT_DIR)
print('PASS: installed disabled configuration/source/model-file checks')
PY
```

This does not acquire the lifecycle lock or build authorities/providers; it is appropriate
only while other application/maintenance writers are stopped. It supplements independent
byte-reference checks, not a repeat WP2 preparation or complete credential/model-load proof.
If it fails, keep output private and return a sanitized failure; do not publish tracebacks.
Actual model loading and full source/owner binding occur during build in step 5. Accept
`C03 persistent dependencies PASS` only after service health and installed checks.

### 5. Explicit initialize-or-reopen decision and verification — C04

The seven production authorities are security.sqlite (identity/restrictions/grants),
governance.sqlite (budgets/reservations/UNKNOWN/settlements), admission.sqlite (shared quota
and dispatch), jobs.sqlite (jobs/leases/checkpoints), pilot.sqlite (session/binding/stop
state), actions.sqlite (intents/results/consumed execution calls), and publication.sqlite
(canonical publication truth). Canonical objects and Redis/Chroma persistence accompany
them; no authority can be omitted from recovery.

The CLI holds a persistent POSIX flock at `/state/runtime.lock` throughout preflight,
construction and serving/cleanup. Do not unlink the lock inode, add replicas/workers/reload
or run checks/backup concurrently with API. Durable backing must be the actual local
ext4/xfs/btrfs mount; production configuration rejects overlay/tmpfs/NFS/SMB. `check` is
not a pure pre-initialization validator: it takes this lock and requires all seven DBs.

Before choosing lifecycle, the authority/finance/security custodian confirms the accepted
dedicated new-domain decision still honors historical identity/disabled states/epochs,
grants/revocations, 12 CLI replay markers, consumed permissions, settled/UNKNOWN obligations
and request/token/cost windows. Historical records remain immutable in custody. A new
empty security DB must not reactivate an existing restriction; a new ledger must not
regrant spent authority. The ordinary prospective limits, reserve/exposure accounting,
same provider key/policy, exclusive consumer coordination and genuinely new live permission
IDs must remain effective across domains. No distributed lock coordinates other historical
consumers. An unresolved restriction/obligation or active competing consumer stops this
decision; a historical zero is not current proof. Initialization creates schemas/binding,
not a Principal login or permission grant.

Privately count all seven exact expected paths, including unsafe/symlink/sidecar or unexpected
state, with all application writers stopped. Select exactly one branch:

| Observed state | Permitted action |
|---|---|
| All seven absent, no unexplained prior runtime/sidecars/objects, accepted new domain still applicable | After explicit lifecycle approval run initialize once. |
| All seven present and trusted complete compatible production set | Do not initialize; verify metadata/schema/integrity, exact stored pilot/config/path/source/policy/catalog and current restrictions, then reopen. |
| Any partial, corrupt, unexpected, incompatible or uncertain set | Stop. Preserve all files/sidecars/objects and custody evidence; no deleting, cloning, historical DB copying or silent migration. |

```bash
# Only for the explicitly approved all-absent branch:
p19 run --rm --no-deps --pull never api python -m deployment.phase19 initialize /state
# Only after complete-set verification, with API stopped, for either successful branch:
p19 run --rm --no-deps --pull never api python -m deployment.phase19 check /state
```

Successful lifecycle commands exit 0 silently. Expected failure is the existing sanitized
`Phase 19 configuration/state unavailable; trusted reconciliation required.` A zero check
exit proves storage preflight/configuration only, not full runtime semantics. Verify all
seven separately: 10001 ownership, private single-link regular files, `PRAGMA user_version=1`,
SQLite quick/integrity checks using read-only connections, expected schemas and canonical
object paths; summarize count 7/integrity 7/modes PASS without rows. Actual initialize builds
security → governance → admission → jobs/publication → pilot → actions, loading CPU models
and retrieval along the way. A failure can leave partial state after early DB creation;
there is no all-seven atomic transaction. Never rerun initialize to fix it. On reopen,
actual constructors enforce schema and persisted policy/catalog/pilot binding. Historical
path/overlay incompatibility cannot be solved by editing files or copying just three DBs.

Accept `C04 approved lifecycle PASS; seven complete; single writer; execution disabled`
only with metadata/integrity, full successful construction and continuity evidence. A failed
or uncertain initialization is preserved as an incident for scoped reconciliation, with
deallocation still due; the backup utility requires a complete set, so preserve partial
evidence through trusted custody without calling it a valid complete snapshot.

### 6. Hand off disabled startup to WP4, retain the conditional paid checkpoint

WP3 can hand off the installed/lifecycle-complete stack with data services healthy and
API/UI/gateway stopped. Under the explicitly included WP4 startup scope, the same window
then runs the reviewed health ordering, with no build/pull:

```bash
sudo mountpoint --quiet /srv/polymind
findmnt -no UUID,FSTYPE,TARGET --target /srv/polymind
p19 up -d --no-build --pull never --wait --wait-timeout 240
p19 ps
p19 stats --no-stream
p19 exec -T api python -c "import urllib.request; r=urllib.request.urlopen('http://127.0.0.1:8001/ready',timeout=4); print('ready HTTP',r.status)"
```

API owns one LocalRunner, followed by UI and gateway. Retain all read-only roots/capability
drops and 127.0.0.1:9443 only. Readiness is administrative, not provider readiness. It may
fetch Entra JWKS; approved identity HTTPS/DNS access is necessary. It does not invoke
`provider.check_readiness()` or call `/models`/`chat/completions`. Setting readiness retries 0
alone is not a network-denial mechanism; avoid invoking the provider probe altogether.

Windows tunnel template after independent endpoint/key verification (variables selected
privately as in R7):

```powershell
& "$env:WINDIR\System32\OpenSSH\ssh.exe" -N -i $Identity -o IdentitiesOnly=yes -o StrictHostKeyChecking=yes -o BatchMode=no -o ExitOnForwardFailure=yes -L 127.0.0.1:9443:127.0.0.1:9443 $SshTarget
```

WP4 verifies actual trusted TLS/native login/API scope/enrollment, unauthenticated and
wrong-role/tenant/owner/expiry/logout denial, sources/context and blocked Start/Question/Chat.
Use only authorized test identities/denial methods; do not synthesize production tokens or
misuse another user's credentials. approvals=[] correctly yields no approved session; do
not add one to make the screen look active. No provider dispatch/reservation/consumption
delta attributable to this deployment is permitted. Record sanitized D01–D03 outcomes and
actual host/container memory/CPU/disk/readiness observations. Aggregate service memory caps
sum 5.625 GiB; CPU caps sum 3.75 on a 2-vCPU host, so caps are not a capacity measurement. Retain
the proposed below 6 GiB total/no OOM or sustained swap/20% disk-free acceptance and observe
actual latency; failures stop work rather than trigger an automatic VM upgrade.

Before paid work, perform one baseline stopped off-disk snapshot, isolated restore/integrity
and controlled disabled restart using the recovery section. Then, only if WP4 and basic
recovery pass and enough runway remains, consider separate A3/A4/A5. Reuse WP2's source-derived
plan: expected three managed calls + one document question + one Chat; seven-call capacity
forecast is not authorization for extra calls. Two resource-specific independent live
permissions are required (Documents synthesis/question, and Chat), signed off VM against
the actual final frozen configuration. Execution-enabled configuration/session/Chat changes
require explicit transition/restart and fresh final binding/readiness/denial checks; no
blind flag edit or old JWT. Two accepted digest reviews precede presentation/question;
two separate answer reviews precede release. Review/signing delays that cannot fit mean
preserve and deallocate, without paid execution. WP3 does not perform that transition.

## Recovery, interruption and session planning

Before activation, name an off-disk protected durable backup destination and isolation
target, custodians/retention and an independent management/deallocation operator. A copy on
the same Azure data disk is not recovery custody. The backup utility copies the whole data
tree, preserving mixed numeric ownership, inventory hashes and all seven databases; secrets,
descriptors, trust/revocations, accepted config/image identities outside that tree require
separate protected recovery custody. SHA256 detects corruption, not malicious substitution.
No extra archive/registry or secret aggregation file is introduced.

On safe interruption, stop admitting work through the current authorized workflow if active,
allow bounded work to finish, preserve/reconcile unknown reservations and intent/execution
consumption without replay/refund, then stop all five services. In WP3's disabled lane there
should be no inference to drain. Do not call stop controls through ad hoc database writes.
Use the existing Compose timeout and verify every service is stopped, including Redis AOF
flush and Chroma. Lock acquisition alone cannot establish stopped vendor writers:

```bash
p19 stop --timeout 90
p19 ps --all
```

Use R8's existing backup CLI under a trusted root Python environment with its dependencies;
do not install packages on the guest to make it work. The guide's CLI forms, applicable only
where reviewed root-custodied code/dependencies are already installed, are:

```bash
sudo python3 -m deployment.phase19.backup snapshot /srv/polymind "$WP3_NEW_BACKUP" --writers-stopped
sudo python3 -m deployment.phase19.backup restore "$WP3_NEW_BACKUP" "$WP3_NEW_ISOLATED_RESTORE"
```

If the guest lacks that Python environment, the reviewed image already contains the existing
CLI/dependencies. An explicitly accepted alternative uses a bounded network-disabled root
maintenance container, with only the stopped data and approved off-disk/isolated parents
bound. No image build or package installation is needed. Example forms (select this route
or the host route, not both):

```bash
sudo docker run --rm --pull never --network none --read-only --user 0:0 \
  --cap-drop ALL --cap-add CHOWN --cap-add DAC_OVERRIDE --cap-add FOWNER \
  --security-opt no-new-privileges:true --memory 512m --cpus 0.5 \
  --mount type=bind,src=/srv/polymind,dst=/srv/polymind \
  --mount "type=bind,src=$WP3_BACKUP_PARENT,dst=/backup" \
  sha256:9f386acf8bddcb5d01bb028151caae24b5df604f8a56c00b7b39c7e0f8298c02 \
  python -m deployment.phase19.backup snapshot /srv/polymind "/backup/$WP3_NEW_BACKUP_NAME" --writers-stopped
sudo docker run --rm --pull never --network none --read-only --user 0:0 \
  --cap-drop ALL --cap-add CHOWN --cap-add DAC_OVERRIDE --cap-add FOWNER \
  --security-opt no-new-privileges:true --memory 512m --cpus 0.5 \
  --mount "type=bind,src=$WP3_BACKUP_PARENT,dst=/backup,readonly" \
  --mount "type=bind,src=$WP3_RESTORE_PARENT,dst=/restore" \
  sha256:9f386acf8bddcb5d01bb028151caae24b5df604f8a56c00b7b39c7e0f8298c02 \
  python -m deployment.phase19.backup restore "/backup/$WP3_NEW_BACKUP_NAME" "/restore/$WP3_NEW_RESTORE_NAME"
```

Parents must be existing dedicated protected root-owned local paths, nonsymlinked and
backed by the intended independent disk/storage; leaf names must be approved new simple
names without separators/traversal. The data bind remains writable only because the
snapshot takes the existing persistent lifecycle lock. The three capabilities support
private mixed-owner reads and ownership/mode preservation; they grant no network access.
Check measured tree size, available capacity and transfer time before activation so the
complete copy can fit the closure reserve. Do not mount arbitrary host paths or copy the
restored tree back into production. These commands are proposed wrappers around the existing
utility, not newly executed container/restore evidence.

Both destinations must be approved new absolute paths; snapshot must be off the source
disk with enough capacity, and restore isolated from every live service. The command
imports reviewed code; use the reviewed code/dependencies rather than an untrusted
user-writable checkout as root. Successful commands exit 0 silently. Verify durable off-disk
copy/readback, manifest, complete seven DB integrity and mixed ownership; retain pending
partial copies privately on failure, not as accepted backups. Restore refuses an existing
target and never starts it. Basic pre-paid recovery includes one controlled disabled restart
of the production instance after the isolated integrity proof, never a concurrent live
restore clone. If restored startup is exercised, stop the original and retain identical
container paths with isolated Redis/Chroma/state and disabled external access; no inferred
permission to roll back current truth. The original E03 full reboot/rollback/fault campaign
remains PARTIAL/deferred under R2, not retrospectively passed.

After later paid work or an abort, take the final reconciled stopped whole-tree backup and
protected external-file custody readback. Never restore an older security epoch/revocation,
financial reservation/UNKNOWN, admission history, action consumption or source/publication
binding to recover apparent headroom. Reopen current complete compatible state; a genuinely
necessary recovery of older media requires independent newer-truth reconciliation first.
No reset, historical cloning or silent migration is proposed.

At cutoff, or immediately if access/cost/security/runway fails, use the independent
management terminal. Guest shutdown is insufficient. Prefer orderly stopped writers/backup
first when time permits; if the cutoff/access loss prevents it, deallocate anyway, retain
disks, record crash-consistency/backup uncertainty and require reconciliation before reopen:

```bash
az vm deallocate --subscription "$WP3_SUBSCRIPTION" -g rg-epolymind -n vm-epolymind-dev --only-show-errors
az vm get-instance-view --subscription "$WP3_SUBSCRIPTION" -g rg-epolymind -n vm-epolymind-dev --query 'instanceView.statuses[].code' -o json --only-show-errors
```

Expected management evidence includes **`PowerState/deallocated`**, not merely stopped,
request accepted or SSH disconnected. If not confirmed, the named backup operator pursues
that exact resource's management action and records remaining uncertainty/cost. No deletion,
NAT removal, volume pruning or data reset follows. Inventory retained resource charges/owners
and finish delayed billing/output reviews offline; do not leave compute allocated waiting
for them. A later window requires fresh A1/A2 and time-sensitive checks, not a WP2 rerun.

| Same-session work | Active operator/custodian effort estimate | Manual shell command launches estimate |
|---|---:|---:|
| WP3 current Azure/host/network/disk/image verification | 30–45 min | 27–36 |
| WP3 protected installation/three transfers/readbacks | 35–55 min | 20–30 |
| WP3 data services and explicit lifecycle | 20–30 min | 8–12 |
| WP4 zero-inference checks and basic recovery | 45–60 min | 10–16 |
| Conditional WP5 final decisions/binding/transition and intended validation | 45–75 min plus human quality review | 6–10; UI/reviewer actions extra |
| WP6 reconciliation/final backup/deallocation | 30–45 min, reserve 45 | 7–10 |
| **Total planning range** | **205–310 min plus review; six-hour limit still applies** | **78–114** |

WP3 subtotal is 85–130 min and 55–78 launches. A launch is one manually invoked command,
including each diagnostic/receiver/SCP; browser/reviewer actions are additional. Independent
checks can be entered together in one existing terminal, but hiding commands in loops is
not counted as fewer launches. These bottom-up estimates are not observed execution counts
or the earlier simplification report's aspirational seven provisioning launches. Existing
contract boundaries and concrete commands make that target optimistic without new tooling;
no new script is justified solely to meet it. Egress repair, distinct custodians, transfer
failure or review delays can exceed the range. If WP3 consumes more than about 130 min,
reassess WP5 feasibility immediately; never spend the shutdown reserve on optional checks.
Use one window where practical, with a disabled-deployment stop as a valid safe outcome.

## WP3 acceptance and exact WP4 handoff

WP3 may be accepted only when actual B01–B04/C01–C04 evidence establishes the authorized
resource/window/cost and private route/host/destination controls; exact disk/image/pins and
installed package/credentials/access; healthy persistent Redis/Chroma; approved historical
continuity and a successful complete seven-authority lifecycle with one writer. Verify
manifest permissions=false, approvals=[], Chat=null and absence of live permission artifacts.
No inference/provider-readiness probe or paid authorization is part of this acceptance.
All observations must be actual sanitized operator evidence with private references retained
by custodians. This report supplies none of those destination outcomes.

The handoff identifies the actual installed image/config/source/trust versions, lifecycle
branch/completeness, data-service state, cutoff/backup custodian and remaining runway. API/
UI/gateway can remain stopped until WP4 scope begins; if started within the same accepted
window, their actual security acceptance still belongs to WP4. WP4 owes private trusted
TLS/native browser/API identity, ownership/tenant/role/expiry/logout denials, truthful empty
session/blocked execution behavior, administrative readiness and capacity evidence. Basic
isolated recovery/disabled restart must pass before WP5. Provider compatibility and streaming
acceptance occur only in separately authorized WP5 validation; source rights/privacy,
finance, final signatures and output reviews remain distinct. WP6 then owes final
reconciliation/backup/deallocation/residual ownership and delayed closure.

This assessment changes no architecture, API, configuration, executable procedure, test or
status document. Provider neutrality, external inference, NDJSON boundary and existing
five-service Compose remain intact. It identifies no necessary application engineering;
the immediate work is bounded authorization and operator verification, including the
unclosed destination-control prerequisite. Phase 19B stays ACTIVE, WP2 COMPLETE, Operational
Gate A BLOCKED and Phase 19C NOT_STARTED. No deployment, infrastructure spending or paid
inference is granted by this report.

## Documentation checks and exact change inventory

Only the clean supplied prompt and this report are added. Source/reference, consistency,
security-content, whitespace and complete-diff/pre-commit review outcomes are recorded
below. No application test/compile/Docker/Helm/Azure validation
was rerun for these Markdown-only changes; successful supplied CI and dated focused evidence
are reused without invented counts or operational acceptance.

The documentation self-review traced the package producer/consumer contracts, every B/C
dependency, mount/lock/lifecycle failure paths, disabled readiness versus provider dispatch,
and historical versus current evidence. It retained the unclosed egress prerequisite and
corrected the proposed backup instructions to account for an unestablished guest Python
environment, using the existing image as a conditional alternative. It also made manual
Compose mount checks explicit instead of assuming they inherit the systemd guard. No
implementation or operational procedure file was changed to address these report findings.

A separate pre-commit review inspected both complete added-file diffs, source links,
financial labels, time/approval boundaries and the exact working-tree inventory. The
content contains proposed operations and public code/image/source identities only, no
credential material, private fingerprints, real environment file, machine-specific home
path, debug output, generated runtime artifacts, new dependency or unrelated change.
No meaningful documentation finding remains. This is review for user inspection, not a
commit operation or a declaration that live deployment checks passed.

| Check actually performed | Result |
|---|---|
| Exact local baseline and initial working tree | Expected HEAD; master; clean; no staged changes. |
| Serving/build-input comparison against reviewed image revision | 135/135 existing serving Python files and six named inputs unchanged. |
| Standalone receiver source SHA-256 | Matches R7's reviewed public source identity. |
| Relative Markdown source references | PASS; all 45 local links resolve. The CI URL is a supplied reference, not fetched. |
| Proposed command syntax | PASS; 14 Bash blocks parse with `bash -n`; the inline Python body parses with AST only. No proposed operation was executed; existing PowerShell template was compared with R7. |
| Financial/status/deadline consistency | PASS; exact Decimal allocation/reserve/cost arithmetic, all eight B/C IDs, retained statuses and later CRL dates. |
| Security-content and scope checks | PASS; no private-key/JWT/common-token patterns, local home paths, unfinished-work markers, staged changes or unexpected files. |
| Whitespace and complete-diff review | PASS; `git diff --check` exits 0. Each new file's `git diff --no-index --check /dev/null` exits 1 for the added-file difference, with no whitespace diagnostics; checked separately. |

Exact changed-file inventory:

- `docs/codex/prompts/phase_19b_wp3_readiness_review.md` — added clean task prompt.
- `docs/codex/reports/phase_19b_wp3_readiness_review.md` — added readiness assessment and proposed operator sequence.

No staging, commit or push occurred. No remote state was modified.

Final `git status --short`:

```text
?? docs/codex/prompts/phase_19b_wp3_readiness_review.md
?? docs/codex/reports/phase_19b_wp3_readiness_review.md
```

`git status` reports branch `master` and these two untracked files, with nothing staged.
`git diff --stat` is empty because both additions remain untracked; it does not count them.
The complete review includes both files using `git diff --no-index /dev/null <file>`;
existing tracked files and historical documents remain unchanged.
