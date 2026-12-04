# Phase 19B WP3 — outbound network security assessment

4 December 2026. **ADDITIONAL NETWORK SECURITY MECHANISM REQUIRED.**
Recommend a small transparent TLS hostname filter on the existing Ubuntu VM, using
Ubuntu's OpenSSL-enabled Squid in peek/splice mode and the existing firewall backend.
NSGs and ordinary nftables/iptables IP rules alone cannot enforce HTTPS hostnames.
Existing guest enforcement remains unverified; reuse an equivalent effective filter if found.
This is a design recommendation, not an installation, authorization or enforcement PASS.

## Evidence and retained gates

Local `master` HEAD is `fa2094ff0869bf0a82f49bb43206dd0939a0cde6`; initial tree clean.
CI `47287890017` SUCCESS is supplied evidence, not independently queried here.
The operator's 4 December 07:57:00–07:57:21 UTC inventory supplies the current Azure baseline:
ECI-Development / `rg-epolymind` / `vm-epolymind-dev`, deallocated; private IPv4
`10.50.0.36` in `10.50.0.32/27`, VNet `10.50.0.0/24`; no VM public IP;
default outbound disabled; Standard NAT succeeded; subnet NSG only; NIC forwarding disabled;
no custom routes/DNS; reciprocal AKS peering connected and AKS stopped.
Custom NSG rules remain inbound deny-all 4096, outbound AKS `10.224.0.0/12` deny 100,
Internet TCP443 allow 200, remaining outbound deny 4096. NAT supplies translation, not filtering.

The [readiness review](phase_19b_wp3_readiness_review.md),
[simplification](phase_19b_strategic_simplification.md), [VM evidence](phase_19b_post_vm_creation_verification.md)
and [VM guide](../../operations/phase_19_vm.md) establish the intended boundary and historical gaps.
Their earlier statements that no new service is prescribed do not prove hostname filtering exists.
This assessment refines that conditional recommendation; it does not change those procedures.
The VM evidence records inactive UFW and an unassessed iptables listing, not a destination policy.
No Azure query, SSH, private workspace, credential, container operation or provider request ran.
Public documentation retrieval is the only external activity; all commands below are future proposals.

## Minimum outbound connectivity

`T` below means the already approved tenant UUID; `F` means the exact already approved provider hostname.
Neither is to be guessed or recovered from private files in this assessment. The public provider
template is `REPLACE.invalid`; a custodian must supply **only F**, port and public endpoint shape.
Microsoft documents both resource-specific `openai.azure.com` and `services.ai.azure.com` forms [S7].
Allowing either whole suffix would grant other resources and would fail this policy.

