"""Run explicit A9 synthetic checks by immutable local maintenance image ID.

Usage: python3 maintenance/phase19/run_privilege_verification.py \
    --image sha256:<reviewed-image-id> --output /tmp/phase19-a9-results.json
No build, pull, host mounts, application startup or ordinary pytest integration.
"""

import argparse
import hashlib
import io
import json
import re
import subprocess
import tarfile
import time
import uuid
from pathlib import Path

RECEIVER_SHA256 = "e893cb6ac209aca7864d1c9ffab13c6c0f57617d75dee2d4bf21384df061ce97"
PRODUCTION_ID = (
    "sha256:9f386acf8bddcb5d01bb028151caae24b5df604f8a56c00b7b39c7e0f8298c02"
)
PRODUCTION_TAGS = ("polymind:phase19-reviewed", "polymind:phase19-candidate-7bf82dc")
CAPABILITIES = ("CHOWN", "DAC_OVERRIDE", "FOWNER", "SETGID", "SETUID")
TMPFS = {
    "/etc/polymind": "rw,nosuid,nodev,noexec,size=4m,mode=0710,uid=0,gid=10001",
    "/opt/polymind/maintenance": "rw,nosuid,nodev,noexec,size=4m,mode=0700,uid=0,gid=0",
    "/run": "rw,nosuid,nodev,noexec,size=64m,mode=0755,uid=0,gid=0",
    "/tmp": "rw,nosuid,nodev,noexec,size=32m,mode=1777,uid=0,gid=0",
}
# stdin contains only two explicitly reviewed source files. No tar extraction API,
# arbitrary paths, archive metadata permissions, links or host directory mounts.
BOOTSTRAP = r"""
import hashlib,io,json,os,subprocess,sys,tarfile
from pathlib import Path
try:
 os.umask(0o077)
 assert os.getuid()==os.getgid()==0 and sys.flags.isolated
 assert 'ID=ubuntu' in Path('/etc/os-release').read_text()
 assert 'VERSION_ID="24.04"' in Path('/etc/os-release').read_text()
 source=Path('/run/reviewed');source.mkdir(mode=0o755);source.chmod(0o755)
 data=sys.stdin.buffer.read(262145);assert len(data)<=262144
 with tarfile.open(fileobj=io.BytesIO(data),mode='r:') as archive:
  members=archive.getmembers()
  assert sorted(m.name for m in members)==['credential_receiver.py','privilege_verification.py']
  for member in members:
   assert member.isfile() and 0<member.size<=131072
   content=archive.extractfile(member).read()
   if member.name=='credential_receiver.py':
    assert hashlib.sha256(content).hexdigest()=='e893cb6ac209aca7864d1c9ffab13c6c0f57617d75dee2d4bf21384df061ce97'
   path=source/member.name;path.write_bytes(content);path.chmod(0o644)
 def version(args):
  return subprocess.check_output(args,stderr=subprocess.DEVNULL,timeout=10).decode().splitlines()[0]
 print(json.dumps({'provenance':{
  'os_release':Path('/etc/os-release').read_text(),
  'python':version(['/usr/bin/python3','--version']),
  'gpg':version(['/usr/bin/gpg','--version']),
  'gpgconf':version(['/usr/bin/gpgconf','--version']),
  'openssl':version(['/usr/bin/openssl','version']),
  'packages':Path('/usr/local/share/polymind-maintenance-test/packages.txt').read_text(),
  'sources':Path('/usr/local/share/polymind-maintenance-test/ubuntu.sources').read_text(),
 }}),flush=True)
 os.execv('/usr/bin/python3',['/usr/bin/python3','-I',str(source/'privilege_verification.py')])
except Exception as exc:
 print(json.dumps({'bootstrap_error':type(exc).__name__}),flush=True)
 sys.exit(2)
"""


def docker(*args):
    result = subprocess.run(
        ["docker", *args], capture_output=True, timeout=30, check=False
    )
    if result.returncode:
        raise RuntimeError("local Docker command failed: " + args[0])
    return result.stdout.decode()


def production():
    identities = {
        tag: json.loads(docker("image", "inspect", tag))[0]["Id"]
        for tag in PRODUCTION_TAGS
    }
    assert set(identities.values()) == {PRODUCTION_ID}
    return identities


def archive_sources():
    archive_bytes = io.BytesIO()
    root = Path(__file__).resolve().parent
    source_hashes = {}
    with tarfile.open(fileobj=archive_bytes, mode="w") as archive:
        for name in ("credential_receiver.py", "privilege_verification.py"):
            data = (root / name).read_bytes()
            source_hashes[name] = hashlib.sha256(data).hexdigest()
            member = tarfile.TarInfo(name)
            member.size, member.mode = len(data), 0o644
            archive.addfile(member, io.BytesIO(data))
    assert source_hashes["credential_receiver.py"] == RECEIVER_SHA256
    return archive_bytes.getvalue(), source_hashes


