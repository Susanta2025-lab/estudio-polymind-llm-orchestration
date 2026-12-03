# Phase 19B WP2 — protected configuration assembly and custodian handoff

## Consolidated handoff — 2 December 2026

The accepted simplified roadmap uses **one primary offline entry point**:

```bash
python -I -B scripts/phase19_wp2_prepare.py --review
python -I -B scripts/phase19_wp2_prepare.py
```

These commands are a future operator handoff, **not authorization to run actual inputs**.
First review the [implementation report](../codex/reports/phase_19b_wp2_consolidated_offline_preparation.md)
and obtain separate explicit authorization for the exact input/output allowlist, current
quiescent obligations, custodians, encryption and publication. Use a private non-root Linux
TTY, no recording/tracing, outside Git, `/mnt` and shared temporary directories. The project
Python/dependencies, libseccomp, trusted GPG/OpenSSL and native Python 3.11+ must already
exist. On the existing project Python 3.10, native TOML validation uses the installed OS
`/usr/bin/python3` (3.11+), resolved and checked through the unchanged receiver. No install,
application startup, lock, authority, account query or provider readiness probe is involved.

Compare `--review` with the independently reviewed code identity in the report; do not
approve the command's own output as its independent reference. The command pins exact
reviewed procedure bytes and baseline `cc17bd846dc2d3b31a4d0842e36a1cf620b1cc2c`.
Only the named engineering change set is allowed; staged, unrelated or changed unreviewed
code is rejected. After a later commit, obtain a reviewed baseline update rather than
substituting any current HEAD. Kernel network denial precedes all application imports and
private reads and is inherited by GPG/native Python children.

Use the existing private editor to assemble **one input mapping**, mode 0600 under an
operator-owned 0700 directory. It contains paths/accepted references and policy inputs,
never passwords, secret values or signing keys. Every path below is required; replace the
illustrative placeholders locally. The separately reviewed mapping SHA-256 is requested
once, with its path, in the hidden terminal. It is an input specification, not a new
integrity register. Keep existing source/fragment/public-key references and artifact custody.

Prepare the mapping in the existing private editor using the following records. Reuse an
already prepared mapping; change only the missing fields or the coordinator credential
entries described below. Do not rediscover paths, bootstrap identity, reissue SourceApproval,
rehash the historical marker inventory or regenerate credentials to fill placeholders.

| Mapping fields | Existing input to reuse / genuinely missing input to supply |
|---|---|
| `source_package`, `source_register` | Completed WP2.1 two-file package and its separately retained reference. No new source or approval. |
| `fragment`, `fragment_register`, `accepted_enrollment` | Completed enrollment fragment and accepted continuity reference. Copy the existing `enrollment` array (issuer, tenant, subject) after matching that reference; reuse the previously accepted tuple, not a new token/login or canonical-owner reconstruction. |
| `history`, `management` | The three already diagnosed authoritative paths, original retained `management.json` and approved subscription. Keep interrupted workspaces intact; no recovery rerun or management acquisition. |
| `trust.file`, `trust.reference`, `trust.public_der_sha256`, `trust.replay_directory` | Existing public trust and independently retained WP1 public-key reference. Use the accepted **public DER** fingerprint, not the PEM-file hash or a fresh self-reference. Copy the unchanged replay-directory metadata from the accepted trust record; do not open its markers or signer private key. |
| `revocations` | Reuse the custodian's accepted UUID inventory/reference if available. If absent or no longer authoritative, the **missing input is a current completeness/no-known-compromise finding, named custodian and genuine acceptance reference**. Do not infer `[]` from empty inspected paths; do not create a new revocation framework/register. |
| Credential `metadata` (producer/single-custodian mode only) | Reuse approved plaintext hashes and native revision/TLS public material from existing artifact custody/descriptors. The small JSON wrapper may still need creating once; its exact schema is below. If a trusted digest is genuinely missing, the authorized producer obtains and independently accepts it once. Do not invent it or change the cookie/key/ciphertext. Coordinator-only mappings need no metadata. |
| `finance.source_reference`, `history_reference`, change/exclusivity findings | Reuse retained provider-pricing and continuity/consumer decisions. Supply only the actual current change review/exclusive-use finding; no invoice-rate search. |
| `finance.current_period_exposure`, `other_allocations` | Use the latest accepted exposure/coordination records and conservative known bounds for all consumers. Historical passing diagnostics and an empty billing response do **not** establish current exposure. If no bounded figure is established, that financial-custodian input is genuinely missing; do not guess zero. The driver reads current ledger expenditure and checks it against the declaration **before Decision L**. |
| `known_history_reserve`, `uncertain_exposure` | The proposed EUR 0.10 historical reserve covers the retained historical total/difference only if actual history still fits. The driver adds it to `other_allocations`; do not include it there a second time. Do not count this proposal's EUR 0.50 as another allocation. Unknown execution/unbounded exposure still stops preparation. |
| Outputs, `settings_overrides` | Choose new disjoint private output locations. `{}` reuses accepted inert Settings defaults; do not reconstruct every unchanged field. Actual effective configuration/manifest will be available for review. |

All actual values stay in the private operator environment. Obtain independent review of
the completed mapping and retain its accepted SHA-256 using the existing approval custody.
File permissions remain 0600 under operator-owned 0700 directories; no actual input is
prepared or inspected by Codex.

```json
{
  "version": "phase19-wp2-inputs/1",
  "output": "/PRIVATE/new-wp2-output",
  "financial_reference_output": "/PRIVATE/new-financial-reference",
  "source_package": "/PRIVATE/existing-wp21-source-package",
  "fragment": "/PRIVATE/existing-fragment.json",
  "source_register": "/PRIVATE/existing-wp21-reference",
  "fragment_register": "/PRIVATE/existing-fragment-reference",
  "accepted_enrollment": ["ACCEPTED_ISSUER", "ACCEPTED_TENANT", "ACCEPTED_SUBJECT"],
  "history": {
    "security": "/PRIVATE/existing/security.sqlite",
    "governance": "/PRIVATE/existing/governance.sqlite",
    "admission": "/PRIVATE/existing/admission.sqlite"
  },
  "management": {"file": "/PRIVATE/retained/management.json", "subscription": "ACCEPTED_SUBSCRIPTION_UUID"},
  "trust": {
    "file": "/PRIVATE/existing-public-trust.json",
    "reference": "/PRIVATE/existing-independent-public-reference",
    "public_der_sha256": "EXISTING_ACCEPTED_DER_SHA256",
    "replay_directory": "EXACT_EXISTING_REPLAY_DIRECTORY_METADATA"
  },
  "revocations": {
    "file": "/PRIVATE/custodian-revoked.json", "accepted": [],
    "complete": true, "no_known_compromise": true,
    "custodian": "ACTUAL_CUSTODIAN", "acceptance_reference": "ACTUAL_REVIEW_REFERENCE"
  },
  "settings_overrides": {},
  "finance": {
    "source_url": "https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/introducing-openai%E2%80%99s-gpt-5-4-mini-and-gpt-5-4-nano-for-low-latency-ai/4500569",
    "source_reference": "ACTUAL_RETAINED_QUOTE_REFERENCE", "known_material_change": false,
    "deployment_and_quota_unchanged": true,
    "exclusive_use_confirmed": true, "history_reference": "ACTUAL_CONTINUITY_REFERENCE",
    "current_period_exposure": "ENTER_ACTUAL_CONSERVATIVE_VALUE",
    "other_allocations": "ENTER_ACTUAL_CONSERVATIVE_VALUE",
    "uncertain_exposure": "0", "known_history_reserve": "0.10"
  },
  "credential_custody": "single_authorized_custodian",
  "credentials": {
    "provider": {"metadata": "/PRIVATE/provider-metadata.json", "plaintext": "/PRIVATE/approved-provider-source", "output": "/PRIVATE/provider-handoff"},
    "streamlit": {"metadata": "/PRIVATE/streamlit-metadata.json", "ciphertext": "/PRIVATE/original-native.gpg", "output": "/PRIVATE/streamlit-handoff"},
    "tls-pair": {"metadata": "/PRIVATE/tls-metadata.json", "plaintext": "/PRIVATE/approved-tls-envelope", "output": "/PRIVATE/tls-handoff"}
  }
}
```

