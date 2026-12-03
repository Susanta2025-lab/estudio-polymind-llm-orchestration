"""Consolidated handoff: synthetic records only, no account/provider transport.

Existing production-constant SQLite fixture construction is reused, not the SQL
extractor under test. Host filesystem substitution is restricted to disposable
fixtures; the separate container terminal case uses unchanged private-file guards.
"""
from datetime import timedelta
from decimal import Decimal
from hashlib import sha256
import json
import os
from pathlib import Path
from types import SimpleNamespace

import pytest

from tests.unit.test_phase19_financial_preparation import (
    procedure, boundary, inputs as financial_inputs, part1_operator, NOW,
)
from tests.unit.test_phase19_protected_preparation import (
    records, documentation_module, raw,
)
from tests.credential_transfer_fixtures import auth_payload, tls_material

ROOT=Path(__file__).resolve().parents[2]


@pytest.fixture
def driver():
    import importlib.util
    spec=importlib.util.spec_from_file_location('consolidated_wp2',ROOT/'scripts/phase19_wp2_prepare.py')
    module=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def inputs(financial_inputs,records):
    """Use actual Entra contract shape with fictional subject, no live token."""
    from documents.models import Scope,stable_id
    values=financial_inputs
    old=values.candidate['enrollment']
    new=records['accepted_enrollment']
    scope=Scope(tenant=stable_id('polymind-identity/1/tenant',*new[:2]),
                owner=stable_id('polymind-identity/1/owner',*new))
    replacements=dict(zip(old,new))
    replacements.update({str(values.scope.tenant):str(scope.tenant),str(values.scope.owner):str(scope.owner)})
    def replace(value):
        if isinstance(value,bytes):
            try: return raw(replace(json.loads(value)))
            except (ValueError,UnicodeDecodeError): return value
        if isinstance(value,str):
            if value in replacements: return replacements[value]
            # The historical principal's identity is serialized JSON.
            if value.startswith('['): return json.dumps(replace(json.loads(value)))
            return value
        if isinstance(value,list): return [replace(x) for x in value]
        if isinstance(value,dict): return {k:replace(v) for k,v in value.items()}
        return value
    values.reconstruct=replace(values.reconstruct)
    values.candidate=replace(values.candidate)
    values.scope=scope
    return values


