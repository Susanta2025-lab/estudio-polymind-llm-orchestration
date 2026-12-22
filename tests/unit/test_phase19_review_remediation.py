"""R01–R04 offline evidence; never operates on host PID1, nftables or cgroups."""
import errno
import hashlib
import importlib.util
import json
import os
import stat
import sys
import subprocess
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace

import pytest
from deployment.phase19 import network_containment as c
from deployment.phase19 import network_policy as policy
from deployment.phase19 import network_rollback as rollback


def load_probe():
    spec=importlib.util.spec_from_file_location('guest_probe_review',Path('tests/phase19_shutdown_guest_probe.py'))
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module


@pytest.mark.parametrize('fault',['none','private-pid','private-cgroup','private-user','wrong-type','wrong-fs','denied'])
def test_r01_self_namespace_evidence_with_restricted_capabilities(monkeypatch,fault):
    # Model CAP_NET_ADMIN in caller, broader CapPrm in PID1: dereferencing PID1
    # would deny. The corrected primitive never attempts any cross-task access.
    identities={'pid':0xeffffffc,'cgroup':0xeffffffb,'user':0xeffffffd}
    types={'pid':0x20000000,'cgroup':0x02000000,'user':0x10000000}
    opened={};closed=[]
    real_open=os.open;real_fstat=os.fstat;real_close=os.close
    def opening(path,*args,**kwargs):
        if str(path).startswith('/proc/1/ns/'):
            raise PermissionError(errno.EACCES,'PID1 permitted set exceeds caller')
        if str(path).startswith('/proc/self/ns/'):
            if fault=='denied':raise PermissionError(errno.EACCES,'self evidence inaccessible')
            fd=100+len(opened);opened[fd]=str(path).rsplit('/',1)[1];return fd
        return real_open(path,*args,**kwargs)
    def fstat(fd):
        if fd not in opened:return real_fstat(fd)
        kind=opened[fd];inode=identities[kind]
        if fault=='private-'+kind:inode=0xf0000010
        return SimpleNamespace(st_ino=inode)
    def filesystem(fd,expected):
        assert expected==0x6e736673
        if fault=='wrong-fs':raise c.ContainmentError('UNEXPECTED_FILESYSTEM_TYPE')
    monkeypatch.setattr(c.os,'open',opening);monkeypatch.setattr(c.os,'fstat',fstat)
    monkeypatch.setattr(c.os,'close',lambda fd:closed.append(fd) if fd in opened else real_close(fd))
    monkeypatch.setattr(c,'filesystem_type',filesystem)
    monkeypatch.setattr(c.fcntl,'ioctl',lambda fd,op:0 if fault=='wrong-type' else types[opened[fd]])
    if fault=='none':c.initial_namespaces();assert len(opened)==3
    else:
        with pytest.raises((c.ContainmentError,PermissionError)):c.initial_namespaces()
    assert len(closed)==len(opened)


def test_r01_negative_control_v2_cross_task_access_fails(monkeypatch):
    def observe(path):
        if path.startswith('/proc/1/ns/'):raise PermissionError(errno.EACCES,'commoncap denies')
        return SimpleNamespace(st_dev=1,st_ino=0xeffffffc)
    # Exact operation of the preserved V2 loop; no permissions are swallowed.
    with pytest.raises(PermissionError):
        own,manager=observe('/proc/self/ns/pid'),observe('/proc/1/ns/pid')
    assert Path('deployment/phase19/polymind-network-rollback.service').read_text().count('CapabilityBoundingSet=CAP_NET_ADMIN')==1
    assert 'CAP_SYS_PTRACE' not in Path('deployment/phase19/polymind-network-rollback.service').read_text()


@pytest.fixture
def bootstrap(tmp_path,monkeypatch):
    folder=tmp_path/'bootstrap';folder.mkdir(mode=0o700)
    monkeypatch.setattr(c,'BOOTSTRAP',folder/'bootstrap.json')
    monkeypatch.setattr(c,'POLICY',tmp_path/'policy.json')
    monkeypatch.setattr(c,'POLICY_PROGRAM',tmp_path/'network_policy.py')
    doc={
        'version':'phase19-network/1','valid_from':'2026-12-05T00:00:00Z','valid_until':'2026-12-31T23:59:59Z',
        'window':{'from':'2026-12-05T14:00:00Z','until':'2026-12-05T15:00:00Z',
                  'provider_enabled':False,'independent_execution_reference':None},
        'names':{k:[k.replace('_','-')+'.fixture.test'] for k in policy.PROFILES},
        'images':{k:'sha256:'+'1'*64 for k in policy.SERVICES},
        'operator_peer':'100.100.100.1','platform_interface':'eth0',
        'denied_networks':['10.0.0.0/8','168.63.129.16/32']}
    c.POLICY.write_text(json.dumps(doc));c.POLICY_PROGRAM.write_bytes(Path(policy.__file__).read_bytes())
    c.POLICY.chmod(0o600);c.POLICY_PROGRAM.chmod(0o644)
    monkeypatch.setattr(c,'trusted',lambda path,mode=0o600:Path(path).read_bytes())
    # Inject ONLY custody for unprivileged temporary files. Actual parsing,
    # source compilation, hashes, expected/observed comparison and rechecks run.
    def pinned(path,mode,limit):
        path=Path(path);info=path.stat();raw=path.read_bytes()
        assert len(raw)<=limit
        return raw,(info.st_dev,info.st_ino,info.st_size,info.st_mtime_ns,info.st_ctime_ns)
    monkeypatch.setattr(c,'pinned_input',pinned)
    monkeypatch.setattr(c,'root_owned',lambda _:True)
    monkeypatch.setattr(c,'locked',lambda:nullcontext())
    seal={'id':'a'*32,'boot_id':'00000000-0000-0000-0000-000000000001'}
    state={'phase':'ready'}
    monkeypatch.setattr(c,'read_state',lambda:(dict(seal),dict(state)))
    monkeypatch.setattr(c,'boot_id',lambda:seal['boot_id'])
    monkeypatch.setattr(c,'guard_exists',lambda _:False)
    now=policy.utc('2026-12-05T14:30:00Z')
    monkeypatch.setattr(policy.time,'time',lambda:now)
    original_snapshot = policy.snapshot
    monkeypatch.setattr(policy, 'snapshot', lambda doc, bound, **kw: original_snapshot(
        doc, bound, resolver=lambda *_: ({'93.184.216.34'}, policy.time.monotonic() + 60, []), now=now, **kw))
    # Faithful COMPLETE synthetic table: 17 chains, 10 sets, all 51 immutable
    # rules, hooks/priorities/policies and policy-derived management/time guards.
    table=SimpleNamespace(text=policy.rules(doc).split('\n',2)[2])
    calls=[]
    def run(args,**kwargs):
        calls.append(args)
        assert args==['/usr/sbin/nft','-s','-t','-y','-T','list','table','inet','polymind19']
        return table.text
    context=policy.input_context(c.POLICY.read_bytes(),c.POLICY_PROGRAM.read_bytes(),
                                 {'id':seal['id'],'boot':seal['boot_id']})
    return SimpleNamespace(seal=seal,state=state,table=table,calls=calls,run=run,
                           context=context,doc=doc,now=now,pinned=pinned)


