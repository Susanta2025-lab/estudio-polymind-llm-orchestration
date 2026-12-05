# CODEX MASTER PROMPT — PHASE 19B

**Project:** Estudio PolyMind
**Repository:** `estudio-polymind-llm-orchestration`
**Work Package:** WP3
**Gate:** B03 — Network Security and Destination Enforcement
**Stage:** 2 — Alternative Feasibility Assessment
**Task:** Evaluate Maintained TLS Pass-Through Enforcement Alternatives
**Mode:** Bounded offline assessment only
**Azure VM:** DEALLOCATED
**Priority:** Definitive engineering decision, not implementation

## 1. Objective

Conduct and fully conclude a narrowly scoped feasibility assessment of maintained open-source alternatives to the rejected Squid peek/splice implementation.

Determine whether an existing supported mechanism can satisfy our mandatory hostname-aware outbound security requirements without:

- TLS payload decryption.
- Interception certificate authorities.
- Client trust-store modifications.
- Custom TLS intermediary development.
- Additional Azure infrastructure.

This is an assessment task, not a production implementation task.

A defensible negative conclusion is an acceptable completed outcome. Do not force a positive recommendation when the available evidence does not support one.

## 2. Established baseline

- Branch: `master`.
- Latest expected commit message: `test: establish Phase 19B B03 Squid capability limitations`.
- GitHub CI run: `47473952116`.
- CI outcome: SUCCESS.
- CI elapsed time: 11 minutes 5 seconds.
- Phase 19A: COMPLETE.
- Phase 19B: ACTIVE.
- WP1/WP2: COMPLETE.
- WP3: ACTIVE.
- Stage 1 guest inspection: COMPLETE.
- Squid feasibility investigation: COMPLETE.
- Squid peek/splice candidate: BLOCKED.
- B03 operational enforcement: UNRESOLVED.
- Operational Gate A: BLOCKED.
- Phase 19C: NOT_STARTED.
- Azure VM: operator-confirmed DEALLOCATED.

Verify the actual local Git HEAD and working-tree status. Reuse the supplied CI result.

Review:

- `docs/codex/prompts/phase_19b_wp3_guest_firewall_squid_implementation.md`
- `docs/codex/reports/phase_19b_wp3_guest_firewall_squid_implementation.md`
- `docs/codex/reports/phase_19b_wp3_outbound_network_security_assessment.md`
- `docs/codex/reports/phase_19b_wp3_readiness_review.md`
- `tests/integration/test_phase19_squid_capabilities.py`
- `docker-compose.phase19.yml`
- `security/identity.py`

Do not repeat the guest inspection or the completed Squid experiments.

## 3. Established reason for rejecting Squid

The applicable Ubuntu Noble package:

`squid-openssl 6.14-0ubuntu0.24.04.5`

was experimentally assessed using its unchanged packaged binary.

Actual results:

- 14 synthetic wire-level probes.
- Nine isolated contract tests passed.
- One mandatory security test failed.
- Four default tests passed; six opt-in tests skipped.

The tested Squid configuration forwarded an opaque ECH ClientHello containing extension `0xfe0d`, despite strict visible SNI, original-destination and synthetic workload checks.

Consequently, the mandatory fail-closed rejection of unverifiable ECH was not satisfied.

Preserve this established result.

Do not reopen Squid peek/splice feasibility unless a materially different supported capability is identified through concrete version-specific evidence.

TLS termination and decryption remain unauthorized.

## 4. Assessment scope and completion boundary

Evaluate a maximum of three credible maintained open-source candidates.

Potential starting candidates:

1. HAProxy.
2. Envoy Proxy.
3. Suricata or another demonstrably more suitable existing enforcement mechanism.

These are investigation candidates, not approved implementation choices.

Select candidates using a brief initial capability screen. Avoid spending time on products whose documented interfaces plainly cannot meet the mandatory requirements.

Target an engineering effort equivalent to approximately 1–2 hours. Do not expand into an open-ended research campaign.

Complete the assessment within this bounded scope.

The required deliverable is a final comparative verdict supported by evidence, not a promise of future investigation.

## 5. Mandatory feasibility requirements

An acceptable candidate must provide a technically credible path to:

### 5.1 TLS enforcement

- Exact approved hostname matching.
- Actual ClientHello SNI detection.
- Rejection of missing or unauthorized SNI.
- Explicit fail-closed rejection of unverifiable ECH before forwarding.
- Approved hostname-to-original-destination binding.
- Shared-IP destination discrimination.
- TLS payload pass-through without decryption.
- Preservation of end-to-end TLS certificate validation.

The candidate must inspect sufficiently complete ClientHello information before making its forwarding decision.

Account for:

- TCP segmentation.
- ClientHello fragmentation across TLS records.
- Incomplete or oversized ClientHello messages.
- Malformed extensions.
- Inspection timeout and parser failure.
- ECH-bearing ClientHello with an approved outer SNI.

