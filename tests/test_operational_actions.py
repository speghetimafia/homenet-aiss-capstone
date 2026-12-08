"""Rootless tests for the operational detector-to-action boundary."""

from __future__ import annotations

from datetime import datetime, timezone

import pytest

from homenet_aiss.operational_v1.action_boundary import (
    ActionBoundaryError,
    ActionGateway,
    ActionReceipt,
    ActionRequest,
    ActionState,
    SimulatedActionExecutor,
)
from homenet_aiss.operational_v1.store import OperationalEventStore
from homenet_aiss.executor.action_adapter import S8ActionExecutorAdapter
from homenet_aiss.executor.network_actions import (
    ActionRequest as S8ActionRequest,
    Authorization,
    Environment,
    FakeCommandBackend,
    NetworkActionExecutor,
)
from homenet_aiss.service.operational_api import create_operational_app
from fastapi.testclient import TestClient


def _request(*, action="BLOCK_CONTAIN", mode="SIMULATED_OFFLINE", auth=None, action_id="a-1", ttl_seconds=30):
    return ActionRequest(
        action_id=action_id,
        event_id="HN-AISS-OPS-EVENT-1",
        device_identity="10.250.42.10",
        source_identity="LIVE_PACKET_OBSERVATION",
        feature_window_id="window-1",
        action=action,
        execution_mode=mode,
        authorization_reference=auth,
        ttl_seconds=ttl_seconds,
    )


def test_default_gateway_rejects_enforcement_without_stage_b_authorization(tmp_path):
    store = OperationalEventStore(tmp_path / "events.sqlite3")
    gateway = ActionGateway(store=store)
    receipt = gateway.submit(_request())
    assert receipt.status == "REJECTED"
    assert receipt.effect == "NO_NETWORK_EFFECT"
    assert receipt.final_state == ActionState.ACTION_AUTHORIZATION_REJECTED
    events, total = store.list_action_events()
    assert total == 3
    assert {row["state"] for row in events} == {
        ActionState.DETECTION_OBSERVED,
        ActionState.DECISION_SELECTED,
        ActionState.ACTION_AUTHORIZATION_REJECTED,
    }


def test_monitor_is_idempotent_and_has_no_network_effect(tmp_path):
    store = OperationalEventStore(tmp_path / "events.sqlite3")
    gateway = ActionGateway(store=store)
    request = _request(action="MONITOR", action_id="monitor-1")
    first = gateway.submit(request)
    second = gateway.submit(request)
    assert first == second
    assert first.status == "SIMULATED"
    assert first.final_state == ActionState.ACTION_VERIFIED
    assert first.effect == "NO_NETWORK_EFFECT"
    assert store.list_action_events()[1] == 4


def test_malformed_scope_and_unapproved_real_mode_fail_closed():
    bad = _request(action="MONITOR", mode="LAB_EXECUTE")
    with pytest.raises(ActionBoundaryError, match="authorization reference"):
        bad.validate()
    wrong = _request(action="MONITOR")
    object.__setattr__(wrong, "destination", "192.0.2.1")
    with pytest.raises(ActionBoundaryError, match="destination"):
        wrong.validate()


class RecordingExecutor:
    def __init__(self):
        self.calls = []

    def execute(self, request):
        self.calls.append(("execute", request.action_id, request.authorization_reference))
        return ActionReceipt(request.action_id, "APPLIED", "TEST_ONLY", "LAB_EXECUTE",
                             ActionState.ACTION_VERIFIED.value, None,
                             (ActionState.ACTION_AUTHORIZED.value, ActionState.ACTION_SUBMITTED.value,
                              ActionState.ACTION_APPLIED.value, ActionState.ACTION_VERIFIED.value),
                             owner="test-owner")

    def rollback(self, request):
        return ActionReceipt(request.action_id, "ROLLED_BACK", "TEST_ONLY", "LAB_EXECUTE",
                             ActionState.ACTION_ROLLED_BACK.value, None,
                             (ActionState.ACTION_ROLLED_BACK.value,), owner="test-owner")


def test_explicit_stage_b_reference_is_passed_only_to_injected_executor(tmp_path):
    store = OperationalEventStore(tmp_path / "events.sqlite3")
    executor = RecordingExecutor()
    gateway = ActionGateway(executor=executor, store=store)
    request = _request(mode="LAB_EXECUTE", auth="S8-STAGE-B-REVIEW-001", action_id="real-1")
    receipt = gateway.submit(request)
    assert receipt.status == "APPLIED"
    assert executor.calls == [("execute", "real-1", "S8-STAGE-B-REVIEW-001")]
    states = {row["state"] for row in store.list_action_events()[0]}
    assert ActionState.ACTION_AUTHORIZED in states
    assert ActionState.ACTION_VERIFIED in states


def test_operational_api_exposes_read_only_action_history(tmp_path):
    store = OperationalEventStore(tmp_path / "operational_events.sqlite3")
    ActionGateway(store=store).submit(_request(action="MONITOR", action_id="api-1"))
    client = TestClient(create_operational_app(tmp_path))
    payload = client.get("/v1/operational/actions").json()
    assert payload["total_count"] == 4
    assert payload["execution_mode"] == "SIMULATED_OFFLINE"
    assert payload["enforcement_status"] == "NOT_AUTHORIZED"


def test_s8_adapter_uses_exact_fake_boundary_only():
    low = S8ActionRequest(action_id="s8-1", ttl_seconds=10)
    now = datetime.now(timezone.utc)
    auth = Authorization(low, namespace_inode=222, expires_at=now.replace(year=now.year + 1), approved=True)
    backend = FakeCommandBackend(Environment("hn-aiss-receiver", 222, 111, frozenset({"ha-r0"})))
    adapter = S8ActionExecutorAdapter(NetworkActionExecutor(mode="LAB_EXECUTE", backend=backend), auth)
    request = _request(mode="LAB_EXECUTE", auth="S8-STAGE-B-REVIEW-001", action_id="s8-1", ttl_seconds=10)
    receipt = adapter.execute(request)
    assert receipt.status == "VERIFIED"
    assert receipt.effect == "FAKE_BACKEND_ONLY"
    assert backend.objects["s8-1"]

