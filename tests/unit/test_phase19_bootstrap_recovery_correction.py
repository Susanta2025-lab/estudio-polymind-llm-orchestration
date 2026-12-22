"""Bounded correction tests: synthetic kernel/PID1, no daemon or network use."""
import copy
import json
import os
import sys
from contextlib import nullcontext
from pathlib import Path
from types import SimpleNamespace

import pytest

from deployment.phase19 import network_containment as c
from deployment.phase19 import network_policy as p
from deployment.phase19 import network_rollback as r
from test_phase19_network_policy import policy  # existing synthetic-only fixture

NOW = p.utc('2026-12-05T14:30:00Z')
BOOT = '00000000-0000-0000-0000-000000000002'
OLD_BOOT = '00000000-0000-0000-0000-000000000001'


def pinned(path, mode, limit):
    raw = Path(path).read_bytes()
    assert len(raw) <= limit
    return raw, ('synthetic-custody',)


@pytest.fixture
def management(policy, monkeypatch):
    policy['names']['host_udp'] = []
    monkeypatch.setattr(p.time, 'time', lambda: NOW)
    monkeypatch.setattr(p.time, 'monotonic', lambda: 10.)
    names = []
    def resolve(name, denied):
        names.append(name)
        assert denied
        return {'93.184.216.34'}, 50., []
    entries = p.snapshot(policy, {}, resolver=resolve, profiles={'host_https', 'host_udp'})
    transactions = []
    monkeypatch.setattr(p, 'command', lambda *args, **kw: '{"nftables":[]}')
    monkeypatch.setattr(p, 'nft', transactions.append)
    return SimpleNamespace(doc=policy, entries=entries, names=names, transactions=transactions)


def test_management_is_in_baseline_transaction_without_application_admission(management):
    m = management
    p.bootstrap(m.doc, m.entries)
    assert m.names == m.doc['names']['host_https']
    assert len(m.transactions) == 1
    transaction = m.transactions[0]
    assert transaction.startswith(p.rules(m.doc))
    assert 'add element inet polymind19 host_https { 93.184.216.34 timeout 30s }' in transaction
    assert 'add rule inet polymind19 host_https_live meta time < ' in transaction
    for profile in ('provider', 'api_identity', 'ui_identity', 'host_udp'):
        assert f'add element inet polymind19 {profile} ' not in transaction
        assert f'add rule inet polymind19 {profile}_live' not in transaction
    output = transaction.split(' chain output {', 1)[1].split('\n }', 1)[0]
    assert '\n  ct state established' not in output
    assert m.doc['names']['host_udp'] == []


@pytest.mark.parametrize('fault', ['dns', 'expired', 'window', 'extra-profile', 'no-host'])
def test_management_bootstrap_never_applies_incomplete_or_expired_profile(management, monkeypatch, fault):
    m = management
    if fault == 'dns':
        def unavailable(*_): raise p.PolicyError('synthetic private endpoint details')
        m.entries = p.snapshot(m.doc, {}, resolver=unavailable, profiles={'host_https', 'host_udp'})
    if fault == 'expired': m.entries.deadlines['host_https'] = NOW + 5
    if fault == 'window': monkeypatch.setattr(p.time, 'time', lambda: p.utc(m.doc['window']['until']))
    if fault == 'extra-profile': m.entries['api_identity'] = [('93.184.216.35', 30)]
    if fault == 'no-host': m.entries['host_https'] = []
    with pytest.raises(p.PolicyError): p.bootstrap(m.doc, m.entries)
    assert not m.transactions


def test_bootstrap_does_not_extend_dns_deadline_after_resolution(management, monkeypatch):
    monkeypatch.setattr(p.time, 'time', lambda: NOW + 15)
    p.bootstrap(management.doc, management.entries)
    assert 'timeout 15s' in management.transactions[0]
    assert p.time_literal(NOW + 40) in management.transactions[0]


@pytest.mark.parametrize('stage', ['source-input', 'policy-input', 'containment-reconcile', 'bootstrap-clear',
    'management-resolution', 'kernel-transaction', 'input-continuity', 'bootstrap-record',
    'watch-startup', 'watch-update', 'stop-post-withdrawal'])
def test_failure_attribution_is_stage_specific_and_confidential(stage):
    error = OSError(13, 'secret signed URL?credential=do-not-log')
    error.returncode = 1
    error.child_stage = 'kernel-correspondence'
    output = p.failure(stage, error, action='withdraw' if stage == 'stop-post-withdrawal' else 'bootstrap')
    assert f'stage={stage}' in output
    assert 'errno=13' in output and 'returncode=1' in output
    assert 'child_stage=kernel-correspondence' in output
    assert 'secret' not in output and 'URL' not in output and 'credential' not in output


def test_first_failure_has_no_automatic_restart_and_helpers_fit_capture_limit():
    unit = Path('deployment/phase19/polymind-network.service').read_text()
    assert '\nRestart=no\n' in unit and 'LogRateLimitBurst=32' in unit
    assert Path(c.__file__).stat().st_size <= 65536
    assert Path(p.__file__).stat().st_size <= 65536


@pytest.mark.parametrize('fault,stage', [('policy', 'policy-input'), ('containment', 'containment-reconcile'),
    ('clear', 'bootstrap-clear'), ('dns', 'management-resolution'), ('continuity', 'input-continuity'),
    ('kernel', 'kernel-transaction'), ('record', 'bootstrap-record')])
