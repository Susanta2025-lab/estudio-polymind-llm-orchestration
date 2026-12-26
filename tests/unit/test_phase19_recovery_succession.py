"""Synthetic custody/lifecycle fixtures only; never operate on host services."""
import json
import os
import shutil
import stat
import copy
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace

import pytest

from deployment.phase19 import network_rollback as r
from deployment.phase19 import network_containment as c
REAL_CANDIDATE = r._candidate

BOOT_A = '00000000-0000-0000-0000-000000000001'
BOOT_B = '00000000-0000-0000-0000-000000000002'
BOOT_C = '00000000-0000-0000-0000-000000000003'
NOW = 1796481000.0  # Synthetic authority clock, unrelated to an operational window.


@pytest.fixture
def succession(tmp_path, monkeypatch):
    """Real files/parsers/proofs; root ownership and host effects are boundaries."""
    original_lstat, original_fstat = Path.lstat, os.fstat
    temp_identity = (Path('/tmp').stat().st_dev, Path('/tmp').stat().st_ino)
    bad_owner = set()
    metadata = {}
    class Metadata:
        def __init__(self, value): self.value = value
        def __getattr__(self, name):
            if name in {'st_uid','st_gid'}:
                return metadata.get(self.value.st_ino, {}).get(name, 99 if self.value.st_ino in bad_owner else 0)
            if name == 'st_mode' and (self.value.st_dev,self.value.st_ino) == temp_identity:
                return self.value.st_mode & ~0o022
            return getattr(self.value, name)
        def __getitem__(self, index):
            if index == 4: return self.st_uid
            if index == 5: return self.st_gid
            return self.value[index]
    monkeypatch.setattr(Path, 'lstat', lambda p: Metadata(original_lstat(p)))
    monkeypatch.setattr(os, 'fstat', lambda fd: Metadata(original_fstat(fd)))
    base=tmp_path/'state';base.mkdir(mode=0o700)
    system=tmp_path/'system';system.mkdir(mode=0o700)
    runtime=tmp_path/'runtime';runtime.mkdir(mode=0o700)
    etc=tmp_path/'etc';etc.mkdir(mode=0o700)
    metadata[etc.lstat().st_ino] = {'st_gid': 10001}
    next_root=etc/'next';next_root.mkdir(mode=0o700)
    inputs=next_root/BOOT_B;inputs.mkdir(mode=0o700)
    canonical=tmp_path/'canonical';canonical.mkdir(mode=0o700)
    legacy=tmp_path/'legacy-candidate';legacy.mkdir(mode=0o700)
    candidate=tmp_path/'candidate';candidate.mkdir(mode=0o700)
    state=base/'containment';state.mkdir(mode=0o700)
    trace=[];boot=[BOOT_B];guard=[False]
    def put(path, raw, mode=0o600):
        path=Path(path);path.parent.mkdir(mode=0o755,parents=True,exist_ok=True)
        path.write_bytes(raw if isinstance(raw,bytes) else json.dumps(raw).encode());path.chmod(mode)
        return path
    helper_raw=Path(c.__file__).read_bytes();callback_raw=Path(r.__file__).read_bytes()
    put(candidate/'network_containment.py',helper_raw,0o644);put(candidate/'network_rollback.py',callback_raw,0o644)
    put(legacy/'network_containment.py',helper_raw,0o644);put(legacy/'network_rollback.py',b'previous synthetic callback',0o644)
    put(canonical/'network_containment.py',b'original synthetic helper',0o644)
    put(canonical/'network_rollback.py',b'original synthetic callback',0o644)
    gate=put(system/'docker.service.d/polymind-containment.conf',b'docker gate',0o644)
    app_gate=put(system/(r.APP+'.d')/'polymind-containment.conf',b'app gate',0o644)
    updater_gate=put(system/(r.UPDATER+'.d')/'polymind-containment.conf',r.UPDATER_GATE_RAW,0o644)
    engage=put(system/r.ENGAGE,b'approved engagement',0o644)
    monkeypatch.setattr(c,'DIRECTORY',state);monkeypatch.setattr(c,'SYSTEM',system);monkeypatch.setattr(c,'RUNTIME',runtime)
    monkeypatch.setattr(c,'APP_GATE',app_gate);monkeypatch.setattr(c,'DOCKER_GATE',gate);monkeypatch.setattr(c,'UPDATER_GATE',updater_gate)
    monkeypatch.setattr(c,'PROGRAM',str(canonical/'network_containment.py'));monkeypatch.setattr(c,'__file__',str(candidate/'network_containment.py'))
    monkeypatch.setattr(c,'RECOVERY_APPROVAL',etc/'recovery-approval.json');monkeypatch.setattr(c,'boot_id',lambda:boot[0]);monkeypatch.setattr(c.time,'time',lambda:NOW)
    monkeypatch.setattr(r,'APPROVAL',c.RECOVERY_APPROVAL);monkeypatch.setattr(r,'NEXT',next_root);monkeypatch.setattr(r,'ENTRIES',base/'recovery-entry')
    monkeypatch.setattr(r,'PREVIOUS_CANDIDATE',legacy);monkeypatch.setattr(r,'LOCK',runtime/'host-lock'/'lock')
    monkeypatch.setattr(r,'RUNTIME',runtime);monkeypatch.setattr(r,'UPDATER_GATE',updater_gate)
    monkeypatch.setattr(r,'SYSTEM',system)
    monkeypatch.setattr(r,'CONTAINMENT',c.PROGRAM)
    monkeypatch.setattr(r,'PERSISTENT_CONTROLS',{c.PROGRAM:'containment_sha256',str(engage):'containment_service_sha256',str(gate):'docker_gate_sha256',str(app_gate):'application_gate_sha256'})
    targets={str(system/r.APP),str(system/r.UPDATER),str(system/'docker.service.d/polymind-network.conf'),str(etc/'network-policy.json'),str(etc/'compose.env'),str(tmp_path/'compose.yml')}
    monkeypatch.setattr(r,'TARGETS',targets);monkeypatch.setattr(r,'DROPIN',str(system/'docker.service.d/polymind-network.conf'))
    compose=put(tmp_path/'compose.yml',b'original compose',0o644)
    manifest={'version':'phase19-rollback/2','containment_id':'a'*32,'container_ids':[],
              'containment_sha256':r.sha((canonical/'network_containment.py').read_bytes()),
              'callback_sha256':r.sha((canonical/'network_rollback.py').read_bytes()),
              'containment_service_sha256':r.sha(engage.read_bytes()),'docker_gate_sha256':r.sha(gate.read_bytes()),'application_gate_sha256':r.sha(app_gate.read_bytes()),
              'files':{t:{'installed_sha256':'b'*64,'before_sha256':None,'before_mode':None,'snapshot':None} for t in targets},'audit_snapshots':{}}
    snapshot=put(base/'before-0',compose.read_bytes())
    manifest['files'][str(compose)].update(before_sha256=r.sha(compose.read_bytes()),before_mode=0o644,snapshot=snapshot.name)
    for n in ('nft-before.json','iptables-before.rules','ip6tables-before.rules'):
        put(base/n,b'synthetic audit');manifest['audit_snapshots'][n]=r.sha((base/n).read_bytes())
    put(base/'manifest.json',manifest)
    seal={'version':'phase19-containment-seal/1','id':'a'*32,'boot_id':BOOT_A,'program_sha256':manifest['containment_sha256'],'docker_gate_sha256':manifest['docker_gate_sha256'],'application_gate_sha256':manifest['application_gate_sha256']}
    put(state/'seal.json',seal);put(state/'state.json',{'version':'phase19-containment-state/1','id':'a'*32,'phase':'stopped'});put(state/'lock',b'')
    binding={'version':'phase19-recovery/1','id':'a'*32,'boot_id':BOOT_B,'seal_sha256':r.sha((state/'seal.json').read_bytes()),'manifest_sha256':r.sha((base/'manifest.json').read_bytes()),
             'helper_sha256':r.sha(helper_raw),'callback_sha256':r.sha(callback_raw),'valid_from':'2026-12-05T14:00:00Z','valid_until':'2026-12-05T15:00:00Z','approval_reference':'synthetic_current','mode':'pre-docker'}
    old=dict(binding,boot_id=BOOT_A,callback_sha256=r.sha((legacy/'network_rollback.py').read_bytes()),valid_from='2026-12-04T14:00:00Z',valid_until='2026-12-04T15:00:00Z',approval_reference='synthetic_previous')
    put(c.RECOVERY_APPROVAL,old)
    put(base/'recovered.json',r._receipt(dict(old,_sha256=r.sha(c.RECOVERY_APPROVAL.read_bytes())),'pre-docker'))
    permission={'version':'phase19-recovery-succession/1','boot_id':BOOT_B,'valid_from':binding['valid_from'],'valid_until':binding['valid_until'],'approval_reference':'synthetic_prepare',
                'previous_receipt_sha256':r.sha((base/'recovered.json').read_bytes()),'previous_approval_sha256':r.sha(c.RECOVERY_APPROVAL.read_bytes()),'next_approval_sha256':''}
    def save():
        put(inputs/'approval.json',binding);permission['next_approval_sha256']=r.sha((inputs/'approval.json').read_bytes());put(inputs/'succession.json',permission)
    save()
    actual_trusted=r.trusted
    def trusted(path,**kw):
        if str(path)=='/var/lib/polymind-network-rollback/containment/seal.json':path=state/'seal.json'
        return actual_trusted(path,**kw)
    monkeypatch.setattr(r,'trusted',trusted)
    original_retained=c.retained_input
    monkeypatch.setattr(c,'retained_input',lambda path,expected:original_retained(str(canonical/'network_rollback.py') if str(path)=='/usr/local/lib/polymind/network_rollback.py' else path,expected))
    def candidate_loader(path):
        approved=r._json(r._read(path))
        if approved['helper_sha256']!=r.sha((candidate/'network_containment.py').read_bytes()) or approved['callback_sha256']!=r.sha((candidate/'network_rollback.py').read_bytes()):raise r.RollbackError('unapproved recovery candidate')
        return c
    monkeypatch.setattr(r,'_candidate',candidate_loader)
    original_read=Path.read_text
    monkeypatch.setattr(Path,'read_text',lambda path,*a,**kw:boot[0] if str(path)=='/proc/sys/kernel/random/boot_id' else original_read(path,*a,**kw))
    containers=tmp_path/'containers';containers.mkdir(mode=0o700);tasks=tmp_path/'tasks';tasks.mkdir(mode=0o700);proc=tmp_path/'proc';proc.mkdir(mode=0o700)
    monkeypatch.setattr(c,'DOCKER_CONTAINERS',containers);monkeypatch.setattr(c,'TASK_ROOTS',(tasks,));monkeypatch.setattr(c,'PROC',proc);monkeypatch.setattr(c,'DOCKER_CONFIG',etc/'missing-daemon.json');monkeypatch.setattr(c,'initial_namespaces',lambda:None)
    def process(pid,name,group):
        p=proc/str(pid);p.mkdir(mode=0o700)
        for n,v in {'comm':name+'\n','status':f'NSpid:\t{pid}\n','cgroup':group+'\n','stat':f'{pid} ({name}) '+' '.join(['S']+['0']*18+['123'])}.items():put(p/n,v.encode(),0o644)
    process(1,'init','0::/init.scope');process(9,'containerd','0::/system.slice/containerd.service')
    vendor=put(tmp_path/'docker-vendor',b'ExecStart=/usr/bin/dockerd -H fd:// --containerd=/run/containerd/containerd.sock\n',0o644)
    original_c_trusted=c.trusted
    monkeypatch.setattr(c,'trusted',lambda path,mode=0o600:original_c_trusted(vendor if str(path)=='/usr/lib/systemd/system/docker.service' else path,mode))
    units={}
    for unit in (r.APP,r.UPDATER,'docker.service','docker.socket','containerd.service',r.ENGAGE,'polymind-network-rollback.service'):
        fields=c.SOCKET_PROPERTIES if unit=='docker.socket' else c.PROPERTIES
        units[unit]={k:'' for k in fields}
        units[unit].update(Id=unit,LoadState='loaded',ActiveState='inactive',SubState='dead',Job='',ControlPID='0',TasksCurrent='[not set]',Slice='system.slice',ControlGroup='',InvocationID='',FragmentPath='/usr/lib/systemd/system/'+unit,DropInPaths='',NeedDaemonReload='no')
        if unit!='docker.socket':units[unit].update(MainPID='0',Restart='no',SuccessExitStatus='')
    for unit in (r.APP,r.UPDATER):units[unit].update(LoadState='not-found',FragmentPath='',Slice='')
    units['containerd.service'].update(ActiveState='active',SubState='running',MainPID='9',ControlGroup='/system.slice/containerd.service',TasksCurrent='10')
    class Group:
        def __init__(self,unit,run):self.unit=unit;self.group=None
        def __enter__(self):trace.append(('cgroup',self.unit));return self
        def revalidate(self):trace.append(('cgroup-recheck',self.unit))
        def __exit__(self,*args):pass
    monkeypatch.setattr(c,'CgroupProof',Group)
    monkeypatch.setattr(c,'guard_exists',lambda *args:guard[0])
    monkeypatch.setattr(c,'ensure_guard',lambda run:trace.append(('guard',)) or guard.__setitem__(0,True))
    original_runner=r.Runner
    original_rollback=r.rollback
    def diagnostic_rollback(*args,**kwargs):
        try:return original_rollback(*args,**kwargs)
        except Exception as error:
            trace.append(('underlying-error',str(error)))
            raise
    monkeypatch.setattr(r,'rollback',diagnostic_rollback)
    class Run(original_runner):
        def __call__(self,args,**kw):
            self.check();trace.append(tuple(args))
            if args[:2]==['/usr/bin/systemctl','show']:
                unit=args[2]
                if args[3:]==['--property=ActiveState,SubState']:return ''.join(k+'='+units[unit][k]+'\n' for k in ('ActiveState','SubState'))
                return ''.join(k+'='+v+'\n' for k,v in units[unit].items())
            if args[:3]==['/usr/bin/systemctl','mask','--runtime']:
                for unit in args[3:]:
                    (runtime/unit).symlink_to('/dev/null') if not (runtime/unit).is_symlink() else None
                    units[unit].update(LoadState='masked',FragmentPath=str(runtime/unit),Slice='',DropInPaths=' '.join((str(runtime/(unit+'.d')/r.INHIBIT_NAME),str(app_gate if unit==r.APP else updater_gate))))
                return ''
            if args[:2]==['/usr/bin/systemctl','daemon-reload']:return ''
            if args[:2]==['/usr/bin/systemctl','start']:
                assert args[2]==r.ENGAGE;c.reconcile(self,engage=True,recovery=c.recovery_binding());return ''
            if args[0]=='/usr/bin/python3':
                if args[-1]=='reconcile':return c.reconcile(self,recovery=c.recovery_binding())
                if args[-1]=='check-pre-docker':return c.pre_docker(json.loads(kw['data']),self)
                if args[-1]=='check-inhibited':c.check_inhibited(args[-2],self,context=json.loads(kw['data']));return 'inhibited'
                if 'check-stopped' in args:c.quiet(args[-1],self,context=json.loads(kw['data']));return 'stopped'
                if args[-1]=='stopped':c.stopped(self,recovery=c.recovery_binding());return ''
            if args[:2]==['/usr/bin/systemctl','stop']:return ''
            if args[:2]==['/usr/bin/docker','info']:return 'synthetic_server_version'
            if args[:2]==['/usr/bin/docker','ps']:return ''
            raise AssertionError(('unexpected host effect',args))
    monkeypatch.setattr(r,'Runner',Run)
    monkeypatch.setattr(r,'table',lambda run:None)
    # Existing command argument conventions vary check-* position; use real
    # controller proof entry points in verify_inhibition/service_stopped below.
    monkeypatch.setattr(r,'verify_inhibition',lambda run,contexts:[c.check_inhibited(u,run,context=contexts[u]) for u in contexts])
    monkeypatch.setattr(r,'service_stopped',lambda run,u,context=None:c.quiet(u,run,context=context))
    def finish_runtime():
        trace.append(('operator-runtime-actions',))
        for unit in ('docker.service','docker.socket'):
            (runtime/unit).symlink_to('/dev/null');units[unit].update(LoadState='masked',FragmentPath=str(runtime/unit),Slice='')
        units['containerd.service'].update(ActiveState='inactive',SubState='dead',MainPID='0',ControlGroup='',TasksCurrent='[not set]')
        shutil.rmtree(proc/'9')
    return SimpleNamespace(base=base,state=state,system=system,runtime=runtime,etc=etc,inputs=inputs,binding=binding,permission=permission,old=old,put=put,save=save,guard=guard,units=units,trace=trace,boot=boot,finish_runtime=finish_runtime,proc=proc,containers=containers,tasks=tasks,candidate=candidate,legacy=legacy,manifest=manifest,bad_owner=bad_owner,metadata=metadata)


