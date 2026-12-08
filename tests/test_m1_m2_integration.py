"""Rootless M1/M2 correlation test; no privileged executor is involved."""

from __future__ import annotations

import socket

from homenet_aiss.deception.contracts import IsolationContract
from homenet_aiss.deception.evidence import DeceptionEvidenceStore
from homenet_aiss.deception.provider import LoopbackDeceptionProvider
from homenet_aiss.ingestion.packet_types import PacketMetadata
from homenet_aiss.operational_v1.contracts import FEATURE_NAMES
from homenet_aiss.operational_v1.detector import OperationalDetector
from homenet_aiss.operational_v1.pipeline import OperationalPipeline
from homenet_aiss.operational_v1.store import OperationalEventStore


def _packet(ts: float, session: str) -> PacketMetadata:
    from datetime import datetime, timezone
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


def test_detector_proposal_and_deception_evidence_remain_separate_and_correlatable(tmp_path):
    train = [[float(i + j) for j in range(len(FEATURE_NAMES))] for i in range(4)]
    validation = [[float(i + j) for j in range(len(FEATURE_NAMES))] for i in range(4, 8)]
    detector = OperationalDetector()
    detector.fit(train, validation, dataset_id="rootless-m1-fixture")
    event_store = OperationalEventStore(tmp_path / "operational.sqlite3")
    pipeline = OperationalPipeline(detector=detector, store=event_store)
    pipeline.ingest(_packet(1000.0, "M1-M2-001"))
    pipeline.ingest(_packet(1001.0, "M1-M2-001"))
    decision = pipeline.flush()[0]
    assert decision.record["action_mode"] == "SIMULATED_OFFLINE"
    assert decision.record["enforcement_status"] == "NOT_AUTHORIZED"
    evidence = DeceptionEvidenceStore(tmp_path / "deception")
    provider = LoopbackDeceptionProvider(
        isolation=IsolationContract("hn-aiss-deception", 222, 111), evidence=evidence,
    )
    health = provider.start()
    with socket.create_connection(("127.0.0.1", health["ports"]["http"]), timeout=1.0) as client:
        client.sendall(b"GET /status HTTP/1.1\r\nHost: device\r\n\r\n")
        assert client.recv(256).startswith(b"HTTP/1.1 200")
    provider.stop()
    assert event_store.list_action_events()[1] >= 3
    assert evidence.health()["integrity"] == "VERIFIED"
    assert evidence.list()[1] == 1
