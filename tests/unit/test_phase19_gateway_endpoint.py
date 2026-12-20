"""Production discovery refusal contracts; these are not real kernel evidence."""
import copy
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from deployment.phase19 import network_policy as p
from maintenance.phase19 import gateway_endpoint as g
from tests.unit.test_phase19_network_policy import policy, resolver, NOW


@pytest.fixture
def endpoint():
    cid, nid, eid = 'a' * 64, 'b' * 64, 'c' * 64
    image = 'sha256:' + '1' * 64
    reference = 'polymind@' + image
    mac = '02:00:00:00:00:04'
    record = dict(Id=cid, Image=image,
        Config=dict(Image=reference, Labels={'com.docker.compose.project': g.PROJECT,
                                           'com.docker.compose.service': 'gateway'}),
        State=dict(Running=True, Restarting=False, OOMKilled=False, Health=dict(Status='healthy')),
        HostConfig=dict(PublishAllPorts=False, PortBindings={}),
        NetworkSettings=dict(Ports={'9443/tcp': None}, Networks={g.FRONTEND:
            dict(NetworkID=nid, EndpointID=eid, IPAddress='172.28.0.4', IPPrefixLen=16, MacAddress=mac)}))
    network = dict(Id=nid, Name=g.FRONTEND, Driver='bridge', Internal=True, EnableIPv6=False,
        Labels={'com.docker.compose.project': g.PROJECT, 'com.docker.compose.network': 'frontend'},
        Options={'com.docker.network.bridge.name': 'pm19-front'},
        IPAM=dict(Config=[dict(Subnet='172.28.0.0/16', Gateway='172.28.0.1')]),
        Containers={cid: dict(EndpointID=eid, IPv4Address='172.28.0.4/16', MacAddress=mac)})
    return record, network, cid, reference, image


def test_verified_private_endpoint(endpoint):
    result = g.inspect_endpoint(*endpoint)
    assert result['ipv4'] == '172.28.0.4' and result['port'] == 9443
    assert result['tls_hostname'] == 'polymind.test'


@pytest.mark.parametrize('target,path,value', [
    (0, ('Id',), 'd' * 64),
    (0, ('Image',), 'sha256:' + '2' * 64),
    (0, ('Config', 'Image'), 'polymind:latest'),
    (0, ('Config', 'Labels', 'com.docker.compose.project'), 'foreign'),
    (0, ('Config', 'Labels', 'com.docker.compose.service'), 'ui'),
    (0, ('Config', 'Labels', 'com.docker.compose.oneoff'), 'True'),
    (0, ('State', 'Running'), False),
    (0, ('State', 'Restarting'), True),
    (0, ('State', 'Health', 'Status'), 'starting'),
    (0, ('HostConfig', 'PublishAllPorts'), True),
    (0, ('HostConfig', 'PortBindings'), {'9443/tcp': [{'HostIp': '127.0.0.1', 'HostPort': '9443'}]}),
    (0, ('NetworkSettings', 'Ports'), {'9443/tcp': [{'HostIp': '0.0.0.0', 'HostPort': '9443'}]}),
    (0, ('NetworkSettings', 'Networks'), {}),
    (0, ('NetworkSettings', 'Networks', g.FRONTEND, 'EndpointID'), 'short'),
    (0, ('NetworkSettings', 'Networks', g.FRONTEND, 'IPAddress'), '127.0.0.1'),
    (0, ('NetworkSettings', 'Networks', g.FRONTEND, 'IPAddress'), '8.8.8.8'),
    (0, ('NetworkSettings', 'Networks', g.FRONTEND, 'IPAddress'), '172.29.0.4'),
    (0, ('NetworkSettings', 'Networks', g.FRONTEND, 'IPAddress'), '172.28.0.1'),
    (0, ('NetworkSettings', 'Networks', g.FRONTEND, 'IPAddress'), '172.28.0.0'),
    (0, ('NetworkSettings', 'Networks', g.FRONTEND, 'IPAddress'), '172.28.255.255'),
    (0, ('NetworkSettings', 'Networks', g.FRONTEND, 'IPPrefixLen'), 24),
    (1, ('Id',), 'd' * 64),
    (1, ('Labels', 'com.docker.compose.project'), 'foreign'),
    (1, ('Labels', 'com.docker.compose.network'), 'backend'),
    (1, ('Driver',), 'overlay'),
    (1, ('Internal',), False),
    (1, ('EnableIPv6',), True),
    (1, ('Options', 'com.docker.network.bridge.name'), 'wrong'),
    (1, ('Options', 'com.docker.network.bridge.gateway_mode_ipv4'), 'isolated'),
    (1, ('Containers',), {}),
    (1, ('Containers', 'a' * 64, 'EndpointID'), 'd' * 64),
    (1, ('Containers', 'a' * 64, 'IPv4Address'), '172.28.0.5/16'),
    (1, ('Containers', 'a' * 64, 'MacAddress'), '02:00:00:00:00:05'),
])
def test_foreign_unhealthy_published_or_inconsistent_endpoint_denied(endpoint, target, path, value):
    item = endpoint[target]
    for key in path[:-1]:
        item = item[key]
    item[path[-1]] = value
    with pytest.raises((g.EndpointError, KeyError)):
        g.inspect_endpoint(*endpoint)


