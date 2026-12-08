"""Rootless tests for the separately governed LIVE_OPERATIONAL_V1 path."""

from __future__ import annotations

from datetime import datetime, timezone, timedelta
import json
import threading
import time

import pytest

from homenet_aiss.ingestion.packet_types import PacketMetadata
from homenet_aiss.ingestion.sniffer import LiveSniffer
from scapy.layers.inet import ICMP, IP
from scapy.layers.l2 import Ether
from homenet_aiss.operational_v1.contracts import (
    FEATURE_NAMES,
    OPERATIONAL_REPLAY_SOURCE_LABEL,
    OPERATIONAL_FEATURE_SCHEMA,
    OperationalPacket,
    OperationalWindowExtractor,
)
from homenet_aiss.operational_v1.detector import OperationalDetector
from homenet_aiss.operational_v1.evaluation import EvaluationWindow, evaluate_detector, validate_split_disjointness
from homenet_aiss.operational_v1.pipeline import OperationalPipeline
from homenet_aiss.operational_v1.runtime import OperationalRuntime, RuntimeState
from homenet_aiss.operational_v1.store import OperationalEventStore


def _packet(ts: float, *, src: str = "10.0.0.1", dst: str = "10.0.0.2", n: int = 100, session: str = "S1") -> PacketMetadata:
    stamp = datetime.fromtimestamp(ts, timezone.utc).isoformat()
    return PacketMetadata(
        capture_session_id=session,
        timestamp_utc=stamp,
        interface="lo",
        src_mac="02:00:00:00:00:01",
        dst_mac="02:00:00:00:00:02",
        src_ip=src,
        dst_ip=dst,
        ip_version=4,
        protocol="ICMP",
        packet_length=n,
    )


def _benign_rows() -> tuple[list[list[float]], list[list[float]]]:
    train = [[float(i + j) for j in range(len(FEATURE_NAMES))] for i in range(4)]
    validation = [[float(i + j) for j in range(len(FEATURE_NAMES))] for i in range(4, 8)]
    return train, validation


def test_operational_features_are_deterministic_and_bounded():
    packets = [_packet(1000.0), _packet(1001.0, n=120), _packet(1002.0, src="10.0.0.2", dst="10.0.0.1")]
    one = OperationalWindowExtractor()
    two = OperationalWindowExtractor()
    first = one.ingest(packets[0]) + one.ingest(packets[1]) + one.ingest(packets[2])
    second = two.ingest(packets[0]) + two.ingest(packets[1]) + two.ingest(packets[2])
    vector_a = one.flush()[0]
    vector_b = two.flush()[0]
    assert not first and not second
    assert vector_a.as_dict() == vector_b.as_dict()
    assert vector_a.feature_schema == OPERATIONAL_FEATURE_SCHEMA
    assert vector_a.complete is True
    assert vector_a.features[0] == 3.0
    assert vector_a.features[1] == 320.0
    assert vector_a.features[3] + vector_a.features[4] == 3.0


def test_invalid_timestamp_and_missing_endpoint_are_rejected():
    bad = _packet(1000.0).model_copy(update={"timestamp_utc": "not-a-time"})
    missing = _packet(1000.0).model_copy(update={"src_ip": None, "src_mac": None})
    extractor = OperationalWindowExtractor()
    assert extractor.ingest(bad) == []
    assert extractor.ingest(missing) == []
    assert extractor.rejected_packets == 2


def test_late_event_marks_vector_uncertain():
    extractor = OperationalWindowExtractor()
    extractor.ingest(_packet(1000.0))
    extractor.ingest(_packet(1002.0))
    extractor.ingest(_packet(1001.0))
    vector = extractor.flush()[0]
    assert vector.complete is False
    assert "OUT_OF_ORDER_EVENT_TIME" in vector.uncertainty_reasons


def test_duplicate_packet_is_counted_once():
    extractor = OperationalWindowExtractor()
    packet = _packet(1000.0)
    extractor.ingest(packet)
    extractor.ingest(packet)
    vector = extractor.flush()[0]
    assert vector.features[0] == 1.0
    assert extractor.duplicate_packets == 1


