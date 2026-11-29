"""Explicit synthetic-only A9 checks, executed solely inside the dedicated container.

Installations use the real CLI; a subprocess checks the unchanged size-gate schema.
No privilege mocks. Secrets stay in container memory/tmpfs.
The host launcher supplies reviewed source through stdin, never host credential mounts.
"""

import ctypes
import errno
import hashlib
import json
import os
import pty
import secrets
import select
import shutil
import signal
import stat
import subprocess
import sys
import termios
import time
from pathlib import Path

RECEIVER_SHA256 = "e893cb6ac209aca7864d1c9ffab13c6c0f57617d75dee2d4bf21384df061ce97"
RECEIVER = Path("/opt/polymind/maintenance/credential_receiver.py")
BASE = Path("/etc/polymind")
DEST = BASE / "secrets"
APPROVALS = BASE / "transfer-approvals"
STAGE = Path("/run/staging")
FIXTURES = Path("/run/fixtures")
SCRIPT = str(Path(__file__).resolve())
PYTHON = "/usr/bin/python3"
ENV = {"PATH": "/usr/bin:/bin", "LANG": "C", "LC_ALL": "C"}
RESULTS = []


def digest(value):
    return hashlib.sha256(value).hexdigest()


def status():
    fields = dict(
        line.split(":", 1)
        for line in Path("/proc/self/status").read_text().splitlines()
    )
    return {
        key: fields[key].strip()
        for key in (
            "Uid",
            "Gid",
            "Groups",
            "CapInh",
            "CapPrm",
            "CapEff",
            "CapAmb",
            "NoNewPrivs",
        )
    }


def identity(uid):
    value = status()
    assert [int(x) for x in value["Uid"].split()] == [uid] * 4
    assert [int(x) for x in value["Gid"].split()] == [uid] * 4
    assert os.getgroups() == [] and value["NoNewPrivs"] == "1"
    if uid:
        assert all(
            int(value[k], 16) == 0 for k in ("CapInh", "CapPrm", "CapEff", "CapAmb")
        )
    # No inherited credential descriptors; subprocesses use close_fds=True as well.
    for entry in Path("/proc/self/fd").iterdir():
        try:
            target = os.readlink(entry)
        except FileNotFoundError:
            continue
        assert not target.startswith(str(DEST))
    return value


def drop(uid):
    os.setgroups([])
    os.setgid(uid)
    os.setuid(uid)


def command(argv, *, data=None, uid=0):
    result = subprocess.run(
        argv,
        input=data,
        capture_output=True,
        env=ENV,
        timeout=30,
        preexec_fn=lambda: drop(uid),
        close_fds=True,
    )
    assert result.returncode == 0, "synthetic subprocess failed"
    return result.stdout


def worker(uid, action, path, expected=""):
    observed = identity(uid)
    target = Path(path)
    denied = action.startswith("deny-")
    operation = action.removeprefix("deny-")
    failure = None
    try:
        if operation == "identity":
            pass
        elif operation == "read":
            assert digest(target.read_bytes()) == expected
        elif operation == "write":
            with target.open("r+b"):
                pass
        elif operation == "traverse":
            os.chdir(target)
        elif operation == "create":
            with (target / "unauthorized-entry").open("xb"):
                pass
        elif operation == "unlink":
            target.unlink()
        elif operation == "replace":
            source = BASE / f"replacement-source-{uid}" / "replacement"
            os.replace(source, target)
        else:
            raise AssertionError("unknown worker action")
    except PermissionError as exc:
        failure = exc.errno
    assert (failure in {errno.EACCES, errno.EPERM}) if denied else failure is None
    print(json.dumps({"ok": True, "identity": observed, "errno": failure}))


def as_user(uid, action, path="/", expected=""):
    data = command(
        [PYTHON, "-I", SCRIPT, "worker", str(uid), action, str(path), expected], uid=uid
    )
    value = json.loads(data)
    assert value["ok"]
    return value