def test_r02_ready_without_bootstrap_and_skipped_lock_then_available(bootstrap,monkeypatch):
    def busy():raise c.LockBusy('bounded lock contention')
    monkeypatch.setattr(c,'locked',busy)
    with pytest.raises(c.LockBusy):c.admission_condition(bootstrap.run)
    monkeypatch.setattr(c,'locked',lambda:nullcontext())
    c.admission_condition(bootstrap.run)  # Ready later becomes available.
    with pytest.raises((OSError,c.ContainmentError)):c.bootstrap_admission('check',bootstrap.run)
    assert all('-f' not in args for args in bootstrap.calls) # no withdrawal/recreation


def test_r02_successful_bootstrap_and_volatile_binding(bootstrap):
    c.bootstrap_admission('clear',bootstrap.run)
    c.bootstrap_admission('record',bootstrap.run,context=bootstrap.context)
    c.bootstrap_admission('check',bootstrap.run)
    ack=json.loads(c.BOOTSTRAP.read_text())
    assert ack['id']==bootstrap.seal['id'] and ack['boot']==bootstrap.seal['boot_id']
    assert ack['policy']==c.digest(c.POLICY.read_bytes())
    assert ack['program']==c.digest(c.POLICY_PROGRAM.read_bytes())
    c.bootstrap_admission('clear',bootstrap.run)
    with pytest.raises(OSError):c.bootstrap_admission('check',bootstrap.run)


@pytest.mark.parametrize('fault',['no-table','foreign','missing-chain','static-rule','stale-boot','stale-deployment','policy','program','phase','partial'])
def test_r02_invalid_or_stale_enforcement_denies(bootstrap,fault):
    c.bootstrap_admission('record',bootstrap.run,context=bootstrap.context)
    if fault=='no-table':bootstrap.table.text=''
    if fault=='foreign':bootstrap.table.text=bootstrap.table.text.replace(policy.MARKER,'foreign')
    if fault=='missing-chain':bootstrap.table.text=bootstrap.table.text.replace('chain deny','chain foreign')
    if fault=='static-rule':bootstrap.table.text=bootstrap.table.text.replace('counter drop','counter accept')
    if fault.startswith('stale-'):
        doc=json.loads(c.BOOTSTRAP.read_text());doc['boot' if fault=='stale-boot' else 'id']='wrong';c.BOOTSTRAP.write_text(json.dumps(doc))
    if fault=='policy':c.POLICY.write_text('{"changed":true}')
    if fault=='program':c.POLICY_PROGRAM.write_text('# changed')
    if fault=='phase':bootstrap.state['phase']='active'
    if fault=='partial':c.BOOTSTRAP.write_text('{')
    with pytest.raises((ValueError,OSError)):c.bootstrap_admission('check',bootstrap.run)


def test_r02_dynamic_elements_counters_and_profile_rules_not_stale_baseline(bootstrap):
    c.bootstrap_admission('record',bootstrap.run,context=bootstrap.context)
    bootstrap.table.text=bootstrap.table.text.replace('counter drop','counter packets 7 bytes 700 drop')
    # Terse observation legitimately omits mutable elements. Full dynamic rule
    # must match replace_sets, including its bounded deadline, set/ports/state.
    deadline=int(bootstrap.now)+40
    rule=f'meta time < {deadline} ip daddr @api_identity tcp dport 443 accept'
    bootstrap.table.text=bootstrap.table.text.replace('chain api_identity_live { }','chain api_identity_live { '+rule+' }')
    c.bootstrap_admission('check',bootstrap.run)


def test_r02_phase_change_during_admission_refuses(bootstrap):
    c.bootstrap_admission('record',bootstrap.run,context=bootstrap.context)
    def changing(args,**kwargs):
        bootstrap.state['phase']='active'
        return bootstrap.run(args,**kwargs)
    with pytest.raises(c.ContainmentError,match='CONTAINMENT_CONTEXT_CHANGED'):c.bootstrap_admission('check',changing)


@pytest.mark.parametrize('failure',[False,True])
def test_r02_bootstrap_record_only_after_kernel_success(bootstrap,monkeypatch,failure):
    calls=[]
    monkeypatch.setattr(policy.os,'geteuid',lambda:0)
    monkeypatch.setattr(sys,'argv',['policy','bootstrap',str(c.POLICY)])
    monkeypatch.setattr(policy,'__file__',str(c.POLICY_PROGRAM))
    monkeypatch.setattr(policy,'protected_bytes',lambda path,mode,limit,**kw:bootstrap.pinned(path,mode,limit))
    monkeypatch.setattr(policy,'containment_phase',lambda:'ready')
    def command(args,**kwargs):
        action=args[-1];calls.append(action)
        if action=='bootstrap-clear':return json.dumps(c.bootstrap_admission('clear',bootstrap.run))
        c.bootstrap_admission('record',bootstrap.run,context=json.loads(kwargs['data']))
        return 'record'
    monkeypatch.setattr(policy,'command',command)
    def apply(doc, management=None):
        calls.append('kernel-apply')
        if failure:raise policy.PolicyError('synthetic bootstrap failed')
        bootstrap.table.text=policy.rules(doc).split('\n',2)[2]
    monkeypatch.setattr(policy,'bootstrap',apply)
    program=bootstrap.pinned(c.POLICY_PROGRAM,0o644,65536)
    if failure:
        with pytest.raises(SystemExit):policy.main(program=program)
        assert calls==['bootstrap-clear','kernel-apply']
        assert not c.BOOTSTRAP.exists()
    else:
        policy.main(program=program);assert calls==['bootstrap-clear','kernel-apply','bootstrap-record']
        c.bootstrap_admission('check',bootstrap.run)