def test_actual_bootstrap_reports_first_failed_stage(policy, monkeypatch, fault, stage):
    monkeypatch.setattr(p.os, 'geteuid', lambda: 0)
    monkeypatch.setattr(sys, 'argv', ['policy', 'bootstrap', '/synthetic/policy.json'])
    source = (b'synthetic source', ('source-identity',))
    def refuse(): raise OSError(13, 'protected private bytes must never appear')
    def inputs(_):
        if fault == 'policy': refuse()
        return b'policy', policy, ('policy-identity',)
    monkeypatch.setattr(p, 'policy_input', inputs)
    monkeypatch.setattr(p, 'containment_phase', lambda: refuse() if fault == 'containment' else 'ready')
    monkeypatch.setattr(p, 'protected_bytes', lambda *args: refuse() if fault == 'continuity' else source)
    entries = p.Snapshot()
    entries.update(host_https=[('93.184.216.34', 30)], host_udp=[])
    monkeypatch.setattr(p, 'snapshot', lambda *args, **kw: refuse() if fault == 'dns' else entries)
    def command(args, **kw):
        if (fault == 'clear' and args[-1] == 'bootstrap-clear') or (fault == 'record' and args[-1] == 'bootstrap-record'): refuse()
        return json.dumps(dict(id='a'*32, boot=BOOT))
    monkeypatch.setattr(p, 'command', command)
    monkeypatch.setattr(p, 'bootstrap', lambda *args: refuse() if fault == 'kernel' else None)
    with pytest.raises(SystemExit) as result: p.main(program=source)
    assert f'stage={stage}' in str(result.value)
    assert 'errno=13' in str(result.value)
    assert 'private bytes' not in str(result.value)


@pytest.fixture
def recovery(tmp_path, monkeypatch):
    state = tmp_path/'containment'; state.mkdir()
    monkeypatch.setattr(c, 'DIRECTORY', state)
    candidate = tmp_path/'candidate'; candidate.mkdir()
    monkeypatch.setattr(c, '__file__', str(candidate/'network_containment.py'))
    (candidate/'network_containment.py').write_bytes(b'corrected helper')
    (candidate/'network_rollback.py').write_bytes(b'corrected callback')
    monkeypatch.setattr(c, 'pinned_input', pinned)
    monkeypatch.setattr(c, 'trusted', lambda path, mode=0o600: Path(path).read_bytes())
    monkeypatch.setattr(c, 'boot_id', lambda: BOOT)
    monkeypatch.setattr(c.time, 'time', lambda: NOW)
    monkeypatch.setattr(c, 'RECOVERY_APPROVAL', tmp_path/'recovery-approval.json')
    old_helper, old_callback = b'old helper', b'old callback'
    seal = dict(version='phase19-containment-seal/1', id='a'*32, boot_id=OLD_BOOT,
                program_sha256=c.digest(old_helper), docker_gate_sha256=c.digest(b'docker gate'),
                application_gate_sha256=c.digest(b'app gate'))
    raw_seal = json.dumps(seal).encode(); (state/'seal.json').write_bytes(raw_seal)
    for name in ('lock', 'state.json'): (state/name).write_bytes(b'fixture')
    manifest = dict(containment_id=seal['id'], containment_sha256=seal['program_sha256'],
                    docker_gate_sha256=seal['docker_gate_sha256'], application_gate_sha256=seal['application_gate_sha256'],
                    callback_sha256=c.digest(old_callback))
    raw_manifest = json.dumps(manifest).encode(); (tmp_path/'manifest.json').write_bytes(raw_manifest)
    binding = dict(version='phase19-recovery/1', id=seal['id'], boot_id=BOOT,
                   seal_sha256=c.digest(raw_seal), manifest_sha256=c.digest(raw_manifest),
                   helper_sha256=c.digest(b'corrected helper'), callback_sha256=c.digest(b'corrected callback'),
                   valid_from='2026-12-05T14:00:00Z', valid_until='2026-12-05T15:00:00Z',
                   approval_reference='synthetic-recovery', mode='pre-docker')
    originals = {c.PROGRAM: old_helper, '/usr/local/lib/polymind/network_rollback.py': old_callback}
    def retained(path, expected):
        raw = originals[str(path)]
        if c.digest(raw) != expected: raise c.ContainmentError('RETAINED_CONTROL_IDENTITY')
        return raw
    monkeypatch.setattr(c, 'retained_input', retained)
    def save(): c.RECOVERY_APPROVAL.write_text(json.dumps(binding))
    save()
    return SimpleNamespace(binding=binding, seal=seal, state=state, save=save, original=raw_seal)


@pytest.mark.parametrize('fault', ['id', 'boot_id', 'seal_sha256', 'manifest_sha256', 'helper_sha256',
    'callback_sha256', 'valid_until', 'mode', 'extra', 'gate'])
def test_recovery_rejects_wrong_authority_or_retained_identity(recovery, fault):
    assert c.recovery_binding()['id'] == 'a'*32
    if fault == 'id': recovery.binding['id'] = 'b'*32
    elif fault == 'boot_id': recovery.binding['boot_id'] = OLD_BOOT
    elif fault.endswith('_sha256'): recovery.binding[fault] = '0'*64
    elif fault == 'valid_until': recovery.binding[fault] = '2026-12-05T14:29:59Z'
    elif fault == 'mode': recovery.binding[fault] = 'guess-empty'
    elif fault == 'extra': recovery.binding['unexpected'] = True
    else:
        manifest_path = recovery.state.parent/'manifest.json'
        manifest = json.loads(manifest_path.read_bytes()); manifest['docker_gate_sha256'] = '0'*64
        manifest_path.write_text(json.dumps(manifest)); recovery.binding['manifest_sha256'] = c.digest(manifest_path.read_bytes())
    recovery.save()
    with pytest.raises((c.ContainmentError, OSError)): c.recovery_binding()
    assert (recovery.state/'seal.json').read_bytes() == recovery.original


def test_cross_boot_proof_is_explicit_scoped_and_never_ordinary_admission(recovery, monkeypatch):
    binding = c.recovery_binding()
    state = {'phase': 'stopped'}
    monkeypatch.setattr(c, 'locked', lambda: nullcontext())
    monkeypatch.setattr(c, 'read_state', lambda **kw: (recovery.seal, state))
    monkeypatch.setattr(c, 'guard_exists', lambda _: True)
    run = c.Operations(lambda *args, **kw: '')
    with pytest.raises(c.ContainmentError, match='CONTAINMENT_NOT_ESTABLISHED'):
        with c.proof_context(None, run): pass
    context = dict(id='a'*32, boot=BOOT, definition=None, prior=False, recovery=binding['_sha256'])
    with c.proof_context(context, run): pass
    context['recovery'] = '0'*64
    with pytest.raises(c.ContainmentError, match='RECOVERY_CHANGED'):
        with c.proof_context(context, run): pass
    with pytest.raises(c.ContainmentError): c.admission_condition(run)
    assert (recovery.state/'seal.json').read_bytes() == recovery.original