def cli(args, *, uid=0, phrase=None, source=RECEIVER):
    """Real CLI and controlling PTY; require disabled echo before passphrase entry."""
    pid, terminal = pty.fork()
    if pid == 0:
        drop(uid)
        os.execve(PYTHON, [PYTHON, "-I", str(source), *args], ENV)
    output, sent, wait_status = bytearray(), False, None
    deadline = time.monotonic() + 90
    try:
        while time.monotonic() < deadline:
            readable, _, _ = select.select([terminal], [], [], 0.05)
            if readable:
                try:
                    block = os.read(terminal, 4096)
                except OSError as exc:
                    if exc.errno != errno.EIO:
                        raise
                    block = b""
                output.extend(block)
                assert len(output) < 8192
                if b"Approved artifact passphrase: " in output and not sent:
                    assert phrase is not None
                    assert not termios.tcgetattr(terminal)[3] & termios.ECHO
                    os.write(terminal, phrase + b"\n")
                    sent = True
            child, value = os.waitpid(pid, os.WNOHANG)
            if child:
                wait_status = value
                break
        assert wait_status is not None, "receiver timeout"
        if phrase:
            assert phrase not in output, "passphrase echoed"
        # No plaintext or infrastructure output is accepted or persisted.
        normalized = (
            bytes(output)
            .replace(b"\r", b"")
            .replace(b"Approved artifact passphrase: ", b"")
            .strip()
        )
        assert normalized in {
            b"PASS: approved artifact verified; fixed destinations; private metadata checked",
            b"FAIL: maintenance unavailable; preserve state and reconcile before retrying",
        }, "unexpected receiver output"
        return os.waitstatus_to_exitcode(wait_status), sent
    finally:
        os.close(terminal)
        if wait_status is None:
            os.kill(pid, signal.SIGKILL)
            os.waitpid(pid, 0)


def case(name, function):
    start = time.monotonic()
    try:
        evidence = function()
        result = {"case": name, "result": "PASS"}
        if evidence is not None:
            result["evidence"] = evidence
    except Exception as exc:
        # Never print exception messages/locals/tracebacks bearing fixture data.
        result = {"case": name, "result": "FAIL", "error_type": type(exc).__name__}
    result["seconds"] = round(time.monotonic() - start, 3)
    RESULTS.append(result)
    print(json.dumps(result), flush=True)
    return result["result"] == "PASS"


def check(condition):
    assert condition


def write(path, data, mode=0o600, uid=0, gid=0):
    path.write_bytes(data)
    os.chown(path, uid, gid)
    path.chmod(mode)