| Origin | Required destination and protocol | Purpose / classification |
|---|---|---|
| Ubuntu `tailscaled` | `controlplane.tailscale.com`, `login.tailscale.com`, TCP443; exact active DERP TLS names from the current vendor map | Essential control/relay access [S1]. Vendor list also includes `console.tailscale.com`; allow from VM only if evidenced client use, otherwise operator-browser administration. Maintain the list, no frozen DERP count or blanket suffix. |
| Ubuntu client logging | `log.tailscale.com`, TCP443 | Existing vendor telemetry if enabled, distinct from essential control. No logging-preference change authorized; classify actual requirement during inspection [S1]. |
| Ubuntu private SSH | Existing approved operator peer over Tailscale; inner TCP22 and loopback forward to 9443 | Essential management. This is OpenSSH over the overlay, not Internet TCP22 or a requirement to enable Tailscale SSH. Relay-only transport can preserve it [S1]. |
| Ubuntu Tailscale underlay | UDP STUN to DERP 3478; peer UDP commonly sourced from 41641; TCP80 control/captive checks | Optional direct-path optimization/fallback diagnostics here. Current NSG denies these; retain HTTPS DERP operation if verified. No arbitrary-UDP exception [S1]. |
| API container | `login.microsoftonline.com/T/discovery/v2.0/keys`, HTTPS TCP443 | Essential JWKS refresh, including administrative readiness; API does not perform discovery or acquire tokens. Exact URL enforced by `entra_v2` [R2]. |
| UI container | `login.microsoftonline.com/T/v2.0/.well-known/openid-configuration`, discovered JWKS and `/T/oauth2/v2.0/token`, HTTPS TCP443 | Essential server-side native OIDC discovery, signature verification and authorization-code redemption [R3, S6]. Subsequent token operations stay within actual configured client behavior. |
| UI, conditional | `graph.microsoft.com/oidc/userinfo`, HTTPS TCP443 | OIDC metadata advertises it [S6]; no repository evidence establishes a required UserInfo call. Keep denied unless the existing client's actual flow requires it; no Graph API/permission expansion. |
| Operator browser, off VM | Entra authorize/login/logout, MFA/federated identity and associated identity assets, HTTPS443 | Browser dependencies use the operator's network, not the VM's outbound allowlist. Callback is private `https://polymind.test:9443/oauth2callback` through the local SSH tunnel [R3, S6]. |
| API container, later authorized execution | **F only**, HTTPS TCP443, approved `/openai/v1/` dispatch base | Provider route; not an inference grant. Static mounted credential: no provider token acquisition, managed identity or credential refresh implemented [R4]. UI need not reach F. |
| Host resolver and container DNS forwarding | Observed Azure resolver `168.63.129.16`, UDP **and TCP53**; host stub / Docker embedded DNS locally | Essential DNS, including TCP fallback. Inspect the actual forwarding path; do not assume DNS traffic always traverses FORWARD [S2, S8]. |
| Ubuntu clock | Existing Hyper-V/PTP host source, if active; otherwise actual approved time server UDP123 | Essential accurate clock for TLS/JWT. Containers share host time. Historical synchronized=yes did not identify source; Internet NTP is currently denied [S3]. |
| Ubuntu platform agent | `168.63.129.16` TCP80/32526; DHCP client UDP68/server67 on the observed lease path | Essential platform/lease continuity, host only. WireServer traffic and Azure DNS have NSG exceptions; a guest firewall can still break them [S2]. |
| Ubuntu recovery agent/extension, conditional destinations | Actual approved extension/result-storage HTTPS443 names needed by the existing Run Command path | Essential before changing management connectivity. WireServer alone does not ensure Run Command results can return; discover and approve exact dependencies, never an unrestricted AzureCloud escape [S4]. |
| Host IMDS, conditional | `169.254.169.254` TCP80 | Permit only for evidenced platform use. Application uses no managed-identity acquisition; containers need no general metadata access [R4, S2a]. |
| API/UI and data containers, local | Existing Docker API/UI/gateway/Redis/Chroma service paths and DNS | Internal connectivity, not Internet egress. Gateway/Redis/Chroma have internal networks only [R1]. Preserve loopback and necessary return/error traffic. |
| Host maintenance, separately bounded | Exact Ubuntu/security/Tailscale package mirrors and any approved registry endpoints, appropriate HTTP80/HTTPS443 | Not steady-state application dependencies. Images/models are already staged; no startup pulls or Hugging Face downloads [R1, R5]. Temporarily allow only reviewed destinations or stage verified packages privately. |

No Azure Monitor, generic Storage, ACR, Microsoft Graph API or public package wildcard is justified
as a runtime dependency. Compose disables browser/Chroma telemetry and model downloads.
The [provider factory](../../../llm/provider_factory.py) reads a mounted credential; it performs no refresh.
The [security runtime](../../../security/runtime.py) readiness can fetch JWKS, and
[readiness tests](../../../tests/unit/test_security_readiness.py) cover fresh/stale keys offline.

## Comparison of the three approaches