def kernel(address='172.28.0.4', expires=20000):
    return {'nftables': [{'metainfo': {'json_schema_version': 1}}, {'set': {
        'family': 'inet', 'table': 'polymind19', 'name': 'gateway', 'type': 'ipv4_addr',
        'flags': ['timeout'], 'elem': [{'elem': {'val': address, 'timeout': 30000, 'expires': expires}}]}}]}


@pytest.mark.parametrize('address,expires,remaining', [
    ('172.28.0.5', 20000, 30000), ('172.28.0.4', 0, 30000),
    ('172.28.0.4', 20000, 19999), ('172.28.0.4', 30001, 40000),
])
def test_stale_expired_or_overlong_kernel_membership_denied(address, expires, remaining):
    with pytest.raises(g.EndpointError):
        g.kernel_member(kernel(address, expires), '172.28.0.4', remaining)


def test_missing_or_ambiguous_kernel_membership_denied():
    for values in ([], kernel()['nftables'][1]['set']['elem'] * 2):
        data = kernel(); data['nftables'][1]['set']['elem'] = values
        with pytest.raises(g.EndpointError):
            g.kernel_member(data, '172.28.0.4', 30000)


@pytest.fixture
def discovery(endpoint, policy):
    record, network, cid, reference, image = endpoint
    bound = {'gateway': '172.28.0.4'}
    calls = []
    def run(args, **kwargs):
        calls.append(args)
        if args[0] == '/usr/bin/python3' or args[0] == '/usr/bin/systemctl':
            return ''
        if args[0] == '/usr/bin/docker':
            if args[1] == 'ps': return cid
            if args[1] == 'inspect': return json.dumps(record)
            return json.dumps([network])
        if '-j' in args: return json.dumps(kernel())
        return p.rules(policy)[len('add table inet polymind19\ndelete table inet polymind19\n'):]
    fake = SimpleNamespace(**{name: getattr(p, name) for name in (
        'strict_json', 'utc', 'validated_enforcement')},
        policy_input=lambda _: (b'', policy, None), inventory=lambda *args: copy.deepcopy(bound))
    return fake, reference, run, calls, bound


def test_discovery_uses_existing_admission_and_kernel_correspondence(discovery):
    fake, reference, run, calls, _ = discovery
    result = g.discover(fake, reference, run, now=lambda: NOW)
    assert result['validation'] == 'VERIFIED_OBSERVATION'
    assert 0 < result['kernel_remaining_ms'] < 20000
    assert sum(args[-1] == 'admit-network' for args in calls) == 2
    assert all('.Env' not in arg and '.State}}' not in arg for args in calls for arg in args)


@pytest.mark.parametrize('fault', ['ambiguous', 'admission', 'foreign-set', 'recreated', 'expired', 'changed-rules'])
def test_discovery_rejects_ambiguous_recreated_expired_or_unadmitted_route(discovery, fault):
    fake, reference, run, calls, bound = discovery
    count = 0
    def broken(args, **kwargs):
        nonlocal count
        if fault == 'admission' and args[-1] == 'admit-network':
            raise g.EndpointError('denied')
        if fault == 'ambiguous' and args[0] == '/usr/bin/docker' and args[1] == 'ps':
            return 'a' * 64 + '\n' + 'd' * 64
        if '-j' in args and fault in {'foreign-set', 'expired'}:
            return json.dumps(kernel('172.28.0.5' if fault == 'foreign-set' else '172.28.0.4',
                                     0 if fault == 'expired' else 20000))
        if fault == 'changed-rules' and args[0] == '/usr/sbin/nft' and '-j' not in args:
            return run(args).replace('tcp dport 9443 accept', 'tcp dport 9444 accept')
        if fault == 'recreated' and args[0] == '/usr/bin/docker' and args[1] == 'inspect':
            count += 1
            if count == 2: bound['gateway'] = '172.28.0.5'
        return run(args, **kwargs)
    if fault == 'recreated':
        # A new endpoint cannot be substituted after the first complete observation.
        fake.inventory = lambda *a: {'gateway': '172.28.0.4' if not count else '172.28.0.5'}
    with pytest.raises((g.EndpointError, p.PolicyError)):
        g.discover(fake, reference, broken, now=lambda: NOW)


