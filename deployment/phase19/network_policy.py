"""Root-custodied Phase 19 IP containment; never imported by application code.

Run the installed copy with system Python, -I, and a private root-owned policy.
Only the PolyMind-owned inet table is changed. Docker remains on iptables-nft.
No socket content, credentials, DNS questions or subprocess stderr are logged.
"""
import argparse
import hashlib
import ipaddress
import json
import math
import os
import re
import stat
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

TABLE = "polymind19"
MARKER = "PolyMind phase19 IP containment v1"
BRIDGES = {"api": "pm19-api", "ui": "pm19-ui", "backend": "pm19-back", "frontend": "pm19-front"}
NETWORKS = {k: "polymind19_" + v for k, v in {
    "api": "api_egress", "ui": "ui_egress", "backend": "backend", "frontend": "frontend"}.items()}
SERVICES = {"api", "ui", "gateway", "redis", "chroma"}
ATTACHMENTS = {"api": {"api", "backend"}, "ui": {"ui", "backend", "frontend"},
               "gateway": {"frontend"}, "redis": {"backend"}, "chroma": {"backend"}}
PROFILES = {"provider", "api_identity", "ui_identity", "host_https", "host_udp"}
SET_TYPES = {"provider": "ipv4_addr", "api_identity": "ipv4_addr", "ui_identity": "ipv4_addr",
             "host_https": "ipv4_addr", "host_udp": "ipv4_addr",
             "api_binding": "ether_addr . ipv4_addr", "ui_binding": "ether_addr . ipv4_addr",
             "api_return": "ipv4_addr", "ui_return": "ipv4_addr",
             "gateway": "ipv4_addr"}
MAX_AGE = 60
APPLY_MARGIN = 10  # Greater than the bounded nft subprocess runtime (8 seconds).
DNS = "168.63.129.16"
PROVENANCE = Path("/run/polymind-network/provenance.json")
CONTAINMENT = "/usr/local/lib/polymind/network_containment.py"
APPLICATION_SETS = {"provider", "api_identity", "ui_identity", "api_binding", "ui_binding",
                    "api_return", "ui_return", "gateway"}


def containment_phase():
    return command(["/usr/bin/python3", "-I", CONTAINMENT, "reconcile"], timeout=15).strip()


class PolicyError(ValueError):
    """A closed policy is required; details stay out of public logs."""


def failure(stage, error, *, action='bootstrap'):
    """Only fixed stages, bounded types and numeric metadata cross the log boundary."""
    kind = type(error).__name__
    if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]{0,40}', kind):
        kind = 'Error'
    reasons = {'untrusted input parent': 'INPUT_PARENT', 'private input parent required': 'INPUT_PARENT_MODE',
               'untrusted input': 'INPUT_CUSTODY', 'input changed during read': 'INPUT_CHANGED',
               'bootstrap inputs changed': 'INPUT_CHANGED', 'subprocess failure': 'SUBPROCESS',
               'management bootstrap unavailable': 'MANAGEMENT_DNS', 'management bootstrap expired': 'MANAGEMENT_EXPIRED',
               'management bootstrap outside window': 'MANAGEMENT_WINDOW',
               'flow offload incompatible with per-packet expiry': 'FLOW_OFFLOAD',
               'table ownership conflict': 'TABLE_OWNERSHIP'}
    reason = reasons.get(str(error), 'REFUSED')
    fields = [f'action={action}', f'stage={stage}', f'reason={reason}', f'type={kind}']
    for key in ('errno', 'returncode'):
        value = getattr(error, key, None)
        if type(value) is int:
            fields.append(f'{key}={value}')
    child = getattr(error, 'child_stage', None)
    if child is not None and re.fullmatch(r'[a-z-]{1,48}', child):
        fields.append('child_stage=' + child)
    return 'network-policy: closed; operator review required; ' + ' '.join(fields)


def command(args, *, data=None, timeout=8):
    result = subprocess.run(args, input=data, text=True, capture_output=True,
                            timeout=timeout, check=False, env=dict(os.environ, TZ="UTC"))
    if result.returncode or len(result.stdout) > 262144:
        error = PolicyError("subprocess failure")
        error.returncode = result.returncode
        if args[:2] == ['/usr/bin/python3', '-I'] and CONTAINMENT in args:
            match = re.search(r'\bstage=([a-z-]{1,48})\b', result.stderr[:1024])
            if match:
                error.child_stage = match[1]
        raise error
    return result.stdout


def utc(value):
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", value):
        raise PolicyError("invalid UTC bound")
    return datetime.fromisoformat(value.replace("Z", "+00:00")).timestamp()


def name(value):
    if not isinstance(value, str) or len(value) > 253:
        raise PolicyError("invalid approved name")
    value = value.lower().rstrip(".")
    if not re.fullmatch(r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z][a-z0-9-]{0,62}", value):
        raise PolicyError("invalid approved name")
    return value


