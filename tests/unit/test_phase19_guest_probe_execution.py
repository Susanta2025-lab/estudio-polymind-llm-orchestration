"""Direct probe dispatch with real temporary transaction files, not a VM.

Only root metadata, systemctl/process execution and namespace/cgroup mount facts
are modeled. The fixture-specific manager deliberately implements no general
systemd API. The actual probe, containment predicates, locks and file logic run.
"""
import importlib.util
import json
import os
import stat
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

ROOT = Path(__file__).resolve().parents[2]
PROBE = ROOT/'tests/phase19_shutdown_guest_probe.py'
HELPER = ROOT/'deployment/phase19/network_containment.py'
OUTER = ('prepare','reload','dependency','start','active','exec-condition','inhibit',
         'stop','stopped','restored-status','kernel','lifetime','absent','cleanup')
INTERNAL = ('condition','bootstrap','prerequisite','post')


def load_probe():
    spec=importlib.util.spec_from_file_location('operational_probe',PROBE)
    p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
    return p


class Guest:
    """The eight known fixture lifecycles; filesystem/evidence are real /tmp files."""
    def __init__(self,tmp,monkeypatch,raw=None):
        self.p=load_probe();p=self.p
        if raw is not None:exec(compile(raw,str(PROBE),'exec'),p.__dict__)
        self.pending_fault=None;self.pending_processes=[]
        self.tmp=tmp;self.now=0.;self.stages=[];self.outer=[];self.calls=[];self.context_calls=[];self.context_stages=[];self.stack=[]
        self.quiet_calls=[];self.lines=set();self.jobs={};self.faults={};self.overrides={};self.cache={};self.active={};self.started={}
        self.recovering=False;self.recovery_cache='collect';self.collections=[];self.extra_roots=[];self.invocations={};self.serial=0
        p.WORK=tmp/'work';p.WORK.mkdir(mode=0o700)
        (p.WORK/'terminal.log').touch(mode=0o600)
        p.EVIDENCE=tmp/'transcript-evidence'
        p.persistent_disk=lambda _: 'ext4 /dev/fixture-disk\n'
        p.SYSTEM=tmp/'etc/systemd/system';p.RUNTIME=tmp/'run/systemd/system'
        p.SYSTEM.mkdir(parents=True);p.RUNTIME.mkdir(parents=True)
        (p.WORK/'probe.py').write_bytes(raw if raw is not None else PROBE.read_bytes())
        (p.WORK/'network_containment.py').write_bytes(HELPER.read_bytes())
        for path in (p.WORK/'probe.py',p.WORK/'network_containment.py'):path.chmod(0o644)
        self.kernel=tmp/'kernel';self.groups=self.kernel/'sys/fs/cgroup/system.slice';self.groups.mkdir(parents=True)
        self.runtime=tmp/'runtime';self.runtime.mkdir()
        original_lstat=Path.lstat;original_exists=Path.exists
        keys=('st_mode','st_dev','st_ino','st_uid','st_gid','st_size','st_nlink','st_mtime_ns','st_ctime_ns')
        def root_info(info,*,temporary_root=False):
            d={key:getattr(info,key) for key in keys};d.update(st_uid=0,st_gid=0)
            if temporary_root:d['st_mode']=stat.S_IFDIR|0o755
            return SimpleNamespace(**d)
        monkeypatch.setattr(Path,'lstat',lambda path:root_info(original_lstat(path),temporary_root=path==Path('/tmp')))
        def exists(path):
            if str(path).startswith('/run/b03-proof-callback'):
                return original_exists(self.runtime/path.name)
            return original_exists(path)
        monkeypatch.setattr(Path,'exists',exists)
        self.os=SimpleNamespace(**vars(os));self.os.geteuid=lambda:0
        self.os.environ={};self.os.fstat=lambda fd:root_info(os.fstat(fd))
        p.os=self.os;p.time=SimpleNamespace(monotonic=lambda:self.now,sleep=self.advance)
        p.subprocess=SimpleNamespace(**vars(subprocess));p.subprocess.run=self.process
        p.subprocess.Popen=lambda *a,**k:PendingDependency(self,*a,**k)
        original_helper=p.helper
        def helper():
            c=original_helper();c.os=self.os;c.time=p.time;c.boot_id=lambda:'00000000-0000-0000-0000-000000000001'
            c.SYSTEM=p.SYSTEM;c.RUNTIME=p.RUNTIME;c.CGROUP_ROOT=str(self.groups.parent)
            c.subprocess=p.subprocess;c.command=lambda args,**kw:self.command(args,**kw)
            fd=os.open(self.kernel,os.O_RDONLY|os.O_DIRECTORY)
            try:
                info=os.fstat(fd);fields=dict(line.split(':',1) for line in Path('/proc/self/fdinfo/'+str(fd)).read_text().splitlines())
                mount=(fields['mnt_id'].strip(),f'{os.major(info.st_dev)}:{os.minor(info.st_dev)}')
            finally:os.close(fd)
            c.namespace_mapping=lambda:mount;c.cgroup_filesystem=lambda _:None
            opening=c.directory_fd
            c.directory_fd=lambda path,*,parent=None:opening(str(self.kernel) if path=='/' and parent is None else path,parent=parent)
            read=c.bounded_read
            c.bounded_read=lambda path,limit=65536:('CapEff:\t1000\nCapPrm:\t1000\nCapBnd:\t1000\n' if path=='/proc/self/status' else read(path,limit))
            quiet=c.quiet
            def observed(unit,run,**kwargs):
                self.quiet_calls.append((unit,kwargs.get('context')))
                return quiet(unit,run,**kwargs)
            c.quiet=observed
            return c
        p.helper=helper
        context=p.context
        def observed_context(c,unit):
            self.context_calls.append(unit);self.context_stages.append((self.stack[-1] if self.stack else 'direct-proof',unit));return context(c,unit)
        p.context=observed_context

    def invoke(self,stage,*,outer=False):
        self.stages.append(stage);self.stack.append(stage)
        if outer:self.outer.append(stage)
        previous=sys.argv;previous_trace=sys.gettrace();sys.argv=['probe',stage]
        def trace(frame,event,arg):
            if event=='line' and frame.f_code is self.p.main.__code__:self.lines.add(frame.f_lineno)
            return trace
        sys.settrace(trace)
        try:return self.p.main()
        finally:sys.argv=previous;sys.settrace(previous_trace);self.stack.pop()

    def advance(self,seconds):
        self.now+=seconds
        for unit in tuple(self.active):
            if self.active[unit] and '/usr/bin/sleep 120\n' in self.cache.get(unit,'') and self.now-self.started[unit]>=120:
                self.stop(unit)  # Clean exit does not trigger on-failure restart.

    def load_unit(self,unit):
        path=self.p.SYSTEM/unit
        self.cache[unit]=path.read_text() if path.exists() else ''
        self.cache[unit+'.masked']=not self.cache[unit] and (self.p.RUNTIME/unit).is_symlink()
        self.cache[unit+'.implicit']=False
        if not self.cache[unit] and not self.cache[unit+'.masked']:self.invocations.pop(unit,None)
        self.cache[unit+'.dropins']={str(f):f.read_text() for base in (self.p.SYSTEM,self.p.RUNTIME)
            for f in sorted((base/(unit+'.d')).glob('*.conf'))}

    def reload(self):
        for unit in self.p.UNITS:self.load_unit(unit)

    def collect(self, unit):
        # Explicit loss injection, not a claim about PID1's garbage-collection timing.
        self.collections.append(unit);self.invocations.pop(unit,None)
        for key in (unit, unit+'.masked', unit+'.dropins', unit+'.implicit'):
            self.cache.pop(key, None)

    def props(self,unit):
        if self.recovering and not self.active.get(unit) and not self.jobs.get(unit):
            if self.recovery_cache=='collect':self.collect(unit)
            elif self.recovery_cache=='dropins':
                self.cache[unit+'.dropins']={str(f):f.read_text() for base in (self.p.SYSTEM,self.p.RUNTIME)
                    for f in sorted((base/(unit+'.d')).glob('*.conf'))}
            if unit not in self.cache:self.load_unit(unit)  # Named observation may reload a collected identity.
        if unit not in self.cache:self.load_unit(unit)  # A first named lookup loads available definitions.
        p=self.p;raw=self.cache.get(unit,'');dropins=self.cache.get(unit+'.dropins',{})
        mask=p.RUNTIME/unit;masked=self.cache.get(unit+'.masked',False)
        implicit=unit==p.SLICE and not raw and not masked
        if implicit:self.cache[unit+'.implicit']=True
        description=next((line.split('=',1)[1] for line in raw.splitlines() if line.startswith('Description=')),
                         'Slice /system/b03proofempty' if implicit else unit)
        current=(p.SYSTEM/unit).read_text() if (p.SYSTEM/unit).exists() else ''
        current_dropins={str(f):f.read_text() for base in (p.SYSTEM,p.RUNTIME) for f in sorted((base/(unit+'.d')).glob('*.conf'))}
        merged=raw+'\n'+'\n'.join(dropins.values());success=[]
        for line in merged.splitlines():
            if line.startswith('SuccessExitStatus='):
                value=line.split('=',1)[1];success=success+value.split() if value else []
        active=self.active.get(unit,False);pid='101' if active and unit not in {p.APP,p.SLICE,p.DEPENDENT} else '0'
        data=dict(Id=unit,Names=unit,LoadState='loaded' if raw or implicit else 'masked' if masked else 'not-found',
          ActiveState='active' if active else 'inactive',SubState=('running' if pid!='0' else 'exited') if active else 'dead',
          Job=self.jobs.get(unit,''),FragmentPath=str(p.SYSTEM/unit) if raw else str(mask) if masked else '',
          DropInPaths=' '.join(dropins),Transient='no',Description=description,
          NeedDaemonReload='yes' if masked and dropins else 'no' if (raw,dropins)==(current,current_dropins) else 'yes',
          MainPID=pid,ControlPID='0',TasksCurrent='[not set]',Slice='system.slice' if raw else '',
          ControlGroup='/system.slice/'+unit if active and pid!='0' else '',InvocationID=self.invocations.get(unit,''),
          Restart='no' if 'Restart=no' in merged else 'on-failure',SuccessExitStatus=' '.join(success))
        if unit==p.SLICE and active:data['SubState']='active'
        data.update(self.overrides.get(unit,{}))
        return data

    def group(self,unit,populated):
        folder=self.groups/unit;folder.mkdir(exist_ok=True)
        (folder/'cgroup.events').write_text(f'populated {populated}\nfrozen 0\n')
        (folder/'pids.current').write_text(str(populated)+'\n')
        (folder/'cgroup.procs').write_text('')

    def drop_group(self,unit):
        folder=self.groups/unit
        if folder.exists():
            for f in folder.iterdir():f.unlink()
            folder.rmdir()

    def post(self,result):
        previous=dict(self.os.environ);self.os.environ['SERVICE_RESULT']=result
        try:self.invoke('post')
        finally:self.os.environ.clear();self.os.environ.update(previous)

    def condition(self,unit):
        try:self.invoke('condition');return True
        except SystemExit:
            if unit in {self.p.APP,self.p.UPDATER}:self.post('exec-condition')
            return False

    def start(self,unit):
        p=self.p
        if self.active.get(unit):return 0
        if unit==p.DEPENDENT:
            self.start(p.UPDATER)
        merged=self.cache.get(unit,'')+'\n'+'\n'.join(self.cache.get(unit+'.dropins',{}).values())
        if 'ConditionPathExists=!' in merged:return 0
        if unit in {p.APP,p.UPDATER,p.DEPENDENT}:
            if not self.condition(unit):return 0
            try:
                if unit==p.UPDATER:self.invoke('bootstrap')
                if unit==p.DEPENDENT:self.invoke('prerequisite')
            except (ValueError,OSError,SystemExit):return 1
            marker='dependent-started' if unit==p.DEPENDENT else 'bootstrap-'+unit
            (p.WORK/marker).touch()
        if unit in {p.READER,p.FAILED,p.TIMED_OUT}:
            suffix='' if unit==p.READER else '-fail' if unit==p.FAILED else '-timeout'
            directory=self.runtime/('b03-proof-callback'+suffix);directory.mkdir()
            try:
                if unit==p.READER:
                    assert 'CapabilityBoundingSet=CAP_NET_ADMIN' in merged and 'NoNewPrivileges=true' in merged
                    self.os.environ['B03_RESTRICTED_READER']='1'
                    try:self.invoke('stopped')
                    finally:self.os.environ.pop('B03_RESTRICTED_READER')
                    return 0
                return 1
            finally:directory.rmdir()
        self.active[unit]=True;self.started[unit]=self.now
        self.serial+=1;self.invocations[unit]=format(self.serial,'032x')
        if unit==p.SLICE:self.group(unit,0)
        elif unit==p.CHILD:self.group(p.SLICE,1)
        elif unit==p.UPDATER:self.group(unit,1)
        return 0

    def stop(self,unit):
        if self.active.pop(unit,False) and unit in {self.p.APP,self.p.UPDATER}:self.post('success')
        self.jobs.pop(unit,None);self.drop_group(unit)
        if unit==self.p.CHILD:self.group(self.p.SLICE,0)

    def command(self,args,**kwargs):
        assert args[0]=='/usr/bin/systemctl','unexpected non-manager external operation'
        return self.execute(args[1:])

    def process(self,argv,**kwargs):
        assert argv[0]=='/usr/bin/systemctl'
        assert kwargs==dict(text=True,capture_output=True,timeout=20,check=True)
        output=self.execute(argv[1:])
        return subprocess.CompletedProcess(argv,0,stdout=output,stderr='')

    def execute(self,args):
        p=self.p;verb=args[0];self.calls.append(tuple(args))
        if verb in self.faults:
            if isinstance(self.faults[verb],BaseException):raise self.faults[verb]
            return self.faults[verb]
        if verb=='show' and args[1]=='--property=UnitPath':return ' '.join(map(str,(p.SYSTEM,p.RUNTIME,*self.extra_roots)))+'\n'
        if verb=='show':
            unit=args[1];keys=next(a.split('=',1)[1].split(',') for a in args if a.startswith('--property='))
            data=self.props(unit)
            return '\n'.join(k+'='+data[k] for k in keys)+'\n'
        if verb.startswith('list-'):
            if verb=='list-unit-files':
                found=[u+' disabled enabled' for u in p.UNITS if (p.SYSTEM/u).exists()]
                return '\n'.join(['docker.service enabled enabled',*found])+'\n'
            if verb=='list-units':
                return '\n'.join(u+' loaded inactive dead '+('Slice /system/b03proofempty' if self.cache.get(u+'.implicit') else 'owned fixture')
                                 for u in p.UNITS if self.cache.get(u) or self.cache.get(u+'.implicit'))
            if verb=='list-jobs':return '\n'.join(u for u in self.jobs)
            raise AssertionError('unsupported manager query')
        if verb=='daemon-reload':self.reload();return ''
        if verb=='mask':
            for unit in (p.APP,p.UPDATER):(p.RUNTIME/unit).symlink_to('/dev/null')
            self.reload();return ''
        if verb=='disable':return ''
        assert verb in {'start','stop'}
        for unit in args[1:]:
            assert unit in p.UNITS
            if verb=='stop':self.stop(unit)
            elif self.start(unit):raise subprocess.CalledProcessError(1,['systemctl',*args])
        return ''


