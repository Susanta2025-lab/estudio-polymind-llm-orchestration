"""Preparation contracts only: never invoke Docker, a VM or a model runtime."""
import json
from pathlib import Path
import subprocess
from types import SimpleNamespace

import pytest
import yaml

from maintenance.local_rehearsal import rehearse, seed

REPO = Path(__file__).resolve().parents[2]


def test_rehearsal_retains_production_contracts_and_hardening():
    production = yaml.safe_load((REPO / 'docker-compose.phase19.yml').read_text())
    local = json.loads((rehearse.KIT / 'compose.json').read_text())
    assert set(local['services']) == set(production['services'])
    for name, service in local['services'].items():
        original = production['services'][name]
        changed = {'image', 'volumes', 'networks', 'pull_policy'}
        if name == 'ui':
            # The accepted historical kit stays frozen; production now forms
            # its five-service inventory before identity readiness is possible.
            changed.add('depends_on')
            assert service['depends_on']['api']['condition'] == 'service_healthy'
            assert original['depends_on']['api']['condition'] == 'service_started'
        if name == 'gateway':
            changed.update({'environment', 'ports'})
            expected = dict(original['environment'], PHASE19_ORIGIN='https://polymind.test:9443')
            assert service['environment'] == expected
        assert {k: v for k, v in service.items() if k not in changed} == {
            k: v for k, v in original.items() if k not in changed}
        assert service['image'] == rehearse.IMAGES[name if name in ('redis', 'chroma') else 'app']
        assert service['pull_policy'] == 'never'
        for before, after in zip(original['volumes'], service['volumes']):
            assert {k: v for k, v in before.items() if k != 'source'} == {
                k: v for k, v in after.items() if k != 'source'}
            assert after['source'].startswith('${LOCAL_REHEARSAL_ROOT:')
        assert len(service['volumes']) == len(original['volumes']) + (name in ('api', 'ui'))
    assert set(local['networks']) == {'backend', 'frontend'}
    assert all(n == {'internal': True, 'enable_ipv6': False} for n in local['networks'].values())
    assert local['services']['api']['networks'] == {'backend': {}}
    assert local['services']['ui']['networks'] == {'backend': {}, 'frontend': {}}
    assert local['services']['gateway']['networks'] == ['frontend']
    assert all('ports' not in s for s in local['services'].values())
    assert 'ports' not in production['services']['gateway']


def test_seed_uses_real_production_configuration_without_trust_substitution(tmp_path, monkeypatch):
    from deployment.phase19 import runtime
    from deployment.phase19.storage import private_path
    from cryptography import x509
    root, inputs = tmp_path / 'state', tmp_path / 'inputs'
    root.mkdir(mode=0o700)
    inputs.mkdir(mode=0o700)
    calls = []

    def build(path, *, initialize):
        assert path == root and initialize
        cfg = runtime.configuration(path)
        manifest = runtime.RuntimeManifest.model_validate_json((path / 'manifest.json').read_text())
        assert cfg.authentication_mode == 'oidc_jwt'
        assert cfg.OIDC_CONFIGURATION['token_profile'] == 'entra_v2'
        assert cfg.OPENAI_COMPATIBLE_BASE_URL == 'https://provider.invalid/openai/v1/'
        assert cfg.OPENAI_COMPATIBLE_API_KEY_FILE == '/run/secrets/provider'
        assert not manifest.execution_permissions and manifest.chat is None and not manifest.approvals
        assert len(manifest.sources) == 1 and manifest.sources[0].classification == 'synthetic'
        calls.append(manifest)
        return None, None, SimpleNamespace(grants={}, close=lambda: None), lambda: None

    monkeypatch.setattr(runtime, 'build', build)
    import os
    previous_umask = os.umask(0o077)
    try:
        seed.seed(root, inputs)
    finally:
        os.umask(previous_umask)
    assert len(calls) == 1
    for path in [p for p in root.rglob('*') if p.is_file()] + list(inputs.iterdir()):
        private_path(path, directory=False)
    certificate = x509.load_pem_x509_certificate((inputs / 'tls.crt').read_bytes())
    names = certificate.extensions.get_extension_for_class(x509.SubjectAlternativeName).value
    assert names.get_values_for_type(x509.DNSName) == ['polymind.test']
    text = (inputs / 'streamlit.toml').read_text()
    assert 'https://identity.invalid' in text and 'expose_tokens = ["access"]' in text
    assert 'https://polymind.test:9443/oauth2callback' in text
    assert not list(root.rglob('*.pem')) and not list(inputs.glob('signing*'))
    with pytest.raises(ValueError, match='existing state'):
        seed.seed(root, inputs)


def test_operator_commands_are_local_and_ignore_inherited_docker_dotenv(tmp_path, monkeypatch):
    monkeypatch.setenv('DOCKER_HOST', 'tcp://unrelated.invalid:2375')
    monkeypatch.setenv('COMPOSE_FILE', '/production/compose.yml')
    args = rehearse.compose(tmp_path)
    assert args[:3] == ['docker', '--host', 'unix:///var/run/docker.sock']
    assert args[args.index('--env-file') + 1] == '/dev/null'
    env = rehearse.environment(tmp_path)
    assert 'DOCKER_HOST' not in env and 'COMPOSE_FILE' not in env


