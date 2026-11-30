"""Real GPG/OpenSSL/PTY integration on synthetic state; ownership remains modeled."""

import errno
import json
import os
import pty
import select
import signal
import subprocess
import tempfile
import termios
import time
from pathlib import Path

import pytest

pytest.register_assert_rewrite("tests.credential_transfer_fixtures")

from tests.credential_transfer_fixtures import RECEIVER, approval, encrypt  # noqa: E402

pytest_plugins = ["tests.credential_transfer_fixtures"]


@pytest.mark.parametrize("kind", ["streamlit", "provider", "tls-pair"])
def test_real_encrypted_validation_publication_cleanup(
    receiver, private_fs, monkeypatch, auth_payload, tls_material, kind
):
    payload, extra = (
        (auth_payload, {"revision": "renewed"})
        if kind == "streamlit"
        else (
            (b"synthetic-provider-only\n", {}) if kind == "provider" else tls_material()
        )
    )
    encrypted = encrypt(payload, private_fs / "encrypt")
    value = (
        approval(kind, payload, encrypted, **extra)
        if kind != "tls-pair"
        else {
            **extra,
            "ciphertext_bytes": len(encrypted),
            "ciphertext_sha256": __import__("hashlib").sha256(encrypted).hexdigest(),
        }
    )
    value = receiver.descriptor(json.dumps(value), kind)
    monkeypatch.setattr(receiver, "passphrase", lambda: b"synthetic-phrase\n")
    decoded = receiver.decrypt(encrypted, value)
    assert decoded == payload
    with receiver.directory(private_fs) as parent:
        values = receiver.validate(decoded, value)
        receiver.publish(parent, values, kind)
    for name, data in values.items():
        info = (private_fs / name).stat()
        assert (private_fs / name).read_bytes() == data
        assert info.st_uid == os.geteuid() and info.st_gid == os.getegid()
        assert info.st_mode & 0o777 == 0o600 and info.st_nlink == 1
    assert not list((private_fs / "runtime").iterdir())
    assert not list(private_fs.glob(".transfer-*"))


@pytest.mark.parametrize(
    "fault", ["wrong-passphrase", "corrupt", "expansion", "plaintext-digest"]
)
def test_real_gpg_failure_bounds_and_cleanup(receiver, private_fs, monkeypatch, fault):
    payload = b"x" * (500000 if fault == "expansion" else 100)
    encrypted = encrypt(payload, private_fs / "encrypt", compressed=True)
    if fault == "corrupt":
        encrypted = encrypted[:-12] + b"corrupt-data!"
    value = approval("provider", payload, encrypted)
    if fault == "expansion":
        value["plaintext_bytes"] = 128
    if fault == "plaintext-digest":
        value["plaintext_sha256"] = "0" * 64
    monkeypatch.setattr(
        receiver,
        "passphrase",
        lambda: b"wrong\n" if fault == "wrong-passphrase" else b"synthetic-phrase\n",
    )
    with pytest.raises((receiver.Rejected, BrokenPipeError)):
        receiver.decrypt(encrypted, value)
    assert not list((private_fs / "runtime").iterdir())
    assert not (private_fs / "provider").exists()


@pytest.mark.parametrize("fault", ["timeout", "gpg-error", "agent-cleanup"])
def test_injected_subprocess_failure_cleanup(receiver, private_fs, monkeypatch, fault):
    value = approval("provider", b"synthetic", b"cipher")
    monkeypatch.setattr(receiver, "passphrase", lambda: b"synthetic-phrase\n")
    calls = []

    def command(argv, *a, **kw):
        calls.append(argv[0])
        if "gpgconf" in argv[0]:
            if fault == "agent-cleanup":
                raise receiver.Rejected()
            return b""
        if fault == "timeout":
            raise subprocess.TimeoutExpired("synthetic", 0.01)
        if fault == "gpg-error":
            raise receiver.Rejected()
        return b"synthetic"

    monkeypatch.setattr(receiver, "bounded", command)
    with pytest.raises((receiver.Rejected, subprocess.TimeoutExpired)):
        receiver.decrypt(b"cipher", value)
    assert calls == ["/usr/bin/gpg", "/usr/bin/gpgconf"]
    assert bool(list((private_fs / "runtime").iterdir())) == (fault == "agent-cleanup")
    assert not (private_fs / "provider").exists()


