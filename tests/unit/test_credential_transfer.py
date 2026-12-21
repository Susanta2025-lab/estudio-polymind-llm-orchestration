"""Fixed receiver contracts and deterministic failures; no real root installation."""

import builtins
import getpass
import json
import os
import stat
from concurrent.futures import ThreadPoolExecutor

import pytest
import toml

pytest.register_assert_rewrite("tests.credential_transfer_fixtures")

from tests.credential_transfer_fixtures import approval  # noqa: E402

pytest_plugins = ["tests.credential_transfer_fixtures"]


@pytest.mark.parametrize('creation_umask', [0o022, 0o077], ids=['umask-0022', 'umask-0077'])
def test_receiver_verification_precedes_final_network_directory_custody(receiver, private_fs, creation_umask):
    base = private_fs / 'synthetic-etc-polymind'
    previous_umask = os.umask(creation_umask)
    try:
        base.mkdir(mode=0o710)
    finally:
        os.umask(previous_umask)
    # mkdir's requested mode is masked; establish the exact receiver contract.
    base.chmod(0o710)
    assert stat.S_IMODE(base.stat().st_mode) == 0o710
    with receiver.directory(base, mode=0o710, group=receiver.APP_GID):
        pass
    # This is a preparatory transition only. The receiver deliberately refuses
    # runtime custody; it must not be rerun after finalization/sealing.
    base.chmod(0o700)
    assert stat.S_IMODE(base.stat().st_mode) == 0o700
    with pytest.raises(receiver.Rejected):
        with receiver.directory(base, mode=0o710, group=receiver.APP_GID):
            pytest.fail('receiver accepted the runtime-only mode')


def test_original_sizes_and_renewed_descriptor(receiver, auth_payload):
    value = approval("streamlit", auth_payload, revision="original")
    with pytest.raises(receiver.Rejected):
        receiver.descriptor(json.dumps(value), "streamlit")
    value.update(ciphertext_bytes=474, plaintext_bytes=516)
    assert receiver.descriptor(json.dumps(value), "streamlit") == value
    value.update(revision="renewed", ciphertext_bytes=1024)
    assert receiver.descriptor(json.dumps(value), "streamlit") == value


@pytest.mark.parametrize(
    "change",
    [
        {"artifact": "execution-authority"},
        {"destination": "/etc/shadow"},
        {"ciphertext_bytes": 0},
        {"ciphertext_bytes": 65537},
        {"plaintext_bytes": True},
        {"plaintext_bytes": 65537},
        {"ciphertext_sha256": "invalid"},
        {"plaintext_sha256": "A" * 64},
        {"approval_reference": "../untrusted"},
        {"revision": "unreviewed"},
    ],
)
def test_descriptor_rejection(receiver, auth_payload, change):
    value = approval("streamlit", auth_payload, revision="renewed")
    with pytest.raises((receiver.Rejected, ValueError)):
        receiver.descriptor(json.dumps({**value, **change}), "streamlit")


def test_duplicate_descriptor_fields(receiver):
    with pytest.raises(receiver.Rejected):
        receiver.strict_json('{"artifact":"provider","artifact":"streamlit"}')


@pytest.mark.parametrize(
    "key,value",
    [
        ("redirect_uri", "https://foreign.invalid/oauth2callback"),
        ("server_metadata_url", "https://foreign.invalid/metadata"),
        ("client_id", "wrong-client"),
        ("expose_tokens", ["id", "access"]),
        ("client_kwargs", {"scope": "openid profile"}),
        ("client_secret", "<PLACEHOLDER>"),
        ("client_secret", "short"),
        ("client_secret", "7319515e-0342-4c8e-aacb-b5c663c8cda9"),
        ("client_secret", "secret\nwith-newline"),
        ("cookie_secret", "weak"),
        ("cookie_secret", "!" * 64),
        ("client_secret", "S" * 64),
    ],
)
def test_oidc_rejections(receiver, auth_payload, key, value):
    data = toml.loads(auth_payload.decode())
    data["auth"][key] = value
    with pytest.raises(receiver.Rejected):
        receiver.validate_streamlit(toml.dumps(data).encode())


@pytest.mark.parametrize(
    "payload", [b"not [ valid", b"\xff", b"auth = 1", b"[auth.other]\na=1"]
)
def test_malformed_oidc(receiver, payload):
    with pytest.raises((receiver.Rejected, ValueError, TypeError)):
        receiver.validate_streamlit(payload)


def test_exact_oidc_and_cookie_preserved(receiver, auth_payload):
    assert receiver.validate_streamlit(auth_payload) == {"streamlit.toml": auth_payload}
    data = toml.loads(auth_payload.decode())
    data["auth"]["extra"] = "unapproved"
    with pytest.raises(receiver.Rejected):
        receiver.validate_streamlit(toml.dumps(data).encode())
    data = toml.loads(auth_payload.decode())
    data["other"] = {}
    with pytest.raises(receiver.Rejected):
        receiver.validate_streamlit(toml.dumps(data).encode())


