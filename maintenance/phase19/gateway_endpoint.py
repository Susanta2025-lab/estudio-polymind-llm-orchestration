"""Operator-only production endpoint discovery; never grants network permission.

Install beside the unchanged reviewed host policy. Run with system Python -I.
Output is a current observation, never a reusable destination authorization.
"""
import argparse
import hashlib
import ipaddress
import json
import os
from pathlib import Path
import re
import subprocess
import time
from types import SimpleNamespace

POLICY_PROGRAM = Path('/usr/local/lib/polymind/network_policy.py')
POLICY_SHA256 = '4f3a470b3394cfc34e3f5c858e1906134da62aa0fa93bd771b55870f7bc3c828'
POLICY = Path('/etc/polymind/network-policy.json')
PROJECT = 'polymind19'
FRONTEND = PROJECT + '_frontend'


class EndpointError(ValueError):
    """Refuse the destination without disclosing raw infrastructure output."""


def command(args, *, timeout=8):
    if args[0] == '/usr/bin/docker':
        args = [args[0], '--host=unix:///var/run/docker.sock',
                '--config=/var/lib/polymind-network-rollback/docker-client', *args[1:]]
    result = subprocess.run(args, capture_output=True, text=True, timeout=timeout,
                            check=False, env={'PATH': os.defpath, 'LANG': 'C.UTF-8', 'TZ': 'UTC'})
    if result.returncode or len(result.stdout) > 262144:
        raise EndpointError('local endpoint observation unavailable')
    return result.stdout


def load_policy():
    # Execute only the exact accepted generator; reuse its custody/parser/topology checks.
    raw = POLICY_PROGRAM.read_bytes()
    if hashlib.sha256(raw).hexdigest() != POLICY_SHA256:
        raise EndpointError('reviewed host policy required')
    scope = {'__name__': 'gateway_policy', '__file__': str(POLICY_PROGRAM)}
    exec(compile(raw, str(POLICY_PROGRAM), 'exec'), scope)
    p = SimpleNamespace(**scope)
    if p.protected_bytes(POLICY_PROGRAM, 0o644, 65536)[0] != raw:
        raise EndpointError('host policy changed')
    return p


def require(condition):
    if not condition:
        raise EndpointError('gateway destination not verified')


def inspect_endpoint(record, network, cid, image_reference, image_id):
    """LR-04 identity/membership checks, with the production bridge contract."""
    require(bool(re.fullmatch(r'[0-9a-f]{64}', cid)))
    require(bool(re.fullmatch(r'[^\s@]+@sha256:[0-9a-f]{64}', image_reference)))
    require(bool(re.fullmatch(r'sha256:[0-9a-f]{64}', image_id)))
    labels = record['Config']['Labels']
    require(record['Id'] == cid and labels['com.docker.compose.project'] == PROJECT
            and labels['com.docker.compose.service'] == 'gateway'
            and labels.get('com.docker.compose.oneoff', 'False') == 'False')
    require(record['Image'] == image_id and record['Config']['Image'] == image_reference)
    require(record['State']['Running'] is True and not record['State']['Restarting']
            and not record['State']['OOMKilled'] and record['State']['Health']['Status'] == 'healthy')
    require(not record['HostConfig']['PublishAllPorts']
            and not any((record['HostConfig']['PortBindings'] or {}).values())
            and not any((record['NetworkSettings']['Ports'] or {}).values()))
    endpoints = record['NetworkSettings']['Networks']
    require(set(endpoints) == {FRONTEND})
    endpoint = endpoints[FRONTEND]
    require(all(re.fullmatch(r'[0-9a-f]{64}', endpoint[k]) for k in ('NetworkID', 'EndpointID')))
    require(network['Id'] == endpoint['NetworkID'] and network['Name'] == FRONTEND
            and network['Labels']['com.docker.compose.project'] == PROJECT
            and network['Labels']['com.docker.compose.network'] == 'frontend'
            and network['Driver'] == 'bridge' and network['Internal'] is True
            and network['EnableIPv6'] is False
            and network['Options']['com.docker.network.bridge.name'] == 'pm19-front'
            and network['Options'].get('com.docker.network.bridge.gateway_mode_ipv4', 'nat') == 'nat')
    address = ipaddress.IPv4Address(endpoint['IPAddress'])
    require(any(address in ipaddress.IPv4Network(cidr)
                for cidr in ('10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16')))
    configs = network['IPAM']['Config']
    require(len(configs) == 1)
    subnet = ipaddress.IPv4Network(configs[0]['Subnet'])
    require(address in subnet and address not in (subnet.network_address, subnet.broadcast_address)
            and endpoint['IPPrefixLen'] == subnet.prefixlen and str(address) != configs[0].get('Gateway'))
    member = network['Containers'][cid]
    require(member['EndpointID'] == endpoint['EndpointID']
            and member['IPv4Address'] == f'{address}/{subnet.prefixlen}'
            and member['MacAddress'] == endpoint['MacAddress'])
    return dict(container_id=cid, network_id=network['Id'], endpoint_id=endpoint['EndpointID'],
                ipv4=str(address), port=9443, tls_hostname='polymind.test')


