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
import threading
import time
import unittest
from pathlib import Path
from unittest.mock import patch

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
        helper = dest.with_name('network_containment.py')
        shutil.copyfile('/policy/network_containment.py', helper)
        helper.chmod(0o644)
        spec = importlib.util.spec_from_file_location('containment_under_test', helper)
        cls.c = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(cls.c)
        # This fixture has synthetic PID1 states and no host cgroup access.
        class EmptyCgroup:
            group = None
            def __init__(self, *args):pass
            def __enter__(self):return self
            def revalidate(self):pass
            def __exit__(self, *args):pass
        cls.c.CgroupProof = EmptyCgroup
        cls.directory = Path("/var/lib/polymind-network-rollback")
        cls.directory.chmod(0o700)
        command(["/usr/sbin/nft", "-f", "-"], 'table inet vendor_rollback_test {\n chain ownership {\n counter\n }\n}\n')

    def setUp(self):
        p = self.p
        for existing in self.directory.iterdir():
            if existing.is_dir():
                shutil.rmtree(existing)
            else:
                existing.unlink()
        if self.c.guard_exists():
            command(['/usr/sbin/nft', 'delete', 'table', 'inet', self.c.TABLE])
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
        self.doc = {"version": "phase19-rollback/2", "callback_sha256": p.sha(Path(p.__file__).read_bytes()),
                    "container_ids": ["a" * 64], "files": {}, "audit_snapshots": {}}
        self.doc['containment_id'] = 'a' * 32
        for path, key in p.PERSISTENT_CONTROLS.items():
            target = Path(path)
            target.parent.mkdir(parents=True, exist_ok=True)
            if path != p.CONTAINMENT:
                artifact = 'docker-containment.conf' if key in {'docker_gate_sha256', 'application_gate_sha256'} else 'polymind-containment-engage.service'
                shutil.copyfile('/artifacts/' + artifact, target)
                target.chmod(0o644)
            self.doc[key] = p.sha(target.read_bytes())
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
        self.c.prepare(self.manifest)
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
                    if args[1:3] == ['start', p.ENGAGE]:
                        outer.c.reconcile(engage=True)
                    if args[1] == 'mask':
                        for unit in (p.APP,p.UPDATER):
                            mask=Path('/run/systemd/system')/unit
                            if not mask.is_symlink():mask.symlink_to('/dev/null')
                    if args[1] == "show":
                        if args[2] == 'docker.service':
                            return 'ActiveState=active\nSubState=running\n'
                        live = mode == "updater" and args[2] == p.UPDATER
                        unit=args[2]
                        exists=Path('/etc/systemd/system',unit).exists()
                        properties=dict(Id=unit,LoadState='loaded' if exists else 'masked',
                            ActiveState='active' if live else 'inactive',SubState='running' if live else 'dead',
                            Job='',MainPID='12' if live else '0',ControlPID='0',TasksCurrent='[not set]',
                            ControlGroup='',Slice='system.slice' if exists else '',InvocationID='',
                            FragmentPath='/etc/systemd/system/'+unit if exists else '/run/systemd/system/'+unit,
                            DropInPaths=(str(Path('/run/systemd/system')/(unit+'.d')/outer.c.INHIBIT_NAME)
                              +(' '+str(outer.c.APP_GATE) if unit==p.APP else ' '+str(outer.c.UPDATER_GATE))),
                            Restart='no',NeedDaemonReload='no' if exists else 'yes',SuccessExitStatus='')
                        return '\n'.join(k+'='+v for k,v in properties.items())+'\n'
                    return ""
                if args[0] == '/usr/bin/python3':
                    if args[-2] in {'check-stopped','check-inhibited'}:
                        context=json.loads(data) if data else None
                        if args[-2]=='check-stopped':
                            outer.c.quiet(args[-1], self, context=context)
                            return 'stopped'
                        outer.c.check_inhibited(args[-1],self,context=context)
                        return 'inhibited'
                    if args[-1] == 'reconcile':
                        return outer.c.reconcile()
                    outer.c.stopped()
                    return 'stopped'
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
        outer = self
        return Fake()

    def guarded(self):
        return self.p.table(self.fake()) is not None

    def test_success_and_repeat_restore_only_owned_files(self):
        run = self.fake()
        self.p.execute(self.manifest, run)
        self.assertFalse(self.guarded())
        self.assertTrue(self.c.guard_exists())
        self.assertEqual(self.vendor, command(["/usr/sbin/nft", "list", "table", "inet", "vendor_rollback_test"]))
        for name, entry in self.doc["files"].items():
            target = Path(name)
            if entry["before_sha256"] is None:
                self.assertFalse(target.exists())
            else:
                self.assertEqual(self.p.sha(target.read_bytes()), entry["before_sha256"])
                self.assertEqual(stat.S_IMODE(target.stat().st_mode), entry["before_mode"])
        self.assertIn(["/usr/bin/systemctl", "disable", self.p.APP, self.p.UPDATER], run.calls)
        self.assertTrue(any(c[0:3] == ["/usr/bin/docker", "update", "--restart=no"] for c in run.calls))
        # The independent containment job is now intentionally started. No
        # application, Docker or updater start is permitted by rollback.
        starts = [c[2:] for c in run.calls if c[:2] == ["/usr/bin/systemctl", "start"]]
        self.assertTrue(starts)
        self.assertTrue(all(c == [self.p.ENGAGE] for c in starts))
        with self.assertRaises(self.p.RollbackError):self.p.execute(self.manifest, run)
        self.assertFalse(self.guarded())
        self.assertTrue(self.c.guard_exists())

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

    def test_explicit_retirement_and_repeated_cleanup_never_rearms(self):
        run = self.fake()
        self.p.execute(self.manifest, run)
        for _ in range(2):
            with self.assertRaises(self.c.ContainmentError):self.c.retire(run)
            self.assertTrue(self.c.guard_exists())
            self.assertEqual(self.c.read_state()[1]['phase'], 'stopped')
        self.assertEqual(self.vendor, command(['/usr/sbin/nft', 'list', 'table', 'inet', 'vendor_rollback_test']))

    def test_retirement_rejects_live_service(self):
        self.p.execute(self.manifest, self.fake())
        with self.assertRaises(self.c.ContainmentError):
            self.c.retire(self.fake('updater'))
        self.assertTrue(self.c.guard_exists())

    def test_manifest_state_identity_mismatch_no_commands(self):
        self.doc['containment_id'] = 'b' * 32
        self.save()
        run = self.fake()
        with self.assertRaises(self.p.RollbackError):
            self.p.execute(self.manifest, run)
        self.assertEqual(run.calls, [])

    def test_retirement_refusal_precedes_any_kernel_removal(self):
        run = self.fake()
        self.p.execute(self.manifest, run)
        def forbidden(*args,**kwargs):raise AssertionError('no retirement mutation permitted')
        with self.assertRaises(self.c.ContainmentError):self.c.retire(forbidden)
        self.assertTrue(self.c.guard_exists())
        self.assertEqual(self.c.read_state()[1]['phase'], 'stopped')

    def assert_installed_files_unchanged(self, *, except_dropin=False):
        for name,entry in self.doc['files'].items():
            if except_dropin and name==self.p.DROPIN:continue
            self.assertEqual(self.p.sha(Path(name).read_bytes()),entry['installed_sha256'],name)

    def test_application_stop_join_precedes_every_configuration_restore(self):
        p=self.p
        base=self.fake()
        waiting,release=threading.Event(),threading.Event()
        errors=[]
        complete=[False]
        def run(args,**kwargs):
            if args[:3]==['/usr/bin/systemctl','stop',p.APP]:
                self.assertTrue(base.stopped)  # Direct Docker stop already done.
                waiting.set()
                if not release.wait(5):raise AssertionError('stop-job release timeout')
                complete[0]=True
            if args[:3]==['/usr/bin/systemctl','show',p.APP] and not complete[0]:
                return 'ActiveState=deactivating\nMainPID=0\nControlPID=123\nTasksCurrent=1\n'
            if args[0]=='/usr/bin/python3' and args[-2]=='check-stopped':
                self.c.quiet(args[-1],run,context=json.loads(kwargs['data']) if kwargs.get('data') else None)
                return 'stopped'
            return base(args,**kwargs)
        def callback():
            try:p.execute(self.manifest,run)
            except (AssertionError,OSError,ValueError,KeyError,TypeError,subprocess.SubprocessError) as exc:errors.append(exc)
        thread=threading.Thread(target=callback);thread.start()
        try:
            self.assertTrue(waiting.wait(5))
            self.assertFalse(complete[0])
            self.assert_installed_files_unchanged()
            self.assertTrue(self.c.guard_exists())
        finally:
            release.set();thread.join(10)
        self.assertFalse(thread.is_alive())
        self.assertEqual(errors,[])
        self.assertTrue(complete[0])
        self.assertTrue(self.c.guard_exists())
        self.assertFalse(self.guarded())  # Scoped restoration now completed.

    def test_application_stop_join_timeout_retains_files_and_containment(self):
        base=self.fake()
        def run(args,**kwargs):
            if args[:3]==['/usr/bin/systemctl','stop',self.p.APP]:
                self.assertEqual(kwargs['timeout'],60)
                raise subprocess.TimeoutExpired('synthetic application stop job',60)
            if args[0]=='/usr/bin/python3' and args[-2:] == ['check-stopped',self.p.APP]:
                self.c.quiet(self.p.APP, lambda _: 'ActiveState=deactivating\nMainPID=0\nControlPID=123\nTasksCurrent=1\n')
            return base(args,**kwargs)
        with self.assertRaises(self.p.RollbackError):self.p.execute(self.manifest,run)
        self.assert_installed_files_unchanged()
        self.assertTrue(self.c.guard_exists())
        self.assertNotIn(['/usr/bin/systemctl','stop',self.p.UPDATER],base.calls)

    def test_incomplete_service_proof_never_authorizes_configuration_restoration(self):
        for unit in (self.p.APP,self.p.UPDATER):
            for fault in ('tasks','missing','ambiguous','deactivating','query_failure'):
                with self.subTest(unit=unit,fault=fault):
                    self.setUp()
                    base=self.fake()
                    def run(args,unit=unit,fault=fault,base=base,**kwargs):
                        if args[:3]==['/usr/bin/systemctl','show',unit]:
                            if fault=='query_failure':raise subprocess.TimeoutExpired('synthetic proof query',8)
                            state='deactivating' if fault=='deactivating' else 'inactive'
                            text=f'ActiveState={state}\nMainPID=0\nControlPID=0\n'
                            if fault!='missing':text+='TasksCurrent='+('1' if fault=='tasks' else '[notset]' if fault=='ambiguous' else '0')+'\n'
                            return text
                        if args[0]=='/usr/bin/python3' and args[-2]=='check-stopped':
                            self.c.quiet(args[-1],run,context=json.loads(kwargs['data']) if kwargs.get('data') else None)
                            return 'stopped'
                        return base(args,**kwargs)
                    with self.assertRaises(self.p.RollbackError):self.p.execute(self.manifest,run)
                    self.assert_installed_files_unchanged(except_dropin=unit==self.p.UPDATER)
                    self.assertTrue(self.c.guard_exists())

    def test_runner_clips_join_timeout_to_remaining_callback_budget(self):
        runner=self.p.Runner()
        runner.deadline=time.monotonic()+3
        result=subprocess.CompletedProcess([],0,stdout='')
        with patch.object(self.p.subprocess,'run',return_value=result) as operation:
            runner(['/usr/bin/systemctl','stop',self.p.APP],timeout=60)
        self.assertGreater(operation.call_args.kwargs['timeout'],0)
        self.assertLessEqual(operation.call_args.kwargs['timeout'],2)

    def test_invalid_stop_proof_acknowledgement_is_rejected(self):
        base=self.fake()
        def run(args,**kwargs):
            if args[0]=='/usr/bin/python3' and args[-2]=='check-stopped':return 'unknown'
            return base(args,**kwargs)
        with self.assertRaises(self.p.RollbackError):self.p.execute(self.manifest,run)
        self.assert_installed_files_unchanged()
        self.assertTrue(self.c.guard_exists())