def verify_policy(value):
    host = value["HostConfig"]
    assert host["NetworkMode"] == "none" and not host["Privileged"]
    assert host["ReadonlyRootfs"] and host["CapDrop"] == ["ALL"]
    assert {c.removeprefix("CAP_") for c in host["CapAdd"]} == set(CAPABILITIES)
    assert "no-new-privileges:true" in host["SecurityOpt"]
    assert host["Memory"] == host["MemorySwap"] == 512 * 1024 * 1024
    assert host["NanoCpus"] == 1000000000 and host["PidsLimit"] == 64
    assert host["Tmpfs"] == TMPFS
    assert not host["Binds"] and not host["Devices"]
    assert not host["PidMode"] and host["IpcMode"] == "private"
    assert not value["Mounts"]
    assert value["Config"]["User"] == "0:0"
    return {
        key: host[key]
        for key in (
            "NetworkMode",
            "Privileged",
            "ReadonlyRootfs",
            "CapDrop",
            "CapAdd",
            "SecurityOpt",
            "Memory",
            "MemorySwap",
            "NanoCpus",
            "PidsLimit",
            "Tmpfs",
            "Binds",
            "Devices",
            "PidMode",
            "IpcMode",
        )
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--image", required=True, help="Exact reviewed local sha256 image ID"
    )
    parser.add_argument(
        "--output", required=True, type=Path, help="New sanitized evidence JSON"
    )
    args = parser.parse_args()
    assert re.fullmatch(r"sha256:[0-9a-f]{64}", args.image)
    assert not args.output.exists(), (
        "preserve previous evidence; choose a new output file"
    )
    image = json.loads(docker("image", "inspect", args.image))[0]
    assert image["Id"] == args.image and image["Architecture"] == "amd64"
    assert image["Os"] == "linux" and not image["Config"].get("Volumes")
    before = production()
    payload, hashes = archive_sources()
    name = "polymind-phase19-a9-" + uuid.uuid4().hex[:12]
    command = [
        "create",
        "--pull",
        "never",
        "--name",
        name,
        "--label",
        "polymind.test=phase19-a9",
        "--interactive",
        "--network",
        "none",
        "--read-only",
        "--user",
        "0:0",
        "--cap-drop",
        "ALL",
        "--security-opt",
        "no-new-privileges:true",
        "--memory",
        "512m",
        "--memory-swap",
        "512m",
        "--cpus",
        "1",
        "--pids-limit",
        "64",
        "--ipc",
        "private",
        "--log-driver",
        "none",
    ]
    for capability in CAPABILITIES:
        command += ["--cap-add", capability]
    for path, options in TMPFS.items():
        command += ["--tmpfs", path + ":" + options]
    command += [args.image, "/usr/bin/python3", "-I", "-c", BOOTSTRAP]
    container = docker(*command).strip()
    start = time.monotonic()
    evidence = {
        "image_id": args.image,
        "image_size_bytes": image["Size"],
        "architecture": image["Architecture"],
        "source_sha256": hashes,
        "production_before": before,
        "execution_timeout_seconds": 600,
    }
    try:
        inspected = json.loads(docker("inspect", container))[0]
        assert inspected["Image"] == args.image
        evidence["policy"] = verify_policy(inspected)
        try:
            result = subprocess.run(
                ["docker", "start", "--attach", "--interactive", container],
                input=payload,
                capture_output=True,
                timeout=600,
                check=False,
            )
            output, exit_code = result.stdout, result.returncode
        except subprocess.TimeoutExpired as exc:
            output, exit_code = exc.stdout or b"", 124
        evidence["records"] = [json.loads(line) for line in output.splitlines()]
        evidence["exit_code"] = exit_code
        evidence["container_exit_code"] = json.loads(docker("inspect", container))[0][
            "State"
        ]["ExitCode"]
    finally:
        # Only the exact container ID returned from our own create is removed.
        docker("rm", "--force", container)
        evidence["production_after"] = production()
        evidence["host_duration_seconds"] = round(time.monotonic() - start, 3)
        with args.output.open("x") as target:
            json.dump(evidence, target, indent=2)
            target.write("\n")
    summaries = [r["summary"] for r in evidence["records"] if "summary" in r]
    print(
        json.dumps(
            {"image_id": args.image, "summaries": summaries, "exit_code": exit_code}
        )
    )
    assert exit_code == evidence["container_exit_code"] == 0
    assert len(summaries) == 1 and summaries[0]["failures"] == 0


if __name__ == "__main__":
    main()
