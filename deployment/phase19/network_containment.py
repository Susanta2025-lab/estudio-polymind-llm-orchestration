"""Root-only persistent rollback barrier, separate from the policy updater's table.

Provision ready state explicitly once. Missing state is never an implicit reset.
Rollback completion retains this barrier; retirement requires absent workload
networks, stopped services and blocked Docker admission. No action restarts work.
"""
import argparse
import ctypes
import fcntl
import hashlib
import json
import os
import re
import select
import stat
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path
from datetime import datetime, timezone

DIRECTORY = Path('/var/lib/polymind-network-rollback/containment')
TABLE = 'polymind19_rollback'
MARKER = 'PolyMind independent rollback denial v1'
SERVICE = 'polymind-containment-engage.service'
BOOT_PATTERN = r'[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}'
PROGRAM = '/usr/local/lib/polymind/network_containment.py'
DOCKER_GATE = Path('/etc/systemd/system/docker.service.d/polymind-containment.conf')
APP_GATE = Path('/etc/systemd/system/polymind.service.d/polymind-containment.conf')
APP = 'polymind.service'
UPDATER = 'polymind-network.service'
LOCK_WAIT = 5.0
LOCK_POLL = 0.05
OPERATION_BUDGET = 8.0
RUNTIME = Path('/run/systemd/system')
SYSTEM = Path('/etc/systemd/system')
INHIBIT_NAME = '99-polymind-rollback.conf'
# Already sealed, persistent, and never removed by callback RuntimeDirectory cleanup.
INHIBIT_MARKER = DIRECTORY/'state.json'
INHIBIT_RAW = (f'[Unit]\nConditionPathExists=!{INHIBIT_MARKER}\n'
               '[Service]\nRestart=no\n').encode()
UPDATER_GATE = SYSTEM/(UPDATER + '.d')/'polymind-containment.conf'
UPDATER_GATE_RAW = (b'[Service]\nExecCondition=\nSuccessExitStatus=\nExecCondition=/usr/bin/python3 -I '
                    b'/usr/local/lib/polymind/network_containment.py admission-condition\nRestart=no\n')
BOOTSTRAP = Path('/run/polymind-network/bootstrap.json')
POLICY = Path('/etc/polymind/network-policy.json')
POLICY_PROGRAM = Path('/usr/local/lib/polymind/network_policy.py')
# Reviewed generator identity, transitively bound by this helper's existing seal.
POLICY_PROGRAM_SHA256 = '464e6faef180d845fe4f2b7636e8d6107c28b08f7878fb1817ea13ae9fda37bf'
POLICY_TABLE = 'polymind19'
PROPERTIES = ('Id', 'LoadState', 'ActiveState', 'SubState', 'Job', 'MainPID',
              'ControlPID', 'TasksCurrent', 'ControlGroup', 'Slice', 'InvocationID',
              'FragmentPath', 'DropInPaths', 'Restart', 'NeedDaemonReload', 'SuccessExitStatus')
SOCKET_PROPERTIES = tuple(k for k in PROPERTIES if k not in {'MainPID', 'Restart', 'SuccessExitStatus'})
CGROUP_ROOT = '/sys/fs/cgroup'
RECOVERY_APPROVAL = Path('/etc/polymind/recovery-approval.json')
READMISSION_APPROVAL = Path('/etc/polymind/readmission-approval.json')
STAGE = 'request'
PROC = Path('/proc')
DOCKER_CONTAINERS = Path('/var/lib/docker/containers')
DOCKER_CONFIG = Path('/etc/docker/daemon.json')
TASK_ROOTS = (Path('/run/containerd/io.containerd.runtime.v2.task'), Path('/run/docker/runtime-runc'))


class ContainmentError(ValueError):
    """Keep admission closed and require independent recovery."""


class LockBusy(ContainmentError):
    """Bounded availability failure, not evidence of invalid persistent state."""


class Operations:
    """Bound total external work after acquisition, not eight seconds per nft call.

    Five seconds of lock waiting plus eight of external work fits the helper's
    15-second caller/exit-hook budget. Filesystem failures still fail closed.
    """

    def __init__(self, run):
        self.run, self.deadline = run, None

    def __call__(self, args, *, data=None, timeout=8):
        remaining = self.check()
        return self.run(args, data=data, timeout=min(timeout, remaining))

    def check(self):
        """Filesystem observations share this deadline too; caller bounds wall time."""
        if self.deadline is None:
            self.deadline = time.monotonic() + OPERATION_BUDGET
        remaining = self.deadline - time.monotonic()
        if remaining <= 0:
            raise ContainmentError('local operation budget exhausted')
        return remaining


def command(args, *, data=None, timeout=8):
    result = subprocess.run(args, input=data, text=True, capture_output=True,
                            check=False, timeout=timeout, env={**os.environ, 'TZ': 'UTC', 'LC_ALL': 'C'})
    if result.returncode or len(result.stdout) > 1024 * 1024:
        error = ContainmentError('local operation failed')
        error.returncode = result.returncode
        raise error
    return result.stdout


def trusted(path, mode=0o600):
    path = Path(path)
    for parent in path.parents:
        s = parent.lstat()
        if not stat.S_ISDIR(s.st_mode) or s.st_uid != 0 or s.st_mode & 0o022:
            raise ContainmentError('untrusted parent')
    s = path.lstat()
    if (not stat.S_ISREG(s.st_mode) or s.st_uid != 0 or s.st_gid != 0
            or s.st_nlink != 1 or stat.S_IMODE(s.st_mode) != mode or s.st_size > 65536):
        raise ContainmentError('untrusted file')
    return path.read_bytes()


def pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ContainmentError('duplicate state field')
        result[key] = value
    return result


def decode(raw):
    return json.loads(raw, object_pairs_hook=pairs)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def boot_id():
    value = Path('/proc/sys/kernel/random/boot_id').read_text().strip()
    if not re.fullmatch(BOOT_PATTERN, value):
        raise ContainmentError('boot identity')
    return value


@contextmanager
def locked():
    s = DIRECTORY.lstat()
    if not stat.S_ISDIR(s.st_mode) or s.st_uid != 0 or s.st_gid != 0 or stat.S_IMODE(s.st_mode) != 0o700:
        raise ContainmentError('state directory custody')
    for parent in DIRECTORY.parents:
        s = parent.lstat()
        if not stat.S_ISDIR(s.st_mode) or s.st_uid != 0 or s.st_mode & 0o022:
            raise ContainmentError('state parent custody')
    fd = os.open(DIRECTORY/'lock', os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'a') as stream:
        s = os.fstat(stream.fileno())
        if (not stat.S_ISREG(s.st_mode) or s.st_uid != 0 or s.st_gid != 0
                or s.st_nlink != 1 or stat.S_IMODE(s.st_mode) != 0o600):
            raise ContainmentError('state lock custody')
        deadline = time.monotonic() + LOCK_WAIT
        while True:
            try:
                fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    raise LockBusy('state lock busy; admission unavailable') from None
                time.sleep(min(LOCK_POLL, remaining))
        yield


def sync_directory():
    fd = os.open(DIRECTORY, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)


