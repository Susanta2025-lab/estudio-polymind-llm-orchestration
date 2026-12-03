"""Operator-only offline WP2 handoff. Codex uses synthetic inputs exclusively.

No account transport, runtime construction, authority initialization or signing.
Code/input review and every human decision remain explicit private checkpoints.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal, localcontext
from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import re
import sys
import time
from types import ModuleType, SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
BASELINE = 'cc17bd846dc2d3b31a4d0842e36a1cf620b1cc2c'
CODE_FILES = (
    'scripts/phase19_wp2_prepare.py', 'scripts/phase19_wp23_part1.py',
    'docs/operations/phase_19_owner_bound_source_approval_preparation.md',
    'docs/operations/phase_19_financial_preparation.md',
    'docs/operations/phase_19_protected_configuration_preparation.md',
    'maintenance/phase19/credential_receiver.py', 'docker-compose.phase19.yml',
)
CONFIRM = 'AUTHORIZE CONSOLIDATED OFFLINE WP2 PREPARATION ONLY'
STAGE = 'PRECHECK'
ARTIFACT = None
HINTS = {
    'PRECHECK': 'CHECK_EXACT_REVIEWED_CODE_BASELINE_AND_PRIVATE_TERMINAL',
    'INPUTS': 'CHECK_APPROVED_INPUT_MAPPING_REFERENCE_PERMISSIONS_AND_DEADLINE',
    'CONTINUITY': 'CHECK_EXISTING_REFERENCES_OWNER_AND_CURRENT_OBLIGATIONS',
    'PLAN': 'PRESERVE_OBJECTS_CHECK_PLAN_INPUTS_NO_RESET',
    'DECISION_L': 'REVIEW_PRIVATE_PROPOSAL_OR_OBTAIN_GENUINE_FINANCIAL_ACCEPTANCE',
    'RUNTIME_TRUST': 'CHECK_PUBLIC_TRUST_REVOCATION_COMPLETENESS_AND_EFFECTIVE_SETTINGS',
    'CREDENTIALS': 'USE_ARTIFACT_CUSTODIAN_ACCEPTANCE_CHECK_CIPHERTEXT_DESCRIPTOR_AND_PASSPHRASE',
    'READBACK': 'PRESERVE_OUTPUTS_RECONCILE_PARTIAL_SET_OR_CHANGED_INPUT_NO_OVERWRITE',
}


def require(value):
    if not value:
        raise ValueError('WP2 preparation unavailable')


def load_file(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def legacy():
    return load_file('wp2_existing_driver', ROOT / 'scripts/phase19_wp23_part1.py')


def code_identity():
    # Exact executable/documented procedures, bound to the reviewed Git baseline.
    from hashlib import sha256
    entries = [(name, sha256((ROOT / name).read_bytes()).hexdigest()) for name in CODE_FILES]
    return sha256(json.dumps([BASELINE, entries], separators=(',', ':')).encode()).hexdigest()


def tools():
    old = legacy()
    source, fin = old.load_procedures()
    runtime = ModuleType('wp2_runtime_procedure')
    text = (ROOT / CODE_FILES[4]).read_text()
    for block in text.split('```python\n')[1:]:
        exec(compile(block.split('```', 1)[0], CODE_FILES[4], 'exec'), runtime.__dict__)
    receiver = load_file('wp2_credential_receiver', ROOT / CODE_FILES[5])
    return old, source, fin, runtime, receiver


def mkdir(fin, path):
    path = Path(path)
    with fin.directory(path.parent) as parent:
        if path.name not in os.listdir(parent):
            os.mkdir(path.name, 0o700, dir_fd=parent)
            os.fsync(parent)
    with fin.directory(path):
        pass


def write_once(old, fin, directory, name, data):
    """Idempotent exact readback, never replace or repair a partial file."""
    with fin.directory(directory) as parent:
        exists = name in os.listdir(parent)
    if exists:
        require(fin.read_private(Path(directory) / name, limit=262144) == data)
    else:
        old.private_write(fin, directory, name, data)


def accept(old, fin, output, label, value, prompt, check):
    """Private review file is a candidate, not an acceptance or trust register."""
    data = fin.encoded(value)
    write_once(old, fin, output, 'review-' + label + '.json', data)
    check()
    # Reviewer supplies the exact fingerprint from separately reviewed custody.
    require(prompt(label + ' independently accepted review SHA-256 (hidden): ') == sha256(data).hexdigest())
    reference = prompt(label + ' genuine approval reference (hidden): ')
    require(re.fullmatch(r'[A-Za-z0-9_-]{1,128}', reference) is not None)
    require(prompt('Type ACCEPT AND PUBLISH ' + label + ' after the required independent review: ')
            == 'ACCEPT AND PUBLISH ' + label)
    check()
    return reference


def budget(fin, values, now):
    """Return a proposal only. The catalog cannot validate until Decision L."""
    from governance.ledger import Price, QuotaPolicy
    effective = now.replace(hour=0, minute=0, second=0, microsecond=0)
    basis = dict(mode='conservative_prospective_estimate', currency='USD', price_unit=1000000,
        model='gpt-5.4-mini', category='GlobalStandard', usd_input='0.75', usd_output='4.50',
        eur_per_usd='1.10', uncertainty_fraction='0.25',
        source_url=values['source_url'], source_reference=values['source_reference'],
        conversion_justification='Budget assumption 1.10 EUR/USD exceeds retained 0.897706360249562; '
            'additional 25% price allowance; not an invoice exchange rate.',
        valid_from=effective.isoformat(), valid_until=(effective + timedelta(days=7)).isoformat(),
        known_material_change=values['known_material_change'],
        change_conditions='Stop on model/category/price/terms/FX-bound change, loss of coordinated '
            'exclusive use, unknown liability, or expiry; reprice before further use.',
        settlement_label='PROSPECTIVE_ESTIMATE_NOT_INVOICE')
    with localcontext() as ctx:
        ctx.prec = 60
        factor = Decimal(basis['eur_per_usd']) * (1 + Decimal(basis['uncertainty_fraction']))
        price = Price(provider='openai_compatible', model=fin.MODEL, price_unit=1000000,
                      input_price=str(Decimal('0.75') * factor), output_price=str(Decimal('4.50') * factor))
        capacity = 6 * price.cost(24800, 3000) + price.cost(25000, 3000)
        limits = dict(requests_per_window=7, window_seconds=86400, interactive_concurrent=1,
            background_concurrent=1, reserved_tokens=28000, daily_tokens=194800,
            monthly_tokens=194800, monthly_cost='0.50')
        policy = QuotaPolicy(version='phase19-prospective/1', owner=limits, tenant=limits)
        reserve = fin.money(values['known_history_reserve'])
        require(reserve >= Decimal('0.09700345616948707'))
        spent = fin.money(values['current_period_exposure'])
        other = fin.money(values['other_allocations']) + reserve
        require(fin.money(values['uncertain_exposure']) == 0 and spent + other + Decimal('0.715') <= 5)
    catalog = dict(version='phase19-prospective-eur/1', currency='EUR',
        effective_date=effective.date().isoformat(), operator_approved=False,
        prices=[price.model_dump(mode='json')])
    decision = dict(purpose='preparation_only_not_A4', period=now.strftime('%Y-%m'),
        pricing_basis=basis, exclusive_use_confirmed=values['exclusive_use_confirmed'],
        history_reference=values['history_reference'], model_allocation='0.50', aggregate_allowance='5',
        uncertain_exposure='0', other_allocations=str(other), current_period_exposure=str(spent),
        known_history_reserve=str(reserve), unresolved_historical_difference='0.000381017280900446',
        tax_fraction='0.23', network_allowance='0.10', fixed_allowance='0', total_ceiling='0.715',
        infrastructure='EXCLUDED_REQUIRES_SEPARATE_A1_AUTHORITY',
        tax_basis='Conservative 23% budgeting allowance, not a tax determination')
    require(decision['exclusive_use_confirmed'] is True and basis['known_material_change'] is False
            and values['deployment_and_quota_unchanged'] is True and bool(decision['history_reference']))
    return dict(catalog=catalog, policy=policy.model_dump(mode='json'), decision=decision,
                capacity_max=str(capacity), intended_max=str(4 * price.cost(24800,3000) + price.cost(25000,3000)))


def preview_forecast(fin, source, proposal, history, enrollment, plan, admission,
                     provider_key, chat, now, check):
    """Run the same financial checks as publication, with unapproved draft prices."""
    from governance.ledger import Price
    price=Price.model_validate(proposal['catalog']['prices'][0])
    def selected(provider,model):
        require((provider,model)==(price.provider,price.model))
        return price
    require(proposal['catalog']['operator_approved'] is False)
    draft=SimpleNamespace(price=selected,version=proposal['catalog']['version'],currency=proposal['catalog']['currency'],
                          effective_date=proposal['catalog']['effective_date'])
    policy=fin.QuotaPolicy.model_validate(proposal['policy'])
    catalog_raw=fin.encoded(proposal['catalog'])
    decision=dict(proposal['decision'],catalog_sha256=sha256(catalog_raw).hexdigest())
    continuity,bounds=fin.financial_checks(source,catalog_raw=catalog_raw,catalog=draft,
        policy=policy,admission=admission,chat=chat,provider_key=provider_key,history=history,
        enrollment=enrollment,plan=plan,decision=decision,now=now,check=check)
    return dict(forecast=bounds['forecast'],owner_headroom=bounds['effective_owner_headroom'],
        tenant_headroom=bounds['effective_tenant_headroom'],financial_bounds=bounds,continuity=continuity)


def assemble(fin, runtime, enrollment, approval, managed, planning, payloads, key, overrides):
    from deployment.phase19.identity_bootstrap.core import settings as oidc_settings
    from documents.digestion.managed import ManagedSynthesisInference
    from config.settings import Settings
    # Production's inert defaults are materialized once, without reading environment/dotenv.
    values = Settings.model_construct().model_dump(mode='json')
    require(type(overrides) is dict and set(overrides) <= {
        'INFERENCE_CONNECT_TIMEOUT', 'INFERENCE_READ_TIMEOUT', 'OPENAI_COMPATIBLE_CONNECT_TIMEOUT',
        'OPENAI_COMPATIBLE_READ_TIMEOUT', 'REQUEST_TIMEOUT', 'MEMORY_HISTORY', 'MEMORY_TTL',
        'MEMORY_CONNECT_TIMEOUT', 'MEMORY_OPERATION_TIMEOUT', 'VECTOR_STORE_TIMEOUT', 'CORPUS_VERSION'})
    values.update(overrides)
    values.update(DEPLOYMENT_ENV='production', DOCUMENTS_PROFILE='legacy', API_AUTH_MODE='oidc_jwt',
        API_AUTH_ENABLED=False, API_AUTH_TOKEN=None, API_DOCS_ENABLED=False,
        OIDC_CONFIGURATION=oidc_settings().model_dump(mode='json'), GOVERNANCE_ENABLED=True,
        GOVERNANCE_PRICING=json.loads(payloads['pricing.json']), GOVERNANCE_POLICY=json.loads(payloads['quota.json']),
        GOVERNANCE_PROVIDER_POLICY=json.loads(payloads['admission.json']), GOVERNANCE_PROVIDER_KEY=key,
        SECURITY_AUTHORITY_PATH='/state/private/security.sqlite', GOVERNANCE_AUTHORITY_PATH='/state/private/governance.sqlite',
        GOVERNANCE_PROVIDER_PATH='/state/private/admission.sqlite', INFERENCE_PROVIDER='openai_compatible',
        OPENAI_COMPATIBLE_BASE_URL=runtime.ENDPOINT, OPENAI_COMPATIBLE_AUTHENTICATION_HEADER='api-key',
        OPENAI_COMPATIBLE_API_KEY=None, OPENAI_COMPATIBLE_API_KEY_FILE='/run/secrets/provider',
        OPENAI_COMPATIBLE_MODEL_MAP={role:fin.MODEL for role in runtime.ROLES},
        OPENAI_COMPATIBLE_GENERATION_PARAMETERS={}, PROVIDER_READINESS_RETRIES=0,
        OPENAI_COMPATIBLE_READ_TIMEOUT=overrides.get('OPENAI_COMPATIBLE_READ_TIMEOUT',60),
        MEMORY_PROVIDER='redis', REDIS_URL='redis://redis:6379/0', VECTOR_STORE_PROVIDER='chroma_http',
        VECTOR_STORE_HOST='chroma', VECTOR_STORE_PORT=8000, VECTOR_STORE_SSL=False,
        VECTOR_STORE_COLLECTION='phase19', MODEL_OFFLINE_MODE=True, MODEL_ARTIFACT_DIR='/opt/polymind/models')
    class ModelOnly:
        name = 'openai_compatible'
        def model_id(self, role): return fin.MODEL
        def execute(self, *args, **kwargs): raise ValueError('dispatch forbidden')
    planning = ManagedSynthesisInference(ModelOnly(), managed, None).profile(planning)
    analysis = managed.capability.model_copy(update={'version':'gpt54mini-30k/1',
        'structured_output':'json_object','schema_profile':None})
    manifest = runtime.RuntimeManifest(enrollment=tuple(enrollment), sources=(approval,),
        approvals=(), execution_permissions=False, chat=None, managed=managed,
        planning=planning, analysis=analysis)
    return fin.encoded(values), fin.encoded(manifest)


def crypt(receiver, data, home, *, encrypt, passphrase=None):
    """Reuse receiver's bounded subprocess and private TTY, without its root installer."""
    secret = (passphrase or receiver.passphrase)()
    read_fd, write_fd = os.pipe()
    try:
        os.write(write_fd, secret)
        os.close(write_fd)
        write_fd = None
        args = ['/usr/bin/gpg','--no-options','--homedir',str(home),'--batch',
            '--pinentry-mode','loopback','--no-symkey-cache','--no-auto-key-retrieve',
            '--passphrase-fd',str(read_fd)]
        args += ['--cipher-algo','AES256','--symmetric'] if encrypt else ['--decrypt']
        return receiver.bounded(args, data, limit=receiver.MAX_BYTES, pass_fds=(read_fd,))
    finally:
        os.close(read_fd)
        if write_fd is not None: os.close(write_fd)
        receiver.bounded(['/usr/bin/gpgconf','--homedir',str(home),'--kill','all'], limit=1024, timeout=10)


