"""Synthetic policy semantics, root custody and topology validation (not wire proof)."""
import json
import time
from pathlib import Path

import pytest
import yaml

from deployment.phase19 import network_policy as p


@pytest.fixture
def policy():
    return {
        "version": "phase19-network/1", "valid_from": "2026-12-05T00:00:00Z",
        "valid_until": "2026-12-31T23:59:59Z",
        "window": {"from": "2026-12-05T14:00:00Z", "until": "2026-12-05T15:00:00Z",
                   "provider_enabled": False, "independent_execution_reference": None},
        "names": {k: [k.replace('_', '-') + ".fixture.test"] for k in p.PROFILES},
        "images": {s: "sha256:" + "1" * 64 for s in p.SERVICES},
        "operator_peer": "100.100.100.1", "platform_interface": "eth0",
        "denied_networks": ["10.0.0.0/8", "168.63.129.16/32"],
    }


ADDRESSES = {k.replace('_', '-') + ".fixture.test": "93.184.216." + str(i + 10)
             for i, k in enumerate(sorted(p.PROFILES))}
NOW = p.utc("2026-12-05T14:30:00Z")


def resolver(n, _):
    return {ADDRESSES[n]}, time.monotonic() + 40, [(n,)]


@pytest.mark.parametrize("change", [
    lambda d: d.update(version="unknown"),
    lambda d: d["window"].update(until="2027-01-01T00:00:00Z"),
    lambda d: d["window"].update(provider_enabled=True),
    lambda d: d["window"].update(provider_enabled=1),
    lambda d: d["names"].update(provider=["a.fixture.test", "b.fixture.test"]),
    lambda d: d["names"].update(api_identity=[]),
    lambda d: d["names"].update(api_identity=["*.fixture.test"]),
    lambda d: d["images"].update(ui="sha256:" + "2" * 64),
    lambda d: d.update(operator_peer="0.0.0.0"),
    lambda d: d.update(platform_interface='x"; accept'),
    lambda d: d.update(denied_networks=[]),
])
def test_invalid_policy_denied(policy, change):
    change(policy)
    with pytest.raises((p.PolicyError, ValueError)):
        p.validate(policy)


def test_disabled_and_enabled_provider(policy):
    assert p.validate(policy) is policy
    result = p.snapshot(policy, {"api_binding": "02:00:00:00:00:01 . 172.20.1.2"}, resolver, NOW)
    assert not result["provider"] and result["api_identity"] and result["ui_identity"]
    policy["window"].update(provider_enabled=True, independent_execution_reference="synthetic-separate-approval")
    assert p.snapshot(p.validate(policy), {}, resolver, NOW)["provider"]


@pytest.mark.parametrize("when", ["2026-12-05T13:59:59Z", "2026-12-05T15:00:00Z", "2027-01-01T00:00:00Z"])
def test_outside_window_empty(policy, when):
    assert not any(p.snapshot(policy, {"api_binding": "x"}, resolver, p.utc(when)).values())


def test_window_bounds_every_entry(policy):
    result = p.snapshot(policy, {"api_binding": "x", "gateway": "172.20.1.2"}, resolver,
                        p.utc("2026-12-05T14:59:45Z"))
    assert all(0 < age <= 5 for values in result.values() for _, age in values)


@pytest.mark.parametrize("failure", ["overlap4", "overlap6", "empty", "failure"])
def test_separation_and_incomplete_evidence_close_all_application_profiles(policy, failure):
    def broken(n, denied):
        values, deadline, chains = resolver(n, denied)
        if failure == "overlap4" and n.startswith("provider"):
            values = {ADDRESSES["api-identity.fixture.test"]}
        if failure == "overlap6" and n.startswith(("provider", "ui-identity")):
            values.add("2606:4700:4700::1111")
        if failure in {"empty", "failure"} and n.startswith("api-identity"):
            raise p.PolicyError("synthetic DNS failure")
        return values, deadline, chains
    result = p.snapshot(policy, {}, broken, NOW)
    assert not any(result[k] for k in ("provider", "api_identity", "ui_identity"))
    assert result["host_https"]


HEADER = ";; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 1\n"


def test_cname_minimum_ttl_and_all_addresses():
    answer = HEADER + "a.fixture.test. 20 IN CNAME b.fixture.test.\nb.fixture.test. 50 IN A 93.184.216.10\n"
    values, ttl, chain = p.parse_answer(answer, "a.fixture.test", "A", [])
    assert values == {"93.184.216.10"} and ttl == 20
    assert set(chain) == {"a.fixture.test", "b.fixture.test"}


