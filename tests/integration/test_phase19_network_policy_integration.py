"""Opt-in, stdlib-only wire tests inside a network-none disposable container.

No Docker socket or host namespace is used. NET_ADMIN configures the fixture;
SYS_ADMIN only creates child network namespaces; NET_BIND_SERVICE binds mock
ports 53/443. Test clients clear capabilities in their calling thread. All
addresses, records and workloads are synthetic. This does not attest production
Docker identity, Azure recovery or installation. Default execution skips wire tests.
"""
import ctypes
import json
import os
import shutil
import socket
import struct
import subprocess
import sys
import threading
import time
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

WIRE = os.environ.get("POLYMIND_NETWORK_FIXTURE") == "network-none"
IP = "/test-tools/ip"
P, IA, IU, OTHER, HOST = ("93.184.216." + str(i) for i in range(10, 15))
DNS_MODE = {}


def shell(*args, data=None):
    result = subprocess.run(args, input=data, text=True, capture_output=True, timeout=8, check=False)
    if result.returncode:
        raise RuntimeError(result.stderr[:2000])
    return result.stdout


def no_caps():
    class Header(ctypes.Structure):
        _fields_ = [("version", ctypes.c_uint32), ("pid", ctypes.c_int)]
    class Bits(ctypes.Structure):
        _fields_ = [("effective", ctypes.c_uint32), ("permitted", ctypes.c_uint32), ("inheritable", ctypes.c_uint32)]
    if ctypes.CDLL(None, use_errno=True).capset(ctypes.byref(Header(0x20080522, 0)), (Bits * 2)()) != 0:
        raise OSError(ctypes.get_errno(), "capability drop")


def encode_name(n):
    return b"".join(bytes([len(v)]) + v.encode("ascii") for v in n.split(".")) + b"\x00"


def dns_reply(query):
    # Harmless synthetic DNS server only; production delegates wire parsing to dig.
    pos, labels = 12, []
    while query[pos]:
        length = query[pos]
        labels.append(query[pos + 1:pos + 1 + length].decode("ascii"))
        pos += length + 1
    kind, _ = struct.unpack("!HH", query[pos + 1:pos + 5])
    question = query[12:pos + 5]
    n = ".".join(labels)
    mapping = {"provider.fixture.test": P, "api.fixture.test": IA, "ui.fixture.test": IU,
               "host.fixture.test": HOST, "udp.fixture.test": HOST}
    if DNS_MODE.get("failure") and n == "api.fixture.test":
        return query[:2] + struct.pack("!HHHHH", 0x8182, 1, 0, 0, 0) + question
    if DNS_MODE.get("overlap"):
        mapping["provider.fixture.test"] = IA
    alias = b""
    if DNS_MODE.get("alias") and n == "provider.fixture.test":
        encoded = encode_name("rotated.fixture.test")
        alias = b"\xc0\x0c" + struct.pack("!HHIH", 5, 1, 20, len(encoded)) + encoded
        n = "rotated.fixture.test"
        mapping[n] = OTHER
    if kind == 1 and n in mapping:
        rr = alias + encode_name(n) + struct.pack("!HHIH", 1, 1, 25, 4) + socket.inet_aton(mapping[n])
        counts = (1 + bool(alias), 0)
    else:
        data = encode_name("ns.fixture.test") + encode_name("owner.fixture.test") + struct.pack("!IIIII", 1, 25, 25, 25, 25)
        rr = alias + encode_name("fixture.test") + struct.pack("!HHIH", 6, 1, 25, len(data)) + data
        counts = (int(bool(alias)), 1)
    return query[:2] + struct.pack("!HHHHH", 0x8180, 1, counts[0], counts[1], 0) + question + rr


def child():
    connections, retained, counts = {}, {}, {"received": 0}

    def serve(port, dns=False, udp=False, ipv6=False, address=None):
        listener = socket.socket(socket.AF_INET6 if ipv6 else socket.AF_INET,
                                 socket.SOCK_DGRAM if udp else socket.SOCK_STREAM)
        listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        if ipv6:
            listener.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 1)
        listener.bind((address or ("::" if ipv6 else "0.0.0.0"), port))
        if udp:
            def receive():
                while True:
                    _, source = listener.recvfrom(1024)
                    counts["received"] += 1
                    listener.sendto(b"ok", source)
            threading.Thread(target=receive, daemon=True).start()
            return
        listener.listen()
        def accepted(conn):
            try:
                if dns:
                    length = conn.recv(2)
                    if len(length) != 2:
                        return
                    size = struct.unpack("!H", length)[0]
                    data = b""
                    while len(data) < size:
                        data += conn.recv(size - len(data))
                    result = dns_reply(data)
                    conn.sendall(struct.pack("!H", len(result)) + result)
                    return
                while True:
                    data = conn.recv(256)
                    if not data:
                        break
                    counts["received"] += 1
                    connections[data.decode("ascii")] = conn
                    conn.sendall(b"ok")
            except OSError:
                pass
            finally:
                conn.close()
        def accept():
            while True:
                conn, _ = listener.accept()
                threading.Thread(target=accepted, args=(conn,), daemon=True).start()
        threading.Thread(target=accept, daemon=True).start()

    print("ready", flush=True)
    for line in sys.stdin:
        request = json.loads(line)
        try:
            action = request["action"]
            if action == "ip":
                result = shell(IP, *request["args"])
            elif action == "serve":
                serve(request["port"], request.get("dns", False), request.get("udp", False),
                      request.get("ipv6", False), request.get("address"))
                result = True
            elif action == "dns_mode":
                DNS_MODE.clear()
                DNS_MODE.update(request["mode"])
                result = True
            elif action == "count":
                result = counts["received"]
            elif action == "push":
                connections[request["token"]].sendall(b"push")
                result = True
            else:
                output = []
                def client(action=action, request=request, output=output):
                    no_caps()
                    conn = None
                    try:
                        if action in {"recv", "exchange"}:
                            conn = retained[request["key"]]
                        else:
                            family = socket.AF_INET6 if ":" in request["address"] else socket.AF_INET
                            conn = socket.socket(family, socket.SOCK_DGRAM if request.get("udp") else socket.SOCK_STREAM)
                            if request.get("source"):
                                conn.setsockopt(socket.SOL_IP, 15, 1)  # IP_FREEBIND; no capabilities needed.
                                conn.bind((request["source"], 0))
                            conn.settimeout(request.get("timeout", 0.6))
                            conn.connect((request["address"], request.get("port", 443)))
                        if action == "recv":
                            output.append(conn.recv(16).decode("ascii"))
                        else:
                            conn.sendall(request.get("token", "probe").encode("ascii"))
                            output.append(conn.recv(16).decode("ascii"))
                        if action == "open":
                            retained[request["key"]] = conn
                        elif action not in {"recv", "exchange"}:
                            conn.close()
                    except OSError as exc:
                        output.append({"errno": exc.errno, "error": type(exc).__name__} if request.get("diagnostic") else False)
                        if conn and action not in {"recv", "exchange"}:
                            conn.close()
                t = threading.Thread(target=client)
                t.start()
                t.join(3)
                result = output[0] if output else False
            print(json.dumps({"result": result}), flush=True)
        except (OSError, ValueError, KeyError, RuntimeError) as exc:
            print(json.dumps({"error": type(exc).__name__}), flush=True)


