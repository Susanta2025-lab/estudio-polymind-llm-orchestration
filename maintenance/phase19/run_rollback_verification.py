"""Only a disposable network-none fixture; no host service/firewall mutations."""
import argparse
import subprocess
import uuid
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tools", type=Path, required=True)
    parser.add_argument("--image", required=True, help="Cached maintenance image, never pulled")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    name = "polymind19-rollback-offline-" + uuid.uuid4().hex[:12]
    cmd = ["docker", "run", "--rm", "--name", name, "--pull=never", "--network", "none", "--read-only",
           "--cap-drop", "ALL", "--cap-add", "NET_ADMIN", "--security-opt", "no-new-privileges:true",
           "--memory=256m", "--cpus=1", "--pids-limit=64"]
    for path, mode in (("/etc/systemd/system", "0755"), ("/etc/polymind", "0700"),
                       ("/opt/polymind", "0755"), ("/var/lib/polymind-network-rollback", "0700"),
                       ("/usr/local/lib/polymind", "0755"), ("/run", "0755")):
        cmd += ["--tmpfs", path + ":rw,noexec,nosuid,nodev,mode=" + mode]
    for src, dst in ((args.tools, "/test-tools"), (args.tools / "nft", "/usr/sbin/nft"),
                     (root / "deployment/phase19/network_rollback.py", "/policy/network_rollback.py"),
                     (root / "deployment/phase19/network_containment.py", "/policy/network_containment.py"),
                     (root / "tests/integration/test_phase19_network_rollback.py", "/test_rollback.py")):
        cmd += ["--mount", f"type=bind,src={src.resolve()},dst={dst},readonly"]
    for artifact in ("polymind-network-rollback.service", "polymind-network-rollback.timer", "network-rollback.example.json",
                     "polymind-containment-engage.service", "docker-containment.conf"):
        src = root / "deployment/phase19" / artifact
        cmd += ["--mount", f"type=bind,src={src},dst=/artifacts/{artifact},readonly"]
    cmd += ["--env", "LD_LIBRARY_PATH=/test-tools", "--env", "POLYMIND_ROLLBACK_FIXTURE=network-none",
            "--entrypoint", "/usr/bin/python3", args.image, "-B", "/test_rollback.py", "-v"]
    try:
        result = subprocess.run(cmd, check=False, timeout=180)
        raise SystemExit(result.returncode)
    finally:
        subprocess.run(["docker", "rm", "--force", name], check=False, capture_output=True, timeout=15)


if __name__ == "__main__":
    main()