All outputs must be separate, disjoint private directories outside every input domain.
Do not put real historical databases or the enrollment fragment into deployment outputs.
The two existing source/fragment references may name the same file. For `revocations`,
`accepted=[]`/completeness/no-known-compromise are examples only: supply the authoritative
inventory and genuine custodian finding; unknown revocation status stops preparation.
`uncertain_exposure=0` is permissible only after unknown execution/missing usage/active
obligations are excluded. Explicit cross-domain exposure/exclusivity remains required.
The EUR 0.10 historical reserve is a proposal, increased if actual history requires it;
the recorded cost difference remains unresolved. No value above is financial acceptance.
`deployment_and_quota_unchanged` requires genuine custodian change review of retained
target/allocation evidence, not an age-based assertion of unused capacity. A known change
or uncertain change history stops this offline lane; it never broadens into management
acquisition. Headroom and the seven-call production forecast are in the private Decision L
proposal before any acceptance is requested.

For each producer/single-custodian credential, metadata wraps existing trusted plaintext provenance as JSON
`{"plaintext_sha256":"ACCEPTED_SHA256","extra":{...}}`. `extra` is exactly `{}` for
provider, `{"revision":"original"}` or `{"revision":"renewed"}` for Streamlit, and exactly
`certificate_sha256`, `ca_pem`, `crl_pem` for TLS, under the unchanged receiver contract.
Use **either** an existing `ciphertext` path **or** an explicitly authorized `plaintext`
source. Original native OIDC must reuse the original ciphertext/516-byte plaintext and
474-byte ciphertext contract; never renew merely to fit preparation. Approved provider/TLS
plaintext already in custodian custody is read only in that artifact's scope, encrypted
with GPG AES-256, decrypted in memory and validated. Nothing writes decoded plaintext;
encrypted inputs are never overwritten, and passphrases use `/dev/tty`, never argv/env.
An artifact's output contains its descriptor, candidate review and isolated GPG home; new
encryption also produces `ciphertext.gpg`. Retain partials; GPG agents are stopped after use.

If custodians differ, each producer uses the same entry point with `--artifact provider`,
`--artifact streamlit` or `--artifact tls-pair` and a minimal mapping containing only
`version` and that artifact's producer entry under `credentials`. Producer entries still
need `metadata` and either their existing ciphertext or approved plaintext source.

For the **coordinator**, replace only `credential_custody` and `credentials` in the full
mapping with this exact minimal shape; all other coordinator fields remain as above:

```json
{
  "credential_custody": "separate_custodians",
  "credentials": {
    "provider": {
      "output": "/PRIVATE/provider-handoff",
      "ciphertext": "/PRIVATE/approved-ciphertexts/provider.gpg",
      "accepted_descriptor_sha256": "INDEPENDENTLY_ACCEPTED_FINAL_PROVIDER_DESCRIPTOR_SHA256"
    },
    "streamlit": {
      "output": "/PRIVATE/streamlit-handoff",
      "ciphertext": "/PRIVATE/approved-ciphertexts/original-native.gpg",
      "accepted_descriptor_sha256": "INDEPENDENTLY_ACCEPTED_FINAL_STREAMLIT_DESCRIPTOR_SHA256"
    },
    "tls-pair": {
      "output": "/PRIVATE/tls-handoff",
      "ciphertext": "/PRIVATE/approved-ciphertexts/tls-pair.gpg",
      "accepted_descriptor_sha256": "INDEPENDENTLY_ACCEPTED_FINAL_TLS_DESCRIPTOR_SHA256"
    }
  }
}
```

`output/descriptor.json` must already be independently accepted and available through the
existing authorized custody handoff. Its hash is the **final descriptor's** SHA-256,
including the genuine `approval_reference`, not the ciphertext hash or `review-TYPE.json`
candidate hash. Reuse that accepted fingerprint; no additional integrity register is needed.
The coordinator requires neither `metadata` nor `plaintext` and decrypts no producer secret.

An explicit `ciphertext` path is mandatory and must lie **outside every output directory**,
including its own artifact output. A generated `output/ciphertext.gpg` cannot be used there
directly. Keep it intact and use the existing authorized custody process to copy its exact
approved encrypted bytes to a separate private input directory such as
`/PRIVATE/approved-ciphertexts`. Preserve 0600/single-link files, 0700 parents and accepted
digests; do not hard-link, move/delete the original or re-encrypt it. Existing original
ciphertext already in an external approved location needs no extra copy. Omitting ciphertext
or substituting a plaintext path stops mapping validation; path isolation is unchanged.

The ordered checkpoints in the **same 90-minute bounded session** are: current read-only
continuity/obligations; one owner-bound plan; **Decision L**; runtime/public trust review;
three artifact-specific independent acceptances; integrated closure. Review files are
private candidates named `review-DECISION_L.json`, `review-RUNTIME_TRUST.json`, each
artifact's `review-TYPE.json`, and `review-CLOSURE.json`. At each checkpoint the responsible
reviewer supplies its exact independently accepted SHA-256 and genuine reference, followed
by explicit `ACCEPT AND PUBLISH LABEL`. Do not copy the candidate's hash without review.
The implementation never approves on silence or generates an approval reference.
Before Decision L, the private proposal includes the complete deterministic financial
bounds, including `local_current_period_settled` versus `declared_current_period_exposure`.
Underdeclared exposure fails before an acceptance prompt. Publication repeats the same
checks for changes/expiry; it does not skip genuine failures discovered later.

While the RUNTIME_TRUST prompt is waiting, open `output/review-RUNTIME_TRUST.json` in the
existing private editor. `runtime_candidates["configuration.json"]` and
`runtime_candidates["manifest.json"]` contain the **complete actual candidate values**, alongside
their `runtime` fingerprints. Review those values, disabled execution/empty approvals/Chat
and cross-bindings before supplying the independently accepted review digest/reference and
`ACCEPT AND PUBLISH RUNTIME_TRUST`. No runtime files are published before that acceptance;
the values are private 0600 candidate data and are never printed to the terminal.