@pytest.mark.parametrize(
    "fault",
    [
        "host",
        "eku",
        "expired",
        "revoked",
        "untrusted",
        "key",
        "fingerprint",
        "private-signer",
    ],
)
def test_real_openssl_negative_validation(receiver, tls_material, fault):
    payload, value = tls_material(
        **{
            "host": {"host": "wrong.invalid"},
            "eku": {"eku": False},
            "expired": {"expired": True},
            "revoked": {"revoked": True},
            "untrusted": {"other_ca": True},
        }.get(fault, {})
    )
    if fault == "key":
        other, _ = tls_material()
        fields = json.loads(payload)
        fields["private_key"] = json.loads(other)["private_key"]
        payload = json.dumps(fields).encode()
    if fault == "fingerprint":
        value["certificate_sha256"] = "0" * 64
    if fault == "private-signer":
        value["ca_pem"] = json.loads(payload)["private_key"]
        with pytest.raises(receiver.Rejected):
            receiver.descriptor(json.dumps(value), "tls-pair")
        return
    with pytest.raises(receiver.Rejected):
        receiver.validate_tls(payload, value)


def test_bounded_real_timeout_output_and_stderr(receiver, tmp_path, capfd):
    # Coreutils aliases may be symlinks or multi-call entrypoints. Use an explicitly
    # validated regular interpreter; no receiver executable policy is relaxed.
    python = str(Path("/usr/bin/python3").resolve(strict=True))
    receiver.trusted_executable(python)

    def program(name, source):
        # A real child marker proves rejection occurred after executable validation.
        return [
            python,
            "-I",
            "-c",
            "import os; from pathlib import Path; "
            f"Path({str(tmp_path / name)!r}).write_text(str(os.getpid()))\n{source}",
        ]

    assert (
        receiver.bounded(program("stdout", "os.write(1, b'synthetic')"), limit=9)
        == b"synthetic"
    )
    with pytest.raises(receiver.Rejected):
        receiver.bounded(program("excess", "os.write(1, b'too-much-output')"), limit=3)
    with pytest.raises(receiver.Rejected):
        receiver.bounded(program("timeout", "import time; time.sleep(10)"), timeout=1)
    with pytest.raises(ProcessLookupError):
        os.kill(int((tmp_path / "timeout").read_text()), 0)
    with pytest.raises(receiver.Rejected):
        receiver.bounded(
            program(
                "stderr", "os.write(2, b'SYNTHETIC-DO-NOT-ECHO'); raise SystemExit(7)"
            ),
            limit=1024,
        )
    assert all(
        (tmp_path / name).is_file()
        for name in ("stdout", "excess", "timeout", "stderr")
    )
    captured = capfd.readouterr()
    assert captured.out == captured.err == ""


def test_trusted_executable_rejects_symlink(receiver, private_fs):
    python = Path("/usr/bin/python3").resolve(strict=True)
    receiver.trusted_executable(python)
    alias = private_fs / "python-alias"
    alias.symlink_to(python)
    # private_fs adapts only test-directory custody; the actual leaf open retains
    # O_NOFOLLOW, without mocked executable validation or symlink metadata.
    with pytest.raises(OSError) as failure:
        receiver.trusted_executable(alias)
    assert failure.value.errno == errno.ELOOP


