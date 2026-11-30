# Phase 19B runtime enrollment and owner-scope preparation

30 November 2026. **All three preparation activity stages are COMPLETE.**
The [operational consolidation report](../codex/reports/phase_19b_runtime_enrollment_owner_bound_configuration_operational_evidence_consolidation.md)
records historical Stage 1 verification and supplied operator evidence for Stage 2 actual
mapping/owner scope PASS, original candidate preservation and protected fragment verification.
Stage 3 consolidates those outcomes without accessing private artifacts. The operator used
the committed procedure at `ce0c8aa8bda0addbf30025181f3bf9982f412596`. The approved mapping
session is closed; no continuing authorization or repeat execution is granted. The exact
reviewed embedded program and invocation below are preserved as the historical procedure;
any future use requires new bounded authorization and fresh provenance/age/change review.
See also the [Stage 1 engineering report](../codex/reports/phase_19b_runtime_enrollment_owner_bound_configuration_preparation.md)
and [Stage 1 task record](../codex/prompts/phase_19b_runtime_enrollment_owner_bound_configuration_preparation.md).
Phase 19A COMPLETE; 19B ACTIVE; 19C NOT_STARTED; operational Gate A BLOCKED.

```text
RUNTIME_ENROLLMENT_PREPARATION: COMPLETE
ACTUAL_ENROLLMENT_MAPPING: PASS
ACTUAL_OWNER_SCOPE_PREPARED: YES
PROTECTED_FRAGMENT_VERIFICATION: PASS
PRODUCTION_ENROLLMENT_PERFORMED: NO
SOURCE_APPROVAL_CREATED: NO
PRODUCTION_MANIFEST_CREATED: NO
PRODUCTION_RUNTIME_INITIALIZED: NO
EXECUTION_AUTHORIZED: NO
GATE_A_OPERATIONAL_CLOSURE: BLOCKED
```

The actual mapping, owner-scope and output status lines summarize operator-supplied terminal evidence,
not independent private-file verification by Codex. The unsigned candidate is historical only;
protected-reference custody remains operator-attested after prior-session checksum recovery.
The 48-hour historical-age policy and 30-minute procedural session boundary applied only to
that approved session; neither is a universal token TTL or continuing authorization.

## A. Prerequisites and provenance decision