Do not use simplistic packet substring matching, fixed-offset extension matching, JA3/JA4 fingerprints or generic unknown-extension assumptions as substitutes for reliable ECH detection.

### 5.2 Network integration

Assess compatibility with the actual established guest environment:

- Ubuntu 24.04.5 LTS.
- Existing iptables-nft compatibility infrastructure.
- Docker CE 29.10.0 using the iptables firewall driver.
- Existing DOCKER-USER chains.
- Tailscale private management access.
- Azure platform DNS and Linux Agent.
- Existing private VM architecture.
- Two vCPUs and 8 GiB nominal RAM.

The candidate must have a credible integration path covering:

- Host-originated traffic.
- Docker workload traffic.
- API/UI destination-policy separation.
- Protected enforcement identity.
- Direct connection bypass prevention.
- IPv6, DNS, DoT and QUIC restrictions.
- Fail-closed application egress.
- Persistent startup ordering.
- Scoped recovery and rollback.

Do not require a replacement firewall backend.

Distinguish source-level integration feasibility from actual deployed enforcement.

### 5.3 Existing application compatibility

Preserve:

- API-only access to the exact approved Foundry hostname.
- API and UI access to their separately approved identity endpoints.
- No direct external internet access for Gateway, Redis and ChromaDB.
- Internal application communication.
- Existing private SSH connectivity.
- Independent Azure Run Command recovery capability.

The API's `trust_env=False` behavior must be explicitly considered.

Do not recommend an environment-variable-only proxy mechanism.

### 5.4 Trust boundary

No candidate may be positively recommended if it requires:

- TLS payload decryption.
- Client trust-store modification.
- An interception CA.
- Exposure of provider credentials or application contents to a TLS-terminating intermediary.
- Unapproved application/provider architecture changes.
- A custom production TLS parser or intermediary.
- A maintained-product source patch or fork.

Document the inherent limitations of TLS pass-through, including encrypted HTTP authority and domain fronting.

Do not claim these limitations have been eliminated by SNI filtering.

## 6. Evidence-based candidate screening

For each candidate, establish:

- Official project and source repository.
- Current maintained release applicable to the proposed environment.
- License and distribution mechanism.
- Supported Ubuntu or verified upstream binary availability.
- Exact configuration interfaces relevant to ClientHello inspection.
- Explicit ECH detection or rejection capability.
- Pre-forward enforcement semantics.
- Original-destination handling.
- Workload attribution options.
- Required dependencies and operational complexity.
- Expected incremental CPU and memory implications.
- Maintenance and security-update responsibility.

Use official documentation and version-matched upstream source code where necessary.

Record exact release identifiers, source references and relevant configuration capabilities.

Do not rely exclusively on marketing descriptions, generic feature lists or AI-generated assumptions.

Reject a candidate early if a mandatory property is demonstrably unsupported.

Distinguish:

- SUPPORTED AND DEMONSTRATED.
- SOURCE-SUPPORTED BUT NOT TESTED.
- UNSUPPORTED.
- NOT ESTABLISHED.

Do not treat NOT ESTABLISHED as proof of universal technical impossibility.

## 7. Minimal executable feasibility experiment

Only if a candidate survives the initial source-level screening, conduct a focused isolated capability experiment.

Test a maximum of one leading candidate at package/binary level during this assessment.

Reuse the existing Squid diagnostic principles and synthetic ClientHello fixtures where practical.

Do not modify the existing Squid negative-result contract to make another product appear compatible.

Minimum experimental checks:

1. Approved visible SNI reaches the synthetic destination.
2. Unauthorized SNI is rejected.
3. Missing SNI is rejected.
4. Approved outer SNI containing an opaque ECH extension is rejected before reaching the destination.
5. Approved SNI with an unrelated original destination is rejected.
6. Incomplete, malformed or fragmented ClientHello traffic cannot bypass the decision.
7. Inspection failure or timeout does not allow the protected traffic through.

Include a positive control demonstrating that the synthetic origin and tested intermediary are genuinely operational.

Use actual observed forwarding behavior, not merely configuration syntax or process exit codes.

Where a source-supported candidate cannot be executed within the existing environment or authorized boundaries, record that limitation and do not recommend it as experimentally validated.

A candidate with source evidence but missing experimental evidence cannot receive a positive implementation recommendation under this task.

Do not initiate broad firewall integration, persistence or deployment testing.

## 8. Authorized offline environment

Offline means no Azure or production operations. Public-source research and permitted acquisition of verified public software artifacts may be used.

Prefer existing cached maintenance environments and available tooling.

If needed and permitted by the execution environment, use:

- Signed public package repositories.
- Verified package or release artifacts.
- Scratch extraction directories.
- Disposable network-isolated test containers.
- Synthetic loopback clients and destinations.

Preserve the isolation standards established by the previous Squid tests.

No host package installation, unapproved image pull, privileged host access or active Docker networking modification.

Any container-local network capability must be narrowly justified and isolated from the host.

Do not mount the Docker socket, production configuration or credentials.