@pytest.fixture
def readmission(recovery, monkeypatch):
    f = recovery
    base = f.state.parent
    monkeypatch.setattr(c, 'READMISSION_APPROVAL', base/'readmission-approval.json')
    policy_raw = b'fresh synthetic policy'
    doc = dict(window=dict(provider_enabled=False, independent_execution_reference=None,
                          **{'from':f.binding['valid_from'], 'until':f.binding['valid_until']}), names=dict(host_udp=[]))
    gates = {c.DOCKER_GATE:b'docker gate', c.APP_GATE:b'app gate'}
    original_trusted = c.trusted
    timer = Path('/etc/systemd/system/polymind-network-rollback.timer.d/absolute.conf')
    controls = {**gates, timer:b'new timer'}
    monkeypatch.setattr(c, 'trusted', lambda path, mode=0o600: controls[Path(path)] if Path(path) in controls else original_trusted(path, mode))
    manifest = dict(version='phase19-rollback/2', containment_id='b'*32, container_ids=[],
        containment_sha256=c.digest(b'corrected helper'), callback_sha256=c.digest(b'corrected callback'),
        docker_gate_sha256=c.digest(b'docker gate'), application_gate_sha256=c.digest(b'app gate'))
    receipt = dict(version='phase19-recovered/1', id='a'*32, boot_id=BOOT,
                   approval_sha256='5'*64, mode='pre-docker', seal_sha256=c.digest(f.original))
    retained = base/'retained'; retained.mkdir(); (retained/'absolute.conf').write_bytes(b'old timer')
    binding = dict(version='phase19-readmission/1', old_id='a'*32, new_id='b'*32, boot_id=BOOT,
        recovery_sha256='5'*64, manifest_sha256='0'*64, policy_sha256=c.digest(policy_raw),
        timer_sha256=c.digest(b'new timer'), previous_timer_sha256=c.digest(b'old timer'),
        rollback_at='2026-12-05T14:40:00Z', valid_from=f.binding['valid_from'],
        valid_until=f.binding['valid_until'], approval_reference='synthetic-readmission')
    monkeypatch.setattr(c, 'bootstrap_inputs', lambda: ((policy_raw, ()), None, doc, None))
    def save():
        (base/'manifest.json').write_text(json.dumps(manifest))
        binding['manifest_sha256'] = c.digest((base/'manifest.json').read_bytes())
        (base/'recovered.json').write_text(json.dumps(receipt))
        c.READMISSION_APPROVAL.write_text(json.dumps(binding))
    save()
    return SimpleNamespace(binding=binding, manifest=manifest, receipt=receipt, doc=doc,
                           controls=controls, save=save, original=f.original, state=f.state)


def test_readmission_binds_fresh_identity_and_preserves_no_execution(readmission):
    binding, manifest = c.readmission_binding()
    assert binding['new_id'] != binding['old_id']
    assert manifest['container_ids'] == []
    assert readmission.doc['names']['host_udp'] == []
    assert not readmission.doc['window']['provider_enabled']


@pytest.mark.parametrize('fault', ['same-id', 'wrong-recovery', 'receipt-boot', 'docker-mode', 'old-seal',
    'helper', 'callback', 'gate', 'containers', 'execution', 'provider', 'udp', 'policy-window', 'policy-hash',
    'timer', 'old-timer', 'old-manifest'])
def test_readmission_rejects_reused_or_conflicting_proofs(readmission, fault):
    f = readmission
    if fault == 'same-id': f.binding['new_id'] = f.binding['old_id']
    if fault == 'wrong-recovery': f.receipt['approval_sha256'] = '0'*64
    if fault == 'receipt-boot': f.receipt['boot_id'] = OLD_BOOT
    if fault == 'docker-mode': f.receipt['mode'] = 'docker'
    if fault == 'old-seal': (f.state/'seal.json').write_bytes(b'changed history')
    if fault in {'helper', 'callback', 'gate'}:
        f.manifest[{'helper':'containment_sha256','callback':'callback_sha256','gate':'docker_gate_sha256'}[fault]] = '0'*64
    if fault == 'containers': f.manifest['container_ids'] = ['1'*64]
    if fault == 'execution': f.doc['window']['independent_execution_reference'] = 'unapproved'
    if fault == 'provider': f.doc['window']['provider_enabled'] = True
    if fault == 'udp': f.doc['names']['host_udp'] = ['unapproved.fixture.test']
    if fault == 'policy-window': f.doc['window']['until'] = '2026-12-05T15:01:00Z'
    if fault == 'policy-hash': f.binding['policy_sha256'] = '0'*64
    if fault == 'timer': f.binding['timer_sha256'] = '0'*64
    if fault == 'old-timer': f.binding['previous_timer_sha256'] = '0'*64
    if fault == 'old-manifest': f.manifest['containment_id'] = f.binding['old_id']
    f.save()
    with pytest.raises(c.ContainmentError): c.readmission_binding()


@pytest.mark.parametrize('phase', ['active', 'stopped', 'handoff'])
def test_ordinary_workload_admission_stays_denied(phase, monkeypatch):
    monkeypatch.setattr(c, 'locked', lambda: nullcontext())
    monkeypatch.setattr(c, 'read_state', lambda: ({'boot_id': BOOT}, {'phase': phase}))
    monkeypatch.setattr(c, 'boot_id', lambda: BOOT)
    monkeypatch.setattr(c, 'guard_exists', lambda _: True)
    monkeypatch.setattr(c, 'ensure_guard', lambda _: None)
    assert c.reconcile(lambda *a, **k: '') == phase