def test_r02_negative_control_old_ready_gate_is_insufficient(bootstrap):
    old=subprocess.run(['git','show','9340aed4e02f676a6b10afb4746fad241274f6b7:deployment/phase19/docker-containment.conf'],check=True,capture_output=True,text=True,timeout=8).stdout
    assert old.count('ExecStartPre=')==1 and 'admit-network' not in old
    c.admission_condition(bootstrap.run) # The old condition alone permits this.
    with pytest.raises((OSError,c.ContainmentError)):c.bootstrap_admission('check',bootstrap.run)
    gate=Path('deployment/phase19/docker-containment.conf').read_text()
    assert gate.count('ExecStartPre=')==2 and gate.index(' admit\n')<gate.index(' admit-network\n')


def merged_conditions(*fragments):
    conditions=[];success=[]
    for fragment in fragments:
        for line in fragment.decode().splitlines():
            if line.startswith('ExecCondition='):
                value=line.split('=',1)[1]
                if value:conditions.append(value)
                else:conditions=[]
            if line.startswith('SuccessExitStatus='):
                value=line.split('=',1)[1]
                if value:success+=value.split()
                else:success=[]
    return conditions,success


@pytest.mark.parametrize('status',['1','42','255','1 42 255 SIGTERM'])
def test_r03_inherited_success_and_conditions_cannot_override_gate(status):
    original=('[Service]\nSuccessExitStatus='+status+'\nExecCondition=-/usr/bin/true\nExecCondition=/usr/bin/true\n').encode()
    old=b'[Service]\nExecCondition=/usr/bin/python3 -I /usr/local/lib/polymind/network_containment.py admission-condition\nRestart=no\n'
    old_conditions,old_success=merged_conditions(original,old)
    assert status.split()[0] in old_success and old_conditions[0].startswith('-')
    conditions,success=merged_conditions(original,c.UPDATER_GATE_RAW)
    assert success==[] and len(conditions)==1 and not conditions[0].startswith('-')
    assert ' admission-condition' in conditions[0]
    assert rollback.UPDATER_GATE_RAW==c.UPDATER_GATE_RAW


def test_r03_preserves_approved_original_bytes():
    original=b'[Service]\nType=exec\nExecStart=/usr/bin/true\nSuccessExitStatus=1\n'
    before=hashlib.sha256(original).hexdigest()
    assert merged_conditions(original,c.UPDATER_GATE_RAW)[1]==[]
    assert hashlib.sha256(original).hexdigest()==before


@pytest.fixture
def probe(tmp_path,monkeypatch):
    p=load_probe();p.WORK=tmp_path/'work';p.WORK.mkdir(mode=0o700)
    p.SYSTEM=tmp_path/'etc';p.SYSTEM.mkdir();p.RUNTIME=tmp_path/'run';p.RUNTIME.mkdir()
    documents={'owned.json':{}};transaction={'transaction':'review-fixture'}
    monkeypatch.setattr(p,'owner',lambda:transaction)
    monkeypatch.setattr(p,'control_json',lambda name:json.loads(json.dumps(documents[name])))
    monkeypatch.setattr(p,'save_json',lambda name,data,**kwargs:documents.update({name:json.loads(json.dumps(data))}))
    original_lstat=Path.lstat
    def lstat(path):
        values=list(original_lstat(path));values[4]=values[5]=0;return os.stat_result(values)
    monkeypatch.setattr(Path,'lstat',lstat)
    records={};operations=[]
    for unit in p.UNITS:
        path=p.SYSTEM/unit;raw='[Unit]\nDescription=PolyMind B03 diagnostic review-fixture\n[Service]\nExecStart=/usr/bin/true\n'
        path.write_text(raw);path.chmod(0o644)
        documents['owned.json'][str(path)]=p.file_record(path,raw)
        records[unit]=dict(Id=unit,Names=unit,LoadState='loaded',ActiveState='inactive',SubState='dead',Job='',
                           FragmentPath=str(path),DropInPaths='',Transient='no',Description='PolyMind B03 diagnostic review-fixture',NeedDaemonReload='no')
    def raw(*args):
        if args[0]=='show' and args[1] in records:return '\n'.join(k+'='+v for k,v in records[args[1]].items())+'\n'
        if args[0] in {'start','stop','mask','disable','daemon-reload'}:operations.append(args)
        return ''
    monkeypatch.setattr(p,'systemctl_raw',raw)
    return SimpleNamespace(p=p,documents=documents,records=records,operations=operations)


@pytest.mark.parametrize('fault',['vendor','generated','transient','alias','pending','missing-property','duplicate'])
def test_r04_foreign_manager_identity_refused_before_stop(probe,fault):
    p=probe.p;data=probe.records[p.APP]
    if fault=='vendor':data['FragmentPath']='/usr/lib/systemd/system/'+p.APP
    if fault=='generated':data['FragmentPath']='/run/systemd/generator/'+p.APP
    if fault=='transient':data.update(Transient='yes',FragmentPath='/run/systemd/transient/'+p.APP)
    if fault=='alias':data['Names']+=' foreign.service'
    if fault=='pending':data['Job']='123'
    if fault=='missing-property':del data['Description']
    if fault=='duplicate':
        base=p.systemctl_raw
        p.systemctl_raw=lambda *args:base(*args)+'Id='+p.APP+'\n' if args[0]=='show' else base(*args)
    with pytest.raises((ValueError,AssertionError)):p.run('stop',*p.UNITS)
    assert probe.operations==[]


@pytest.mark.parametrize('fault',['replacement','partial','foreign-before-cleanup'])
def test_r04_file_identity_and_partial_preparation_protect_cleanup(probe,fault):
    p=probe.p;path=p.SYSTEM/p.APP
    if fault=='replacement':
        path.rename(path.with_suffix('.old'));path.write_text(probe.documents['owned.json'][str(path)]['raw'])
    if fault=='partial':del probe.documents['owned.json'][str(path)]
    if fault=='foreign-before-cleanup':probe.records[p.APP]['Description']='foreign process'
    with pytest.raises(ValueError):p.run('stop',*p.UNITS)
    assert probe.operations==[]


def test_r04_safe_owned_stop_authenticates_all_first(probe):
    probe.p.run('stop',*probe.p.UNITS)
    assert probe.operations==[('stop',*probe.p.UNITS)]


