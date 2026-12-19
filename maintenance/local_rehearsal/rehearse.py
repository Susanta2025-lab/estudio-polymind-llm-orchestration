"""Operator-only local guest rehearsal. Importing/help never starts anything."""
import argparse
from datetime import datetime, timezone
import errno
import hashlib
import ipaddress
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import socket
import subprocess
import time

KIT = Path(__file__).resolve().parent
IMAGES = {
    'app': 'polymind@sha256:28573c9b7b8e05bab9431811a93b0d070cacc8432f929a0f3952446b1812e0a8',
    'redis': 'redis@sha256:ff02b58f971e7d7d156a1267e283fcbbeee91773b6aa36c49dac28ecfe28eadf',
    'chroma': 'chromadb/chroma@sha256:1e0b73a187a28757c572acba508c46f48c9e8b0acaf5c20e6d95cdedce1acdf6',
}
DOCKER = ['docker', '--host', 'unix:///var/run/docker.sock']
LOCAL_FREE_BYTES = 8 * 1024**3
PROBE_CHECKS = {'probe_start', 'api_liveness', 'api_readiness_observation',
    'authority_file_integrity', 'api_authentication_denial', 'api_to_ui',
    'redis_read_write', 'chroma_read_write', 'empty_execution_ledgers',
    'ui_to_api', 'documents_login_gate', 'chat_login_gate'}
PROBE_REASONS = {'assertion_failed', 'http_status_mismatch', 'connection_or_io_failed', 'probe_exception'}
PROBE_SUMMARIES = {
    'api': dict(api_liveness=True, authority_file_integrity=True, api_readiness='UNRESOLVED',
        ready_http_status=503, identity_limitation='EXPECTED_UNAVAILABLE', worker_outcome='IDLE',
        publication='idle', stopped=False, unsettled=False, audit_full=False,
        unverified_readiness_predicates=['security_authority', 'governance', 'admission',
            'identity_jwks', 'pilot_control', 'actions', 'worker_liveness_and_heartbeat'],
        anonymous_and_malformed_denied=True, api_to_ui=True, redis_read_write=True,
        chroma_read_write=True, inference_call_rows=0, reservations=0, operations=0),
    'ui': dict(ui_to_api=True, native_documents_login_gate=True, native_chat_login_gate=True,
               authenticated_browser='BLOCKED_IDENTITY'),
}


def probe_summary(output, service):
    try:
        data = json.loads(output.strip().splitlines()[-1])
        expected = PROBE_SUMMARIES[service]
        if (not isinstance(data, dict) or any(type(data.get(k)) is not type(v)
                or data.get(k) != v for k, v in expected.items())):
            raise ValueError()
        # Never export additional process-output fields, even on exit 0.
        return dict(expected)
    except (ValueError, KeyError, TypeError, IndexError):
        raise ValueError('Invalid probe summary') from None


class CommandFailure(RuntimeError):
    def __init__(self, category, reason, **details):
        self.diagnostic = dict(command_category=category, reason=reason, **details)
        super().__init__(category + ': ' + reason)


def failure_diagnostic(error, stage):
    if isinstance(error, CommandFailure):
        return dict(error.diagnostic, stage=stage)
    reasons = {'State requires a local Linux filesystem': 'unsupported_state_filesystem',
        'Run as root on the explicitly inventoried guest': 'guest_identity_mismatch',
        'Expected dedicated Hyper-V guest': 'guest_identity_mismatch',
        'Retain authenticated SSH_CONNECTION through sudo': 'ssh_session_missing',
        'At least two guest CPUs required': 'insufficient_processors',
        'Allocate 8 GiB guest RAM before rehearsal': 'insufficient_memory',
        'At least 8 GiB free under /var/lib required for local rehearsal': 'insufficient_free_space',
        'Image platform mismatch': 'image_platform_mismatch',
        'Unexpected service state': 'service_state_mismatch',
        'Unexpected container image reference': 'container_image_mismatch',
        'Non-API service is not healthy': 'service_health_unavailable',
        'Scoped resources remain; inspect before retry': 'scoped_resources_remain',
        'Invalid probe summary': 'probe_output_invalid'}
    reason = ('interrupted' if isinstance(error, KeyboardInterrupt) else
              'timeout' if isinstance(error, subprocess.TimeoutExpired) else
              reasons.get(str(error), 'local_check_failed'))
    return dict(stage=stage, command_category='local_check', reason=reason)