def test_negative_answer_requires_bounded_authority():
    answer = HEADER + "fixture.test. 30 IN SOA ns.fixture.test. hostmaster.fixture.test. 1 30 30 30 15\n"
    assert p.parse_answer(answer, "a.fixture.test", "AAAA", [])[0:2] == (set(), 15)
    with pytest.raises(p.PolicyError):
        p.parse_answer(HEADER, "a.fixture.test", "AAAA", [])


@pytest.mark.parametrize("text", [
    "status: SERVFAIL,", HEADER + "a.fixture.test. 0 IN A 93.184.216.10",
    HEADER + "a.fixture.test. 20 IN A 127.0.0.1", HEADER + "a.fixture.test. 20 IN A 169.254.169.254",
    HEADER + "a.fixture.test. 20 IN A 10.1.2.3", HEADER + "a.fixture.test. 20 IN A 224.0.0.1",
    HEADER + "a.fixture.test. 20 IN A 168.63.129.16",
    HEADER + "a.fixture.test. 20 IN CNAME a.fixture.test.",
    HEADER + "other.fixture.test. 20 IN A 93.184.216.10",
    HEADER + "a.fixture.test. 20 IN AAAA ::1", HEADER + "malformed",
    "x" * 65537,
])
def test_bad_dns_never_creates_permission(text):
    with pytest.raises((p.PolicyError, ValueError)):
        p.parse_answer(text, "a.fixture.test", "A", [])


def test_resolve_uses_maintained_client_both_families_and_fixed_resolver():
    calls = []
    def run(args):
        calls.append(args)
        if "AAAA" in args:
            return HEADER + "fixture.test. 30 IN SOA ns.fixture.test. hostmaster.fixture.test. 1 30 30 30 15\n"
        return HEADER + "a.fixture.test. 40 IN A 93.184.216.10\n"
    values, deadline, chains = p.resolve("a.fixture.test", [], run)
    assert values == {"93.184.216.10"} and 0 < deadline - time.monotonic() <= 15
    assert len(chains) == 2 and len(calls) == 2
    assert all(x[0:2] == ["/usr/bin/dig", "@168.63.129.16"] and "+tcp" in x for x in calls)


def topology(policy):
    containers, networks = [], {}
    for i, svc in enumerate(sorted(p.SERVICES)):
        c = {"id": "c" + str(i), "image": policy["images"][svc], "labels": {"com.docker.compose.service": svc},
             "readonly": True, "sysctls": {"net.ipv4.ip_forward": "0"},
                 "running": True, "privileged": False, "caps": None, "drop": ["ALL"],
                 "user": "999:999" if svc == "redis" else "10001:10001",
                 "security": ["no-new-privileges:true"], "mode": "default", "networks": {}}
        for key in p.ATTACHMENTS[svc]:
            ip = "172.20." + str(list(p.NETWORKS).index(key) + 1) + "." + str(i + 2)
            mac = "02:00:00:00:00:" + format(i + 2, "02x")
            c["networks"][p.NETWORKS[key]] = {"IPAddress": ip, "MacAddress": mac}
            n = networks.setdefault(p.NETWORKS[key], {
                "labels": {"com.docker.compose.project": "polymind19"}, "driver": "bridge", "ipv6": False,
                "options": {"com.docker.network.bridge.name": p.BRIDGES[key]},
                "internal": key in {"backend", "frontend"}, "containers": {}})
            n["containers"][c["id"]] = {"IPv4Address": ip + "/24", "MacAddress": mac}
        containers.append(c)
    def run(args):
        if args[1] == "ps":
            return "\n".join(c["id"] for c in containers)
        if args[1] == "inspect":
            return json.dumps(next(c for c in containers if c["id"] == args[-1]))
        return json.dumps(networks[args[-1]])
    return containers, networks, run