@pytest.mark.parametrize('source',['list-units','list-unit-files','list-jobs','alias-path','dropin-path'])
def test_r04_unused_manager_names_before_any_creation(tmp_path,monkeypatch,source):
    p=load_probe();directory=tmp_path/'vendor';directory.mkdir();calls=[]
    if source=='alias-path':(directory/'foreign-alias.service').symlink_to(p.APP)
    if source=='dropin-path':(directory/(p.APP+'.d')).mkdir()
    def raw(*args):
        calls.append(args)
        if args[0]=='show':return str(directory)+'\n'
        if args[0]==source:return 'occupied fixture identity\n'
        if args[0]=='list-unit-files':return 'docker.service enabled enabled\n'
        return ''
    monkeypatch.setattr(p,'systemctl_raw',raw)
    with pytest.raises(ValueError):p.unused_manager_names()
    assert not (tmp_path/'work').exists()
    assert all(args[0] not in {'stop','start','daemon-reload'} for args in calls)
    if source.startswith('list-'):assert calls[-1][0]==source


def test_r04_negative_control_v2_path_checks_miss_vendor(tmp_path,monkeypatch):
    p=load_probe();p.SYSTEM=tmp_path/'etc';p.RUNTIME=tmp_path/'run';p.SYSTEM.mkdir();p.RUNTIME.mkdir()
    # Exact V2 filesystem-only checks accept names already loaded from a vendor.
    for unit in p.UNITS:
        assert not (p.SYSTEM/unit).exists() and not (p.RUNTIME/unit).exists()
    monkeypatch.setattr(p,'systemctl_raw',lambda *args:str(tmp_path)+'\n' if args[0]=='show' else p.APP+' loaded vendor\n')
    with pytest.raises(ValueError):p.unused_manager_names()


@pytest.mark.parametrize('status',['1','42','255','1 42 255 SIGTERM'])
def test_r02_dependent_failure_cannot_be_reclassified_by_restored_success_status(status):
    original=('[Service]\nSuccessExitStatus='+status+'\n').encode()
    gate=Path('deployment/phase19/docker-containment.conf').read_bytes()
    assert merged_conditions(original,gate)[1]==[]
    assert b'ExecStartPre=-' not in gate
    assert gate.count(b'ExecStartPre=')==2


@pytest.mark.parametrize('status',['1','42','255','1 42 255 SIGTERM'])
def test_r03_effective_success_status_override_refused_before_proof(status):
    with pytest.raises(c.ContainmentError,match='UNSAFE_CONDITION_SUCCESS_STATUS'):
        c.effective_inhibition(c.UPDATER,{'NeedDaemonReload':'no','SuccessExitStatus':status})


def test_r04_cleanup_authenticates_before_first_stop(probe,monkeypatch):
    p=probe.p
    (p.WORK/'complete').touch()
    monkeypatch.setattr(p.os,'geteuid',lambda:0)
    monkeypatch.setattr(p,'helper',lambda:SimpleNamespace())
    monkeypatch.setattr(sys,'argv',['probe','cleanup'])
    probe.records[p.UPDATER]['FragmentPath']='/usr/lib/systemd/system/foreign.service'
    with pytest.raises(ValueError,match='foreign manager'):
        p.main()
    assert probe.operations==[]


def test_r04_normal_cleanup_removes_only_authenticated_fixture_files(probe,monkeypatch):
    p=probe.p
    helper=SimpleNamespace(APP_GATE=p.SYSTEM/(p.APP+'.d')/'polymind-containment.conf',
        UPDATER_GATE=p.SYSTEM/(p.UPDATER+'.d')/'polymind-containment.conf',
        DOCKER_GATE=p.WORK/'docker-gate.conf',POLICY_PROGRAM=p.WORK/'bootstrap-program.py',
        INHIBIT_NAME='99-polymind-rollback.conf')
    extra=[helper.APP_GATE,helper.UPDATER_GATE,helper.DOCKER_GATE,helper.POLICY_PROGRAM]
    extra += [p.RUNTIME/(unit+'.d')/helper.INHIBIT_NAME for unit in (p.APP,p.UPDATER)]
    for path in extra:
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text('[Service]\n');path.chmod(0o644)
        probe.documents['owned.json'][str(path)]=p.file_record(path,path.read_text())
    for unit in p.UNITS:
        probe.records[unit]['DropInPaths']=' '.join(str(path) for path in extra if path.parent.name==unit+'.d')
    for unit in (p.APP,p.UPDATER):(p.RUNTIME/unit).symlink_to('/dev/null')
    foreign=p.SYSTEM/'foreign.service';foreign.write_text('leave untouched')
    (p.WORK/'complete').touch()
    base=p.systemctl_raw
    def raw(*args):
        if args[0]=='show' and args[-1]=='--property=ActiveState,MainPID,ControlPID,Job':
            return 'ActiveState=inactive\nMainPID=0\nControlPID=0\nJob=\n'
        return base(*args)
    monkeypatch.setattr(p,'systemctl_raw',raw)
    monkeypatch.setattr(p,'helper',lambda:helper)
    monkeypatch.setattr(p.os,'geteuid',lambda:0)
    monkeypatch.setattr(sys,'argv',['probe','cleanup'])
    p.main()
    assert probe.operations==[('stop',*p.UNITS),('daemon-reload',)]
    assert foreign.read_text()=='leave untouched'
    assert all(not (p.SYSTEM/unit).exists() for unit in p.UNITS)
    assert helper.POLICY_PROGRAM.is_file() and helper.DOCKER_GATE.is_file()


# R05: no test here applies rules to a kernel. The COMPLETE observed text is a
# synthetic nft stateless/terse listing, checked by the actual production reader.
def publish_policy(bootstrap, **changes):
    doc=json.loads(c.POLICY.read_bytes());doc.update(changes)
    c.POLICY.write_text(json.dumps(doc));return doc


def applied_context(bootstrap):
    return policy.input_context(c.POLICY.read_bytes(),c.POLICY_PROGRAM.read_bytes(),
                                {'id':bootstrap.seal['id'],'boot':bootstrap.seal['boot_id']})


