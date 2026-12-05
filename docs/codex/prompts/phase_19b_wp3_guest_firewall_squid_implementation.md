# CODEX MASTER PROMPT — PHASE 19B

**Project:** Estudio PolyMind
**Repository:** `estudio-polymind-llm-orchestration`
**Work Package:** WP3
**Gate:** B03 — Network Security and Destination Enforcement
**Task:** Actual Guest Firewall Inspection and Offline Squid Integration
**Mode:** Controlled inspection followed by offline implementation

## 1. Objective

Inspect the actual Azure Ubuntu guest firewall and Docker network enforcement, then prepare the minimum necessary offline implementation of destination-specific HTTPS filtering using Squid and the existing Linux firewall backend.

Preserve the accepted hostname-specific security requirement.

This task belongs entirely to WP3/B03. Do not introduce another work package or redesign the infrastructure.

## 2. Established baseline

- Expected master HEAD: `6c7e05624ac63820cbda71f512111c50455fb95c`
- GitHub CI run `47424133997`: SUCCESS.
- WP1 and WP2: COMPLETE.
- WP3 readiness and outbound network assessments: COMPLETE.
- Actual B03 destination enforcement: UNRESOLVED.
- Operational Gate A: BLOCKED.
- Phase 19C: NOT_STARTED.
- Azure VM last verified deallocated.

Review the directly relevant sources:

- `docs/codex/reports/phase_19b_wp3_readiness_review.md`
- `docs/codex/reports/phase_19b_wp3_outbound_network_security_assessment.md`
- `docs/codex/reports/phase_19b_strategic_simplification.md`
- `docs/operations/phase_19_vm.md`
- `docker-compose.phase19.yml`

Reuse the current session's established context and accepted evidence.

## 3. Implementation direction

Primary candidate:

**Existing Azure NSG + Ubuntu guest firewall + Docker-aware enforcement + Squid TLS hostname filtering.**

Use Squid peek/splice without payload decryption or client trust-store modification, subject to demonstrated compatibility and enforcement capability.

Review relevant implementation patterns from:

- https://github.com/github/gh-aw-firewall
- https://github.com/gl0bal01/devbox
- https://github.com/anthropics/claude-code

Reuse applicable security principles rather than importing another project's complete framework.

Do not substitute IP-only filtering or weaken the accepted hostname requirement without explicit operator approval.

## 4. Stage 1 — Authorized actual guest inspection

### Authorization boundary

Before attempting Azure or SSH operations:

- Prepare the exact read-only inspection scope.
- Request explicit bounded A1/A2 authorization.
- Propose a maximum 90-minute activation window, including safe deallocation reserve.
- Wait for operator confirmation of VM activation and approved access.

Do not activate the VM independently.

Use the existing independently verified private Tailscale/SSH access mechanism. Preserve interactive authentication, host-key verification and credential custody.

If Codex cannot access the VM through the existing authorized connection, provide one consolidated read-only inspection block for operator execution and analyze its returned evidence.

### Inspection scope

Inspect only:

- Ubuntu version and available firewall tools.
- UFW status.
- iptables and ip6tables rules.
- nftables rules, hooks and priorities.
- Docker firewall backend, bridges, forwarding and NAT.
- Tailscale interfaces, routing and firewall chains.
- IPv4/IPv6 paths.
- DNS resolution and time synchronization.
- Azure platform and recovery connectivity requirements.
- Existing Squid installation, if any.
- Available memory, CPU and disk capacity.
- Independent emergency recovery access.

Determine whether adequate hostname-aware enforcement already exists.

Do not inspect credentials, environment secrets, private application data or historical authority databases.

Do not install packages, change firewall rules, restart services or modify the VM.

### Stage 1 completion

Return sanitized findings and the minimum necessary implementation scope.

Request operator-managed deallocation and obtain confirmation of `PowerState/deallocated` before beginning offline implementation.

Do not keep the VM running while developing or reviewing the solution.

## 5. Stage 2 — Offline implementation

After confirmed deallocation, prepare a minimal repository implementation based on the actual guest findings.

If adequate existing enforcement is established, do not introduce redundant software.

Otherwise, implement only the necessary:

- Squid configuration.
- Host and Docker-aware firewall policy.
- Approved destination and workload separation.
- Protected filter identity and bypass prevention.
- DNS/platform/Tailscale exceptions.
- Persistent startup ordering.
- Fail-closed behavior.
- Scoped installation and rollback procedures.

Prefer small declarative configuration files and existing repository conventions. Introduce a helper script only when justified by safety, reproducibility or meaningful reduction of operator effort.

### Mandatory security properties

- Host management access remains private.
- API and UI outbound policies remain distinct.
- Foundry access is restricted to the approved API workload.
- Unauthorized direct HTTPS bypass is blocked.
- Unapproved, missing or unverifiable TLS hostnames are rejected.
- Approved hostname-to-destination binding is validated.
- Unsupported ECH traffic fails closed where the destination cannot be verified.
- IPv6, alternative DNS and QUIC bypass paths are addressed.
- Docker and Tailscale-managed rules are preserved.
- Filter failure does not restore unrestricted application egress.
- Independent management and recovery paths remain available.

Explicitly document Squid's SNI filtering limitations, including encrypted HTTP authority and domain fronting.

If the proposed Squid configuration cannot satisfy these properties, stop and report the concrete compatibility or security blocker. Do not silently relax the requirements.

## 6. Offline verification

Use isolated synthetic fixtures or disposable local test environments where available.

Verify:

- Configuration syntax and compatibility.
- Approved and denied hostname behavior.
- Shared-IP and mismatched-destination rejection.
- Host and Docker policy separation.
- Direct connection bypass prevention.
- Filter outage behavior.
- Persistence configuration.
- Scoped rollback behavior.

