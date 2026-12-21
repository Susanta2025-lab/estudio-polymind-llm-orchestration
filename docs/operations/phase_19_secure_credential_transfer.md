# Phase 19B secure credential transfer — future operator guide

29 November 2026. **Preparation only; actual use requires later explicit authorization.**
Gate A BLOCKED; 19A COMPLETE; 19B ACTIVE; 19C NOT_STARTED. Local Identity Bootstrap is already
complete; do not repeat login, PKI issuance or credential generation to use this guide.
See the [engineering report](../codex/reports/phase_19b_secure_credential_transfer_mechanism_preparation.md).

## A. Offline mechanism and reviewed identity

The standalone [receiver](../../maintenance/phase19/credential_receiver.py) implements
`install|verify` for `streamlit`, `tls-pair` and `provider` only. It imports no PolyMind runtime
and is excluded from application images by `.dockerignore`. It needs trusted Linux Python
3.11+ with stdlib tomllib, `/usr/bin/gpg`, `/usr/bin/gpgconf`, `/usr/bin/openssl` (OpenSSL 3),
Linux memfd/procfs, POSIX descriptors and a local filesystem supporting hard links/fsync.
These dependencies must already exist on the guest; absence means stop, not install packages.

Reviewed source baseline: `fd5cffd2539ddf5b14ab38e7f51fe55a16283423`. The receiver is new,
uncommitted engineering work against that baseline, **not present in that commit or deployed**.
After user review/checkpoint, record the actual accepted receiver revision and this SHA-256
through a protected independent channel before use:

```text
e893cb6ac209aca7864d1c9ffab13c6c0f57617d75dee2d4bf21384df061ce97
```

The receiver hash identifies public code, not a credential. The baseline hosted CI run validates
the starting commit, not this new receiver. New synthetic/regression results are in the report.
The supplementary [A9 privilege report](../codex/reports/phase_19b_secure_credential_transfer_a9_privilege_verification.md)
records **A9 PASS: 125 standalone checks**, with real root-to-10001 ownership, actual application
reads, unrelated-user denial and staging-user isolation in a network-disabled Ubuntu 24.04
maintenance container. The receiver remains byte-identical; the production image is preserved.
The prior report retains its historical Docker-unavailable finding. Native Windows PowerShell
parsed both command blocks historically; real Windows transfer, guest filesystem behavior,
VM host trust and remote privileges remain pending. Resolve these acceptance limits before
operational reliance. Never equate synthetic receiver tests with operational network transfer.

## B. Future protected artifact and approval preparation

Only after separate artifact-specific authorization, the custodian prepares the protected
original inputs and independently records approved ciphertext and plaintext sizes/SHA-256.
Keep original encrypted backups and production cookie unchanged. No actual descriptor or
credential is supplied by this guide. A hash arriving alongside untrusted ciphertext is not
authenticity: compare against a separately protected, trusted reference and reviewed provenance.

The fixed root-owned descriptor locations are:

```text
/etc/polymind/transfer-approvals/streamlit.json
/etc/polymind/transfer-approvals/tls-pair.json
/etc/polymind/transfer-approvals/provider.json
```

The custodian provisions these non-executable but sensitive approval records via an existing
authorized protected process, outside SCP's user-writable staging. Root owns each regular,
single-link `0600` descriptor under root-owned `0700` transfer-approvals. Do not copy a sender's
JSON into this directory as an approval. No receiver option creates, replaces or authorizes a
descriptor. Descriptor updates themselves need renewed review, including any rotated artifact.

Each descriptor has exactly these common fields:

| Field | Contract |
|---|---|
| `version` | `phase19-transfer/1` |
| `artifact` | One fixed supported type |
| `approval_reference` | Protected review reference; 1–128 letters, digits, underscore or hyphen |
| `ciphertext_bytes` / `plaintext_bytes` | Positive integers, at most 65536 each |
| `ciphertext_sha256` / `plaintext_sha256` | Exact lowercase 64-hex digests from trusted custody |

Extra fields are type-specific; extra/unrecognized/duplicate JSON fields fail closed:

