"""Separately authorized recovery trials on fresh Clean-Baseline transactions."""
import argparse
import hashlib
import io
import json
import os
import stat
import subprocess
import tarfile
import time
import types
from datetime import datetime, timezone
from itertools import islice
from pathlib import Path

WORK=Path('/run/b03-shutdown-proof-v2')
NORMAL_SHA='21f39a326bcefc6af268510de976b60b5287cae9cf6b90ead80d38e91b7a2765'
RECOVERY_SHA='4ae9d4f10b43d67e5a24f34b2444cfd07eaa456c138912526d05a83f26ddf92d'
CHECKPOINTS={'startup':'start','inhibited':'inhibit','restored':'restored-status','interrupted':'inhibit'}


def trusted_source(filename,limit=65536):
    for parent in filename.parents:
        info=parent.lstat()
        assert stat.S_ISDIR(info.st_mode) and info.st_uid==info.st_gid==0 and not info.st_mode & 0o022
    fd=os.open(filename,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK|os.O_CLOEXEC)
    try:
        info=os.fstat(fd)
        assert stat.S_ISREG(info.st_mode) and info.st_uid==info.st_gid==0 and info.st_nlink==1 and stat.S_IMODE(info.st_mode)==0o644
        raw=os.read(fd,limit+1);leaf=filename.lstat()
        assert len(raw)==info.st_size<=limit and (leaf.st_dev,leaf.st_ino)==(info.st_dev,info.st_ino)
        return raw
    finally:os.close(fd)


def recovery_body(document):
    text=document.decode()
    assert text.count('<!-- B03_SCOPED_RECOVERY_BEGIN -->')==text.count('<!-- B03_SCOPED_RECOVERY_END -->')==1
    block=text.split('<!-- B03_SCOPED_RECOVERY_BEGIN -->',1)[1].split('<!-- B03_SCOPED_RECOVERY_END -->',1)[0]
    lines=block.split('```sh\n',1)[1].rsplit('```',1)[0].splitlines()
    assert lines[0]=="timeout 60s python3 -I - <<'PY'" and lines[-1]=='PY'
    body=('\n'.join(lines[1:-1])+'\n').encode()
    assert hashlib.sha256(body).hexdigest()==RECOVERY_SHA,'unreviewed recovery procedure'
    return body


def load_kit():
    raw=trusted_source(WORK/'trial.py')
    assert hashlib.sha256(raw).hexdigest()==NORMAL_SHA
    normal=types.ModuleType('reviewed_normal_trial');normal.__file__=str(WORK/'trial.py')
    exec(compile(raw,normal.__file__,'exec'),normal.__dict__)
    p=normal.load_probe()  # Accepted probe/helper pins and private workspace custody.
    body=recovery_body(trusted_source(Path(__file__).with_name('operations.md'),131072))
    namespace={'__name__':'reviewed_scoped_recovery'}
    exec(compile(body,'reviewed_scoped_recovery','exec'),namespace)
    return normal,p,namespace,body


def write_private(p,target,raw):
    with target.open('xb') as stream:
        os.fchmod(stream.fileno(),0o600);stream.write(raw);stream.flush();os.fsync(stream.fileno())
    p.sync_directory(target.parent)


def bundle(p,out):
    files=list(islice((f for f in out.rglob('*') if not f.is_dir()),49))
    assert len(files)<=48
    target=out.with_name(out.name+'.tar')
    total=0
    with target.open('xb') as stream:
        os.fchmod(stream.fileno(),0o600)
        with tarfile.open(fileobj=stream,mode='w') as archive:
            for item in sorted(files):
                limit=4*1024*1024 if item.suffix=='.tar' else p.TRANSCRIPT_LIMIT if item.name in {'terminal.log','recovery.log'} else 65536
                raw,_=p.read_evidence(item,limit);total+=len(raw)+1024
                assert total<=16*1024*1024
                header=tarfile.TarInfo(str(item.relative_to(out)));header.size=len(raw);header.mode=0o600
                archive.addfile(header,io.BytesIO(raw))
        stream.flush();os.fsync(stream.fileno())
    p.sync_directory(target.parent)
    raw,_=p.read_evidence(target,16*1024*1024)
    return str(target),hashlib.sha256(raw).hexdigest()


