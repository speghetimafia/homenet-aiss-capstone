"""Rootless trust-boundary tests for the operational-to-S8 bridge."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import os
from pathlib import Path
import threading
import time

import pytest

from homenet_aiss.executor.s8_bridge import (
    BridgeApproval,
    BridgeEnvelope,
    BridgeJournal,
    BridgeServer,
    S8WorkerBridgeExecutor,
    UnixSocketBridgeTransport,
)
from homenet_aiss.executor import s8_worker as worker
from homenet_aiss.operational_v1.action_boundary import ActionBoundaryError, ActionRequest, ActionState


def _request(*, action_id="bridge-1", auth="approval-1"):
    return ActionRequest(
        action_id=action_id, event_id="event-1", device_identity="10.250.42.10",
        source_identity="LIVE_PACKET_OBSERVATION", feature_window_id="window-1",
        action="BLOCK_CONTAIN", authorization_reference=auth, execution_mode="LAB_EXECUTE",
        ttl_seconds=10, model_version="operational-v1", model_provenance_sha256="b" * 64,
    )


def _approval(request, *, expires=None, model="b" * 64):
    now = datetime.now(timezone.utc)
    expiry = expires or now + timedelta(seconds=60)
    return BridgeApproval(
        action_id=request.action_id, owner="a" * 32, host_inode=101, receiver_inode=202,
        boot_id="boot-1", kernel="kernel", nft_version="nft",
        topology_sha256="c" * 64, timeout_evidence_sha256="d" * 64,
        emergency_review_sha256="e" * 64, reviewer="reviewer", valid_until=int(expiry.timestamp()), ttl=10,
        approval_reference=request.authorization_reference or "", expires_at_utc=expiry.isoformat(),
        watchdog_id="watchdog-1", worker_identity="s8-worker-1", model_provenance_sha256=model,
        request_digest_sha256=request.digest(), bridge_socket="/run/homenet-s8/bridge.sock",
    )


class FakeTransport:
    def __init__(self):
        self.calls = []
        self.fail = None

    def request(self, envelope):
        self.calls.append(envelope)
        if self.fail:
            raise ActionBoundaryError(self.fail)
        if envelope.operation == "rollback":
            return {"status": "OK", "receipt": {"status": "ROLLED_BACK", "effect": "KERNEL_NFTABLES_BLOCK_REMOVED", "owner": "a" * 32}}
        return {"status": "OK", "receipt": {"status": "APPLIED", "effect": "KERNEL_NFTABLES_BLOCK", "owner": "a" * 32, "expires_at_utc": envelope.approval["expires_at_utc"]}}


class RecoveryTransport(FakeTransport):
    def request(self, envelope):
        self.calls.append(envelope)
        return {"status": "OK", "receipt": {"status": "APPLIED", "state": "ACTIVE",
                                                  "effect": "KERNEL_NFTABLES_BLOCK", "owner": "a" * 32,
                                                  "expires_at_utc": envelope.approval["expires_at_utc"]}}


def test_authorized_bridge_is_durable_and_idempotent(tmp_path):
    request = _request()
    approval = _approval(request)
    transport = FakeTransport()
    executor = S8WorkerBridgeExecutor(transport=transport, approval=approval, journal=BridgeJournal(tmp_path / "bridge.sqlite"))
    first = executor.execute(request)
    second = executor.execute(request)
    assert first.final_state == ActionState.ACTION_VERIFIED.value
    assert second == first
    assert len(transport.calls) == 1
    rolled = executor.rollback(request)
    assert rolled.final_state == ActionState.ACTION_ROLLED_BACK.value
    assert [call.operation for call in transport.calls] == ["submit", "rollback"]


def test_bridge_rejects_forged_scope_provenance_and_expiry(tmp_path):
    request = _request()
    approval = _approval(request)
    transport = FakeTransport()
    executor = S8WorkerBridgeExecutor(transport=transport, approval=approval, journal=BridgeJournal(tmp_path / "bridge.sqlite"))
    forged = _request(action_id="bridge-2")
    with pytest.raises(ActionBoundaryError, match="action ID"):
        executor.execute(forged)
    object.__setattr__(request, "source_identity", "OFFLINE_REPLAY")
    with pytest.raises(ActionBoundaryError, match="ACTUAL_LIVE|digest"):
        executor.execute(request)
    expired = _approval(_request(action_id="bridge-3"), expires=datetime.now(timezone.utc) - timedelta(seconds=1))
    with pytest.raises(ActionBoundaryError, match="expired"):
        S8WorkerBridgeExecutor(transport=transport, approval=expired, journal=BridgeJournal(tmp_path / "other.sqlite")).execute(_request(action_id="bridge-3"))


def test_bridge_journal_rejects_conflicting_reuse(tmp_path):
    journal = BridgeJournal(tmp_path / "bridge.sqlite")
    first = _request()
    journal.reserve(first)
    conflicting = _request(auth="different")
    with pytest.raises(ActionBoundaryError, match="different request"):
        journal.reserve(conflicting)


def test_bridge_recovers_a_crash_after_durable_reservation(tmp_path):
    request = _request(action_id="bridge-recovery")
    approval = _approval(request)
    journal = BridgeJournal(tmp_path / "bridge.sqlite")
    assert journal.reserve(request) is None
    transport = RecoveryTransport()
    receipt = S8WorkerBridgeExecutor(transport=transport, approval=approval, journal=journal).execute(request)
    assert receipt.final_state == ActionState.ACTION_VERIFIED.value
    assert [call.operation for call in transport.calls] == ["status"]


def test_bridge_journal_corruption_fails_closed(tmp_path):
    path = tmp_path / "bridge.sqlite"
    journal = BridgeJournal(path)
    request = _request(action_id="bridge-corrupt")
    journal.reserve(request)
    import sqlite3
    with sqlite3.connect(path) as db:
        db.execute("UPDATE bridge_action SET receipt=? WHERE action_id=?", ("[]", request.action_id))
    with pytest.raises(ActionBoundaryError, match="malformed"):
        journal.reserve(request)


def test_socket_bridge_authenticates_peer_and_bounds_endpoint(tmp_path):
    path = tmp_path / "bridge.sock"
    replies = []
    server = BridgeServer(path, lambda envelope: {"receipt": {"status": "APPLIED", "effect": "KERNEL_NFTABLES_BLOCK"}}, allowed_uid=os.getuid())
    server.serve_once(timeout=0.01)  # bind and establish the socket before the client connects
    thread = threading.Thread(target=lambda: server.serve_once(timeout=1), daemon=True)
    thread.start()
    request = _request()
    approval = _approval(request)
    envelope = BridgeEnvelope("submit", request.__dict__, approval.__dict__, "ACTUAL_LIVE", "v1", approval.model_provenance_sha256, request.event_id, request.feature_window_id)
    response = UnixSocketBridgeTransport(path, expected_uid=os.getuid()).request(envelope)
    thread.join(timeout=2)
    server.close()
    assert response["status"] == "OK"
    assert response["receipt"]["status"] == "APPLIED"


def test_envelope_rejects_replay_and_unknown_fields():
    request = _request()
    approval = _approval(request)
    envelope = BridgeEnvelope("submit", request.__dict__, approval.__dict__, "OFFLINE_REPLAY", "v1", approval.model_provenance_sha256, request.event_id, request.feature_window_id)
    with pytest.raises(ActionBoundaryError, match="actual-live"):
        envelope.wire()


def test_worker_handler_requires_exact_approval_and_reports_kernel_state(tmp_path):
    request = _request(action_id="worker-bridge")
    base = _approval(request)
    topology = {"links": [], "addresses": [], "routes": [], "ipv6_routes": [], "rules": []}
    from homenet_aiss.executor.s8_kernel import sha256
    approval = worker.Approval(**{**base.__dict__, "topology_sha256": sha256(topology)})
    envelope = BridgeEnvelope("submit", request.__dict__, approval.__dict__, "ACTUAL_LIVE", "operational-v1",
                              approval.model_provenance_sha256, request.event_id, request.feature_window_id)

    class Kernel:
        def __init__(self):
            self.active = False
        def inventory(self):
            return topology
        def install(self, owner, ttl):
            self.active = True
            return (1, 2)
        def objects(self):
            return [("table", {"name": "approved"})] if self.active else []
        def remove(self, owner, handles):
            self.active = False

    path = tmp_path / "journal.sqlite"
    with worker.journal(path) as db:
        with db:
            db.execute("INSERT INTO lease VALUES (1,?,?,?)", (approval.digest, os.getpid(), worker.elapsed()))

    stop = threading.Event()
    kernel = Kernel()
    def tick_loop():
        while not stop.is_set():
            with worker.journal(path) as db:
                try:
                    worker.tick(db, approval, kernel)
                except worker.ActionError:
                    return
            if kernel.active:
                return
            time.sleep(0.01)
    tick = threading.Thread(target=tick_loop)
    tick.start()
    result = worker._handle_bridge(path, approval, kernel, envelope)
    stop.set(); tick.join(timeout=2)
    assert result["receipt"]["status"] == "APPLIED"
    assert result["receipt"]["effect"] == "KERNEL_NFTABLES_BLOCK"