def validate_credential(receiver, payload, descriptor):
    if descriptor['artifact'] == 'streamlit' and sys.version_info < (3, 11):
        # Existing app environment is Python 3.10; the unchanged receiver needs
        # stdlib tomllib. Use the already installed trusted OS Python, no packages.
        code = ('import importlib.util,sys; assert sys.version_info >= (3,11); '
                's=importlib.util.spec_from_file_location("receiver",sys.argv[1]); '
                'm=importlib.util.module_from_spec(s); s.loader.exec_module(m); '
                'm.validate_streamlit(sys.stdin.buffer.read(65537))')
        receiver.bounded([str(Path('/usr/bin/python3').resolve(strict=True)), '-I', '-B',
                          '-c', code, str(ROOT / CODE_FILES[5])],payload,limit=32)
    else:
        receiver.validate(payload,descriptor)


def credential(old, fin, receiver, kind, entry, prompt, check):
    """Each invocation touches only this artifact's authorized custody domain."""
    output = Path(entry['output'])
    mkdir(fin, output)
    inputs = {'metadata':(Path(entry['metadata']),262144)}
    existing = 'ciphertext' in entry
    inputs['ciphertext' if existing else 'plaintext'] = (Path(entry['ciphertext' if existing else 'plaintext']),65536)
    originals, pinned = fin.pin_inputs(inputs, authorized=True, check_time=check)
    metadata = old.decode(originals['metadata'])
    require(type(metadata) is dict and set(metadata) == {'plaintext_sha256','extra'}
            and re.fullmatch('[0-9a-f]{64}',metadata['plaintext_sha256']) is not None)
    require(type(metadata['extra']) is dict and set(metadata['extra']) == {
        'provider':set(), 'streamlit':{'revision'},
        'tls-pair':{'certificate_sha256','ca_pem','crl_pem'}}[kind])
    require(existing or kind != 'streamlit' or metadata['extra'].get('revision') == 'renewed')
    home = output / 'gpg-home'
    mkdir(fin, home)
    secret = None
    def phrase():
        nonlocal secret
        if secret is None: secret=receiver.passphrase()
        return secret  # Reuse only within this one artifact's authorized operation.
    if existing:
        ciphertext = originals['ciphertext']
    else:
        require(sha256(originals['plaintext']).hexdigest() == metadata['plaintext_sha256'])
        prior = output / 'ciphertext.gpg'
        ciphertext = fin.read_private(prior,limit=65536) if prior.exists() else crypt(
            receiver, originals['plaintext'], home, encrypt=True,passphrase=phrase)
        write_once(old,fin,output,'ciphertext.gpg',ciphertext)
    payload = crypt(receiver,ciphertext,home,encrypt=False,passphrase=phrase)
    require(sha256(payload).hexdigest() == metadata['plaintext_sha256'])
    descriptor = dict(version='phase19-transfer/1', artifact=kind,
        approval_reference='PENDING_INDEPENDENT_ACCEPTANCE', ciphertext_bytes=len(ciphertext),
        ciphertext_sha256=sha256(ciphertext).hexdigest(), plaintext_bytes=len(payload),
        plaintext_sha256=sha256(payload).hexdigest(), **metadata['extra'])
    receiver.descriptor(fin.encoded(descriptor),kind)
    validate_credential(receiver,payload,descriptor)
    del payload
    pinned()
    check()
    reference = accept(old,fin,output,kind,descriptor,prompt,pinned)
    descriptor['approval_reference'] = reference
    receiver.descriptor(fin.encoded(descriptor),kind)
    write_once(old,fin,output,'descriptor.json',fin.encoded(descriptor))
    pinned()
    return descriptor


