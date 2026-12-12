"""NON-EXECUTED guest preflight fixture; use only in a newly authorized window.

Copy this reviewed file and the reviewed public containment helper to WORK first.
No production state, firewall, Docker or credentials are used. Guard presence
and policy-withdrawal execution are injected: this probe establishes actual PID1/kernel reader
compatibility, not independent firewall enforcement. Names/paths are fixed.
"""
import argparse
import importlib.util
import json
import os
import hashlib
import secrets
import stat
import fcntl
from itertools import islice
import subprocess
import time
from pathlib import Path

WORK = Path('/run/b03-shutdown-proof-v2')
APP = 'b03-proof-oneshot.service'
UPDATER = 'b03-proof-exec.service'
SLICE = 'system-b03proofempty.slice'
CHILD = 'b03-proof-descendant.service'
READER = 'b03-proof-reader.service'
FAILED = 'b03-proof-reader-fail.service'
TIMED_OUT = 'b03-proof-reader-timeout.service'
DEPENDENT = 'b03-proof-dependent.service'
UNITS = (APP, UPDATER, SLICE, CHILD, READER, FAILED, TIMED_OUT, DEPENDENT)
SYSTEM = Path('/etc/systemd/system')
RUNTIME = Path('/run/systemd/system')


MANAGER_FIELDS = ('Id', 'Names', 'LoadState', 'ActiveState', 'SubState', 'Job',
                  'FragmentPath', 'DropInPaths', 'Transient', 'Description', 'NeedDaemonReload')


def systemctl_raw(*args):
    result = subprocess.run(['/usr/bin/systemctl', *args], text=True,
                            capture_output=True, timeout=20, check=True)
    if len(result.stdout) > 65536:
        raise ValueError('oversized manager response')
    return result.stdout


def unused_manager_names():
    # Read PID1's actual search path, including vendor/generator/control roots.
    paths=systemctl_raw('show','--property=UnitPath','--value').split()
    if not paths or len(paths)>32 or any(not p.startswith('/') or '..' in Path(p).parts for p in paths):
        raise ValueError('unsupported manager unit search path')
    seen=0
    for name in paths:
        directory=Path(name)
        if not directory.exists():continue
        for unit in UNITS:
            for path in (directory/unit,directory/(unit+'.d')):
                if path.exists() or path.is_symlink():
                    raise ValueError('fixture definition/drop-in already exists in unit search path')
        # Also refuse aliases pointing TO a fixture, not just aliases named as one.
        with os.scandir(directory) as scan:
            entries=list(islice(scan,4097-seen))
        seen+=len(entries)
        if seen>4096:raise ValueError('unit search path inspection bound exceeded')
        for entry in entries:
            if entry.is_symlink() and Path(os.readlink(entry.path)).name in UNITS:
                raise ValueError('existing alias targets fixture name')
            if entry.name in {'service.d','slice.d'} and entry.is_dir():
                if any(Path(entry.path).iterdir()):
                    raise ValueError('global drop-ins make fixture identity ambiguous')
    # v255 list-unit-files fails on zero matches. Include the guest's installed
    # Docker unit as a positive control; NEVER interpret exit 1 as absence.
    for command in ('list-units', 'list-unit-files', 'list-jobs'):
        patterns = ('docker.service', *UNITS) if command == 'list-unit-files' else UNITS
        output = systemctl_raw(command, '--all', '--full', '--no-legend', '--no-pager', *patterns)
        if command == 'list-unit-files':
            rows = [line.split() for line in output.splitlines()]
            if len(rows) != 1 or len(rows[0]) != 3 or rows[0][0] != 'docker.service':
                raise ValueError('fixture unit-file conflict or missing/ambiguous discovery control')
            # Validate the v255 columns, without requiring Docker enablement.
            # This control proves enumeration availability, not Docker health.
            if (rows[0][1] not in {'enabled', 'enabled-runtime', 'linked', 'linked-runtime',
                                  'alias', 'masked', 'masked-runtime', 'static', 'disabled',
                                  'indirect', 'generated', 'transient'}
                    or rows[0][2] not in {'enabled', 'disabled', 'ignored', '-'}):
                raise ValueError('invalid unit-file discovery control state/preset')
        elif output.strip():
            raise ValueError('fixture name already installed, loaded, aliased or queued')


