"""Independent root-only rollback. Never starts the application or restores vendor rules.

Install the reviewed callback and private snapshot manifest before arming the timer.
Only fixed PolyMind files and the owned nft table are eligible for restoration.
"""
import argparse
import fcntl
import hashlib
import json
import os
import re
import stat
import subprocess
import time
import types
from pathlib import Path

PROJECT = "polymind19"
TABLE = "polymind19"
MARKER = "PolyMind phase19 IP containment v1"
APP = "polymind.service"
UPDATER = "polymind-network.service"
DROPIN = "/etc/systemd/system/docker.service.d/polymind-network.conf"
TARGETS = {
    DROPIN, "/etc/systemd/system/polymind.service",
    "/etc/systemd/system/polymind-network.service", "/etc/polymind/network-policy.json",
    "/etc/polymind/compose.env", "/opt/polymind/docker-compose.phase19.yml",
}
SETS = {"provider", "api_identity", "ui_identity", "host_https", "host_udp",
        "api_binding", "ui_binding", "api_return", "ui_return", "gateway"}
APP_SETS = SETS - {"host_https", "host_udp"}
CONTAINMENT = "/usr/local/lib/polymind/network_containment.py"
ENGAGE = "polymind-containment-engage.service"
PERSISTENT_CONTROLS = {
    CONTAINMENT: "containment_sha256",
    "/etc/systemd/system/polymind-containment-engage.service": "containment_service_sha256",
    "/etc/systemd/system/docker.service.d/polymind-containment.conf": "docker_gate_sha256",
    "/etc/systemd/system/polymind.service.d/polymind-containment.conf": "application_gate_sha256",
}
LOCK = Path("/run/polymind-network-rollback/lock")
LIMIT = 1024 * 1024
RUNTIME = Path('/run/systemd/system')
INHIBIT_NAME = '99-polymind-rollback.conf'
INHIBIT_RAW = (b'[Unit]\nConditionPathExists=!/var/lib/polymind-network-rollback/containment/state.json\n'
               b'[Service]\nRestart=no\n')
UPDATER_GATE = Path('/etc/systemd/system/polymind-network.service.d/polymind-containment.conf')
UPDATER_GATE_RAW = (b'[Service]\nExecCondition=\nSuccessExitStatus=\nExecCondition=/usr/bin/python3 -I '
                    b'/usr/local/lib/polymind/network_containment.py admission-condition\nRestart=no\n')


class RollbackError(ValueError):
    """Leave enforcement installed and require independent recovery."""


def sha(data):
    return hashlib.sha256(data).hexdigest()


def trusted(path, *, private=False):
    path = Path(path)
    for parent in path.parents:
        s = parent.lstat()
        if not stat.S_ISDIR(s.st_mode) or s.st_uid != 0 or s.st_mode & 0o022:
            raise RollbackError("untrusted parent")
    s = path.lstat()
    if not stat.S_ISREG(s.st_mode) or s.st_uid != 0 or s.st_gid != 0 or s.st_nlink != 1 or s.st_mode & 0o022:
        raise RollbackError("untrusted file")
    if private and (stat.S_IMODE(s.st_mode) != 0o600 or stat.S_IMODE(path.parent.stat().st_mode) != 0o700):
        raise RollbackError("private custody required")
    if s.st_size > LIMIT:
        raise RollbackError("oversized input")
    return path.read_bytes()


def current(path):
    path = Path(path)
    if path.is_symlink():
        raise RollbackError("symlink target")
    return sha(trusted(path)) if path.exists() else None