def publish_set(fin, runtime, output, payloads, kind):
    with fin.directory(output) as parent:
        entries = set(os.listdir(parent))
    if entries:
        require(entries == set(payloads))
        require(all(fin.read_private(output/name,limit=262144) == data for name,data in payloads.items()))
    else:
        runtime.publish_prepared_set(output,payloads,kind=kind,authorized=True)


def locations(control, control_path):
    """Explicitly disjoint outputs; no state/secret aggregation across custodians."""
    separate=control['credential_custody']=='separate_custodians'
    require(separate or control['credential_custody']=='single_authorized_custodian')
    outputs=[Path(control['output']),Path(control['financial_reference_output'])]
    outputs += [Path(entry['output']) for entry in control['credentials'].values()]
    inputs=[control_path,Path(control['source_package']),Path(control['fragment']),
        Path(control['source_register']),Path(control['fragment_register']),
        Path(control['management']['file']),Path(control['trust']['file']),Path(control['trust']['reference']),
        Path(control['revocations']['file']),*(Path(p) for p in control['history'].values())]
    for entry in control['credentials'].values():
        if separate:
            require('ciphertext' in entry and 'accepted_descriptor_sha256' in entry)
            inputs.append(Path(entry['ciphertext']))
            # Older complete mappings may retain these unused producer paths;
            # keep their isolation checks, without requiring or reading them.
            inputs.extend(Path(entry[k]) for k in ('metadata','plaintext') if k in entry)
        else:
            inputs += [Path(entry['metadata'])]
            if 'ciphertext' in entry: inputs.append(Path(entry['ciphertext']))
            else: inputs.append(Path(entry['plaintext']))
    def disjoint(a,b):
        return a != b and a not in b.parents and b not in a.parents
    require(all(p.is_absolute() and '..' not in p.parts for p in inputs+outputs)
            and all('.env' not in p.name.lower() for p in inputs))
    require(all(disjoint(a,b) for i,a in enumerate(outputs) for b in outputs[i+1:]))
    require(all(disjoint(a,b) and a != b.parent for a in outputs for b in inputs))


