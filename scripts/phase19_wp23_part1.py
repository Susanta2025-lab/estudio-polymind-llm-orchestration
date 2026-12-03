"""Confidential operator-only WP2.3 Part 1; never run on actual inputs in Codex.

Read-only management evidence, read-only historical continuity, object-only planning.
No financial approval/publication, runtime, credentials, permissions or inference.
"""
from __future__ import annotations

import ctypes
from datetime import datetime, timedelta, timezone
from decimal import Decimal, localcontext
import getpass
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import selectors
import shutil
import socket
import subprocess
import sys
import time
from types import ModuleType
from urllib.parse import parse_qs, urlencode, urlsplit
from uuid import UUID
import warnings

ROOT = Path(__file__).resolve().parents[1]
HEAD = 'cc17bd846dc2d3b31a4d0842e36a1cf620b1cc2c'
ACCOUNT = 'epolymind-foundry-dev-susanta'
MODEL = 'epolymind-gpt-54-mini'
CONFIRMATION = 'AUTHORIZE WP2.3 PART 1 READ ONLY AND OBJECT REHEARSAL'
RECOVERY_CONFIRMATION = 'AUTHORIZE WP2.3 PART 1 OFFLINE RECOVERY WITH RETAINED MANAGEMENT'
MAX_BYTES, MAX_PAGES, MAX_ROWS = 2_097_152, 10, 10_000
REQUEST_SECONDS = 30
CURRENT_STAGE = 'PRECHECK'
CURRENT_CHECK = 'STAGE_OPERATION'
PIN_ROLES = ('source','approval','fragment','source_register','fragment_register',
             'security','governance','admission')
PIN_PHASES = ('AUTHORIZATION_AND_MAPPING','DISTINCT_PATHS','LIMIT_AND_FILENAME',
              'INITIAL_READ','PRESERVATION_READ','PRESERVATION_BYTES')
INPUT_CODES = frozenset('INPUT_'+role for role in ('CONFIRMATION','SUBSCRIPTION',
    'SOURCE_PACKAGE','FRAGMENT','SOURCE_REGISTER','FRAGMENT_REGISTER',
    'SECURITY','GOVERNANCE','ADMISSION','DESTINATION','RETAINED_WORKSPACE'))
CHECK_CODES = frozenset({'STAGE_OPERATION','SESSION_CLOCK_SHAPE','SESSION_UTC_ROLLBACK',
    'SESSION_UTC_DEADLINE','SESSION_MONOTONIC_WINDOW','SOURCE_PACKAGE_INVENTORY',
    'OUTPUT_INPUT_SEPARATION','SOURCE_REGISTER_MATCH','FRAGMENT_REGISTER_MATCH',
    'FRAGMENT_RECORD','CANONICAL_OWNER_BINDING','SOURCE_APPROVAL_VALIDATION',
    'SOURCE_APPROVAL_CURRENT','SOURCE_APPROVAL_EXPIRY_MATCH','HISTORY_INSPECTION',
    'HISTORY_BINDING','OBJECT_PLAN','EVIDENCE_WRITE','FINAL_INVENTORY',
    'RECOVERY_INVENTORY','RECOVERY_PENDING_READ','RECOVERY_MANAGEMENT_READ',
    'RECOVERY_SCHEMA','RECOVERY_COMPLETENESS','RECOVERY_TIMESTAMPS',
    'RECOVERY_OBSERVATION_TIME','RECOVERY_RAW_RESPONSE','RECOVERY_CONTINUATION',
    'RECOVERY_ROWS','RECOVERY_TARGET','RECOVERY_INPUT_PRESERVATION','PIN_UNRECOGNIZED',
    'CLI_ARGUMENTS','OPERATOR_NON_ROOT','OPERATOR_STDIN_TTY','OPERATOR_STDERR_TTY','LOCAL_UMASK',
    'AUTHORIZATION_MODE_SELECTION','AUTHORIZATION_CONFIRMATION_MATCH',
    'SESSION_INITIAL_UTC_READ','SESSION_INITIAL_WINDOW','SESSION_MONOTONIC_ORIGIN_READ',
    'SESSION_UTC_READ','SESSION_UTC_COMPARISON','SESSION_MONOTONIC_READ',
    'SUBSCRIPTION_UUID_VALIDATION','SESSION_QUERY_MONTH','MANAGEMENT_QUERY_PACKET_BUILD'} |
    {code+'_'+phase for code in (*INPUT_CODES,'HIDDEN_INPUT')
     for phase in ('STDIN_TTY','STDERR_TTY','NON_ROOT','READ','PATH')} |
    {'PIN_'+phase+('_'+role.upper() if role else '')
     for phase in PIN_PHASES for role in (None,*PIN_ROLES)})


def require(value, code=None):
    if not value:
        if code is not None: subcheck(code)
        raise ValueError('part1 stopped')


def subcheck(code):
    global CURRENT_CHECK
    CURRENT_CHECK = code if code in CHECK_CODES else 'STAGE_OPERATION'


def pin_observer(phase, role):
    if phase not in PIN_PHASES or role is not None and role not in PIN_ROLES:
        subcheck('PIN_UNRECOGNIZED')
    else:
        subcheck('PIN_'+phase+('_'+role.upper() if role else ''))


def usage_rows_in_scope(rows, account, start, end):
    for row in rows:
        props = row['properties']
        require(type(props) is dict)
        identifiers = [props[field] for field in ('resourceId','instanceId','resourceUri') if field in props]
        require(identifiers and all(type(value) is str and value.lower() == account.lower()
                                    for value in identifiers)
                and start <= str(props['date'])[:10] <= end)


def clean_environment():
    # Keep only existing operator CLI custody/system paths. Never source dotenv.
    retained = {k:os.environ[k] for k in ('PATH','HOME','USER','LOGNAME','LANG','LC_ALL','AZURE_CONFIG_DIR')
                if k in os.environ}
    os.environ.clear()
    sys.dont_write_bytecode = True
    os.environ.update(retained, DOCUMENTS_PROFILE='synthetic', PYTHONDONTWRITEBYTECODE='1',
        HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', AZURE_CORE_COLLECT_TELEMETRY='no',
        AZURE_CORE_ONLY_SHOW_ERRORS='true')


def hidden(prompt):
    code = CURRENT_CHECK.removesuffix('_READ')
    if code not in INPUT_CODES: code = 'HIDDEN_INPUT'
    subcheck(code+'_STDIN_TTY')
    require(sys.stdin.isatty())
    subcheck(code+'_STDERR_TTY')
    require(sys.stderr.isatty())
    subcheck(code+'_NON_ROOT')
    require(os.geteuid() != 0)
    subcheck(code+'_READ')
    with warnings.catch_warnings():
        warnings.simplefilter('error', getpass.GetPassWarning)
        return getpass.getpass(prompt)


def load_procedures():
    modules = []
    for name in ('phase_19_owner_bound_source_approval_preparation.md','phase_19_financial_preparation.md'):
        module = ModuleType('operator_'+name.replace('.','_'))
        text = (ROOT/'docs/operations'/name).read_text()
        for block in text.split('```python\n')[1:]:
            exec(compile(block.split('```',1)[0],name,'exec'),module.__dict__)
        modules.append(module)
    return tuple(modules)


def baseline():
    def git(*args):
        return subprocess.run(['git',*args],cwd=ROOT,check=True,stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL,timeout=10).stdout.decode().rstrip('\n')
    require(git('branch','--show-current') == 'master' and git('rev-parse','HEAD') == HEAD
            and git('diff','--cached','--name-only') == '')
    # WP2.3 engineering is committed now. Only this explicitly reviewed change set
    # may differ; the consolidated command additionally pins its exact code bytes.
    allowed = {'docs/codex/prompts/phase_19b_wp2_consolidated_offline_preparation.md',
        'docs/codex/reports/phase_19b_wp2_consolidated_offline_preparation.md',
        'docs/operations/phase_19_financial_preparation.md',
        'docs/operations/phase_19_protected_configuration_preparation.md',
        'scripts/phase19_wp23_part1.py','scripts/phase19_wp2_prepare.py',
        'tests/unit/test_phase19_wp2_prepare.py'}
    require(all(line[:3] in {'?? ',' M '} and line[3:] in allowed
                for line in git('status','--porcelain','--untracked-files=all').splitlines()))