def test_command_failure_does_not_expose_upstream_body(tmp_path, monkeypatch):
    monkeypatch.setattr(subprocess, 'run', lambda *a, **k:
        SimpleNamespace(returncode=1, stdout='private body', stderr='private credential'))
    with pytest.raises(rehearse.CommandFailure) as caught:
        rehearse.command(['docker'], tmp_path, category='dependency_start')
    assert caught.value.diagnostic == dict(command_category='dependency_start',
        reason='process_nonzero_exit', exit_code=1)
    assert 'private' not in str(caught.value)


def test_native_ui_probe_renders_both_login_gates_without_identity(tmp_path, monkeypatch, capsys):
    from maintenance.local_rehearsal import probe
    monkeypatch.setattr(probe, 'APP_FILE', str(REPO / 'deployment/phase19/ui.py'))
    auth_file = tmp_path / 'auth.toml'
    auth_file.write_text((REPO / 'deployment/phase19/streamlit.secrets.example.toml').read_text())
    # AppTest's own secrets override does not configure native st.user. Exercise
    # the real secrets reader against an isolated file, keeping st.user intact.
    from streamlit import auth_util, config
    from streamlit.runtime.secrets import Secrets
    original_option = config.get_option
    monkeypatch.setattr(config, 'get_option', lambda key:
        [str(auth_file)] if key == 'secrets.files' else original_option(key))
    monkeypatch.setattr(auth_util, 'secrets_singleton', Secrets())
    calls = []
    monkeypatch.setattr(probe, 'get', lambda url, status: calls.append((url, status)))
    probe.ui()
    result = json.loads(capsys.readouterr().out)
    assert result['native_documents_login_gate'] and result['native_chat_login_gate']
    assert result['authenticated_browser'] == 'BLOCKED_IDENTITY'
    assert calls == [('http://api:8001/health', 200),
                     ('http://api:8001/documents/operator/context', 401)]


@pytest.mark.parametrize('remaining', ['container', 'network', ''])
def test_cleanup_scopes_removal_and_checks_absence(tmp_path, monkeypatch, remaining):
    commands = []

    def command(args, root, **kwargs):
        commands.append(args)
        if 'down' in args:
            return ''
        if 'network' in args:
            return 'network-id' if remaining == 'network' else ''
        return 'container-id' if remaining == 'container' else ''

    monkeypatch.setattr(rehearse, 'command', command)
    if remaining:
        with pytest.raises(ValueError, match='resources remain'):
            rehearse.cleanup(tmp_path)
    else:
        rehearse.cleanup(tmp_path)
    assert '--remove-orphans' in commands[0]
    assert '--rmi' not in commands[0] and '--volumes' not in commands[0]
    assert all('label=com.docker.compose.project=' + tmp_path.name in c for c in commands[1:])


@pytest.mark.parametrize('cleanup_fails', [False, True])
def test_initialization_timeout_retains_evidence_and_attempts_cleanup(tmp_path, monkeypatch, cleanup_fails):
    monkeypatch.setattr(rehearse, 'require_guest', lambda *a, **k: None)
    monkeypatch.setattr(rehearse.os, 'chown', lambda *a: None)
    monkeypatch.setattr(rehearse, 'container_evidence', lambda root: [])
    monkeypatch.setattr(rehearse, 'check_storage', lambda root: [])
    calls = []

    def command(args, root, **kwargs):
        if args[0] == 'findmnt':
            return 'ext4'
        if 'inspect' in args:
            return json.dumps([dict(Os='linux', Architecture='amd64', Id='test-only', Size=1)])
        if 'info' in args:
            return str(tmp_path)
        if 'run' in args:
            raise rehearse.CommandFailure('synthetic_state_initialization', 'timeout', timeout_seconds=180)
        return ''

    def cleanup(root):
        calls.append(root)
        if cleanup_fails:
            raise RuntimeError('private body never emitted')

    monkeypatch.setattr(rehearse, 'command', command)
    monkeypatch.setattr(rehearse, 'cleanup', cleanup)
    monkeypatch.setattr(rehearse.shutil, 'disk_usage', lambda path: SimpleNamespace(free=32 * 1024**3))
    import os
    previous_umask = os.umask(0o077)
    try:
        assert rehearse.run('synthetic-guest', 0, parent=tmp_path) == 1
    finally:
        os.umask(previous_umask)
    assert len(calls) == 1
    evidence = calls[0] / 'evidence'
    result = json.loads((evidence / 'result.json').read_text())
    assert result['outcome'] == 'FAILED' and result['failed_stage'] == 'initialize_synthetic_state'
    assert result['error_type'] == 'CommandFailure'
    assert result['failure'] == dict(stage='initialize_synthetic_state',
        command_category='synthetic_state_initialization', reason='timeout', timeout_seconds=180)
    assert result['cleanup'] == ('FAILED_RETAIN_STATE_INSPECT_SCOPED_RESOURCES' if cleanup_fails else 'VERIFIED')
    hashes = json.loads((evidence / 'sha256.json').read_text())
    assert {'result.json', 'containers.json', 'images.json', 'kit.json', 'storage.json'} <= hashes.keys()


