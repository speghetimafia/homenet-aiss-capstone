"""Rootless tests for the supervised operational service and model gate."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import time

import pytest

from homenet_aiss.operational_v1.contracts import FEATURE_NAMES
from homenet_aiss.operational_v1.detector import OperationalDetector
from homenet_aiss.operational_v1.provisioning import ModelProvisioningError, verify_and_load_model
from homenet_aiss.operational_v1.metric_history import MetricHistoryStore
from homenet_aiss.operator_cli import main
from homenet_aiss.service.operational_api import create_operational_app
from fastapi.testclient import TestClient


def _artifact(tmp_path: Path) -> tuple[Path, Path]:
    rows = [[float(i + j) for j in range(len(FEATURE_NAMES))] for i in range(8)]
    detector = OperationalDetector()
    detector.fit(rows[:4], rows[4:], dataset_id="TEST_TRUSTED_BENIGN")
    artifact = tmp_path / "model.joblib"
    manifest = detector.save(artifact)
    manifest_path = tmp_path / "model-manifest.json"
    manifest_path.write_text(json.dumps(manifest, sort_keys=True) + "\n", encoding="utf-8")
    return artifact, manifest_path


def test_verified_model_requires_digest_schema_and_provenance(tmp_path):
    artifact, manifest = _artifact(tmp_path)
    verified = verify_and_load_model(artifact, manifest_path=manifest)
    assert verified.detector.ready
    assert verified.manifest["feature_schema"].startswith("LIVE_OPERATIONAL_V1_FEATURES_")
    tampered = json.loads(manifest.read_text())
    tampered["artifact_sha256"] = "0" * 64
    manifest.write_text(json.dumps(tampered), encoding="utf-8")
    with pytest.raises(ModelProvisioningError, match="digest mismatch"):
        verify_and_load_model(artifact, manifest_path=manifest)


def test_operator_lifecycle_is_real_and_restartable(tmp_path, capsys):
    artifact, manifest = _artifact(tmp_path)
    runtime = tmp_path / "runtime"
    db = tmp_path / "events.sqlite3"
    args = ["start", "--mode", "operational-replay", "--runtime-dir", str(runtime),
            "--db", str(db), "--model", str(artifact), "--manifest", str(manifest)]
    try:
        assert main(args) == 0
        time.sleep(1.2)
        assert MetricHistoryStore(runtime / "metrics_history.sqlite3").health()["sample_count"] > 0
        assert main(["status", "--runtime-dir", str(runtime)]) == 0
        assert main(["health", "--runtime-dir", str(runtime), "--db", str(db)]) == 0
        assert main(["restart", "--runtime-dir", str(runtime)]) == 0
        assert main(["stop", "--runtime-dir", str(runtime)]) == 0
        assert main(["status", "--runtime-dir", str(runtime)]) == 1
    finally:
        main(["stop", "--runtime-dir", str(runtime)])
    capsys.readouterr()


def test_start_refuses_missing_model_and_live_without_authorization(tmp_path, capsys):
    runtime = tmp_path / "runtime"
    assert main(["start", "--mode", "operational-replay", "--runtime-dir", str(runtime),
                 "--db", str(tmp_path / "events.sqlite3")]) == 1
    artifact, manifest = _artifact(tmp_path)
    assert main(["start", "--mode", "passive-live", "--runtime-dir", str(runtime),
                 "--db", str(tmp_path / "events.sqlite3"), "--model", str(artifact),
                 "--manifest", str(manifest), "--interface", "lo"]) == 1
    assert not (runtime / "service.owner.json").exists()
    capsys.readouterr()


def test_stale_owner_recovery_does_not_signal_foreign_process(tmp_path):
    runtime = tmp_path / "runtime"
    runtime.mkdir()
    foreign = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(10)"])
    try:
        owner = {
            "pid": foreign.pid, "starttime": "not-the-foreign-process", "token": "x",
            "mode": "operational-replay", "runtime_dir": str(runtime),
            "db": str(tmp_path / "db.sqlite3"), "model": None, "manifest": None,
            "interface": None, "bpf_filter": None, "authorization": None,
            "duration": None, "port": None, "command": ["foreign"],
        }
        (runtime / "service.owner.json").write_text(json.dumps(owner), encoding="utf-8")
        assert main(["recovery", "--runtime-dir", str(runtime)]) == 0
        assert foreign.poll() is None
        assert not (runtime / "service.owner.json").exists()
    finally:
        foreign.terminate()
        foreign.wait(timeout=5)


def test_operational_api_reports_supervised_runtime_state(tmp_path):
    (tmp_path / "service-state.json").write_text(json.dumps({
        "state": "RUNNING", "mode": "operational-replay", "model_status": "READY",
        "source_provenance": "REPLAY", "capture_state": "READY",
        "model_schema": "LIVE_OPERATIONAL_V1_IF_MODEL_2026-12-04",
        "model_version": "LIVE_OPERATIONAL_V1_IF_001",
        "feature_schema": "LIVE_OPERATIONAL_V1_FEATURES_2026-12-04",
        "runtime": {"submitted_packets": 4, "processed_packets": 4, "dropped_packets": 0},
    }), encoding="utf-8")
    health = TestClient(create_operational_app(tmp_path)).get("/v1/operational/health")
    assert health.status_code == 200
    payload = health.json()
    assert payload["schema"] == "HOMENET_AISS_OPERATIONAL_HEALTH_V1"
    assert payload["runtime_state"] == "RUNNING"
    assert payload["model_status"] == "READY"
    assert payload["source_provenance"] == "REPLAY"
    assert payload["packet_counts"]["processed"] == 4


def test_operational_api_reports_persisted_metrics_and_unknown_kernel_values(tmp_path):
    (tmp_path / "service-state.json").write_text(json.dumps({
        "state": "RUNNING", "mode": "passive-live", "model_status": "READY",
        "source_provenance": "ACTUAL_LIVE", "capture_state": "RUNNING",
        "runtime": {"queue_depth": 2},
    }), encoding="utf-8")
    (tmp_path / "metrics.json").write_text(json.dumps({
        "schema": "HOMENET_AISS_OPERATIONAL_METRICS_V1",
        "counters": {"submitted_packets": 9, "processed_packets": 8,
                      "application_queue_drops": 1, "parse_errors": 0},
        "gauges": {"queue_depth": 2, "queue_high_water": 4},
        "last": {"kernel_packets": "UNKNOWN", "kernel_drops": "UNKNOWN",
                 "capture_socket_ready": True},
    }), encoding="utf-8")
    payload = TestClient(create_operational_app(tmp_path)).get("/v1/operational/health").json()
    assert payload["source_provenance"] == "ACTUAL_LIVE"
    assert payload["packet_counts"] == {
        "submitted": 9, "processed": 8, "application_drops": 1,
        "parse_errors": 0, "kernel_packets": "UNKNOWN", "kernel_drops": "UNKNOWN",
    }
    assert payload["queue_high_water"] == 4
    assert payload["metrics"]["last"]["capture_socket_ready"] is True


def test_operational_replay_feeder_persists_events_history_and_lifecycle(tmp_path):
    artifact, manifest = _artifact(tmp_path)
    runtime = tmp_path / "runtime"
    db = runtime / "operational_events.sqlite3"
    replay_file = tmp_path / "replay.jsonl"
    packets = [
        {
            "capture_session_id": "REPLAY-REG-001",
            "timestamp_utc": f"2026-12-05T00:00:0{idx}+00:00",
            "interface": "PCAP_REPLAY",
            "src_mac": "02:00:00:00:00:01",
            "dst_mac": "02:00:00:00:00:02",
            "src_ip": "10.250.42.10",
            "dst_ip": "10.250.42.20",
            "ip_version": 4,
            "protocol": "ICMP",
            "packet_length": 98,
        }
        for idx in range(4)
    ]
    replay_file.write_text("\n".join(json.dumps(item) for item in packets) + "\n", encoding="utf-8")
    args = [
        "start", "--mode", "operational-replay",
        "--runtime-dir", str(runtime),
        "--db", str(db),
        "--model", str(artifact),
        "--manifest", str(manifest),
        "--replay-input", str(replay_file),
        "--replay-interval-ms", "10",
    ]
    try:
        assert main(args) == 0
        deadline = time.monotonic() + 5.0
        client = TestClient(create_operational_app(runtime))
        events = {"total_count": 0}
        while time.monotonic() < deadline:
            events = client.get("/v1/operational/events").json()
            if events["total_count"] >= 1:
                break
            time.sleep(0.1)
        assert events["total_count"] >= 1
        assert events["source_label"] == "OFFLINE_REPLAY"
        assert events["source_provenance"] == "OFFLINE_REPLAY"
        item = events["items"][0]
        assert isinstance(item["detector"]["score"], float)
        assert isinstance(item["detector"]["threshold"], float)
        assert item["action_mode"] == "SIMULATED_OFFLINE"
        assert item["enforcement_status"] == "NOT_AUTHORIZED"

        health = client.get("/v1/operational/health").json()
        assert health["runtime_state"] == "RUNNING"
        assert health["source_provenance"] == "OFFLINE_REPLAY"
        assert health["model_status"] == "READY"
        assert health["detector"]["score"] == item["detector"]["score"]

        actions = client.get("/v1/operational/actions").json()
        assert actions["total_count"] >= 1
        lifecycle = client.get("/v1/operational/lifecycle").json()
        assert {row["stage"] for row in lifecycle["items"]} >= {
            "FEATURE_WINDOW_FINALIZED", "MODEL_SCORED", "POLICY_DECIDED", "ACTION_DISPATCHED", "PERSISTED"
        }
        time.sleep(1.1)
        history = client.get("/v1/operational/metrics/history?window_seconds=300").json()
        assert history["status"] == "ACTIVE"
        assert history["source_provenance"] == "OFFLINE_REPLAY"
    finally:
        assert main(["stop", "--runtime-dir", str(runtime)]) == 0
    stopped_health = TestClient(create_operational_app(runtime)).get("/v1/operational/health").json()
    assert stopped_health["runtime_state"] == "STOPPED"
    assert stopped_health["model_version"] == "LIVE_OPERATIONAL_V1_IF_001"
    assert stopped_health["source_provenance"] == "OFFLINE_REPLAY"


def test_operational_replay_refuses_missing_replay_input(tmp_path, capsys):
    artifact, manifest = _artifact(tmp_path)
    runtime = tmp_path / "runtime"
    assert main([
        "start", "--mode", "operational-replay",
        "--runtime-dir", str(runtime),
        "--db", str(runtime / "operational_events.sqlite3"),
        "--model", str(artifact),
        "--manifest", str(manifest),
        "--replay-input", str(tmp_path / "missing.pcap"),
    ]) == 1
    assert not (runtime / "service.owner.json").exists()
    capsys.readouterr()