def environment(root):
    return dict(PATH=os.defpath, HOME='/root', LANG='C.UTF-8',
                LOCAL_REHEARSAL_ROOT=str(root), LOCAL_REHEARSAL_KIT=str(KIT))


def compose(root):
    return DOCKER + ['compose', '--env-file', '/dev/null', '-p', root.name,
                     '-f', str(KIT / 'compose.json')]


def require_guest(hostname, *, capacity=True):
    if os.geteuid() != 0 or socket.gethostname() != hostname:
        raise ValueError('Run as root on the explicitly inventoried guest')
    if 'microsoft' not in Path('/sys/class/dmi/id/sys_vendor').read_text().lower():
        raise ValueError('Expected dedicated Hyper-V guest')
    if not os.environ.get('SSH_CONNECTION'):
        raise ValueError('Retain authenticated SSH_CONNECTION through sudo')
    if not capacity:
        return
    if os.cpu_count() < 2:
        raise ValueError('At least two guest CPUs required')
    total = int(Path('/proc/meminfo').read_text().split('MemTotal:')[1].split()[0]) * 1024
    if total < 7 * 1024**3:
        raise ValueError('Allocate 8 GiB guest RAM before rehearsal')
    if shutil.disk_usage('/var/lib').free < LOCAL_FREE_BYTES:
        raise ValueError('At least 8 GiB free under /var/lib required for local rehearsal')
    for binary in ('docker', 'curl', 'findmnt'):
        if not shutil.which(binary):
            raise ValueError('Missing guest prerequisite: ' + binary)