def test_503_with_hidden_worker_and_authority_failures_is_not_identity_attribution():
    from contextlib import nullcontext
    from documents.operator.app import create_app
    from security.runtime import SecurityRuntime
    from maintenance.local_rehearsal import probe

    class Database:
        def execute(self, query):
            return SimpleNamespace(fetchone=lambda: (0,) if 'COUNT' in query else None)

    runtime = object.__new__(SecurityRuntime)
    for component in ('authority', 'governance', 'admission', 'verifier'):
        setattr(runtime, component, SimpleNamespace(ready=lambda: False))
    control = SimpleNamespace(transaction=lambda: nullcontext(Database()),
        _config=lambda db: dict(stopped=False), ready=lambda: False)
    pilot = SimpleNamespace(control=control, governance=control,
        policy=SimpleNamespace(audit_limit=100),
        publication=SimpleNamespace(authority=SimpleNamespace(active=lambda: SimpleNamespace(generation=None))))
    workflow = SimpleNamespace(pilot=pilot, actions=SimpleNamespace(ready=lambda: False))
    runner = SimpleNamespace(thread=SimpleNamespace(is_alive=lambda: False), outcome='IDLE', heartbeat=0)
    app = create_app(runtime, workflow, runner)
    response = next(route.endpoint for route in app.routes if route.path == '/ready')()
    assert response.status_code == 503
    observation = probe.readiness_observation(json.loads(response.body))
    assert observation['api_readiness'] == 'UNRESOLVED'
    assert observation['identity_limitation'] == 'EXPECTED_UNAVAILABLE'
    assert {'security_authority', 'governance', 'admission', 'worker_liveness_and_heartbeat'} <= set(
        observation['unverified_readiness_predicates'])


@pytest.mark.parametrize('change', [dict(stopped=True), dict(unsettled=True),
    dict(audit_full=True), dict(status='authority_unavailable'), dict(worker='RECONCILIATION_REQUIRED')])
def test_known_readiness_faults_are_not_accepted_as_identity_limitations(change):
    from maintenance.local_rehearsal import probe
    response = dict(status='unavailable', stopped=False, unsettled=False,
                    audit_full=False, worker='IDLE', publication='idle')
    response.update(change)
    with pytest.raises(AssertionError):
        probe.readiness_observation(response)


@pytest.mark.parametrize('kind,expected', [('api', 'api_readiness'), ('ui', 'authenticated_browser')])
def test_probe_summary_exports_only_verified_allowlisted_fields(kind, expected):
    summary = dict(rehearse.PROBE_SUMMARIES[kind], upstream_body='private-payload', token='private-token')
    filtered = rehearse.probe_summary(json.dumps(summary), kind)
    assert expected in filtered
    assert 'private' not in json.dumps(filtered)
    summary[expected] = 'READY'
    with pytest.raises(ValueError, match='Invalid probe summary'):
        rehearse.probe_summary(json.dumps(summary), kind)


def test_probe_failure_reports_checkpoint_without_exception_text(monkeypatch, capsys):
    from maintenance.local_rehearsal import probe

    def failure():
        probe.checking('redis_read_write')
        raise OSError('private credential; private upstream body')

    monkeypatch.setattr(probe, 'api', failure)
    assert probe.main('api') == 1
    diagnostic = json.loads(capsys.readouterr().out)
    assert diagnostic == dict(probe_failure=dict(check='redis_read_write', reason='connection_or_io_failed'))


@pytest.mark.parametrize('stderr,code,category,reason', [
    ('permission denied: PRIVATE_TOKEN', 1, 'dependency_start', 'permission_denied'),
    ('no space left on device PRIVATE_STATE', 1, 'dependency_start', 'no_space_left'),
    ('PRIVATE_HTTP_BODY', 60, 'https_gateway', 'tls_certificate_verification_failed'),
    ('PRIVATE_HTTP_BODY', 28, 'https_gateway', 'timeout'),
    ('FileNotFoundError: PRIVATE_PATH no such file or directory', 1,
     'synthetic_state_initialization', 'path_missing'),
    ('upstream PRIVATE_TOKEN', 1, 'synthetic_state_initialization', 'process_nonzero_exit')])