def execute(*, prompt=None, isolate=None, verify_baseline=None, utc_clock=None,
            monotonic_clock=time.monotonic, artifact=None):
    global STAGE, ARTIFACT
    STAGE = 'PRECHECK'
    ARTIFACT = None
    old = legacy()
    prompt = prompt or old.hidden
    isolate = isolate or old.isolate_network
    utc_clock = utc_clock or (lambda:datetime.now(timezone.utc))
    old.clean_environment()
    if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
    (verify_baseline or old.baseline)()
    reviewed_code=code_identity()
    require(prompt('Independently reviewed code identity from the implementation report (hidden): ') == reviewed_code)
    require(prompt('Type ' + CONFIRM + ' for exact inputs, quiescence, custody and publication checkpoints: ') == CONFIRM)
    counts = isolate()  # Before application imports or any private input read; children inherit denial.
    old, source, fin, runtime, receiver = tools()
    start = utc_clock()
    check_time = fin.timer(start,start+timedelta(minutes=90),utc_clock=utc_clock,
                          monotonic_clock=monotonic_clock,max_seconds=5400)
    STAGE = 'INPUTS'
    control_path = Path(prompt('Approved WP2 input mapping file (hidden): '))
    require('.env' not in control_path.name.lower())
    control_raw = fin.read_private(control_path,limit=262144)
    require(prompt('Independently reviewed input mapping SHA-256 (hidden): ') == sha256(control_raw).hexdigest())
    control = source.record(control_raw)
    require(control['version'] == 'phase19-wp2-inputs/1')
    def control_check():
        check_time()
        require(fin.read_private(control_path,limit=262144) == control_raw and code_identity() == reviewed_code)
    if artifact:
        STAGE = 'CREDENTIALS'
        ARTIFACT = artifact
        # A custodian needs only this artifact's input mapping, not finance or others.
        entry=control['credentials'][artifact]
        out=Path(entry['output'])
        require(all(out != Path(entry[k]) and out not in Path(entry[k]).parents
                    and Path(entry[k]) not in out.parents and out != Path(entry[k]).parent
                    for k in ('metadata','ciphertext' if 'ciphertext' in entry else 'plaintext')))
        credential(old,fin,receiver,artifact,control['credentials'][artifact],prompt,control_check)
        require(counts == dict(connect=0,dns=0,bind=0))
        return {'WP2_STATUS':'ARTIFACT_PREPARED_REQUIRES_COORDINATOR_READBACK','ARTIFACT':artifact,
                'REAL_PROVIDER_REQUESTS':0,'PAID_INFERENCE_AUTHORIZED':False}
    locations(control,control_path)
    output = Path(control['output'])
    mkdir(fin,output)
    STAGE = 'CONTINUITY'
    package = Path(control['source_package'])
    paths = dict(source=(package/source.SOURCE_SHA,262144), approval=(package/'source-approval.json',262144),
        fragment=(Path(control['fragment']),262144), source_register=(Path(control['source_register']),262144),
        trust=(Path(control['trust']['file']),262144), trust_reference=(Path(control['trust']['reference']),262144),
        revoked=(Path(control['revocations']['file']),262144))
    if control['fragment_register'] != control['source_register']:
        paths['fragment_register']=(Path(control['fragment_register']),262144)
    paths.update({k:(Path(v),16777216) for k,v in control['history'].items()})
    require(set(control['history']) == {'security','governance','admission'})
    require(all(output != p and output not in p.parents and p not in output.parents for p,_ in paths.values()))
    originals,pinned = fin.pin_inputs(paths,authorized=True,check_time=control_check)
    old.known_reference(originals['source_register'],[sha256(originals[k]).hexdigest() for k in ('source','approval')])
    old.known_reference(originals.get('fragment_register',originals['source_register']),[sha256(originals['fragment']).hexdigest()])
    enrollment = control['accepted_enrollment']
    scope = source.fragment(originals['fragment'],enrollment)
    approval = source.validate_source(originals['source'],originals['approval'],scope,utc_clock())
    def check():
        pinned()
        require(approval.approved_at <= utc_clock() < approval.expires_at)
        require(counts == dict(connect=0,dns=0,bind=0))
    management_path = Path(control['management']['file'])
    management_raw = fin.read_private(management_path,limit=old.MAX_BYTES*old.MAX_PAGES*6)
    evidence,_,_ = old.retained_management(management_raw,control['management']['subscription'],utc_clock(),check=check)
    require(control['finance']['deployment_and_quota_unchanged'] is True)
    require(all(evidence[name]['status']=='COMPLETE' for name in ('subscription','account','deployment')))
    observed=lambda name:evidence[name]['pages'][0]['response']
    deployment=observed('deployment')
    rates={}
    for item in deployment['properties']['rateLimits']:
        if item.get('key') not in {'request','token'}: continue
        count,period=item.get('count'),item.get('renewalPeriod')
        require(type(count) is int and type(period) is int and 0<count<=1000000 and 0<period<=3600)
        require(item['key'] not in rates)
        rates[item['key']]=Decimal(count)*60/period
    require(observed('subscription')['state']=='Enabled' and observed('account')['location']=='spaincentral'
        and deployment['properties']['model']['name']=='gpt-5.4-mini'
        and deployment['properties']['model']['version']=='2026-03-17'
        and deployment['sku'].get('name')=='GlobalStandard' and deployment['sku'].get('capacity')==30
        and rates.get('request')==30 and rates.get('token',30000)==30000)
    # As-of observations, never a current-exposure or invoice-rate assertion.
    observations=old.retained_observations(evidence,utc_clock())
    for item in observations.values():
        item.pop('evaluated_at')
        item.pop('age_seconds_at_receipt')
    write_once(old,fin,output,'management-observations.json',fin.encoded(observations))
    history = fin.inspect_history({k:Path(v) for k,v in control['history'].items()},authorized=True,quiescent=True,check=check)
    historical = fin.QuotaPolicy.model_validate(source.record(history['governance']['tables']['configuration'][0]['policy'].encode()))
    require(historical.evaluation is not None and scope in historical.evaluation.scopes)
    key = historical.evaluation.provider_key
    admission_rows = [r for r in history['admission']['tables']['quota_policy'] if r['quota'] == key]
    require(len(admission_rows) == 1)
    admission = fin.AdmissionPolicy.model_validate(source.record(admission_rows[0]['policy'].encode()))
    historical.evaluation.validate_authorities(control['history']['governance'],control['history']['admission'],key,admission)
    principal=[r for r in history['security']['tables']['principals'] if r['owner']==str(scope.owner)]
    require(len(principal)==1 and principal[0]['tenant']==str(scope.tenant)
        and principal[0]['disabled']==0 and principal[0]['kind']=='user'
        and source.record(principal[0]['identity'].encode())==enrollment)
    rows=history['governance']['tables']['reservations']
    require(all(r['state'] in {'SETTLED','RELEASED'} for r in rows)
            and all(r['active'] == 0 and r['outcome'] != 'unknown_exclusive'
                    for r in history['admission']['tables']['inference_calls']))
    month=utc_clock().replace(day=1,hour=0,minute=0,second=0,microsecond=0).timestamp()
    with localcontext() as ctx:
        ctx.prec=60
        old_settled=sum((Decimal(r['actual_cost']) for r in rows
            if r['state']=='SETTLED' and r['created']<month),Decimal(0))
        require(fin.money(control['finance']['known_history_reserve']) >=
                max(old_settled+Decimal('0.000381017280900446'),Decimal('0.09700345616948707')))
    STAGE = 'PLAN'
    objects = output/'objects'
    mkdir(fin,objects)
    prior_plan = output/'plan.json'
    previous = source.record(fin.read_private(prior_plan,limit=262144)) if prior_plan.exists() else None
    managed,planning = old.profiles(fin)
    plan = fin.reconstruct(source,source=originals['source'],approval_raw=originals['approval'],
        fragment_raw=originals['fragment'],enrollment=enrollment,
        fragment_reference=sha256(originals['fragment']).hexdigest(),
        package_references={k:sha256(originals[k]).hexdigest() for k in ('source','approval')},
        managed_raw=fin.encoded(managed),planning_raw=fin.encoded(planning),objects=objects,
        extracted_at=datetime.fromisoformat(previous['extracted_at']) if previous else utc_clock(),
        now=utc_clock(),authorized=True,check=check,reuse=previous is not None)
    write_once(old,fin,output,'plan.json',fin.encoded(plan))
    STAGE = 'DECISION_L'
    proposal_path=output/'review-DECISION_L.json'
    proposal = source.record(fin.read_private(proposal_path,limit=262144)) if proposal_path.exists() else budget(fin,control['finance'],utc_clock())
    chat = managed.capability.model_copy(update={'structured_output':'prompt','schema_profile':None,'streaming':True})
    # Bind the reviewed proposal to the actual mapping/plan and unchanged history.
    proposal.update(input_mapping_sha256=sha256(control_raw).hexdigest(),plan_sha256=sha256(fin.encoded(plan)).hexdigest(),
                    history_sha256={k:v['sha256'] for k,v in history.items()},
                    **preview_forecast(fin,source,proposal,history,enrollment,plan,admission,key,chat,utc_clock(),check))
    reference = accept(old,fin,output,'DECISION_L',proposal,prompt,check)
    catalog = dict(proposal['catalog'],operator_approved=True)
    decision = dict(proposal['decision'],decision_l_reference=reference,
        catalog_sha256=sha256(fin.encoded(catalog)).hexdigest())
    payloads = fin.candidate(source,catalog_raw=fin.encoded(catalog),quota_raw=fin.encoded(proposal['policy']),
        admission_raw=fin.encoded(admission),provider_key=key,history=history,enrollment=enrollment,
        plan=plan,decision_raw=fin.encoded(decision),chat_capability_raw=fin.encoded(chat),now=utc_clock(),check=check)
    financial,financial_reference = output/'financial',Path(control['financial_reference_output'])
    for directory in (financial,financial_reference): mkdir(fin,directory)
    if list(financial.iterdir()):
        require(set(p.name for p in financial.iterdir()) == set(payloads))
        require(all(fin.read_private(financial/k,limit=262144) == v for k,v in payloads.items()))
        integrity=source.record(fin.read_private(financial_reference/'integrity.json',limit=262144))
        require(integrity['files'] == {k:sha256(v).hexdigest() for k,v in payloads.items()}
                and integrity['acceptance_reference'] == reference)
    else:
        fin.publish(source,financial,financial_reference,payloads,
            accepted_digest=fin.fingerprint({k:sha256(v).hexdigest() for k,v in payloads.items()}),
            acceptance_reference=reference,authorized=True,check=check)
    STAGE = 'RUNTIME_TRUST'
    trust_info,revocations = control['trust'],control['revocations']
    old.known_reference(originals['trust_reference'],[trust_info['public_der_sha256']])
    require(revocations['complete'] is True and revocations['no_known_compromise'] is True
            and bool(revocations['custodian']) and bool(revocations['acceptance_reference']))
    configuration_raw,manifest_raw=assemble(fin,runtime,enrollment,approval,managed,planning,payloads,key,control['settings_overrides'])
    cfg,manifest,trust = runtime.validate_runtime(source,configuration_raw=configuration_raw,manifest_raw=manifest_raw,
        fragment_raw=originals['fragment'],continuity_reference=sha256(originals['fragment']).hexdigest(),
        accepted_enrollment=enrollment,source=originals['source'],approval_raw=originals['approval'],
        trust_raw=originals['trust'],revoked_raw=originals['revoked'],trusted_public_der_sha256=trust_info['public_der_sha256'],
        accepted_catalog=catalog,accepted_policy=proposal['policy'],accepted_admission=admission.model_dump(mode='json'),
        accepted_provider_key=key,accepted_revocations=revocations['accepted'],
        accepted_replay_directory=trust_info['replay_directory'],now=utc_clock())
    runtime_payloads={'configuration.json':fin.encoded(cfg),'manifest.json':fin.encoded(manifest)}
    trust_payloads={'trust.json':fin.encoded(trust),'revoked.json':fin.encoded(revocations['accepted'])}
    runtime_reference=accept(old,fin,output,'RUNTIME_TRUST',dict(runtime={k:sha256(v).hexdigest() for k,v in runtime_payloads.items()},
        runtime_candidates={k:source.record(v) for k,v in runtime_payloads.items()},
        verification={k:sha256(v).hexdigest() for k,v in trust_payloads.items()},
        revocation_custodian=revocations['custodian'],input_mapping_sha256=sha256(control_raw).hexdigest()),prompt,check)
    for kind,values in (('runtime',runtime_payloads),('verification',trust_payloads)):
        mkdir(fin,output/kind)
        publish_set(fin,runtime,output/kind,values,kind)
    STAGE = 'CREDENTIALS'
    require(set(control['credentials']) == set(receiver.TYPES))
    descriptors={}
    for kind,entry in control['credentials'].items():
        ARTIFACT = kind
        if control['credential_custody'] == 'single_authorized_custodian':
            descriptors[kind]=credential(old,fin,receiver,kind,entry,prompt,check)
        else:
            require(control['credential_custody'] == 'separate_custodians')
            data=fin.read_private(Path(entry['output'])/'descriptor.json',limit=65536)
            descriptor=receiver.descriptor(data,kind)
            require(sha256(data).hexdigest() == entry['accepted_descriptor_sha256'])
            ciphertext=fin.read_private(Path(entry['ciphertext']),limit=65536)
            require(len(ciphertext) == descriptor['ciphertext_bytes'] and sha256(ciphertext).hexdigest() == descriptor['ciphertext_sha256'])
            descriptors[kind]=descriptor
    STAGE = 'READBACK'
    ARTIFACT = None
    compose=(ROOT/'docker-compose.phase19.yml').read_bytes().replace(b'redis:7.4-alpine',b'redis@sha256:7f7d30b7fdd09467bac58198a1f166dd69789d348d4fe859cccb20e0cf287fbe').replace(b'chromadb/chroma:1.5.9',b'chromadb/chroma@sha256:1e0b73a187a28757c572acba508c46f48c9e8b0acaf5c20e6d95cdedce1acdf6')
    compose_env=(ROOT/CODE_FILES[4]).read_text().split('```dotenv\n',1)[1].split('```',1)[0].encode()
    write_once(old,fin,output,'docker-compose.yml',compose)
    write_once(old,fin,output,'compose.env',compose_env)
    def readback():
        check()
        require(fin.read_private(management_path,limit=old.MAX_BYTES*old.MAX_PAGES*6) == management_raw)
        publish_set(fin,runtime,output/'runtime',runtime_payloads,'runtime')
        publish_set(fin,runtime,output/'verification',trust_payloads,'verification')
        require(all(fin.read_private(financial/k,limit=262144)==v for k,v in payloads.items()))
        reference_record=source.record(fin.read_private(financial_reference/'integrity.json',limit=262144))
        require(reference_record['files']=={k:sha256(v).hexdigest() for k,v in payloads.items()}
                and reference_record['acceptance_reference']==reference)
        require(fin.read_private(output/'docker-compose.yml',limit=262144)==compose
                and fin.read_private(output/'compose.env',limit=262144)==compose_env)
        for kind,value in descriptors.items():
            entry=control['credentials'][kind]
            require(fin.read_private(Path(entry['output'])/'descriptor.json',limit=65536) == fin.encoded(value))
            cipher=fin.read_private(Path(entry.get('ciphertext',str(Path(entry['output'])/'ciphertext.gpg'))),limit=65536)
            require(len(cipher)==value['ciphertext_bytes'] and sha256(cipher).hexdigest()==value['ciphertext_sha256'])
    readback()
    closure_reference=accept(old,fin,output,'CLOSURE',dict(input_mapping_sha256=sha256(control_raw).hexdigest(),
        descriptors={k:sha256(fin.encoded(v)).hexdigest() for k,v in descriptors.items()},
        runtime={k:sha256(v).hexdigest() for k,v in runtime_payloads.items()},
        verification={k:sha256(v).hexdigest() for k,v in trust_payloads.items()},
        financial={k:sha256(v).hexdigest() for k,v in payloads.items()},
        compose_sha256=sha256(compose).hexdigest(),compose_env_sha256=sha256(compose_env).hexdigest(),
        paid_inference_authorized=False),prompt,readback)
    readback()
    closure=fin.encoded(dict(version='phase19-wp2-closure/1',code_identity=reviewed_code,
        input_mapping_sha256=sha256(control_raw).hexdigest(),decision_l_reference=reference,
        runtime_trust_reference=runtime_reference,closure_reference=closure_reference,
        review_sha256={label:sha256(fin.read_private(output/('review-'+label+'.json'),limit=262144)).hexdigest()
                      for label in ('DECISION_L','RUNTIME_TRUST','CLOSURE')},
        paid_inference_authorized=False,actual_deployment_accepted=False))
    write_once(old,fin,output,'closure.json',closure)
    readback()
    return dict(WP2_STATUS='PREPARED_REQUIRES_AUTHORIZED_WP3',ACTUAL_DEPLOYMENT_ACCEPTED=False,
        PAID_INFERENCE_AUTHORIZED=False,REAL_PROVIDER_REQUESTS=0,AZURE_RESOURCE_CHANGES=0,
        SOURCE_APPROVAL_REISSUED=False,PRODUCTION_AUTHORITIES_INITIALIZED=False,
        MANAGEMENT_QUERIES=0,MANAGEMENT_REUSED_AS_OF=True,ESTIMATES_NOT_INVOICE=True,
        DISABLED_RUNTIME_READBACK=True,INDEPENDENT_CHECKPOINTS_COMPLETED=True)