@pytest.fixture
def session(driver,procedure,boundary,inputs,part1_operator,records,auth_payload,tls_material,monkeypatch):
    p=part1_operator
    runtime=documentation_module('consolidated_runtime','phase_19_protected_configuration_preparation.md')
    receiver=driver.load_file('consolidated_receiver',ROOT/'maintenance/phase19/credential_receiver.py')
    monkeypatch.setattr(driver,'tools',lambda:(p.driver,inputs.source,procedure,runtime,receiver))
    monkeypatch.setattr(driver,'legacy',lambda:p.driver)
    base=boundary/'inputs'
    def save(name,data):
        path=base/name
        path.write_bytes(data);path.chmod(0o600)
        return str(path)
    management={}
    for label,url in p.targets.items():
        value=p.responses[url]
        management[label]=dict(status='COMPLETE',pages=[dict(acquired_at=NOW.isoformat(),
            completed_at=NOW.isoformat(),response=value,original_cli_json=json.dumps(value))],
            rows=value.get('value',[]),last_next_link_null=True)
    tls_payload,tls_descriptor=tls_material()
    payloads={'provider':b'synthetic-provider-value-0123456789','streamlit':auth_payload,'tls-pair':tls_payload}
    extras={'provider':{},'streamlit':{'revision':'renewed'},
        'tls-pair':{k:tls_descriptor[k] for k in ('certificate_sha256','ca_pem','crl_pem')}}
    credentials={}
    for kind,payload in payloads.items():
        credentials[kind]=dict(output=str(boundary/(kind+'-custody')),
            plaintext=save(kind+'-plaintext',payload),
            metadata=save(kind+'-metadata.json',raw(dict(plaintext_sha256=sha256(payload).hexdigest(),extra=extras[kind]))))
    mapping=dict(version='phase19-wp2-inputs/1',output=str(boundary/'consolidated'),
        financial_reference_output=str(boundary/'financial-reference'),
        source_package=p.answers[2],fragment=p.answers[3],source_register=p.answers[4],fragment_register=p.answers[5],
        accepted_enrollment=inputs.candidate['enrollment'],history={k:str(v) for k,v in p.dbpaths.items()},
        management=dict(file=save('management.json',raw(management)),subscription=p.subscription),
        trust=dict(file=save('trust.json',records['trust_raw']),
            reference=save('public-reference.txt',records['trusted_public_der_sha256'].encode()),
            public_der_sha256=records['trusted_public_der_sha256'],replay_directory=records['accepted_replay_directory']),
        revocations=dict(file=save('revoked.json',raw([])),accepted=[],complete=True,no_known_compromise=True,
            custodian='SYNTHETIC-CUSTODIAN',acceptance_reference='SYNTHETIC-REVOCATION-ACCEPTANCE'),
        settings_overrides={},credential_custody='single_authorized_custodian',credentials=credentials,
        finance=dict(source_url='https://techcommunity.microsoft.com/blog/azure-ai-foundry-blog/introducing-openai%E2%80%99s-gpt-5-4-mini-and-gpt-5-4-nano-for-low-latency-ai/4500569',
            source_reference='SYNTHETIC-RETAINED-QUOTE',known_material_change=False,exclusive_use_confirmed=True,
            deployment_and_quota_unchanged=True,
            history_reference='SYNTHETIC-HISTORY',current_period_exposure='0',other_allocations='0',
            uncertain_exposure='0',known_history_reserve='0.10'))
    control=Path(save('control.json',raw(mapping)))
    def persist(): control.write_bytes(raw(mapping))
    # External symmetric transport is stubbed for ordinary orchestration tests only.
    # Real gpg/OpenSSL/native TOML are tested separately below.
    real_crypt=driver.crypt
    monkeypatch.setattr(driver,'crypt',lambda r,data,home,encrypt,**kwargs: b'SYNTHETIC-CIPHER:'+data if encrypt else data.removeprefix(b'SYNTHETIC-CIPHER:'))
    prompts=[]
    def prompt(text):
        prompts.append(text)
        if text.startswith('Independently reviewed code'): return driver.code_identity()
        if text.startswith('Type '+driver.CONFIRM): return driver.CONFIRM
        if text.startswith('Approved WP2 input mapping'): return str(control)
        if text.startswith('Independently reviewed input'): return sha256(control.read_bytes()).hexdigest()
        if 'independently accepted review SHA-256' in text:
            label=text.split()[0]
            parent=Path(mapping['credentials'][label]['output']) if label in credentials else Path(mapping['output'])
            return sha256((parent/('review-'+label+'.json')).read_bytes()).hexdigest()
        if 'genuine approval reference' in text: return 'SYNTHETIC-ACCEPTED-'+text.split()[0]
        if text.startswith('Type ACCEPT AND PUBLISH '): return text.split(' after',1)[0].removeprefix('Type ')
        pytest.fail('Unexpected prompt')
    before={path:(path.read_bytes(),path.stat()) for path in p.private}
    return SimpleNamespace(driver=driver,fin=procedure,runtime=runtime,receiver=receiver,base=boundary,
        mapping=mapping,control=control,persist=persist,prompt=prompt,prompts=prompts,
        payloads=payloads,real_crypt=real_crypt,before=before,old=p.driver)


def run(s,**kwargs):
    return s.driver.execute(prompt=kwargs.pop('prompt',s.prompt),isolate=lambda:dict(connect=0,dns=0,bind=0),
        verify_baseline=lambda:None,utc_clock=kwargs.pop('utc_clock',lambda:NOW),**kwargs)