class PendingDependency:
    """Synchronous boundary model of the one controlled lock-contention child."""
    def __init__(self,guest,argv,**kwargs):
        assert argv==['/usr/bin/systemctl','start',guest.p.DEPENDENT]
        self.guest=guest;self.returncode=None;self.killed=False;self.waits=[]
        guest.pending_processes.append(self)
        assert not guest.condition(guest.p.UPDATER)  # Real nonblocking flock denies.
        if guest.pending_fault=='missing-signal':(guest.p.WORK/'condition-denied').unlink()
    def communicate(self,timeout):
        p=self.guest.p;self.waits.append(timeout)
        if self.returncode is None and self.guest.pending_fault=='communicate-timeout':
            raise subprocess.TimeoutExpired('systemctl client',timeout)
        if self.returncode is None:
            assert self.guest.condition(p.DEPENDENT)
            try:self.guest.invoke('prerequisite')
            except (OSError,ValueError,SystemExit):self.returncode=1
            else:raise AssertionError('missing bootstrap admitted dependent')
        return b'',b''
    def kill(self):
        self.returncode=-9;self.killed=True
        self.guest.jobs[self.guest.p.DEPENDENT]='77'  # Killing a client proves no PID1 job cancellation.


@pytest.fixture
def guest(tmp_path,monkeypatch):return Guest(tmp_path,monkeypatch)


def test_coherent_all_dispatch_sequence_and_operator_delay(guest,record_testsuite_property):
    for stage in OUTER:
        guest.invoke(stage,outer=True)
        if stage=='start':
            guest.advance(125)
            assert guest.active[guest.p.UPDATER]
            assert 'ExecStart=/usr/bin/sleep infinity\n' in guest.cache[guest.p.UPDATER]
            assert 'ExecStart=/usr/bin/sleep 120\n' in guest.cache[guest.p.CHILD]
    assert tuple(guest.outer)==OUTER
    assert set(guest.stages)==set(OUTER+INTERNAL)
    from collections import Counter
    record_testsuite_property('probe_main_dispatch_counts',json.dumps(dict(Counter(guest.stages)),sort_keys=True))
    record_testsuite_property('probe_outer_sequence',','.join(guest.outer))
    record_testsuite_property('probe_main_executed_lines',len(guest.lines))
    assert (guest.p.WORK/'complete').is_file()  # Created ONLY by actual absent.
    assert len(guest.context_calls)>=12
    assert list(guest.p.SYSTEM.iterdir())==[] and list(guest.p.RUNTIME.iterdir())==[]
    assert all(not guest.active.get(unit) and not guest.jobs.get(unit) for unit in guest.p.UNITS)
    for branch in ('active','inhibit','absent'):
        assert [unit for stage,unit in guest.context_stages if stage==branch]==[guest.p.APP,guest.p.UPDATER]