if __name__ == "__main__":
    unittest.main()


# Always-on offline contracts, independent of the opt-in privileged wire fixture.
import pytest
from deployment.phase19 import network_containment as containment
from deployment.phase19 import network_rollback as rollback_control


@pytest.fixture
def offline_callback(monkeypatch):
    p=rollback_control
    calls=[]
    files={target:'a'*64 for target in p.TARGETS}
    manifest={'containment_id':'b'*32,'container_ids':['c'*64],
              'files':{target:{'installed_sha256':'a'*64,'before_sha256':None} for target in p.TARGETS}}
    monkeypatch.setattr(p,'load',lambda _:manifest)
    monkeypatch.setattr(p,'current',lambda target:files[target])
    monkeypatch.setattr(p,'runtime_inhibition',lambda:calls.append(('publish-inhibition',)))
    monkeypatch.setattr(p,'withdraw',lambda run:calls.append(('withdraw',)))
    monkeypatch.setattr(p,'table',lambda run:set())
    def restore(target,*args):calls.append(('restore',target));files[target]=manifest['files'][target]['before_sha256']
    monkeypatch.setattr(p,'restore',restore)
    class Run:
        def __init__(self,fault=None):self.fault=fault;self.stopped=False;self.restart=False;self.proofs=[]
        def __call__(self,args,**kwargs):
            calls.append(tuple(args))
            if args==['/usr/bin/systemctl','show','docker.service','--property=ActiveState,SubState']:
                return 'ActiveState=active\nSubState=running\n'
            if args[0]=='/usr/bin/python3':
                if args[-1]=='reconcile':return 'active'
                if args[-2] in {'check-stopped','check-inhibited'}:
                    context=json.loads(kwargs['data']) if kwargs.get('data') else None
                    if args[-2]=='check-inhibited':
                        if self.fault=='inhibition':raise p.RollbackError('synthetic inhibition failure')
                        assert context['id']==manifest['containment_id']
                        return 'inhibited'
                    if self.fault in {args[-1],'join'}:raise p.RollbackError('synthetic unknown shutdown')
                    if self.fault=='partial':return 'stopped unknown'
                    if context is not None:
                        assert context['definition']==files['/etc/systemd/system/'+args[-1]]
                        if context['definition'] is None:assert context['prior'] is True
                        self.proofs.append((args[-1],dict(context)))
                    return 'stopped'
                return 'stopped'
            if args[:3]==['/usr/bin/systemctl','stop',p.APP] and self.fault=='join':
                raise subprocess.TimeoutExpired('synthetic stop join',kwargs['timeout'])
            if args[0]=='/usr/bin/docker':
                if args[1]=='ps':return 'c'*64
                if args[1]=='inspect':
                    return json.dumps({'project':p.PROJECT,'running':not self.stopped,'restarting':False,
                                       'pid':0 if self.stopped else 123,
                                       'restart_policy':'no' if self.restart else 'on-failure'})
                if args[1]=='stop':self.stopped=True
                if args[1]=='update':self.restart=True
                return 'fixture'
            return ''
    return p,calls,files,manifest,Run