def test_complete_consolidated_synthetic_handoff(session,capsys):
    s=session
    result=run(s)
    out=Path(s.mapping['output'])
    assert result['WP2_STATUS']=='PREPARED_REQUIRES_AUTHORIZED_WP3'
    assert result['MANAGEMENT_QUERIES']==result['REAL_PROVIDER_REQUESTS']==result['AZURE_RESOURCE_CHANGES']==0
    assert not result['PAID_INFERENCE_AUTHORIZED']
    cfg=json.loads((out/'runtime/configuration.json').read_bytes())
    manifest=json.loads((out/'runtime/manifest.json').read_bytes())
    assert cfg['GOVERNANCE_POLICY']['owner']['monthly_cost']=='0.50'
    assert cfg['GOVERNANCE_POLICY']['tenant']==cfg['GOVERNANCE_POLICY']['owner']
    assert 'evaluation' not in cfg['GOVERNANCE_POLICY']
    assert manifest['execution_permissions'] is False and manifest['approvals']==[] and manifest['chat'] is None
    assert cfg['OPENAI_COMPATIBLE_API_KEY'] is None
    decision=json.loads((out/'financial/decision.json').read_bytes())
    assert 'pricing_applicable' not in decision and 'tariff_reference' not in decision
    assert decision['pricing_basis']['settlement_label']=='PROSPECTIVE_ESTIMATE_NOT_INVOICE'
    assert decision['other_allocations']=='0.10' and decision['aggregate_allowance']=='5'
    assert decision['unresolved_historical_difference']=='0.000381017280900446'
    bounds=json.loads((out/'financial/bounds.json').read_bytes())
    assert Decimal(bounds['capacity_max'])==Decimal('0.30916875') and Decimal(bounds['model_margin'])==Decimal('0.19083125')
    assert bounds['intended_calls']==5 and bounds['capacity_calls']==7 and bounds['capacity_tokens']==194800
    assert Decimal(bounds['total_ceiling'])==Decimal('0.715')
    assert {text.split()[0] for text in s.prompts if 'genuine approval reference' in text} == {
        'DECISION_L','RUNTIME_TRUST','provider','streamlit','tls-pair','CLOSURE'}
    for path,(data,info) in s.before.items():
        assert path.read_bytes()==data
        assert path.stat().st_mtime_ns==info.st_mtime_ns
    for data in s.payloads.values():
        assert all(data not in f.read_bytes() for f in out.rglob('*') if f.is_file())
    assert not list(out.rglob('*.sqlite')) and not list(out.rglob('*.jwt')) and not list(out.rglob('runtime.lock'))
    assert capsys.readouterr().out==''


@pytest.mark.parametrize('label',['DECISION_L','RUNTIME_TRUST','provider','streamlit','tls-pair','CLOSURE'])
def test_independent_checkpoint_cannot_approve_itself(session,label):
    def reject(text):
        if text.startswith(label+' independently accepted'): return 'unreviewed'
        return session.prompt(text)
    with pytest.raises(ValueError): run(session,prompt=reject)
    assert not (Path(session.mapping['output'])/'review-CLOSURE.json').exists() or label=='CLOSURE'


def test_effective_runtime_values_are_reviewable_before_runtime_acceptance(session,capsys):
    s=session
    observed=[]
    def review(text):
        if text.startswith('RUNTIME_TRUST independently accepted'):
            output=Path(s.mapping['output'])
            candidate_path=output/'review-RUNTIME_TRUST.json'
            record=json.loads(candidate_path.read_bytes())
            candidates=record['runtime_candidates']
            cfg=candidates['configuration.json'];manifest=candidates['manifest.json']
            assert cfg['DEPLOYMENT_ENV']=='production' and cfg['API_AUTH_MODE']=='oidc_jwt'
            assert cfg['OPENAI_COMPATIBLE_API_KEY'] is None
            assert cfg['GOVERNANCE_POLICY']['owner']['monthly_cost']=='0.50'
            assert manifest['execution_permissions'] is False and manifest['approvals']==[] and manifest['chat'] is None
            assert not (output/'runtime').exists()
            assert candidate_path.stat().st_mode & 0o777==0o600
            assert all(sha256(s.fin.encoded(value)).hexdigest()==record['runtime'][name]
                       for name,value in candidates.items())
            observed.append(candidates)
        return s.prompt(text)
    assert run(s,prompt=review)['DISABLED_RUNTIME_READBACK']
    assert len(observed)==1
    output=Path(s.mapping['output'])
    assert all(json.loads((output/'runtime'/name).read_bytes())==value for name,value in observed[0].items())
    assert capsys.readouterr().out==''


@pytest.mark.parametrize('declared',['0','0.004','0.005'])
def test_current_ledger_expenditure_is_validated_before_decision_l(session,declared):
    import sqlite3
    s=session
    # Another tenant's expenditure is absent from this owner's seven-call forecast,
    # but must still be covered by the declared aggregate exposure.
    with sqlite3.connect(s.mapping['history']['governance']) as db:
        db.execute('UPDATE reservations SET created=?, tenant=? WHERE rowid=1',
                   (NOW.timestamp()-1,'00000000-0000-0000-0000-000000000099'))
    s.mapping['finance']['current_period_exposure']=declared;s.persist()
    if declared=='0':
        with pytest.raises(ValueError):run(s)
        assert not any('DECISION_L independently accepted' in text for text in s.prompts)
        assert not (Path(s.mapping['output'])/'financial').exists()
    else:
        assert run(s)['DISABLED_RUNTIME_READBACK']
        proposal=json.loads((Path(s.mapping['output'])/'review-DECISION_L.json').read_bytes())
        assert Decimal(proposal['financial_bounds']['local_current_period_settled'])==Decimal('0.004')
        assert Decimal(proposal['financial_bounds']['declared_current_period_exposure'])==Decimal(declared)
        assert proposal['catalog']['operator_approved'] is False


