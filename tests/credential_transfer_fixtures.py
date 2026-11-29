"""Synthetic-only receiver fixtures; no application configuration or live identity."""

import hashlib
import importlib.util
import json
import os
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest
import toml
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

RECEIVER = (
    Path(__file__).resolve().parents[1] / "maintenance/phase19/credential_receiver.py"
)


@pytest.fixture
def receiver(monkeypatch):
    spec = importlib.util.spec_from_file_location("synthetic_receiver", RECEIVER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    # Project Python 3.10 unit tests use existing TOML parser; separate 3.12 process
    # tests exercise real stdlib tomllib with the unmodified standalone file.
    monkeypatch.setitem(sys.modules, "tomllib", toml)
    return module


@pytest.fixture
def auth_payload():
    value = {
        "auth": {
            "redirect_uri": "https://polymind.test:9443/oauth2callback",
            "server_metadata_url": "https://login.microsoftonline.com/afabeaf8-0fea-42c9-afb4-7e5c07eff3f3/v2.0/.well-known/openid-configuration",
            "client_id": "a43f5479-4cbd-45a0-86e0-9c658e77d133",
            "client_secret": "synthetic-client-value-unique-0123456789",
            "cookie_secret": "S" * 64,
            "expose_tokens": ["access"],
            "client_kwargs": {
                "scope": "openid api://5aa70f9d-9f9e-4b5b-972b-698d4d68105e/access_as_user"
            },
        }
    }
    return toml.dumps(value).encode()


def approval(kind, payload, ciphertext=b"ciphertext", **extra):
    return dict(
        version="phase19-transfer/1",
        artifact=kind,
        approval_reference="SYNTHETIC_ONLY",
        ciphertext_bytes=len(ciphertext),
        ciphertext_sha256=hashlib.sha256(ciphertext).hexdigest(),
        plaintext_bytes=len(payload),
        plaintext_sha256=hashlib.sha256(payload).hexdigest(),
        **extra,
    )


@pytest.fixture
def private_fs(receiver, tmp_path, monkeypatch):
    """Real descriptor/filesystem tests, modeled UID policy, never actual root transition."""
    info = Path("/tmp").stat()
    actual = os.fstat

    def metadata(fd):
        value = actual(fd)
        if (value.st_dev, value.st_ino) == (info.st_dev, info.st_ino):
            return SimpleNamespace(st_uid=0, st_gid=0, st_mode=0o40755)
        return value

    monkeypatch.setattr(receiver.os, "fstat", metadata)
    original = receiver.directory

    def directory(path, owners=(0,), **kwargs):
        return original(path, owners=tuple(set(owners) | {os.geteuid()}), **kwargs)

    monkeypatch.setattr(receiver, "directory", directory)
    monkeypatch.setattr(receiver, "APP_UID", os.geteuid())
    monkeypatch.setattr(receiver, "APP_GID", os.getegid())
    runtime = tmp_path / "runtime"
    runtime.mkdir(mode=0o700)
    monkeypatch.setattr(receiver, "RUN", runtime)
    tmp_path.chmod(0o700)
    return tmp_path


@pytest.fixture(scope="module")
def tls_material():
    now = datetime.now(timezone.utc)
    ca_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    ca_name = x509.Name(
        [x509.NameAttribute(NameOID.COMMON_NAME, "Synthetic transfer CA")]
    )
    ca = (
        x509.CertificateBuilder()
        .subject_name(ca_name)
        .issuer_name(ca_name)
        .public_key(ca_key.public_key())
        .serial_number(1)
        .not_valid_before(now - timedelta(days=1))
        .not_valid_after(now + timedelta(days=10))
        .add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True)
        .add_extension(
            x509.KeyUsage(True, False, False, False, False, True, True, False, False),
            critical=True,
        )
        .sign(ca_key, hashes.SHA256())
    )

    def create(
        host="polymind.test", eku=True, expired=False, revoked=False, other_ca=False
    ):
        key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        signer = (
            rsa.generate_private_key(public_exponent=65537, key_size=2048)
            if other_ca
            else ca_key
        )
        builder = (
            x509.CertificateBuilder()
            .subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, host)]))
            .issuer_name(ca_name)
            .public_key(key.public_key())
            .serial_number(2)
            .not_valid_before(now - timedelta(days=2))
            .not_valid_after(
                now - timedelta(days=1) if expired else now + timedelta(days=2)
            )
            .add_extension(
                x509.SubjectAlternativeName([x509.DNSName(host)]), critical=False
            )
        )
        if eku:
            builder = builder.add_extension(
                x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), critical=False
            )
        cert = builder.sign(signer, hashes.SHA256())
        crl_builder = (
            x509.CertificateRevocationListBuilder()
            .issuer_name(ca_name)
            .last_update(now - timedelta(hours=1))
            .next_update(now + timedelta(days=1))
        )
        if revoked:
            crl_builder = crl_builder.add_revoked_certificate(
                x509.RevokedCertificateBuilder()
                .serial_number(2)
                .revocation_date(now - timedelta(minutes=5))
                .build()
            )
        crl = crl_builder.sign(ca_key, hashes.SHA256())
        pem = cert.public_bytes(serialization.Encoding.PEM).decode()
        private = key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.PKCS8,
            serialization.NoEncryption(),
        ).decode()
        payload = json.dumps({"certificate": pem, "private_key": private}).encode()
        descriptor = approval(
            "tls-pair",
            payload,
            certificate_sha256=cert.fingerprint(hashes.SHA256()).hex(),
            ca_pem=ca.public_bytes(serialization.Encoding.PEM).decode(),
            crl_pem=crl.public_bytes(serialization.Encoding.PEM).decode(),
        )
        return payload, descriptor

    return create


def encrypt(payload, home, phrase=b"synthetic-phrase", compressed=False):
    home.mkdir(mode=0o700)
    (home / "payload").write_bytes(payload)
    (home / "payload").chmod(0o600)
    result = subprocess.run(
        [
            "/usr/bin/gpg",
            "--no-options",
            "--homedir",
            str(home),
            "--batch",
            "--pinentry-mode",
            "loopback",
            "--passphrase-fd",
            "0",
            "--symmetric",
            "--cipher-algo",
            "AES256",
            "--s2k-count",
            "65536",
            "--compress-algo",
            "zlib" if compressed else "none",
            "--output",
            str(home / "artifact.gpg"),
            str(home / "payload"),
        ],
        input=phrase + b"\n",
        capture_output=True,
        env={"PATH": "/usr/bin:/bin", "LANG": "C"},
        timeout=20,
    )
    assert result.returncode == 0, "Synthetic encryption failed"
    encrypted = (home / "artifact.gpg").read_bytes()
    subprocess.run(
        ["/usr/bin/gpgconf", "--homedir", str(home), "--kill", "all"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
        timeout=10,
    )
    return encrypted