| Criterion | 1. NSG destinations / service tags | 2. Existing host nftables/iptables | 3. FQDN-aware firewall / proxy |
|---|---|---|---|
| Accuracy | L3/L4 IP, port, protocol only; no FQDN/SNI matching [S5]. | L3/L4 enforcement, process/forwarding separation; ordinary rules cannot reliably parse TLS names. | Application-level TLS SNI can distinguish names sharing IPs; encrypted HTTP authority requires TLS decryption [S10]. |
| DNS/IP changes | Azure maintains tag prefixes; custom endpoint IP lists need refresh. | DNS-to-set updates need TTL/error/rotation handling; stale or overbroad sets are unsafe. | Name matching occurs per connection; upstream DNS still needs availability and consistent destination validation. |
| Shared IP / DNS bypass | Another name at an allowed address passes. No same-IP hostname isolation. | Same limitation even with automatic DNS sets; raw-IP clients can use an allowed IP. | Reject unapproved/missing SNI and unauthorized direct paths; validate name-to-destination binding. CONNECT domain ACL alone is insufficient. |
| Host / Docker coverage | Covers subnet traffic reaching Azure fabric, after container NAT; cannot distinguish host and containers. | Host OUTPUT and Docker forwarding/interception must both be handled. UFW INPUT/OUTPUT alone is insufficient [S8]. | All applicable traffic must be forced through the filter; direct host and container bypass must be denied. |
| IPv6 / alternative paths | Separate IPv6 scope; no assumption an IPv4 tag/deny covers IPv6. | Inspect both families, VPN routes and namespaces; block unapproved IPv6 and QUIC paths. | Same controls needed; reject unsupported TLS/ECH rather than passing traffic without a visible approved name. |
| Tailscale / Entra / F | Service tags cannot express Tailscale and exact F; Entra tag covers many services. | IP restrictions may work operationally but cannot satisfy exact hostname policy. Tailscale rules can conflict with custom chains. | Transparent pass-through avoids API proxy-env limitations and preserves TLS/long-lived DERP streams; exact installed-client compatibility remains an acceptance check. |
| Persistence | Azure rules persist; existing established NSG flows may outlive rule edits [S5]. | Requires boot/service ordering, Docker/Tailscale coexistence and fresh-connection tests; no global rule flush. | Persist filter plus forcing/deny rules; filter failure must deny traffic; verify restart ordering and outages. |
| Burden / SSH risk | Low for tags, high for IP churn; stale DERP lists can lose SSH. | Moderate for L3 filtering, high for reliable dynamic lists, with no hostname benefit. Incorrect hooks can lose SSH. | Local filter adds patching/configuration and a management dependency; Azure managed filtering adds routing/cost. Independent recovery required for either. |
| Incremental cost | No added NSG service; existing NAT/VM charges remain. | No added service/license, but upkeep and VM use remain. | Local software can add zero recurring service fees; managed firewall has deployment-hour and traffic charges [S12]. |

`AzureActiveDirectory` is a Microsoft-maintained IP tag covering sign-in, Graph and other identity
services; it is not tenant-, application- or hostname-specific. `AzureCloud` is much broader;
`Storage.<region>` is not one result-storage account. `AzurePlatformDNS`/`AzurePlatformIMDS`
describe special platform controls; `AzureLoadBalancer` is not a DNS permission [S5a].
No documented tag establishes an exact allowlist for this approved Foundry resource or Tailscale.
Azure Firewall **network-rule** FQDN resolution also ultimately grants IPs; choose HTTPS
**application rules** for shared-IP name isolation [S10a]. Do not equate either with NSG tags.

## Primary recommendation and limits

Retain the existing NAT, private ingress and subnet NSG as outer boundaries. Add, or reuse if
already present, a **transparent SNI-aware TLS pass-through filter on this VM**, with persistent
host OUTPUT interception and Docker-aware interception/forwarding denial in the observed backend.
Ubuntu `squid-openssl` supplies the OpenSSL variant; upstream documents intercepted TLS ClientHello
inspection, name ACLs, splice and terminate actions [S9]. Use that narrow capability without caching,
payload decryption, a new trusted interception CA, or an application/provider change.

Required policy: admit only exact approved TLS server names, scoped by originating workload;
bind the connection to the approved name's current DNS destinations, reject private/link-local
upstreams except explicit platform/internal paths, and deny all other outbound application traffic.
The filter is the only application TLS egress principal; exempt only its protected upstream
sockets from interception to prevent loops. This exception must not be available to containers
or arbitrary host users. Root/firewall/filter administrators remain trusted; root compromise is
outside guest-enforced isolation. Do not retain a general direct-443 bypass for `tailscaled`.
API gets Entra JWKS and F; UI gets its identity dependencies; host gets approved management and
platform paths. Filtering must not bridge backend/frontend or grant containers new host access.