def setup():
    assert os.geteuid() == os.getegid() == 0 and sys.flags.isolated
    os.setgroups([])
    identity(0)
    assert os.statvfs("/").f_flag & os.ST_RDONLY
    assert set(os.listdir("/sys/class/net")) == {"lo"}
    assert not Path("/var/run/docker.sock").exists()
    RECEIVER.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
    RECEIVER.parent.chmod(0o700)
    source = Path("/run/reviewed/credential_receiver.py").read_bytes()
    assert digest(source) == RECEIVER_SHA256
    write(RECEIVER, source)
    FIXTURES.mkdir(mode=0o700)
    STAGE.mkdir(mode=0o700)
    os.chown(STAGE, 10003, 10003)
    # Only fixtures and synthetic CA database exist in this private tmpfs.
    (FIXTURES / "index").touch(mode=0o600)
    (FIXTURES / "serial").write_text("1000\n")
    (FIXTURES / "crlnumber").write_text("1000\n")
    config = f"""[ca]
 default_ca = test_ca
[test_ca]
 database = {FIXTURES}/index
 serial = {FIXTURES}/serial
 crlnumber = {FIXTURES}/crlnumber
 new_certs_dir = {FIXTURES}
 certificate = {FIXTURES}/ca.crt
 private_key = {FIXTURES}/ca.key
 default_md = sha256
 default_days = 2
 default_crl_days = 2
 policy = policy
 x509_extensions = server
[policy]
 commonName = supplied
[server]
 subjectAltName = DNS:polymind.test
 extendedKeyUsage = serverAuth
 basicConstraints = critical,CA:false
"""
    (FIXTURES / "ca.cnf").write_text(config)
    ssl = "/usr/bin/openssl"
    command(
        [
            ssl,
            "req",
            "-x509",
            "-newkey",
            "rsa:2048",
            "-nodes",
            "-days",
            "3",
            "-subj",
            "/CN=Synthetic A9 CA",
            "-addext",
            "basicConstraints=critical,CA:TRUE",
            "-addext",
            "keyUsage=critical,keyCertSign,cRLSign",
            "-keyout",
            str(FIXTURES / "ca.key"),
            "-out",
            str(FIXTURES / "ca.crt"),
        ]
    )
    command(
        [
            ssl,
            "req",
            "-new",
            "-newkey",
            "rsa:2048",
            "-nodes",
            "-subj",
            "/CN=polymind.test",
            "-keyout",
            str(FIXTURES / "tls.key"),
            "-out",
            str(FIXTURES / "tls.csr"),
        ]
    )
    command(
        [
            ssl,
            "ca",
            "-batch",
            "-config",
            str(FIXTURES / "ca.cnf"),
            "-in",
            str(FIXTURES / "tls.csr"),
            "-out",
            str(FIXTURES / "tls.crt"),
            "-notext",
        ]
    )
    command(
        [
            ssl,
            "ca",
            "-gencrl",
            "-config",
            str(FIXTURES / "ca.cnf"),
            "-out",
            str(FIXTURES / "ca.crl"),
        ]
    )
    cert = (FIXTURES / "tls.crt").read_bytes()
    key = (FIXTURES / "tls.key").read_bytes()
    cookie = secrets.token_urlsafe(48)
    auth = f'''[auth]
redirect_uri = "https://polymind.test:9443/oauth2callback"
server_metadata_url = "https://login.microsoftonline.com/afabeaf8-0fea-42c9-afb4-7e5c07eff3f3/v2.0/.well-known/openid-configuration"
client_id = "a43f5479-4cbd-45a0-86e0-9c658e77d133"
client_secret = "{secrets.token_urlsafe(32)}"
cookie_secret = "{cookie}"
expose_tokens = ["access"]
[auth.client_kwargs]
scope = "openid api://5aa70f9d-9f9e-4b5b-972b-698d4d68105e/access_as_user"
'''.encode()
    values = {
        "streamlit": (auth, {"streamlit.toml": auth}, {"revision": "renewed"}),
        "provider": ((secrets.token_urlsafe(32) + "\n").encode(), None, {}),
        "tls-pair": (
            json.dumps(
                {"certificate": cert.decode(), "private_key": key.decode()}
            ).encode(),
            {"tls.crt": cert, "tls.key": key},
            {
                "certificate_sha256": digest(
                    command(
                        [
                            ssl,
                            "x509",
                            "-in",
                            str(FIXTURES / "tls.crt"),
                            "-outform",
                            "DER",
                        ]
                    )
                ),
                "ca_pem": (FIXTURES / "ca.crt").read_text(),
                "crl_pem": (FIXTURES / "ca.crl").read_text(),
            },
        ),
    }
    fixtures = {}
    for kind, (payload, contents, extra) in values.items():
        phrase = secrets.token_urlsafe(32).encode()
        home = STAGE / kind
        home.mkdir(mode=0o700)
        os.chown(home, 10003, 10003)
        # Both GPG and output-file creation execute under the actual staging UID.
        code = """import os,subprocess,sys
os.umask(0o077)
phrase,payload=sys.stdin.buffer.read().split(b"\\n",1)
r,w=os.pipe();os.write(w,phrase+b"\\n");os.close(w)
try:
 p=subprocess.run(["/usr/bin/gpg","--no-options","--homedir",sys.argv[1],"--batch","--pinentry-mode","loopback","--passphrase-fd",str(r),"--symmetric","--cipher-algo","AES256","--s2k-count","65536","--compress-algo","none","--output",sys.argv[2]],input=payload,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,pass_fds=(r,),timeout=20)
 assert p.returncode==0
finally:
 os.close(r)
 subprocess.run(["/usr/bin/gpgconf","--homedir",sys.argv[1],"--kill","all"],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,check=True,timeout=10)
"""
        path = STAGE / (kind + ".gpg")
        command(
            [PYTHON, "-I", "-c", code, str(home), str(path)],
            data=phrase + b"\n" + payload,
            uid=10003,
        )
        encrypted = path.read_bytes()
        approval = dict(
            version="phase19-transfer/1",
            artifact=kind,
            approval_reference="SYNTHETIC_A9_ONLY",
            ciphertext_bytes=len(encrypted),
            ciphertext_sha256=digest(encrypted),
            plaintext_bytes=len(payload),
            plaintext_sha256=digest(payload),
            **extra,
        )
        fixtures[kind] = {
            "phrase": phrase,
            "path": path,
            "approval": approval,
            "contents": contents or {"provider": payload},
        }
    reset(fixtures)
    return fixtures