def test_parent_receipt_conflict_must_precede_execute(tmp_path, monkeypatch):
    """The accepted parent executes before refusing a predecessor receipt."""
    from hashlib import sha256
    base = tmp_path / 'state'
    base.mkdir()
    (base / 'recovered.json').write_text('previous boot receipt\n')
    binding = dict(id='a' * 32, boot_id='new-boot', _sha256='b' * 64,
                   manifest_sha256='c' * 64, seal_sha256='d' * 64)
    helper = ("from pathlib import Path\n"
              f"DIRECTORY=Path({str(base / 'containment')!r})\n"
              f"def recovery_binding(): return {binding!r}\n"
              f"def recovery_manifest(binding): return Path({str(base / 'manifest.json')!r}), {{}}\n").encode()
    callback = b'synthetic callback'
    approval = json.dumps(dict(helper_sha256=sha256(helper).hexdigest(),
                               callback_sha256=sha256(callback).hexdigest())).encode()
    def trusted(path, **kw):
        if str(path) == '/etc/polymind/recovery-approval.json': return approval
        if Path(path).name == 'network_containment.py': return helper
        if str(path) == r.__file__: return callback
        return Path(path).read_bytes()
    monkeypatch.setattr(r, 'trusted', trusted)
    # New production entry is locked and uses the same fixed receipt preflight.
    # Keep this original regression narrowly focused; full fixtures below use
    # real parsers, protected files and locks with synthetic host effects.
    namespace={}
    exec(helper,namespace)
    fake=SimpleNamespace(**namespace)
    fake.__file__='synthetic/network_containment.py'
    fake.recovery_binding=lambda:dict(binding,mode='pre-docker')
    monkeypatch.setattr(r,'recovery_lock',lambda:nullcontext())
    monkeypatch.setattr(r,'_bind_state_lock',lambda _:None)
    monkeypatch.setattr(r,'_candidate',lambda _:fake)
    monkeypatch.setattr(r,'load',lambda *a,**k:{})
    monkeypatch.setattr(r,'_entries',lambda *a:None)
    monkeypatch.setattr(r,'_read',lambda path,**kw:Path(path).read_bytes())
    calls = []
    monkeypatch.setattr(r, 'execute', lambda *a, **k: calls.append('execute') or 'pre-docker')
    with pytest.raises(r.RollbackError, match='receipt conflict'):
        r.recover(Path('/etc/polymind/recovery-approval.json'))
    assert calls == []