def test_state_limits_reject_new_windows_without_unbounded_growth():
    extractor = OperationalWindowExtractor(max_active_windows=1)
    extractor.ingest(_packet(1000.0))
    assert extractor.ingest(_packet(1005.0)) == []
    assert extractor.overflow_packets == 1


def test_b5_optional_metadata_callback_feeds_operational_boundary(tmp_path):
    observed = []

    class FakeDriver:
        def start(self):
            return None

        def stop(self):
            return None

    sniffer = LiveSniffer(
        interface="lo",
        capture_session_id="CALLBACK-001",
        output_log_path=tmp_path / "capture.jsonl",
        sniffer_factory=lambda **_: FakeDriver(),
        metadata_callback=observed.append,
    )
    sniffer.start()
    sniffer._packet_callback(Ether() / IP(src="10.0.0.1", dst="10.0.0.2") / ICMP())
    sniffer.stop()
    assert observed and observed[0].capture_session_id == "CALLBACK-001"


def test_detector_requires_fit_and_records_separate_provenance():
    detector = OperationalDetector()
    with pytest.raises(RuntimeError):
        detector.score([0.0] * len(FEATURE_NAMES))
    train, validation = _benign_rows()
    provenance = detector.fit(train, validation, dataset_id="fixture-benign-v1")
    result = detector.score(train[0])
    assert result.feature_schema == OPERATIONAL_FEATURE_SCHEMA
    assert result.model_schema.startswith("LIVE_OPERATIONAL_V1")
    assert provenance["research_claim"] == "NOT_N_BAIOT_REPRODUCTION"
    assert detector.manifest()["feature_names"] == list(FEATURE_NAMES)


def test_detector_artifact_round_trip_is_versioned(tmp_path):
    detector = OperationalDetector()
    train, validation = _benign_rows()
    detector.fit(train, validation)
    artifact = tmp_path / "operational-if.joblib"
    manifest = detector.save(artifact)
    restored = OperationalDetector.load(artifact)
    assert manifest["artifact_sha256"]
    assert restored.score(train[0]).threshold == detector.score(train[0]).threshold
    with pytest.raises(FileExistsError):
        detector.save(artifact)


def test_evaluation_is_held_out_and_session_disjoint():
    train, validation = _benign_rows()
    detector = OperationalDetector()
    detector.fit(train, validation)
    benign = [EvaluationWindow(tuple(train[0]), "benign-test", "2026-12-04T00:00:00+00:00", 0)]
    suspicious = [EvaluationWindow(tuple([value + 100 for value in train[0]]), "attack-test", "2026-12-04T00:01:00+00:00", 1)]
    result = evaluate_detector(detector, benign, suspicious)
    assert result.benign_test_count == 1
    assert result.suspicious_test_count == 1
    assert len(result.benign_scores) == 1 and len(result.suspicious_scores) == 1
    assert result.input_sha256
    with pytest.raises(ValueError, match="session leakage"):
        validate_split_disjointness(benign, [EvaluationWindow(tuple(train[1]), "benign-test", "2026-12-04T00:02:00+00:00", 1)])


def test_supervised_runtime_start_replay_stop_and_restart(tmp_path):
    train, validation = _benign_rows()
    detector = OperationalDetector()
    detector.fit(train, validation)
    store = OperationalEventStore(tmp_path / "runtime.sqlite3")
    runtime = OperationalRuntime(OperationalPipeline(detector=detector, store=store), queue_size=8)
    assert runtime.state == RuntimeState.STOPPED
    with pytest.raises(RuntimeError, match="cannot submit"):
        runtime.submit(_packet(1000.0))
    runtime.start()
    assert runtime.state == RuntimeState.RUNNING
    assert runtime.submit(_packet(1000.0)) is True
    assert runtime.submit(_packet(1001.0, n=110)) is True
    runtime.stop()
    assert runtime.state == RuntimeState.STOPPED
    assert store.list()[1] == 1
    runtime.start()
    runtime.submit(_packet(1010.0, session="S2"))
    runtime.stop()
    assert store.list()[1] == 2


