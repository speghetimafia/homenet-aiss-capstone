"""Rootless M4 integration and fault-boundary tests."""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json

import pytest
from fastapi.testclient import TestClient

from homenet_aiss.deception.contracts import DeceptionInteraction, DeceptionGroundTruth, IsolationContract
from homenet_aiss.deception.evidence import DeceptionEvidenceStore
from homenet_aiss.ingestion.packet_types import PacketMetadata
from homenet_aiss.operational_v1.action_boundary import ActionBoundaryError, ActionGateway, ActionReceipt, ActionRequest, ActionState
from homenet_aiss.operational_v1.closed_loop import ClosedLoopController, ClosedLoopError, LifecycleLedger
from homenet_aiss.operational_v1.contracts import FEATURE_NAMES
from homenet_aiss.operational_v1.detector import OperationalDetector
from homenet_aiss.operational_v1.pipeline import OperationalPipeline
from homenet_aiss.operational_v1.store import OperationalEventStore
from homenet_aiss.service.operational_api import create_operational_app


def _packet(ts: float, session="M4-S1", n=100):
    return PacketMetadata(
        capture_session_id=session,
        timestamp_utc=datetime.fromtimestamp(ts, timezone.utc).isoformat(),
        interface="ha-r0", src_mac="02:00:00:00:00:01", dst_mac="02:00:00:00:00:02",
        src_ip="10.250.42.10", dst_ip="10.250.42.20", ip_version=4, protocol="ICMP", packet_length=n,
    )


def _controller(tmp_path):
    train = [[float(i + j) for j in range(len(FEATURE_NAMES))] for i in range(4)]
    validation = [[float(i + j) for j in range(len(FEATURE_NAMES))] for i in range(4, 8)]
    detector = OperationalDetector()
    detector.fit(train, validation, dataset_id="m4-rootless-benign-fixture")
    store = OperationalEventStore(tmp_path / "operational.sqlite3")
    pipeline = OperationalPipeline(detector=detector, store=store)
    return ClosedLoopController(pipeline=pipeline, ledger=LifecycleLedger(tmp_path / "loop" / "events.jsonl")), store


def _request(action="MONITOR", mode="SIMULATED_OFFLINE", auth=None, action_id="m4-a1"):
    return ActionRequest(
        action_id=action_id, event_id="HN-AISS-OPS-EVENT-M4", device_identity="10.250.42.10",
        source_identity="LIVE_PACKET_OBSERVATION", feature_window_id="window-m4", action=action,
        execution_mode=mode, authorization_reference=auth,
    )


def test_packet_to_score_policy_persistence_and_lifecycle(tmp_path):
    controller, store = _controller(tmp_path)
    assert controller.observe(_packet(1000.0)) == []
    assert controller.observe(_packet(1001.0, n=110)) == []
    decisions = controller.flush()
    assert len(decisions) == 1
    record = store.get(decisions[0].event_id)
    assert record["action_mode"] == "SIMULATED_OFFLINE"
    assert record["enforcement_status"] == "NOT_AUTHORIZED"
    stages = {item["stage"] for item in controller.ledger.list()}
    assert {"OBSERVATION_ACCEPTED", "FEATURE_AND_POLICY_PROCESSED", "BOUNDED_FLUSH_REQUESTED"} <= stages


def test_duplicate_monitor_action_is_idempotent(tmp_path):
    controller, _ = _controller(tmp_path)
    first = controller.dispatch(_request())
    second = controller.dispatch(_request())
    assert first == second
    assert first.effect == "NO_NETWORK_EFFECT"
    assert len([x for x in controller.ledger.list() if x["stage"] == "ACTION_RECEIPT"]) == 1
    assert len([x for x in controller.ledger.list() if x["stage"] == "ACTION_IDEMPOTENT"]) == 1


def test_duplicate_action_after_controller_restart_is_idempotent(tmp_path):
    controller, _ = _controller(tmp_path)
    request = _request(action_id="m4-restart-idempotent")
    first = controller.dispatch(request)
    restarted, _ = _controller(tmp_path)
    second = restarted.dispatch(request)
    assert second == first
    assert len([x for x in restarted.ledger.list() if x["stage"] == "ACTION_RECEIPT"]) == 1
    assert len([x for x in restarted.ledger.list() if x["stage"] == "ACTION_IDEMPOTENT"]) == 1