def test_succession_missing_barriers_then_one_real_recovery(succession):
    f=succession
    old=(f.base/'recovered.json').read_bytes();old_approval=r.APPROVAL.read_bytes()
    assert not f.guard[0] and f.units['containerd.service']['ActiveState']=='active'
    assert 'prepared' in r.prepare_recovery(f.inputs/'succession.json')
    assert (f.base/'recovered.json').read_bytes()==old and f.guard[0]
    assert r.APPROVAL.read_bytes()!=old_approval
    assert not any(x[:2]==('/usr/bin/systemctl','stop') for x in f.trace)
    assert not any(x[0]=='/usr/bin/docker' for x in f.trace)
    f.finish_runtime()
    try: result=r.recover(r.APPROVAL)
    except r.RollbackError:pytest.fail(repr(f.trace))
    assert result=='pre-docker'
    value=json.loads((f.base/'recovered.json').read_bytes())
    assert value['boot_id']==BOOT_B and value['approval_sha256']==r.sha(r.APPROVAL.read_bytes())
    assert c.read_state(recovery=c.recovery_binding())[1]['phase']=='stopped' and f.guard[0]
    directory=r.ENTRIES/('a'*32+'-'+BOOT_B)
    assert (directory/'previous-receipt.json').read_bytes()==old
    assert (directory/'previous-approval.json').read_bytes()==old_approval
    assert (directory/'retired-receipt.json').read_bytes()==old
    with pytest.raises(r.RollbackError,match='already complete'):r.recover(r.APPROVAL)


