"""Independent root-only rollback. Never starts the application or restores vendor rules.

Install the reviewed callback and private snapshot manifest before arming the timer.
Only fixed PolyMind files and the owned nft table are eligible for restoration.
"""
import argparse
import ctypes
import fcntl
import hashlib
import json
import os
import re
import stat
import subprocess
import time
import types
from contextlib import contextmanager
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
SYSTEM = Path('/etc/systemd/system')
INHIBIT_NAME = '99-polymind-rollback.conf'
INHIBIT_RAW = (b'[Unit]\nConditionPathExists=!/var/lib/polymind-network-rollback/containment/state.json\n'
               b'[Service]\nRestart=no\n')
UPDATER_GATE = Path('/etc/systemd/system/polymind-network.service.d/polymind-containment.conf')
UPDATER_GATE_RAW = (b'[Service]\nExecCondition=\nSuccessExitStatus=\nExecCondition=/usr/bin/python3 -I '
                    b'/usr/local/lib/polymind/network_containment.py admission-condition\nRestart=no\n')
APPROVAL = Path('/etc/polymind/recovery-approval.json')
NEXT = Path('/etc/polymind/recovery-next')
ENTRIES = Path('/var/lib/polymind-network-rollback/recovery-entry')
PREVIOUS_CANDIDATE = Path('/usr/local/lib/polymind/recovery-candidate')
RECOVERY_FIELDS = {'version', 'id', 'boot_id', 'seal_sha256', 'manifest_sha256',
                   'helper_sha256', 'callback_sha256', 'valid_from', 'valid_until',
                   'approval_reference', 'mode'}
_LOCK_CHECK = None
_PINNED_LOCKS = []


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
        if _LOCK_CHECK is not None:
            _LOCK_CHECK()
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
        target = str(SYSTEM/unit)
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
        target = str(SYSTEM/unit)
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


def _owned(info, mode):
    return (info.st_uid == 0 and info.st_gid == 0 and stat.S_IMODE(info.st_mode) == mode)


def _private_parent(path, info):
    path = Path(path)
    if path == APPROVAL:
        if not path.is_absolute() or '..' in path.parts or path.anchor != '/':
            raise RollbackError('ambiguous fixed recovery approval')
        return (stat.S_ISDIR(info.st_mode) and info.st_uid == 0 and
                info.st_gid == 10001 and stat.S_IMODE(info.st_mode) == 0o700)
    return _owned(info, 0o700)


def _directory(path):
    for parent in (Path(path), *Path(path).parents):
        info = parent.lstat()
        if not stat.S_ISDIR(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o022:
            raise RollbackError('recovery directory custody')
    return Path(path).lstat()


def _dir_fd(path):
    """Walk every directory component without following a symlink."""
    path = Path(path)
    if not path.is_absolute():
        raise RollbackError('absolute recovery directory required')
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    fd = os.open('/', flags)
    try:
        for component in path.parts[1:]:
            info = os.fstat(fd)
            if not stat.S_ISDIR(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o022:
                raise RollbackError('recovery directory descriptor custody')
            following = os.open(component, flags, dir_fd=fd)
            os.close(fd); fd = following
        info, named = os.fstat(fd), _directory(path)
        if (info.st_dev, info.st_ino) != (named.st_dev, named.st_ino):
            raise RollbackError('recovery directory replaced')
        return fd
    except BaseException:
        os.close(fd)
        raise


def _read(path, *, missing=False, mode=0o600, limit=16384):
    """Only final-component ENOENT is absence; bounded stable no-follow read."""
    path = Path(path)
    parent = _directory(path.parent)
    if mode == 0o600 and not _private_parent(path, parent):
        raise RollbackError('recovery private parent custody')
    parent_fd = _dir_fd(path.parent)
    try:
        if mode == 0o600 and not _private_parent(path, os.fstat(parent_fd)):
            raise RollbackError('recovery private parent descriptor custody')
        try:
            fd = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent_fd)
        except FileNotFoundError:
            named = _directory(path.parent)
            if (named.st_dev, named.st_ino) != (parent.st_dev, parent.st_ino):
                raise RollbackError('recovery missing input parent changed')
            if missing:
                return None
            raise
    finally:
        os.close(parent_fd)
    with os.fdopen(fd, 'rb') as stream:
        first = os.fstat(stream.fileno())
        if not stat.S_ISREG(first.st_mode) or not _owned(first, mode) or first.st_nlink != 1:
            raise RollbackError('recovery file custody')
        raw = stream.read(limit + 1)
        identity = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns,
                              s.st_nlink, s.st_mode, s.st_uid, s.st_gid)
        if (len(raw) > limit or len(raw) != first.st_size or
                identity(first) != identity(os.fstat(stream.fileno())) or
                identity(first) != identity(path.lstat())):
            raise RollbackError('recovery input changed')
        named = _directory(path.parent)
        if mode == 0o600 and not _private_parent(path, named):
            raise RollbackError('recovery private parent custody')
        if (parent.st_dev, parent.st_ino) != (named.st_dev, named.st_ino):
            raise RollbackError('recovery input parent changed')
        return raw