@pytest.mark.parametrize('evidence,reason', [
    ('', 'Docker lifecycle unavailable'),
    ('ActiveState=active\n', 'Docker lifecycle unavailable'),
    ('ActiveState\nSubState=running\n', 'Docker lifecycle unavailable'),
    ('ActiveState=active\nActiveState=active\n', 'Docker lifecycle unavailable'),
    ('ActiveState=active\nSubState=running\nExtra=value\n', 'Docker lifecycle unavailable'),
    ('ActiveState=activating\nSubState=start\n', 'Docker lifecycle unavailable'),
    ('ActiveState=active\nSubState=dead\n', 'Docker lifecycle unavailable'),
    ('ActiveState=inactive\nSubState=dead\n', 'pre-Docker inventory not established'),
    ('ActiveState=failed\nSubState=failed\n', 'pre-Docker inventory not established'),
])
def test_offline_invalid_docker_lifecycle_retains_denial(offline_callback,evidence,reason):
    p,calls,files,manifest,Run=offline_callback
    run=Run();before=dict(files)
    def operation(args,**kwargs):
        if args==['/usr/bin/systemctl','show','docker.service','--property=ActiveState,SubState']:
            calls.append(tuple(args))
            return evidence
        return run(args,**kwargs)
    with pytest.raises(p.RollbackError,match=reason):
        p.rollback(manifest,Path('/synthetic'),operation)
    assert ('/usr/bin/systemctl','start',p.ENGAGE) in calls
    assert not any(c[0] in {'restore','/usr/bin/docker'} or c[:3]==('/usr/sbin/nft','delete','table') for c in calls)
    assert not any(c[-1]=='stopped' for c in calls)
    assert files==before


