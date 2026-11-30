"""Documentation-local acceptance functions; all records and keys are synthetic.

No production constructor, operational input, credential, signing or external I/O.
Filesystem publication tests explicitly substitute a disposable directory boundary;
the production safe-reader rejection is tested separately without weakening it.
"""
from contextlib import contextmanager
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from hashlib import sha256
import json
import os
from pathlib import Path
from types import ModuleType
from uuid import UUID

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
import pytest

from config.settings import Settings
from deployment.phase19.identity_bootstrap.core import settings as oidc_settings
from documents.models import Scope, stable_id
from tests.performance.fixtures import profile
from tests.performance.foundry_recalibration import candidate_capability, candidate_policy
from documents.digestion.managed import ManagedSettings, StageProfile, ManagedSynthesisInference

ROOT = Path(__file__).resolve().parents[2]


def documentation_module(name, filename):
    module = ModuleType(name)
    text = (ROOT / 'docs/operations' / filename).read_text()
    for block in text.split('```python\n')[1:]:
        exec(compile(block.split('```', 1)[0], filename, 'exec'), module.__dict__)
    return module


@pytest.fixture(scope='module')
def procedures():
    return (documentation_module('source_procedure', 'phase_19_owner_bound_source_approval_preparation.md'),
            documentation_module('runtime_procedure', 'phase_19_protected_configuration_preparation.md'))


def raw(value):
    return (json.dumps(value, sort_keys=True) + '\n').encode()