def unique(pairs):
    result = {}
    for key,value in pairs:
        require(key not in result)
        result[key] = value
    return result


def decode(raw):
    def invalid(value): raise ValueError('invalid JSON')
    return json.loads(raw,object_pairs_hook=unique,parse_float=Decimal,parse_constant=invalid)


def arm_get(url):
    """Existing Azure CLI management authentication, never login/key/token commands."""
    endpoint=urlsplit(url)
    require(endpoint.scheme=='https' and endpoint.hostname=='management.azure.com'
            and endpoint.port in (None,443) and not endpoint.username and not endpoint.password
            and not endpoint.fragment and endpoint.path.startswith('/subscriptions/'))
    cli = shutil.which('az')
    require(cli is not None)
    process = subprocess.Popen([cli,'rest','--method','get','--url',url,'--output','json','--only-show-errors'],
        stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
    data = bytearray()
    end = time.monotonic()+REQUEST_SECONDS
    try:
        with selectors.DefaultSelector() as selector:
            selector.register(process.stdout,selectors.EVENT_READ)
            while selector.get_map():
                remaining = end-time.monotonic()
                require(remaining>0)
                require(selector.select(remaining))
                chunk = os.read(process.stdout.fileno(),min(65536,MAX_BYTES-len(data)+1))
                if not chunk:
                    selector.unregister(process.stdout)
                else:
                    data.extend(chunk)
                    require(len(data)<=MAX_BYTES)
        require(process.wait(timeout=max(0.001,end-time.monotonic()))==0 and data)
        return bytes(data)
    finally:
        process.stdout.close()
        if process.poll() is None: process.kill()
        process.wait(timeout=5)


def query_packet(subscription, now):
    previous=CURRENT_CHECK
    subcheck('SUBSCRIPTION_UUID_VALIDATION')
    require(str(UUID(subscription)) == subscription)
    subcheck('SESSION_QUERY_MONTH')
    require(now.astimezone(timezone.utc).strftime('%Y-%m')=='2026-12')
    subcheck('MANAGEMENT_QUERY_PACKET_BUILD')
    sub = '/subscriptions/'+subscription
    account = sub+'/resourceGroups/rg-epolymind/providers/Microsoft.CognitiveServices/accounts/'+ACCOUNT
    arm = 'https://management.azure.com'
    targets = {
        'subscription':arm+sub+'?api-version=2022-12-01',
        'account':arm+account+'?api-version=2024-10-01',
        'deployment':arm+account+'/deployments/'+MODEL+'?api-version=2024-10-01',
        'deployments':arm+account+'/deployments?api-version=2024-10-01'}
    for label,start,end in (('november','2026-11-01','2026-11-30'),
                            ('december','2026-12-01',now.date().isoformat())):
        params = {'api-version':'2024-08-01','$top':'1000','$expand':'meterDetails,additionalInfo',
            '$filter':f"properties/resourceId eq '{account}' and properties/date ge '{start}' and properties/date le '{end}'"}
        targets[label] = arm+sub+'/providers/Microsoft.Consumption/usageDetails?'+urlencode(params)
    subcheck(previous)
    return account,targets


def valid_next(initial, next_url):
    old,new = urlsplit(initial),urlsplit(next_url)
    require(new.scheme == 'https' and new.hostname == 'management.azure.com'
            and new.port in (None,443) and not new.username and not new.password
            and not new.fragment and new.path == old.path)
    before,after = parse_qs(old.query,strict_parsing=True),parse_qs(new.query,strict_parsing=True)
    require(set(after) <= set(before)|{'$skiptoken'}
            and after.get('api-version') == before.get('api-version')
            and '$skiptoken' in after and len(after['$skiptoken']) == 1)
    # Do not let a continuation silently drop the original resource/date restriction.
    for key,value in before.items():
        require(after.get(key) == value)
    return next_url


def acquire(get, targets, account, *, check, utc_clock):
    evidence = {}
    for name,initial in targets.items():
        pages,rows,seen = [],[],set()
        url = initial
        status = 'QUERY_FAILED'
        try:
            while url:
                check()
                require(url not in seen and len(pages)<MAX_PAGES)
                seen.add(url)
                before = utc_clock().isoformat()
                raw = get(url)
                if type(raw) is bytes:
                    require(0 < len(raw) <= MAX_BYTES)
                    value = decode(raw)
                    original_json = raw.decode('utf-8')
                else:  # Test transport only; production arm_get always returns bounded bytes.
                    value,original_json = raw,None
                check()
                require(type(value) is dict)
                pages.append({'acquired_at':before,'completed_at':utc_clock().isoformat(),
                              'response':value,'original_cli_json':original_json})
                if name in {'subscription','account','deployment'}:
                    require('nextLink' not in value)
                    url = None
                else:
                    require(type(value.get('value')) is list)
                    rows.extend(value['value'])
                    require(len(rows) <= MAX_ROWS)
                    url = value.get('nextLink')
                    require(url is None or type(url) is str and bool(url))
                    if url: url = valid_next(initial,url)
            status = 'COMPLETE'
            if name in {'november','december'}:
                start,end = ('2026-11-01','2026-11-30') if name=='november' else ('2026-12-01',utc_clock().date().isoformat())
                usage_rows_in_scope(rows,account,start,end)
        except Exception:
            # Keep partial private pages. No upstream body/path/identifier in receipt.
            status = 'INCOMPLETE_OR_UNAVAILABLE'
        evidence[name] = {'status':status,'pages':pages,'rows':rows,
                          'last_next_link_null':url is None}
    return evidence


def isolate_network():
    """Linux AF_INET/AF_INET6 socket denial inherited by children, plus DNS audit."""
    counts = {'connect':0,'dns':0,'bind':0}
    def audit(event,args):
        if event == 'socket.getaddrinfo':
            counts['dns'] += 1
            raise RuntimeError('network forbidden')
        if event in {'socket.connect','socket.bind'} and args[0].family in (socket.AF_INET,socket.AF_INET6):
            counts['connect' if event=='socket.connect' else 'bind'] += 1
            raise RuntimeError('network forbidden')
    sys.addaudithook(audit)
    lib = ctypes.CDLL('libseccomp.so.2',use_errno=True)
    lib.seccomp_init.argtypes=[ctypes.c_uint32];lib.seccomp_init.restype=ctypes.c_void_p
    lib.seccomp_rule_add_array.argtypes=[ctypes.c_void_p,ctypes.c_uint32,ctypes.c_int,ctypes.c_uint,ctypes.c_void_p]
    lib.seccomp_syscall_resolve_name.argtypes=[ctypes.c_char_p];lib.seccomp_syscall_resolve_name.restype=ctypes.c_int
    lib.seccomp_load.argtypes=[ctypes.c_void_p];lib.seccomp_release.argtypes=[ctypes.c_void_p]
    class Comparison(ctypes.Structure):
        _fields_=[('arg',ctypes.c_uint),('op',ctypes.c_int),('a',ctypes.c_uint64),('b',ctypes.c_uint64)]
    context = lib.seccomp_init(0x7fff0000)
    require(context)
    try:
        syscall=lib.seccomp_syscall_resolve_name(b'socket');require(syscall>=0)
        for family in (socket.AF_INET,socket.AF_INET6):
            comparison=Comparison(0,4,family,0)
            require(lib.seccomp_rule_add_array(context,0x50001,syscall,1,ctypes.byref(comparison))==0)
        require(lib.seccomp_load(context)==0)
    finally: lib.seccomp_release(context)
    for family in (socket.AF_INET,socket.AF_INET6):
        try:
            test = socket.socket(family)
        except PermissionError:
            continue
        else:
            test.close()
            raise ValueError('isolation unavailable')
    return counts  # Two deliberate denied isolation self-checks, not provider requests.


def rate_observation(evidence):
    """Subscription observations only; never promote November FX to December."""
    result = {'usd_input':None,'usd_output':None,'eur_input':None,'eur_output':None,
              'conversion':None,'status':'NOT_ESTABLISHED','same_as_november':None}
    rows = evidence['december']['rows'] if evidence['december']['status']=='COMPLETE' else []
    found = {}
    for row in rows:
        p = row['properties']
        text = ' '.join(str(p.get(k,'')) for k in ('product','productName','meterName'))
        text += ' '+str(p.get('meterDetails',{}).get('meterName',''))
        if '5.4 mini' not in text or not (' Gl' in text or 'Global' in text): continue
        direction = 'input' if 'Inp' in text or 'Input' in text else 'output' if 'Opt' in text or 'Output' in text else None
        if direction is None or 'Cach' in text: continue
        require(str(p.get('unitOfMeasure')).lower() in {'1m','1m tokens','1 million tokens'}
                and p.get('pricingCurrency',p.get('pricingCurrencyCode')) == 'USD'
                and p.get('billingCurrencyCode',p.get('billingCurrency')) == 'EUR'
                and str(p.get('exchangeRateDate',''))[:7] == '2026-12')
        usd,fx = Decimal(str(p['effectivePrice'])),Decimal(str(p['exchangeRatePricingToBilling']))
        require(usd.is_finite() and fx.is_finite() and usd>0 and fx>0)
        pair = (usd,fx)
        require(direction not in found or found[direction] == pair)
        found[direction] = pair
    if set(found) == {'input','output'}:
        require(found['input'][1] == found['output'][1])
        with localcontext() as ctx:
            ctx.prec = 60
            for direction,(usd,fx) in found.items():
                result['usd_'+direction],result['eur_'+direction] = str(usd),str(usd*fx)
            result['conversion'] = str(found['input'][1])
            result['status'] = 'CURRENT_SUBSCRIPTION_OBSERVATION_NOT_FINAL_INVOICE'
            # Compare unrounded effective billing rates, not a generic retail conversion.
            historical_fx = Decimal('0.897706360249562')
            result['same_as_november'] = found == {'input':(Decimal('0.75'),historical_fx),
                                                   'output':(Decimal('4.50'),historical_fx)}
    return result


def usage_summary(item):
    if item['status'] != 'COMPLETE':
        return {'status':'UNAVAILABLE_OR_INCOMPLETE','observed_eur':None}
    if not item['rows']:
        return {'status':'EMPTY_NOT_ZERO_NOT_FINAL','observed_eur':None}
    total,positive,credits=Decimal(0),Decimal(0),Decimal(0)
    with localcontext() as ctx:
        ctx.prec=60
        for row in item['rows']:
            p=row['properties']
            require(p.get('billingCurrencyCode',p.get('billingCurrency'))=='EUR')
            amount=Decimal(str(p.get('costInBillingCurrency',p.get('cost'))))
            require(amount.is_finite() and abs(amount)<=Decimal('1000000000000'))
            total+=amount
            if amount>=0: positive+=amount
            else: credits+=amount
    return {'status':'OBSERVED_EXACT_RESOURCE_BEFORE_TAX_NOT_FINAL','observed_eur':str(total),
            'positive_charges_eur':str(positive),'credits_eur_not_automatic_refunds':str(credits)}


def known_reference(raw, expected):
    # Existing register format is not reinvented. JSON, when used, rejects duplicates.
    text = raw.decode('utf-8')
    if text.lstrip().startswith(('{','[')): decode(text)
    values = set(re.findall(r'(?<![0-9A-Fa-f])[0-9a-f]{64}(?![0-9A-Fa-f])',text))
    require(set(expected) <= values)


def profiles(fin):
    """Exact accepted candidate values, no runtime manifest or environment defaults."""
    cap = dict(version='gpt54mini-30k/2',context_tokens=28000,max_output_tokens=3000,
        overhead_tokens=100,safety_tokens=100,structured_output='json_schema',
        output_parameter='max_completion_tokens',streaming=False,usage_reporting=True,
        temperature=None,response_models=['gpt-5.4-mini','gpt-5.4-mini-2026-03-17'],
        reasoning_effort='low',schema_profile='azure-strict/1')
    managed = fin.ManagedSettings(_env_file=None,capability=cap,generation_profile='managed-generation/2',
        profiles=[dict(stage=s,input_tokens=24600,output_tokens=3000,template_version='managed-prompt/11')
                  for s in ('chunk','intermediate','structural','root')],
        max_request_bytes=256000,max_response_envelope_bytes=26192,max_evidence=256,
        child_input_bytes=7000,total_seconds=60)
    planning = fin.DigestionProfile(context_tokens=28000,reserved_output_tokens=3000,template_tokens=64,
        chunk_characters=3200,max_fan_in=4,max_result_characters=10000,max_response_bytes=10000,
        max_claims=8,max_claim_characters=256,max_annotations=8,max_source_units=5000,max_chunks=900,
        max_steps=1000,max_artifact_bytes=32000000,max_depth=32,overlap_characters=0,
        allow_partial=False,minimum_coverage=1,max_failed_units=0)
    return managed,planning


def private_write(fin, directory, name, data):
    with fin.directory(directory) as parent:
        fd=os.open(name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600,dir_fd=parent)
        try:
            fin.regular(fd)
            with os.fdopen(os.dup(fd),'wb') as stream:
                require(stream.write(data)==len(data));stream.flush();os.fsync(stream.fileno())
            os.fsync(parent)
        finally: os.close(fd)
    require(fin.read_private(Path(directory)/name,limit=MAX_BYTES*MAX_PAGES*6)==data)


def retained_management(raw, subscription, now, *, check):
    """Strict offline replay validation; no transport, refresh or guessed timestamps.

    A fresh window authorizes local work, not renewal of management observations.
    Age alone never invalidates an as-of observation or blocks independent local work.
    Original CLI JSON is authoritative; derived fields must agree with it.
    """
    subcheck('RECOVERY_SCHEMA')
    evidence = decode(raw)
    account,targets = query_packet(subscription,now)
    require(type(evidence) is dict and set(evidence)==set(targets))
    oldest,latest = None,None
    def normalized(value):
        # Original driver serializes Decimal response values as exact strings.
        return decode(json.dumps(value,ensure_ascii=True,allow_nan=False,default=str))
    for name,initial in targets.items():
        check()
        subcheck('RECOVERY_COMPLETENESS')
        item=evidence[name]
        require(type(item) is dict and set(item)=={'status','pages','rows','last_next_link_null'}
                and item['status'] in {'COMPLETE','INCOMPLETE_OR_UNAVAILABLE'}
                and type(item['last_next_link_null']) is bool
                and type(item['pages']) is list and len(item['pages'])<=MAX_PAGES
                and type(item['rows']) is list and len(item['rows'])<=MAX_ROWS)
        complete=item['status']=='COMPLETE'
        require(not complete or item['pages'] and item['last_next_link_null'] is True)
        singular=name in {'subscription','account','deployment'}
        require(not singular or len(item['pages'])<=1)
        rows,seen,url=[],set(),initial
        for index,page in enumerate(item['pages']):
            check()
            subcheck('RECOVERY_TIMESTAMPS')
            require(type(page) is dict and set(page)=={'acquired_at','completed_at','response','original_cli_json'})
            before,after=(datetime.fromisoformat(page[key]) for key in ('acquired_at','completed_at'))
            require(before.tzinfo is not None and after.tzinfo is not None
                    and before.utcoffset()==timedelta(0) and after.utcoffset()==timedelta(0)
                    and 0<=(after-before).total_seconds()<=REQUEST_SECONDS
                    and (latest is None or latest<=before))
            oldest=before if oldest is None else oldest
            latest=after
            subcheck('RECOVERY_OBSERVATION_TIME')
            require(before.strftime('%Y-%m')=='2026-12' and after<=now)
            if name=='december' and index==0:
                # Initial URLs were not retained. Reconstruct the original date
                # restriction conservatively from first acquisition, not today.
                initial=query_packet(subscription,oldest)[1][name]
                url=initial
            subcheck('RECOVERY_RAW_RESPONSE')
            original=page['original_cli_json']
            require(type(original) is str and 0<len(original.encode('utf-8'))<=MAX_BYTES)
            value=decode(original)
            require(type(value) is dict and normalized(value)==page['response'])
            # Preserve unavailable/partial raw pages for private reconciliation;
            # they never enter pricing, usage summaries or target-match findings.
            if not complete: continue
            subcheck('RECOVERY_CONTINUATION')
            require(url is not None and url not in seen)
            seen.add(url)
            if singular:
                require('nextLink' not in value)
                url=None
            else:
                require(type(value.get('value')) is list)
                rows.extend(value['value'])
                require(len(rows)<=MAX_ROWS)
                url=value.get('nextLink')
                require(url is None or type(url) is str and bool(url))
                if url: url=valid_next(initial,url)
        subcheck('RECOVERY_ROWS')
        if not complete: continue
        require(url is None and normalized(rows)==item['rows'])
        if name in {'november','december'}:
            start,end=('2026-11-01','2026-11-30') if name=='november' else ('2026-12-01',oldest.date().isoformat())
            usage_rows_in_scope(rows,account,start,end)
    subcheck('RECOVERY_TARGET')
    response=lambda name:evidence[name]['pages'][0]['response']
    for name,key,expected in (('subscription','subscriptionId',subscription),
                              ('account','id',account),('deployment','id',account+'/deployments/'+MODEL)):
        if evidence[name]['status']=='COMPLETE':
            value=response(name).get(key)
            require(type(value) is str and value.lower()==expected.lower())
    check()
    return evidence,oldest,latest


def retained_observations(evidence, now):
    """Fixed public per-collection classification, never current spending authority."""
    purposes={'subscription':'IDENTITY_AND_STATE_AS_OBSERVED',
        'account':'DEPLOYMENT_CONFIGURATION_AS_OBSERVED',
        'deployment':'MODEL_AND_ALLOCATED_QUOTA_AS_OBSERVED_NOT_AVAILABLE_CAPACITY',
        'deployments':'DEPLOYMENT_INVENTORY_AS_OBSERVED_NOT_CONSUMER_EXCLUSIVITY',
        'november':'HISTORICAL_ESTIMATE_NOT_FINAL_INVOICE',
        'december':'PERIOD_TO_DATE_ESTIMATE_NOT_CURRENT_COMPLETE_EXPOSURE_OR_TARIFF_ACCEPTANCE'}
    result={}
    for name,purpose in purposes.items():
        item=evidence[name]
        first=item['pages'][0]['acquired_at'] if item['pages'] else None
        last=item['pages'][-1]['completed_at'] if item['pages'] else None
        result[name]={'query_status':item['status'],'purpose':purpose,'acquired_at':first,
            'completed_at':last,'evaluated_at':now.isoformat(),'age_seconds_at_receipt':
            (now-datetime.fromisoformat(first)).total_seconds() if first else None,
            'reuse':'AS_OF_OBSERVATION' if item['status']=='COMPLETE' else 'UNAVAILABLE_NOT_USED',
            'automatic_age_expiry':False}
    return result


def execute_part1(*, prompt=hidden, get=arm_get, isolate=isolate_network,
                  utc_clock=lambda:datetime.now(timezone.utc), monotonic_clock=time.monotonic,
                  verify_baseline=baseline, recovery=False):
    global CURRENT_STAGE
    CURRENT_STAGE='BASELINE_AND_PUBLIC_PROCEDURE'
    subcheck('STAGE_OPERATION')
    clean_environment()
    if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
    verify_baseline()
    CURRENT_STAGE='ISOLATION_LIBRARY_PREFLIGHT'
    ctypes.CDLL('libseccomp.so.2')  # Fail before account queries if isolation support is absent.
    # Hidden inputs never enter shell history or printed output. The existing CLI receives
    # only the approved management URL, never source, owner, key, credential or local path.
    CURRENT_STAGE='LOCAL_AUTHORIZATION_AND_ALLOWLIST'
    def ask(role, text, *, path=False):
        # Role names are fixed public labels. Never include a value in a marker.
        code='INPUT_'+role
        subcheck(code+'_READ')
        value=prompt(text)
        if path:
            subcheck(code+'_PATH')
            return Path(value)
        return value
    subcheck('AUTHORIZATION_MODE_SELECTION')
    confirmation=RECOVERY_CONFIRMATION if recovery else CONFIRMATION
    entered=ask('CONFIRMATION','Confirm exact allowed Part 1 reads, quiescent existing authorities, trusted custody, '
        'new object-only evidence directory, and sanitized aggregate receipt disclosure. '
        +('Separately authorize offline recovery, read-only retention of the original pending workspace, '
          'unchanged retained management custody, as-of evidence reuse with unresolved current finance '
          'and quota applicability, and local completion with blockers; no Azure refresh. '
          if recovery else '')+'Type '+confirmation+': ')
    subcheck('AUTHORIZATION_CONFIRMATION_MATCH')
    require(entered == confirmation)
    subcheck('SESSION_INITIAL_UTC_READ')
    initial_time=utc_clock()
    require(isinstance(initial_time,datetime) and initial_time.tzinfo is not None,'SESSION_CLOCK_SHAPE')
    subcheck('SESSION_INITIAL_WINDOW')
    start = initial_time.astimezone(timezone.utc)
    deadline = start+timedelta(minutes=30)
    # The management lane cannot import application procedures for its timer.
    # Keep this original UTC/monotonic window across acquisition and later imports.
    subcheck('SESSION_MONOTONIC_ORIGIN_READ')
    origin = monotonic_clock()
    last = start
    def check_time():
        nonlocal last
        previous=CURRENT_CHECK
        subcheck('SESSION_UTC_READ')
        now = utc_clock()
        require(isinstance(now,datetime) and now.tzinfo is not None,'SESSION_CLOCK_SHAPE')
        subcheck('SESSION_UTC_COMPARISON')
        require(last <= now,'SESSION_UTC_ROLLBACK')
        require(now < deadline,'SESSION_UTC_DEADLINE')
        subcheck('SESSION_MONOTONIC_READ')
        elapsed=monotonic_clock()-origin
        require(0 <= elapsed < 1800,'SESSION_MONOTONIC_WINDOW')
        last = now
        subcheck(previous)
    subscription = ask('SUBSCRIPTION','Existing approved subscription UUID (hidden): ')
    source_package = ask('SOURCE_PACKAGE','Existing WP2.1 source package directory (hidden): ',path=True)
    fragment_path = ask('FRAGMENT','Existing approved enrollment fragment file (hidden): ',path=True)
    source_register = ask('SOURCE_REGISTER','Existing separate WP2.1 package integrity register file (hidden): ',path=True)
    fragment_register = ask('FRAGMENT_REGISTER','Existing trusted fragment continuity reference file (hidden; may be same register): ',path=True)
    paths = {k:ask(k.upper(),'Existing approved '+k+' database file (hidden): ',path=True)
             for k in ('security','governance','admission')}
    destination = ask('DESTINATION','New absent private Part 1 evidence directory under approved 0700 parent (hidden): ',path=True)
    retained = ask('RETAINED_WORKSPACE','Existing pending Part 1 evidence directory to preserve read-only (hidden): ',path=True) if recovery else None
    check_time()
    subcheck('OUTPUT_INPUT_SEPARATION')
    require(destination.is_absolute() and destination.name not in {'','..','.'})
    require(destination not in source_package.parents and destination != source_package
            and source_package not in destination.parents
            and all(destination != p.parent and destination not in p.parents
                    for p in (fragment_path,source_register,fragment_register,*paths.values())))
    subcheck('MANAGEMENT_QUERY_PACKET_BUILD')
    account,targets = query_packet(subscription,start)
    if not recovery:
        # Management acquisition occurs BEFORE kernel denial in the original mode only.
        CURRENT_STAGE='BOUNDED_MANAGEMENT_EVIDENCE'
        evidence = acquire(get,targets,account,check=check_time,utc_clock=utc_clock)
    CURRENT_STAGE='KERNEL_NETWORK_ISOLATION'
    subcheck('STAGE_OPERATION')
    counts = isolate()  # No management access is possible after this point.
    check_time()
    CURRENT_STAGE='ISOLATED_APPLICATION_PROCEDURE_IMPORTS'
    source,fin = load_procedures()
    check_time()
    retained_check=lambda:None
    recovery_metadata=None
    if recovery:
        CURRENT_STAGE='RETAINED_MANAGEMENT_VALIDATION'
        subcheck('OUTPUT_INPUT_SEPARATION')
        require(retained.is_absolute() and destination!=retained
                and retained not in destination.parents and destination not in retained.parents
                and retained!=source_package and retained not in source_package.parents
                and source_package not in retained.parents
                and all(retained!=p.parent and retained not in p.parents
                        for p in (fragment_path,source_register,fragment_register,*paths.values())))
        subcheck('RECOVERY_INVENTORY')
        def inventory():
            with fin.directory(retained) as parent:
                require(set(os.listdir(parent))=={'.part1.pending','management.json'})
        inventory()
        subcheck('RECOVERY_PENDING_READ')
        pending_data=fin.read_private(retained/'.part1.pending',limit=262144)
        require(pending_data==b'INCOMPLETE; DO NOT CONSUME\n')
        subcheck('RECOVERY_MANAGEMENT_READ')
        management_data=fin.read_private(retained/'management.json',limit=MAX_BYTES*MAX_PAGES*6)
        evidence,oldest,latest=retained_management(management_data,subscription,utc_clock(),check=check_time)
        def retained_check():
            previous=CURRENT_CHECK
            check_time()
            subcheck('RECOVERY_INPUT_PRESERVATION')
            inventory()
            require(fin.read_private(retained/'.part1.pending',limit=262144)==pending_data
                    and fin.read_private(retained/'management.json',limit=MAX_BYTES*MAX_PAGES*6)==management_data)
            check_time()
            subcheck(previous)
        recovery_metadata={'mode':'OFFLINE_RETAINED_MANAGEMENT',
            'management_sha256':sha256(management_data).hexdigest(),
            'oldest_acquired_at':oldest.isoformat() if oldest else None,
            'latest_completed_at':latest.isoformat() if latest else None,
            'evidence_policy':'AS_OF_REUSE_WITH_SEPARATE_DECISION_L_APPLICABILITY_REVIEW',
            'original_session_closure':'CLOSED_UNSUCCESSFULLY_OPERATOR_REPORTED','original_pending_workspace_preserved':True}
        retained_check()
    # Protected filesystem access and writes start only in the isolated lane.
    subcheck('EVIDENCE_WRITE')
    with fin.directory(destination.parent) as parent:
        require(destination.name not in os.listdir(parent))
        os.mkdir(destination.name,0o700,dir_fd=parent);os.fsync(parent)
    private_write(fin,destination,'.part1.pending',b'INCOMPLETE; DO NOT CONSUME\n')
    if not recovery:
        management_data=(json.dumps(evidence,sort_keys=True,ensure_ascii=True,allow_nan=False,default=str)+'\n').encode()
    require(len(management_data)<=MAX_BYTES*MAX_PAGES*6)
    private_write(fin,destination,'management.json',management_data)
    CURRENT_STAGE='EXISTING_SOURCE_AND_REFERENCE_CONTINUITY'
    subcheck('SOURCE_PACKAGE_INVENTORY')
    with fin.directory(source_package) as parent:
        require(set(os.listdir(parent)) == {source.SOURCE_SHA,'source-approval.json'})
    allowlist = {'source':(source_package/source.SOURCE_SHA,262144),
        'approval':(source_package/'source-approval.json',262144),'fragment':(fragment_path,262144),
        'source_register':(source_register,262144)}
    if fragment_register != source_register: allowlist['fragment_register'] = (fragment_register,262144)
    allowlist.update({k:(p,16777216) for k,p in paths.items()})
    subcheck('OUTPUT_INPUT_SEPARATION')
    require(destination not in [Path(p) for p,_ in allowlist.values()]
            and all(destination != Path(p).parent and destination not in Path(p).parents for p,_ in allowlist.values()))
    def check_boundaries():
        check_time()
        retained_check()
    originals,check = fin.pin_inputs(allowlist,authorized=True,check_time=check_boundaries,observe=pin_observer)
    subcheck('SOURCE_REGISTER_MATCH')
    known_reference(originals['source_register'],[sha256(originals[k]).hexdigest() for k in ('source','approval')])
    subcheck('FRAGMENT_REGISTER_MATCH')
    known_reference(originals.get('fragment_register',originals['source_register']),[sha256(originals['fragment']).hexdigest()])
    subcheck('FRAGMENT_RECORD')
    enrollment = source.record(originals['fragment'])['enrollment']
    subcheck('CANONICAL_OWNER_BINDING')
    scope = source.fragment(originals['fragment'],enrollment)
    subcheck('SOURCE_APPROVAL_VALIDATION')
    approval = source.validate_source(originals['source'],originals['approval'],scope,utc_clock())
    preservation_check=check
    def check():
        previous=CURRENT_CHECK
        preservation_check()
        subcheck('SOURCE_APPROVAL_CURRENT')
        require(approval.approved_at <= utc_clock() < approval.expires_at)
        subcheck(previous)
    subcheck('SOURCE_APPROVAL_EXPIRY_MATCH')
    require(approval.expires_at == datetime(2026,12,31,23,59,59,tzinfo=timezone.utc))
    CURRENT_STAGE='READ_ONLY_HISTORICAL_AUTHORITY_INSPECTION'
    subcheck('HISTORY_INSPECTION')
    history = fin.inspect_history(paths,authorized=True,quiescent=True,check=check)
    subcheck('HISTORY_BINDING')
    gov,adm,sec = (history[k]['tables'] for k in ('governance','admission','security'))
    require(len(gov['configuration'])==1 and gov['configuration'][0]['singleton']==1)
    catalog = fin.PricingCatalog.model_validate(source.record(gov['configuration'][0]['catalog'].encode()))
    policy = fin.QuotaPolicy.model_validate(source.record(gov['configuration'][0]['policy'].encode()))
    require(catalog.currency=='EUR')
    # Existing binding is evidence, never replace it with a new quota identity.
    require(policy.evaluation is not None and scope in policy.evaluation.scopes)
    key=policy.evaluation.provider_key
    shared=[r for r in adm['quota_policy'] if r['quota']==key]
    require(len(shared)==1)
    admission=fin.AdmissionPolicy.model_validate(source.record(shared[0]['policy'].encode()))
    policy.evaluation.validate_authorities(paths['governance'],paths['admission'],key,admission)
    require(admission.model_dump()==dict(rpm=2,tpm=30000,concurrent=2,interactive_rpm=1,
        interactive_tpm=2000,interactive_slots=1,per_job_rpm=1,per_job_concurrent=1))
    principal=[r for r in sec['principals'] if r['owner']==str(scope.owner)]
    require(len(principal)==1 and principal[0]['tenant']==str(scope.tenant) and principal[0]['kind']=='user'
        and principal[0]['disabled']==0 and source.record(principal[0]['identity'].encode())==list(enrollment))
    states={name:sum(r['state']==name for r in gov['reservations']) for name in
            ('SETTLED','RELEASED','RESERVED','ADMITTING','STARTED','UNKNOWN')}
    require(sum(states.values())==len(gov['reservations']))
    active=sum(bool(r['active']) for r in adm['inference_calls'])
    rows=[r for r in gov['reservations'] if r['tenant']==str(scope.tenant)]
    _,owner_limits,tenant_limits=policy.select(scope)
    headroom={'owner':fin.impact([r for r in rows if r['owner']==str(scope.owner)],owner_limits,utc_clock().timestamp()),
              'tenant':fin.impact(rows,tenant_limits,utc_clock().timestamp())}
    # Exact expected baseline is a finding, not grounds for altering the actual records.
    historical_match=(states['SETTLED']==21 and sha256(catalog.model_dump_json().encode()).hexdigest()
        =='59c90a122e3db199848ae0817218bc4286bab80b22920a0916d8f5a54426dd37')
    with localcontext() as ctx:
        ctx.prec=60
        settled=[r for r in gov['reservations'] if r['state']=='SETTLED']
        historical_match = historical_match and (
            sum(r['actual_input'] for r in settled)==37960
            and sum(r['actual_output'] for r in settled)==17686
            and sum((Decimal(r['actual_cost']) for r in settled),Decimal(0))==Decimal('0.096622438888586624'))
    check()
    with fin.directory(destination) as parent:
        os.mkdir('objects',0o700,dir_fd=parent);os.fsync(parent)
    CURRENT_STAGE='OWNER_BOUND_OBJECT_ONLY_PLAN'
    subcheck('OBJECT_PLAN')
    managed,planning=profiles(fin)
    plan=fin.reconstruct(source,source=originals['source'],approval_raw=originals['approval'],
        fragment_raw=originals['fragment'],enrollment=enrollment,
        fragment_reference=sha256(originals['fragment']).hexdigest(),
        package_references={'source':sha256(originals['source']).hexdigest(),'approval':sha256(originals['approval']).hexdigest()},
        managed_raw=fin.encoded(managed),planning_raw=fin.encoded(planning),objects=destination/'objects',
        extracted_at=utc_clock(),now=utc_clock(),authorized=True,check=check)
    rate_status='NOT_ESTABLISHED'
    try:
        rates=rate_observation(evidence);rate_status=rates['status']
    except Exception:
        rates={'status':'AMBIGUOUS_OR_UNSUPPORTED_CURRENT_PRICE_RECORDS'}
    if recovery and rate_status=='CURRENT_SUBSCRIPTION_OBSERVATION_NOT_FINAL_INVOICE':
        rate_status='RETAINED_SUBSCRIPTION_OBSERVATION_REQUIRES_APPLICABILITY_REVIEW'
        rates={**rates,'status':rate_status}
    forecast_status='BLOCKED_OBLIGATIONS_OR_PRICING'
    conditional_costs=None
    if not active and not any(states[k] for k in ('RESERVED','ADMITTING','STARTED','UNKNOWN')):
        try:
            with localcontext() as ctx:
                ctx.prec=60
                price=catalog.price('openai_compatible',MODEL)
                managed_cost,chat_cost=price.cost(24800,3000),price.cost(25000,3000)
                conditional_costs={'managed':str(3*managed_cost),'intended':str(4*managed_cost+chat_cost),
                    'pilot':str(6*managed_cost),'capacity':str(6*managed_cost+chat_cost),
                    'basis':'EXISTING_APPROVED_CATALOG; CURRENT_APPLICABILITY_REQUIRES_FINANCIAL_ACCEPTANCE'}
                calls=[dict(at=utc_clock().timestamp()+61*i,input=24800 if i<6 else 25000,
                    output=3000,provider='openai_compatible',model=MODEL,
                    workload='DOCUMENT_BACKGROUND' if i<3 else 'INTERACTIVE') for i in range(7)]
                recent=any(r['started']>utc_clock().timestamp()-61 for r in adm['inference_calls'])
                require(not recent)
                fin.capacity_forecast(policy,catalog,scope,rows,calls,now=calls[0]['at'])
                forecast_status='FITS_HISTORICAL_SELECTED_LIMITS_NOT_NEW_ALLOCATION_OR_EXECUTION_AUTHORIZATION'
        except Exception:
            forecast_status='BLOCKED_CURRENT_CAPACITY_OR_UNSUPPORTED_CATALOG'
    def response(name):
        item=evidence[name]
        return item['pages'][0]['response'] if item['status']=='COMPLETE' else {}
    sub,resource,deployment=response('subscription'),response('account'),response('deployment')
    props=deployment.get('properties',{});model=props.get('model',{})
    target_match=(sub.get('subscriptionId')==subscription and sub.get('displayName')=='ECI-Development'
        and sub.get('state')=='Enabled' and str(resource.get('id','')).lower()==account.lower()
        and resource.get('location')=='spaincentral' and str(deployment.get('id','')).lower()==(account+'/deployments/'+MODEL).lower()
        and model.get('name')=='gpt-5.4-mini' and model.get('version')=='2026-03-17'
        and deployment.get('sku',{}).get('name')=='GlobalStandard')
    capacity=deployment.get('sku',{}).get('capacity')
    capacity=capacity if type(capacity) is int and 0<capacity<=1000000 else None
    rpm=None
    observed_tpm=None
    for limit in props.get('rateLimits',[]):
        count,period=limit.get('count'),limit.get('renewalPeriod')
        if type(count) is int and type(period) is int and 0<count<=1000000 and 0<period<=3600:
            per_minute=Decimal(count)*60/period
            if per_minute==per_minute.to_integral_value():
                if limit.get('key')=='request': rpm=int(per_minute)
                if limit.get('key')=='token': observed_tpm=int(per_minute)
    # Allocation's accepted unit mapping is reused only for exact unchanged model/SKU.
    quota_match=target_match and capacity==30 and rpm==30 and observed_tpm in (None,30000)
    obligations_clear=not active and not any(states[k] for k in ('RESERVED','ADMITTING','STARTED','UNKNOWN'))
    billing_summaries={}
    for label in ('november','december'):
        try: billing_summaries[label]=usage_summary(evidence[label])
        except Exception: billing_summaries[label]={'status':'UNSUPPORTED_BILLING_FIELDS','observed_eur':None}
    check()
    CURRENT_STAGE='PRIVATE_EVIDENCE_AND_SANITIZED_RECEIPT_READBACK'
    subcheck('EVIDENCE_WRITE')
    private_payload={'version':'phase19-wp23-part1-evidence/1','start':start.isoformat(),
        'deadline':deadline.isoformat(),'management':evidence,'history':history,'plan':plan,
        'rates':rates,'headroom':headroom,'source_approval':source.record(originals['approval']),
        'input_digests':{k:sha256(v).hexdigest() for k,v in originals.items()},
        'provider_binding':{'key':key,'admission':admission.model_dump(mode='json')}}
    if recovery:
        recovery_metadata['observations']=retained_observations(evidence,utc_clock())
        private_payload['recovery']=recovery_metadata
    # Decimal values stay exact strings in retained evidence; original CLI bytes are parsed exactly.
    private_data=(json.dumps(private_payload,sort_keys=True,ensure_ascii=True,allow_nan=False,default=str)+'\n').encode()
    require(len(private_data)<=MAX_BYTES*MAX_PAGES*6)
    private_write(fin,destination,'evidence.json',private_data)
    check()
    receipt={'RECEIPT_VERSION':'phase19-wp23-part1-sanitized/1','AUTHORIZATION':'PART_1_ONLY_CONFIRMED_LOCALLY',
        'SESSION_START_UTC':start.isoformat(),'SESSION_DEADLINE_UTC':deadline.isoformat(),
        'TARGET_MATCH':bool(target_match),'PROVIDER_QUOTA_MATCH':bool(quota_match),
        'OBSERVED_CAPACITY':capacity,'OBSERVED_RPM':rpm,'TPM_FROM_ACCEPTED_UNCHANGED_ALLOCATION':30000 if quota_match else None,
        'OBSERVED_TPM_IF_REPORTED':observed_tpm,
        'BILLING_QUERY_STATUS':{k:{'status':evidence[k]['status'],'pages':len(evidence[k]['pages']),
            'rows':len(evidence[k]['rows']),'last_next_link_null':evidence[k]['last_next_link_null']}
            for k in ('november','december')},
        'MANAGEMENT_QUERY_STATUS':{k:v['status'] for k,v in evidence.items()},
        'BILLING_FINALITY':'ESTIMATED; EMPTY IS NOT ZERO; MCA TYPICALLY 8-24H, PAYG UP TO 72H',
        'BILLING_RESOURCE_OBSERVATIONS':billing_summaries,
        'DECEMBER_PRICING':rates,'CURRENT_TARIFF_ACCEPTED':False,
        'HISTORICAL_BASELINE_CATALOG_AND_MINIMUM_COUNT_MATCH':historical_match,
        'OBLIGATION_COUNTS':states,'ACTIVE_ADMISSIONS':active,'CURRENT_OWNER_TENANT_HEADROOM':headroom,
        'OBLIGATIONS_CLEAR':obligations_clear,'SHARED_BINDING':'EXACT_HISTORICAL_KEY_AND_POLICY_MATCH',
        'SHARED_CONSUMERS':'REQUIRES_CUSTODIAN_EXCLUSIVE_USE_CONFIRMATION_BEFORE_DECISION_L',
        'SOURCE_PACKAGE_INTEGRITY':'MATCH_EXISTING_SEPARATE_REGISTER',
        'SOURCE_OWNER_BINDING':'MATCH_TRUSTED_FRAGMENT_AND_HISTORICAL_PRINCIPAL',
        'OWNER_BOUND_PLAN':{'native_units':1,'text_blocks':22,'chunks':1,'structural_reducers':1,'root_reducers':1,
            'managed_calls':plan['managed_calls'],'durable_steps':plan['durable_steps'],'stages':plan['stages']},
        'CAPACITY_FORECAST_STATUS':forecast_status,'CONDITIONAL_EXISTING_CATALOG_MODEL_COSTS':conditional_costs,
        'OTHER_DEPLOYMENTS_IN_RESOURCE':max(0,len(evidence['deployments']['rows'])-1) if evidence['deployments']['status']=='COMPLETE' else None,
        'CHAT_ENFORCEABLE_INPUT':25000,'MAXIMUM_INTENDED_CALLS':5,'CAPACITY_FORECAST_CALLS':7,
        'HISTORICAL_INPUTS_UNCHANGED':True,'LOCAL_NETWORK_AUDIT_COUNTS':counts,
        'ISOLATION_SELF_CHECKS_DENIED':2,'REAL_PROVIDER_REQUESTS':0,'PRODUCTION_AUTHORITIES_INITIALIZED':False,
        'SOURCE_APPROVAL_REISSUED':False,'FINANCIAL_ALLOCATION_APPROVED':False,
        'FINANCIAL_PACKAGE_PUBLISHED':False,'PAID_INFERENCE_AUTHORIZED':False,
        'PRIVATE_IDENTITIES_PATHS_KEYS_RECORDS_DIGESTS_DISCLOSED':False}
    if recovery:
        receipt.update(RECOVERY_MODE='OFFLINE_RETAINED_MANAGEMENT',
            RECOVERY_AUTHORIZATION='SEPARATELY_CONFIRMED_LOCALLY',MANAGEMENT_EVIDENCE_REUSED=True,
            MANAGEMENT_QUERIES_PERFORMED=0,ORIGINAL_PENDING_WORKSPACE_PRESERVED=True,
            ORIGINAL_SESSION_CLOSURE='CLOSED_UNSUCCESSFULLY_OPERATOR_REPORTED',
            LOCAL_PART1_STATUS='COMPLETE',
            MANAGEMENT_MATCH_BASIS='RETAINED_ACQUISITION_TIMES_NOT_CURRENT_REVALIDATION',
            MANAGEMENT_OBSERVATIONS=retained_observations(evidence,utc_clock()),
            CURRENT_DEPLOYMENT_CONFIGURATION_VERIFIED=False,CURRENT_PROVIDER_QUOTA_VERIFIED=False,
            CURRENT_DECEMBER_EXPOSURE_ESTABLISHED=False,
            LOCAL_OBLIGATIONS_BASIS='FRESH_QUIESCENT_HISTORICAL_AUTHORITY_SNAPSHOT_NOT_ALL_CLOUD_CONSUMERS',
            DECISION_L_REVIEW_REQUIREMENTS=['DEPLOYMENT_QUOTA_APPLICABILITY_AND_CHANGE_REVIEW',
                'CURRENT_DECEMBER_EXPOSURE_AND_SHARED_CONSUMERS','APPLICABLE_DECEMBER_TARIFF_ACCEPTANCE'])
    require(counts=={'connect':0,'dns':0,'bind':0})
    receipt['PART1_STATUS']='EVIDENCE_READY_FOR_DECISION_L_REVIEW' if (
        not recovery and target_match and quota_match and obligations_clear and historical_match
        and rate_status=='CURRENT_SUBSCRIPTION_OBSERVATION_NOT_FINAL_INVOICE'
        and forecast_status=='FITS_HISTORICAL_SELECTED_LIMITS_NOT_NEW_ALLOCATION_OR_EXECUTION_AUTHORIZATION'
        and all(evidence[k]['status']=='COMPLETE' for k in evidence)) else 'PARTIAL_WITH_BLOCKERS'
    check()
    receipt['SESSION_COMPLETION_UTC']=utc_clock().astimezone(timezone.utc).isoformat()
    receipt['OPERATIONAL_SESSION_CLOSED']=True
    encoded=(json.dumps(receipt,sort_keys=True,ensure_ascii=True,allow_nan=False,default=str)+'\n').encode()
    private_write(fin,destination,'receipt.json',encoded)
    check()
    with fin.directory(destination) as parent:
        subcheck('FINAL_INVENTORY')
        require(set(os.listdir(parent))=={'.part1.pending','objects','management.json','evidence.json','receipt.json'})
        os.unlink('.part1.pending',dir_fd=parent);os.fsync(parent)
    check()
    return receipt


HISTORY_TABLES = {'security':('principals','documents','grants','audit','purge'),
    'governance':('configuration','reservations','events'),
    'admission':('quota_policy','inference_calls')}


def history_probe(results, identifier, action, accept=lambda value:True):
    """Only fixed identifiers and PASS/FAIL leave this diagnostic, never values/errors."""
    results[identifier]='FAIL'  # Preserve the exact location even on interruption.
    try:
        value=action()
        passed=bool(accept(value))
    except Exception:
        value,passed=None,False
    results[identifier]='PASS' if passed else 'FAIL'
    return passed,value


def history_schema_diagnostic(fin, results):
    import ast
    import inspect
    def mapping(statements):
        require(type(statements) is tuple and statements and all(type(s) is str for s in statements))
        return {s.split()[2]:s for s in statements}
    def extract(tree):
        return next(ast.literal_eval(n.value) for n in ast.walk(tree) if isinstance(n,ast.Assign)
            and any(isinstance(t,ast.Name) and t.id=='schema' for t in n.targets))
    def production_admission():
        # Whole-module AST preserves whitespace *inside* multiline string literals.
        require(Path(inspect.getsourcefile(fin.SQLiteInferenceAdmission))==ROOT/'llm/admission.py')
        tree=ast.parse((ROOT/'llm/admission.py').read_text())
        cls=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='SQLiteInferenceAdmission')
        method=next(n for n in cls.body if isinstance(n,ast.FunctionDef) and n.name=='__init__')
        return mapping(extract(method))
    current,production={},{}
    for role,attribute in (('security','SECURITY_SCHEMA'),('governance','FINANCE_SCHEMA')):
        ok,schema=history_probe(results,'HISTORY_'+role.upper()+'_SCHEMA_DEPENDENCY',
            lambda attribute=attribute:mapping(getattr(fin,attribute)))
        if ok: current[role]=production[role]=schema
    ok,schema=history_probe(results,'HISTORY_ADMISSION_EXTRACT_CURRENT',lambda:mapping(fin.admission_schema()))
    if ok: current['admission']=schema
    ok,schema=history_probe(results,'HISTORY_ADMISSION_EXTRACT_PRODUCTION',production_admission)
    if ok: production['admission']=schema
    history_probe(results,'HISTORY_ADMISSION_LITERAL_CONTINUITY',
        lambda:current.get('admission')==production.get('admission')
        and 'admission' in current and 'admission' in production, bool)
    return current,production