def test_separate_custodian_coordinator_accepts_minimal_external_ciphertext_mapping(session):
    s=session
    for kind,entry in list(s.mapping['credentials'].items()):
        descriptor=s.driver.credential(s.old,s.fin,s.receiver,kind,entry,s.prompt,lambda:None)
        output=Path(entry['output'])
        external=s.base/'inputs'/(kind+'-approved.gpg')
        external.write_bytes((output/'ciphertext.gpg').read_bytes());external.chmod(0o600)
        s.mapping['credentials'][kind]=dict(output=str(output),ciphertext=str(external),
            accepted_descriptor_sha256=sha256(s.fin.encoded(descriptor)).hexdigest())
    s.mapping['credential_custody']='separate_custodians';s.persist()
    assert run(s)['INDEPENDENT_CHECKPOINTS_COMPLETED']


@pytest.mark.parametrize('fault',['inside_artifact_output','missing_ciphertext'])
def test_separate_custodian_external_ciphertext_requirement_preserves_isolation(session,fault):
    s=session
    s.mapping['credential_custody']='separate_custodians'
    for entry in s.mapping['credentials'].values():
        entry['accepted_descriptor_sha256']='a'*64
        if fault=='inside_artifact_output':entry['ciphertext']=str(Path(entry['output'])/'ciphertext.gpg')
        # Without ciphertext, even a producer plaintext path cannot substitute.
    with pytest.raises(ValueError):s.driver.locations(s.mapping,s.control)
    assert not Path(s.mapping['output']).exists()


@pytest.mark.parametrize('field,value',[
    ('uncertain_exposure','0.001'),('other_allocations','4.5'),('known_history_reserve','0'),
    ('exclusive_use_confirmed',False),('known_material_change',True),('current_period_exposure','-1')])
def test_budget_uncertainty_and_aggregate_boundaries(session,field,value):
    session.mapping['finance'][field]=value;session.persist()
    with pytest.raises(ValueError): run(session)
    assert not (Path(session.mapping['output'])/'financial/pricing.json').exists()


@pytest.mark.parametrize('change',[
    {'usd_input':'0.01'}, {'uncertainty_fraction':'0.01'}, {'eur_per_usd':'0.5'},
    {'known_material_change':True}, {'valid_until':'2026-11-30T00:00:00Z'},
    {'settlement_label':'VERIFIED_INVOICE'}, {'source_reference':''}, {'category':'Batch'},
])
def test_prospective_catalog_rejects_false_or_underfunded_basis(session,change):
    proposal=session.driver.budget(session.fin,session.mapping['finance'],NOW)
    basis=proposal['decision']['pricing_basis'];basis.update(change)
    catalog=session.fin.PricingCatalog.model_validate(dict(proposal['catalog'],operator_approved=True))
    with pytest.raises(ValueError): session.fin.validate_pricing_basis(catalog,proposal['decision'],NOW)


def test_prospective_estimate_cannot_use_invoice_flag(session):
    proposal=session.driver.budget(session.fin,session.mapping['finance'],NOW)
    proposal['decision']['pricing_applicable']=True
    catalog=session.fin.PricingCatalog.model_validate(dict(proposal['catalog'],operator_approved=True))
    with pytest.raises(ValueError): session.fin.validate_pricing_basis(catalog,proposal['decision'],NOW)


def test_later_failure_preserves_completed_finance_and_plan_then_reuses(session):
    s=session
    def stop(text):
        if text.startswith('RUNTIME_TRUST independently accepted'): raise KeyboardInterrupt('private-value')
        return s.prompt(text)
    with pytest.raises(KeyboardInterrupt): run(s,prompt=stop)
    out=Path(s.mapping['output'])
    preserved={p:(p.read_bytes(),p.stat().st_mtime_ns) for p in (out/'financial').iterdir()}
    preserved[out/'plan.json']=((out/'plan.json').read_bytes(),(out/'plan.json').stat().st_mtime_ns)
    assert run(s,utc_clock=lambda:NOW+timedelta(seconds=30))['DISABLED_RUNTIME_READBACK']
    assert all(p.read_bytes()==data and p.stat().st_mtime_ns==mtime for p,(data,mtime) in preserved.items())