def manager_record(unit):
    raw = systemctl_raw('show', unit, '--all', '--property='+','.join(MANAGER_FIELDS))
    result = {}
    for line in raw.splitlines():
        if '=' not in line:
            raise ValueError('malformed manager ownership response')
        key, value = line.split('=', 1)
        if key in result or key not in MANAGER_FIELDS:
            raise ValueError('duplicate/unknown manager ownership property')
        result[key] = value
    if set(result) != set(MANAGER_FIELDS):
        raise ValueError('missing manager ownership property')
    if result['Id'] != unit or result['Names'].split() != [unit] or result['Job'] != '':
        raise ValueError('foreign/aliased/queued fixture identity')
    return result


def control_json(name):
    path = WORK/name
    info = path.lstat()
    root = WORK.lstat()
    if (not stat.S_ISDIR(root.st_mode) or root.st_uid != 0 or root.st_gid != 0 or root.st_mode & 0o077
            or not stat.S_ISREG(info.st_mode) or info.st_uid != 0 or info.st_gid != 0
            or info.st_nlink != 1 or stat.S_IMODE(info.st_mode) != 0o600 or info.st_size > 65536):
        raise ValueError('untrusted fixture transaction custody')
    return json.loads(path.read_text(), object_pairs_hook=helper().pairs)


def save_json(name, data, *, exclusive=False):
    path = WORK/name
    if not exclusive:
        control_json(name)
    with path.open('x' if exclusive else 'w') as stream:
        os.fchmod(stream.fileno(), 0o600)
        json.dump(data, stream, sort_keys=True)


def owner():
    data = control_json('owner.json')
    c = helper()
    if (data['boot'] != c.boot_id() or set(data) != {'boot', 'transaction', 'helper', 'probe'}
            or data['helper'] != c.digest(c.trusted(WORK/'network_containment.py', 0o644))
            or data['probe'] != c.digest(c.trusted(WORK/'probe.py', 0o644))):
        raise ValueError('fixture transaction or source identity changed')
    return data


def file_record(path, raw):
    info = path.lstat()
    return {'raw': raw, 'device': info.st_dev, 'inode': info.st_ino, 'present': True}


def verify_files():
    owner()
    ledger = control_json('owned.json')
    for name, entry in ledger.items():
        path = Path(name)
        try:
            info = path.lstat()
        except FileNotFoundError:
            if not entry['present']:
                continue
            raise ValueError('owned fixture file disappeared') from None
        if (not entry['present'] or not stat.S_ISREG(info.st_mode) or info.st_uid != 0
                or info.st_gid != 0 or info.st_nlink != 1 or stat.S_IMODE(info.st_mode) != 0o644
                or (info.st_dev, info.st_ino) != (entry['device'], entry['inode'])
                or path.read_text() != entry['raw']):
            raise ValueError('owned fixture replaced or modified')
    return ledger


def authenticate(unit, *, reloading=False):
    ledger = verify_files()
    if unit not in UNITS or str(SYSTEM/unit) not in ledger:
        raise ValueError('partial preparation or unknown fixture')
    data = manager_record(unit)
    entry = ledger[str(SYSTEM/unit)]
    if not entry['present']:
        mask = RUNTIME/unit
        masks = control_json('masks.json')
        info = mask.lstat()
        cached_owned = (reloading and data['LoadState'] == 'loaded'
                        and data['FragmentPath'] == str(SYSTEM/unit)
                        and data['Description'] == 'PolyMind B03 diagnostic '+owner()['transaction'])
        if ((data['LoadState'] != 'masked' and not cached_owned) or not stat.S_ISLNK(info.st_mode)
                or info.st_uid != 0 or mask.readlink() != Path('/dev/null')
                or list((info.st_dev, info.st_ino)) != masks.get(unit)
                or (not cached_owned and data['FragmentPath'] not in {str(mask), '/dev/null'})):
            raise ValueError('unbound absent fixture')
        return
    if reloading and data['LoadState'] == 'not-found':
        if (data['FragmentPath'] or data['DropInPaths'] or data['Transient'] != 'no'
                or (data['ActiveState'],data['SubState']) != ('inactive','dead')):
            raise ValueError('ambiguous uninitialized fixture')
        return
    if (data['LoadState'] != 'loaded' or data['Transient'] != 'no'
            or data['FragmentPath'] != str(SYSTEM/unit)
            or data['Description'] != 'PolyMind B03 diagnostic '+owner()['transaction']):
        raise ValueError('foreign manager fixture definition')
    allowed = {name for name in ledger if any(
        name.startswith(str(base/(unit+'.d'))+'/') for base in (SYSTEM, RUNTIME))}
    expected = {name for name in allowed if ledger[name]['present']}
    paths = data['DropInPaths'].split()
    if (len(paths) != len(set(paths)) or (set(paths) - allowed)
            or (not reloading and (set(paths) != expected or data['NeedDaemonReload'] != 'no'))):
        raise ValueError('foreign or unapplied fixture drop-ins')