@pytest.mark.parametrize('branch',['active','inhibit','absent'])
def test_original_context_shadowing_direct_main(guest,branch):
    # Load exact baseline source, not a rewritten reproduction.
    original=subprocess.check_output(['git','show','525ec113dd1edc86f10fd985e0e7a9a6d211244b:tests/phase19_shutdown_guest_probe.py'])
    code=compile(original,str(PROBE),'exec');namespace={}
    exec(code,namespace)
    guest.p.main=type(guest.p.main)(namespace['main'].__code__,guest.p.__dict__)
    for stage in ('prepare','reload','start'):guest.invoke(stage)
    if branch!='active':guest.invoke('exec-condition')
    if branch=='absent':
        with pytest.raises(UnboundLocalError):guest.invoke('inhibit')
        guest.invoke('stop');guest.invoke('stopped')
    before=len(guest.quiet_calls)
    with pytest.raises(NameError,match='context'):guest.invoke(branch)
    assert len(guest.quiet_calls)==before


def test_original_updater_has_clean_expiry_without_restart(guest):
    original=subprocess.check_output(['git','show','525ec113dd1edc86f10fd985e0e7a9a6d211244b:tests/phase19_shutdown_guest_probe.py'])
    namespace={};exec(compile(original,str(PROBE),'exec'),namespace)
    guest.p.main=type(guest.p.main)(namespace['main'].__code__,guest.p.__dict__)
    guest.invoke('prepare');guest.invoke('reload');guest.invoke('start');guest.advance(125)
    assert not guest.active.get(guest.p.UPDATER)


def recovery_body():
    text=(ROOT/'docs/operations/phase_19_network_policy.md').read_text()
    block=text.split('<!-- B03_SCOPED_RECOVERY_BEGIN -->',1)[1].split('<!-- B03_SCOPED_RECOVERY_END -->',1)[0]
    shell=block.split('```sh\n',1)[1].rsplit('```',1)[0].splitlines()
    assert shell[0]=="timeout 60s python3 -I - <<'PY'" and shell[-1]=='PY'
    return '\n'.join(shell[1:-1])+'\n'


def final_recovery_absence(p):
    namespace={'__name__':'documented_recovery'}
    exec(compile(recovery_body(),'documented_scoped_recovery','exec'),namespace)
    namespace['os']=p.os
    return namespace['recovery_final_absence'](p)


def recover(guest, *, interrupt_after=None):
    namespace={'__name__':'documented_recovery'}
    exec(compile(recovery_body(),'documented_scoped_recovery','exec'),namespace)
    # Model root custody ONLY; execute the exact documented body with real /tmp
    # files. Its compiled public candidate hashes remain literal and checked.
    namespace['os']=guest.os
    import hashlib
    previous=guest.recovering;guest.recovering=True
    try:
        return namespace['recover'](guest.p,hashlib.sha256(PROBE.read_bytes()).hexdigest(),
                                    hashlib.sha256(HELPER.read_bytes()).hexdigest(),interrupt_after=interrupt_after)
    finally:guest.recovering=previous


def through(guest,last):
    for stage in OUTER:
        guest.invoke(stage,outer=True)
        if stage==last:return
    raise AssertionError('unknown checkpoint')


@pytest.mark.parametrize('cache_policy',['retain','dropins','collect'])
@pytest.mark.parametrize('checkpoint',['start','inhibit','restored-status','absent'])
def test_documented_recovery_authenticated_checkpoints(guest,checkpoint,cache_policy):
    guest.recovery_cache=cache_policy
    through(guest,checkpoint)
    had_complete=(guest.p.WORK/'complete').exists()
    foreign=guest.p.SYSTEM/'unrelated.service';foreign.write_text('leave intact')
    plan=recover(guest)
    assert plan['complete'] and len(plan['removed'])==len(plan['nodes'])
    assert (guest.p.WORK/'recovery-evidence.tar').is_file()
    assert (guest.p.WORK/'complete').exists()==had_complete
    assert foreign.read_text()=='leave intact'
    assert all(not (guest.p.SYSTEM/u).exists() for u in guest.p.UNITS)
    assert all(not guest.active.get(u) and not guest.jobs.get(u) for u in guest.p.UNITS)
    before=len([x for x in guest.calls if x[0]=='stop'])
    assert recover(guest)['complete']
    assert len([x for x in guest.calls if x[0]=='stop'])==before


@pytest.mark.parametrize('point',['inhibit-publication','restoration-pending-reload','bound-partial-removal'])
def test_recovery_after_intermediate_valid_checkpoints(guest,point):
    p=guest.p
    if point=='inhibit-publication':
        through(guest,'exec-condition');guest.faults['mask']=subprocess.CalledProcessError(1,['systemctl','mask'])
        with pytest.raises(subprocess.CalledProcessError):guest.invoke('inhibit')
    elif point=='restoration-pending-reload':
        through(guest,'stopped');guest.faults['daemon-reload']=subprocess.TimeoutExpired('reload',20)
        with pytest.raises(subprocess.TimeoutExpired):guest.invoke('restored-status')
    else:
        through(guest,'lifetime');original=p.remove_owned
        def interrupted(path):original(path);raise OSError('after ledger checkpoint')
        p.remove_owned=interrupted
        with pytest.raises(OSError):guest.invoke('absent')
    guest.faults.clear()
    assert recover(guest)['complete']
    assert not (p.WORK/'complete').exists()


@pytest.mark.parametrize('fault',['foreign-owner','modified-file','pending-job','malformed-response','timeout','wrong-probe','wrong-helper','wrong-boot'])
def test_recovery_refuses_ambiguous_transaction_before_stop(guest,fault):
    through(guest,'start');p=guest.p
    if fault=='foreign-owner':guest.overrides[p.APP]={'Description':'foreign transaction'}
    elif fault=='modified-file':(p.SYSTEM/p.APP).write_text('foreign replacement')
    elif fault=='pending-job':guest.jobs[p.APP]='77'
    elif fault=='malformed-response':guest.faults['show']='Id=wrong\n'
    elif fault=='timeout':guest.faults['show']=subprocess.TimeoutExpired('show',20)
    elif fault in {'wrong-probe','wrong-helper'}:
        path=p.WORK/('probe.py' if fault=='wrong-probe' else 'network_containment.py');path.write_bytes(path.read_bytes()+b'\n# replaced\n')
    else:
        data=p.control_json('owner.json');data['boot']='00000000-0000-0000-0000-000000000002';p.save_json('owner.json',data)
    before=len(guest.calls)
    with pytest.raises((AssertionError,ValueError,OSError,subprocess.TimeoutExpired)):recover(guest)
    assert not any(c[0] in {'stop','daemon-reload'} for c in guest.calls[before:])
    assert not (p.WORK/'recovery-plan.json').exists()


def test_recovery_failed_stop_never_removes_configuration(guest):
    through(guest,'start');p=guest.p
    before={str(f):f.read_bytes() for f in p.SYSTEM.rglob('*') if f.is_file()}
    guest.faults['stop']=subprocess.CalledProcessError(1,['systemctl','stop'])
    with pytest.raises(subprocess.CalledProcessError):recover(guest)
    assert all(Path(name).read_bytes()==raw for name,raw in before.items())
    assert not (p.WORK/'recovery-evidence.tar').exists()
    guest.faults.clear();assert recover(guest)['complete']


@pytest.mark.parametrize('after_unlink',[False,True])
def test_journaled_recovery_interruption_can_resume_without_second_stop(guest,monkeypatch,after_unlink):
    through(guest,'inhibit');p=guest.p;victim=p.helper().APP_GATE
    original=Path.unlink;interrupted=False
    def unlink(path,*args,**kwargs):
        nonlocal interrupted
        if path==victim and not interrupted:
            interrupted=True
            if after_unlink:original(path,*args,**kwargs)
            raise OSError('controlled journaled interruption')
        return original(path,*args,**kwargs)
    monkeypatch.setattr(Path,'unlink',unlink)
    with pytest.raises(OSError):recover(guest)
    plan=p.control_json('recovery-plan.json');assert plan['intent']==str(victim)
    stops=len([c for c in guest.calls if c[0]=='stop'])
    assert recover(guest)['complete']
    assert len([c for c in guest.calls if c[0]=='stop'])==stops
    assert not (p.WORK/'complete').exists()


def test_unjournaled_probe_removal_gap_is_explicit_stop(guest):
    through(guest,'lifetime');p=guest.p;original=p.save_json
    def interrupted(name,data,**kwargs):
        if name=='owned.json' and not data[str(p.SYSTEM/p.APP)]['present']:
            raise OSError('unlink completed; ledger update did not')
        return original(name,data,**kwargs)
    p.save_json=interrupted
    with pytest.raises(OSError):guest.invoke('absent')
    before=len(guest.calls)
    with pytest.raises(ValueError,match='disappeared'):recover(guest)
    assert not any(c[0]=='stop' for c in guest.calls[before:])


def test_recovery_reproves_absence_after_final_reload_interruption(guest):
    through(guest,'start');p=guest.p;original=p.systemctl_raw
    def interrupted(*args):
        if args[0]=='list-unit-files':raise OSError('after final reload, before receipt')
        return original(*args)
    p.systemctl_raw=interrupted
    with pytest.raises(OSError):recover(guest)
    p.systemctl_raw=original
    before=len(guest.calls)
    assert recover(guest)['complete']
    assert not any(c[0]=='stop' for c in guest.calls[before:])