def test_authorization_failure_is_recorded_and_does_not_apply(tmp_path):
    controller, _ = _controller(tmp_path)
    with pytest.raises(ActionBoundaryError):
        controller.dispatch(_request(action="BLOCK_CONTAIN", mode="LAB_EXECUTE", action_id="m4-bad"))
    failed = [x for x in controller.ledger.list() if x["stage"] == "ACTION_FAILED"]
    assert failed and "authorization" in failed[-1]["payload"]["error"].lower()


def test_rollback_and_expiry_are_persisted_without_real_effect(tmp_path):
    controller, _ = _controller(tmp_path)
    request = _request(action_id="m4-roll")
    controller.dispatch(request)
    receipt = controller.rollback(request, expired=True)
    assert receipt.final_state == ActionState.ACTION_ROLLED_BACK
    assert any(item["stage"] == "ROLLBACK_RECEIPT" for item in controller.ledger.list())


def test_ledger_restart_and_tamper_detection(tmp_path):
    controller, _ = _controller(tmp_path)
    controller.dispatch(_request(action_id="m4-restart"))
    restarted = LifecycleLedger(tmp_path / "loop" / "events.jsonl")
    assert len(restarted.list()) >= 2
    path = tmp_path / "loop" / "events.jsonl"
    line = path.read_text().splitlines()[0]
    payload = json.loads(line)
    payload["stage"] = "TAMPERED"
    path.write_text(json.dumps(payload) + "\n" + "\n".join(path.read_text().splitlines()[1:]) + "\n")
    with pytest.raises(ClosedLoopError, match="digest"):
        LifecycleLedger(path)


def test_recovery_reports_pending_action_without_auto_applying(tmp_path):
    controller, _ = _controller(tmp_path)
    controller.ledger.append({"event_id": "pending:1", "correlation_id": "pending", "stage": "ACTION_REQUESTED",
                              "recorded_at_utc": datetime.now(timezone.utc).isoformat(), "payload": {"action_id": "pending-action"}})
    result = controller.recover()
    assert result["status"] == "RECOVERY_REQUIRES_OPERATOR_ROLLBACK"
    assert result["pending_action_ids"] == ["pending-action"]
    assert result["enforcement_status"] == "NOT_AUTHORIZED"


def test_deception_correlation_preserves_unknown_ground_truth(tmp_path):
    controller, store = _controller(tmp_path)
    controller.observe(_packet(1000.0))
    controller.observe(_packet(1001.0, n=110))
    decision = controller.flush()[0]
    evidence = DeceptionEvidenceStore(tmp_path / "deception")
    interaction = DeceptionInteraction(
        interaction_id="interaction-m4", session_id="session-m4", event_type="REQUEST",
        observed_at_utc=datetime.now(timezone.utc).isoformat(), payload_sha256=hashlib.sha256(b"x").hexdigest(),
        ground_truth=DeceptionGroundTruth.UNKNOWN,
    )
    evidence.append(interaction)
    evidence.seal(experiment_id="m4-fixture", git_commit="a" * 40, isolation={"namespace": "fixture"})
    result = controller.correlate_deception(event_id=decision.event_id, interaction_id="interaction-m4", evidence=evidence)
    assert result["ground_truth"] == "UNKNOWN"
    assert result["evidence_integrity"] == "VERIFIED"


def test_deception_unknown_event_and_unsealed_evidence_fail_closed(tmp_path):
    controller, _ = _controller(tmp_path)
    evidence = DeceptionEvidenceStore(tmp_path / "deception")
    evidence.append(DeceptionInteraction(
        interaction_id="interaction-m4", session_id="session-m4", event_type="REQUEST",
        observed_at_utc=datetime.now(timezone.utc).isoformat(), payload_sha256=hashlib.sha256(b"x").hexdigest(),
    ))
    with pytest.raises(ClosedLoopError, match="unknown operational event"):
        controller.correlate_deception(event_id="missing", interaction_id="interaction-m4", evidence=evidence)


def test_read_only_api_exposes_lifecycle_and_deferred_adaptation(tmp_path):
    client = TestClient(create_operational_app(tmp_path))
    assert client.get("/v1/operational/lifecycle").status_code == 200
    adaptation = client.get("/v1/adaptation/status").json()
    assert adaptation["gate_status"] == "DEFERRED"
    assert adaptation["research_claim"] == "NOT_VALIDATED"