def test_stdlib_tomllib_and_no_terminal_in_clean_python312(auth_payload):
    code = """
import importlib.util, json, sys
s=importlib.util.spec_from_file_location('receiver',sys.argv[1])
m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
p=sys.stdin.buffer.read()
assert m.validate_streamlit(p)['streamlit.toml'] == p
assert not any(x in sys.modules for x in ['config.settings','security.runtime','llm','jwt','toml'])
try: m.passphrase()
except OSError: pass
else: raise AssertionError('controlling terminal must be absent')
print('STDLIB_TOML_AND_NO_TERMINAL: PASS')
"""
    result = subprocess.run(
        ["/usr/bin/python3", "-I", "-c", code, str(RECEIVER)],
        input=auth_payload,
        capture_output=True,
        env={"PATH": "/usr/bin:/bin"},
        start_new_session=True,
        timeout=10,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout == b"STDLIB_TOML_AND_NO_TERMINAL: PASS\n"


def test_real_interactive_pty_disables_echo():
    code = """
import importlib.util, sys
s=importlib.util.spec_from_file_location('receiver',sys.argv[1])
m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
assert m.passphrase() == b'synthetic-private-phrase\\n'
print('PASSPHRASE: PASS')
"""
    child, master = pty.fork()
    if child == 0:
        os.execve(
            "/usr/bin/python3",
            ["/usr/bin/python3", "-I", "-c", code, str(RECEIVER)],
            {"PATH": "/usr/bin:/bin", "LANG": "C"},
        )
    output, exited = b"", False
    try:
        deadline = time.monotonic() + 10
        while b"passphrase:" not in output:
            assert time.monotonic() < deadline
            if select.select([master], [], [], 0.1)[0]:
                output += os.read(master, 4096)
        assert not termios.tcgetattr(master)[3] & termios.ECHO
        os.write(master, b"synthetic-private-phrase\n")
        while time.monotonic() < deadline:
            if select.select([master], [], [], 0.1)[0]:
                try:
                    output += os.read(master, 4096)
                except OSError:
                    break
        _, status = os.waitpid(child, 0)
        exited = True
        assert os.waitstatus_to_exitcode(status) == 0
        assert (
            b"PASSPHRASE: PASS" in output and b"synthetic-private-phrase" not in output
        )
    finally:
        if not exited:
            os.kill(child, signal.SIGKILL)
            os.waitpid(child, 0)
        os.close(master)


def test_cli_errors_never_echo_untrusted_arguments():
    result = subprocess.run(
        ["/usr/bin/python3", "-I", str(RECEIVER), "install", "SYNTHETIC-DO-NOT-ECHO"],
        capture_output=True,
        env={"PATH": "/usr/bin:/bin"},
        timeout=10,
    )
    assert result.returncode == 1 and not result.stdout
    assert (
        result.stderr
        == b"FAIL: maintenance unavailable; preserve state and reconcile before retrying\n"
    )


def test_agent_shutdown_is_observed_before_runtime_removal(
    receiver, private_fs, monkeypatch
):
    payload = b"synthetic-provider"
    encrypted = encrypt(payload, private_fs / "encrypt")
    value = approval("provider", payload, encrypted)
    monkeypatch.setattr(receiver, "passphrase", lambda: b"synthetic-phrase\n")
    actual, pids = receiver.bounded, []

    def command(argv, *a, **kw):
        if argv[0] == "/usr/bin/gpgconf":
            home = argv[2]
            response = subprocess.run(
                [
                    "/usr/bin/gpg-connect-agent",
                    "--homedir",
                    home,
                    "GETINFO pid",
                    "/bye",
                ],
                capture_output=True,
                env={"PATH": "/usr/bin:/bin"},
                timeout=5,
            )
            assert response.returncode == 0
            pids.append(int(response.stdout.splitlines()[0].split()[1]))
        return actual(argv, *a, **kw)

    monkeypatch.setattr(receiver, "bounded", command)
    # Force a real scoped agent even where symmetric --no-symkey-cache needs none.
    # A short synthetic runtime keeps AF_UNIX socket paths within their platform limit.
    with tempfile.TemporaryDirectory(prefix="p19-agent-", dir="/tmp") as runtime:
        monkeypatch.setattr(receiver, "RUN", Path(runtime))
        assert receiver.decrypt(encrypted, value) == payload
        assert len(pids) == 1 and not list(Path(runtime).iterdir())
    deadline = time.monotonic() + 3
    while Path(f"/proc/{pids[0]}/stat").exists():
        # A reparented zombie is terminated and cannot serve requests; PID 1 may reap later.
        if Path(f"/proc/{pids[0]}/stat").read_text().split()[2] == "Z":
            break
        assert time.monotonic() < deadline
        time.sleep(0.02)
