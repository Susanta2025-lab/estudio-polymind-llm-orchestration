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


def test_explicit_empty_udp_resolves_nothing_and_withdraws_stale_permissions(policy):
    calls = []
    previous = p.snapshot(policy, {}, resolver, NOW)
    assert previous['host_udp']
    policy['names']['host_udp'] = []

    def observed(name, denied):
        calls.append(name)
        return resolver(name, denied)

    provenance = {}
    current = p.snapshot(p.validate(policy), {}, observed, NOW, provenance)
    assert 'host-udp.fixture.test' not in calls
    assert current['host_udp'] == [] and provenance['host_udp'] == []
    assert current.deadlines['host_udp'] == NOW
    assert current['host_https'] and current['api_identity'] and not current['provider']
    update = p.replace_sets(current)
    assert 'flush set inet polymind19 host_udp\n' in update
    assert 'flush chain inet polymind19 host_udp_live\n' in update
    assert 'flush chain inet polymind19 host_udp_reply\n' in update
    assert 'add element inet polymind19 host_udp ' not in update
    assert 'add rule inet polymind19 host_udp_' not in update
    assert 'udp dport { 3478, 41641 }' in p.replace_sets(previous)
    assert not p.snapshot(policy, {}, observed, p.utc(policy['window']['until']))['host_udp']


@pytest.mark.parametrize('bad', [None, '', {}, False, ['*.fixture.test'],
                                      ['x.fixture.test'] * 2,
                                      [str(i) + '.fixture.test' for i in range(9)]])
def test_empty_udp_is_not_missing_malformed_or_unbounded(policy, bad):
    policy['names']['host_udp'] = bad
    with pytest.raises((p.PolicyError, ValueError)):
        p.validate(policy)


def test_only_udp_may_be_empty_and_profile_inventory_remains_exact(policy):
    policy['names']['host_udp'] = []
    assert p.validate(policy) is policy
    for profile in p.PROFILES - {'host_udp'}:
        before = policy['names'][profile]
        policy['names'][profile] = []
        with pytest.raises(p.PolicyError):
            p.validate(policy)
        policy['names'][profile] = before
    del policy['names']['host_udp']
    with pytest.raises(p.PolicyError):
        p.validate(policy)


def test_empty_udp_watch_withdraws_before_other_dns_work(policy, monkeypatch):
    import sys
    policy['names']['host_udp'] = []
    events = []
    monkeypatch.setattr(p.os, 'geteuid', lambda: 0)
    monkeypatch.setattr(p, 'private_json', lambda _: p.validate(policy))
    monkeypatch.setattr(p, 'containment_phase', lambda: 'ready')
    monkeypatch.setattr(p, 'inventory', lambda _: {})
    monkeypatch.setattr(p, 'nft', lambda text: events.append(('nft', text)))
    monkeypatch.setattr(p, 'record_provenance', lambda _: None)
    original = p.snapshot

    def snapshot(doc, bound, **kwargs):
        events.append(('dns', None))
        return original(doc, bound, resolver, NOW, **kwargs)

    monkeypatch.setattr(p, 'snapshot', snapshot)
    monkeypatch.setattr(p.time, 'sleep', lambda _: (_ for _ in ()).throw(KeyboardInterrupt()))
    monkeypatch.setattr(sys, 'argv', ['policy', 'watch', '/synthetic/policy.json'])
    with pytest.raises(KeyboardInterrupt):
        p.main()
    assert events[0][0] == 'nft' and events[1][0] == 'dns'
    assert 'flush set inet polymind19 host_udp\n' in events[0][1]
    assert 'flush chain inet polymind19 host_udp_live\n' in events[0][1]
    assert all('add rule inet polymind19 host_udp_' not in text
               for kind, text in events if kind == 'nft')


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


def test_cold_start_inventory_still_requires_all_five_running_services(policy):
    containers, _, run = topology(policy)
    gateway = next(c for c in containers if c['labels']['com.docker.compose.service'] == 'gateway')
    containers.remove(gateway)
    with pytest.raises(p.PolicyError, match='inventory not complete'):
        p.inventory(policy, run)
    containers.append(gateway)
    assert p.inventory(policy, run)['gateway']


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
