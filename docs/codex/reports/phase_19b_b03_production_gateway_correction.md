# Phase 19B B03 — Production gateway correction

Prepared 20 December 2026. This is an uncommitted implementation and successor-artifact
proposal, not Azure operational acceptance or authorization. Reconciled on the same date
with the operator-completed targeted Hyper-V gateway wire validation. Its private archive
was independently hash-verified and read without extraction; no test was repeated for this update.

The predecessor report, SHA-256
`5504360099d19fd435947cd31074249b124ecefbed3b457d99a983a2099fcc6b`, and both preceding
operations-document versions were preserved byte-for-byte in private custody before this edit.
That predecessor identity remains the historical binding in the frozen staging manifest;
this updated report requires its own successor artifact acceptance.

## 1. Verified baseline and retained evidence

The initial repository state was clean on `master`, HEAD
`92755654b15274082a4dc14a31b90df8bffe9284`, with an empty index. Read-only
`gh run view 50556623474 --repo Susanta2025-lab/estudio-polymind-llm-orchestration
--json headSha,status,conclusion,url` returned that exact SHA, `completed`, `success`.
The [CI run](https://github.com/Susanta2025-lab/estudio-polymind-llm-orchestration/actions/runs/50556623474)
was inspected, not rerun.

The accepted [local validation report](local_deployment_rehearsal_validation.md) and
[preparation report](local_deployment_rehearsal_preparation.md), local operations guide,
Compose kit, runner and unit tests were inspected. The first rehearsal receipt remains
`cb9f6f0dec5b0824193661d63be80b9fd5a09dfe6445f0605ff6ea1d841533ad`;
the corrected receipt remains
`58772ae51b9aebad6efbc4d39589a7d5c0e436a60dff54ed8eeb343df797f9c1`.
The retained result is 95.7 seconds,
`STARTUP_CONNECTIVITY_VERIFIED_READINESS_UNRESOLVED`. These are reused historical evidence,
not newly executed rehearsals or newly rehashed archives. Startup/connectivity does not
establish full readiness, authenticated inference or Azure acceptance. The initial
publication failure mechanism remains strongly supported, not conclusively reconstructed.

Previously accepted real-systemd normal integration and R1–R4 remain accepted within their
original scope. The private consolidated acceptance record was freshly hash-checked as
`ef3ab5e77078a293fa635438244eed25175dce4b5d115bc62ae4cd3e282763d6`.
No normal/recovery trial was repeated and no historical report, local runtime kit or local
rehearsal operations guide changed.

CRL05 continuity was read as existing approval metadata, not renewed: the continuity record
SHA-256 is `c702b0a1ee4d9a5970d6fdd4c53249b62da60fd2b4ea99cec133c0f14bab9f10`,
and the approved descriptor is
`c780a94b4055600053f8c4876a10b5e5e93b364598493c293283a645b3aff22b`.
The recorded CRL validity is 18 December 2026 06:59:27 UTC through 25 December 2026
06:59:27 UTC; the existing refresh deadline is 24 December 2026 06:59:27 UTC.
Historical acceptance does not extend those bounds or establish use-time certificate,
revocation, credential or operational currency. No signing, credential renewal, CRL refresh
or private-record publication occurred.

## 2. Confirmed production defect and correction

At the baseline, `docker-compose.phase19.yml` line 91 requested
`127.0.0.1:9443:9443`, but gateway membership was exclusively `frontend`, an internal
bridge. The current VM operations guide directed Windows SSH to VM loopback. The populated
private `proposed-compose.yml`, freshly checked as
`0aee22f8b327c9a023dba197c44e5fbbd5719124e026ab84474139409540ec00`,
contains the same port request and exclusive internal attachment. Thus production really
retained the access-path assumption implicated by the failed rehearsal. Azure failure itself
has not been reproduced. The confirmed defect is the unsupported operational reliance on
that publication path, not a new claim about an observed Azure packet trace.

The production Compose delta is exactly one removed port-publication line. All networks,
images, mounts, privileges, resource limits, healthchecks, dependencies and restart/stop
ordering remain unchanged. The production API must still become ready before UI/gateway
startup under `polymind.service`'s `up --wait`; the synthetic rehearsal's readiness exception
is not used.

The new external host utility,
[`maintenance/phase19/gateway_endpoint.py`](../../../maintenance/phase19/gateway_endpoint.py),
reuses the unchanged policy program's protected-input parsing, full five-service Docker
inventory and kernel enforcement comparison. It executes only the exact accepted policy
source hash and uses the existing `admit-network` gate before and after discovery. It pins
the Docker daemon socket and removes environment-selected daemon/configuration behavior.
Its selected inspection fields exclude environment variables, health logs and secret mounts.
It requires:

- Exactly one full gateway container ID with the production project/service labels, approved
  immutable repository reference and policy-authorized actual image ID, running/healthy state
  and no one-off container identity.
- No requested `PortBindings`, effective published ports or `PublishAllPorts`.
- Exclusive production frontend membership, matching network/endpoint IDs, internal bridge
  identity `pm19-front`, no IPv6, expected bridge mode, private usable IPv4/subnet/prefix and
  matching network membership/MAC.
- Correspondence with the full admitted topology and generated kernel policy, plus exactly
  that IPv4 in the active, timed kernel `gateway` set within the approved window.
- Repeated topology/endpoint/admission checks, unchanged protected policy input and a positive
  remaining observed lifetime after accounting conservatively for the final query duration.

The output is a whitelisted `VERIFIED_OBSERVATION`, not a durable lease or readiness verdict.
Malformed, ambiguous, foreign, stale, expired, unhealthy or unadmitted observations fail
with a fixed error; raw infrastructure errors and bodies are not printed. The observer
does not install policy, restart services, bypass readiness or grant any permission.

The VM guide now forwards Windows `127.0.0.1:9443` to this freshly verified private IPv4:9443.
Origin `https://polymind.test:9443`, exact `/oauth2callback`, SNI/hostname/chain/CRL checks,
Host/Origin rejection, WebSockets and native authentication remain unchanged. Existing
loopback/port assumptions in deployment tests and the local-kit correspondence test were
updated. The historical offline validation script's port removal is now tolerant of the
already absent field; that script was not executed and its other synthetic fixture setup
is not certified by this task.

Repository consumers were searched across deployment, scripts, maintenance, operations and
tests. `scripts/phase19_wp2_prepare.py` generates/binds external Compose; `polymind.service`
consumes `/opt/polymind/docker-compose.phase19.yml`; rollback binds its installed hash.
Earlier dated reports and the successful local runbook's production cross-check remain
historical and unchanged. Local identity-bootstrap/Phase 18 loopback listeners serve separate
workflows and were not altered.

## 3. B03 compatibility assessment

**Source/model compatibility and targeted real namespace wire behavior: verified within the
existing bounded-freshness/root-custody contract. Production/Azure corrected-route acceptance:
pending.** The accepted `test_40` run adds real Linux namespace/nftables observations; it does
not establish the entire production Docker/SSH/TLS/authentication path. No concrete
route incompatibility requiring changed B03 enforcement was demonstrated. No subnet permission,
external gateway attachment, public listener or additional Internet lane was added.

| Concern | Existing mechanism and correction correspondence | Evidence/limit |
|---|---|---|
| Endpoint admission | Existing inventory validates images, privileges, attachments and all bridge members. The observer adds exact gateway identity/no-publication/membership checks and kernel-set correspondence. | Executed unit contracts and source review; actual production Docker observation pending. |
| Host route | OUTPUT accepts only `pm19-front`, destination `@gateway`, TCP9443; INPUT admits established gateway source TCP9443 before bridge denial. | Accepted Hyper-V `test_40` demonstrates direct host/gateway exchange and other port/destination denials. This is a namespace fixture; later production Docker/vendor drops can still deny it. |
| Readdressing/staleness | Full refresh atomically flushes/replaces the gateway set. Bad inventory supplies no new binding. Discovery rejects a mismatch or visible concurrent recreation. | Gateway is intentionally absent from the early pre-DNS flush; old membership persists until replacement/expiry. Accepted `test_40` denies the added alternate address until the binding changes, then denies the old address. No actual Docker recreation, instantaneous address-reuse revocation or atomic Docker/SSH lease is claimed. |
| Expiry | Fresh gateway timeout is at most 60 seconds minus the 10-second apply margin and elapsed preparation/window bounds. Bootstrap has empty sets; withdrawal flushes gateway. | Gateway uses relative set expiry, unlike external HTTPS absolute-deadline chains. A delayed/replayed transaction is not absolute gateway-window proof. Accepted `test_40` verifies live/expired nft JSON and kernel timeout withdrawal, including established gateway traffic. It does not add absolute gateway-window proof. Existing timing/custody assumptions remain. |
| Containment | The ready/bootstrap gate refuses active/stopped or changed-boot state. Independent priority -50 INPUT drops on `pm19-*` deny gateway replies even after stale permission writes. | Accepted `test_40` verifies failed gateway access after stale writes and after managed-table removal. The guard has no OUTPUT hook; this is not a claim that every outgoing SYN is stopped. |
| Autonomous rollback | Existing callback withdraws application sets including gateway, establishes independent containment, inhibits/stops workloads, verifies stop and restores reviewed files before deleting the managed policy table. | Accepted lifecycle/recovery evidence retained. Gateway-specific independent kernel containment now has targeted wire evidence; the real scheduled callback and Azure acceptance remain pending. |
| SSH authorization | Windows bind remains loopback. Use only the freshly verified numeric gateway address and port; retain local-only forwarding and exact destination restrictions. | Effective sshd Match/account/key restrictions were not inspected. A loopback-only `PermitOpen`/`permitopen` must be separately reconciled; `any`, subnet and unrestricted forwarding are prohibited. |

The three enforcement Python files and all ten existing host-control files listed below are
byte-identical to HEAD. `B03_HOST_CONTROL_ARTIFACTS_CHANGED: NO` refers to those accepted
enforcement/systemd artifacts. The new non-enforcing observer and changed test driver are
separate artifacts requiring review, not silently added to existing approvals or seals.

## 4. Targeted verification and accepted real evidence

The initial targeted command selected these ten files only:

```bash
python -m pytest -q \
  tests/unit/test_phase19_gateway_endpoint.py \
  tests/unit/test_phase19_deployment.py \
  tests/unit/test_phase19_network_policy.py \
  tests/unit/test_phase19_review_remediation.py \
  tests/unit/test_phase19_tls.py \
  tests/unit/test_phase19_oidc_template.py \
  tests/unit/test_local_deployment_rehearsal.py \
  tests/unit/test_phase19_wp2_prepare.py \
  tests/integration/test_phase19_network_policy_integration.py \
  tests/integration/test_phase19_network_rollback.py
```

It returned **561 passed, 19 failed, 59 skipped in 43.74 seconds**. Six failures were
loopback listener restrictions; thirteen were unchanged protected-executable ownership
checks seeing `/usr/bin` ancestry as `nobody` in the managed sandbox. The execution approval
mechanism was used for the affected suites, with no code bypass:

| Executed follow-up | Actual outcome |
|---|---|
| `python -m pytest -q tests/unit/test_phase19_deployment.py tests/unit/test_phase19_tls.py` outside sandbox | **49 passed**, 4 existing aiohttp `NotAppKeyWarning`, 2.16 s. Includes verified TLS hostname handshakes, callback/Host/Origin/WebSocket and cookie contracts. |
| `python -m pytest -q tests/unit/test_phase19_wp2_prepare.py` outside sandbox | **55 passed, 1 skipped**, 46.71 s. The remaining terminal/private-directory case explicitly requires its dedicated non-root fixture. |
| Final observer/runner tests plus the new wire selector, in default offline mode | **53 passed, 1 skipped**, 0.17 s. At that engineering checkpoint, the one skip was the pending real wire case, subsequently executed by the operator as recorded below. |

Across the final selected test inventory, these outcomes cover **583 distinct passing tests
and 59 intentional skips** (642 cases), counting each test once after the affected reruns and
three added observer/runner tests. This is a union of executed targeted runs, not a claimed
single all-green suite invocation or a full repository regression. No opt-in B03 namespace fixture
was enabled during that original offline run. Its historical counts are retained; the later
single real wire execution is recorded separately rather than represented as a regression rerun.

Compose validation with the public example environment passed:

```bash
docker compose --env-file deployment/phase19/compose.env.example -p polymind19 \
  -f docker-compose.phase19.yml config --quiet
```

Scoped `python -m compileall -q` passed for all seven affected Python files with
`PYTHONPYCACHEPREFIX=/tmp/b03-gateway-correction-bytecode`; unrelated ownership was not changed.
Both host utilities' `python -I ... --help` checks passed without starting services. Final
`git diff --check` passed. No repository formatter/linter configuration was found. A Docker
build/export and full regression were deliberately not run under this task's boundaries.

Existing real namespace coverage was reviewed: direct host/gateway communication exists, but
the earlier readdressing and established-expiry assertions exercise API egress. Rollback wire
tests use real nftables with modeled Docker/systemd lifecycle. They cannot establish production
Docker admission, SSH restrictions, TLS/authenticated readiness or autonomous Azure rollback.

### 4.1 Accepted Hyper-V gateway wire execution

The operator executed only
`WirePolicy.test_40_host_gateway_lifetime_readdressing_and_containment` from the prepared
gateway-only lane. The [network operations guide](../../operations/phase_19_network_policy.md#production-gateway-correction--targeted-wire-validation)
now records the completed procedure and evidence scope. This reconciliation performed no
new guest action, test, regression, image operation or infrastructure query.

| Result/evidence | Verified disposition |
|---|---|
| Test result | PASS; archived unittest transcript reports exactly **1 test**, **7.402 seconds**, `OK`, with no skip/failure/error summary. |
| Completion | **2026-12-20T09:41:50Z**, recorded in the closure and supplied by the operator. |
| Exit status | **0**, supplied by the operator and explicitly labeled `OPERATOR_REPORTED_EXIT_STATUS: 0` in the closure. No separate machine exit receipt is archived. |
| Scoped test-container cleanup | Closure records `TEST_CONTAINER_ABSENCE: VERIFIED`, corroborating the operator's report. No raw Docker absence query is included. |
| Hyper-V state | **OFF**, operator-reported. The archive does not attest power state; no VM/Hyper-V query or activation was performed here. |
| Outer archive | `gateway-wire-20261220.tar`, **10,240 bytes**, SHA-256 **`378d39f7102feca4bd45c928a7a80dfff18b13673376848a85d064964db78b05`**. Freshly calculated over the retained private Windows file and equal to the operator-supplied guest/Windows receipt. The guest copy was not rehashed here. |
| Test transcript | `gateway-wire.log`, **377 bytes**, SHA-256 `65884a9d243a67e4a24133bbbf70ff17083f23b07bd84afbe036fe69c8551d21`. |
| Closure | `gateway-wire-closure.txt`, **163 bytes**, SHA-256 `d782fd2afa340107b3cf9747bb593cd8229d757f295beb9edf518383eac65963`. Its trailing date is 09:47:48 UTC; the explicit test-completion field remains 09:41:50Z. |

Those two regular files are the archive's complete inventory. Both retain mode 0600; there
are no duplicate members, links, nested archives, image payloads or additional evidence files.
The payload hashes above were calculated during this reconciliation; no inner receipt
manifest is claimed to exist. The archive and raw transcript remain outside Git in their
existing private custody. Public documentation contains only the sanitized result/receipt.

Source review of the unchanged `test_40` identifies what its successful assertions cover:

- Positive gateway/alternate-port/non-gateway listeners before policy, followed by empty-set
  bootstrap denial, exact gateway TCP9443 admission and denial of the other port/destination.
- The observer's timed gateway-set parser against actual live/expired nft JSON. Kernel expiry
  denies new connections and both directions of an established gateway exchange without an updater.
- An added alternate gateway address remains denied with the stale binding; replacing membership
  admits it and withdraws access to the original address. This is namespace readdressing, not
  actual Docker container recreation or endpoint-discovery acceptance.
- Independent containment blocks the established gateway reply and subsequent access despite a
  stale permission write, and remains effective after deletion of the managed policy table.

These are real network-namespace/socket/nftables observations inside a dedicated network-none
maintenance container on the Hyper-V guest. The fixture's manager/cgroup and Docker lifecycle
state are modeled; it does not execute the production scheduled rollback callback. The passing
test is additional to the previously accepted normal real-systemd and R1–R4 evidence, which was
not repeated or extended in scope.

The two-file run archive has **no per-run source, tool or image manifest**, packet trace or raw
kernel/Docker cleanup listing. Execution attribution to the prepared lane comes from the operator,
the exact test name in the log and retained authenticated staging records. The six current public
source hashes still match that frozen kit, including integration test
`eac77c2597b6921e939feff3686561bfa8644826f5bc6d4923c9132f770a1087`; this is source/staging
correspondence, not an assertion that the run archive independently proves every runtime mount.

Actual production Docker identity/no-publication discovery, effective SSH/PermitOpen, private
TLS/CRL/native authentication, full production readiness and Azure scheduled rollback remain
separate unverified operational requirements. No synthetic readiness bypass is accepted.

### 4.2 Retained staging and image-admission correspondence

Preparation used separately authorized successor Noble test-tool bundles, not fabricated historical
temporary-directory identities. Their retained firewall/DNS inventories are respectively
`fe149711d5c0e99cca980c5f273cc298f44bc96c2f116c92994b14faaeb1788c` and
`0899586350ad261362c15262c45e0fa2c07071988c59a0d113256735ee29a5f4`; the complete source/tool
inventory is `bedb2e81d30f38dc069981fdcb24180e0c5b002e7b699b07b4873f7da02372d7`.
The frozen transfer-manifest SHA-256 is
`8d6e72ec5e5ce7e1dc85d15971848c1998878935ae9ec66bbee0ca5f80dc214e`.
These are retained preparation bindings, not newly measured package/runtime identities in the
two-file test archive. No preparation, download, compatibility smoke or transfer was repeated here.

The maintenance image was already loaded under its exact approved OCI index
`sha256:26853b3442518a1e90a41d6382c58737ebb1cbef2bbcc2e9eb96ccb6e1f531fd`.
Two historical staging refusals concerned default enumeration hiding the untagged image and
non-portable image-store `Size` equality (179167522 versus 44295289 bytes). The privately retained
successor admission reconciled authenticated exported guest metadata with the frozen archive
index, unique Linux/amd64 platform, configuration and ordered rootfs identities. It was an
evidence-derived receipt, not a fresh guest probe, and used no tag-only acceptance, reload or retransfer. Its receipt SHA-256 is
`fe955c16a921c7cff0cc00d34d962a5d26d0363e7e21d45a3157d9dbd7a22c1b`.
The failure receipts remain unchanged at
`0e23411593eadb593facf634ffb2abf66c22c3a54ad5ab6834b75fe7e3799178` and
`8219f7d55bff454ca0f450232fc742bab83ca3cc8107824536ab78fadde6efd2`.
These lab staging corrections are external private utilities; none changed production B03
enforcement, application runtime or the six public test inputs. Application image continuity
in section 5 remains retained, with no rebuild or new export required.

## 5. Application image continuity

**The accepted application image can legitimately be retained; rebuild required: NO.**
The generic Dockerfile really contains `COPY --chown=10001:10001 . .`.
`.dockerignore` excludes maintenance, tests and docs, but does **not** exclude production
Compose or `scripts/phase19_offline_validation.py`. Therefore the generic build context has
changed and a hypothetical fresh generic build would have different bytes. This task does
not claim otherwise or replace the accepted image with a CI/generic build.

The actual accepted candidate is a previously approved source-only derived build with a
separate allowlisted context. Its retained final-context manifest was read and freshly checked:
SHA-256 `75948165b17909221fc593184be96c3a2cfdda20147e55e92e444cc519664d21`,
application fingerprint `c264caf66d211a814a39b014d03601559534c2429c2834d5ba4d22146395f9a1`.
**160/160 application inputs match current hash, byte length and mode.** None of this phase's
changed paths belongs to that manifest. The accepted private consolidated record independently
describes this build-context distinction.

Read-only local Docker image inspection resolved the accepted reference. Network-disabled,
read-only, capability-dropped, no-pull inspection containers compared **159 embedded Python and
requirements files** against the repository with no differences. The image contains neither
the generic Dockerfile nor `.dockerignore`, production Compose or the historical offline
validation script. These observations support the retained allowlisted build correspondence;
they do not newly audit historical dependency layers or rehash/re-export the restricted archive.

| Retained identity | Value |
|---|---|
| Application archive | SHA-256 `fab334b19eba870a2dd99d5ade9f59ddfbcae443108536fe1c1e02539070153d`; historical 741,450,752 bytes |
| Application OCI index/reference digest | `sha256:28573c9b7b8e05bab9431811a93b0d070cacc8432f929a0f3952446b1812e0a8` |
| linux/amd64 platform manifest | `sha256:5aff057bb510df1dbe515b9de6ed6ad23be7fa41231d5a5b72fbf28b1f109d49` |
| Configuration digest | `sha256:071804b7d662fb632e27dea1fdb734b844dfd03bca06eecc54be878496c1b748` |
| Redis pin | `sha256:ff02b58f971e7d7d156a1267e283fcbbeee91773b6aa36c49dac28ecfe28eadf` |
| ChromaDB pin | `sha256:1e0b73a187a28757c572acba508c46f48c9e8b0acaf5c20e6d95cdedce1acdf6` |

Platform/configuration/archive distinctions and vendor pins are retained, not interchanged
with a store-reported image ID. Production Compose is supplied externally on the host; startup
does not consume an embedded Compose file. The observer also runs externally. Application
runtime code, Dockerfile, dependency files, provenance labels and build-context rules remain
unchanged. No application image build, export, tag, pull or layer audit occurred.

## 6. Minimal successor-artifact reconciliation proposal

All existing private records remain unchanged. This is a proposal, not a fabricated approval.
The previous corrected-release reconciliation record retains SHA-256
`af0ea2904326cdb5cb6c5113c09777623cfb12cb86e91d400e9e91d0cf515a0e`.

| Artifact/binding | Required successor disposition |
|---|---|
| Approved private `proposed-compose.yml`, predecessor `0aee22f8b327c9a023dba197c44e5fbbd5719124e026ab84474139409540ec00` | Proposed successor removes only its single gateway `ports` line, retaining every other byte and accepted vendor pin. Computed in memory: **6067 bytes**, SHA-256 **`3b85bd02b5a190d0141916e52d5b923e8f54824306ad7eb4c1d23a8ae31bc668`**. No private successor file was written. Obtain narrow artifact approval before publication/use. |
| Private inert rendered Compose, predecessor `6aa5e23193b0f74cd4ace5382bad21d8200c8457427ec710c8f342006529e8d9` | Remove only `services.gateway.ports` from the parsed JSON; serialize `json.dumps(..., indent=2, sort_keys=True) + '\n'`. In-memory proposal SHA-256 **`d595c4a28518b1036fdbfacd14431951ce77891728e12dc062fa4b8f7d1f8497`**. Not written or operationally rendered. A real populated render must be generated/reviewed privately and separately hashed at use time. |
| Public correction release and operations procedure | Approve exact inventory below, report receipt, observer installation/use and the exact SSH destination change. Bind the eventual operator-created release SHA and exact CI evidence; no new commit exists here. |
| WP2 code-identity binding | Although the generator source is unchanged, its `CODE_FILES` includes Compose. Its computed fingerprint changes from `acc6c23c1ee5fca0d04f10f26c26e1e4124e8799e4cd2e35c1b6e1956ba2ceee` to `cb2235200b6a6f3cfd763965b1bd18153d1da10e433775f1ec75ce4e7c6f2a80`. Do not reuse an old exact-code approval or rerun full historical preparation merely to update one Compose field. |
| Installed Compose and rollback manifest | Bind the successor installed `/opt/polymind/docker-compose.phase19.yml` hash in a fresh trial's `files[...].installed_sha256`, along with actual before snapshots, modes and approved trial identities. Never edit an existing sealed manifest/state to adopt changed files. Final populated guest-specific hashes cannot be fabricated here. |
| Policy/env/boot/container bindings | Preserve accepted application/vendor identities and unchanged enforcement hashes. Reconcile actual guest image IDs, policy/window, existing compose.env, container inventory and ready/bootstrap/rollback identities through the existing fresh-trial process. No assertion that a reusable fully approved populated host configuration already exists. |
| SSH restrictions | Approve/review the verified numeric gateway:9443 target in effective account/key restrictions, local-only forwarding and Windows loopback bind. Re-discovery/reconciliation is required after recreation; no wildcard relaxation. No private SSH configuration was changed or inspected live. |
| Hyper-V wire procedure | The separately authorized targeted run is complete and its archive is verified in section 4.1. Preserve that receipt and staging correspondence. No repeat is required or authorized by this update; actual production/Azure checks and future execution scope remain separate. |

No existing rollback schema, seal, systemd gate or production security decision is extended by
adding the observer. The observer has no lifecycle hook or permission authority. Its optional
installation has its own new artifact receipt under the existing operator process. Unchanged
TLS/identity/provider credential descriptors, authorities, source approvals and financial records
retain only their original scope/validity. No approval in this proposal authorizes activation,
installation, spending, credential/authority renewal or inference; the fourth operational window
and all existing gates remain separate requirements.

## 7. Self-review, pre-commit review and artifact inventory

Implementation self-review inspected the full tracked diff and both new Python files, consumers,
startup ordering, error normalization, identity/membership checks, bounded commands, policy/kernel
correspondence and image/runtime separation. It corrected final-query expiry/input-change handling,
removed full health-state inspection and ensured the observer is mounted in both the gateway-only
and default wire runner paths. The review retained explicit stale-membership, relative-timeout,
non-atomic discovery and missing live SSH evidence limits. No provider-specific application behavior,
API contract or inference boundary changed.

Separate pre-commit review checked for secrets, private configuration/keys, credential URLs,
machine-specific private paths, debug statements, temporary/generated artifacts, dependencies,
stale TODOs and unrelated changes. New evidence contains only public source/receipt identities
and synthetic test addresses. The complete two-member evidence payload was reviewed for
confidentiality: no key, credential, token, protected application state or private approval record
is present. The scoped container identifier is withheld from publication. No archive, raw log,
machine identity, private custody path or new dependency was added to Git. Existing deployment
paths are intentional production contracts. Documentation changes describe implemented observation
logic, the now accepted targeted namespace result and the remaining production boundary.
All historical approvals, other reports, failure receipts and the local rehearsal kit remain
unchanged. The predecessor version of this report and both runbooks was privately snapshotted
before their authorized reconciliation.

The following inventory binds all changed files except this report. This report's own SHA-256
is supplied in the final operator handoff to avoid a self-referential receipt.

| Changed path | SHA-256 |
|---|---|
| `docker-compose.phase19.yml` | `76a526819998460cc6bcf14822a176887274bab213dc23ca9f46f5a76e464684` |
| `docs/codex/prompts/phase_19b_b03_production_gateway_correction.md` | `cf74ac8924ca3209be3e469887c5e96615a891086cd9bc74577bbb43f406ec76` |
| `docs/operations/phase_19_network_policy.md` | `4c6c4fc2fdfd80776e8356dadb5d36d59957afbf6b17d5719acf745bdd312e7e` |
| `docs/operations/phase_19_vm.md` | `2fd660680deab075907c8dcdefac2edcfc0c82714aa5c17605468eaa6a166009` |
| `maintenance/phase19/gateway_endpoint.py` | `6a1ca1481dfcb510362fcb69c25c4554a0c4f1f4998cc01c42ada356d9e7ceff` |
| `maintenance/phase19/run_network_verification.py` | `9e038034bc2ac7b37aad00165e8fca512901fcbb93e1f8403a0337fc6692d150` |
| `scripts/phase19_offline_validation.py` | `8f1c00ebb8b21781e77367bf54a68f41805d0ebf086f1e384f3225420eed960e` |
| `tests/integration/test_phase19_network_policy_integration.py` | `eac77c2597b6921e939feff3686561bfa8644826f5bc6d4923c9132f770a1087` |
| `tests/unit/test_local_deployment_rehearsal.py` | `ab329268b1ed2b4f4d61c4210847d6769167e414a2041278ff25872d7d4d38b7` |
| `tests/unit/test_phase19_deployment.py` | `0868721a8332d0e61f23af845ef4a9ba8545713552e483ee1158fca693f40c1a` |
| `tests/unit/test_phase19_gateway_endpoint.py` | `0b16c2b8992925330ac107ef14567f658023816d6dc724714326f846bad34d8b` |

Existing accepted host-control identities, freshly compared byte-for-byte with HEAD:

| Unchanged path | SHA-256 |
|---|---|
| `deployment/phase19/network_policy.py` | `b13e807436d6b798f6d32d909c312f9a28a1b92806f134aeab55b689cc784da4` |
| `deployment/phase19/network_containment.py` | `f5c1aa389349ba29ce0b9a060e4123db5a52c9a1d4ce6cedef521399f23ccb04` |
| `deployment/phase19/network_rollback.py` | `8124f0f0ae4c48138a076f0e04e93727b6df7db092e220af9de8a44ab8f1f4dd` |
| `deployment/phase19/polymind.service` | `eac1100ec160b2733fd3010b0dda61847454b8d055ea8b5befa66c54e1801f19` |
| `deployment/phase19/polymind-network.service` | `34774eaa630bc943d5c1bd47f96fc55f9ab6095138ac1ae5e26c6f68a9ef6ad7` |
| `deployment/phase19/polymind-containment-engage.service` | `404439afbd6c3db5c1aba204b3a9843e0f2ece7190df896cc44ba5f52304f209` |
| `deployment/phase19/polymind-network-rollback.service` | `411fb5f50ad80ec2ac6ebb2194c78404b2b7baf4b13268eb0ba836c916a75765` |
| `deployment/phase19/polymind-network-rollback.timer` | `9f7159c358077a7bca4857feabc0b866139ce76be917e9c3c2719fbdf6d7854d` |
| `deployment/phase19/docker-containment.conf` | `540192a27b207ded9e84b16c2d6b3a6b2e1d9d341e3979f38d2d1aa9bc886d62` |
| `deployment/phase19/docker-network-policy.conf` | `6cc3bb80a5338e73a29ce03049265573fd2eb861e80f5aa935d43458d309a2c7` |

### Artifact acceptance readiness after evidence reconciliation

The public correction is **ready for narrow operator artifact review**, with the exact final inventory
above and a verified targeted wire receipt. This is not a fabricated operator approval. Review
must bind this updated report/runbooks and unchanged implementation/test bytes to the evidence
archive, retained preparation records and the eventual reviewed release/CI correspondence.
The predecessor report hash remains historical; the frozen transfer manifest is not rewritten
to pretend it included this later report. Current uncommitted changes have no new release CI run.

Successor populated Compose/rollback/SSH bindings and existing operational currency/authority
requirements in section 6 remain pending. The archive's source-attribution and closure limits
are disclosed above. Narrow technical artifact review can proceed without rerunning the accepted
trial; neither all-production acceptance nor fourth Azure trial readiness follows from it.

## 8. Final Git state and operator disposition

Branch/HEAD remain `master` / `92755654b15274082a4dc14a31b90df8bffe9284`.
The final worktree contains eight modified tracked files and four untracked new files
(prompt, report, observer and observer tests). The index is empty. `git status` and
`git diff --stat` were checked; the latter reports **8 files changed, 285 insertions(+), 24 deletions(-)** and includes
tracked changes only. The four new files are separately inventoried
above (this report has its external handoff receipt). No staging,
commit, push, merge, history change or remote mutation occurred.

```text
PRODUCTION_GATEWAY_CORRECTION: IMPLEMENTED_UNCOMMITTED
B03_NETWORK_ENFORCEMENT_COMPATIBILITY: SOURCE_MODEL_AND_TARGETED_NAMESPACE_WIRE_VERIFIED_AZURE_PENDING
B03_HOST_CONTROL_ARTIFACTS_CHANGED: NO
APPLICATION_IMAGE_REBUILD_REQUIRED: NO
TARGETED_REGRESSION_TESTS: PASS_AFTER_ENVIRONMENT_CORRECT_RERUNS
REAL_GATEWAY_ENFORCEMENT_VALIDATION: PASS_HYPERV_ISOLATED_NAMESPACE
EVIDENCE_ARCHIVE_INTEGRITY: VERIFIED
ARTIFACT_ACCEPTANCE_READINESS: READY_FOR_NARROW_OPERATOR_REVIEW_SUCCESSOR_BINDINGS_PENDING
PRIVATE_CONFIGURATION_RECONCILIATION: SUCCESSOR_HASH_PROPOSAL_PREPARED_NOT_APPLIED_OR_APPROVED
FOURTH_AZURE_TRIAL_READY: NO
AZURE_ACTIVATION_AUTHORIZED: NO
OPERATIONAL_GATE_A: BLOCKED
```

This follow-up changed only this report and the two relevant operational Markdown documents.
Validation consisted of archive/member hashing and content review, source/hash correspondence,
Markdown links/anchors, confidentiality review and `git diff --check`. No engineering, test,
regression, build, image operation, credential/CRL action, VM action, Git mutation or Azure call
was performed. The guest remains operator-reported OFF; its power state was not queried.

Control returns to the operator. No repeat, next phase or deployment follows automatically.