def test_partial_runtime_is_preserved_without_reinitialization(session,monkeypatch):
    s=session
    original=s.runtime.publish_prepared_set
    def fail(destination,payloads,**kwargs):
        if kwargs['kind']=='runtime':
            s.old.private_write(s.fin,destination,'.wp2-runtime.pending',b'partial')
            raise OSError('sensitive-path')
        return original(destination,payloads,**kwargs)
    monkeypatch.setattr(s.runtime,'publish_prepared_set',fail)
    with pytest.raises(OSError):run(s)
    marker=Path(s.mapping['output'])/'runtime/.wp2-runtime.pending'
    assert marker.read_bytes()==b'partial'
    monkeypatch.setattr(s.runtime,'publish_prepared_set',original)
    with pytest.raises(ValueError):run(s)
    assert marker.read_bytes()==b'partial'


def test_isolation_precedes_all_application_imports_and_protected_reads(driver,monkeypatch):
    old=driver.legacy();monkeypatch.setattr(old,'clean_environment',lambda:None)
    monkeypatch.setattr(driver,'legacy',lambda:old)
    monkeypatch.setattr(driver,'tools',lambda:pytest.fail('imported before isolation'))
    answers=iter([driver.code_identity(),driver.CONFIRM])
    def fail():raise PermissionError('synthetic-isolation-failure')
    with pytest.raises(PermissionError):driver.execute(prompt=lambda _:next(answers),isolate=fail,verify_baseline=lambda:None)


def test_failure_main_prints_only_fixed_actionable_status(driver,monkeypatch,capsys):
    monkeypatch.setattr(driver.os,'geteuid',lambda:10001)
    monkeypatch.setattr(driver.sys.stdin,'isatty',lambda:True)
    monkeypatch.setattr(driver.sys.stderr,'isatty',lambda:True)
    def fail(**kwargs):
        driver.STAGE='CREDENTIALS'
        raise ValueError('PRIVATE_SECRET_AND_PATH')
    monkeypatch.setattr(driver,'execute',fail)
    assert driver.main()==1
    result=json.loads(capsys.readouterr().out)
    assert result['STOP_STAGE']=='CREDENTIALS' and result['PARTIAL_OUTPUTS_PRESERVED']
    assert 'PRIVATE_SECRET' not in json.dumps(result) and result['RETRY_AUTHORIZED'] is False


@pytest.fixture
def baseline_git(driver,monkeypatch):
    """Exercise the real validator with Git output independent of the checkout."""
    old=driver.legacy()
    responses={
        ('branch','--show-current'):b'master\n',
        ('rev-parse','HEAD'):old.HEAD.encode()+b'\n',
        ('diff','--cached','--name-only'):b'',
        ('status','--porcelain','--untracked-files=all'):
            b' M scripts/phase19_wp23_part1.py\n?? scripts/phase19_wp2_prepare.py\n',
    }
    calls=[]
    pipe,devnull=old.subprocess.PIPE,old.subprocess.DEVNULL
    def git(argv,**kwargs):
        assert argv[0]=='git'
        assert kwargs==dict(cwd=old.ROOT,check=True,stdout=pipe,stderr=devnull,timeout=10)
        args=tuple(argv[1:])
        assert args in responses
        calls.append(args)
        return SimpleNamespace(stdout=responses[args])
    # Replace only this loaded module's transport, not global subprocess.run.
    monkeypatch.setattr(old,'subprocess',SimpleNamespace(run=git,PIPE=pipe,DEVNULL=devnull))
    return SimpleNamespace(old=old,responses=responses,calls=calls)


def test_new_committed_baseline_and_exact_review_integrity(driver,baseline_git,monkeypatch):
    old=baseline_git.old
    assert old.HEAD==driver.BASELINE=='cc17bd846dc2d3b31a4d0842e36a1cf620b1cc2c'
    old.baseline()
    assert baseline_git.calls==list(baseline_git.responses)
    before=driver.code_identity()
    monkeypatch.setattr(driver,'CODE_FILES',driver.CODE_FILES+('config/settings.py',))
    assert driver.code_identity()!=before


def test_clean_historical_baseline_is_accepted(baseline_git):
    baseline_git.responses[('status','--porcelain','--untracked-files=all')]=b''
    baseline_git.old.baseline()
    assert baseline_git.calls==list(baseline_git.responses)