Do not modify the local WSL host firewall or its active Docker networking.

Use focused regression tests only. Do not repeat completed WP1/WP2 verification or run unnecessary broad regression campaigns.

Distinguish actual executed tests from proposed Azure operational acceptance tests.

## 7. Strict constraints

- No remote firewall implementation during this task.
- No Squid installation on Azure.
- No Azure NSG, NAT, routing or resource modifications.
- No unauthorized VM activation or service restart.
- No public IP or public application exposure.
- No application/provider architecture changes.
- No production credential installation.
- No production authority initialization.
- No provider inference, model-list requests or provider readiness probes.
- No Git staging, commit or push.
- No weakening of existing security or financial guardrails.

Actual Azure installation and operational validation require subsequent explicit authorization.

## 8. Deliverables

Preserve this prompt at:

`docs/codex/prompts/phase_19b_wp3_guest_firewall_squid_implementation.md`

Create the implementation report at:

`docs/codex/reports/phase_19b_wp3_guest_firewall_squid_implementation.md`

Include:

- Actual sanitized guest inspection findings.
- Existing firewall/backend assessment.
- Minimum required implementation and justification.
- Exact changed-file inventory.
- Offline verification results.
- Proposed Azure installation sequence.
- Operational acceptance and rollback commands.
- Estimated remaining VM uptime.
- Required implementation authorization scope.

Perform self-review, separate pre-commit security review and `git diff --check`.

Return exact Git working-tree status.

## 9. Acceptance contract

Report one evidence-supported outcome:

- EXISTING ENFORCEMENT SUFFICIENT — NO NEW IMPLEMENTATION REQUIRED
- OFFLINE IMPLEMENTATION COMPLETE — AZURE VALIDATION REQUIRED
- BLOCKED — SPECIFIC SECURITY OR COMPATIBILITY ISSUE

Do not mark B03 as PASS solely from offline implementation or synthetic testing.

B03 closes only after actual authorized Azure enforcement, connectivity, persistence and recovery validation.

Preserve:

- Phase 19A: COMPLETE.
- Phase 19B: ACTIVE.
- WP2: COMPLETE.
- WP3: ACTIVE only once its operational work is authorized.
- Operational Gate A: BLOCKED.
- Phase 19C: NOT_STARTED.

Begin with repository baseline verification and preparation of the bounded Stage 1 inspection authorization. Do not access or activate the VM until explicitly authorized.

## Stage 2 operator continuation — 5 December 2026

The completed Stage 1 guest inspection evidence is now supplied below. Incorporate it into the existing report and proceed with Stage 2 offline implementation.

**Operational closure:**

- VM activation: 2026-12-05T01:14:11Z.
- Root probe: SUCCESS at 2026-12-05T01:49:14Z.
- All nine inspection batches: queries_complete.
- Verified PowerState/deallocated: 2026-12-05T02:08:52Z.
- Total activation duration: 54 minutes 41 seconds.
- Exact Run Command extension provisioning metadata: not supplied.

**Actual guest findings:**

- Ubuntu 24.04.5 LTS, kernel 7.0.0-1020-azure.
- iptables 1.8.10, using nf_tables.
- nftables 1.0.9.
- Docker CE 29.10.0, explicitly reporting firewall driver iptables.
- UFW installed but inactive.
- Squid and squid-openssl not installed.
- IPv4 INPUT/OUTPUT ACCEPT, FORWARD DROP.
- IPv6 INPUT/OUTPUT/FORWARD ACCEPT.
- IPv4 and IPv6 DOCKER-USER chains exist and are empty.
- Legacy iptables/ip6tables rule listings are empty.
- Seven iptables-nft-managed tables; no independent native PolyMind policy.
- Existing Azure platform, Docker and Tailscale rules are present.
- IPv4 forwarding enabled; IPv6 forwarding disabled.
- IPv6 protocol enabled, but no external IPv6 default route observed.
- eth0: 10.50.0.36/27; gateway: 10.50.0.33.
- Tailscale: operational, interface tailscale0, routing table 52.
- Azure DNS: 168.63.129.16.
- systemd-resolved active.
- Chrony synchronized through PHC0 hardware clock.
- Docker userland proxy enabled.
- Default docker0 network: 172.17.0.0/16.
- No PolyMind project networks or running containers.
- nftables service inactive and disabled.
- netfilter-persistent inactive.
- PolyMind service inactive.
- Existing proxy system account UID/GID 13.
- Available RAM: 7305 MiB.
- CPU: 2 vCPUs.
- Available OS disk: 54 GiB.
- Available data disk: 60 GiB.
- Private SSH and Azure Action Run Command were both functionally verified.

Accept these as operator-supplied findings. Do not invent missing raw evidence.

The Stage 1 closure and Stage 2 deallocation prerequisites are satisfied.

Continue the Squid feasibility investigation, specifically addressing actual SNI detection, ECH rejection, original-destination binding and workload-specific enforcement.

Determine the applicable Ubuntu 24.04 squid-openssl package capabilities rather than relying exclusively on generic upstream Squid source.

Prioritize existing supported configuration mechanisms. Do not introduce a custom TLS intermediary, patch Squid source code or weaken the accepted security requirements without separate approval.

If a mandatory security property cannot be demonstrated with the supported implementation, return an evidence-supported BLOCKED verdict and identify the smallest viable alternative.

Do not generate another preparation-only report merely requesting evidence already supplied.

Keep the VM deallocated. All existing offline-only, security, financial and Git restrictions remain binding.

Proceed with the existing Stage 2 master prompt.