def test_runtime_stop_is_bounded_and_idempotent_for_concurrent_callers(tmp_path):
    """A second shutdown caller waits for the first finalization."""
    train, validation = _benign_rows()
    detector = OperationalDetector()
    detector.fit(train, validation)
    runtime = OperationalRuntime(
        OperationalPipeline(detector=detector, store=OperationalEventStore(tmp_path / "stop.sqlite3")),
        queue_size=2,
    )
    runtime.start()
    assert runtime.submit(_packet(1000.0)) is True
    results: list[list[object]] = []
    errors: list[BaseException] = []

    def stop() -> None:
        try:
            results.append(runtime.stop(timeout=2.0))
        except BaseException as exc:  # pragma: no cover - assertion below reports it
            errors.append(exc)

    first = threading.Thread(target=stop)
    second = threading.Thread(target=stop)
    first.start()
    second.start()
    first.join(timeout=3)
    second.join(timeout=3)
    assert not errors
    assert len(results) == 2
    assert runtime.state == RuntimeState.STOPPED
    assert runtime.stop(timeout=0.1) == results[0]


def test_runtime_queue_backpressure_is_reported_without_unbounded_growth(tmp_path):
    train, validation = _benign_rows()
    detector = OperationalDetector()
    detector.fit(train, validation)
    runtime = OperationalRuntime(
        OperationalPipeline(detector=detector),
        queue_size=1,
    )
    runtime.start()
    try:
        packets = [_packet(1000.0 + i, session=f"PRESSURE-{i}") for i in range(128)]
        accepted = sum(runtime.submit(packet) for packet in packets)
        assert accepted <= len(packets)
        assert runtime.dropped_packets == len(packets) - accepted
        assert runtime.readiness()["queue_capacity"] == 1
        assert runtime.readiness()["dropped_packets"] == runtime.dropped_packets
    finally:
        runtime.stop(timeout=2.0)


def test_runtime_worker_failure_is_visible_and_recoverable(tmp_path):
    train, validation = _benign_rows()
    detector = OperationalDetector()
    detector.fit(train, validation)
    pipeline = OperationalPipeline(detector=detector)
    original_ingest = pipeline.ingest
    failed_once = False

    def fail_once(packet):
        nonlocal failed_once
        if not failed_once:
            failed_once = True
            raise RuntimeError("injected-detector-process-failure")
        return original_ingest(packet)

    pipeline.ingest = fail_once
    runtime = OperationalRuntime(pipeline, queue_size=2)
    runtime.start()
    assert runtime.submit(_packet(1000.0)) is True
    deadline = time.monotonic() + 2.0
    while runtime.state != RuntimeState.FAILED and time.monotonic() < deadline:
        time.sleep(0.01)
    assert runtime.state == RuntimeState.FAILED
    assert "injected-detector-process-failure" in (runtime.readiness()["last_error"] or "")
    runtime.recover()
    assert runtime.state == RuntimeState.RUNNING
    runtime.submit(_packet(1000.0, session="RECOVERED"))
    runtime.stop(timeout=2.0)
    assert runtime.state == RuntimeState.STOPPED


def test_pipeline_persists_idempotent_simulated_operational_event(tmp_path):
    train, validation = _benign_rows()
    detector = OperationalDetector()
    detector.fit(train, validation)
    store = OperationalEventStore(tmp_path / "operational.sqlite3")
    pipeline = OperationalPipeline(detector=detector, store=store)
    pipeline.ingest(_packet(1000.0))
    pipeline.ingest(_packet(1001.0, n=110))
    decisions = pipeline.flush()
    assert len(decisions) == 1
    record = decisions[0].record
    assert record["source_label"] == "LIVE_PACKET_OBSERVATION"
    assert record["action_mode"] == "SIMULATED_OFFLINE"
    assert record["enforcement_status"] == "NOT_AUTHORIZED"
    expected_action = "BLOCK_CONTAIN_PROPOSED" if record["detector"]["anomaly"] else "MONITOR"
    assert record["policy"]["action_proposed"] == expected_action
    assert store.get(decisions[0].event_id) == record
    store.append(record)
    assert store.list()[1] == 1