Important limits: SNI identifies the requested TLS server, not encrypted HTTP Host/`:authority`,
URL, tenant, model, or activity inside an allowed service. Domain fronting on an allowed shared
service cannot be excluded by SNI alone. An IP-only DNS set, or CONNECT allowlist without checking
the tunneled ClientHello, fails the stated hostname requirement. No-SNI, unparseable TLS and ECH
that prevents checking the true target must fail closed; an allowed outer ECH name is not proof
of an allowed inner name. Keep certificate/hostname verification enabled at every client.
Do not claim peek/splice inspects encrypted HTTP or universally verifies TLS1.3 server certificates.
If policy requires enforcing encrypted HTTP authority against a malicious client, this pass-through
design is insufficient: use the TLS-inspecting alternative below, with separate trust/custody review.

This is the smallest credible zero-additional-service-fee design, not an assertion that Squid's
defaults implement it. Exact SNI-to-original-destination checking, ECH handling, installed versions,
DERP/control streams, DNS rotation and startup ordering require focused acceptance. Failures block
deployment; do not substitute IP lists, a permissive splice default or a blanket Azure exception.
Tailscale endpoint additions require a named update owner and review of current vendor names;
DNS aliases such as `derpN-all` are address-discovery names, not necessarily TLS SNI names [S1].

| Change area | Necessary scope of future correction |
|---|---|
| Azure network | None inherently for the local filter; retain current NSG/NAT/AKS denies. The broad outer 443 permit is acceptable only behind proven mandatory guest filtering, never evidence of it. Explicit NSG edits require a concrete reviewed reason. |
| Ubuntu | Add/reuse TLS filter, narrow host and container interception/deny rules, resolver/platform exceptions, protected service identity/configuration, bounded metadata-only logs and persistence. No global firewall flush or backend migration. |
| Docker | Cover actual egress bridges before NAT and restricted access to the filter; do not disable Docker-managed rules, change to host networking or expose a public proxy. Compose/daemon changes are not inherently required; any evidenced need gets a separately reviewed minimal diff. |
| Application | No provider boundary, OIDC URL, proxy environment or credential change. `security/identity.py` explicitly sets `trust_env=False`, so `HTTPS_PROXY` alone cannot solve API JWKS egress [R2]. |
| Software / infrastructure | One maintained Ubuntu host package and dependencies if absent, no app image rebuild/new cloud resource. Installation/update ownership is additional A2 scope. |

Only if local filtering cannot satisfy compatibility, security or support requirements, use
Azure Firewall HTTPS application rules with mandatory subnet routing and no direct egress bypass.
Standard supplies SNI filtering; Premium TLS inspection is required for encrypted HTTP authority
enforcement [S10, S11]. The latter adds CA/private-key custody, client trust and compatibility
work; pinned Tailscale traffic still needs a specifically reviewed non-decrypted management lane.
This alternative requires new Azure resources/subnet/address-space feasibility, routes/DNS review,
an A1 cost decision and an A2 network decision. It is not authorized by the prior WP3 packet.

## Dependency-ordered operational outline — not executed

1. **Authorize then observe.** Obtain bounded A1 activation/spend/deallocation custody and A2
   inspection rights. Immediately check approved resource identity, no public IP, AKS stopped,
   effective NSG/routes and actual guest state. Keep application deployment/execution disabled.
2. **Inventory the enforcement path.** Inspect both families, host routes/rules, resolver/time,
   Docker version/backend/bridges, namespace DNS, existing filter and Tailscale chains. NIC
   forwarding=false does not establish Linux `ip_forward=0` or absence of Docker forwarding.
   `iptables --version` reporting nf_tables does not prove Docker uses its native nftables backend.
3. **Establish independent recovery first.** Revalidate authenticated Azure Agent/Run Command
   and its exact HTTPS result/extension dependencies while SSH works. Historical Run Command
   PASS is not current availability. Preserve WireServer and required result paths in the new
   policy and prove recovery again after enforcement. Serial Console was historically unavailable;
   do not assume it works. If no independent recovery can be demonstrated, do not apply rules.
4. **Review the smallest concrete correction.** Reuse equivalent existing enforcement if adequate;
   otherwise review package/build capabilities, exact public names, workload mapping, interfaces,
   hooks, destination checks, persistence and a scoped rollback. With iptables backend use the
   supported DOCKER-USER forwarding boundary plus appropriate NAT interception; native nftables
   has no DOCKER-USER and needs a separate correctly ordered table [S8a, S8b]. Docker documents its
   native backend as experimental; do not migrate to it for this correction. Preserve vendor chains.