def history_database_diagnostic(fin, role, path, current, production, results):
    import sqlite3
    prefix='HISTORY_'+role.upper()+'_'
    def probe(suffix, action, accept=lambda value:True):
        return history_probe(results,prefix+suffix,action,accept)
    def listing():
        with fin.directory(path.parent) as parent: return set(os.listdir(parent))
    def sidecars(when):
        ok,names=probe('DIRECTORY_'+when,listing)
        if not ok: return False
        absent=[]
        for suffix,tag in (('-wal','WAL'),('-shm','SHM'),('-journal','JOURNAL')):
            passed,_=probe(tag+'_ABSENT_'+when,lambda suffix=suffix:path.name+suffix not in names,bool)
            absent.append(passed)
        return all(absent)
    def metadata():
        info=path.stat(follow_symlinks=False)
        return info.st_dev,info.st_ino,info.st_mtime_ns,info.st_ctime_ns
    absolute,_=probe('ABSOLUTE_PATH',path.is_absolute,bool)
    filename,_=probe('APPROVED_FILENAME',lambda:'.env' not in path.name.lower(),bool)
    if not absolute or not filename: return
    no_sidecars=sidecars('BEFORE')
    read_ok,before=probe('PRIVATE_READ_BEFORE',lambda:fin.read_private(path,limit=16777216))
    stat_ok,info=probe('METADATA_BEFORE',metadata)
    db=None
    try:
        ready,_=probe('SQL_PREREQUISITES',lambda:no_sidecars and read_ok and stat_ok,bool)
        if not ready: return
        opened,db=probe('RO_IMMUTABLE_CONNECTION',lambda:sqlite3.connect(path.as_uri()+'?mode=ro&immutable=1',uri=True))
        if not opened: return
        probe('ROW_FACTORY',lambda:setattr(db,'row_factory',sqlite3.Row))
        probe('QUERY_ONLY_SET',lambda:db.execute('PRAGMA query_only=ON'))
        query_only,_=probe('QUERY_ONLY_VERIFIED',lambda:db.execute('PRAGMA query_only').fetchone()[0],lambda value:value==1)
        version,_=probe('VERSION_ONE',lambda:db.execute('PRAGMA user_version').fetchone()[0],lambda value:value==1)
        integrity,_=probe('INTEGRITY_OK',lambda:[r[0] for r in db.execute('PRAGMA integrity_check')],lambda value:value==['ok'])
        fetched,actual=probe('SCHEMA_READ',lambda:{r['name']:r['sql'] for r in db.execute(
            "SELECT name,sql FROM sqlite_master WHERE name NOT LIKE 'sqlite_%'")})
        expected=current.get(role)
        native=production.get(role)
        probe('SCHEMA_OBJECT_SET_CURRENT',lambda:fetched and expected is not None and set(actual)==set(expected),bool)
        probe('SCHEMA_EXACT_CURRENT',lambda:fetched and expected is not None and actual==expected,bool)
        native_match,_=probe('SCHEMA_EXACT_PRODUCTION',lambda:fetched and native is not None and actual==native,bool)
        trusted_tables,_=probe('TABLE_READ_PREREQUISITES',lambda:query_only and version and integrity
            and native_match and {name for name,sql in native.items() if sql.startswith('CREATE TABLE ')}
            ==set(HISTORY_TABLES[role]),bool)
        if trusted_tables:
            for name in HISTORY_TABLES[role]:
                # Trusted public names only. Materialize exactly as inspect_history,
                # then discard records; not even row counts enter the result.
                inspected,count=probe('TABLE_'+name.upper()+'_READ',
                    lambda name=name:len([dict(r) for r in db.execute(f'SELECT * FROM {name} LIMIT 10001')]))
                if inspected:
                    probe('TABLE_'+name.upper()+'_ROW_LIMIT',lambda count=count:count<=10000,bool)
    finally:
        if db is not None: probe('CONNECTION_CLOSED',db.close)
        sidecars('AFTER')
        final_read,after=probe('PRIVATE_READ_AFTER',lambda:fin.read_private(path,limit=16777216))
        final_stat,final=probe('METADATA_AFTER',metadata)
        preserved,_=probe('PRESERVATION_PREREQUISITES',lambda:read_ok and stat_ok and final_read and final_stat,bool)
        if preserved:
            probe('BYTES_PRESERVED',lambda:before==after,bool)
            probe('METADATA_PRESERVED',lambda:info==final,bool)