def test_armed_rollback_can_engage_during_fresh_handoff(monkeypatch):
    state = dict(phase='handoff')
    monkeypatch.setattr(c, 'locked', lambda: nullcontext())
    monkeypatch.setattr(c, 'read_state', lambda: ({'boot_id': BOOT}, state))
    monkeypatch.setattr(c, 'change', lambda state, phase: dict(state, phase=phase))
    monkeypatch.setattr(c, 'boot_id', lambda: BOOT)
    barriers = []
    monkeypatch.setattr(c, 'ensure_guard', lambda run: barriers.append('enforced'))
    assert c.reconcile(lambda *a, **k: '', engage=True) == 'active'
    assert barriers == ['enforced']


@pytest.fixture
def predocker(tmp_path, monkeypatch):
    # Production custody checks remain exercised: only uid/gid observations are
    # injected, with real directory/symlink modes and source bytes in /tmp.
    monkeypatch.setattr(c, 'root_owned', lambda _: True)
    monkeypatch.setattr(c, 'proof_context', lambda *args: nullcontext())
    monkeypatch.setattr(c, 'DOCKER_CONFIG', tmp_path/'absent.json')
    monkeypatch.setattr(c, 'RUNTIME', tmp_path/'runtime'); c.RUNTIME.mkdir()
    monkeypatch.setattr(c, 'SYSTEM', tmp_path/'system'); c.SYSTEM.mkdir()
    for unit in ('docker.service', 'docker.socket'): (c.RUNTIME/unit).symlink_to('/dev/null')
    monkeypatch.setattr(c, 'DOCKER_CONTAINERS', tmp_path/'containers'); c.DOCKER_CONTAINERS.mkdir()
    monkeypatch.setattr(c, 'TASK_ROOTS', (tmp_path/'tasks',))
    data = {unit: dict(Id=unit, LoadState='masked' if unit != 'containerd.service' else 'loaded',
        ActiveState='inactive', SubState='dead', Job='', MainPID='0', ControlPID='0', TasksCurrent='0',
        Slice='system.slice', ControlGroup='', InvocationID='', FragmentPath=str(c.RUNTIME/unit),
        DropInPaths='', Restart='no', NeedDaemonReload='no', SuccessExitStatus='')
        for unit in ('docker.service', 'docker.socket', 'containerd.service')}
    # v255 Socket lacks these Service-interface properties. No reader mock or
    # fabricated defaults: every observation goes through properties()/terminal().
    for key in ('MainPID', 'Restart', 'SuccessExitStatus'): del data['docker.socket'][key]
    data['docker.socket'].update(TasksCurrent='[not set]', Slice='', FragmentPath='/dev/null')
    calls = []
    def run(args, **kw):
        assert args[:2] == ['/usr/bin/systemctl', 'show'] and args[3] == '--all'
        unit = args[2]
        expected = c.SOCKET_PROPERTIES if unit == 'docker.socket' else c.PROPERTIES
        assert args[4] == '--property=' + ','.join(expected)
        calls.append(args)
        return ''.join(k + '=' + value + '\n' for k, value in data[unit].items())
    vendor = 'ExecStart=/usr/bin/dockerd -H fd:// --containerd=/run/containerd/containerd.sock\n'
    monkeypatch.setattr(c, 'trusted', lambda path, mode=0o600: vendor.encode() if str(path).startswith('/usr/lib/') else Path(path).read_bytes())
    # /tmp itself is writable by design: substitute only ancestor stat modes,
    # leaving leaf directory content, symlink and all lifecycle checks real.
    original_lstat = Path.lstat
    def lstat(path, *args, **kw):
        value = original_lstat(path, *args, **kw)
        if path == Path('/tmp'):
            fields = list(value); fields[0] &= ~0o022
            return os.stat_result(fields)
        return value
    monkeypatch.setattr(Path, 'lstat', lstat)
    groups = []
    class Group:
        def __init__(self, unit, run): self.unit = unit
        def __enter__(self): groups.append(self.unit); return self
        def __exit__(self, *args): pass
        def revalidate(self): groups.append('checked-' + self.unit)
    monkeypatch.setattr(c, 'CgroupProof', Group)
    monkeypatch.setattr(c, 'no_container_processes', lambda run: {'1': '123'})
    return SimpleNamespace(data=data, groups=groups, calls=calls, run=run)


def test_positive_predocker_proof_does_not_contact_daemon(predocker):
    assert c.pre_docker({}, predocker.run) == 'pre-docker'
    assert all('checked-' + unit in predocker.groups for unit in predocker.data)
    assert len(predocker.calls) == 6  # Two real parsed observations of each unit.


@pytest.mark.parametrize('tasks', ['0', '[not set]'])
def test_socket_serialized_contract_without_service_properties(predocker, tasks):
    predocker.data['docker.socket']['TasksCurrent'] = tasks
    observed = c.properties('docker.socket', predocker.run)
    assert set(observed) == {'Id', 'LoadState', 'ActiveState', 'SubState', 'Job', 'ControlPID',
        'TasksCurrent', 'ControlGroup', 'Slice', 'InvocationID', 'FragmentPath', 'DropInPaths', 'NeedDaemonReload'}
    assert not {'MainPID', 'Restart', 'SuccessExitStatus'} & observed.keys()
    c.terminal('docker.socket', observed)
    assert c.pre_docker({}, predocker.run) == 'pre-docker'
    assert 'checked-docker.socket' in predocker.groups


@pytest.mark.parametrize('field', ['Id', 'LoadState', 'ActiveState', 'SubState', 'Job', 'ControlPID',
    'TasksCurrent', 'ControlGroup', 'Slice', 'InvocationID', 'FragmentPath', 'DropInPaths', 'NeedDaemonReload'])