def test_normal_cleanup_gate_is_not_bypassed_for_failure_recovery(guest):
    through(guest,'start');before=len(guest.calls)
    with pytest.raises(AssertionError,match='incomplete probe'):guest.invoke('cleanup')
    assert not any(c[0]=='stop' for c in guest.calls[before:])
    assert recover(guest)['complete']
    assert not (guest.p.WORK/'complete').exists()


@pytest.mark.parametrize('artifact',['pending-plan','archive-without-plan','partial-preparation'])
def test_recovery_refuses_incomplete_evidence_before_mutation(guest,artifact):
    through(guest,'start');p=guest.p
    if artifact=='partial-preparation':
        data=p.control_json('owned.json');del data[str(p.SYSTEM/p.READER)];p.save_json('owned.json',data)
    else:
        path=p.WORK/('.recovery-plan-pending' if artifact=='pending-plan' else 'recovery-evidence.tar')
        path.write_text('partial');path.chmod(0o600)
    before=len(guest.calls)
    with pytest.raises((AssertionError,ValueError)):recover(guest)
    assert not any(c[0] in {'stop','daemon-reload'} for c in guest.calls[before:])


def test_recovery_resumption_refuses_foreign_manager_without_another_stop(guest,monkeypatch):
    through(guest,'inhibit');p=guest.p;victim=p.helper().APP_GATE;unlink=Path.unlink
    def interrupted(path,*args,**kwargs):
        if path==victim:raise OSError('before journaled unlink')
        return unlink(path,*args,**kwargs)
    monkeypatch.setattr(Path,'unlink',interrupted)
    with pytest.raises(OSError):recover(guest)
    guest.overrides[p.APP]={'FragmentPath':'/usr/lib/systemd/system/foreign.service'}
    before=len(guest.calls)
    with pytest.raises(AssertionError,match='manager identity changed'):recover(guest)
    assert not any(c[0]=='stop' for c in guest.calls[before:])
    assert victim.exists()


def test_recovery_journal_corruption_refused_without_lifecycle_operation(guest,monkeypatch):
    through(guest,'start');p=guest.p;victim=p.helper().APP_GATE;unlink=Path.unlink
    def interrupted(path,*args,**kwargs):
        if path==victim:raise OSError('before unlink')
        return unlink(path,*args,**kwargs)
    monkeypatch.setattr(Path,'unlink',interrupted)
    with pytest.raises(OSError):recover(guest)
    (p.WORK/'recovery-plan.json').write_text('{')
    before=len(guest.calls)
    with pytest.raises(ValueError):recover(guest)
    assert not any(c[0] in {'stop','daemon-reload'} for c in guest.calls[before:])


def test_recovery_never_deletes_foreign_directory_entry(guest,monkeypatch):
    through(guest,'start');p=guest.p;victim=p.helper().APP_GATE;unlink=Path.unlink;foreign=victim.parent/'foreign.txt'
    def interrupted(path,*args,**kwargs):
        if path==victim and not foreign.exists():
            foreign.write_text('do not remove');raise OSError('foreign entry appeared')
        return unlink(path,*args,**kwargs)
    monkeypatch.setattr(Path,'unlink',interrupted)
    with pytest.raises(OSError):recover(guest)
    with pytest.raises(AssertionError,match='foreign directory entry'):recover(guest)
    assert foreign.read_text()=='do not remove'


@pytest.mark.parametrize('conflict',['unrecorded-mask','foreign-mask','unexpected-directory-entry'])
def test_recovery_inventory_conflict_refused_before_reload_or_stop(guest,conflict):
    through(guest,'inhibit' if conflict=='foreign-mask' else 'start');p=guest.p
    if conflict=='unexpected-directory-entry':
        foreign=p.helper().APP_GATE.parent/'foreign.txt';foreign.write_text('leave intact')
    else:
        foreign=p.RUNTIME/p.APP
        if conflict=='foreign-mask':foreign.rename(p.WORK/'original-mask')
        foreign.symlink_to('/dev/null')
    before=len(guest.calls)
    with pytest.raises(AssertionError):recover(guest)
    assert not any(c[0] in {'daemon-reload','stop'} for c in guest.calls[before:])
    assert foreign.is_symlink() if conflict!='unexpected-directory-entry' else foreign.read_text()=='leave intact'
    assert not (p.WORK/'recovery-plan.json').exists()


@pytest.mark.parametrize('outcome',['normal','recovered','refused'])
def test_persistent_evidence_preserves_each_outcome_without_overwrite(guest,capsys,outcome):
    import hashlib
    through(guest,'cleanup' if outcome=='normal' else 'inhibit')
    if outcome=='recovered':recover(guest)
    if outcome=='refused':
        # A refused/malformed journal remains evidence, never a valid receipt.
        for name,raw in (('recovery-plan.json',b'{'),('recovery-evidence.tar',b'partial archive')):
            path=guest.p.WORK/name;path.write_bytes(raw);path.chmod(0o600)
    log=guest.p.WORK/'terminal.log'
    log.write_text(capsys.readouterr().out+'operator UTC/exit/timing; retain any STOP\n');log.chmod(0o600)
    namespace={'preserve':export_module(guest).preserve}
    base=guest.tmp/'persistent-evidence';before=len(guest.calls)
    first,manifest=namespace['preserve'](guest.p.WORK,base)
    assert len(guest.calls)==before  # Export never issues manager lifecycle operations.
    assert stat.S_IMODE(first.stat().st_mode)==0o700
    for name,record in manifest['files'].items():
        if record['status']=='COPIED':
            assert (first/name).read_bytes()==(guest.p.WORK/name).read_bytes()
            assert hashlib.sha256((first/name).read_bytes()).hexdigest()==record['sha256']
            assert stat.S_IMODE((first/name).stat().st_mode)==0o600
    assert manifest['recovery_identity_check']=={
        'normal':'NO_JOURNAL','recovered':'IDENTITIES_MATCH_COMPLETE','refused':'INVALID_OR_INCOMPLETE'}[outcome]
    assert (first/'owner.json').is_file() and (first/'owned.json').is_file()
    assert (first/'terminal.log').read_bytes()==log.read_bytes()
    assert 'lost manager cache binding' in manifest['limitations']
    receipt=(first/'manifest.json').read_bytes()
    assert json.loads(receipt)==manifest and stat.S_IMODE((first/'manifest.json').stat().st_mode)==0o600
    second,_=namespace['preserve'](guest.p.WORK,base)
    assert second!=first and (first/'manifest.json').read_bytes()==receipt


def test_candidate_context_binding_and_lifetime_are_narrow_changes():
    import ast
    import hashlib
    import symtable
    original=subprocess.check_output(['git','show','525ec113dd1edc86f10fd985e0e7a9a6d211244b:tests/phase19_shutdown_guest_probe.py'])
    assert hashlib.sha256(original).hexdigest()=='f02e42f7e5f929f7ef5f11adf97b85dd8a4622472bd2a548d5b5c73031e0ecef'
    def definition(raw,name):return next(n for n in ast.parse(raw).body if isinstance(n,ast.FunctionDef) and n.name==name)
    assert ast.dump(definition(original,'context'))==ast.dump(definition(PROBE.read_bytes(),'context'))
    main=next(s for s in symtable.symtable(PROBE.read_text(),str(PROBE),'exec').get_children() if s.get_name()=='main')
    assert main.lookup('context').is_global() and not main.lookup('context').is_assigned()
    assert main.lookup('bootstrap_context').is_local()


@pytest.mark.parametrize('fault',['missing-signal','communicate-timeout'])
def test_dependency_child_failure_is_bounded_and_pending_jobs_block_recovery(guest,fault):
    through(guest,'reload');guest.pending_fault=fault
    with pytest.raises((AssertionError,subprocess.TimeoutExpired)):guest.invoke('dependency')
    process=guest.pending_processes[-1]
    assert process.killed and process.waits[-1]==5
    assert guest.jobs[guest.p.DEPENDENT]=='77'
    assert not (guest.p.WORK/'dependent-started').exists()
    before=len(guest.calls)
    with pytest.raises(ValueError,match='queued fixture identity'):recover(guest)
    assert not any(c[0]=='stop' for c in guest.calls[before:])


def masked_checkpoint(guest, absent=None):
    through(guest,'lifetime');p=guest.p;c=p.helper();c.guard_exists=lambda _:True
    contexts={u:p.context(c,u) for u in (p.APP,p.UPDATER)}
    for unit in contexts:
        c.quiet(unit,c.command,context=contexts[unit]);contexts[unit]['prior']=True
    for unit in ((p.APP,p.UPDATER) if absent is None else absent):
        p.remove_owned(p.SYSTEM/unit);contexts[unit]['definition']=None
    p.run('daemon-reload')
    return p,c,contexts