@pytest.mark.parametrize('fault',['inhibition','polymind.service','polymind-network.service','join','partial'])
def test_offline_uncertain_lifecycle_prevents_unsafe_restore(offline_callback,fault):
    p,calls,_,_,Run=offline_callback
    with pytest.raises(p.RollbackError):p.execute(Path('/synthetic/manifest.json'),Run(fault))
    assert ('/usr/bin/systemctl','start',p.ENGAGE) in calls
    assert not any(c[:3]==('/usr/sbin/nft','delete','table') for c in calls)
    restored=[c[1] for c in calls if c[0]=='restore']
    assert restored==([p.DROPIN] if fault==p.UPDATER else [])
    if fault in {p.APP,'join'}:assert ('/usr/bin/systemctl','stop',p.UPDATER) not in calls


@pytest.mark.parametrize('before',[(None,None),('d'*64,'d'*64),(None,'d'*64),('d'*64,None)])
def test_offline_approved_restoration_context_and_repeat_refusal(offline_callback,before):
    p,calls,files,manifest,Run=offline_callback
    for unit,value in zip((p.APP,p.UPDATER),before):manifest['files']['/etc/systemd/system/'+unit]['before_sha256']=value
    run=Run();p.execute(Path('/synthetic/manifest.json'),run)
    assert all(proof['prior'] for _,proof in run.proofs[-2:])
    assert [proof['definition'] for _,proof in run.proofs[-2:]]==list(before)
    assert ('/usr/bin/systemctl','disable',p.APP,p.UPDATER) in calls
    first_delete=next(i for i,c in enumerate(calls) if c[:3]==('/usr/sbin/nft','delete','table'))
    assert len([c for c in calls[:first_delete] if c[-2:]==('check-stopped',p.UPDATER)])==2
    calls.clear()
    with pytest.raises(p.RollbackError,match='safe rollback not established'):
        p.execute(Path('/synthetic/manifest.json'),Run())
    assert not any(c[0] in {'restore','publish-inhibition'} or c[:3]==('/usr/sbin/nft','delete','table') for c in calls)


