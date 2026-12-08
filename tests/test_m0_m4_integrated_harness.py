"""Cross-component, rootless M0–M4 acceptance harness.

This deliberately exercises the real in-process production seams together; it
does not fabricate a detector anomaly or invoke a privileged executor.
"""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib

from fastapi.testclient import TestClient

from homenet_aiss.deception.contracts import DeceptionGroundTruth, DeceptionInteraction
from homenet_aiss.deception.evidence import DeceptionEvidenceStore
from homenet_aiss.ingestion.packet_types import PacketMetadata
from homenet_aiss.operational_v1.action_boundary import ActionRequest
from homenet_aiss.operational_v1.closed_loop import ClosedLoopController, LifecycleLedger
from homenet_aiss.operational_v1.contracts import FEATURE_NAMES
from homenet_aiss.operational_v1.detector import OperationalDetector
from homenet_aiss.operational_v1.pipeline import OperationalPipeline
from homenet_aiss.operational_v1.store import OperationalEventStore
from homenet_aiss.service.operational_api import create_operational_app


def _packet(ts: float, session: str = "M0-M4-HARNESS") -> PacketMetadata:
    return PacketMetadata(
        capture_session_id=session,
        timestamp_utc=datetime.fromtimestamp(ts, timezone.utc).isoformat(),
        interface="lo",
        src_mac="02:00:00:00:00:01",
        dst_mac="02:00:00:00:00:02",
        src_ip="10.250.42.10",
        dst_ip="10.250.42.20",
        ip_version=4,
        protocol="ICMP",
        packet_length=100,
    )


def test_integrated_observation_policy_action_persistence_api_and_governance(tmp_path):
    train = [[float(i + j) for j in range(len(FEATURE_NAMES))] for i in range(4)]
    validation = [[float(i + j) for j in range(len(FEATURE_NAMES))] for i in range(4, 8)]
    detector = OperationalDetector()
    detector.fit(train, validation, dataset_id="m0-m4-harness-benign")
    store = OperationalEventStore(tmp_path / "operational_events.sqlite3")
    pipeline = OperationalPipeline(detector=detector, store=store)
    ledger = LifecycleLedger(tmp_path / "closed-loop" / "events.jsonl")
    controller = ClosedLoopController(pipeline=pipeline, ledger=ledger)

    assert controller.observe(_packet(1000.0)) == []
    decisions = controller.observe(_packet(1001.0))
    assert decisions == []
    decisions = controller.flush()
    assert len(decisions) == 1
    decision = decisions[0]
    request = ActionRequest(**decision.record["action_request"])
    receipt = controller.dispatch(request)
    assert receipt.effect == "NO_NETWORK_EFFECT"
    assert controller.dispatch(request) == receipt
    assert controller.rollback(request).effect == "NO_NETWORK_EFFECT"

    evidence = DeceptionEvidenceStore(tmp_path / "deception")
    interaction = DeceptionInteraction(
        interaction_id="M0-M4-INTERACTION-1",
        session_id="M0-M4-SESSION-1",
        event_type="HTTP_REQUEST",
        observed_at_utc=datetime.now(timezone.utc).isoformat(),
        source_identity="10.250.42.10",
        payload_sha256=hashlib.sha256(b"fixture").hexdigest(),
        ground_truth=DeceptionGroundTruth.UNKNOWN,
        correlation_event_id=decision.event_id,
    )
    evidence.append(interaction)
    correlated = controller.correlate_deception(
        event_id=decision.event_id,
        interaction_id=interaction.interaction_id,
        evidence=evidence,
    )
    assert correlated["ground_truth"] == "UNKNOWN"

    client = TestClient(create_operational_app(tmp_path))
    events = client.get("/v1/operational/events").json()
    assert events["total_count"] == 1
    assert events["items"][0]["source_provenance"] == "ACTUAL_LIVE"
    lifecycle = client.get("/v1/operational/lifecycle").json()
    stages = {item["stage"] for item in lifecycle["items"]}
    assert {"OBSERVATION_ACCEPTED", "MODEL_SCORED", "PERSISTED", "DECEPTION_CORRELATED"} <= stages
    status = client.get("/v1/adaptation/status").json()
    assert status["gate_status"] == "DEFERRED"
    assert client.get("/v1/operational/actions").json()["enforcement_status"] == "NOT_AUTHORIZED"