def test_socket_missing_required_serialized_property_denied(predocker, field):
    del predocker.data['docker.socket'][field]
    with pytest.raises(c.ContainmentError, match='MISSING_PROPERTIES'):
        c.pre_docker({}, predocker.run)


@pytest.mark.parametrize('extra,reason', [('ControlPID=0\n', 'DUPLICATE_OR_UNKNOWN_PROPERTY'),
    ('MainPID=0\n', 'DUPLICATE_OR_UNKNOWN_PROPERTY'), ('Restart=no\n', 'DUPLICATE_OR_UNKNOWN_PROPERTY'),
    ('SuccessExitStatus=\n', 'DUPLICATE_OR_UNKNOWN_PROPERTY'), ('not-a-property\n', 'MALFORMED_PROPERTIES')])
def test_socket_malformed_or_service_shaped_response_denied(predocker, extra, reason):
    def run(args, **kw):
        raw = predocker.run(args, **kw)
        return raw + extra if args[2] == 'docker.socket' else raw
    with pytest.raises(c.ContainmentError, match=reason): c.pre_docker({}, run)


@pytest.mark.parametrize('field,value', [('ActiveState', 'active'), ('SubState', 'listening'),
    ('LoadState', 'loaded'), ('Job', '123'), ('ControlPID', '7'), ('ControlPID', ''),
    ('TasksCurrent', '1'), ('TasksCurrent', 'unknown'), ('TasksCurrent', ''),
    ('Slice', 'user.slice'), ('ControlGroup', '/elsewhere'), ('Id', 'foreign.socket'),
    ('InvocationID', 'invalid'), ('FragmentPath', '/unreviewed/docker.socket')])
def test_socket_conflicting_lifecycle_or_identity_denied(predocker, field, value):
    predocker.data['docker.socket'][field] = value
    with pytest.raises(c.ContainmentError): c.pre_docker({}, predocker.run)


@pytest.mark.parametrize('fault', ['absent', 'wrong-target', 'regular-file', 'owner'])
def test_socket_actual_mask_must_correspond(predocker, monkeypatch, fault):
    mask = c.RUNTIME/'docker.socket'
    if fault == 'owner':
        inode = mask.lstat().st_ino
        monkeypatch.setattr(c, 'root_owned', lambda info: info.st_ino != inode)
    else:
        mask.unlink()
        if fault == 'wrong-target': mask.symlink_to('/unreviewed')
        if fault == 'regular-file': mask.write_bytes(b'')
    with pytest.raises(c.ContainmentError, match='PRE_DOCKER_MASK_IDENTITY'):
        c.pre_docker({}, predocker.run)


def test_socket_changed_second_observation_denied(predocker):
    samples = []
    def run(args, **kw):
        if args[2] == 'docker.socket':
            samples.append(1)
            if len(samples) == 2: predocker.data['docker.socket']['ControlPID'] = '8'
        return predocker.run(args, **kw)
    with pytest.raises(c.ContainmentError, match='PRE_DOCKER_STATE_CHANGED'): c.pre_docker({}, run)


def test_socket_surviving_cgroup_denied(predocker, monkeypatch):
    original = c.CgroupProof
    class Populated(original):
        def revalidate(self):
            super().revalidate()
            if self.unit == 'docker.socket': raise c.ContainmentError('RESIDUAL_OR_UNKNOWN_CGROUP_TASKS')
    monkeypatch.setattr(c, 'CgroupProof', Populated)
    with pytest.raises(c.ContainmentError, match='RESIDUAL_OR_UNKNOWN_CGROUP_TASKS'):
        c.pre_docker({}, predocker.run)


@pytest.mark.parametrize('unit', ['docker.service', 'containerd.service'])
@pytest.mark.parametrize('field', ['MainPID', 'Restart', 'SuccessExitStatus'])
def test_service_property_contract_still_requires_service_fields(predocker, unit, field):
    del predocker.data[unit][field]
    with pytest.raises(c.ContainmentError, match='MISSING_PROPERTIES'): c.properties(unit, predocker.run)


def test_service_property_contract_remains_exact():
    assert c.PROPERTIES == ('Id', 'LoadState', 'ActiveState', 'SubState', 'Job', 'MainPID',
        'ControlPID', 'TasksCurrent', 'ControlGroup', 'Slice', 'InvocationID', 'FragmentPath',
        'DropInPaths', 'Restart', 'NeedDaemonReload', 'SuccessExitStatus')


@pytest.mark.parametrize('fault', ['daemon-only', 'socket', 'containerd', 'pending', 'pid', 'tasks',
    'container', 'runtime-task', 'custom-root', 'survivor', 'churn', 'dropin'])
def test_daemon_absence_is_not_empty_inventory(predocker, monkeypatch, fault):
    if fault == 'daemon-only': (c.RUNTIME/'docker.service').unlink()
    if fault == 'socket': predocker.data['docker.socket']['LoadState'] = 'loaded'
    if fault == 'containerd': predocker.data['containerd.service'].update(ActiveState='active', SubState='running')
    if fault == 'pending': predocker.data['docker.service']['Job'] = '123'
    if fault == 'pid': predocker.data['docker.service']['MainPID'] = '123'
    if fault == 'tasks': predocker.data['docker.service']['TasksCurrent'] = 'unknown'
    if fault == 'container': (c.DOCKER_CONTAINERS/'container-id').mkdir()
    if fault == 'runtime-task':
        c.TASK_ROOTS[0].mkdir(); (c.TASK_ROOTS[0]/'shim.pid').write_text('123')
    if fault == 'custom-root': c.DOCKER_CONFIG.write_text('{"data-root":"/elsewhere"}')
    if fault == 'dropin': predocker.data['docker.service']['DropInPaths'] = '/unreviewed/custom-root.conf'
    if fault == 'survivor':
        def survivor(_): raise c.ContainmentError('PRE_DOCKER_SURVIVING_WORKLOAD')
        monkeypatch.setattr(c, 'no_container_processes', survivor)
    if fault == 'churn':
        snapshots = iter([{'1': '123'}, {'1': '124'}])
        monkeypatch.setattr(c, 'no_container_processes', lambda _: next(snapshots))
    with pytest.raises(c.ContainmentError): c.pre_docker({}, predocker.run)