def reset(fixtures):
    for entry in BASE.iterdir():
        if entry.is_dir() and not entry.is_symlink():
            shutil.rmtree(entry)
        else:
            entry.unlink()
    BASE.chmod(0o710)
    os.chown(BASE, 0, 10001)
    DEST.mkdir(mode=0o710)
    DEST.chmod(0o710)
    os.chown(DEST, 0, 10001)
    APPROVALS.mkdir(mode=0o700)
    for uid in (10001, 10002, 10003):
        source_dir = BASE / f"replacement-source-{uid}"
        source_dir.mkdir(mode=0o700)
        os.chown(source_dir, uid, uid)
        write(source_dir / "replacement", b"synthetic replacement", uid=uid, gid=uid)
    for kind, fixture in fixtures.items():
        write(APPROVALS / (kind + ".json"), json.dumps(fixture["approval"]).encode())


def metadata(path, uid, gid, mode):
    info = path.lstat()
    assert stat.S_ISREG(info.st_mode) and info.st_nlink == 1
    assert (info.st_uid, info.st_gid, stat.S_IMODE(info.st_mode)) == (uid, gid, mode)


def original_size_gate():
    """Check both sides of each exact boundary without any original-artifact access."""
    code = """import json,runpy,sys
receiver=runpy.run_path(sys.argv[1])
value=dict(version="phase19-transfer/1",artifact="streamlit",approval_reference="SYNTHETIC_A9_SIZE_GATE",ciphertext_bytes=474,plaintext_bytes=516,ciphertext_sha256="0"*64,plaintext_sha256="1"*64,revision="original")
assert receiver["descriptor"](json.dumps(value),"streamlit")==value
for field,size in [("ciphertext_bytes",473),("ciphertext_bytes",475),("plaintext_bytes",515),("plaintext_bytes",517)]:
 candidate=dict(value,**{field:size})
 try: receiver["descriptor"](json.dumps(candidate),"streamlit")
 except receiver["Rejected"]: pass
 else: raise AssertionError("size gate not enforced")
print("ORIGINAL_SIZE_GATE_PASS")
"""
    assert (
        command([PYTHON, "-I", "-c", code, str(RECEIVER)])
        == b"ORIGINAL_SIZE_GATE_PASS\n"
    )
    return {
        "accepted_ciphertext_bytes": 474,
        "accepted_plaintext_bytes": 516,
        "adjacent_sizes_rejected": 4,
    }