def _sync(path):
    fd = _dir_fd(path)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def _write(path, raw):
    _check_lock()
    if len(raw) > 65536:
        raise RollbackError('recovery preservation bound')
    if not _private_parent(path, _directory(path.parent)):
        raise RollbackError('recovery publication parent custody')
    parent_fd = _dir_fd(path.parent)
    try:
        if not _private_parent(path, os.fstat(parent_fd)):
            raise RollbackError('recovery publication parent descriptor custody')
        fd = os.open(path.name, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600, dir_fd=parent_fd)
        with os.fdopen(fd, 'wb') as stream:
            stream.write(raw); stream.flush(); os.fsync(stream.fileno())
        actual, named = os.fstat(parent_fd), _directory(path.parent)
        if (actual.st_dev, actual.st_ino) != (named.st_dev, named.st_ino):
            raise RollbackError('recovery output parent changed')
        _sync(path.parent)
        if _read(path, limit=65536) != raw:
            raise RollbackError('recovery preservation readback')
    finally:
        os.close(parent_fd)


def _rename(source, target):
    """Linux no-clobber rename, including across distinct directories, never EXDEV fallback."""
    _check_lock()
    _directory(source.parent); _directory(target.parent)
    if source == APPROVAL:
        _read(source)  # Revalidate exact fixed file and parent before retirement.
    libc = ctypes.CDLL(None, use_errno=True)
    call = getattr(libc, 'renameat2', None)
    if call is None:
        raise RollbackError('no-clobber rename unavailable')
    call.argtypes = [ctypes.c_int, ctypes.c_char_p, ctypes.c_int, ctypes.c_char_p, ctypes.c_uint]
    call.restype = ctypes.c_int
    a = _dir_fd(source.parent)
    try:
        b = _dir_fd(target.parent)
        try:
            if source == APPROVAL and not _private_parent(source, os.fstat(a)):
                raise RollbackError('recovery retirement parent custody')
            if call(a, os.fsencode(source.name), b, os.fsencode(target.name), 1):
                raise OSError(ctypes.get_errno(), 'recovery no-clobber publication')
            os.fsync(a); os.fsync(b)
        finally:
            os.close(b)
    finally:
        os.close(a)


def _check_lock():
    if _LOCK_CHECK is None:
        raise RollbackError('recovery lock not held')
    _LOCK_CHECK()