def test_command_reasons_are_actionable_and_redacted(tmp_path, monkeypatch, stderr, code, category, reason):
    monkeypatch.setattr(subprocess, 'run', lambda *a, **k:
        SimpleNamespace(returncode=code, stdout='PRIVATE_CONFIG', stderr=stderr))
    with pytest.raises(rehearse.CommandFailure) as caught:
        rehearse.command(['ignored', 'PRIVATE_ARGV'], tmp_path, category=category)
    assert caught.value.diagnostic['reason'] == reason
    assert 'PRIVATE' not in json.dumps(caught.value.diagnostic) + str(caught.value)
    if stderr.startswith('FileNotFoundError:'):
        assert caught.value.diagnostic['exception_type'] == 'FileNotFoundError'


def test_timeout_and_structured_probe_failure_are_redacted(tmp_path, monkeypatch):
    def timeout(*args, **kwargs):
        raise subprocess.TimeoutExpired(['PRIVATE_ARGV'], 50, output='PRIVATE_OUTPUT', stderr='PRIVATE_SECRET')

    monkeypatch.setattr(subprocess, 'run', timeout)
    with pytest.raises(rehearse.CommandFailure) as caught:
        rehearse.command(['ignored'], tmp_path, category='probe_api', timeout=50)
    assert caught.value.diagnostic == dict(command_category='probe_api', reason='timeout', timeout_seconds=50)
    for check, reason in [('redis_read_write', 'connection_or_io_failed'), ('PRIVATE_TOKEN', 'PRIVATE_BODY')]:
        monkeypatch.setattr(subprocess, 'run', lambda *a, **k:
            SimpleNamespace(returncode=1, stderr='PRIVATE_SECRET', stdout=json.dumps(dict(
                probe_failure=dict(check=check, reason=reason, token='PRIVATE_TOKEN')))))
        with pytest.raises(rehearse.CommandFailure) as caught:
            rehearse.command(['ignored'], tmp_path, category='probe_api')
        assert 'PRIVATE' not in json.dumps(caught.value.diagnostic)
        if check == 'redis_read_write':
            assert caught.value.diagnostic['probe_check'] == check
        else:
            assert caught.value.diagnostic['reason'] == 'process_nonzero_exit'


@pytest.mark.parametrize('failure_point', ['ui', 'ui_timeout', 'endpoint', 'connection', 'gateway', 'stats', None])
def test_completed_summaries_survive_later_failures_and_never_claim_readiness(
        tmp_path, monkeypatch, failure_point):
    import itertools
    import os
    monkeypatch.setattr(rehearse, 'require_guest', lambda *a, **k: None)
    monkeypatch.setattr(rehearse.os, 'chown', lambda *a: None)
    monkeypatch.setattr(rehearse, 'check_storage', lambda root: [])
    cleanup_calls = []
    ui_calls = []
    monkeypatch.setattr(rehearse, 'cleanup', lambda root: cleanup_calls.append(root))
    records = [dict(service=name, state='running', oom=False, restarts=0, health='healthy',
        requested_image=rehearse.IMAGES[name if name in ('redis', 'chroma') else 'app'])
        for name in ('api', 'ui', 'gateway', 'redis', 'chroma')]
    records[0]['health'] = 'unhealthy'
    monkeypatch.setattr(rehearse, 'container_evidence', lambda root: records)
    monkeypatch.setattr(rehearse, 'time', SimpleNamespace(
        monotonic=(iter([0, 0, 1, 200, 201]).__next__ if failure_point == 'ui_timeout' else
                   itertools.count(0, 200).__next__), sleep=lambda seconds: None))
    monkeypatch.setattr(rehearse.shutil, 'disk_usage', lambda path: SimpleNamespace(free=32 * 1024**3))

    def endpoint(root, image_id):
        assert image_id == 'test-only'
        observation = dict(ipv4='172.28.0.4', validation='VERIFIED')
        if failure_point == 'endpoint':
            observation.update(validation='FAILED', reason='network_identity_matches')
        (root / 'evidence/gateway.json').write_text(json.dumps(observation))
        if failure_point == 'endpoint':
            raise rehearse.CommandFailure('gateway_endpoint', 'network_identity_matches')
        return observation

    monkeypatch.setattr(rehearse, 'gateway_endpoint', endpoint)

    def command(args, root, **kwargs):
        category = kwargs.get('category')
        if args[0] == 'findmnt':
            return 'ext4'
        if 'inspect' in args:
            return json.dumps([dict(Os='linux', Architecture='amd64', Id='test-only', Size=1)])
        if 'info' in args:
            return str(tmp_path)
        if category in {'probe_api', 'probe_ui'}:
            kind = category.removeprefix('probe_')
            if kind == 'ui':
                ui_calls.append(kind)
                if failure_point == 'ui_timeout':
                    raise rehearse.CommandFailure(category, 'timeout', timeout_seconds=50)
            if kind == failure_point:
                raise rehearse.CommandFailure(category, 'assertion_failed', probe_check='documents_login_gate')
            return json.dumps(dict(rehearse.PROBE_SUMMARIES[kind], token='PRIVATE_TOKEN'))
        if args[0] == 'curl':
            assert args[args.index('--resolve') + 1] == 'polymind.test:9443:172.28.0.4'
            assert '--cacert' in args and '--insecure' not in args and '-k' not in args
            assert '--noproxy' in args and args[-1].startswith('https://polymind.test:9443/')
            if failure_point == 'connection':
                raise rehearse.CommandFailure('https_gateway', 'connection_failed', exit_code=7)
            if failure_point == 'gateway' and '-H' in args:
                raise rehearse.CommandFailure('https_gateway', 'tls_certificate_verification_failed', exit_code=60)
            return '403' if '-H' in args else '200'
        if category == 'resource_sample' and failure_point == 'stats':
            raise rehearse.CommandFailure(category, 'permission_denied', exit_code=1)
        return ''

    monkeypatch.setattr(rehearse, 'command', command)
    previous_umask = os.umask(0o077)
    try:
        assert rehearse.run('synthetic-guest', 0, parent=tmp_path) == (0 if failure_point is None else 1)
    finally:
        os.umask(previous_umask)
    assert len(cleanup_calls) == 1
    evidence = cleanup_calls[0] / 'evidence'
    summaries = json.loads((evidence / 'probes.json').read_text())
    result = json.loads((evidence / 'result.json').read_text())
    assert summaries['api']['api_liveness'] and summaries['api']['api_readiness'] == 'UNRESOLVED'
    assert result['overall_readiness'] == result['api_readiness'] == 'UNRESOLVED'
    assert result['cleanup'] == 'VERIFIED'
    if failure_point not in ('ui', 'ui_timeout'):
        assert summaries['ui']['native_documents_login_gate']
        assert json.loads((evidence / 'gateway.json').read_text())['ipv4'] == '172.28.0.4'
        assert 'gateway.json' in json.loads((evidence / 'sha256.json').read_text())
    if failure_point in ('gateway', 'stats', None):
        assert summaries['gateway']['hostname_verified_tls']
    if failure_point is None:
        assert result['outcome'] == 'STARTUP_CONNECTIVITY_VERIFIED_READINESS_UNRESOLVED'
    else:
        assert result['outcome'] == 'FAILED'
        assert result['failure']['stage'] == result['failed_stage']
        assert result['failure']['command_category'] in {
            'probe_ui', 'gateway_endpoint', 'https_gateway', 'resource_sample'}
    assert all('PRIVATE' not in p.read_text() for p in evidence.iterdir())
    assert json.loads((evidence / 'sha256.json').read_text())['probes.json']
    if failure_point == 'ui_timeout':
        assert ui_calls == ['ui']


