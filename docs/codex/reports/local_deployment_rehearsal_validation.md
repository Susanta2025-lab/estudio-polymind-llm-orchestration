# Estudio PolyMind — consolidated Hyper-V local deployment validation

**Phase:** 19B B03\
**Report date:** 19 December 2026\
**Repository baseline / verified HEAD:** `5c024b83d21b0c1b1b89581d143fd1c43884ebe2`\
**Scope:** Historical evidence reconciliation and documentation only. Runtime observations below were retained from earlier operator executions; this documentation task launched no services or tests.

## 1. Executive summary

Controlled local application startup and connectivity were successfully demonstrated in a dedicated Hyper-V Ubuntu guest using the accepted application image and real Redis, ChromaDB, FastAPI, Streamlit and HTTPS gateway containers. The corrected 19 December rehearsal completed in **95.7 seconds**, recorded `STARTUP_CONNECTIVITY_VERIFIED_READINESS_UNRESOLVED`, and verified scoped cleanup. Hostname-verified HTTPS, forwarding to Streamlit, and foreign Host/Origin rejection passed. This establishes the tested local access path and startup behavior; **complete application readiness remains unresolved**.

This result follows two distinct validation activities. Earlier real-systemd work established local B03 containment, shutdown and authenticated fixture recovery, culminating in four accepted recovery scenarios on 16 December. Later application rehearsals actually launched the five services. Their first run failed the guest-host gateway connection despite successful internal probes. LR-04 corrected the local access path while retaining both internal networks, TLS verification and native authentication. The failure archive remains part of the evidence record.

Both application archives were located and hashed without extraction. The failed archive's six payload receipts and the corrected archive's eight payload receipts all verify. All eight referenced historical B03 archive hashes also verify, including the first failed integration archive. One intermediate API liveness attempt in the corrected run failed and subsequently recovered within bounded verification; that observation is preserved below.

The outcome is neither a fully authenticated, all-healthy production deployment nor Azure acceptance. Real Entra login/JWKS, complete API readiness, provider inference, authenticated document workflows and Operational Gate A remain unestablished. Source review identifies an equivalent production gateway topology requiring separate correction and B03 compatibility assessment. **No Azure activation is authorized by this result.**

## 2. Objectives and scope

Three unsuccessful controlled Azure trials exposed assumptions that offline tests had not established: available task accounting, empty unit-file discovery semantics, and executable Python dispatch. They stopped before production firewall/application acceptance. Moving investigation into a reusable local guest reduced chargeable Azure time and allowed failures, recovery and image startup to be investigated with less operational exposure. The [deployment postmortem](../../engineering/postmortems/phase_19b_b03_deployment_failures_and_lessons_learned.md) gives the full incident history; this report consolidates its accepted B03 outcome with subsequent application deployment evidence.

Ordinary pytest execution can validate predicates, parsing, dispatch and fault handling. It cannot independently establish actual PID1 unit loading and collection, kernel cgroups, Docker image-store behavior, effective port publication or the network path into a running gateway. Hyper-V supplied a complete Ubuntu guest with real systemd, kernel and container infrastructure. WSL and mocked systemd behavior remained useful development tools, but the earlier investigation environment did not reproduce that complete deployment boundary. This is not a general claim that every WSL configuration lacks systemd.

The application architecture remains application/LangGraph/RAG → `InferenceProvider` → Ollama or an OpenAI-compatible external service. No inference runtime was embedded or exercised. B03 infrastructure fixtures test lifecycle and containment; they do not prove that the application launches. Conversely, launching synthetic local application state does not establish production firewall enforcement or authenticated operational readiness.

The following diagram distinguishes the path actually checked by automated HTTPS from the optional browser path. Concrete guest addresses, network assignments and operator bindings are intentionally omitted.

```mermaid
flowchart LR
    W[Windows 11 operator] -->|Verified SSH and SCP via Hyper-V Default Switch| H
    W -.->|Optional browser SSH tunnel, omitted in final run| G
    subgraph V[Dedicated Hyper-V Ubuntu guest]
        H[Guest host: bounded runner and HTTPS client]
        subgraph F[Docker frontend: internal]
            G[HTTPS gateway]
        end
        U[Streamlit: frontend and backend]
        subgraph B[Docker backend: internal]
            A[FastAPI]
            R[Redis]
            C[ChromaDB]
        end
        H -->|Validated private endpoint; hostname-verified TLS| G
        G --> U
        U <--> A
        A --> R
        A --> C
    end
```

Only this new report is changed by the present task. No production or rehearsal code, tests, Compose configuration, operational procedure, private approval or historical evidence is amended. No regression execution, Docker operation, VM action, SSH transfer, Azure operation, provider call, credential operation, Git staging, commit or push forms part of this task.

## 3. Hyper-V environment and reusable lab preparation

Environment claims have different provenance. The accepted private B03 consolidation, identified in section 9, preserves earlier operator inventory. The later preparation records and operator handoff describe application rehearsal resources. Application archives retain image, storage, container, endpoint and result observations, but do not contain a complete guest/Hyper-V inventory. Accordingly, a successful run is not represented as a fresh measurement of every historical characteristic.

