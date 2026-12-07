"""Root-only persistent rollback barrier, separate from the policy updater's table.

Provision ready state explicitly once. Missing state is never an implicit reset.
Rollback completion retains this barrier; retirement requires absent workload
networks, stopped services and blocked Docker admission. No action restarts work.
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
from contextlib import contextmanager
from pathlib import Path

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
        if self.deadline is None:
            self.deadline = time.monotonic() + OPERATION_BUDGET
        remaining = self.deadline - time.monotonic()
        if remaining <= 0:
            raise ContainmentError('local operation budget exhausted')
        return self.run(args, data=data, timeout=min(timeout, remaining))


def command(args, *, data=None, timeout=8):
    result = subprocess.run(args, input=data, text=True, capture_output=True,
                            check=False, timeout=timeout)
    if result.returncode or len(result.stdout) > 1024 * 1024:
        raise ContainmentError('local operation failed')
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


def read_state():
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
    if (seal['program_sha256'] != digest(trusted(Path(__file__), 0o644))
            or seal['docker_gate_sha256'] != digest(trusted(DOCKER_GATE, 0o644))
            or seal['application_gate_sha256'] != digest(trusted(APP_GATE, 0o644))):
        raise ContainmentError('installed control mismatch')
    if set(state) != {'version', 'id', 'phase'} or state['version'] != 'phase19-containment-state/1':
        raise ContainmentError('state schema')
    if state['id'] != seal['id'] or state['phase'] not in {'ready', 'active', 'stopped', 'retired'}:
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


def reconcile(run=command, *, engage=False):
    run = Operations(run)
    try:
        with locked():
            seal, state = read_state()
            # Ready is a provisioned, same-boot state, never inferred from absence.
            # Any reboot requires supervised recovery, even before first rollback.
            if (engage or seal['boot_id'] != boot_id() or guard_exists(run)) and state['phase'] == 'ready':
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


def stopped(run=command):
    run = Operations(run)
    with locked():
        _, state = read_state()
        if state['phase'] not in {'active', 'stopped'}:
            raise ContainmentError('no active rollback')
        ensure_guard(run)
        change(state, 'stopped')


def quiet(unit, run, *, socket=False):
    data = dict(line.split('=', 1) for line in run([
        '/usr/bin/systemctl', 'show', unit, '--property=ActiveState,MainPID,ControlPID,TasksCurrent'
    ]).splitlines() if '=' in line)
    if data.get('ActiveState') not in {'inactive', 'failed'}:
        raise ContainmentError('service remains active')
    if not socket and (data.get('MainPID') != '0' or data.get('ControlPID') != '0'):
        raise ContainmentError('service stop proof')
    if not socket and data.get('TasksCurrent') != '0':
        raise ContainmentError('service child processes remain or are unknown')


def retire(run=command):
    """Explicit, conservative cleanup; does not remove networks or containers.

    Normal rollback deliberately retains the independent guard. Retirement is
    eligible only after separately authorized decommissioning of project networks
    and Docker shutdown. This avoids an inventory-to-removal recreation race.
    The retained Docker admission drop-in and retired tombstone prohibit restart.
    """
    run = Operations(run)
    with locked():
        _, state = read_state()
        if state['phase'] not in {'stopped', 'retired'}:
            raise ContainmentError('rollback not completed')
        for unit in (APP, UPDATER, SERVICE, 'polymind-network-rollback.service', 'docker.service'):
            quiet(unit, run)
        quiet('docker.socket', run, socket=True)
        if any(p.name.startswith('pm19-') for p in Path('/sys/class/net').iterdir()):
            raise ContainmentError('workload networks still present')
        # Docker cannot recreate endpoints: its daemon/socket are stopped and
        # subsequent daemon start always runs the persistent admission drop-in.
        # Persist retired BEFORE removing denial, never reset to ready.
        change(state, 'retired')
        if guard_exists(run):
            run(['/usr/sbin/nft', 'delete', 'table', 'inet', TABLE])
        if guard_exists(run):
            raise ContainmentError('guard removal not established')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('prepare', 'engage', 'reconcile', 'admit', 'stopped', 'retire', 'check-stopped'))
    parser.add_argument('manifest', nargs='?', type=Path)
    args = parser.parse_args()
    if os.geteuid() != 0:
        raise SystemExit('containment: root custody required')
    try:
        if args.action == 'prepare':
            if args.manifest is None:
                raise ContainmentError('reviewed manifest required')
            prepare(args.manifest)
            print('ready')
        elif args.action == 'retire':
            retire()
            print('retired')
        elif args.action == 'stopped':
            stopped()
            print('stopped')
        elif args.action == 'check-stopped':
            if str(args.manifest) not in {APP, UPDATER}:
                raise ContainmentError('unreviewed service')
            quiet(str(args.manifest), Operations(command))
            print('stopped')
        else:
            phase = reconcile(engage=args.action == 'engage')
            if args.action == 'admit' and phase != 'ready':
                raise ContainmentError('rollback prevents admission')
            print(phase)
    except LockBusy:
        raise SystemExit('containment: busy; admission denied; engagement not acknowledged') from None
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        raise SystemExit('containment: denied; independent recovery required') from None


if __name__ == '__main__':
    main()