def load(path, *, recovery=None, helper=None):
    path = Path(path)
    data = json.loads(trusted(path, private=True))
    if data.get("version") != "phase19-rollback/2" or set(data["files"]) != TARGETS:
        raise RollbackError("manifest inventory")
    if not re.fullmatch(r"[0-9a-f]{32}", data["containment_id"]):
        raise RollbackError("containment identity")
    for name, key in PERSISTENT_CONTROLS.items():
        raw = (helper.retained_input(name, data[key]) if recovery is not None and name == CONTAINMENT
               else trusted(name))
        if sha(raw) != data[key]:
            raise RollbackError("persistent control identity")
    seal = json.loads(trusted('/var/lib/polymind-network-rollback/containment/seal.json', private=True))
    if seal['id'] != data['containment_id']:
        raise RollbackError('containment belongs to another deployment')
    callback = (helper.retained_input('/usr/local/lib/polymind/network_rollback.py', data['callback_sha256'])
                if recovery is not None else trusted(Path(__file__)))
    if sha(callback) != data["callback_sha256"]:
        raise RollbackError("callback identity")
    ids = data["container_ids"]
    if not isinstance(ids, list) or len(ids) > 32 or any(not re.fullmatch(r"[0-9a-f]{64}", n) for n in ids):
        raise RollbackError("container identities")
    for target, entry in data["files"].items():
        if not re.fullmatch(r"[0-9a-f]{64}", entry["installed_sha256"]):
            raise RollbackError("unreviewed installation")
        before = entry["before_sha256"]
        if before is not None:
            if not re.fullmatch(r"[0-9a-f]{64}", before) or entry["before_mode"] not in (0o600, 0o644):
                raise RollbackError("snapshot metadata")
            if not re.fullmatch(r"before-[0-9]+", entry["snapshot"]):
                raise RollbackError("snapshot location")
            if sha(trusted(path.parent / entry["snapshot"], private=True)) != before:
                raise RollbackError("snapshot identity")
        elif entry["snapshot"] is not None or entry["before_mode"] is not None:
            raise RollbackError("absent snapshot")
        if current(target) not in {entry["installed_sha256"], before}:
            raise RollbackError("unexpected current file")
    # This first-install rollback must detach the new Docker dependency.
    if data["files"][DROPIN]["before_sha256"] is not None:
        raise RollbackError("existing guard dependency needs separate review")
    snapshots = data["audit_snapshots"]
    if set(snapshots) != {"nft-before.json", "iptables-before.rules", "ip6tables-before.rules"}:
        raise RollbackError("audit snapshot inventory")
    for name, digest in snapshots.items():
        if sha(trusted(path.parent / name, private=True)) != digest:
            raise RollbackError("audit snapshot identity")
    return data


class Runner:
    def __init__(self, *, recovery=None, helper=None):
        self.deadline = time.monotonic() + 180
        self.recovery, self.helper = recovery, helper

    def __call__(self, args, *, data=None, timeout=8, allow_failure=False):
        remaining = self.check()
        if self.recovery is not None:
            if args == ['/usr/bin/systemctl', 'start', ENGAGE]:
                args = ['/usr/bin/python3', '-I', self.helper, '--recovery', 'engage']
            elif args[:3] == ['/usr/bin/python3', '-I', CONTAINMENT]:
                args = ['/usr/bin/python3', '-I', self.helper, '--recovery', *args[3:]]
        if args[0] == "/usr/bin/docker":
            args = [args[0], "--host=unix:///var/run/docker.sock",
                    "--config=/var/lib/polymind-network-rollback/docker-client", *args[1:]]
        result = subprocess.run(args, input=data, text=True, capture_output=True, check=False,
                                timeout=min(timeout, remaining - 1))
        if len(result.stdout) > LIMIT or (result.returncode and not allow_failure):
            error = RollbackError("local operation failed")
            error.returncode = result.returncode
            child = re.search(r'\bstage=([a-z-]{1,48}) reason=([A-Z_]{1,64})\b', result.stderr[:1024])
            if child:
                error.child_stage, error.reason = child.groups()
            raise error
        return result.stdout

    def check(self):
        remaining = self.deadline - time.monotonic()
        if remaining <= 1:
            raise RollbackError("execution deadline")
        return remaining


def table(run):
    data = json.loads(run(["/usr/sbin/nft", "-j", "list", "tables"]))
    if not any(t.get("table", {}).get("family") == "inet" and t["table"].get("name") == TABLE
               for t in data["nftables"]):
        return None
    data = json.loads(run(["/usr/sbin/nft", "-j", "list", "table", "inet", TABLE]))
    headers = [x["table"] for x in data["nftables"] if "table" in x]
    if len(headers) != 1 or headers[0].get("comment") != MARKER:
        raise RollbackError("table ownership")
    sets = {x["set"]["name"] for x in data["nftables"] if "set" in x}
    if not sets <= SETS:
        raise RollbackError("unexpected owned sets")
    return sets