def run_scenario(p,normal,scenario,execute,worker_command,sources,*,verify_absence):
    assert scenario in CHECKPOINTS
    for name in ('owner.json','terminal.log','stages.jsonl'):
        assert not (p.WORK/name).exists() and not (p.WORK/name).is_symlink(),'fresh checkpoint transaction required'
    out=p.evidence_destination(p.EVIDENCE);rows=[];status=1
    for name,raw in sources.items():
        assert name in {'recovery-trial.py','recovery-body.py'} and len(raw)<=65536
        write_private(p,out/name,raw)

    def invoke(label,args,ceiling,stream,expected=0):
        utc=datetime.now(timezone.utc).isoformat();started=time.monotonic();error=None
        def emit(raw):
            stream.write(raw);stream.flush()
            if stream.tell()>p.TRANSCRIPT_LIMIT-16384:raise ValueError('output budget exceeded; capture incomplete: STOP')
        try:code=execute(['/usr/bin/timeout','--kill-after=2s',str(ceiling)+'s',*args],emit,ceiling)
        except (OSError,ValueError,TimeoutError,subprocess.SubprocessError) as exc:code=1;error=str(exc)
        row=dict(stage=label,utc=utc,elapsed_seconds=round(time.monotonic()-started,3),exit_status=code)
        if error:row['stop']=error
        rows.append(row);raw=(json.dumps(row,sort_keys=True)+'\n').encode()
        stream.write(raw);stream.flush();os.fsync(stream.fileno());print(raw.decode(),end='',flush=True)
        return code==expected

    try:
        with (p.WORK/'terminal.log').open('xb') as log,(p.WORK/'stages.jsonl').open('xb') as stages:
            os.fchmod(log.fileno(),0o600);os.fchmod(stages.fileno(),0o600)
            for stage,ceiling in normal.STAGES:
                ok=invoke(stage,['/usr/bin/python3','-I',str(p.WORK/'probe.py'),stage],ceiling,log)
                stages.write((json.dumps(rows[-1],sort_keys=True)+'\n').encode());stages.flush();os.fsync(stages.fileno())
                if not ok:break
                if stage==CHECKPOINTS[scenario]:status=0;break
            log.flush();os.fsync(log.fileno())
        # Both transcripts are closed/stable at their respective custody points.
        # Recovery output lives outside WORK so the control archive never reads it.
        with (out/'recovery.log').open('xb') as log:
            os.fchmod(log.fileno(),0o600)
            if status==0 and scenario=='interrupted':
                if not invoke('recovery-checkpoint',worker_command+['checkpoint'],60,log,75):status=1
                else:
                    plan=p.control_json('recovery-plan.json')
                    assert not plan['complete'] and len(plan['removed'])==1 and plan['intent'] is None
            if status==0:
                if not invoke('recovery-resume' if scenario=='interrupted' else 'recovery',worker_command+['worker'],60,log):status=1
                else:
                    assert p.control_json('recovery-plan.json')['complete'] and not (p.WORK/'complete').exists()
                    verify_absence(p)
    except (OSError,AssertionError,ValueError,subprocess.SubprocessError) as exc:
        rows.append(dict(stage='validation-stop',error=type(exc).__name__));status=1
    try:
        exported,manifest=p.preserve(p.WORK,out/'evidence')
        if status==0:
            required=('probe.py','network_containment.py','trial.py','owner.json','owned.json','terminal.log','stages.jsonl',
                      'transcript-receipt.json','recovery-evidence.tar','recovery-plan.json','containment/seal.json','containment/state.json')
            assert all(manifest['files'][name]['status']=='COPIED' for name in required)
            assert all(r['status']!='NOT_COPIED' for r in manifest['files'].values())
            assert manifest['recovery_identity_check']=='IDENTITIES_MATCH_COMPLETE'
    except (OSError,AssertionError,ValueError,subprocess.SubprocessError) as exc:
        rows.append(dict(stage='export-stop',error=type(exc).__name__));status=1
    result=dict(version='b03-recovery-validation/1',scenario=scenario,complete=status==0,steps=rows,
                recovery_sha256=RECOVERY_SHA,normal_wrapper_sha256=NORMAL_SHA)
    write_private(p,out/'result.json',(json.dumps(result,sort_keys=True,indent=2)+'\n').encode())
    result['archive'],result['archive_sha256']=bundle(p,out)
    print(('RECOVERY_SCENARIO_COMPLETE ' if status==0 else 'RECOVERY_SCENARIO_STOP ')+json.dumps(result,sort_keys=True),flush=True)
    return status,result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=(*CHECKPOINTS,'worker','checkpoint'));args=parser.parse_args()
    assert os.geteuid()==0,'separately authorized guest root shell required'
    normal,p,namespace,body=load_kit()
    if args.action in {'worker','checkpoint'}:
        try:plan=namespace['recover'](p,normal.PROBE_SHA,normal.HELPER_SHA,interrupt_after=1 if args.action=='checkpoint' else None)
        except namespace['RecoveryCheckpoint']:return 75
        assert plan['complete'];return 0
    command=['/usr/bin/python3','-I',str(Path(__file__).resolve())]
    sources={'recovery-trial.py':trusted_source(Path(__file__)),'recovery-body.py':body}
    status,_=run_scenario(p,normal,args.action,normal.capture,command,sources,verify_absence=namespace['recovery_final_absence'])
    return status


if __name__=='__main__':
    raise SystemExit(main())