| Characteristic | Earlier B03 infrastructure validation | Later application rehearsals / verification boundary |
| --- | --- | --- |
| Host and virtualization | Operator-reported Windows 11 with Hyper-V; an initial disposable guest preceded the reusable lab | Dedicated reusable Generation 2 Ubuntu VM; Linux-compatible Secure Boot configuration reported in the operator handoff, not re-inventoried by the final evidence bundle |
| Management connectivity | Verified host identity and key-authenticated SSH/SCP; reusable clean checkpoint introduced before later B03 scenarios | Existing Hyper-V Default Switch and authenticated management retained; no final archive inventory of switch or SSH configuration |
| Ubuntu | 24.04.5 LTS, operator inventory accepted in the historical consolidation | Same reported reusable guest; final application archive does not repeat OS release inventory |
| Kernel | `6.8.0-155-generic` | Historical guest characteristic, not rechecked in the final retained application files; differs from the earlier Azure kernel |
| systemd | `255.4-1ubuntu8.18` | Real PID1 used for earlier B03 validation; version not re-inventoried by the final application run |
| Python | 3.12.3 | Earlier guest inventory; final application archive does not provide a fresh guest Python version receipt |
| Accounting | Unified cgroup v2; `DefaultTasksAccounting=yes` | Historical B03 inventory and tested lifecycle behavior; not a new final-run accounting inventory |
| Docker | Installed/active in accepted B03 records; do not infer later package versions from those fixture results | Engine 29.1.3 and Compose 2.40.3 reported for application rehearsals; actual Docker services were exercised, but final archive does not independently record version output |
| Compute | Do not retroactively apply later allocations to the first guest | Four virtual CPUs and 8 GiB allocated RAM reported; runner checks at least two CPUs and 7 GiB guest-visible memory for the requested 8 GiB allocation. Successful preflight is not an exact allocation inventory receipt |
| Storage | Historical infrastructure trials had their own evidence/state | Approximately 30 GiB virtual disk and ext4 root on LVM reported; final `storage.json` directly corroborates ext4 and a shared backing filesystem, not the virtual disk size or full LVM layout |
| Reusable baseline | Clean powered-off baseline checkpoint created before later trials; independent recovery scenarios used fresh transactions | Existing clean baseline retained. LR-04 reused the prepared guest and loaded images without checkpoint restoration or image restaging |

The host-generation/Secure Boot, disk-layout and exact allocation statements are operator-reported environmental context, not independently remeasured final-run facts. Earlier B03 package/accounting inventory is preserved acceptance evidence. The final archive directly establishes only its recorded subset and successful execution of the reviewed preflight, not a complete hardware or package audit.

Four procedural improvements made local validation more practical. First, retaining the existing Default Switch avoided the unnecessary virtual-NIC disconnection that had disrupted the first lab's management path. Application container isolation and guest management connectivity are different boundaries. Second, a reusable clean baseline checkpoint replaced repeated VM rebuilding and enabled independent stateful scenarios. Third, bounded drivers automated verification, deployment and evidence collection, reducing repetitive commands, screenshots and sequencing errors. Fourth, after the first application run's verified cleanup, LR-04 reused the prepared guest and staged images; restoring the checkpoint and repeating image staging would have added work without addressing the gateway defect.

The final application archive does not contain a Hyper-V power-state receipt. Final guest shutdown must therefore be distinguished from container/network cleanup; the latter is directly recorded, while the subsequently supplied shutdown confirmation is an operator-reported host-side terminal observation, addressed in section 8.4.

## 4. Earlier B03 real-systemd integration and recovery validation

### 4.1 Initial local failures and corrections

The first local integration on 15 December passed twelve normal stages and the mandatory delay, then failed stage 13, `absent`, with `CONFIGURATION_NOT_LOADED`. The units were inactive and masked, but reported `NeedDaemonReload=yes`. The confirmed defect was applying an ordinary loaded-unit reload invariant to authenticated masked absence. The production correction introduced state-specific mask/inhibition proof while preserving definition absence, trusted mask identity, manager fragment/drop-ins, terminal lifecycle, zero PIDs/no jobs, restart suppression and persistent admission checks. Shutdown still required independent recursive-empty or verified-removed cgroup proof. It did not reinterpret unknown task accounting as zero.