- **Streamlit:** `revision` must be `original` or `renewed`. Original strictly requires
  **474 ciphertext bytes / 516 plaintext bytes**. These are historical original-artifact sizes,
  not generic schema limits. The protected descriptor's hashes must identify those original
  bytes. A changed artifact cannot reuse that approval: a renewed descriptor, provenance and
  explicit approval are required. Exact plaintext bytes are installed without rewriting TOML;
  the independently recorded plaintext digest preserves the approved production cookie.
- **TLS pair:** add `certificate_sha256` (SHA-256 of certificate DER), `ca_pem` (one approved
  public CA certificate) and `crl_pem` (one approved current public CRL). Plaintext is a UTF-8
  JSON object with exactly `certificate` and `private_key`, containing PEM strings at most
  16384 characters each. This envelope must cross the boundary **only encrypted**. No CA
  private key or full CA archive is needed or accepted as the public trust field. The trusted
  descriptor binds this exact encrypted pair and its designated public certificate fingerprint.
- **Provider:** no extra fields. Operational provider selection/header/custody approval is
  still pending. The payload is the approved UTF-8 secret-file content, at most 16384 bytes;
  nonempty printable ASCII credential after stripping outer whitespace, no internal whitespace
  or placeholders. This bounded maintenance lane is narrower than generic runtime consumption;
  a future provider needing another encoding requires review, not a relaxed ad hoc installation.
  Local structure does not prove validity, entitlement, expiry or provider acceptance.

TOML validation fixes the approved callback, tenant-specific metadata endpoint, browser client,
`openid` plus the API `access_as_user` scope, and `expose_tokens=["access"]`. It rejects added
providers/fields/scopes, malformed/placeholder credentials and cookie changes relative to the
trusted plaintext digest. The production cookie must be the existing independent 64-character
URL-safe value; this utility never generates one. Read the existing
[OIDC contract](../security/entra_v2.md), not synthetic values from tests.

TLS validation checks parsing, `DNS:polymind.test`, serverAuth EKU, current chain/hostname/
purpose/CRL validity and signature through only the approved public CA, exact leaf fingerprint
and private-key correspondence. OpenSSL uses anonymous memory files; no decrypted TLS staging
file is created. Browser-level revocation enforcement remains unimplemented.

Prepare ciphertext only in protected Windows transfer storage using the separately approved
custodian procedure; do not copy plaintext TOML/key/provider values into Windows staging,
clipboard, argv, environment, logs or chat. Use symmetric authenticated/integrity-protected GPG
with AES-256, an independently protected passphrase and no shared operational GPG home. Record
metadata/digests privately. Original encrypted TOML needs no re-encryption for this mechanism.

## C. Future infrastructure and maintenance prerequisites