@unittest.skipUnless(WIRE, "requires explicit disposable network-none fixture")
class WirePolicy(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, "/policy")
        import network_policy
        cls.p = network_policy
        helper = Path('/usr/local/lib/polymind/network_containment.py')
        shutil.copyfile('/policy/network_containment.py', helper)
        helper.chmod(0o644)
        gate = Path('/etc/systemd/system/docker.service.d/polymind-containment.conf')
        gate.parent.mkdir(parents=True, exist_ok=True)
        gate.write_text('synthetic admission identity\n')
        gate.chmod(0o644)
        app_gate = Path('/etc/systemd/system/polymind.service.d/polymind-containment.conf')
        app_gate.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(gate, app_gate)
        app_gate.chmod(0o644)
        import importlib.util
        spec = importlib.util.spec_from_file_location('fixture_containment', helper)
        cls.c = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.c)
        # PID1/cgroup results are synthetic in this isolated wire fixture.
        class EmptyCgroup:
            group = None
            def __init__(self,*args):pass
            def __enter__(self):return self
            def revalidate(self):pass
            def __exit__(self,*args):pass
        cls.c.CgroupProof = EmptyCgroup
        manifest = Path('/var/lib/polymind-network-rollback/fixture-manifest.json')
        manifest.write_text(json.dumps({"version": 'phase19-rollback/2', "containment_id": 'a'*32,
            "containment_sha256": cls.c.digest(helper.read_bytes()), "docker_gate_sha256": cls.c.digest(gate.read_bytes()),
            "application_gate_sha256": cls.c.digest(app_gate.read_bytes())}))
        manifest.chmod(0o600)
        cls.containment_manifest = manifest
        cls.c.prepare(manifest)
        # Refuse attached networks before any mutation; never use a host namespace.
        assert Path("/.dockerenv").exists()
        initial = json.loads(shell(IP, "-j", "link"))
        assert [x["ifname"] for x in initial] == ["lo"]
        assert not shell(IP, "route", "show", "default").strip()
        cls.children = {}
        cls.updater = None
        try:
            for role in ("api", "ui", "gateway", "redis", "chroma", "remote"):
                process = subprocess.Popen(["/test-tools/unshare", "--net", sys.executable, __file__, "child"],
                                           stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
                assert process.stdout.readline().strip() == "ready"
                cls.children[role] = process
                cls.rpc(role, action="ip", args=["link", "set", "lo", "up"])
            shell(IP, "link", "set", "lo", "up")
            for i, key in enumerate(("api", "ui", "backend", "frontend"), 1):
                bridge = cls.p.BRIDGES[key]
                shell(IP, "link", "add", bridge, "type", "bridge")
                shell(IP, "addr", "add", f"10.250.{i}.1/24", "dev", bridge)
                shell(IP, "link", "set", bridge, "up")
            attachments = {"api": [("api", 1, 2), ("backend", 3, 2)],
                           "ui": [("ui", 2, 3), ("backend", 3, 3), ("frontend", 4, 3)],
                           "gateway": [("frontend", 4, 4)], "redis": [("backend", 3, 4)],
                           "chroma": [("backend", 3, 5)]}
            for role, ports in attachments.items():
                for j, (key, subnet, host) in enumerate(ports):
                    parent, peer = role[:3] + str(j), role[:3] + "p" + str(j)
                    shell(IP, "link", "add", parent, "type", "veth", "peer", "name", peer)
                    shell(IP, "link", "set", peer, "netns", str(cls.children[role].pid))
                    shell(IP, "link", "set", parent, "master", cls.p.BRIDGES[key])
                    shell(IP, "link", "set", parent, "up")
                    cls.rpc(role, action="ip", args=["link", "set", peer, "name", "eth" + str(j)])
                    dev = "eth" + str(j)
                    mac = f"02:00:00:00:{subnet:02x}:{host:02x}"
                    cls.rpc(role, action="ip", args=["link", "set", dev, "address", mac])
                    cls.rpc(role, action="ip", args=["addr", "add", f"10.250.{subnet}.{host}/24", "dev", dev])
                    cls.rpc(role, action="ip", args=["link", "set", dev, "up"])
                gateway = ports[0][1]
                cls.rpc(role, action="ip", args=["route", "add", "default", "via", f"10.250.{gateway}.1"])
                cls.rpc(role, action="serve", port=443)
            cls.rpc("gateway", action="serve", port=9443)
            shell(IP, "link", "add", "wan0", "type", "veth", "peer", "name", "rem0")
            shell(IP, "link", "set", "rem0", "netns", str(cls.children["remote"].pid))
            shell(IP, "addr", "add", "10.250.9.1/24", "dev", "wan0")
            shell(IP, "link", "set", "wan0", "up")
            cls.rpc("remote", action="ip", args=["addr", "add", "10.250.9.2/24", "dev", "rem0"])
            cls.rpc("remote", action="ip", args=["link", "set", "rem0", "up"])
            cls.rpc("remote", action="ip", args=["route", "add", "10.250.0.0/16", "via", "10.250.9.1"])
            for address in (P, IA, IU, OTHER, HOST, cls.p.DNS, "169.254.169.254"):
                cls.rpc("remote", action="ip", args=["addr", "add", address + "/32", "dev", "lo"])
                shell(IP, "route", "add", address + "/32", "via", "10.250.9.2")
            cls.rpc("remote", action="serve", port=443)
            cls.rpc("remote", action="serve", port=53, dns=True)
            cls.rpc("remote", action="serve", port=853)
            cls.rpc("remote", action="serve", port=80)
            cls.rpc("remote", action="serve", port=443, udp=True, address=IA)
            cls.rpc("remote", action="serve", port=53, udp=True, address=cls.p.DNS)
            cls.rpc("remote", action="serve", port=53, udp=True, address=OTHER)
            shell(IP, "-6", "addr", "add", "2001:db8:1::1/64", "dev", "pm19-api", "nodad")
            shell(IP, "-6", "addr", "add", "2001:db8:9::1/64", "dev", "wan0", "nodad")
            cls.rpc("api", action="ip", args=["-6", "addr", "add", "2001:db8:1::2/64", "dev", "eth0", "nodad"])
            cls.rpc("api", action="ip", args=["-6", "route", "add", "default", "via", "2001:db8:1::1"])
            cls.rpc("remote", action="ip", args=["-6", "addr", "add", "2001:db8:9::2/64", "dev", "rem0", "nodad"])
            cls.rpc("remote", action="ip", args=["-6", "addr", "add", "2001:db8:100::10/128", "dev", "lo", "nodad"])
            cls.rpc("remote", action="ip", args=["-6", "route", "add", "2001:db8:1::/64", "via", "2001:db8:9::1"])
            shell(IP, "-6", "route", "add", "2001:db8:100::10/128", "via", "2001:db8:9::2")
            # Fixture-only static neighbours remove unrelated NDP setup timing.
            wan_mac = json.loads(shell(IP, "-j", "link", "show", "dev", "wan0"))[0]["address"]
            remote_mac = json.loads(cls.rpc("remote", action="ip", args=["-j", "link", "show", "dev", "rem0"]))[0]["address"]
            shell(IP, "-6", "neigh", "replace", "2001:db8:9::2", "lladdr", remote_mac, "dev", "wan0", "nud", "permanent")
            cls.rpc("remote", action="ip", args=["-6", "neigh", "replace", "2001:db8:9::1", "lladdr", wan_mac, "dev", "rem0", "nud", "permanent"])
            cls.rpc("remote", action="serve", port=443, ipv6=True)
            assert cls.rpc("remote", action="probe", address="2001:db8:100::10", timeout=2) == "ok"
            result = cls.rpc("api", action="probe", address="2001:db8:100::10", timeout=2, diagnostic=True)
            assert result == "ok", (result, shell(IP, "-6", "neigh"),
                                     Path("/proc/sys/net/ipv6/conf/pm19-api/forwarding").read_text())
            assert cls.rpc("api", action="probe", address="169.254.169.254", port=80) == "ok"
            cls.host_listener = socket.socket()
            cls.host_listener.bind(("10.250.1.1", 443))
            cls.host_listener.listen()
            def host_service():
                while True:
                    conn, _ = cls.host_listener.accept()
                    with conn:
                        conn.recv(64)
                        conn.sendall(b"ok")
            threading.Thread(target=host_service, daemon=True).start()
            assert cls.rpc("api", action="probe", address="10.250.1.1") == "ok"
            # A synthetic vendor NAT table and permissive iptables chain must survive.
            shell("/test-tools/iptables-nft", "-N", "DOCKER-USER")
            shell("/test-tools/iptables-nft", "-A", "FORWARD", "-j", "DOCKER-USER")
            shell("/test-tools/iptables-nft", "-A", "DOCKER-USER", "-j", "ACCEPT")
            shell("/usr/sbin/nft", "-f", "-", data='table ip fixture_nat {\n chain post {\n type nat hook postrouting priority srcnat;\n oifname "wan0" masquerade\n }\n}\n')
            cls.doc = {"operator_peer": "100.100.100.1", "platform_interface": "wan0",
                       "window": {"from": "2000-01-01T00:00:00Z", "until": "2099-01-01T00:00:00Z"}}
            cls.p.bootstrap(cls.doc)
            cls.p.bootstrap(cls.doc)
            cls.bound = {"api_binding": "02:00:00:00:01:02 . 10.250.1.2", "api_return": "10.250.1.2",
                         "ui_binding": "02:00:00:00:02:03 . 10.250.2.3", "ui_return": "10.250.2.3",
                         "gateway": "10.250.4.4"}
        except BaseException:
            cls.tearDownClass()
            raise

    @classmethod
    def rpc(cls, role, **request):
        proc = cls.children[role]
        proc.stdin.write(json.dumps(request) + "\n")
        proc.stdin.flush()
        answer = json.loads(proc.stdout.readline())
        if "error" in answer:
            raise AssertionError(answer)
        return answer["result"]

    @classmethod
    def tearDownClass(cls):
        if cls.updater and cls.updater.poll() is None:
            cls.updater.kill()
            cls.updater.wait(timeout=5)
        for proc in cls.children.values():
            proc.terminate()
            proc.wait(timeout=5)
            proc.stdin.close()
            proc.stdout.close()
        if hasattr(cls, "host_listener"):
            cls.host_listener.close()

    def setUp(self):
        if self.c.guard_exists():
            shell('/usr/sbin/nft', 'delete', 'table', 'inet', self.c.TABLE)
        if self.c.DIRECTORY.exists():
            shutil.rmtree(self.c.DIRECTORY)
        self.c.prepare(self.containment_manifest)
        self.install()

    def install(self, provider=False, ttl=30, bound=None):
        entries = {"api_identity": [(IA, ttl)], "ui_identity": [(IU, ttl)], "host_https": [(HOST, ttl)]}
        if provider:
            entries["provider"] = [(P, ttl)]
        for key, value in (self.bound if bound is None else bound).items():
            entries[key] = [(value, ttl)]
        self.p.nft(self.p.replace_sets(entries))

    def probe(self, role, address, expected, **kwargs):
        self.assertEqual(self.rpc(role, action="probe", address=address, **kwargs), "ok" if expected else False)

    def test_01_positive_controls_and_disabled_provider(self):
        self.probe("api", IA, True)
        self.probe("ui", IU, True)
        self.probe("api", P, False)
        self.probe("ui", P, False)
        self.probe("ui", IA, False)
        self.probe("api", IU, False)
        self.install(provider=True)
        self.probe("api", P, True)
        self.probe("ui", P, False)
        self.probe("api", OTHER, False)

    def test_02_internal_only_and_host_protection(self):
        for role in ("gateway", "redis", "chroma"):
            self.probe(role, P, False)
        self.probe("ui", "10.250.3.2", True)
        self.probe("gateway", "10.250.4.3", True)
        self.probe("api", "10.250.1.1", False)
        self.probe("api", "169.254.169.254", False, port=80)
        self.probe("api", IA, False, port=853)
        self.probe("remote", IA, True, port=853)
        self.probe("remote", IA, True, udp=True)
        self.probe("api", IA, False, udp=True)
        self.probe("api", self.p.DNS, True, port=53, udp=True)
        self.probe("remote", OTHER, True, port=53, udp=True)
        self.probe("api", OTHER, False, port=53, udp=True)
        self.probe("api", "2001:db8:100::10", False)
        with socket.create_connection(("10.250.4.4", 9443), 0.6) as conn:
            conn.sendall(b"gateway")
            self.assertEqual(conn.recv(16), b"ok")

    def test_03_wrong_attribution_and_readdressing(self):
        self.install(provider=True)
        self.probe("ui", P, False, source="10.250.1.2")
        self.p.nft(self.p.replace_sets({}))
        self.probe("api", IA, False)
        self.install(bound={**self.bound, "api_binding": "02:00:00:00:01:99 . 10.250.1.2"})
        self.probe("api", IA, False)
        self.install()
        self.rpc("api", action="ip", args=["route", "add", IA + "/32", "via", "10.250.3.1", "dev", "eth1"])
        self.probe("api", IA, False)
        self.rpc("api", action="ip", args=["route", "del", IA + "/32"])
        self.rpc("api", action="ip", args=["addr", "del", "10.250.1.2/24", "dev", "eth0"])
        self.rpc("api", action="ip", args=["addr", "add", "10.250.1.20/24", "dev", "eth0"])
        self.rpc("api", action="ip", args=["route", "replace", "default", "via", "10.250.1.1"])
        self.probe("api", IA, False)
        self.install(bound={**self.bound, "api_binding": "02:00:00:00:01:02 . 10.250.1.20", "api_return": "10.250.1.20"})
        self.probe("api", IA, True)
        self.rpc("api", action="ip", args=["addr", "del", "10.250.1.20/24", "dev", "eth0"])
        self.rpc("api", action="ip", args=["addr", "add", "10.250.1.2/24", "dev", "eth0"])
        self.rpc("api", action="ip", args=["route", "replace", "default", "via", "10.250.1.1"])

    def test_04_expiry_revokes_both_directions_of_established_flow(self):
        self.install(provider=True, ttl=2)
        self.assertEqual(self.rpc("api", action="open", address=P, key="live", token="live"), "ok")
        before = self.rpc("remote", action="count")
        time.sleep(2.2)
        self.rpc("remote", action="push", token="live")
        self.assertFalse(self.rpc("api", action="recv", key="live"))
        self.assertFalse(self.rpc("api", action="exchange", key="live", token="expired"))
        self.assertEqual(self.rpc("remote", action="count"), before)
        self.probe("api", IA, False)

    def test_05_dns_and_kernel_update_failure(self):
        values, deadline, chains = self.p.resolve("provider.fixture.test", [])
        self.assertEqual(values, {P})
        self.assertGreater(deadline, time.monotonic())
        self.assertEqual(len(chains), 2)
        self.p.nft(self.p.replace_sets({}))
        with self.assertRaises(self.p.PolicyError):
            self.p.nft("add element inet polymind19 missing_set { 93.184.216.10 }\n")
        self.probe("api", IA, False)
        self.install()
        self.probe("api", IA, True)

    def test_06_vendor_preservation_and_scoped_rollback(self):
        self.p.bootstrap(self.doc)
        self.probe("api", IA, False)
        listing = shell("/usr/sbin/nft", "list", "tables")
        self.assertIn("table ip filter", listing)
        self.assertIn("table ip fixture_nat", listing)
        self.assertIn("-A DOCKER-USER -j ACCEPT", shell("/test-tools/iptables-nft", "-S", "DOCKER-USER"))
        # A rollback removes the owned guard only after fixture workloads stop.
        for role in ("api", "ui", "gateway", "redis", "chroma"):
            self.rpc(role, action="ip", args=["link", "set", "eth0", "down"])
        shell("/usr/sbin/nft", "delete", "table", "inet", "polymind19")
        listing = shell("/usr/sbin/nft", "list", "tables")
        self.assertNotIn("table inet polymind19", listing)
        self.assertIn("table ip filter", listing)
        self.assertIn("table ip fixture_nat", listing)
        self.p.bootstrap(self.doc)
        for role in ("api", "ui", "gateway", "redis", "chroma"):
            self.rpc(role, action="ip", args=["link", "set", "eth0", "up"])
            subnet = {"api": 1, "ui": 2, "gateway": 4, "redis": 3, "chroma": 3}[role]
            self.rpc(role, action="ip", args=["route", "replace", "default", "via", f"10.250.{subnet}.1"])
        self.install()
        self.probe("api", IA, True)

    def synthetic_policy(self):
        stamp = datetime.now(timezone.utc)
        def fmt(d):
            return d.strftime("%Y-%m-%dT%H:%M:%SZ")
        return self.p.validate({
            "version": "phase19-network/1", "valid_from": fmt(stamp - timedelta(minutes=1)),
            "valid_until": fmt(stamp + timedelta(hours=1)),
            "window": {"from": fmt(stamp - timedelta(seconds=1)), "until": fmt(stamp + timedelta(minutes=2)),
                       "provider_enabled": True, "independent_execution_reference": "synthetic-offline-fixture"},
            "names": {"provider": ["provider.fixture.test"], "api_identity": ["api.fixture.test"],
                      "ui_identity": ["ui.fixture.test"], "host_https": ["host.fixture.test"], "host_udp": ["udp.fixture.test"]},
            "images": {s: "sha256:" + "1" * 64 for s in self.p.SERVICES},
            "operator_peer": "100.100.100.1", "platform_interface": "wan0", "denied_networks": ["10.0.0.0/8"]})

    def test_07_live_dns_rotation_overlap_and_failure(self):
        doc = self.synthetic_policy()
        try:
            self.rpc("remote", action="dns_mode", mode={"alias": True})
            addresses, deadline, chains = self.p.resolve("provider.fixture.test", [])
            self.assertEqual(addresses, {OTHER})
            self.assertLessEqual(deadline - time.monotonic(), 20)
            self.assertIn("rotated.fixture.test", chains[0])
            self.p.nft(self.p.replace_sets(self.p.snapshot(doc, self.bound)))
            self.probe("api", OTHER, True)
            self.probe("api", P, False)
            for mode in ({"overlap": True}, {"failure": True}):
                self.rpc("remote", action="dns_mode", mode=mode)
                self.p.nft(self.p.replace_sets(self.p.snapshot(doc, self.bound)))
                self.probe("api", IA, False)
                self.probe("ui", IU, False)
                self.probe("api", P, False)
        finally:
            self.rpc("remote", action="dns_mode", mode={})

    def test_08_updater_death_and_policy_window_expiry(self):
        doc = self.synthetic_policy()
        target = Path("/run/fixture/policy.json")
        target.write_text(json.dumps(doc))
        target.chmod(0o600)
        env = dict(os.environ, POLYMIND_FIXTURE_BINDINGS=json.dumps(self.bound))
        type(self).updater = subprocess.Popen([sys.executable, __file__, "updater"], stdout=subprocess.PIPE,
                                              text=True, env=env)
        self.assertEqual(self.updater.stdout.readline().strip(), "network-policy: update completed")
        self.assertEqual(self.p.PROVENANCE.parent.name, "polymind-network")
        provenance = Path("/run/fixture/provenance.json")
        self.assertEqual(provenance.stat().st_mode & 0o777, 0o600)
        self.assertEqual(provenance.stat().st_uid, 0)
        self.assertEqual(len(json.loads(provenance.read_text())["profiles"]), 5)
        self.probe("api", IA, True)
        self.updater.kill()
        self.updater.wait(timeout=5)
        self.updater.stdout.close()
        time.sleep(15.2)  # DNS TTL25 minus the 10-second transaction safety margin.
        self.probe("api", IA, False)
        doc["window"]["until"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        self.p.nft(self.p.replace_sets(self.p.snapshot(doc, self.bound)))
        self.probe("api", P, False)

    def test_09_delayed_update_cannot_renew_expired_authorization(self):
        entries = self.p.Snapshot()
        entries.update({"provider": [(P, 30)], "api_identity": [(IA, 30)]})
        entries.update({k: [(v, 30)] for k, v in self.bound.items()})
        entries.deadlines.update(provider=time.time() - 1, api_identity=time.time() + 2)
        self.p.nft(self.p.replace_sets(entries))
        self.probe("api", IA, True)
        self.probe("api", P, False)
        time.sleep(2.2)
        self.probe("api", IA, False)
        listing = shell("/usr/sbin/nft", "list", "set", "inet", "polymind19", "api_identity")
        self.assertIn(IA, listing)  # Relative timeout is still live; absolute guard denies.

    def stale_script(self):
        entries = {'api_identity': [(IA, 45)], 'ui_identity': [(IU, 45)]}
        entries.update({key: [(value, 45)] for key, value in self.bound.items()})
        return self.p.replace_sets(entries)

    def engage(self):
        self.assertEqual(self.c.reconcile(engage=True), 'active')
        self.assertTrue(self.c.guard_exists())

    def test_10_prepared_stale_commit_with_original_race_control(self):
        script = self.stale_script()  # Capture before withdrawal/rollback.
        self.p.nft(self.p.replace_sets({}))
        self.probe('api', IA, False)
        self.p.nft(script)
        self.probe('api', IA, True)  # Original race is genuinely operational.
        ready, release, finished = threading.Event(), threading.Event(), threading.Event()
        errors = []
        def late_commit():
            ready.set()
            if not release.wait(5):
                errors.append('release timeout')
                return
            try:
                self.p.nft(script)
            except (OSError, ValueError, subprocess.SubprocessError) as exc:
                errors.append(exc)
            finally:
                finished.set()
        thread = threading.Thread(target=late_commit)
        thread.start()
        self.assertTrue(ready.wait(5))
        try:
            self.engage()
        finally:
            release.set()
        self.assertTrue(finished.wait(5))
        thread.join(5)
        self.assertEqual(errors, [])
        self.probe('api', IA, False)
        self.probe('ui', IU, False)
        self.probe('api', self.p.DNS, False, port=53, udp=True)
        self.probe('api', P, False)

    def test_11_repeated_updates_while_slow_workload_remains_live(self):
        self.probe('api', IA, True)
        self.engage()
        before = self.rpc('remote', action='count')
        # All original workload namespace processes remain running throughout.
        for _ in range(5):
            self.p.nft(self.stale_script())
            self.probe('api', IA, False, timeout=0.1)
            self.assertIsNone(self.children['api'].poll())
        self.assertEqual(self.rpc('remote', action='count'), before)

    def test_12_established_both_directions_and_new_connections_denied(self):
        self.assertEqual(self.rpc('api', action='open', address=IA, key='rollback', token='rollback'), 'ok')
        before = self.rpc('remote', action='count')
        self.engage()
        self.p.nft(self.stale_script())
        self.rpc('remote', action='push', token='rollback')
        self.assertFalse(self.rpc('api', action='recv', key='rollback'))
        self.assertFalse(self.rpc('api', action='exchange', key='rollback', token='blocked'))
        self.probe('api', IA, False)
        self.assertEqual(self.rpc('remote', action='count'), before)

    def test_13_bootstrap_and_actual_updater_restart_cannot_remove_guard(self):
        self.engage()
        self.p.bootstrap(self.doc)
        self.p.nft(self.stale_script())
        self.probe('api', IA, False)
        target = Path('/run/fixture/policy.json')
        doc = self.synthetic_policy()
        doc['window'].update(provider_enabled=False, independent_execution_reference=None)
        target.write_text(json.dumps(doc))
        target.chmod(0o600)
        env = dict(os.environ, POLYMIND_FIXTURE_BINDINGS=json.dumps(self.bound))
        proc = subprocess.Popen([sys.executable, __file__, 'updater'], stdout=subprocess.PIPE,
                                text=True, env=env)
        try:
            self.assertEqual(proc.stdout.readline().strip(), 'network-policy: update completed')
            self.assertTrue(self.c.guard_exists())
            self.probe('api', IA, False)
        finally:
            proc.kill()
            proc.wait(timeout=5)
            proc.stdout.close()

    def test_14_late_nft_child_survives_initiating_parent(self):
        # Parent/child communicate over inherited pipes; no scheduling sleeps.
        gate_r, gate_w = os.pipe()
        done_r, done_w = os.pipe()
        script = self.stale_script()
        child_code = "import os,subprocess,sys; os.read(int(sys.argv[1]),1); subprocess.run(['/usr/sbin/nft','-f','-'],input=sys.argv[3],text=True,check=True); os.write(int(sys.argv[2]),b'committed')"
        parent_code = "import os,subprocess,sys,signal; subprocess.Popen([sys.executable,'-c',sys.argv[1],*sys.argv[2:]],pass_fds=(int(sys.argv[2]),int(sys.argv[3]))); os.write(int(sys.argv[3]),b'prepared\\n'); signal.pause()"
        parent = subprocess.Popen([sys.executable, '-c', parent_code, child_code,
                                   str(gate_r), str(done_w), script], pass_fds=(gate_r, done_w))
        os.close(gate_r)
        os.close(done_w)
        try:
            self.assertEqual(os.read(done_r, 9), b'prepared\n')
            self.engage()
            parent.kill()
            parent.wait(timeout=5)
            os.write(gate_w, b'1')
            self.assertEqual(os.read(done_r, 9), b'committed')
            self.probe('api', IA, False)
        finally:
            if parent.poll() is None:
                parent.kill()
                parent.wait(timeout=5)
            os.close(gate_w)
            os.close(done_r)

    def test_15_durable_intent_interruption_before_kernel_and_reboot_model(self):
        # Actual persistent write, then simulated kill before nft submission.
        with self.c.locked():
            _, state = self.c.read_state()
            self.c.change(state, 'active')
        self.assertFalse(self.c.guard_exists())
        result = subprocess.run(['/usr/bin/python3', '-I', self.c.__file__, 'admit'],
                                capture_output=True, timeout=10, check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(self.c.guard_exists())
        shell('/usr/sbin/nft', 'delete', 'table', 'inet', self.c.TABLE)
        self.assertEqual(self.c.reconcile(), 'active')
        self.p.nft(self.stale_script())
        self.probe('api', IA, False)

    def test_16_reboot_before_rollback_does_not_reuse_ready_boot_admission(self):
        with self.c.locked():
            seal, _ = self.c.read_state()
            seal['boot_id'] = '00000000-0000-0000-0000-000000000000'
            self.c.write('seal.json', seal)
        self.assertEqual(self.c.reconcile(), 'active')
        self.p.nft(self.stale_script())
        self.probe('api', IA, False)

    def test_17_internal_shutdown_and_independent_host_paths_preserved(self):
        self.engage()
        self.probe('ui', '10.250.3.2', True)
        self.probe('gateway', '10.250.4.3', True)
        with socket.create_connection((HOST, 443), 0.6) as conn:
            conn.sendall(b'host-management')
            self.assertEqual(conn.recv(16), b'ok')
        self.probe('api', '10.250.1.1', False)
        self.probe('api', '2001:db8:100::10', False)

    def test_18_corrupt_missing_partial_or_substituted_state_fails_closed(self):
        for fault in ('missing', 'mode', 'schema', 'symlink', 'partial', 'owner', 'lock_kind', 'lock_owner', 'lock_mode'):
            with self.subTest(fault=fault):
                if self.c.guard_exists():
                    shell('/usr/sbin/nft', 'delete', 'table', 'inet', self.c.TABLE)
                shutil.rmtree(self.c.DIRECTORY)
                self.c.prepare(self.containment_manifest)
                target = self.c.DIRECTORY/'state.json'
                if fault == 'missing': target.unlink()
                if fault == 'mode': target.chmod(0o644)
                if fault == 'schema': target.write_text('{"version":"invalid"}')
                if fault == 'owner': os.chown(target, 10001, 10001)
                if fault == 'symlink':
                    target.rename(target.with_name('other'))
                    target.symlink_to(target.with_name('other'))
                if fault == 'partial': (self.c.DIRECTORY/'pending-interrupted').write_bytes(b'{')
                if fault == 'lock_kind':
                    (self.c.DIRECTORY/'lock').unlink()
                    os.mkfifo(self.c.DIRECTORY/'lock', 0o600)
                if fault == 'lock_owner': os.chown(self.c.DIRECTORY/'lock', 10001, 10001)
                if fault == 'lock_mode': (self.c.DIRECTORY/'lock').chmod(0o644)
                with self.assertRaises((ValueError, OSError)):
                    self.c.reconcile()
                self.assertTrue(self.c.guard_exists())
                self.p.nft(self.stale_script())
                self.probe('api', IA, False, timeout=0.1)

    def test_19_foreign_kernel_ownership_not_overwritten(self):
        shell('/usr/sbin/nft', 'add', 'table', 'inet', self.c.TABLE)
        before = shell('/usr/sbin/nft', 'list', 'table', 'inet', self.c.TABLE)
        with self.assertRaises(ValueError):
            self.c.reconcile(engage=True)
        self.assertEqual(shell('/usr/sbin/nft', 'list', 'table', 'inet', self.c.TABLE), before)
        shell('/usr/sbin/nft', 'delete', 'table', 'inet', self.c.TABLE)

    def rollback_fixture(self, fault=None):
        import importlib.util
        path = Path('/usr/local/lib/polymind/network_rollback.py')
        shutil.copyfile('/policy/network_rollback.py', path)
        path.chmod(0o644)
        spec = importlib.util.spec_from_file_location('wire_rollback', path)
        r = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(r)
        manifest = {"version": 'phase19-rollback/2', "containment_id": 'a'*32,
                        "callback_sha256": r.sha(path.read_bytes()), "container_ids": ['a'*64],
                        "files": {}, "audit_snapshots": {}}
        for f, key in r.PERSISTENT_CONTROLS.items():
            p = Path(f)
            p.parent.mkdir(parents=True, exist_ok=True)
            if not p.exists():
                p.write_text('synthetic persistent service\n')
                p.chmod(0o644)
            manifest[key] = r.sha(p.read_bytes())
        for i, f in enumerate(sorted(r.TARGETS)):
            p = Path(f)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text('synthetic installed\n')
            p.chmod(0o600 if f.endswith(('.json','.env')) else 0o644)
            manifest['files'][f] = {"installed_sha256": r.sha(p.read_bytes()), "before_sha256": None,
                                         "before_mode": None, "snapshot": None}
        for f in ('nft-before.json','iptables-before.rules','ip6tables-before.rules'):
            p = Path('/var/lib/polymind-network-rollback')/f
            p.write_text('synthetic audit, never replay\n')
            p.chmod(0o600)
            manifest['audit_snapshots'][f] = r.sha(p.read_bytes())
        target = Path('/var/lib/polymind-network-rollback/rollback-manifest.json')
        target.write_text(json.dumps(manifest))
        target.chmod(0o600)
        outer = self
        class Fake:
            def __init__(self):self.stopped, self.restart, self.reloads = False, False, 0
            def __call__(self, args, *, data=None, timeout=8, allow_failure=False):
                if args[0]=='/usr/sbin/nft':return shell(*args,data=data)
                if args[0]=='/usr/bin/python3':
                    if args[-2] in {'check-stopped','check-inhibited'}:
                        context=json.loads(data) if data else None
                        if args[-2]=='check-stopped':
                            outer.c.quiet(args[-1],self,context=context)
                            return 'stopped'
                        outer.c.check_inhibited(args[-1],self,context=context)
                        return 'inhibited'
                    if args[-1]=='reconcile':return outer.c.reconcile()
                    outer.c.stopped();return 'stopped'
                if args[0]=='/usr/bin/systemctl':
                    if args[1]=='start':outer.c.reconcile(engage=True)
                    if args[1]=='mask':
                        for unit in (r.APP,r.UPDATER):
                            mask=Path('/run/systemd/system')/unit
                            if not mask.is_symlink():mask.symlink_to('/dev/null')
                    if args[1]=='daemon-reload':
                        self.reloads+=1
                        if fault=='restore':raise r.RollbackError('synthetic restoration interruption')
                    if args[1]=='stop' and args[-1]==r.UPDATER and fault=='updater':
                        outer.p.nft(outer.stale_script())
                        raise r.RollbackError('synthetic surviving updater')
                    if args[1]=='show':
                        unit=args[2];exists=Path('/etc/systemd/system',unit).exists()
                        properties=dict(Id=unit,LoadState='loaded' if exists else 'masked',
                            ActiveState='inactive',SubState='dead',Job='',MainPID='0',ControlPID='0',
                            TasksCurrent='[not set]',ControlGroup='',Slice='system.slice' if exists else '',
                            InvocationID='',FragmentPath='/etc/systemd/system/'+unit if exists else '/run/systemd/system/'+unit,
                            DropInPaths=(str(Path('/run/systemd/system')/(unit+'.d')/outer.c.INHIBIT_NAME)
                              +(' '+str(outer.c.APP_GATE) if unit==r.APP else ' '+str(outer.c.UPDATER_GATE))),
                            Restart='no',NeedDaemonReload='no' if exists else 'yes',SuccessExitStatus='')
                        return '\n'.join(k+'='+v for k,v in properties.items())+'\n'
                    return ''
                if args[1]=='info':return 'fixture'
                if args[1]=='ps':
                    return 'b'*64 if fault=='recreate' and self.reloads else 'a'*64
                if args[1]=='inspect':
                    return json.dumps({"project": 'polymind19',"running": not self.stopped,"restarting": False,
                                           "pid": 0 if self.stopped else 123,"restart_policy": 'no' if self.restart else 'on-failure'})
                if args[1]=='update':self.restart=True;return ''
                if args[1]=='stop':
                    outer.p.nft(outer.stale_script())
                    if fault=='timeout':raise subprocess.TimeoutExpired('fixture',timeout)
                    self.stopped=True;return ''
                raise AssertionError(args)
        return r,target,Fake()

    def test_20_surviving_updater_on_termination_failure(self):
        r, manifest, run = self.rollback_fixture('updater')
        with self.assertRaises(r.RollbackError):r.execute(manifest,run)
        self.p.nft(self.stale_script())
        self.probe('api', IA, False)

    def test_21_callback_timeout_retains_kernel_denial(self):
        r, manifest, run = self.rollback_fixture('timeout')
        with self.assertRaises(r.RollbackError):r.execute(manifest,run)
        self.p.nft(self.stale_script())
        self.probe('api', IA, False)

    def test_22_restoration_interruption_retains_kernel_denial(self):
        r, manifest, run = self.rollback_fixture('restore')
        with self.assertRaises(r.RollbackError):r.execute(manifest,run)
        self.p.nft(self.stale_script())
        self.probe('api', IA, False)

    def test_23_recreation_during_final_cleanup_is_rejected(self):
        r, manifest, run = self.rollback_fixture('recreate')
        with self.assertRaises(r.RollbackError):r.execute(manifest,run)
        self.p.nft(self.stale_script())
        self.probe('api', IA, False)

    def test_24_success_does_not_clear_guard_with_live_workload_networks(self):
        r, manifest, run = self.rollback_fixture()
        r.execute(manifest,run)
        self.assertTrue(self.c.guard_exists())
        self.assertEqual(self.c.reconcile(),'stopped')
        self.p.bootstrap(self.doc)
        self.p.nft(self.stale_script())
        with self.assertRaises(ValueError):self.c.retire(run)
        self.probe('api', IA, False)

    def test_25_guard_enforcement_survives_later_accept_base_chain(self):
        self.engage()
        shell('/usr/sbin/nft','-f','-',data='table inet fixture_accept {\n chain forward {\n type filter hook forward priority 100; policy accept;\n accept\n }\n}\n')
        try:
            self.p.nft(self.stale_script())
            self.probe('api', IA, False)
        finally:
            shell('/usr/sbin/nft','delete','table','inet','fixture_accept')

    def test_26_kernel_install_failure_cannot_report_success(self):
        def fail(args, *, data=None, timeout=8):
            if args[:2] == ['/usr/sbin/nft', '-f']:
                raise subprocess.TimeoutExpired('synthetic nft failure', timeout)
            return self.c.command(args, data=data, timeout=timeout)
        with self.assertRaises(subprocess.TimeoutExpired):
            self.c.reconcile(fail, engage=True)
        self.assertEqual(self.c.read_state()[1]['phase'], 'active')
        self.assertFalse(self.c.guard_exists())
        self.assertEqual(self.c.reconcile(), 'active')
        self.probe('api', IA, False)

    def test_27_callback_process_killed_after_kernel_barrier(self):
        code = "import importlib.util,signal; s=importlib.util.spec_from_file_location('c','/usr/local/lib/polymind/network_containment.py'); c=importlib.util.module_from_spec(s); s.loader.exec_module(c); c.reconcile(engage=True); print('contained',flush=True); signal.pause()"
        proc = subprocess.Popen([sys.executable, '-c', code], stdout=subprocess.PIPE, text=True)
        try:
            self.assertEqual(proc.stdout.readline().strip(), 'contained')
        finally:
            proc.kill()
            proc.wait(timeout=5)
            proc.stdout.close()
        self.p.nft(self.stale_script())
        self.probe('api', IA, False)

    def test_28_kill_after_durable_write_recovered_by_independent_job(self):
        code = "import importlib.util,signal; s=importlib.util.spec_from_file_location('c','/usr/local/lib/polymind/network_containment.py'); c=importlib.util.module_from_spec(s); s.loader.exec_module(c); seal,state=c.read_state(); c.write('state.json',dict(state,phase='active')); print('durable',flush=True); signal.pause()"
        proc = subprocess.Popen([sys.executable, '-c', code], stdout=subprocess.PIPE, text=True)
        try:
            self.assertEqual(proc.stdout.readline().strip(), 'durable')
        finally:
            proc.kill()
            proc.wait(timeout=5)
            proc.stdout.close()
        self.assertFalse(self.c.guard_exists())
        # Actual recovery executable; its invocation models PID1 ExecStopPost.
        # This is not a claim that a real systemd PID1 was exercised here.
        result = subprocess.run(['/usr/bin/python3', '-I', self.c.__file__, 'engage'],
                                check=False, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0)
        self.probe('api', IA, False)

    def test_29_changed_workload_address_cannot_bypass_guard(self):
        self.engage()
        self.rpc('api', action='ip', args=['addr','del','10.250.1.2/24','dev','eth0'])
        self.rpc('api', action='ip', args=['addr','add','10.250.1.21/24','dev','eth0'])
        self.rpc('api', action='ip', args=['route','replace','default','via','10.250.1.1'])
        try:
            bound = {**self.bound, 'api_binding':'02:00:00:00:01:02 . 10.250.1.21', 'api_return':'10.250.1.21'}
            self.install(bound=bound)
            self.probe('api', IA, False)
        finally:
            self.rpc('api', action='ip', args=['addr','del','10.250.1.21/24','dev','eth0'])
            self.rpc('api', action='ip', args=['addr','add','10.250.1.2/24','dev','eth0'])
            self.rpc('api', action='ip', args=['route','replace','default','via','10.250.1.1'])

    def test_30_independent_denial_without_the_managed_policy_table(self):
        self.engage()
        shell('/usr/sbin/nft','delete','table','inet',self.p.TABLE)
        try:
            self.probe('api', IA, False)
            self.probe('api', self.p.DNS, False, port=53, udp=True)
            self.probe('api', '2001:db8:100::10', False)
            self.rpc('api',action='ip',args=['route','add',IA+'/32','via','10.250.3.1','dev','eth1'])
            try:
                self.probe('api', IA, False)
            finally:
                self.rpc('api',action='ip',args=['route','del',IA+'/32'])
            self.probe('ui','10.250.3.2',True)
        finally:
            self.p.bootstrap(self.doc)

    def contender(self, action, wait=None):
        # Instrument the actual flock failure in a fresh process. The fixture
        # controls lock release through pipes/events, not scheduling sleeps.
        code = '''import importlib.util,sys
s=importlib.util.spec_from_file_location('c','/usr/local/lib/polymind/network_containment.py')
c=importlib.util.module_from_spec(s);s.loader.exec_module(c)
original=c.fcntl.flock
notified=False
def traced(*args):
 global notified
 try:return original(*args)
 except BlockingIOError:
  if not notified:print('contended',flush=True);notified=True
  raise
c.fcntl.flock=traced
if sys.argv[2]!='default':c.LOCK_WAIT=float(sys.argv[2])
sys.argv=[c.__file__,sys.argv[1]]
c.main()
'''
        return subprocess.Popen([sys.executable,'-c',code,action,'default' if wait is None else str(wait)],
                                stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)

    def concurrent_ready(self, actions):
        processes = []
        try:
            with self.c.locked():
                for action in actions:
                    proc = self.contender(action)
                    processes.append(proc)
                    self.assertEqual(proc.stdout.readline().strip(),'contended')
                self.assertFalse(self.c.guard_exists())
            for proc in processes:
                out,err = proc.communicate(timeout=15)
                self.assertEqual(proc.returncode,0,err)
                self.assertEqual(out.strip(),'ready')
            self.assertEqual(self.c.read_state()[1]['phase'],'ready')
            self.assertFalse(self.c.guard_exists())
        finally:
            for proc in processes:
                if proc.poll() is None:proc.kill()
                proc.communicate(timeout=5)

    def test_31_concurrent_reconcile_and_admission_do_not_latch(self):
        self.concurrent_ready(('reconcile','admit'))

    def test_32_concurrent_admissions_retry_actual_contention(self):
        self.concurrent_ready(('admit','admit'))

    def test_33_busy_admission_is_bounded_without_permanent_lockdown(self):
        with self.c.locked():
            proc = self.contender('admit',0.15)
            self.assertEqual(proc.stdout.readline().strip(),'contended')
            out,err = proc.communicate(timeout=5)
            self.assertNotEqual(proc.returncode,0)
            self.assertEqual(out,'')
            self.assertIn('busy; admission denied',err)
            self.assertFalse(self.c.guard_exists())
            self.assertEqual(self.c.read_state()[1]['phase'],'ready')
        self.assertEqual(self.c.reconcile(),'ready')

    def test_34_engagement_competes_with_real_ready_reconciliation(self):
        held,release = threading.Event(),threading.Event()
        results,errors = [],[]
        def delayed(args,**kwargs):
            held.set()
            if not release.wait(5):raise AssertionError('holder release timeout')
            return self.c.command(args,**kwargs)
        def holder():
            try:results.append(self.c.reconcile(delayed))
            except (AssertionError,OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError) as exc:errors.append(exc)
        thread=threading.Thread(target=holder);thread.start()
        proc=None
        try:
            self.assertTrue(held.wait(5))
            proc=self.contender('engage')
            self.assertEqual(proc.stdout.readline().strip(),'contended')
            release.set()
            out,err=proc.communicate(timeout=15)
            self.assertEqual(proc.returncode,0,err)
            self.assertEqual(out.strip(),'active')
            thread.join(5)
            self.assertEqual(errors,[])
            self.assertEqual(results,['ready'])
            self.probe('api',IA,False)
        finally:
            release.set();thread.join(5)
            if proc is not None:
                if proc.poll() is None:proc.kill()
                proc.communicate(timeout=5)

    def test_35_busy_engagement_installs_barrier_without_false_durable_ack(self):
        with self.c.locked():
            proc=self.contender('engage',0.15)
            self.assertEqual(proc.stdout.readline().strip(),'contended')
            out,err=proc.communicate(timeout=10)
            self.assertNotEqual(proc.returncode,0)
            self.assertEqual(out,'')
            self.assertIn('engagement not acknowledged',err)
            self.assertTrue(self.c.guard_exists())
            self.assertEqual(self.c.read_state()[1]['phase'],'ready')
            self.p.nft(self.stale_script())
            self.probe('api',IA,False)
        self.assertEqual(self.c.reconcile(engage=True),'active')

    def test_36_interrupted_lock_holder_releases_without_inventing_rollback(self):
        code="import importlib.util,signal; s=importlib.util.spec_from_file_location('c','/usr/local/lib/polymind/network_containment.py'); c=importlib.util.module_from_spec(s); s.loader.exec_module(c); manager=c.locked(); manager.__enter__(); print('held',flush=True); signal.pause()"
        holder=subprocess.Popen([sys.executable,'-c',code],stdout=subprocess.PIPE,text=True)
        waiter=None
        try:
            self.assertEqual(holder.stdout.readline().strip(),'held')
            waiter=self.contender('admit')
            self.assertEqual(waiter.stdout.readline().strip(),'contended')
            holder.kill();holder.wait(timeout=5)
            out,err=waiter.communicate(timeout=15)
            self.assertEqual(waiter.returncode,0,err)
            self.assertEqual(out.strip(),'ready')
            self.assertFalse(self.c.guard_exists())
        finally:
            if holder.poll() is None:holder.kill();holder.wait(timeout=5)
            holder.stdout.close()
            if waiter is not None:
                if waiter.poll() is None:waiter.kill()
                waiter.communicate(timeout=5)

    def test_37_active_containment_survives_busy_admission(self):
        self.engage()
        with self.c.locked():
            proc=self.contender('admit',0.15)
            self.assertEqual(proc.stdout.readline().strip(),'contended')
            out,_=proc.communicate(timeout=5)
            self.assertNotEqual(proc.returncode,0)
            self.assertEqual(out,'')
        self.p.nft(self.stale_script())
        self.probe('api',IA,False)
        self.assertEqual(self.c.read_state()[1]['phase'],'active')

    def test_38_missing_directory_denies_admission_and_attempts_kernel_recovery(self):
        shutil.rmtree(self.c.DIRECTORY)
        for action in ('engage','admit'):
            proc=self.contender(action)
            out,err=proc.communicate(timeout=15)
            self.assertNotEqual(proc.returncode,0)
            self.assertEqual(out,'')
            self.assertIn('independent recovery required',err)
            self.assertFalse(self.c.DIRECTORY.exists())
            self.assertTrue(self.c.guard_exists())
            self.p.nft(self.stale_script())
            self.probe('api',IA,False)

    def test_39_missing_directory_never_overwrites_foreign_guard(self):
        shutil.rmtree(self.c.DIRECTORY)
        shell('/usr/sbin/nft','add','table','inet',self.c.TABLE)
        before=shell('/usr/sbin/nft','list','table','inet',self.c.TABLE)
        proc=self.contender('engage')
        out,_=proc.communicate(timeout=15)
        self.assertNotEqual(proc.returncode,0)
        self.assertEqual(out,'')
        self.assertEqual(shell('/usr/sbin/nft','list','table','inet',self.c.TABLE),before)
        shell('/usr/sbin/nft','delete','table','inet',self.c.TABLE)

    def test_40_host_gateway_lifetime_readdressing_and_containment(self):
        """Real wire assertions only; Docker identity, TLS and SSH are separate."""
        import gateway_endpoint
        address, alternate = '10.250.4.4', '10.250.4.44'
        self.rpc('gateway', action='serve', port=9444)
        self.rpc('ui', action='serve', port=9443)

        def reaches(ip=address, port=9443):
            try:
                with socket.create_connection((ip, port), 0.3) as conn:
                    conn.sendall(b'gateway-check')
                    return conn.recv(16) == b'ok'
            except OSError:
                return False

        # Demonstrate listeners/routes before asserting policy denials.
        shell('/usr/sbin/nft', 'delete', 'table', 'inet', self.p.TABLE)
        self.assertTrue(reaches())
        self.assertTrue(reaches(port=9444))
        self.assertTrue(reaches('10.250.4.3'))
        self.p.bootstrap(self.doc)
        self.assertFalse(reaches())  # Empty bootstrap admits no gateway.
        self.install(ttl=2)
        live_set = json.loads(shell('/usr/sbin/nft', '-j', 'list', 'set', 'inet', self.p.TABLE, 'gateway'))
        self.assertGreater(gateway_endpoint.kernel_member(live_set, address, 2000), 0)
        self.assertTrue(reaches())
        self.assertFalse(reaches(port=9444))
        self.assertFalse(reaches('10.250.4.3'))
        conn = socket.create_connection((address, 9443), 0.3)
        conn.settimeout(0.3)
        try:
            conn.sendall(b'gateway-expiry')
            self.assertEqual(conn.recv(16), b'ok')
            time.sleep(2.2)  # No updater: kernel timeout alone withdraws access.
            self.rpc('gateway', action='push', token='gateway-expiry')
            with self.assertRaises(OSError): conn.recv(16)
            before = self.rpc('gateway', action='count')
            conn.sendall(b'after-expiry')
            with self.assertRaises(OSError): conn.recv(16)
            self.assertEqual(self.rpc('gateway', action='count'), before)
            self.assertFalse(reaches())
            expired_set = json.loads(shell('/usr/sbin/nft', '-j', 'list', 'set', 'inet', self.p.TABLE, 'gateway'))
            with self.assertRaises((ValueError, KeyError)):
                gateway_endpoint.kernel_member(expired_set, address, 2000)
        finally:
            conn.close()
        self.rpc('gateway', action='ip', args=['addr', 'add', alternate + '/24', 'dev', 'eth0'])
        try:
            self.install()  # Stale original IP does not authorize reassigned endpoint.
            self.assertFalse(reaches(alternate))
            self.install(bound={**self.bound, 'gateway': alternate})
            self.assertTrue(reaches(alternate))
            self.assertFalse(reaches())
            stale = self.stale_script()
            with socket.create_connection((alternate, 9443), 0.3) as active:
                active.settimeout(0.3)
                active.sendall(b'gateway-rollback')
                self.assertEqual(active.recv(16), b'ok')
                self.engage()
                self.p.nft(stale)  # Late writes cannot undo independent denial.
                self.rpc('gateway', action='push', token='gateway-rollback')
                with self.assertRaises(OSError): active.recv(16)
                self.assertFalse(reaches())
                self.assertFalse(reaches(alternate))
                shell('/usr/sbin/nft', 'delete', 'table', 'inet', self.p.TABLE)
                self.assertFalse(reaches())  # Guard still drops gateway replies.
                self.assertFalse(reaches(alternate))
        finally:
            self.rpc('gateway', action='ip', args=['addr', 'del', alternate + '/24', 'dev', 'eth0'])


if __name__ == "__main__":
    if sys.argv[-1:] == ["child"]:
        child()
    elif sys.argv[-1:] == ["updater"]:
        sys.path.insert(0, "/policy")
        import network_policy
        network_policy.inventory = lambda _: json.loads(os.environ["POLYMIND_FIXTURE_BINDINGS"])
        network_policy.PROVENANCE = Path("/run/fixture/provenance.json")
        sys.argv = [__file__, "watch", "/run/fixture/policy.json"]
        network_policy.main()
    else:
        unittest.main()