@pytest.mark.parametrize('which',['both','app','updater'])
def test_bound_masked_retained_dropins_and_mixed_originals(guest,which):
    p=guest.p
    absent=(p.APP,p.UPDATER) if which=='both' else (p.APP,) if which=='app' else (p.UPDATER,)
    p,c,contexts=masked_checkpoint(guest,absent)
    for unit in contexts:
        data=c.properties(unit,c.command)
        if unit in absent:
            assert data['LoadState']=='masked' and data['NeedDaemonReload']=='yes'
            assert data['DropInPaths'] and data['FragmentPath']==str(p.RUNTIME/unit)
        c.check_inhibited(unit,c.command,context=contexts[unit])
        assert c.quiet(unit,c.command,context=contexts[unit])=='VERIFIED_REMOVED_CGROUP'


def test_original_helper_negative_control_rejects_observed_mask(guest):
    import ast
    p,c,contexts=masked_checkpoint(guest)
    original=subprocess.check_output(['git','show','525ec113dd1edc86f10fd985e0e7a9a6d211244b:deployment/phase19/network_containment.py'])
    node=next(n for n in ast.parse(original).body if isinstance(n,ast.FunctionDef) and n.name=='effective_inhibition')
    namespace=dict(c.__dict__);exec(compile(ast.Module(body=[node],type_ignores=[]),'frozen_helper','exec'),namespace)
    for unit in contexts:
        data=c.properties(unit,c.command)
        with pytest.raises(c.ContainmentError,match='CONFIGURATION_NOT_LOADED'):
            namespace['effective_inhibition'](unit,data,contexts[unit])
        c.check_inhibited(unit,c.command,context=contexts[unit])


@pytest.mark.parametrize('unit_index',[0,1])
@pytest.mark.parametrize('fault',['unbound','no-prior','boot','id','present','symlink','mask-target','mask-custody',
    'dropin','runtime-bytes','gate','pid','control-pid','job','populated','fragment','reload-value'])
def test_masked_restoration_refuses_faults(guest,monkeypatch,unit_index,fault):
    p,c,contexts=masked_checkpoint(guest);unit=(p.APP,p.UPDATER)[unit_index];context=contexts[unit]
    if fault=='unbound':context=None
    elif fault=='no-prior':context['prior']=False
    elif fault in {'boot','id'}:context[fault]='f'*32
    elif fault=='present':(p.SYSTEM/unit).write_text('foreign')
    elif fault=='symlink':(p.SYSTEM/unit).symlink_to('/dev/null')
    elif fault=='mask-target':
        (p.RUNTIME/unit).unlink();(p.RUNTIME/unit).symlink_to('/tmp/foreign')
    elif fault=='mask-custody':monkeypatch.setattr(c,'root_owned',lambda _:False)
    elif fault=='dropin':guest.overrides[unit]={'DropInPaths':guest.props(unit)['DropInPaths']+' /etc/foreign.conf'}
    elif fault=='runtime-bytes':(p.RUNTIME/(unit+'.d')/c.INHIBIT_NAME).write_text('[Service]\nRestart=always\n')
    elif fault=='gate':(c.APP_GATE if unit==p.APP else c.UPDATER_GATE).write_text('changed')
    elif fault=='pid':guest.overrides[unit]={'MainPID':'1'}
    elif fault=='control-pid':guest.overrides[unit]={'ControlPID':'1'}
    elif fault=='job':guest.jobs[unit]='12'
    elif fault=='populated':guest.group(unit,1)
    elif fault=='fragment':guest.overrides[unit]={'FragmentPath':'/etc/foreign.service'}
    else:guest.overrides[unit]={'NeedDaemonReload':'unknown'}
    with pytest.raises((c.ContainmentError,OSError)):
        c.quiet(unit,c.command,context=context)
    if fault=='unbound':
        # masked + yes + unsafe status still rejects missing authority first.
        guest.overrides[unit]={'SuccessExitStatus':'42'}
        with pytest.raises(c.ContainmentError,match='UNBOUND_MASKED_UNIT'):
            c.check_inhibited(unit,c.command)


@pytest.mark.parametrize('unit_index',[0,1])
def test_loaded_reload_yes_remains_configuration_error(guest,unit_index):
    through(guest,'stopped');p=guest.p;c=p.helper();c.guard_exists=lambda _:True
    unit=(p.APP,p.UPDATER)[unit_index];guest.overrides[unit]={'NeedDaemonReload':'yes','SuccessExitStatus':'42'}
    with pytest.raises(c.ContainmentError,match='CONFIGURATION_NOT_LOADED'):
        c.check_inhibited(unit,c.command,context=p.context(c,unit))


@pytest.mark.parametrize('method',['quiet','check_inhibited'])
@pytest.mark.parametrize('fault',['mask','manager','collection'])
def test_masked_identity_changes_during_repeated_proof(guest,method,fault):
    p,c,contexts=masked_checkpoint(guest);original=c.command;calls=0
    def run(args,**kwargs):
        nonlocal calls
        calls+=1
        if calls==2:
            if fault=='mask':
                (p.RUNTIME/p.APP).rename(p.WORK/'retained-old-mask');(p.RUNTIME/p.APP).symlink_to('/dev/null')
            elif fault=='manager':guest.overrides[p.APP]={'InvocationID':'b'*32}
            else:guest.collect(p.APP)
        return original(args,**kwargs)
    with pytest.raises(c.ContainmentError):getattr(c,method)(p.APP,run,context=contexts[p.APP])


@pytest.mark.parametrize('size',[65536,65537])
def test_recovery_control_file_boundary_precedes_lifecycle(guest,size):
    through(guest,'start');p=guest.p;(p.WORK/'bounded-control').write_bytes(b'x'*size)
    before=len(guest.calls)
    if size==65536:assert recover(guest)['complete']
    else:
        with pytest.raises(AssertionError,match='oversized evidence'):recover(guest)
        assert not any(c[0] in {'daemon-reload','stop'} for c in guest.calls[before:])
        assert not (p.WORK/'recovery-evidence.tar').exists()


def test_recovery_preserves_full_observed_transcript_separately(guest):
    import hashlib
    import tarfile
    through(guest,'inhibit');p=guest.p;raw=b't'*120335;(p.WORK/'terminal.log').write_bytes(raw)
    assert recover(guest)['complete']
    receipt=p.control_json('transcript-receipt.json')
    assert receipt['size']==120335 and receipt['sha256']==hashlib.sha256(raw).hexdigest()
    assert Path(receipt['copy']).read_bytes()==raw
    with tarfile.open(p.WORK/'recovery-evidence.tar') as bundle:
        assert 'work/terminal.log' not in bundle.getnames()
        assert json.load(bundle.extractfile('work/transcript-receipt.json'))==receipt


@pytest.mark.parametrize('fault',['too-large','disk','write','changed-custody'])
def test_failed_transcript_preservation_prevents_lifecycle(guest,monkeypatch,fault):
    through(guest,'start');p=guest.p
    if fault=='too-large':(p.WORK/'terminal.log').write_bytes(b'x'*(p.TRANSCRIPT_LIMIT+1))
    elif fault=='disk':monkeypatch.setattr(p,'persistent_disk',lambda _:(_ for _ in ()).throw(OSError('disk')))
    elif fault=='write':
        original=Path.open
        def opening(target,*a,**k):
            if target.name=='terminal.log' and target.parent!=p.WORK:raise OSError('disk full')
            return original(target,*a,**k)
        monkeypatch.setattr(Path,'open',opening)
    else:
        p.preserve_transcript();(p.WORK/'terminal.log').write_text('continued recording')
    before=len(guest.calls)
    with pytest.raises((OSError,AssertionError)):recover(guest)
    assert not any(c[0] in {'stop','daemon-reload'} for c in guest.calls[before:])


@pytest.mark.parametrize('fault',['control','transcript','post'])
def test_changed_evidence_after_lifecycle_never_reaches_removal(guest,fault):
    through(guest,'start');p=guest.p;original=p.run
    victim=p.WORK/('terminal.log' if fault=='transcript' else 'post.jsonl' if fault=='post' else 'control-record');victim.write_text('before')
    def run(*args):
        result=original(*args)
        if args[0]=='stop':victim.write_text('after')
        return result
    p.run=run
    with pytest.raises(AssertionError,match='changed'):recover(guest)
    assert all((p.SYSTEM/u).exists() for u in p.UNITS)
    assert not (p.WORK/'recovery-plan.json').exists()


@pytest.mark.parametrize('fault',['write','addfile','archive-fsync','publish','journal','journal-fsync'])
def test_archive_publication_failures_never_remove_or_adopt(guest,monkeypatch,fault):
    through(guest,'start');p=guest.p;original_link=guest.os.link;original_fsync=guest.os.fsync
    if fault=='write':
        original=Path.open
        def opening(target,*a,**k):
            if target.name=='.recovery-evidence-staging.tar':raise OSError('archive write')
            return original(target,*a,**k)
        monkeypatch.setattr(Path,'open',opening)
    elif fault=='addfile':
        import tarfile
        def addfile(*args,**kwargs):raise OSError('archive member write')
        monkeypatch.setattr(tarfile.TarFile,'addfile',addfile)
    else:
        def link(source,target,**kwargs):
            if (fault=='publish' and Path(target).name=='recovery-evidence.tar') or (fault=='journal' and Path(target).name=='recovery-plan.json'):
                raise OSError('publication')
            return original_link(source,target,**kwargs)
        monkeypatch.setattr(guest.os,'link',link)
        if fault in {'journal-fsync','archive-fsync'}:
            def fsync(fd):
                expected='.recovery-plan-pending' if fault=='journal-fsync' else '.recovery-evidence-staging.tar'
                if Path('/proc/self/fd/'+str(fd)).readlink().name==expected:raise OSError('evidence fsync')
                return original_fsync(fd)
            monkeypatch.setattr(guest.os,'fsync',fsync)
    with pytest.raises(OSError):recover(guest)
    assert all((p.SYSTEM/u).exists() for u in p.UNITS)
    if fault!='write':
        before=len(guest.calls)
        with pytest.raises(AssertionError):recover(guest)
        assert not any(c[0] in {'stop','daemon-reload'} for c in guest.calls[before:])