@pytest.mark.parametrize("change", ["extra_endpoint", "same_bridge", "host", "capability", "wrong_image", "stopped", "wrong_mac"])
def test_untrusted_or_changed_topology_denied(policy, change):
    containers, networks, run = topology(policy)
    assert set(p.inventory(policy, run)) == {"api_binding", "ui_binding", "api_return", "ui_return", "gateway"}
    c = containers[0]
    if change == "extra_endpoint":
        networks[p.NETWORKS["api"]]["containers"]["extra"] = {"IPv4Address": "172.20.1.99/24", "MacAddress": "02:00:00:00:00:99"}
    if change == "same_bridge":
        c["networks"]["shared-egress"] = {}
    if change == "host":
        c["mode"] = "host"
    if change == "capability":
        c["caps"] = ["NET_RAW"]
    if change == "wrong_image":
        c["image"] = "sha256:" + "9" * 64
    if change == "stopped":
        c["running"] = False
    if change == "wrong_mac":
        c["networks"][p.NETWORKS["api"]]["MacAddress"] = '"; accept'
    with pytest.raises(p.PolicyError):
        p.inventory(policy, run)


def test_readdressing_requires_new_verified_binding(policy):
    containers, networks, run = topology(policy)
    before = p.inventory(policy, run)
    c = next(c for c in containers if c["labels"]["com.docker.compose.service"] == "api")
    c["networks"][p.NETWORKS["api"]]["IPAddress"] = "172.20.1.100"
    networks[p.NETWORKS["api"]]["containers"][c["id"]]["IPv4Address"] = "172.20.1.100/24"
    after = p.inventory(policy, run)
    assert after["api_binding"] != before["api_binding"] and after["api_return"] == "172.20.1.100"


def test_unit_ordering_and_compose_network_contract():
    root = Path(__file__).resolve().parents[2]
    doc = yaml.safe_load((root / "docker-compose.phase19.yml").read_text())
    for svc in ("api", "ui"):
        assert set(doc["services"][svc]["networks"]) == {k if k not in {"api", "ui"} else k + "_egress" for k in p.ATTACHMENTS[svc]}
        assert doc["services"][svc]["sysctls"]["net.ipv4.ip_forward"] == "0"
    unit = (root / "deployment/phase19/polymind-network.service").read_text()
    # Withdrawal is now condition-aware; its exact exec target is covered by
    # test_condition_denial_exit_one_and_normal_shutdown_withdraw.
    assert "Before=docker.service polymind.service" in unit and "bootstrap" in unit and "updater-stop-post" in unit
    assert "delete table" not in unit
    assert "Requires=polymind-network.service" in (root / "deployment/phase19/docker-network-policy.conf").read_text()


def test_inert_example_and_private_custody(tmp_path):
    root = Path(__file__).resolve().parents[2]
    with pytest.raises((p.PolicyError, ValueError)):
        p.validate(json.loads((root / "deployment/phase19/network-policy.example.json").read_text()))
    f = tmp_path / "policy.json"
    f.write_text("{}")
    with pytest.raises(p.PolicyError):
        p.private_json(f)


def test_transactions_scope_and_timeout_semantics(policy):
    update = p.replace_sets({"provider": [("93.184.216.10", 2)]})
    assert "timeout 2s" in update and "flush ruleset" not in update
    assert all(line.startswith(("flush set inet polymind19 ", "add element inet polymind19 ",
                               "flush chain inet polymind19 ", "add rule inet polymind19 ")) for line in update.splitlines())
    rules = p.rules(policy)
    assert "priority -10" in rules and "flowtable" not in rules
    assert "ct state established,related accept" in rules  # Host INPUT only.
    forwarding = rules.split("chain forward")[1].split("chain input")[0]
    assert "ct state established,related accept" not in forwarding
    assert "jump provider_reply" in forwarding and "jump provider_live" in rules
    assert "meta time" in update


def test_host_policy_excluded_from_application_image():
    root = Path(__file__).resolve().parents[2]
    ignored = (root / ".dockerignore").read_text().splitlines()
    assert all("deployment/phase19/" + name in ignored for name in (
        "network_policy.py", "network-policy.example.json", "polymind-network.service", "docker-network-policy.conf"))


def test_snapshot_preserves_absolute_deadlines_and_private_provenance(policy):
    provenance = {}
    result = p.snapshot(policy, {}, resolver, NOW, provenance)
    assert set(result.deadlines) == p.PROFILES
    assert result.deadlines["api_identity"] <= NOW + 40
    assert provenance["api_identity"][0]["name"] == "api-identity.fixture.test"
    assert "dns_deadline" in provenance["api_identity"][0]
    assert 'meta time < "2026-12-05 14:30:' in p.replace_sets(result)