def history_diagnostic_main(*, prompt=hidden, isolate=isolate_network, verify_baseline=baseline):
    """Operator-only read diagnostic. No recovery, constructors, writes or transport."""
    results={}
    step='HISTORY_DIAGNOSTIC_SETUP'
    def needed(identifier, action, accept=lambda value:True):
        nonlocal step
        step=identifier
        ok,value=history_probe(results,identifier,action,accept)
        require(ok)
        return value
    try:
        needed('HISTORY_DIAGNOSTIC_TERMINAL',lambda:os.geteuid()!=0 and sys.stdin.isatty() and sys.stderr.isatty(),bool)
        needed('HISTORY_DIAGNOSTIC_ENVIRONMENT',clean_environment)
        if str(ROOT) not in sys.path: sys.path.insert(0,str(ROOT))
        needed('HISTORY_DIAGNOSTIC_BASELINE',verify_baseline)
        counts=needed('HISTORY_DIAGNOSTIC_ISOLATION',isolate)
        _,fin=needed('HISTORY_DIAGNOSTIC_IMPORTS',load_procedures)
        paths={}
        for role in HISTORY_TABLES:
            subcheck('INPUT_'+role.upper()+'_READ')
            paths[role]=needed('HISTORY_'+role.upper()+'_INPUT',
                lambda role=role:Path(prompt('Approved quiescent historical '+role+' database file (hidden; diagnostic only): ')))
        needed('HISTORY_DIAGNOSTIC_DISTINCT_PATHS',lambda:len(set(paths.values()))==3,bool)
        step='HISTORY_DIAGNOSTIC_SCHEMA_DEPENDENCIES'
        current,production=history_schema_diagnostic(fin,results)
        for role in HISTORY_TABLES:
            step='HISTORY_'+role.upper()+'_DIAGNOSTIC_COMPLETED'
            history_database_diagnostic(fin,role,paths[role],current,production,results)
            results[step]='PASS'
        needed('HISTORY_DIAGNOSTIC_NETWORK_ZERO',lambda:counts=={'connect':0,'dns':0,'bind':0},bool)
        results['HISTORY_DIAGNOSTIC_COMPLETED']='PASS'
    except BaseException:
        results[step]='FAIL'
        results['HISTORY_DIAGNOSTIC_COMPLETED']='FAIL'
    print(json.dumps(results,sort_keys=True))
    return 0 if all(value=='PASS' for value in results.values()) else 1