DENIED = (r.RollbackError, c.ContainmentError, OSError, ValueError, KeyError)


@pytest.mark.parametrize('fault', ['boot','mode','id','manifest','seal','receipt','old-approval',
    'renewed-unbound','expired','same-reference','containers','snapshot','state','foreign-dropin',
    'socket-active','job','process','task','owner','permission','symlink','hardlink','candidate'])
def test_preparation_denials_have_no_recovery_or_barrier_side_effects(succession, monkeypatch, fault):
    f=succession
    original=(f.base/'recovered.json').read_bytes()
    if fault in {'boot','mode','id','manifest','seal'}:
        key={'boot':'boot_id','mode':'mode','id':'id','manifest':'manifest_sha256','seal':'seal_sha256'}[fault]
        f.binding[key]={'boot':BOOT_C,'mode':'docker','id':'c'*32,'manifest':'0'*64,'seal':'0'*64}[fault];f.save()
    if fault=='receipt':f.put(f.base/'recovered.json',b'{}')
    if fault=='old-approval':f.put(r.APPROVAL,dict(f.old,manifest_sha256='0'*64))
    if fault=='renewed-unbound':f.put(r.APPROVAL,dict(f.old,valid_until=f.binding['valid_until']))
    if fault=='expired':f.binding['valid_until']='2026-12-05T14:29:00Z';f.save()
    if fault=='same-reference':f.binding['approval_reference']=f.old['approval_reference'];f.save()
    if fault=='containers':f.put(f.containers/'unexpected',b'workload')
    if fault=='snapshot':(f.base/'before-0').unlink()
    if fault=='state':f.put(f.state/'state.json',dict(version='phase19-containment-state/1',id='a'*32,phase='active'))
    if fault=='foreign-dropin':f.units['docker.service']['DropInPaths']='/unreviewed.conf'
    if fault=='socket-active':f.units['docker.socket'].update(ActiveState='active',SubState='running')
    if fault=='job':f.units[r.ENGAGE]['Job']='123 start'
    if fault=='process':f.put(f.proc/'1/comm',b'containerd-shim\n',0o644)
    if fault=='task':f.put(f.tasks/'unexpected',b'running')
    if fault=='owner':f.bad_owner.add((f.inputs/'succession.json').stat().st_ino)
    if fault=='permission':(f.inputs/'succession.json').chmod(0o644)
    if fault=='symlink':
        p=f.inputs/'succession.json';p.rename(f.inputs/'elsewhere');p.symlink_to(f.inputs/'elsewhere')
    if fault=='hardlink':os.link(f.inputs/'succession.json',f.inputs/'alias')
    if fault=='candidate':f.binding['callback_sha256']='0'*64;f.save()
    monkeypatch.setattr(r,'execute',lambda *a,**kw:pytest.fail('recovery ran on denied preparation'))
    with pytest.raises(DENIED):r.prepare_recovery(f.inputs/'succession.json')
    assert not f.guard[0] and not r.ENTRIES.exists()
    assert not any(x[:2]==('/usr/bin/systemctl','mask') for x in f.trace)
    if fault!='receipt':assert (f.base/'recovered.json').read_bytes()==original


@pytest.mark.parametrize('fault', ['no-preparation','missing-guard','missing-mask','active-containerd',
    'wrong-receipt','changed-authority','expired','boot','foreign-dropin','workload','missing-receipt'])