def test_replay_event_provenance_cannot_be_labeled_as_live(tmp_path):
    train, validation = _benign_rows()
    detector = OperationalDetector()
    detector.fit(train, validation)
    store = OperationalEventStore(tmp_path / "replay.sqlite3")
    pipeline = OperationalPipeline(
        detector=detector,
        store=store,
        extractor=OperationalWindowExtractor(source_label=OPERATIONAL_REPLAY_SOURCE_LABEL),
    )
    pipeline.ingest(_packet(1000.0, session="REPLAY-001"))
    pipeline.ingest(_packet(1001.0, n=110, session="REPLAY-001"))
    record = pipeline.flush()[0].record
    assert record["source_label"] == "OFFLINE_REPLAY"
    assert record["source_provenance"] == "OFFLINE_REPLAY"
    assert store.get(record["event_id"])["source_label"] == "OFFLINE_REPLAY"


def test_store_rejects_replay_live_provenance_mismatch(tmp_path):
    store = OperationalEventStore(tmp_path / "mismatch.sqlite3")
    with pytest.raises(ValueError, match="source_provenance"):
        store.append({
            "event_id": "HN-AISS-OPS-MISMATCH-001",
            "created_at_utc": "2026-12-04T00:00:00+00:00",
            "source_label": "OFFLINE_REPLAY",
            "source_provenance": "ACTUAL_LIVE",
            "action_mode": "SIMULATED_OFFLINE",
            "enforcement_status": "NOT_AUTHORIZED",
        })


def test_fixture_replay_is_idempotent_across_process_restart(tmp_path, capsys):
    """A restart retry may refresh runtime timestamps, but not event identity."""
    from homenet_aiss.operational_v1.cli import main

    db = tmp_path / "restart.sqlite3"
    assert main(["replay", "--db", str(db)]) == 0
    assert main(["replay", "--db", str(db)]) == 0
    items, total = OperationalEventStore(db).list()
    assert total == 1
    assert items[0]["source_label"] == "OFFLINE_REPLAY"
    assert items[0]["source_provenance"] == "OFFLINE_REPLAY"
    capsys.readouterr()


def test_replay_retry_rejects_substantive_event_tampering(tmp_path):
    train, validation = _benign_rows()
    detector = OperationalDetector()
    detector.fit(train, validation)
    store = OperationalEventStore(tmp_path / "tamper.sqlite3")
    pipeline = OperationalPipeline(detector=detector, store=store)
    pipeline.ingest(_packet(1000.0))
    pipeline.ingest(_packet(1001.0, n=110))
    record = pipeline.flush()[0].record
    store.append(record)
    tampered = json.loads(json.dumps(record))
    tampered["detector"]["score"] += 1.0
    with pytest.raises(ValueError, match="different content"):
        store.append(tampered)


def test_uncertain_window_is_excluded_from_inference():
    train, validation = _benign_rows()
    detector = OperationalDetector()
    detector.fit(train, validation)
    pipeline = OperationalPipeline(detector=detector)
    pipeline.ingest(_packet(1000.0))
    pipeline.ingest(_packet(1002.0))
    pipeline.ingest(_packet(1001.0))
    assert pipeline.flush() == []


def test_operational_metrics_are_bounded_and_traceable(tmp_path):
    train, validation = _benign_rows()
    detector = OperationalDetector()
    detector.fit(train, validation)
    store = OperationalEventStore(tmp_path / "metrics.sqlite3")
    pipeline = OperationalPipeline(detector=detector, store=store)
    pipeline.ingest(_packet(1000.0))
    pipeline.ingest(_packet(1001.0, n=110))
    assert len(pipeline.flush()) == 1
    snapshot = pipeline.metrics.snapshot()
    assert snapshot["counters"]["submitted_packets"] == 0
    assert snapshot["counters"]["windows_emitted"] == 1
    assert snapshot["counters"]["complete_windows"] == 1
    assert snapshot["counters"]["database_commits"] == 1
    assert snapshot["last"]["last_successful_processing_timestamp_utc"]
    assert snapshot["latency"]["detector"]["count"] == 1