@pytest.mark.parametrize(('command','response'),[
    (('branch','--show-current'),b'feature/synthetic\n'),
    (('rev-parse','HEAD'),b'0'*40+b'\n'),
    (('diff','--cached','--name-only'),b'scripts/phase19_wp2_prepare.py\n'),
    (('status','--porcelain','--untracked-files=all'),b' M unauthorized.py\n'),
    (('status','--porcelain','--untracked-files=all'),b'?? unauthorized.py\n'),
    (('status','--porcelain','--untracked-files=all'),b' D scripts/phase19_wp2_prepare.py\n'),
],ids=['wrong-branch','wrong-head','staged-allowed-file','unauthorized-modified',
       'unauthorized-untracked','deleted-allowed-file'])
def test_historical_baseline_rejects_unreviewed_git_state(baseline_git,command,response):
    baseline_git.responses[command]=response
    with pytest.raises(ValueError,match='part1 stopped'):
        baseline_git.old.baseline()
    assert command in baseline_git.calls


def test_exact_review_identity_detects_file_byte_changes(driver,monkeypatch,tmp_path):
    for name in driver.CODE_FILES:
        destination=tmp_path/name
        destination.parent.mkdir(parents=True,exist_ok=True)
        destination.write_bytes((ROOT/name).read_bytes())
    before=driver.code_identity()
    monkeypatch.setattr(driver,'ROOT',tmp_path)
    assert driver.code_identity()==before
    changed=tmp_path/driver.CODE_FILES[0]
    original=changed.read_bytes()
    changed.write_bytes(bytes([original[0]^1])+original[1:])
    assert driver.code_identity()!=before
    changed.write_bytes(original)
    assert driver.code_identity()==before


def test_real_credential_crypto_and_receiver_contract(session,monkeypatch):
    s=session
    if not Path('/usr/bin/gpg').exists(): pytest.skip('GPG absent in app-only image; host covers real encryption')
    monkeypatch.setattr(s.driver,'crypt',s.real_crypt)
    monkeypatch.setattr(s.receiver,'passphrase',lambda:b'synthetic-unit-phrase\n')
    for kind,entry in s.mapping['credentials'].items():
        value=s.driver.credential(s.old,s.fin,s.receiver,kind,entry,s.prompt,lambda:None)
        assert value['plaintext_sha256']==sha256(s.payloads[kind]).hexdigest()
        ciphertext=(Path(entry['output'])/'ciphertext.gpg').read_bytes()
        assert ciphertext!=s.payloads[kind] and b'SYNTHETIC-CIPHER:' not in ciphertext
        assert not any(s.payloads[kind] in p.read_bytes() for p in Path(entry['output']).rglob('*') if p.is_file())
        original=Path(entry['output'])/'ciphertext.gpg'
        before=original.stat()
        entry.pop('plaintext');entry['ciphertext']=str(original)
        entry['output']=str(s.base/(kind+'-reused-custody'))
        reused=s.driver.credential(s.old,s.fin,s.receiver,kind,entry,s.prompt,lambda:None)
        assert reused['ciphertext_sha256']==sha256(ciphertext).hexdigest()
        assert original.read_bytes()==ciphertext and original.stat().st_mtime_ns==before.st_mtime_ns
        assert not (Path(entry['output'])/'ciphertext.gpg').exists()


def test_quiescent_obligations_are_checked_before_decision_checkpoint(session):
    import sqlite3
    s=session
    with sqlite3.connect(s.mapping['history']['governance']) as db:
        db.execute("UPDATE reservations SET state='UNKNOWN' WHERE rowid=1")
    with pytest.raises(ValueError):run(s)
    assert not any('DECISION_L' in text for text in s.prompts)


@pytest.mark.parametrize('fault',['model','quota','change_review','headroom'])
def test_target_and_capacity_fail_before_financial_acceptance(session,fault):
    s=session
    if fault in {'model','quota'}:
        path=Path(s.mapping['management']['file'])
        data=json.loads(path.read_bytes());page=data['deployment']['pages'][0]
        if fault=='model':page['response']['properties']['model']['name']='other-model'
        else:page['response']['properties']['rateLimits'].append(dict(key='token',count=1,renewalPeriod=60))
        page['original_cli_json']=json.dumps(page['response'])
        path.write_bytes(raw(data))
    elif fault=='change_review':
        s.mapping['finance']['deployment_and_quota_unchanged']=False;s.persist()
    else:
        import sqlite3
        with sqlite3.connect(s.mapping['history']['governance']) as db:
            db.execute('UPDATE reservations SET created=? WHERE rowid=1',(NOW.timestamp()-1,))
    with pytest.raises(Exception):run(s)
    assert not any('DECISION_L independently accepted' in text for text in s.prompts)