5. **Stage safely.** Save protected snapshots of the relevant prechange rules/configuration;
   validate candidate syntax; prove a timed scoped rollback and independent recovery. Keep two
   SSH sessions and test a fresh session after each step. Preserve established management flows,
   exact peer/overlay paths, internal services, DHCP/DNS/time, platform traffic and necessary ICMP.
   Load filter before forcing traffic through it; enforce host, then API/UI paths, rechecking access.
   Do not deploy application authorities or release the rollback timer until acceptance succeeds.
6. **Accept then persist.** Perform the allow/deny tests below on new connections, including an
   actual approved operator SSH reconnect and DERP reconnection. Stop filter: application egress
   must fail closed while independent recovery remains available. Check recovery after restrictions.
   Under the same explicit maintenance authority restart the filter, Docker and Tailscale separately;
   perform one bounded VM reboot if authorized. Repeat only relevant network checks, including
   boot-before-filter failure and container recreation. No persistence PASS without this evidence.
7. **Rollback or recover.** On access loss/failure, use the prearmed timed rollback or authenticated
   independent Run Command to restore only the added policy/configuration and prior service ordering.
   Never globally flush Docker/Tailscale rules or remove AKS denies. If restoring the old broad
   egress posture, keep application services stopped and execution disabled; it is recovery, not
   policy acceptance. If Agent recovery also fails, use a separately authorized disk-repair/console
   path; no public-IP/SSH exposure shortcut. Deallocate by A1's cutoff even if acceptance fails.

## Proposed inspection and verification commands

These are illustrative future commands, not a runnable firewall recipe. Use only installed tools;
absence is evidence, not permission to install unrelated utilities. Do not dump environment,
credentials, private manifests, full container inspections, tailnet state files or extension secrets.

```bash
command -v nft iptables ip6tables ufw chronyc squid
iptables --version
sudo nft -a list ruleset
sudo iptables-save
sudo ip6tables-save
sudo ufw status verbose
ip -br address
ip -4 route show table all
ip -6 route show table all
ip rule show
sysctl net.ipv4.ip_forward net.ipv6.conf.all.forwarding
resolvectl status
timedatectl show -p NTPSynchronized -p NTP
docker version --format '{{.Server.Version}}'
docker ps --filter label=com.docker.compose.project=polymind19 --format '{{.ID}} {{.Names}}'
```

Custodian inspects only Docker's firewall-backend/IPv6 configuration keys and scoped network
metadata; record service ordering/enabled state and the actual time source (`chronyc sources -v`
if installed). Check native nftables hooks versus compatibility iptables chains without switching.
For host TLS and harmless identity metadata transport, fill approved **public** values first:

```bash
TENANT_UUID='<approved-tenant-uuid>'
FOUNDRY_HOST='<exact-approved-provider-hostname>'
DENIED_HOST='example.com'
APPROVED_IP='<current-address-for-an-approved-host>'
DENIED_IP='<current-address-for-example.com>'
getent ahosts "$FOUNDRY_HOST"
curl --noproxy '*' --connect-timeout 5 --max-time 10 --silent --show-error --output /dev/null --write-out '%{http_code}\n' "https://login.microsoftonline.com/$TENANT_UUID/v2.0/.well-known/openid-configuration"
openssl s_client -connect "$FOUNDRY_HOST:443" -servername "$FOUNDRY_HOST" -verify_hostname "$FOUNDRY_HOST" -verify_return_error -brief </dev/null
# Host-to-F is denied by workload policy; this API-only positive test should succeed.
docker exec '<approved-api-container-id>' python -c 'import socket, ssl, sys; conn = ssl.create_default_context().wrap_socket(socket.create_connection((sys.argv[1], 443), 5), server_hostname=sys.argv[1]); conn.close()' "$FOUNDRY_HOST"
curl --noproxy '*' --connect-timeout 5 --max-time 10 --silent --show-error --output /dev/null "https://$DENIED_HOST/"
curl --noproxy '*' --resolve "$DENIED_HOST:443:$APPROVED_IP" --connect-timeout 5 --max-time 10 --silent --show-error --output /dev/null "https://$DENIED_HOST/"
openssl s_client -connect "$DENIED_IP:443" -noservername -brief </dev/null
```

