# CODEX MASTER PROMPT — PHASE 19B

**Project:** Estudio PolyMind
**Repository:** `estudio-polymind-llm-orchestration`
**Work Package:** WP3
**Task:** Focused Offline Assessment of Destination-Specific Outbound HTTPS Restrictions
**Mode:** Assessment and documentation only

## 1. Objective

Identify the simplest secure, reliable and cost-effective solution for enforcing destination-specific outbound HTTPS restrictions on the existing Azure VM and its Docker containers.

Resolve the outstanding network security design question before finalizing A1/A2 authorization.

This is a narrowly scoped assessment, not a new implementation stage or infrastructure redesign.

## 2. Established baseline

- Expected master HEAD: `fa2094ff0869bf0a82f49bb43206dd0939a0cde6`
- GitHub CI: `47287890017` — SUCCESS.
- WP2: COMPLETE.
- WP3 readiness review: COMPLETE.
- WP3 deployment: PREPARED — AUTHORIZATION REQUIRED.
- Operational Gate A: BLOCKED.
- Phase 19C: NOT_STARTED.

The operator completed a read-only Azure network inspection on 4 December 2026, between 07:57:00 and 07:57:21 UTC.

Observed configuration:

| Component | Current observed state |
|---|---|
| Subscription | ECI-Development |
| Resource group | rg-epolymind |
| VM | vm-epolymind-dev |
| VM state | Deallocated |
| VNet | 10.50.0.0/24 |
| VM subnet | 10.50.0.32/27 |
| VM private IP | 10.50.0.36 |
| VM public IP | None |
| Default outbound access | Disabled |
| NAT Gateway | Standard, Succeeded |
| NSG | Subnet-associated |
| NIC-level NSG | None |
| IP forwarding | Disabled |
| Custom route table | None |
| Custom DNS | None |
| AKS peering | Connected in both directions |
| AKS state | Stopped |

Current custom NSG rules:

| Rule | Direction | Priority | Action |
|---|---|---:|---|
| DenyAllInbound | Inbound | 4096 | Deny all |
| DenyAKSOutbound | Outbound | 100 | Deny 10.224.0.0/12 |
| AllowOutboundHTTPS | Outbound | 200 | Allow Internet TCP 443 |
| DenyAllOutbound | Outbound | 4096 | Deny remaining traffic |

The broad Internet TCP 443 allowance is the outstanding concern. Guest firewall and Docker-level enforcement have not been verified.

## 3. Focused source investigation

Inspect only directly relevant repository sources, including:

- `docs/codex/reports/phase_19b_wp3_readiness_review.md`
- `docs/codex/reports/phase_19b_strategic_simplification.md`
- `docs/codex/reports/phase_19b_post_vm_creation_verification.md`
- `docs/operations/phase_19_vm.md`
- `docker-compose.phase19.yml`
- Relevant authentication, provider, readiness and deployment components.

Consult current official Microsoft Azure, Docker, Ubuntu and Tailscale documentation where necessary. Record source URLs and distinguish documented capabilities from assumptions.

## 4. Required assessment

### A. Minimum outbound connectivity

Identify the actual required outbound destinations and protocols for:

- Tailscale management and private SSH connectivity.
- Microsoft Entra discovery, JWKS and other applicable authentication operations.
- The existing approved Azure Foundry endpoint.
- DNS, time synchronization and essential Azure platform services.

Distinguish Ubuntu host requirements from Docker container requirements, and browser-side authentication traffic from VM-originated traffic.

Distinguish essential runtime connectivity from optional maintenance, package downloads, image pulls and telemetry.

Do not assume that TCP 443 alone satisfies every required dependency.

### B. Compare three approaches

Evaluate:

1. Azure NSG-based destination restrictions, including applicable service tags.
2. Ubuntu host firewall and Docker-aware filtering using existing nftables/iptables capabilities.
3. FQDN-aware outbound filtering through a firewall or proxy.

Compare each approach against:

- Destination enforcement accuracy.
- Dynamic DNS and changing destination IP addresses.
- Host and container coverage.
- HTTPS hostname enforcement and limitations of IP-based filtering.
- Shared destination IPs, DNS bypass and IPv6 considerations.
- Tailscale, Entra and Foundry compatibility.
- Persistence across Docker and VM restarts.
- Implementation complexity and maintenance burden.
- Incremental and recurring costs.
- Risk of losing private SSH access.

Do not describe IP allowlisting as equivalent to genuine hostname enforcement.

Prefer existing infrastructure and zero additional recurring service costs, provided the required security policy can actually be enforced.

### C. Recommend one practical solution

Recommend one primary approach, with an alternative only if the primary approach cannot satisfy the required policy.

Explain whether the recommendation requires:

- Azure network changes.
- Ubuntu firewall changes.
- Docker configuration changes.
- Application configuration changes.
- Additional software or infrastructure.

If no existing mechanism can reliably satisfy the required destination restrictions, state that explicitly rather than weakening the security requirement.

Avoid unnecessary architecture expansion.

## 5. Implementation and verification outline

Provide a concise, dependency-ordered operational outline covering:

1. Read-only inspection immediately after authorized VM activation.
2. Identification of existing firewall backend, rules and Docker forwarding behavior.
3. Minimum required correction if existing enforcement is insufficient.
4. Safe application sequence preserving Tailscale/SSH access.
5. Verification of approved destination connectivity and unauthorized destination denial, covering both host and relevant containers.
6. Persistence verification.
7. Rollback and emergency recovery through an independently available management path.

Include proposed inspection and verification commands where the existing evidence supports them.

Do not invent final firewall rules that depend on unobserved guest interfaces, routing, firewall state or dynamic destination addresses.

No provider inference, model-list request or provider readiness probe may be used for network validation.

## 6. Strict constraints

- Offline assessment only.
- Keep the VM deallocated.
- No Azure queries, resource modifications, SSH connections or VM activation.
- No actual firewall, NSG, Docker or routing changes.
- No credential access or private workspace inspection.
- No application, test or operational procedure modifications.
- No new implementation stage, deployment framework or unnecessary scripts.
- No repeated WP1/WP2 verification or regression campaigns.
- No Git staging, commit or push.

Preserve private ingress, AKS isolation, existing credential custody and disabled execution requirements.

## 7. Deliverables

Preserve this prompt at:

`docs/codex/prompts/phase_19b_wp3_outbound_network_security_assessment.md`

Create a concise assessment report at:

`docs/codex/reports/phase_19b_wp3_outbound_network_security_assessment.md`

Target approximately 200–300 lines. Include:

- Minimum required outbound connectivity matrix.
- Three-option comparison.
- Recommended solution and justification.
- Implementation and rollback outline.
- Proposed verification commands and acceptance criteria.
- Estimated implementation effort and incremental cost.
- Exact additional A2 authorization requirements.

Perform documentation consistency, source-reference and whitespace checks, including `git diff --check`.

Return the exact Git working-tree status.

## 8. Acceptance contract

Conclude with one of the following verdicts:

- EXISTING INFRASTRUCTURE SUFFICIENT — VERIFICATION REQUIRED
- EXISTING INFRASTRUCTURE SUFFICIENT — SCOPED CORRECTION REQUIRED
- ADDITIONAL NETWORK SECURITY MECHANISM REQUIRED

Clearly identify the immediate next action.

The assessment must establish the recommended security design without claiming that actual destination enforcement has been verified.

WP3 remains pending separate A1/A2 authorization. Operational Gate A remains BLOCKED, and Phase 19C remains NOT_STARTED.