@pytest.fixture
def gateway_inspection(tmp_path, monkeypatch):
    root = tmp_path / 'polymind-rehearsal-0123456789ab'
    (root / 'evidence').mkdir(parents=True)
    cid, nid, eid = 'a' * 64, 'b' * 64, 'c' * 64
    name = root.name + '_frontend'
    labels = {'com.docker.compose.project': root.name, 'com.docker.compose.service': 'gateway'}
    record = dict(Id=cid, Image=rehearse.IMAGES['app'].split('@')[1], RestartCount=0,
        Config=dict(Image=rehearse.IMAGES['app'], Labels=labels, Env=['PRIVATE_CREDENTIAL']),
        State=dict(Status='running', OOMKilled=False, Health=dict(Status='healthy')),
        HostConfig=dict(PortBindings={}), NetworkSettings=dict(Ports={'9443/tcp': None}, Networks={
            name: dict(NetworkID=nid, EndpointID=eid, IPAddress='172.28.0.4', IPPrefixLen=16)}))
    network = dict(Id=nid, Name=name, Driver='bridge', Internal=True, EnableIPv6=False,
        Labels={'com.docker.compose.project': root.name, 'com.docker.compose.network': 'frontend'},
        Options={'unrelated_option': 'PRIVATE_CONFIGURATION'},
        IPAM=dict(Config=[dict(Subnet='172.28.0.0/16', Gateway='172.28.0.1')]),
        Containers={cid: dict(EndpointID=eid, IPv4Address='172.28.0.4/16')})
    calls = []

    def command(args, run_root, **kwargs):
        assert run_root == root and kwargs['timeout'] == 10
        calls.append(args)
        if args[-3:] == ['ps', '-q', 'gateway']:
            return cid
        if 'network' in args:
            assert args[-1] == nid
            return json.dumps([network])
        assert args[-2:] == ['inspect', cid]
        return json.dumps([record])

    monkeypatch.setattr(rehearse, 'command', command)
    return root, record, network, calls


def test_gateway_resolves_verified_private_endpoint_without_publishing_or_exporting_secrets(gateway_inspection):
    root, record, network, calls = gateway_inspection
    observation = rehearse.gateway_endpoint(root, record['Image'])
    assert observation['validation'] == 'VERIFIED' and all(observation['checks'].values())
    assert observation['ipv4'] == '172.28.0.4' and observation['port'] == 9443
    assert observation['network_id'] == network['Id'] and observation['internal']
    assert not observation['requested_port_binding'] and not observation['effective_port_binding']
    saved = (root / 'evidence/gateway.json').read_text()
    assert json.loads(saved) == observation and 'PRIVATE' not in saved
    assert len(calls) == 3 and all(args[:3] == rehearse.DOCKER for args in calls)


