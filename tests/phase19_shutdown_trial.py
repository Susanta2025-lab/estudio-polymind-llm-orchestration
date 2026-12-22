"""Bounded local B03 trial only; requires separate operator execution authority."""
import argparse
import hashlib
import importlib.util
import json
import os
import selectors
import signal
import stat
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

WORK = Path('/run/b03-shutdown-proof-v2')
PROBE_SHA = '930aa258dae46a736f0815b873d0ad5de31d2b92d7f442e7dc9d737dbca06cca'
HELPER_SHA = '1084bfec6e25cf0d48bd4f34cbf831114b424a6d45305e597ce2dd398ae881ab'
STAGES = (('prepare',30),('reload',30),('dependency',40),('start',30),
          ('active',30),('exec-condition',60),('inhibit',30),('stop',30),
          ('stopped',30),('restored-status',30),('kernel',60),('lifetime',60),
          ('absent',40),('cleanup',30))


def load_probe():
    info=WORK.lstat()
    assert stat.S_ISDIR(info.st_mode) and info.st_uid==info.st_gid==0 and stat.S_IMODE(info.st_mode)==0o700
    for parent in WORK.parents:
        info=parent.lstat()
        assert stat.S_ISDIR(info.st_mode) and info.st_uid==info.st_gid==0 and not info.st_mode & 0o022
    sources={}
    for name,expected in (('probe.py',PROBE_SHA),('network_containment.py',HELPER_SHA)):
        fd=os.open(WORK/name,os.O_RDONLY|os.O_NOFOLLOW|os.O_CLOEXEC)
        try:
            info=os.fstat(fd)
            assert stat.S_ISREG(info.st_mode) and info.st_uid==info.st_gid==0 and info.st_nlink==1 and stat.S_IMODE(info.st_mode)==0o644 and info.st_size<=65536
            raw=os.read(fd,65537)
            assert len(raw)==info.st_size and hashlib.sha256(raw).hexdigest()==expected
            sources[name]=raw
        finally:os.close(fd)
    spec=importlib.util.spec_from_file_location('reviewed_trial_probe',WORK/'probe.py')
    p=importlib.util.module_from_spec(spec)
    exec(compile(sources['probe.py'],str(WORK/'probe.py'),'exec'),p.__dict__)
    return p


def capture(args, emit, ceiling):
    """Drain bounded chunks; timeout kills clients, never claims PID1 jobs cancelled."""
    env=dict(os.environ,SYSTEMD_PAGER='cat',PAGER='cat',SYSTEMD_COLORS='0',TERM='dumb')
    process=subprocess.Popen(args,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,env=env,start_new_session=True)
    deadline=time.monotonic()+ceiling+4
    try:
        with selectors.DefaultSelector() as selector:
            selector.register(process.stdout,selectors.EVENT_READ)
            while selector.get_map():
                if time.monotonic()>=deadline:raise TimeoutError('client output deadline')
                for key,_ in selector.select(0.1):
                    raw=os.read(key.fileobj.fileno(),4096)
                    if raw:emit(raw)
                    else:selector.unregister(key.fileobj)
        return process.wait(timeout=2)
    finally:
        if process.poll() is None:
            os.killpg(process.pid,signal.SIGKILL)
        process.wait(timeout=3)
        process.stdout.close()


def run_trial(p, execute=capture, export=None):
    # Never repurpose the failed transaction or append to historical trial logs.
    assert not (p.WORK/'owner.json').exists() and not (p.WORK/'owner.json').is_symlink(), 'fresh transaction required'
    for name in ('terminal.log','stages.jsonl'):
        assert not (p.WORK/name).exists() and not (p.WORK/name).is_symlink(), 'fresh trial outputs required'
    status=1
    try:
        with (p.WORK/'terminal.log').open('xb') as log, (p.WORK/'stages.jsonl').open('x') as records:
            os.fchmod(log.fileno(),0o600);os.fchmod(records.fileno(),0o600)
            def emit(raw):
                log.write(raw);log.flush()
                # Stop the producer while retaining the chunk that crossed the
                # high-water mark. Reserve 16 KiB for the STOP and bounded summary.
                if log.tell()>p.TRANSCRIPT_LIMIT-16384:raise ValueError('output budget exceeded; capture incomplete: STOP')
            sequence=list(STAGES);sequence.insert(4,('pause125',130))
            for stage,ceiling in sequence:
                utc=datetime.now(timezone.utc).isoformat();started=time.monotonic()
                args=(['/usr/bin/sleep','125'] if stage=='pause125' else
                      ['/usr/bin/python3','-I',str(p.WORK/'probe.py'),stage])
                error=None
                try:code=execute(['/usr/bin/timeout','--kill-after=2s',str(ceiling)+'s',*args],emit,ceiling)
                except (OSError,ValueError,TimeoutError,subprocess.SubprocessError) as exc:
                    code=1;error=str(exc)
                row=dict(stage=stage,utc=utc,elapsed_seconds=round(time.monotonic()-started,3),exit_status=code)
                if error:row['stop']=error
                raw=json.dumps(row,sort_keys=True)+'\n'
                records.write(raw);records.flush();os.fsync(records.fileno())
                log.write(raw.encode());log.flush();print(raw,end='',flush=True)
                if code!=0:
                    # Read-only, fixed-field diagnostics. No recovery or cleanup follows.
                    fields='Id,Names,LoadState,ActiveState,SubState,Job,MainPID,ControlPID,TasksCurrent,Restart,CanStart,UnitFileState,FragmentPath,DropInPaths,NeedDaemonReload'
                    if not error:
                        try:execute(['/usr/bin/timeout','--kill-after=2s','10s','/usr/bin/systemctl','show','--all','--no-pager','--property='+fields,*p.UNITS],emit,10)
                        except (OSError,ValueError,TimeoutError,subprocess.SubprocessError):
                            log.write(b'diagnostics unavailable: retain primary stage failure\n')
                    break
            else:status=0
            log.flush();os.fsync(log.fileno())
    except (OSError,ValueError) as exc:
        print('LOCAL_TRIAL_RECORDING_STOP',type(exc).__name__,flush=True)
        status=1
    # Recorder is closed before persistent copying. Export has its own 30s bound.
    if export is None:
        result=subprocess.run(['/usr/bin/timeout','--kill-after=2s','30s','/usr/bin/python3','-I',str(Path(__file__).resolve()),'export'],check=False)
        exported=result.returncode
    else:exported=export()
    if exported!=0:status=1
    print('LOCAL_STAGES_COMPLETE' if status==0 else 'LOCAL_TRIAL_STOP; retain evidence; recovery requires separate authority',flush=True)
    return status


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('action',choices=('run','export'))
    args=parser.parse_args()
    assert os.geteuid()==0,'authorized guest root shell required'
    p=load_probe()
    if args.action=='export':
        _,manifest=p.preserve(p.WORK,p.EVIDENCE)
        required=('probe.py','network_containment.py','trial.py','terminal.log','stages.jsonl',
                  'owner.json','owned.json','containment/seal.json','containment/state.json')
        raw,_=p.read_evidence(p.WORK/'stages.jsonl')
        rows=[json.loads(line) for line in raw.splitlines()]
        if rows and rows[-1]['stage']=='cleanup' and rows[-1]['exit_status']==0:
            required+=('masks.json','complete')
        assert all(manifest['files'][name]['status']=='COPIED' for name in required), 'required trial evidence not copied'
        assert all(record['status']!='NOT_COPIED' for record in manifest['files'].values()), 'unreadable trial evidence: STOP'
        return 0
    return run_trial(p)


if __name__=='__main__':
    raise SystemExit(main())