def test_recovery_preflight_denial_precedes_execute_and_cleanup(succession, monkeypatch, fault):
    f=succession
    if fault!='no-preparation':
        r.prepare_recovery(f.inputs/'succession.json');f.finish_runtime()
    else:f.put(r.APPROVAL,f.binding)
    if fault=='missing-guard':f.guard[0]=False
    if fault=='missing-mask':(f.runtime/'docker.socket').unlink()
    if fault=='active-containerd':f.units['containerd.service'].update(ActiveState='active',SubState='running',MainPID='9')
    if fault=='wrong-receipt':f.put(f.base/'recovered.json',b'{}')
    if fault=='changed-authority':f.put(r.APPROVAL,dict(f.binding,approval_reference='another_authority'))
    if fault=='expired':monkeypatch.setattr(c.time,'time',lambda:NOW+3600)
    if fault=='boot':f.boot[0]=BOOT_C
    if fault=='foreign-dropin':f.units['docker.socket']['DropInPaths']='/foreign.conf'
    if fault=='workload':f.put(f.proc/'1/comm',b'containerd-shim\n',0o644)
    if fault=='missing-receipt':(f.base/'recovered.json').unlink()
    before=list(f.trace)
    monkeypatch.setattr(r,'execute',lambda *a,**kw:pytest.fail('execute on denied input'))
    with pytest.raises(DENIED):r.recover(r.APPROVAL)
    delta=f.trace[len(before):]
    assert not any(x[:2] in {('/usr/bin/systemctl','stop'),('/usr/bin/systemctl','mask'),('/usr/bin/systemctl','start')} for x in delta)


def test_genuine_first_recovery_and_same_boot_restart(succession):
    f=succession
    (f.base/'recovered.json').unlink();f.put(r.APPROVAL,f.binding);f.finish_runtime()
    # First-use follows the accepted callback, which establishes denial itself.
    assert r.recover(r.APPROVAL)=='pre-docker'
    before=list(f.trace)
    with pytest.raises(r.RollbackError,match='already complete'):r.recover(r.APPROVAL)
    assert f.trace==before and f.guard[0]


class PowerLoss(BaseException):
    pass


@pytest.mark.parametrize('point', range(1,22))
def test_interrupted_preparation_is_preserved_and_never_replayed(succession,monkeypatch,point):
    f=succession;original=(f.base/'recovered.json').read_bytes();old=r.APPROVAL.read_bytes()
    write,rename,sync=r._write,r._rename,r._sync
    calls=[0]
    def boundary(fn,*args):
        result=fn(*args);calls[0]+=1
        if calls[0]==point:raise PowerLoss()
        return result
    with monkeypatch.context() as m:
        m.setattr(r,'_write',lambda *a:boundary(write,*a))
        m.setattr(r,'_rename',lambda *a:boundary(rename,*a))
        m.setattr(r,'_sync',lambda *a:boundary(sync,*a))
        with pytest.raises(PowerLoss):r.prepare_recovery(f.inputs/'succession.json')
    assert (f.base/'recovered.json').read_bytes()==original
    preserved=([r.APPROVAL.read_bytes()] if r.APPROVAL.exists() else [])
    assert old in preserved + [p.read_bytes() for p in r.ENTRIES.rglob('previous-approval.json')]
    monkeypatch.setattr(r,'execute',lambda *a,**kw:pytest.fail('interrupted preparation replayed'))
    with pytest.raises(DENIED):r.prepare_recovery(f.inputs/'succession.json')
    with pytest.raises(DENIED):r.recover(r.APPROVAL)


@pytest.mark.parametrize('point', range(1,11))
def test_interrupted_recovery_has_no_false_receipt_or_replay(succession,monkeypatch,point):
    f=succession;r.prepare_recovery(f.inputs/'succession.json');f.finish_runtime()
    old=(f.base/'recovered.json').read_bytes();write,rename,execute=r._write,r._rename,r.execute
    calls=[0]
    def boundary(fn,*args,**kw):
        result=fn(*args,**kw);calls[0]+=1
        if calls[0]==point:raise PowerLoss()
        return result
    with monkeypatch.context() as m:
        m.setattr(r,'_write',lambda *a:boundary(write,*a))
        m.setattr(r,'_rename',lambda *a:boundary(rename,*a))
        m.setattr(r,'execute',lambda *a,**kw:boundary(execute,*a,**kw))
        try:r.recover(r.APPROVAL)
        except PowerLoss:pass
    directory=r.ENTRIES/('a'*32+'-'+BOOT_B)
    assert (directory/'previous-receipt.json').read_bytes()==old
    target=f.base/'recovered.json'
    if target.exists() and target.read_bytes()!=old:
        # A death after the last atomic publication is a completed transaction,
        # never a reason to run restoration again.
        assert json.loads(target.read_bytes())['boot_id']==BOOT_B
        assert (directory/'commit.json').is_file()
    monkeypatch.setattr(r,'execute',lambda *a,**kw:pytest.fail('interrupted recovery replayed'))
    with pytest.raises(DENIED):r.recover(r.APPROVAL)
    assert f.guard[0]


@pytest.mark.parametrize('fault',['partial','symlink','hardlink','permissions','owner','directory','unknown-file'])
def test_journal_integrity_prevents_replay(succession,monkeypatch,fault):
    f=succession;r.prepare_recovery(f.inputs/'succession.json');f.finish_runtime()
    directory=r.ENTRIES/('a'*32+'-'+BOOT_B);p=directory/'previous-receipt.json'
    if fault=='partial':p.write_bytes(b'{')
    if fault=='symlink':p.unlink();p.symlink_to(f.base/'recovered.json')
    if fault=='hardlink':os.link(p,directory/'extra-link')
    if fault=='permissions':p.chmod(0o644)
    if fault=='owner':f.bad_owner.add(p.stat().st_ino)
    if fault=='directory':p.unlink();p.mkdir()
    if fault=='unknown-file':f.put(directory/'unknown',b'no')
    monkeypatch.setattr(r,'execute',lambda *a,**kw:pytest.fail('untrusted journal executed'))
    with pytest.raises(DENIED):r.recover(r.APPROVAL)


@pytest.mark.parametrize('replacement',['lock','parent'])
def test_host_lock_inode_replacement_stops_before_mutation(succession,replacement):
    f=succession
    with pytest.raises(r.RollbackError,match='lock replaced'):
        with r.recovery_lock():
            if replacement=='lock':r.LOCK.unlink();f.put(r.LOCK,b'')
            else:
                parent=r.LOCK.parent;parent.rename(parent.with_name('retired-lock-parent'));parent.mkdir(mode=0o700);f.put(r.LOCK,b'')
            r.Runner().check()


