"""Opt-in black-box contract for Ubuntu Noble squid-openssl.

Run only in a disposable --network none container with public, extracted package
artifacts mounted read-only. This is diagnostic test code, never a deployment
policy or a custom TLS intermediary. A stock Noble build is expected to FAIL the
mandatory ECH-rejection contract; do not convert that failure into a pass.

Default pytest runs isolation guards and skips the live package contract. It requires both
POLYMIND_B03_NOBLE_ROOT and POLYMIND_B03_FIXTURE=network-none. No package download,
Docker daemon access, image pull, host firewall operation, or provider call is
performed by this module.
"""
import hashlib
import json
import os
from pathlib import Path
import queue
import select
import socket
import ssl
import subprocess
import tempfile
import threading
import textwrap
import time
import unittest
from unittest import mock
from types import SimpleNamespace

ROOT = Path(os.environ.get('POLYMIND_B03_NOBLE_ROOT', '/noble'))
LIB = ROOT / 'usr/lib/x86_64-linux-gnu'
LOADER = LIB / 'ld-linux-x86-64.so.2'
SQUID = [str(LOADER), '--library-path', str(LIB), str(ROOT / 'usr/sbin/squid')]
WORK = None


def hello(name, ech=False):
    ctx = ssl.create_default_context()
    incoming, outgoing = ssl.MemoryBIO(), ssl.MemoryBIO()
    c = ctx.wrap_bio(incoming, outgoing, server_side=False, server_hostname=name)
    try:
        c.do_handshake()
    except ssl.SSLWantReadError:
        pass
    data = outgoing.read()
    assert data[0] == 22 and len(data) == 5 + int.from_bytes(data[3:5], 'big')
    if not ech:
        return data
    body = bytearray(data[9:])
    pos = 34
    pos += 1 + body[pos]
    pos += 2 + int.from_bytes(body[pos:pos+2], 'big')
    pos += 1 + body[pos]
    old = int.from_bytes(body[pos:pos+2], 'big')
    assert pos+2+old == len(body)
    # Syntactically framed opaque ECH outer extension; no HPKE session claimed.
    opaque = b'\x00\x00\x01\x00\x01\x01' + b'\x00\x20' + bytes(32) + b'\x00\x20' + bytes(32)
    ext = b'\xfe\x0d' + len(opaque).to_bytes(2, 'big') + opaque
    body[pos:pos+2] = (old+len(ext)).to_bytes(2, 'big')
    body.extend(ext)
    handshake = b'\x01' + len(body).to_bytes(3, 'big') + body
    return data[:3] + len(handshake).to_bytes(2, 'big') + handshake

def config(hardened=False, transparent=False):
    helper = f'external_acl_type actual_sni ttl=0 negative_ttl=0 cache=0 %ssl::>sni %>la %>lp %>a /usr/bin/python3 -B -u {WORK}/helper.py {"bound" if transparent else "sni"}\nacl real_sni external actual_sni' if hardened else ''
    return f'''visible_hostname b03-fixture
{'https_port 127.0.0.1:3130 intercept' if transparent else 'http_port 127.0.0.1:3128'} ssl-bump cert={WORK}/cert.pem key={WORK}/key.pem generate-host-certificates=off
{'http_port 127.0.0.1:3129 name=unused' if transparent else ''}
acl unused myportname unused
acl step1 at_step SslBump1
acl step2 at_step SslBump2
acl approved ssl::server_name --client-requested approved.b03.test
{helper}
ssl_bump peek step1
ssl_bump splice step2 approved {'real_sni' if hardened else ''}
ssl_bump terminate all
http_access deny unused
http_access allow all
host_verify_strict on
on_unsupported_protocol respond all
cache deny all
access_log none
cache_store_log none
shutdown_lifetime 0 seconds
cache_log {WORK}/cache.log
pid_filename none
coredump_dir /tmp
cache_effective_user proxy
cache_effective_group proxy
mime_table /noble/usr/share/squid/mime.conf
err_page_stylesheet /noble/etc/squid/errorpage.css
hosts_file {WORK}/hosts
dns_nameservers 127.0.0.1
error_directory /noble/usr/share/squid-langpack/en
'''