If required tools or permissions are unavailable, conclude the assessment with the corresponding evidence limitation instead of expanding its scope.

## 9. Explicit exclusions

Do not:

- Activate or query Azure resources.
- Connect to the Azure guest.
- Repeat Stage 1 inspection.
- Install a firewall or proxy on Azure.
- Modify the active WSL firewall.
- Change Tailscale configuration.
- Change production Docker networking.
- Access production credentials or execution authorities.
- Contact Foundry or execute provider requests.
- Implement TLS decryption.
- Develop a new production TLS intermediary.
- Introduce paid services or additional Azure infrastructure.
- Modify accepted financial guardrails.
- Modify production application architecture.
- Run unrelated regression campaigns.
- Stage, commit or push Git changes.

Do not generate production installation scripts, persistent firewall rules or systemd units during this assessment.

## 10. Comparative decision

Produce a concise comparison matrix containing:

| Criterion | Candidate A | Candidate B | Candidate C |
|---|---|---|---|
| Maintained release | | | |
| Exact hostname enforcement | | | |
| Missing SNI rejection | | | |
| ECH rejection | | | |
| Original-destination binding | | | |
| Transparent enforcement | | | |
| Docker compatibility | | | |
| No TLS decryption | | | |
| No trust-store modification | | | |
| Experimental evidence | | | |
| Operational complexity | | | |
| Estimated additional resource requirements | | | |
| Additional recurring software/service cost | | | |
| Overall decision | | | |

Do not disguise unsupported mandatory properties using weighted aggregate scores.

A mandatory security failure overrides convenience, cost and other passing capabilities.

If no evaluated candidate qualifies, briefly compare the remaining operator decision paths:

- Retain the existing requirements and defer B03 pending a suitable maintained mechanism.
- Separately authorize assessment of Squid TLS inspection and its changed trust boundary.
- Explicitly revise the destination enforcement requirement to permit a simpler lower-assurance alternative.

These are decision paths only.

Do not implement or authorize any of them automatically.

## 11. Deliverables

Preserve this prompt at:

`docs/codex/prompts/phase_19b_wp3_b03_alternative_feasibility_assessment.md`

Create the assessment report at:

`docs/codex/reports/phase_19b_wp3_b03_alternative_feasibility_assessment.md`

The report must contain:

- Verified repository baseline.
- Existing Squid blocker.
- Candidate selection and exclusion rationale.
- Version-specific source evidence.
- Comparative capability matrix.
- Actual experimental results, if performed.
- Explicit evidence limitations.
- Final recommendation.
- Estimated engineering and operational effort for the recommended direction.
- Required subsequent authorization.
- Exact changed-file inventory and Git status.

Only retain additional diagnostic test code if an actual executable experiment was performed and the code has reproducibility value.

Keep the report proportionate to the narrow assessment scope.

## 12. Verification and review

Perform:

- Source-reference consistency checks.
- Focused verification of any new diagnostic code.
- Configuration syntax checks where applicable.
- Separate assessment and security self-review.
- `git diff --check`.
- Whitespace checks for newly introduced untracked files.
- Exact working-tree status review.

Do not run the full project regression suite solely because documentation was added.

## 13. Final acceptance contract

Return exactly one final assessment verdict:

### A. ASSESSMENT COMPLETE — VIABLE ALTERNATIVE IDENTIFIED

Only when a maintained candidate has demonstrated the critical TLS enforcement properties through the required isolated experiment, with a credible source-supported integration path.

This authorizes no implementation or deployment.

### B. ASSESSMENT COMPLETE — NO ACCEPTABLE ALTERNATIVE IDENTIFIED

When the bounded candidate investigation is concluded and none of the evaluated candidates satisfies the mandatory requirements.

Explain the specific limitations for each candidate and distinguish demonstrated failures from unavailable evidence.

Do not claim that every possible open-source alternative has been exhausted.

### C. ASSESSMENT BLOCKED — SPECIFIC EXECUTION OR EVIDENCE LIMITATION

Only when a concrete environmental or authorization limitation prevents meaningful completion of the bounded investigation.

Identify the exact limitation and the smallest necessary operator decision.

Do not return a preparation-only report if the bounded assessment can be completed using available evidence.

## 14. Preserve project status

Regardless of the assessment verdict:

- Phase 19A: COMPLETE.
- Phase 19B: ACTIVE.
- WP1/WP2: COMPLETE.
- WP3: ACTIVE.
- B03 operational enforcement: UNRESOLVED.
- Operational Gate A: BLOCKED.
- WP4: NOT_STARTED.
- Phase 19C: NOT_STARTED.
- Azure VM: DEALLOCATED.

## 15. Immediate instruction

Begin the bounded alternative feasibility assessment now.

Complete the investigation and return a definitive evidence-supported conclusion in this execution.

Do not request another guest inspection, repeat the Squid investigation or expand into implementation.

Prioritize elimination of unsuitable candidates over prolonged experimentation.

The objective is to enable the next informed architectural decision with the minimum necessary engineering effort.