def before_lifecycle(args):
    # Authenticate ALL targets before issuing even the first stop. Partial or
    # foreign preparation requires recovery; no best-effort name-based cleanup.
    for unit in UNITS:
        authenticate(unit, reloading=args[0] in {'daemon-reload', 'mask', 'disable'})
    if args[0] != 'daemon-reload' and any(arg not in UNITS and not arg.startswith('--') for arg in args[1:]):
        raise ValueError('unreviewed fixture lifecycle target')


def run(*args):
    before_lifecycle(args)
    output = systemctl_raw(*args)
    if args[0] == 'mask':
        masks = {}
        for unit in (APP, UPDATER):
            path = RUNTIME/unit
            assert path.is_symlink() and path.readlink() == Path('/dev/null')
            info = path.lstat(); masks[unit] = [info.st_dev, info.st_ino]
        save_json('masks.json', masks, exclusive=True)
    if args[0] == 'daemon-reload':
        for unit in UNITS:
            authenticate(unit)
    return output


def helper():
    spec = importlib.util.spec_from_file_location('guest_fixture_helper', WORK/'network_containment.py')
    c = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(c)
    c.APP, c.UPDATER = APP, UPDATER
    c.DIRECTORY = WORK/'containment'
    c.DOCKER_GATE = WORK/'docker-gate.conf'  # Hash fixture only; never Docker's gate.
    c.APP_GATE = SYSTEM/(APP+'.d')/'polymind-containment.conf'
    c.UPDATER_GATE = SYSTEM/(UPDATER+'.d')/'polymind-containment.conf'
    c.INHIBIT_MARKER = c.DIRECTORY/'state.json'
    c.INHIBIT_RAW = (f'[Unit]\nConditionPathExists=!{c.INHIBIT_MARKER}\n[Service]\nRestart=no\n').encode()
    c.UPDATER_GATE_RAW = (f'[Service]\nExecCondition=\nSuccessExitStatus=\nExecCondition=/usr/bin/python3 -I {WORK}/probe.py condition\nRestart=no\n').encode()
    c.BOOTSTRAP = WORK/'bootstrap/bootstrap.json'
    c.POLICY = WORK/'fixture-policy.json'
    c.POLICY_PROGRAM = WORK/'bootstrap-program.py'
    # No production firewall: exercise real acknowledgement/admission logic
    # against an explicitly injected harmless enforcement representation.
    c.baseline_identity = lambda run, doc, semantics: c.digest(c.trusted(WORK/'enforcement.json'))
    # Explicitly substitute the semantic authority ONLY in this harmless systemd
    # fixture. It cannot attest R05's actual policy/kernel correspondence.
    c.bootstrap_inputs = lambda: (c.pinned_input(c.POLICY, 0o600, 32768),
                                 c.pinned_input(c.POLICY_PROGRAM, 0o644, 65536), {}, {})
    return c


def publish(path, raw):
    transaction = owner()
    ledger = control_json('owned.json')
    path.parent.mkdir(mode=0o755, parents=True, exist_ok=True)
    if path.parent == SYSTEM and path.name in UNITS:
        raw = '[Unit]\nDescription=PolyMind B03 diagnostic '+transaction['transaction']+'\nStartLimitIntervalSec=0\n'+raw
    if str(path) in ledger:
        verify_files()
        assert path.read_text() == raw == ledger[str(path)]['raw']
        return
    with path.open('x') as stream:
        os.fchmod(stream.fileno(), 0o644)
        stream.write(raw)
    ledger[str(path)] = file_record(path, raw)
    save_json('owned.json', ledger)


def remove_owned(path):
    ledger = verify_files()
    assert str(path) in ledger
    path.unlink()
    ledger[str(path)]['present'] = False
    save_json('owned.json', ledger)