@pytest.fixture(scope='module')
def records():
    now = datetime.now(timezone.utc)
    oidc = oidc_settings().model_dump(mode='json')
    enrollment = [oidc['issuer'], oidc['tenant_id'], 'SYNTHETIC-WP2-SUBJECT']
    scope = Scope(tenant=stable_id('polymind-identity/1/tenant', *enrollment[:2]),
                  owner=stable_id('polymind-identity/1/owner', *enrollment))
    fragment = dict(schema_version='phase19b-enrollment-owner-fragment/1',
        purpose='preparation_only_not_runtime_manifest', enrollment=enrollment,
        canonical_tenant_id=str(scope.tenant), canonical_owner_id=str(scope.owner),
        owner_scope=scope.model_dump(mode='json'), production_enrollment_performed=False,
        execution_authorized=False)
    source = (ROOT / 'docs/evaluation/fixtures/phase_19b_synthetic_adsorption_study.txt').read_bytes()
    approval = dict(version='pilot-source/1', approval_id='synthetic-wp2-approval',
        document_id=str(UUID(int=19004)), source_id='synthetic-wp2-source',
        owner=scope.model_dump(mode='json'), sha256=sha256(source).hexdigest(),
        filename='phase_19b_synthetic_adsorption_study.txt', mime='text/plain',
        classification='synthetic', rights_reference='synthetic-decision-not-real-approval',
        rights_approved=True, native_text_reviewed=True, provider_processing_approved=True,
        retention='approved_retained_nonpersonal', erasure_required=False,
        approved_by=str(scope.owner), approved_at=(now-timedelta(minutes=1)).isoformat(),
        expires_at=(now+timedelta(hours=1)).isoformat(), retained_digest_sha256=None)
    limits = dict(requests_per_window=7, window_seconds=86400, interactive_concurrent=1,
        background_concurrent=1, reserved_tokens=27800, daily_tokens=194600,
        monthly_tokens=194600, monthly_cost='0.30')
    policy = dict(version='synthetic-wp2-not-approved', owner=limits, tenant=limits)
    catalog = dict(version='synthetic-november-reference-only', currency='EUR',
        effective_date='2026-11-07', operator_approved=True, prices=[dict(provider='openai_compatible',
        model='epolymind-gpt-54-mini', input_price='0.673279770188',
        output_price='4.039678621124', price_unit=1000000)])
    admission = candidate_policy().model_dump(mode='json')
    cfg = Settings.model_construct().model_dump(mode='json')
    cfg.update(DEPLOYMENT_ENV='production', DOCUMENTS_PROFILE='legacy', API_AUTH_MODE='oidc_jwt',
        API_AUTH_ENABLED=False, API_AUTH_TOKEN=None, API_DOCS_ENABLED=False,
        OIDC_CONFIGURATION=oidc, GOVERNANCE_ENABLED=True, GOVERNANCE_POLICY=policy,
        GOVERNANCE_PRICING=catalog, GOVERNANCE_PROVIDER_POLICY=admission,
        GOVERNANCE_PROVIDER_KEY='synthetic-wp2-quota',
        SECURITY_AUTHORITY_PATH='/state/private/security.sqlite',
        GOVERNANCE_AUTHORITY_PATH='/state/private/governance.sqlite',
        GOVERNANCE_PROVIDER_PATH='/state/private/admission.sqlite',
        INFERENCE_PROVIDER='openai_compatible',
        OPENAI_COMPATIBLE_BASE_URL='https://epolymind-foundry-dev-susanta.openai.azure.com/openai/v1',
        OPENAI_COMPATIBLE_API_KEY_FILE='/run/secrets/provider', OPENAI_COMPATIBLE_API_KEY=None,
        OPENAI_COMPATIBLE_AUTHENTICATION_HEADER='api-key',
        OPENAI_COMPATIBLE_MODEL_MAP={r:'epolymind-gpt-54-mini' for r in ('general','fast','coding','summarization')},
        OPENAI_COMPATIBLE_GENERATION_PARAMETERS={}, PROVIDER_READINESS_RETRIES=0,
        MEMORY_PROVIDER='redis', REDIS_URL='redis://redis:6379/0', VECTOR_STORE_PROVIDER='chroma_http',
        VECTOR_STORE_HOST='chroma', VECTOR_STORE_COLLECTION='phase19', MODEL_OFFLINE_MODE=True,
        MODEL_ARTIFACT_DIR='/opt/polymind/models')
    managed = ManagedSettings(_env_file=None, capability=candidate_capability(strict_digestion=True),
        generation_profile='managed-generation/2', child_input_bytes=7000,
        max_response_envelope_bytes=26192, profiles=tuple(StageProfile(stage=s, input_tokens=24600,
        output_tokens=3000, template_version='managed-prompt/11')
        for s in ('chunk','intermediate','structural','root'))).model_dump(mode='json')
    class ModelIdentityOnly:
        name = 'openai_compatible'
        def model_id(self, role): return 'epolymind-gpt-54-mini'
        def execute(self, *args, **kwargs): raise AssertionError('no inference')
    planning = ManagedSynthesisInference(ModelIdentityOnly(), ManagedSettings.model_validate(managed), None).profile(
        profile(context_tokens=28000, reserved_output_tokens=3000,
                max_result_characters=10000, max_response_bytes=10000)).model_dump(mode='json')
    manifest = dict(version='phase19-runtime/1', enrollment=enrollment, sources=[approval],
        approvals=[], execution_permissions=False, execution_authority_root='/run/secrets/execution-authority',
        chat=None, managed=managed, analysis=candidate_capability().model_dump(mode='json'), planning=planning)
    # Ephemeral test-only public trust; no operational private key or signature.
    public = rsa.generate_private_key(public_exponent=65537, key_size=3072).public_key()
    pem = public.public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo).decode()
    der = public.public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    trust = dict(version='polymind-approval-trust/1', purpose='live',
        key_id='polymind-l1-35785596dd2f38a3', public_key_pem=pem, operator_issuer=enrollment[0],
        operator_tenant=enrollment[1], operator_subject=enrollment[2],
        replay_directory='/synthetic-historical-directory-not-created')
    return dict(configuration_raw=raw(cfg), manifest_raw=raw(manifest), fragment_raw=raw(fragment),
        continuity_reference=sha256(raw(fragment)).hexdigest(), accepted_enrollment=enrollment,
        source=source, approval_raw=raw(approval), trust_raw=raw(trust), revoked_raw=raw([]),
        trusted_public_der_sha256=sha256(der).hexdigest(), accepted_catalog=catalog,
        accepted_policy=policy, accepted_admission=admission, accepted_provider_key='synthetic-wp2-quota',
        accepted_revocations=[], accepted_replay_directory='/synthetic-historical-directory-not-created', now=now)


def test_complete_synthetic_acceptance_and_serialization(procedures, records):
    source, runtime = procedures
    cfg, manifest, trust = runtime.validate_runtime(source, **deepcopy(records))
    assert cfg.DEPLOYMENT_ENV == 'production'
    assert not manifest.execution_permissions and not manifest.approvals and manifest.chat is None
    assert json.loads(runtime.encoded(manifest))['execution_permissions'] is False
    assert trust.replay_directory == Path('/synthetic-historical-directory-not-created')