@pytest.mark.parametrize('comm,cgroup,nspid', [('systemd','0::/init.scope\n','1'),
    ('containerd-shim','0::/init.scope\n','1'), ('worker','0::/docker/abc\n','1'), ('worker','0::/init.scope\n','1 2')])
def test_process_scan_detects_survivors_and_nested_namespaces(tmp_path, monkeypatch, comm, cgroup, nspid):
    monkeypatch.setattr(c, 'PROC', tmp_path)
    monkeypatch.setattr(c, 'initial_namespaces', lambda: None)
    task = tmp_path/'1'; task.mkdir()
    (task/'comm').write_text(comm + '\n')
    (task/'stat').write_text('1 (fixture) ' + ' '.join(['S'] + ['0'] * 18 + ['123']))
    (task/'status').write_text('NSpid:\t' + nspid + '\n')
    (task/'cgroup').write_text(cgroup)
    run = c.Operations(lambda *a, **kw: '')
    if comm == 'systemd': assert c.no_container_processes(run) == {'1': '123'}
    else:
        with pytest.raises(c.ContainmentError): c.no_container_processes(run)


@pytest.fixture
def rollback(monkeypatch, tmp_path):
    files = {path: dict(installed_sha256='1'*64, before_sha256=None) for path in r.TARGETS}
    manifest = dict(files=files, containment_id='a'*32, container_ids=[])
    values = {path: '1'*64 for path in r.TARGETS}
    calls = []
    monkeypatch.setattr(r, 'current', values.get)
    monkeypatch.setattr(r, 'runtime_inhibition', lambda: None)
    monkeypatch.setattr(r, 'verify_inhibition', lambda *a: None)
    monkeypatch.setattr(r, 'service_stopped', lambda *a: None)
    monkeypatch.setattr(r, 'withdraw', lambda _: calls.append(['withdraw']))
    monkeypatch.setattr(r, 'table', lambda _: None)
    monkeypatch.setattr(r, 'restore', lambda path, *_: values.update({path: None}))
    class Run:
        lifecycle = 'SubState=dead\nActiveState=inactive\n'
        proof = 'pre-docker'
        recovery = {'mode': 'pre-docker', '_sha256': '2'*64}
        def __call__(self, args, **kw):
            calls.append(args)
            if args[:3] == ['/usr/bin/systemctl', 'show', 'docker.service']: return self.lifecycle
            if args[-1] == 'reconcile': return 'active'
            if args[-1] == 'check-pre-docker': return self.proof
            if args[0] == '/usr/bin/docker':
                assert self.lifecycle == 'ActiveState=active\nSubState=running'
                if args[1] == 'info': return '29.fixture'
                if args[1] == 'ps': return ''
                raise AssertionError(args)
            return ''
    run = Run()
    return SimpleNamespace(manifest=manifest, run=run, calls=calls, directory=tmp_path)


def test_predocker_callback_uses_two_positive_proofs_and_keeps_docker_inhibited(rollback):
    f = rollback
    assert r.rollback(f.manifest, f.directory, f.run) == 'pre-docker'
    assert sum(args[-1] == 'check-pre-docker' for args in f.calls) == 2
    assert not any(args[0] == '/usr/bin/docker' for args in f.calls)
    starts = [args for args in f.calls if args[:2] == ['/usr/bin/systemctl', 'start']]
    assert starts == [['/usr/bin/systemctl', 'start', r.ENGAGE]]


def test_predocker_callback_with_actual_socket_parser(rollback, predocker):
    f = rollback
    def run(args, **kw):
        if args[-1] == 'check-pre-docker':
            f.calls.append(args)
            return c.pre_docker(json.loads(kw['data']), predocker.run)
        return f.run(args, **kw)
    run.recovery = f.run.recovery
    assert r.rollback(f.manifest, f.directory, run) == 'pre-docker'
    assert sum(args[2] == 'docker.socket' for args in predocker.calls) == 4
    assert not any(args[0] == '/usr/bin/docker' for args in f.calls)


@pytest.mark.parametrize('fault', ['proof', 'inventory', 'unknown', 'conflicting-mode'])
def test_callback_refuses_unproven_missing_daemon(rollback, fault):
    f = rollback
    if fault == 'proof': f.run.proof = 'unavailable'
    if fault == 'inventory': f.manifest['container_ids'] = ['a'*64]
    if fault == 'unknown': f.run.lifecycle = 'ActiveState=activating\nSubState=start'
    if fault == 'conflicting-mode': f.run.recovery = {'mode': 'docker', '_sha256': '2'*64}
    with pytest.raises(r.RollbackError): r.rollback(f.manifest, f.directory, f.run)
    assert not any(args[-1] == 'stopped' for args in f.calls)
    assert not any(args[0] == '/usr/bin/docker' for args in f.calls)


def test_normal_docker_backed_callback_remains_available(rollback):
    f = rollback
    f.run.recovery = None; f.run.lifecycle = 'ActiveState=active\nSubState=running'
    assert r.rollback(f.manifest, f.directory, f.run) == 'docker'
    assert any(args[0] == '/usr/bin/docker' and args[1] == 'info' for args in f.calls)
    assert not any(args[-1] == 'check-pre-docker' for args in f.calls)


def test_recovery_runner_uses_only_reviewed_candidate_and_scoped_actions(monkeypatch):
    calls = []
    def process(args, **kw):
        calls.append(args); return SimpleNamespace(returncode=0, stdout='', stderr='')
    monkeypatch.setattr(r.subprocess, 'run', process)
    run = r.Runner(recovery={'mode': 'pre-docker'}, helper='/fixed/candidate/network_containment.py')
    run(['/usr/bin/systemctl', 'start', r.ENGAGE])
    run(['/usr/bin/python3', '-I', r.CONTAINMENT, 'reconcile'])
    assert calls == [['/usr/bin/python3', '-I', '/fixed/candidate/network_containment.py', '--recovery', action]
                     for action in ('engage', 'reconcile')]