Bound OpenSSL with the installed timeout facility when running it. The F test is TLS handshake
only: no HTTP request, provider credentials, `/models`, inference or provider-readiness call.
Host identity transport likewise needs an explicit diagnostic grant; it does not prove API/UI access.
Repeat discovery/JWKS transport within UI/API respectively using the existing image's Python TLS
client via `docker exec -i <approved-container-id> python -`, supplying a reviewed credential-free
snippet; verify the **actual** `trust_env=False` API path after disabled startup is separately authorized.
Repeat unauthorized SNI, direct-IP/no-SNI, same-IP override and DNS-bypass attempts from both.
No new test images, live provider client or copied credentials. Gateway/data containers must retain
internal service access and deny Internet; do not attach them to egress for testing convenience.

Acceptance requires: approved DNS/TLS/JWKS/OIDC paths work; approved F certificate/handshake works
from API; UI-to-F and all unapproved destinations remain denied; negatives have matching filter/deny evidence.
A DNS error, TLS certificate rejection, proxy-env effect or remote HTTP403 alone does **not** prove
network denial. An unapproved SNI forced to an approved IP must be rejected by the filter before
an origin TLS session is admitted. Also reject approved SNI forced to an unrelated IP, raw TCP443,
unapproved resolver UDP/TCP53, DoT853 and QUIC UDP443; inspect IPv6 and test it where routed.
DoH to unapproved TLS hosts is denied; DNS tunneling or misuse inside an allowed service is not
prevented by SNI policy. Test unsupported/ECH behavior, filter outage, DNS rotation and new sessions
after restarts. Absence of routed IPv6 must be evidenced with persistent denial of an alternate path.
Record UTC, workload, target/name, result and counter/log correlation; redact unrelated identities.

## Effort, cost and exact authorization delta

Planning estimate, not measured: 1–2 hours guest/recovery inventory and concrete rule review,
3–6 hours local filter integration/targeted compatibility checks, 1–2 hours persistence/rollback
acceptance: **5–10 engineering hours**, potentially over separately bounded VM windows.
Do not force this into the readiness report's proposed six-hour deployment window. No inference
or WP1/WP2 replay is included. Maintenance owner must track package security fixes and endpoint changes.
Primary incremental software/license and Azure-service recurring charge: **0**; existing VM/NAT,
disk and bandwidth costs remain. Resource headroom is unverified; no resize/cost increase assumed.
Managed alternative: fixed deployment-hour plus processed-GB charges, possibly public IP/logging;
monthly planning formula `730 × regional hourly rate + GB × processing rate + ancillary charges`.
Official pricing exposes no populated regional quote in the retrieved page [S12]; do not invent one.

Add the following to the existing A2 decision, without authorizing execution in this assessment:
exact public F/tenant/identity names and workload policy; current Tailscale TLS names/update owner;
SNI policy scope and its encrypted-authority limitation; inspection and scoped installation of
Ubuntu `squid-openssl` dependencies if needed; protected filter identity/listener/logging limits;
concrete host/Docker rules in the observed backend; approved DNS/time/platform/recovery exceptions;
bounded maintenance package sources; rollback snapshot/timer/operator and independently proven
recovery; fresh private SSH/DERP, outage/negative/DNS-rotation checks and explicitly bounded
filter/Docker/Tailscale restarts plus reboot for persistence. Approve a concrete diff before mutation.
Any actual Compose/daemon change, NSG edit, TLS-decryption trust or managed firewall needs its
specific reviewed scope, not inference from general A2 access authority. A1 must cover actual
activation window, cost/closure reserve, stop/deallocation deadlines and primary/backup owners.
Retain credential custody, no public listeners, stopped AKS, `execution_permissions=false`,
`approvals=[]`, `chat=null`; A3/A4/A5 paid-provider permissions remain separate and unissued.

## References and documentation validation

