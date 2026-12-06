"""Focused rollback checks. Live cases require a disposable network-none fixture.

Systemd/Docker states are synthetic; nft and protected-file restoration are real
inside the container. This is not proof of actual guest workload shutdown/recovery.
"""
import importlib.util
import json
import os
import shutil
import socket
import stat
import subprocess
import unittest
from pathlib import Path

LIVE = os.environ.get("POLYMIND_ROLLBACK_FIXTURE") == "network-none"


def command(args, data=None):
    result = subprocess.run(args, input=data, text=True, capture_output=True, check=False, timeout=10)
    if result.returncode:
        raise AssertionError(result.stderr[:1000])
    return result.stdout


class OfflineDefaults(unittest.TestCase):
    def test_fixture_is_opt_in(self):
        self.assertIn(os.environ.get("POLYMIND_ROLLBACK_FIXTURE"), (None, "network-none"))

    def test_artifacts_have_no_updater_startup_dependency(self):
        root = Path("/artifacts") if LIVE else Path(__file__).resolve().parents[2] / "deployment/phase19"
        service = (root / "polymind-network-rollback.service").read_text()
        timer = (root / "polymind-network-rollback.timer").read_text()
        self.assertIn("TimeoutStartSec=210", service)
        self.assertIn("After=local-fs.target", service)
        self.assertNotIn("Requires=", service)
        self.assertNotIn("After=docker", service)
        self.assertNotIn("After=polymind-network", service)
        self.assertIn("OnActiveSec=600s", timer)
        self.assertIn("DefaultDependencies=no", timer)
        self.assertIn("After=local-fs.target", timer)
        self.assertIn("Conflicts=shutdown.target", timer)
        example = json.loads((root / "network-rollback.example.json").read_text())
        self.assertEqual(example["callback_sha256"], "REQUIRES_REVIEWED_CALLBACK_SHA256")