def test_read_evidence_rejects_change_during_read(guest,monkeypatch):
    p=guest.p;target=p.WORK/'terminal.log';target.write_text('before');original=guest.os.read
    def read(fd,count):
        raw=original(fd,count);target.write_text('after');return raw
    monkeypatch.setattr(guest.os,'read',read)
    with pytest.raises(AssertionError,match='changing evidence'):p.read_evidence(target)


def load_trial():
    filename=ROOT/'tests/phase19_shutdown_trial.py'
    spec=importlib.util.spec_from_file_location('trial_under_test',filename)
    trial=importlib.util.module_from_spec(spec);spec.loader.exec_module(trial)
    return trial


@pytest.mark.parametrize('failure',[None,'dependency','absent'])
def test_trial_wrapper_real_dispatch_order_failure_stop_and_export(guest,failure):
    trial=load_trial();p=guest.p;(p.WORK/'terminal.log').unlink();calls=[];exports=[]
    def execute(args,emit,ceiling):
        calls.append(tuple(args));emit(b'bounded fixture output\n')
        assert args[:2]==['/usr/bin/timeout','--kill-after=2s'] and args[2]==str(ceiling)+'s'
        if '/usr/bin/sleep' in args:guest.advance(125);return 0
        if '/usr/bin/systemctl' in args:return 0
        stage=args[-1]
        if stage==failure:return 7
        guest.invoke(stage,outer=True);return 0
    def export():
        out,manifest=p.preserve(p.WORK,p.EVIDENCE);exports.append((out,manifest));return 0
    status=trial.run_trial(p,execute,export)
    assert status==(0 if failure is None else 1)
    rows=[json.loads(line) for line in (p.WORK/'stages.jsonl').read_text().splitlines()]
    expected=list(trial.STAGES);expected.insert(4,('pause125',130))
    if failure:expected=expected[:next(i for i,s in enumerate(expected) if s[0]==failure)+1]
    assert [r['stage'] for r in rows]==[s[0] for s in expected]
    assert all({'utc','elapsed_seconds','exit_status'}<=set(r) for r in rows)
    assert rows[-1]['exit_status']==(0 if failure is None else 7)
    assert ('cleanup' in guest.outer)==(failure is None)
    assert (p.WORK/'complete').exists()==(failure is None)
    assert len(exports)==1 and exports[0][1]['files']['terminal.log']['status']=='COPIED'
    assert tuple(s for s,_ in trial.STAGES)==OUTER


@pytest.mark.parametrize('fault',['output','export'])
def test_trial_output_or_export_failure_cannot_claim_acceptance(guest,capsys,fault):
    trial=load_trial();p=guest.p;(p.WORK/'terminal.log').unlink();exports=[]
    def execute(args,emit,ceiling):
        if fault=='output':
            for _ in range(260):emit(b'x'*4096)
        return 0
    def export():exports.append(1);return 1 if fault=='export' else 0
    assert trial.run_trial(p,execute,export)==1
    assert exports==[1] and (p.WORK/'terminal.log').stat().st_size<=p.TRANSCRIPT_LIMIT
    assert 'LOCAL_STAGES_COMPLETE' not in capsys.readouterr().out
    if fault=='output':
        rows=(p.WORK/'stages.jsonl').read_text().splitlines();assert len(rows)==1
        assert 'capture incomplete' in json.loads(rows[0])['stop']


def test_trial_refuses_existing_failed_transaction(guest):
    through(guest,'start');before=len(guest.calls)
    with pytest.raises(AssertionError,match='fresh transaction'):load_trial().run_trial(guest.p)
    assert len(guest.calls)==before


@pytest.mark.parametrize('size',[120335,1024*1024+1])
def test_export_transcript_bound_and_orphan_classification(guest,size):
    through(guest,'start');p=guest.p
    (p.WORK/'terminal.log').write_bytes(b't'*size)
    (p.WORK/'recovery-evidence.tar').write_bytes(b'partial historical archive')
    _,manifest=p.preserve(p.WORK,p.EVIDENCE)
    assert manifest['recovery_identity_check']=='ARCHIVE_WITHOUT_JOURNAL'
    record=manifest['files']['terminal.log']
    assert record['status']==('COPIED' if size==120335 else 'NOT_COPIED')
    if size==120335:assert record['size']==size and 'sha256' in record


def test_trial_capture_local_child_exit_and_output():
    chunks=[]
    assert load_trial().capture([sys.executable,'-c','print("bounded local child");raise SystemExit(7)'],chunks.append,2)==7
    assert b''.join(chunks)==b'bounded local child\n'


def test_inhibition_acknowledgement_cannot_replace_kernel_shutdown_proof(guest):
    p,c,contexts=masked_checkpoint(guest);guest.group(p.APP,1)
    c.check_inhibited(p.APP,c.command,context=contexts[p.APP])
    with pytest.raises(c.ContainmentError,match='RESIDUAL_OR_UNKNOWN_CGROUP_TASKS'):
        c.quiet(p.APP,c.command,context=contexts[p.APP])


@pytest.mark.parametrize('fault',['count','symlink','permissions'])
def test_control_evidence_preflight_refuses_untrusted_inputs(guest,fault):
    through(guest,'start');p=guest.p
    if fault=='count':
        for index in range(49):(p.WORK/('extra-'+str(index))).touch()
    elif fault=='symlink':(p.WORK/'foreign-link').symlink_to(p.WORK/'terminal.log')
    else:
        f=p.WORK/'untrusted-control';f.touch();f.chmod(0o666)
    before=len(guest.calls)
    with pytest.raises((AssertionError,OSError)):recover(guest)
    assert not any(c[0] in {'daemon-reload','stop'} for c in guest.calls[before:])
    assert not (p.WORK/'recovery-plan.json').exists()


def test_prospective_source_bindings_match_public_artifacts():
    import hashlib
    trial=load_trial();helper=hashlib.sha256(HELPER.read_bytes()).hexdigest();probe=hashlib.sha256(PROBE.read_bytes()).hexdigest()
    driver=load_recovery_trial()
    document=(ROOT/'docs/operations/phase_19_network_policy.md').read_text()
    # Current wrappers pin the accepted successor sources, not historical defaults.
    assert trial.PROBE_SHA==probe=='930aa258dae46a736f0815b873d0ad5de31d2b92d7f442e7dc9d737dbca06cca'
    assert trial.HELPER_SHA==helper=='88733f155c7650b564478c1e567f2d7cd7dc84bde1e45fc757550dbdb5e10096'
    assert hashlib.sha256((ROOT/'tests/phase19_shutdown_trial.py').read_bytes()).hexdigest()==driver.NORMAL_SHA=='21f39a326bcefc6af268510de976b60b5287cae9cf6b90ead80d38e91b7a2765'
    # Frozen documentation and the embedded recovery body keep their identities.
    body=driver.recovery_body(document.encode())
    assert hashlib.sha256(body).hexdigest()==driver.RECOVERY_SHA=='4ae9d4f10b43d67e5a24f34b2444cfd07eaa456c138912526d05a83f26ddf92d'
    assert "probe_sha='"+probe+"'" in body.decode()
    assert "helper_sha='f5c1aa389349ba29ce0b9a060e4123db5a52c9a1d4ce6cedef521399f23ccb04'" in body.decode()
    assert '| network_containment.py | f5c1aa389349ba29ce0b9a060e4123db5a52c9a1d4ce6cedef521399f23ccb04 |' in document
    assert '| trial.py | e1211bd82c64d3447ae99a2fe931df4baa6d496629a23a220b68fa475041226e |' in document
    assert "hashlib.sha256(raw).hexdigest()=='"+probe+"'" in document


def export_module(guest):
    text=(ROOT/'docs/operations/phase_19_network_policy.md').read_text()
    block=text.split('<!-- B03_PERSISTENT_EVIDENCE_BEGIN -->',1)[1].split('<!-- B03_PERSISTENT_EVIDENCE_END -->',1)[0]
    shell=block.split('```sh\n',1)[1].rsplit('```',1)[0].splitlines()
    assert shell[0]=="timeout 30s python3 -I - <<'PY'" and shell[-1]=='PY'
    namespace={'__name__':'documented_evidence'}
    exec(compile('\n'.join(shell[1:-1]),'documented_evidence','exec'),namespace)
    namespace['os']=guest.os
    module=namespace['load_evidence'](guest.p.WORK)
    module.os=guest.os;module.persistent_disk=guest.p.persistent_disk
    return module