@pytest.fixture
def handoff(tmp_path, monkeypatch, predocker):
    directory = tmp_path/'containment'; directory.mkdir()
    monkeypatch.setattr(c, 'DIRECTORY', directory)
    originals = {'lock': b'', 'seal.json': b'historical immutable seal', 'state.json': b'historical stopped state'}
    for name, raw in originals.items(): (directory/name).write_bytes(raw)
    (tmp_path/'recovered.json').write_bytes(b'completion receipt')
    seal = dict(id='a'*32, boot_id=OLD_BOOT)
    state = dict(phase='stopped')
    binding = dict(old_id='a'*32, new_id='b'*32)
    recovery = dict(_sha256='2'*64)
    installed = b'fresh approved bytes'
    targets = {str(c.SYSTEM/c.APP), str(c.SYSTEM/c.UPDATER), str(c.SYSTEM/'docker.service.d/polymind-network.conf'),
               str(c.POLICY), '/etc/polymind/compose.env', '/opt/polymind/docker-compose.phase19.yml'}
    manifest = dict(files={target: dict(installed_sha256=c.digest(installed)) for target in targets},
                    docker_gate_sha256='3'*64, application_gate_sha256='4'*64)
    for unit in (c.APP, c.UPDATER):
        folder = c.RUNTIME/(unit + '.d'); folder.mkdir()
        (folder/c.INHIBIT_NAME).write_bytes(c.INHIBIT_RAW)
        (c.RUNTIME/unit).symlink_to('/dev/null')
    monkeypatch.setattr(c, 'locked', lambda: nullcontext())
    monkeypatch.setattr(c, 'readmission_binding', lambda: (copy.deepcopy(binding), copy.deepcopy(manifest)))
    monkeypatch.setattr(c, 'recovery_binding', lambda: recovery)
    monkeypatch.setattr(c, 'read_state', lambda **kw: (seal, state))
    monkeypatch.setattr(c, 'boot_id', lambda: BOOT)
    monkeypatch.setattr(c, 'guard_exists', lambda run: True)
    monkeypatch.setattr(c, 'root_owned', lambda _: True)
    trusted = c.trusted
    monkeypatch.setattr(c, 'trusted', lambda path, mode=0o600:
        trusted(path, mode) if str(path).startswith(('/usr/lib/', str(c.RUNTIME))) else installed)
    proofs = []
    monkeypatch.setattr(c, 'quiet', lambda unit, run, **kw: proofs.append(('quiet', unit, kw)))
    pre_docker = c.pre_docker
    def proof(*args):
        proofs.append(('pre-docker',))
        return pre_docker(*args)
    monkeypatch.setattr(c, 'pre_docker', proof)
    for unit in ('polymind-network-rollback.service', c.SERVICE):
        predocker.data[unit] = dict(predocker.data['containerd.service'], Id=unit,
                                   FragmentPath=str(c.SYSTEM/unit))
    commands = []
    def run(args, **kw):
        if args[:2] == ['/usr/bin/systemctl', 'show']: return predocker.run(args, **kw)
        commands.append(args)
        return ''
    return SimpleNamespace(directory=directory, originals=originals, binding=binding, state=state,
        manifest=manifest, proofs=proofs, commands=commands,
        run=run, predocker=predocker)


def test_fresh_handoff_archives_history_and_preserves_independent_guard(handoff):
    f = handoff
    assert c.prepare_successor(f.run) == 'handoff'
    archive = f.directory.parent/('history-' + f.binding['old_id'])
    for name, raw in f.originals.items(): assert (archive/name).read_bytes() == raw
    assert (archive/'recovered.json').read_bytes() == b'completion receipt'
    new_seal = json.loads((f.directory/'seal.json').read_bytes())
    assert new_seal['id'] == 'b'*32 and new_seal['boot_id'] == BOOT
    assert json.loads((f.directory/'state.json').read_bytes())['phase'] == 'handoff'
    assert len([x for x in f.proofs if x[0] == 'quiet']) == 2
    assert ('pre-docker',) in f.proofs
    assert f.commands == [['/usr/bin/systemctl', 'daemon-reload']]
    assert not any(args[:2] == ['/usr/sbin/nft', 'delete'] for args in f.commands)
    assert sum(args[2] == 'docker.socket' for args in f.predocker.calls) == 2


@pytest.mark.parametrize('fault', ['missing-control-pid', 'active', 'mask'])
def test_fresh_handoff_denies_unsupported_socket_state(handoff, fault):
    f = handoff
    if fault == 'missing-control-pid': del f.predocker.data['docker.socket']['ControlPID']
    if fault == 'active': f.predocker.data['docker.socket']['ActiveState'] = 'active'
    if fault == 'mask': (c.RUNTIME/'docker.socket').unlink()
    with pytest.raises(c.ContainmentError): c.prepare_successor(f.run)
    assert (f.directory/'seal.json').read_bytes() == f.originals['seal.json']
    assert not f.commands


@pytest.mark.parametrize('fault', ['not-stopped', 'history-conflict', 'manifest-target', 'inhibition', 'quiet', 'docker'])
def test_handoff_conflicts_do_not_archive_or_remove_barrier(handoff, monkeypatch, fault):
    f = handoff
    if fault == 'not-stopped': f.state['phase'] = 'active'
    if fault == 'history-conflict': (f.directory.parent/('history-' + f.binding['old_id'])).mkdir()
    if fault == 'manifest-target': f.manifest['files']['/unexpected'] = dict(installed_sha256='1'*64)
    if fault == 'inhibition': (c.RUNTIME/(c.APP + '.d')/c.INHIBIT_NAME).write_bytes(b'wrong')
    if fault in {'quiet', 'docker'}:
        def refuse(*a, **kw): raise c.ContainmentError('UNPROVEN_STATE')
        monkeypatch.setattr(c, 'quiet' if fault == 'quiet' else 'pre_docker', refuse)
    with pytest.raises(c.ContainmentError): c.prepare_successor(f.run)
    assert (f.directory/'seal.json').read_bytes() == f.originals['seal.json']
    assert not f.commands