def context(c, unit):
    seal, _ = c.read_state()
    return {'id': seal['id'], 'boot': c.boot_id(),
            'definition': c.digest(c.trusted(SYSTEM/unit, 0o644)), 'prior': False}


def stopped(c):
    c.guard_exists = lambda run: True  # Explicitly injected firewall premise only.
    observed = set()
    for unit in (APP, UPDATER):
        c.check_inhibited(unit, c.command, context=context(c, unit))
        result = c.quiet(unit, c.command, context=context(c, unit))
        data = c.properties(unit, c.command)
        observed.add(data['TasksCurrent'])
        print(unit, result, data, flush=True)
    assert '[not set]' in observed, 'guest unavailable-accounting branch was not reproduced'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('prepare', 'reload', 'start', 'stop', 'condition', 'active', 'inhibit',
                                         'exec-condition', 'post', 'dependency', 'bootstrap', 'prerequisite', 'restored-status', 'stopped', 'kernel', 'lifetime', 'absent', 'cleanup'))
    args = parser.parse_args()
    if os.geteuid() != 0:
        raise SystemExit('fixture requires newly authorized root execution')
    c = helper()
    started = time.monotonic()
    if args.stage != 'prepare':
        owner()
    if args.stage == 'prepare':
        unused_manager_names()
        for unit in UNITS:
            assert not (SYSTEM/unit).exists() and not (SYSTEM/unit).is_symlink()
            assert not (RUNTIME/unit).exists() and not (RUNTIME/unit).is_symlink()
            assert not (SYSTEM/(unit+'.d')).exists() and not (RUNTIME/(unit+'.d')).exists()
        save_json('owner.json', {'boot': c.boot_id(), 'transaction': secrets.token_hex(16),
                  'helper': c.digest(c.trusted(WORK/'network_containment.py', 0o644)),
                  'probe': c.digest(c.trusted(WORK/'probe.py', 0o644))}, exclusive=True)
        save_json('owned.json', {}, exclusive=True)
        c.BOOTSTRAP.parent.mkdir(mode=0o700)
        for path,raw in ((c.POLICY,b'{}'),(WORK/'enforcement.json',b'fixture-initial')):
            fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
            with os.fdopen(fd,'wb') as stream:stream.write(raw)
        publish(c.POLICY_PROGRAM, '# harmless fixture bootstrap identity\n')
        c.DIRECTORY.mkdir(mode=0o700)  # Exclusive synthetic state, never production.
        publish(c.DOCKER_GATE, '[Service]\n# synthetic Docker hash fixture\n')
        publish(c.APP_GATE, '[Service]\nExecStartPre=/usr/bin/true\n')
        seal = {'version': 'phase19-containment-seal/1', 'id': 'b'*32,
                'program_sha256': c.digest(c.trusted(WORK/'network_containment.py', 0o644)),
                'docker_gate_sha256': c.digest(c.trusted(c.DOCKER_GATE, 0o644)),
                'application_gate_sha256': c.digest(c.trusted(c.APP_GATE, 0o644)), 'boot_id': c.boot_id()}
        c.write('seal.json', seal, exclusive=True)
        c.write('state.json', {'version': 'phase19-containment-state/1', 'id': 'b'*32, 'phase': 'ready'}, exclusive=True)
        with c.locked():
            c.read_state()
        for unit in (APP, UPDATER):
            command = '/usr/bin/true' if unit == APP else '/usr/bin/sleep 120'
            kind = 'oneshot\nRemainAfterExit=yes\nExecStop=/usr/bin/true' if unit == APP else 'exec'
            publish(SYSTEM/unit, f'[Service]\nType={kind}\nTasksAccounting=yes\nRestart=on-failure\n'
                    f'ExecCondition=/usr/bin/python3 -I {WORK}/probe.py condition\n'+
                    (f'ExecStartPre=/usr/bin/python3 -I {WORK}/probe.py bootstrap\n' if unit==UPDATER else '')+
                    f'ExecStartPre=/usr/bin/touch {WORK}/bootstrap-{unit}\nExecStart={command}\n'
                    f'ExecStopPost=/usr/bin/python3 -I {WORK}/probe.py post\n')
        publish(SYSTEM/DEPENDENT, f'[Unit]\nRequires={UPDATER}\nAfter={UPDATER}\n'
                f'[Service]\nType=oneshot\nRemainAfterExit=yes\nSuccessExitStatus=\nExecStartPre=/usr/bin/python3 -I {WORK}/probe.py condition\n'
                f'ExecStartPre=/usr/bin/python3 -I {WORK}/probe.py prerequisite\n'
                f'ExecStart=/usr/bin/touch {WORK}/dependent-started\n')
        publish(SYSTEM/SLICE, '[Slice]\nTasksAccounting=yes\n')
        publish(SYSTEM/CHILD, f'[Service]\nType=exec\nSlice={SLICE}\nExecStart=/usr/bin/sleep 120\n')
        publish(SYSTEM/READER, f'[Service]\nType=oneshot\nExecStart=/usr/bin/python3 -I {WORK}/probe.py stopped\n'
                'Environment=B03_RESTRICTED_READER=1\nRuntimeDirectory=b03-proof-callback\nNoNewPrivileges=true\nProtectSystem=strict\nProtectHome=true\n'
                'PrivateTmp=true\nCapabilityBoundingSet=CAP_NET_ADMIN\nRestrictAddressFamilies=AF_UNIX AF_NETLINK\n'
                f'ReadWritePaths={c.DIRECTORY} /etc/systemd/system /run/systemd/system -/etc/polymind -/opt/polymind\n'
                'TimeoutStartSec=30\nTimeoutStopSec=15\n')
        publish(SYSTEM/FAILED, '[Service]\nType=oneshot\nExecStart=/usr/bin/false\nRuntimeDirectory=b03-proof-callback-fail\n')
        publish(SYSTEM/TIMED_OUT, '[Service]\nType=oneshot\nExecStart=/usr/bin/sleep 30\n'
                'RuntimeDirectory=b03-proof-callback-timeout\nTimeoutStartSec=1\nTimeoutStopSec=3\n')
    elif args.stage in {'reload', 'start', 'stop'}:
        run('daemon-reload') if args.stage == 'reload' else run(args.stage, APP, UPDATER)
        if args.stage == 'start':
            assert all((WORK/('bootstrap-'+unit)).exists() for unit in (APP,UPDATER))
    elif args.stage in {'bootstrap','prerequisite'}:
        c.guard_exists=lambda run:False
        if args.stage=='bootstrap':
            cleared=c.bootstrap_admission('clear')
            context=dict(version='phase19-bootstrap-input/1',id=cleared['id'],boot=cleared['boot'],
                         policy=c.digest(c.trusted(c.POLICY)),program=c.digest(c.trusted(c.POLICY_PROGRAM,0o644)))
            c.bootstrap_admission('record',context=context)
        else:
            c.bootstrap_admission('check')
    elif args.stage == 'dependency':
        # The updater's five-second lock refusal is followed by lock availability
        # before the dependent's ready check; missing bootstrap must STILL deny.
        authenticate(DEPENDENT)
        signal=WORK/'condition-denied'
        signal.unlink(missing_ok=True)
        with c.locked():
            before_lifecycle(('start',DEPENDENT))
            process=subprocess.Popen(['/usr/bin/systemctl','start',DEPENDENT],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
            try:
                deadline=time.monotonic()+7
                while not signal.exists() and time.monotonic()<deadline:
                    time.sleep(0.05)
                assert signal.exists(), 'updater did not report expected lock denial'
            except BaseException:
                process.kill();process.communicate(timeout=5);raise
        try:
            process.communicate(timeout=20)
        except subprocess.TimeoutExpired:
            process.kill();process.communicate(timeout=5);raise
        assert process.returncode!=0 and not (WORK/'dependent-started').exists()
        run('start',DEPENDENT)
        assert (WORK/'dependent-started').exists()
        run('stop',DEPENDENT,UPDATER)
    elif args.stage == 'condition':
        c.guard_exists = lambda run: False  # No firewall is installed by this fixture.
        c.sys.argv = ['fixture-helper', 'admission-condition']
        try:
            c.main()
        except SystemExit:
            (WORK/'condition-denied').touch()
            raise
    elif args.stage == 'post':
        calls = []
        c.os.execv = lambda binary, argv: calls.append((binary, argv))
        c.sys.argv = ['fixture-helper', 'updater-stop-post']
        c.main()  # Real SERVICE_RESULT, captured policy exec; never actual nft.
        with (WORK/'post.jsonl').open('a') as log:
            log.write(json.dumps({'result': os.environ.get('SERVICE_RESULT'), 'withdraw': bool(calls)})+'\n')
    elif args.stage == 'exec-condition':
        run('stop', APP, UPDATER)
        for phase in ('active', 'stopped', 'retired'):
            _, state = c.read_state()
            c.change(state, phase)  # Synthetic fixture state only, never production.
            for unit in (APP, UPDATER):
                (WORK/('bootstrap-'+unit)).unlink(missing_ok=True)
            before = len((WORK/'post.jsonl').read_text().splitlines())
            run('start', APP, UPDATER)
            records = [json.loads(line) for line in (WORK/'post.jsonl').read_text().splitlines()[before:]]
            assert len(records) == 2 and all(r == {'result': 'exec-condition', 'withdraw': False} for r in records)
            for unit in (APP, UPDATER):
                assert not (WORK/('bootstrap-'+unit)).exists()
                data = c.properties(unit, c.command)
                assert (data['ActiveState'],data['SubState'],data['Job'],data['MainPID'],data['ControlPID']) == ('inactive','dead','','0','0')
        _, state = c.read_state()
        c.change(state, 'active')
    elif args.stage == 'active':
        _, state = c.read_state()
        c.change(state, 'active')
        c.guard_exists = lambda run: True
        for unit in (APP, UPDATER):
            # Record actual cgroup identity before consequential shutdown.
            print('BEFORE', unit, c.properties(unit, c.command), flush=True)
            try:
                c.quiet(unit, c.command, context=context(c, unit))
            except c.ContainmentError as exc:
                assert str(exc) == 'SERVICE_ACTIVE_OR_NONTERMINAL', str(exc)
            else:
                raise AssertionError('active fixture falsely accepted')
    elif args.stage == 'inhibit':
        for unit in (APP, UPDATER):
            publish(RUNTIME/(unit+'.d')/c.INHIBIT_NAME, c.INHIBIT_RAW.decode())
        publish(c.UPDATER_GATE, c.UPDATER_GATE_RAW.decode())
        run('mask', '--runtime', APP, UPDATER)
        run('disable', APP, UPDATER)
        run('daemon-reload')
        c.guard_exists = lambda run: True
        for unit in (APP, UPDATER):
            c.check_inhibited(unit, c.command, context=context(c, unit))
    elif args.stage == 'restored-status':
        authenticate(UPDATER)
        ledger=verify_files()
        unit=SYSTEM/UPDATER; original=ledger[str(unit)]['raw']
        changed=original+'\n[Service]\nSuccessExitStatus=1 42 255 SIGTERM\nExecCondition=-/usr/bin/true\n'
        unit.write_text(changed)
        ledger[str(unit)]=file_record(unit,changed);save_json('owned.json',ledger)
        runtime=RUNTIME/(UPDATER+'.d')/c.INHIBIT_NAME
        remove_owned(runtime)
        run('daemon-reload')
        (WORK/('bootstrap-'+UPDATER)).unlink(missing_ok=True)
        run('start',UPDATER)
        data=c.properties(UPDATER,c.command)
        assert data['SuccessExitStatus']=='' and data['ActiveState']=='inactive'
        assert not (WORK/('bootstrap-'+UPDATER)).exists()
        ledger=verify_files();unit.write_text(original)
        ledger[str(unit)]=file_record(unit,original)
        # Recreate only this transaction's deliberately removed runtime file.
        del ledger[str(runtime)];save_json('owned.json',ledger)
        publish(runtime,c.INHIBIT_RAW.decode())
        run('daemon-reload')
    elif args.stage == 'stopped':
        if os.environ.get('B03_RESTRICTED_READER')=='1':
            status=c.pairs(line.split(':',1) for line in c.bounded_read('/proc/self/status').splitlines())
            assert all(int(status[field].strip(),16)==1<<12 for field in ('CapEff','CapPrm','CapBnd'))
        stopped(c)
    elif args.stage == 'kernel':
        # A harmless systemd-owned empty slice supplies existing-group evidence.
        # It also supplies a real recursive-positive case with a child service.
        run('start', SLICE)
        with c.CgroupProof(SLICE, c.Operations(c.command)) as group:
            assert group.group is not None
            print('KERNEL_EMPTY', group.read_at('cgroup.events'), flush=True)
            group.revalidate()
        run('start', CHILD)
        events = c.bounded_read(c.CGROUP_ROOT+'/system.slice/'+SLICE+'/cgroup.events', 4096)
        assert 'populated 1' in events.splitlines()
        print('KERNEL_DESCENDANT', events, flush=True)
        try:
            with c.CgroupProof(SLICE, c.Operations(c.command)):
                raise AssertionError('populated descendant falsely accepted')
        except c.ContainmentError as exc:
            assert str(exc) == 'RESIDUAL_OR_UNKNOWN_CGROUP_TASKS', str(exc)
        run('stop', CHILD)
        with c.CgroupProof(SLICE, c.Operations(c.command)) as group:
            group.revalidate()
        run('stop', SLICE)
    elif args.stage == 'lifetime':
        run('start', READER)  # Actual sandbox and successful RuntimeDirectory cleanup.
        for unit in (FAILED, TIMED_OUT):
            try:
                run('start', unit)
            except subprocess.CalledProcessError:
                pass
            else:
                raise AssertionError('negative lifecycle fixture unexpectedly succeeded')
        for suffix in ('', '-fail', '-timeout'):
            assert not Path('/run/b03-proof-callback'+suffix).exists()
        c.read_state()  # Persistent fixture marker/custody survived all cleanup.
        for unit in (APP, UPDATER):
            (WORK/('bootstrap-'+unit)).unlink(missing_ok=True)
        run('start', APP, UPDATER)  # Skipped starts can report success.
        for unit in (APP, UPDATER):
            assert not (WORK/('bootstrap-'+unit)).exists()
        stopped(c)  # Actual lifecycle/kernel evidence, not systemctl return alone.
    elif args.stage == 'absent':
        c.guard_exists = lambda run: True
        contexts = {unit: context(c, unit) for unit in (APP, UPDATER)}
        for unit in (APP, UPDATER):
            c.quiet(unit, c.command, context=contexts[unit])
            contexts[unit].update(prior=True, definition=None)
        for unit in (APP, UPDATER):
            authenticate(unit)
            remove_owned(SYSTEM/unit)  # Authenticated fixture-only absent before-state.
        run('daemon-reload')
        for unit in (APP, UPDATER):
            c.check_inhibited(unit, c.command, context=contexts[unit])
            print('ABSENT', unit, c.quiet(unit, c.command, context=contexts[unit]), flush=True)
            try:
                c.quiet(unit, c.command)
            except c.ContainmentError as exc:
                assert str(exc) == 'UNBOUND_MASKED_UNIT', str(exc)
            else:
                raise AssertionError('unbound absent unit accepted')
        (WORK/'complete').touch(exist_ok=False)
    else:
        assert (WORK/'complete').is_file(), 'incomplete probe: retain evidence, use scoped recovery'
        verify_files()
        run('stop', *UNITS)
        for unit in UNITS:
            props=systemctl_raw('show',unit,'--all','--property=ActiveState,MainPID,ControlPID,Job')
            values=dict(line.split('=',1) for line in props.splitlines())
            assert values['ActiveState'] in {'inactive','failed'} and values['Job']==''
            if unit.endswith('.service'):assert values['MainPID']==values['ControlPID']=='0'
        ledger=verify_files()
        allowed = {str(SYSTEM/unit) for unit in UNITS}
        allowed.update({str(c.APP_GATE), str(c.UPDATER_GATE), str(c.DOCKER_GATE), str(c.POLICY_PROGRAM)})
        allowed.update(str(RUNTIME/(unit+'.d')/c.INHIBIT_NAME) for unit in (APP,UPDATER))
        assert set(ledger) == allowed, 'fixture inventory mismatch; never delete arbitrary ledger paths'
        for name, entry in ledger.items():
            path=Path(name)
            if path.parent == WORK:continue  # Retain private synthetic evidence.
            assert not path.is_symlink(), 'foreign fixture symlink'
            if not path.exists():
                assert name in {str(SYSTEM/APP), str(SYSTEM/UPDATER)}
                continue
            assert not path.is_symlink() and path.read_text()==entry['raw']
            path.unlink()
            if path.parent.name.endswith('.d'):path.parent.rmdir()
        for unit in (APP,UPDATER):
            mask=RUNTIME/unit
            assert mask.is_symlink() and mask.readlink()==Path('/dev/null')
            mask.unlink()
        systemctl_raw('daemon-reload')
    print('fixture stage', args.stage, 'elapsed_seconds', round(time.monotonic()-started, 3), flush=True)


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError, AssertionError, subprocess.SubprocessError) as exc:
        raise SystemExit('fixture STOP: ' + str(exc)) from None
