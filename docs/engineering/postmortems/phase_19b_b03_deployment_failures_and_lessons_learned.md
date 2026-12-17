# Estudio PolyMind — Phase 19B B03 deployment failures and lessons learned

**Prepared:** 16 December 2026\
**Repository:** `Susanta2025-lab/estudio-polymind-llm-orchestration`\
**Release:** `a95d88ec68f7a4f6bd76cfba9ce65a0a6c2fdc2a`, branch `master`\
**Status:** Release and local technical acceptance complete; corrected Azure compatibility and production network acceptance unproven; **Operational Gate A BLOCKED**.\
**Purpose:** Preserve the causes, verification gaps and procedural lessons from three unsuccessful controlled Azure trials and subsequent local systemd integration/recovery failures.

> This is a retrospective, not an execution procedure or another acceptance gate. Historical authorizations are closed. No trial, regression, image build, cloud operation or remediation was performed for this document. Private operational evidence remains outside the repository. Earlier reports retain their original dates, hashes and pending-status statements; later acceptance is reconciled here without rewriting them.

## 1. Executive summary

B03 intended to establish restricted workload networking and autonomous rollback on a private Azure VM before application deployment. Three controlled Azure trials stopped in prerequisite or fixture validation: unavailable task accounting on 10 December, incompatible empty unit-file discovery on 12 December, and Python dispatch name shadowing on 13 December. None established production firewall or application installation acceptance.

Moving compatibility work into a real-systemd Hyper-V laboratory avoided further paid Azure activation during diagnosis. It exposed four more material failures: a loaded-unit reload invariant incorrectly applied to authenticated masked absence; a terminal transcript exceeding a control-file size ceiling; recovery rejecting manager identity changes caused by its own authenticated removals; and service-specific absence rules incorrectly applied to an implicit slice. These were distinct defects, not repeated observations of one root cause.

The corrections preserved conservative ownership, lifecycle, kernel and evidence checks. They did not redefine unavailable accounting as zero, ignore command errors, accept arbitrary manager changes or weaken the mandatory Squid ECH rejection test. Successful local normal integration and four authenticated recovery scenarios subsequently established compatibility for the tested artifacts and local environment. Exact-release CI then executed **4,661 cases: 4,594 passed, 67 skipped, seven warnings, zero failures**.

The principal engineering weakness was late validation of environment assumptions. Pure-logic and security tests supplied useful evidence, but synthetic systemd responses repeatedly mirrored implementation expectations. Full executable dispatch, realistic operator delays, large failure evidence and actual manager transitions were insufficiently exercised before operational use. More passing cases could not compensate for those missing observations.

Three operator-identified workflow mistakes increased effort: disconnecting the first lab's network, omitting an initial clean checkpoint, and manually repeating stage/evidence operations. The reusable lab, authenticated SSH/SCP, clean baseline and bounded drivers corrected these practical problems. The general lesson is to make realistic integration cheap and repeatable early, and make recovery/evidence preservation reliable precisely when normal execution fails.

## 2. Project and deployment architecture context

PolyMind retains application/RAG/LangGraph → `InferenceProvider` → Ollama or OpenAI-compatible inference. The Phase 19 control plane uses a private single-host Compose deployment with API, UI, gateway, Redis and Chroma; inference remains external. B03 failures concern host deployment controls and their verification tools, not a change to the inference boundary or API streaming contract. See the [deployment architecture](../../evaluation/phase_19_deployment_architecture.md) and [offline foundation report](../../codex/reports/phase_19b_offline_implementation_and_verification.md).