@pytest.mark.parametrize(
    "payload", [b"", b"\n", b"key with space", b"<PLACEHOLDER>", b"\0bad", b"x" * 16385]
)
def test_provider_local_rejections(receiver, payload):
    with pytest.raises(receiver.Rejected):
        receiver.validate(payload, {"artifact": "provider"})


def test_provider_validates_structure_only(receiver):
    payload = b"synthetic-provider-only\n"
    assert receiver.validate(payload, {"artifact": "provider"}) == {"provider": payload}


@pytest.mark.parametrize(
    "fault",
    ["symlink", "hardlink", "fifo", "public", "empty", "oversized", "wrong-owner"],
)
def test_source_file_attacks(receiver, private_fs, fault):
    path = private_fs / "cipher"
    path.write_bytes(b"cipher")
    path.chmod(0o600)
    if fault == "symlink":
        path.rename(private_fs / "target")
        path.symlink_to(private_fs / "target")
    if fault == "hardlink":
        os.link(path, private_fs / "link")
    if fault == "fifo":
        path.unlink()
        os.mkfifo(path, 0o600)
    if fault == "public":
        path.chmod(0o644)
    if fault == "empty":
        path.write_bytes(b"")
    if fault == "oversized":
        path.write_bytes(b"x" * 65537)
    with (
        receiver.directory(private_fs) as fd,
        pytest.raises((receiver.Rejected, OSError)),
    ):
        receiver.read_at(
            fd, "cipher", os.geteuid() + (1 if fault == "wrong-owner" else 0)
        )


@pytest.mark.parametrize(
    "fault", ["symlink", "writable", "wrong-owner", "missing", "traversal"]
)
def test_directory_attacks(receiver, private_fs, fault):
    path = private_fs / "stage"
    path.mkdir(mode=0o700)
    if fault == "symlink":
        path.rmdir()
        path.symlink_to(private_fs, target_is_directory=True)
    if fault == "writable":
        path.chmod(0o770)
    if fault == "missing":
        path = path / "missing"
    if fault == "traversal":
        path = path / ".."
    # Use the real original implementation for the wrong-owner assertion.
    if fault == "wrong-owner":
        actual = receiver.os.fstat

        def foreign(fd):
            value = actual(fd)
            from types import SimpleNamespace

            return SimpleNamespace(
                st_uid=999999, st_gid=value.st_gid, st_mode=value.st_mode
            )

        receiver.os.fstat = foreign
    with pytest.raises((receiver.Rejected, OSError)):
        with receiver.directory(path):
            pass


def test_descriptor_pins_ancestor_during_substitution(receiver, private_fs):
    stage = private_fs / "stage"
    stage.mkdir(mode=0o700)
    (stage / "cipher").write_bytes(b"trusted-ciphertext")
    (stage / "cipher").chmod(0o600)
    with receiver.directory(stage) as fd:
        stage.rename(private_fs / "original")
        stage.symlink_to("/nonexistent-untrusted", target_is_directory=True)
        assert receiver.read_at(fd, "cipher", os.geteuid()) == b"trusted-ciphertext"


def test_publication_metadata_cookie_and_no_overwrite(
    receiver, private_fs, auth_payload
):
    with receiver.directory(private_fs) as fd:
        receiver.publish(fd, {"streamlit.toml": auth_payload}, "streamlit")
        value = private_fs / "streamlit.toml"
        info = value.stat()
        assert value.read_bytes() == auth_payload
        assert info.st_uid == os.geteuid() and info.st_gid == os.getegid()
        assert info.st_mode & 0o777 == 0o600 and info.st_nlink == 1
        with pytest.raises(receiver.Rejected):
            receiver.publish(fd, {"streamlit.toml": b"replacement"}, "streamlit")
        assert value.read_bytes() == auth_payload
    assert sorted(p.name for p in private_fs.iterdir()) == ["runtime", "streamlit.toml"]


@pytest.mark.parametrize("fault", ["symlink", "file", "pending", "arbitrary"])
def test_destination_refusals_preserve_files(receiver, private_fs, fault):
    final = private_fs / "provider"
    sentinel = private_fs / "unrelated"
    sentinel.write_bytes(b"keep")
    if fault == "symlink":
        final.symlink_to(sentinel)
    if fault == "file":
        final.write_bytes(b"keep-final")
    if fault == "pending":
        (private_fs / ".transfer-provider.pending").write_bytes(b"uncertain")
    with (
        receiver.directory(private_fs) as fd,
        pytest.raises((receiver.Rejected, OSError)),
    ):
        receiver.publish(
            fd,
            {"/etc/shadow": b"bad"} if fault == "arbitrary" else {"provider": b"new"},
            "provider",
        )
    assert sentinel.read_bytes() == b"keep"
    if fault == "file":
        assert final.read_bytes() == b"keep-final"