@contextmanager
def recovery_lock():
    global _LOCK_CHECK
    if _LOCK_CHECK is not None:
        raise RollbackError('nested recovery lock')
    LOCK.parent.mkdir(mode=0o700, exist_ok=True)
    parent = _directory(LOCK.parent)
    if not _owned(parent, 0o700):
        raise RollbackError('recovery lock directory')
    fd = os.open(LOCK, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    try:
        parent_fd = os.open(LOCK.parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        _PINNED_LOCKS.append(parent_fd)
        pinned_parent = os.fstat(parent_fd)
        if (pinned_parent.st_dev, pinned_parent.st_ino) != (parent.st_dev, parent.st_ino):
            raise RollbackError('recovery lock parent changed')
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode) or not _owned(info, 0o600) or info.st_nlink != 1:
            raise RollbackError('recovery lock custody')
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        def check():
            current, directory = LOCK.lstat(), _directory(LOCK.parent)
            if ((current.st_dev, current.st_ino, current.st_nlink) != (info.st_dev, info.st_ino, 1)
                    or not _owned(current, 0o600) or
                    (directory.st_dev, directory.st_ino) != (parent.st_dev, parent.st_ino)):
                raise RollbackError('recovery lock replaced')
        _LOCK_CHECK = check
        check()
        yield
        check()
    finally:
        _LOCK_CHECK = None
        while _PINNED_LOCKS:
            os.close(_PINNED_LOCKS.pop())
        os.close(fd)


def _json(raw):
    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise RollbackError('duplicate recovery field')
            result[key] = value
        return result
    value = json.loads(raw, object_pairs_hook=pairs)
    if not isinstance(value, dict):
        raise RollbackError('recovery object required')
    return value


def _encoded(value):
    return (json.dumps(value, sort_keys=True) + '\n').encode()


def _candidate(approval_path):
    approved = _json(_read(approval_path))
    candidate = Path(__file__).with_name('network_containment.py')
    raw = trusted(candidate)
    if (len(raw) > 65536 or sha(raw) != approved.get('helper_sha256')
            or sha(trusted(Path(__file__))) != approved.get('callback_sha256')):
        raise RollbackError('unapproved recovery candidate')
    helper = types.ModuleType('reviewed_recovery_helper')
    helper.__file__ = str(candidate)
    exec(compile(raw, str(candidate), 'exec', dont_inherit=True), helper.__dict__)
    return helper


def _bind_state_lock(helper):
    """Detect replacement while using the unchanged helper's lock protocol."""
    global _LOCK_CHECK
    _check_lock()
    outer = _LOCK_CHECK
    directory = helper.DIRECTORY
    first = _directory(directory)
    _read(directory/'lock')
    lock = (directory/'lock').lstat()
    # Keep both objects alive; otherwise unlink/recreate can reuse an inode.
    parent_fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    _PINNED_LOCKS.append(parent_fd)
    lock_fd = os.open(directory/'lock', os.O_RDONLY | os.O_NOFOLLOW)
    _PINNED_LOCKS.append(lock_fd)
    def check():
        outer()
        current, current_lock = _directory(directory), (directory/'lock').lstat()
        if ((current.st_dev, current.st_ino) != (first.st_dev, first.st_ino)
                or not _owned(current, 0o700)
                or (current_lock.st_dev, current_lock.st_ino) != (lock.st_dev, lock.st_ino)
                or not stat.S_ISREG(current_lock.st_mode) or current_lock.st_nlink != 1
                or not _owned(current_lock, 0o600)
                or (os.fstat(lock_fd).st_dev, os.fstat(lock_fd).st_ino) != (lock.st_dev, lock.st_ino)
                or (os.fstat(parent_fd).st_dev, os.fstat(parent_fd).st_ino) != (first.st_dev, first.st_ino)):
            raise RollbackError('containment lock replaced')
    _LOCK_CHECK = check
    check()


def _receipt(binding, mode):
    return {'version': 'phase19-recovered/1', 'id': binding['id'], 'boot_id': binding['boot_id'],
            'approval_sha256': binding['_sha256'], 'manifest_sha256': binding['manifest_sha256'],
            'seal_sha256': binding['seal_sha256'], 'mode': mode}


def _entries(helper, binding):
    """Small per-boot transaction journals, not an alternative receipt reader."""
    base = helper.DIRECTORY.parent
    if ENTRIES.parent != base:
        raise RollbackError('recovery entry location')
    try:
        info = ENTRIES.lstat()
    except FileNotFoundError:
        _directory(base)
        return None
    if not stat.S_ISDIR(info.st_mode) or not _owned(info, 0o700):
        raise RollbackError('recovery entry custody')
    paths = list(ENTRIES.iterdir())
    if not paths:
        raise RollbackError('interrupted recovery entry creation')
    if len(paths) > 64:
        raise RollbackError('recovery history bound')
    found = None
    for directory in paths:
        info = _directory(directory)
        if not _owned(info, 0o700) or not re.fullmatch(r'[0-9a-f]{32}-' + helper.BOOT_PATTERN, directory.name):
            raise RollbackError('recovery entry identity')
        intent = _json(_read(directory/'intent.json'))
        base_fields = {'id', 'boot_id', 'approval_sha256'}
        succession_fields = {'permission_sha256', 'previous_receipt_sha256', 'previous_approval_sha256'}
        if (set(intent) not in (base_fields, base_fields | succession_fields)
                or str(intent.get('id')) + '-' + str(intent.get('boot_id')) != directory.name
                or any(not isinstance(intent[k], str) or not re.fullmatch(r'[0-9a-f]{64}', intent[k])
                       for k in set(intent) - {'id', 'boot_id'})):
            raise RollbackError('recovery journal binding')
        allowed = {'intent.json', 'approval.json', 'permission.json', 'previous-approval.json',
                   'previous-receipt.json', 'previous-helper.py', 'previous-callback.py',
                   'prepared.json', 'executing.json', 'retired-receipt.json', 'receipt.json',
                   'commit.json', 'receipt.publish'}
        if {p.name for p in directory.iterdir()} - allowed:
            raise RollbackError('unexpected recovery journal file')
        for file in directory.iterdir():
            _read(file, limit=65536)
        _archive_check(directory, intent)
        current = intent['id'] == binding['id'] and intent['boot_id'] == binding['boot_id']
        commit = _read(directory/'commit.json', missing=True)
        if commit is None and not current:
            raise RollbackError('interrupted previous recovery')
        if commit is not None:
            proof = _read(directory/'receipt.json')
            if _read(directory/'executing.json') != _read(directory/'intent.json'):
                raise RollbackError('recovery execution marker conflict')
            if _json(commit) != {'receipt_sha256': sha(proof), 'intent_sha256': sha(_read(directory/'intent.json'))}:
                raise RollbackError('recovery commit conflict')
            approved = _json(_read(directory/'approval.json'))
            if (approved.get('id') != intent['id'] or approved.get('boot_id') != intent['boot_id']
                    or _json(proof) != _receipt(dict(approved, _sha256=intent['approval_sha256']), approved['mode'])):
                raise RollbackError('recovery journal receipt mismatch')
        if current:
            found = directory
    return found


def _archive_check(directory, intent):
    if sha(_read(directory/'approval.json')) != intent['approval_sha256']:
        raise RollbackError('recovery archived approval changed')
    if 'previous_receipt_sha256' not in intent:
        return
    old_raw = _read(directory/'previous-receipt.json')
    authority = _read(directory/'previous-approval.json')
    old = _json(authority)
    if (sha(old_raw) != intent['previous_receipt_sha256'] or
            sha(authority) != intent['previous_approval_sha256'] or
            _json(old_raw) != _receipt(dict(old, _sha256=sha(authority)), old['mode']) or
            sha(_read(directory/'permission.json')) != intent['permission_sha256']):
        raise RollbackError('recovery predecessor archive changed')
    for name, key in (('previous-helper.py', 'helper_sha256'), ('previous-callback.py', 'callback_sha256')):
        if sha(_read(directory/name, limit=65536)) != old[key]:
            raise RollbackError('recovery candidate archive changed')


def _previous_pair(old):
    # Only the retained legacy pair or this reviewed pair; no caller paths,
    # unpinned imports or replacement of an existing candidate directory.
    for directory in (PREVIOUS_CANDIDATE, Path(__file__).parent):
        try:
            pair = {name: _read(directory/name, mode=0o644, limit=65536) for name in
                    ('network_containment.py', 'network_rollback.py')}
        except FileNotFoundError:
            continue
        if (sha(pair['network_containment.py']) == old['helper_sha256'] and
                sha(pair['network_rollback.py']) == old['callback_sha256']):
            return pair
    raise RollbackError('previous candidate changed')


def _new_entry(helper, binding, value):
    _check_lock()
    if not ENTRIES.exists():
        ENTRIES.mkdir(mode=0o700); _sync(ENTRIES.parent)
    directory = ENTRIES/(binding['id'] + '-' + binding['boot_id'])
    directory.mkdir(mode=0o700); _sync(ENTRIES)
    _write(directory/'intent.json', _encoded(value))
    return directory


def _entry_absence(helper, run):
    """Denial preparation only: no stop/start, daemon RPC or workload permissions."""
    for unit in (APP, UPDATER, 'docker.service', 'docker.socket', 'containerd.service',
                 ENGAGE, 'polymind-network-rollback.service'):
        data = helper.properties(unit, run)
        if data['Job']:
            raise RollbackError('recovery entry pending job')
        if unit in (APP, UPDATER):
            if (data['ActiveState'], data['SubState']) not in {('inactive', 'dead'), ('failed', 'failed')}:
                raise RollbackError('recovery entry application active')
            if data['MainPID'] != '0' or data['ControlPID'] != '0' or data['ControlGroup'] not in {'', '/system.slice/'+unit}:
                raise RollbackError('recovery entry application tasks')
            permitted = {str(helper.SYSTEM/(unit+'.d')/helper.INHIBIT_NAME),
                         str(helper.APP_GATE if unit == APP else helper.UPDATER_GATE)}
            if set(data['DropInPaths'].split()) - permitted:
                raise RollbackError('recovery entry foreign drop-ins')
            for name in permitted:
                try:
                    raw = helper.trusted(name, 0o644)
                except FileNotFoundError:
                    continue
                expected = (helper.INHIBIT_RAW if name.endswith(helper.INHIBIT_NAME) else
                            helper.UPDATER_GATE_RAW if unit == UPDATER else helper.trusted(helper.APP_GATE, 0o644))
                if raw != expected:
                    raise RollbackError('recovery entry foreign inhibition')
            with helper.CgroupProof(unit, run) as group:
                group.revalidate()
        elif unit != 'containerd.service' or data['ActiveState'] != 'active':
            # A genuinely absent service may have no Slice; this is preliminary
            # absence only, never terminal()/quiet() or an admission proof.
            if data['LoadState'] == 'not-found' and unit in {ENGAGE, 'polymind-network-rollback.service'}:
                if data['MainPID'] != '0' or data['ControlPID'] != '0':
                    raise RollbackError('recovery entry missing unit tasks')
            else:
                helper.terminal(unit, data)
        if unit in {'docker.socket', 'containerd.service'} and data['DropInPaths']:
            raise RollbackError('recovery entry runtime drop-ins')
        if unit == 'docker.service' and set(data['DropInPaths'].split()) - {
                str(helper.DOCKER_GATE), str(helper.SYSTEM/'docker.service.d/polymind-network.conf')}:
            raise RollbackError('recovery entry Docker drop-ins')
    for root in (helper.DOCKER_CONTAINERS, *helper.TASK_ROOTS):
        pending = [root]; count = 0
        while pending:
            run.check()
            path = pending.pop(); count += 1
            if count > 64:
                raise RollbackError('recovery entry storage bound')
            try:
                _directory(path)
            except FileNotFoundError:
                if path == helper.DOCKER_CONTAINERS:
                    raise
                continue
            children = list(path.iterdir())
            if root == helper.DOCKER_CONTAINERS and children:
                raise RollbackError('recovery entry containers')
            pending.extend(children)
    daemon = helper.properties('containerd.service', run)
    allowed = daemon['MainPID'] if (daemon['ActiveState'], daemon['SubState']) == ('active', 'running') else None
    if allowed and (not allowed.isdigit() or allowed == '0' or daemon['ControlPID'] != '0'
                    or daemon['ControlGroup'] != '/system.slice/containerd.service'):
        raise RollbackError('recovery entry daemon identity')
    def processes():
        observed = {}
        helper.initial_namespaces()
        for path in helper.PROC.iterdir():
            run.check()
            if not path.name.isdigit():
                continue
            name = helper.bounded_read(path/'comm').strip()
            ns = helper.pairs(line.split(':', 1) for line in helper.bounded_read(path/'status').splitlines())
            group = helper.bounded_read(path/'cgroup')
            if path.name == allowed:
                if name != 'containerd' or group.strip() != '0::/system.slice/containerd.service':
                    raise RollbackError('recovery entry daemon changed')
            elif re.match(r'^(dockerd|containerd|docker-proxy|runc|crun|conmon|kubelet|nerdctl|buildkit)', name) or re.search('docker|containerd|kubepods', group):
                raise RollbackError('recovery entry workload')
            if ns.get('NSpid', '').split() != [path.name]:
                raise RollbackError('recovery entry namespace')
            observed[path.name] = helper.bounded_read(path/'stat').rsplit(')', 1)[1].split()[19]
        if '1' not in observed or allowed and allowed not in observed:
            raise RollbackError('recovery entry process evidence')
        return observed
    if processes() != processes():
        raise RollbackError('recovery entry process changed')
    helper.guard_exists(run)  # Reject a foreign table before writing intent.


def prepare_recovery(approval_path):
    """Explicit prior-boot, restored/empty predecessor; keep its receipt intact."""
    with recovery_lock():
        # The staged paths are derived only from the actual kernel boot identity.
        boot = Path('/proc/sys/kernel/random/boot_id').read_text().strip()
        if not re.fullmatch(r'[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}', boot):
            raise RollbackError('recovery entry boot')
        core = NEXT/boot/'approval.json'
        if Path(approval_path) != NEXT/boot/'succession.json':
            raise RollbackError('fixed succession approval required')
        helper = _candidate(core)
        _bind_state_lock(helper)
        binding = helper.approval(core, 'phase19-recovery/1', RECOVERY_FIELDS)
        fields = {'version', 'boot_id', 'valid_from', 'valid_until', 'approval_reference',
                  'previous_receipt_sha256', 'previous_approval_sha256', 'next_approval_sha256'}
        permission = helper.approval(approval_path, 'phase19-recovery-succession/1', fields)
        if permission['next_approval_sha256'] != binding['_sha256'] or binding['mode'] != 'pre-docker':
            raise RollbackError('recovery succession binding')
        _entries(helper, binding)
        old_raw = _read(helper.DIRECTORY.parent/'recovered.json')
        old_approval = _read(APPROVAL)
        if ENTRIES.exists() and any(_json(_read(d/'intent.json')).get('previous_receipt_sha256') == sha(old_raw)
                                    for d in ENTRIES.iterdir()):
            raise RollbackError('predecessor already has a successor')
        old = _json(old_approval); receipt = _json(old_raw)
        if (set(old) != RECOVERY_FIELDS or receipt != _receipt(dict(old, _sha256=sha(old_approval)), old['mode'])
                or old['version'] != 'phase19-recovery/1' or old['boot_id'] == boot
                or not re.fullmatch(helper.BOOT_PATTERN, old['boot_id'])
                or old['mode'] != 'pre-docker' or permission['previous_receipt_sha256'] != sha(old_raw)
                or permission['previous_approval_sha256'] != sha(old_approval)
                or old['approval_reference'] == binding['approval_reference']
                or any(old[k] != binding[k] for k in ('id', 'manifest_sha256', 'seal_sha256', 'mode'))):
            raise RollbackError('recovery predecessor conflict')
        if (not re.fullmatch(r'[A-Za-z0-9_-]{1,128}', old['approval_reference']) or
                any(not isinstance(old[k], str) or not re.fullmatch(r'[0-9a-f]{64}', old[k])
                    for k in RECOVERY_FIELDS if k.endswith('_sha256')) or
                any(not isinstance(old[k], str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ', old[k])
                    for k in ('valid_from', 'valid_until'))):
            raise RollbackError('recovery historical authority schema')
        bounds = [helper.datetime.fromisoformat(old[k].replace('Z', '+00:00')).timestamp()
                  for k in ('valid_from', 'valid_until')]
        if not 0 < bounds[1] - bounds[0] <= 9000:
            raise RollbackError('recovery historical authority window')
        if (helper.datetime.fromisoformat(old['valid_until'].replace('Z', '+00:00')).timestamp() > time.time()
                or permission['approval_reference'] == old['approval_reference']):
            raise RollbackError('predecessor approval is not historical')
        # Historical approvals are evidence, not current authority.
        previous_pair = _previous_pair(old)
        path, manifest = helper.recovery_manifest(binding)
        seal_raw = _read(helper.DIRECTORY/'seal.json')
        seal = _json(seal_raw)
        if (set(seal) != {'version','id','program_sha256','docker_gate_sha256','application_gate_sha256','boot_id'}
                or seal['version'] != 'phase19-containment-seal/1'
                or not re.fullmatch(helper.BOOT_PATTERN, seal['boot_id'])
                or sha(seal_raw) != binding['seal_sha256'] or seal['id'] != binding['id']
                or seal['program_sha256'] != manifest['containment_sha256']
                or seal['docker_gate_sha256'] != manifest['docker_gate_sha256']
                or seal['application_gate_sha256'] != manifest['application_gate_sha256']):
            raise RollbackError('recovery seal conflict')
        load(path, recovery=binding, helper=helper)
        if manifest['container_ids'] or any(current(k) != v['before_sha256'] for k, v in manifest['files'].items()):
            raise RollbackError('recovery predecessor not restored')
        if any(manifest['files'][str(helper.SYSTEM/u)]['before_sha256'] is not None for u in (APP, UPDATER)):
            raise RollbackError('recovery entry requires absent app units')
        state = _json(_read(helper.DIRECTORY/'state.json'))
        if state != {'version': 'phase19-containment-state/1', 'id': binding['id'], 'phase': 'stopped'}:
            raise RollbackError('recovery predecessor not stopped')
        run = Runner(recovery=binding, helper=helper.__file__)
        _entry_absence(helper, run)
        intent = dict(id=binding['id'], boot_id=boot, approval_sha256=binding['_sha256'],
                      permission_sha256=permission['_sha256'], previous_receipt_sha256=sha(old_raw),
                      previous_approval_sha256=sha(old_approval))
        directory = _new_entry(helper, binding, intent)  # Durable interruption detection FIRST.
        for name, raw in (('previous-receipt.json', old_raw), ('previous-approval.json', old_approval),
                          ('approval.json', _read(core)), ('permission.json', _read(approval_path))):
            _write(directory/name, raw)
        for name, source in (('previous-helper.py', 'network_containment.py'), ('previous-callback.py', 'network_rollback.py')):
            _write(directory/name, previous_pair[source])
        _archive_check(directory, intent)
        with helper.locked():
            _check_lock()
            if _read(APPROVAL) != old_approval or _read(helper.DIRECTORY.parent/'recovered.json') != old_raw:
                raise RollbackError('recovery predecessor changed')
            if (helper.approval(core, 'phase19-recovery/1', RECOVERY_FIELDS) != binding or
                    helper.approval(approval_path, 'phase19-recovery-succession/1', fields) != permission):
                raise RollbackError('recovery authority changed before preparation')
            load(path, recovery=binding, helper=helper)
            if (helper.recovery_manifest(binding) != (path, manifest) or _previous_pair(old) != previous_pair
                    or _read(helper.DIRECTORY/'seal.json') != seal_raw or
                    _json(_read(helper.DIRECTORY/'state.json')) != state or
                    any(current(k) != v['before_sha256'] for k,v in manifest['files'].items())):
                raise RollbackError('recovery predecessor changed before preparation')
            _entry_absence(helper, run)
            helper.ensure_guard(run)
            # /etc and /var may differ: copies above are durable before this
            # SAME-/etc no-clobber retirement; no cross-device rename fallback.
            _rename(APPROVAL, core.parent/'retired-approval.json')
            _write(APPROVAL, _read(core))
            if helper.recovery_binding() != binding:
                raise RollbackError('recovery authority changed')
            runtime_inhibition()
            run(['/usr/bin/systemctl', 'mask', '--runtime', APP, UPDATER])
            run(['/usr/bin/systemctl', 'daemon-reload'])
        for unit in (APP, UPDATER):
            helper.quiet(unit, run, context=dict(id=binding['id'], boot=boot, definition=None,
                                               prior=False, recovery=binding['_sha256']))
        if (helper.recovery_binding() != binding or
                helper.approval(approval_path, 'phase19-recovery-succession/1', fields) != permission):
            raise RollbackError('recovery preparation changed')
        _write(directory/'prepared.json', _encoded(intent))
        return 'prepared; denial only; predecessor receipt retained'


def _prepared_check(helper, binding, directory, run):
    intent = _json(_read(directory/'intent.json'))
    _archive_check(directory, intent)
    permission_path = NEXT/binding['boot_id']/'succession.json'
    fields = {'version', 'boot_id', 'valid_from', 'valid_until', 'approval_reference',
              'previous_receipt_sha256', 'previous_approval_sha256', 'next_approval_sha256'}
    permission = helper.approval(permission_path, 'phase19-recovery-succession/1', fields)
    if (permission['_sha256'] != intent['permission_sha256'] or
            permission['next_approval_sha256'] != binding['_sha256'] or
            permission['previous_receipt_sha256'] != intent['previous_receipt_sha256'] or
            permission['previous_approval_sha256'] != intent['previous_approval_sha256'] or
            _read(NEXT/binding['boot_id']/'approval.json') != _read(APPROVAL)):
        raise RollbackError('recovery succession authority changed')
    if not helper.guard_exists(run):
        raise RollbackError('recovery guard unavailable')
    for unit in (APP, UPDATER):
        helper.quiet(unit, run, context=dict(id=binding['id'], boot=binding['boot_id'], definition=None,
                                           prior=False, recovery=binding['_sha256']))
    helper.pre_docker(dict(id=binding['id'], boot=binding['boot_id'], definition=None,
                          prior=False, recovery=binding['_sha256']), run)


def _recover(approval_path):
    """Supervised candidate pair; original canonical controls/seal stay retained."""
    if Path(approval_path) != APPROVAL:
        raise RollbackError('fixed recovery approval required')
    helper = _candidate(approval_path)
    _bind_state_lock(helper)
    candidate = Path(helper.__file__)
    binding = helper.recovery_binding()
    path, _ = helper.recovery_manifest(binding)
    runner = Runner(recovery=binding, helper=str(candidate))
    load(path, recovery=binding, helper=helper)  # Validate BEFORE intent or lifecycle effects.
    target = helper.DIRECTORY.parent/'recovered.json'
    expected = _encoded(_receipt(binding, binding['mode']))
    old = _read(target, missing=True)
    directory = _entries(helper, binding)
    if old == expected:
        raise RollbackError('recovery already complete; do not replay')
    if old is not None:
        if directory is None or _read(directory/'prepared.json', missing=True) is None:
            raise RollbackError('recovery receipt conflict')
        intent = _json(_read(directory/'intent.json'))
        if (intent['approval_sha256'] != binding['_sha256'] or intent['previous_receipt_sha256'] != sha(old)
                or _read(directory/'previous-receipt.json') != old
                or _read(directory/'approval.json') != _read(APPROVAL)
                or _read(directory/'prepared.json') != _read(directory/'intent.json')
                or _read(directory/'executing.json', missing=True) is not None):
            raise RollbackError('interrupted or changed recovery')
        _prepared_check(helper, binding, directory, runner)
        _write(directory/'executing.json', _encoded(intent))
        with helper.locked():
            if (helper.recovery_binding() != binding or not helper.guard_exists()
                    or _read(target) != old or _read(APPROVAL) != _read(directory/'approval.json')):
                raise RollbackError('recovery preparation unavailable')
            _archive_check(directory, intent)
            _rename(target, directory/'retired-receipt.json')
    else:
        if directory is not None:
            raise RollbackError('interrupted recovery; no automatic replay')
        # Any earlier transaction for this deployment makes disappearance an
        # interruption, not first use. Unrelated completed deployments stay valid.
        if ENTRIES.exists() and any(_json(_read(d/'intent.json'))['id'] == binding['id'] for d in ENTRIES.iterdir()):
            raise RollbackError('missing recovery receipt after transaction')
        directory = _new_entry(helper, binding, dict(id=binding['id'], boot_id=binding['boot_id'],
                                                    approval_sha256=binding['_sha256']))
        _write(directory/'approval.json', _read(APPROVAL))
        _write(directory/'executing.json', _read(directory/'intent.json'))
    mode = execute(path, runner, recovery=binding, helper=helper)
    if helper.recovery_binding() != binding:
        raise RollbackError('recovery approval changed')
    if mode != binding['mode']:
        raise RollbackError('recovery mode changed')
    intent = _json(_read(directory/'intent.json'))
    if 'previous_receipt_sha256' in intent:
        _prepared_check(helper, binding, directory, runner)
    raw = _encoded(_receipt(binding, mode))
    with helper.locked():
        if helper.recovery_binding() != binding or not helper.guard_exists():
            raise RollbackError('recovery commit changed')
        _write(directory/'receipt.json', raw)
        _write(directory/'commit.json', _encoded({'receipt_sha256': sha(raw),
                                                  'intent_sha256': sha(_read(directory/'intent.json'))}))
        _write(directory/'receipt.publish', raw)
        runner.check()
        if helper.recovery_binding() != binding or not helper.guard_exists():
            raise RollbackError('recovery authority or guard changed before commit')
        _, restored = helper.recovery_manifest(binding)
        if (any(current(k) != v['before_sha256'] for k,v in restored['files'].items())
                or _json(_read(helper.DIRECTORY/'state.json')) != {
                    'version': 'phase19-containment-state/1', 'id': binding['id'], 'phase': 'stopped'}):
            raise RollbackError('recovery restoration changed before commit')
        _archive_check(directory, intent)
        if _read(directory/'receipt.publish') != raw:
            raise RollbackError('recovery publication changed')
        _rename(directory/'receipt.publish', target)  # Last publication: never partial fixed-path JSON.
    return mode


def recover(approval_path):
    with recovery_lock():
        return _recover(approval_path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "run", "recover", "prepare-recovery"))
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    if os.geteuid() != 0:
        raise SystemExit("rollback: root custody required")
    try:
        if args.action == 'prepare-recovery':
            print('rollback: ' + prepare_recovery(args.manifest))
        elif args.action == 'recover':
            # Same fixed lock as the ordinary callback. Never race catch-up.
            mode = recover(args.manifest)
            print('rollback: recovered; mode=' + mode + '; admission remains closed')
        elif args.action == "check":
            load(args.manifest)
            print("rollback: local snapshot check passed")
        else:
            with recovery_lock():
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