The [current network contract](../../operations/phase_19_network_policy.md#acceptance-contract) is an explicitly scoped IP/port containment candidate. API/UI/host profiles are distinct, provider access initially denied, and permissions depend on approved resolution, expiry and workload attribution. It does not claim hostname/SNI discrimination for every connection to a shared approved address. This scope must not be retroactively substituted for the earlier Squid capability requirement.

Three cooperating host components matter:

| Component | Responsibility and limit |
|---|---|
| [Network policy](../../../deployment/phase19/network_policy.py) | Own ordinary permission sets, bootstrap evidence, DNS/identity/expiry handling and withdrawal. Withdrawal alone cannot defeat a concurrently committing updater. |
| [Independent containment](../../../deployment/phase19/network_containment.py) | Own a separate terminal-denial table and persistent admission state. A late ordinary permission transaction cannot remove this independent barrier. Network denial alone does not establish process shutdown. |
| [Rollback callback](../../../deployment/phase19/network_rollback.py) | Engage containment, withdraw permissions, inhibit activation, stop and prove workloads/services, restore only approved configuration, and remove only the ordinary policy table after final proofs. Successful rollback retains independent containment. |

Scheduled autonomous rollback, bounded execution, independent root recovery, prospective artifact approval and evidence preservation were deliberate safeguards. The callback has a 180-second cumulative command budget and a 210-second service start limit; fixture recovery has its separate unchanged 60-second deadline. Scheduled production rollback in Azure has not been demonstrated by the local fixture exercises.

The crucial distinction is **isolation versus quiescence**. A denied workload may still execute shutdown code, read Compose/configuration files or retain descendant tasks. Restoring those files before the stop job completes is unsafe even when packet denial works. Likewise, an empty service cgroup does not prove that separately managed Docker containers have stopped; callback container identity/state checks remain necessary.

## 3. Evidence scope and terminology

The investigation directly verified repository identity, `master`, release HEAD and parent, clean starting working tree and empty index. The release subject is `fix: complete Phase 19B B03 systemd containment and authenticated recovery validation`; its parent is `525ec113dd1edc86f10fd985e0e7a9a6d211244b`. All thirteen release paths were matched against the accepted private public-file inventory by bytes, length, mode and SHA-256, and against their committed objects. Local tracking metadata agrees; it is not represented as a fresh remote branch query.

| Classification | Meaning in this report |
|---|---|
| **DIRECTLY VERIFIED** | Inspected source, Git objects, actual CI logs, or preserved records available during this investigation. Reading a record directly does not turn its operator testimony into a direct guest observation. |
| **OPERATOR-REPORTED** | Terminal/screenshot/chat observations or attestations supplied by the operator; original guest evidence was not independently accessed here. |
| **SOURCE-CONFIRMED** | Behavior established by applicable implementation or upstream source. Upstream semantics do not prove every downstream package/kernel path executed during an incident. |
| **STRONGLY SUPPORTED** | Mechanism consistent with source and observations, without a complete causal trace. |
| **UNVERIFIED** | Insufficient evidence; missing observations are not reconstructed. |

Private record **P8**, the consolidated local acceptance report, was located and its SHA-256 independently matched:

`ef3ab5e77078a293fa635438244eed25175dce4b5d115bc62ae4cd3e282763d6`

P8 previously inspected the accepted normal and R1–R4 archives, manifests, sources and journals without executing archived code. This report reuses that accepted reconciliation; it does not repeat archive forensics. Thus local results below are **DIRECTLY VERIFIED as preserved accepted findings**, not a claim that this author reran services or reopened each archive. Environment inventory, checkpoint actions, console statements and VM shutdown retain P8's operator provenance.

The Antigravity audit was located with its plan and final `audit_report.md`. It examined an earlier dirty worktree over `525ec11`, not the later published release. Its collection-only diagnostics and architecture observations are supplementary; incident conclusions were independently checked against historical/current source and incident records. Section 21 indexes public references and private evidence classes without private locations or operational bindings.

Dates are UTC unless explicitly described as local time. Approximate times remain approximate. Git timestamps identify commits, not the exact time each implementation edit or investigation occurred. The three controlled Azure trials are numbered separately from local normal trials and recovery scenarios.

## 4. Consolidated chronological incident timeline

| Date (2026) | Event / ID | Established result and evidence boundary |
|---|---|---|
| 20 November | Offline deployment foundation, `7bf82dc` | Source/Git foundation; no B03 live acceptance implied. |
| By 5 December | CAP-01: isolated Squid experiment and alternative assessment | Nine contract tests passed, one mandatory ECH rejection test failed. Separate capability work, not an Azure controlled trial. |
| 6 December | Network enforcement/rollback, `4fc1625` | Ordinary policy and autonomous callback implementation. |
| 7 December | ENG-01–04: concurrency/lifecycle findings; `9340aed` | Independent barrier, contention distinction, optional sandbox path, synchronous stop/proof corrections. Pre-deployment engineering findings. |
| 10 December, 01:00–01:16:11 | AZ-01: Azure Trial 1 | Unavailable accounting stopped preflight. Operator-reported deallocation. |
| 10 December | Shutdown/admission remediation, `1b7631b`; CI baseline correction, `9b13b60` | Source and test corrections after AZ-01; no actual guest success inferred. |
| 12 December, 08:34:45–08:55:19 | AZ-02: Azure Trial 2 | Empty `list-unit-files` exit 1 stopped prepare. |
| 12 December | Discovery correction, `525ec11`; CI run 48960097708 | Harness-only fix; historical 4,409 passed / 67 skipped. |
| 13 December, 07:42:10–08:06:54 | AZ-03 / OP-01: Azure Trial 3 | Active-stage dispatch exception; authenticated fixture closure reported. |
| After AZ-03; before first local trial | OP-02 / OP-03 | Modeled updater lifetime failure; executable authenticated recovery prepared. Exact edit times not reconstructed. |
| 15 December | Local Trial 1, PolyMind-B03-Test: DIAG-01 | First twelve stages plus delay passed; stage 13 `absent` failed. Cleanup not executed. |
| Following that failure | DIAG-02 | Oversized transcript blocked recovery evidence handling; `ARCHIVE_WITHOUT_JOURNAL`. |
| 16 December, 08:58:35 local | Reusable AI-Integration-Lab checkpoint | Operator-reported powered-off `Clean-Baseline` created. |
| 16 December, approximately 10:56:01Z | Local Trial 2 | Fourteen normal stages and mandatory pause passed; persistent export. |
| 16 December, approximately 11:26:09Z | REC-01 | Recovery rejected legitimate changed `DropInPaths` after its first removal. |
| 16 December, approximately 14:16:07Z | REC-02 | Subsequent startup recovery rejected an inactive fragmentless implicit slice after five removals. |
| 16 December, 19:57:13–20:16:46Z | Final R1–R4 | Four accepted real-systemd recovery scenarios, including fresh-process resumption. |
| 16 December, 21:48:22Z | Final commit `a95d88e` | Thirteen accepted public artifacts published; this task preserves them. |
| 16 December, later exact-commit CI | Run 49913894611, number 85 | Success; 4,594 passed / 67 skipped / seven warnings; imports, Helm, Compose and Docker build passed. |

This timeline is deliberately incomplete where original logs or exact investigation times are unavailable. It does not count developmental negative-control failures as new operational trials.

## 5. Pre-deployment engineering and capability findings

### 5.1 ENG-01–04: concurrency, sandbox and lifecycle

**Date/environment:** 7 December engineering review and isolated fixtures, before the controlled Azure trials. **Intended behavior:** withdraw workload access, stop safely and restore configuration under independent containment. **Consequence of findings:** offline readiness was insufficient until the identified races and proof gaps were corrected. The private concurrency/lifecycle reports P1–P2 and historical code establish these mechanisms; they are not evidence of four additional Azure deployment incidents.

| ID | Confirmed finding | Correction and historical verification | Remaining uncertainty / lesson |
|---|---|---|---|
| ENG-01 | A late valid updater transaction could restore ordinary permission sets during slow shutdown. Initial lock handling also treated ordinary `BlockingIOError` as state/containment failure, potentially latching denial during legitimate contention. | Separate owned denial table; bounded lock retries and distinct `LockBusy`; explicit engagement attempts denial without falsely acknowledging durable success. Isolated kernel/concurrency tests and exact-source negative controls exercised late commits and contention. | Real PID1 delivery/reboot behavior was outside those fixtures. Serialize decisions without turning benign contention into a destructive state transition. |
| ENG-02 | Mandatory sandbox write paths could prevent namespace setup before a missing-state recovery helper ever executed. Helper error handling could not recover a command that never started. | Only the exact containment write exception became optional. Static unit/source checks plus isolated helper/kernel tests established missing-state denial without creating a ready state. | Actual PID1 sandbox setup was not reproduced in that engineering task. Configuration parsing and helper execution test different boundaries. |
| ENG-03 | Asynchronous application stop preceded configuration restoration; `ExecStop` could still be reading those files. | Synchronously join the stop job, then prove shutdown before restoration; keep Docker/updater available while application stop remains unproven. A paused callback test and exact-old-source negative control demonstrated ordering. | The original test modeled manager lifecycle. Packet denial does not synchronize filesystem use. |
| ENG-04 | Inactive state and zero main/control PIDs were treated as sufficient despite possible residual tasks. | Use shared complete stop proof for application/updater and failure ordering. The first correction conservatively required numeric `TasksCurrent=0`; missing/unavailable values refused. Negative controls showed incomplete proofs. | That conservative requirement was safe to refuse but incompatible with AZ-01's actual systemd accounting. A safety predicate still needs a supported environmental success path. |

These corrections preserved independent containment, cumulative deadlines, exact ownership and the provider-neutral architecture. They illustrate useful testing, including real kernel denial and real lock collisions; their limitation was not universally poor test quality, but incomplete coverage of manager/PID1 semantics.

### 5.2 CAP-01: validate external capability before architecture commitment

The [Squid implementation/capability report](../../codex/reports/phase_19b_wp3_guest_firewall_squid_implementation.md) records Ubuntu Noble `squid-openssl 6.14-0ubuntu0.24.04.5`: **nine isolated contract tests passed and one mandatory security test failed**. An opaque ECH-bearing ClientHello with an approved outer SNI was forwarded unchanged. Mandatory rejection of unverifiable ECH was therefore not established. This was a synthetic capability test, not a successful cryptographic ECH session or a production exploit.

**Intended behavior:** supported pass-through inspection would reject unverifiable offers before forwarding. **Confirmed cause:** the evaluated supported interfaces did not provide the needed policy distinction. **Consequence/correction:** reject the candidate and preserve the failed test rather than weaken the requirement. [Maintained alternatives](../../codex/reports/phase_19b_wp3_b03_alternative_feasibility_assessment.md)—HAProxy, Envoy and Suricata—were subsequently assessed; none established the complete required capability within that assessment's boundary. No binary acceptance is inferred from source screening.

**Prior-verification gap:** syntax, ordinary SNI and positive routing tests cannot establish an external product's mandatory negative security behavior. **Subsequent verification:** the negative-result contract remains in [Squid capability tests](../../../tests/integration/test_phase19_squid_capabilities.py). **Prevention:** execute a small decisive capability experiment before extensive integration assumes support. This experiment is not one of the three controlled Azure trials. The later scoped IP-containment acceptance definition is an explicit architectural/security decision, not a repaired claim that Squid met the earlier contract.

## 6. Azure Trial 1 investigation — AZ-01

**Date/environment:** 10 December; historical `9340aed` controls. Operator-reported guest: kernel `7.0.0-1020-azure`, systemd `255.4-1ubuntu8.18`, Python 3.12.3, unified cgroup v2, `DefaultTasksAccounting=yes`, Docker 29.10.0 and Compose v5.8.0.

**Intended behavior:** establish independent recovery/access and actual guest prerequisites, then prove safe service shutdown before production installation. **Actual behavior/consequence:** preflight could not obtain the numeric task count required by the then-current shutdown predicate. The trial stopped before production firewall or application installation.

| Operator-reported milestone | UTC |
|---|---|
| Authorized start | 01:00 |
| VM running verified | 01:00:48 |
| Independent Azure Agent/root recovery verified | 01:02:17 |
| Pinned private SSH verified | 01:05:21 |
| Prerequisite inspection | Approximately 01:07 |
| Deallocation verified | 01:16:11 |

A stopped fixed oneshot reported zero `MainPID` and `ControlPID`, `TasksAccounting=yes`, `LoadState=loaded`, `ActiveState=inactive`, but **`TasksCurrent=[not set]`**. A transient oneshot also exposed unavailable accounting, including before stop in active/exited state; after stop its load state was not-found. The fixed-unit result means transient-unit collection alone cannot explain the entire observation. P3 preserves these operator reports.

**Confirmed root cause:** the compatibility assumption was wrong: enabled task accounting does not guarantee an available numeric measurement. **SOURCE-CONFIRMED:** v255.4's task getter needs accounting, a cgroup path and realized pids accounting; its D-Bus getter starts with an unavailable sentinel, which systemctl prints as `[not set]`. See [cgroup task getter](https://raw.githubusercontent.com/systemd/systemd-stable/v255.4/src/core/cgroup.c), [D-Bus task property](https://raw.githubusercontent.com/systemd/systemd-stable/v255.4/src/core/dbus-unit.c) and [property rendering](https://raw.githubusercontent.com/systemd/systemd/v255/src/shared/bus-print-properties.c).

Systemd's [service state implementation](https://raw.githubusercontent.com/systemd/systemd-stable/v255.4/src/core/service.c) explicitly prunes cgroups on active/exited transition; inactive transitions also trigger cleanup. This provides a **STRONGLY SUPPORTED** explanation for unavailable accounting without requiring manager object collection. **UNVERIFIED:** the actual Azure `ControlGroup`, controller realization, kernel events, job state and removal timing were not captured. Upstream source does not establish the precise Ubuntu/Azure execution branch.

### Separate prerequisite: runtime mask precedence

P3 records a **DIRECTLY VERIFIED historical local reproduction**, using the exact installed systemctl package in an isolated temporary root: runtime mask creation returned success, but a higher-precedence local unit remained effective; removing that temporary local definition exposed masked-runtime state. This was not an observation of masking during Azure Trial 1, and it did not exercise a live PID1 lifecycle. The [systemd 255 unit search order](https://www.freedesktop.org/software/systemd/man/255/systemd.unit.html#System%20Unit%20Search%20Path) confirms the precedence relationship.

A successful `mask --runtime` operation therefore did not prove effective inhibition. Permitting an empty/removed cgroup fallback before fixing that lifecycle boundary could allow reactivation after the proof. The first investigation correctly stopped without implementing a false accounting workaround.

**Implemented correction:** the subsequent lifecycle/shutdown and independent-review remediation (P4–P5; published `1b7631b`) combined trusted fixed service identity, strict properties/jobs, effective false-condition inhibition, restart suppression, persistent admission gates and independent recursive-empty or verified-removed cgroup evidence. Two stable lifecycle observations surround kernel proof; approved restored absence requires prior authenticated same-transaction proof and a trusted mask. Positive task counts remain blocking; both numeric zero and exactly recognized unavailable accounting require independent kernel evidence.

Recursive `cgroup.events populated=0` covers descendants; an empty `cgroup.procs` alone does not. Verified removal requires trusted accessible hierarchy/parents and exact absence, not arbitrary ENOENT. These interface semantics are described in the [kernel cgroup v2 documentation](https://docs.kernel.org/admin-guide/cgroup-v2.html#un-populated-notification); exact guest/kernel mapping still requires integration.

P5 additionally corrected restricted-reader namespace observation, bootstrap admission proof, inherited condition/success-status handling and fixture ownership before lifecycle commands. Some were source/model review findings, not observed Azure failures. Retirement remained explicitly unsupported rather than reusing a narrow application-service proof to delete containment.

**Why prior verification missed it:** numeric-zero fixtures tested refusal and safety logic but did not establish the accounting representations or unit precedence of the actual guest. **Subsequent verification:** historical exact-source negative controls reproduced rejection and unsafe unknown-as-zero acceptance; corrected tests rejected populated groups, jobs and identity faults. Later local normal integration exercised real unavailable accounting and empty/removed cgroups. **Prevention:** test the smallest genuine PID1/accounting/inhibition contract early; configuration enabledness, measurement availability, process absence and lifecycle completion are separate facts.

## 7. Azure Trial 2 investigation — AZ-02

**Date/environment:** 12 December, baseline `9b13b6004d52023e6ba52f210137964c6c84edcd`; systemd 255 guest. Operator milestones: activation **08:34:45**, prepare failure **08:50:23**, deallocation **08:55:19 UTC**. P6 records no fixture transaction creation and no production installation.

**Intended behavior:** prove eight fixed fixture names unused before creating owned files. **Actual behavior:** filtered `systemctl list-unit-files` returned empty output and exit **1** for eight absent names. The `check=True` subprocess wrapper correctly raised `CalledProcessError`. Querying installed `docker.service` instead returned exit 0. **Consequence:** safe refusal during preparation; no production firewall/application installed.

**Confirmed root cause, SOURCE-CONFIRMED:** [v255 list-unit-files](https://raw.githubusercontent.com/systemd/systemd/v255/src/systemctl/systemctl-list-unit-files.c) returns `-ENOENT` when its result count is zero. The harness had assumed successful emptiness, borrowing expectations from empty filtered `list-units` and `list-jobs` queries. Different subcommands do not share one empty-result exit contract. Blindly ignoring nonzero status would also accept genuine enumeration/transport failures.

**Implemented correction:** include fixed installed `docker.service` as a positive control in the same eight-name unit-file query. Require exit zero and exactly one valid three-column control row with recognized non-error state/preset; reject any fixture row, extra row or missing/malformed control. This proves enumeration availability, not Docker health or enablement. Command-error, timeout/output bounds, search-path/alias, ownership and lifecycle checks remain strict. Inspect [probe discovery](../../../tests/phase19_shutdown_guest_probe.py) and [regressions](../../../tests/unit/test_phase19_review_remediation.py).

**Why prior verification missed it:** mocked successful empty command output reproduced the harness assumption. **Meaningful negative control:** P6 records the exact saved original probe failing against modeled v255 exit-1 responses; focused and complete remediation checks then passed. **Subsequent verification:** correction `525ec113dd1edc86f10fd985e0e7a9a6d211244b` changed only the probe and associated tests, preserving production artifacts. P7 records exact-commit [CI run 48960097708](https://github.com/Susanta2025-lab/estudio-polymind-llm-orchestration/actions/runs/48960097708): **4,476 collected, 4,409 passed, 67 skipped**, seven warnings, zero failures. That checkpoint's GitHub provenance was operator-supplied; it was not re-queried for this postmortem.

**Remaining uncertainty/prevention:** passing CI validated the modeled compatibility correction, not actual Azure execution. Check positive and negative discovery controls on the real command interface before relying on a subprocess mock. The next guest trial still had to exercise the complete probe.

## 8. Azure Trial 3 investigation — OP-01, OP-02 and OP-03

### 8.1 Authorization and actual dispatch failure — AZ-03 / OP-01

**Date/environment:** 13 December, published `525ec11` probe. **OPERATOR-REPORTED:** direct-chat authorization covered **07:38–10:08 UTC**, a historical **EUR 2.00** ceiling and **EUR 0.75** protected closure reserve. No separately saved local authorization file was confirmed. This is a historical scope statement, not fourth-trial permission or a verified final invoice.

| Operator-reported milestone | UTC |
|---|---|
| VM running confirmed | 07:42:10 |
| Independent Agent/root command execution | 07:43:36 |
| SSH access | 07:45:58 |
| Guest prerequisites | Approximately 07:46–07:50 |
| Transferred artifacts verified | 07:53:31 |
| Root-custodied fixture workspace verified | 07:54:54 |
| Prepare/reload/dependency/start | Passed before active stage |
| Active-stage failure | 07:58:19 |
| Deallocation verified | 08:06:54 |

**Intended behavior:** reject active fixture shutdown proof through the helper's expected lifecycle error, then continue bounded checks. **Actual behavior:** real `main()` dispatch instead raised:

```text
UnboundLocalError: cannot access local variable 'context' where it is not associated with a value
```

The failing expression was `c.quiet(unit, c.command, context=context(c, unit))`. **Confirmed root cause, SOURCE-CONFIRMED against historical source:** an unrelated bootstrap branch assigned a local dictionary named `context` inside `main()`. Python consequently classified that name as local throughout the function, shadowing the module-level `context()` helper in branches reached before assignment. `active` and `inhibit` were affected; the `absent` comprehension encountered the related unbound free-variable `NameError`.

**Consequence:** trial stopped during fixture validation, requiring authenticated shutdown/evidence preservation; production installation acceptance was not reached. **Implemented correction:** rename the bootstrap dictionary `bootstrap_context`, preserving the helper contract. **Subsequent verification:** [execution-model tests](../../../tests/unit/test_phase19_guest_probe_execution.py) invoke the actual dispatch sequence and exact historical `main()` negative controls for active/inhibit/absent. These are historical executed-test evidence plus directly inspected code, not tests rerun here.

**Why prior verification missed it:** isolated helper/predicate tests could pass without invoking the executable branch that evaluated the shadowed name. Compilation cannot detect this runtime scoping error. **Remaining uncertainty:** no need to hypothesize an OS cause; the exact programming mechanism is established. **Prevention:** exercise every operational entry-point/dispatch branch and the coherent sequence, including internal subprocess callbacks, before operational handoff.

### 8.2 OP-02: fixture lifetime was too short

**Date/environment:** post-Trial-3 diagnosis using historical `525ec11` source and a time-advancing model. **Intended behavior:** updater remains active until explicitly stopped despite routine operator delay. **Actual modeled behavior:** after **125 seconds**, its `sleep 120` completed normally and did not restart under `Restart=on-failure`. This was a separate demonstrated latent defect, **not an independently observed Azure Trial 3 expiry**.

**Confirmed cause/consequence:** the fixture encoded a short duration while the workflow allowed human delays; later active-state checks could become invalid for reasons unrelated to containment. **Correction:** updater uses `sleep infinity`, requiring explicit authenticated shutdown; the separate descendant child retains its intended `sleep 120`. **Prior gap:** immediate stage execution omitted elapsed operator time. **Subsequent verification:** exact-old-source modeled expiry negative control, complete dispatch delay test and later real 125-second pause. **Uncertainty/lesson:** no historical Azure expiry timestamp is inferred; time/lifetime is part of an operational fixture's contract.

### 8.3 OP-03: executable authenticated recovery and actual Trial 3 closure

**Intended behavior:** stop only this transaction's fixtures and retain evidence after an incomplete run. **Finding:** failure made a bounded, executable recovery path necessary; a set of fixed names alone was not ownership authority. **Correction:** bind recovery to owner/boot/source/file identities, authenticate all manager identities before stop, preserve evidence and remove only owned fixture artifacts. Later DIAG-02/REC-01/REC-02 show why that recovery path itself needed integration testing.

**OPERATOR-REPORTED actual closure:** transaction ownership and file integrity passed; all eight fixture identities authenticated; scoped stop passed; no pending jobs remained; only owned fixtures were removed and absence passed. Original Docker, Tailscale and Azure Agent services remained active; no production PolyMind containers were installed and original nftables tables remained. The persistent guest recovery archive was reported with SHA-256 `4260b97330b6555b7b576138da474468dee2ba4d9c6ee104039f5065118011e9`. Its private location is omitted; independent access to that archive is **UNVERIFIED** here.

**Prior gap/prevention:** recovery ownership and evidence handling need an executable, testable failure workflow before a stateful trial. Operator closure and deallocation occurred before the authorized cutoff, but do not validate later recovery code or grant another trial. The third-trial authorization is closed.

## 9. First local Hyper-V failure — DIAG-01

### 9.1 Why a genuine systemd laboratory was needed

WSL-level source execution, static unit verification, isolated kernel namespaces and synthetic manager models each supplied partial evidence. They did not jointly reproduce systemd as PID1, real unit loading/collection, sandbox setup, kernel cgroups and filesystem transitions. The historical investigation host was not a systemd PID1 environment. A genuine local guest made that missing boundary repeatable without repeated paid Azure activation.

**OPERATOR-REPORTED lab environment:** Ubuntu 24.04.5 LTS, systemd `255.4-1ubuntu8.18`, Python 3.12.3, unified host cgroup v2 and Docker availability. Local kernel **`6.8.0-155-generic`** differed from Azure's `7.0.0-1020-azure`. The original **PolyMind-B03-Test** was distinct from the later reusable **AI-Integration-Lab**. Matching systemd/Python is useful compatibility evidence, not proof of Azure kernel/platform equivalence.

### 9.2 Incident record

**Date/environment:** 15 December, first controlled local trial on PolyMind-B03-Test. **Intended behavior:** authenticated absent-original restoration should prove effective inhibition and complete shutdown. **Actual behavior:** the first twelve normal stages and mandatory operator delay passed; stage 13, `absent`, failed in approximately **0.480 seconds**, exit 1:

```text
fixture STOP: CONFIGURATION_NOT_LOADED
```

Fixtures were inactive and masked, with expected runtime masks, but `NeedDaemonReload=yes`. **Consequence:** the helper refused; cleanup was not executed. Failed evidence remained a failure, not a partially manufactured success. The consolidated remediation report and P8 preserve this result and the failed archive identity.

**Confirmed root cause:** the production predicate applied its ordinary loaded-unit reload invariant to a different authenticated masked-absence state. Historical `525ec11` `effective_inhibition` rejected the reload flag before proving that state. **Remaining uncertainty:** no precise Ubuntu patch or complete manager cache-lifetime attribution is needed or claimed; the observed state and wrong predicate are sufficient.

**Implemented correction:** [effective_inhibition/check_inhibited](../../../deployment/phase19/network_containment.py) now has a specific masked branch. It requires approved definition absence, prior authenticated proof context, trusted runtime-mask inode/device and target, matching manager fragment, exact retained drop-ins, terminal lifecycle, zero PIDs/no jobs, restart suppression and persistent gate integrity. Repeated masked observations must agree. `quiet()` separately requires independent empty/removed cgroup proof. Ordinary loaded units still require `NeedDaemonReload=no`; unbound masked state is refused before compatibility handling.

This is a state-specific invariant correction, not blanket permission to ignore reload warnings. An inhibition acknowledgement alone does not authorize shutdown acknowledgement.

**Why prior verification missed it:** models did not emit the legitimate masked-with-retained-drop-ins/reload-yes state. **Subsequent verification:** frozen-helper negative control rejects that state; corrected model tests cover both services, mixed original definitions, identity races and fault combinations. The later real-systemd normal trial passed absent and cleanup. **Prevention:** observe actual state transitions early and define independent invariants for each authorized state rather than generalizing a loaded-configuration flag.

## 10. Evidence preservation/recovery failure — DIAG-02

**Date/environment:** recovery following the first local failure. **Intended behavior:** preserve complete failure evidence before authenticated fixture removal. **Actual behavior:** terminal transcript size reached **120,335 bytes**, exceeding the generic **65,536-byte** control-file ceiling. Recovery refused the transcript; the export classification was **`ARCHIVE_WITHOUT_JOURNAL`**. **Consequence:** safe journaled configuration removal was not established. This classification must not be described as completed journaled cleanup.

**Confirmed root cause:** evidence of a realistic manual diagnostic session was treated as small control metadata. Failure-path output volume exceeded the untested assumption. **Remaining uncertainty:** the classification does not establish successful journal publication or authorize adoption of the orphan archive. Original transaction/evidence remain historical; later success used fresh transactions.

**Implemented correction:** [probe evidence functions](../../../tests/phase19_shutdown_guest_probe.py) preserve a bounded full transcript separately, with a transaction-bound size/SHA-256 receipt and verified persistent copy. Transcript ceiling is **1 MiB**; the small **64-KiB per-control-file**, 48-file and 4-MiB recovery control-archive limits remain. The driver has its own documented outer bundle budget. There is no silent truncation.

Recovery validates control custody before lifecycle work and revalidates afterward. Archive publication is staged, fsynced, read back and verified before durable publication; journal publication precedes removal. Changing evidence, incomplete publication, orphan archives, pending plans and ambiguous ownership stop rather than trigger adoption. The recovery deadline remains **60 seconds**. The exporter reports missing/unreadable artifacts; a transfer manifest is evidence, not recovery authority. See [consolidated remediation](../../codex/reports/phase_19b_b03_consolidated_remediation.md).

**Why prior verification missed it:** small synthetic records covered ordinary control validation but not observed transcript size and archive/publication failure combinations. **Subsequent verification:** tests use the complete observed 120,335-byte transcript, control boundaries, mutation/custody faults, publication/fsync failures and journal-before-removal assertions; later real recovery bundles reconcile full transcript receipts. **Prevention:** evidence preservation is a reliability function. Size budgets should reflect distinct data classes, and failed preservation must never be confused with successful cleanup.

## 11. First manager identity recovery failure — REC-01

**Date/environment:** 16 December, approximately **11:26:09 UTC**, real-systemd AI-Integration-Lab after successful preparation through startup. **Intended behavior:** authenticated owned-file removal should progress while rejecting unrelated identity changes. **Actual behavior:** recovery exited 1 after **1.575 seconds**, `AssertionError: manager identity changed: STOP`.

The first owned drop-in had been removed, the next removal intent was durable and completion remained false. Saved `DropInPaths` contained that original drop-in; current `DropInPaths` was empty. **Consequence:** an incomplete but journaled recovery stopped and retained evidence.

**Confirmed root cause:** recovery compared manager identity to an immutable pre-removal snapshot after its own authenticated removal legitimately changed observable configuration. This equality check modeled a static object where the procedure required authorized transitions. The [recovery identity correction report](../../codex/reports/phase_19b_b03_recovery_identity_correction.md) preserves diagnosis and initial correction.

**SOURCE-CONFIRMED:** [systemd unit collection](https://www.freedesktop.org/software/systemd/man/255/systemd.unit.html#Unit%20Garbage%20Collection) permits unloading unused inactive units; [v255.4 D-Bus properties](https://raw.githubusercontent.com/systemd/systemd-stable/v255.4/src/core/dbus-unit.c) expose the unit object's drop-in list. **STRONGLY SUPPORTED:** collection and subsequent reloading explain the changed observation, supported by later empty loaded-unit inventory. **UNVERIFIED:** no complete manager object-lifetime trace establishes the exact cache/collection sequence. The fix validates authorized states without depending on that timing.

**Implemented correction:** derive permitted observations from authenticated journal progress and verified filesystem state. Every remaining owned file retains exact identity/content; only journal-authorized removed drop-ins may disappear or remain cached. Loaded/missing/masked observations have specific identity rules; terminal state, independent cgroup evidence, boot/source/transaction custody and invocation checks remain. Foreign replacements, remaining-file disappearance or a new nonempty invocation identity refuse. Fresh-process resumption authenticates progress and does not issue another name-based stop. Ambiguous legacy snapshots are not upgraded automatically.

The scope was recovery procedure, driver and execution-model tests. Accepted production helper, corrected probe and normal wrapper retained their identities. Holding a short-lived D-Bus reference would not solve interruption/resumption ownership; a new persistent client was unnecessary.

**Why prior verification missed it:** models retained manager identities across removals. **Negative control/subsequent verification:** the former immutable comparison demonstrably rejected the supplied empty-drop-in transition; **435 affected-module tests passed, zero failures/skips, 561.67 seconds** in the historical correction run. This was simulated execution, not real-systemd acceptance. **Prevention:** recovery must model the state changes it causes and authenticate progress across process boundaries; the next real scenario exposed the additional slice issue.

## 12. Implicit-slice recovery failure — REC-02

**Date/environment:** subsequent automated R1 startup scenario, 16 December approximately **14:16:07Z**. **Intended behavior:** journaled removal should establish fixture absence without mistaking legitimate manager behavior for a replacement. **Actual behavior:** recovery exited 1 after **2.179 seconds**, `AssertionError: manager identity changed: unverified absence`, after five owned removals.

The slice remained observable as `LoadState=loaded`, `ActiveState=inactive`, `SubState=dead`, empty fragment/drop-ins/job/invocation, non-transient, with the generated description `Slice /system/b03proofempty`. Its explicit definition had been removed. **Consequence:** incomplete recovery stopped; it was not relabeled successful or retried with unreviewed code.

**Confirmed root cause:** a service-specific fragment/absence rule was applied to a slice. **SOURCE-CONFIRMED:** [v255.4 slice_load](https://raw.githubusercontent.com/systemd/systemd-stable/v255.4/src/core/slice.c) loads an optional fragment and can generate a description; [unit_load_fragment_and_dropin](https://raw.githubusercontent.com/systemd/systemd-stable/v255.4/src/core/unit.c) permits an optional fragmentless unit to become loaded. Services instead require a fragment in [service_load](https://raw.githubusercontent.com/systemd/systemd-stable/v255.4/src/core/service.c). **Remaining uncertainty:** a full cache/collection trace is absent; implicit object support does not establish exact collection timing.

**Implemented correction:** recognize only the exact appropriate inactive fragmentless slice after authenticated journaled definition removal, including a durable removal intent with independently verified disappearance. Require remaining file identities and independent kernel proof; no fragment, drop-ins, aliases, jobs or unexpected invocation are excused. Remove descendant definition before slice, while allowing that a later named query can still construct an implicit object. Worker and parent driver share one final-absence predicate in the [documented recovery body](../../operations/phase_19_network_policy.md#authenticated-fixture-failure-recovery--not-executed); rejection diagnostics identify unit and manager properties. Seven service identities retain strict service-specific rules.

**Why prior verification missed it:** the model generalized service not-found behavior across eight fixture names of two unit types. **Subsequent verification:** current tests represent actual implicit properties, interruption around journaled removal, foreign states and final absence. **OPERATOR-REPORTED:** 64 focused cases passed, zero failures/skips; P8 found no standalone saved result, so exact historical source linkage is not independently established. No full repository suite was repeated for that narrow correction. Later exact-release CI covers the final revision. Accepted normal integration and production helper were not reopened. **Prevention:** classify lifecycle contracts by resource type and test representative real transitions; absence of an installed artifact is not necessarily absence of a manager object.

## 13. Implemented correction chronology and artifact boundaries

Git subjects and ancestry below were **DIRECTLY VERIFIED**. Intermediate implementation reports describe worktrees over their then-current HEAD; their dates/hashes are not retroactively made identical to final release bytes.

| Commit / date | Exact subject | Corrected boundary |
|---|---|---|
| `7bf82dc`, 20 November | `feat: complete Phase 19B offline Azure deployment foundation` | Production-style runtime/Compose foundation; subsequent B03 work remained necessary. |
| `4fc1625`, 6 December | `feat: implement Phase 19B B03 workload network enforcement and autonomous rollback` | Ordinary workload policy and autonomous callback. |
| `9340aed`, 7 December | `fix: preserve Phase 19B rollback containment across lifecycle races` | Independent containment and pre-deployment concurrency/lifecycle corrections. |
| `1b7631b`, 10 December | `fix: harden Phase 19B shutdown proof and firewall admission` | Post-AZ-01 lifecycle/kernel proof, effective inhibition and independent review remediation. |
| `9b13b60`, 10 December | `fix: resolve Phase 19B CI historical baseline references` | Historical negative controls/CI history alignment, preserving production controls. |
| `525ec11`, 12 December | `fix: handle systemd 255 guest preflight unit-file discovery` | Positive-control discovery in probe/tests only. |
| `a95d88e`, 16 December | `fix: complete Phase 19B B03 systemd containment and authenticated recovery validation` | Consolidated dispatch/lifetime, DIAG-01/02, wrappers, journal-aware recovery and implicit-slice corrections. |

Ancillary intervening commits exist; this is the relevant causal sequence, not a claim that every row is the preceding row's direct parent. In particular, `9340aed` follows the test-collection correction `73e44ce`.

The [consolidated remediation prompt](../../codex/prompts/phase_19b_b03_consolidated_remediation.md) and [report](../../codex/reports/phase_19b_b03_consolidated_remediation.md) distinguish DIAG-01's narrow production helper change from probe/evidence/wrapper work. The [recovery correction prompt](../../codex/prompts/phase_19b_b03_recovery_identity_correction.md) and [report](../../codex/reports/phase_19b_b03_recovery_identity_correction.md) preserve the earlier recovery revision; the [operations guide](../../operations/phase_19_network_policy.md) additionally records the subsequent implicit-slice correction. Their earlier recovery hashes and pending statements are historical, superseded in technical acceptance by P8 and final release correspondence, not erroneous records to edit.

All thirteen final release files match P8's accepted public inventory. Production helper/probe/normal-wrapper continuity was retained through the recovery-local changes. No application serving input, dependency, Dockerfile or build-context rule changed in this delta. The existing [.dockerignore](../../../.dockerignore) excludes the host helpers, docs and tests; P8 also reconciled **160/160 application inputs** with the accepted candidate. The existing deployment image therefore did not require rebuilding. CI's generic Docker-build check is separate validation, not replacement/publication of that accepted candidate or a new deployment identity.

## 14. Successful normal integration, R1–R4 and exact-release CI

### 14.1 Repeatable laboratory and normal integration

**OPERATOR-REPORTED:** AI-Integration-Lab was prepared, shut down cleanly and given a powered-off **Clean-Baseline** checkpoint on **16 December, 08:58:35 local time**. Authenticated network access was retained. Each later recovery scenario began from a fresh baseline restoration, with evidence exported and hash-verified before the next restoration.

The [normal integration wrapper](../../../tests/phase19_shutdown_trial.py) consolidated fourteen bounded probe stages, stage ordering, a deliberate delay, UTC/elapsed/exit rows, bounded capture, stop-on-failure and persistent export. It does not automatically invoke recovery or continue cleanup after failure.

P8 reconciles stage rows for **prepare, reload, dependency, start, active, exec-condition, inhibit, stop, stopped, restored-status, kernel, lifetime, absent, cleanup**. Every stage passed. The separate `pause125` row between start and active took **125.003 seconds** within its 130-second ceiling. It is not a fifteenth normal probe stage. Stage durations sum to **139.113 seconds**; export completed approximately **2026-12-16T10:56:01Z**. The operator's `LOCAL_STAGES_COMPLETE` and `wrapper_exit_status=0` agree with preserved evidence.

The accepted record includes actual unavailable accounting with verified removed groups, recursive empty/populated-descendant cases, restricted-reader/lifetime behavior, denied reactivation, masked restoration and final cleanup. Normal cleanup's `NO_JOURNAL` classification is expected; it is not DIAG-02's orphan recovery archive. Real-systemd evidence plus one reproducible export made acceptance inspectable with much less operator repetition.

### 14.2 Final authenticated recovery scenarios

The [separate recovery driver](../../../tests/phase19_shutdown_recovery_trial.py) reuses the accepted normal capture/source checks and authenticates the recovery body. P8 reconciles result rows, exact sources, receipts, nested archive identities and final journals:

| Scenario, 16 December | Preparation prefix | Recovery duration | Outcome / final operator UTC |
|---|---|---:|---|
| R1 — Startup | Through start | 3.019 seconds | PASS; 19:57:13Z |
| R2 — Inhibited | Through inhibit | 3.941 seconds | PASS; 20:05:39Z |
| R3 — Restored-status | Through restored-status | 4.008 seconds | PASS; 20:11:16Z |
| R4 — Interrupted and resumed | Through inhibit | 4.070 seconds combined | PASS; 20:16:46Z |

R4 deliberately exited **75 after 1.328 seconds** at a durable one-removal checkpoint; a fresh Python worker resumed with **exit 0 after 2.742 seconds**. Final scenario completion was true; evidence identities were complete. P8 identifies the export check as `IDENTITIES_MATCH_COMPLETE`. The driver verified incomplete authenticated progress before launching the new worker, whose existing-plan branch did not repeat the initial name-based stop.

All **five actual recovery worker invocations** were within the unchanged **60-second** deadline. R4 tests one deliberately durable interruption boundary, not every possible crash point or power loss. Journals completed exact ordered removals: R1 10/10; R2–R4 18/18, with null intent and complete=true. All eight fixture names were validated; seven services could become not-found and the exact inactive implicit slice could remain as a manager object without an installed fixture.

All five runtime artifact identities—helper, probe, normal wrapper, recovery driver and recovery body—were checked inside the recovery guests. Archives were exported to Windows and hash-verified before restoration, as reconciled by P8. P8's normal bundle binds the three normal-path artifacts. No additional archived trace of every final manager/cgroup observation or separate PID audit is claimed: acceptance includes successful execution of reviewed strict predicates, preserved results and journals.

**OPERATOR-REPORTED final state:** `AI-Integration-Lab Off Operating normally`; the original baseline checkpoint was retained. No VM query was performed here. Earlier failed evidence remained unchanged; later success did not recover or overwrite those historical transactions.

### 14.3 Final release CI and counts

**DIRECTLY VERIFIED via GitHub run metadata, job steps and actual logs:** [Estudio PolyMind CI run 49913894611](https://github.com/Susanta2025-lab/estudio-polymind-llm-orchestration/actions/runs/49913894611), run number **85**, job **153834251119**, completed **successfully** for exact HEAD `a95d88ec68f7a4f6bd76cfba9ce65a0a6c2fdc2a`. Logs show **4,661 collected; 4,594 passed; 67 skipped; seven warnings; zero failures; 856.56 seconds** test execution. Import compilation, Helm security controls, Compose validation and Docker build steps all succeeded. Run metadata gives start **21:51:49Z** and final update **22:10:10Z**, agreeing with the supplied **18m21s** workflow duration; this interval is distinct from test execution time.

The historical publication checkpoint reports a clean index/worktree and matching local/published master. This investigation independently confirmed the exact local release, thirteen accepted identities and successful remote exact-commit CI; it did not mutate Git or repeat the pipeline.

## 15. Why existing automated tests missed the defects

### 15.1 Incident-to-correction/test-gap matrix

The useful distinction is which boundary supplied evidence. Fast pure-logic tests remain appropriate for validation, authorization and deterministic refusal. A manager model cannot authoritatively establish a kernel/PID1 interface just because its output resembles systemctl.

| Incident / assumption | Prior layer and omitted behavior | Why passing tests missed it | Subsequent negative control / correction evidence | Layer that should detect it earlier |
|---|---|---|---|---|
| AZ-01: available numeric TasksCurrent | Shutdown unit/model tests and isolated kernel fixtures; actual systemd measurement availability/pruning absent. | Enabled accounting and numeric-zero responses were encoded as normal success. | Exact historical helper rejects the supported unavailable case; unsafe unknown-as-zero control accepts populated evidence that corrected kernel proof refuses. Real local guest later passes. | Small real-systemd accounting/cgroup contract on supported guest types. |
| AZ-01 investigation: runtime mask effective | Command/order mocks and static unit checks; actual search precedence omitted. | Successful mask command was treated as inhibition despite a higher-precedence definition. | Historical exact-package isolated-root reproduction; loaded false-condition inhibition and actual denied-reactivation checks. | Real command/root precedence check, then PID1 inhibition integration. |
| AZ-02: empty unit-file query succeeds | Mocked command execution; zero-match exit semantics absent. | Successful empty mock output concealed `-ENOENT`; wrapper itself was correct. | Exact-old-probe expected failure with v255 responses; positive control and refusal matrix. | Real systemctl interface contract with installed and absent controls. |
| OP-01: helper calls reached correctly | Isolated predicates and helper execution; coherent `main()` dispatch absent. | Helper correctness did not exercise Python's local-name classification in caller branches. | Exact historical active/inhibit/absent dispatch errors; corrected complete dispatch model. | Executable component tests covering all entry-point branches and callbacks. |
| OP-02: fixture survives operator delay | Immediate-stage model runs; time progression absent. | `sleep 120` looked active before expiry. | Exact-old-source modeled 125-second expiry; infinite updater lifetime; real mandatory pause passed. | Time-aware component tests plus bounded real delay integration. |
| DIAG-01: reload-no applies to masked state | Containment/model tests; real masked retained-drop-in state absent. | Simulator omitted legitimate reload-yes state. | Frozen-helper rejection; corrected mixed-original/refusal cases; local absent/cleanup success. | Real PID1 loaded→masked restoration contract. |
| DIAG-02: evidence fits control limit | Small metadata/evidence tests; realistic transcript/publication failures absent. | Normal small data never crossed 64 KiB. | Full 120,335-byte case, boundaries, custody/archive/fsync/publication faults; separate transcript receipt. | Component filesystem failure tests plus evidence export in real failed trials. |
| REC-01: manager identity immutable | Recovery/model checks retained original manager object across removals. | Model reproduced equality assumption despite changing files. | Old comparison rejects empty DropInPaths; three cache policies and journal-derived identities tested; later R1–R4 accepted. | Real recovery integration across owned removals and repeated observations. |
| REC-02: every removed unit becomes service-like not-found | Recovery model generalized service behavior to slice. | Fragmentless implicit slice/generator description not represented. | Added implicit-state, foreign-state and interrupted-removal cases; 64 focused passes; real R1–R4. No separate exact-old-source negative-control run established here. | Real systemd resource-type lifecycle contract. |
| OP-03 / R4: in-process retry represents recovery | Earlier isolated safety tests did not establish durable cross-process continuation. | Memory/cache retention can hide lost authority or repeated unsafe stops. | Modeled before/after-unlink interruptions; actual exit-75 checkpoint and fresh-worker resume, exact journal/archive reauthentication. | Recovery integration with durable interruption, independent observation and fresh-process resumption. |

The test gaps did not mean every refusal was wrong. Unknown accounting, failed enumeration, incomplete evidence and changed identities correctly stopped progress under then-defined predicates. The defects were unsupported success-path assumptions or incomplete operational programs; bypassing the refusals would have removed valuable protection.

### 15.2 Independent audit reconciliation

The 16 December Antigravity audit reported **4,661 collected cases** and **39,553 lines of testing code**, extensive custom systemd/procfs/firewall simulation, source-hash/AST/token coupling, execution of Python extracted from Markdown and uneven component integration. It collected tests; it **did not execute** the suite or measure runtime coverage. Its earlier approximately **28.8-minute** regression figure comes from the remediation report: **4,530 passed / 67 skipped, 1,729.69 seconds**. The approximately **9.4-minute** figure is the separate **435-case affected-module run, 561.67 seconds**. These overlap in purpose and are not additive verification totals.

The local full run collected 4,597 cases before subsequent additions. The audit's later 4,661-case collection is not 4,661 passes. Final exact-commit CI actually executed that 4,661-case collection and produced the 4,594/67 result. Environment and revision differences prevent attributing the shorter CI runtime solely to a particular test change.

The audit's labels also need care: its “Trial 1 (DIAG-01)” refers to **first local Hyper-V integration**, not Azure Trial 1; its recovery-trial numbering is not this report's R1–R4 numbering. It was assessing uncommitted B03 work over `525ec11`; later local recovery acceptance and release publication supersede its pending status within their stated boundaries.

Actual final CI log skip categories, independently reconciled with decorators and the remediation report:

| Category | Skipped cases | What ordinary CI did not establish |
|---|---:|---|
| Explicit disposable network-none fixtures | 39 | Actual kernel/wire fixture execution. |
| Disposable network-none rollback namespaces | 18 | Actual isolated rollback namespace execution. |
| Opt-in isolated Noble Squid fixture | 6 | Capability package execution; the known mandatory failure is not made a pass by skipping it. |
| Dedicated non-root filesystem/TTY container | 4 | Real private-directory/TTY guard subprocess behavior. |
| **Total** | **67** | These are unavailable execution layers, not 67 passed checks or 67 systemd tests. |

Source inspection independently confirms [CI](../../../.github/workflows/ci.yml) runs compilation, pytest, Helm, Compose and build validation without an enabled real-systemd lab or built-image runtime smoke stage. The [guest execution model](../../../tests/unit/test_phase19_guest_probe_execution.py) uses simulated manager/filesystem state and tracing; [review-remediation tests](../../../tests/unit/test_phase19_review_remediation.py) contain further modeled boundaries. These models remain useful for rare security/error combinations, but updating a simulator after each real mismatch supplies regression protection, not independent proof of the next unmodeled OS behavior.

Broader audit observations are relevant as **verification architecture findings**, not new B03 root causes. [API reliability tests](../../../tests/unit/test_api_reliability.py) substitute graph/memory modules and invoke functions directly; [retrieval regression tests](../../../tests/unit/test_retrieval_regression.py) use fake embeddings and injected reranking; [legacy graph composition](../../../graph/langgraph_flow.py) initializes dependencies at import. These support the audit's concern about missing real FastAPI/RAG/LangGraph wiring coverage. They do not establish that all FastAPI integration is absent: the [Phase 19 operator](../../../tests/integration/test_phase19_operator.py) and [execution bridge](../../../tests/integration/test_phase19_execution_bridge.py) do use `TestClient` with the governed composition.

The audit reported **1,215 Ruff findings**, but lint diagnostics are not automatically software defects, security failures or incident causes. They were not rerun or individually adjudicated here. Likewise, source pins serve different purposes: exact approved release/transfer identities are legitimate controls, while unnecessarily freezing mutable implementation bytes can make routine behavior-preserving maintenance expensive. Historical negative controls are valuable when they demonstrate a specific defect, though requiring full Git history has a maintenance cost.

Late real-environment validation was an architectural weakness in the verification strategy: inexpensive models were asked to supply environmental authority they could not provide. The response should be better allocation of evidence and early integration, not removal of necessary security checks or pursuit of a higher case count.

## 16. Operator-identified procedural mistakes

Susanta Hazra explicitly identified the following three workflow mistakes. Their operational observations are **OPERATOR-REPORTED**; the later wrapper/checkpoint workflow is independently corroborated by public implementation and P8. These are system/workflow lessons, not blame assigned to an individual.

| Mistake | Practical consequence | Assessment and improved approach |
|---|---|---|
| **1 — Unnecessary full network disconnection** | The first Hyper-V lab lost normal authenticated SSH/SCP, forcing lengthy VMConnect command entry, difficult paste operations and cumbersome evidence transfer/troubleshooting. | Extra isolation reduced some exposure, but full disconnection was disproportionate for this trusted, synthetic, credential-free fixture trial. The reusable lab retained its existing network and authenticated SSH while preserving relevant boundaries. Tailor isolation to risk; this is not permission to run untrusted workloads without appropriate isolation. |
| **2 — No initial clean baseline checkpoint** | Recovery and repeatable preparation became unnecessarily difficult in a stateful guest. | Prepare the environment, shut down cleanly and create a baseline before stateful/destructive integration. AI-Integration-Lab's Clean-Baseline enabled independent scenario resets. Export and verify evidence before restoring. |
| **3 — Excessive manual verification** | Repeated commands, screenshots and typing increased elapsed effort, sequencing/quoting risk and evidence friction. | The normal and recovery drivers enforce stage order, deadlines, stop conditions, capture/export and exit verification. Reserve manual input for decisions and necessary observations, not routine repetition. |

These changes improved the economics of integration without lowering acceptance requirements or introducing a new approval system.

## 17. Engineering, operational and governance lessons

### 17.1 Engineering

| Lesson | Observed practical consequence | Improved approach |
|---|---|---|
| Environment properties are contracts to verify | Task accounting, mask precedence, reload flags and implicit slices repeatedly invalidated model assumptions. | Small early tests on actual supported PID1/kernel interfaces; use models for logic/fault coverage afterward. |
| Model state transitions, not only snapshots | Authenticated recovery rejected changes it had legitimately caused. | Derive allowable observations from durable authenticated progress and independent filesystem/kernel proof. |
| Exercise complete operational entry points | Correct helpers did not prevent the Python dispatch exception. | Execute coherent CLI/dispatch paths, subprocess callbacks and exit behavior, including negative paths. |
| Time is part of fixture correctness | A modeled 125-second operator delay invalidated a bounded updater lifetime. | Match fixture lifetime to workflow; include realistic delay and explicit authenticated shutdown. |
| Evidence handling is part of failure recovery | A valid 120,335-byte transcript prevented recovery under a metadata limit. | Separate transcripts from control records, preserve complete bounded bytes and verify publication before removal. |
| Do not substitute volume for evidence | Large passing simulated suites did not predict manager behavior. | Optimize for behavioral contracts and missing interfaces, not numerical growth. |

### 17.2 Operations

The following operator-supplied workflow observations do not have a separately inspected command transcript for every episode. Their exact command/time attribution is **UNVERIFIED**; they are preserved as practical lessons, not invented additional incidents.

| Observation | Practical consequence reported | Improved approach |
|---|---|---|
| WSL shell, Windows PowerShell, guest Bash and Python have different execution/variable rules | Cross-shell command transfer and long manual entry made quoting/context mistakes harder to diagnose. | Identify the target interpreter explicitly; keep complex logic in reviewed files and use authenticated SCP instead of retyping. |
| Reserved shell variables can change behavior | Reusing zsh's `path` can alter command lookup and derail subsequent commands. The remediation prompt explicitly preserves this warning. | Use task-specific variable names; never repurpose shell/system variables for path iteration. |
| DHCP and guest reporting can obscure access | Changing addresses or incomplete Hyper-V guest-IP reporting complicated reconnecting despite a running VM. | Preserve stable trusted SSH host identity, verify the current address through appropriate local mechanisms and avoid weakening host-key checks. |
| VMConnect can become unresponsive | Console behavior could be mistaken for guest failure and prolong manual troubleshooting. | Use the retained authenticated management channel and independent status evidence; console responsiveness alone is not guest health. |
| Evidence must survive reset/removal | Failure transactions, checkpoints and subsequent trials would otherwise compete for the same guest state. | Export and hash-verify evidence before restoring/destroying a guest; preserve failed outcomes without success markers. |
| Small file transfer should not require unnecessary disks | Disconnected access encouraged consideration of additional virtual-disk transfer work. | Prefer an appropriately authorized authenticated transfer channel when available. Creation/use of an extra disk for every episode is not established here. |

### 17.3 Governance and acceptance

| Lesson | Observed consequence | Improved approach |
|---|---|---|
| Refuse ambiguous ownership/progress | Orphan archives, incomplete plans and foreign identities correctly prevented automatic cleanup. | Keep journal-before-removal, no overwrite/adoption, exact ownership and fail-closed resumption. Never manufacture a success marker. |
| Preserve original evidence and historical authority | Trial 3's chat authorization and older pending records have narrower provenance than later release acceptance. | Record provenance and supersession separately; closed trial scope never authorizes a successor. |
| Separate host artifacts from application image | Host-only corrections could otherwise trigger expensive unnecessary image rebuild/reapproval work. | Compare actual build inputs and accepted image correspondence; update only changed artifact/procedure identities prospectively. |
| Distinguish technical success, release success and operational authority | Local R1–R4 and CI can pass while production Azure networking remains unproven. | State each acceptance boundary explicitly; do not extend model inference, spending or deployment authority through a report. |
| Keep isolation proportionate and tests repeatable | Broad disconnection and missing baseline increased operator effort without equivalent value for this fixture. | Design access, containment, restoration and evidence custody together before the first stateful integration. |

## 18. Proposed preventive testing architecture

These are recommendations for future scoped engineering, not changes implemented by this postmortem or new gates for the accepted release.

| Layer | Primary responsibility | Appropriate use of substitutes and required limits |
|---|---|---|
| Pure unit tests | Business logic, invariants, validation, parsing, authorization and deterministic failure paths. | Fakes/mocks inject precise faults cheaply; they do not prove external command or kernel semantics. Retain meaningful security boundaries. |
| Component integration | Actual interfaces and interactions among application/operational components, including full Python entry points, HTTP routing, persistence and evidence publication. | Fake external provider/embedding endpoints can keep tests deterministic while real composition/serialization/dispatch executes. Avoid replacing the interaction under test. |
| Real system integration | Systemd, kernel, cgroups, namespaces, networking, unit precedence and lifecycle. | Use disposable, repeatable environments with actual PID1; capture versions and bounded evidence. Namespace tests and VM tests cover different interfaces. |
| Cloud acceptance | Cloud-specific identity, resources, connectivity, guest/platform behavior, actual deployment and rollback. | A small repeatable financially bounded trial follows local compatibility. Local success does not replace actual Azure proof; preserve closure reserve and deallocation evidence. |
| AI quality evaluation | Retrieval quality, grounding, semantic correctness and model response behavior. | Deterministic contract tests cover structure; representative real-model evidence and human quality assessment cover semantics. Passing deployment tests cannot establish answer quality. |

For every environment-sensitive dependency, first establish a **small real-environment compatibility test** before integrating a broad production procedure around its assumed behavior. For Python operational tools, require complete entry-point/dispatch coverage rather than only testing isolated predicates. For recovery, include deliberately interrupted transactions, independently observed lifecycle behavior and authenticated fresh-process resumption. For evidence, use realistic transcript sizes and persistence/publication failures before relying on the procedure.

Retain artifact identity pins for approved releases and transfers. Where mutable implementation source is frozen without a release-integrity purpose, consider behavioral/schema contract replacements after assessing the actual protection. Consolidate demonstrably overlapping matrices; do not remove a necessary security test merely because it is slow. Moving runbook Python to ordinary modules and improving application composition coverage are deferred design proposals, not edits to the accepted kit in this task.

## 19. Prioritized preventive action register

Effort estimates are engineering planning judgments, not approved schedules or spending. S = hours to one day; M = roughly 2–5 engineering days; L = a separately assessed work package. P0 denotes retention of essential safeguards or preparation before a future comparable trial; it does not reopen completed local/release acceptance.

| Ref. | Category / preventive action | Testing layer | Expected risk reduction | Effort | Priority | Status |
|---|---|---|---|---|---|---|
| CAP-01 | RETAIN the mandatory negative capability test and failed-result record; ADD decisive early product capability probes for future choices. | Real component/capability | Avoid integrating unsupported security assumptions. | S per candidate | P0 | IMPLEMENTED for Squid; RECOMMENDED as reusable practice |
| ENG-01–04, AZ-01 | RETAIN independent barrier, bounded contention, synchronous stop, kernel proof and effective inhibition checks. | Unit + real system | Prevent permission regrant, restoration races and false shutdown claims. | Existing; S maintenance | P0 | IMPLEMENTED |
| AZ-02 | RETAIN installed positive-control discovery and strict command-error/row validation. | Component + real command | Distinguish absence from failed enumeration. | Existing | P0 | IMPLEMENTED |
| OP-01/02 | RETAIN coherent dispatch and realistic-delay tests, explicit fixture shutdown. | Component + real system | Catch entry-point scoping and expired-fixture defects before operations. | Existing; S maintenance | P0 | IMPLEMENTED |
| DIAG-01 | RETAIN state-specific masked proof and ordinary loaded-unit strictness. | Unit + real system | Avoid both false incompatibility and unsafe reload bypass. | Existing | P0 | IMPLEMENTED |
| DIAG-02 | RETAIN separate transcript/control budgets, receipts and durable verified publication; ADD realistic output sizing to future tools. | Filesystem component + failure integration | Preserve evidence without ambiguous cleanup. | Existing; S per tool | P0 | IMPLEMENTED for B03; RECOMMENDED generally |
| REC-01/02, R4 | RETAIN journal-derived transitions, type-specific absence and authenticated fresh-process resumption. | Unit + real system recovery | Prevent unsafe repeated stops, foreign removal and false identity refusals. | Existing | P0 | IMPLEMENTED |
| Procedure mistakes 1–3 | RETAIN reusable network-accessible lab, clean checkpoint, bounded drivers and verified export before reset. | Real system / operations | Reduce manual effort and increase repeatability/evidence survival. | Existing; S maintenance | P0 | IMPLEMENTED locally |
| AZ-01, DIAG-01, REC-01/02 | MIGRATE TO REAL INTEGRATION a small authoritative systemd/kernel compatibility lane early in development; preserve fast fault models. | Real system | Detect new OS semantics without waiting for paid cloud trials. | M; runner design needs scoping | P1 | RECOMMENDED |
| Audit / section 15 | CONSOLIDATE overlapping simulator/HTTP/decoder cases only after coverage mapping; REMOVE only proven redundant or obsolete mutable-source assertions while RETAINING necessary security/release controls. | Unit + component | Lower cost and brittle coupling without losing behavior coverage. | M–L | P2 | DEFERRED to Testing Architecture Rationalization |
| Audit / runbook execution | REPLACE Markdown-extracted operational Python with ordinary versioned modules and thin documented invocations, preserving approved artifact binding. | Component + recovery | Improve review, tooling and entry-point testing. | M | P2 | DEFERRED to scoped architecture work |
| Audit / API–RAG–graph wiring | ADD focused real-composition HTTP and retrieval/graph interaction coverage using deterministic external substitutes. | Component integration | Catch wiring/serialization/lifecycle defects hidden by module substitution. | M | P1 | RECOMMENDED; implementation deferred |
| Audit / runtime diagnostics | ADD proportionate coverage/runtime reporting and a built-image smoke path; triage lint findings by impact instead of count. | CI + component | Reveal unexecuted high-value paths and import/runtime mismatch. | S–M after design | P2 | DEFERRED |
| REC-01/02 mechanism | Preserve uncertainty; investigate exact manager object/cache lifetime only if a new discrepancy requires it. | Focused source/real system | Avoid unnecessary forensics while preventing unsupported causal claims. | Unknown until triggered | P3 | REQUIRES FURTHER INVESTIGATION if materially needed |
| Fourth Azure trial boundary | RETAIN a separately authorized bounded actual-guest preflight, network/rollback evidence and verified financial closure; reuse accepted local recovery evidence. | Cloud acceptance | Detect platform-specific gaps and constrain operational cost. | Window-specific; estimate separately | P0 | RECOMMENDED execution remains unperformed/unauthorized by this report |
| AI quality scope | RETAIN separation of structural tests from retrieval/grounding/model-quality evaluation. | AI quality evaluation | Avoid treating deployment success as semantic acceptance. | Separate project scope | P2 | DEFERRED here |

The **Testing Architecture Rationalization work package remains deferred**. No action above was implemented, removed, migrated or assigned a new approval workflow by this documentation task.

## 20. Current acceptance boundaries and residual limitations

| Boundary | Current conclusion |
|---|---|
| Release identity and exact-commit CI | COMPLETE for `a95d88e`; thirteen artifacts match the accepted inventory. |
| Local normal integration | COMPLETE for the accepted source identities and local systemd environment. |
| Local R1–R4 authenticated recovery | COMPLETE within tested scenarios/deadlines, including one durable interruption and fresh-worker resumption. |
| Corrected actual Azure guest compatibility | UNVERIFIED; fourth controlled trial has not executed. Local generic kernel differs from Azure kernel. |
| Production network enforcement / scheduled rollback in Azure | NOT ESTABLISHED by these fixture trials or CI. |
| Fourth-trial financial/execution authority | Not granted; prior trial scopes are closed. No current costs, allocation state or authorization renewed here. |
| Provider inference | Not authorized by this report; no provider call occurred. |
| Operational Gate A | **BLOCKED**. |

Residual evidence limits are specific: AZ-01 lacks the actual cgroup/controller/job trace; runtime-mask precedence was reproduced locally rather than observed in that Azure trial; Trial 3 closure/archive custody remains operator-reported; no separately saved Trial 3 authorization file was confirmed; REC-01/02 exact manager collection timing remains uncertain. Lab environment/checkpoints/VM shutdown retain operator provenance. P8's accepted archive reconciliation is reused, not independently repeated; it does not contain a raw trace of every final proof observation. The 64-case narrow correction result has no independently located standalone log or exact historical source linkage. The audit collected rather than executed tests. Final exact-commit execution and counts were independently checked in CI.

These limits do not reopen completed release/local acceptance or introduce another operational gate. They define what remains unproven before a future separately authorized actual Azure trial. Historical pending reports, failed transactions, approvals and confidential evidence remain preserved. This postmortem changes no production code, tests, configuration, image, VM or cloud resource.

## 21. References and evidence classes

### 21.1 Public repository sources

Use the historical commits in section 13 for incident-time behavior; links below resolve the final release checkout. Corrected code must not be projected backward into the failures.

| Reference | Use |
|---|---|
| [Earlier three-attempt postmortem convention](Estudio_PolyMind_Phase17HL_L1_Three_Attempts_Postmortem_2026-10-16.md) | Evidence boundaries, preserved uncertainty and portable engineering lessons. Its inference incidents are separate from B03 deployment trials. |
| [Deployment architecture](../../evaluation/phase_19_deployment_architecture.md), [implementation plan](../../evaluation/phase_19_implementation_plan.md), [offline foundation](../../codex/reports/phase_19b_offline_implementation_and_verification.md) | Architectural context and historical readiness limits. |
| [WP3 readiness](../../codex/reports/phase_19b_wp3_readiness_review.md), [outbound assessment](../../codex/reports/phase_19b_wp3_outbound_network_security_assessment.md) | Earlier network, recovery, authorization and acceptance context. |
| [Squid capability result](../../codex/reports/phase_19b_wp3_guest_firewall_squid_implementation.md), [maintained alternative assessment](../../codex/reports/phase_19b_wp3_b03_alternative_feasibility_assessment.md) | CAP-01, preserved mandatory negative result and product capability limits. |
| [Consolidated remediation](../../codex/reports/phase_19b_b03_consolidated_remediation.md), [prompt](../../codex/prompts/phase_19b_b03_consolidated_remediation.md) | DIAG-01/02, model/real boundary, wrapper and image correspondence. |
| [Recovery identity correction](../../codex/reports/phase_19b_b03_recovery_identity_correction.md), [prompt](../../codex/prompts/phase_19b_b03_recovery_identity_correction.md) | REC-01, 435-test run, accepted artifact continuity and historical pending scope. |
| [Operations network guide](../../operations/phase_19_network_policy.md) | Current contract, rollback/shutdown proofs, recovery journal and subsequent implicit-slice correction. It is not authorization to execute its examples. |
| [Containment](../../../deployment/phase19/network_containment.py), [rollback](../../../deployment/phase19/network_rollback.py), [policy](../../../deployment/phase19/network_policy.py) | Production invariants and unchanged caller ordering. |
| [Guest probe](../../../tests/phase19_shutdown_guest_probe.py), [normal wrapper](../../../tests/phase19_shutdown_trial.py), [recovery driver](../../../tests/phase19_shutdown_recovery_trial.py) | Actual entry points, source authentication, lifetime, bounded automation and recovery invocation. |
| [Containment unit tests](../../../tests/unit/test_phase19_containment.py), [review-remediation tests](../../../tests/unit/test_phase19_review_remediation.py), [guest execution tests](../../../tests/unit/test_phase19_guest_probe_execution.py) | Negative controls, dispatch/model coverage and fault cases. |
| [Policy integration](../../../tests/integration/test_phase19_network_policy_integration.py), [rollback integration](../../../tests/integration/test_phase19_network_rollback.py), [Squid tests](../../../tests/integration/test_phase19_squid_capabilities.py) | Real fixture opt-in boundaries and default skips. |
| [CI workflow](../../../.github/workflows/ci.yml), [final exact-commit run](https://github.com/Susanta2025-lab/estudio-polymind-llm-orchestration/actions/runs/49913894611) | Configured checks and directly inspected executed evidence. |

Upstream systemd/kernel references are linked beside the claims they support. They establish interface semantics, not an exhaustive audit of Ubuntu downstream patches or Azure kernel behavior. No public raw operational log or confidential archive is embedded.

### 21.2 Private evidence index — names/classes only

These records were located within existing private review custody. Names identify provenance, not public downloadable links. Private filesystem locations, infrastructure identifiers, protected bindings, configurations and raw logs are intentionally omitted.

| ID | Record / evidence class | How used and limits |
|---|---|---|
| P1 | `b03_rollback_concurrency_correction_v1.md` | Historical independent barrier/concurrency investigation and isolated verification; not Azure PID1 acceptance. |
| P2 | `b03_rollback_lifecycle_correction_v1.md` | Lock, sandbox, stop synchronization and incomplete shutdown-proof findings. |
| P3 | `b03_systemd255_shutdown_proof_correction_v1.md` | Operator Trial 1 facts, exact-package isolated-root precedence reproduction, upstream source findings and initial refusal to implement an unsafe fallback. |
| P4 | `b03_systemd255_lifecycle_shutdown_correction_v2.md` | Subsequent inhibition/kernel/lifecycle correction with explicit pending guest boundary. |
| P5 | `b03_independent_review_remediation_v3.md`; `b03_final_ci_correction_integrity_v1.md` | Namespace/bootstrap/admission/fixture-ownership review findings; historical CI reference correction, five unchanged production controls. |
| P6 | `b03_guest_preflight_correction_integrity_v1.json`; `operator_b03_guest_preflight_correction_approval_v1.md` | Exact Trial 2 mechanism, old/new probe identities, expected-failing control and narrow later approval. Original pending metadata retained. |
| P7 | `b03_guest_preflight_correction_ci_acceptance_v1.md` | `525ec11` release correspondence and operator-supplied exact-commit CI checkpoint. |
| P8 | `b03_consolidated_local_acceptance_and_fourth_trial_preparation_v1.md` | Verified digest in section 3; accepted normal/R1–R4 archive/manifest/journal reconciliation and thirteen-file inventory. Earlier unpublished/release-pending statements are historical to this record. |
| P9 | Antigravity `audit_plan.md` and `audit_report.md`, 16 December | Located final historical audit; collection-only and source architecture analysis. Its conclusions were independently reconciled, not implemented. |
| P10 | Operator terminal/screenshot/chat attestations supplied for this retrospective | Azure timelines/closure, local procedural mistakes, lab/checkpoint/shutdown observations, narrow focused-test result and release timing. Preserve operator provenance where originals were not inspected. |

P8 binds accepted normal/R1–R4 bundles and retains the identities of the first failed local trial and both failed recoveries. It records full archive/manifest/journal checks and in-memory bounded inspection without archived-code execution. The original guest Trial 3 recovery archive is not claimed to have been independently inspected. No confidential evidence was copied into Git, and no missing log, exact investigation date or manager trace was fabricated.

**Consolidated B03 deployment failure postmortem complete — engineering lessons and preventive actions preserved.**
