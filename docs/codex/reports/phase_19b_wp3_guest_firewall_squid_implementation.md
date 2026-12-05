# Phase 19B WP3/B03 — guest firewall and Squid capability result

5 December 2026. **BLOCKED — SPECIFIC SECURITY OR COMPATIBILITY ISSUE.**
Ubuntu Noble's supported `squid-openssl` package forwards an opaque ECH ClientHello under
an approved outer SNI, including with strict actual-SNI, original-destination and workload
checks. The mandatory rejection of unverifiable ECH is not satisfied. No deployable firewall
policy, installer or startup unit is supplied for this failing candidate. This is a package-
backed experimental result, not a request for more Stage 1 inspection or a preparation-only verdict.

## Baseline, authorization and operational closure

Local `master` HEAD remains `6c7e05624ac63820cbda71f512111c50455fb95c`. Supplied GitHub CI
`47424133997` SUCCESS is reused, not independently queried. The two original untracked
prompt/report additions were present initially; unrelated operator files were not changed.
The [preserved prompt and Stage 2 supplement](../prompts/phase_19b_wp3_guest_firewall_squid_implementation.md)
record the task, mandatory properties and the operator-supplied findings below.

| Event | Operator-supplied evidence and precise scope |
|---|---|
| Activation / running verification | `2026-12-05T01:14:11Z` / `2026-12-05T01:15:09Z`; earlier activation explicitly acknowledged and the window shortened. |
| Private access | Existing Tailscale/OpenSSH functionally successful, with retained strict host-key verification. Passwordless sudo unavailable; account password reported locked. No password/sudoers modification authorized or performed. |
| Root recovery probe | Action Run Command SUCCESS at `2026-12-05T01:49:14Z`, UID 0, `B03_PROBE_OK=1`. This establishes that observed Agent-mediated root query/result path, not recovery after future firewall changes. |
| Inspection | All nine batches reported `queries_complete`. The named findings below are accepted as operator-supplied; raw rule listings and per-command outputs were not supplied or reconstructed. |
| Deallocation | Verified `PowerState/deallocated` at **`2026-12-05T02:08:52Z`**. Allocation duration **54 minutes 41 seconds**, within the revised 02:14 inspection cutoff / 02:44 deallocation deadline. |
| Custody / financial authority | Susanta Hazra was sole activation/closure operator; no backup human redundancy claimed. CLI/Portal were independent of guest SSH, sharing Azure dependencies and the same human. EUR2.00 ceiling with EUR0.75 closure reserve retained; no actual billing/spend amount inferred. |
| Authorized operational change | Narrow A2 amendment explicitly allowed Action Run Command and automatic provisioning of its required handler. Exact provisioning metadata remains **NOT_SUPPLIED**; no exact extension identity/version or installation history is invented. No other resource/software change followed from this amendment. |

Stage 1 and deallocation prerequisites are **SATISFIED**. No Azure CLI, SSH, production
credential access or VM operation was performed by Codex during Stage 2. The VM stays
operator-confirmed deallocated. Historical activation windows are closed and grant no further access.

## Actual guest findings and minimum correction assessment

| Area | Accepted operator observation | Engineering implication |
|---|---|---|
| OS | Ubuntu 24.04.5 LTS, kernel `7.0.0-1020-azure` | Evaluate Noble packages, not an arbitrary container/vendor Squid build. |
| Firewall tools | iptables 1.8.10 using nf_tables; nftables 1.0.9 | iptables compatibility backend is present. |
| Docker | CE 29.10.0 explicitly reports firewall driver **iptables**; userland proxy enabled | Use the existing iptables infrastructure; do not migrate to Docker native nftables. |
| IPv4 filter | INPUT/OUTPUT ACCEPT, FORWARD DROP; empty DOCKER-USER | Host egress is broadly permitted. FORWARD policy and Docker chains do not establish destination-specific container filtering. |
| IPv6 filter | INPUT/OUTPUT/FORWARD ACCEPT; empty DOCKER-USER | No IPv6 destination policy established. No external default route observed is not persistent IPv6 enforcement. |
| Rule ownership | Legacy listings empty; seven iptables-nft-managed tables; Azure/Docker/Tailscale rules present; no independent PolyMind native policy | Preserve existing tables/chains. Do not globally flush or enable the stock nftables service over them. |
| Forwarding | IPv4 enabled; IPv6 forwarding disabled; IPv6 protocol enabled | Host and forwarded IPv4 paths need coverage; inspect/deny alternate IPv6 paths in a future accepted implementation. |
| Host network | `eth0=10.50.0.36/27`, gateway `10.50.0.33` | Actual host path is known; no application bridge/CIDR is invented. |
| Tailscale | Operational, `tailscale0`, routing table 52 | Preserve the management overlay and its owned chains/routes. |
| DNS / clock | Azure DNS `168.63.129.16`, resolved active; Chrony synchronized through PHC0 | Preserve TCP/UDP53 and host clock operation; no general Internet NTP exception is justified. |
| Docker/application state | docker0 `172.17.0.0/16`; no PolyMind project networks or running containers; PolyMind service inactive | Real API/UI source attribution and anti-bypass cannot be inferred from nonexistent project networks. |
| Persistent rules services | UFW installed/inactive; nftables inactive/disabled; netfilter-persistent inactive | No independent persistent hostname policy evidenced. Do not enable broad replacement services blindly. |
| Filter software / identity | Squid and squid-openssl absent; existing proxy UID/GID 13 | Equivalent enforcement is not already established; root-custodied package/configuration would be needed if a candidate were acceptable. |
| Capacity | 7,305 MiB RAM available; 2 vCPUs; 54 GiB OS / 60 GiB data free | No upgrade justified by supplied capacity; no deployed workload benchmark or Squid sizing guarantee claimed. |

