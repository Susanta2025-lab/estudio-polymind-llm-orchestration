"""Pure state/transaction and service-contract checks; never touches host rules."""
import json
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


@pytest.mark.parametrize('field,value', [('ActiveState','active'),('MainPID','1'),('ControlPID','2'),('TasksCurrent','1'),('TasksCurrent','unknown')])
def test_retirement_requires_complete_process_quiescence(field,value):
    data={'ActiveState':'inactive','MainPID':'0','ControlPID':'0','TasksCurrent':'0'}
    data[field]=value
    def run(_):return '\n'.join(k+'='+v for k,v in data.items())
    with pytest.raises(ValueError):c.quiet('fixture.service',run)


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
def test_complete_service_proof_accepts_only_explicit_zero_tasks(state):
    c.quiet('fixture.service', lambda _: f'ActiveState={state}\nMainPID=0\nControlPID=0\nTasksCurrent=0\n')


@pytest.mark.parametrize('tasks', [None, '', '[not set]', '[notset]', 'infinity', 'n/a'])
def test_unavailable_task_accounting_is_not_stop_proof(tasks):
    text = 'ActiveState=inactive\nMainPID=0\nControlPID=0\n'
    if tasks is not None:text += 'TasksCurrent=' + tasks + '\n'
    with pytest.raises(c.ContainmentError):c.quiet('fixture.service', lambda _: text)


def test_stop_query_failure_is_not_proof():
    def run(_):raise subprocess.TimeoutExpired('synthetic query', 8)
    with pytest.raises(subprocess.TimeoutExpired):c.quiet('fixture.service', run)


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