def test_gateway_policy_refresh_replaces_old_address_and_expires(policy):
    old = p.snapshot(policy, {'gateway': '172.28.0.4'}, resolver, NOW)
    new = p.snapshot(policy, {'gateway': '172.28.0.5'}, resolver, NOW)
    assert old['gateway'][0][0] != new['gateway'][0][0]
    script = p.replace_sets(new)
    assert 'flush set inet polymind19 gateway' in script and '172.28.0.4' not in script
    assert 0 < new['gateway'][0][1] <= p.MAX_AGE - p.APPLY_MARGIN
    assert 'gateway' not in p.snapshot(policy, {'gateway': '172.28.0.5'}, resolver,
                                       p.utc(policy['window']['until']))
    assert 'add element inet polymind19 gateway' not in p.replace_sets({})


@pytest.mark.parametrize('fault', ['window-expired-during-read', 'policy-changed'])
def test_final_observation_cannot_outlive_window_or_input_revision(discovery, fault):
    fake, reference, run, calls, _ = discovery
    read = False
    original = fake.policy_input(g.POLICY)
    def observe(args, **kwargs):
        nonlocal read
        if '-j' in args:
            read = True
        return run(args, **kwargs)
    if fault == 'policy-changed':
        fake.policy_input = lambda _: (b'changed' if read else original[0], original[1], original[2])
    now = lambda: NOW + (3600 if read and fault == 'window-expired-during-read' else 0)
    with pytest.raises(g.EndpointError):
        g.discover(fake, reference, observe, now=now)


def test_host_control_and_image_boundaries():
    assert g.POLICY_SHA256 == hashlib.sha256(Path(p.__file__).read_bytes()).hexdigest()
    assert 'maintenance/' in Path('.dockerignore').read_text().splitlines()


def test_unreviewed_policy_source_never_executes(tmp_path, monkeypatch):
    source = tmp_path / 'policy.py'
    source.write_text("raise RuntimeError('must never execute')")
    monkeypatch.setattr(g, 'POLICY_PROGRAM', source)
    with pytest.raises(g.EndpointError, match='reviewed host policy'):
        g.load_policy()


def test_command_pins_daemon_and_sanitizes_errors(monkeypatch):
    def failed(args, **kwargs):
        assert args[1:3] == ['--host=unix:///var/run/docker.sock',
                             '--config=/var/lib/polymind-network-rollback/docker-client']
        assert 'DOCKER_HOST' not in kwargs['env']
        return SimpleNamespace(returncode=1, stdout='', stderr='PRIVATE_UPSTREAM_BODY')
    monkeypatch.setattr(g.subprocess, 'run', failed)
    with pytest.raises(g.EndpointError) as caught:
        g.command(['/usr/bin/docker', 'ps'])
    assert 'PRIVATE' not in str(caught.value)


def test_gateway_wire_runner_selects_only_new_case_and_always_cleans(tmp_path, monkeypatch):
    from maintenance.phase19 import run_network_verification as runner
    calls = []
    monkeypatch.setattr(runner, '__file__', str(Path('maintenance/phase19/run_network_verification.py').resolve()))
    monkeypatch.setattr('sys.argv', ['runner', '--tools', str(tmp_path), '--dns-tools', str(tmp_path),
                                    '--image', 'sha256:' + '1' * 64, '--gateway-only'])
    def run(args, **kwargs):
        calls.append((args, kwargs))
        if args[1] == 'run':
            assert args[-1] == 'WirePolicy.test_40_host_gateway_lifetime_readdressing_and_containment'
            assert args[args.index('--network') + 1] == 'none' and '--pull=never' in args
            assert kwargs['timeout'] == 180
            raise runner.subprocess.TimeoutExpired(args, 180)
        return SimpleNamespace(returncode=0)
    monkeypatch.setattr(runner.subprocess, 'run', run)
    with pytest.raises(runner.subprocess.TimeoutExpired):
        runner.main()
    name = calls[0][0][calls[0][0].index('--name') + 1]
    assert calls[1][0] == ['docker', 'rm', '--force', name]