def test_documented_export_loader_refuses_changed_probe(guest):
    (guest.p.WORK/'probe.py').write_bytes(PROBE.read_bytes()+b'\n#changed\n')
    with pytest.raises(AssertionError):export_module(guest)


@pytest.mark.parametrize('fault',[None,'missing-core','unreadable-control','missing-complete'])
def test_trial_export_requires_control_custody_before_success(guest,monkeypatch,fault):
    through(guest,'start');p=guest.p;trial=load_trial();trial.os=guest.os
    (p.WORK/'trial.py').write_bytes((ROOT/'tests/phase19_shutdown_trial.py').read_bytes())
    stage='cleanup' if fault=='missing-complete' else 'start'
    (p.WORK/'stages.jsonl').write_text(json.dumps(dict(stage=stage,exit_status=0))+'\n')
    if fault=='missing-core':(p.WORK/'containment/state.json').unlink()
    if fault=='unreadable-control':(p.WORK/'post.jsonl').write_bytes(b'x'*65537)
    monkeypatch.setattr(trial,'load_probe',lambda:p);monkeypatch.setattr(sys,'argv',['trial','export'])
    before=len(guest.calls)
    if fault is None:assert trial.main()==0
    else:
        with pytest.raises(AssertionError):trial.main()
    assert len(guest.calls)==before



def recovery_checkpoint(guest):
    with pytest.raises(Exception,match='authorized validation interruption') as caught:
        recover(guest,interrupt_after=1)
    assert type(caught.value).__name__=='RecoveryCheckpoint'
    plan=guest.p.control_json('recovery-plan.json')
    assert plan['removed']==[str(guest.p.helper().APP_GATE)] and plan['intent'] is None and not plan['complete']
    return plan


def test_first_journaled_dropin_removal_accepts_observed_empty_paths(guest,monkeypatch):
    through(guest,'start');p=guest.p;guest.recovery_cache='dropins';victim=p.helper().APP_GATE
    before=p.manager_record(p.APP);observed=[];unlink=Path.unlink
    def remove(path,*a,**k):
        result=unlink(path,*a,**k)
        if path==victim:observed.append(p.manager_record(p.APP))
        return result
    monkeypatch.setattr(Path,'unlink',remove)
    plan=recover(guest)
    assert observed and before['DropInPaths']==str(victim) and observed[0]['DropInPaths']==''
    # The reviewed former equality predicate rejects exactly this supplied change.
    fields=('Id','Names','LoadState','FragmentPath','DropInPaths','Transient','Description')
    assert not all(before[key]==observed[0][key] for key in fields)
    assert plan['complete']


def test_recovery_collection_and_new_process_resume_do_not_need_cached_objects(guest):
    through(guest,'inhibit');p=guest.p;guest.recovery_cache='collect'
    before=len([call for call in guest.calls if call[0]=='stop'])
    plan=recovery_checkpoint(guest)
    assert guest.collections
    for unit in p.UNITS:guest.collect(unit)
    assert recover(guest)['complete']
    assert len([call for call in guest.calls if call[0]=='stop'])==before+1
    assert all(not (p.SYSTEM/u).exists() and not (p.RUNTIME/u).exists() for u in p.UNITS)
    assert not (p.WORK/'complete').exists()
    assert plan['snapshots'][p.APP]['InvocationID']==''


@pytest.mark.parametrize('fault',['fragment','description','transient','dropins','names','not-found',
    'active','main-pid','control-pid','job','populated','invocation','deleted-definition','recreated-dropin','foreign-directory','alternate-root'])
def test_recovery_progress_never_authorizes_foreign_or_active_identity(guest,fault):
    through(guest,'inhibit');p=guest.p;guest.recovery_cache='retain';plan=recovery_checkpoint(guest)
    victim=p.helper().APP_GATE;overrides={};foreign=None
    if fault=='fragment':overrides={'FragmentPath':'/usr/lib/systemd/system/foreign.service'}
    elif fault=='description':overrides={'Description':'foreign transaction'}
    elif fault=='transient':overrides={'Transient':'yes'}
    elif fault=='dropins':overrides={'DropInPaths':'/etc/foreign.conf'}
    elif fault=='names':overrides={'Names':p.APP+' alias.service'}
    elif fault=='not-found':overrides={'LoadState':'not-found','FragmentPath':'','Description':p.APP,'DropInPaths':''}
    elif fault=='active':overrides={'ActiveState':'active','SubState':'running'}
    elif fault=='main-pid':overrides={'MainPID':'2'}
    elif fault=='control-pid':overrides={'ControlPID':'3'}
    elif fault=='job':guest.jobs[p.APP]='77'
    elif fault=='populated':guest.group(p.APP,1)
    elif fault=='invocation':overrides={'InvocationID':'b'*32}
    elif fault=='deleted-definition':(p.SYSTEM/p.UPDATER).unlink()
    elif fault=='recreated-dropin':
        victim.write_text(plan['ledger'][str(victim)]['raw']);foreign=victim
    elif fault=='foreign-directory':
        foreign=victim.parent/'foreign.conf';foreign.write_text('leave intact')
    else:
        root=guest.tmp/'vendor';root.mkdir();guest.extra_roots.append(root)
        foreign=root/p.APP;foreign.write_text('leave intact')
    guest.overrides[p.APP]=overrides
    before=len(guest.calls)
    with pytest.raises((AssertionError,ValueError,OSError)):recover(guest)
    assert not any(call[0]=='stop' for call in guest.calls[before:])
    assert p.control_json('recovery-plan.json')['removed']==plan['removed']
    if foreign is not None:assert foreign.exists()


def test_incomplete_legacy_snapshot_is_not_automatically_upgraded(guest):
    through(guest,'start');p=guest.p;recovery_checkpoint(guest)
    plan=p.control_json('recovery-plan.json')
    del plan['snapshots'][p.APP]['InvocationID'];p.save_json('recovery-plan.json',plan)
    before=len(guest.calls)
    with pytest.raises(AssertionError,match='legacy recovery snapshot'):recover(guest)
    assert not any(call[0]=='stop' for call in guest.calls[before:])


def load_recovery_trial():
    filename=ROOT/'tests/phase19_shutdown_recovery_trial.py'
    spec=importlib.util.spec_from_file_location('recovery_trial_under_test',filename)
    driver=importlib.util.module_from_spec(spec);spec.loader.exec_module(driver)
    return driver


@pytest.mark.parametrize('scenario',['startup','inhibited','restored','interrupted'])
def test_recovery_trial_driver_runs_only_authorized_scenario_and_preserves_custody(guest,scenario):
    import hashlib
    import tarfile
    p=guest.p;driver=load_recovery_trial();normal=load_trial();(p.WORK/'terminal.log').unlink()
    (p.WORK/'trial.py').write_bytes((ROOT/'tests/phase19_shutdown_trial.py').read_bytes())
    foreign=p.SYSTEM/'unrelated.service';foreign.write_text('leave intact');actions=[]
    def execute(args,emit,ceiling):
        emit(b'bounded synthetic output\n');assert args[0]=='/usr/bin/timeout' and args[2]==str(ceiling)+'s'
        if 'recovery-worker' in args:
            action=args[-1];actions.append(action)
            assert ceiling==60
            try:assert recover(guest,interrupt_after=1 if action=='checkpoint' else None)['complete']
            except Exception as exc:
                if type(exc).__name__=='RecoveryCheckpoint':return 75
                raise
        else:guest.invoke(args[-1],outer=True)
        return 0
    sources={'recovery-trial.py':(ROOT/'tests/phase19_shutdown_recovery_trial.py').read_bytes(),
             'recovery-body.py':recovery_body().encode()}
    status,result=driver.run_scenario(p,normal,scenario,execute,['recovery-worker'],sources,verify_absence=final_recovery_absence)
    assert status==0 and result['complete'] and foreign.read_text()=='leave intact'
    assert actions==(['checkpoint','worker'] if scenario=='interrupted' else ['worker'])
    end=driver.CHECKPOINTS[scenario];expected=OUTER[:OUTER.index(end)+1]
    assert tuple(guest.outer)==expected and 'cleanup' not in guest.outer and 'absent' not in guest.outer
    assert p.control_json('recovery-plan.json')['complete'] and not (p.WORK/'complete').exists()
    archive=Path(result['archive']);assert hashlib.sha256(archive.read_bytes()).hexdigest()==result['archive_sha256']
    with tarfile.open(archive) as bundle:
        report=json.load(bundle.extractfile('result.json'))
        assert report['complete'] and report['scenario']==scenario
        assert bundle.extractfile('recovery.log').read()


@pytest.mark.parametrize('failure',['dependency','worker','checkpoint'])
def test_recovery_trial_driver_never_broadens_failure_authority(guest,failure):
    p=guest.p;driver=load_recovery_trial();normal=load_trial();(p.WORK/'terminal.log').unlink()
    (p.WORK/'trial.py').write_bytes((ROOT/'tests/phase19_shutdown_trial.py').read_bytes());actions=[]
    def execute(args,emit,ceiling):
        emit(b'bounded failure output\n');action=args[-1];actions.append(action)
        if action==failure:return 124
        if action in {'worker','checkpoint'}:raise AssertionError('unexpected recovery after failed stage')
        guest.invoke(action,outer=True);return 0
    scenario='interrupted' if failure=='checkpoint' else 'startup'
    status,result=driver.run_scenario(p,normal,scenario,execute,['recovery-worker'],{},verify_absence=final_recovery_absence)
    assert status==1 and not result['complete'] and Path(result['archive']).is_file()
    assert 'cleanup' not in guest.outer and not (p.WORK/'complete').exists()
    if failure=='dependency':assert not any(a in {'worker','checkpoint'} for a in actions)
    if failure=='checkpoint':assert 'worker' not in actions