@pytest.mark.parametrize('target,path,value,reason', [
    ('container', ('Id',), 'd' * 64, 'container_identity_matches'),
    ('container', ('Config', 'Labels', 'com.docker.compose.project'), 'other', 'container_identity_matches'),
    ('container', ('Config', 'Labels', 'com.docker.compose.service'), 'ui', 'container_identity_matches'),
    ('container', ('Config', 'Image'), 'unverified:latest', 'pinned_image_matches'),
    ('container', ('Image',), 'sha256:' + 'd' * 64, 'pinned_image_matches'),
    ('container', ('State', 'Status'), 'exited', 'container_healthy'),
    ('container', ('State', 'Health', 'Status'), 'starting', 'container_healthy'),
    ('container', ('State', 'OOMKilled'), True, 'container_healthy'),
    ('container', ('RestartCount',), 1, 'container_healthy'),
    ('container', ('HostConfig', 'PortBindings'), {'9443/tcp': [dict(HostIp='127.0.0.1', HostPort='9443')]},
        'no_host_publication'),
    ('container', ('NetworkSettings', 'Ports'), {'9443/tcp': [dict(HostIp='0.0.0.0', HostPort='9443')]},
        'no_host_publication'),
    ('container', ('NetworkSettings', 'Networks'), {}, 'frontend_only'),
    ('network', ('Id',), 'd' * 64, 'network_identity_matches'),
    ('network', ('Labels', 'com.docker.compose.project'), 'other', 'network_identity_matches'),
    ('network', ('Labels', 'com.docker.compose.network'), 'backend', 'network_identity_matches'),
    ('network', ('Internal',), False, 'internal_bridge_matches'),
    ('network', ('Driver',), 'overlay', 'internal_bridge_matches'),
    ('network', ('EnableIPv6',), True, 'internal_bridge_matches'),
    ('network', ('Options',), {'com.docker.network.bridge.gateway_mode_ipv4': 'isolated'}, 'internal_bridge_matches'),
    ('network', ('Containers',), {}, 'inspection_invalid'),
])
def test_gateway_refuses_wrong_identity_topology_and_publication(gateway_inspection, target, path, value, reason):
    root, record, network, calls = gateway_inspection
    item = record if target == 'container' else network
    for key in path[:-1]:
        item = item[key]
    item[path[-1]] = value
    with pytest.raises(rehearse.CommandFailure) as caught:
        rehearse.gateway_endpoint(root, rehearse.IMAGES['app'].split('@')[1])
    assert caught.value.diagnostic == dict(command_category='gateway_endpoint', reason=reason)
    saved = (root / 'evidence/gateway.json').read_text()
    assert json.loads(saved)['validation'] == 'FAILED' and 'PRIVATE' not in saved
    assert all('curl' not in args for args in calls)


@pytest.mark.parametrize('address,prefix,member,reason', [
    ('127.0.0.1', 16, '127.0.0.1/16', 'private_ipv4'),
    ('169.254.1.1', 16, '169.254.1.1/16', 'private_ipv4'),
    ('8.8.8.8', 16, '8.8.8.8/16', 'private_ipv4'),
    ('::1', 16, '::1/16', 'inspection_invalid'),
    ('', 16, '', 'inspection_invalid'),
    ('172.29.0.4', 16, '172.29.0.4/16', 'address_in_subnet'),
    ('172.28.0.0', 16, '172.28.0.0/16', 'address_in_subnet'),
    ('172.28.255.255', 16, '172.28.255.255/16', 'address_in_subnet'),
    ('172.28.0.1', 16, '172.28.0.1/16', 'address_in_subnet'),
    ('172.28.0.4', 24, '172.28.0.4/24', 'address_in_subnet'),
    ('172.28.0.4', 16, '172.28.0.5/16', 'endpoint_membership_matches'),
])
def test_gateway_refuses_unusable_or_inconsistent_addresses(gateway_inspection, address, prefix, member, reason):
    root, record, network, _ = gateway_inspection
    endpoint = next(iter(record['NetworkSettings']['Networks'].values()))
    endpoint.update(IPAddress=address, IPPrefixLen=prefix)
    network['Containers'][record['Id']]['IPv4Address'] = member
    with pytest.raises(rehearse.CommandFailure, match=reason):
        rehearse.gateway_endpoint(root, record['Image'])
    assert json.loads((root / 'evidence/gateway.json').read_text())['validation'] == 'FAILED'


