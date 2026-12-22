"""Pure state/transaction and service-contract checks; never touches host rules."""
import json
import errno
import os
import stat
from contextlib import nullcontext
import subprocess
import sys
from pathlib import Path

import pytest

from deployment.phase19 import network_containment as c


@pytest.mark.parametrize('raw', ['{"id":1,"id":2}', '{', '[]'])
def test_invalid_json_or_duplicate_state_fields(raw):
    if raw == '[]':
        assert not isinstance(c.decode(raw), dict)
    else:
        with pytest.raises(ValueError):
            c.decode(raw)


@pytest.fixture
def records(tmp_path, monkeypatch):
    monkeypatch.setattr(c, 'DIRECTORY', tmp_path)
    for name in ('lock', 'seal.json', 'state.json'):
        (tmp_path/name).write_text('fixture')
    program, docker, app = b'fixture-program', b'fixture-docker-gate', b'fixture-app-gate'
    seal = {'version':'phase19-containment-seal/1', 'id':'a'*32,
            'program_sha256':c.digest(program), 'docker_gate_sha256':c.digest(docker),
            'application_gate_sha256':c.digest(app), 'boot_id':'00000000-0000-0000-0000-000000000001'}
    state = {'version':'phase19-containment-state/1', 'id':'a'*32, 'phase':'ready'}
    def trusted(path, mode=0o600):
        if Path(path).name == 'seal.json':return json.dumps(seal).encode()
        if Path(path).name == 'state.json':return json.dumps(state).encode()
        if Path(path) == c.DOCKER_GATE:return docker
        if Path(path) == c.APP_GATE:return app
        return program
    monkeypatch.setattr(c, 'trusted', trusted)
    return seal,state,tmp_path


@pytest.mark.parametrize('fault', ['phase','id','seal_id','version','program','docker','app','boot','extra','partial'])
def test_strict_state_identity_and_schema(records, fault):
    seal,state,directory = records
    assert c.read_state() == (seal,state)
    if fault == 'phase':state['phase']='unknown'
    if fault == 'id':state['id']='b'*32
    if fault == 'seal_id':seal['id']='not-a-deployment'
    if fault == 'version':state['version']='old'
    if fault in {'program','docker','app'}:
        key={'program':'program_sha256','docker':'docker_gate_sha256','app':'application_gate_sha256'}[fault]
        seal[key]='0'*64
    if fault == 'boot':seal['boot_id']='not-a-boot'
    if fault == 'extra':state['unexpected']=True
    if fault == 'partial':(directory/'pending-interrupted').write_bytes(b'{')
    with pytest.raises(ValueError):c.read_state()


def test_atomic_write_failure_keeps_previous_state(tmp_path, monkeypatch):
    monkeypatch.setattr(c,'DIRECTORY',tmp_path)
    original=b'{"phase":"ready"}\n'
    (tmp_path/'state.json').write_bytes(original)
    def fail(*args):raise OSError('synthetic rename failure')
    monkeypatch.setattr(c.os,'replace',fail)
    with pytest.raises(OSError):c.write('state.json',{'phase':'active'})
    assert (tmp_path/'state.json').read_bytes()==original
    assert not list(tmp_path.glob('pending-*'))


def test_exclusive_provision_never_overwrites(tmp_path, monkeypatch):
    monkeypatch.setattr(c,'DIRECTORY',tmp_path)
    c.write('seal.json',{'version':'fixture'},exclusive=True)
    original=(tmp_path/'seal.json').read_bytes()
    with pytest.raises(FileExistsError):c.write('seal.json',{'version':'different'},exclusive=True)
    assert (tmp_path/'seal.json').read_bytes()==original


def test_service_transaction_and_persistent_admission_contract():
    root=Path(__file__).resolve().parents[2]/'deployment/phase19'
    engage=(root/'polymind-containment-engage.service').read_text()
    callback=(root/'polymind-network-rollback.service').read_text()
    network=(root/'polymind-network.service').read_text()
    gate=(root/'docker-containment.conf').read_text()
    for unit in (engage,callback,network):
        assert 'ProtectSystem=strict' in unit and 'ProtectHome=true' in unit
        assert 'CapabilityBoundingSet=CAP_NET_ADMIN' in unit
        assert 'ReadWritePaths=' in unit and str(c.DIRECTORY) in unit
        assert 'KillMode=control-group' in unit
    assert 'ExecStart=' in engage and 'network_containment.py engage' in engage
    assert 'ExecStopPost=' in engage and 'network_containment.py engage' in engage
    assert 'Requires=' not in engage and 'After=docker' not in engage
    assert 'ExecStopPost=/usr/bin/python3 -I /usr/local/lib/polymind/network_containment.py engage' in callback
    assert 'ExecStartPre=' in gate and 'network_containment.py admit' in gate
    assert c.APP_GATE.parent != c.DOCKER_GATE.parent


