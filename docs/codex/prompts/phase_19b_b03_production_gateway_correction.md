# CODEX MASTER PROMPT — PHASE 19B B03

## TARGETED PRODUCTION AZURE GATEWAY CORRECTION AND B03 NETWORK ENFORCEMENT COMPATIBILITY

**Project:** Estudio PolyMind
**Repository:** Susanta2025-lab/estudio-polymind-llm-orchestration
**Phase:** 19B B03
**Stage:** Preparation for the fourth controlled Azure deployment trial
**Task:** Minimal production gateway connectivity correction

## 1. Baseline

Verify:

- Branch: master
- HEAD: 92755654b15274082a4dc14a31b90df8bffe9284
- Clean working tree and empty Git index.
- Exact-commit CI run 50556623474: successful.
- Previously accepted B03 real-systemd integration and all four authenticated recovery scenarios remain valid.
- CRL05 approval continuity remains historically accepted within its validity period.

Do not reopen previously accepted engineering or repeat historical validation unnecessarily.

## 2. Established local evidence

Read:

- docs/codex/reports/local_deployment_rehearsal_validation.md
- docs/codex/reports/local_deployment_rehearsal_preparation.md
- docs/operations/local_deployment_rehearsal.md
- maintenance/local_rehearsal/compose.json
- maintenance/local_rehearsal/rehearse.py
- tests/unit/test_local_deployment_rehearsal.py

The initial application rehearsal failed on guest-host HTTPS gateway connectivity despite successful internal service checks.

First rehearsal archive SHA-256:

cb9f6f0dec5b0824193661d63be80b9fd5a09dfe6445f0605ff6ea1d841533ad

LR-04 removed ineffective host-port publication and implemented verified direct private-IP access while retaining internal networks, TLS verification and authentication.

The corrected rehearsal completed in 95.7 seconds.

Corrected archive SHA-256:

58772ae51b9aebad6efbc4d39589a7d5c0e436a60dff54ed8eeb343df797f9c1

Outcome:

STARTUP_CONNECTIVITY_VERIFIED_READINESS_UNRESOLVED

Treat this as real application startup and gateway connectivity evidence, not full readiness, authenticated inference or Azure operational acceptance.

The original port-publication failure mechanism remains strongly supported rather than conclusively reconstructed.

## 3. Investigate production correspondence

Inspect at minimum:

- docker-compose.phase19.yml
- deployment/phase19/network_policy.py
- deployment/phase19/network_containment.py
- deployment/phase19/network_rollback.py
- deployment/phase19/polymind.service
- deployment/phase19/gateway.py
- docs/operations/phase_19_vm.md
- docs/operations/phase_19_network_policy.md
- scripts/phase19_offline_validation.py
- tests/unit/test_phase19_deployment.py
- tests/unit/test_phase19_network_policy.py
- tests/unit/test_phase19_review_remediation.py
- tests/integration/test_phase19_network_policy_integration.py
- tests/integration/test_phase19_network_rollback.py

Search the repository for all operational dependencies on:

- 127.0.0.1:9443:9443
- VM-side loopback gateway access
- SSH remote forwarding targets
- Gateway port publication
- Docker topology admission
- Populated Compose correspondence

Distinguish current operational requirements from immutable historical records.

## 4. Implement the minimal production correction

Use the successful LR-04 design as the implementation reference.

Preferred correction:

1. Remove gateway host-port publication.
2. Retain the gateway's exclusive internal frontend network attachment.
3. Discover and positively verify the actual production gateway private IPv4 address.
4. Use this verified endpoint as the SSH tunnel's remote destination.
5. Retain Windows-side loopback-only binding.

Preserve:

- Exact origin https://polymind.test:9443
- Exact OIDC callback
- TLS hostname, chain and revocation verification
- Host and Origin rejection
- WebSocket forwarding
- Native authentication
- Existing container privilege restrictions
- Existing production service startup and health ordering

Unlike the synthetic local rehearsal, do not bypass production readiness requirements.

Reuse existing endpoint verification logic where appropriate. Avoid introducing a separate large verification architecture.

Validate container identity, immutable image reference, Compose project/service labels, network identity, endpoint membership, IPv4 address and absence of requested or effective host publication.

Do not hardcode a container IP or trust an arbitrary Docker inspection result.

## 5. B03 compatibility assessment

The existing production policy already contains:

- Host OUTPUT permission to the dynamic gateway set on pm19-front, TCP 9443.
- Established gateway return traffic permission.
- Default-deny host input and output.
- Time-limited gateway membership.
- Independent containment and autonomous rollback.

An existing network integration test exercises direct host-to-gateway communication.

Determine whether these existing controls are sufficient for the corrected production route.