def test_gateway_inspection_failure_retains_sanitized_partial_observations(gateway_inspection, monkeypatch):
    root, record, network, calls = gateway_inspection
    command = rehearse.command

    def fail_network(args, *a, **kwargs):
        if 'network' in args:
            raise rehearse.CommandFailure('gateway_network_inspect', 'timeout', timeout_seconds=10)
        return command(args, *a, **kwargs)

    monkeypatch.setattr(rehearse, 'command', fail_network)
    with pytest.raises(rehearse.CommandFailure, match='timeout'):
        rehearse.gateway_endpoint(root, record['Image'])
    observed = json.loads((root / 'evidence/gateway.json').read_text())
    assert observed['network_id'] == network['Id'] and observed['validation'] == 'FAILED'
    assert observed['reason'] == 'timeout' and 'PRIVATE' not in json.dumps(observed)


def test_container_evidence_distinguishes_requested_from_effective_ports(gateway_inspection, monkeypatch):
    root, record, network, _ = gateway_inspection
    record['State']['ExitCode'] = 0
    record['HostConfig']['PortBindings'] = {'9443/tcp': [dict(HostIp='127.0.0.1', HostPort='9443')]}
    monkeypatch.setattr(rehearse, 'command', lambda args, *a, **k:
        record['Id'] if args[-2:] == ['ps', '-aq'] else json.dumps([record]))
    observation = rehearse.container_evidence(root)[0]
    assert observation['ports']['9443/tcp'][0]['HostIp'] == '127.0.0.1'
    assert observation['published_ports'] == {'9443/tcp': None}
    assert observation['networks'] == [network['Name']] and 'PRIVATE' not in json.dumps(observation)


@pytest.mark.parametrize('cli_root', [False, True])
def test_containerd_root_uses_running_config_and_matches_docker_endpoint(tmp_path, monkeypatch, cli_root):
    actual = tmp_path / 'containerd-data'
    actual.mkdir()
    config_root = tmp_path / 'unused-config-root' if cli_root else actual
    cmdline = ['/usr/bin/containerd', '--config', '/private/containerd.toml']
    if cli_root:
        cmdline.append('--root=' + str(actual))
    original = Path.read_bytes
    monkeypatch.setattr(Path, 'read_bytes', lambda p:
        '\0'.join(cmdline).encode() if str(p) == '/proc/4321/cmdline' else original(p))
    seen = []

    def command(args, root, **kwargs):
        seen.append((args, kwargs))
        if args[0] == 'systemctl':
            return '4321\n'
        assert args == ['/usr/bin/containerd', '--config', '/private/containerd.toml', 'config', 'dump']
        # A plugin root must not replace the daemon's top-level root.
        return (f"root = '{config_root}'\n[grpc]\naddress = '/run/containerd/containerd.sock'\n"
                "[plugins.example]\nroot = '/wrong/plugin/root'\nsecret = 'PRIVATE_CONFIGURATION'\n")

    monkeypatch.setattr(rehearse, 'command', command)
    info = {'Containerd': {'Address': 'unix:///run/containerd/containerd.sock'}}
    assert rehearse.containerd_root(tmp_path, info) == actual
    assert all(kwargs['timeout'] == 10 for _, kwargs in seen)
    info['Containerd']['Address'] = '/run/unrelated/containerd.sock'
    with pytest.raises(rehearse.CommandFailure) as caught:
        rehearse.containerd_root(tmp_path, info)
    assert caught.value.diagnostic['reason'] == 'containerd_storage_unresolved'
    assert 'PRIVATE' not in json.dumps(caught.value.diagnostic)


@pytest.mark.parametrize('mode', ['inactive', 'wrong_process', 'missing_root', 'relative_root'])
def test_unresolved_containerd_storage_never_falls_back_to_default(tmp_path, monkeypatch, mode):
    argv = ['/usr/bin/unrelated' if mode == 'wrong_process' else '/usr/bin/containerd']
    monkeypatch.setattr(Path, 'read_bytes', lambda p: '\0'.join(argv).encode())
    config = ("root = 'relative'\n" if mode == 'relative_root' else '')
    config += "[grpc]\naddress = '/run/containerd/containerd.sock'\n"
    monkeypatch.setattr(rehearse, 'command', lambda args, *a, **k:
        ('0' if mode == 'inactive' else '4321') if args[0] == 'systemctl' else config)
    with pytest.raises(rehearse.CommandFailure) as caught:
        rehearse.containerd_root(tmp_path, {'Containerd': {'Address': '/run/containerd/containerd.sock'}})
    assert caught.value.diagnostic['reason'] == 'containerd_storage_unresolved'