Existing enforcement is **insufficient**. The earlier subnet Internet TCP443 allowance remains
the established outer boundary; guest ACCEPT policies, empty DOCKER-USER chains and NAT do
not replace hostname enforcement. The [outbound assessment](phase_19b_wp3_outbound_network_security_assessment.md)
and [WP3 readiness review](phase_19b_wp3_readiness_review.md) remain the architectural context.
No network inspection is repeated and no missing raw evidence is requested.

The narrow intended correction would cover host OUTPUT, Docker forwarding/interception,
protected filter sockets, exact API/UI/management permissions, both IP families and persistent
fail-closed startup. The existing [Compose](../../../docker-compose.phase19.yml) gives API/UI
a shared egress network; real workload separation must be enforced at the host/Docker boundary,
with stable trusted attribution and protection against using another listener/path. API JWKS
[explicitly ignores environment proxies](../../../security/identity.py); `HTTPS_PROXY` alone
cannot enforce it. Internal Redis/Chroma/gateway traffic and private ingress must be retained.
These requirements are not implemented speculatively after a mandatory TLS property fails.

## Applicable Ubuntu package and provenance

Signed Noble main/universe, updates and security indexes were downloaded into a separate
scratch APT tree under `/tmp`. No system APT configuration/database was changed. APT resolved
an empty scratch status database with `--download-only --no-install-recommends`; 107 public
package/dependency archives (51.3 MB) were downloaded, then extracted with `dpkg-deb -x`.
No maintainer script, host package installation, service enablement or guest installation ran.
The matching Ubuntu source archives and Debian/Ubuntu patches were downloaded and inspected;
no Squid source patch was authored/applied to the tested binary, and no Squid binary was rebuilt.
Initial sandbox DNS/socket restrictions were resolved through the execution approval mechanism.

| Artifact | Exact identity |
|---|---|
| Applicable amd64 candidate | **`squid-openssl 6.14-0ubuntu0.24.04.5`**, Noble updates/security universe; base Noble also lists 6.6-1ubuntu5. |
| Squid OpenSSL `.deb` SHA256 | `b4dd3b0762adb6e0731f6a8ce7e67f23c7b65c86df5e2f996876b6a0f6058a03` |
| Matching `squid-common` `.deb` SHA256 | `2060c73fb1aab1d42de3bc6206f2572013985a6d6110b7e984acc606ed31ed39` |
| Original source archive SHA256 | `9eafe06f58a199b918e79d33d8aa03afb9ae0c11d18974dca0b44c2669cab6dd` |
| Ubuntu/Debian source delta SHA256 | `e0e8402c60935db85ff585aac0c617639cd9e1e76891a8454688d201aa05ab8c` |
| Actual `squid -v` | Squid 6.14, Ubuntu linux, OpenSSL 3.0.13; `--with-openssl`, `--enable-linux-netfilter`, `--enable-ssl-crtd`, default user proxy. |
| Cached test image | `polymind:phase19-maintenance-test`, ID `sha256:26853b3442518a1e90a41d6382c58737ebb1cbef2bbcc2e9eb96ccb6e1f531fd`; Noble maintenance fixture, not the application image. |