def public_address(value, denied):
    addr = ipaddress.ip_address(value)
    special = (addr.is_multicast or addr.is_reserved or addr.is_unspecified
               or addr.is_loopback or addr.is_link_local)
    if (not addr.is_global or special or str(addr) == DNS
            or any(addr.version == net.version and addr in net for net in denied)):
        raise PolicyError("prohibited destination")
    return str(addr)


def validate(doc):
    if doc.get("version") != "phase19-network/1":
        raise PolicyError("policy version")
    start, end = utc(doc["valid_from"]), utc(doc["valid_until"])
    window = doc["window"]
    if not start < end or not start <= utc(window["from"]) < utc(window["until"]) <= end:
        raise PolicyError("window outside policy")
    if type(window["provider_enabled"]) is not bool:
        raise PolicyError("invalid provider state")
    if window["provider_enabled"] and not window.get("independent_execution_reference"):
        raise PolicyError("no separate execution reference")
    if set(doc["names"]) != PROFILES:
        raise PolicyError("profile inventory")
    for profile, names in doc["names"].items():
        minimum = 0 if profile == "host_udp" else 1
        if not isinstance(names, list) or not minimum <= len(names) <= 8:
            raise PolicyError("missing approved names")
        if len(set(names)) != len(names) or any(name(n) != n for n in names):
            raise PolicyError("noncanonical names")
        if profile == "provider" and len(names) != 1:
            raise PolicyError("exact provider required")
    if set(doc["images"]) != SERVICES or any(
        not re.fullmatch(r"sha256:[0-9a-f]{64}", image) for image in doc["images"].values()
    ):
        raise PolicyError("reviewed image inventory")
    if doc["images"]["api"] != doc["images"]["ui"] or doc["images"]["api"] != doc["images"]["gateway"]:
        raise PolicyError("application image divergence")
    peer = ipaddress.ip_address(doc["operator_peer"])
    if peer.version != 4 or peer not in ipaddress.ip_network("100.64.0.0/10"):
        raise PolicyError("exact enrolled Tailscale peer required")
    if not re.fullmatch(r"[a-zA-Z0-9_.-]{1,15}", doc["platform_interface"]):
        raise PolicyError("platform interface")
    # Actual VNet/AKS/metadata routes must be reviewed; no empty exclusion list.
    denied = [ipaddress.ip_network(n, strict=True) for n in doc["denied_networks"]]
    if not denied:
        raise PolicyError("missing private/AKS exclusions")
    return doc


def private_json(path):
    return policy_input(path)[1]


def strict_json(raw):
    def unique(items):
        result = {}
        for key, value in items:
            if key in result:
                raise PolicyError('duplicate input field')
            result[key] = value
        return result
    return json.loads(raw, object_pairs_hook=unique)


def protected_bytes(path, mode, limit, *, private_parent=False):
    """Bounded pinned read; no supported writer may publish inputs during use."""
    path = Path(path)
    for parent in path.parents:
        info = parent.lstat()
        if not stat.S_ISDIR(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o022:
            raise PolicyError('untrusted input parent')
    if private_parent and stat.S_IMODE(path.parent.lstat().st_mode) != 0o700:
        raise PolicyError('private input parent required')
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_CLOEXEC)
    try:
        def identity(info):
            if (not stat.S_ISREG(info.st_mode) or info.st_uid != 0 or info.st_gid != 0
                    or info.st_nlink != 1 or stat.S_IMODE(info.st_mode) != mode or info.st_size > limit):
                raise PolicyError('untrusted input')
            return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)
        first = identity(os.fstat(fd))
        raw = os.read(fd, limit + 1)
        if len(raw) != first[2] or len(raw) > limit or identity(os.fstat(fd)) != first or identity(path.lstat()) != first:
            raise PolicyError('input changed during read')
        return raw, first
    finally:
        os.close(fd)


def load_program(raw, path):
    """Compile EXACT captured source for both application and expected semantics.

    This is the already reviewed, root-custodied installed policy program, not a
    caller-selected dependency. Live program replacement is unsupported.
    """
    scope = {'__name__': 'polymind_policy_snapshot', '__file__': str(path)}
    exec(compile(raw, str(path), 'exec', dont_inherit=True), scope)
    return scope


def policy_input(path):
    raw, identity = protected_bytes(path, 0o600, 32768, private_parent=True)
    return raw, validate(strict_json(raw)), identity


def input_context(policy_raw, program_raw, cleared):
    if set(cleared) != {'id', 'boot'}:
        raise PolicyError('unbound bootstrap attempt')
    return dict(version='phase19-bootstrap-input/1', id=cleared['id'], boot=cleared['boot'],
                policy=hashlib.sha256(policy_raw).hexdigest(), program=hashlib.sha256(program_raw).hexdigest())