def exchange(sni, ech=False, connect='approved.b03.test', transparent=False,
             destination='127.0.0.2', source='127.0.0.10'):
    result = queue.Queue()
    ready = threading.Event()

    def origin():
        servers = []
        try:
            # Detect forwarding to either the original or DNS-selected address.
            for address in {'127.0.0.2', destination}:
                server = socket.socket()
                servers.append(server)
                server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                server.bind((address, 443))
                server.listen()
            ready.set()
            available, _, _ = select.select(servers, [], [], 2)
            if available:
                conn, _ = available[0].accept()
                with conn:
                    conn.settimeout(1)
                    header = b''
                    while len(header) < 5:
                        chunk = conn.recv(5-len(header))
                        if not chunk:
                            break
                        header += chunk
                    data = bytearray(header)
                    if len(header) == 5:
                        length = int.from_bytes(header[3:5], 'big')
                        while len(data) < length+5:
                            chunk = conn.recv(length+5-len(data))
                            if not chunk:
                                break
                            data.extend(chunk)
                    result.put(bytes(data))
            else:
                result.put(b'')
        except (TimeoutError, OSError) as exc:
            result.put(exc)
        finally:
            for server in servers:
                server.close()
    worker = threading.Thread(target=origin, daemon=True)
    worker.start()
    assert ready.wait(2)
    sent = hello(sni, ech)
    response = b''
    try:
        with socket.create_connection((destination, 443) if transparent else ('127.0.0.1', 3128), 2,
                                      source_address=(source,0)) as client:
            client.settimeout(2)
            if not transparent:
                client.sendall(f'CONNECT {connect}:443 HTTP/1.1\r\nHost: {connect}:443\r\n\r\n'.encode())
                while b'\r\n\r\n' not in response:
                    part = client.recv(4096)
                    if not part:
                        break
                    response += part
            if transparent or b' 200 ' in response.split(b'\r\n')[0]:
                client.sendall(sent)
                worker.join(3)
    except (TimeoutError, OSError):
        pass
    worker.join(3)
    received = result.get(timeout=1)
    if isinstance(received, Exception):
        raise received
    return {'sni':sni, 'ech_extension':ech, 'connect':connect, 'transparent':transparent,
            'destination':destination, 'source':source,
            'connect_reply':response.split(b'\r\n')[0].decode(errors='replace'),
            'origin_received_bytes':len(received), 'forwarded_exact_hello':received == sent,
            'hello_sha256':hashlib.sha256(sent).hexdigest()}

def run(conf, port=3128):
    (WORK/'cache.log').unlink(missing_ok=True)
    (WORK/'squid.conf').write_text(conf)
    parsed = subprocess.run(SQUID+['-k','parse','-f',str(WORK/'squid.conf')],capture_output=True,text=True)
    if parsed.returncode:
        print(parsed.stdout+parsed.stderr, flush=True)
        raise RuntimeError('configuration failed to parse')
    log = (WORK/'process.log').open('w')
    p = subprocess.Popen(SQUID+['-N','-d','1','-f',str(WORK/'squid.conf')],stdout=log,stderr=log)
    for _ in range(60):
        if p.poll() is not None:
            print((WORK/'process.log').read_text(), flush=True)
            log.close()
            raise RuntimeError('Squid startup failed')
        try:
            socket.create_connection(('127.0.0.1',port),0.05).close()
            break
        except OSError:
            time.sleep(0.05)
    else:
        stop(p, log)
        raise RuntimeError('Squid readiness timeout')
    return p, log


def stop(process, log):
    try:
        if process.poll() is None:
            process.terminate()
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=5)
    finally:
        log.close()


IPTABLES=[str(LOADER),'--library-path',str(LIB),str(ROOT/'usr/sbin/iptables-nft')]