def test_nonroot_cli_cannot_claim_admission():
    import os
    if os.geteuid()==0:
        pytest.skip('root admission exercised in isolated fixture')
    result=subprocess.run([sys.executable,'-I',c.__file__,'admit'],capture_output=True,check=False)
    assert result.returncode!=0 and b'root custody required' in result.stderr


@pytest.mark.parametrize('field,value,classification', [
    ('ActiveState','active','SERVICE_ACTIVE_OR_NONTERMINAL'),
    ('MainPID','1','RESIDUAL_TASKS'),('ControlPID','2','RESIDUAL_TASKS'),
    ('TasksCurrent','1','RESIDUAL_TASKS'),('TasksCurrent','unknown','UNSUPPORTED_ACCOUNTING')])
def test_retirement_requires_complete_process_quiescence(shutdown,field,value,classification):
    shutdown.data[field]=value
    with pytest.raises(c.ContainmentError,match=classification):c.quiet(c.APP,shutdown.run)


def test_external_work_budget_is_shared_across_calls(monkeypatch):
    now, observed = [100.0], []
    monkeypatch.setattr(c.time, 'monotonic', lambda: now[0])
    def run(args, *, data=None, timeout=8):
        observed.append(timeout)
        return ''
    bounded = c.Operations(run)
    now[0] += 20  # Lock waiting must not consume the external-work budget.
    bounded(['first'])
    now[0] += 6
    bounded(['second'])
    now[0] += 2
    with pytest.raises(c.ContainmentError):bounded(['must-not-execute'])
    assert observed == [8, 2]
    assert c.LOCK_WAIT + c.OPERATION_BUDGET < 15


@pytest.mark.parametrize('state', ['inactive', 'failed'])
def test_complete_service_proof_accepts_only_explicit_zero_tasks(state, monkeypatch):
    monkeypatch.setattr(c, 'proof_context', lambda *args: nullcontext())
    # Legacy four-property records no longer establish independent evidence.
    with pytest.raises(c.ContainmentError):
        c.quiet(c.APP, lambda _, **kwargs: f'ActiveState={state}\nMainPID=0\nControlPID=0\nTasksCurrent=0\n')


@pytest.mark.parametrize('tasks', [None, '', '[not set]', '[notset]', 'infinity', 'n/a'])
def test_unavailable_task_accounting_is_not_stop_proof(shutdown,tasks):
    if tasks is None:
        del shutdown.data['TasksCurrent']
        expected='MISSING_PROPERTIES'
    elif tasks=='[not set]':
        shutdown.data['TasksCurrent']=tasks
        (shutdown.group/'cgroup.events').write_text('populated 1\n')
        expected='RESIDUAL_OR_UNKNOWN_CGROUP_TASKS'
    else:
        shutdown.data['TasksCurrent']=tasks
        expected='UNSUPPORTED_ACCOUNTING'
    with pytest.raises(c.ContainmentError,match=expected):c.quiet(c.APP,shutdown.run)


def test_stop_query_failure_is_not_proof(monkeypatch):
    monkeypatch.setattr(c, 'proof_context', lambda *args: nullcontext())
    def run(_, **kwargs):raise subprocess.TimeoutExpired('synthetic query', 8)
    with pytest.raises(subprocess.TimeoutExpired):c.quiet(c.APP, run)


def test_missing_state_path_is_optional_without_broader_writable_access():
    root = Path(__file__).resolve().parents[2]/'deployment/phase19'
    for name in ('polymind-containment-engage.service', 'polymind-network.service', 'polymind-network-rollback.service'):
        text = (root/name).read_text()
        paths = next(line.split('=',1)[1].split() for line in text.splitlines() if line.startswith('ReadWritePaths='))
        expected = ['-' + str(c.DIRECTORY)]
        if name == 'polymind-network-rollback.service':
            expected = ['/etc/systemd/system', '/etc/polymind', '/opt/polymind', '/run/systemd/system', *expected]
        assert paths == expected
        assert 'ProtectSystem=strict' in text and 'CapabilityBoundingSet=CAP_NET_ADMIN' in text
        assert 'StateDirectory=' not in text  # Never manufacture a ready deployment.