def test_concurrent_publication_one_winner(receiver, private_fs):
    def install(_):
        try:
            with receiver.directory(private_fs) as fd:
                receiver.publish(fd, {"provider": b"synthetic-only"}, "provider")
            return True
        except (receiver.Rejected, OSError):
            return False

    with ThreadPoolExecutor(max_workers=4) as pool:
        assert sum(pool.map(install, range(4))) == 1
    assert (private_fs / "provider").read_bytes() == b"synthetic-only"


@pytest.mark.parametrize("failure", ["write", "fsync", "link", "post-link"])
def test_interruption_preserves_uncertain_marker(
    receiver, private_fs, monkeypatch, failure
):
    if failure == "write":
        monkeypatch.setattr(
            receiver, "write_all", lambda *a: (_ for _ in ()).throw(KeyboardInterrupt())
        )
    if failure == "fsync":
        monkeypatch.setattr(
            receiver.os,
            "fsync",
            lambda *a: (_ for _ in ()).throw(OSError("synthetic sync")),
        )
    if failure in {"link", "post-link"}:
        actual = receiver.os.link

        def link(*a, **kw):
            if failure == "post-link":
                actual(*a, **kw)
            raise OSError("synthetic publication interruption")

        monkeypatch.setattr(receiver.os, "link", link)
    with (
        receiver.directory(private_fs) as fd,
        pytest.raises((OSError, KeyboardInterrupt)),
    ):
        receiver.publish(fd, {"provider": b"synthetic-only"}, "provider")
    assert (private_fs / ".transfer-provider.pending").exists()
    if (private_fs / "provider").exists():
        assert (private_fs / "provider").read_bytes() == b"synthetic-only"


def test_tls_partial_pair_blocks_retry(receiver, private_fs, monkeypatch):
    actual = receiver.os.link

    def link(src, dest, **kw):
        if dest == "tls.crt":
            raise OSError("synthetic second-file failure")
        return actual(src, dest, **kw)

    monkeypatch.setattr(receiver.os, "link", link)
    with receiver.directory(private_fs) as fd:
        with pytest.raises(OSError):
            receiver.publish(fd, {"tls.key": b"key", "tls.crt": b"cert"}, "tls-pair")
        assert (private_fs / "tls.key").read_bytes() == b"key"
        assert not (private_fs / "tls.crt").exists()
        assert (private_fs / ".transfer-tls-pair.pending").exists()
        with pytest.raises(receiver.Rejected):
            receiver.publish(fd, {"tls.key": b"key", "tls.crt": b"cert"}, "tls-pair")


@pytest.mark.parametrize(
    "phrase", ["", "bad\nphrase", "bad\rphrase", "x" * 1024, "nul\0phrase"]
)
def test_passphrase_rejection(receiver, monkeypatch, phrase):
    class Terminal:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            pass

        def isatty(self):
            return True

    monkeypatch.setattr(builtins, "open", lambda *a: Terminal())
    monkeypatch.setattr(getpass, "getpass", lambda *a, **kw: phrase)
    with pytest.raises(receiver.Rejected):
        receiver.passphrase()


def test_terminal_echo_fallback_refused(receiver, monkeypatch):
    class Terminal:
        def __enter__(self):
            return self

        def __exit__(self, *a):
            pass

        def isatty(self):
            return True

    monkeypatch.setattr(builtins, "open", lambda *a: Terminal())

    def fallback(*a, **kw):
        import warnings

        warnings.warn("synthetic fallback", getpass.GetPassWarning)

    monkeypatch.setattr(getpass, "getpass", fallback)
    with pytest.raises(getpass.GetPassWarning):
        receiver.passphrase()


def test_ciphertext_rejected_before_passphrase(receiver, monkeypatch):
    monkeypatch.setattr(receiver, "passphrase", lambda: pytest.fail("must not prompt"))
    value = approval("provider", b"plaintext", b"cipher")
    for cipher in (b"other", b"cipher-too-long"):
        with pytest.raises(receiver.Rejected):
            receiver.decrypt(cipher, value)


def test_operational_cli_has_no_root_or_execution_install(receiver):
    for argv in [
        ("install", "execution-authority"),
        ("install", "provider", "--root", "/tmp/test"),
    ]:
        with pytest.raises(receiver.Rejected):
            receiver.main(argv)
    assert set(receiver.TYPES) == {"streamlit", "provider", "tls-pair"}