def write(name, value, *, exclusive=False):
    raw = (json.dumps(value, sort_keys=True, separators=(',', ':')) + '\n').encode()
    target = DIRECTORY/name
    temporary = target if exclusive else DIRECTORY/('pending-' + str(os.getpid()))
    fd = os.open(temporary, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        if not exclusive:
            os.replace(temporary, target)
        sync_directory()
    finally:
        if not exclusive:
            temporary.unlink(missing_ok=True)


def read_state(*, recovery=None):
    if {p.name for p in DIRECTORY.iterdir()} != {'lock', 'seal.json', 'state.json'}:
        raise ContainmentError('partial or unexpected persistent state')
    seal = decode(trusted(DIRECTORY/'seal.json'))
    state = decode(trusted(DIRECTORY/'state.json'))
    keys = {'version', 'id', 'program_sha256', 'docker_gate_sha256', 'application_gate_sha256', 'boot_id'}
    if set(seal) != keys or seal['version'] != 'phase19-containment-seal/1':
        raise ContainmentError('seal schema')
    if not re.fullmatch(r'[0-9a-f]{32}', seal['id']):
        raise ContainmentError('deployment identity')
    if not isinstance(seal['boot_id'], str) or not re.fullmatch(BOOT_PATTERN, seal['boot_id']):
        raise ContainmentError('seal boot identity')
    if not all(re.fullmatch(r'[0-9a-f]{64}', seal[k]) for k in ('program_sha256', 'docker_gate_sha256', 'application_gate_sha256')):
        raise ContainmentError('control identity')
    program = trusted(Path(__file__), 0o644)
    if recovery is not None:
        if recovery_binding() != recovery:
            raise ContainmentError('RECOVERY_CHANGED')
        program = retained_input(PROGRAM, seal['program_sha256'])
    if (seal['program_sha256'] != digest(program)
            or seal['docker_gate_sha256'] != digest(trusted(DOCKER_GATE, 0o644))
            or seal['application_gate_sha256'] != digest(trusted(APP_GATE, 0o644))):
        raise ContainmentError('installed control mismatch')
    if set(state) != {'version', 'id', 'phase'} or state['version'] != 'phase19-containment-state/1':
        raise ContainmentError('state schema')
    if state['id'] != seal['id'] or state['phase'] not in {'ready', 'active', 'stopped', 'retired', 'handoff'}:
        raise ContainmentError('state identity/phase')
    return seal, state


def change(state, phase):
    state = dict(state, phase=phase)
    write('state.json', state)
    return state


def guard_exists(run=command):
    data = decode(run(['/usr/sbin/nft', '-j', 'list', 'tables']))
    if not any(t.get('table', {}).get('family') == 'inet' and t['table'].get('name') == TABLE
               for t in data['nftables']):
        return False
    data = decode(run(['/usr/sbin/nft', '-j', 'list', 'table', 'inet', TABLE]))
    headers = [x['table'] for x in data['nftables'] if 'table' in x]
    if len(headers) != 1 or headers[0].get('comment') != MARKER:
        raise ContainmentError('rollback table ownership')
    if any('set' in x or 'map' in x or 'flowtable' in x for x in data['nftables']):
        raise ContainmentError('unexpected rollback objects')
    if {x['chain']['name'] for x in data['nftables'] if 'chain' in x} - {'forward', 'input'}:
        raise ContainmentError('unexpected rollback chains')
    return True


def guard_rules():
    # Base-chain accept only continues to other base chains. Drop is terminal:
    # later policy accepts cannot undo it. Internal IPv4 shutdown paths survive.
    return f'''add table inet {TABLE}
delete table inet {TABLE}
table inet {TABLE} {{
 comment "{MARKER}"
 chain forward {{
  type filter hook forward priority -50; policy accept;
  iifname "pm19-*" meta nfproto ipv6 drop
  oifname "pm19-*" meta nfproto ipv6 drop
  iifname "pm19-back" oifname "pm19-back" accept
  iifname "pm19-front" oifname "pm19-front" accept
  iifname "pm19-*" drop
  oifname "pm19-*" drop
 }}
 chain input {{
  type filter hook input priority -50; policy accept;
  iifname "pm19-*" drop
 }}
}}
'''


def ensure_guard(run=command):
    guard_exists(run)  # Reject foreign ownership before any mutation.
    run(['/usr/sbin/nft', '-f', '-'], data=guard_rules())
    if not guard_exists(run):
        raise ContainmentError('guard installation not established')


def prepare(manifest, run=command):
    run = Operations(run)
    if stat.S_IMODE(Path(manifest).parent.stat().st_mode) != 0o700:
        raise ContainmentError('private provisioning directory required')
    doc = decode(trusted(manifest))
    if (doc.get('version') != 'phase19-rollback/2'
            or not re.fullmatch(r'[0-9a-f]{32}', doc['containment_id'])
            or doc['containment_sha256'] != digest(trusted(Path(__file__), 0o644))
            or doc['docker_gate_sha256'] != digest(trusted(DOCKER_GATE, 0o644))
            or doc['application_gate_sha256'] != digest(trusted(APP_GATE, 0o644))):
        raise ContainmentError('unreviewed provisioning')
    if not DIRECTORY.exists():
        DIRECTORY.mkdir(mode=0o700)  # Parent must already have protected custody.
    with locked():
        if {p.name for p in DIRECTORY.iterdir()} != {'lock'} or guard_exists(run):
            raise ContainmentError('never overwrite established/partial state')
        seal = {'version': 'phase19-containment-seal/1', 'id': doc['containment_id'],
                    'program_sha256': doc['containment_sha256'], 'docker_gate_sha256': doc['docker_gate_sha256'],
                    'application_gate_sha256': doc['application_gate_sha256'], 'boot_id': boot_id()}
        write('seal.json', seal, exclusive=True)
        write('state.json', {'version': 'phase19-containment-state/1', 'id': seal['id'], 'phase': 'ready'}, exclusive=True)


def reconcile(run=command, *, engage=False, recovery=None):
    run = Operations(run)
    try:
        with locked():
            seal, state = read_state() if recovery is None else read_state(recovery=recovery)
            # Ready is a provisioned, same-boot state, never inferred from absence.
            # Any reboot requires supervised recovery, even before first rollback.
            if ((engage or seal['boot_id'] != boot_id() or guard_exists(run)) and state['phase'] == 'ready'
                    or engage and state['phase'] == 'handoff'):
                state = change(state, 'active')
            if state['phase'] != 'ready':
                ensure_guard(run)
            return state['phase']
    except LockBusy:
        # Ordinary contention never invents rollback intent or grants admission.
        # Explicit rollback cannot be starved by a live reconciler: install the
        # independent barrier even without the state lock, but report failure
        # until durable engagement can be acknowledged by a subsequent retry.
        if engage:
            ensure_guard(run)
        raise
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        # Invalid state cannot authorize admission. Fixed, independently owned
        # denial is safe to restore; unknown nft ownership is never overwritten.
        ensure_guard(run)
        raise ContainmentError('state unavailable; admission denied') from None


def stopped(run=command, *, recovery=None):
    run = Operations(run)
    with locked():
        _, state = read_state() if recovery is None else read_state(recovery=recovery)
        if state['phase'] not in {'active', 'stopped'}:
            raise ContainmentError('no active rollback')
        ensure_guard(run)
        change(state, 'stopped')


def admission_condition(run=command):
    """Read-only ExecCondition: denial exits 1, never 255 or a new engagement."""
    run = Operations(run)
    with locked():
        run.check()
        seal, state = read_state()
        pending = state['phase'] == 'handoff'
        if pending:
            readmission_binding()
        if (seal['boot_id'] != boot_id() or state['phase'] not in {'ready', 'handoff'}
                or guard_exists(run) != pending):
            raise ContainmentError('ADMISSION_UNAVAILABLE')
        run.check()


def pinned_input(path, mode, limit):
    path = Path(path)
    for parent in path.parents:
        info = parent.lstat()
        if not stat.S_ISDIR(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o022:
            raise ContainmentError('UNTRUSTED_BOOTSTRAP_INPUT_PARENT')
    if mode == 0o600 and stat.S_IMODE(path.parent.lstat().st_mode) != 0o700:
        raise ContainmentError('PRIVATE_BOOTSTRAP_INPUT_PARENT_REQUIRED')
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
    try:
        def identity(info):
            if (not stat.S_ISREG(info.st_mode) or info.st_uid != 0 or info.st_gid != 0
                    or info.st_nlink != 1 or stat.S_IMODE(info.st_mode) != mode or info.st_size > limit):
                raise ContainmentError('UNTRUSTED_BOOTSTRAP_INPUT')
            return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)
        first = identity(os.fstat(fd))
        raw = os.read(fd, limit + 1)
        if len(raw) != first[2] or len(raw) > limit or identity(os.fstat(fd)) != first or identity(path.lstat()) != first:
            raise ContainmentError('BOOTSTRAP_INPUT_CHANGED_DURING_READ')
        return raw, first
    finally:
        os.close(fd)


def bootstrap_inputs():
    """Use exactly captured, reviewed installed source as generator authority.

    This is an existing root-custodied host control, not a caller-chosen module.
    Publication/replacement is supported only with containment and writers stopped.
    """
    program = pinned_input(POLICY_PROGRAM, 0o644, 65536)
    if digest(program[0]) != POLICY_PROGRAM_SHA256:
        raise ContainmentError('UNREVIEWED_POLICY_PROGRAM')
    policy = pinned_input(POLICY, 0o600, 32768)
    scope = {'__name__': 'polymind_policy_snapshot', '__file__': str(POLICY_PROGRAM)}
    exec(compile(program[0], str(POLICY_PROGRAM), 'exec', dont_inherit=True), scope)
    if not all(callable(scope.get(name)) for name in ('validate', 'validated_enforcement')):
        raise ContainmentError('UNSUPPORTED_POLICY_PROGRAM')
    doc = scope['validate'](decode(policy[0]))
    return policy, program, doc, scope


def baseline_identity(run, doc, semantics):
    # Stateless omits counter values; terse omits set elements; handles are not requested.
    # Unlike V3 JSON name-only fingerprints, the entire listing is compared with
    # the existing authoritative rules(doc), preserving each chain's rule order.
    observed = run(['/usr/sbin/nft', '-s', '-t', '-y', '-T', 'list', 'table', 'inet', POLICY_TABLE])
    return semantics['validated_enforcement'](doc, observed)


def bootstrap_admission(action, run=command, *, context=None):
    """Bind applied inputs to a validated expected/current kernel baseline."""
    global STAGE
    STAGE = 'bootstrap-' + action
    run = Operations(run)
    with locked():
        run.check()
        seal, state = read_state()
        boot = boot_id()
        pending = state['phase'] == 'handoff'
        if pending:
            readmission_binding()
        if (seal['boot_id'] != boot or state['phase'] not in {'ready', 'handoff'}
                or guard_exists(run) != pending):
            raise ContainmentError('ADMISSION_UNAVAILABLE')
        info = BOOTSTRAP.parent.lstat()
        if (not stat.S_ISDIR(info.st_mode) or not root_owned(info)
                or stat.S_IMODE(info.st_mode) != 0o700):
            raise ContainmentError('BOOTSTRAP_CUSTODY')
        if action == 'clear':
            try:
                trusted(BOOTSTRAP)
            except FileNotFoundError:
                if BOOTSTRAP.is_symlink():
                    raise ContainmentError('BOOTSTRAP_SYMLINK') from None
            else:
                BOOTSTRAP.unlink()
            if boot_id() != boot or read_state() != (seal, state):
                raise ContainmentError('CONTAINMENT_CONTEXT_CHANGED')
            run.check()
            return {'id': seal['id'], 'boot': boot}
        if action not in {'record', 'check'}:
            raise ContainmentError('UNSUPPORTED_BOOTSTRAP_ACTION')
        if action == 'record':
            if (not isinstance(context, dict) or set(context) != {'version','id','boot','policy','program'}
                    or context['version'] != 'phase19-bootstrap-input/1'
                    or context['id'] != seal['id'] or context['boot'] != boot
                    or any(not isinstance(context[k], str) or not re.fullmatch(r'[0-9a-f]{64}', context[k])
                           for k in ('policy', 'program'))):
                raise ContainmentError('UNBOUND_APPLIED_INPUTS')
            if BOOTSTRAP.exists() or BOOTSTRAP.is_symlink():
                raise ContainmentError('BOOTSTRAP_NOT_CLEARED')
        else:
            context = decode(trusted(BOOTSTRAP))
            if (not isinstance(context, dict) or set(context) != {'version','id','boot','policy','program','baseline'}
                    or context['version'] != 'phase19-bootstrap/2'
                    or context['id'] != seal['id'] or context['boot'] != boot):
                raise ContainmentError('STALE_OR_INCOMPATIBLE_BOOTSTRAP')
        STAGE = 'bootstrap-inputs'
        policy, program, doc, semantics = bootstrap_inputs()
        if context['policy'] != digest(policy[0]) or context['program'] != digest(program[0]):
            raise ContainmentError('APPLIED_INPUTS_DO_NOT_MATCH_CURRENT')
        STAGE = 'kernel-correspondence'
        expected = dict(version='phase19-bootstrap/2', id=seal['id'], boot=boot,
                        policy=digest(policy[0]), program=digest(program[0]),
                        baseline=baseline_identity(run, doc, semantics))
        if action == 'check' and context != expected:
            raise ContainmentError('STALE_OR_INCOMPATIBLE_BOOTSTRAP')
        STAGE = 'bootstrap-input-continuity'
        if (pinned_input(POLICY, 0o600, 32768) != policy
                or pinned_input(POLICY_PROGRAM, 0o644, 65536) != program):
            raise ContainmentError('BOOTSTRAP_INPUT_CONTINUITY_CHANGED')
        if boot_id() != boot or read_state() != (seal, state):
            raise ContainmentError('CONTAINMENT_CONTEXT_CHANGED')
        run.check()
        if action == 'record':
            STAGE = 'bootstrap-record-publication'
            # Only positively validated semantics can be published. Any failed
            # publication/budget check removes this attempt's partial record.
            fd = os.open(BOOTSTRAP, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
            try:
                with os.fdopen(fd, 'w') as stream:
                    os.fchmod(stream.fileno(), 0o600)
                    json.dump(expected, stream, sort_keys=True)
                    stream.flush()
                    os.fsync(stream.fileno())
                run.check()
            except BaseException:
                BOOTSTRAP.unlink(missing_ok=True)
                raise


def properties(unit, run):
    fields = SOCKET_PROPERTIES if unit == 'docker.socket' else PROPERTIES
    raw = run(['/usr/bin/systemctl', 'show', unit, '--all',
               '--property=' + ','.join(fields)])
    if len(raw) > 16384:
        raise ContainmentError('UNSUPPORTED_PROPERTIES')
    result = {}
    for line in raw.splitlines():
        if '=' not in line:
            raise ContainmentError('MALFORMED_PROPERTIES')
        key, value = line.split('=', 1)
        if key in result or key not in fields:
            raise ContainmentError('DUPLICATE_OR_UNKNOWN_PROPERTY')
        result[key] = value
    if set(result) != set(fields):
        raise ContainmentError('MISSING_PROPERTIES')
    if result['Id'] != unit:
        raise ContainmentError('UNVERIFIED_SERVICE_IDENTITY')
    if result['InvocationID'] and not re.fullmatch(r'[0-9a-f]{32}', result['InvocationID']):
        raise ContainmentError('MALFORMED_INVOCATION')
    return result


@contextmanager
def proof_context(context, run):
    with locked():
        run.check()
        recovery = recovery_binding() if context is not None and 'recovery' in context else None
        seal, state = read_state() if recovery is None else read_state(recovery=recovery)
        boot = boot_id()
        if ((seal['boot_id'] != boot and recovery is None) or state['phase'] not in {'active', 'stopped'}
                or not guard_exists(run)):
            raise ContainmentError('CONTAINMENT_NOT_ESTABLISHED')
        if context is not None:
            expected_keys = {'id', 'boot', 'definition', 'prior'} | ({'recovery'} if recovery else set())
            if (set(context) != expected_keys
                    or context['id'] != seal['id'] or context['boot'] != boot
                    or type(context['prior']) is not bool
                    or (context['definition'] is not None and not re.fullmatch(
                        r'[0-9a-f]{64}', context['definition']))):
                raise ContainmentError('UNBOUND_RESTORATION_CONTEXT')
            if recovery is not None and context['recovery'] != recovery['_sha256']:
                raise ContainmentError('RECOVERY_CHANGED')
        yield
        observed = read_state() if recovery is None else read_state(recovery=recovery)
        if boot_id() != boot or observed != (seal, state):
            raise ContainmentError('CONTAINMENT_CONTEXT_CHANGED')
        run.check()


def effective_inhibition(unit, data, context=None):
    """Prove loaded inhibition or transaction-bound masked restoration.

    No unreviewed drop-ins are allowed, including global/type/higher-precedence
    overrides. The final non-trigger condition is ANDed with fragment conditions.
    A later reset cannot hide in another accepted drop-in.
    """
    masked = data.get('LoadState') == 'masked'
    # Authority precedes compatibility for masked units, including compound faults.
    if masked and (context is None or context['definition'] is not None
                   or (not context['prior'] and 'recovery' not in context)):
        raise ContainmentError('UNBOUND_MASKED_UNIT')
    if data['NeedDaemonReload'] not in ({'no', 'yes'} if masked else {'no'}):
        raise ContainmentError('CONFIGURATION_NOT_LOADED')
    if unit == UPDATER and data['SuccessExitStatus'] != '':
        raise ContainmentError('UNSAFE_CONDITION_SUCCESS_STATUS')
    if unit == UPDATER and trusted(UPDATER_GATE, 0o644) != UPDATER_GATE_RAW:
        raise ContainmentError('UPDATER_PERSISTENT_GATE_CHANGED')
    fragment = SYSTEM/unit
    if masked:
        # v255 can report a reload recommendation for a mask with retained
        # drop-ins. Prove the mask independently; never infer loaded config from
        # that flag. This path is terminal-only and still needs quiet()'s kernel
        # proof before any shutdown acknowledgement.
        terminal(unit, data)
        # Never infer absence through Path.exists(), which follows symlinks.
        try:
            fragment.lstat()
        except FileNotFoundError:
            pass
        else:
            raise ContainmentError('RESTORED_ABSENCE_NOT_ESTABLISHED')
        mask = RUNTIME/unit
        for parent in mask.parents:
            info = parent.lstat()
            if not stat.S_ISDIR(info.st_mode) or not root_owned(info) or info.st_mode & 0o022:
                raise ContainmentError('UNTRUSTED_MASK_PARENT')
        info = mask.lstat()
        if (not stat.S_ISLNK(info.st_mode) or not root_owned(info)
                or mask.readlink() != Path('/dev/null')
                or data['FragmentPath'] not in {str(mask), '/dev/null'}):
            raise ContainmentError('UNVERIFIED_RUNTIME_MASK')
        identity = ('masked', info.st_dev, info.st_ino)
    else:
        if data['LoadState'] != 'loaded' or data['FragmentPath'] != str(fragment):
            raise ContainmentError('UNEXPECTED_UNIT_DEFINITION')
        mode = stat.S_IMODE(fragment.lstat().st_mode)
        if mode not in {0o600, 0o644}:
            raise ContainmentError('UNSUPPORTED_UNIT_MODE')
        raw = trusted(fragment, mode)
        if context is not None and digest(raw) != context['definition']:
            raise ContainmentError('UNIT_DEFINITION_CHANGED')
        identity = ('loaded', digest(raw))
    dropin = RUNTIME/(unit + '.d')/INHIBIT_NAME
    expected = [str(dropin)]
    if unit == APP:
        expected.append(str(APP_GATE))
    else:
        expected.append(str(UPDATER_GATE))
    paths = data['DropInPaths'].split()
    if len(paths) != len(expected) or set(paths) != set(expected):
        raise ContainmentError('UNVERIFIED_MERGED_DROPINS')
    if trusted(dropin, 0o644) != INHIBIT_RAW or data['Restart'] != 'no':
        raise ContainmentError('INHIBITION_NOT_EFFECTIVE')
    # read_state() in proof_context establishes marker custody/content/phase.
    return (*identity, tuple(sorted(paths)))


def check_inhibited(unit, run, *, context=None):
    if unit not in {APP, UPDATER}:
        raise ContainmentError('UNREVIEWED_SERVICE')
    run = run if isinstance(run, Operations) else Operations(run)
    with proof_context(context, run):
        data = properties(unit, run)
        identity = effective_inhibition(unit, data, context)
        if data['LoadState'] == 'masked':
            last = properties(unit, run)
            if data != last or effective_inhibition(unit, last, context) != identity:
                raise ContainmentError('LIFECYCLE_OR_IDENTITY_CHANGED')
            if context is not None and 'recovery' in context:
                with CgroupProof(unit, run) as group:
                    group.revalidate()
        run.check()


def terminal(unit, data):
    if (data['ActiveState'], data['SubState']) not in {('inactive', 'dead'), ('failed', 'failed')}:
        raise ContainmentError('SERVICE_ACTIVE_OR_NONTERMINAL')
    # systemctl 255 --all renders D-Bus Job=(0, /) as an empty value.
    # Every numeric job ID (including stop jobs) is refused until the join ends.
    if data['Job'] != '':
        raise ContainmentError('PENDING_LIFECYCLE')
    if (unit != 'docker.socket' and data['MainPID'] != '0') or data['ControlPID'] != '0':
        raise ContainmentError('RESIDUAL_TASKS')
    tasks = data['TasksCurrent']
    if tasks not in {'0', '[not set]'}:
        if re.fullmatch(r'[1-9][0-9]*', tasks):
            raise ContainmentError('RESIDUAL_TASKS')
        raise ContainmentError('UNSUPPORTED_ACCOUNTING')
    canonical = '/system.slice/' + unit
    # Masked units may have lost their Slice through approved daemon-reload.
    if data['Slice'] != 'system.slice' and not (data['LoadState'] == 'masked' and data['Slice'] == ''):
        raise ContainmentError('UNVERIFIED_SLICE')
    if data['ControlGroup'] not in {'', canonical}:
        raise ContainmentError('UNVERIFIED_CGROUP_IDENTITY')


def bounded_read(path, limit=65536):
    with open(path, 'rb', buffering=0) as stream:
        raw = stream.read(limit + 1)
    if len(raw) > limit:
        raise ContainmentError('OVERSIZED_KERNEL_EVIDENCE')
    return raw.decode('ascii')


def mount_record(raw):
    cgroup2 = []
    for line in raw.splitlines():
        fields = line.split()
        if len(fields) < 10 or fields.count('-') != 1:
            raise ContainmentError('MALFORMED_MOUNT_EVIDENCE')
        split = fields.index('-')
        if split < 6 or len(fields) < split + 4:
            raise ContainmentError('MALFORMED_MOUNT_EVIDENCE')
        filesystem = fields[split + 1]
        if filesystem == 'cgroup':
            raise ContainmentError('UNSUPPORTED_HYBRID_HIERARCHY')
        if filesystem == 'cgroup2':
            cgroup2.append(fields)
        if fields[4].startswith(CGROUP_ROOT + '/'):
            raise ContainmentError('NESTED_CGROUP_MOUNT')
    if (len(cgroup2) != 1 or cgroup2[0][3:5] != ['/', CGROUP_ROOT]
            or not re.fullmatch(r'[0-9]+:[0-9]+', cgroup2[0][2])):
        raise ContainmentError('UNVERIFIED_CGROUP_MOUNT')
    return (cgroup2[0][0], cgroup2[0][2])


def initial_namespaces():
    """Self-only nsfs evidence: Linux UAPI init_ns_ino, not PID1 ptrace access.

    Dynamic namespace inodes start at 0xf0000000; these reserved initial IDs
    cannot name private PID/cgroup/user namespaces. Unsupported kernels refuse.
    See Linux v7.0 include/uapi/linux/nsfs.h and fs/proc/generic.c.
    """
    for kind, inode, namespace_type in (('pid', 0xeffffffc, 0x20000000),
                                        ('cgroup', 0xeffffffb, 0x02000000),
                                        ('user', 0xeffffffd, 0x10000000)):
        fd = os.open('/proc/self/ns/' + kind, os.O_RDONLY | os.O_CLOEXEC)
        try:
            filesystem_type(fd, 0x6e736673)  # NSFS_MAGIC
            if (os.fstat(fd).st_ino != inode
                    or fcntl.ioctl(fd, 0xb703) != namespace_type):  # NS_GET_NSTYPE
                raise ContainmentError('UNSUPPORTED_NAMESPACE')
        finally:
            os.close(fd)


def namespace_mapping():
    # No /proc/1/ns dereferences: commoncap need not allow access to PID1.
    initial_namespaces()
    fd = os.open('/proc', os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        filesystem_type(fd, 0x9fa0)  # PROC_SUPER_MAGIC
    finally:
        os.close(fd)
    own_raw = bounded_read('/proc/self/mountinfo', 262144)
    proc_mounts = []
    protected = ('/proc/1', '/proc/self', '/proc/' + str(os.getpid()))
    for line in own_raw.splitlines():
        fields = line.split()
        if len(fields) < 10 or fields.count('-') != 1:
            raise ContainmentError('UNSUPPORTED_PROCFS_VIEW')
        split = fields.index('-')
        if fields[4] == '/proc':
            proc_mounts.append((fields[3], fields[split + 1]))
        if any(fields[4] == path or fields[4].startswith(path + '/') for path in protected):
            raise ContainmentError('PROCFS_EVIDENCE_SUBSTITUTION')
    status = pairs(line.split(':', 1) for line in bounded_read('/proc/self/status').splitlines())
    if (proc_mounts != [('/', 'proc')] or status.get('NSpid', '').split() != [str(os.getpid())]
            or bounded_read('/proc/1/comm', 64).strip() != 'systemd'
            or bounded_read('/proc/1/cgroup', 4096) != '0::/init.scope\n'
            or Path('/run/systemd/container').exists()):
        raise ContainmentError('UNVERIFIED_MANAGER_HIERARCHY')
    own = mount_record(own_raw)
    manager = mount_record(bounded_read('/proc/1/mountinfo', 262144))
    if own[1] != manager[1]:
        raise ContainmentError('MANAGER_MOUNT_MISMATCH')
    return own


def filesystem_type(fd, expected):
    # Linux statfs starts with a native long f_type. Oversized opaque buffer
    # avoids depending on the remaining architecture-specific struct layout.
    libc = ctypes.CDLL(None, use_errno=True)
    call = libc.fstatfs
    call.argtypes, call.restype = [ctypes.c_int, ctypes.c_void_p], ctypes.c_int
    buffer = ctypes.create_string_buffer(256)
    if call(fd, buffer) != 0:
        raise OSError(ctypes.get_errno(), 'cgroup filesystem observation failed')
    if ctypes.c_long.from_buffer(buffer).value != expected:
        raise ContainmentError('UNEXPECTED_FILESYSTEM_TYPE')


def cgroup_filesystem(fd):
    filesystem_type(fd, 0x63677270)


def directory_fd(path, *, parent=None):
    fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
    try:
        info = os.fstat(fd)
        if not root_owned(info) or info.st_mode & 0o022:
            raise ContainmentError('UNTRUSTED_CGROUP_DIRECTORY')
    except BaseException:
        os.close(fd)
        raise
    return fd


def root_owned(info):
    return info.st_uid == 0 and info.st_gid == 0


def fd_identity(fd, mount):
    info = os.fstat(fd)
    fields = dict(line.split(':', 1) for line in bounded_read('/proc/self/fdinfo/' + str(fd), 4096).splitlines())
    if (fields.get('mnt_id', '').strip() != mount[0]
            or f'{os.major(info.st_dev)}:{os.minor(info.st_dev)}' != mount[1]):
        raise ContainmentError('CGROUP_MOUNT_SUBSTITUTION')
    return info.st_dev, info.st_ino


class CgroupProof:
    """Fixed two-component target; no host scan, controller writes or retries."""
    def __init__(self, unit, run):
        self.unit, self.run, self.fds = unit, run, []

    def __enter__(self):
        try:
            self.run.check()
            self.mount = namespace_mapping()
            # Open each fixed component without following symlinks.
            parent = self.keep(directory_fd('/'))
            for component in ('sys', 'fs', 'cgroup'):
                parent = self.keep(directory_fd(component, parent=parent))
            self.root = parent
            cgroup_filesystem(self.root)
            self.root_identity = fd_identity(self.root, self.mount)
            self.parent = self.keep(directory_fd('system.slice', parent=self.root))
            self.parent_identity = fd_identity(self.parent, self.mount)
            try:
                self.group = self.keep(directory_fd(self.unit, parent=self.parent))
            except FileNotFoundError:
                self.group = None  # Only ENOENT on the exact final component.
            if self.group is not None:
                self.group_identity = fd_identity(self.group, self.mount)
                self.empty()
            self.run.check()
            return self
        except BaseException:
            self.close()
            raise

    def keep(self, fd):
        self.fds.append(fd)
        return fd

    def read_at(self, name, *, optional=False):
        try:
            fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=self.group)
        except FileNotFoundError:
            if optional:
                return None  # Only final-component absence, not failed fd evidence.
            raise
        try:
            fd_identity(fd, self.mount)
            raw = os.read(fd, 4097)
            if len(raw) > 4096:
                raise ContainmentError('OVERSIZED_CGROUP_EVIDENCE')
            return raw.decode('ascii')
        finally:
            os.close(fd)

    def empty(self):
        events = {}
        for line in self.read_at('cgroup.events').splitlines():
            fields = line.split()
            if len(fields) != 2 or fields[0] in events or fields[1] not in {'0', '1'}:
                raise ContainmentError('MALFORMED_CGROUP_EVENTS')
            events[fields[0]] = fields[1]
        if events.get('populated') != '0':
            raise ContainmentError('RESIDUAL_OR_UNKNOWN_CGROUP_TASKS')
        pids = self.read_at('pids.current', optional=True)
        if pids is None:
            return  # Core recursive evidence does not require the pids controller.
        if pids.strip() != '0':
            raise ContainmentError('CONTRADICTORY_PIDS_CURRENT')

    def revalidate(self):
        self.run.check()
        if namespace_mapping() != self.mount:
            raise ContainmentError('NAMESPACE_OR_MOUNT_CHANGED')
        # Reopen the absolute root component by component to detect substitution.
        opened = []
        try:
            root = directory_fd('/')
            opened.append(root)
            for component in ('sys', 'fs', 'cgroup', 'system.slice'):
                root = directory_fd(component, parent=root)
                opened.append(root)
            if (fd_identity(opened[-2], self.mount) != self.root_identity
                    or fd_identity(opened[-1], self.mount) != self.parent_identity):
                raise ContainmentError('CGROUP_PARENT_REPLACED')
            try:
                group = directory_fd(self.unit, parent=root)
            except FileNotFoundError:
                if self.group is not None:
                    raise ContainmentError('CGROUP_DISAPPEARED_DURING_PROOF') from None
            else:
                opened.append(group)
                if self.group is None or fd_identity(group, self.mount) != self.group_identity:
                    raise ContainmentError('CGROUP_RECREATED_OR_REPLACED')
                self.empty()
            self.run.check()
        finally:
            for fd in reversed(opened):
                os.close(fd)

    def close(self):
        for fd in reversed(self.fds):
            os.close(fd)
        self.fds.clear()

    def __exit__(self, *exc):
        self.close()


def quiet(unit, run, *, socket=False, context=None):
    if socket or unit not in {APP, UPDATER}:
        raise ContainmentError('UNSUPPORTED_RETIREMENT_PROOF')
    run = run if isinstance(run, Operations) else Operations(run)
    with proof_context(context, run):
        first = properties(unit, run)
        terminal(unit, first)
        identity = effective_inhibition(unit, first, context)
        with CgroupProof(unit, run) as group:
            last = properties(unit, run)
            terminal(unit, last)
            if first != last or effective_inhibition(unit, last, context) != identity:
                raise ContainmentError('LIFECYCLE_OR_IDENTITY_CHANGED')
            group.revalidate()
            return 'VERIFIED_EMPTY_CGROUP' if group.group is not None else 'VERIFIED_REMOVED_CGROUP'


def retire(run=command):
    """Deferred: no complete callback/Docker/socket lifecycle proof is supported.

    Never remove the independent guard using an application-only compatibility
    branch. A separately reviewed decommissioning procedure is required.
    """
    raise ContainmentError('UNSUPPORTED_RETIREMENT_PROOF')


def approval(path, version, fields):
    raw, _ = pinned_input(path, 0o600, 16384)
    value = decode(raw)
    if not isinstance(value, dict) or set(value) != fields or value['version'] != version:
        raise ContainmentError('APPROVAL_SCHEMA')
    for key in fields:
        if key.endswith('_sha256') and (not isinstance(value[key], str) or not re.fullmatch(r'[0-9a-f]{64}', value[key])):
            raise ContainmentError('APPROVAL_IDENTITY')
    if not re.fullmatch(r'[A-Za-z0-9_-]{1,128}', value['approval_reference']):
        raise ContainmentError('APPROVAL_REFERENCE')
    bounds = []
    for key in ('valid_from', 'valid_until'):
        if not isinstance(value[key], str) or not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ', value[key]):
            raise ContainmentError('APPROVAL_WINDOW')
        bounds.append(datetime.fromisoformat(value[key].replace('Z', '+00:00')).timestamp())
    if not bounds[0] <= time.time() < bounds[1] or bounds[1] - bounds[0] > 9000 or value['boot_id'] != boot_id():
        raise ContainmentError('APPROVAL_WINDOW_OR_BOOT')
    return dict(value, _sha256=digest(raw))


def retained_input(original, expected):
    """Accept only the original fixed path or its protected retained copy."""
    for path, mode in ((Path(original), 0o644), (DIRECTORY.parent/'retained'/Path(original).name, 0o600)):
        try:
            raw, _ = pinned_input(path, mode, 65536)
        except FileNotFoundError:
            continue
        if digest(raw) == expected:
            return raw
    raise ContainmentError('RETAINED_CONTROL_IDENTITY')


def recovery_manifest(binding):
    for path in (DIRECTORY.parent/'manifest.json', DIRECTORY.parent/'retained'/'manifest.json'):
        try:
            raw, _ = pinned_input(path, 0o600, 65536)
        except FileNotFoundError:
            continue
        if digest(raw) == binding['manifest_sha256']:
            return path, decode(raw)
    raise ContainmentError('RECOVERY_MANIFEST_IDENTITY')


def recovery_binding():
    fields = {'version', 'id', 'boot_id', 'seal_sha256', 'manifest_sha256', 'helper_sha256',
              'callback_sha256', 'valid_from', 'valid_until', 'approval_reference', 'mode'}
    value = approval(RECOVERY_APPROVAL, 'phase19-recovery/1', fields)
    raw = trusted(DIRECTORY/'seal.json')
    seal = decode(raw)
    _, manifest = recovery_manifest(value)
    if (digest(raw) != value['seal_sha256'] or seal['id'] != value['id']
            or manifest['containment_id'] != value['id'] or value['mode'] not in {'pre-docker', 'docker'}
            or manifest['containment_sha256'] != seal['program_sha256']
            or manifest['docker_gate_sha256'] != seal['docker_gate_sha256']
            or manifest['application_gate_sha256'] != seal['application_gate_sha256']):
        raise ContainmentError('RECOVERY_DEPLOYMENT_IDENTITY')
    if (digest(pinned_input(Path(__file__), 0o644, 65536)[0]) != value['helper_sha256']
            or digest(pinned_input(Path(__file__).with_name('network_rollback.py'), 0o644, 65536)[0]) != value['callback_sha256']):
        raise ContainmentError('RECOVERY_SUCCESSOR_IDENTITY')
    retained_input(PROGRAM, seal['program_sha256'])
    retained_input('/usr/local/lib/polymind/network_rollback.py', manifest['callback_sha256'])
    return value


def pre_docker(context, run=command):
    """Positive pre-Docker proof with socket-specific metadata; no daemon RPC."""
    run = run if isinstance(run, Operations) else Operations(run)
    with proof_context(context, run):
        vendor = trusted('/usr/lib/systemd/system/docker.service', 0o644).decode('utf-8')
        starts = [line for line in vendor.splitlines() if line.startswith('ExecStart=')]
        if starts != ['ExecStart=/usr/bin/dockerd -H fd:// --containerd=/run/containerd/containerd.sock']:
            raise ContainmentError('PRE_DOCKER_UNSUPPORTED_UNIT')
        try:
            mode = stat.S_IMODE(DOCKER_CONFIG.lstat().st_mode)
            if mode not in {0o600, 0o644}:
                raise ContainmentError('PRE_DOCKER_CONFIG_CUSTODY')
            config = decode(trusted(DOCKER_CONFIG, mode))
        except FileNotFoundError:
            config = {}
        if any(key in config for key in ('data-root', 'exec-root', 'containerd', 'pidfile')):
            raise ContainmentError('PRE_DOCKER_CUSTOM_ROOTS')
        units = ('docker.service', 'docker.socket', 'containerd.service')
        observations = {}
        from contextlib import ExitStack
        with ExitStack() as stack:
            groups = []
            for unit in units:
                data = properties(unit, run)
                terminal(unit, data)
                allowed = {str(DOCKER_GATE), str(SYSTEM/'docker.service.d/polymind-network.conf')} if unit == 'docker.service' else set()
                if set(data['DropInPaths'].split()) - allowed:
                    raise ContainmentError('PRE_DOCKER_UNREVIEWED_DROPINS')
                if unit != 'containerd.service':
                    if data['LoadState'] != 'masked':
                        raise ContainmentError('PRE_DOCKER_NOT_MASKED')
                    mask = Path(data['FragmentPath'])
                    if str(mask) not in {'/dev/null', str(RUNTIME/unit), str(SYSTEM/unit)}:
                        raise ContainmentError('PRE_DOCKER_MASK_IDENTITY')
                    candidates = (RUNTIME/unit, SYSTEM/unit)
                    if not any(p.is_symlink() and p.readlink() == Path('/dev/null')
                               and root_owned(p.lstat()) for p in candidates):
                        raise ContainmentError('PRE_DOCKER_MASK_IDENTITY')
                observations[unit] = data
                groups.append(stack.enter_context(CgroupProof(unit, run)))
            containers = DOCKER_CONTAINERS
            for parent in containers.parents:
                info = parent.lstat()
                if not stat.S_ISDIR(info.st_mode) or not root_owned(info) or info.st_mode & 0o022:
                    raise ContainmentError('PRE_DOCKER_STORAGE_CUSTODY')
            info = containers.lstat()
            if not stat.S_ISDIR(info.st_mode) or not root_owned(info) or info.st_mode & 0o022 or list(containers.iterdir()):
                raise ContainmentError('PRE_DOCKER_CONTAINER_STATE')
            for root in TASK_ROOTS:
                for parent in root.parents:
                    try:
                        info = parent.lstat()
                    except FileNotFoundError:
                        continue
                    if not stat.S_ISDIR(info.st_mode) or not root_owned(info) or info.st_mode & 0o022:
                        raise ContainmentError('PRE_DOCKER_RUNTIME_STATE')
                # Only absent runtime paths or empty, protected namespace dirs.
                pending = [root]
                visited = 0
                while pending:
                    path = pending.pop()
                    visited += 1
                    if visited > 64:
                        raise ContainmentError('PRE_DOCKER_RUNTIME_STATE')
                    try:
                        info = path.lstat()
                    except FileNotFoundError:
                        continue
                    if not stat.S_ISDIR(info.st_mode) or not root_owned(info) or info.st_mode & 0o022:
                        raise ContainmentError('PRE_DOCKER_RUNTIME_STATE')
                    pending.extend(path.iterdir())
            processes = no_container_processes(run)
            if processes != no_container_processes(run):
                raise ContainmentError('PRE_DOCKER_PROCESS_CHURN')
            for group in groups:
                group.revalidate()
            if any(properties(unit, run) != first for unit, first in observations.items()) or list(containers.iterdir()):
                raise ContainmentError('PRE_DOCKER_STATE_CHANGED')
            run.check()
    return 'pre-docker'


def no_container_processes(run):
    initial_namespaces()  # No ptrace-gated /proc/1/ns or cross-task namespace read.
    result = {}
    for base in PROC.iterdir():
        if not base.name.isdigit():
            continue
        run.check()
        name = bounded_read(base/'comm').strip()
        fields = bounded_read(base/'stat').rsplit(')', 1)[1].split()
        start = fields[19]
        if (not start.isdigit() or re.match(r'^(dockerd|containerd|docker-proxy|runc|crun|conmon|kubelet)', name)
                or pairs(line.split(':', 1) for line in bounded_read(base/'status').splitlines()).get('NSpid', '').split() != [base.name]
                or re.search(r'docker|containerd|kubepods', bounded_read(base/'cgroup'))):
            raise ContainmentError('PRE_DOCKER_SURVIVING_WORKLOAD')
        result[base.name] = start
    if not result or '1' not in result:
        raise ContainmentError('PRE_DOCKER_PROCESS_EVIDENCE')
    return result


def readmission_binding():
    fields = {'version', 'old_id', 'new_id', 'boot_id', 'recovery_sha256', 'manifest_sha256',
              'policy_sha256', 'timer_sha256', 'previous_timer_sha256', 'rollback_at',
              'valid_from', 'valid_until', 'approval_reference'}
    value = approval(READMISSION_APPROVAL, 'phase19-readmission/1', fields)
    if (any(not isinstance(value[k], str) or not re.fullmatch(r'[0-9a-f]{32}', value[k]) for k in ('old_id', 'new_id'))
            or value['old_id'] == value['new_id']):
        raise ContainmentError('READMISSION_IDENTITY')
    base = DIRECTORY.parent
    archive = base/('history-' + value['old_id'])
    receipt_path = archive/'recovered.json' if archive.exists() else base/'recovered.json'
    receipt = decode(pinned_input(receipt_path, 0o600, 16384)[0])
    if (receipt.get('version') != 'phase19-recovered/1' or receipt.get('id') != value['old_id']
            or receipt.get('boot_id') != boot_id() or receipt.get('approval_sha256') != value['recovery_sha256']
            or receipt.get('mode') != 'pre-docker'):
        raise ContainmentError('READMISSION_RECOVERY_PROOF')
    old_seal = archive/'seal.json' if archive.exists() else DIRECTORY/'seal.json'
    if digest(trusted(old_seal)) != receipt['seal_sha256']:
        raise ContainmentError('READMISSION_HISTORY_CHANGED')
    manifest_raw = pinned_input(base/'manifest.json', 0o600, 65536)[0]
    manifest = decode(manifest_raw)
    if (digest(manifest_raw) != value['manifest_sha256'] or manifest.get('version') != 'phase19-rollback/2'
            or manifest.get('containment_id') != value['new_id'] or manifest.get('container_ids') != []
            or manifest['containment_sha256'] != digest(trusted(Path(__file__), 0o644))
            or manifest['docker_gate_sha256'] != digest(trusted(DOCKER_GATE, 0o644))
            or manifest['application_gate_sha256'] != digest(trusted(APP_GATE, 0o644))
            or manifest['callback_sha256'] != digest(trusted(Path(__file__).with_name('network_rollback.py'), 0o644))):
        raise ContainmentError('READMISSION_MANIFEST_CHANGED')
    policy, _, doc, _ = bootstrap_inputs()
    if (digest(policy[0]) != value['policy_sha256'] or doc['window']['provider_enabled']
            or doc['window']['independent_execution_reference'] is not None or doc['names']['host_udp'] != []
            or doc['window']['from'] != value['valid_from'] or doc['window']['until'] != value['valid_until']):
        raise ContainmentError('READMISSION_POLICY_CHANGED')
    # The old override is evidence, not the timer for the new deployment.
    if digest(trusted(base/'retained'/'absolute.conf')) != value['previous_timer_sha256']:
        raise ContainmentError('READMISSION_OLD_TIMER_CHANGED')
    override = Path('/etc/systemd/system/polymind-network-rollback.timer.d/absolute.conf')
    if digest(trusted(override)) != value['timer_sha256']:
        raise ContainmentError('READMISSION_TIMER_CHANGED')
    return value, manifest


def prepare_successor(run=command):
    """Explicit fresh identity; archive, never edit/reset the recovered seal.

    This narrow handoff is for positively proven pre-Docker installations only.
    A stopped deployment with retained container records requires a separate plan.
    """
    run = Operations(run)
    with locked():
        binding, manifest = readmission_binding()
        recovery = recovery_binding()
        seal, state = read_state(recovery=recovery)
        if state['phase'] != 'stopped' or seal['id'] != binding['old_id'] or not guard_exists(run):
            raise ContainmentError('READMISSION_NOT_RECOVERED')
        contexts = {}
        for unit in (APP, UPDATER):
            target = str(SYSTEM/unit)
            expected = manifest['files'][target]['installed_sha256']
            if digest(trusted(target, 0o644)) != expected:
                raise ContainmentError('READMISSION_INSTALLED_IDENTITY')
            contexts[unit] = dict(id=seal['id'], boot=boot_id(), definition=expected,
                                  prior=False, recovery=recovery['_sha256'])
        # proof_context also takes the state lock; release it only for these
        # complete proofs, then reacquire/revalidate before any handoff mutation.
    for unit, context in contexts.items():
        quiet(unit, run, context=context)
    pre_docker(contexts[APP], run)
    for unit in ('polymind-network-rollback.service', SERVICE):
        first = properties(unit, run)
        terminal(unit, first)
        with CgroupProof(unit, run) as group:
            if properties(unit, run) != first:
                raise ContainmentError('READMISSION_LIFECYCLE_CHANGED')
            group.revalidate()
    with locked():
        if readmission_binding() != (binding, manifest) or read_state(recovery=recovery) != (seal, state) or not guard_exists(run):
            raise ContainmentError('READMISSION_CONTEXT_CHANGED')
        archive = DIRECTORY.parent/('history-' + seal['id'])
        if archive.exists() or archive.is_symlink():
            raise ContainmentError('READMISSION_HISTORY_CONFLICT')
        # Validate all six new installed identities before archiving anything.
        targets = {str(SYSTEM/APP), str(SYSTEM/UPDATER), str(SYSTEM/'docker.service.d/polymind-network.conf'),
                   str(POLICY), '/etc/polymind/compose.env', '/opt/polymind/docker-compose.phase19.yml'}
        if set(manifest['files']) != targets:
            raise ContainmentError('READMISSION_TARGETS')
        for target in targets:
            mode = 0o600 if target in {str(POLICY), '/etc/polymind/compose.env'} else 0o644
            if digest(trusted(target, mode)) != manifest['files'][target]['installed_sha256']:
                raise ContainmentError('READMISSION_INSTALLED_IDENTITY')
        for unit in (APP, UPDATER):
            if trusted(RUNTIME/(unit + '.d')/INHIBIT_NAME, 0o644) != INHIBIT_RAW:
                raise ContainmentError('READMISSION_INHIBITION_CHANGED')
        run.check()
        os.rename(DIRECTORY, archive)  # Original lock/seal/state bytes retained.
        os.rename(DIRECTORY.parent/'recovered.json', archive/'recovered.json')
        DIRECTORY.mkdir(mode=0o700)
        fd = os.open(DIRECTORY/'lock', os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
        os.close(fd)
        new_seal = dict(version='phase19-containment-seal/1', id=binding['new_id'], boot_id=boot_id(),
                        program_sha256=digest(trusted(Path(__file__), 0o644)),
                        docker_gate_sha256=manifest['docker_gate_sha256'],
                        application_gate_sha256=manifest['application_gate_sha256'])
        write('seal.json', new_seal, exclusive=True)
        write('state.json', dict(version='phase19-containment-state/1', id=binding['new_id'], phase='handoff'), exclusive=True)
        sync_directory()
        for parent in (archive, DIRECTORY.parent):
            fd = os.open(parent, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            try:
                os.fsync(fd)
            finally:
                os.close(fd)
        # Only exact owned old inhibitions may be removed. The independent
        # guard and new handoff phase still deny all ordinary workload admission.
        for unit in (APP, UPDATER):
            dropin = RUNTIME/(unit + '.d')/INHIBIT_NAME
            if trusted(dropin, 0o644) != INHIBIT_RAW:
                raise ContainmentError('READMISSION_INHIBITION_CHANGED')
            dropin.unlink()
            mask = RUNTIME/unit
            if mask.is_symlink() and mask.readlink() == Path('/dev/null') and root_owned(mask.lstat()):
                mask.unlink()
        run(['/usr/bin/systemctl', 'daemon-reload'])
        if not guard_exists(run):
            raise ContainmentError('READMISSION_GUARD_MISSING')
    return 'handoff'


def finish_successor(run=command):
    """A second explicit decision, after real management-only bootstrap proof."""
    run = Operations(run)
    binding, _ = readmission_binding()
    run(['/usr/bin/python3', '-I', str(Path(__file__).with_name('network_rollback.py')),
         'check', str(DIRECTORY.parent/'manifest.json')])
    bootstrap_admission('check', run)
    with locked():
        seal, state = read_state()
        if seal['id'] != binding['new_id'] or seal['boot_id'] != boot_id() or state['phase'] != 'handoff' or not guard_exists(run):
            raise ContainmentError('READMISSION_NOT_PENDING')
        policy, program, doc, semantics = bootstrap_inputs()
        observed = run(['/usr/sbin/nft', '-s', '-t', '-y', '-T', 'list', 'table', 'inet', POLICY_TABLE])
        semantics['validated_enforcement'](doc, observed)
        model = semantics['enforcement_model'](observed)
        live = model['chains']['host_https_live']['rules']
        if (any(model['chains'][p + '_' + direction]['rules'] for p in ('provider', 'api_identity', 'ui_identity')
                for direction in ('live', 'reply')) or len(live) != 1 or float(live[0][3]) <= time.time() + 20):
            raise ContainmentError('READMISSION_APPLICATION_OR_MANAGEMENT_STATE')
        listing = decode(run(['/usr/sbin/nft', '-j', 'list', 'table', 'inet', POLICY_TABLE]))
        management = False
        for item in listing['nftables']:
            obj = item.get('set', item.get('element', {}))
            if obj.get('name') == 'host_https' and obj.get('elem'):
                management = True
            if obj.get('name') in {'provider', 'api_identity', 'ui_identity', 'api_binding', 'ui_binding', 'api_return', 'ui_return', 'gateway'} and obj.get('elem'):
                raise ContainmentError('READMISSION_APPLICATION_MEMBERSHIP')
        if not management:
            raise ContainmentError('READMISSION_MANAGEMENT_EMPTY')
        # Exact future timer, same policy window, and full existing closure margin.
        if not re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ', binding['rollback_at']):
            raise ContainmentError('READMISSION_ROLLBACK_MARGIN')
        deadline = datetime.fromisoformat(binding['rollback_at'].replace('Z', '+00:00'))
        if deadline.tzinfo != timezone.utc or not time.time() + 300 < deadline.timestamp() <= datetime.fromisoformat(binding['valid_until'].replace('Z', '+00:00')).timestamp():
            raise ContainmentError('READMISSION_ROLLBACK_MARGIN')
        timer = run(['/usr/bin/systemctl', 'show', 'polymind-network-rollback.timer',
                     '--property=ActiveState,NextElapseUSecRealtime'])
        wanted = deadline.strftime('%a %Y-%m-%d %H:%M:%S UTC')
        if set(timer.splitlines()) != {'ActiveState=active', 'NextElapseUSecRealtime=' + wanted}:
            raise ContainmentError('READMISSION_TIMER_NOT_ARMED')
        if readmission_binding()[0] != binding or read_state() != (seal, state):
            raise ContainmentError('READMISSION_CONTEXT_CHANGED')
        # The validated ordinary baseline denies application traffic already.
        # If interrupted before ready is recorded, admission stays closed.
        run(['/usr/sbin/nft', 'delete', 'table', 'inet', TABLE])
        change(state, 'ready')
        run.check()
    return 'ready'


def main():
    global STAGE
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'engage', 'reconcile', 'admit', 'stopped', 'retire', 'check-stopped', 'check-inhibited',
                                          'admission-condition', 'updater-stop-post', 'bootstrap-clear',
                                          'bootstrap-record', 'admit-network', 'check-pre-docker', 'prepare-successor', 'finish-successor'))
    parser.add_argument('manifest', nargs='?', type=Path)
    parser.add_argument('--context-stdin', action='store_true')
    parser.add_argument('--recovery', action='store_true')
    args = parser.parse_args()
    if os.geteuid() != 0:
        raise SystemExit('containment: root custody required')
    try:
        STAGE = args.action
        recovery = recovery_binding() if args.recovery else None
        if recovery is not None and args.action not in {'engage', 'reconcile', 'stopped', 'check-inhibited', 'check-stopped', 'check-pre-docker'}:
            raise ContainmentError('RECOVERY_ACTION_REFUSED')
        context = None
        if args.context_stdin:
            if args.action not in {'check-stopped', 'check-inhibited', 'bootstrap-record', 'check-pre-docker'}:
                raise ContainmentError('UNSUPPORTED_CONTEXT')
            # Internal root callback sends one small JSON record over a pipe.
            # Never wait for interactive input/EOF outside the helper envelope.
            if not select.select([sys.stdin], [], [], 0.5)[0]:
                raise ContainmentError('CONTEXT_INPUT_UNAVAILABLE')
            raw = os.read(sys.stdin.fileno(), 16385).decode('ascii')
            if len(raw) > 16384:
                raise ContainmentError('OVERSIZED_CONTEXT')
            context = decode(raw)
        if args.action in {'prepare-successor', 'finish-successor'}:
            print(prepare_successor() if args.action == 'prepare-successor' else finish_successor())
        elif args.action in {'bootstrap-clear', 'bootstrap-record', 'admit-network'}:
            action = {'bootstrap-clear': 'clear', 'bootstrap-record': 'record', 'admit-network': 'check'}[args.action]
            result = bootstrap_admission(action, command, context=context)
            print(json.dumps(result, sort_keys=True) if action == 'clear' else 'bootstrapped' if action == 'check' else action)
        elif args.action == 'admission-condition':
            admission_condition()
        elif args.action == 'updater-stop-post':
            # ExecCondition exit 1 also invokes ExecStopPost. Do not turn a
            # normal skipped admission into failed withdrawal/restart loops.
            if os.environ.get('SERVICE_RESULT') != 'exec-condition':
                os.execv('/usr/bin/python3', ['/usr/bin/python3', '-I',
                    '/usr/local/lib/polymind/network_policy.py', 'withdraw',
                    '/etc/polymind/network-policy.json'])
        elif args.action == 'prepare':
            if args.manifest is None:
                raise ContainmentError('reviewed manifest required')
            prepare(args.manifest)
            print('ready')
        elif args.action == 'retire':
            retire()
            print('retired')
        elif args.action == 'stopped':
            stopped(recovery=recovery)
            print('stopped')
        elif args.action == 'check-pre-docker':
            print(pre_docker(context))
        elif args.action in {'check-stopped', 'check-inhibited'}:
            if str(args.manifest) not in {APP, UPDATER}:
                raise ContainmentError('unreviewed service')
            if args.action == 'check-stopped':
                quiet(str(args.manifest), Operations(command), context=context)
                print('stopped')
            else:
                check_inhibited(str(args.manifest), Operations(command), context=context)
                print('inhibited')
        else:
            phase = reconcile(engage=args.action == 'engage', recovery=recovery)
            if args.action == 'admit' and phase != 'ready':
                raise ContainmentError('rollback prevents admission')
            print(phase)
    except (OSError, ValueError, KeyError, TypeError, SyntaxError, IndexError, subprocess.SubprocessError) as error:
        kind = type(error).__name__
        kind = kind if re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{0,40}', kind) else 'Error'
        reason = str(error) if isinstance(error, ContainmentError) and re.fullmatch(r'[A-Z_]{1,64}', str(error)) else 'CONTROL_REFUSAL'
        metadata = ''.join(f' {key}={getattr(error, key)}' for key in ('errno', 'returncode') if type(getattr(error, key, None)) is int)
        raise SystemExit(f'containment: denied; stage={STAGE} reason={reason} type={kind}{metadata}; independent recovery required') from None


if __name__ == '__main__':
    main()