Follow [Gates A–E](phase_19_vm.md#next-authorized-session--gates-ae), preserving separate source,
privacy, financial/provider/quota and independent execution approvals. Before any connection:

1. Obtain fresh Azure lifecycle/resource/cost/window/cutoff/deallocation/residual-owner
   authorization. Verify the exact VM and private Tailscale peer identity/reachability.
2. Independently establish the expected VM host-key fingerprint through an authorized trusted
   channel and compare its endpoint-specific known_hosts record. TOFU/ssh-keyscan alone is
   insufficient. Stop on mismatch; never disable verification or replace trust blindly.
3. Select the existing Windows OpenSSH identity; keep its passphrase protection and disabled
   agent. Review effective SSH configuration privately, including ProxyCommand, forwarding,
   identities and known_hosts. No key copying, agent enablement, blanket sudo or sudoers edits.
4. Confirm existing authorized interactive maintenance authority or a named custodian. Missing
   suitable privileges means stop. No `sudo -n`, `NOPASSWD: python` or generic root upload grant.
5. Confirm all application services stopped and automatic startup disabled for installation.
   This is an operator prerequisite, not something the receiver can prove without operational
   access. Preserve data/authorities, filesystem UUID, pinned images and staged Compose.
6. The custodian must verify the actual local target filesystem, root-owned ancestors and
   root:10001 `0710` `/etc/polymind` and `secrets`. They must already exist; the receiver creates
   no parents and repairs no unsafe modes. Transfer-approvals is root:root `0700`. Execution
   authority remains 10001:10001 `0700`; compose.env remains root-custodied `0600` with no inline
   credentials. This receiver does not install either execution records or compose.env.

Future guest dependency checks (no installation or secret content output):

```bash
/usr/bin/python3 -I -c 'import sys,tomllib; assert sys.version_info >= (3,11)'
/usr/bin/gpg --version
/usr/bin/gpgconf --version
/usr/bin/openssl version
```

### Root-custodied receiver provisioning

The fixed proposed host path is `/opt/polymind/maintenance/credential_receiver.py`. A trusted
custodian must inspect its ancestors first: root-owned, no group/other write, no symlinks;
maintenance directory root:root `0700`. Use the existing authorized non-overwriting maintenance
workflow to copy **only this reviewed non-secret code** as root:root `0600`. Do not execute a
user-owned source file as root. Stop if a destination already exists until its identity is
reconciled; replacement is a separate decision. This is not a new sudo entitlement.

After provisioning, compare against the independently protected reviewed code hash, not a hash
supplied by the same untrusted source. These are future read-only checks:

```bash
sudo namei -l /opt/polymind/maintenance/credential_receiver.py
sudo stat -c '%F %u:%g %a %h' /opt/polymind/maintenance/credential_receiver.py
sudo sha256sum /opt/polymind/maintenance/credential_receiver.py
sudo namei -l /etc/polymind/secrets /etc/polymind/transfer-approvals
```

The receiver independently requires root, Python isolated mode, a root-owned `0600` single-link
script and protected root ancestors. Guest interpreter/stdlib, executables and trusted root
remain part of the trust base. None of this has been installed on Azure in this task.

## D. Future interactive ciphertext transfer and installation

The commands below are **not authorized for execution by this engineering task**. Inputs are
read privately from approved records. Do not put credentials/passphrases into these variables.
Each artifact gets a reviewed, new staging filename. No automatic loop over credentials.

### Windows PowerShell

```powershell
$SshTarget = Read-Host 'Approved VM user@private-endpoint or exact SSH alias'
$Identity = Read-Host 'Existing dedicated Windows SSH identity path'
$Ciphertext = Read-Host 'Protected Windows ciphertext path'
$RemoteCipher = Read-Host 'Approved absolute remote ciphertext staging filename'
if ($SshTarget -notmatch '^[A-Za-z0-9][A-Za-z0-9_.@-]*$') { throw 'Invalid reviewed target' }
if ($RemoteCipher -notmatch '^/[A-Za-z0-9_./-]+$' -or $RemoteCipher -match '(^|/)\.\.(/|$)') { throw 'Invalid staging path' }
$CipherInfo = Get-Item -LiteralPath $Ciphertext -Force -ErrorAction Stop
if ($CipherInfo.PSIsContainer -or ($CipherInfo.Attributes -band [IO.FileAttributes]::ReparsePoint)) { throw 'Unsafe ciphertext entry' }
Get-Acl -LiteralPath $Ciphertext -ErrorAction Stop | Format-List
Get-FileHash -LiteralPath $Ciphertext -Algorithm SHA256 -ErrorAction Stop
& "$env:WINDIR\System32\OpenSSH\ssh.exe" -G -i $Identity -o IdentitiesOnly=yes -o StrictHostKeyChecking=yes -o BatchMode=no $SshTarget
if ($LASTEXITCODE -ne 0) { throw 'SSH configuration review failed' }
```

Review the Windows ACL, ciphertext size/hash and effective SSH output privately against the
separately protected approval reference before proceeding; unexpected ACL access means stop.
The trusted custodian first prepares a
new user-owned `0700` remote staging directory, with no symlink, unsafe ancestor or existing
ciphertext destination; confirm the numeric owner and exact approved filename. No source path
is invented here. User-owned ancestors may be renamed, so the receiver walks them by descriptor,
reads a fixed inode and checks against the independent descriptor digest before decryption.
The operator remains trusted; this is not a delegated service for untrusted uploaders.

For that staging preparation, open a separately authorized interactive session first using
the same `ssh.exe -tt -i ... -o IdentitiesOnly=yes -o StrictHostKeyChecking=yes -o BatchMode=no`
options below. As the reviewed **non-root** staging user, after the custodian has approved
the protected ancestors, create only a new final directory, never existing parents:

```bash
set -eu
test "$(id -u)" -gt 0
umask 077
read -r -p 'Approved new absolute ciphertext directory: ' PHASE19_STAGE_DIR
[[ "$PHASE19_STAGE_DIR" =~ ^/[A-Za-z0-9_./-]+$ ]] || exit 1
[[ "/$PHASE19_STAGE_DIR/" != */../* ]] || exit 1
mkdir -m 700 -- "$PHASE19_STAGE_DIR"
test -O "$PHASE19_STAGE_DIR"
namei -l -- "$PHASE19_STAGE_DIR"
stat -c '%F %u:%g %a %h' -- "$PHASE19_STAGE_DIR"
```

`mkdir` must fail if the final entry already exists; do not replace it or use `-p`. Confirm
0700/current-user ownership and no unsafe/symlink ancestors privately, then exit this session
and use its exact approved new filename as `$RemoteCipher`. No actual directory is selected here.

```powershell
& "$env:WINDIR\System32\OpenSSH\scp.exe" -i $Identity -o IdentitiesOnly=yes -o StrictHostKeyChecking=yes -o BatchMode=no $Ciphertext "${SshTarget}:$RemoteCipher"
if ($LASTEXITCODE -ne 0) { throw 'Transfer uncertain; reconcile staging before retry' }
& "$env:WINDIR\System32\OpenSSH\ssh.exe" -tt -i $Identity -o IdentitiesOnly=yes -o StrictHostKeyChecking=yes -o BatchMode=no $SshTarget
if ($LASTEXITCODE -ne 0) { throw 'Session ended; reconcile installation before retry' }
```

SCP may overwrite a staging file: a new filename/absence check and trusted operator ownership
are mandatory; SCP success alone proves neither approved content nor root installation.
Native Windows PowerShell syntax parsing passed for both blocks; no parsed command or real
Windows transfer was executed here.

### Inside the authorized interactive guest session

Privately assign `PHASE19_STAGED_CIPHERTEXT` to the approved absolute ciphertext filename and
`PHASE19_STAGING_UID` to its actual numeric non-root owner. The receiver permits no destination,
approval-file or alternate filesystem-root argument. Do not use `/tmp` staging: world-writable
ancestors are rejected. Verify metadata/digest against the independent protected record before
invoking the fixed receiver; never decrypt to the terminal:

SCP may preserve a Windows-derived mode that is not 0600. After verifying its protected
staging directory and exact new ciphertext filename, the **non-root file owner** may normalize
only that regular single-link ciphertext inode, without following the final symlink:

```bash
/usr/bin/python3 -I - "$PHASE19_STAGED_CIPHERTEXT" <<'PY'
import os, stat, sys
if os.geteuid() == 0:
    raise SystemExit('STOP: use the approved non-root staging owner')
fd = os.open(sys.argv[1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
try:
    info = os.fstat(fd)
    if not (stat.S_ISREG(info.st_mode) and info.st_nlink == 1
            and info.st_uid == os.geteuid() and 0 < info.st_size <= 65536):
        raise SystemExit('STOP: unsafe ciphertext metadata')
    os.fchmod(fd, 0o600)
    os.fsync(fd)
finally:
    os.close(fd)
PY
```

This does not approve contents or fix unsafe ancestors; the privileged receiver repeats the
full descriptor walk, exact owner/mode/size/hash checks. Stop on any mismatch. Then:

```bash
sudo -l
stat -c '%F %u:%g %a %h %s' -- "$PHASE19_STAGED_CIPHERTEXT"
sha256sum -- "$PHASE19_STAGED_CIPHERTEXT"
sudo /usr/bin/python3 -I /opt/polymind/maintenance/credential_receiver.py install streamlit "$PHASE19_STAGED_CIPHERTEXT" "$PHASE19_STAGING_UID"
sudo /usr/bin/python3 -I /opt/polymind/maintenance/credential_receiver.py verify streamlit
```

The separate GPG passphrase prompt requires a controlling TTY, fails on echo fallback and
never takes a secret argument/environment value. Native SSH and sudo authentication remain
interactive and distinct. Error output is sanitized. Wrong digest/size is rejected before
prompt/decryption. Root-controlled approved exact plaintext digest is verified after bounded
decryption. Existing destinations are never overwritten; even an otherwise successful
duplicate attempt is refused. Expect one sanitized PASS only after completed validation.

For the separately approved encrypted pair or provider artifact, use the corresponding fixed
type; no command below grants provider approval:

```bash
sudo /usr/bin/python3 -I /opt/polymind/maintenance/credential_receiver.py install tls-pair "$PHASE19_STAGED_CIPHERTEXT" "$PHASE19_STAGING_UID"
sudo /usr/bin/python3 -I /opt/polymind/maintenance/credential_receiver.py verify tls-pair
# Only after provider/custody/format approval:
sudo /usr/bin/python3 -I /opt/polymind/maintenance/credential_receiver.py install provider "$PHASE19_STAGED_CIPHERTEXT" "$PHASE19_STAGING_UID"
sudo /usr/bin/python3 -I /opt/polymind/maintenance/credential_receiver.py verify provider
```

Before each command select that artifact's approved ciphertext and owner, not the previous
artifact's filename. The type-specific descriptor prevents cross-artifact substitution.

Final fixed files are UID:GID 10001:10001 `0600`, regular, one link. Inspect metadata and
application access without reading content. Substitute only the supported fixed filename:

```bash
sudo stat -c '%F %u:%g %a %h' /etc/polymind/secrets/streamlit.toml
sudo -u '#10001' test -r /etc/polymind/secrets/streamlit.toml
```

The custodian must also test an existing authorized unrelated unprivileged identity cannot
read the files, without printing contents. Account presence/sudo -u policy is a guest check;
do not create identities or broaden sudo to make it pass. Root verify checks UID/GID/mode/
link count/content, but does not impersonate UID 10001 or prove Docker bind traversal.

### TLS pair and uncertain installation

Publication of each completed file uses fsync and an atomic no-replace hard link. The **pair
is not one atomic transaction**. A root-custodied `.transfer-tls-pair.pending` marker precedes
publication; key is published before certificate. A partial pair leaves the marker and complete
key/possibly staged complete certificate. Do not remove files or retry automatically.

The existing gateway's TLS load fails for absent/mismatched files. No runtime modification
makes it consult the marker: **keep services stopped/automatic startup disabled and require
successful receiver `verify tls-pair` before any separately authorized startup**. Verify refuses
the pending marker. If both complete files were linked but closure failed, the pair may be
valid while still uncertain; this requires trusted reconciliation, not an assumed rollback.

Other artifacts use `.transfer-<type>.pending` and `.transfer-<filename>.new`. Any write/link/
fsync/termination failure may leave these root-parent-custodied records, a final file or a
complete final file with two links. Verify refuses unsafe link count/pending state. Preserve
exact metadata/inodes and approved descriptor evidence; a custodian must inspect completeness,
content bindings, durability and services-stopped status before separately deciding recovery.
There is deliberately no receiver force/delete/resume/overwrite operation.

## E. Future closure and remaining authority boundaries

After successful install and verify plus intended/unauthorized-user access checks, the operator
may remove only the exact confirmed redundant ciphertext staging file and empty staging
directory under its existing approved custody procedure. Preserve original encrypted recovery
backups and independent passphrase custody. Do not use recursive deletion of guessed paths.
The receiver leaves ciphertext unchanged; cleanup is an operator decision after reconciliation.

GPG runs in a new root-only `/run/polymind-transfer-*` home, bounded by time/CPU/address-space/
output size. Stderr is discarded, input is an anonymous pipe, plaintext output is bounded in
memory. The receiver kills its isolated GPG runtime and waits for agent socket removal before
removing that home. Cleanup failure prevents publication and retains the home for custodian
reconciliation. SIGTERM is handled through cleanup; SIGKILL, hardware failure and power loss
cannot guarantee it. Never kill unrelated GPG agents or delete unrelated runtime directories.

Ordinary unlinking/memfd closure cannot guarantee secure storage or memory erasure. A
compromised trusted root/workstation can defeat these controls. No OS/network sandbox is
provided by this utility. Application-owned final files remain modifiable by that trusted UID.

Execution verification material remains **conditional design only**: separately establish
independent public RSA trust/key ID/operator binding, read-only mounts, current revocations,
exact signed permission schemas/scopes/resource/configuration/call/time bounds and protected
replay custody. No signing key may be transferred. No trust replacement, revocation rollback
or permission overwrite is supported; this receiver rejects that artifact type entirely.
Prepare an authorized complete-set/versioned provisioning decision later instead of inventing
records or extending this receiver into a generic root installer. The existing
[execution contract](../../security/execution.py) remains unchanged.

No service startup, enrollment, authority initialization, model request or execution approval
follows installation. Record actual accepted receiver/descriptor identity, artifact metadata,
access checks, cleanup and unresolved uncertainty privately. Gate A and all subsequent
deployment/financial/privacy/recovery authorizations remain separate.

## F. Explicit local A9 reproduction with synthetic inputs only

The dedicated [test Dockerfile](../../maintenance/phase19/Dockerfile.maintenance-test),
[host launcher](../../maintenance/phase19/run_privilege_verification.py) and
[container checks](../../maintenance/phase19/privilege_verification.py) are excluded from
production images. No Docker build is added to ordinary pytest or CI. The image contains
Ubuntu maintenance packages only; all synthetic credentials are generated in container tmpfs.
It is retained locally as `polymind:phase19-maintenance-test`, with reviewed immutable ID:

```text
sha256:26853b3442518a1e90a41d6382c58737ebb1cbef2bbcc2e9eb96ccb6e1f531fd
```

To repeat the checks against that existing image, select a new non-secret evidence output:

```bash
python3 maintenance/phase19/run_privilege_verification.py \
  --image sha256:26853b3442518a1e90a41d6382c58737ebb1cbef2bbcc2e9eb96ccb6e1f531fd \
  --output /tmp/phase19-a9-results-new.json
```

The launcher checks both production tag identities, refuses mutable image selectors or an
existing output file, inspects the security policy before starting, and removes only its own
container. It transfers exactly two reviewed source files through stdin, with no host mounts,
then installs the receiver root:root 0600 in its protected container maintenance path. Every
security container has network none, a read-only root, no-new-privileges, 512 MiB RAM/no swap,
one CPU, 64 PIDs, a 600-second host deadline and 104 MiB of bounded writable tmpfs.
Drop all capabilities; add only CHOWN, DAC_OVERRIDE, FOWNER, SETGID and SETUID. Real capability
removal probes establish their necessity. Non-root processes have no supplementary groups or
effective/permitted/inheritable/ambient capabilities. Synthetic failures yield sanitized case
names/types and permission errno values, never plaintext/passphrases/private keys.

The report records the Dockerfile-only build-context procedure, official signed package
sources, complete package manifest, build corrections and final image provenance. A future
rebuild must first reconcile any existing tag, use a narrow context and normal cache, then
record/review its new immutable image ID. The digest-pinned base recipe does not guarantee
identical rebuilds from mutable Ubuntu package repositories. No push or production rebuild
is part of this workflow. Application-owned 0600 files remain writable by their owner; the
production read-only Docker mounts are a separate protection. TLS publication remains atomic
per file, not as a pair; services-stopped and explicit verification prerequisites still apply.


## 21 December 2026 — B03 final runtime custody

The receiver's 0710 root/application-group contract remains unchanged. In a separately
authorized fresh B03 installation, complete all receiver work before finalizing the parent
mode to 0700 and before any containment preparation/sealing/enforcement. See the
[consolidated integration sequence](phase_19_b03_deployment_integration.md#directory-custody-is-a-sequence-not-simultaneous-validation).
Do not rerun receiver verification or toggle directory modes in an active sealed session.
The application uses reviewed file/directory binds opened by Docker root; preserve each
source inode's application ownership and private mode. This supplement performs no real
credential installation or directory change and grants no future maintenance bypass.