def kernel_member(data, address, remaining_ms):
    sets = [item['set'] for item in data['nftables'] if 'set' in item]
    require(len(sets) == 1)
    s = sets[0]
    require(s['family'] == 'inet' and s['table'] == 'polymind19' and s['name'] == 'gateway'
            and s['type'] == 'ipv4_addr' and s['flags'] == ['timeout'])
    require(len(s['elem']) == 1)
    element = s['elem'][0]['elem']
    require(element['val'] == address and type(element['expires']) is int
            and type(element['timeout']) is int
            and 0 < element['expires'] <= min(element['timeout'], remaining_ms)
            and element['timeout'] <= 60000)
    return element['expires']


def discover(p, image_reference, run=command, now=time.time):
    captured = p.policy_input(POLICY)
    doc = captured[1]
    require(p.utc(doc['valid_from']) <= now() < p.utc(doc['valid_until'])
            and p.utc(doc['window']['from']) <= now() < p.utc(doc['window']['until']))
    # This existing admission action verifies ready containment and bootstrap/kernel correspondence.
    run(['/usr/bin/python3', '-I', '/usr/local/lib/polymind/network_containment.py', 'admit-network'], timeout=15)
    run(['/usr/bin/systemctl', 'is-active', '--quiet', 'polymind.service'])
    bound = p.inventory(doc, run)
    ids = run(['/usr/bin/docker', 'ps', '-aq', '--no-trunc', '--filter',
               'label=com.docker.compose.project=' + PROJECT, '--filter',
               'label=com.docker.compose.service=gateway']).split()
    require(len(ids) == 1 and bool(re.fullmatch(r'[0-9a-f]{64}', ids[0])))
    # Selected fields only: never request Env, mounted secrets or raw full inspection.
    fmt = ('{"Id":{{json .Id}},"Image":{{json .Image}},'
           '"Config":{"Image":{{json .Config.Image}},"Labels":{{json .Config.Labels}}},'
           '"State":{"Running":{{json .State.Running}},"Restarting":{{json .State.Restarting}},'
           '"OOMKilled":{{json .State.OOMKilled}},"Health":{"Status":{{json .State.Health.Status}}}},'
           '"HostConfig":{"PublishAllPorts":{{json .HostConfig.PublishAllPorts}},'
           '"PortBindings":{{json .HostConfig.PortBindings}}},'
           '"NetworkSettings":{"Ports":{{json .NetworkSettings.Ports}},"Networks":{{json .NetworkSettings.Networks}}}}')
    def observe():
        record = p.strict_json(run(['/usr/bin/docker', 'inspect', '--format', fmt, ids[0]]))
        networks = p.strict_json(run(['/usr/bin/docker', 'network', 'inspect', FRONTEND]))
        require(len(networks) == 1)
        return inspect_endpoint(record, networks[0], ids[0], image_reference, doc['images']['gateway'])
    endpoint = observe()
    require(bound['gateway'] == endpoint['ipv4'])
    p.validated_enforcement(doc, run(['/usr/sbin/nft', 'list', 'table', 'inet', 'polymind19']))
    # Reject visible recreation/topology changes during discovery. No atomic lease is claimed.
    require(p.inventory(doc, run) == bound and observe() == endpoint)
    run(['/usr/bin/python3', '-I', '/usr/local/lib/polymind/network_containment.py', 'admit-network'], timeout=15)
    require(now() < min(p.utc(doc['window']['until']), p.utc(doc['valid_until'])))
    remaining = int((min(p.utc(doc['window']['until']), p.utc(doc['valid_until'])) - now()) * 1000)
    began = time.monotonic()
    lifetime = kernel_member(p.strict_json(run(['/usr/sbin/nft', '-j', 'list', 'set', 'inet',
                                               'polymind19', 'gateway'])), endpoint['ipv4'], remaining)
    lifetime -= int((time.monotonic() - began) * 1000) + 1
    require(lifetime > 0 and now() < min(p.utc(doc['window']['until']), p.utc(doc['valid_until']))
            and p.policy_input(POLICY) == captured)
    return dict(endpoint, validation='VERIFIED_OBSERVATION', kernel_remaining_ms=lifetime)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--image-reference', required=True, help='Approved repository@sha256 reference')
    args = parser.parse_args()
    try:
        require(os.geteuid() == 0)
        p = load_policy()
        print(json.dumps(discover(p, args.image_reference), sort_keys=True))
    except (ValueError, KeyError, TypeError, IndexError, AttributeError, OSError, subprocess.SubprocessError):
        raise SystemExit('gateway endpoint: denied; repeat approved discovery after operator review') from None


if __name__ == '__main__':
    main()