def test_recovery_validation_pins_preserve_the_accepted_sources():
    import hashlib
    driver=load_recovery_trial()
    assert hashlib.sha256(HELPER.read_bytes()).hexdigest()=='88733f155c7650b564478c1e567f2d7cd7dc84bde1e45fc757550dbdb5e10096'
    assert hashlib.sha256(PROBE.read_bytes()).hexdigest()=='930aa258dae46a736f0815b873d0ad5de31d2b92d7f442e7dc9d737dbca06cca'
    assert hashlib.sha256((ROOT/'tests/phase19_shutdown_trial.py').read_bytes()).hexdigest()==driver.NORMAL_SHA=='21f39a326bcefc6af268510de976b60b5287cae9cf6b90ead80d38e91b7a2765'
    document=(ROOT/'docs/operations/phase_19_network_policy.md').read_bytes()
    assert driver.recovery_body(document)==recovery_body().encode()
    with pytest.raises(AssertionError,match='unreviewed recovery procedure'):
        driver.recovery_body(document.replace(b'def recover(',b'def changed_recover(',1))


def test_recovery_driver_refuses_existing_failed_transaction(guest):
    through(guest,'start');before=len(guest.calls)
    with pytest.raises(AssertionError,match='fresh checkpoint transaction'):
        load_recovery_trial().run_scenario(guest.p,load_trial(),'startup',lambda *a:0,[],{},verify_absence=final_recovery_absence)
    assert len(guest.calls)==before


def slice_recovery_checkpoint(guest,monkeypatch,*,after_unlink=False):
    """Leave an authenticated slice deletion at intent or completed journal state."""
    through(guest,'start');p=guest.p;victim=p.SYSTEM/p.SLICE
    with monkeypatch.context() as patch:
        if after_unlink:
            unlink=Path.unlink
            def interrupted(path,*args,**kwargs):
                result=unlink(path,*args,**kwargs)
                if path==victim:raise OSError('slice removal checkpoint')
                return result
            patch.setattr(Path,'unlink',interrupted)
        else:
            show=p.systemctl_raw
            def interrupted(*args):
                if args[0]=='show' and args[1]==p.SLICE and (p.WORK/'recovery-plan.json').exists():
                    plan=p.control_json('recovery-plan.json')
                    if str(victim) in plan['removed']:raise OSError('slice removal checkpoint')
                return show(*args)
            patch.setattr(p,'systemctl_raw',interrupted)
        with pytest.raises(OSError,match='slice removal checkpoint'):recover(guest)
    plan=p.control_json('recovery-plan.json')
    assert not victim.exists() and not plan['complete']
    assert (plan['intent']==str(victim)) if after_unlink else (str(victim) in plan['removed'])
    return plan


def test_implicit_slice_matches_real_properties_after_owned_removal(guest,monkeypatch):
    p=guest.p;through(guest,'start');records=[];show=p.systemctl_raw
    def observe(*args):
        raw=show(*args)
        if args[0]=='show' and args[1]==p.SLICE and not (p.SYSTEM/p.SLICE).exists():
            plan=p.control_json('recovery-plan.json')
            assert str(p.SYSTEM/p.SLICE) in plan['removed']
            records.append(guest.props(p.SLICE))
        return raw
    monkeypatch.setattr(p,'systemctl_raw',observe)
    plan=recover(guest)
    assert plan['complete'] and records
    expected=dict(Description='Slice /system/b03proofempty',LoadState='loaded',ActiveState='inactive',
                  SubState='dead',FragmentPath='',DropInPaths='',Job='',InvocationID='')
    assert all({k:d[k] for k in expected}==expected for d in records)
    # The previous service-only absence tuple rejects this legitimate response.
    assert (records[0]['LoadState'],records[0]['FragmentPath'],records[0]['Description'])!=('not-found','',p.SLICE)
    assert plan['removed'].index(str(p.SYSTEM/p.CHILD))<plan['removed'].index(str(p.SYSTEM/p.SLICE))
    assert not (p.SYSTEM/p.CHILD).exists()  # Named observation alone still constructs the slice.
    assert p.SLICE in p.systemctl_raw('list-units')
    for unit in p.UNITS:
        if unit!=p.SLICE:
            d=guest.props(unit)
            assert (d['LoadState'],d['FragmentPath'],d['Description'])==('not-found','',unit)
    final_recovery_absence(p)


@pytest.mark.parametrize('after_unlink',[False,True])
def test_implicit_slice_journaled_removal_resumes_without_stop(guest,monkeypatch,after_unlink):
    plan=slice_recovery_checkpoint(guest,monkeypatch,after_unlink=after_unlink)
    before=len(guest.calls)
    assert recover(guest)['complete']
    assert not any(c[0]=='stop' for c in guest.calls[before:])
    assert not plan['complete']


def test_implicit_slice_is_rejected_before_owned_definition_removal(guest):
    through(guest,'start');p=guest.p;plan=recovery_checkpoint(guest)
    guest.overrides[p.SLICE]=dict(LoadState='loaded',FragmentPath='',DropInPaths='',
                                Description='Slice /system/b03proofempty',InvocationID='')
    with pytest.raises(AssertionError,match='remaining definition not loaded') as caught:recover(guest)
    assert p.SLICE in str(caught.value) and '"FragmentPath": ""' in str(caught.value)
    assert p.control_json('recovery-plan.json')['removed']==plan['removed']
    assert (p.SYSTEM/p.SLICE).exists()


@pytest.mark.parametrize('fault',['description','fragment','dropins','names','transient','active','job',
                                  'invocation','populated','recreated','foreign-root'])
def test_implicit_slice_transition_refuses_unverified_states(guest,monkeypatch,fault):
    plan=slice_recovery_checkpoint(guest,monkeypatch);p=guest.p;foreign=None
    changes={'description':{'Description':'Slice /foreign'},'fragment':{'FragmentPath':'/usr/lib/foreign.slice'},
             'dropins':{'DropInPaths':'/etc/foreign.conf'},'names':{'Names':p.SLICE+' alias.slice'},
             'transient':{'Transient':'yes'},'active':{'ActiveState':'active','SubState':'active'},
             'invocation':{'InvocationID':'b'*32}}
    guest.overrides[p.SLICE]=changes.get(fault,{})
    if fault=='job':guest.jobs[p.SLICE]='77'
    elif fault=='populated':guest.group(p.SLICE,1)
    elif fault=='recreated':
        foreign=p.SYSTEM/p.SLICE;foreign.write_text(plan['ledger'][str(foreign)]['raw'])
    elif fault=='foreign-root':
        root=guest.tmp/'vendor';root.mkdir();guest.extra_roots.append(root)
        foreign=root/p.SLICE;foreign.write_text('leave intact')
    before=len(guest.calls)
    with pytest.raises((AssertionError,ValueError)) as caught:recover(guest)
    if fault not in {'recreated','foreign-root'}:
        assert p.SLICE in str(caught.value) and 'properties=' in str(caught.value)
    assert not any(c[0]=='stop' for c in guest.calls[before:])
    assert not p.control_json('recovery-plan.json')['complete']
    if foreign is not None:assert foreign.exists()


@pytest.mark.parametrize('fault',['slice-description','service-loaded','service-pid','queued','slice-populated',
                                  'unit-file','alias','global-dropin','inventory'])
def test_recovery_final_absence_keeps_fixture_and_kernel_guards(guest,fault):
    through(guest,'start');assert recover(guest)['complete'];p=guest.p;foreign=None
    if fault=='slice-description':guest.overrides[p.SLICE]={'Description':'foreign'}
    elif fault=='service-loaded':guest.overrides[p.READER]={'LoadState':'loaded'}
    elif fault=='service-pid':guest.overrides[p.UPDATER]={'MainPID':'2'}
    elif fault=='queued':guest.jobs[p.SLICE]='77'
    elif fault=='slice-populated':guest.group(p.SLICE,1)
    elif fault=='unit-file':foreign=p.SYSTEM/p.SLICE;foreign.write_text('leave intact')
    elif fault=='alias':foreign=p.SYSTEM/'foreign.slice';foreign.symlink_to(p.SLICE)
    elif fault=='global-dropin':
        directory=p.SYSTEM/'slice.d';directory.mkdir();foreign=directory/'foreign.conf';foreign.write_text('leave intact')
    else:
        original=p.systemctl_raw
        p.systemctl_raw=lambda *args: p.APP+' loaded inactive dead foreign\n' if args[0]=='list-units' else original(*args)
    with pytest.raises((AssertionError,ValueError)):final_recovery_absence(p)
    if foreign is not None:assert foreign.exists() or foreign.is_symlink()