def nft_tokens(raw):
    """Only the bounded, non-escaped listing grammar emitted by this program.

    Preserve rule boundaries and ordering. Never execute observed text. Unknown
    nft printer dialects fail closed until reviewed against the guest version.
    """
    if len(raw) > 262144:
        raise PolicyError('oversized enforcement listing')
    raw = re.sub(r' # handle [0-9]+(?=\n|$)', '', raw)
    if '\\' in raw or '#' in raw:
        raise PolicyError('unsupported enforcement listing')
    tokens, end = [], 0
    for match in re.finditer(r'"[^"\n]*"|[{};,\n]|[^\s{};,"\\]+', raw):
        if raw[end:match.start()].strip(): raise PolicyError('malformed enforcement token')
        tokens.append(match[0]); end = match.end()
    if raw[end:].strip(): raise PolicyError('malformed enforcement token')
    return tokens


def statements(tokens):
    result, current, depth = [], [], 0
    for token in tokens:
        if token == '{': depth += 1
        if token == '}': depth -= 1
        if depth < 0: raise PolicyError('unbalanced enforcement')
        if token in {'\n', ';'} and depth == 0:
            if current: result.append(current); current = []
        else:
            current.append(token)
    if depth: raise PolicyError('unbalanced enforcement')
    if current: result.append(current)
    return result


def scalar(token):
    return token[1:-1] if token.startswith('"') and token.endswith('"') else token