@pytest.mark.parametrize('low_role', [None, 'state', 'docker', 'containerd'])
def test_storage_checks_each_actual_filesystem_at_eight_gib(tmp_path, monkeypatch, low_role):
    paths = {role: tmp_path / role for role in ('state', 'docker', 'containerd')}
    for path in paths.values():
        path.mkdir()
    monkeypatch.setattr(rehearse, 'containerd_root', lambda root, info: paths['containerd'])
    info = dict(DockerRootDir=str(paths['docker']), Driver='overlayfs',
                DriverStatus=[['driver-type', 'io.containerd.snapshotter.v1']])
    seen = []

    def command(args, root, **kwargs):
        seen.append(args)
        if 'info' in args:
            return json.dumps(info)
        assert args[0] == 'findmnt' and '--target' in args
        role = Path(args[args.index('--target') + 1]).name
        return json.dumps(dict(filesystems=[dict(target='/mounted/' + role, fstype='ext4')]))

    monkeypatch.setattr(rehearse, 'command', command)
    monkeypatch.setattr(rehearse.shutil, 'disk_usage', lambda path: SimpleNamespace(
        free=8 * 1024**3 - (Path(path).name == low_role)))
    if low_role:
        with pytest.raises(rehearse.CommandFailure) as caught:
            rehearse.check_storage(paths['state'])
        assert caught.value.diagnostic == dict(command_category='storage_preflight',
            reason='insufficient_free_space', storage_role=low_role,
            observed_free_bytes=8 * 1024**3 - 1, minimum_free_bytes=8 * 1024**3)
    else:
        observations = rehearse.check_storage(paths['state'])
        assert [o['role'] for o in observations] == ['state', 'docker', 'containerd']
        assert all(o['minimum_free_bytes'] == 8 * 1024**3 for o in observations)
        assert [o['mount'] for o in observations] == ['/mounted/' + r for r in paths]
        # Same backing device does not require three times the reserve.
        assert len({o['device'] for o in observations}) == 1


@pytest.mark.parametrize('driver', ['overlay2', 'unrecognized'])
def test_storage_handles_verified_legacy_store_and_refuses_unknown_store(tmp_path, monkeypatch, driver):
    monkeypatch.setattr(rehearse, 'command', lambda args, *a, **k:
        json.dumps(dict(DockerRootDir=str(tmp_path), Driver=driver)) if 'info' in args else
        json.dumps(dict(filesystems=[dict(target='/', fstype='ext4')])))
    monkeypatch.setattr(rehearse, 'containerd_root', lambda *a: pytest.fail('must not assume containerd'))
    monkeypatch.setattr(rehearse.shutil, 'disk_usage', lambda path: SimpleNamespace(free=8 * 1024**3))
    if driver == 'overlay2':
        assert len(rehearse.check_storage(tmp_path)) == 2
    else:
        with pytest.raises(rehearse.CommandFailure, match='image_store_unresolved'):
            rehearse.check_storage(tmp_path)


def test_preflight_observes_storage_without_creating_a_run_or_starting_services(tmp_path, monkeypatch, capsys):
    import sys
    monkeypatch.setattr(sys, 'argv', ['rehearse.py', 'preflight', '--guest-hostname', 'lab'])
    monkeypatch.setattr(rehearse, 'require_guest', lambda hostname: hostname == 'lab')
    monkeypatch.setattr(rehearse, 'check_storage', lambda root: [dict(role='state', free_bytes=8 * 1024**3)])
    monkeypatch.setattr(rehearse, 'run', lambda *a: pytest.fail('read-only preflight started rehearsal'))
    assert rehearse.main() == 0
    assert json.loads(capsys.readouterr().out)[0]['free_bytes'] == 8 * 1024**3


def test_preflight_failure_is_sanitized_and_nonzero(monkeypatch, capsys):
    import sys
    monkeypatch.setattr(sys, 'argv', ['rehearse.py', 'preflight', '--guest-hostname', 'lab'])
    monkeypatch.setattr(rehearse, 'require_guest', lambda hostname: None)

    def failure(root):
        raise ValueError('PRIVATE_CONTAINERD_CONFIGURATION')

    monkeypatch.setattr(rehearse, 'check_storage', failure)
    assert rehearse.main() == 1
    assert json.loads(capsys.readouterr().out) == dict(failure=dict(stage='preflight',
        command_category='local_check', reason='local_check_failed'))


@pytest.mark.parametrize('free', [8 * 1024**3, 8 * 1024**3 - 1])
def test_guest_capacity_guard_uses_local_eight_gib_floor(monkeypatch, free):
    monkeypatch.setattr(rehearse.os, 'geteuid', lambda: 0)
    monkeypatch.setattr(rehearse.os, 'cpu_count', lambda: 4)
    monkeypatch.setattr(rehearse.socket, 'gethostname', lambda: 'lab')
    monkeypatch.setenv('SSH_CONNECTION', 'synthetic authenticated SSH session')
    monkeypatch.setattr(Path, 'read_text', lambda p:
        'Microsoft Corporation' if str(p).endswith('sys_vendor') else 'MemTotal: 8388608 kB\n')
    monkeypatch.setattr(rehearse.shutil, 'which', lambda binary: '/usr/bin/' + binary)
    monkeypatch.setattr(rehearse.shutil, 'disk_usage', lambda path: SimpleNamespace(free=free))
    if free < 8 * 1024**3:
        with pytest.raises(ValueError) as caught:
            rehearse.require_guest('lab')
        assert rehearse.failure_diagnostic(caught.value, 'preflight')['reason'] == 'insufficient_free_space'
    else:
        assert rehearse.require_guest('lab') is None