def test_r05_complete_authoritative_baseline_and_both_dependent_gates(bootstrap,monkeypatch,capsys):
    model=policy.expected_enforcement(bootstrap.doc)
    assert len(model['chains'])==17 and len(model['sets'])==10
    assert sum(len(v['rules']) for v in model['chains'].values())==51
    assert model['chains']['input']['config']=={'type':('filter','hook','input','priority','-10'),'policy':('drop',)}
    assert model['sets']['api_binding']['type']==('ether_addr','.','ipv4_addr')
    c.bootstrap_admission('record',bootstrap.run,context=bootstrap.context)
    monkeypatch.setattr(c.os,'geteuid',lambda:0)
    monkeypatch.setattr(c,'command',bootstrap.run)
    for unit in (c.APP,'docker.service'):
        monkeypatch.setattr(sys,'argv',['helper','admit-network'])
        c.main()
        assert capsys.readouterr().out=='bootstrapped\n'
    assert json.loads(c.BOOTSTRAP.read_bytes())['version']=='phase19-bootstrap/2'


@pytest.mark.parametrize('which',['peer','window'])
@pytest.mark.parametrize('claimed',['A','B'])
def test_r05_applied_A_cannot_be_recorded_as_B(bootstrap,which,claimed):
    changed=json.loads(c.POLICY.read_bytes())
    if which=='peer':changed['operator_peer']='100.100.100.2'
    else:changed['window']['until']='2026-12-05T14:50:00Z'
    c.POLICY.write_text(json.dumps(changed))
    context=bootstrap.context if claimed=='A' else applied_context(bootstrap)
    # Claiming A fails byte continuity; claiming B fails actual A enforcement.
    with pytest.raises(ValueError):c.bootstrap_admission('record',bootstrap.run,context=context)
    assert not c.BOOTSTRAP.exists()


@pytest.mark.parametrize('when',['after-load','after-apply','program-after-apply'])
def test_r05_real_bootstrap_snapshot_detects_replacement(bootstrap,monkeypatch,when):
    calls=[];applied=[]
    monkeypatch.setattr(policy.os,'geteuid',lambda:0)
    monkeypatch.setattr(sys,'argv',['policy','bootstrap',str(c.POLICY)])
    monkeypatch.setattr(policy,'__file__',str(c.POLICY_PROGRAM))
    monkeypatch.setattr(policy,'protected_bytes',lambda path,mode,limit,**kw:bootstrap.pinned(path,mode,limit))
    monkeypatch.setattr(policy,'containment_phase',lambda:'ready')
    def command(args,**kwargs):
        calls.append(args[-1])
        if args[-1]=='bootstrap-clear':
            cleared=c.bootstrap_admission('clear',bootstrap.run)
            if when=='after-load':publish_policy(bootstrap,operator_peer='100.100.100.2')
            return json.dumps(cleared)
        return c.bootstrap_admission('record',bootstrap.run,context=json.loads(kwargs['data']))
    def apply(doc, management=None):
        applied.append(policy.rules(doc))
        if when=='after-apply':publish_policy(bootstrap,operator_peer='100.100.100.2')
        if when=='program-after-apply':c.POLICY_PROGRAM.write_bytes(c.POLICY_PROGRAM.read_bytes()+b'\n# replacement B\n')
    monkeypatch.setattr(policy,'command',command);monkeypatch.setattr(policy,'bootstrap',apply)
    program=bootstrap.pinned(c.POLICY_PROGRAM,0o644,65536)
    with pytest.raises(SystemExit):policy.main(program=program)
    assert calls==['bootstrap-clear'] and not c.BOOTSTRAP.exists()
    assert len(applied)==(0 if when=='after-load' else 1)
    if applied:assert '100.100.100.1' in applied[0] and '100.100.100.2' not in applied[0]


@pytest.mark.parametrize('action',['record','check'])
@pytest.mark.parametrize('which',['policy','program','same-bytes-new-inode'])
def test_r05_input_changes_during_enforcement_observation_fail(bootstrap,action,which):
    if action=='check':c.bootstrap_admission('record',bootstrap.run,context=bootstrap.context)
    def observe(args,**kwargs):
        result=bootstrap.run(args,**kwargs)
        if which=='policy':publish_policy(bootstrap,operator_peer='100.100.100.2')
        if which=='program':c.POLICY_PROGRAM.write_bytes(c.POLICY_PROGRAM.read_bytes()+b'\n# B\n')
        if which=='same-bytes-new-inode':
            raw=c.POLICY.read_bytes();c.POLICY.rename(c.POLICY.with_suffix('.previous'));c.POLICY.write_bytes(raw)
        return result
    with pytest.raises(c.ContainmentError,match='CONTINUITY_CHANGED'):
        c.bootstrap_admission(action,observe,context=bootstrap.context if action=='record' else None)
    if action=='record':assert not c.BOOTSTRAP.exists()
    elif which != 'same-bytes-new-inode':
        with pytest.raises(ValueError):c.bootstrap_admission('check',bootstrap.run)
    else:
        # A fresh proof can validate identical bytes/semantics on a new inode;
        # the failed in-progress observation was never accepted.
        c.bootstrap_admission('check',bootstrap.run)


@pytest.mark.parametrize('fault',['none','missing','extra','version','boot','id','policy','program','non-string'])
def test_r05_missing_or_invalid_applied_context_fails_before_publication(bootstrap,fault):
    context=dict(bootstrap.context)
    if fault=='none':context=None
    elif fault=='missing':del context['program']
    elif fault=='extra':context['arbitrary_baseline']='untrusted'
    elif fault=='non-string':context['policy']=0
    else:context[fault]='unsupported'
    with pytest.raises(c.ContainmentError,match='UNBOUND_APPLIED_INPUTS'):
        c.bootstrap_admission('record',bootstrap.run,context=context)
    assert not c.BOOTSTRAP.exists() and not bootstrap.calls


