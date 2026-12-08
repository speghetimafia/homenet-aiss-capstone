"""Rootless tests for the namespace-local M2 provider and DNAT boundary."""

from __future__ import annotations

from dataclasses import replace
import json

import pytest

from homenet_aiss.deception.contracts import DeceptionContractError, IsolationContract, RedirectProposal
from homenet_aiss.deception.provider import NamespaceDeceptionProvider
from homenet_aiss.deception.redirect import (
    NatAuthorization,
    NamespaceNftNatExecutor,
    RedirectAuthorizationError,
    RedirectGateway,
    nat_table,
    nat_transaction,
)


def _gateway() -> IsolationContract:
    return IsolationContract(
        namespace="hn-aiss-gateway", namespace_inode=222, host_namespace_inode=111,
        approved_redirect_cidrs=("10.250.42.16/29",), redirect_interfaces=("ha-gs",),
        allow_redirect=True,
    )


def _proposal(**changes) -> RedirectProposal:
    value = RedirectProposal(
        action_id="m2-action-1", event_id="m2-event-1", session_id="m2-session-1",
        source_identity="10.250.42.10", original_destination="10.250.42.20",
        redirect_destination="10.250.42.20", namespace="hn-aiss-gateway", interface="ha-gs",
        execution_mode="LAB_EXECUTE", authorization_reference="M2-STAGE-C-1",
        original_port=22, redirect_port=2222,
    )
    return replace(value, **changes)


class FakeWatchdog:
    def __init__(self, ready: bool = True):
        self.ready = ready
        self.calls: list[tuple] = []

    def arm(self, **kwargs) -> bool:
        self.calls.append(("arm", kwargs))
        return self.ready

    def stop(self, **kwargs) -> None:
        self.calls.append(("stop", kwargs))


class FakeNatBackend:
    def __init__(self):
        self.objects: dict[str, RedirectProposal] = {}
        self.fail: str | None = None
        self.calls: list[tuple] = []

    def apply(self, proposal, owner, ttl_seconds):
        self.calls.append(("apply", owner, ttl_seconds))
        if self.objects:
            raise RedirectAuthorizationError("foreign state")
        if self.fail == "apply":
            raise OSError("apply failed")
        self.objects[owner] = proposal
        if self.fail == "partial":
            raise OSError("partial apply failed")

    def verify(self, proposal, owner):
        self.calls.append(("verify", owner))
        return self.objects.get(owner) == proposal

    def remove(self, proposal, owner):
        self.calls.append(("remove", owner))
        if self.fail == "remove":
            raise OSError("remove failed")
        if owner not in self.objects:
            return
        if self.objects[owner] != proposal:
            raise OSError("foreign object")
        del self.objects[owner]


def _executor(tmp_path, *, backend=None, watchdog="default", now=100.0):
    return NamespaceNftNatExecutor(
        backend=backend or FakeNatBackend(),
        authorization=NatAuthorization(222, 111, 200.0, approved=True),
        watchdog=FakeWatchdog() if watchdog == "default" else watchdog, receipt_directory=tmp_path,
        owner_factory=lambda: "a" * 32, clock=lambda: now,
    )


def test_namespace_listener_requires_explicit_private_scope(tmp_path):
    isolation = IsolationContract(
        namespace="hn-aiss-receiver", namespace_inode=222, host_namespace_inode=111,
        management_bind="10.250.42.20", approved_listener_cidrs=("10.250.42.16/29",),
        approved_listener_ports=(2222, 2323, 8080), allow_namespace_bind=False,
    )
    with pytest.raises(ValueError, match="namespace-bind authorization"):
        NamespaceDeceptionProvider(isolation=isolation, evidence=__import__(
            "homenet_aiss.deception.evidence", fromlist=["DeceptionEvidenceStore"]
        ).DeceptionEvidenceStore(tmp_path / "evidence"), ports={"ssh": 2222, "telnet": 2323, "http": 8080})


def test_namespace_listener_rejects_process_namespace_mismatch(monkeypatch, tmp_path):
    isolation = IsolationContract(
        namespace="hn-aiss-receiver", namespace_inode=222, host_namespace_inode=111,
        management_bind="10.250.42.20", approved_listener_cidrs=("10.250.42.16/29",),
        approved_listener_ports=(2222, 2323, 8080), allow_namespace_bind=True,
    )
    import os
    real_stat = os.stat
    class Stat:
        st_ino = 111
    def fake_stat(path, *args, **kwargs):
        if path == "/proc/self/ns/net":
            return Stat()
        return real_stat(path, *args, **kwargs)
    monkeypatch.setattr("homenet_aiss.deception.provider.os.stat", fake_stat)
    from homenet_aiss.deception.evidence import DeceptionEvidenceStore
    with pytest.raises(ValueError, match="sealed deception namespace"):
        NamespaceDeceptionProvider(isolation=isolation, evidence=DeceptionEvidenceStore(tmp_path / "evidence"), ports={"ssh": 2222, "telnet": 2323, "http": 8080})


def test_dnat_transaction_is_exact_and_port_scoped():
    proposal = _proposal()
    text = nat_transaction(proposal, "a" * 32, 30)
    assert 'iifname "ha-gs"' in text
    assert "ip saddr 10.250.42.10" in text
    assert "ip daddr 10.250.42.20 tcp dport 22" in text
    assert "dnat to 10.250.42.20:2222" in text
    assert "hn-aiss-nat-" + "a" * 32 in text


def test_dnat_executor_requires_watchdog_and_is_idempotent(tmp_path):
    backend, watchdog = FakeNatBackend(), FakeWatchdog()
    executor = _executor(tmp_path, backend=backend, watchdog=watchdog)
    gateway = RedirectGateway(isolation=_gateway(), executor=executor)
    first = gateway.submit(_proposal())
    second = gateway.submit(_proposal())
    assert first.status == "APPLIED" and first.effect == "DNAT"
    assert second.status == "APPLIED"  # gateway returns the original receipt
    assert list(backend.objects) == ["a" * 32]
    assert json.loads((tmp_path / "m2-action-1.json").read_text())["rule_table"] == nat_table("a" * 32)
    rolled = gateway.rollback(_proposal())
    assert rolled.status == "ROLLED_BACK"
    assert backend.objects == {}
    assert [call[0] for call in watchdog.calls] == ["arm", "stop"]


def test_dnat_executor_rejects_missing_watchdog_and_foreign_state(tmp_path):
    with pytest.raises(RedirectAuthorizationError, match="watchdog"):
        RedirectGateway(isolation=_gateway(), executor=_executor(tmp_path, watchdog=None)).submit(_proposal())
    backend = FakeNatBackend()
    backend.objects["foreign"] = _proposal(action_id="other")
    with pytest.raises(RedirectAuthorizationError, match="foreign"):
        _executor(tmp_path, backend=backend).execute(_proposal(), _gateway())


def test_dnat_executor_rolls_back_partial_apply(tmp_path):
    backend, watchdog = FakeNatBackend(), FakeWatchdog()
    backend.fail = "partial"
    with pytest.raises(OSError, match="partial"):
        _executor(tmp_path, backend=backend, watchdog=watchdog).execute(_proposal(), _gateway())
    assert backend.objects == {}
    assert watchdog.calls[-1][0] == "stop"