def withdraw(run):
    sets = table(run)
    if sets:
        run(["/usr/sbin/nft", "-f", "-"], data="".join(
            f"flush set inet {TABLE} {name}\n" for name in sorted(sets & APP_SETS)))
    return sets is not None


def restore(path, manifest, directory):
    entry = manifest["files"][path]
    before = entry["before_sha256"]
    state = current(path)
    if state == before:
        return
    if state != entry["installed_sha256"]:
        raise RollbackError("restore conflict")
    target = Path(path)
    if before is None:
        target.unlink()
    else:
        raw = trusted(directory / entry["snapshot"], private=True)
        if sha(raw) != before:
            raise RollbackError("snapshot changed")
        temporary = target.parent / (".polymind-restore-" + str(os.getpid()))
        fd = os.open(temporary, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, entry["before_mode"])
        try:
            with os.fdopen(fd, "wb") as stream:
                os.fchmod(stream.fileno(), entry["before_mode"])
                stream.write(raw)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, target)
        finally:
            temporary.unlink(missing_ok=True)
    fd = os.open(target.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def ids(text):
    values = text.split()
    if len(values) > 256 or any(not re.fullmatch(r"[0-9a-f]{64}", value) for value in values):
        raise RollbackError("ambiguous container inventory")
    return set(values)


def project_ids(run):
    return ids(run(["/usr/bin/docker", "ps", "-aq", "--no-trunc", "--filter",
                    "label=com.docker.compose.project=" + PROJECT]))


def inspect(run, cid):
    fmt = ('{"project":{{json (index .Config.Labels "com.docker.compose.project")}},'
           '"running":{{json .State.Running}},"restarting":{{json .State.Restarting}},"pid":{{json .State.Pid}},'
           '"restart_policy":{{json .HostConfig.RestartPolicy.Name}}}')
    state = json.loads(run(["/usr/bin/docker", "inspect", "--format", fmt, cid]))
    if state["project"] != PROJECT:
        raise RollbackError("container ownership")
    return state


def service_stopped(run, unit, context=None):
    args = ["/usr/bin/python3", "-I", CONTAINMENT]
    if context is not None:
        args.append('--context-stdin')
    result = run([*args, "check-stopped", unit],
                 data=None if context is None else json.dumps(context), timeout=15)
    if result.strip() != "stopped":
        raise RollbackError("service stop not established")


def runtime_inhibition():
    """Publish exact drop-ins without replacing any pre-existing foreign file.

    The marker is the already sealed persistent state file. No new state/seal
    field, runtime-directory lifetime dependency or sandbox write path is needed.
    """
    targets = [(RUNTIME/(unit + '.d')/INHIBIT_NAME, INHIBIT_RAW) for unit in (APP, UPDATER)]
    # Survives restoration of a loaded original updater and subsequent reboot.
    # Exact generated bytes are bound by the reviewed callback and sealed helper;
    # this gate is deliberately outside TARGETS, like the existing app/Docker gates.
    targets.append((UPDATER_GATE, UPDATER_GATE_RAW))
    for target, raw in targets:
        directory = target.parent
        directory.mkdir(mode=0o755, exist_ok=True)
        for parent in (directory, *directory.parents):
            info = parent.lstat()
            if not stat.S_ISDIR(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o022:
                raise RollbackError('inhibition directory custody')
        if target.is_symlink():
            raise RollbackError('inhibition symlink')
        if target.exists():
            if trusted(target) != raw or stat.S_IMODE(target.stat().st_mode) != 0o644:
                raise RollbackError('foreign inhibition drop-in')
            continue
        temporary = directory/('.polymind-inhibit-' + str(os.getpid()))
        fd = os.open(temporary, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o644)
        try:
            with os.fdopen(fd, 'wb') as stream:
                os.fchmod(stream.fileno(), 0o644)
                stream.write(raw)
                stream.flush()
                os.fsync(stream.fileno())
            os.link(temporary, target, follow_symlinks=False)  # Atomic, no overwrite.
        finally:
            temporary.unlink(missing_ok=True)
        fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)


def verify_inhibition(run, contexts):
    for unit in (APP, UPDATER):
        result = run(['/usr/bin/python3', '-I', CONTAINMENT, '--context-stdin',
                      'check-inhibited', unit], data=json.dumps(contexts[unit]), timeout=15)
        if result.strip() != 'inhibited':
            raise RollbackError('effective inhibition not established')


def rollback(manifest, directory, run):
    # PID1 owns this separate job: killing the caller does not cancel it. A
    # successful return includes durable intent and acknowledged kernel denial.
    run(["/usr/bin/systemctl", "start", ENGAGE], timeout=35)
    phase = run(["/usr/bin/python3", "-I", CONTAINMENT, "reconcile"], timeout=15).strip()
    if phase not in {"active", "stopped"}:
        raise RollbackError("containment not established")
    withdraw(run)
    # A repeat after approved unit restoration has no in-memory preceding proof.
    # Refuse without recreating definitions or removing either firewall barrier.
    boot = Path('/proc/sys/kernel/random/boot_id').read_text().strip()
    if not re.fullmatch(r'[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}', boot):
        raise RollbackError('boot identity')
    contexts = {}
    recovery = getattr(run, 'recovery', None)
    for unit in (APP, UPDATER):
        target = '/etc/systemd/system/' + unit
        expected = manifest['files'][target]['installed_sha256']
        actual = current(target)
        if actual != expected and (recovery is None or actual != manifest['files'][target]['before_sha256']):
            raise RollbackError('restored unit requires supervised recovery; no prior transaction proof')
        contexts[unit] = {'id': manifest['containment_id'], 'boot': boot,
                          'definition': actual, 'prior': False}
        if recovery is not None:
            contexts[unit]['recovery'] = recovery['_sha256']
    if isinstance(run, Runner):
        run.check()
    runtime_inhibition()
    if isinstance(run, Runner):
        run.check()
    run(["/usr/bin/systemctl", "mask", "--runtime", APP, UPDATER])
    installed = [unit for unit in (APP, UPDATER) if contexts[unit]['definition'] is not None]
    if installed:
        run(["/usr/bin/systemctl", "disable", *installed])
    run(["/usr/bin/systemctl", "daemon-reload"])
    verify_inhibition(run, contexts)
    run(["/usr/bin/systemctl", "stop", "--no-block", APP])
    # A missing local daemon cannot establish stop state, especially with live
    # restore. Leave its guard dependency intact and fail closed in that case.
    docker = run(['/usr/bin/systemctl', 'show', 'docker.service', '--property=ActiveState,SubState']).strip()
    rows = [line.split('=', 1) for line in docker.splitlines()]
    if len(rows) != 2 or any(len(row) != 2 for row in rows) or set(row[0] for row in rows) != {'ActiveState', 'SubState'}:
        raise RollbackError('Docker lifecycle unavailable')
    docker = dict(rows)
    lifecycle = (docker['ActiveState'], docker['SubState'])
    early = lifecycle in {('inactive', 'dead'), ('failed', 'failed')}
    if early:
        if manifest['container_ids'] or (recovery is not None and recovery['mode'] != 'pre-docker'):
            raise RollbackError('pre-Docker inventory not established')
        if run(['/usr/bin/python3', '-I', CONTAINMENT, '--context-stdin', 'check-pre-docker'],
               data=json.dumps(contexts[APP]), timeout=15).strip() != 'pre-docker':
            raise RollbackError('pre-Docker proof unavailable')
        selected = set()
    else:
        if lifecycle != ('active', 'running') or (recovery is not None and recovery['mode'] != 'docker'):
            raise RollbackError('Docker lifecycle unavailable')
        run(["/usr/bin/docker", "info", "--format", "{{.ServerVersion}}"])
        all_ids = ids(run(["/usr/bin/docker", "ps", "-aq", "--no-trunc"]))
        selected = project_ids(run) | (set(manifest["container_ids"]) & all_ids)
    for cid in selected:
        inspect(run, cid)
    if selected:
        run(["/usr/bin/docker", "update", "--restart=no", *sorted(selected)])
        run(["/usr/bin/docker", "stop", "--time=90", *sorted(selected)], timeout=95)
    remaining = set() if early else project_ids(run)
    if not remaining <= selected:
        raise RollbackError("workload recreation during rollback")
    all_ids = set() if early else ids(run(["/usr/bin/docker", "ps", "-aq", "--no-trunc"]))
    for cid in (selected | remaining) & all_ids:
        state = inspect(run, cid)
        if state["running"] or state["restarting"] or state["pid"] != 0 or state["restart_policy"] != "no":
            raise RollbackError("workload stop not established")
    # Join the earlier stop job before restoring anything ExecStop can still
    # read. Runner clips this ceiling to the remaining 180-second total budget;
    # it is not a second unconditional 90-second wait. Docker/updater stay up.
    run(["/usr/bin/systemctl", "stop", APP], timeout=60)
    service_stopped(run, APP, contexts[APP])
    contexts[APP]['prior'] = True
    restore(DROPIN, manifest, directory)
    run(["/usr/bin/systemctl", "daemon-reload"])
    verify_inhibition(run, contexts)
    run(["/usr/bin/systemctl", "stop", UPDATER], timeout=20)
    service_stopped(run, UPDATER, contexts[UPDATER])
    contexts[UPDATER]['prior'] = True
    withdraw(run)
    # Restore only reviewed PolyMind files; never replay global firewall snapshots.
    for path in sorted(TARGETS - {DROPIN}):
        restore(path, manifest, directory)
    run(["/usr/bin/systemctl", "daemon-reload"])
    for unit in (APP, UPDATER):
        target = '/etc/systemd/system/' + unit
        before = manifest['files'][target]['before_sha256']
        if current(target) != before:
            raise RollbackError('restored unit identity')
        contexts[unit]['definition'] = before
    verify_inhibition(run, contexts)
    # Recheck after restoration; the independent guard remains even if another
    # workload appeared after the earlier inventory/stop proof.
    if early:
        if run(['/usr/bin/python3', '-I', CONTAINMENT, '--context-stdin', 'check-pre-docker'],
               data=json.dumps(contexts[APP]), timeout=15).strip() != 'pre-docker':
            raise RollbackError('pre-Docker stop proof changed')
    elif project_ids(run) - selected:
        raise RollbackError("workload recreation before completion")
    for cid in (() if early else project_ids(run)):
        state = inspect(run, cid)
        if state["running"] or state["restarting"] or state["pid"] or state["restart_policy"] != "no":
            raise RollbackError("stop proof invalidated")
    service_stopped(run, APP, contexts[APP])
    service_stopped(run, UPDATER, contexts[UPDATER])
    if table(run) is not None:
        run(["/usr/sbin/nft", "delete", "table", "inet", TABLE])
    run(["/usr/bin/python3", "-I", CONTAINMENT, "stopped"])
    return 'pre-docker' if early else 'docker'


def execute(path, run=None, *, recovery=None, helper=None):
    manifest = load(path, recovery=recovery, helper=helper) if recovery else load(path)
    runner = run or Runner()
    try:
        return rollback(manifest, Path(path).parent, runner)
    except (RollbackError, OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        try:
            # Do not cascade through Docker's dependency while application
            # ExecStop may still be using its daemon and configuration files.
            service_stopped(runner, APP)
            runner(["/usr/bin/systemctl", "stop", UPDATER], timeout=20)
        except (RollbackError, OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
            pass
        try:
            withdraw(runner)
        except (RollbackError, OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
            pass  # Existing owned guard is never removed on this error path.
        raise RollbackError("safe rollback not established") from None


def recover(approval_path):
    """Supervised candidate pair; original canonical controls/seal stay retained."""
    if str(approval_path) != '/etc/polymind/recovery-approval.json':
        raise RollbackError('fixed recovery approval required')
    approval_raw = trusted(approval_path, private=True)
    approved = json.loads(approval_raw)
    candidate = Path(__file__).with_name('network_containment.py')
    raw = trusted(candidate)
    if sha(raw) != approved.get('helper_sha256') or sha(trusted(Path(__file__))) != approved.get('callback_sha256'):
        raise RollbackError('unapproved recovery candidate')
    helper = types.ModuleType('reviewed_recovery_helper')
    helper.__file__ = str(candidate)
    exec(compile(raw, str(candidate), 'exec', dont_inherit=True), helper.__dict__)
    binding = helper.recovery_binding()
    path, _ = helper.recovery_manifest(binding)
    runner = Runner(recovery=binding, helper=str(candidate))
    mode = execute(path, runner, recovery=binding, helper=helper)
    if helper.recovery_binding() != binding:
        raise RollbackError('recovery approval changed')
    receipt = {'version': 'phase19-recovered/1', 'id': binding['id'], 'boot_id': binding['boot_id'],
               'approval_sha256': binding['_sha256'], 'manifest_sha256': binding['manifest_sha256'],
               'seal_sha256': binding['seal_sha256'], 'mode': mode}
    target = helper.DIRECTORY.parent/'recovered.json'
    raw = (json.dumps(receipt, sort_keys=True) + '\n').encode()
    if target.exists():
        if trusted(target, private=True) != raw:
            raise RollbackError('recovery receipt conflict')
    else:
        fd = os.open(target, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
        with os.fdopen(fd, 'wb') as stream:
            stream.write(raw); stream.flush(); os.fsync(stream.fileno())
        fd = os.open(target.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    return mode


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "run", "recover"))
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    if os.geteuid() != 0:
        raise SystemExit("rollback: root custody required")
    try:
        if args.action == 'recover':
            # Same fixed lock as the ordinary callback. Never race catch-up.
            LOCK.parent.mkdir(mode=0o700, exist_ok=True)
            info = LOCK.parent.lstat()
            if (not stat.S_ISDIR(info.st_mode) or info.st_uid != 0 or info.st_gid != 0
                    or stat.S_IMODE(info.st_mode) != 0o700):
                raise RollbackError('recovery lock custody')
            fd = os.open(LOCK, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
            with os.fdopen(fd, 'a') as stream:
                info = os.fstat(stream.fileno())
                if info.st_uid != 0 or info.st_gid != 0 or info.st_nlink != 1 or stat.S_IMODE(info.st_mode) != 0o600:
                    raise RollbackError('recovery lock custody')
                fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
                mode = recover(args.manifest)
            print('rollback: recovered; mode=' + mode + '; admission remains closed')
        elif args.action == "check":
            load(args.manifest)
            print("rollback: local snapshot check passed")
        else:
            LOCK.parent.mkdir(mode=0o700, exist_ok=True)
            s = LOCK.parent.lstat()
            if not stat.S_ISDIR(s.st_mode) or s.st_uid != 0 or stat.S_IMODE(s.st_mode) != 0o700:
                raise RollbackError("lock custody")
            fd = os.open(LOCK, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
            with os.fdopen(fd, "a") as stream:
                s = os.fstat(stream.fileno())
                if s.st_uid != 0 or s.st_nlink != 1 or stat.S_IMODE(s.st_mode) != 0o600:
                    raise RollbackError("lock identity")
                fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
                execute(args.manifest)
            print("rollback: complete; application stopped; independent containment retained")
    except (RollbackError, OSError, ValueError, KeyError, TypeError, SyntaxError, IndexError, subprocess.SubprocessError) as error:
        child = getattr(error, 'child_stage', 'request')
        reason = getattr(error, 'reason', 'RECOVERY_REFUSED')
        fields = f'action={args.action} stage={child} reason={reason} type={type(error).__name__}'
        fields += ''.join(f' {k}={getattr(error, k)}' for k in ('errno', 'returncode') if type(getattr(error, k, None)) is int)
        raise SystemExit('rollback: denied; ' + fields + '; retain enforcement and use independent recovery') from None


if __name__ == "__main__":
    main()
