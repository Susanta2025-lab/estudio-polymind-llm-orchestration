# CODEX MASTER PROMPT — PHASE 19B

**Project:** Estudio PolyMind
**Repository:** `estudio-polymind-llm-orchestration`
**Work Package:** WP3 — Azure Deployment and Production Authority Initialization
**Stage:** Readiness Review
**Task:** Source-Grounded Deployment Readiness Assessment
**Mode:** Offline assessment and documentation only

## 1. Objective

Perform a comprehensive but proportionate WP3 readiness review against the accepted simplified Phase 19B roadmap.

Establish whether the existing engineering foundations, Azure infrastructure, protected WP2 package and operational procedures are sufficient for a secure private deployment.

Identify only genuine remaining blockers and produce the shortest practical dependency-ordered deployment sequence.

Do not repeat completed WP1/WP2 activities or introduce unnecessary procedural complexity.

## 2. Established baseline

- Expected master HEAD: `270ef34ee4b2f0b0df1fee6eea5b4f9b800e7b14`
- GitHub CI run: `47227689364` — SUCCESS.
- Phase 19A: COMPLETE.
- Phase 19B: ACTIVE.
- WP1: COMPLETE.
- WP2: COMPLETE.
- WP3: PREPARED — AUTHORIZATION REQUIRED.
- Operational Gate A: BLOCKED.
- Phase 19C: NOT_STARTED.

Actual WP2 execution concluded successfully with:

`PREPARED_REQUIRES_AUTHORIZED_WP3`

All six acceptance checkpoints and disabled runtime readback passed. No production authorities were initialized, and no deployment or paid inference was authorized.

## 3. Mandatory repository investigation

Review the relevant implementation, operational guides, architecture, tests and reports, particularly:

- `README.md`
- `docs/evaluation/phase_19_deployment_architecture.md`
- `docs/evaluation/phase_19_implementation_plan.md`
- `docs/codex/reports/phase_19b_strategic_simplification.md`
- `docs/codex/reports/phase_19b_wp2_actual_execution_closure.md`
- `docs/codex/reports/phase_19b_wp2_post_commit_ci_correction.md`
- `docs/codex/reports/phase_19b_comprehensive_live_validation_readiness_and_gap_assessment.md`
- `docs/operations/phase_19_protected_configuration_preparation.md`
- `docs/operations/phase_19_secure_credential_transfer.md`
- `docker-compose.phase19.yml`
- `deployment/phase19/`
- `maintenance/phase19/`

Identify any additional directly relevant repository sources.

Use the accepted simplified roadmap as the controlling operational direction, while retaining all mandatory production security and governance requirements.

## 4. Readiness assessment

### 4.1. Azure infrastructure and financial readiness

Assess the existing recorded infrastructure:

- Private Azure VM `vm-epolymind-dev`, Spain Central.
- Standard_D2s_v4, 2 vCPU and 8 GiB RAM.
- Private VNet, subnet, NSG, NAT Gateway and Tailscale/SSH access.
- No public VM IP or public application exposure.
- Existing AKS isolation.
- OS and persistent data disks.
- Recorded infrastructure costs and residual expenditure.

Identify the minimum current Azure observations required at authorized activation.

Prepare a proposed bounded activation window, infrastructure expenditure ceiling, shutdown cutoff and emergency deallocation procedure.

Distinguish historical observations from current verified resource state.

### 4.2. Network, access and TLS readiness

Assess:

- Private SSH/Tailscale connectivity and trusted host verification.
- HTTPS origin `https://polymind.test:9443`.
- Microsoft Entra authentication configuration.
- Certificate, hostname, CA and CRL requirements.
- Private ingress and destination-specific outbound restrictions.
- The previously identified broad HTTPS egress gap.

Account for the scheduled CRL refresh deadline of 6 December 2026, 19:48:10 UTC.

Determine whether any concrete network or security correction is required before deployment.

### 4.3. Accepted WP2 package consumption

Review how WP3 will consume the existing accepted:

- Financial package and Decision L.
- Runtime configuration and disabled manifest.
- Owner-bound source approval and execution plan.
- Public execution trust and revocation inventory.
- Provider, Streamlit and TLS transfer artifacts and descriptors.
- Pinned Compose inputs.
- Integrated closure evidence.

Verify the expected producer-to-consumer contracts from repository code.

Distinguish package acceptance from installed destination verification.

Do not rerun WP2 or change its historical reviewed baseline. Assess any commit-related compatibility requirements without invalidating the accepted package.

### 4.4. Deployment artifact and storage readiness

Assess readiness of:

- Existing reviewed application image.
- Pinned Redis and Chroma images.
- Offline embedding and reranking model artifacts.
- Five-service Docker Compose deployment.
- Persistent disk identity, filesystem, mount and ownership.
- Protected configuration and credential installation.
- Container UID/GID access and read-only mounts.
- Existing backup and recovery utilities.