Decision L proposes USD 0.75/4.50 per million uncached input/output tokens, assumed
EUR 1.10/USD and 25% price uncertainty, giving EUR 1.03125/6.1875 per million. Seven-call
capacity is **EUR 0.30916875**, five intended calls **EUR 0.22089375**. Both owner and tenant
receive the same proposed **EUR 0.50** cap (not additive), with **EUR 0.19083125** model
headroom. Proposed 23% tax allowance EUR 0.115 plus network EUR 0.10 gives EUR 0.715;
infrastructure is excluded and needs A1 authority. Known history reserve, other allocations
and current exposure are also counted under the same EUR 5; no second allowance. The
catalog/settlements are labelled prospective estimates, valid at most seven days with
explicit change/stop conditions. This option supersedes unconditional invoice/December FX
proof in the historical financial procedure; the invoice-evidence option remains supported.

The output contains the existing eight-file financial package, the two-file runtime and
public-verification sets, object-only plan, pinned Compose inputs/copy and `closure.json`
referencing genuine acceptances. The financial publisher retains its existing separate
reference/readback; there is no additional integrity register. Effective Settings include
accepted inert defaults materialized once, while security/provider/path/profile/resource
values are reviewed together. Initial execution is false, approvals empty and Chat null.

On a later non-destructive failure, stop and inspect the fixed sanitized stage/next-check
hint. After renewed explicit authorization, rerun the same command/mapping/output: completed
plan objects and exact published sets are verified/reused without replacement. Any pending,
two-link, changed-input, incomplete or mismatching set remains preserved and requires
private reconciliation; the command never cleans up and retries. No blanket management
observation expiry applies; recorded acquisition times stay historical. Current obligations
and the final paid-use currency checks cannot be replaced by old management observations.

Allow **45–75 minutes active operator/reviewer effort**, within a 90-minute maximum;
slow independent review is a reason to stop and resume, not auto-extend. Typical launches:
3 (review, private mapping edit, primary command); separate custodians/metadata preparation
usually 6–9, excluding reviewers' editor actions and a genuine failure/reconciliation.
Output acceptance is offline preparation only. WP3 activation/provisioning and all paid
permissions/source/model-spend approvals remain separately authorized future actions.

30 November 2026. **Preparation only; actual-record actions below are PENDING_OPERATOR.**
[Stage 1 evidence](../codex/reports/phase_19b_wp2_stage_1_protected_configuration_preparation.md).
This supplements, without replacing, the existing [source procedure](phase_19_owner_bound_source_approval_preparation.md)
and [credential procedure](phase_19_secure_credential_transfer.md). No production code,
receiver, authority lifecycle, security policy or deployment topology changes.

## 1. One dependency-ordered decision packet

Review the exact baseline `3dff0234f48cb50dc9c3d998f6bc8f811d7381d0`, this document's
uncommitted changes and test evidence before authorizing any confidential local procedure.
Record the reviewed procedure identities independently. Use a trusted non-root private
Linux operator terminal with no tracing/recording, existing installed dependencies, no
network, no operational dotenv, no live authorities or production runtime. Create no new
identity authentication. Record privately a named custodian, exact input allowlist, separate
output directories, authorized start/deadline and closure/retention arrangements. Check the
deadline before reads, before publication and after readback. A late result is uncertain.

| Order / accountable role | Already accepted | Still required before affected action |
|---|---|---|
| 1 — operator/source owner | WP1 A/C: exact fictional source, rights/privacy/processing and retained nonpersonal class | Authorize source issuance and approved fragment/continuity-reference read; genuine rights-reference, actual aware decision time, explicitly chosen expiry/use window, retention review date/responsible reviewer, exact approver authority and independently accepted tuple. Allocate source/approval/document IDs only then. |
| 2 — identity custodian | WP1 E/G: existing fragment and forward checkpoint; exact historical registration MATCH | Authorize only those fragment/reference/accepted-identity records; confirm continued custody/no known relevant change. No original token/candidate/bootstrap. Confidentially compare, derive Scope and preserve inputs. |
| 3 — financial custodian | WP1 D/F: dedicated domain, aggregate EUR 5, history preserved | Approve applicable catalog and provenance/date/FX/reasoning/tax/network/fixed-cost exclusions; refresh/accept historical obligations and differences, all consumers, exclusivity interval and prospective allocation for BOTH owner and tenant. Approve ordinary QuotaPolicy with no evaluation overlay, or stop for separately reviewed alternative. Approve exact provider key and unchanged admission policy. |
| 4 — runtime operator | Target endpoint/header and existing architecture | Approve every Settings field, four logical roles, transport/resource/retention values, explicit profiles and source-derived plan. No inherited defaults or production constructor. |
| 5 — independent execution/security custodian | WP1 H/I: public RSA reference, no known compromise/revocation, 12 historical markers | Authorize exact public trust/reference reads and separate Phase 19 public record; accept complete authoritative permission-revocation inventory and security continuity, designate updater/emergency suspender. No signer-key access or marker write. |
| 6 — each artifact custodian plus independent approver | Existing encrypted native TOML, TLS pair and credential source custody | Artifact-specific confidential read/decryption/envelope/encryption authorization; trusted independent reference provenance, actual sizes/digests and independent descriptor approval for each type. Provider source is not to be discovered from `.env`. |
| 7 — package reviewer | Existing five-service/image/destination decisions | Accept nonsecret Compose inputs and pinned operational copy; independently reconcile separate custody inventories/readbacks; return sanitized status. This is not Stage 2 final acceptance or provisioning authority. |

The operator may hold several roles only where the accepted policy permits it; an artifact
producer's matching hashes do not independently approve their descriptor. Financial and
execution approvals remain distinct. Do not send private inputs, paths, hashes or records
to Codex. Return only check names/outcomes, evidence class, reviewed public revision, session
closure and remaining conditions. No inferred approval from silence or elapsed time.

## 2. Source package: use the existing procedure unchanged

The committed source guide SHA-256 is
`025d89bf7091eb31b3059a9bc796c493ff4277fe1d18887ae801ff2da4a2f03e`.
Its complete Python block remains the sole source preparation implementation. Its baseline
predates this reviewed documentation checkpoint; explicitly accept the newer checkpoint.
Save its exact block privately as specified there. Use its duplicate-rejecting `record`,
`fragment`, `validate_source`, `prepare`, hidden prompts and fixed source-only publisher.
The full source decision follows production `SourceApproval`, including the genuine
`rights_reference`, canonical `approved_by`, current approval window and null retained digest.
Record retention/review and decision provenance separately; the model has no review-date field.

The exact two-file package is `<approved-source-sha256>` plus `source-approval.json`.
Require the existing safe `directory/read_private/regular` contracts, 0700 directories,
0600 regular/single-link files, safe ancestors, bounded reads, immutable bytes, exclusive
publication, file/directory fsync and final readback. No atomic pair claim. Preserve every
pending/partial/two-link/uncertain result for private reconciliation; never delete and retry.
Do not repurpose its fixed `publish` function for runtime or trust records.

## 3. Explicit runtime assembly and pure validation