def test_host_lock_contention_is_nonblocking(succession):
    import fcntl
    f=succession;r.LOCK.parent.mkdir(mode=0o700)
    f.put(r.LOCK,b'')
    with r.LOCK.open('r+') as handle:
        fcntl.flock(handle,fcntl.LOCK_EX|fcntl.LOCK_NB)
        with pytest.raises(BlockingIOError):r.prepare_recovery(f.inputs/'succession.json')
    assert not r.ENTRIES.exists() and not f.guard[0]


def test_unchanged_helper_and_callback_fit_actual_bounded_reader(succession):
    f=succession
    for name in ('network_containment.py','network_rollback.py'):
        raw=c.pinned_input(f.candidate/name,0o644,65536)[0]
        assert 0<len(raw)<=65536 and raw==(f.candidate/name).read_bytes()


def stage_fresh_readmission(f,monkeypatch):
    """Separately approved synthetic installation, never a service start."""
    retained=f.base/'retained';retained.mkdir(mode=0o700)
    f.put(retained/'manifest.json',(f.base/'manifest.json').read_bytes())
    f.put(retained/'absolute.conf',b'previous timer')
    f.put(retained/'network_containment.py',b'original synthetic helper')
    f.put(retained/'network_rollback.py',b'original synthetic callback')
    manifest=copy.deepcopy(f.manifest)
    manifest.update(containment_id='b'*32,containment_sha256=r.sha((f.candidate/'network_containment.py').read_bytes()),callback_sha256=r.sha((f.candidate/'network_rollback.py').read_bytes()))
    # The helper's public fixed-target list is exercised with a map at the
    # filesystem boundary; these strings are never opened on the real host.
    compose_env='/etc/polymind/compose.env';compose='/opt/polymind/docker-compose.phase19.yml'
    policy=f.etc/'fresh-policy.json';monkeypatch.setattr(c,'POLICY',policy)
    targets={str(f.system/r.APP),str(f.system/r.UPDATER),str(f.system/'docker.service.d/polymind-network.conf'),str(policy),compose_env,compose}
    mapped={compose_env:b'fresh synthetic environment',compose:b'fresh synthetic compose',
            '/etc/systemd/system/polymind-network-rollback.timer.d/absolute.conf':b'fresh timer'}
    files={}
    for target in targets:
        raw=mapped.get(target,b'fresh synthetic '+Path(target).name.encode())
        if target not in mapped:f.put(target,raw,0o600 if target==str(policy) else 0o644)
        files[target]={'installed_sha256':r.sha(raw),'before_sha256':None,'before_mode':None,'snapshot':None}
    manifest['files']=files;f.put(f.base/'manifest.json',manifest)
    for unit in (r.APP,r.UPDATER):
        f.units[unit].update(LoadState='loaded',FragmentPath=str(f.system/unit),Slice='system.slice')
    doc={'window':{'from':f.binding['valid_from'],'until':f.binding['valid_until'],'provider_enabled':False,'independent_execution_reference':None},'names':{'host_udp':[]}}
    raw_policy=policy.read_bytes()
    original=c.trusted
    monkeypatch.setattr(c,'trusted',lambda path,mode=0o600:mapped[str(path)] if str(path) in mapped else original(path,mode))
    monkeypatch.setattr(c,'bootstrap_inputs',lambda:((raw_policy,()),None,doc,None))
    monkeypatch.setattr(c,'READMISSION_APPROVAL',f.etc/'readmission.json')
    binding=dict(version='phase19-readmission/1',old_id='a'*32,new_id='b'*32,boot_id=BOOT_B,
        recovery_sha256=r.sha(r.APPROVAL.read_bytes()),manifest_sha256=r.sha((f.base/'manifest.json').read_bytes()),
        policy_sha256=r.sha(raw_policy),timer_sha256=r.sha(b'fresh timer'),previous_timer_sha256=r.sha(b'previous timer'),
        rollback_at='2026-12-05T14:55:00Z',valid_from=f.binding['valid_from'],valid_until=f.binding['valid_until'],approval_reference='synthetic_fresh_decision')
    f.put(c.READMISSION_APPROVAL,binding)
    return binding


def test_real_same_boot_readmission_and_normal_history_archive(succession,monkeypatch):
    f=succession;r.prepare_recovery(f.inputs/'succession.json');f.finish_runtime();r.recover(r.APPROVAL)
    receipt=(f.base/'recovered.json').read_bytes();seal=(f.state/'seal.json').read_bytes()
    authority=stage_fresh_readmission(f,monkeypatch)
    assert c.readmission_binding()[0]['recovery_sha256']==authority['recovery_sha256']
    assert c.prepare_successor(r.Runner(recovery=c.recovery_binding(),helper=c.__file__))=='handoff'
    archive=f.base/('history-'+'a'*32)
    assert (archive/'recovered.json').read_bytes()==receipt and (archive/'seal.json').read_bytes()==seal
    assert json.loads((f.state/'seal.json').read_bytes())['id']=='b'*32
    assert json.loads((f.state/'state.json').read_bytes())['phase']=='handoff' and f.guard[0]
    assert (f.runtime/'docker.service').is_symlink() and (f.runtime/'docker.socket').is_symlink()
    assert not any(x[:2]==('/usr/bin/systemctl','start') and x[-1]=='docker.service' for x in f.trace)


@pytest.mark.parametrize('fault',['boot','authority-expiry','missing-guard','docker-receipt'])
def test_fresh_handoff_cannot_consume_stale_or_invalid_recovery(succession,monkeypatch,fault):
    f=succession;r.prepare_recovery(f.inputs/'succession.json');f.finish_runtime();r.recover(r.APPROVAL)
    stage_fresh_readmission(f,monkeypatch)
    if fault=='boot':f.boot[0]=BOOT_C
    if fault=='authority-expiry':monkeypatch.setattr(c.time,'time',lambda:NOW+3600)
    if fault=='missing-guard':f.guard[0]=False
    if fault=='docker-receipt':
        receipt=json.loads((f.base/'recovered.json').read_bytes());receipt['mode']='docker';f.put(f.base/'recovered.json',receipt)
    with pytest.raises(DENIED):c.prepare_successor(r.Runner(recovery=f.binding,helper=c.__file__))
    assert not (f.base/('history-'+'a'*32)).exists()