def require_isolated_fixture():
    if os.environ.get('POLYMIND_B03_FIXTURE') != 'network-none':
        raise RuntimeError('explicit isolated-fixture opt-in required')
    if not Path('/.dockerenv').exists() or set(os.listdir('/sys/class/net')) != {'lo'}:
        raise RuntimeError('refusing to run outside a Docker network-none namespace')
    if os.geteuid() != 0 or not (os.statvfs(ROOT).f_flag & os.ST_RDONLY):
        raise RuntimeError('requires fixture root and a read-only package mount')


def iptables(*args):
    require_isolated_fixture()
    return subprocess.run(
        IPTABLES+list(args), check=True, capture_output=True, text=True, timeout=5,
        env={'PATH':'/usr/sbin:/usr/bin:/sbin:/bin',
             'XTABLES_LIBDIR':str(LIB/'xtables')})


def run_probe():
    global WORK
    require_isolated_fixture()
    if any(line.startswith('-A ') for line in iptables('-t','nat','-S').stdout.splitlines()):
        raise RuntimeError('requires an empty disposable NAT policy')
    observations = []
    WORK = Path(tempfile.mkdtemp(prefix='b03-'))
    WORK.chmod(0o755)
    subprocess.run(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '1',
                    '-subj', '/CN=listener.b03.test', '-keyout', str(WORK/'key.pem'),
                    '-out', str(WORK/'cert.pem')], check=True, stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL)
    (WORK/'key.pem').chmod(0o644)  # synthetic fixture, isolated tmpfs only
    (WORK/'hosts').write_text('127.0.0.2 approved.b03.test\n127.0.0.3 other.b03.test\n')
    helper = textwrap.dedent('''\
        import json,os,sys,urllib.parse
        for line in sys.stdin:
            fields=[urllib.parse.unquote(v) for v in line.split()]
            with open("/tmp/helper-seen.jsonl","a") as log:
                log.write(json.dumps(fields)+"\\n")
            os.chmod("/tmp/helper-seen.jsonl",0o644)
            permitted = fields and fields[0] == "approved.b03.test"
            if sys.argv[-1] == "bound":
                permitted = permitted and fields[1:3] == ["127.0.0.2", "443"] and fields[3] == "127.0.0.10"
            print("OK" if permitted else "ERR",flush=True)
        ''')
    compile(helper, 'fixture-helper', 'exec')
    (WORK/'helper.py').write_text(helper)
    print(subprocess.check_output(SQUID+['-v'], text=True).splitlines()[0], flush=True)
    for hardened, transparent in [(False,False),(True,False),(True,True)]:
        if transparent:
            iptables('-t','nat','-A','OUTPUT','-p','tcp','--dport','443','-m','owner','--uid-owner','13','-j','RETURN')
            iptables('-t','nat','-A','OUTPUT','-p','tcp','--dport','443','-j','REDIRECT','--to-ports','3130')
        process, log = run(config(hardened=hardened,transparent=transparent),3130 if transparent else 3128)
        try:
            for name, ech in [('approved.b03.test',False), ('denied.b03.test',False),
                              (None,False), ('approved.b03.test',True)]:
                row = {'actual_sni_helper': hardened, **exchange(name, ech, transparent=transparent)}
                observations.append(row)
                print(json.dumps(row), flush=True)
            if transparent:
                row = {'actual_sni_helper': hardened, **exchange('approved.b03.test', transparent=True, destination='127.0.0.3')}
                observations.append(row)
                print(json.dumps(row), flush=True)
                row = {'actual_sni_helper': hardened, **exchange('approved.b03.test', transparent=True, source='127.0.0.11')}
                observations.append(row)
                print(json.dumps(row), flush=True)
        finally:
            stop(process, log)
            if transparent:
                iptables('-t','nat','-D','OUTPUT','-p','tcp','--dport','443','-j','REDIRECT','--to-ports','3130')
                iptables('-t','nat','-D','OUTPUT','-p','tcp','--dport','443','-m','owner','--uid-owner','13','-j','RETURN')
    if any(line.startswith('-A ') for line in iptables('-t','nat','-S').stdout.splitlines()):
        raise RuntimeError('fixture rule cleanup incomplete')
    if Path('/tmp/helper-seen.jsonl').exists():
        print('HELPER_FIELDS', Path('/tmp/helper-seen.jsonl').read_text(), flush=True)
    return observations