Operator assembly inputs are the verified enrollment fragment, its separately trusted
forward checksum/reference and exact accepted tuple; the completed source package; fully
approved Settings mapping; approved managed/analysis/planning components; independently
accepted financial/catalog/admission/key references; and public trust/revocation inputs.
All are confidential local records, even where individual schema fields are nonsecret.

Import safety matters: `config.settings` normally constructs a singleton and reads `.env`.
Use a fresh operator process, clear inherited application configuration before imports and
set `DOCUMENTS_PROFILE=synthetic` **only to suppress singleton dotenv loading**. The actual
mapping must explicitly set `DOCUMENTS_PROFILE=legacy` and production. Never use that test
environment for application startup. The code below uses explicit field completeness to
override every BaseSettings environment source; an independent clean environment remains
mandatory for nested ManagedSettings. No provider factory, build, initialize, serve, check,
SecurityRuntime, authority constructor, JWKS client or provider readiness method is called.

Construct the actual manifest locally from approved components with all RuntimeManifest
fields supplied: exact version/tuple, one verified SourceApproval, approvals [], permissions
false, authority root `/run/secrets/execution-authority`, Chat null. Do not issue session or
permission identifiers. Use model validation and serialization, then the following additional
acceptance function. Save this block separately, mode 0600 under protected 0700 custody;
it is callable validation, not a CLI, approval issuer or operational publication tool.

```python
# Import only after the clean-environment/no-dotenv precondition above.
import hashlib
import hmac
from uuid import UUID

from config.settings import Settings
from deployment.phase19.runtime import RuntimeManifest
from deployment.phase19.identity_bootstrap.core import settings as identity_settings
from governance.ledger import PricingCatalog, QuotaPolicy
from llm.admission import AdmissionPolicy
from documents.digestion.managed import ManagedSynthesisInference
from security.execution import ApprovalTrust
from cryptography.hazmat.primitives import serialization

ENDPOINT = 'https://epolymind-foundry-dev-susanta.openai.azure.com/openai/v1'
MODEL = 'epolymind-gpt-54-mini'
ROLES = {'general', 'coding', 'summarization', 'fast'}


def require(condition):
    if not condition:
        raise ValueError('configuration acceptance unavailable')


def validate_runtime(source_procedure, *, configuration_raw, manifest_raw,
                     fragment_raw, continuity_reference, accepted_enrollment,
                     source, approval_raw, trust_raw, revoked_raw,
                     trusted_public_der_sha256, accepted_catalog, accepted_policy,
                     accepted_admission, accepted_provider_key, accepted_revocations,
                     accepted_replay_directory, now):
    # Accepted references come from independently reviewed protected decisions.
    # Passing records back as their own references proves no approval/provenance.
    require(hmac.compare_digest(hashlib.sha256(fragment_raw).hexdigest(),
                                continuity_reference))
    scope = source_procedure.fragment(fragment_raw, accepted_enrollment)
    approval = source_procedure.validate_source(source, approval_raw, scope, now)
    parse = source_procedure.record
    values, manifest = parse(configuration_raw), parse(manifest_raw)
    require(type(values) is dict and set(values) == set(Settings.model_fields))
    require(type(manifest) is dict and set(manifest) == set(RuntimeManifest.model_fields))
    require(manifest['execution_permissions'] is False
            and manifest['approvals'] == [] and manifest['chat'] is None
            and manifest['execution_authority_root'] == '/run/secrets/execution-authority'
            and manifest['enrollment'] == list(accepted_enrollment))
    require(values['DEPLOYMENT_ENV'] == 'production'
            and values['DOCUMENTS_PROFILE'] == 'legacy'
            and values['API_AUTH_MODE'] == 'oidc_jwt'
            and values['API_AUTH_ENABLED'] is False and values['API_AUTH_TOKEN'] is None
            and values['API_DOCS_ENABLED'] is False
            and values['GOVERNANCE_ENABLED'] is True
            and values['INFERENCE_PROVIDER'] == 'openai_compatible'
            and values['OPENAI_COMPATIBLE_BASE_URL'] == ENDPOINT
            and values['OPENAI_COMPATIBLE_AUTHENTICATION_HEADER'] == 'api-key'
            and values['OPENAI_COMPATIBLE_API_KEY'] is None
            and values['OPENAI_COMPATIBLE_API_KEY_FILE'] == '/run/secrets/provider'
            and set(values['OPENAI_COMPATIBLE_MODEL_MAP']) == ROLES
            and set(values['OPENAI_COMPATIBLE_MODEL_MAP'].values()) == {MODEL}
            and values['OPENAI_COMPATIBLE_GENERATION_PARAMETERS'] == {}
            and values['PROVIDER_READINESS_RETRIES'] == 0)
    cfg = Settings(_env_file=None, **values)
    require(cfg.OIDC_CONFIGURATION == identity_settings().model_dump(mode='json'))
    require(tuple(accepted_enrollment)[:2] ==
            (cfg.OIDC_CONFIGURATION['issuer'], cfg.OIDC_CONFIGURATION['tenant_id']))
    require([cfg.SECURITY_AUTHORITY_PATH, cfg.GOVERNANCE_AUTHORITY_PATH,
             cfg.GOVERNANCE_PROVIDER_PATH] ==
            ['/state/private/security.sqlite', '/state/private/governance.sqlite',
             '/state/private/admission.sqlite'])
    require(cfg.MEMORY_PROVIDER == 'redis' and cfg.REDIS_URL == 'redis://redis:6379/0'
            and cfg.VECTOR_STORE_PROVIDER == 'chroma_http'
            and cfg.VECTOR_STORE_HOST == 'chroma' and cfg.VECTOR_STORE_PORT == 8000
            and cfg.VECTOR_STORE_SSL is False and cfg.VECTOR_STORE_COLLECTION == 'phase19'
            and cfg.MODEL_OFFLINE_MODE is True
            and cfg.MODEL_ARTIFACT_DIR == '/opt/polymind/models')
    prices = PricingCatalog.model_validate(cfg.GOVERNANCE_PRICING)
    policy = QuotaPolicy.model_validate(cfg.GOVERNANCE_POLICY)
    admission = AdmissionPolicy.model_validate(cfg.GOVERNANCE_PROVIDER_POLICY)
    require(prices == PricingCatalog.model_validate(accepted_catalog)
            and prices.currency == 'EUR' and prices.effective_date <= now.date().isoformat()
            and policy.evaluation is None
            and policy == QuotaPolicy.model_validate(accepted_policy)
            and admission == AdmissionPolicy.model_validate(accepted_admission)
            and cfg.GOVERNANCE_PROVIDER_KEY == accepted_provider_key
            and bool(accepted_provider_key))
    prices.price('openai_compatible', MODEL)
    _, owner_limit, tenant_limit = policy.select(scope)
    require(owner_limit == policy.owner and tenant_limit == policy.tenant)
    # Custodian separately accepts the aggregate allocation and remaining obligations.
    runtime = RuntimeManifest.model_validate(manifest)
    require(runtime.sources == (approval,))
    managed, cap = runtime.managed, runtime.managed.capability
    require(managed.generation_profile == 'managed-generation/2'
            and cap.schema_profile == 'azure-strict/1'
            and cap.structured_output == 'json_schema' and cap.usage_reporting
            and not cap.streaming and cap.output_parameter == 'max_completion_tokens'
            and cap.context_tokens == 28000 and cap.max_output_tokens == 3000
            and cap.overhead_tokens == cap.safety_tokens == 100
            and cap.reasoning_effort == 'low' and cap.temperature is None
            and cap.response_models == ('gpt-5.4-mini', 'gpt-5.4-mini-2026-03-17')
            and managed.child_input_bytes == 7000
            and managed.max_request_bytes == 256000 and managed.max_evidence == 256
            and managed.max_response_envelope_bytes == 26192
            and managed.total_seconds <= 60)
    require(all(p.template_version == 'managed-prompt/11'
                and p.input_tokens <= 24600 and p.output_tokens <= 3000
                for p in managed.profiles))
    planning, analysis = runtime.planning, runtime.analysis
    require(planning.context_tokens == 28000 and planning.reserved_output_tokens == 3000
            and planning.max_result_characters == planning.response_byte_limit == 10000
            and planning.chunk_characters == 3200 and planning.max_fan_in == 4
            and planning.max_claims == 8 and planning.max_claim_characters == 256
            and planning.max_annotations == 8 and planning.minimum_coverage == 1
            and not planning.allow_partial and planning.max_failed_units == 0)
    class ModelIdentityOnly:
        name = 'openai_compatible'
        def model_id(self, role):
            return cfg.OPENAI_COMPATIBLE_MODEL_MAP[role.value]
        def execute(self, *args, **kwargs):
            raise RuntimeError('execution forbidden in preparation')
    # profile() renders empty sizing envelopes and hashes local implementation only.
    bound = ManagedSynthesisInference(ModelIdentityOnly(), managed, None).profile(planning)
    require(bound == planning and planning.prompt_profile == 'managed-prompt/11')
    require(analysis.usage_reporting and not analysis.streaming
            and analysis.structured_output == 'json_object'
            and analysis.schema_profile is None
            and analysis.context_tokens == 28000 and analysis.max_output_tokens == 3000
            and analysis.overhead_tokens == analysis.safety_tokens == 100
            and analysis.output_parameter == 'max_completion_tokens'
            and analysis.reasoning_effort == 'low' and analysis.temperature is None
            and analysis.response_models == cap.response_models)
    require(admission.rpm == 2 and admission.tpm == 30000 and admission.concurrent == 2
            and admission.interactive_rpm == 1 and admission.interactive_tpm == 2000
            and admission.interactive_slots == admission.per_job_rpm ==
                admission.per_job_concurrent == 1)
    require(all(p.input_tokens + cap.overhead_tokens + cap.safety_tokens +
                p.output_tokens <= admission.tpm-admission.interactive_tpm
                for p in managed.profiles))
    trust = ApprovalTrust.model_validate(parse(trust_raw))
    require(trust.purpose == 'live'
            and str(trust.replay_directory) == accepted_replay_directory
            and (trust.operator_issuer, trust.operator_tenant, trust.operator_subject)
                == tuple(accepted_enrollment)
            and trust.key_id == 'polymind-l1-35785596dd2f38a3')
    key = serialization.load_pem_public_key(trust.public_key_pem.encode())
    der = key.public_bytes(serialization.Encoding.DER,
                           serialization.PublicFormat.SubjectPublicKeyInfo)
    require(key.key_size == 3072 and hmac.compare_digest(
        hashlib.sha256(der).hexdigest(), trusted_public_der_sha256))
    revoked = parse(revoked_raw)
    require(type(revoked) is list and all(type(x) is str and str(UUID(x)) == x
                                        for x in revoked)
            and len(set(revoked)) == len(revoked) and revoked == accepted_revocations)
    # Caller keeps returned values private. Success is validation, not human acceptance.
    return cfg, runtime, trust
```