Use the reviewed `master` checkpoint `ba1ca57db8db56cca29ffcbaadbabd955d6348b0`,
plus the operator-reviewed documentation change containing this procedure. Record the
accepted revision and script identity privately. Inspect `git status --short`,
`git rev-parse HEAD` and `git diff --cached --name-only`; stop on unreviewed changes.
The [baseline CI run](https://github.com/Susanta2025-lab/estudio-polymind-llm-orchestration/actions/runs/46379073291)
and build job `141713530715` succeeded. This verifies the baseline, not a future deployment.

The [completed bootstrap evidence](../codex/reports/phase_19b_local_identity_bootstrap_operational_evidence_consolidation.md)
records acquisition on 29 November, after fresh cryptographic verification at export.
Do not repeat bootstrap, credential transfer engineering or A9. The original token has
expired and must not be obtained or loaded for this procedure. The candidate is unsigned.

Before running any mapping code, the authorized operator must privately record:

1. The reviewed authorized acquisition session, workstation, revision, successful API-token
   verification/export and clean session closure correspond to this candidate.
2. The independently retained private digest reference belongs to that acquisition. It was
   not regenerated from today's candidate or accepted merely because it arrived beside it.
3. Candidate custody has remained protected and the file is unchanged. There are no unresolved
   export markers, duplicate exports, unexplained copies, ownership changes or incidents.
4. There is no known relevant identity, role, account, tenant, issuer, audience or trust change.
   An offline check cannot establish current directory state; uncertainty means stop.
5. Historical acquisition is sufficiently recent and reliable for **preparation**. Explicitly
   approve an acquisition UTC window and maximum evidence age in seconds for this session.
   No universal TTL or automatic acceptance follows from the candidate schema. Do not enlarge
   the age limit merely to pass. Review age and intervening events again at eventual enrollment.
6. Authorization covers protected historical review and fragment preparation only, with a named
   operator, local window, output custody and retention decision. It grants no enrollment,
   source approval, authentication, runtime initialization or model execution.

If any decision is absent or uncertain, stop. Insufficient provenance/freshness requires a
**separately authorized authentication session**, never automatic login or candidate regeneration.
The script's confirmation records the operator decision; it cannot prove that decision true.

Distinguish six assurances: historical verified-token authenticity; current file integrity;
trusted acquisition provenance; current token validity; operator approval to prepare; and
future runtime authentication. Digest equality supplies only the second assurance, conditional
on the trusted private reference. It is neither cryptographic proof of identity nor independent
enrollment approval. Expired acquisition evidence may be accepted under the reviewed policy;
it never becomes a current authenticated Principal.

Use the existing private Linux Python 3.10 environment with installed project dependencies.
No installation is needed. Run as the non-root operator on trusted local Linux storage,
outside Git, Windows mounts, shared temporary directories and production state. No shell
tracing, terminal recording, cloud sync of plaintext, logging of inputs or clipboard transcript.
Trust the reviewed interpreter, checkout, operator UID/root and workstation. These utilities
are not an OS filesystem sandbox, secure-erasure mechanism or protection against that UID/root.

## B. Source-defined contracts

The [exporter](../../deployment/phase19/identity_bootstrap/core.py) emits exactly eleven fields:

| Field | Required type/value |
|---|---|
| `schema_version` | string `phase19b-enrollment-candidate/1` |
| `purpose` | string `phase19b_identity_bootstrap` |
| `issuer` | exact approved bootstrap `settings().issuer` |
| `tenant_id` | exact approved `TENANT`, canonical lowercase UUID string |
| `subject` | exact API access-token `sub`, nonempty string, at most 2048 characters |
| `canonical_tenant_id` | canonical UUID string equal to recomputation |
| `canonical_owner_id` | canonical UUID string equal to recomputation |
| `api_audience` | exact approved `API_CLIENT`, bare API client UUID |
| `verified_at_utc` | UTC `Z` timestamp string, inside reviewed acquisition window, not future |
| `token_expires_at_utc` | UTC `Z` timestamp string, strictly after verification |
| `execution_authorized` | JSON boolean `false`, never numeric zero/string |

Constants are read from the reviewed bootstrap source, not from candidate-controlled settings.
The validator below rejects duplicate/extra/missing fields, wrong types and non-finite JSON
constants. Its UTC grammar matches the exporter's seconds/optional-microseconds `Z` form.
It accepts historical expiry only after the separate provenance/age decision. It does not
validate a token, claims, current roles or a signature. The Principal's production string
constraint is 1–2048 characters; no trimming, lowercasing, Unicode normalization or substitution
is applied. A whitespace-bearing subject is not silently changed; unexpected provenance stops
the operator review. Email, display name, directory `oid`, browser ID-token `sub`, invented
subject and application IDs cannot substitute for the previously verified API `sub`.

[RuntimeManifest/build](../../deployment/phase19/runtime.py) consumes enrollment in this order:
`[issuer, tenant UUID, API access-token subject]`. Audience is a distinct verifier setting;
it is not a fourth enrollment element and does not participate in canonical UUID derivation.
The browser application is separate again; bootstrap checks signed `azp` only after API-token
verification. Runtime issuer/tenant must match its independently reviewed OIDC settings, whose
API audience must also match the approved bootstrap API. This procedure changes none of them.

Reuse [documents.models.stable_id](../../documents/models.py) and `Scope`:

```python
tenant = stable_id("polymind-identity/1/tenant", issuer, tenant_identity)
owner = stable_id("polymind-identity/1/owner", issuer, tenant_identity, subject)
scope = Scope(tenant=tenant, owner=owner)
```

`stable_id` is UUIDv5 with `NAMESPACE_URL`, over `json.dumps(parts, ensure_ascii=True,
separators=(",", ":"))` in input order. Do not reimplement it or concatenate strings.
`Principal` uses these same domains after OIDC verification. The script creates only `Scope`;
it never constructs a Principal, calls `_verified_principal`, registers with SecurityAuthority
or imports runtime startup. Future API middleware verifies a current access token before
authority registration; workflow and Chat then separately require exact enrollment and owner
authorization, including enabled-principal/epoch checks.

## C. Reviewed private mapping script — future operator execution only

Save the following single program as `prepare_enrollment.py` in a separately reviewed,
operator-owned 0700 directory outside the checkout and `/mnt`; make the script 0600,
regular/single-link with no symlinks. Preserve the candidate directory unchanged: this
procedure expects its sole entry to be the original `enrollment-candidate.json`.
Do not delete an unexplained entry to satisfy this requirement. The original `.pending`
export marker must be absent, including dangling symlinks.

Prepare a **new empty** operator-owned 0700 output directory under already protected Linux
ancestors, separate from the candidate, script and production directories. Do not use `mkdir -p`
or an existing output requiring reconciliation. Every ancestor must be root/operator-owned,
without group/other write or symlinks. `directory`, `read_private` and `regular` below are the
existing descriptor-relative [bootstrap utilities](../../deployment/phase19/identity_bootstrap/files.py),
including actual filesystem checks. They reject repository and `/mnt` paths; world-writable
`/tmp` is rejected by ancestor policy. No weaker file-reader implementation is introduced.

```python
# Operator-only historical mapping; no authentication or production startup.
import getpass
import hashlib
import hmac
import json
import os
import re
import sys
import warnings
from datetime import datetime, timedelta, timezone
from pathlib import Path

from deployment.phase19.identity_bootstrap.core import settings
from deployment.phase19.identity_bootstrap.files import NAME, directory, read_private, regular
from documents.models import Scope, stable_id

OUTPUT = "enrollment-owner-fragment.json"
PENDING = ".enrollment-owner-fragment.pending"
FIELDS = {
    "schema_version", "purpose", "issuer", "tenant_id", "subject",
    "canonical_tenant_id", "canonical_owner_id", "api_audience",
    "verified_at_utc", "token_expires_at_utc", "execution_authorized",
}


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError()
        result[key] = value
    return result


def invalid_constant(value):
    raise ValueError()


def utc(value):
    if type(value) is not str or not re.fullmatch(
        r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?Z", value
    ):
        raise ValueError()
    return datetime.fromisoformat(value[:-1] + "+00:00")


def validate(raw, start, end, maximum_age, now):
    record = json.loads(raw.decode("utf-8"), object_pairs_hook=unique,
                        parse_constant=invalid_constant)
    if type(record) is not dict or set(record) != FIELDS:
        raise ValueError()
    if any(type(record[k]) is not str for k in FIELDS - {"execution_authorized"}):
        raise ValueError()
    approved = settings()  # Fixed reviewed anchors; no verifier/network call.
    if (record["schema_version"] != "phase19b-enrollment-candidate/1"
            or record["purpose"] != "phase19b_identity_bootstrap"
            or record["execution_authorized"] is not False
            or record["issuer"] != approved.issuer
            or record["tenant_id"] != approved.tenant_id
            or record["api_audience"] != approved.audience
            or not 1 <= len(record["subject"]) <= 2048):
        raise ValueError()
    verified, expires = utc(record["verified_at_utc"]), utc(record["token_expires_at_utc"])
    if (type(maximum_age) is not int or maximum_age <= 0
            or not start <= verified <= end <= now
            or expires <= verified or now - verified > timedelta(seconds=maximum_age)):
        raise ValueError()
    issuer, tenant, subject = record["issuer"], record["tenant_id"], record["subject"]
    scope = Scope(
        tenant=stable_id("polymind-identity/1/tenant", issuer, tenant),
        owner=stable_id("polymind-identity/1/owner", issuer, tenant, subject),
    )
    if (record["canonical_tenant_id"] != str(scope.tenant)
            or record["canonical_owner_id"] != str(scope.owner)):
        raise ValueError()
    return {
        "schema_version": "phase19b-enrollment-owner-fragment/1",
        "purpose": "preparation_only_not_runtime_manifest",
        "enrollment": [issuer, tenant, subject],
        "canonical_tenant_id": str(scope.tenant),
        "canonical_owner_id": str(scope.owner),
        "owner_scope": scope.model_dump(mode="json"),
        "production_enrollment_performed": False,
        "execution_authorized": False,
    }


def candidate_bytes(path):
    if path.name != NAME:
        raise ValueError()
    with directory(path.parent) as parent:
        if set(os.listdir(parent)) != {NAME}:
            raise ValueError()
        return read_private(path)


def publish(destination, data):
    # Retain any incomplete/uncertain publication; never overwrite or auto-retry.
    with directory(destination) as parent:
        if os.listdir(parent):
            raise ValueError()
        fd = os.open(PENDING, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                     0o600, dir_fd=parent)
        try:
            regular(fd)
            os.fsync(parent)
            with os.fdopen(fd, "wb", closefd=False) as stream:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
            regular(fd)
            os.link(PENDING, OUTPUT, src_dir_fd=parent, dst_dir_fd=parent,
                    follow_symlinks=False)
            os.fsync(parent)
            os.unlink(PENDING, dir_fd=parent)
            os.fsync(parent)
        finally:
            os.close(fd)
        if set(os.listdir(parent)) != {OUTPUT}:
            raise ValueError()
        if read_private(destination / OUTPUT) != data:
            raise ValueError()


def hidden(prompt):
    with warnings.catch_warnings():
        warnings.simplefilter("error", getpass.GetPassWarning)
        return getpass.getpass(prompt)


def main():
    os.umask(0o077)
    if os.geteuid() == 0 or not sys.stdin.isatty():
        raise ValueError()
    if hidden("Authorized provenance/custody/no-known-change review accepted? Type ACCEPT: ") != "ACCEPT":
        raise ValueError()
    candidate_path = Path(hidden("Approved absolute candidate filename: "))
    reference = hidden("Prior independently protected SHA-256 (64 lowercase hex): ")
    if not re.fullmatch(r"[0-9a-f]{64}", reference):
        raise ValueError()
    start = utc(hidden("Reviewed acquisition window start (UTC Z): "))
    end = utc(hidden("Reviewed acquisition window end (UTC Z): "))
    maximum_age = int(hidden("Approved maximum historical evidence age (seconds): "))
    destination = Path(hidden("Approved new empty protected output directory: "))
    if destination == candidate_path.parent:
        raise ValueError()
    raw = candidate_bytes(candidate_path)
    if not hmac.compare_digest(hashlib.sha256(raw).hexdigest(), reference):
        raise ValueError()
    fragment = validate(raw, start, end, maximum_age, datetime.now(timezone.utc))
    data = (json.dumps(fragment, sort_keys=True, ensure_ascii=True, allow_nan=False) + "\n").encode()
    if candidate_bytes(candidate_path) != raw:
        raise ValueError()
    publish(destination, data)
    if candidate_bytes(candidate_path) != raw:
        raise ValueError()
    for status in (
        "CANDIDATE_CUSTODY_VERIFICATION", "CANDIDATE_INTEGRITY_VERIFICATION",
        "CANDIDATE_SCHEMA_VALIDATION", "CANONICAL_TENANT_DERIVATION",
        "CANONICAL_OWNER_DERIVATION", "RUNTIME_ENROLLMENT_MAPPING",
        "OWNER_SCOPE_PREPARATION", "PROTECTED_OUTPUT_VERIFICATION",
    ):
        print(status + ": PASS")
    print("CANDIDATE_PROVENANCE_REVIEW: OPERATOR_ACCEPTED_WITH_HISTORICAL_LIMITS")
    print("CANDIDATE_FRESHNESS_REVIEW: OPERATOR_POLICY_ACCEPTED_HISTORICAL_ONLY")
    print("PRODUCTION_ENROLLMENT_PERFORMED: NO")
    print("SOURCE_APPROVAL_CREATED: NO")
    print("EXECUTION_AUTHORIZED: NO")


if __name__ == "__main__":
    try:
        main()
    except BaseException:
        raise SystemExit("PREPARATION: STOP; reconcile privately; no automatic retry.") from None
```

Run only after the preceding approval. From the reviewed checkout, in the approved existing
environment, use a fresh private Bash shell and enter the script location privately:

```bash
set -eu
umask 077
read -r -s -p 'Reviewed absolute private script filename: ' PHASE19_MAPPING_SCRIPT
printf '\n'
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH="$PWD" python "$PHASE19_MAPPING_SCRIPT"
unset PHASE19_MAPPING_SCRIPT
```

No operational dotenv is read: these imports never import `config.settings`. No verifier is
invoked and no network connection is required. Do not import runtime startup to check the
operational fragment. Hidden prompts refuse echo fallback and keep candidate/output paths
and the private digest out of argv.
Keep even sanitized terminal output out of an untrusted recording session.

The output is **sensitive plaintext**, protected exactly like the candidate. It contains
`enrollment-owner-fragment.json`, explicitly preparation-only, outside the repository, never
`manifest.json`. It has no sources, approvals, managed/analysis/planning/provider/financial
configuration and is not a valid RuntimeManifest. Nothing in application startup discovers
or consumes this filename/schema. Do not copy or mount it into production or run `initialize`.
The original candidate is opened read-only and compared before and after publication.

Publication writes a single-link 0600 pending inode, flushes/fsyncs it, publishes by atomic
no-overwrite link, removes that link's pending name, fsyncs the directory, then verifies
protected final metadata and exact bytes. Any failure/interruption means STOP, even when
the final file appears complete. Pending files, two-link finals, post-publication fsync
errors and output after a failed final candidate check require private reconciliation;
they are not success. There is no automatic deletion, overwrite, recovery, regeneration or
retry. SIGKILL/power failure cannot guarantee completion or secure erasure. An existing output
directory with any entry is refused. Preserve unexplained state and original evidence.

## D. Owner-bound source approval and execution-disabled startup

The fragment supplies only the future `SourceApproval.owner` value (`Scope`). Before an
actual source record is created, separately establish all of the following using the
[existing model](../../documents/pilot/models.py) and [intake](../../documents/pilot/intake.py):

| Field / enforcement | Requirement |
|---|---|
| `version` | `pilot-source/1` (default) |
| `owner` | canonical `Scope`; must equal runtime/publication and authenticated owner scope |
| `document_id` | reviewed document UUID; not an identity UUID or source token |
| `source_id`, `approval_id` | `Token`: 1–128 characters matching `[a-zA-Z0-9_./:-]+`; approval IDs unique in runtime |
| `sha256` | lowercase 64-hex digest of exact independently approved immutable source bytes |
| `filename`, `mime` | `[A-Za-z0-9_.-]{1,128}\.(pdf\|txt)`, no `..` or leading dot; matching PDF/text MIME |
| `classification` | only `synthetic` or `licensed_public`; truthful classification and eligibility review |
| `rights_reference`, `rights_approved` | valid Token reference and literal true; genuine rights approval |
| `native_text_reviewed` | literal true plus actual eligible native-text review/intake, no images/graphics/unresolved OCR |
| `provider_processing_approved` | literal true based on separate transmission approval, even for synthetic content |
| `retention`, `erasure_required` | `approved_retained_nonpersonal`, literal false; no personal-data/erasure promise |
| `approved_by` | approver UUID; provenance/authority must be independently established |
| `approved_at`, `expires_at` | timezone-aware times with expiry strictly later; current window checked on session creation/use |
| `retained_digest_sha256` | optional lowercase 64-hex digest pin for an already accepted unchanged digest, not source hash or permission |

The model alone does not establish owner/approver authority, classification truth, current
approval, source bytes or rights. Runtime checks all source scopes and source bytes/hash/size
(at most 1,000,000 bytes) before authority construction. Pilot construction rechecks source
scope against publication. `SupervisedPilot.create_session` requires source and session
`approved_by == principal.scope.owner`, matching source ownership and current source/session
windows; session duration is bounded by policy. **Do not assign the enrolled owner as approver
automatically.** Establish an actual authorized approval compatible with this existing
single-operator workflow. If the genuine approver differs, stop for separate workflow review;
do not relabel their approval or weaken enforcement.

Synthetic session mode requires a synthetic-classified source. External mode does not enforce
`licensed_public` exclusively: either supported classification can be considered, with its
genuine source rights and all external session consent/exposure/privacy/quality references.
Production assembly uses `synthetic=False`, and production Settings forbids the synthetic
application profile. A synthetic fixture passing models is not an acceptable operational
source or an external consent decision. This task creates no actual SourceApproval.

Intake checks exact owner/hash before parsing/storage and bounds native eligibility to at
most four pages and 4000 characters under current PilotPolicy. `associate_retained` requires
an accepted same-owner job and matching digest/document/source/profile/receipt limits, without
new inference. Retention/withdrawal records do not promise physical erasure. Independent
semantic reviews still gate external digest and answer presentation.

Canonical ownership establishes none of copyright/document rights, transmission permission,
privacy acceptance, consent, quality, retention/session approval, finance or model execution.

For a **future separately approved** no-inference startup the existing manifest settings are:

```json
{"execution_permissions": false, "approvals": [], "chat": null}
```

This is a field illustration, not a manifest. RuntimeManifest still requires enrollment,
nonempty legitimate sources, `managed`, `analysis` and `planning`. Defaults are version
`phase19-runtime/1`, approvals empty, execution false, authority root
`/run/secrets/execution-authority`, Chat null. `build` installs `deny_external_execution`
unless the independent bridge is explicitly enabled; workflow start/question remain unavailable.
Chat without that bridge is rejected. No trust/signing/permission/revocation artifact is
created here. The future Compose input inventory still includes the separately controlled
execution-authority mount; disabled execution does not waive deployment custody review.

Even disabled startup requires explicit reviewed production Settings/OIDC, real source bytes,
provider endpoint/role map and mounted credential, financial tariff/policy/shared quota,
managed prompt11/strict-schema/usage capabilities, offline retrieval artifacts, Redis/Chroma,
stable protected storage and deliberately initialized or reopened complete authorities.
Startup constructs resources and may initialize databases; **do not call it for mapping**.
An empty approvals collection supplies no session to select. These flags neither prepare
those prerequisites nor make the runtime ready. Preserve [Gates A–E](phase_19_vm.md#next-authorized-session--gates-ae)
and the [independent approval gates](../evaluation/phase_19_implementation_plan.md#independent-approval-gates).

## E. Sanitized evidence, stop conditions and handoff

Retain privately: operator authorization/window; accepted revision/script identity; acquisition
session/provenance/age decision and no-known-change review; prior private digest reference and
comparison result; custody/marker/schema/canonical results; original-preservation check; output
custody/completeness and any reconciliation. Do not publish candidate contents, paths, digest,
identity tuple, canonical UUIDs, tokens or secrets. The script's status-only lines are the
completion inventory, not an enrollment receipt. Record outcomes only after actual execution.

The later sanitized operational report should identify the approved task scope, attribution
of operator decisions versus local observations, status-only results, uncertainty/stop events,
unchanged candidate and protected fragment status, and the following invariant fields:

```text
PRODUCTION_ENROLLMENT_PERFORMED: NO
SOURCE_APPROVAL_CREATED: NO
PRODUCTION_MANIFEST_CREATED: NO
PRODUCTION_RUNTIME_INITIALIZED: NO
EXECUTION_AUTHORIZED: NO
GATE_A_OPERATIONAL_CLOSURE: BLOCKED
```

Stop on missing approval, insufficient provenance/freshness, changed digest, wrong anchors,
invalid subject/schema/timestamps/UUIDs, uncertain custody, symlinks/extra links/modes/ancestors,
unresolved export markers, existing output, incomplete publication, or a need for fresh
authentication. Never automatically overwrite, remove evidence, reauthenticate or initialize
runtime state. Reconciliation and a new authentication session each need their own authorization.

Engineering Stage 1, protected operator mapping Stage 2 and evidence consolidation Stage 3
are complete within this preparation activity. The original candidate remains retained and
the fragment is sensitive plaintext outside Git; no production enrollment or source approval
follows. The [consolidation report](../codex/reports/phase_19b_runtime_enrollment_owner_bound_configuration_operational_evidence_consolidation.md)
records reconciliation, custody and historical-freshness limits. Next recommended, requiring
separate authorization, is **owner-bound source selection and SourceApproval preparation**
under section D and Gate A. Establish real source rights/eligibility/approver decisions first;
do not automatically populate an approval from owner identity. Complete manifest, transfer
operational acceptance, provider/financial/quota approvals, independent execution authority and
deployed Azure acceptance remain separate later work. Do not repeat the closed mapping session.
