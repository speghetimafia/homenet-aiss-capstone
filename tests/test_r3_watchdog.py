"""Rootless lifecycle and fail-closed tests for the independent Stage-A watchdog."""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from unittest import mock
import time

import pytest

from homenet_aiss.ingestion.r3_watchdog import (
    StageAWatchdog,
    TopologySnapshot,
    WatchdogError,
    WatchdogScope,
    IpNamespaceBackend,
)
from homenet_aiss.ingestion.r3_watchdog import _canonical_host_addresses, _canonical_host_links, _canonical_nft_ruleset


HOST = 4026531833
BASELINE = "a" * 64
NAMES = ("hn-aiss-source", "hn-aiss-gateway", "hn-aiss-receiver")
IFACES = ("ha-s0", "ha-gs", "ha-gr", "ha-r0")


def _interfaces() -> dict[str, dict[str, str]]:
    return {
        "ha-s0": {"namespace": "hn-aiss-source", "ifindex": "11", "mac": "02:00:00:00:00:11"},
        "ha-gs": {"namespace": "hn-aiss-gateway", "ifindex": "12", "mac": "02:00:00:00:00:12"},
        "ha-gr": {"namespace": "hn-aiss-gateway", "ifindex": "13", "mac": "02:00:00:00:00:13"},
        "ha-r0": {"namespace": "hn-aiss-receiver", "ifindex": "14", "mac": "02:00:00:00:00:14"},
    }


def _scope() -> WatchdogScope:
    return WatchdogScope(HOST, NAMES, IFACES, BASELINE, "stage-a-owner-001")


def _empty() -> TopologySnapshot:
    return TopologySnapshot(HOST, {}, {}, BASELINE)


def _full() -> TopologySnapshot:
    return TopologySnapshot(HOST, {name: 100 + index for index, name in enumerate(NAMES)}, _interfaces(), BASELINE)


@dataclass
class FakeBackend:
    current: TopologySnapshot
    cleanup_calls: list[tuple[tuple[str, ...], tuple[str, ...]]]
    restoration_ok: bool = True

    def snapshot(self) -> TopologySnapshot:
        return self.current

    def remove_owned(self, namespaces: tuple[str, ...], interfaces: tuple[str, ...]) -> None:
        self.cleanup_calls.append((namespaces, interfaces))
        self.current = TopologySnapshot(
            HOST,
            {name: inode for name, inode in self.current.namespaces.items() if name not in namespaces},
            {name: value for name, value in self.current.interfaces.items() if name not in interfaces},
            BASELINE if self.restoration_ok else "b" * 64,
        )


def _armed(tmp_path: Path, *, clock=lambda: 10.0) -> tuple[StageAWatchdog, FakeBackend]:
    backend = FakeBackend(_empty(), [])
    watchdog = StageAWatchdog(backend, _scope(), tmp_path, deadline_monotonic=clock() + 90.0, clock=clock)
    watchdog.arm()
    return watchdog, backend


def test_normal_cleanup_is_owned_durable_and_idempotent(tmp_path):
    watchdog, backend = _armed(tmp_path)
    backend.current = _full()
    watchdog.claim()
    receipt = watchdog.cleanup("OPERATOR_STOP")
    assert receipt.status == "CLEANED"
    assert set(receipt.removed_namespaces) == set(NAMES)
    assert set(receipt.removed_interfaces) == set(IFACES)
    assert watchdog.cleanup("REPEATED_STOP") == receipt
    assert len(backend.cleanup_calls) == 1
    assert watchdog.receipt_path.exists()
    assert json.loads(watchdog.receipt_path.read_text())["status"] == "CLEANED"


def test_controller_crash_triggers_cleanup_without_controller_callback(tmp_path):
    alive = {"value": True}
    watchdog, backend = _armed(tmp_path, clock=lambda: 10.0)
    backend.current = _full()
    watchdog.claim()
    watchdog.controller_alive = lambda: alive["value"]
    alive["value"] = False
    receipt = watchdog.tick()
    assert receipt is not None and receipt.reason == "CONTROLLER_EXITED"
    assert receipt.status == "CLEANED"
    assert backend.cleanup_calls


def test_deadline_expiry_is_bounded(tmp_path):
    now = {"value": 10.0}
    watchdog, backend = _armed(tmp_path, clock=lambda: now["value"])
    backend.current = _full()
    watchdog.claim()
    now["value"] = 100.0
    receipt = watchdog.tick()
    assert receipt is not None and receipt.reason == "DEADLINE_EXPIRED"
    assert receipt.status == "CLEANED"


def test_ownership_mismatch_fails_closed_without_cleanup(tmp_path):
    watchdog, backend = _armed(tmp_path)
    backend.current = _full()
    watchdog.claim()
    backend.current = TopologySnapshot(HOST, {NAMES[0]: 999}, _interfaces(), BASELINE)
    receipt = watchdog.cleanup("OWNER_CHECK")
    assert receipt.status == "FAILED"
    assert "ownership mismatch" in (receipt.error or "")
    assert backend.cleanup_calls == []
    assert watchdog.cleanup("RETRY") == receipt