def main(argv=()):
    try:
        old=legacy()
        if tuple(argv) == ('--review',):
            old.baseline()
            print(code_identity())  # Public code identity only; no private input.
            return 0
        artifact = argv[1] if len(argv) == 2 and argv[0] == '--artifact' else None
        require(not argv or artifact in {'streamlit','provider','tls-pair'})
        require(os.geteuid() != 0 and sys.stdin.isatty() and sys.stderr.isatty())
        os.umask(0o077)
        result=execute(artifact=artifact)
    except BaseException:
        stage=STAGE if STAGE in HINTS else 'PRECHECK'
        print(json.dumps(dict(WP2_STATUS='STOP_RECONCILE_PRIVATELY',STOP_STAGE=stage,
            STOP_ARTIFACT=ARTIFACT if ARTIFACT in {'provider','streamlit','tls-pair'} else None,
            NEXT_CHECK=HINTS[stage],PARTIAL_OUTPUTS_PRESERVED=True,RETRY_AUTHORIZED=False,
            REAL_PROVIDER_REQUESTS=0,ACTUAL_COMPLETION_NOT_ESTABLISHED=True)))
        return 1
    print(json.dumps(result,sort_keys=True))
    return 0


if __name__ == '__main__':
    raise SystemExit(main(sys.argv[1:]))