@pytest.mark.parametrize('point',['state-lock','authority','manifest','expiry'])
def test_changed_preparation_evidence_under_lock_is_denied(succession,monkeypatch,point):
    f=succession;original=r._archive_check
    def archive(*args):
        original(*args)
        if point=='state-lock':
            (f.state/'lock').unlink();f.put(f.state/'lock',b'')
        if point=='authority':f.put(f.inputs/'succession.json',dict(f.permission,approval_reference='changed'))
        if point=='manifest':f.put(f.base/'manifest.json',dict(f.manifest,container_ids=['1'*64]))
        if point=='expiry':monkeypatch.setattr(c.time,'time',lambda:NOW+3600)
    monkeypatch.setattr(r,'_archive_check',archive)
    with pytest.raises(DENIED):r.prepare_recovery(f.inputs/'succession.json')
    assert not f.guard[0]


def test_expiry_after_genuine_execute_never_publishes_receipt(succession,monkeypatch):
    f=succession;r.prepare_recovery(f.inputs/'succession.json');f.finish_runtime()
    execute=r.execute
    def expire(*args,**kwargs):
        mode=execute(*args,**kwargs);monkeypatch.setattr(c.time,'time',lambda:NOW+3600);return mode
    monkeypatch.setattr(r,'execute',expire)
    with pytest.raises(DENIED):r.recover(r.APPROVAL)
    assert not (f.base/'recovered.json').exists() and f.guard[0]
    with pytest.raises(DENIED):r.recover(r.APPROVAL)


def test_second_reboot_needs_new_proof_not_receipt_relabelling(succession,monkeypatch):
    f=succession;r.prepare_recovery(f.inputs/'succession.json');f.finish_runtime();r.recover(r.APPROVAL)
    previous=(f.base/'recovered.json').read_bytes();prior=r.APPROVAL.read_bytes()
    f.boot[0]=BOOT_C
    # Current-boot parser refuses even before the old receipt can be consumed.
    with pytest.raises(DENIED):r.recover(r.APPROVAL)
    monkeypatch.setattr(c.time,'time',lambda:NOW+7200)
    fresh=dict(f.binding,boot_id=BOOT_C,valid_from='2026-12-05T16:00:00Z',valid_until='2026-12-05T17:00:00Z',approval_reference='synthetic_third_boot')
    staged=r.NEXT/BOOT_C;staged.mkdir(mode=0o700)
    f.put(staged/'approval.json',fresh)
    permission=dict(f.permission,boot_id=BOOT_C,valid_from=fresh['valid_from'],valid_until=fresh['valid_until'],approval_reference='synthetic_third_prepare',previous_receipt_sha256=r.sha(previous),previous_approval_sha256=r.sha(prior),next_approval_sha256=r.sha((staged/'approval.json').read_bytes()))
    f.put(staged/'succession.json',permission)
    # Simulate only volatility, never modify the persistent stopped state/seal.
    f.guard[0]=False
    for unit in (r.APP,r.UPDATER):
        (f.runtime/unit).unlink();(f.runtime/(unit+'.d')/r.INHIBIT_NAME).unlink()
        f.units[unit].update(LoadState='not-found',FragmentPath='',DropInPaths='',Slice='')
    assert 'prepared' in r.prepare_recovery(staged/'succession.json')
    assert (f.base/'recovered.json').read_bytes()==previous
    assert r.recover(r.APPROVAL)=='pre-docker'
    value=json.loads((f.base/'recovered.json').read_bytes())
    assert value['boot_id']==BOOT_C
    assert (r.ENTRIES/('a'*32+'-'+BOOT_C)/'previous-receipt.json').read_bytes()==previous


@pytest.mark.parametrize('point',['write','sync','rename-exdev','containment-busy'])
def test_os_errors_leave_denial_and_no_automatic_resume(succession,monkeypatch,point):
    f=succession;original=(f.base/'recovered.json').read_bytes()
    if point=='write':
        actual=os.fsync
        def partial(fd):
            if stat.S_ISREG(os.fstat(fd).st_mode):raise OSError('synthetic disk failure')
            actual(fd)
        monkeypatch.setattr(os,'fsync',partial)
    elif point=='sync':monkeypatch.setattr(r,'_sync',lambda p:(_ for _ in ()).throw(OSError('synthetic directory failure')))
    elif point=='rename-exdev':monkeypatch.setattr(r,'_rename',lambda *a:(_ for _ in ()).throw(OSError(18,'synthetic EXDEV')))
    else:
        @__import__('contextlib').contextmanager
        def busy():raise c.LockBusy('synthetic contention');yield
        monkeypatch.setattr(c,'locked',busy)
    with pytest.raises(DENIED):r.prepare_recovery(f.inputs/'succession.json')
    assert (f.base/'recovered.json').read_bytes()==original


def test_protected_read_bound_and_true_absence(succession):
    f=succession;path=f.base/'input'
    assert r._read(path,missing=True) is None
    f.put(path,b'x'*16385)
    with pytest.raises(r.RollbackError):r._read(path)
    path.unlink();path.symlink_to(f.etc/'missing')
    with pytest.raises(OSError):r._read(path,missing=True)
    with pytest.raises(OSError):r._read(f.etc/'absent-parent'/'file',missing=True)


@pytest.mark.parametrize('point',['first-dropin','second-dropin','masks','reload'])
def test_interrupted_volatile_preparation_never_retires_receipt(succession,monkeypatch,point):
    f=succession;original=(f.base/'recovered.json').read_bytes();link=os.link;call=r.Runner.__call__;count=[0]
    if point.endswith('dropin'):
        def interrupted(*a,**kw):
            result=link(*a,**kw);count[0]+=1
            if count[0]==(1 if point=='first-dropin' else 2):raise PowerLoss()
            return result
        monkeypatch.setattr(os,'link',interrupted)
    else:
        def interrupted(self,args,**kw):
            result=call(self,args,**kw)
            if args[:2]==['/usr/bin/systemctl','mask' if point=='masks' else 'daemon-reload']:raise PowerLoss()
            return result
        monkeypatch.setattr(r.Runner,'__call__',interrupted)
    with pytest.raises(PowerLoss):r.prepare_recovery(f.inputs/'succession.json')
    assert (f.base/'recovered.json').read_bytes()==original and f.guard[0]
    monkeypatch.setattr(r,'execute',lambda *a,**kw:pytest.fail('interrupted preparation executed recovery'))
    with pytest.raises(DENIED):r.recover(r.APPROVAL)