def main(argv=()):
    if tuple(argv)==('--diagnose-history',):
        return history_diagnostic_main()
    try:
        subcheck('CLI_ARGUMENTS')
        require(tuple(argv) in ((),('--recover',)))
        subcheck('OPERATOR_NON_ROOT')
        require(os.geteuid()!=0)
        subcheck('OPERATOR_STDIN_TTY')
        require(sys.stdin.isatty())
        subcheck('OPERATOR_STDERR_TTY')
        require(sys.stderr.isatty())
        subcheck('LOCAL_UMASK')
        os.umask(0o077)
        receipt=execute_part1(recovery=True) if argv else execute_part1()
    except BaseException:
        # Never stringify exceptions or let a traceback expose an input/record.
        print(json.dumps({'PART1_STATUS':'STOP_RECONCILE_PRIVATELY','OPERATIONAL_SESSION_CLOSED':False,
            'STOP_STAGE':CURRENT_STAGE,
            'STOP_SUBCHECK':CURRENT_CHECK if CURRENT_CHECK in CHECK_CODES else 'STAGE_OPERATION',
            'ACTUAL_COMPLETION_NOT_ESTABLISHED':True,'RETRY_AUTHORIZED':False,
            'CURRENT_TARIFF_ACCEPTED':False,
            'REAL_PROVIDER_REQUESTS':0,'FINANCIAL_ALLOCATION_APPROVED':False,'FINANCIAL_PACKAGE_PUBLISHED':False}))
        return 1
    print(json.dumps(receipt,sort_keys=True,ensure_ascii=True,allow_nan=False,default=str))
    return 0


if __name__=='__main__':
    raise SystemExit(main(sys.argv[1:]))