Read inputs only through existing `read_private` (bounded to each schema, at most 64 KiB;
full explicit configuration at most 256 KiB with separately accepted bound). Use source
`record` for duplicate/nonfinite rejection before any Pydantic parser. The source procedure
must be the exact reviewed block, never an input-selected executable. Pass the independently
accepted tuple/checkpoint/catalog/policy/provider key/revocations/public fingerprint from
separate protected reference custody, not extracted from the candidate being validated.
Also compare the public fingerprint with WP1's accepted retained reference privately.

The helper deliberately requires the approved bootstrap OIDC defaults exactly, including
cache/refresh/timeout 300/30/3 and empty role_mapping/service_roles. The actual Entra profile
enforces delegated access_as_user and exactly PolyMind.L1Operator in verified token claims;
neither belongs in an invented OIDC role override. It cannot prove current Entra state.
The helper is additional procedural acceptance, not a new production validation contract.
It does not prove financial applicability, approval provenance, revocation completeness,
nonwithdrawal, custody, safe publication or deployed provider behavior. Missing any genuine
acceptance means STOP even when helper validation succeeds. Do not catch and ignore errors;
the private driver catches BaseException and prints only `WP2_CONFIGURATION: STOP_RECONCILE_PRIVATELY`.
Never print a Pydantic exception, traceback, model repr, returned record or private filename.

For explicit Settings, make a complete field inventory from `Settings.model_fields`, review
every entry and serialize every field. Defaults are an inventory aid, never accepted actual
values. In particular approve transport connect/read 5/60, readiness timeout/retries/backoff
3/0/0, inference fallback settings inert, generation parameters {}, request bytes 1048576,
memory history 6/connect 2/operation 2/TTL 0 (retained; requires explicit retention acceptance),
vector timeout 5, retrieval top-k 5/rerank 3 and corpus version. Unused local URL/model/path
fields remain explicit inert values; they must never select the production provider. The
operator reviews all fields, including API URLs and request timeout, against consumers.
Set OpenAI readiness-model-check explicitly; **false still makes GET /models** if invoked.

Future Phase 19 `/ready` checks runtime/security/finance/admission/worker/publication and
OIDCVerifier.ready; it can fetch tenant JWKS, but does not invoke provider.check_readiness.
OIDC browser discovery/code exchange and Redis/Chroma health are later authorized traffic.
Any separate provider readiness invocation always issues GET `<base>/models`, even with
model-check false or retries zero. None is allowed in WP2; a later model-list check needs
separate explicit authorization. Readiness is not schema/streaming/usage acceptance.

## 4. Profiles, exact-source planning and timing

Reconstruct the committed v11 reference through foundry_preflight/recalibration/fixtures,
then map pilot field meanings. Historical stage `input_tokens=24800` is incompatible with
the pilot constructor because it adds 100 overhead plus 100 safety before its 24800 cap.
Choose **24600 stage input**, 3000 output, 28000 context and unchanged 100/100 margins.
This is a narrower bound, not a production correction. Set all four stages to v11 explicitly;
StageProfile's default is v10. Use generation/2, azure-strict/1, json_schema, no streaming,
usage reporting, max_completion_tokens, low reasoning, no temperature, reviewed two aliases.
Managed request bytes 256000, envelope 26192, evidence cap 256, complete child 7000,
total_seconds 60. Raw UTF-8 proposal and canonical ASCII result each cap at 10000; these
do not guarantee the complete child wrapper fits 7000. Oversize is a terminal stop.

