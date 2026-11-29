"""Standalone Linux/Python 3.11+ maintenance receiver. Invoke with trusted python -I.

No application imports, network client, signer, configuration discovery or root override.
Only approved streamlit/provider/tls-pair artifacts can be installed. Services must be stopped.
"""

import argparse
import getpass
import hashlib
import json
import os
import re
import resource
import selectors
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time
import warnings
from contextlib import contextmanager
from pathlib import Path

APP_UID = APP_GID = 10001
BASE = Path("/etc/polymind")
APPROVALS = BASE / "transfer-approvals"
SECRETS = BASE / "secrets"
TYPES = {
    "streamlit": ("streamlit.toml",),
    "provider": ("provider",),
    "tls-pair": ("tls.key", "tls.crt"),
}
ENV = {"PATH": "/usr/bin:/bin", "LANG": "C", "LC_ALL": "C"}
MAX_BYTES = 65536
TIMEOUT = 60
RUN = Path("/run")


class Rejected(Exception):
    """Deliberately contains no artifact or subprocess details."""


class SafeParser(argparse.ArgumentParser):
    def error(self, message):
        raise Rejected("Maintenance rejected")


def require(value):
    if not value:
        raise Rejected("Maintenance rejected")


@contextmanager
def directory(path, owners=(0,), mode=None, group=None):
    """Hold each directory by descriptor: no path-based lstat/open gap."""
    path = Path(path)
    require(path.is_absolute() and ".." not in path.parts)
    fd = os.open("/", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for part in ("", *path.parts[1:]):
            if part:
                child = os.open(
                    part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd
                )
                os.close(fd)
                fd = child
            info = os.fstat(fd)
            require(info.st_uid in owners and info.st_mode & 0o022 == 0)
        if mode is not None:
            require(stat.S_IMODE(info.st_mode) == mode)
        if group is not None:
            require(info.st_gid == group)
        yield fd
    finally:
        os.close(fd)


def regular(fd, owner, mode=0o600):
    info = os.fstat(fd)
    require(
        stat.S_ISREG(info.st_mode)
        and info.st_nlink == 1
        and info.st_uid == owner
        and stat.S_IMODE(info.st_mode) == mode
    )
    return info


def read_at(parent, name, owner, limit=MAX_BYTES, group=None):
    require(Path(name).name == name and name not in {".", ".."})
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
    try:
        before = regular(fd, owner)
        require(group is None or before.st_gid == group)
        require(0 < before.st_size <= limit)
        data = bytearray()
        while len(data) <= limit:
            block = os.read(fd, min(8192, limit + 1 - len(data)))
            if not block:
                break
            data.extend(block)
        after = regular(fd, owner)
        require(
            len(data) <= limit
            and before.st_size == after.st_size == len(data)
            and before.st_mtime_ns == after.st_mtime_ns
            and before.st_ctime_ns == after.st_ctime_ns
        )
        return bytes(data)
    finally:
        os.close(fd)


def strict_json(data):
    def pairs(values):
        require(len(dict(values)) == len(values))
        return dict(values)

    return json.loads(data, object_pairs_hook=pairs)


def descriptor(data, kind):
    require(kind in TYPES)
    value = strict_json(data)
    common = {
        "version",
        "artifact",
        "approval_reference",
        "ciphertext_bytes",
        "ciphertext_sha256",
        "plaintext_bytes",
        "plaintext_sha256",
    }
    extra = {
        "streamlit": {"revision"},
        "provider": set(),
        "tls-pair": {"certificate_sha256", "ca_pem", "crl_pem"},
    }[kind]
    require(
        type(value) is dict
        and set(value) == common | extra
        and value["version"] == "phase19-transfer/1"
        and value["artifact"] == kind
    )
    require(
        type(value["approval_reference"]) is str
        and re.fullmatch(r"[A-Za-z0-9_-]{1,128}", value["approval_reference"])
    )
    for key in ("ciphertext_bytes", "plaintext_bytes"):
        require(type(value[key]) is int and 0 < value[key] <= MAX_BYTES)
    for key in ("ciphertext_sha256", "plaintext_sha256"):
        require(type(value[key]) is str and re.fullmatch("[0-9a-f]{64}", value[key]))
    if kind == "streamlit":
        require(value["revision"] in {"original", "renewed"})
        if value["revision"] == "original":
            require(
                value["ciphertext_bytes"] == 474 and value["plaintext_bytes"] == 516
            )
    if kind == "tls-pair":
        require(
            type(value["certificate_sha256"]) is str
            and re.fullmatch("[0-9a-f]{64}", value["certificate_sha256"])
        )
        for key, label in [("ca_pem", "CERTIFICATE"), ("crl_pem", "X509 CRL")]:
            require(
                type(value[key]) is str
                and 0 < len(value[key]) <= 16384
                and value[key].startswith("-----BEGIN " + label + "-----\n")
                and value[key].count("-----BEGIN ") == 1
            )
    return value


def trusted_executable(path):
    with directory(Path(path).parent) as parent:
        fd = os.open(Path(path).name, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=parent)
        try:
            info = os.fstat(fd)
            require(
                stat.S_ISREG(info.st_mode)
                and info.st_uid == 0
                and info.st_mode & 0o022 == 0
                and info.st_mode & 0o111
            )
        finally:
            os.close(fd)


def child_limits():
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    resource.setrlimit(resource.RLIMIT_AS, (256 * 1024 * 1024,) * 2)
    resource.setrlimit(resource.RLIMIT_CPU, (15, 15))
    resource.setrlimit(resource.RLIMIT_FSIZE, (1024 * 1024,) * 2)


def bounded(argv, data=b"", limit=MAX_BYTES, timeout=TIMEOUT, pass_fds=()):
    """Bound stdout before accumulation, discard stderr, kill/reap timed-out process group."""
    trusted_executable(argv[0])
    process = subprocess.Popen(
        argv,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        env=ENV,
        pass_fds=pass_fds,
        start_new_session=True,
        preexec_fn=child_limits,
    )
    output = bytearray()
    try:
        with selectors.DefaultSelector() as poll:
            for stream in (process.stdin, process.stdout):
                os.set_blocking(stream.fileno(), False)
            poll.register(process.stdout, selectors.EVENT_READ)
            if data:
                poll.register(process.stdin, selectors.EVENT_WRITE)
            else:
                process.stdin.close()
            position, deadline = 0, time.monotonic() + timeout
            while poll.get_map():
                remaining = deadline - time.monotonic()
                require(remaining > 0)
                for key, _ in poll.select(min(remaining, 0.2)):
                    if key.fileobj is process.stdin:
                        position += os.write(
                            process.stdin.fileno(), data[position : position + 4096]
                        )
                        if position == len(data):
                            poll.unregister(process.stdin)
                            process.stdin.close()
                    else:
                        block = os.read(process.stdout.fileno(), 4096)
                        if not block:
                            poll.unregister(process.stdout)
                        else:
                            output.extend(block)
                            require(len(output) <= limit)
            require(process.wait(timeout=max(0.001, deadline - time.monotonic())) == 0)
        return bytes(output)
    finally:
        if process.poll() is None:
            os.killpg(process.pid, signal.SIGKILL)
        process.wait()
        process.stdout.close()
        if not process.stdin.closed:
            process.stdin.close()


def passphrase():
    with open("/dev/tty", "w") as terminal, warnings.catch_warnings():
        require(terminal.isatty())
        warnings.simplefilter("error", getpass.GetPassWarning)
        value = getpass.getpass("Approved artifact passphrase: ", stream=terminal)
    require(
        type(value) is str and bool(value) and "\n" not in value and "\r" not in value
    )
    encoded = value.encode("utf-8")
    require(len(encoded) <= 1023 and b"\0" not in encoded)
    return encoded + b"\n"


def decrypt(ciphertext, approval):
    require(
        len(ciphertext) == approval["ciphertext_bytes"]
        and hashlib.sha256(ciphertext).hexdigest() == approval["ciphertext_sha256"]
    )
    secret = passphrase()
    with directory(RUN):
        home = tempfile.mkdtemp(prefix="polymind-transfer-", dir=RUN)
    os.chmod(home, 0o700)
    read_fd, write_fd = os.pipe()
    try:
        os.write(write_fd, secret)
        os.close(write_fd)
        write_fd = None
        try:
            result = bounded(
                [
                    "/usr/bin/gpg",
                    "--no-options",
                    "--homedir",
                    home,
                    "--batch",
                    "--pinentry-mode",
                    "loopback",
                    "--no-symkey-cache",
                    "--no-auto-key-retrieve",
                    "--passphrase-fd",
                    str(read_fd),
                    "--decrypt",
                ],
                ciphertext,
                limit=approval["plaintext_bytes"],
                pass_fds=(read_fd,),
            )
        finally:
            # Failed cleanup deliberately preserves the isolated home for custodian review.
            bounded(
                ["/usr/bin/gpgconf", "--homedir", home, "--kill", "all"],
                limit=1024,
                timeout=10,
            )
            deadline = time.monotonic() + 3
            while list(Path(home).glob("S.gpg-agent*")):
                require(time.monotonic() < deadline)
                time.sleep(0.02)
            shutil.rmtree(home)
        require(
            len(result) == approval["plaintext_bytes"]
            and hashlib.sha256(result).hexdigest() == approval["plaintext_sha256"]
        )
        return result
    finally:
        os.close(read_fd)
        if write_fd is not None:
            os.close(write_fd)


def validate_streamlit(payload):
    import tomllib

    data = tomllib.loads(payload.decode("utf-8"))
    require(set(data) == {"auth"} and type(data["auth"]) is dict)
    auth = data["auth"]
    tenant = "afabeaf8-0fea-42c9-afb4-7e5c07eff3f3"
    expected = {
        "redirect_uri": "https://polymind.test:9443/oauth2callback",
        "server_metadata_url": f"https://login.microsoftonline.com/{tenant}/v2.0/.well-known/openid-configuration",
        "client_id": "a43f5479-4cbd-45a0-86e0-9c658e77d133",
        "expose_tokens": ["access"],
        "client_kwargs": {
            "scope": "openid api://5aa70f9d-9f9e-4b5b-972b-698d4d68105e/access_as_user"
        },
    }
    require(set(auth) == set(expected) | {"client_secret", "cookie_secret"})
    require(all(auth[key] == value for key, value in expected.items()))
    for key in ("client_secret", "cookie_secret"):
        value = auth[key]
        require(
            type(value) is str
            and 16 <= len(value) <= 4096
            and all(33 <= ord(c) <= 126 for c in value)
            and not any(
                x in value.lower()
                for x in (
                    "<",
                    ">",
                    "placeholder",
                    "operator_controlled",
                    "supplied",
                    "replace",
                    "changeme",
                )
            )
            and value != "7319515e-0342-4c8e-aacb-b5c663c8cda9"
        )
    require(
        re.fullmatch("[A-Za-z0-9_-]{64}", auth["cookie_secret"])
        and auth["client_secret"] != auth["cookie_secret"]
    )
    return {"streamlit.toml": payload}


@contextmanager
def memory_file(data):
    fd = os.memfd_create("polymind-validation", os.MFD_CLOEXEC)
    try:
        os.fchmod(fd, 0o600)
        write_all(fd, data)
        os.lseek(fd, 0, os.SEEK_SET)
        yield fd, f"/proc/self/fd/{fd}"
    finally:
        os.close(fd)


def validate_tls(payload, approval):
    values = strict_json(payload)
    require(type(values) is dict and set(values) == {"certificate", "private_key"})
    require(all(type(v) is str and 0 < len(v) <= 16384 for v in values.values()))
    cert, key = values["certificate"].encode(), values["private_key"].encode()
    require(
        cert.count(b"-----BEGIN ") == 1
        and key.count(b"-----BEGIN ") == 1
        and key.startswith(
            (b"-----BEGIN PRIVATE KEY-----\n", b"-----BEGIN RSA PRIVATE KEY-----\n")
        )
    )
    with (
        memory_file(cert) as (cf, cp),
        memory_file(key) as (kf, kp),
        memory_file(approval["ca_pem"].encode()) as (af, ap),
        memory_file(approval["crl_pem"].encode()) as (rf, rp),
    ):
        fds = (cf, kf, af, rf)

        def ssl(*args):
            return bounded(
                ["/usr/bin/openssl", *args], limit=32768, pass_fds=fds, timeout=10
            )

        der = ssl("x509", "-in", cp, "-outform", "DER")
        require(hashlib.sha256(der).hexdigest() == approval["certificate_sha256"])
        extensions = ssl(
            "x509", "-in", cp, "-noout", "-ext", "subjectAltName,extendedKeyUsage"
        ).decode()
        require(
            re.search(r"\bDNS:polymind\.test(?:\s|,|$)", extensions)
            and "TLS Web Server Authentication" in extensions
        )
        ssl(
            "verify",
            "-no-CApath",
            "-no-CAstore",
            "-CAfile",
            ap,
            "-CRLfile",
            rp,
            "-crl_check",
            "-purpose",
            "sslserver",
            "-verify_hostname",
            "polymind.test",
            cp,
        )
        require(
            ssl("x509", "-in", cp, "-pubkey", "-noout")
            == ssl("pkey", "-in", kp, "-pubout")
        )
    return {"tls.key": key, "tls.crt": cert}


def validate(payload, approval):
    kind = approval["artifact"]
    if kind == "streamlit":
        return validate_streamlit(payload)
    if kind == "tls-pair":
        return validate_tls(payload, approval)
    require(kind == "provider")
    value = payload.decode("utf-8").strip()
    require(
        0 < len(payload) <= 16384
        and value
        and not any(c.isspace() for c in value)
        and all(33 <= ord(c) <= 126 for c in value)
        and not any(x in value.lower() for x in ("placeholder", "changeme", "<", ">"))
    )
    return {"provider": payload}


def write_all(fd, data):
    position = 0
    while position < len(data):
        written = os.write(fd, data[position:])
        require(written > 0)
        position += written


def publish(parent, values, kind):
    """No overwrite/rollback/retry. Any failure after marker creation requires reconciliation."""
    require(kind in TYPES and tuple(values) == TYPES[kind])
    for name in values:
        try:
            os.stat(name, dir_fd=parent, follow_symlinks=False)
        except FileNotFoundError:
            continue
        raise Rejected("Maintenance rejected")
    marker = ".transfer-" + kind + ".pending"
    lock = os.open(
        marker,
        os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
        0o600,
        dir_fd=parent,
    )
    os.close(lock)
    os.fsync(parent)
    for name, data in values.items():
        pending = ".transfer-" + name + ".new"
        fd = os.open(
            pending,
            os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
            0o600,
            dir_fd=parent,
        )
        try:
            write_all(fd, data)
            os.fsync(fd)
            os.lseek(fd, 0, os.SEEK_SET)
            require(os.read(fd, MAX_BYTES + 1) == data)
            os.fchown(fd, APP_UID, APP_GID)
            os.fchmod(fd, 0o600)
            require(regular(fd, APP_UID).st_gid == APP_GID)
            os.fsync(fd)
            os.link(
                pending,
                name,
                src_dir_fd=parent,
                dst_dir_fd=parent,
                follow_symlinks=False,
            )
            os.fsync(parent)
            os.unlink(pending, dir_fd=parent)
            os.fsync(parent)
            require(regular(fd, APP_UID).st_gid == APP_GID)
        finally:
            os.close(fd)
    os.unlink(marker, dir_fd=parent)
    os.fsync(parent)


def main(argv=None):
    parser = SafeParser(description=__doc__)
    parser.add_argument("command", choices=("install", "verify"))
    parser.add_argument("artifact", choices=tuple(TYPES))
    parser.add_argument("ciphertext", nargs="?")
    parser.add_argument("staging_uid", nargs="?", type=int)
    args = parser.parse_args(argv)
    require(os.geteuid() == 0 and sys.flags.isolated and sys.version_info >= (3, 11))
    os.umask(0o077)
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
    # A root-owned script under root-owned, non-writable ancestors is mandatory.
    with directory(Path(__file__).absolute().parent) as parent:
        read_at(parent, Path(__file__).name, 0, limit=MAX_BYTES)
    with (
        directory(BASE, mode=0o710, group=APP_GID),
        directory(APPROVALS, mode=0o700) as approvals,
        directory(SECRETS, mode=0o710, group=APP_GID) as destination,
    ):
        approval = descriptor(
            read_at(approvals, args.artifact + ".json", 0), args.artifact
        )
        if args.command == "verify":
            require(args.ciphertext is None and args.staging_uid is None)
            os.stat(
                ".", dir_fd=destination
            )  # descriptor remains live throughout validation
            try:
                os.stat(
                    ".transfer-" + args.artifact + ".pending",
                    dir_fd=destination,
                    follow_symlinks=False,
                )
            except FileNotFoundError:
                pass
            else:
                raise Rejected("Maintenance rejected")
            values = {
                name: read_at(destination, name, APP_UID, group=APP_GID)
                for name in TYPES[args.artifact]
            }
            if args.artifact == "tls-pair":
                payload = json.dumps(
                    {
                        "certificate": values["tls.crt"].decode(),
                        "private_key": values["tls.key"].decode(),
                    }
                ).encode()
                validate_tls(payload, approval)
            else:
                payload = next(iter(values.values()))
                require(
                    len(payload) == approval["plaintext_bytes"]
                    and hashlib.sha256(payload).hexdigest()
                    == approval["plaintext_sha256"]
                )
                validate(payload, approval)
        else:
            require(
                args.ciphertext is not None
                and args.staging_uid is not None
                and args.staging_uid > 0
            )
            source = Path(args.ciphertext)
            with directory(
                source.parent, owners=(0, args.staging_uid), mode=0o700
            ) as staging:
                encrypted = read_at(staging, source.name, args.staging_uid)
            payload = decrypt(encrypted, approval)
            publish(destination, validate(payload, approval), args.artifact)
    print(
        "PASS: approved artifact verified; fixed destinations; private metadata checked"
    )


if __name__ == "__main__":

    def terminate(signum, frame):
        raise KeyboardInterrupt

    signal.signal(signal.SIGTERM, terminate)
    try:
        main()
    except (Exception, KeyboardInterrupt):
        print(
            "FAIL: maintenance unavailable; preserve state and reconcile before retrying",
            file=sys.stderr,
        )
        raise SystemExit(1) from None
