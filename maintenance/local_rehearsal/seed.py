"""One-shot guest-only synthetic input creation; production serving is unchanged."""
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
import tempfile


def seed(root=Path('/state'), secrets=Path('/seed')):
    # Reuse fixture policy/profile/source data, never its server or verifier.
    from development.document_demo.provision import provision
    from development.document_demo.runtime import build as fixture_build
    from deployment.phase19.runtime import build
    from deployment.phase19.storage import ownership
    from documents.models import Scope, stable_id
    from cryptography import x509
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.x509.oid import NameOID

    os.umask(0o077)
    if any(root.iterdir()):
        raise ValueError('Refusing existing state')
    with tempfile.TemporaryDirectory() as temporary:
        fixture = provision(Path(temporary) / 'fixture')
        runtime, flow, runner, transport = fixture_build(fixture, initialize=True)
        try:
            tenant, audience = ('12345678-1234-1234-1234-123456789abc',
                                '12345678-1234-1234-1234-123456789def')
            issuer = f'https://login.microsoftonline.com/{tenant}/v2.0'
            enrollment = (issuer, tenant, 'local-rehearsal-unenrolled')
            scope = Scope(tenant=stable_id('polymind-identity/1/tenant', issuer, tenant),
                          owner=stable_id('polymind-identity/1/owner', *enrollment))
            source = next(iter(flow.pilot.sources.values())).model_copy(
                update={'owner': scope, 'approved_by': scope.owner})
            for name in ('private', 'private/objects', 'sources'):
                (root / name).mkdir(mode=0o700)
            values = dict(DEPLOYMENT_ENV='production', API_AUTH_MODE='oidc_jwt',
                API_DOCS_ENABLED=False, GOVERNANCE_ENABLED=True,
                OIDC_CONFIGURATION=dict(token_profile='entra_v2', tenant_id=tenant,
                    issuer=issuer, audience=audience,
                    jwks_url=f'https://login.microsoftonline.com/{tenant}/discovery/v2.0/keys'),
                SECURITY_AUTHORITY_PATH=str(root / 'private/security.sqlite'),
                GOVERNANCE_AUTHORITY_PATH=str(root / 'private/governance.sqlite'),
                GOVERNANCE_PROVIDER_PATH=str(root / 'private/admission.sqlite'),
                GOVERNANCE_POLICY=runtime.governance.policy.model_dump(mode='json'),
                GOVERNANCE_PRICING=runtime.governance.catalog.model_dump(mode='json'),
                GOVERNANCE_PROVIDER_POLICY=runtime.admission.policy.model_dump(mode='json'),
                GOVERNANCE_PROVIDER_KEY='local-rehearsal/1', INFERENCE_PROVIDER='openai_compatible',
                OPENAI_COMPATIBLE_BASE_URL='https://provider.invalid/openai/v1/',
                OPENAI_COMPATIBLE_API_KEY_FILE='/run/secrets/provider',
                OPENAI_COMPATIBLE_MODEL_MAP={r: 'offline-model' for r in
                    ('general', 'fast', 'coding', 'summarization')},
                MEMORY_PROVIDER='redis', REDIS_URL='redis://redis:6379/0',
                VECTOR_STORE_PROVIDER='chroma_http', VECTOR_STORE_HOST='chroma',
                MODEL_OFFLINE_MODE=True, MODEL_ARTIFACT_DIR='/opt/polymind/models')
            manifest = dict(version='phase19-runtime/1', enrollment=enrollment,
                sources=[source.model_dump(mode='json')], approvals=[],
                execution_permissions=False, chat=None,
                managed=flow.pilot.managed_settings.model_dump(mode='json'),
                analysis=flow.pilot.analysis_capability.model_dump(mode='json'),
                planning=flow.pilot.planning_profile.model_dump(mode='json'))
            for name, value in {'configuration.json': values, 'manifest.json': manifest,
                    'deployment.json': dict(version='phase19-state/1', container_root=str(root))}.items():
                (root / name).write_text(json.dumps(value))
            (root / 'sources' / source.sha256).write_bytes(flow.catalog[source.approval_id])
            # A new disposable self-signed leaf, explicitly trusted only by the probe.
            key = serialization.load_pem_private_key((fixture / 'tls.key').read_bytes(), password=None)
            subject = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, 'polymind.test')])
            now = datetime.now(timezone.utc)
            cert = (x509.CertificateBuilder().subject_name(subject).issuer_name(subject)
                .public_key(key.public_key()).serial_number(x509.random_serial_number())
                .not_valid_before(now - timedelta(minutes=1)).not_valid_after(now + timedelta(hours=2))
                .add_extension(x509.SubjectAlternativeName([x509.DNSName('polymind.test')]), critical=False)
                .sign(key, hashes.SHA256()))
            (secrets / 'tls.crt').write_bytes(cert.public_bytes(serialization.Encoding.PEM))
            (secrets / 'tls.key').write_bytes((fixture / 'tls.key').read_bytes())
            text = (fixture / '.streamlit/secrets.toml').read_text()
            text = text.replace('https://localhost:9443', 'https://polymind.test:9443')
            text = text.replace('https://localhost:9444', 'https://identity.invalid')
            (secrets / 'streamlit.toml').write_text(text)
        finally:
            runner.close()
            flow.pilot.provider.close()
            flow.pilot.publication.vectors.close()
            assert transport.attempts == transport.external_attempts == 0
    # Real assembly, real offline retrieval models, real Chroma; no monkeypatches,
    # enrollment, execution grants, provider probes or identity trust substitution.
    with ownership(root, initialize=True):
        _, _, runner, cleanup = build(root, initialize=True)
        try:
            assert not runner.grants
        finally:
            runner.close()
            cleanup()


if __name__ == '__main__':
    seed()