@pytest.mark.parametrize('record,path,value', [
    ('configuration_raw', 'OPENAI_COMPATIBLE_BASE_URL', 'https://placeholder.invalid/v1'),
    ('configuration_raw', 'OPENAI_COMPATIBLE_AUTHENTICATION_HEADER', 'Authorization'),
    ('configuration_raw', 'OPENAI_COMPATIBLE_API_KEY', 'synthetic-inline'),
    ('configuration_raw', 'OPENAI_COMPATIBLE_MODEL_MAP', {'general':'epolymind-gpt-54-mini'}),
    ('configuration_raw', 'PROVIDER_READINESS_RETRIES', 1),
    ('configuration_raw', 'GOVERNANCE_PROVIDER_KEY', 'another-domain'),
    ('configuration_raw', 'GOVERNANCE_POLICY.owner.monthly_cost', '5'),
    ('configuration_raw', 'GOVERNANCE_PRICING.operator_approved', False),
    ('configuration_raw', 'GOVERNANCE_PROVIDER_POLICY.interactive_tpm', 1),
    ('configuration_raw', 'OIDC_CONFIGURATION.audience', str(UUID(int=42))),
    ('manifest_raw', 'execution_permissions', True),
    ('manifest_raw', 'execution_permissions', 0),
    ('manifest_raw', 'chat', {}),
    ('manifest_raw', 'enrollment', ['wrong-issuer','wrong-tenant','wrong-subject']),
    ('manifest_raw', 'managed.profiles.0.template_version', 'managed-prompt/10'),
    ('manifest_raw', 'managed.profiles.0.input_tokens', 24800),
    ('manifest_raw', 'managed.capability.structured_output', 'json_object'),
    ('manifest_raw', 'managed.capability.usage_reporting', False),
    ('manifest_raw', 'analysis.streaming', True),
    ('manifest_raw', 'planning.inference_config', '0'*64),
    ('manifest_raw', 'planning.prompt_profile', 'managed-prompt/10'),
    ('trust_raw', 'purpose', 'test'),
    ('trust_raw', 'operator_subject', 'wrong-subject'),
    ('trust_raw', 'operator_issuer', 'wrong-issuer'),
    ('trust_raw', 'key_id', 'unapproved-key'),
    ('trust_raw', 'replay_directory', '/different-synthetic-history'),
    ('approval_raw', 'approved_by', str(UUID(int=42))),
    ('approval_raw', 'owner.owner', str(UUID(int=42))),
    ('approval_raw', 'rights_approved', False),
    ('approval_raw', 'rights_reference', ''),
    ('approval_raw', 'expires_at', '2020-01-01T00:00:00Z'),
])
def test_acceptance_rejects_mismatches(procedures, records, record, path, value):
    inputs = deepcopy(records)
    data = json.loads(inputs[record]); parent = data
    parts = path.split('.')
    for part in parts[:-1]:
        parent = parent[int(part)] if isinstance(parent, list) else parent[part]
    parent[int(parts[-1]) if isinstance(parent, list) else parts[-1]] = value
    inputs[record] = raw(data)
    with pytest.raises((ValueError, TypeError)):
        procedures[1].validate_runtime(procedures[0], **inputs)


@pytest.mark.parametrize('fault', ['source', 'continuity', 'key', 'revoked', 'revoked-duplicate',
    'revoked-unaccepted', 'duplicate-json', 'duplicate-approval', 'missing-setting', 'missing-manifest-field'])
def test_boundary_failures(procedures, records, fault):
    inputs = deepcopy(records)
    if fault == 'source': inputs['source'] += b'changed'
    elif fault == 'continuity': inputs['continuity_reference'] = '0'*64
    elif fault == 'key': inputs['trusted_public_der_sha256'] = '0'*64
    elif fault == 'revoked': inputs['revoked_raw'] = raw(['not-uuid'])
    elif fault == 'revoked-duplicate': inputs['revoked_raw'] = raw([str(UUID(int=1))]*2)
    elif fault == 'revoked-unaccepted': inputs['revoked_raw'] = raw([str(UUID(int=1))])
    elif fault == 'duplicate-json': inputs['configuration_raw'] = b'{"a":1,"a":2}'
    else:
        field = 'configuration_raw' if fault == 'missing-setting' else 'manifest_raw'
        data = json.loads(inputs[field])
        if fault == 'duplicate-approval': data['sources'] *= 2
        else: data.pop('API_DOCS_ENABLED' if fault == 'missing-setting' else 'chat')
        inputs[field] = raw(data)
    with pytest.raises((ValueError, TypeError)):
        procedures[1].validate_runtime(procedures[0], **inputs)