Planning reference: context 28000/output reserve 3000/template 64/chunk characters 3200/
fan-in 4/result+raw response 10000/claims 8/claim characters 256/annotations 8/source units
5000/chunks 900/steps 1000/artifact bytes 32000000/depth 32/overlap 0/no partial/minimum
coverage 1/max failed 0. Pilot separately restricts actual source and three synthesis calls.
Use ManagedSynthesisInference.profile with an inert model-ID-only adapter whose execute
raises; no production provider factory. It binds the actual approved model and managed
settings/source implementation before planning. Do not manually fill inference_config.
Use actual approved bytes, Scope/document UUID and approved extraction timestamp through
intake into an explicitly authorized new protected object-only rehearsal store. It may
write source/extraction/plan objects, never databases, sessions or runtime.lock. Use
build_plan and ManagedDigestionHandler.request/render to reconstruct/count/check the plan.
Keep actual artifacts/digests private. Re-read all inputs unchanged afterward. Synthetic
identity results in the report are equivalence evidence, not actual owner-bound hashes.

Separate analysis: historical gpt54mini-30k/1 json_object, no strict-schema profile,
nonstreaming, same context/output/margins/aliases/reasoning/output parameter and usage.
DocumentAnalysis controls its schema/citations and 12000-byte response. Its existing derived
HTTP envelope is `12000*6+8192=80192` bytes; the runtime caller exposes no separate manifest
setting for that envelope. Usage accounting treats reasoning tokens as a validated subset
of completion_tokens, not an extra token total; the financial custodian must accept the
applicable billed-output treatment. Proposed selected question: “What change in Solute Q
removal is reported, and what limitations prevent a
broader conclusion?” This is one provider call at most; no relevant evidence can yield a
deterministic insufficient-evidence answer. The other nine worksheet questions are not calls.

Future Chat is a separate prompt capability, streaming true/usage true, no strict schema,
bounded output <=3000/seconds <=60/response and wire sizes explicitly reviewed. ChatPolicy
later requires actual permission_id, unique allowed sessions and actual published document
UUID; do not allocate them now. Proposed one grounded Chat/RAG question uses the same study
and scope. Graph routing/local embedding/reranking do not add provider calls; one answer
call is the proposal. Resource is exact sessions/documents, not the Documents session/source
resource. Freeze actual assembled configuration before computing the server binding.

The rehearsal derives one 22-piece chunk, fallback structural reduction and root reduction:
three managed calls, five durable steps including deterministic anchor/finalization. Leaf
render 11457 conservative input units; complete-child reducer upper bounds 14190 each;
runtime cap remains 24800 inclusive. No intermediate call is needed although its profile is
required. Production admission background headroom is 28000 tokens/1 RPM/1 slot; each capped
request reserves at most 27800 including output. This fits with 200-token background margin.

Candidate execution: 3 managed + 1 selected document question + 1 separately governed Chat
answer = at most 5 actual calls, no retries/fallback/probes. Pilot.start nevertheless forecasts
3 managed + **all 3** permitted questions = 6 calls at 61-second offsets; preserve its stronger
capacity requirement, plus separate Chat headroom, without authorizing unused question calls.
Forecast 7-call capacity is 173600 input + 21000 output = 194600 tokens. Actual 5-call cap is
124000 input + 15000 output = 139000. Managed workflow budget 600 seconds, request 60,
job lease 120, one attempt. `admission_ready` waits until no active call and latest start+61.
There is a deterministic anchor step before the first call, and later worker steps can also
wait. Lower bound for N call completions is (N-1)*61+60; it is not a guaranteed wall-clock
upper bound. Synthesis three-call envelope 182 seconds; five-call lower envelope 304 seconds;
seven forecast-call envelope 426 seconds. Add measured local work and independently accepted
review/recovery runway. Pilot.start's financial forecast does not check all these lifetimes.
Before each call require remaining source/session/permission/authentication/workflow/credential
window >=60 plus the remaining admitted plan and approved runway. Default pilot session is
3600 seconds. No actual approval dates, auth lifetime, run window or review runway was supplied.
If the plan cannot fit the 600-second workflow, stop; do not enlarge its limits.

Known-usage settlement, G1/G2 provenance, publication, grounded citations and two independent
accepted digest/answer reviews remain acceptance work. Extraction/planning/G1/G2/publication/
local retrieval/review do not by themselves require provider inference. External-mode pilot
presentation/question requires two accepted digest reviews; each new answer has its own
review evidence. Approval expiry never refunds UNKNOWN usage or permits another attempt.

## 5. Financial and Gate C continuity decision

The historical evaluation overlay selects fixed EUR 5/month and its fixed request/token
limits for allowlisted scopes, replacing base-policy limits. Do not use it to implement a
smaller prospective allocation. Existing ordinary QuotaPolicy can express approved owner
and tenant allocations with evaluation absent. Prove `policy.select(actual_scope)` returns
the accepted base limits in the confidential validator. Financial authority must independently
accept this selection; no actual policy has been issued here. Never copy a policy with another
unrestricted EUR 5 or change history to make a budget fit.

At Decimal precision 60, November conditional price per full 24800/3000 reservation is
EUR 0.0288163741640344. Three calls cost 0.0864491224921032; five 0.1440818708201720;
six 0.1728982449842064; seven 0.2017146191482408. These exclude tax/network/fixed contingencies.
Historical provider-adjusted remainder is at most
`5-max(0.096622438888586624,0.09700345616948707)=4.90299654383051293` before other/uncertain
obligations and contingencies. This is arithmetic on dated inputs, not an actual allocation.
No November catalog is silently renewed for December. A boolean operator_approved in JSON
cannot prove tariff applicability. Do not round a policy ceiling upward to twelve decimal
places: money() permits at most twelve fractional places; a genuinely approved smaller ceiling
must be conservatively rounded down with Decimal and separately accepted.

Gate C checklist, independently reviewed before any new domain initialization:

1. Retain historical security registration/disabled state/grants/revocations/epochs and all
   consumed-permission evidence; compare genuine operator tuple. New databases must not
   reactivate a restriction merely because they contain no old row. Identify any restrictions
   requiring deliberate application; unresolved continuity stops initialization.
2. Reconcile settled/released/active/UNKNOWN financial obligations, provider usage/difference,
   daily/monthly and rolling-day request windows, all owners/tenants/consumers and catalog
   applicability. Keep historical rows and evidence unchanged. No historical SQLite copying.
3. Allocate prospective cost/request/token limits for both scopes, accounting for obligations
   even across calendar boundaries; verify effective select(). Coordinate exclusive use
   across independent domains. There is no distributed shared financial/admission lock.
4. Bind exact unchanged admission policy/shared provider key and confirm inactive/known
   admission ownership before authorized execution. Any unknown activity stops the plan.
5. Accept source/trust/revocation/credential/Compose complete sets and quiescence/recovery
   evidence, then separately authorize the seven-database lifecycle. WP2 never initializes.

## 6. Public execution trust and authoritative revocations