Verify the relationship between the reviewed application image and the current repository revision. Determine whether an image rebuild is genuinely required.

Do not introduce Kubernetes, AKS, managed Redis, managed Chroma or additional infrastructure unless an existing requirement makes it unavoidable.

### 4.5. Production authority initialization

Review the exact lifecycle requirements for the seven production authorities.

Determine:

- Conditions for safe initialization versus reopening.
- Historical identity, restriction, consumption and governance continuity.
- Durable state and single-writer requirements.
- Partial-state rejection and recovery rules.
- Required pre-initialization and post-initialization verification.

Do not propose resetting, cloning or silently migrating historical databases.

### 4.6. Disabled deployment and WP4 handoff

Establish the minimum WP3 deployment outcome required before WP4 validation:

- Execution permissions disabled.
- Session approvals empty.
- Chat authorization absent.
- No provider inference or readiness probes that dispatch external requests.
- Correct installed configuration and credentials.
- Persistent data services and production authority lifecycle established.
- Private runtime ready for separately controlled WP4 validation.

Preserve the distinction between deployment readiness, deployed security validation and paid-execution authorization.

## 5. Financial and authorization boundaries

Preserve the accepted WP2 financial position:

| Component | EUR |
|---|---:|
| Aggregate authority | 5.000 |
| Historical reserve | 0.140 |
| December exposure allowance | 0.100 |
| Model allocation | 0.500 |
| Tax contingency | 0.115 |
| Network contingency | 0.100 |
| Total accounted allocation | 0.955 |
| Remaining authority | 4.045 |

These are prospective budgeting bounds, not invoiced expenditure or permission to spend.

Infrastructure spending requires separate A1 authorization. Access/network operations require A2 authorization.

A3, A4 and A5 remain separate conditional paid-execution decisions for WP5.

Review Decision L validity and change conditions against the proposed deployment window. Do not refresh or extend them automatically.

## 6. Required readiness deliverables

Produce:

1. **Readiness matrix:** Classify every WP3 requirement as READY, OPERATOR_VERIFICATION_REQUIRED, ENGINEERING_GAP, BLOCKED or DEFERRED, with supporting repository evidence.
2. **Gate mapping:** Reconcile B01–B04 and C01–C04 with the proposed deployment sequence.
3. **Gap assessment:** Identify genuine blockers, their consequences and the minimum necessary correction.
4. **Deployment sequence:** Provide a consolidated, dependency-ordered operator runbook with proposed commands, expected sanitized outputs, acceptance points and stop conditions.
5. **Authorization packet:** Specify the exact scope requiring A1/A2 acceptance before activation.
6. **Session planning:** Estimate operator effort, manual command launches, infrastructure cost and shutdown reserve.
7. **Recovery plan:** Establish safe interruption, preservation, backup and deallocation procedures.
8. **WP4 handoff:** Define the exact WP3 acceptance criteria and remaining WP4 dependencies.

Preserve the accepted strategy of one bounded Azure session covering WP3–WP6 where practical, with a conditional paid-execution checkpoint. Deallocate safely if the remaining authorized work cannot fit within the window.

Avoid unnecessary new stages, registers, scripts, approval frameworks and repeated diagnostics.

## 7. Strict constraints

- Readiness review and documentation only.
- No Azure queries, login, resource modification or VM startup.
- No actual SSH/Tailscale connection to the VM.
- No credential access, decryption or private workspace inspection.
- No production authority initialization.
- No inference, provider probes or paid requests.
- No application, test, configuration or operational procedure modifications.
- No broad regression reruns; reuse successful CI evidence.
- No Git staging, commit or push.
- No invented operational evidence or retrospective gate acceptance.

If an engineering gap is identified, document the minimum correction for subsequent authorization rather than implementing it now.

## 8. Documentation and verification

Preserve this prompt at:

`docs/codex/prompts/phase_19b_wp3_readiness_review.md`

Create the readiness report at:

`docs/codex/reports/phase_19b_wp3_readiness_review.md`

Perform documentation consistency, source-reference, security-content and whitespace checks, including `git diff --check`.

Return the exact changed-file inventory and Git working-tree status.

## 9. Final acceptance contract

Provide an evidence-based WP3 readiness verdict:

- READY FOR AUTHORIZED DEPLOYMENT
- READY WITH EXPLICIT PRECONDITIONS
- BLOCKED — CORRECTION REQUIRED

Clearly identify the immediate next action and whether further engineering is actually necessary.

Preserve Phase 19B as ACTIVE, WP2 as COMPLETE, Operational Gate A as BLOCKED and Phase 19C as NOT_STARTED.

The readiness report must not itself grant deployment, infrastructure spending or paid-inference authorization.