IMMUTABLE_FAULTS={
    'unhooked':('type filter hook input priority -10; policy drop;','policy drop;'),
    'wrong-hook':('hook input','hook prerouting'),
    'wrong-type':('type filter hook input','type nat hook input'),
    'wrong-priority':('priority -10','priority 0'),
    'wrong-policy':('policy drop','policy accept'),
    'table-family':('table inet polymind19','table ip polymind19'),
    'foreign-owner':(policy.MARKER,'foreign'),
    'table-dormant':('comment "'+policy.MARKER+'"','comment "'+policy.MARKER+'"\n flags dormant'),
    'set-type':('type ether_addr . ipv4_addr','type ipv4_addr'),
    'set-flags':('flags timeout','flags interval'),
    'set-timeout':('timeout 60s','timeout 3600s'),
    'missing-set':('set gateway { type ipv4_addr; flags timeout; timeout 60s; }',''),
    'missing-chain':('chain provider_reply { }',''),
    'extra-object':('chain provider_reply { }','chain provider_reply { }\n chain foreign { }'),
    'mandatory-rule':('  meta nfproto ipv6 jump deny\n',''),
    'extra-rule':('chain input {','chain input {\n accept'),
    'wrong-action':('counter drop','counter accept'),
    'quoted-keyword':('counter drop','counter "drop"'),
    'set-missing-flags':('flags timeout;',''),
    'duplicate-state':('ct state established,related','ct state established,related,related'),
    'rule-order':('  jump api_identity_live\n  jump provider_live','  jump provider_live\n  jump api_identity_live'),
    'management-peer':('100.100.100.1','100.100.100.2'),
    'management-port':('tcp dport 22','tcp dport 23'),
    'window':('2026-12-05 15:00:00','2026-12-05 16:00:00'),
    'interface':('"eth0"','"eth1"'),
    'log-level':('level info','level debug'),
    'duplicate-definition':('chain provider_reply { }','chain provider_reply { }\n chain provider_reply { }'),
    'malformed-quote':('"tailscale0"','"tailscale0'),
    'unknown-representation':('priority -10','priority filter'),
    'unexpected-comment':('counter drop','counter drop comment "trusted"'),
}


@pytest.mark.parametrize('fault',list(IMMUTABLE_FAULTS))
@pytest.mark.parametrize('stage',['initial','subsequent'])
def test_r05_every_immutable_semantic_is_verified(bootstrap,fault,stage):
    if stage=='subsequent':c.bootstrap_admission('record',bootstrap.run,context=bootstrap.context)
    old,new=IMMUTABLE_FAULTS[fault]
    assert old in bootstrap.table.text
    bootstrap.table.text=bootstrap.table.text.replace(old,new,1)
    with pytest.raises((ValueError,IndexError)):
        c.bootstrap_admission('record' if stage=='initial' else 'check',bootstrap.run,
                               context=bootstrap.context if stage=='initial' else None)
    if stage=='initial':assert not c.BOOTSTRAP.exists()


@pytest.mark.parametrize('fault',['json','truncated','oversized','dangling-syntax'])
def test_r05_ambiguous_enforcement_cannot_be_initial_reference(bootstrap,fault):
    if fault=='json':bootstrap.table.text='{"nftables":[]}'
    if fault=='truncated':bootstrap.table.text=bootstrap.table.text[:-3]
    if fault=='oversized':bootstrap.table.text=' '*262145+bootstrap.table.text
    if fault=='dangling-syntax':bootstrap.table.text+='\n"'
    with pytest.raises(ValueError):c.bootstrap_admission('record',bootstrap.run,context=bootstrap.context)
    assert not c.BOOTSTRAP.exists()


@pytest.mark.parametrize('profile',sorted(policy.PROFILES))
@pytest.mark.parametrize('direction',['live','reply'])
def test_r05_full_generated_dynamic_permission_is_supported(bootstrap,profile,direction):
    if profile=='provider':
        doc=json.loads(c.POLICY.read_bytes());doc['window'].update(provider_enabled=True,independent_execution_reference='fixture-approval')
        c.POLICY.write_text(json.dumps(doc));bootstrap.table.text=policy.rules(doc).split('\n',2)[2]
    context=applied_context(bootstrap)
    c.bootstrap_admission('record',bootstrap.run,context=context)
    sample=policy.Snapshot();sample[profile]=[('93.184.216.10',2)];sample.deadlines[profile]=bootstrap.now+40
    prefix=f'add rule inet polymind19 {profile}_{direction} '
    rule=next(line[len(prefix):] for line in policy.replace_sets(sample,selected=(profile,)).splitlines() if line.startswith(prefix))
    empty=f'chain {profile}_{direction} {{ }}'
    bootstrap.table.text=bootstrap.table.text.replace(empty,f'chain {profile}_{direction} {{ {rule} }}')
    c.bootstrap_admission('check',bootstrap.run)


@pytest.mark.parametrize('fault',['unguarded','wrong-set','wrong-port','wrong-action','extra-expression','comment',
                                 'duplicate','wrong-direction','long-deadline','outside-window','disabled-provider'])
def test_r05_dynamic_chain_name_or_partial_rule_never_exempts_bypass(bootstrap,fault):
    c.bootstrap_admission('record',bootstrap.run,context=bootstrap.context)
    deadline=int(bootstrap.now)+40
    rule=f'meta time < {deadline} ip daddr @api_identity tcp dport 443 accept'
    name='api_identity_live'
    if fault=='unguarded':rule='accept'
    if fault=='wrong-set':rule=rule.replace('@api_identity','@provider')
    if fault=='wrong-port':rule=rule.replace('443','22')
    if fault=='wrong-action':rule=rule.replace('accept','return')
    if fault=='extra-expression':rule+=' accept'
    if fault=='comment':rule+=' comment "approved"'
    if fault=='duplicate':rule+='\n'+rule
    if fault=='wrong-direction':name='api_identity_reply'
    if fault=='long-deadline':rule=rule.replace(str(deadline),str(int(bootstrap.now)+61))
    if fault=='outside-window':rule=rule.replace(str(deadline),str(int(policy.utc('2026-12-05T16:00:00Z'))))
    if fault=='disabled-provider':name='provider_live';rule=rule.replace('@api_identity','@provider')
    bootstrap.table.text=bootstrap.table.text.replace(f'chain {name} {{ }}',f'chain {name} {{ {rule} }}')
    with pytest.raises(ValueError):c.bootstrap_admission('check',bootstrap.run)


def test_r05_only_documented_nonsemantic_variation_is_normalized(bootstrap):
    c.bootstrap_admission('record',bootstrap.run,context=bootstrap.context)
    text=bootstrap.table.text.replace('timeout 60s','timeout 1m')
    text=text.replace('counter drop','counter packets 912 bytes 193484 drop # handle 321')
    text=text.replace('chain input {','chain input { # handle 17')
    text=text.replace('"pm19-api", "pm19-ui", "pm19-back", "pm19-front"',
                      '"pm19-front", "pm19-back", "pm19-ui", "pm19-api"')
    text=text.replace('ct state established,related','ct state { related, established }')
    import re
    text=re.sub(r'"(2026-12-05 [0-9:]+)"',lambda m:str(int(policy.utc(m[1].replace(' ','T')+'Z'))),text)
    bootstrap.table.text=text
    c.bootstrap_admission('check',bootstrap.run)