Under bounded authorization use safe read_private plus duplicate-rejecting record on the
actual historical public trust and separately retained public reference. ApprovalTrust must
be live, RSA-3072, accepted key ID, exact issuer/subject/tenant and accepted DER fingerprint.
Create a separate protected Phase 19 trust record preserving **the exact existing**
replay_directory value. It is schema compatibility metadata in web verification; the web
verifier never opens it. Do not create/mount/migrate/reset historical replay directories or
their 12 markers. Later web call consumption is actions.sqlite, not those CLI marker files.
Current public readback does not establish private-key possession or no compromise.

Custodian must accept the complete current permission-revocation inventory, historical
decisions/security continuity, no-known-compromise/withdrawal state, a responsible updater
and emergency suspension procedure. Only then can actual [] represent authoritative absence
of revoked permissions. Canonical unique UUID strings only; empty inspected paths are not
completeness proof. Unknown compromise/inventory means STOP, not fabricated empty JSON.
Permission revocations are distinct from principal/document/grant/security restrictions.

Future WP3 complete-set provisioning is separate from the receiver: a designated custodian
prepares a new version directory under protected non-writable ancestors, containing exactly
trust.json/revoked.json, no JWT/key. Inspect source and destination inventory, ownership,
single links, independently trusted bytes and semantic bindings; publish each with no-replace
durability/readback. Do not expose a partial directory as active. Record accepted complete-set
version privately. With services stopped, provision the **absent** fixed destination using
an approved no-replace complete-directory operation on the same filesystem, fsync parent,
then verify the entire set as 10001:10001, directory 0700/files 0600 and application read-only
mount separate from /state. Existing destination, cross-filesystem move or uncertain completion
means stop for reconciliation. This is a provisioning plan, not an approved root installer.
No symlink-active-pointer convention is introduced; production private_file rejects symlinks.

Revocation updates later require a separately reviewed version/replacement procedure and
fresh acceptance before services reopen; never roll back a register. On emergency or unclear
revocation status deny execution and keep services/execution stopped until verified complete
replacement is authorized. The receiver cannot provision these records. WP2 does not perform
remote provisioning or author a general privileged installer.

WP5 web JWT contract differs from historical CLI: header exactly alg RS256,
typ polymind-execution+jwt, kid accepted key ID. Payload exactly iss
polymind-independent-execution/1, aud polymind-execution/1, jti canonical permission UUID,
integer iat/nbf/exp/max_calls, purpose live, binding server fingerprint, scopes array from
chat/documents_synthesis/documents_question and exact resource. Require iat<=nbf<=now<exp,
0<exp-iat<=86400 and 1<=max_calls<=32. These are ceilings only. Documents resource is actual
session UUID plus fingerprint of actual SourceApproval; Chat resource is exact sessions and
document IDs. The full runtime binding also includes final configuration/manifest/roles/
finance/catalog/admission/profiles/dispatch/chat policy. No hand-computed binding, permission
UUID, session approval, JWT or signature is produced in WP2. Final A3/A4/A5 remain distinct.

## 7. Credential descriptors: producer preparation and independent acceptance

Use the complete existing transfer guide, exact receiver schema/functions and unchanged
receiver SHA e893cb6ac209aca7864d1c9ffab13c6c0f57617d75dee2d4bf21384df061ce97.
No need to rerun A9 or install the receiver in WP2. In each artifact-specific private session:

1. Independently approve the precise existing source, permitted local decryption/handling,
   output domain, confidentiality, session deadline and recipient. Never discover a provider
   credential in `.env`, shell history or home. No Codex secret reads or command-line secrets.
2. Producer privately bounded-reads approved ciphertext/plaintext, validates format and
   computes exact lengths/hashes. Native original ciphertext is preserved (474/516 bytes);
   privately decrypt with existing approved custody to validate original TOML/digest without
   rewriting it or changing production cookie/client. A changed artifact needs renewed revision.
3. TLS producer uses only designated leaf and corresponding server key, JSON exactly certificate/
   private_key. Check designated DER hash, SAN/serverAuth/hostname/chain/current CRL and key
   correspondence through existing receiver.validate_tls locally with confidential memory-only
   handling. Use public CA/current CRL; never full CA backup/key. Refreshing CRL later requires
   descriptor public-material re-review. No new certificate/CRL issuance in this task.
4. Provider producer uses approved source encoding, <=16384-byte UTF-8 printable nonempty
   ASCII after outer stripping, no internal whitespace/placeholders. Existing receiver.validate
   checks local format only, no entitlement/test. Encrypt confidentially with the existing
   reviewed integrity-protected GPG/AES-256 custody mechanism; passphrase via private TTY,
   never argv/environment/logs. Keep domains separate, no broad transfer archive.
5. Independent approver compares artifact, trusted independently retained provenance and exact
   ciphertext/plaintext sizes/hashes, then supplies genuine approval_reference. Construct exact
   phase19-transfer/1 descriptor, no invented hashes. Run receiver.descriptor on duplicate-
   rejecting input and receiver.validate privately on authorized plaintext, using existing
   trusted Python 3.11+ for native TOML. Never call receiver.main/install or change its fixed
   paths to validate locally. Current TLS validity is rechecked at future install.
6. Publish only approved encrypted payload and independently approved descriptor candidates
   under separate protected custody; exact no-replace/readback/durability and evidence register
   below. Producer output is a candidate until independent acceptance is recorded. Do not copy
   candidates into root-controlled remote approvals. Report only type/revision/format/integrity/
   independent-approval status and uncertainty; sizes/digests stay private unless expressly approved.

Common descriptor fields: version, artifact, approval_reference, ciphertext_bytes,
ciphertext_sha256, plaintext_bytes, plaintext_sha256. streamlit adds revision original/renewed;
tls-pair adds certificate_sha256, ca_pem, crl_pem; provider adds none. All sizes positive integers
<=65536, digests lowercase 64 hex, references 1–128 alphanumeric/underscore/hyphen. TLS PEMs
have exact supported one-block labels. Hash agreement alone is never independent approval.

WP3 mapping: `/etc/polymind/secrets/{provider,streamlit.toml,tls.crt,tls.key}` UID/GID
10001:10001 0600, regular single-link; protected root:10001 0710 ancestors. Descriptors
`/etc/polymind/transfer-approvals/{provider,streamlit,tls-pair}.json` root:root 0600 under
root 0700 parent. Actual privileged provisioning/transfer/install remains unauthorized here.
TLS publication is per file, not atomic pair replacement; keep services stopped through verify.

## 8. Compose, custody publication and Stage 2 receipts

The nonsecret inputs are explicitly fixed below; root-controlled future installation is WP3.
Use the reviewed local image ID, not an invented registry manifest digest.

```dotenv
PHASE19_APP_IMAGE=sha256:9f386acf8bddcb5d01bb028151caae24b5df604f8a56c00b7b39c7e0f8298c02
PHASE19_STATE_ROOT=/srv/polymind/operator
PHASE19_REDIS_ROOT=/srv/polymind/redis
PHASE19_CHROMA_ROOT=/srv/polymind/chroma
PHASE19_PROVIDER_SECRET=/etc/polymind/secrets/provider
PHASE19_STREAMLIT_SECRET=/etc/polymind/secrets/streamlit.toml
PHASE19_TLS_CERT=/etc/polymind/secrets/tls.crt
PHASE19_TLS_KEY=/etc/polymind/secrets/tls.key
PHASE19_ORIGIN=https://polymind.test:9443
PHASE19_EXECUTION_AUTHORITY=/etc/polymind/execution-authority
```