def test_equivalent_quota_intervals_and_unrelated_sku_metadata_are_reusable(session):
    path=Path(session.mapping['management']['file'])
    data=json.loads(path.read_bytes());page=data['deployment']['pages'][0]
    page['response']['sku']['tier']='Standard'
    page['response']['properties']['rateLimits']=[dict(key='request',count=60,renewalPeriod=120)]
    page['original_cli_json']=json.dumps(page['response']);path.write_bytes(raw(data))
    assert run(session)['MANAGEMENT_REUSED_AS_OF']


def test_outputs_cannot_cross_custody_domains_or_inputs(session):
    s=session
    s.mapping['credentials']['provider']['output']=s.mapping['output']
    s.persist()
    with pytest.raises(ValueError):run(s)
    assert not Path(s.mapping['output']).exists()


def test_artifact_mode_reads_only_its_custody_mapping(session,monkeypatch):
    s=session
    s.mapping.clear()
    s.mapping.update(version='phase19-wp2-inputs/1',credentials={'provider':{
        'output':str(s.base/'provider-only'), 'plaintext':str(s.base/'inputs/provider-plaintext'),
        'metadata':str(s.base/'inputs/provider-metadata.json')}})
    s.persist()
    monkeypatch.setattr(s.fin,'inspect_history',lambda *a,**k:pytest.fail('crossed custody'))
    assert run(s,artifact='provider')['WP2_STATUS']=='ARTIFACT_PREPARED_REQUIRES_COORDINATOR_READBACK'
    assert not (s.base/'consolidated').exists()


def test_unapproved_code_identity_prevents_isolation_and_private_reads(driver,monkeypatch):
    old=driver.legacy();monkeypatch.setattr(old,'clean_environment',lambda:None)
    monkeypatch.setattr(driver,'legacy',lambda:old)
    with pytest.raises(ValueError):
        driver.execute(prompt=lambda _: 'unreviewed',verify_baseline=lambda:None,
                       isolate=lambda:pytest.fail('proceeded past unapproved code'))


def test_consolidated_window_is_bounded_without_observation_expiry(procedure):
    elapsed=[0.0]
    clock=lambda:NOW+timedelta(seconds=elapsed[0])
    check=procedure.timer(NOW,NOW+timedelta(minutes=90),utc_clock=clock,
                          monotonic_clock=lambda:elapsed[0],max_seconds=5400)
    elapsed[0]=5399;check()
    elapsed[0]=5400
    with pytest.raises(ValueError):check()


def test_pure_preparation_never_constructs_runtime_or_acquires_management(session,monkeypatch):
    import deployment.phase19.runtime as runtime
    import governance.ledger as ledger
    from tests.unit.test_phase19_financial_preparation import production_admission_sql
    schema=production_admission_sql()
    def forbidden(*args,**kwargs): pytest.fail('production lifecycle/transport invoked')
    monkeypatch.setattr(runtime,'SecurityRuntime',forbidden)
    monkeypatch.setattr(runtime,'_create_inference_provider',forbidden)
    monkeypatch.setattr(ledger.GovernanceLedger,'__init__',forbidden)
    monkeypatch.setattr(session.fin.SQLiteInferenceAdmission,'__init__',forbidden)
    monkeypatch.setattr(session.old,'arm_get',forbidden)
    # The schema reader inspects the actual producer source; replacing that method
    # would change its inspect source, so retain the source-only extractor separately.
    monkeypatch.setattr(session.fin,'admission_schema',lambda:schema)
    assert run(session)['DISABLED_RUNTIME_READBACK']


def test_closure_detects_changed_financial_readback(session):
    def tamper(text):
        result=session.prompt(text)
        if text.startswith('CLOSURE genuine approval reference'):
            path=Path(session.mapping['output'])/'financial/pricing.json'
            path.write_bytes(b'{"changed":"private"}')
        return result
    with pytest.raises(ValueError):run(session,prompt=tamper)
    assert not (Path(session.mapping['output'])/'closure.json').exists()