Repository references: R1 [Compose](../../../docker-compose.phase19.yml); R2 [identity verifier](../../../security/identity.py);
R3 [native OIDC template](../../../deployment/phase19/streamlit.secrets.example.toml) and [UI](../../../deployment/phase19/ui.py); R4 [provider](../../../llm/openai_compatible.py) / [factory](../../../llm/provider_factory.py); R5 [runtime assembly](../../../deployment/phase19/runtime.py) and the evidence/guide links above.
Official sources consulted 4 December 2026 (documented capability, not guest observations):

- S1 [Tailscale ports, FQDNs and DERP](https://tailscale.com/docs/reference/faq/firewall-ports).
- S2 [Azure WireServer/DNS/platform exceptions](https://learn.microsoft.com/en-us/azure/virtual-network/what-is-ip-address-168-63-129-16); S2a [IMDS](https://learn.microsoft.com/en-us/azure/virtual-machines/instance-metadata-service).
- S3 [Azure Linux time synchronization](https://learn.microsoft.com/en-us/azure/virtual-machines/linux/time-sync).
- S4 [Linux action Run Command prerequisites](https://learn.microsoft.com/en-us/azure/virtual-machines/linux/run-command).
- S5 [NSG rules and connection state](https://learn.microsoft.com/en-us/azure/virtual-network/network-security-groups-overview); S5a [service tags](https://learn.microsoft.com/en-us/azure/virtual-network/service-tags-overview).
- S6 [Entra OIDC discovery and endpoints](https://learn.microsoft.com/en-us/entra/identity-platform/v2-protocols-oidc).
- S7 [Foundry endpoint forms](https://learn.microsoft.com/en-us/azure/ai-foundry/foundry-models/concepts/endpoints).
- S8 [Docker filtering/UFW limitations](https://docs.docker.com/engine/network/packet-filtering-firewalls/) and [embedded DNS](https://docs.docker.com/engine/network/); S8a [iptables](https://docs.docker.com/engine/network/firewall-iptables/); S8b [native nftables](https://docs.docker.com/engine/network/firewall-nftables/).
- S9 [Ubuntu Squid package](https://packages.ubuntu.com/noble/web/squid-openssl), [peek/splice](https://wiki.squid-cache.org/Features/SslPeekAndSplice), [TLS name ACLs](https://www.squid-cache.org/Doc/config/acl/), [strict destination checks](https://www.squid-cache.org/Doc/config/host_verify_strict/); [Ubuntu nftables persistence/flush caveats](https://documentation.ubuntu.com/security/security-features/network/firewall/nftables/).
- S10 [Azure Firewall HTTPS rule processing](https://learn.microsoft.com/en-us/azure/firewall/rule-processing); S10a [network versus application FQDN rules](https://learn.microsoft.com/en-us/azure/firewall/fqdn-filtering-network-rules).
- S11 [Premium TLS inspection](https://learn.microsoft.com/en-us/azure/firewall/premium-features); S12 [firewall pricing](https://azure.microsoft.com/en-us/pricing/details/azure-firewall/).

Self-review covered shared-IP/SNI limits, proxy bypass, Docker hooks, IPv6 and recovery dependencies.
Separate pre-commit review: no secrets, generated/debug artifacts, dependency/code edits or unrelated changes.
Only this report and its [preserved prompt](../prompts/phase_19b_wp3_outbound_network_security_assessment.md) are added.
Documentation consistency, local reference resolution and whitespace checks include untracked files;
`git diff --check` and per-file untracked whitespace checks passed. No regression/build/compile campaign ran.
Checks resolved 15 local links, inventoried 22 official URLs and parsed two proposed shell blocks without execution.
No operational guide, application, test, secret, configuration or infrastructure changed; no staging, commit or push.
Actual enforcement and persistence remain **NOT VERIFIED**.

**Immediate next action:** review this local-filter design and include its explicit software/network/
recovery scope in a fresh bounded A1/A2 packet; then authorized read-only guest/recovery inspection
must precede any concrete correction. Keep the VM deallocated until authorization.
WP2 COMPLETE; WP3 PREPARED — AUTHORIZATION REQUIRED; Operational Gate A BLOCKED; Phase 19C NOT_STARTED.
**Verdict: ADDITIONAL NETWORK SECURITY MECHANISM REQUIRED.**