The [Ubuntu Noble package record](https://packages.ubuntu.com/noble/web/squid-openssl) agrees
with the authenticated APT candidate and digest. The executed binary, matching common files,
source configuration catalogue and vendor patch series establish applicability beyond the
previous generic upstream v6 investigation. This package was **not present on Azure**.

## Executed package tests

The retained [opt-in security contract](../../../tests/integration/test_phase19_squid_capabilities.py)
runs the unchanged extracted binary in a disposable Docker **`--network none`** namespace.
There are no published ports, external destinations, Docker socket mount or host namespace
sharing. Package/code mounts are read-only; transient configs, logs and synthetic listener keys
live in container tmpfs. Python supplies only synthetic clients/origins and an external-ACL
metadata helper; the only TLS intermediary is the unmodified packaged Squid.
No TLS application payload is decrypted and no OS/application trust store is modified.

Before any rule operation, the harness requires explicit opt-in, a Docker marker, only the
loopback interface, fixture root, a read-only package mount and an empty disposable NAT policy.
Capabilities are limited to container-local identity drop, low-port binding and NET_ADMIN for
that isolated namespace. Two OUTPUT NAT rules redirect synthetic TCP443 to the intercepted
listener while exempting proxy UID13; cleanup deletes those exact rules and asserts no rules
remain. `--rm` removes the container. Host WSL firewall and active Docker networks are untouched.

Three configurations parsed and started: a plain server-name ACL, actual-SNI external ACL,
and transparent interception with actual-SNI/original-address/source checks. All use peek/splice,
`host_verify_strict on`, `on_unsupported_protocol respond all`, exact fixture names, explicit
termination fallback and no permissive unsupported-protocol tunnel. Helper cache/TTLs are disabled.
Initial fixture-only extracted-path/log-permission/startup issues were corrected before the
completed run; they are not reported as Squid security failures or guest findings.

**14 wire probes** executed: four plain explicit-proxy cases, four actual-SNI explicit cases,
and six stricter transparent cases. Two loopback origins detect forwarding to either the
original or DNS-selected address; a missing listener cannot masquerade as mismatch rejection.
Only ClientHello bytes are produced/observed, with positive controls proving actual forwarding.

| Transparent actual-SNI / binding / source case | Observed origin bytes | Contract outcome |
|---|---:|---|
| Approved visible name, intended address, API fixture source | 517, identical ClientHello | Positive control satisfied |
| Unapproved name at the same approved address | 0 | Denied |
| Missing SNI | 0 | Denied |
| Approved name, wrong original destination | 0 | Denied |
| Approved provider-like name, other workload source | 0 | Denied |
| Approved outer name, opaque ECH extension `0xfe0d`, intended address/API source | **595, identical ClientHello including extension** | **FAIL — mandatory unverifiable-ECH rejection not satisfied** |

Supported `%ssl::>sni` supplies actual visible ClientHello SNI (`-` when absent); `%>la`, `%>lp`
and `%>a` supplied original IP, port and source in the intercepted case. The diagnostic helper
rejects missing SNI, fixture binding mismatches and the non-API fixture source. This proves these
metadata hooks can support decisions; it does not implement production DNS rotation, real
Docker anti-spoofing, a production allowlist or host/provider readiness.

By contrast `ssl::server_name --client-requested` alone forwarded the missing-SNI explicit
CONNECT case, falling back to the CONNECT target. The helper fixed that particular issue.
The helper inputs for normal and ECH-bearing approved transparent traffic were identical:
`approved.b03.test 127.0.0.2 443 127.0.0.10`. Actual-SNI and original-IP checks do not expose
or authenticate the hidden inner name. They cannot distinguish these two flows.

The ECH bytes have valid outer extension framing with an opaque synthetic payload. No successful
HPKE/ECH session, provider exploit or cryptographic decryption is claimed. This specifically tests
pre-forward rejection of an unsupported, unverifiable ECH offer; Squid instead sent it unchanged
to the origin. A subsequent server rejection would not prove the missing filter decision.

## Concrete blocker and supported-mechanism assessment

The Noble package's configuration catalogue and TLS format-token table expose names, certificate
and version metadata, not raw ClientHello extension lists or an ECH-present ACL/helper field.
Its ClientHello parser extracts the visible SNI and continues past unknown extensions. The
Ubuntu patch series does not add the missing ECH policy interface. Generic parse-error handling
is ineffective here because this is a parsed TLS ClientHello, not an unsupported non-TLS protocol.
The runtime result confirms that limitation in the applicable binary, not just upstream source.

Therefore supported exact-name ACLs, the metadata helper, original-destination checks and
`on_unsupported_protocol respond all` do **not** demonstrate the required fail-closed ECH
property. No supported Noble configuration hook that closes this gap was identified. A custom
raw-TLS intermediary, a Squid fork/patch, packet substring matching without stream parsing,
client-only ECH disabling, assumed non-ECH destinations or a general direct-443 exception are
not substituted. The accepted security policy is unchanged.

Peek/splice also leaves encrypted HTTP Host/`:authority`, tenant, URL and domain-fronting
behavior inside an allowed service opaque. These are retained documented limitations;
no claim of encrypted-HTTP authority enforcement is made from the passing SNI tests.

## Smallest supported alternative and authorization boundary

The smallest supported **configuration-direction alternative** reuses the same Noble Squid
package and existing guest iptables: TLS termination/inspection (`ssl_bump bump`) with strict
per-workload SNI, original-destination and decrypted HTTP authority validation, and no splice
fallback for unverifiable handshakes. Termination avoids treating an opaque end-to-end ECH
ClientHello as an approved tunnel. This changes the accepted no-decryption/client-trust boundary
and therefore is **not authorized or implemented in this task**.

Before exploring that alternative, obtain a separate explicit decision permitting TLS inspection,
new interception-CA/key custody and narrowly scoped client trust changes, plus the resulting
credential/payload visibility and retention policy. Application/provider boundaries and execution
permissions must remain unchanged. Actual ECH behavior, certificate pinning, Tailscale control/
DERP upgrade streams and authenticated client compatibility still require isolated acceptance;
this is not a validated drop-in replacement. Do not compensate for an incompatible management
flow by silently exempting broad HTTPS or weakening identity validation.

If those trust/decryption changes are unacceptable, no supported configuration-only solution in
this tested Noble package has been established. A maintained pass-through mechanism with an
explicit ECH-rejection capability would require a separately approved product/capability choice;
no custom intermediary, unverified substitute or source patch is introduced here. No new Azure
firewall, VM, framework or work package is proposed as an automatic next step.

## Verification record and reproducibility

| Check | Actual result |
|---|---|
| Signed scratch APT acquisition / applicable binary and vendor source | Completed; exact package identities/digests above; archives extracted only. |
| Configuration compatibility | Three real package configurations parsed and started successfully. |
| Isolated wire behavior | 14 actual synthetic probes; mandatory ECH denial fails as shown. |
| Opt-in contract | **10 tests: nine passed, one failed**, exit 1. Four isolation guards and five TLS/binding/workload checks pass; `test_06_unverifiable_ech_must_not_be_forwarded` fails. This failure is retained, not xfailed or relabeled PASS. |
| Normal targeted pytest invocation | `python -m pytest -q tests/integration/test_phase19_squid_capabilities.py`: **4 passed, 6 skipped**; package tests deliberately require explicit isolated-fixture opt-in. Skips are not enforcement passes. |
| Python compile / documentation / whitespace | Focused `compileall` passed. Local links, source-reference consistency and whitespace checks passed, including `git diff --check` and checks covering all three untracked additions. |
| Direct bypass / filter outage / persistent startup / IPv6 | No production policy implemented or tested after the ECH blocker. The isolated IPv4 metadata tests do not establish host/container coverage, fail-closed routing, anti-spoofing or restart safety. |
| Azure installation / operational enforcement / reboot persistence | **NOT_PERFORMED / UNRESOLVED / NOT_VERIFIED**. No paid/provider/model-list/readiness request ran. |

To repeat the package experiment, first use signed scratch Noble APT metadata with an isolated
status/cache/configuration, download only the pinned package plus dependencies, and extract
archives into a private test root with `dpkg-deb -x`; never install them on the host. Require the
pinned Squid/common digests above. The cached maintenance image supplies Python/OpenSSL only.
From the repository root, set `B03_ROOTFS` to that verified extraction directory and run:

```bash
docker run --rm --pull=never --network none --read-only \
  --label polymind.task=phase19b-b03-capabilities \
  --cap-drop ALL --cap-add NET_BIND_SERVICE --cap-add SETUID --cap-add SETGID --cap-add NET_ADMIN \
  --security-opt no-new-privileges:true --tmpfs /tmp:rw,nosuid,size=64m \
  --env POLYMIND_B03_NOBLE_ROOT=/noble --env POLYMIND_B03_FIXTURE=network-none \
  --mount "type=bind,src=${B03_ROOTFS},dst=/noble,readonly" \
  --mount "type=bind,src=${B03_ROOTFS}/usr/lib/squid,dst=/usr/lib/squid,readonly" \
  --mount "type=bind,src=${B03_ROOTFS}/usr/share/squid,dst=/usr/share/squid,readonly" \
  --mount "type=bind,src=${PWD}/tests/integration/test_phase19_squid_capabilities.py,dst=/test_squid.py,readonly" \
  --entrypoint /usr/bin/python3 polymind:phase19-maintenance-test -B /test_squid.py
```

Expected current-package result is the recorded ECH security-contract failure. The harness must
refuse non-isolated execution. It does not download packages, contact Docker from inside the
container, mount host secrets, decrypt application payloads or modify persistent firewall state.
No unchanged WP1/WP2, full regression, full compile campaign or application Docker build was run.
No new tagged image, application dependency or recurring Azure service was added; public scratch
package artifacts/logs remain outside Git. Existing retained Azure charges are not asserted zero.

## Installation, rollback, review and final status

There is no approved deployable candidate to install. **Do not activate the VM to install this
peek/splice configuration.** No production startup ordering or firewall rollback command is
invented for a failed design. There is nothing to roll back on Azure from Stage 2. Fixture rules
were removed by their two exact `iptables -D` operations and the disposable namespace destroyed;
no global `iptables -F` / `nft flush ruleset` operation occurred.

If a separately authorized alternative later passes offline checks, its Azure session must
explicitly cover exact package/configuration bytes, API/UI attribution, DNS/platform/Tailscale
exceptions, both IP families, protected proxy identity/listeners, boot ordering, root recovery,
a concrete timed scoped rollback, fresh private SSH, outage/direct-bypass tests and persistence.
Run Command root success under the old policy must be revalidated under the new one. The
single-operator exception for read-only inspection is not automatic authority for firewall changes.
No installation, credentials, production initialization, execution or paid-provider grant exists here.
Remaining VM uptime for **this blocked offline task: zero**. A later alternative's installation
window and cost allowance need a new bounded A1/A2 decision after its acceptance tests; no
extension of the closed Stage 1 window or unmeasured runtime estimate is promised.

Exact changed-file inventory:

- `docs/codex/prompts/phase_19b_wp3_guest_firewall_squid_implementation.md` — original prompt plus the supplied Stage 2 findings/constraints.
- `docs/codex/reports/phase_19b_wp3_guest_firewall_squid_implementation.md` — final package-backed finding, closure, test evidence and decision.
- `tests/integration/test_phase19_squid_capabilities.py` — guarded, opt-in reproducible security contract; no runtime/installer policy.

Implementation self-review covered real package provenance, actual-SNI fallback, opaque ECH,
wrong-origin capture at both addresses, workload limits, helper cache behavior, fixture namespace
safety, daemon/process/rule cleanup, API proxy incompatibility and evidence boundaries. Separate
pre-commit security review checks no private material, `.env`, generated keys/artifacts, unrelated
changes, debug leftovers, application/API changes, accidental dependencies or permissive deployable
configuration. Only synthetic keys exist transiently in the test container; none is in the repo.
No Git staging, commit, push or remote change occurred.

Official references supplement the executed Ubuntu artifact evidence:
[Ubuntu package](https://packages.ubuntu.com/noble/web/squid-openssl),
[actual-SNI format](https://www.squid-cache.org/Doc/config/logformat/),
[external ACLs](https://www.squid-cache.org/Doc/config/external_acl_type/),
[name ACL fallback](https://www.squid-cache.org/Doc/config/acl/),
[peek/splice and TLS inspection](https://wiki.squid-cache.org/Features/SslPeekAndSplice),
[ECH specification](https://www.rfc-editor.org/rfc/rfc9849.html).

Phase 19A COMPLETE; Phase 19B ACTIVE; WP1/WP2 COMPLETE; WP3 ACTIVE; Stage 1 COMPLETE with recorded
limitations; VM operator-verified DEALLOCATED. B03 operational enforcement UNRESOLVED;
Operational Gate A BLOCKED; Phase 19C NOT_STARTED. Immediate next action is the explicit security/
trust-boundary decision for the smallest supported alternative, not VM activation or reinspection.
**Verdict: BLOCKED — SPECIFIC SECURITY OR COMPATIBILITY ISSUE.**