def test_real_hidden_terminal_coordinator_with_separate_custodians(session,boundary):
    """Real CLI/kernel/fs guards; only Git and prepared ciphertext are synthetic."""
    if os.environ.get('PHASE19_FINANCE_TEST_REAL_FS')!='1':
        pytest.skip('real private-directory/TTY guards require dedicated non-root container')
    import pty
    import select
    import sys
    import time
    s=session
    for kind,entry in s.mapping['credentials'].items():
        output=Path(entry['output']);s.driver.mkdir(s.fin,output)
        ciphertext=b'SYNTHETIC-CUSTODIAN-CIPHERTEXT-'+kind.encode()
        descriptor=dict(version='phase19-transfer/1',artifact=kind,approval_reference='SYNTHETIC-CUSTODIAN-ACCEPTED',
            ciphertext_bytes=len(ciphertext),ciphertext_sha256=sha256(ciphertext).hexdigest(),
            plaintext_bytes=len(s.payloads[kind]),plaintext_sha256=sha256(s.payloads[kind]).hexdigest(),
            **json.loads(Path(entry['metadata']).read_bytes())['extra'])
        # Isolated coordinator consumes already accepted metadata only. Real
        # encryption/decryption/TLS/native TOML are tested separately on the host.
        s.receiver.descriptor(s.fin.encoded(descriptor),kind)
        cipher=boundary/'inputs'/(kind+'-prepared.gpg')
        cipher.write_bytes(ciphertext);cipher.chmod(0o600)
        s.old.private_write(s.fin,output,'descriptor.json',s.fin.encoded(descriptor))
        entry.pop('plaintext');entry['ciphertext']=str(cipher)
        entry['accepted_descriptor_sha256']=sha256(s.fin.encoded(descriptor)).hexdigest()
    s.mapping['credential_custody']='separate_custodians';s.persist()
    bindir=Path('/synthetic-bin')/boundary.name;bindir.mkdir(mode=0o700)
    git=bindir/'git'
    git.write_text('#!'+sys.executable+'\nimport sys\na=sys.argv[1:]\n'
        'if a==["branch","--show-current"]: print("master")\n'
        'elif a==["rev-parse","HEAD"]: print('+repr(s.driver.BASELINE)+')\n'
        'elif a in (["diff","--cached","--name-only"],["status","--porcelain","--untracked-files=all"]): pass\n'
        'else: raise SystemExit(2)\n');git.chmod(0o700)
    import subprocess
    env=dict(os.environ,PATH=str(bindir)+':'+os.environ.get('PATH','/usr/local/bin:/usr/bin:/bin'))
    public_check=subprocess.run([sys.executable,'-I','-B','-c',
        'import runpy,sys; m=runpy.run_path(sys.argv[1]); m["legacy"]().baseline(); print(m["code_identity"]())',
        str(ROOT/'scripts/phase19_wp2_prepare.py')],env=env,capture_output=True,timeout=10)
    assert public_check.returncode==0,public_check.stderr.decode()
    pid,fd=pty.fork()
    if pid==0:
        env=dict(os.environ,PATH=str(bindir)+':'+os.environ.get('PATH','/usr/local/bin:/usr/bin:/bin'))
        os.execve(sys.executable,[sys.executable,'-I','-B',str(ROOT/'scripts/phase19_wp2_prepare.py')],env)
    transcript=bytearray();pending=bytearray();deadline=time.monotonic()+60
    try:
        while time.monotonic()<deadline:
            ready,_,_=select.select([fd],[],[],0.1)
            if not ready:continue
            try:chunk=os.read(fd,65536)
            except OSError:break
            if not chunk:break
            transcript.extend(chunk);pending.extend(chunk)
            assert len(transcript)<131072
            if pending.endswith(b': '):
                # Same fixed prompt/checkpoint protocol as the function rehearsal.
                answer=s.prompt(pending.decode().lstrip('\r\n'))
                os.write(fd,answer.encode()+b'\n');pending.clear()
        else:pytest.fail('consolidated terminal completion deadline')
        _,status=os.waitpid(pid,0)
        assert os.waitstatus_to_exitcode(status)==0,transcript.decode()
    finally:
        os.close(fd)
        try:os.kill(pid,9)
        except ProcessLookupError:pass
    output=transcript.decode()
    result=json.loads(next(line[line.index('{'):] for line in reversed(output.splitlines()) if '{' in line))
    assert result['WP2_STATUS']=='PREPARED_REQUIRES_AUTHORIZED_WP3'
    assert result['REAL_PROVIDER_REQUESTS']==result['MANAGEMENT_QUERIES']==0
    assert not result['PAID_INFERENCE_AUTHORIZED']
    assert (Path(s.mapping['output'])/'closure.json').exists()
    assert str(s.control) not in output and s.mapping['accepted_enrollment'][2] not in output
    assert sha256(s.control.read_bytes()).hexdigest() not in output
    assert all(path.read_bytes()==data for path,(data,_) in s.before.items())
