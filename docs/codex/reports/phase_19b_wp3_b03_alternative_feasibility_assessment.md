# Phase 19B WP3/B03 — maintained pass-through alternative assessment

5 December 2026. **ASSESSMENT COMPLETE — NO ACCEPTABLE ALTERNATIVE IDENTIFIED.**
The bounded investigation evaluated HAProxy, Envoy Proxy and Suricata. None supplies an
established supported combination of complete pre-forward ClientHello inspection and explicit
unverifiable-ECH rejection within the permitted pass-through trust boundary. All three are
eliminated at source screening; none is recommended for implementation. This concludes this
assessment, not every possible open-source investigation. B03 remains unresolved.

## Baseline and evidence boundary

Local `master` HEAD is **`635c03f72e6639fff07e875d733a0e585ba9d947`**, subject
`test: establish Phase 19B B03 Squid capability limitations`; local `origin/master` points to
the same commit. Initial `git status --short` was empty. These are local observations, with
no fetch or remote-state change. Supplied [CI run 47473952116](https://github.com/Susanta2025-lab/estudio-polymind-llm-orchestration/actions/runs/47473952116)
is reused as SUCCESS, elapsed **11 minutes 5 seconds**; it was not independently queried.

Reviewed the [previous prompt and Stage 1 supplement](../prompts/phase_19b_wp3_guest_firewall_squid_implementation.md),
[Squid package result](phase_19b_wp3_guest_firewall_squid_implementation.md),
[outbound assessment](phase_19b_wp3_outbound_network_security_assessment.md),
[readiness review](phase_19b_wp3_readiness_review.md),
[negative-result contract](../../../tests/integration/test_phase19_squid_capabilities.py),
[Compose](../../../docker-compose.phase19.yml) and [identity verifier](../../../security/identity.py).
Older recommendations and statuses in those dated reports are historical; this report preserves
the later Squid rejection and the statuses required by the [current prompt](../prompts/phase_19b_wp3_b03_alternative_feasibility_assessment.md).

The unchanged Noble **`squid-openssl 6.14-0ubuntu0.24.04.5`** forwarded the opaque `0xfe0d`
ECH-bearing ClientHello under an approved outer SNI, including with original-destination and
synthetic workload checks. Retained actual evidence: **14 wire probes; nine isolated contract
tests passed, one mandatory security test failed; four default tests passed, six opt-in tests
skipped**. These historical counts were not rerun. No different supported Squid capability was
identified or investigated here. Termination/decryption remains unauthorized.

Public documentation and release-specific source were inspected. No Azure resource query,
guest connection, provider request, production credential/authority access, package installation,
candidate binary execution, Docker operation, firewall mutation or trust-store change occurred. Source
downloads went to a dedicated scratch directory under `/tmp`; nothing downloaded was executed.
No production rules, installation script, service unit or new diagnostic code is supplied.

## Selection, versions and distribution

Three products were selected: HAProxy for its small TCP inspection/ACL surface, Envoy for its
library-backed TLS listener inspector and original-destination filter, and Suricata for its
maintained inline Netfilter/firewall mode. They represent two buffered TCP relays and an inline
packet enforcement engine. No fourth product was investigated. Generic SNI-only tools, custom
Lua/Wasm TLS parsers, source patches and forks do not close a supported-capability gap within
this task. ECH endpoint support is not the same capability as pass-through ECH denial.

| Candidate | Maintained release checked on assessment date | License, distribution and applicability |
|---|---|---|
| [HAProxy project](https://www.haproxy.org/) / [repository](https://github.com/haproxy/haproxy) | **3.4.9 LTS**, released 26 November 2026, branch supported to 2031-Q2. Also screened newest stable **3.5.0**, released 2 December 2026, supported to 2028-Q1; it has the same decisive raw-inspection gap. | GPL v2 or later core, OpenSSL linking exception; exportable headers have separate LGPL terms, per archive `LICENSE`. Official source archives and project-linked Debian/Ubuntu packaging and container distributions exist. The [Docker Official Image recipe](https://github.com/docker-library/haproxy/blob/master/3.4/Dockerfile) specifies 3.4.9 and the matching source digest. A container binary distribution is documented, not pulled or digest-verified here. Exact 3.4.9/3.5.0 Noble `.deb` availability and execution on Noble are NOT ESTABLISHED; no such package is claimed. |
| [Envoy project](https://www.envoyproxy.io/) / [repository](https://github.com/envoyproxy/envoy) | **v1.40.2**, released 27 October 2026; listed as supported in the [version history](https://www.envoyproxy.io/docs/envoy/latest/version_history/version_history). Release identity is confirmed by the [release record](https://github.com/envoyproxy/envoy/releases/tag/v1.40.2). | [Apache-2.0](https://github.com/envoyproxy/envoy/blob/v1.40.2/LICENSE). The [versioned installation guide](https://www.envoyproxy.io/docs/envoy/v1.40.2/start/install) documents Linux amd64/arm64 images and release static binaries; the standard image uses an Ubuntu base. It explicitly warns that `apt.envoyproxy.io` is not currently maintained. No APT route is recommended. Artifact signatures/digests, Noble runtime compatibility and execution were not validated after source rejection. |
| [Suricata/OISF](https://suricata.io/) / [repository](https://github.com/OISF/suricata) | **suricata-8.0.8**, released 29 October 2026; [release record](https://github.com/OISF/suricata/releases/tag/suricata-8.0.8). | GPL v2, per versioned source notices. Official signed source distribution and OISF PPA packages. The [8.0.8 Ubuntu announcement](https://forum.suricata.io/t/suricata-8-0-8-packages-are-now-available-for-ubuntu-on-ubuntu-ppa-launchpad/6549) explicitly lists **Noble, amd64, NFQUEUE/AFP and Hyperscan**. This establishes a documented applicable binary channel; no package was downloaded or tested. |

HAProxy source acquisition used HTTPS archives plus their official HTTPS SHA256 files, with
local digest equality checked before reading selected members through Python `tarfile`.
This verifies consistency with the publisher checksum, not a separately authenticated release
signature. Archive identities:

| Source archive | SHA256 |
|---|---|
| [haproxy-3.4.9.tar.gz](https://www.haproxy.org/download/3.4/src/haproxy-3.4.9.tar.gz), [checksum](https://www.haproxy.org/download/3.4/src/haproxy-3.4.9.tar.gz.sha256) | `896c55b6029ec2a841617e92a327a335f36a8968e7d51a47eada159673c2f320` |
| [haproxy-3.5.0.tar.gz](https://www.haproxy.org/download/3.5/src/haproxy-3.5.0.tar.gz), [checksum](https://www.haproxy.org/download/3.5/src/haproxy-3.5.0.tar.gz.sha256) | `0b020ef39f9dc4eaa1e27bbb66c857666bbf0564530153fe4adf66fd62924d6c` |

HAProxy stable source was read from these exact archives, rather than assuming corresponding
tags exist in its development GitHub mirror. Envoy and Suricata source references below were
read through the GitHub connector at their exact release tags. Unversioned release indexes and
the image recipe establish maintenance/distribution context only, not parser behavior.

## Version-specific capability screening

Evidence labels throughout: **D — SUPPORTED AND DEMONSTRATED**, requiring actual wire evidence;
**S — SOURCE-SUPPORTED BUT NOT TESTED**; **U — UNSUPPORTED** by the evaluated shipped interface;
**N — NOT ESTABLISHED** within this investigation. N is neither a pass nor proof of universal
technical impossibility. No new candidate receives D. Squid's retained ECH forwarding is a
historically demonstrated failure, not a supported security property.

### HAProxy: reject at raw ClientHello policy boundary

The exact archives' `src/payload.c` registers `req.ssl_sni`, `req.ssl_hello_type`,
`req.ssl_alpn`, `req.ssl_ec_ext`, `req.ssl_st_ext`, cipher/group/signature fetches and version
fetching. There is **no raw ECH-presence or general raw extension-ID-list fetch** in this
registry in either release. `smp_fetch_ssl_hello_sni` walks extensions to SNI and returns
immediately on a host-name match; it neither rejects ECH nor validates every later extension.
The common parser in 3.5.0 does not add that policy capability.

Supported interfaces relevant to a partial solution are `mode tcp`, `tcp-request inspect-delay`,
`tcp-request content accept/reject`, exact `req.ssl_sni` ACLs, `WAIT_END`, `src`, `dst` and
`dst_port`. `dst` exposes the pre-redirection destination on supported Linux conntrack paths.
Paired SNI/destination/source ACLs are therefore source-supported for reviewed address sets.
Automatic DNS-to-policy freshness/failure handling remains additional untested integration.
The [3.4 manual](https://www.haproxy.org/download/3.4/doc/configuration.txt) and
[3.5 manual](https://www.haproxy.org/download/3.5/doc/configuration.txt) document these interfaces;
the archives' matching manuals and implementations were also inspected.

`ssl_fc_extlist_bin` is a real extension-list interface, but `src/ssl_sample.c` obtains it from
`SSL_get_ex_data` on the frontend SSL object, through `smp_fetch_ssl_fc_ext_bin`. It is not a
raw TCP pass-through fetch. The experimental bind `ech` directive makes HAProxy a TLS/ECH
endpoint and requires ECH keys/library support. Neither is a supported peek-and-splice policy
replacement. Using these termination features would cross the unauthorized trust boundary.

**Decision: U for required ECH denial using the supported raw pass-through interfaces.**
Exact visible SNI and original-IP ACLs cannot distinguish the approved plain outer hello from
an approved outer hello carrying opaque ECH. A custom Lua/SPOE/parser path is excluded. No
HAProxy ECH wire failure is claimed; the candidate is rejected from the inspected interfaces.

### Envoy: reject despite a stronger buffered parser

At **v1.40.2**, [`tls_inspector.cc`](https://github.com/envoyproxy/envoy/blob/v1.40.2/source/extensions/filters/listener/tls_inspector/tls_inspector.cc)
uses BoringSSL incrementally. Its certificate-selection callback obtains ALPN, server name,
TLS version and optional fingerprints, then deliberately aborts the local inspection handshake.
`onServername` sets `clienthello_success_`; `getParserState` treats that intentional abort as
successful inspection. This is inspection without completing a TLS-terminating session.
It does **not** export ECH presence or an extension-ID list for an access decision.
Extension enumeration in `writeExtensions` feeds fingerprint generation, which is an explicitly
disallowed substitute here.

The exact [`TlsInspector` proto](https://github.com/envoyproxy/envoy/blob/v1.40.2/api/envoy/extensions/filters/listener/tls_inspector/v3/tls_inspector.proto)
offers JA3/JA4 flags, `initial_read_buffer_size`, `max_client_hello_size` and
`close_connection_on_client_hello_parsing_errors`; it has no ECH-rejection option. The latter
flag can close parsing failures, but a parseable unknown/opaque extension is not automatically
a parsing failure. TLS library ECH support does not establish a pass-through rejection rule.

[`FilterChainMatch.server_names`](https://github.com/envoyproxy/envoy/blob/v1.40.2/api/envoy/config/listener/v3/listener_components.proto)
and [`requested_server_name` / destination/source RBAC](https://github.com/envoyproxy/envoy/blob/v1.40.2/api/envoy/config/rbac/v3/rbac.proto)
can express exact visible-name and address conditions before a raw-buffer TCP proxy forwards.
No permissive fallback chain would be acceptable. The versioned
[original-destination listener filter](https://www.envoyproxy.io/docs/envoy/v1.40.2/configuration/listeners/listener_filters/original_dst_filter)
supports Linux REDIRECT/TPROXY socket metadata. Merely forwarding through `ORIGINAL_DST`
does not validate the name/IP relationship; paired ACLs and trusted DNS lifecycle are still needed.

**Decision: U for required ECH denial through the evaluated standard TLS-inspector/policy
interfaces.** A custom listener/network extension, Wasm parser or upstream patch would be
new intermediary development. No Envoy forwarding experiment or demonstrated ECH bypass is claimed.

### Suricata: reject at rule exposure and pre-forward barrier

At **8.0.8**, [`TLSDecodeHSHelloExtensions`](https://github.com/OISF/suricata/blob/suricata-8.0.8/src/app-layer-ssl.c)
decodes known extensions and advances past others. It also calls `SCTLSHandshakeAddExtension`;
[`rust/src/handshake.rs`](https://github.com/OISF/suricata/blob/suricata-8.0.8/rust/src/handshake.rs)
retains non-GREASE extension IDs for handshake logging and fingerprint-related processing.
Thus claiming Suricata cannot see extension IDs internally would be incorrect. However, the
[`detect-engine-register.c` registry](https://github.com/OISF/suricata/blob/suricata-8.0.8/src/detect-engine-register.c),
[`util-lua-tls.c` API](https://github.com/OISF/suricata/blob/suricata-8.0.8/src/util-lua-tls.c)
and versioned [TLS keyword catalogue](https://docs.suricata.io/en/suricata-8.0.8/rules/tls-keywords.html)
do not establish a direct ECH-present/general extension-ID rule predicate. There is no
ECH-specific decoder event in the inspected `app-layer-ssl.c` event table. A fingerprint rule,
post-event log reaction or custom raw-byte TLS parser is not an acceptable replacement.

`tls.sni` with full-buffer equality constraints and firewall `tls:client_hello_done` hooks
support visible SNI decisions. Netfilter/NFQUEUE supports both host and forwarded traffic in
the [8.0.8 inline guide](https://docs.suricata.io/en/suricata-8.0.8/ips/setting-up-ipsinline-for-linux.html).
This does not make the product a buffered connection relay. The exact
[`firewall-design.rst`](https://github.com/OISF/suricata/blob/suricata-8.0.8/doc/userguide/firewall/firewall-design.rst)
defines per-packet evaluation and explicitly expands auto-accept-before-hello into acceptance
of `tls:client_in_progress`. Earlier segments can therefore receive forwarding verdicts before
the complete hello is classified. Dropping every incomplete segment is not a credible general
solution for legitimate segmented handshakes. Whole-hello retention before any protected TLS
bytes are forwarded is **N**, not established by stream reassembly or later flow dropping.

**Decision: U for direct ECH denial in the evaluated rule interfaces; N for the required
whole-ClientHello forwarding barrier.** Firewall mode is a real capability and was considered,
not dismissed as IDS-only. These gaps eliminate this candidate without a binary test.

## ClientHello completeness and failure handling

| Required case | HAProxy 3.4.9 / 3.5.0 | Envoy v1.40.2 | Suricata 8.0.8 |
|---|---|---|---|
| TCP segmentation | S: stream buffer and repeated content evaluation can wait for more bytes. | S: incremental BoringSSL input and listener pause. | S: TCP stream reassembly; this does not withhold all earlier packet verdicts. |
| TLS-record fragmentation | N for safe complete parsing: raw parser assumes a contiguous handshake after the initial record header; no general multi-record deframing in the inspected fetch path. | S for a library-driven incremental path; adversarial multi-record behavior not demonstrated. | Parser/reassembly exists; complete pre-forward barrier N. |
| Incomplete/oversized hello, timeout | Explicit final rejection is necessary: inspection timeout alone defaults to passing unmatched content. Buffer-full/connection-end can end inspection early. | S: bounded hello size (default/maximum 16 KiB), parse-error close flag; listener timeout closes unless continuation is enabled. | Resource/depth/queue/parser exception policies must be fail-closed; earlier accepted bytes are not recalled. |
| Malformed extensions | SNI fetch returns before checking later extensions; SNI success is not whole-extension validation. | Parse-error closure is supported; complete adversarial coverage N, and valid ECH still lacks a policy hook. | Length/SNI decoder events exist; reliable ECH rejection is not implied by them. |
| Approved outer SNI plus opaque ECH | U: no suitable raw policy field. | U: no ECH metadata/predicate from standard inspector. | U: internal IDs/logging are not the required direct rule predicate. |

Envoy timeout semantics come from the version-matched
[`Listener` proto](https://github.com/envoyproxy/envoy/blob/v1.40.2/api/envoy/config/listener/v3/listener.proto):
`listener_filters_timeout` defaults to 15 seconds and
`continue_on_listener_filters_timeout` defaults false. Parsing-error closure defaults false
and would have to be enabled on a protected TLS-only listener. None of these source-supported
controls is reported as an executed configuration check.

For all candidates, a visible approved SNI would distinguish ordinary other names on the same
IP only within the visible-name boundary. Rejecting current ECH extension `0xfe0d` must include
opaque and GREASE offers whose inner name cannot be verified; successful server negotiation is
not required to trigger denial. Unknown-extension tolerance, absent ECH keys or a later server
rejection cannot be treated as filter denial. [RFC 9849](https://www.rfc-editor.org/rfc/rfc9849.html)
explains the outer/inner distinction. No decrypt-and-reencrypt solution was evaluated.

## Guest integration feasibility and application compatibility

The accepted Stage 1 findings remain Ubuntu 24.04.5, iptables 1.8.10/nf_tables, Docker CE
29.10.0 **iptables driver**, existing empty DOCKER-USER chains, Tailscale `tailscale0`/table 52,
Azure DNS `168.63.129.16`, active Linux Agent recovery, two vCPUs and nominal 8 GiB. IPv4 host
OUTPUT and all IPv6 filter defaults were ACCEPT; lack of an IPv6 default route was not a deny
policy. No PolyMind project network existed during inspection. These facts are reused, not
new observations or enforcement passes.

| Boundary | Credible source-level integration direction; no implementation or operational acceptance |
|---|---|
| Host and Docker paths | HAProxy/Envoy could use Linux interception, with host OUTPUT and container pre-NAT paths plus DOCKER-USER denial. Suricata could queue host and forwarded paths through NFQUEUE. None requires switching Docker to native nftables. Post-interception traffic can enter host INPUT rather than DOCKER-USER; protected listener access needs its own controls. |
| API/UI attribution | Compose attaches both to a shared `egress` network and uses UID10001 for both. Network membership or the shared numeric UID alone cannot distinguish them. Future enforcement needs root-controlled stable source/interface/mark attribution before NAT, recreation handling and protection against spoofing/unauthorized listener use. HAProxy `src`, Envoy source ranges/RBAC and Suricata flow tuples offer inputs; trusted actual workload binding is N. Never trust a client-supplied PROXY header. |
| Name/IP binding | HAProxy `dst` or Envoy restored original destination can be combined with exact-name ACLs; Suricata rules can constrain the original flow destination without proxy NAT. Fixed reviewed name/IP pairs are S; automatic DNS rotation, TTL expiry, resolution failures, aliases and private/link-local rejection are N. A DNS/SNI mismatch must deny, not silently retarget. |
| Enforcement identity/bypass | A root-custodied service/configuration and dedicated protected service identity are needed. For a relay, exempt only its upstream sockets from redirection; applications must not acquire that identity or use the bypass. NFQUEUE needs tightly scoped privileged queue access and no queue-bypass/fail-open mode. Root remains trusted. No direct application TCP443 fallback is acceptable. |
| Destination separation | Only API may reach the exact approved Foundry F. API/UI get their separately approved identity dependencies; no suffix-wide Foundry grant. Gateway/Redis/Chroma retain internal-only networks and no direct Internet lane. Preserve API/UI/data-service communication and private loopback gateway ingress. Actual F is neither guessed nor read from private configuration. |
| API client behavior | `OIDCVerifier._fetch` explicitly creates `httpx.Client(..., trust_env=False)` at identity.py:86. Environment proxy variables cannot force this traffic. Transparent enforcement avoids changing the provider/application contract; no environment-variable-only recommendation is made. |
| Alternate protocols | Both IP families and alternate interfaces/routes need forcing/denial. Keep only approved resolver TCP/UDP53 paths, including Docker embedded DNS/host forwarding. Deny unapproved DNS, DoT TCP853 and QUIC/UDP443; DoH is still encrypted HTTPS and must not gain an extra allowed destination. DNS sets alone are not shared-IP hostname enforcement. |
| Private management/platform/recovery | Preserve private SSH/approved overlay, required Tailscale control/DERP HTTPS, Azure DNS, WireServer TCP80/32526, actual DHCP and PHC0 clock operation. Tailscale and Linux Agent are not a broad direct-443 escape. Exact Run Command handler/result HTTPS dependencies and fresh recovery after restrictions remain N; historical root recovery success is not proof under new rules. |
| Startup/outage/rollback | Root-controlled persistent deny/forcing policy must precede application startup; filter failure must not remove it. Suricata needs drop behavior on absent/full queues and resource/parser failures. Docker/Tailscale rule changes and restarts must not bypass enforcement. A future accepted product needs reviewed ordering, timed scoped rollback, independent Run Command and fresh SSH/reboot/outage tests. No units/rules are generated for rejected products. |

These are architectural integration options, not a validated full solution. The mandatory TLS
gaps prevent progressing to actual host/container integration, persistence or recovery testing.
No claim is made that any product alone manages trusted DNS state or Docker identity lifecycle.

## Comparative decision

The S/U/N labels above apply to capabilities, not weighted scores. One mandatory failure is
sufficient to reject. Resource numbers are **unmeasured planning reserves** for a small ruleset
and low connection count, not measured RSS, limits or a capacity guarantee on this VM.

| Criterion | HAProxy | Envoy Proxy | Suricata |
|---|---|---|---|
| Maintained release | 3.4.9 LTS; 3.5.0 cross-screen | v1.40.2 | 8.0.8 |
| Exact hostname enforcement | S: exact visible `req.ssl_sni`; inner name unverifiable | S: exact visible server-name/RBAC match | S: `tls.sni` full-buffer match at parsed hook |
| Missing SNI rejection | S: explicit allow-complete-name/final deny | S: no matching/fallback chain, parse-error close | S at completed hook with default drop; earlier segments caveat |
| ECH rejection | **U: raw policy field absent** | **U: inspector ECH policy field absent** | **U: direct rule predicate absent in evaluated interfaces** |
| Original-destination binding | S static name/IP/source pairs via `dst`; DNS lifecycle N | S restored address plus paired RBAC; DNS lifecycle N | S tuple/address restrictions; dynamic binding N |
| Transparent enforcement | S Linux interception; full TLS contract fails | S REDIRECT/TPROXY + raw TCP; full TLS contract fails | S NFQUEUE inline; full-hello forwarding barrier N |
| Docker compatibility | S possible in existing backend; actual attribution/bypass N | S possible in existing backend; actual attribution/bypass N | S NFQUEUE paths; actual attribution/bypass N |
| No TLS decryption | S in TCP mode | S TLS inspector plus raw-buffer TCP proxy | S inline TLS metadata inspection |
| No trust-store modification | S in that mode | S in that mode | S in that mode |
| Experimental evidence | None; source-screen rejected | None; source-screen rejected | None; source-screen rejected |
| Operational complexity | Moderate: relay, DNS policy, identity/firewall lifecycle | Higher: listener/RBAC/cluster configuration, release/base-image updates, DNS/firewall lifecycle | Higher: queue hooks, parser/exception policies, rule states, tuning and continuous inline processing |
| Estimated additional resource requirements | Reserve 64–256 MiB; CPU for hello parsing and stream copies, unbenchmarked | Reserve 128–512 MiB with constrained worker count; parsing, event workers and stream-copy CPU, unbenchmarked | Reserve 512 MiB–1 GiB; continuous packet/reassembly/rule CPU, greatest contention concern on two vCPUs, unbenchmarked |
| Additional recurring software/service cost | 0 mandatory license/service fee | 0 mandatory license/service fee | 0 mandatory license/service fee |
| Overall decision | Reject for this requirement | Reject for this requirement | Reject for this requirement |

No resize is recommended. Existing app service caps already total 5.625 GiB and exceed two
vCPUs in aggregate CPU caps; they are not observed usage. Suricata's versioned
[`suricata.yaml.in`](https://github.com/OISF/suricata/blob/suricata-8.0.8/suricata.yaml.in)
includes flow 128 MiB, stream 64 MiB and reassembly 256 MiB memcaps, before other tables/engine
overhead. Memcaps are ceilings rather than allocated RSS. Relay memory scales with buffered
connections, especially incomplete hellos; all estimates require later concurrency/outage
measurement if a qualifying design is separately authorized.

HAProxy's recipe uses standard Linux/glibc, OpenSSL, PCRE2 and Lua build options; raw TCP
screening does not require adding these to the application image. Envoy prebuilt releases
bundle their TLS/extension stack, avoiding a local Bazel build. Suricata's packaged NFQUEUE,
Hyperscan and stream engine add more operating dependencies. No GPU, model runtime or additional
cloud service is needed by any candidate. For HAProxy, the deployer must choose and track the actual package
or container maintainer and supported branch. Envoy requires upstream release/base-image
tracking rather than the unmaintained APT channel. Suricata requires OISF/PPA security updates
and separate policy/rule review. All require a named local security-update owner, regression
checks and endpoint-policy maintenance. Zero license fees do not mean zero operator effort or
zero existing VM/NAT/disk/bandwidth charges.

## Experiment decision and evidence limitations

**Zero new package/binary experiments, wire probes or runtime tests were performed.** The
prompt conditions an experiment on surviving source screening; none did. Installing or
executing one merely to reproduce its visible-SNI routing would not establish the missing
supported ECH policy. No fixture, positive control, syntax check or runtime failure is invented.
No additional diagnostic code is retained. The existing Squid contract remains byte-for-byte
unchanged, including its mandatory failing ECH assertion.

The evidence supports rejection of the evaluated interfaces/releases, not universal technical
impossibility. Unreviewed modules/products and future releases are outside this bounded result.
No new candidate has demonstrated the seven required experiment cases. Linux/Docker, dynamic
DNS, hostile fragmentation, startup/outage and management/recovery acceptance remain untested.
Documentation of binary channels is not downloaded-artifact verification. Initial sandbox DNS
restrictions were resolved using the execution approval mechanism for public HAProxy source
acquisition; no unresolved environmental limitation prevents this negative conclusion.

All pass-through approaches leave TLS between client and origin and rely on clients retaining
their original certificate/hostname validation. They do not enforce it against a malicious
client. Encrypted HTTP Host/`:authority`, tenant, URL, credentials and domain-fronting behavior remain opaque.
Even perfect SNI and original-IP checks cannot eliminate domain fronting through an approved
shared service or ensure every application action inside that service is approved. No source
finding or passing metadata property is presented as eliminating these limitations.

## Recommendation, effort and subsequent authority

**Retain the requirements and defer B03.** Keep the VM deallocated and do not install any
screened candidate. This is a concluded assessment with a security decision required, not a
request for another guest inspection or an automatically continuing research campaign.

| Operator decision path | Consequence and rough effort estimate; no authorization inferred |
|---|---|
| Retain requirements / defer B03 — recommended | About 30–60 minutes for operator/security review and custody of this result; zero VM uptime or installation effort for this task, no new running component or recurring maintenance. Gate A remains blocked. A future mechanism requires a new bounded release/capability assessment and the complete isolated seven-case experiment before integration. There is no defensible delivery date for an unidentified mechanism. |
| Separately assess Squid TLS inspection | About 4–8 engineering hours for an initial isolated trust/compatibility assessment, not deployment. Requires explicit permission for TLS termination/decryption, interception CA/key custody, exact client trust changes and credential/payload visibility/retention. Pinning, Tailscale, ECH and identity/provider compatibility could still fail. The prior report's configuration direction is not an experimentally validated solution. Subsequent implementation/operations must be estimated after that assessment. |
| Explicitly lower destination assurance | About 1–2 hours to define and approve revised semantics; provisionally 1–3 engineering days for a bounded design, offline tests and later authorized integration, depending on retained controls. IP/DNS or visible-SNI-only controls have specific shared-IP/ECH/domain-fronting gaps. This requires an explicit security-policy change; relabeling current B03 as passed is not permitted. |

These are planning estimates, not measured work durations, spending grants or promises that an
alternative will qualify. No automatic path was selected for implementation. New Azure work
still needs a fresh scoped A1/A2 window, cost/closure reserve, exact reviewed changes and
independent recovery/rollback authority. The closed Stage 1 authorization is not reused for
mutations. Provider/data, financial and final execution permissions remain separate and unissued
by this assessment. Accepted financial guardrails and application/provider architecture are unchanged.

## Review, validation and exact change inventory

Assessment self-review traced each conclusion to versioned source and distinguished raw
inspection from TLS endpoint features, internal extension storage from policy exposure,
original-destination retrieval from DNS binding, and reassembly from pre-forward withholding.
It explicitly accounted for the newer HAProxy 3.5.0 release, Suricata firewall mode and its
internal extension list. No missing experiment was represented as a demonstrated security
failure. No candidate survives the mandatory screen.

A separate security/pre-commit review covered trust-boundary changes, default-pass timeout
behavior, malformed-tail/fragmentation risks, API proxy incompatibility, shared container UIDs,
protected listener bypass, recovery dependencies and encrypted-authority limits. The complete
two-file additions were reviewed for secrets/private keys, real environment files, private
paths, debug/temporary/generated artifacts, introduced TODOs, dependencies, unrelated changes,
broken local links and unintended API changes. No such content or implementation changes remain.

| Verification actually performed | Result |
|---|---|
| Baseline and exact working-tree inventory | Expected master HEAD; clean initially; only the two additions below finally; nothing staged. |
| Source-reference consistency | Release-tagged Envoy/Suricata interfaces inspected; exact HAProxy archives/manuals and official checksum equality checked. Final source references match the assessed interfaces/releases. |
| Documentation references | All eight local Markdown links resolve; changed-file inventory and retained statuses agree with this prompt. |
| Whitespace / complete additions | `git diff --check` and explicit checks of both untracked files passed; full additions inspected separately because tracked diff omits them. |
| New diagnostic tests/configuration syntax | Not applicable: no diagnostic code or configuration added, no candidate survived screening. |
| Full pytest/compile/build/Compose checks | Not run for these Markdown-only additions; no unrelated regression campaign or replay of Squid/WP1/WP2 evidence. |

Exact changed-file inventory:

- `docs/codex/prompts/phase_19b_wp3_b03_alternative_feasibility_assessment.md` — clean supplied prompt.
- `docs/codex/reports/phase_19b_wp3_b03_alternative_feasibility_assessment.md` — this comparative assessment and decision.

Final `git status --short`:

```text
?? docs/codex/prompts/phase_19b_wp3_b03_alternative_feasibility_assessment.md
?? docs/codex/reports/phase_19b_wp3_b03_alternative_feasibility_assessment.md
```

`git status` reports `master`, up to date with the local `origin/master` reference, two untracked
files and nothing staged. **`git diff --stat` is empty** because both files are untracked;
the added contents were reviewed with `git diff --no-index /dev/null <file>`.
No staging, commit, push or remote-state modification occurred.

| Preserved project status | Value |
|---|---|
| Phase 19A | COMPLETE |
| Phase 19B | ACTIVE |
| WP1/WP2 | COMPLETE |
| WP3 | ACTIVE |
| B03 operational enforcement | UNRESOLVED |
| Operational Gate A | BLOCKED |
| WP4 | NOT_STARTED |
| Phase 19C | NOT_STARTED |
| Azure VM | DEALLOCATED — operator-confirmed; no new query |

This offline assessment closes only the bounded alternative investigation. It grants no
implementation, deployment, gate closure or next-phase start.