def test_evaluation_overlay_replaces_base_allocation_and_is_refused(procedures, records):
    from governance.ledger import QuotaPolicy
    from llm.admission import AdmissionPolicy
    inputs = deepcopy(records)
    cfg = json.loads(inputs['configuration_raw'])
    scope = Scope.model_validate(json.loads(inputs['approval_raw'])['owner'])
    binding = dict(version='polymind-evaluation/1', scopes=[scope.model_dump(mode='json')],
        governance_path='/state/private/governance.sqlite',
        provider_path='/state/private/admission.sqlite', provider_key=inputs['accepted_provider_key'],
        provider_policy_sha256=sha256(AdmissionPolicy.model_validate(
            inputs['accepted_admission']).model_dump_json().encode()).hexdigest())
    cfg['GOVERNANCE_POLICY']['evaluation'] = binding
    overlay = QuotaPolicy.model_validate(cfg['GOVERNANCE_POLICY'])
    _, owner, tenant = overlay.select(scope)
    assert str(owner.monthly_cost) == str(tenant.monthly_cost) == '5.00'
    assert overlay.owner.monthly_cost < owner.monthly_cost
    inputs['configuration_raw'] = raw(cfg)
    inputs['accepted_policy'] = cfg['GOVERNANCE_POLICY']
    with pytest.raises(ValueError):
        procedures[1].validate_runtime(procedures[0], **inputs)


@pytest.fixture
def publication(procedures, monkeypatch, tmp_path):
    module = procedures[1]
    # Only the test's synthetic boundary admits world-writable /tmp ancestors.
    @contextmanager
    def disposable_directory(path):
        assert Path(path) == tmp_path
        fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try: yield fd
        finally: os.close(fd)
    original_directory = module.directory
    with pytest.raises(ValueError):
        with original_directory(tmp_path):
            pytest.fail('Unsafe /tmp ancestor was accepted')
    monkeypatch.setattr(module, 'directory', disposable_directory)
    def private_read(path, *, limit):
        with disposable_directory(Path(path).parent) as fd:
            file = os.open(Path(path).name, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=fd)
            try:
                module.regular(file)
                result = os.read(file, limit+1)
                assert len(result) <= limit
                return result
            finally: os.close(file)
    monkeypatch.setattr(module, 'read_private', private_read)
    return module, tmp_path


def test_publication_readback_and_no_replace(publication):
    module, path = publication
    data = {'configuration.json':b'{}', 'manifest.json':b'{}'}
    module.publish_prepared_set(path, data, kind='runtime', authorized=True)
    assert set(p.name for p in path.iterdir()) == set(data)
    for name in data:
        assert (path/name).read_bytes() == data[name]
        assert (path/name).stat().st_nlink == 1
        assert (path/name).stat().st_mode & 0o777 == 0o600
    with pytest.raises(ValueError):
        module.publish_prepared_set(path, data, kind='runtime', authorized=True)


@pytest.mark.parametrize('fault', ['not-authorized','jwt','existing','symlink','link-failure','fsync-failure','readback'])
def test_publication_stops_preserves_uncertainty(publication, monkeypatch, fault):
    module, path = publication
    data = {'trust.json':b'{}', 'revoked.json':b'[]'}
    if fault == 'jwt': data['unexpected.jwt'] = b'not-signed'
    elif fault == 'existing': (path/'trust.json').write_bytes(b'preserve')
    elif fault == 'symlink': (path/'trust.json').symlink_to('absent')
    elif fault == 'link-failure':
        monkeypatch.setattr(module.os, 'link', lambda *a, **k: (_ for _ in ()).throw(OSError()))
    elif fault == 'fsync-failure':
        monkeypatch.setattr(module.os, 'fsync', lambda *a: (_ for _ in ()).throw(OSError()))
    elif fault == 'readback': monkeypatch.setattr(module, 'read_private', lambda *a, **k: b'altered')
    with pytest.raises((ValueError, OSError)):
        module.publish_prepared_set(path, data, kind='verification', authorized=fault!='not-authorized')
    if fault == 'existing': assert (path/'trust.json').read_bytes() == b'preserve'
    elif fault in {'link-failure','fsync-failure','readback'}:
        assert (path/'.wp2-verification.pending').exists()


def test_second_file_failure_preserves_first_file_and_pending_set(publication, monkeypatch):
    module, path = publication
    original = module.os.link
    def second_link_fails(source, destination, **kwargs):
        if destination == 'trust.json':
            raise OSError('synthetic interruption')
        return original(source, destination, **kwargs)
    monkeypatch.setattr(module.os, 'link', second_link_fails)
    with pytest.raises(OSError):
        module.publish_prepared_set(path, {'trust.json':b'{}', 'revoked.json':b'[]'},
                                    kind='verification', authorized=True)
    assert (path/'revoked.json').read_bytes() == b'[]'
    assert (path/'.trust.json.pending').read_bytes() == b'{}'
    assert (path/'.wp2-verification.pending').exists()
    assert not (path/'trust.json').exists()