class FixtureIsolationGuards(unittest.TestCase):
    def test_explicit_opt_in_is_required(self):
        with mock.patch.dict(os.environ, {'POLYMIND_B03_FIXTURE': ''}):
            with self.assertRaisesRegex(RuntimeError, 'opt-in'):
                require_isolated_fixture()

    def test_network_interfaces_prevent_host_execution(self):
        with mock.patch.dict(os.environ, {'POLYMIND_B03_FIXTURE': 'network-none'}):
            with mock.patch.object(Path, 'exists', return_value=True):
                with mock.patch('os.listdir', return_value=['lo', 'eth0']):
                    with self.assertRaisesRegex(RuntimeError, 'network-none namespace'):
                        require_isolated_fixture()

    def test_nonroot_execution_is_rejected(self):
        with mock.patch.dict(os.environ, {'POLYMIND_B03_FIXTURE': 'network-none'}):
            with mock.patch.object(Path, 'exists', return_value=True):
                with mock.patch('os.listdir', return_value=['lo']):
                    with mock.patch('os.geteuid', return_value=10001):
                        with self.assertRaisesRegex(RuntimeError, 'fixture root'):
                            require_isolated_fixture()

    def test_package_mount_must_be_readonly(self):
        with mock.patch.dict(os.environ, {'POLYMIND_B03_FIXTURE': 'network-none'}):
            with mock.patch.object(Path, 'exists', return_value=True):
                with mock.patch('os.listdir', return_value=['lo']):
                    with mock.patch('os.geteuid', return_value=0):
                        with mock.patch('os.statvfs', return_value=SimpleNamespace(f_flag=0)):
                            with self.assertRaisesRegex(RuntimeError, 'read-only package'):
                                require_isolated_fixture()


@unittest.skipUnless(os.environ.get('POLYMIND_B03_NOBLE_ROOT'),
                     'opt-in: requires isolated Noble Squid package fixture')
class NobleSquidSecurityContract(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.observations = run_probe()

    def forwarded(self, name='approved.b03.test', ech=False,
                  destination='127.0.0.2', source='127.0.0.10'):
        matches = [row for row in self.observations
                   if row['transparent'] and row['actual_sni_helper']
                   and row['sni'] == name and row['ech_extension'] == ech
                   and row['destination'] == destination and row['source'] == source]
        self.assertEqual(len(matches), 1)
        if name == 'approved.b03.test' and destination == '127.0.0.2' and source == '127.0.0.10':
            if matches[0]['origin_received_bytes']:
                self.assertTrue(matches[0]['forwarded_exact_hello'])
        return matches[0]['origin_received_bytes'] > 0

    def test_01_approved_sni_reaches_fixture(self):
        self.assertTrue(self.forwarded())

    def test_02_unapproved_sni_is_denied(self):
        self.assertFalse(self.forwarded(name='denied.b03.test'))

    def test_03_missing_sni_is_denied(self):
        self.assertFalse(self.forwarded(name=None))

    def test_04_original_destination_mismatch_is_denied(self):
        self.assertFalse(self.forwarded(destination='127.0.0.3'))

    def test_05_other_workload_cannot_use_provider_name(self):
        self.assertFalse(self.forwarded(source='127.0.0.11'))

    def test_06_unverifiable_ech_must_not_be_forwarded(self):
        self.assertFalse(self.forwarded(ech=True),
                         'BLOCKED: opaque ECH ClientHello was forwarded unchanged')


if __name__ == '__main__':
    unittest.main(verbosity=2)