Reuse the operational pinning procedure: make a separate reviewed copy of committed
docker-compose.phase19.yml, replace only redis:7.4-alpine with
redis@sha256:7f7d30b7fdd09467bac58198a1f166dd69789d348d4fe859cccb20e0cf287fbe
and chromadb/chroma:1.5.9 with
chromadb/chroma@sha256:1e0b73a187a28757c572acba508c46f48c9e8b0acaf5c20e6d95cdedce1acdf6.
Verify exactly those two differences; do not change tracked Compose. Parse with explicit
`--env-file` and `-f` against a clean environment, `config --quiet`, no pull/build/start.
Check resolved JSON for five services, all mounts/destinations/image IDs, no secret values,
one API/runner, read-only roots/credentials/authority, CPU/memory, networks/health/grace and
loopback port unchanged. Actual remote architecture/image identity and staged file hash
remain WP3 revalidation; parse cannot prove VM/image/read access/deployment readiness.

The following fixed-set publisher covers the previously unsupported local runtime and
public-verification assembly. It is not a root installer or credential receiver. Run only
after explicit bounded publication authorization and successful complete validation above;
the caller must re-read every protected input/reference unchanged before and after the call,
check the session deadline and independently accept the final readback. No publication has
been performed on actual records in this task. Save the exact block with the validator.

```python
import json
import os
from pathlib import Path
from deployment.phase19.identity_bootstrap.files import directory, read_private, regular


def encoded(model):
    raw = (json.dumps(model.model_dump(mode='json'), sort_keys=True,
                      ensure_ascii=True, allow_nan=False) + '\n').encode('ascii')
    require(len(raw) <= 262144)
    return raw


def publish_prepared_set(destination, payloads, *, kind, authorized=False):
    # Internal fixed inventories only, not caller-selected destination filenames.
    inventories = {'runtime': {'configuration.json', 'manifest.json'},
                   'verification': {'trust.json', 'revoked.json'}}
    require(authorized is True and kind in inventories
            and type(payloads) is dict and set(payloads) == inventories[kind]
            and all(type(b) is bytes and 0 < len(b) <= 262144 for b in payloads.values()))
    destination = Path(destination)
    marker = '.wp2-' + kind + '.pending'
    with directory(destination) as parent:
        require(not os.listdir(parent))
        fd = os.open(marker, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                     0o600, dir_fd=parent)
        try:
            regular(fd)
            os.fsync(fd)
            os.fsync(parent)
            for name in sorted(payloads):
                pending = '.' + name + '.pending'
                output = os.open(pending, os.O_WRONLY | os.O_CREAT | os.O_EXCL |
                                 os.O_NOFOLLOW, 0o600, dir_fd=parent)
                try:
                    regular(output)
                    with os.fdopen(os.dup(output), 'wb') as stream:
                        require(stream.write(payloads[name]) == len(payloads[name]))
                        stream.flush()
                        os.fsync(stream.fileno())
                    regular(output)
                    os.link(pending, name, src_dir_fd=parent, dst_dir_fd=parent,
                            follow_symlinks=False)
                    os.fsync(parent)
                    os.unlink(pending, dir_fd=parent)
                    os.fsync(parent)
                finally:
                    os.close(output)
            require(set(os.listdir(parent)) == set(payloads) | {marker})
            for name, data in payloads.items():
                require(read_private(destination / name, limit=262144) == data)
            os.unlink(marker, dir_fd=parent)
            os.fsync(parent)
        finally:
            os.close(fd)
    with directory(destination) as parent:
        require(set(os.listdir(parent)) == set(payloads))
    for name, data in payloads.items():
        require(read_private(destination / name, limit=262144) == data)
    # Caller must still check unchanged inputs, deadline and independent acceptance.
```

For runtime, payloads are exactly encoded validated cfg and RuntimeManifest; for verification,
encoded validated ApprovalTrust and duplicate-rejecting canonical serialization of the
custodian-accepted UUID list. Revalidate each serialized JSON against its original approved
model/value before calling. Reject JWTs and unexpected entries before publication. Keep the
two sets in different protected directories and each original/reference separate. Check
replay_directory equality with historical public trust independently; this publisher creates
no replay directory. It does not publish credentials or financial approval decisions.
The caller suppresses raw exceptions and prints only status. Preserve every partial,
pending, two-link or uncertain result; no cleanup/retry. Each final-file link is atomic,
the multi-file set is not. Marker absence alone never establishes accepted completion.

Separate domains: source two-file package; runtime configuration.json/manifest.json;
financial decisions/continuity register; trust/revoked complete set; each encrypted credential;
independent descriptors; custody/integrity references. No automatic combined archive. Source
and runtime completeness is accepted procedurally only after independent inventory/readback.
Do not put the preparation-only fragment or historical private authority files in deployment.

Future state mapping, **not an initialized preparation directory**:

```text
/state/deployment.json     {"version":"phase19-state/1","container_root":"/state"}
/state/configuration.json
/state/manifest.json
/state/sources/<approved-source-sha256>
/state/private/objects
/state/private/security.sqlite
/state/private/governance.sqlite
/state/private/admission.sqlite
/state/private/jobs.sqlite
/state/private/pilot.sqlite
/state/private/actions.sqlite
/state/private/publication.sqlite
```

Do not create the marker, databases or actual runtime.lock as a substitute for preparation.
No production lifecycle command is a pure pre-initialization validator.

Sanitized per-component receipt: `NOT_RUN | BLOCKED | PASS_OPERATOR_REPORTED |
PASS_INDEPENDENTLY_REVIEWED | STOP_RECONCILE_PRIVATELY`, public reviewed revision, session
closed YES/NO, no production authority/startup/signature/transmission/provider calls. Indicate
source decision+chronology, fragment continuity+tuple+Scope, source publication/readback,
runtime pure validation, effective financial limits/provenance, plan rederivation, trust/key
provenance, revocation completeness/custodian, each artifact+independent descriptor, Compose
parse, publication and custody closure separately. Never manufacture a receipt or promote a
synthetic result to actual. Codex will consolidate supplied results in this same Stage 1.

Stage 2 independently verifies the actual complete package, permissions/readback and cross-
bindings, genuine approvals, source-derived plan, actual financial applicability/allocation,
historical continuity, revocation and descriptor provenance. Stage 1 remains PARTIAL until
actual gates resolve. Later refresh: pricing/month boundaries/FX, obligations/shared consumers,
source window/nonwithdrawal/identity change, CRL validity/deadline, credential custody/use
window, public trust/revocations, remote image/filesystem/VM facts. No fresh cloud query here.
WP3 requires WP2 final acceptance and fresh infrastructure/security authorization. WP4
no-inference acceptance precedes WP5; paid transmission requires distinct final A3/A4/A5.