@unittest.skipUnless(LIVE, "requires disposable network-none namespace")
class RollbackFixture(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        assert Path("/.dockerenv").exists() and os.geteuid() == 0
        assert [x["ifname"] for x in json.loads(command(["/test-tools/ip", "-j", "link"]))] == ["lo"]
        assert not command(["/test-tools/ip", "route", "show", "default"]).strip()
        command(["/test-tools/ip", "link", "set", "lo", "up"])
        dest = Path("/usr/local/lib/polymind/network_rollback.py")
        shutil.copyfile("/policy/network_rollback.py", dest)
        dest.chmod(0o644)
        spec = importlib.util.spec_from_file_location("rollback_under_test", dest)
        cls.p = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.p)
        cls.directory = Path("/var/lib/polymind-network-rollback")
        cls.directory.chmod(0o700)
        command(["/usr/sbin/nft", "-f", "-"], 'table inet vendor_rollback_test {\n chain ownership {\n counter\n }\n}\n')

    def setUp(self):
        p = self.p
        for existing in self.directory.iterdir():
            existing.unlink()
        command(["/usr/sbin/nft", "add", "table", "inet", "polymind19"])
        command(["/usr/sbin/nft", "delete", "table", "inet", "polymind19"])
        command(["/usr/sbin/nft", "-f", "-"], f'''table inet polymind19 {{
 comment "{p.MARKER}"
 set provider {{ type ipv4_addr; flags timeout; timeout 60s; elements = {{ 127.0.0.2 }}; }}
 chain output {{
  type filter hook output priority -10; policy accept;
  ip daddr 127.0.0.2 tcp dport 23991 ip daddr @provider accept
  ip daddr 127.0.0.2 tcp dport 23991 drop
 }}
}}
''')
        self.doc = {"version": "phase19-rollback/1", "callback_sha256": p.sha(Path(p.__file__).read_bytes()),
                    "container_ids": ["a" * 64], "files": {}, "audit_snapshots": {}}
        for i, target in enumerate(sorted(p.TARGETS)):
            path = Path(target)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.unlink(missing_ok=True)
            installed = ("synthetic-installed:" + target).encode()
            path.write_bytes(installed)
            path.chmod(0o600 if target.endswith((".json", ".env")) else 0o644)
            before = None if target in {p.DROPIN, "/etc/systemd/system/polymind-network.service", "/etc/polymind/network-policy.json"} else b"synthetic-reviewed-baseline\n"
            entry = {"installed_sha256": p.sha(installed), "before_sha256": None,
                     "snapshot": None, "before_mode": None}
            if before is not None:
                name = "before-" + str(i)
                snapshot = self.directory / name
                snapshot.write_bytes(before)
                snapshot.chmod(0o600)
                entry.update(before_sha256=p.sha(before), snapshot=name,
                             before_mode=0o600 if target.endswith(".env") else 0o644)
            self.doc["files"][target] = entry
        for name in ("nft-before.json", "iptables-before.rules", "ip6tables-before.rules"):
            f = self.directory / name
            f.write_bytes(b"synthetic audit snapshot, never replayed\n")
            f.chmod(0o600)
            self.doc["audit_snapshots"][name] = p.sha(f.read_bytes())
        self.manifest = self.directory / "manifest.json"
        self.save()
        self.vendor = command(["/usr/sbin/nft", "list", "table", "inet", "vendor_rollback_test"])

    def save(self):
        self.manifest.write_text(json.dumps(self.doc))
        self.manifest.chmod(0o600)

    def fake(self, mode="ok"):
        p = self.p
        class Fake:
            def __init__(self):
                self.calls, self.stopped, self.enumerations, self.restart_disabled = [], False, 0, False
            def __call__(self, args, *, data=None, timeout=8, allow_failure=False):
                self.calls.append(args)
                if args[0] == "/usr/sbin/nft":
                    return command(args, data)
                if args[0] == "/usr/bin/systemctl":
                    if args[1] == "show":
                        return "ActiveState=" + ("active" if mode == "updater" else "inactive") + "\nMainPID=" + ("12" if mode == "updater" else "0") + "\nControlPID=0\n"
                    return ""
                assert args[0] == "/usr/bin/docker"
                if args[1] == "info":
                    if mode == "offline":
                        raise p.RollbackError("synthetic daemon unavailable")
                    return "29.fixture"
                if args[1] == "ps":
                    if "--filter" in args:
                        self.enumerations += 1
                        if mode == "recreate" and self.enumerations > 1:
                            return "b" * 64
                    return "a" * 64
                if args[1] == "inspect":
                    return json.dumps({"project": "other" if mode == "owner" else p.PROJECT,
                                       "running": not self.stopped or mode == "running",
                                       "restarting": mode == "restarting",
                                       "pid": 0 if self.stopped else 123,
                                       "restart_policy": "no" if self.restart_disabled else "on-failure"})
                if args[1] == "update":
                    self.restart_disabled = mode != "policy"
                    return ""
                if args[1] == "stop":
                    if mode == "timeout":
                        raise subprocess.TimeoutExpired("synthetic stop", timeout)
                    self.stopped = True
                    return ""
                raise AssertionError(args)
        return Fake()

    def guarded(self):
        return self.p.table(self.fake()) is not None

    def test_success_and_repeat_restore_only_owned_files(self):
        run = self.fake()
        self.p.execute(self.manifest, run)
        self.assertFalse(self.guarded())
        self.assertEqual(self.vendor, command(["/usr/sbin/nft", "list", "table", "inet", "vendor_rollback_test"]))
        for name, entry in self.doc["files"].items():
            target = Path(name)
            if entry["before_sha256"] is None:
                self.assertFalse(target.exists())
            else:
                self.assertEqual(self.p.sha(target.read_bytes()), entry["before_sha256"])
                self.assertEqual(stat.S_IMODE(target.stat().st_mode), entry["before_mode"])
        self.assertIn(["/usr/bin/systemctl", "disable", self.p.APP], run.calls)
        self.assertTrue(any(c[0:3] == ["/usr/bin/docker", "update", "--restart=no"] for c in run.calls))
        self.assertFalse(any(c[:2] == ["/usr/bin/systemctl", "start"] for c in run.calls))
        self.p.execute(self.manifest, run)
        self.assertFalse(self.guarded())

    def test_failures_preserve_guard_and_withdraw_sets(self):
        for mode in ("running", "restarting", "updater", "offline", "recreate", "owner", "timeout", "policy"):
            with self.subTest(mode=mode):
                self.setUp()
                with self.assertRaises(self.p.RollbackError):
                    self.p.execute(self.manifest, self.fake(mode))
                self.assertTrue(self.guarded())
                text = command(["/usr/sbin/nft", "list", "set", "inet", "polymind19", "provider"])
                self.assertNotIn("127.0.0.2", text)
                self.assertEqual(self.vendor, command(["/usr/sbin/nft", "list", "table", "inet", "vendor_rollback_test"]))

    def test_bad_snapshot_identity_no_commands(self):
        entry = next(v for v in self.doc["files"].values() if v["snapshot"])
        (self.directory / entry["snapshot"]).write_text("changed")
        run = self.fake()
        with self.assertRaises(self.p.RollbackError):
            self.p.execute(self.manifest, run)
        self.assertEqual(run.calls, [])
        self.assertTrue(self.guarded())

    def test_unexpected_installed_file_no_commands(self):
        Path("/opt/polymind/docker-compose.phase19.yml").write_text("different operator change")
        run = self.fake()
        with self.assertRaises(self.p.RollbackError):
            self.p.execute(self.manifest, run)
        self.assertEqual(run.calls, [])

    def test_invalid_manifest_boundaries(self):
        for field in ("callback", "private", "target", "snapshot_link"):
            with self.subTest(field=field):
                self.setUp()
                if field == "callback":
                    self.doc["callback_sha256"] = "0" * 64
                    self.save()
                if field == "private":
                    self.manifest.chmod(0o644)
                if field == "target":
                    self.doc["files"]["/etc/shadow"] = self.doc["files"].pop(self.p.DROPIN)
                    self.save()
                if field == "snapshot_link":
                    entry = next(v for v in self.doc["files"].values() if v["snapshot"])
                    target = self.directory / entry["snapshot"]
                    replacement = self.directory / "linked-original"
                    replacement.unlink(missing_ok=True)
                    target.rename(replacement)
                    target.symlink_to(replacement)
                with self.assertRaises(self.p.RollbackError):
                    self.p.load(self.manifest)

    def test_wrong_table_owner_not_deleted(self):
        command(["/usr/sbin/nft", "delete", "table", "inet", "polymind19"])
        command(["/usr/sbin/nft", "add", "table", "inet", "polymind19"])
        with self.assertRaises(self.p.RollbackError):
            self.p.execute(self.manifest, self.fake())
        self.assertIn("table inet polymind19", command(["/usr/sbin/nft", "list", "tables"]))

    def test_deadline_prevents_command(self):
        run = self.p.Runner()
        run.deadline = 0
        with self.assertRaises(self.p.RollbackError):
            run(["/must/not/execute"])

    def test_actual_cli_check_verifies_root_custody_without_commands(self):
        result = command(["/usr/bin/python3", "-I", self.p.__file__, "check", str(self.manifest)])
        self.assertEqual(result.strip(), "rollback: local snapshot check passed")
        self.assertTrue(self.guarded())

    def test_real_wire_default_deny_retained_until_safe_stop(self):
        listener = socket.socket()
        listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        listener.bind(("127.0.0.2", 23991))
        listener.listen()
        def reaches():
            try:
                with socket.create_connection(("127.0.0.2", 23991), 0.3):
                    conn, _ = listener.accept()
                    conn.close()
                return True
            except OSError:
                return False
        try:
            self.assertTrue(reaches())
            with self.assertRaises(self.p.RollbackError):
                self.p.execute(self.manifest, self.fake("running"))
            self.assertFalse(reaches())
            self.p.execute(self.manifest, self.fake())
            self.assertTrue(reaches())
        finally:
            listener.close()


if __name__ == "__main__":
    unittest.main()
