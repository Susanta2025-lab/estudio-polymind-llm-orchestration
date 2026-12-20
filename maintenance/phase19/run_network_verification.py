"""Run the opt-in fixture with cached tools; never downloads or changes host rules."""
import argparse
import subprocess
import uuid
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tools", type=Path, required=True)
    parser.add_argument("--dns-tools", type=Path, required=True)
    parser.add_argument("--image", required=True, help="Reviewed cached maintenance image ID")
    parser.add_argument("--gateway-only", action="store_true", help="Only the bounded gateway wire correction case")
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[2]
    name = "polymind19-network-offline-" + uuid.uuid4().hex[:12]
    cmd = ["docker", "run", "--rm", "--name", name, "--pull=never", "--network", "none", "--read-only",
           "--cap-drop", "ALL", "--cap-add", "NET_ADMIN", "--cap-add", "SYS_ADMIN", "--cap-add", "NET_BIND_SERVICE",
           "--cap-add", "CHOWN",  # Only negative-custody fixtures on disposable tmpfs.
           "--security-opt", "no-new-privileges:true", "--pids-limit", "128", "--memory", "512m", "--cpus", "1",
           "--sysctl", "net.ipv4.ip_forward=1", "--sysctl", "net.ipv6.conf.all.forwarding=1",
           "--sysctl", "net.ipv6.conf.default.forwarding=1",
           "--tmpfs", "/run/fixture:rw,noexec,nosuid,nodev,mode=0700"]
    cmd += ["--tmpfs", "/usr/local/lib/polymind:rw,noexec,nosuid,nodev,mode=0755",
            "--tmpfs", "/var/lib/polymind-network-rollback:rw,noexec,nosuid,nodev,mode=0700",
            "--tmpfs", "/etc/systemd/system:rw,noexec,nosuid,nodev,mode=0755"]
    cmd += ["--tmpfs", "/etc/polymind:rw,noexec,nosuid,nodev,mode=0700",
            "--tmpfs", "/opt/polymind:rw,noexec,nosuid,nodev,mode=0755"]
    for source, target in (
        (args.tools, "/test-tools"), (args.dns_tools, "/dns"),
        (args.tools / "nft", "/usr/sbin/nft"), (args.dns_tools / "usr/bin/dig", "/usr/bin/dig"),
        (root / "deployment/phase19/network_policy.py", "/policy/network_policy.py"),
        (root / "deployment/phase19/network_containment.py", "/policy/network_containment.py"),
        (root / "deployment/phase19/network_rollback.py", "/policy/network_rollback.py"),
        (root / "maintenance/phase19/gateway_endpoint.py", "/policy/gateway_endpoint.py"),
        (root / "tests/integration/test_phase19_network_policy_integration.py", "/wire/test_network_policy.py"),
    ):
        cmd += ["--mount", f"type=bind,src={source.resolve()},dst={target},readonly"]
    cmd += ["--env", "LD_LIBRARY_PATH=/test-tools:/dns/usr/lib/x86_64-linux-gnu",
            "--env", "XTABLES_LIBDIR=/test-tools/xtables", "--env", "POLYMIND_NETWORK_FIXTURE=network-none",
            "--entrypoint", "/usr/bin/python3", args.image, "-B", "/wire/test_network_policy.py", "-v"]
    if args.gateway_only:
        cmd.append('WirePolicy.test_40_host_gateway_lifetime_readdressing_and_containment')
        print('GATEWAY_WIRE_CONTAINER=' + name, flush=True)
    try:
        result = subprocess.run(cmd, check=False, timeout=180)
        raise SystemExit(result.returncode)
    finally:
        subprocess.run(["docker", "rm", "--force", name], check=False, capture_output=True, timeout=15)


if __name__ == "__main__":
    main()