def test_trial_like_failed_terminal_units_are_supported(succession):
    f=succession
    for unit in ('docker.service','docker.socket'):
        f.units[unit].update(ActiveState='failed',SubState='failed')
    r.prepare_recovery(f.inputs/'succession.json');f.finish_runtime()
    assert r.recover(r.APPROVAL)=='pre-docker'
    assert not any('timer' in str(part) for call in f.trace for part in call)


def test_real_candidate_loader_and_nonobject_refusal(succession):
    f=succession
    module=REAL_CANDIDATE(f.inputs/'approval.json')
    assert callable(module.pre_docker) and callable(module.readmission_binding)
    f.put(f.inputs/'approval.json',b'[]')
    with pytest.raises(r.RollbackError,match='object required'):REAL_CANDIDATE(f.inputs/'approval.json')


@pytest.mark.parametrize('point',['approval','guard'])
def test_last_commit_checkpoint_does_not_publish_changed_proof(succession,monkeypatch,point):
    f=succession;r.prepare_recovery(f.inputs/'succession.json');f.finish_runtime();original=r._write
    def mutate(path,raw):
        original(path,raw)
        if path.name=='commit.json':
            if point=='approval':f.put(r.APPROVAL,dict(f.binding,approval_reference='changed_before_publication'))
            else:f.guard[0]=False
    monkeypatch.setattr(r,'_write',mutate)
    with pytest.raises(DENIED):r.recover(r.APPROVAL)
    assert not (f.base/'recovered.json').exists()


def test_genuine_first_docker_backed_recovery_is_preserved(succession):
    f=succession
    (f.base/'recovered.json').unlink();f.binding['mode']='docker';f.put(r.APPROVAL,f.binding)
    f.units['docker.service'].update(ActiveState='active',SubState='running',MainPID='44')
    assert r.recover(r.APPROVAL)=='docker'
    assert json.loads((f.base/'recovered.json').read_bytes())['mode']=='docker'
    assert any(call[:2]==('/usr/bin/docker','info') for call in f.trace)
    assert not any(call[-1]=='check-pre-docker' for call in f.trace)


@pytest.mark.parametrize('fault', ['parent-group-zero', 'parent-group-other', 'parent-owner',
    'parent-mode', 'file-group', 'file-owner', 'file-mode', 'symlink', 'hardlink'])
def test_fixed_parent_preflight_denial_preserves_predecessor(succession, fault):
    f = succession
    receipt = (f.base/'recovered.json').read_bytes()
    approval = r.APPROVAL.read_bytes()
    parent = f.metadata[f.etc.lstat().st_ino]
    if fault == 'parent-group-zero': parent['st_gid'] = 0
    if fault == 'parent-group-other': parent['st_gid'] = 42
    if fault == 'parent-owner': parent['st_uid'] = 42
    if fault == 'parent-mode': f.etc.chmod(0o710)
    if fault == 'file-group': f.metadata[r.APPROVAL.lstat().st_ino] = {'st_gid': 10001}
    if fault == 'file-owner': f.metadata[r.APPROVAL.lstat().st_ino] = {'st_uid': 42}
    if fault == 'file-mode': r.APPROVAL.chmod(0o640)
    if fault == 'symlink':
        r.APPROVAL.rename(f.etc/'original'); r.APPROVAL.symlink_to(f.etc/'original')
    if fault == 'hardlink': os.link(r.APPROVAL, f.etc/'alias')
    with pytest.raises((r.RollbackError, OSError)):
        r.prepare_recovery(f.inputs/'succession.json')
    assert (f.base/'recovered.json').read_bytes() == receipt
    assert r.APPROVAL.read_bytes() == approval
    assert not (f.inputs/'retired-approval.json').exists()
    assert not r.ENTRIES.exists() and not f.guard[0]


@pytest.mark.parametrize('name', ['recovery-approval.json', 'compose.env', 'lock', 'state.json'])
def test_fixed_parent_exception_does_not_cover_other_inputs(succession, name):
    f = succession
    directory = f.base/'unrelated'; directory.mkdir(mode=0o700)
    f.metadata[directory.lstat().st_ino] = {'st_gid': 10001}
    path = f.put(directory/name, b'input')
    with pytest.raises(r.RollbackError, match='parent custody'): r._read(path)
    sibling = f.put(f.etc/'sibling', b'input')
    with pytest.raises(r.RollbackError, match='parent custody'): r._read(sibling)


def test_fixed_parent_descriptor_group_is_checked(succession, monkeypatch):
    f = succession
    real = os.fstat
    inode = f.etc.lstat().st_ino
    def changed(fd):
        info = real(fd)
        if info.st_ino == inode:
            class Changed:
                st_gid = 42
                def __getattr__(self, name): return getattr(info, name)
            return Changed()
        return info
    monkeypatch.setattr(os, 'fstat', changed)
    with pytest.raises(r.RollbackError, match='descriptor custody'): r._read(r.APPROVAL)


def test_fixed_parent_replacement_during_read_is_denied(succession, monkeypatch):
    f = succession
    real = os.fdopen
    def replaced(fd, *args, **kwargs):
        stream = real(fd, *args, **kwargs)
        f.etc.rename(f.etc.with_name('old-etc'))
        f.etc.mkdir(mode=0o700)
        f.metadata[f.etc.lstat().st_ino] = {'st_gid': 10001}
        f.put(r.APPROVAL, stream.read()); stream.seek(0)
        return stream
    monkeypatch.setattr(os, 'fdopen', replaced)
    with pytest.raises(r.RollbackError, match='changed'): r._read(r.APPROVAL)


@pytest.mark.parametrize('operation', ['write', 'retire'])
def test_fixed_publication_and_retirement_recheck_parent(succession, operation):
    f = succession
    original = r.APPROVAL.read_bytes()
    with r.recovery_lock():
        if operation == 'write': r.APPROVAL.unlink()
        f.metadata[f.etc.lstat().st_ino]['st_gid'] = 42
        with pytest.raises(r.RollbackError, match='parent custody'):
            if operation == 'write': r._write(r.APPROVAL, original)
            else: r._rename(r.APPROVAL, f.inputs/'retired-approval.json')
    assert not (f.inputs/'retired-approval.json').exists()
    if operation == 'write': assert not r.APPROVAL.exists()
    else: assert r.APPROVAL.read_bytes() == original