def test_handoff_interruption_retains_original_seal_in_history(handoff, monkeypatch):
    f = handoff
    original_mkdir = Path.mkdir
    def interrupted(path, *args, **kw):
        if path == f.directory: raise OSError('synthetic interruption after archival')
        return original_mkdir(path, *args, **kw)
    monkeypatch.setattr(Path, 'mkdir', interrupted)
    with pytest.raises(OSError): c.prepare_successor(f.run)
    archive = f.directory.parent/('history-' + f.binding['old_id'])
    assert (archive/'seal.json').read_bytes() == f.originals['seal.json']
    assert not f.commands  # No kernel deletion or workload activation.


@pytest.fixture
def finish(management, monkeypatch):
    m = management
    binding = dict(new_id='b'*32, rollback_at='2026-12-05T14:40:00Z', valid_until=m.doc['window']['until'])
    seal, state = dict(id='b'*32, boot_id=BOOT), dict(phase='handoff')
    pending = [True]
    calls = []
    monkeypatch.setattr(c, 'readmission_binding', lambda: (binding, {}))
    monkeypatch.setattr(c, 'bootstrap_admission', lambda *args: None)
    monkeypatch.setattr(c, 'locked', lambda: nullcontext())
    monkeypatch.setattr(c, 'read_state', lambda: (seal, state))
    monkeypatch.setattr(c, 'boot_id', lambda: BOOT)
    monkeypatch.setattr(c, 'guard_exists', lambda _: pending[0])
    monkeypatch.setattr(c, 'change', lambda state, phase: state.update(phase=phase))
    monkeypatch.setattr(c, 'bootstrap_inputs', lambda: (None, None, m.doc, p.__dict__))
    # Existing full semantic validator still checks this complete synthetic table.
    table = p.rules(m.doc).split('\n', 2)[2]
    # The text is the authoritative stateless table with ONLY the host-live rule.
    rule = '  meta time < "' + p.time_literal(NOW + 40) + '" ip daddr @host_https tcp dport 443 accept\n'
    table = table.replace('chain host_https_live { }', 'chain host_https_live {\n' + rule + '}')
    data = SimpleNamespace(table=table, listing={'nftables': [{'set': {'name':'host_https','elem':['93.184.216.34']}}]},
                           timer='ActiveState=active\nNextElapseUSecRealtime=Sat 2026-12-05 14:40:00 UTC\n')
    def run(args, **kw):
        calls.append(args)
        if args[:2] == ['/usr/bin/python3', '-I']: return 'rollback: local snapshot check passed'
        if args[0] == '/usr/bin/systemctl': return data.timer
        if '-j' in args: return json.dumps(data.listing)
        if 'delete' in args:
            pending[0] = False; return ''
        return data.table
    return SimpleNamespace(binding=binding, seal=seal, state=state, guard=pending, calls=calls, data=data, run=run)


def test_only_verified_management_baseline_allows_final_handoff(finish):
    assert c.finish_successor(finish.run) == 'ready'
    assert finish.state['phase'] == 'ready' and not finish.guard[0]
    assert finish.calls[0][-2:] == ['check', str(c.DIRECTORY.parent/'manifest.json')]
    assert finish.calls[-1] == ['/usr/sbin/nft', 'delete', 'table', 'inet', c.TABLE]


@pytest.mark.parametrize('fault', ['old-boot', 'ready', 'no-host', 'application-membership', 'application-rule',
                                  'expired-host', 'timer', 'margin', 'kernel-rule', 'callback'])
def test_final_handoff_refuses_without_removing_independent_guard(finish, monkeypatch, fault):
    f = finish
    if fault == 'old-boot': f.seal['boot_id'] = OLD_BOOT
    if fault == 'ready': f.state['phase'] = 'ready'
    if fault == 'no-host': f.data.listing = {'nftables': []}
    if fault == 'application-membership': f.data.listing['nftables'].append({'element': {'name':'api_binding','elem':['unexpected']}})
    if fault == 'application-rule': f.data.table = f.data.table.replace('chain api_identity_live { }', 'chain api_identity_live {\n  accept\n}')
    if fault == 'expired-host': f.data.table = f.data.table.replace(p.time_literal(NOW + 40), p.time_literal(NOW - 1))
    if fault == 'timer': f.data.timer = 'ActiveState=inactive\n'
    if fault == 'margin': f.binding['rollback_at'] = '2026-12-05T14:31:00Z'
    if fault == 'kernel-rule': f.data.table = f.data.table.replace('tcp dport 22', 'tcp dport 23')
    if fault == 'callback':
        original = f.run
        def rejected(args, **kw):
            if args[0] == '/usr/bin/python3': raise c.ContainmentError('SNAPSHOT_CHECK_FAILED')
            return original(args, **kw)
        f.run = rejected
    with pytest.raises((c.ContainmentError, p.PolicyError, ValueError)): c.finish_successor(f.run)
    assert f.guard[0]
    assert not any('delete' in args for args in f.calls)


def test_interrupted_final_publication_stays_denied_with_application_baseline(finish, monkeypatch):
    def interrupted(*args): raise OSError('synthetic state publication interruption')
    monkeypatch.setattr(c, 'change', interrupted)
    with pytest.raises(OSError): c.finish_successor(finish.run)
    assert finish.state['phase'] == 'handoff'
    assert 'chain output' in finish.data.table and 'pm19-api' in finish.data.table
    # Updater/workload admission cannot infer ready from an absent guard.
    monkeypatch.setattr(c, 'readmission_binding', lambda: (finish.binding, {}))
    with pytest.raises(c.ContainmentError): c.admission_condition(finish.run)