def test_offline_stop_join_and_updater_proof_still_precede_restoration(offline_callback):
    p,calls,_,_,Run=offline_callback
    run=Run();waiting,release=threading.Event(),threading.Event();errors=[]
    def blocking(args,**kwargs):
        if args[:3]==['/usr/bin/systemctl','stop',p.APP]:
            assert run.stopped and run.restart
            waiting.set()
            assert release.wait(5)
        return run(args,**kwargs)
    def work():
        try:p.execute(Path('/synthetic/manifest.json'),blocking)
        except BaseException as exc:errors.append(exc)
    thread=threading.Thread(target=work);thread.start()
    try:
        assert waiting.wait(5)
        assert not any(c[0]=='restore' for c in calls)
        assert ('/usr/bin/systemctl','stop',p.UPDATER) not in calls
    finally:release.set();thread.join(5)
    assert not errors and not thread.is_alive()
    first_restore=next(i for i,c in enumerate(calls) if c[0]=='restore')
    first_proof=next(i for i,c in enumerate(calls) if c[-2:]==('check-stopped',p.APP))
    assert first_proof<first_restore
    updater_proof=next(i for i,c in enumerate(calls) if c[-2:]==('check-stopped',p.UPDATER))
    assert all(i>updater_proof for i,c in enumerate(calls) if c[0]=='restore' and c[1]!=p.DROPIN)


@pytest.fixture
def runtime_tree(tmp_path,monkeypatch):
    """Root custody is synthetic; atomic filesystem publication is real."""
    root=tmp_path/'run/systemd/system';root.mkdir(parents=True)
    monkeypatch.setattr(rollback_control,'RUNTIME',root)
    gate=tmp_path/'etc/systemd/system/polymind-network.service.d/polymind-containment.conf'
    gate.parent.parent.mkdir(parents=True)
    monkeypatch.setattr(rollback_control,'UPDATER_GATE',gate)
    original=Path.lstat
    def root_lstat(path):
        info=original(path);values=list(info);values[4]=values[5]=0
        if path==Path('/tmp'):values[0]=stat.S_IFDIR|0o755
        return os.stat_result(values)
    monkeypatch.setattr(Path,'lstat',root_lstat)
    return root


