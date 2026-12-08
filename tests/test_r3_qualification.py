"""Rootless R3 source-qualification evidence tests."""

from __future__ import annotations

from datetime import datetime, timezone
import json

import pytest

from scapy.layers.inet import ICMP, IP
from scapy.layers.l2 import Ether

from homenet_aiss.ingestion.packet_types import PacketMetadata
from homenet_aiss.ingestion.r3_qualification import (
    QualificationBridge,
    QualificationSession,
    QualificationSourceConfig,
    QualificationState,
)
from homenet_aiss.operational_v1.detector import OperationalDetector
from homenet_aiss.operational_v1.pipeline import OperationalPipeline
from homenet_aiss.operational_v1.runtime import OperationalRuntime
from homenet_aiss.operational_v1.store import OperationalEventStore
from homenet_aiss.service.operational_api import create_operational_app
from fastapi.testclient import TestClient


def _metadata(index: int = 0) -> PacketMetadata:
    return PacketMetadata(
        capture_session_id="R3-TEST-001",
        timestamp_utc=datetime.fromtimestamp(1000 + index, timezone.utc).isoformat(),
        interface="fixture0",
        src_mac="02:00:00:00:00:01",
        dst_mac="02:00:00:00:00:02",
        src_ip="10.250.42.10",
        dst_ip="10.250.42.20",
        ip_version=4,
        protocol="ICMP",
        packet_length=98,
    )


def _session(tmp_path):
    return QualificationSession(
        session_id="R3-QUAL-TEST-001",
        source=QualificationSourceConfig(interface="fixture0", bpf_filter="ip and icmp"),
        evidence_dir=tmp_path,
        process={
            "capture_timestamp_support": "UNKNOWN",
            "kernel_drop_counter": "UNKNOWN",
        },
    )


def test_qualification_lifecycle_seals_inconclusive_unknowns(tmp_path):
    session = _session(tmp_path)
    session.start()
    bridge = QualificationBridge(session)
    bridge.on_enqueue(b"frame-1", 1)
    bridge.on_metadata(_metadata())
    session.request_stop("BOUNDED_TEST")
    evidence = session.finalize()
    assert session.state == QualificationState.INCONCLUSIVE
    payload = json.loads(evidence.read_text())
    assert payload["qualification_status"] == "INCONCLUSIVE"
    assert payload["counters"]["kernel_capture_drops"] == "UNKNOWN"
    assert payload["events"][0]["capture_timestamp_utc"] == "UNKNOWN"
    assert payload["events"][0]["frame_digest_sha256"]


def test_pre_enqueue_ordinals_detect_gaps_and_duplicates(tmp_path):
    session = _session(tmp_path)
    session.start()
    bridge = QualificationBridge(session)
    bridge.on_enqueue(b"same", 1)
    bridge.on_enqueue(b"same", 3)
    bridge.on_metadata(_metadata(0))
    bridge.on_metadata(_metadata(1))
    assert session.ordinal_gap_count == 1
    assert session.duplicate_count == 1
    assert session.delivered_count == 2


def test_queue_drops_and_unaccounted_buffers_are_not_zeroed(tmp_path):
    session = _session(tmp_path)
    session.start()
    bridge = QualificationBridge(session)
    bridge.on_enqueue(b"frame", 1)
    bridge.on_queue_drop()
    session.request_stop("QUEUE_DROP")
    evidence = session.finalize(buffered_or_unaccounted="UNKNOWN")
    payload = json.loads(evidence.read_text())
    assert payload["counters"]["application_queue_drops"] == 1
    assert payload["counters"]["buffered_or_unaccounted"] == "UNKNOWN"
    assert payload["qualification_status"] == "INCONCLUSIVE"


def test_evidence_is_immutable_and_does_not_overwrite(tmp_path):
    session = _session(tmp_path)
    session.start()
    session.request_stop("EMPTY_TEST")
    session.finalize()
    second = _session(tmp_path)
    second.start()
    second.request_stop("EMPTY_TEST")
    with pytest.raises(FileExistsError):
        second.finalize()


def test_source_bounds_are_strict():
    with pytest.raises(ValueError):
        QualificationSourceConfig(interface="", bpf_filter="ip")
    with pytest.raises(ValueError):
        QualificationSourceConfig(interface="lo", bpf_filter="ip", max_duration_seconds=301)


def test_scope_checks_fail_closed():
    source = QualificationSourceConfig(interface="fixture0", bpf_filter="ip")
    source.validate_interface("fixture0")
    source.validate_namespace(1234, 1234)
    with pytest.raises(ValueError):
        source.validate_interface("eth0")
    with pytest.raises(ValueError):
        source.validate_namespace("UNKNOWN", 1234)


def test_rootless_capture_metadata_to_runtime_to_api(tmp_path):
    feature_count = 18
    train = [[float(i + j) for j in range(feature_count)] for i in range(4)]
    validation = [[float(i + j) for j in range(feature_count)] for i in range(4, 8)]
    detector = OperationalDetector()
    detector.fit(train, validation, dataset_id="r3-rootless-fixture")
    store = OperationalEventStore(tmp_path / "operational_events.sqlite3")
    runtime = OperationalRuntime(OperationalPipeline(detector=detector, store=store))
    runtime.start()
    session = _session(tmp_path / "qualification")
    session.start()
    bridge = QualificationBridge(session)
    for ordinal in range(1, 4):
        raw = f"frame-{ordinal}".encode()
        metadata = _metadata(ordinal)
        bridge.on_enqueue(raw, ordinal)
        runtime.submit(metadata)
        bridge.on_metadata(metadata)
    runtime.stop()
    session.request_stop("ROOTLESS_REPLAY")
    session.finalize()
    client = TestClient(create_operational_app(tmp_path))
    response = client.get("/v1/operational/events")
    assert response.status_code == 200
    assert response.json()["items"][0]["source_label"] == "LIVE_PACKET_OBSERVATION"
    assert response.json()["items"][0]["detector"]["model_version"].startswith("LIVE_OPERATIONAL_V1")


def test_kernel_timestamp_sequence_and_supported_drop_snapshot_can_qualify(tmp_path):
    session = _session(tmp_path)
    session.start()
    session.record_capture_ready(timestamp_utc="2026-12-04T00:00:00+00:00")
    bridge = QualificationBridge(session)
    packet = Ether(src="02:00:00:00:00:01", dst="02:00:00:00:00:02") / IP(src="10.250.42.10", dst="10.250.42.20") / ICMP(seq=7)
    packet.time = 1796342400.123456
    bridge.on_enqueue(packet, 1)
    bridge.on_metadata(_metadata())
    session.record_backend_snapshot({
        "backend": "fixture-kernel-socket",
        "scapy_version": "2.8.0",
        "scapy_use_pcap": False,
        "timestamp_support": "SO_TIMESTAMPNS_KERNEL",
        "timestamp_clock_domain": "CLOCK_REALTIME",
        "timestamp_precision": "nanoseconds",
        "kernel_packet_count": 1,
        "kernel_drop_count": 0,
        "kernel_counter_source": "LINUX_PACKET_STATISTICS",
        "ready": True,
    })
    session.request_stop("SUPPORTED_FIXTURE")
    evidence = session.finalize()
    payload = json.loads(evidence.read_text())
    assert payload["qualification_status"] == "PASS"
    assert payload["events"][0]["capture_timestamp_utc"] != "UNKNOWN"
    assert payload["events"][0]["icmp_sequence"] == 7
    assert payload["counters"]["kernel_capture_drops"] == 0