def test_r05_old_v3_record_format_is_explicitly_obsolete(bootstrap):
    c.bootstrap_admission('record',bootstrap.run,context=bootstrap.context)
    ack=json.loads(c.BOOTSTRAP.read_bytes());ack['version']='phase19-bootstrap/1'
    c.BOOTSTRAP.write_text(json.dumps(ack))
    with pytest.raises(c.ContainmentError,match='INCOMPATIBLE'):c.bootstrap_admission('check',bootstrap.run)


def test_r05_failed_publication_removes_its_record(bootstrap,monkeypatch):
    original=c.os.fsync
    def fail(_):raise OSError('synthetic fsync failure')
    monkeypatch.setattr(c.os,'fsync',fail)
    with pytest.raises(OSError):c.bootstrap_admission('record',bootstrap.run,context=bootstrap.context)
    assert not c.BOOTSTRAP.exists()
    monkeypatch.setattr(c.os,'fsync',original)
    with pytest.raises(OSError):c.bootstrap_admission('check',bootstrap.run)


def test_r05_entrypoint_executes_exact_captured_source_not_later_path(tmp_path,monkeypatch):
    path=tmp_path/'policy.py';log=tmp_path/'executed'
    a=(f"def main(*, program):\n    from pathlib import Path\n    Path({str(log)!r}).write_text('A')\n").encode()
    b=a.replace(b"write_text('A')",b"write_text('B')")
    path.write_bytes(a)
    monkeypatch.setattr(policy,'__file__',str(path))
    monkeypatch.setattr(policy,'protected_bytes',lambda *args,**kwargs:(a,('captured',)))
    loader=policy.load_program
    def replace_before_compile(raw,filename):
        path.write_bytes(b);return loader(raw,filename)
    monkeypatch.setattr(policy,'load_program',replace_before_compile)
    policy.entrypoint()
    assert path.read_bytes()==b and log.read_text()=='A'


@pytest.mark.parametrize('reader',['helper','policy'])
@pytest.mark.parametrize('fault',['valid','mode','owner','group','symlink','hardlink','oversized','denied','changed','short-read'])
def test_r05_pinned_input_custody_bounds_and_continuity(tmp_path,monkeypatch,reader,fault):
    path=tmp_path/'input';path.write_bytes(b'validated bytes');path.chmod(0o600)
    real_lstat=Path.lstat;real_fstat=os.fstat;real_read=os.read
    def root(info):
        keys=('st_mode','st_dev','st_ino','st_uid','st_gid','st_size','st_nlink','st_mtime_ns','st_ctime_ns')
        data={key:getattr(info,key) for key in keys};data.update(st_uid=0,st_gid=0)
        if stat.S_ISDIR(info.st_mode):data['st_mode']=stat.S_IFDIR|0o700
        elif fault=='owner':data['st_uid']=1000
        elif fault=='group':data['st_gid']=1000
        return SimpleNamespace(**data)
    monkeypatch.setattr(Path,'lstat',lambda f:root(real_lstat(f)))
    monkeypatch.setattr(os,'fstat',lambda fd:root(real_fstat(fd)))
    if fault=='mode':path.chmod(0o644)
    if fault=='symlink':path.rename(tmp_path/'other');path.symlink_to(tmp_path/'other')
    if fault=='hardlink':os.link(path,tmp_path/'link')
    if fault=='oversized':path.write_bytes(b'x'*1025)
    def read(fd,count):
        assert count==1025
        if fault=='denied':raise PermissionError('synthetic read denial')
        raw=real_read(fd,count)
        if fault=='short-read':return raw[:-1]
        if fault=='changed':path.write_bytes(b'changed later')
        return raw
    monkeypatch.setattr(os,'read',read)
    target=c.pinned_input if reader=='helper' else policy.protected_bytes
    if fault=='valid':assert target(path,0o600,1024)[0]==b'validated bytes'
    else:
        with pytest.raises((ValueError,OSError)):target(path,0o600,1024)


def test_r05_duplicate_policy_keys_are_never_validated_as_a_snapshot(bootstrap,monkeypatch):
    raw=c.POLICY.read_bytes().replace(b'"operator_peer": "100.100.100.1"',
        b'"operator_peer": "100.100.100.2", "operator_peer": "100.100.100.1"')
    c.POLICY.write_bytes(raw)
    monkeypatch.setattr(policy,'protected_bytes',lambda path,mode,limit,**kw:bootstrap.pinned(path,mode,limit))
    with pytest.raises(policy.PolicyError,match='duplicate'):policy.policy_input(c.POLICY)
    with pytest.raises(c.ContainmentError,match='duplicate'):
        c.bootstrap_admission('record',bootstrap.run,context=applied_context(bootstrap))
    assert not c.BOOTSTRAP.exists()


def test_r05_expired_operation_budget_cannot_leave_acceptable_record(bootstrap,monkeypatch):
    original=c.Operations.check
    def check(run):
        value=original(run)
        if c.BOOTSTRAP.exists():raise c.ContainmentError('local operation budget exhausted')
        return value
    monkeypatch.setattr(c.Operations,'check',check)
    with pytest.raises(c.ContainmentError,match='budget exhausted'):
        c.bootstrap_admission('record',bootstrap.run,context=bootstrap.context)
    assert not c.BOOTSTRAP.exists()


def test_r05_supported_multiline_nft_printer_layout(bootstrap):
    import re
    c.bootstrap_admission('record',bootstrap.run,context=bootstrap.context)
    text=bootstrap.table.text
    text=re.sub(r'set (\w+) \{ type ([^;]+); flags timeout; timeout 60s; \}',
        lambda m:'set '+m[1]+' {\n type '+m[2]+'\n flags timeout\n timeout 1m\n}',text)
    text=re.sub(r'chain (\w+) \{ \}',r'chain \1 {\n}',text)
    bootstrap.table.text=text.replace('  ','\t')
    c.bootstrap_admission('check',bootstrap.run)


def test_r05_generator_identity_is_bound_by_sealed_helper():
    assert c.POLICY_PROGRAM_SHA256==hashlib.sha256(Path(policy.__file__).read_bytes()).hexdigest()