@pytest.fixture
def shutdown(tmp_path, monkeypatch):
    """Synthetic kernel tree. Namespace, root custody and fs magic are injected;
    actual openat/no-follow, inode/mount checks and bounded reads still execute.
    No systemd/cgroup operation is performed on the host.
    """
    monkeypatch.setattr(c, 'SYSTEM', tmp_path/'etc/systemd/system')
    monkeypatch.setattr(c, 'RUNTIME', tmp_path/'run/systemd/system')
    c.SYSTEM.mkdir(parents=True)
    c.RUNTIME.mkdir(parents=True)
    monkeypatch.setattr(c, 'UPDATER_GATE', c.SYSTEM/(c.UPDATER+'.d')/'polymind-containment.conf')
    c.UPDATER_GATE.parent.mkdir()
    c.UPDATER_GATE.write_bytes(c.UPDATER_GATE_RAW)
    for unit in (c.APP, c.UPDATER):
        (c.SYSTEM/unit).write_bytes(b'[Service]\nType=oneshot\n')
        directory = c.RUNTIME/(unit+'.d')
        directory.mkdir()
        (directory/c.INHIBIT_NAME).write_bytes(c.INHIBIT_RAW)
    base = tmp_path/'sys/fs/cgroup/system.slice'
    base.mkdir(parents=True)
    group = base/c.APP
    group.mkdir()
    (group/'cgroup.events').write_text('populated 0\nfrozen 0\n')
    (group/'pids.current').write_text('0\n')
    fd = os.open(tmp_path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        fields = dict(line.split(':',1) for line in Path('/proc/self/fdinfo/'+str(fd)).read_text().splitlines())
        info=os.fstat(fd)
        mount=(fields['mnt_id'].strip(),f'{os.major(info.st_dev)}:{os.minor(info.st_dev)}')
    finally:os.close(fd)
    monkeypatch.setattr(c, 'proof_context', lambda *args: nullcontext())
    monkeypatch.setattr(c, 'namespace_mapping', lambda: mount)
    monkeypatch.setattr(c, 'cgroup_filesystem', lambda fd: None)
    monkeypatch.setattr(c, 'root_owned', lambda info: True)
    original_lstat = Path.lstat
    def synthetic_root_metadata(path):
        info = original_lstat(path)
        if path == Path('/tmp'):
            # /tmp represents the fixture's trusted virtual root ancestor.
            values = list(info);values[0] = stat.S_IFDIR | 0o755
            return os.stat_result(values)
        return info
    monkeypatch.setattr(Path, 'lstat', synthetic_root_metadata)
    original_open = c.directory_fd
    def opening(path, *, parent=None):
        return original_open(str(tmp_path) if path=='/' and parent is None else path,parent=parent)
    monkeypatch.setattr(c, 'directory_fd', opening)
    monkeypatch.setattr(c, 'trusted', lambda path, mode=0o600: Path(path).read_bytes())
    data = dict(Id=c.APP, LoadState='loaded', ActiveState='inactive', SubState='dead',
                Job='', MainPID='0', ControlPID='0', TasksCurrent='[not set]',
                ControlGroup='', Slice='system.slice', InvocationID='a'*32,
                FragmentPath=str(c.SYSTEM/c.APP),
                DropInPaths=str(c.RUNTIME/(c.APP+'.d')/c.INHIBIT_NAME)+' '+str(c.APP_GATE),
                Restart='no', NeedDaemonReload='no', SuccessExitStatus='')
    class Fixture:
        calls=0
        extra=''
        hook=None
        def __init__(self):self.data=data;self.group=group;self.root=tmp_path;self.mount=mount
        def run(self,args,**kwargs):
            self.calls+=1
            if self.hook:self.hook(self.calls)
            return '\n'.join(k+'='+v for k,v in self.data.items())+'\n'+self.extra
        def remove_group(self):
            for path in self.group.iterdir():path.unlink()
            self.group.rmdir()
    return Fixture()


@pytest.mark.parametrize('tasks', ['0', '[not set]'])
@pytest.mark.parametrize('state', ['inactive','failed'])
def test_255_empty_cgroup_complete_proof(shutdown,tasks,state):
    shutdown.data.update(TasksCurrent=tasks,ActiveState=state,SubState='dead' if state=='inactive' else 'failed')
    assert c.quiet(c.APP,shutdown.run)=='VERIFIED_EMPTY_CGROUP'
    assert shutdown.calls==2


@pytest.mark.parametrize('unit',[c.APP,c.UPDATER])
def test_pruned_oneshot_or_exec_canonical_absence(shutdown,unit):
    shutdown.remove_group()
    shutdown.data.update(Id=unit, FragmentPath=str(c.SYSTEM/unit),
                         DropInPaths=str(c.RUNTIME/(unit+'.d')/c.INHIBIT_NAME)+(' '+str(c.APP_GATE) if unit==c.APP else ' '+str(c.UPDATER_GATE)))
    assert c.quiet(unit,shutdown.run)=='VERIFIED_REMOVED_CGROUP'


@pytest.mark.parametrize('field,value',[
    ('Id','other.service'),('LoadState','not-found'),('LoadState','masked'),
    ('ActiveState','active'),('ActiveState','activating'),('ActiveState','deactivating'),
    ('SubState','auto-restart'),('SubState','stop-sigterm'),('MainPID','1'),('ControlPID','2'),
    ('Job','12'),('Job','0'),('Job','0 /'),('TasksCurrent','1'),('TasksCurrent','42'),
    ('TasksCurrent','[notset]'),('TasksCurrent','unknown'),('TasksCurrent','infinity'),
    ('TasksCurrent',''),('TasksCurrent','00'),('TasksCurrent','-1'),
    ('Slice','user.slice'),('ControlGroup','/'),('ControlGroup','/system.slice/../other'),
    ('ControlGroup','/other.slice/polymind.service'),('Restart','on-failure'),
    ('NeedDaemonReload','yes'),('InvocationID','invalid'),('FragmentPath','/tmp/unit'),
    ('DropInPaths',''),('DropInPaths','/etc/systemd/system/polymind.service.d/99-polymind-rollback.conf'),
])
def test_shutdown_invalid_or_contradictory_properties(shutdown,field,value):
    shutdown.data[field]=value
    with pytest.raises(c.ContainmentError):c.quiet(c.APP,shutdown.run)


@pytest.mark.parametrize('field',c.PROPERTIES)
def test_missing_required_property(shutdown,field):
    del shutdown.data[field]
    with pytest.raises(c.ContainmentError):c.quiet(c.APP,shutdown.run)


@pytest.mark.parametrize('extra',['TasksCurrent=1\nTasksCurrent=0\n','TasksCurrent=0\n','garbage\n','Unknown=0\n'])
def test_duplicate_positive_then_zero_and_malformed_records(shutdown,extra):
    shutdown.extra=extra
    with pytest.raises(c.ContainmentError):c.quiet(c.APP,shutdown.run)


@pytest.mark.parametrize('events',['populated 1\n','populated 0\npopulated 0\n','frozen 0\n',
                                  'populated false\n','populated 0 extra\n','', 'populated 0\nbad\n'])
def test_bad_or_populated_events(shutdown,events):
    shutdown.data['TasksCurrent']='0'
    (shutdown.group/'cgroup.events').write_text(events)
    # Empty direct cgroup.procs cannot override recursively populated evidence.
    (shutdown.group/'cgroup.procs').write_text('')
    with pytest.raises(c.ContainmentError):c.quiet(c.APP,shutdown.run)


@pytest.mark.parametrize('pids',['1','42','unknown',''])
def test_contradictory_pids_current(shutdown,pids):
    (shutdown.group/'pids.current').write_text(pids)
    with pytest.raises(c.ContainmentError):c.quiet(c.APP,shutdown.run)


def test_absent_pids_controller_does_not_invalidate_core_evidence(shutdown):
    (shutdown.group/'pids.current').unlink()
    assert c.quiet(c.APP,shutdown.run)=='VERIFIED_EMPTY_CGROUP'


@pytest.mark.parametrize('fault',['missing-events','symlink-events','symlink-group','not-directory','permission'])
def test_kernel_access_failure_never_means_removal(shutdown,monkeypatch,fault):
    if fault=='missing-events':(shutdown.group/'cgroup.events').unlink()
    if fault=='symlink-events':
        (shutdown.group/'cgroup.events').unlink();(shutdown.group/'cgroup.events').symlink_to('/dev/null')
    if fault in {'symlink-group','not-directory'}:
        shutdown.remove_group()
        if fault=='symlink-group':shutdown.group.symlink_to(shutdown.root,target_is_directory=True)
        else:shutdown.group.write_text('fixture')
    if fault=='permission':
        original=c.directory_fd
        def deny(path,**kwargs):
            if path==c.APP:raise PermissionError(errno.EACCES,'synthetic')
            return original(path,**kwargs)
        monkeypatch.setattr(c,'directory_fd',deny)
    with pytest.raises((c.ContainmentError,OSError)):c.quiet(c.APP,shutdown.run)


@pytest.mark.parametrize('fault',['disappear','replace','recreate','lifecycle','invocation','config','deadline'])
def test_revalidation_races_fail_closed(shutdown,monkeypatch,fault):
    if fault=='recreate':shutdown.remove_group()
    if fault=='deadline':
        now=[0.0];monkeypatch.setattr(c.time,'monotonic',lambda:now[0])
    def hook(count):
        if count!=2:return
        if fault in {'disappear','replace'}:
            # Keep old inode allocated so the fixture cannot accidentally reuse it.
            shutdown.group.rename(shutdown.group.with_name('old'))
        if fault in {'replace','recreate'}:
            shutdown.group.mkdir();(shutdown.group/'cgroup.events').write_text('populated 0\n')
        if fault=='lifecycle':shutdown.data['Job']='123'
        if fault=='invocation':shutdown.data['InvocationID']='b'*32
        if fault=='config':shutdown.data['DropInPaths']+=' /etc/foreign.conf'
        if fault=='deadline':now[0]=9
    shutdown.hook=hook
    with pytest.raises(c.ContainmentError):c.quiet(c.APP,shutdown.run)


def test_changed_kernel_mount_fails_after_snapshot(shutdown,monkeypatch):
    seen=[0]
    def mapping():
        seen[0]+=1
        return shutdown.mount if seen[0]==1 else ('other',shutdown.mount[1])
    monkeypatch.setattr(c,'namespace_mapping',mapping)
    with pytest.raises(c.ContainmentError):c.quiet(c.APP,shutdown.run)


def test_conflicting_loaded_override_or_modified_dropin(shutdown):
    path=c.RUNTIME/(c.APP+'.d')/c.INHIBIT_NAME
    path.write_text('[Service]\nRestart=always\n')
    with pytest.raises(c.ContainmentError):c.quiet(c.APP,shutdown.run)


def test_bound_masked_restoration_and_repeat_without_prior_refusal(shutdown):
    (c.SYSTEM/c.APP).unlink()
    (c.RUNTIME/c.APP).symlink_to('/dev/null')
    shutdown.data.update(LoadState='masked', FragmentPath=str(c.RUNTIME/c.APP),NeedDaemonReload='yes',Slice='')
    context={'definition':None,'prior':True} # custody/id/boot are covered by proof_context tests.
    assert c.quiet(c.APP,shutdown.run,context=context)=='VERIFIED_EMPTY_CGROUP'
    shutdown.remove_group()
    assert c.quiet(c.APP,shutdown.run,context=context)=='VERIFIED_REMOVED_CGROUP'
    for context in (None,{'definition':None,'prior':False},{'definition':'a'*64,'prior':True}):
        with pytest.raises(c.ContainmentError):c.quiet(c.APP,shutdown.run,context=context)


@pytest.mark.parametrize('fault',['foreign-mask','definition-present','symlink-definition'])
def test_unverified_masked_absence_rejected(shutdown,fault):
    (c.SYSTEM/c.APP).unlink()
    (c.RUNTIME/c.APP).symlink_to('/tmp/foreign' if fault=='foreign-mask' else '/dev/null')
    if fault=='definition-present':(c.SYSTEM/c.APP).write_text('foreign')
    if fault=='symlink-definition':(c.SYSTEM/c.APP).symlink_to('/dev/null')
    shutdown.data.update(LoadState='masked',FragmentPath=str(c.RUNTIME/c.APP),NeedDaemonReload='yes',Slice='')
    with pytest.raises(c.ContainmentError):c.quiet(c.APP,shutdown.run,context={'definition':None,'prior':True})


def test_approved_loaded_original_hash_must_match(shutdown):
    context={'definition':c.digest((c.SYSTEM/c.APP).read_bytes()),'prior':True}
    assert c.quiet(c.APP,shutdown.run,context=context)=='VERIFIED_EMPTY_CGROUP'
    context['definition']='0'*64
    with pytest.raises(c.ContainmentError):c.quiet(c.APP,shutdown.run,context=context)


@pytest.mark.parametrize('phase',['ready','active','stopped','retired'])
def test_updater_admission_phase_and_no_guard_mutation(records,monkeypatch,phase):
    seal,state,_=records
    state['phase']=phase
    monkeypatch.setattr(c,'locked',lambda:nullcontext())
    monkeypatch.setattr(c,'boot_id',lambda:seal['boot_id'])
    calls=[]
    def run(args,**kwargs):calls.append(args);return '{"nftables":[]}'
    if phase=='ready':c.admission_condition(run)
    else:
        with pytest.raises(c.ContainmentError):c.admission_condition(run)
    assert all(call[:4]==['/usr/sbin/nft','-j','list','tables'] for call in calls)


@pytest.mark.parametrize('fault',['boot','missing','untrusted','lock','guard'])
def test_updater_admission_unavailable_is_denied(records,monkeypatch,fault):
    seal,_,_=records
    monkeypatch.setattr(c,'locked',lambda:nullcontext())
    monkeypatch.setattr(c,'boot_id',lambda:'mismatch' if fault=='boot' else seal['boot_id'])
    if fault in {'missing','untrusted'}:
        def invalid():raise c.ContainmentError('synthetic unavailable state')
        monkeypatch.setattr(c,'read_state',invalid)
    if fault=='lock':
        def busy():raise c.LockBusy('synthetic lock contention')
        monkeypatch.setattr(c,'locked',busy)
    monkeypatch.setattr(c,'guard_exists',lambda _:fault=='guard')
    with pytest.raises(c.ContainmentError):c.admission_condition(lambda *a,**k:'')


def test_proof_context_binds_deployment_boot_and_marker(records,monkeypatch):
    seal,state,_=records;state['phase']='active'
    monkeypatch.setattr(c,'locked',lambda:nullcontext())
    monkeypatch.setattr(c,'boot_id',lambda:seal['boot_id'])
    monkeypatch.setattr(c,'guard_exists',lambda _:True)
    context={'id':seal['id'],'boot':seal['boot_id'],'definition':'a'*64,'prior':True}
    with c.proof_context(context,c.Operations(lambda *a,**k:'')):pass
    for key,value in [('id','b'*32),('boot','other'),('prior',1),('definition','bad')]:
        with pytest.raises(c.ContainmentError):
            with c.proof_context(dict(context,**{key:value}),c.Operations(lambda *a,**k:'')):pass
    with pytest.raises(c.ContainmentError):
        with c.proof_context(context,c.Operations(lambda *a,**k:'')):
            state['phase']='stopped'


@pytest.mark.parametrize('raw',[
    '', '1 0 0:29 / /sys/fs/cgroup rw - cgroup none rw\n',
    '1 0 0:29 /wrong /sys/fs/cgroup rw - cgroup2 none rw\n',
    '1 0 0:29 / /elsewhere rw - cgroup2 none rw\n',
    '1 0 0:29 / /sys/fs/cgroup rw - cgroup2 none rw\n2 1 0:30 / /sys/fs/cgroup/system.slice rw - tmpfs none rw\n',
])
def test_bad_mount_or_hybrid_mapping_rejected(raw):
    with pytest.raises(c.ContainmentError):c.mount_record(raw)


def test_cgroup_mount_record_and_filesystem_magic(tmp_path):
    assert c.mount_record('12 3 0:29 / /sys/fs/cgroup ro - cgroup2 cgroup rw\n')==('12','0:29')
    fd=os.open(tmp_path,os.O_RDONLY|os.O_DIRECTORY)
    try:
        with pytest.raises(c.ContainmentError):c.cgroup_filesystem(fd)
    finally:os.close(fd)


def test_foreign_cgroup_directory_custody_is_rejected(tmp_path,monkeypatch):
    monkeypatch.setattr(c,'root_owned',lambda _:False)
    with pytest.raises(c.ContainmentError):c.directory_fd(tmp_path)


def test_updater_condition_and_stop_post_contract(monkeypatch):
    unit=Path('deployment/phase19/polymind-network.service').read_text()
    assert 'network_containment.py admission-condition' in unit
    assert 'network_containment.py updater-stop-post' in unit
    assert unit.index('ExecCondition=')<unit.index('ExecStartPre=')
    assert 'Restart=no' in unit  # First failure is terminal pending operator review.
    monkeypatch.setattr(c.os,'geteuid',lambda:0)
    monkeypatch.setattr(c.sys,'argv',['helper','updater-stop-post'])
    monkeypatch.setenv('SERVICE_RESULT','exec-condition')
    def forbidden(*args):raise AssertionError('denied condition must not withdraw/bootstrap')
    monkeypatch.setattr(c.os,'execv',forbidden)
    c.main()


def test_retirement_explicitly_blocked_without_any_mutation():
    with pytest.raises(c.ContainmentError,match='UNSUPPORTED_RETIREMENT_PROOF'):
        c.retire(lambda *a,**k:pytest.fail('retirement must not operate'))


def exact_pre_correction():
    import types
    raw=subprocess.run(['git','show','9340aed4e02f676a6b10afb4746fad241274f6b7:deployment/phase19/network_containment.py'],
                       check=True,capture_output=True,timeout=8).stdout
    module=types.ModuleType('pre_correction_containment')
    module.__file__=c.__file__
    exec(compile(raw,'<exact-pre-correction>','exec'),module.__dict__)
    return module


def test_negative_control_original_rejects_corrected_255_case(shutdown):
    old=exact_pre_correction()
    with pytest.raises(old.ContainmentError):old.quiet(c.APP,shutdown.run)
    assert c.quiet(c.APP,shutdown.run)=='VERIFIED_EMPTY_CGROUP'


def test_negative_control_unsafe_unknown_as_zero_rejected_by_kernel_proof(shutdown):
    old=exact_pre_correction()
    (shutdown.group/'cgroup.events').write_text('populated 1\nfrozen 0\n')
    def unsafe(args,**kwargs):
        return shutdown.run(args,**kwargs).replace('TasksCurrent=[not set]','TasksCurrent=0')
    assert old.quiet(c.APP,unsafe) is None  # Unsafe adapter incorrectly accepts.
    with pytest.raises(c.ContainmentError,match='CGROUP_TASKS'):c.quiet(c.APP,unsafe)


def test_negative_control_original_duplicate_bypass_is_rejected(shutdown):
    old=exact_pre_correction()
    shutdown.data['TasksCurrent']='1';shutdown.extra='TasksCurrent=0\n'
    assert old.quiet(c.APP,shutdown.run) is None
    with pytest.raises(c.ContainmentError,match='DUPLICATE'):c.quiet(c.APP,shutdown.run)


@pytest.mark.parametrize('fault',['none','namespace','manager-cgroup','manager-mount','container','pid1',
                                 'proc-root','proc-submount','nspid','missing-status','duplicate-status','denied-manager'])
def test_namespace_mapping_checks_host_manager_without_mount_namespace_equality(monkeypatch,fault):
    if fault=='namespace':
        def invalid():raise c.ContainmentError('UNSUPPORTED_NAMESPACE')
        monkeypatch.setattr(c,'initial_namespaces',invalid)
    else:monkeypatch.setattr(c,'initial_namespaces',lambda:None)
    monkeypatch.setattr(c,'filesystem_type',lambda *args:None)
    def read(path,limit=65536):
        if path=='/proc/self/status':
            if fault=='missing-status':return 'Name:\tfixture\n'
            if fault=='duplicate-status':return 'NSpid:\t1\nNSpid:\t'+str(os.getpid())+'\n'
            return 'NSpid:\t'+str(os.getpid())+(' 2' if fault=='nspid' else '')+'\n'
        if path=='/proc/1/mountinfo' and fault=='denied-manager':raise PermissionError('restricted procfs')
        if path=='/proc/1/comm':return 'codex\n' if fault=='pid1' else 'systemd\n'
        if path=='/proc/1/cgroup':return '0::/wrong\n' if fault=='manager-cgroup' else '0::/init.scope\n'
        device='0:30' if fault=='manager-mount' and '/1/' in path else '0:29'
        proc_root='/private' if fault=='proc-root' else '/'
        return ('1 0 0:1 '+proc_root+' /proc rw - proc proc rw\n12 1 '+device+' / /sys/fs/cgroup ro - cgroup2 cgroup rw\n'+
                ('13 1 0:1 / /proc/1/ns rw - proc proc rw\n' if fault=='proc-submount' else ''))
    monkeypatch.setattr(c,'bounded_read',read)
    original_exists=Path.exists
    monkeypatch.setattr(Path,'exists',lambda path:fault=='container' if str(path)=='/run/systemd/container' else original_exists(path))
    if fault=='none':assert c.namespace_mapping()==('12','0:29')
    else:
        with pytest.raises((c.ContainmentError,PermissionError)):c.namespace_mapping()


def test_missing_marker_and_changed_boot_invalidate_shutdown_context(records,monkeypatch):
    seal,state,directory=records;state['phase']='active'
    monkeypatch.setattr(c,'locked',lambda:nullcontext())
    monkeypatch.setattr(c,'guard_exists',lambda _:True)
    monkeypatch.setattr(c,'boot_id',lambda:seal['boot_id'])
    (directory/'state.json').unlink()
    with pytest.raises(c.ContainmentError):
        with c.proof_context(None,c.Operations(lambda *a,**k:'')):pass
    (directory/'state.json').write_text('fixture')
    monkeypatch.setattr(c,'boot_id',lambda:'00000000-0000-0000-0000-000000000002')
    with pytest.raises(c.ContainmentError):
        with c.proof_context(None,c.Operations(lambda *a,**k:'')):pass


def test_condition_denial_exit_one_and_normal_shutdown_withdraw(monkeypatch):
    monkeypatch.setattr(c.os,'geteuid',lambda:0)
    monkeypatch.setattr(c.sys,'argv',['helper','admission-condition'])
    def deny():raise c.ContainmentError('ADMISSION_UNAVAILABLE')
    monkeypatch.setattr(c,'admission_condition',deny)
    with pytest.raises(SystemExit) as result:c.main()
    assert not isinstance(result.value.code,int)  # SystemExit(text) => process exit 1.
    monkeypatch.setattr(c.sys,'argv',['helper','updater-stop-post'])
    monkeypatch.setenv('SERVICE_RESULT','success')
    seen=[]
    monkeypatch.setattr(c.os,'execv',lambda *args:seen.append(args))
    c.main()
    assert seen==[('/usr/bin/python3',['/usr/bin/python3','-I','/usr/local/lib/polymind/network_policy.py',
                                     'withdraw','/etc/polymind/network-policy.json'])]


def test_public_check_stopped_allowlist_is_not_broadened(monkeypatch):
    monkeypatch.setattr(c.os,'geteuid',lambda:0)
    monkeypatch.setattr(c.sys,'argv',['helper','check-stopped','docker.service'])
    with pytest.raises(SystemExit):c.main()


@pytest.mark.parametrize('mode',[0o600,0o644,0o640,0o666])
def test_original_unit_modes_follow_existing_manifest_contract(shutdown,mode):
    (c.SYSTEM/c.APP).chmod(mode)
    if mode in {0o600,0o644}:
        assert c.quiet(c.APP,shutdown.run)=='VERIFIED_EMPTY_CGROUP'
    else:
        with pytest.raises(c.ContainmentError):c.quiet(c.APP,shutdown.run)


@pytest.mark.parametrize('fault',['missing-parent','symlink-parent','not-directory-parent'])
def test_unverified_parent_absence_never_means_removed_service(shutdown,fault):
    shutdown.remove_group()
    parent=shutdown.group.parent
    parent.rmdir()
    if fault=='symlink-parent':parent.symlink_to(shutdown.root,target_is_directory=True)
    if fault=='not-directory-parent':parent.write_text('fixture')
    with pytest.raises((c.ContainmentError,OSError)):c.quiet(c.APP,shutdown.run)


def test_context_input_is_bounded_and_success_ack_is_exact(shutdown,monkeypatch,capsys):
    # Exercise the actual internal pipe parser and CLI acknowledgement, while
    # fixture proof_context injects only custody/containment as above.
    raw=json.dumps({'id':'b'*32,'boot':'fixture','definition':c.digest((c.SYSTEM/c.APP).read_bytes()),'prior':False}).encode()
    read_fd,write_fd=os.pipe()
    os.write(write_fd,raw);os.close(write_fd)
    monkeypatch.setattr(c.os,'geteuid',lambda:0)
    monkeypatch.setattr(c.sys,'argv',['helper','--context-stdin','check-stopped',c.APP])
    monkeypatch.setattr(c,'command',shutdown.run)
    with os.fdopen(read_fd,'r') as stream:
        monkeypatch.setattr(c.sys,'stdin',stream)
        c.main()
    assert capsys.readouterr().out=='stopped\n'


def test_context_input_unavailable_fails_closed(monkeypatch):
    monkeypatch.setattr(c.os,'geteuid',lambda:0)
    monkeypatch.setattr(c.sys,'argv',['helper','--context-stdin','check-stopped',c.APP])
    monkeypatch.setattr(c.select,'select',lambda *args:([],[],[]))
    with pytest.raises(SystemExit,match='CONTEXT_INPUT_UNAVAILABLE'):c.main()