def test_atomic_runtime_dropins_and_marker_lifetime(runtime_tree,tmp_path):
    p=rollback_control
    p.runtime_inhibition();p.runtime_inhibition()
    assert p.INHIBIT_RAW==containment.INHIBIT_RAW
    assert p.UPDATER_GATE_RAW==containment.UPDATER_GATE_RAW
    assert p.UPDATER_GATE.read_bytes()==p.UPDATER_GATE_RAW
    for unit in (p.APP,p.UPDATER):
        target=runtime_tree/(unit+'.d')/p.INHIBIT_NAME
        assert target.read_bytes()==p.INHIBIT_RAW and stat.S_IMODE(target.stat().st_mode)==0o644
        assert target.stat().st_nlink==1
        assert not list(target.parent.glob('.polymind-inhibit-*'))
    # Model callback successful/failed/timeout cleanup of its RuntimeDirectory.
    marker=tmp_path/'var/lib/polymind-network-rollback/containment/state.json'
    marker.parent.mkdir(parents=True);marker.write_text('persistent sealed state')
    for _outcome in ('success','failure','timeout'):
        callback=tmp_path/'run/polymind-network-rollback';callback.mkdir()
        (callback/'lock').write_text('fixture');shutil.rmtree(callback)
        assert marker.exists()
        assert (runtime_tree/(p.APP+'.d')/p.INHIBIT_NAME).exists()
    assert str(containment.INHIBIT_MARKER).startswith('/var/lib/')
    assert not str(containment.INHIBIT_MARKER).startswith(str(p.LOCK.parent)+'/')


@pytest.mark.parametrize('fault',['foreign','symlink','writable-parent'])
def test_foreign_runtime_inhibition_never_overwritten(runtime_tree,fault):
    p=rollback_control
    directory=runtime_tree/(p.APP+'.d');directory.mkdir()
    target=directory/p.INHIBIT_NAME
    if fault=='foreign':target.write_text('[Service]\nRestart=always\n')
    if fault=='symlink':target.symlink_to('/dev/null')
    if fault=='writable-parent':directory.chmod(0o777)
    before=target.readlink() if target.is_symlink() else target.read_bytes() if target.exists() else None
    with pytest.raises(p.RollbackError):p.runtime_inhibition()
    after=target.readlink() if target.is_symlink() else target.read_bytes() if target.exists() else None
    assert before==after


def test_runner_deadline_and_join_timeout_clipping(monkeypatch):
    p=rollback_control
    clock=[100.0];monkeypatch.setattr(p.time,'monotonic',lambda:clock[0])
    run=p.Runner();seen=[]
    def operation(*args,**kwargs):seen.append(kwargs['timeout']);return subprocess.CompletedProcess(args,0,stdout='')
    monkeypatch.setattr(p.subprocess,'run',operation)
    clock[0]=277
    run(['/usr/bin/systemctl','stop',p.APP],timeout=60)
    assert seen==[2]
    clock[0]=280
    with pytest.raises(p.RollbackError):run(['/must/not/execute'])
    assert seen==[2]


def test_negative_control_runtime_mask_success_is_not_effective_inhibition(tmp_path,monkeypatch):
    binary=shutil.which('systemctl')
    if binary is None:pytest.skip('systemctl unavailable; isolated --root precedence check only')
    for directory in ('etc/systemd/system','run/systemd/system','usr/lib/systemd/system'):
        (tmp_path/directory).mkdir(parents=True)
    unit=tmp_path/'etc/systemd/system'/containment.UPDATER
    unit.write_text('[Service]\nType=oneshot\nExecStart=/usr/bin/true\n')
    def command(*args):
        return subprocess.run([binary,'--root='+str(tmp_path),*args],capture_output=True,text=True,timeout=8)
    mask=command('mask','--runtime',containment.UPDATER)
    assert mask.returncode==0  # Old assumption would claim inhibition here.
    state=command('is-enabled',containment.UPDATER)
    assert state.stdout.strip()=='static'  # The /etc definition still wins.
    monkeypatch.setattr(containment,'SYSTEM',unit.parent)
    monkeypatch.setattr(containment,'RUNTIME',tmp_path/'run/systemd/system')
    gate=unit.parent/(containment.UPDATER+'.d')/'polymind-containment.conf'
    gate.parent.mkdir();gate.write_bytes(containment.UPDATER_GATE_RAW)
    monkeypatch.setattr(containment,'UPDATER_GATE',gate)
    monkeypatch.setattr(containment,'trusted',lambda path,mode=0o600:Path(path).read_bytes())
    data={'LoadState':'loaded','FragmentPath':str(unit),'DropInPaths':'',
          'Restart':'on-failure','NeedDaemonReload':'no','SuccessExitStatus':''}
    with pytest.raises(containment.ContainmentError):containment.effective_inhibition(containment.UPDATER,data)
    unit.unlink()
    assert command('is-enabled',containment.UPDATER).stdout.strip()=='masked-runtime'