def test_partial_setup_claims_and_removes_only_observed_resources(tmp_path):
    watchdog, backend = _armed(tmp_path)
    partial = TopologySnapshot(HOST, {NAMES[0]: 101}, {"ha-s0": _interfaces()["ha-s0"]}, BASELINE)
    backend.current = partial
    watchdog.claim()
    receipt = watchdog.cleanup("PARTIAL_SETUP")
    assert receipt.status == "CLEANED"
    assert receipt.removed_namespaces == (NAMES[0],)
    assert receipt.removed_interfaces == ("ha-s0",)


def test_cleanup_fails_when_host_restoration_cannot_be_verified(tmp_path):
    backend = FakeBackend(_empty(), [], restoration_ok=False)
    watchdog = StageAWatchdog(backend, _scope(), tmp_path, deadline_monotonic=100.0, clock=lambda: 10.0)
    watchdog.arm()
    backend.current = _full()
    watchdog.claim()
    receipt = watchdog.cleanup("RESTORE_CHECK")
    assert receipt.status == "FAILED"
    assert "host restoration" in (receipt.error or "")


def test_unclaimed_partial_setup_refuses_cleanup(tmp_path):
    watchdog, backend = _armed(tmp_path)
    backend.current = TopologySnapshot(HOST, {NAMES[0]: 101}, {}, BASELINE)
    receipt = watchdog.cleanup("NO_CLAIM")
    assert receipt.status == "FAILED"
    assert "no actual resource identities" in (receipt.error or "")
    assert backend.cleanup_calls == []


def test_spawned_watchdog_process_expires_and_writes_receipt(tmp_path):
    watchdog, backend = _armed(tmp_path, clock=time.monotonic)
    backend.current = _full()
    watchdog.claim()
    watchdog.deadline_monotonic = time.monotonic() + 0.15
    process = watchdog.spawn(poll_seconds=0.01)
    process.join(timeout=3)
    assert process.exitcode == 0
    payload = json.loads(watchdog.receipt_path.read_text())
    assert payload["status"] == "CLEANED"
    assert payload["reason"] == "DEADLINE_EXPIRED"


def test_scope_rejects_invalid_identity():
    with pytest.raises(WatchdogError):
        WatchdogScope(HOST, NAMES, IFACES, "not-a-digest", "owner").validate()


def test_fixed_backend_allows_only_pinned_ip_and_nft(monkeypatch):
    backend = IpNamespaceBackend(
        ip_path="/usr/bin/ip", nft_path="/usr/bin/nft", host_namespace_inode=HOST, host_state_digest=BASELINE
    )
    calls = []

    def fake_run(argv, **kwargs):
        calls.append(argv)
        return mock.Mock(stdout="ok\n")

    monkeypatch.setattr("homenet_aiss.ingestion.r3_watchdog.subprocess.run", fake_run)
    assert backend._run(("/usr/bin/ip", "netns", "list")) == "ok\n"
    assert backend._run(("/usr/bin/nft", "-j", "list", "ruleset")) == "ok\n"
    with pytest.raises(WatchdogError, match="unapproved executable"):
        backend._run(("/bin/sh", "-c", "echo unsafe"))
    assert len(calls) == 2


def test_nft_baseline_ignores_only_dynamic_counter_values():
    before = {"nftables": [{"rule": {"handle": 7, "expr": [{"counter": {"packets": 1, "bytes": 64}}, {"accept": None}]}}]}
    after = {"nftables": [{"rule": {"handle": 7, "expr": [{"counter": {"packets": 99, "bytes": 4096}}, {"accept": None}]}}]}
    assert _canonical_nft_ruleset(json.dumps(before)) == _canonical_nft_ruleset(json.dumps(after))


def test_nft_baseline_rejects_structural_or_configuration_changes():
    before = {"nftables": [{"rule": {"handle": 7, "expr": [{"counter": {"packets": 1, "bytes": 64}}, {"accept": None}]}}]}
    changed = {"nftables": [{"rule": {"handle": 7, "expr": [{"counter": {"packets": 99, "bytes": 4096}}, {"drop": None}]}}]}
    assert _canonical_nft_ruleset(json.dumps(before)) != _canonical_nft_ruleset(json.dumps(changed))


def test_host_baseline_ignores_link_timers_and_dhcp_lifetimes_only():
    links_before = [{"ifname": "virbr0", "linkinfo": {"info_data": {"gc_timer": 10.0, "hello_timer": 2.0, "mtu": 1500}}, "mtu": 1500}]
    links_after = [{"ifname": "virbr0", "linkinfo": {"info_data": {"gc_timer": 99.0, "hello_timer": 1.0, "mtu": 1500}}, "mtu": 1500}]
    assert _canonical_host_links(json.dumps(links_before)) == _canonical_host_links(json.dumps(links_after))
    addresses_before = [{"ifname": "wlan0", "addr_info": [{"local": "192.0.2.1", "valid_life_time": 100, "preferred_life_time": 90}]}]
    addresses_after = [{"ifname": "wlan0", "addr_info": [{"local": "192.0.2.1", "valid_life_time": 20, "preferred_life_time": 10}]}]
    assert _canonical_host_addresses(json.dumps(addresses_before)) == _canonical_host_addresses(json.dumps(addresses_after))
    changed = [{"ifname": "virbr0", "linkinfo": {"info_data": {"gc_timer": 99.0, "mtu": 1400}}, "mtu": 1500}]
    assert _canonical_host_links(json.dumps(links_before)) != _canonical_host_links(json.dumps(changed))