def rule_tokens(tokens):
    """Normalize printer equivalents only, never discard an expression."""
    tokens = [token for token in tokens if token != '\n']
    result, index = [], 0
    while index < len(tokens):
        token = tokens[index]
        if token == 'counter' and tokens[index+1:index+2] == ['packets']:
            values = tokens[index+1:index+5]
            if (len(values) != 4 or values[2] != 'bytes'
                    or any(not v.isdigit() or int(v) >= 2**64 for v in (values[1], values[3]))):
                raise PolicyError('unsupported counter')
            result.append('counter'); index += 5; continue
        if token == '{':
            end = tokens.index('}', index)
            values = tokens[index + 1:end]
            if (not values or any(t in {'{', '}', ';'} for t in values)
                    or values[1::2] != [','] * (len(values)//2)
                    or len(values) % 2 != 1 or len(set(values[::2])) != len(values[::2])):
                raise PolicyError('unsupported anonymous set')
            members = values[::2]
            if result and result[-1] in {'iifname', 'oifname'}:
                members = [scalar(member) for member in members]
            result.append(('set', tuple(sorted(members)))); index = end + 1
            continue
        if tokens[index:index+2] == ['ct', 'state']:
            result.extend(['ct', 'state']); index += 2
            if tokens[index] != '{':
                values = [tokens[index]]; index += 1
                while index < len(tokens) and tokens[index] == ',':
                    values.append(tokens[index + 1]); index += 2
                result.append(('set', tuple(sorted(values))))
            continue
        if tokens[index:index+2] == ['meta', 'time']:
            operator, value = tokens[index+2:index+4]
            value = scalar(value)
            if operator not in {'<', '>='}: raise PolicyError('unsupported time guard')
            if not value.isdigit():
                value = str(int(datetime.strptime(value, '%Y-%m-%d %H:%M:%S').replace(tzinfo=timezone.utc).timestamp()))
            result.extend(['meta', 'time', operator, value]); index += 4
            continue
        if result and isinstance(result[-1], str) and result[-1] in {'iifname', 'oifname', 'prefix'}:
            token = scalar(token)
        result.append(token); index += 1
    return tuple(result)


def enforcement_model(raw):
    if len(raw) > 262144: raise PolicyError('oversized enforcement listing')
    tokens = nft_tokens(raw.strip())
    if tokens[:4] != ['table', 'inet', TABLE, '{'] or tokens[-1:] != ['}']:
        raise PolicyError('unverified enforcement table')
    model = {'table': None, 'sets': {}, 'chains': {}}
    for item in statements(tokens[4:-1]):
        if item[:1] == ['comment'] and len(item) == 2 and model['table'] is None:
            model['table'] = scalar(item[1]); continue
        if len(item) < 4 or item[0] not in {'chain', 'set'} or item[2] != '{' or item[-1] != '}':
            raise PolicyError('unexpected enforcement object')
        kind, name = item[:2]
        dest = model['chains' if kind == 'chain' else 'sets']
        if name in dest: raise PolicyError('duplicate enforcement object')
        body = statements(item[3:-1])
        if kind == 'set':
            config = {}
            for setting in body:
                key, value = setting[0], setting[1:]
                if key in config or key not in {'type', 'flags', 'timeout'}:
                    raise PolicyError('unexpected set configuration')
                if key == 'timeout':
                    if len(value) != 1: raise PolicyError('unsupported set timeout')
                    match = re.fullmatch(r'([1-9][0-9]*)([smh])', value[0])
                    if not match: raise PolicyError('unsupported set timeout')
                    value = [str(int(match[1]) * {'s':1, 'm':60, 'h':3600}[match[2]])]
                config[key] = tuple(value)
            dest[name] = config
        else:
            config, expressions = {}, []
            for line in body:
                if line[0] in {'type', 'policy'}:
                    if line[0] in config: raise PolicyError('duplicate chain configuration')
                    config[line[0]] = tuple(line[1:])
                else:
                    expressions.append(rule_tokens(line))
            dest[name] = {'config': config, 'rules': expressions}
    return model


def expected_enforcement(doc):
    generated = rules(doc)
    prefix = f'add table inet {TABLE}\ndelete table inet {TABLE}\n'
    if not generated.startswith(prefix): raise PolicyError('unsupported generator')
    return enforcement_model(generated[len(prefix):])


def validated_enforcement(doc, observed, *, now=None):
    """Expected authority is rules(doc), never the observed kernel listing."""
    expected, actual = expected_enforcement(doc), enforcement_model(observed)
    now = time.time() if now is None else now
    if actual['chains'].keys() != expected['chains'].keys():
        raise PolicyError('unexpected enforcement chains')
    for profile in PROFILES:
        for direction in ('live', 'reply'):
            chain = actual['chains'][profile + '_' + direction]
            if not chain['rules']: continue
            if len(chain['rules']) != 1: raise PolicyError('unexpected dynamic rule count')
            rule = chain['rules'][0]
            if len(rule) < 4 or rule[:3] != ('meta', 'time', '<') or not rule[3].isdigit():
                raise PolicyError('unverified dynamic guard')
            deadline = int(rule[3])
            if deadline > min(utc(doc['window']['until']), utc(doc['valid_until']), now + MAX_AGE):
                raise PolicyError('unbounded dynamic permission')
            if deadline > now and not utc(doc['window']['from']) <= now < utc(doc['window']['until']):
                raise PolicyError('dynamic permission outside window')
            if profile == 'provider' and not doc['window']['provider_enabled']:
                raise PolicyError('disabled dynamic provider')
            sample = Snapshot(); sample[profile] = [('93.184.216.10', 1)]; sample.deadlines[profile] = deadline
            script = replace_sets(sample, selected=(profile,))
            prefix = f'add rule inet {TABLE} {profile}_{direction} '
            template = [line[len(prefix):] for line in script.splitlines() if line.startswith(prefix)]
            if len(template) != 1 or rule != rule_tokens(nft_tokens(template[0])):
                raise PolicyError('unverified dynamic permission')
            chain['rules'] = []  # Only the COMPLETE generated guarded rule is variable.
    if actual != expected:
        raise PolicyError('enforcement does not correspond to applied policy')
    return hashlib.sha256(json.dumps(expected, sort_keys=True, separators=(',', ':')).encode()).hexdigest()




def parse_answer(text, approved, kind, denied):
    """Parse bounded dig records; dig, not this module, implements DNS wire parsing."""
    if len(text) > 65536 or not re.search(r"status: NOERROR,", text):
        raise PolicyError("DNS failure")
    records, negative = {}, []
    for line in text.splitlines():
        if not line or line.startswith(";"):
            continue
        fields = line.split()
        if len(fields) == 11 and fields[2:4] == ["IN", "SOA"]:
            if not fields[1].isdigit() or not fields[-1].isdigit():
                raise PolicyError("invalid negative TTL")
            negative.append((name(fields[0]), min(int(fields[1]), int(fields[-1]))))
            continue
        if len(fields) != 5 or fields[2] != "IN" or fields[3] not in {"CNAME", kind}:
            raise PolicyError("unusable DNS record")
        owner, ttl, _, rtype, value = fields
        if not ttl.isdigit() or not 0 < int(ttl) <= 2147483647:
            raise PolicyError("invalid DNS TTL")
        records.setdefault(name(owner), []).append((int(ttl), rtype, value))
        if sum(map(len, records.values())) > 64:
            raise PolicyError("oversized DNS answer")
    current, visited, chain, ttl = approved, set(), [], MAX_AGE
    while True:
        if current in visited or len(visited) >= 8:
            raise PolicyError("CNAME loop/depth")
        visited.add(current)
        chain.append(current)
        rr = records.get(current, [])
        aliases = [r for r in rr if r[1] == "CNAME"]
        if aliases:
            if len(rr) != 1:
                raise PolicyError("ambiguous CNAME")
            ttl = min(ttl, aliases[0][0])
            current = name(aliases[0][2])
            continue
        if any(r[1] != kind for r in rr):
            raise PolicyError("unexpected record")
        values = {public_address(r[2], denied) for r in rr}
        version = 4 if kind == "A" else 6
        if any(ipaddress.ip_address(v).version != version for v in values):
            raise PolicyError("record/address mismatch")
        if set(records) - visited:
            raise PolicyError("unrelated answer")
        if not values:
            ages = [t for zone, t in negative if current == zone or current.endswith("." + zone)]
            if not ages or min(ages) <= 0:
                raise PolicyError("unbounded negative answer")
            ttl = min(ttl, *ages)
        return values, min([ttl] + [r[0] for r in rr]), tuple(chain)


def resolve(approved, denied, run=command):
    began = time.monotonic()
    values, ttl, chains = set(), MAX_AGE, []
    for kind in ("A", "AAAA"):
        text = run(["/usr/bin/dig", "@" + DNS, approved, kind, "+tcp", "+time=2", "+tries=1",
                    "+noall", "+comments", "+answer", "+authority", "+nosearch"])
        addresses, age, chain = parse_answer(text, approved, kind, denied)
        values.update(addresses)
        ttl = min(ttl, age)
        chains.append(chain)
    if not values or not any(ipaddress.ip_address(a).version == 4 for a in values):
        raise PolicyError("no usable IPv4 destination")
    # Cache, if any, is the recursive resolver's remaining TTL, never a new lifetime.
    return values, began + ttl, chains


def inventory(doc, run=command):
    """Read selected Docker topology fields only: no Env, secrets or mount contents."""
    ids = run(["/usr/bin/docker", "ps", "-aq", "--filter", "label=com.docker.compose.project=polymind19"]).split()
    if len(ids) != len(SERVICES):
        raise PolicyError("workload inventory not complete")
    selected = ('{"id":{{json .Id}},"image":{{json .Image}},"labels":{{json .Config.Labels}},'
                '"running":{{json .State.Running}},"privileged":{{json .HostConfig.Privileged}},'
                '"caps":{{json .HostConfig.CapAdd}},"drop":{{json .HostConfig.CapDrop}},'
                '"readonly":{{json .HostConfig.ReadonlyRootfs}},"sysctls":{{json .HostConfig.Sysctls}},'
                '"user":{{json .Config.User}},"security":{{json .HostConfig.SecurityOpt}},'
                '"mode":{{json .HostConfig.NetworkMode}},"networks":{{json .NetworkSettings.Networks}}}')
    containers = [json.loads(run(["/usr/bin/docker", "inspect", "--format", selected, cid])) for cid in ids]
    seen, bound = set(), {}
    network_members = {key: {} for key in NETWORKS}
    for c in containers:
        svc = c["labels"].get("com.docker.compose.service")
        if svc not in SERVICES or svc in seen or not c["running"] or c["image"] != doc["images"][svc]:
            raise PolicyError("unreviewed or ambiguous workload")
        seen.add(svc)
        if (c["privileged"] or c["caps"] or c["drop"] != ["ALL"] or not c["readonly"]
                or "no-new-privileges:true" not in c["security"]):
            raise PolicyError("unsafe workload privileges")
        if svc in {"api", "ui", "gateway"} and c["sysctls"].get("net.ipv4.ip_forward") != "0":
            raise PolicyError("workload routing enabled")
        if c["user"] != ("999:999" if svc == "redis" else "10001:10001"):
            raise PolicyError("unsafe workload user")
        if c["mode"] in {"host", "none"} or c["mode"].startswith("container:"):
            raise PolicyError("unsafe network namespace")
        if set(c["networks"]) != {NETWORKS[k] for k in ATTACHMENTS[svc]}:
            raise PolicyError("unexpected network attachment")
        for key in ATTACHMENTS[svc]:
            endpoint = c["networks"][NETWORKS[key]]
            ip = str(ipaddress.IPv4Address(endpoint["IPAddress"]))
            mac = endpoint["MacAddress"]
            if not re.fullmatch(r"[0-9a-f]{2}(?::[0-9a-f]{2}){5}", mac):
                raise PolicyError("invalid endpoint")
            network_members[key][c["id"]] = (ip, mac)
            if svc == key:
                bound[svc + "_binding"] = mac + " . " + ip
                bound[svc + "_return"] = ip
            if svc == "gateway":
                bound["gateway"] = ip
    for key, network in NETWORKS.items():
        fmt = ('{"labels":{{json .Labels}},"driver":{{json .Driver}},"options":{{json .Options}},'
               '"internal":{{json .Internal}},"ipv6":{{json .EnableIPv6}},"containers":{{json .Containers}}}')
        n = json.loads(run(["/usr/bin/docker", "network", "inspect", "--format", fmt, network]))
        if (n["driver"] != "bridge" or n["options"].get("com.docker.network.bridge.name") != BRIDGES[key]
                or n["labels"].get("com.docker.compose.project") != "polymind19"
                or n["internal"] != (key in {"backend", "frontend"}) or n["ipv6"]):
            raise PolicyError("untrusted network")
        actual = {cid: (v["IPv4Address"].split("/")[0], v["MacAddress"]) for cid, v in n["containers"].items()}
        if actual != network_members[key]:
            raise PolicyError("unexpected bridge endpoint")
    return bound


def rules(doc):
    """A separate nft table adds drops; it cannot override Docker/vendor drops."""
    peer, nic = doc["operator_peer"], doc["platform_interface"]
    bridges = ", ".join('"' + x + '"' for x in BRIDGES.values())
    sets = "\n".join(f"set {s} {{ type {t}; flags timeout; timeout {MAX_AGE}s; }}" for s, t in SET_TYPES.items())
    dynamic = "\n".join(f"chain {s}_{direction} {{ }}" for s in sorted(PROFILES)
                        for direction in ("live", "reply"))
    start = time_literal(utc(doc["window"]["from"]))
    end = time_literal(utc(doc["window"]["until"]))
    return f'''add table inet {TABLE}
delete table inet {TABLE}
table inet {TABLE} {{
 comment "{MARKER}"
 {sets}
 {dynamic}
 chain deny {{
  limit rate 2/second burst 4 packets log prefix "pm19-drop " level info
  counter drop
 }}
 chain application {{
  meta nfproto ipv6 jump deny
  iifname "pm19-api" ether saddr . ip saddr @api_binding jump api
  iifname "pm19-ui" ether saddr . ip saddr @ui_binding jump ui
  jump deny
 }}
 chain api {{
  ip daddr {DNS} udp dport 53 accept
  ip daddr {DNS} tcp dport 53 accept
  jump api_identity_live
  jump provider_live
  jump deny
 }}
 chain ui {{
  ip daddr {DNS} udp dport 53 accept
  ip daddr {DNS} tcp dport 53 accept
  jump ui_identity_live
  jump deny
 }}
 chain forward {{
  type filter hook forward priority -10; policy accept;
  iifname {{ {bridges} }} meta nfproto ipv6 jump deny
  oifname {{ {bridges} }} meta nfproto ipv6 jump deny
  iifname "pm19-back" oifname "pm19-back" accept
  iifname "pm19-front" oifname "pm19-front" accept
  iifname {{ {bridges} }} meta time < "{start}" jump deny
  iifname {{ {bridges} }} meta time >= "{end}" jump deny
  iifname {{ {bridges} }} jump application
  oifname {{ {bridges} }} meta time < "{start}" jump deny
  oifname {{ {bridges} }} meta time >= "{end}" jump deny
  oifname "pm19-api" ip daddr @api_return jump api_identity_reply
  oifname "pm19-api" ip daddr @api_return jump provider_reply
  oifname "pm19-ui" ip daddr @ui_return jump ui_identity_reply
  oifname "pm19-api" ip daddr @api_return ip saddr {DNS} ct state established udp sport 53 accept
  oifname "pm19-api" ip daddr @api_return ip saddr {DNS} ct state established tcp sport 53 accept
  oifname "pm19-ui" ip daddr @ui_return ip saddr {DNS} ct state established udp sport 53 accept
  oifname "pm19-ui" ip daddr @ui_return ip saddr {DNS} ct state established tcp sport 53 accept
  oifname {{ {bridges} }} jump deny
 }}
 chain input {{
  type filter hook input priority -10; policy drop;
  iifname "lo" accept
  iifname "pm19-front" ip saddr @gateway tcp sport 9443 ct state established accept
  iifname {{ {bridges} }} jump deny
  meta nfproto ipv6 jump deny
  iifname "tailscale0" ip saddr {peer} tcp dport 22 accept
  ct state established,related accept
  iifname "{nic}" udp sport 67 udp dport 68 accept
  jump host_udp_reply
  jump deny
 }}
 chain output {{
  type filter hook output priority -10; policy drop;
  oifname "lo" accept
  meta nfproto ipv6 jump deny
  oifname "tailscale0" ip daddr {peer} tcp sport 22 accept
  oifname "pm19-front" ip daddr @gateway tcp dport 9443 accept
  ip daddr {DNS} udp dport 53 accept
  ip daddr {DNS} tcp dport {{ 53, 80, 32526 }} accept
  oifname "{nic}" udp sport 68 udp dport 67 accept
  jump host_https_live
  jump host_udp_live
  jump deny
 }}
}}
'''


def time_literal(value):
    return datetime.fromtimestamp(math.floor(value), timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


class Snapshot(dict):
    """Set contents plus absolute kernel deadlines; no relative-time renewal."""

    def __init__(self):
        super().__init__()
        self.deadlines = {}


def replace_sets(entries, selected=None):
    lines = []
    for set_name in (SET_TYPES if selected is None else selected):
        lines.append(f"flush set inet {TABLE} {set_name}")
        values = entries.get(set_name, [])
        if values:
            parts = [f"{v} timeout {ttl}s" for v, ttl in values if ttl > 0]
            if parts:
                lines.append(f"add element inet {TABLE} {set_name} {{ " + ", ".join(parts) + " }")
        if set_name in PROFILES:
            for suffix in ("live", "reply"):
                lines.append(f"flush chain inet {TABLE} {set_name}_{suffix}")
            if values:
                deadline = getattr(entries, "deadlines", {}).get(set_name, time.time() + min(t for _, t in values))
                guard = f'meta time < "{time_literal(deadline)}"'
                outgoing = f"ip daddr @{set_name} tcp dport 443"
                incoming = f"ip saddr @{set_name} tcp sport 443 ct state established"
                if set_name == "host_udp":
                    outgoing = f"ip daddr @{set_name} udp dport {{ 3478, 41641 }}"
                    incoming = f"ip saddr @{set_name} udp dport 41641"
                for suffix, match in (("live", outgoing), ("reply", incoming)):
                    lines.append(f"add rule inet {TABLE} {set_name}_{suffix} {guard} {match} accept")
    return "\n".join(lines) + "\n"


def snapshot(doc, bound, resolver=resolve, now=None, provenance=None, *, profiles=None):
    now = time.time() if now is None else now
    denied = [ipaddress.ip_network(n) for n in doc["denied_networks"]]
    entries, addresses = Snapshot(), {}
    active = utc(doc["window"]["from"]) <= now < utc(doc["window"]["until"])
    remaining = min(utc(doc["window"]["until"]), utc(doc["valid_until"])) - now
    began = time.monotonic()
    selected = PROFILES if profiles is None else set(profiles)
    if not selected <= PROFILES:
        raise PolicyError('unknown profile')
    for profile in sorted(selected):
        if profile == "host_udp" and doc["names"][profile] == []:
            addresses[profile] = set()
            entries[profile] = []
            entries.deadlines[profile] = now
            if provenance is not None:
                provenance[profile] = []
            continue
        try:
            results = [resolver(n, denied) for n in doc["names"][profile]]
            if provenance is not None:
                provenance[profile] = [{
                    "name": n, "addresses": sorted(r[0]), "chains": r[2],
                    "observed_at": datetime.now(timezone.utc).isoformat(),
                    "dns_deadline": datetime.fromtimestamp(time.time() + r[1] - time.monotonic(), timezone.utc).isoformat(),
                } for n, r in zip(doc["names"][profile], results)]
            address = set().union(*(v[0] for v in results))
            # Use minimum TTL for the entire profile; never extend any entry.
            age = min(v[1] for v in results) - time.monotonic()
            addresses[profile] = address
            ttl = math.floor(min(age, MAX_AGE, remaining) - APPLY_MARGIN)
            entries.deadlines[profile] = now + min(age, MAX_AGE, remaining)
            entries[profile] = [(a, ttl) for a in sorted(address)
                                if ipaddress.ip_address(a).version == 4 and ttl > 0 and active]
        except (PolicyError, ValueError, OSError, subprocess.SubprocessError):
            addresses[profile] = None
            entries[profile] = []
    # Check A AND AAAA even though external IPv6 is denied. A failed component
    # cannot establish non-overlap. This closes all three application profiles.
    app = ("provider", "api_identity", "ui_identity")
    if set(app) <= selected and (any(addresses[x] is None for x in app)
            or addresses["provider"] & (addresses["api_identity"] | addresses["ui_identity"])):
        for x in app:
            entries[x] = []
    if 'provider' in selected and not doc["window"]["provider_enabled"]:
        entries["provider"] = []
    elapsed = time.monotonic() - began
    for profile, values in entries.items():
        entries[profile] = [(v, math.floor(ttl - elapsed)) for v, ttl in values
                            if ttl > elapsed]
    ttl = math.floor(min(MAX_AGE, remaining) - elapsed - APPLY_MARGIN)
    if active and ttl > 0:
        for key, value in bound.items():
            entries[key] = [(value, ttl)]
    return entries


def record_provenance(data):
    directory = PROVENANCE.parent
    st = directory.lstat()
    if not stat.S_ISDIR(st.st_mode) or st.st_uid != 0 or stat.S_IMODE(st.st_mode) != 0o700:
        raise PolicyError("invalid provenance custody")
    temporary = directory / (".provenance-" + str(os.getpid()))
    fd = os.open(temporary, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW, 0o600)
    try:
        with os.fdopen(fd, "w") as stream:
            json.dump(data, stream, sort_keys=True)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temporary, PROVENANCE)
    finally:
        temporary.unlink(missing_ok=True)


def nft(data):
    command(["/usr/sbin/nft", "-f", "-"], data=data)


def bootstrap(doc, management=None):
    existing = json.loads(command(["/usr/sbin/nft", "-j", "list", "ruleset"]))
    if any("flowtable" in t for t in existing["nftables"]):
        raise PolicyError("flow offload incompatible with per-packet expiry")
    if any(t.get("table", {}).get("family") == "inet" and t["table"].get("name") == TABLE
           for t in existing["nftables"]):
        current = command(["/usr/sbin/nft", "list", "table", "inet", TABLE])
        if f'comment "{MARKER}"' not in current:
            raise PolicyError("table ownership conflict")
    transaction = rules(doc)
    if management is not None:
        # One kernel transaction: the baseline is never visible with empty
        # management permissions. The same resolver, generator and deadlines
        # govern bootstrap and the watcher. Application chains remain empty.
        selected = {'host_https', 'host_udp'}
        if set(management) != selected or not management['host_https']:
            raise PolicyError('management bootstrap unavailable')
        current = time.time()
        if not utc(doc['window']['from']) <= current < min(utc(doc['window']['until']), utc(doc['valid_until'])):
            raise PolicyError('management bootstrap outside window')
        bounded = Snapshot()
        for profile in selected:
            deadline = min(management.deadlines[profile], current + MAX_AGE,
                           utc(doc['window']['until']), utc(doc['valid_until']))
            remaining = math.floor(deadline - current - APPLY_MARGIN)
            bounded[profile] = [(address, min(ttl, remaining)) for address, ttl in management[profile]
                                if min(ttl, remaining) > 0]
            bounded.deadlines[profile] = deadline
        if not bounded['host_https']:
            raise PolicyError('management bootstrap expired')
        transaction += replace_sets(bounded, selected=sorted(selected))
    nft(transaction)


def main(*, program=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("bootstrap", "watch", "withdraw"))
    parser.add_argument("policy", type=Path)
    args = parser.parse_args()
    if os.geteuid() != 0:
        raise SystemExit("root custody required")
    stage = 'policy-input'
    def mark(value):
        nonlocal stage
        stage = value
        if args.action != 'watch' or value == 'watch-startup':
            print(f'network-policy: action={args.action} stage={value}', flush=True)
    mark(stage)
    try:
        if args.action == "bootstrap":
            if program is None:
                raise PolicyError("captured executable source required")
            policy_raw, doc, policy_identity = policy_input(args.policy)
        else:
            doc = private_json(args.policy)
        mark('containment-reconcile')
        containment_phase()  # Restore independent denial before ordinary bootstrap.
        if args.action == "bootstrap":
            # Clear stale evidence before attempting a fresh bootstrap. Publish
            # only after the actual kernel transaction succeeded. Dependent gates
            # independently verify this record and the current immutable rules.
            mark('bootstrap-clear')
            cleared = strict_json(command(["/usr/bin/python3", "-I", CONTAINMENT, "bootstrap-clear"], timeout=15))
            source, source_identity = program
            context = input_context(policy_raw, source, cleared)
            def unchanged():
                if (policy_input(args.policy) != (policy_raw, doc, policy_identity)
                        or protected_bytes(Path(__file__), 0o644, 65536) != (source, source_identity)):
                    raise PolicyError("bootstrap inputs changed")
            mark('management-resolution')
            management = snapshot(doc, {}, profiles=('host_https', 'host_udp'))
            if not management['host_https']:
                raise PolicyError('management bootstrap unavailable')
            mark('input-continuity')
            unchanged()
            mark('kernel-transaction')
            bootstrap(doc, management)  # Baseline + management commit atomically.
            mark('input-continuity')
            unchanged()
            mark('bootstrap-record')
            command(["/usr/bin/python3", "-I", CONTAINMENT, "--context-stdin", "bootstrap-record"],
                    data=json.dumps(context), timeout=15)
        elif args.action == "withdraw":
            mark('stop-post-withdrawal')
            nft(replace_sets({}))
        else:
            mark('watch-startup')
            while True:
                # Withdraw before slow/failing DNS or topology checks; no LKG.
                cleared = ("provider", "api_identity", "ui_identity", "api_binding",
                           "ui_binding", "api_return", "ui_return")
                if doc["names"]["host_udp"] == []:
                    cleared += ("host_udp",)
                stage = 'watch-withdrawal'
                nft(replace_sets({}, selected=cleared))
                try:
                    stage = 'watch-inventory'
                    try:
                        bound = inventory(doc)
                    except (PolicyError, ValueError, KeyError, TypeError, IndexError, OSError, subprocess.SubprocessError) as error:
                        print(failure(stage, error, action='watch'), flush=True)
                        bound = {}
                    provenance = {"window": doc["window"], "profiles": {}}
                    stage = 'watch-resolution'
                    entries = snapshot(doc, bound, provenance=provenance["profiles"])
                    provenance["prepared"] = entries
                    provenance["deadlines"] = entries.deadlines
                    # Custody/write failure must happen before permissions change.
                    stage = 'watch-provenance'
                    record_provenance(provenance)
                    stage = 'watch-containment'
                    if containment_phase() != "ready":
                        for key in APPLICATION_SETS:
                            entries[key] = []
                    stage = 'watch-update'
                    nft(replace_sets(entries))
                    print("network-policy: update completed", flush=True)
                except (PolicyError, ValueError, KeyError, TypeError, IndexError, OSError, subprocess.SubprocessError) as error:
                    print(failure(stage, error, action='watch'), flush=True)
                    stage = 'watch-withdrawal'
                    nft(replace_sets({}))
                    print("network-policy: update denied", flush=True)
                time.sleep(10)
    except (PolicyError, ValueError, KeyError, TypeError, IndexError, OSError, subprocess.SubprocessError) as error:
        raise SystemExit(failure(stage, error, action=args.action)) from None


def entrypoint():
    # Python may have initially loaded a different pathname revision. All actual
    # application/generation below runs from this exact captured/compiled source.
    print('network-policy: action=entrypoint stage=source-input', flush=True)
    source = protected_bytes(Path(__file__), 0o644, 65536)
    captured = load_program(source[0], Path(__file__))
    captured['main'](program=source)


if __name__ == "__main__":
    try:
        entrypoint()
    except (OSError, ValueError, SyntaxError) as error:
        raise SystemExit(failure('source-input', error)) from None