def capability_probe(name, bit):
    """Remove one real kernel capability in a child; its required syscall must fail."""
    path = FIXTURES / ("capability-" + name)
    write(path, b"synthetic capability probe")
    if name in {"FOWNER", "DAC_OVERRIDE"}:
        os.chown(path, 10003, 10003)
    read_fd, write_fd = os.pipe()
    pid = os.fork()
    if pid == 0:
        os.close(read_fd)
        try:

            class Header(ctypes.Structure):
                _fields_ = [("version", ctypes.c_uint32), ("pid", ctypes.c_int)]

            class Data(ctypes.Structure):
                _fields_ = [
                    ("effective", ctypes.c_uint32),
                    ("permitted", ctypes.c_uint32),
                    ("inheritable", ctypes.c_uint32),
                ]

            libc = ctypes.CDLL(None, use_errno=True)
            header, data = Header(0x20080522, 0), (Data * 2)()
            assert libc.capget(ctypes.byref(header), data) == 0
            data[bit // 32].effective &= ~(1 << (bit % 32))
            data[bit // 32].permitted &= ~(1 << (bit % 32))
            assert libc.capset(ctypes.byref(header), data) == 0
            assert not int(status()["CapEff"], 16) & (1 << bit)
            try:
                if name == "CHOWN":
                    os.chown(path, 10003, 10003)
                elif name == "DAC_OVERRIDE":
                    path.read_bytes()
                elif name == "FOWNER":
                    path.chmod(0o600)
                elif name == "SETUID":
                    os.setuid(10002)
                elif name == "SETGID":
                    os.setgid(10002)
                else:
                    raise AssertionError()
            except PermissionError as exc:
                assert exc.errno in {errno.EPERM, errno.EACCES}
                os.write(
                    write_fd, json.dumps({"removed": name, "errno": exc.errno}).encode()
                )
                os._exit(0)
            os._exit(1)
        except Exception:
            os._exit(2)
    os.close(write_fd)
    try:
        evidence = os.read(read_fd, 4096)
        _, result = os.waitpid(pid, 0)
        assert os.waitstatus_to_exitcode(result) == 0
        return json.loads(evidence)
    finally:
        os.close(read_fd)


def install(kind, fixture):
    code, prompted = cli(
        ["install", kind, str(fixture["path"]), "10003"], phrase=fixture["phrase"]
    )
    assert code == 0 and prompted
    for name, contents in fixture["contents"].items():
        metadata(DEST / name, 10001, 10001, 0o600)
        assert (DEST / name).read_bytes() == contents
    assert not list(DEST.glob(".transfer-*"))
    assert not list(Path("/run").glob("polymind-transfer-*"))
    return {
        "uid": 10001,
        "gid": 10001,
        "mode": "0600",
        "links": 1,
        "integrity": "PASS",
        "prompt_echo": "OFF",
    }


def negative(fixtures, fault):
    reset(fixtures)
    fixture = fixtures["provider"]
    args = ["install", "provider", str(fixture["path"]), "10003"]
    descriptor = APPROVALS / "provider.json"
    sentinel = BASE / "sentinel"
    write(sentinel, b"synthetic preserved sentinel")

    def restore():
        pass

    if fault == "receiver-owner":
        os.chown(RECEIVER, 10002, 10002)

        def restore():
            os.chown(RECEIVER, 0, 0)
    elif fault == "receiver-ancestor":
        RECEIVER.parent.chmod(0o777)

        def restore():
            RECEIVER.parent.chmod(0o700)
    elif fault == "approval-owner":
        os.chown(descriptor, 10003, 10003)
    elif fault == "approval-mode":
        descriptor.chmod(0o644)
    elif fault == "staging-declaration":
        args[-1] = "10002"
    elif fault == "staging-owner":
        os.chown(fixture["path"], 0, 0)

        def restore():
            os.chown(fixture["path"], 10003, 10003)
    elif fault == "staging-mode":
        fixture["path"].chmod(0o644)

        def restore():
            fixture["path"].chmod(0o600)
    elif fault == "destination-owner":
        os.chown(DEST, 10001, 10001)
    elif fault == "destination-group":
        os.chown(DEST, 0, 10002)
    elif fault == "destination-group-write":
        DEST.chmod(0o730)
    elif fault == "destination-world-write":
        DEST.chmod(0o712)
    elif fault == "base-group":
        os.chown(BASE, 0, 10002)
    elif fault == "existing-file":
        write(DEST / "provider", b"synthetic original")
    elif fault == "destination-symlink":
        (DEST / "provider").symlink_to(sentinel)
    elif fault == "pending-marker":
        write(DEST / ".transfer-provider.pending", b"synthetic unresolved")
    elif fault == "destination-override":
        args += ["--destination", str(sentinel)]
    elif fault == "execution-material":
        args[1] = "execution-authority"
    elif fault == "original-size-gate":
        args[1] = "streamlit"
        fixture = fixtures["streamlit"]
        args[2] = str(fixture["path"])
        value = dict(fixture["approval"], revision="original")
        assert (value["ciphertext_bytes"], value["plaintext_bytes"]) != (474, 516)
        write(APPROVALS / "streamlit.json", json.dumps(value).encode())
    elif fault == "original-474-gate":
        value = dict(
            fixtures["streamlit"]["approval"],
            revision="original",
            ciphertext_bytes=473,
            plaintext_bytes=516,
        )
        write(APPROVALS / "streamlit.json", json.dumps(value).encode())
        args[1] = "streamlit"
    elif fault == "original-516-gate":
        value = dict(
            fixtures["streamlit"]["approval"],
            revision="original",
            ciphertext_bytes=474,
            plaintext_bytes=515,
        )
        write(APPROVALS / "streamlit.json", json.dumps(value).encode())
        args[1] = "streamlit"
    else:
        raise AssertionError("unknown negative case")
    try:
        code, _ = cli(args, phrase=fixture["phrase"])
        assert code == 1
        assert sentinel.read_bytes() == b"synthetic preserved sentinel"
        if fault == "existing-file":
            assert (DEST / "provider").read_bytes() == b"synthetic original"
        elif fault == "destination-symlink":
            assert (DEST / "provider").is_symlink()
        else:
            assert not (DEST / "provider").exists()
        if fault == "pending-marker":
            assert (
                DEST / ".transfer-provider.pending"
            ).read_bytes() == b"synthetic unresolved"
    finally:
        restore()


def main():
    start = time.monotonic()
    fixtures = setup()
    case("root-isolation-and-identity", lambda: identity(0))
    case("original-artifact-exact-size-schema", original_size_gate)
    for name, bit in (
        ("CHOWN", 0),
        ("DAC_OVERRIDE", 1),
        ("FOWNER", 3),
        ("SETGID", 6),
        ("SETUID", 7),
    ):
        case(
            f"capability-required-{name}",
            lambda name=name, bit=bit: capability_probe(name, bit),
        )
    case(
        "staging-directory-custody",
        lambda: check(
            (
                STAGE.stat().st_uid,
                STAGE.stat().st_gid,
                stat.S_IMODE(STAGE.stat().st_mode),
            )
            == (10003, 10003, 0o700)
        ),
    )
    case(
        "destination-directory-custody",
        lambda: check(
            all(
                (p.stat().st_uid, p.stat().st_gid, stat.S_IMODE(p.stat().st_mode))
                == (0, 10001, 0o710)
                for p in (BASE, DEST)
            )
            and (
                APPROVALS.stat().st_uid,
                APPROVALS.stat().st_gid,
                stat.S_IMODE(APPROVALS.stat().st_mode),
            )
            == (0, 0, 0o700)
        ),
    )
    case(
        "receiver-root-custody-and-checksum",
        lambda: (
            (
                metadata(RECEIVER, 0, 0, 0o600),
                check(digest(RECEIVER.read_bytes()) == RECEIVER_SHA256),
            )
            and None
        ),
    )
    for uid in (10001, 10002, 10003):
        case(f"identity-{uid}", lambda uid=uid: as_user(uid, "identity"))
    for kind, fixture in fixtures.items():
        case(
            f"staging-custody-{kind}",
            lambda fixture=fixture: metadata(fixture["path"], 10003, 10003, 0o600),
        )
        case(
            f"staging-read-{kind}",
            lambda fixture=fixture: as_user(
                10003, "read", fixture["path"], fixture["approval"]["ciphertext_sha256"]
            ),
        )
    for fault in (
        "receiver-owner",
        "receiver-ancestor",
        "approval-owner",
        "approval-mode",
        "staging-declaration",
        "staging-owner",
        "staging-mode",
        "destination-owner",
        "destination-group",
        "destination-group-write",
        "destination-world-write",
        "base-group",
        "existing-file",
        "destination-symlink",
        "pending-marker",
        "destination-override",
        "execution-material",
        "original-size-gate",
        "original-474-gate",
        "original-516-gate",
    ):
        case(f"reject-{fault}", lambda fault=fault: negative(fixtures, fault))
    reset(fixtures)
    for kind, fixture in fixtures.items():
        if not case(
            f"install-{kind}", lambda kind=kind, fixture=fixture: install(kind, fixture)
        ):
            break
        case(f"verify-{kind}", lambda kind=kind: check(cli(["verify", kind])[0] == 0))
    for fixture in fixtures.values():
        for name, contents in fixture["contents"].items():
            path = DEST / name
            case(
                f"application-read-{name}",
                lambda path=path, contents=contents: as_user(
                    10001, "read", path, digest(contents)
                ),
            )
            for uid in (10002, 10003):
                case(
                    f"deny-read-{uid}-{name}",
                    lambda uid=uid, path=path: as_user(uid, "deny-read", path),
                )
            for uid in (10001, 10002):
                for action in ("unlink", "replace"):
                    case(
                        f"deny-{action}-{uid}-{name}",
                        lambda uid=uid, path=path, action=action: as_user(
                            uid, "deny-" + action, path
                        ),
                    )
            case(
                f"deny-write-unrelated-{name}",
                lambda path=path: as_user(10002, "deny-write", path),
            )
    for uid in (10001, 10002, 10003):
        for path in (BASE, DEST):
            action = "traverse" if uid == 10001 else "deny-traverse"
            case(
                f"{action}-{uid}-{path.name}",
                lambda uid=uid, path=path, action=action: as_user(uid, action, path),
            )
            case(
                f"deny-create-{uid}-{path.name}",
                lambda uid=uid, path=path: as_user(uid, "deny-create", path),
            )
        for kind in fixtures:
            path = APPROVALS / (kind + ".json")
            for action in ("read", "write", "replace"):
                case(
                    f"deny-approval-{action}-{uid}-{kind}",
                    lambda uid=uid, path=path, action=action: as_user(
                        uid, "deny-" + action, path
                    ),
                )
        case(
            f"deny-receiver-write-{uid}",
            lambda uid=uid: as_user(uid, "deny-write", RECEIVER),
        )
        case(
            f"deny-nonroot-install-{uid}",
            lambda uid=uid: check(
                cli(
                    ["install", "provider", str(fixtures["provider"]["path"]), "10003"],
                    uid=uid,
                    source=Path("/run/reviewed/credential_receiver.py"),
                )[0]
                == 1
            ),
        )
    # Final verification detects any successful destructive access attempt above.
    for kind in fixtures:
        case(
            f"final-verify-{kind}",
            lambda kind=kind: check(cli(["verify", kind])[0] == 0),
        )
    summary = {
        "total": len(RESULTS),
        "passed": sum(x["result"] == "PASS" for x in RESULTS),
        "failures": sum(x["result"] != "PASS" for x in RESULTS),
        "errors": 0,
        "skips": 0,
        "warnings": 0,
        "seconds": round(time.monotonic() - start, 3),
        "receiver_sha256": digest(RECEIVER.read_bytes()),
    }
    print(json.dumps({"summary": summary}), flush=True)
    return bool(summary["failures"])


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "worker":
        worker(int(sys.argv[2]), *sys.argv[3:])
    else:
        try:
            raise SystemExit(main())
        except Exception as error:
            print(json.dumps({"setup_error": type(error).__name__}), flush=True)
            raise SystemExit(2) from None