Prefer leaving network_policy.py, network_containment.py, network_rollback.py and accepted systemd controls byte-identical.

Specifically assess:

- Endpoint admission and correspondence with the active kernel gateway set.
- Gateway recreation, reassigned IP addresses and stale membership.
- Policy expiration and gateway access withdrawal.
- Bootstrap and containment states.
- Autonomous rollback and absence of surviving unauthorized gateway access.
- SSH forwarding restrictions and destination authorization.

Any necessary correction must preserve the existing fail-closed behavior.

Do not add subnet-wide permissions, external gateway networks, public ports, unrestricted SSH forwarding or additional Internet access.

Modify B03 enforcement only if a concrete incompatibility is demonstrated. Explain the precise reason and scope.

## 6. Application image continuity

Preserve the accepted application image and vendor identities.

Accepted application archive SHA-256:

fab334b19eba870a2dd99d5ade9f59ddfbcae443108536fe1c1e02539070153d

Inspect Dockerfile, .dockerignore and actual candidate-image build correspondence.

Distinguish externally supplied deployment configuration from application runtime code.

The Dockerfile contains a broad COPY instruction. Therefore, do not automatically conclude that changing a Compose file leaves every build-context byte unchanged.

Determine whether the corrected host-side deployment can legitimately retain the existing approved image without rebuilding.

No image rebuild or export is authorized during this task.

If existing image approval cannot be preserved, report the exact reason and stop before rebuilding.

## 7. Targeted verification

Update affected tests, including any test that still requires the obsolete gateway port mapping.

Cover:

- No gateway host-port publication.
- Preserved internal network topology.
- Validated dynamic gateway endpoint.
- Rejection of foreign or ambiguous endpoints.
- Compatibility with existing B03 gateway permissions.
- Denial of other destinations and ports.
- Stale endpoint, expiry and rollback behavior.
- Preserved TLS and authentication contracts.
- Correct production SSH tunnel instructions.

Execute only the necessary affected tests and static checks.

Review the existing real network-namespace integration tests and their actual coverage.

If further real Docker/nftables validation is necessary, prepare one bounded automated procedure for the reusable Hyper-V integration VM.

Do not substitute additional mock tests for necessary real infrastructure evidence.

Use the existing Clean-Baseline checkpoint and authenticated SSH/SCP. Avoid unnecessary network disconnection, VM rebuilding, repeated image staging or excessive manual verification.

Do not execute the VM procedure without separate operator authorization.

## 8. Private configuration and approval reconciliation

Identify any affected previously approved populated deployment configurations and artifact bindings.

Preserve all historical approvals and evidence unchanged.

Provide a minimal successor-artifact reconciliation proposal, including:

- Changed public artifacts.
- Affected private populated configuration.
- Required successor hashes and approval bindings.
- Unchanged accepted production artifacts.
- Any additional operator approval required.

Do not overwrite existing approved private records or silently extend their scope.

No credential renewal, signing or CRL refresh is authorized.

## 9. Strict boundaries

No:

- Azure activation or resource mutation.
- Production installation.
- Provider inference or Chat execution.
- New financial expenditure.
- Application image rebuilding.
- Security architecture expansion.
- Unrelated refactoring.
- Full regression rerun without specific justification.
- Git staging, commit or push.

Preserve the successful local rehearsal kit and all historical reports.

Operational Gate A remains BLOCKED.

## 10. Required deliverables

Create:

- docs/codex/prompts/phase_19b_b03_production_gateway_correction.md
- docs/codex/reports/phase_19b_b03_production_gateway_correction.md

Update only necessary operational documentation and affected implementation/test files.

Report:

1. Confirmed production defect and source evidence.
2. Exact implemented correction.
3. B03 compatibility verdict and supporting evidence.
4. Changed-file inventory and SHA-256 identities.
5. Targeted verification results.
6. Application image continuity verdict.
7. Required successor approvals.
8. Remaining real-environment verification.
9. Final Git status.

Use accurate final status fields:

```text
PRODUCTION_GATEWAY_CORRECTION
B03_NETWORK_ENFORCEMENT_COMPATIBILITY
B03_HOST_CONTROL_ARTIFACTS_CHANGED
APPLICATION_IMAGE_REBUILD_REQUIRED
TARGETED_REGRESSION_TESTS
REAL_GATEWAY_ENFORCEMENT_VALIDATION
PRIVATE_CONFIGURATION_RECONCILIATION
FOURTH_AZURE_TRIAL_READY
AZURE_ACTIVATION_AUTHORIZED: NO
OPERATIONAL_GATE_A: BLOCKED
```

Do not claim real compatibility where only modeled or source-level evidence exists.

Return control to the operator and STOP.