def test_r05_unreviewed_replacement_program_is_not_executed_as_authority(bootstrap):
    sentinel=c.POLICY_PROGRAM.parent/'unexpected-code-ran'
    c.POLICY_PROGRAM.write_text('from pathlib import Path\nPath('+repr(str(sentinel))+').touch()\n')
    with pytest.raises(c.ContainmentError,match='UNREVIEWED_POLICY_PROGRAM'):
        c.bootstrap_admission('record',bootstrap.run,context=applied_context(bootstrap))
    assert not sentinel.exists() and not c.BOOTSTRAP.exists()


@pytest.fixture
def guest_discovery(tmp_path,monkeypatch):
    """Model v255 query exit semantics; never call host systemctl or prepare."""
    p=load_probe();directory=tmp_path/'unit-search';directory.mkdir()
    state=SimpleNamespace(probe=p,directory=directory,calls=[],faults={},
        output={'show':str(directory)+'\n','list-units':'',
                'list-unit-files':'docker.service enabled enabled\n','list-jobs':''},codes={})
    def run(argv,**kwargs):
        state.calls.append(argv)
        assert argv[0]=='/usr/bin/systemctl'
        assert kwargs==dict(text=True,capture_output=True,timeout=20,check=True)
        command=argv[1]
        if command in state.faults:raise state.faults[command]
        output=state.output[command];code=state.codes.get(command,0)
        if command=='list-unit-files' and 'docker.service' not in argv:
            # Exact observed old failure: unused-only patterns, no matches.
            output='';code=1
        if code:
            raise subprocess.CalledProcessError(code,argv,output=output,stderr='synthetic command error')
        return subprocess.CompletedProcess(argv,code,stdout=output,stderr='')
    monkeypatch.setattr(p.subprocess,'run',run)
    return state


def test_guest_discovery_absent_names_require_successful_positive_control(guest_discovery):
    state=guest_discovery;p=state.probe
    p.unused_manager_names()
    assert [args[1] for args in state.calls]==['show','list-units','list-unit-files','list-jobs']
    for args in state.calls[1:]:
        expected=('docker.service',*p.UNITS) if args[1]=='list-unit-files' else p.UNITS
        assert args[2:]==['--all','--full','--no-legend','--no-pager',*expected]
    assert list(state.directory.iterdir())==[]


@pytest.mark.parametrize('command',['list-units','list-unit-files','list-jobs'])
@pytest.mark.parametrize('unit_index',range(8))
def test_guest_discovery_any_existing_fixture_is_rejected(guest_discovery,command,unit_index):
    state=guest_discovery;unit=state.probe.UNITS[unit_index]
    # Unit-files now returns the positive control AND the conflicting fixture.
    conflict=unit+' disabled enabled\n'
    state.output[command]=(state.output[command] if command=='list-unit-files' else '')+conflict
    with pytest.raises(ValueError):state.probe.unused_manager_names()
    assert state.calls[-1][1]==command
    assert list(state.directory.iterdir())==[]


@pytest.mark.parametrize('output',[
    '', '\n', 'docker.service\n', 'docker.service enabled\n',
    'docker.service enabled enabled extra\n', 'docker.socket enabled enabled\n',
    'docker.service unknown enabled\n', 'docker.service bad enabled\n',
    'docker.service enabled unknown\n', 'docker.service enabled n/a\n',
    'docker.service enabled enabled\ndocker.service enabled enabled\n',
    'UNIT FILE STATE PRESET\ndocker.service enabled enabled\n',
    '\x1b[32mdocker.service\x1b[0m enabled enabled\n',
    'docker.service enabled enabled\n\n',
    'b03-proof-oneshot.service disabled enabled\n',
    'Failed to list unit files: connection error\n',
])
def test_guest_discovery_missing_or_malformed_control_fails_closed(guest_discovery,output):
    state=guest_discovery;state.output['list-unit-files']=output
    with pytest.raises(ValueError):state.probe.unused_manager_names()
    assert state.calls[-1][1]=='list-unit-files'


@pytest.mark.parametrize('state,preset',[
    ('enabled','enabled'),('disabled','enabled'),('enabled-runtime','disabled'),
    ('linked','ignored'),('linked-runtime','disabled'),('alias','-'),('masked','enabled'),
    ('masked-runtime','disabled'),('static','-'),('indirect','enabled'),
    ('generated','-'),('transient','-'),
])
def test_guest_discovery_control_does_not_require_docker_enablement(guest_discovery,state,preset):
    guest_discovery.output['list-unit-files']=f'docker.service {state} {preset}\n'
    guest_discovery.probe.unused_manager_names()


@pytest.mark.parametrize('command',['show','list-units','list-unit-files','list-jobs'])
@pytest.mark.parametrize('code',[1,2,255])
def test_guest_discovery_nonzero_commands_remain_errors(guest_discovery,command,code):
    state=guest_discovery;state.codes[command]=code
    # Even exit 1 with empty output, or with an apparently valid Docker row,
    # remains a real error; the raw wrapper is unchanged.
    with pytest.raises(subprocess.CalledProcessError) as failure:state.probe.unused_manager_names()
    assert failure.value.returncode==code and state.calls[-1][1]==command


@pytest.mark.parametrize('command',['show','list-units','list-unit-files','list-jobs'])
@pytest.mark.parametrize('fault',['timeout','oversized','permission'])
def test_guest_discovery_command_bounds_and_access_fail_closed(guest_discovery,command,fault):
    state=guest_discovery
    if fault=='timeout':state.faults[command]=subprocess.TimeoutExpired('synthetic systemctl',20)
    elif fault=='permission':state.faults[command]=PermissionError('synthetic systemctl access denial')
    else:state.output[command]='x'*65537
    with pytest.raises((ValueError,subprocess.TimeoutExpired,PermissionError)):
        state.probe.unused_manager_names()
    assert state.calls[-1][1]==command


@pytest.mark.parametrize('conflict',['vendor','generated','transient','alias','dropin'])
def test_guest_discovery_preserves_path_conflicts_before_manager_queries(guest_discovery,conflict):
    state=guest_discovery;p=state.probe
    if conflict in {'vendor','generated','transient'}:
        (state.directory/p.APP).write_text('[Service]\nExecStart=/usr/bin/true\n')
    elif conflict=='alias':(state.directory/'foreign-alias.service').symlink_to(p.APP)
    else:(state.directory/(p.APP+'.d')).mkdir()
    with pytest.raises(ValueError):p.unused_manager_names()
    assert [args[1] for args in state.calls]==['show']
