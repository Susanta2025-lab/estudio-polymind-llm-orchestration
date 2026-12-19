# ESTUDIO POLYMIND — LOCAL DEPLOYMENT REHEARSAL PREPARATION

Baseline: master / `5c024b83d21b0c1b1b89581d143fd1c43884ebe2`

Full local regression: 4,594 passed, 67 skipped, seven known warnings, zero failures.

## Objective

Prepare a bounded local deployment rehearsal inside the existing operator-supplied dedicated Hyper-V VM, using its Clean-Baseline checkpoint and the existing accepted application Docker image.

Validate actual startup, health and connectivity of:

- FastAPI
- Streamlit
- HTTPS gateway
- Redis
- ChromaDB

## Preparation

Inspect the existing production Compose configuration, runtime requirements, accepted image inventory and reusable local test fixtures.

Prepare the minimum necessary isolated configuration and automated deployment, verification, evidence collection and cleanup procedure.

Use synthetic local credentials and state. If authenticated browser access requires unavailable external identity infrastructure, verify the expected authentication boundary without bypassing it.

Retain SSH/SCP connectivity. Assess guest CPU, memory and storage requirements. Do not disconnect the VM from its virtual network.

## Boundaries

- Maximum initial rehearsal: 90 minutes.
- No Azure operations or provider inference.
- No production credentials, private CA key or production state transferred.
- No application modifications or image rebuilding.
- No repeated full regression or R1–R4 recovery validation.
- No weakening of authentication or security controls.
- No Git mutations.
- No VM activation or deployment execution during this preparation task.

Return a concise readiness report and a minimal operator execution sequence. Identify genuine blockers rather than introducing unnecessary architecture.

STOP after preparation.