def command(args, root, *, timeout=120, category='local_command'):
    try:
        result = subprocess.run(args, env=environment(root), capture_output=True,
                                text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        raise CommandFailure(category, 'timeout', timeout_seconds=timeout) from None
    except OSError as error:
        reason = {errno.ENOENT: 'missing_executable_or_path', errno.EACCES: 'permission_denied',
                  errno.ENOSPC: 'no_space_left'}.get(error.errno, 'local_command_io_failed')
        raise CommandFailure(category, reason) from None
    if result.returncode:
        details = dict(exit_code=result.returncode)
        reason = 'process_nonzero_exit'
        # Match only known reasons; never copy stderr, argv, environment or bodies.
        for marker, normalized in [('permission denied', 'permission_denied'),
                ('no space left on device', 'no_space_left'),
                ('cannot connect to the docker daemon', 'docker_unavailable'),
                ('no such image', 'image_missing'),
                ('no such file or directory', 'path_missing'),
                ('missing local model artifacts', 'model_artifacts_missing'),
                ('private path permissions unavailable', 'private_path_permissions'),
                ('bind source path does not exist', 'bind_source_missing'),
                ('address already in use', 'port_in_use'), ('unhealthy', 'dependency_unhealthy')]:
            if marker in result.stderr.lower():
                reason = normalized
                break
        for line in result.stderr.splitlines()[-16:]:
            name = line.split(':', 1)[0].strip()
            if name in {'AssertionError', 'ValueError', 'FileNotFoundError', 'PermissionError',
                        'TimeoutError', 'RuntimeError', 'OSError', 'ConnectionError', 'ModuleNotFoundError'}:
                details['exception_type'] = name
        if category == 'https_gateway':
            reason = {6: 'dns_resolution_failed', 7: 'connection_failed', 28: 'timeout',
                      35: 'tls_handshake_failed', 60: 'tls_certificate_verification_failed'}.get(
                          result.returncode, reason)
        if category in {'probe_api', 'probe_ui'}:
            try:
                probe = json.loads(result.stdout.strip().splitlines()[-1])['probe_failure']
                if probe['check'] in PROBE_CHECKS and probe['reason'] in PROBE_REASONS:
                    reason = probe['reason']
                    details['probe_check'] = probe['check']
            except (ValueError, KeyError, TypeError, IndexError):
                pass
        raise CommandFailure(category, reason, **details)
    return result.stdout


def containerd_root(root, info):
    """Resolve the system containerd used by this Docker daemon, without guessing."""
    try:
        pid = int(command(['systemctl', 'show', 'containerd.service', '--property=MainPID', '--value'],
                          root, timeout=10, category='containerd_storage_identity').strip())
        if pid <= 0:
            raise ValueError()
        argv = Path(f'/proc/{pid}/cmdline').read_bytes().decode().strip('\0').split('\0')
        if Path(argv[0]).name != 'containerd':
            raise ValueError()

        def option(*names):
            for i, arg in enumerate(argv[1:], 1):
                if arg in names:
                    return argv[i + 1]
                for name in names:
                    if arg.startswith(name + '='):
                        return arg.split('=', 1)[1]
            return None

        config_path = option('--config', '-c') or '/etc/containerd/config.toml'
        config = command([argv[0], '--config', config_path, 'config', 'dump'], root,
                         timeout=10, category='containerd_storage_configuration')

        def setting(section, key):
            current = ''
            for line in config.splitlines():
                line = line.strip()
                if line.startswith('[') and line.endswith(']'):
                    current = line[1:-1]
                if current == section and re.match(r'^' + key + r'\s*=', line):
                    value = line.split('=', 1)[1].strip()
                    if value.startswith('"'):
                        return json.loads(value)
                    if value.startswith("'") and value.endswith("'"):
                        return value[1:-1]
                    raise ValueError()
            raise ValueError()

        actual_root = option('--root', '-r') or setting('', 'root')
        address = option('--address', '-a') or setting('grpc', 'address')
        docker_address = info['Containerd']['Address'].removeprefix('unix://')
        if (not all(Path(p).is_absolute() for p in (actual_root, address, docker_address))
                or Path(address).resolve() != Path(docker_address).resolve()):
            raise ValueError()
        return Path(actual_root).resolve(strict=True)
    except (ValueError, TypeError, KeyError, IndexError, OSError):
        raise CommandFailure('containerd_storage_identity', 'containerd_storage_unresolved') from None


def check_storage(root):
    """Observe every actual backing filesystem; shared mounts do not add allowances."""
    info = json.loads(command(DOCKER + ['info', '--format', '{{json .}}'], root,
                              category='docker_storage_inventory'))
    if not Path(info['DockerRootDir']).is_absolute():
        raise CommandFailure('storage_preflight', 'docker_storage_unresolved')
    paths = {'state': root, 'docker': Path(info['DockerRootDir'])}
    if ['driver-type', 'io.containerd.snapshotter.v1'] in info.get('DriverStatus', []):
        paths['containerd'] = containerd_root(root, info)
    elif info.get('Driver') != 'overlay2':
        raise CommandFailure('storage_preflight', 'image_store_unresolved')
    observations = []
    for role, value in paths.items():
        path = value.resolve(strict=True)
        mounts = json.loads(command(['findmnt', '--json', '--target', str(path),
            '--output', 'TARGET,FSTYPE'], root, timeout=10,
            category='storage_filesystem_' + role))['filesystems']
        if len(mounts) != 1:
            raise CommandFailure('storage_preflight', 'ambiguous_backing_filesystem', storage_role=role)
        mount = mounts[0]
        free = shutil.disk_usage(path).free
        observation = dict(role=role, path=str(path), mount=mount['target'],
            filesystem=mount['fstype'], device=path.stat().st_dev,
            free_bytes=free, minimum_free_bytes=LOCAL_FREE_BYTES)
        observations.append(observation)
        if free < LOCAL_FREE_BYTES:
            raise CommandFailure('storage_preflight', 'insufficient_free_space',
                storage_role=role, observed_free_bytes=free, minimum_free_bytes=LOCAL_FREE_BYTES)
    return observations


def container_evidence(root):
    ids = command(compose(root) + ['ps', '-aq'], root, timeout=10, category='container_inventory').split()
    if not ids:
        return []
    records = json.loads(command(DOCKER + ['inspect', *ids], root, timeout=10, category='container_inspect'))
    return [dict(service=r['Config']['Labels']['com.docker.compose.service'],
                 image=r['Image'], requested_image=r['Config']['Image'], state=r['State']['Status'],
                 exit_code=r['State']['ExitCode'], oom=r['State']['OOMKilled'],
                 health=r['State'].get('Health', {}).get('Status'),
                 restarts=r['RestartCount'], ports=r['HostConfig']['PortBindings'],
                 published_ports=r['NetworkSettings']['Ports'],
                 networks=sorted(r['NetworkSettings']['Networks'])) for r in records]


def gateway_endpoint(root, image_id):
    """Resolve only this project's isolated gateway; retain whitelisted observations."""
    observed = dict(access='guest_host_direct_container_ipv4', tls_hostname='polymind.test',
                    port=9443, project=root.name, checks={}, validation='IN_PROGRESS')

    def require(condition, check):
        observed['checks'][check] = bool(condition)
        if not condition:
            raise CommandFailure('gateway_endpoint', check)

    try:
        ids = command(compose(root) + ['ps', '-q', 'gateway'], root, timeout=10,
                      category='gateway_container_identity').split()
        require(len(ids) == 1 and re.fullmatch(r'[0-9a-f]{64}', ids[0]), 'container_id_valid')
        observed['container_id'] = ids[0]
        records = json.loads(command(DOCKER + ['inspect', ids[0]], root, timeout=10,
                                     category='gateway_container_inspect'))
        require(len(records) == 1, 'single_container')
        record = records[0]
        labels = record['Config']['Labels']
        require(record['Id'] == ids[0] and labels['com.docker.compose.project'] == root.name
                and labels['com.docker.compose.service'] == 'gateway', 'container_identity_matches')
        require(record['Image'] == image_id and record['Config']['Image'] == IMAGES['app'],
                'pinned_image_matches')
        require(record['State']['Status'] == 'running' and not record['State']['OOMKilled']
                and record['RestartCount'] == 0
                and record['State']['Health']['Status'] == 'healthy', 'container_healthy')
        observed['requested_port_binding'] = any((record['HostConfig']['PortBindings'] or {}).values())
        observed['effective_port_binding'] = any((record['NetworkSettings']['Ports'] or {}).values())
        require(not observed['requested_port_binding'] and not observed['effective_port_binding'],
                'no_host_publication')
        name = root.name + '_frontend'
        endpoints = record['NetworkSettings']['Networks']
        require(set(endpoints) == {name}, 'frontend_only')
        endpoint = endpoints[name]
        require(bool(re.fullmatch(r'[0-9a-f]{64}', endpoint['NetworkID']))
                and bool(re.fullmatch(r'[0-9a-f]{64}', endpoint['EndpointID'])), 'network_ids_valid')
        observed.update(network=name, network_id=endpoint['NetworkID'], endpoint_id=endpoint['EndpointID'])
        networks = json.loads(command(DOCKER + ['network', 'inspect', endpoint['NetworkID']], root,
                                      timeout=10, category='gateway_network_inspect'))
        require(len(networks) == 1, 'single_network')
        network = networks[0]
        require(network['Id'] == endpoint['NetworkID'] and network['Name'] == name
                and network['Labels']['com.docker.compose.project'] == root.name
                and network['Labels']['com.docker.compose.network'] == 'frontend', 'network_identity_matches')
        observed.update(internal=network['Internal'] is True, bridge=network['Driver'] == 'bridge',
                        ipv6_disabled=network['EnableIPv6'] is False)
        require(observed['internal'] and observed['bridge'] and observed['ipv6_disabled']
                and (network.get('Options') or {}).get(
                    'com.docker.network.bridge.gateway_mode_ipv4', 'nat') == 'nat', 'internal_bridge_matches')
        address = ipaddress.IPv4Address(endpoint['IPAddress'])
        require(any(address in ipaddress.IPv4Network(cidr)
                    for cidr in ('10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16')), 'private_ipv4')
        observed['ipv4'] = str(address)
        subnets = [ipaddress.IPv4Network(config['Subnet']) for config in network['IPAM']['Config']]
        require(len(subnets) == 1, 'single_ipv4_subnet')
        subnet = subnets[0]
        observed['subnet'] = str(subnet)
        require(address in subnet and address not in (subnet.network_address, subnet.broadcast_address)
                and endpoint['IPPrefixLen'] == subnet.prefixlen
                and str(address) != network['IPAM']['Config'][0].get('Gateway'), 'address_in_subnet')
        member = network['Containers'][ids[0]]
        require(member['EndpointID'] == endpoint['EndpointID']
                and member['IPv4Address'] == f'{address}/{subnet.prefixlen}', 'endpoint_membership_matches')
        observed['validation'] = 'VERIFIED'
        return observed
    except (ValueError, TypeError, KeyError, IndexError, AttributeError):
        observed.update(validation='FAILED', reason='inspection_invalid')
        raise CommandFailure('gateway_endpoint', 'inspection_invalid') from None
    except CommandFailure as error:
        observed.update(validation='FAILED', reason=error.diagnostic['reason'])
        raise
    finally:
        (root / 'evidence/gateway.json').write_text(json.dumps(observed, indent=2) + '\n')


def cleanup(root):
    # Never remove images, bind state, unrelated resources or VM networking.
    command(compose(root) + ['down', '--remove-orphans', '--timeout', '90'], root, timeout=240,
            category='scoped_cleanup')
    remaining = command(DOCKER + ['ps', '-aq', '--filter',
                        'label=com.docker.compose.project=' + root.name], root, timeout=10,
                        category='cleanup_container_absence').split()
    networks = command(DOCKER + ['network', 'ls', '-q', '--filter',
                       'label=com.docker.compose.project=' + root.name], root, timeout=10,
                       category='cleanup_network_absence').split()
    if remaining or networks:
        raise ValueError('Scoped resources remain; inspect before retry')


def run(hostname, hold, *, parent=Path('/var/lib')):
    require_guest(hostname)
    os.umask(0o077)
    root = parent / ('polymind-rehearsal-' + secrets.token_hex(6))
    root.mkdir(mode=0o711)
    evidence = root / 'evidence'
    evidence.mkdir(mode=0o700)
    print('REHEARSAL_ROOT=' + str(root), flush=True)
    started = time.monotonic()
    stage = 'preflight'
    result = dict(started_utc=datetime.now(timezone.utc).isoformat(), outcome='IN_PROGRESS',
                  authenticated_browser='BLOCKED_IDENTITY', api_readiness='NOT_CHECKED',
                  identity_limitation='EXPECTED_UNAVAILABLE', overall_readiness='UNRESOLVED')
    summaries = {}
    (evidence / 'probes.json').write_text('{}\n')
    (evidence / 'kit.json').write_text(json.dumps({p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in KIT.iterdir() if p.is_file()}, indent=2) + '\n')
    # Allow scoped cleanup even if a later SIGKILL prevents the final receipt.
    (evidence / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
    touched = False
    try:
        fs = command(['findmnt', '-n', '-o', 'FSTYPE', '-T', str(root)], root,
                     category='state_filesystem').strip()
        if fs not in {'ext4', 'xfs', 'btrfs'}:
            raise ValueError('State requires a local Linux filesystem')
        inventory = []
        for name, image in IMAGES.items():
            record = json.loads(command(DOCKER + ['image', 'inspect', image], root,
                                        category='image_inventory_' + name))[0]
            if record['Os'] != 'linux' or record['Architecture'] != 'amd64':
                raise ValueError('Image platform mismatch')
            inventory.append(dict(name=name, reference=image, id=record['Id'], size=record['Size']))
        (evidence / 'images.json').write_text(json.dumps(inventory, indent=2) + '\n')
        (evidence / 'storage.json').write_text(json.dumps(check_storage(root), indent=2) + '\n')
        for name, uid in [('operator', 10001), ('redis', 999), ('chroma', 10001), ('secrets', 10001)]:
            path = root / name
            path.mkdir(mode=0o700)
            os.chown(path, uid, uid)
        authority = root / 'secrets/execution-authority'
        authority.mkdir(mode=0o700)
        os.chown(authority, 10001, 10001)
        credential = root / 'secrets/provider'
        credential.write_text(secrets.token_urlsafe(32))
        os.chown(credential, 10001, 10001)
        command(compose(root) + ['config', '--quiet'], root, category='compose_configuration')
        stage = 'dependencies'
        touched = True
        command(compose(root) + ['up', '-d', '--no-build', '--pull', 'never', '--wait',
                    '--wait-timeout', '180', 'redis', 'chroma'], root, timeout=210,
                    category='dependency_start')
        stage = 'initialize_synthetic_state'
        command(compose(root) + ['run', '--rm', '--no-deps', '--pull', 'never',
            '--volume', str(root / 'secrets') + ':/seed', '--entrypoint', 'python',
            'api', '/kit/seed.py'], root, timeout=180, category='synthetic_state_initialization')
        stage = 'diagnostic_start'
        # Expected 503 does not identify which readiness predicates failed.
        # Diagnostic starts leave healthchecks unchanged and do not claim readiness.
        for service in ('api', 'ui', 'gateway'):
            command(compose(root) + ['up', '-d', '--no-build', '--pull', 'never',
                                    '--no-deps', service], root, category='service_start_' + service)
        stage = 'verification'
        deadline = time.monotonic() + 180
        while True:
            try:
                for service in ('api', 'ui'):
                    if service in summaries:
                        continue
                    output = command(compose(root) + ['exec', '-T', service,
                                'python', '/kit/probe.py', service], root, timeout=50,
                                category='probe_' + service)
                    summaries[service] = probe_summary(output, service)
                    (evidence / 'probes.json').write_text(json.dumps(summaries, indent=2) + '\n')
                    if service == 'api':
                        result['api_readiness'] = 'UNRESOLVED'
                records = container_evidence(root)
                if len(records) != 5 or any(r['state'] != 'running' or r['oom'] or r['restarts'] for r in records):
                    raise ValueError('Unexpected service state')
                for record in records:
                    service = record['service']
                    if record['requested_image'] != IMAGES[service if service in ('redis', 'chroma') else 'app']:
                        raise ValueError('Unexpected container image reference')
                if any(r['health'] != 'healthy' for r in records if r['service'] != 'api'):
                    raise ValueError('Non-API service is not healthy')
                break
            except (RuntimeError, ValueError) as error:
                result['verification_failures'] = (result.get('verification_failures', []) +
                    [failure_diagnostic(error, stage)])[-16:]
                (evidence / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
                # Preserve the original immediate failure on process timeouts or
                # launch errors; normalizing them must not introduce retries.
                if isinstance(error, CommandFailure) and 'exit_code' not in error.diagnostic:
                    raise
                if time.monotonic() >= deadline:
                    raise
                time.sleep(3)
        stage = 'gateway_verification'
        endpoint = gateway_endpoint(root, inventory[0]['id'])
        curl = ['curl', '--silent', '--show-error', '--noproxy', '*', '--max-time', '8',
                '--cacert', str(root / 'secrets/tls.crt'), '--resolve',
                'polymind.test:9443:' + endpoint['ipv4'],
                '--output', '/dev/null', '--write-out', '%{http_code}']
        for check, path, headers, expected in [
                ('hostname_verified_tls', '/_stcore/health', [], '200'),
                ('ui_proxy', '/', [], '200'),
                ('foreign_host_denied', '/', ['-H', 'Host: foreign.invalid'], '403'),
                ('foreign_origin_denied', '/', ['-H', 'Origin: https://foreign.invalid'], '403')]:
            status = command(curl + headers + ['https://polymind.test:9443' + path], root,
                             category='https_gateway').strip()
            if status != expected:
                raise CommandFailure('https_gateway', 'http_status_mismatch', gateway_check=check,
                    expected_status=int(expected),
                    observed_status=int(status) if re.fullmatch(r'[0-9]{3}', status) else 'invalid')
            summaries.setdefault('gateway', {})[check] = True
            (evidence / 'probes.json').write_text(json.dumps(summaries, indent=2) + '\n')
        stage = 'resource_sample'
        ids = command(compose(root) + ['ps', '-q'], root, category='container_inventory').split()
        stats = command(DOCKER + ['stats', '--no-stream', '--format', '{{json .}}', *ids], root,
                        category='resource_sample')
        (evidence / 'stats.jsonl').write_text(stats)
        if hold:
            stage = 'browser_window'
            print('GATEWAY_IPV4=' + endpoint['ipv4'], flush=True)
            print('Diagnostic browser window: ' + str(hold) + ' seconds; then automatic cleanup.', flush=True)
            time.sleep(hold)
        result['outcome'] = 'STARTUP_CONNECTIVITY_VERIFIED_READINESS_UNRESOLVED'
    except BaseException as error:
        result.update(outcome='FAILED', failed_stage=stage, error_type=type(error).__name__,
                      failure=failure_diagnostic(error, stage))
    finally:
        result['cleanup'] = 'NOT_NEEDED'
        if touched:
            try:
                (evidence / 'containers.json').write_text(json.dumps(container_evidence(root), indent=2) + '\n')
            except Exception as error:
                result['container_evidence'] = 'UNAVAILABLE'
                result['container_evidence_failure'] = failure_diagnostic(error, 'evidence_collection')
            try:
                cleanup(root)
                result['cleanup'] = 'VERIFIED'
            except Exception as error:
                result['cleanup'] = 'FAILED_RETAIN_STATE_INSPECT_SCOPED_RESOURCES'
                result['cleanup_failure'] = failure_diagnostic(error, 'cleanup')
        result.update(elapsed_seconds=round(time.monotonic() - started, 2),
                      ended_utc=datetime.now(timezone.utc).isoformat())
        (evidence / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
        payloads = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in evidence.iterdir() if p.is_file()}
        (evidence / 'sha256.json').write_text(json.dumps(payloads, indent=2) + '\n')
        print(json.dumps(result), flush=True)
    return 0 if (result['outcome'] == 'STARTUP_CONNECTIVITY_VERIFIED_READINESS_UNRESOLVED'
                 and result['cleanup'] == 'VERIFIED') else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    execute = sub.add_parser('run')
    execute.add_argument('--guest-hostname', required=True)
    execute.add_argument('--hold-seconds', type=int, choices=range(0, 301), default=0, metavar='0..300')
    remove = sub.add_parser('cleanup')
    remove.add_argument('--guest-hostname', required=True)
    remove.add_argument('--root', required=True, type=Path)
    inspect = sub.add_parser('preflight', help='Read-only guest capacity and backing-filesystem check')
    inspect.add_argument('--guest-hostname', required=True)
    args = parser.parse_args()
    if args.action == 'run':
        return run(args.guest_hostname, args.hold_seconds)
    if args.action == 'preflight':
        try:
            require_guest(args.guest_hostname)
            print(json.dumps(check_storage(Path('/var/lib')), indent=2))
            return 0
        except Exception as error:
            print(json.dumps(dict(failure=failure_diagnostic(error, 'preflight'))))
            return 1
    require_guest(args.guest_hostname, capacity=False)
    if (args.root.parent != Path('/var/lib') or not re.fullmatch(r'polymind-rehearsal-[0-9a-f]{12}', args.root.name)
            or args.root.is_symlink() or not (args.root / 'evidence/result.json').is_file()):
        raise ValueError('Expected this kit’s retained rehearsal root')
    cleanup(args.root)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