Failure recovery then encountered a separate evidence-handling defect: a 120,335-byte transcript exceeded a 65,536-byte control-file ceiling. The resulting `ARCHIVE_WITHOUT_JOURNAL` classification did not establish completed journaled cleanup. The corrected harness preserved a bounded full transcript separately with a size/hash receipt and a 1 MiB ceiling, retained the smaller control limits, and verified durable archive publication and journal-before-removal ordering. The original failed transaction was not relabeled successful. See the [consolidated remediation report](phase_19b_b03_consolidated_remediation.md) and [postmortem sections 9–10](../../engineering/postmortems/phase_19b_b03_deployment_failures_and_lessons_learned.md#9-first-local-hyper-v-failure--diag-01).

### 4.2 Successful normal integration and realistic delay

The subsequent real-systemd normal trial passed all fourteen stages: prepare, reload, dependency, start, active, exec-condition, inhibit, stop, stopped, restored-status, kernel, lifetime, absent and cleanup. The deliberately separate `pause125` row took **125.003 seconds**, within its 130-second ceiling. It demonstrated that the corrected updater fixture survived a realistic operator delay; it is not an additional normal probe stage. Stage durations totaled 139.113 seconds, and normal wrapper completion was exit 0. Unavailable accounting, kernel group proof, reactivation denial, masked restoration and scoped cleanup were exercised under the reviewed predicates.

### 4.3 Authenticated recovery identity failures

The first authenticated recovery failed after **1.575 seconds**, exit 1, when the first owned drop-in removal legitimately changed `DropInPaths`. The procedure incorrectly compared every manager identity field against a fixed pre-removal snapshot. Unit collection/reloading strongly explains the changed observation, but no complete manager object-lifetime trace establishes the exact cache sequence. The [identity correction](phase_19b_b03_recovery_identity_correction.md) instead derives permitted observations from authenticated journal progress and remaining filesystem identities. Foreign replacements, remaining-file disappearance, changed nonempty invocation identity, active jobs/processes or populated cgroups still refuse recovery.

A subsequent startup recovery failed after **2.179 seconds**, exit 1, after five removals. A removed explicit slice definition remained observable as an inactive, fragmentless implicit slice. Applying service-specific not-found rules to that slice was incorrect. The final correction accepts only the exact authorized inactive implicit-slice state after journaled removal and independent kernel/filesystem proof. Seven service identities retain their service-specific rules. It does not generally excuse missing fragments or arbitrary manager changes.

### 4.4 Four accepted recovery scenarios, 16 December

The retained result rows were inspected again for correspondence. All four scenarios completed, with every actual worker invocation within the unchanged **60-second recovery deadline**.

| Scenario | Recovery measurement | Exit status | Accepted result |
| --- | ---: | ---: | --- |
| R1 — STARTUP | 3.019 seconds | 0 | Complete |
| R2 — INHIBITED | 3.941 seconds | 0 | Complete |
| R3 — RESTORED | 4.008 seconds | 0 | Complete |
| R4 — INTERRUPTED checkpoint | 1.328 seconds | 75, deliberately expected | Durable checkpoint; not final completion |
| R4 — fresh-process resumption | 2.742 seconds | 0 | Complete; 4.070 seconds combined worker time |

R4 authenticates durable progress in a fresh worker without repeating the original name-based stop. It tests one deliberate interruption boundary, not all power-loss or crash possibilities. Accepted journals completed 10/10 ordered removals for R1 and 18/18 for R2–R4, with final completion and null pending intent, as reconciled in the accepted consolidation. Archive results and successful reviewed predicates do not supply a separate raw trace of every final manager/cgroup observation.

The accepted engineering release is `a95d88ec68f7a4f6bd76cfba9ce65a0a6c2fdc2a`; exact-commit [CI run 49913894611](https://github.com/Susanta2025-lab/estudio-polymind-llm-orchestration/actions/runs/49913894611) succeeded. The later postmortem documentation baseline is `5c024b83d21b0c1b1b89581d143fd1c43884ebe2`; exact-commit [CI run 49951317963](https://github.com/Susanta2025-lab/estudio-polymind-llm-orchestration/actions/runs/49951317963) also succeeded. Both commit/run correspondences were freshly checked through read-only GitHub metadata. No pipeline was rerun. Earlier reports' original pending statements remain historical; the [postmortem's accepted-results reconciliation](../../engineering/postmortems/phase_19b_b03_deployment_failures_and_lessons_learned.md#141-repeatable-laboratory-and-normal-integration) supplies their later disposition.

## 5. Application rehearsal preparation and image integrity

### 5.1 Preparation corrections and verification layers

The local kit uses the production serving commands, real offline retrieval assets and real Redis/Chroma containers with fresh synthetic state. It retains non-root service users, resource limits, read-only roots, capability drops, authentication and TLS boundaries. It grants no enrollment, Chat/provider execution or session approvals. The diagnostic runner starts API, UI and gateway separately with dependency bypass in startup sequencing after initializing dependencies/state. This deliberate rehearsal sequencing does not change API healthchecks or turn HTTP 503 into readiness.

| Correction | Established preparation behavior |
| --- | --- |
| LR-01 — readiness attribution | Report observed liveness/state fields separately from unresolved readiness predicates. Neither HTTP 503, `IDLE`, nor authority-file integrity establishes identity as the sole unavailable component |
| LR-02 — failure diagnostics | Retain sanitized stage, command category, allowlisted reason and exit/check details; preserve completed partial summaries when a later stage fails |
| LR-03 — custody and capacity | Verify input hashes, root custody and actual UID-10001 readability; resolve actual state/Docker/containerd backing storage rather than assume layout or require a guest login account for that numeric UID |
| LR-04 — gateway reachability | Replace the ineffective local host-port request with verified dynamic private-endpoint access, retaining both internal networks and original authentication/TLS boundaries |

The [preparation report](local_deployment_rehearsal_preparation.md), [operator runbook](../../operations/local_deployment_rehearsal.md), [runner](../../../maintenance/local_rehearsal/rehearse.py), [seed](../../../maintenance/local_rehearsal/seed.py), [probe](../../../maintenance/local_rehearsal/probe.py) and [unit tests](../../../tests/unit/test_local_deployment_rehearsal.py) were inspected. Their preparation-time pending gateway statement preceded the corrected runtime evidence; those documents are not rewritten here.

| Historical verification milestone | Result | Interpretation |
| --- | --- | --- |
| Full local regression before rehearsal preparation | 4,594 passed, 67 skipped, seven warnings; reported duration **32 minutes 20 seconds** | Prior local regression/operator handoff; not executed for this document and not the 856.56-second release-CI test interval |
| Initial focused rehearsal verification | 31 passed | Preparation contracts and mocked runner/error paths |
| Revised capacity/identity verification | 47 passed | Expanded filesystem/store/custody and capacity behavior |
| LR-04 focused verification | 83 passed | Retained prior cases plus gateway identity, topology, publication, TLS and evidence-preservation contracts |

The full-local duration is an operator-reported milestone; no new stopwatch or full-suite result is asserted here. The seven known warnings concerned aiohttp application-key usage. The 67 skips correspond to the existing environment/opt-in categories: **39** disposable network-none fixtures, **18** disposable network-none rollback namespace cases, **6** opt-in isolated Noble Squid cases, and **4** dedicated non-root filesystem/TTY container cases. The [postmortem's skip reconciliation](../../engineering/postmortems/phase_19b_b03_deployment_failures_and_lessons_learned.md#152-independent-audit-reconciliation) explains these unavailable execution layers. Skips are not passes.

The focused rehearsal tests mock infrastructure commands and failures; they do not launch Docker or a VM. Their value is precise regression coverage of contracts, refusals and retained evidence. Actual guest execution supplies the independent runtime observation. None of these test counts alone establishes live gateway connectivity. No full or targeted tests were run for this documentation task.

### 5.2 Accepted image and bounded confidentiality assessment

The previously accepted application image was reused. No new application build was required for local LR-04. The accepted archive receipt is **741,450,752 bytes**, SHA-256 `fab334b19eba870a2dd99d5ade9f59ddfbcae443108536fe1c1e02539070153d`. Image identities are registered in section 9. `images.json` verifies the loaded immutable references and IDs; it is not a new export or independent repetition of the archive's historical layer audit.

The retained preparation record documents inspection of all **14 historical image layers**, including earlier/hidden content. A credential-shaped literal was found in an upstream Transformers testing utility and its compiled representation. Exact correspondence with the published upstream source established an upstream CI testing credential, rather than a PolyMind production credential. The source matched byte for byte; the compiled assignment's literal matched the published source. This does not claim that the compiled file itself matched an upstream-distributed binary.

Token inactivity was not independently verified. No credential value is reproduced here, and the disposition involved no printing, publication or authentication of that value. This report reuses the bounded assessment without opening restricted layer contents or contacting an identity/provider endpoint. It makes no claim of exhaustive absence of sensitive material in every possible encoding. The accepted application archive remains restricted private material; its hash is publishable, its payload is not. Detailed disposition is retained in the [preparation report](local_deployment_rehearsal_preparation.md#archive-confidentiality-disposition).

### 5.3 Image staging and measured capacity

Both vendor images initially loaded under their exact content-addressed IDs while repository-qualified digest references did not resolve. Verification of exact ID and Linux/amd64 platform, followed by local repository tags on those same IDs, restored the original immutable references. Compose pins were never replaced with mutable tags. No download, image substitution or application re-export was needed. LR-04 retained the already reconciled image store without rebuilding, reloading or restoring the checkpoint.

| Storage observation | Available bytes | Provenance |
| --- | ---: | --- |
| Before image load | 20,836,438,016 | Operator staging observation supplied in the handoff |
| After image load | 15,968,890,880 | Operator staging observation supplied in the handoff |
| First application run preflight | 15,968,866,304 | Directly verified failed-run `storage.json` |
| Corrected application run preflight | 15,954,718,720 | Directly verified successful-run `storage.json` |
| Required local reserve | 8,589,934,592 | 8 GiB; runner constant and both run receipts agree |

These are different sampling times, not interchangeable measurements. Both application archives show state, Docker and containerd on the **same ext4 backing mount/device**, with equal free space across roles. Their available bytes must not be added three times. The recorded values exceed the local reserve.

The local 8 GiB floor followed resource reconciliation for one bounded synthetic, no-inference rehearsal. Preparation estimated installed image/store and retained staging costs, import margin and bounded runtime/evidence headroom, then required actual post-load filesystem checks. The change did not weaken production capacity requirements or establish a minimum for production, sustained ingestion or live inference. Exact staging measurements outside the run archives retain operator provenance.

## 6. Initial application rehearsal failure

| Recorded field | Observation |
| --- | --- |
| Start | `2026-12-19T19:13:59.637466+00:00` |
| End | `2026-12-19T19:14:56.037979+00:00` |
| Elapsed | 56.4 seconds |
| Terminal outcome | `FAILED` |
| Failed stage | `gateway_verification` |
| Command category / reason | `https_gateway` / `connection_failed` |
| curl exit | 7 |
| Scoped cleanup | `VERIFIED` |
| Archive SHA-256 | `cb9f6f0dec5b0824193661d63be80b9fd5a09dfe6445f0605ff6ea1d841533ad` |

All five service containers were running with zero restarts and no recorded OOM events. Redis, ChromaDB, Streamlit and gateway were internally healthy; API container health was still `starting` when sampled. FastAPI liveness passed, readiness remained HTTP 503, Redis/Chroma read/write passed, API↔UI connectivity passed, authority-file integrity passed, anonymous/malformed authentication denial passed, and native Documents/Chat login boundaries passed. The execution ledgers contained zero inference calls, financial reservations and operations. Two intermediate `service_health_unavailable` observations also remain in `verification_failures`.

The sole terminal failure was the first guest-host HTTPS connection to the gateway. Successful internal probes did not make this a successful deployment rehearsal. The seven actual regular archive members are the six payloads `result.json`, `storage.json`, `probes.json`, `containers.json`, `images.json`, `kit.json`, plus `sha256.json`. All six payload receipts verify. **No `gateway.json` or `stats.jsonl` exists in this archive**; endpoint and resource measurements must not be reconstructed for it.

## 7. Root-cause analysis and LR-04 correction

The original gateway attached exclusively to an internal Docker frontend bridge while requesting guest-loopback host publication. The [upstream Moby discussion 53256](https://github.com/moby/moby/discussions/53256) explains that published ports use a container's default-gateway network; internal-only attachment lacks that network. Docker can retain the requested binding configuration without establishing effective host publication. Its Linux-host direct-access explanation informed the local correction.

The diagnosis is **strongly supported** by source review, upstream behavior and the failed connection. Its precise original mechanism was not independently isolated in a minimal reproducer on this VM. The first run preserved requested `HostConfig.PortBindings`; it did **not** capture effective `NetworkSettings.Ports` or host routes. Requested configuration cannot retrospectively be promoted to proof of an effective port mapping. The subsequent success verifies the corrected path, not a missing trace of the original path.

LR-04 removed the ineffective local gateway host-port mapping and retained both Docker networks as internal. Before HTTPS, the runner now:

1. Resolves exactly one gateway container through the actual Compose project and verifies full container ID, project/service identity and the accepted immutable application image reference/ID.
2. Checks running/healthy state, zero restarts and no OOM, and sole attachment to the project's frontend network.
3. Cross-checks network ID, name and project/frontend labels, internal bridge identity, IPv6 disabled and default NAT gateway mode.
4. Validates the dynamically assigned private IPv4 against the actual single IPv4 subnet, excludes invalid endpoint choices, and matches container/network endpoint IDs and address membership.
5. Requires both requested and effective host publication to be absent, and writes sanitized endpoint observations before attempting HTTPS.

The HTTPS client resolves the public test hostname to that validated endpoint while retaining certificate name verification, SNI, HTTP Host and Origin checks. There is no TLS bypass. The optional SSH browser tunnel procedure now targets the validated active container endpoint; it does not reuse an old address. Scoped cleanup and earlier completed probes remain preserved even if later inspection/HTTPS fails. The corrected source identities and their runtime correspondence appear in section 9.

No externally connected network, extra proxy architecture, firewall exception, application rebuild or authentication bypass was introduced. The local change is confined to the rehearsal kit and runbook; production Compose remains unchanged.

## 8. Successful corrected rehearsal

### 8.1 Exact recorded outcome

| Recorded field | Observation |
| --- | --- |
| Start | `2026-12-19T20:19:22.759946+00:00` |
| End | `2026-12-19T20:20:58.461804+00:00` |
| Elapsed | 95.7 seconds |
| Runner outcome | `STARTUP_CONNECTIVITY_VERIFIED_READINESS_UNRESOLVED` |
| Cleanup | `VERIFIED` |
| Authenticated browser | `BLOCKED_IDENTITY` |
| API readiness | `UNRESOLVED` |
| Identity limitation | `EXPECTED_UNAVAILABLE` |
| Overall readiness | `UNRESOLVED` |
| Archive | `local-rehearsal-lr04-success-20261219.tar` |
| Archive SHA-256 | `58772ae51b9aebad6efbc4d39589a7d5c0e436a60dff54ed8eeb343df797f9c1` |

The optional five-minute browser inspection hold was deliberately omitted. The result establishes automated startup/connectivity and denial assertions, not a real authenticated browser session. Its source-defined success return condition requires this exact outcome and verified cleanup; the archive itself records the outcome rather than a separate shell exit-status receipt.

### 8.2 Measured functional and connectivity results

The archive records allowlisted Boolean probe results and readiness fields. The HTTP statuses below follow the exact assertions in the matching archived-kit identities and inspected runner/probe source; successful checks are not raw HTTP transcripts or published response bodies.

| Check | Observed result and exact status where applicable | Evidence / limit |
| --- | --- | --- |
| Redis startup and read/write | Running, healthy; ping/set/get/delete succeeded | `containers.json`, API probe; synthetic expiring scratch key |
| ChromaDB startup and read/write | Running, healthy; heartbeat HTTP **200**; scratch collection upsert/get/delete succeeded | API probe; explicit synthetic vector, no provider embedding call |
| FastAPI liveness | `/health` HTTP **200** after bounded verification recovered | API probe Boolean and matching source assertion |
| FastAPI readiness | `/ready` HTTP **503**; `api_readiness=UNRESOLVED` | Readiness status retained explicitly; API container health still `starting` in final sample |
| Streamlit native login boundaries | Documents and Chat rendered native Log in gates; no Chat input exposed | Native Streamlit AppTest inside the real UI container; not browser login |
| API → UI | Streamlit health HTTP **200** | API probe |
| UI → API | Liveness HTTP **200**; protected context HTTP **401** | UI probe |
| Execution authority integrity | Storage preflight/integrity assertion passed | Does not establish every readiness/authority predicate |
| Anonymous and malformed authentication denial | Protected context HTTP **401** for both cases | API probe; no valid token supplied |
| Gateway identity and endpoint | All **15** recorded checks true; endpoint `validation=VERIFIED` | Matching container, immutable image, Compose project/service, internal network/subnet and endpoint identities |
| Host publication | Requested and effective publication both **false** | `gateway.json`; all five container records have no active requested/effective mappings |
| Hostname-verified HTTPS | Gateway Streamlit health path HTTP **200** | Guest-host direct endpoint with trusted test certificate, hostname verification and SNI retained |
| Gateway forwarding to Streamlit | Gateway root path HTTP **200** | `ui_proxy=true`; no body published |
| Foreign Host rejection | HTTP **403** | `foreign_host_denied=true` |
| Foreign Origin rejection | HTTP **403** | `foreign_origin_denied=true` |
| Image identity | Three immutable references resolve to the accepted IDs | `images.json`; application reused by API/UI/gateway, vendor pins unchanged |
| Container state | Five running; four healthy; API health `starting`; every restart count **0**, every OOM flag **false** | Final pre-cleanup `containers.json`; no all-healthy claim |
| Resource observation | One five-container CPU/memory sample; sufficient recorded local storage | `stats.jsonl`, `storage.json`; detailed below |
| Inference calls / financial reservations / execution operations | **0 / 0 / 0** recorded ledger rows | API probe; synthetic run, not a universal external accounting audit |
| Scoped cleanup | `VERIFIED` | Runner performs scoped Compose down and checks absence of that project's labeled containers/networks |
| Evidence preservation | Nine regular files; eight payload receipts match; outer archive hash matches | Read-only verification without extraction |

Observed readiness fields included worker outcome `IDLE`, publication `idle`, and `stopped=false`, `unsettled=false`, `audit_full=false`. Unverified readiness predicates remain security authority, governance, admission, identity/JWKS, pilot control, actions, and worker liveness/heartbeat. `EXPECTED_UNAVAILABLE` describes the synthetic identity limitation; it does not prove that identity alone explains HTTP 503.

### 8.3 Recovered API liveness transient

The successful archive's `result.json` retains this intermediate observation exactly:

```json
{
  "command_category": "probe_api",
  "reason": "connection_or_io_failed",
  "exit_code": 1,
  "probe_check": "api_liveness",
  "stage": "verification"
}
```

Exit 1 belongs to an intermediate probe attempt, not the terminal rehearsal result. The bounded verification loop subsequently completed the API and UI probes, container checks and HTTPS checks, and recorded the successful startup/connectivity outcome with cleanup `VERIFIED`. Startup timing is a plausible explanation; the precise cause was not independently established. The observation remains visible as failure evidence. It does not by itself establish a new defect or justify another code change or deployment repetition.

### 8.4 Resource samples and shutdown boundary

| Service | Sampled CPU | Sampled memory / configured limit | Memory percentage | PIDs |
| --- | ---: | --- | ---: | ---: |
| FastAPI | 0.25% | 383.8 MiB / 3 GiB | 12.49% | 9 |
| ChromaDB | 2.31% | 47.07 MiB / 1.5 GiB | 3.06% | 7 |
| Gateway | 0.00% | 28.5 MiB / 128 MiB | 22.26% | 2 |
| Redis | 3.51% | 13.22 MiB / 256 MiB | 5.17% | 6 |
| Streamlit | 1.32% | 45.16 MiB / 768 MiB | 5.88% | 6 |

These are Docker's reported values from one `--no-stream` sample during a short run. They are not peaks, sustained-load measurements, an endurance benchmark or production sizing evidence. Container limits are ceilings, not reservations. Final preflight free space was 15,954,718,720 bytes on the shared ext4 filesystem, above the 8 GiB local floor.

Cleanup verification covers this project's containers and networks. Bind state/evidence and staged images are deliberately retained; cleanup does not claim a pristine checkpoint state. The earlier accepted B03 record reports its guest final state as **Off / Operating normally**.

For the corrected 19 December 2026 application rehearsal, the operator subsequently confirmed that, after successful evidence export and verification, the guest was shut down and Hyper-V reported **State: Off** and **Status: Operating normally**. This is an **operator-reported host-side terminal observation**, separate from the retained nine-file application evidence archive, which contains no host power-state receipt. The exact shutdown timestamp was not recorded. This documentation task made no new Hyper-V query; the confirmation does not establish checkpoint restoration or a pristine guest state.

## 9. Evidence and artifact identity register

### 9.1 Provenance, Git state and publication status

Starting HEAD is exactly `5c024b83d21b0c1b1b89581d143fd1c43884ebe2`. There were **790 tracked baseline files**, an empty Git index, no tracked working-tree changes and **eight inherited untracked preparation files**: the preparation prompt/report, operator runbook, four-file runtime kit and unit-test module. Their untracked status means they are local preparation artifacts, **not already published baseline capabilities**. Relative links in this report resolve in this working tree; publication of those local sources remains a separate user decision.

All 790 tracked working-tree files match their baseline Git objects. Their sorted compact JSON path-to-SHA-256 inventory has SHA-256 `e9f69276d534c04f8a7641dd1e3bb639201fa1e10f26b4de75eaece61eb51dd7`. The original evidence reconciliation preserved the inherited eight-file inventory and added only this report. Subsequent publication sanitization changed the preparation prompt and operator runbook, with corresponding document-hash reconciliation in the two reports. Runtime kit/test identities and historical evidence remain unchanged. Source reading, in-memory archive inspection, metadata queries and document checks do not constitute a new operational approval.

The accepted private B03 consolidation was located and freshly hash-verified as `ef3ab5e77078a293fa635438244eed25175dce4b5d115bc62ae4cd3e282763d6`. It supplies historical acceptance, environment attribution and journal reconciliation. Its private location and contents remain outside publication. Newly calculated archive hashes below are distinguished from this retained acceptance correspondence; none of the eight historical archives was missing.

### 9.2 Historical B03 archive hashes

Every value below is a newly calculated **64-character SHA-256** over the retained archive, matching historical correspondence. In particular, the first-failure value was recovered from the actual archive and compared with the accepted record, rather than copied from the task prompt.

| Historical evidence | Verified SHA-256 |
| --- | --- |
| Initial failed local integration | `0716ea21f2ee2b785cc51a47ac8a34ea3b91b4b90338bbed4106d59f59ee7100` |
| Successful normal integration | `2de90c0f448d1149e0e5db411a44409c4aa036b726a9ec9c4f536129fb0040a2` |
| First failed authenticated recovery | `3968e506d9d9ef8f0dac7020a999724064c52fb7cdf316b5ef1d53ebb63ca4f8` |
| Subsequent failed startup recovery | `a8a1824834a1503befcff0e5d95e4db751364d2b35df65fee81d057f62b41795` |
| R1 successful recovery | `bc36d6d7a43ba6ae4f035f35d5d3a2a3f54cc3ab269546c959095c8c7e28d1b2` |
| R2 successful recovery | `1f7f816bdb45373f229cc0ddb5769ef7ab6035217abeb551d08e967b6410ba03` |
| R3 successful recovery | `97f60aeba8bb564e1fcdbe6d8de084a175739c3ef8b404cdaee61a46fdccdd53` |
| R4 successful recovery | `193b11cec11ea6bda100d4f2dfef55d393826f013df711539a2e5df8b5e0a3fe` |

The historical export manifests' hash-bearing file entries were also rechecked against their archive members: 17 for the initial failure, 20 for normal success, 22 for first failed recovery, 23 for subsequent failed startup, 23 for R1, and 22 each for R2–R4. All matched recorded lengths and hashes. Explicit missing/directory metadata entries are not payload receipts; these manifest counts do not claim every outer member is independently covered. The accepted consolidation remains the authority for the full historical nested-archive/transcript/journal acceptance assessment; this task did not rerun recovery.

### 9.3 Application archives and actual inventory

Both archives are **20,480 bytes**. Their outer hashes in sections 6 and 8 were freshly calculated and match the supplied receipts. Tar members were read directly in memory without extraction or execution; expected inventories were checked against actual regular members, not assumed.

| Evidence member, under archive `evidence` | Failed run | Corrected run | Meaning |
| --- | --- | --- | --- |
| `result.json` | Receipt verified | Receipt verified | Terminal result, timestamps, intermediate failures, cleanup |
| `probes.json` | Receipt verified | Receipt verified | Completed API/UI summaries; corrected run also gateway checks |
| `containers.json` | Receipt verified | Receipt verified | Allowlisted final container state; corrected run adds effective publication |
| `images.json` | Receipt verified | Receipt verified | Immutable references, resolved IDs and reported sizes |
| `storage.json` | Receipt verified | Receipt verified | Backing filesystem roles and actual free bytes |
| `kit.json` | Receipt verified | Receipt verified | Executed kit file identities and kit checksum-file identity |
| `gateway.json` | Absent | Receipt verified | Validated endpoint/topology/publication observations |
| `stats.jsonl` | Absent | Receipt verified | One resource sample for five containers |
| `sha256.json` | Present; six payload entries | Present; eight payload entries | Exact payload inventory; no self-hash |

There are no missing expected payloads in the corrected archive: all nine requested filenames exist. Every receipt's file exists, every payload is covered exactly once, and all payload hashes match. The outer archive digest binds `sha256.json` itself; the receipt file does not hash itself. Raw endpoint addresses, project/container/network IDs, device bindings and resource-record names remain private even where the source evidence is allowlisted.

### 9.4 Corrected source identities

The runtime kit/test hashes below retain their requested LR-04 identities. The successful `kit.json` independently matches all four runtime files. Documentation hashes now identify the sanitized publication versions; documentation and unit tests were not guest runtime kit members. Original historical document identities are retained separately below.

| Artifact | Verified SHA-256 | Correspondence |
| --- | --- | --- |
| `maintenance/local_rehearsal/compose.json` | `cbcc29aa7ee019c0f2649076acc1ccc456a18323f2ecb48f91859f68fdd3a7d6` | Working tree and successful kit |
| `maintenance/local_rehearsal/rehearse.py` | `dcd62c9ea88a11ef1c52ddef13a17621564fb6351bda671e7dcff55e4b9b6f9a` | Working tree and successful kit |
| `maintenance/local_rehearsal/seed.py` | `5d9b454d14443f89ed124260d864b02d80aa42acf7ee70f2a36fb5a4d7b14eb4` | Unchanged; both runtime kits |
| `maintenance/local_rehearsal/probe.py` | `45baf3ce1a17fd26c665f530cb5e9e4d383fccab82db2664fa661785c15568dc` | Unchanged; both runtime kits |
| `tests/unit/test_local_deployment_rehearsal.py` | `ca0b671b26b8b33363d83720486d6bf86d56a37eb31507efd5ff7c2108ed27d2` | Local preparation test source |
| `docs/codex/prompts/local_deployment_rehearsal_preparation.md` | `83174fc6ef65f1257af3293a747a34e32d29b0f9c0e205394723d2a08c0cdc62` | Sanitized publication prompt |
| `docs/operations/local_deployment_rehearsal.md` | `f0ac90e2bb7c69c7d50191860d631abd285472f283eae83daaf53ffad9935c21` | Sanitized publication operator procedure |
| `docs/codex/reports/local_deployment_rehearsal_preparation.md` | `bd7c2177fcecf775608b29c842447378073251bf9ba31c5713e6cd1ad5328446` | Preparation disposition with publication hash reconciliation |

The original historical preparation prompt had SHA-256 `019ada30d12f825be8aece47e756572d57641fada11efc815f27198ef24c02f3`, and the original LR-04 operator runbook had SHA-256 `b751687c8c2993eb6bb668f2ea5f5f5742e536ab2c1bbe875f62854a8ab10db5`. The preparation report before publication reconciliation had SHA-256 `75dd9bde7b32fd0aecd451ab2f63874fa1e0e00f3cd5220f85eb03d56970ba90`. This validation report, after the operator shutdown confirmation and before publication sanitization, had SHA-256 `8fa9d7360d4ca9437e01ff2ea6432599e3d20c1d6a80ba83b828e9646003bfa6`. These historical identities are not the current publication hashes. The sanitization removes a specific VM identity and substitutes an operator-supplied variable in the runbook; it does not change the runtime kit, test source, evidence archives or accepted runtime results. This report's current SHA-256 is supplied in the final handoff to avoid self-reference.

For chronology, failed-run `kit.json` records earlier `rehearse.py` hash `7bd525dc4f02c7850392e081a2ae95400a3ffec50fc820e46e38f716c2a2447b` and `compose.json` hash `7c470d0d0335d30206deb620a4c63909cd87cde0ba18fd7393243ae9d5ceab98`. These are preserved runtime receipts, not newly located old source copies. Seed/probe hashes are unchanged. The successful kit's checksum-file hash is `d7206caa4efa4b71bffe4fee7564f1a8c779bcc6cf5243fce52eb5ef0c89268f`; that file's identity is a runtime receipt, not a ninth repository preparation artifact.

### 9.5 Accepted image identities

| Identity | Value | Verification boundary |
| --- | --- | --- |
| Restricted application archive | SHA-256 `fab334b19eba870a2dd99d5ade9f59ddfbcae443108536fe1c1e02539070153d`; 741,450,752 bytes | Accepted historical staging/preparation receipt; not newly reopened for layer inspection or re-exported here |
| Application OCI index | `sha256:28573c9b7b8e05bab9431811a93b0d070cacc8432f929a0f3952446b1812e0a8` | Both application `images.json` records and all three application container references agree |
| Linux/amd64 platform manifest | `sha256:5aff057bb510df1dbe515b9de6ed6ad23be7fa41231d5a5b72fbf28b1f109d49` | Accepted image transfer/preparation identity; not separately present in final `images.json` |
| Configuration digest | `sha256:071804b7d662fb632e27dea1fdb734b844dfd03bca06eecc54be878496c1b748` | Accepted image transfer/preparation identity; not interchangeable with index or platform manifest |
| Redis pin | `sha256:ff02b58f971e7d7d156a1267e283fcbbeee91773b6aa36c49dac28ecfe28eadf` | Both `images.json` records and container references agree |
| ChromaDB pin | `sha256:1e0b73a187a28757c572acba508c46f48c9e8b0acaf5c20e6d95cdedce1acdf6` | Both `images.json` records and container references agree |

The image store reported sizes of 741,426,227 bytes for the application, 16,276,863 for Redis and 176,177,449 for ChromaDB. These are image metadata values, not archive sizes, installed filesystem consumption or independent storage reserves. The existing preparation explains index/platform/configuration and ordered-layer mapping; no new build identity is claimed.

## 10. Testing effectiveness and lessons learned

The journey demonstrates why verification should target the boundary where uncertainty exists. Offline tests remain necessary for logic, refusal conditions and error paths. Mocked systemd lifecycles concealed actual manager-cache transitions and implicit-unit behavior; real PID1 trials supplied the missing observations. Similarly, valid Compose syntax and internally healthy containers did not establish an effective guest-host access path. The corrected run separately established endpoint identity, TLS connectivity and proxy behavior while leaving readiness unresolved.

| Lesson | Practical preventive recommendation for future AI engineering projects |
| --- | --- |
| External lifecycle contracts differ from models | Exercise a small real-systemd/kernel compatibility lane early on the supported guest family; use mocks for precise fault combinations afterward |
| Recovery changes the state it authenticates | Validate journal-authorized transitions and representative resource types, including implicit units, durable interruption and fresh-process continuation |
| Configuration intent is not effective networking | Capture requested and effective publication separately; validate actual endpoint provenance and perform the client-side TLS connection |
| Container health is only one observation | Test dependency read/write, service-to-service paths and the intended operator access path independently |
| Startup/connectivity is narrower than readiness | Name the achieved result precisely; retain unresolved predicates and require separate authenticated end-to-end acceptance |
| Failure evidence directs correction | Preserve successful partial probes, intermediate failures, terminal stage and verified receipts; do not erase an unsuccessful run after a later success |
| Operator workflow affects reliability | Use bounded, fail-fast automation, scoped cleanup and evidence export; avoid uncontrolled manual repetitions and automatic stateful retries |
| Reusable infrastructure saves time | Keep a clean guest baseline, verified management connectivity and immutable image staging; reuse a safely cleaned prepared guest when only public kit bytes change |
| Cloud trials should resolve cloud uncertainty | Detect generic guest and container incompatibilities locally before activating chargeable infrastructure, then reserve Azure trials for affected platform/enforcement questions |

Meaningful regression coverage follows a concrete changed contract or discovered failure mode. Repeating unrelated full suites after every documentation or narrow operational observation does not add the missing real-system evidence. The historical full regression and focused 31/47/83-case milestones serve different purposes and overlap; their counts should not be added as independent coverage. Real deployment evidence complements those tests rather than replacing them. These recommendations require no new security subsystem or broad application redesign.

## 11. Production Azure implications

An independently identified **source-level production issue remains pending** at exact baseline `5c024b83d21b0c1b1b89581d143fd1c43884ebe2`:

| Baseline source | Material assumption |
| --- | --- |
| [`docker-compose.phase19.yml`, gateway publication, line 91](../../../docker-compose.phase19.yml#L91) | Requests VM-loopback published HTTPS |
| [Same file, gateway network membership, line 103](../../../docker-compose.phase19.yml#L103) | Gateway belongs exclusively to frontend |
| [Same file, frontend definition, line 175](../../../docker-compose.phase19.yml#L175) | Frontend is internal |
| [`docs/operations/phase_19_vm.md`, access path, line 784](../../operations/phase_19_vm.md#L784) and [SSH target, line 818](../../operations/phase_19_vm.md#L818) | Planned Azure browser access assumes a remote VM-loopback gateway target for the SSH tunnel |

The tracked production Compose file was freshly hash-verified as `a82e84a2afc1dec4070e48a2a16e84c82d5a5ee39e8c088726d7aa39f491f9de`. The unchanged VM guide hash is `a85e5f153b9e1d9a083122573f9dee4c2798cdd12c8088cee7bbee3635db4cfe`; the B03 network-policy procedure hash is `002ea45d770443a7ef149f631597ac2e30f7ad9e8534e066f16747b99006d1bd`. Baseline-qualified public source can also be inspected through the [exact-commit Compose permalink](https://github.com/Susanta2025-lab/estudio-polymind-llm-orchestration/blob/5c024b83d21b0c1b1b89581d143fd1c43884ebe2/docker-compose.phase19.yml#L85).

The equivalent topology may cause the same connectivity failure in Azure. The existing preparation report records that the populated approved Compose proposal has that topology, with private-artifact SHA-256 `0aee22f8b327c9a023dba197c44e5fbbd5719124e026ab84474139409540ec00`. That is retained historical correspondence, not a newly modified or newly approved configuration. This report did not reopen production credentials or alter private records.

Local LR-04 provides a successfully validated design direction: retain internal networks and reach a verified gateway endpoint from the Linux guest. It does not establish that production B03 network enforcement, host controls and Azure access procedures admit the same path. Production Compose, populated approved configuration, B03 enforcement behavior, runtime access procedure and corresponding approvals need a separate, scoped correction and compatibility assessment. None is implemented by this documentation task.

**No Azure runtime reproduction of this issue has occurred. No Azure deployment is authorized by the local result.** A fourth Azure trial remains subject to affected-artifact reconciliation, current financial/security prerequisites and explicit operational authorization. Historical authorizations are not renewed by local success, and Operational Gate A remains blocked.

## 12. Remaining limitations and acceptance boundaries

The local rehearsal did **not** establish:

- Authenticated browser login with real Entra credentials or live identity/JWKS readiness.
- Complete API readiness or proof that identity alone explains HTTP 503.
- Live provider inference or production execution-authority renewal.
- Authenticated end-to-end document ingestion and digestion, or production RAG quality under live workload.
- Azure network enforcement and operational compatibility.
- Production capacity, sustained-load performance or endurance.
- Operational Gate A acceptance, enterprise certification or general security/compliance certification.

No inference, production credential use, authority renewal or provider execution was authorized during the synthetic local rehearsal. Fresh disposable local inputs and synthetic authorities are not production credentials or operational acceptance. Observed zero execution ledgers are consistent with that boundary. The original gateway mechanism and full final-run environment inventory retain the specific evidentiary limits stated above. Final host shutdown is operator-reported, with no exact timestamp or host power-state receipt in the application archive; missing observations are not reconstructed.

This report publishes only relative repository references, public identifiers, hashes, versions, sanitized measurements and outcomes. It excludes private custody locations, machine/user identities, guest addresses/subnets, SSH bindings, tenant/account identifiers, secret values, raw environments/inspection/logs, restricted layers, protected state and private archives. The upstream testing-credential disposition does not authorize publication of the application archive.

## 13. Conclusions and directed next steps

Hyper-V validation supplied two complementary results: previously accepted B03 real-systemd lifecycle/recovery compatibility, followed by actual local application startup/connectivity with verified gateway HTTPS and scoped cleanup. Retaining the unsuccessful runs explains the corrections and prevents internal health from being mistaken for external reachability or full readiness. The accepted image was sufficient for local LR-04; an application rebuild was unnecessary.

The next engineering decision is a separately scoped production gateway correction and B03 access-path compatibility assessment, with affected public/private artifacts reconciled before considering a fourth Azure trial. Authenticated readiness and operational acceptance require their own authorized evidence. This document initiates none of those activities.

Documentation verification comprised source/evidence correspondence review, archive/receipt hashing without extraction, complete-document confidentiality review, Markdown/cross-reference checks and whitespace checks. Self-review retained the distinction between historical receipt correspondence and new hashing, requested/effective publication, the failed first rehearsal, the recovered intermediate API failure, one-sample resource observations and unresolved readiness. Separate pre-commit review found no added private material, dependency, runtime artifact or implementation change. No tests, builds or live infrastructure checks were executed for this report.

Final publication checks retain the exact baseline HEAD and all 790 tracked files unchanged. Only the preparation prompt, operator runbook and corresponding hash-reference reconciliation in the preparation and validation reports changed during confidentiality sanitization. All five runtime kit/test files and historical evidence retain their identities. `git diff --stat` is empty because all nine milestone files remain untracked. The Git index has no staged changes. No staging, commit or push occurred. The report's final byte size and SHA-256 are supplied in the handoff, avoiding a self-referential digest.

```text
HYPER_V_LOCAL_VALIDATION_DOCUMENTATION: COMPLETE
B03_REAL_SYSTEMD_VALIDATION: PREVIOUSLY_ACCEPTED
LOCAL_APPLICATION_STARTUP_CONNECTIVITY: VERIFIED
LOCAL_GATEWAY_HTTPS_VALIDATION: VERIFIED
RECOVERED_API_LIVENESS_TRANSIENT: DOCUMENTED
LOCAL_REHEARSAL_CLEANUP: VERIFIED
LOCAL_VALIDATION_EVIDENCE: VERIFIED
FULL_APPLICATION_READINESS: UNRESOLVED
PRODUCTION_AZURE_GATEWAY_CORRECTION: PENDING
APPLICATION_IMAGE_REBUILD: NOT_REQUIRED_FOR_LOCAL_LR04
AZURE_ACTIVATION: NOT_AUTHORIZED
OPERATIONAL_GATE_A: BLOCKED
GIT_STAGING_COMMIT_PUSH: NONE
```
