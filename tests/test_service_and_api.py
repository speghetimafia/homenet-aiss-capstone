"""Comprehensive unit, integration, persistence, and REST API tests for HomeNet-AiSS Decision Service."""

from __future__ import annotations

import os
from pathlib import Path
import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.data.schema_verifier import SchemaVerifier
from homenet_aiss.demo.artifact_resolver import ArtifactResolver
from homenet_aiss.demo.engine import OfflineDecisionEngine
from homenet_aiss.service.api import create_app
from homenet_aiss.service.config import ApplicationConfig
from homenet_aiss.service.decision_service import DecisionService
from homenet_aiss.service.event_store import SQLiteEventStore
from homenet_aiss.service.schemas import DecisionRequest

VALID_HASH = SchemaVerifier.FROZEN_SCHEMA_HEADER_SHA256


@pytest.fixture
def sample_feature_list() -> list[float]:
    p = Path("fixtures/demo/danmini_validation_sample_10.csv")
    if not p.is_file():
        pytest.skip("Sample CSV fixture not found")
    df = pd.read_csv(p)
    return df.iloc[0].tolist()


@pytest.fixture
def sample_feature_dict(sample_feature_list) -> dict[str, float]:
    names = GovernedContractLoader.FROZEN_115_FEATURE_NAMES
    return dict(zip(names, sample_feature_list))


@pytest.fixture
def isolated_service(tmp_path):
    db_p = tmp_path / "test_events.sqlite3"
    config = ApplicationConfig(
        runtime_dir=tmp_path,
        db_path=db_p,
        server_host="127.0.0.1",
        server_port=8000,
        log_level="DEBUG",
    )
    store = SQLiteEventStore(db_path=db_p)
    return DecisionService(config=config, event_store=store)


@pytest.fixture
def api_client(isolated_service) -> TestClient:
    app = create_app(service=isolated_service)
    return TestClient(app)


# ============================================================================
# 1. FEATURE SCHEMA & NUMERIC SAFETY TESTS
# ============================================================================


def test_list_with_correct_schema_hash_passes(sample_feature_list):
    req = DecisionRequest(
        device_name="Danmini_Doorbell",
        features=sample_feature_list,
        schema_header_sha256=VALID_HASH,
    )
    assert req.schema_header_sha256 == VALID_HASH


def test_list_without_schema_hash_fails(sample_feature_list):
    with pytest.raises(ValueError, match="schema_header_sha256 is required"):
        DecisionRequest(
            device_name="Danmini_Doorbell",
            features=sample_feature_list,
        )


def test_list_with_wrong_schema_hash_fails(sample_feature_list):
    with pytest.raises(ValueError, match="schema_header_sha256 mismatch"):
        DecisionRequest(
            device_name="Danmini_Doorbell",
            features=sample_feature_list,
            schema_header_sha256="wrong_hash_value_12345",
        )


def test_keyed_object_passes_regardless_of_key_insertion_order(sample_feature_dict):
    reversed_dict = dict(reversed(list(sample_feature_dict.items())))
    req = DecisionRequest(
        device_name="Danmini_Doorbell",
        features=reversed_dict,
    )
    assert isinstance(req.features, dict)


def test_keyed_object_missing_one_feature_fails(sample_feature_dict):
    d = dict(sample_feature_dict)
    del d["MI_dir_L5_weight"]
    with pytest.raises(ValueError, match="missing 1 features"):
        DecisionRequest(
            device_name="Danmini_Doorbell",
            features=d,
        )


def test_keyed_object_with_extra_feature_fails(sample_feature_dict):
    d = dict(sample_feature_dict)
    d["extra_unwanted_feature"] = 1.0
    with pytest.raises(ValueError, match="unexpected 1 features"):
        DecisionRequest(
            device_name="Danmini_Doorbell",
            features=d,
        )


def test_keyed_object_with_wrong_schema_hash_fails(sample_feature_dict):
    with pytest.raises(ValueError, match="schema_header_sha256 mismatch"):
        DecisionRequest(
            device_name="Danmini_Doorbell",
            features=sample_feature_dict,
            schema_header_sha256="bad_hash",
        )


def test_string_numeric_feature_rejected(sample_feature_list):
    bad_list = list(sample_feature_list)
    bad_list[0] = "1.23"  # string type
    with pytest.raises(Exception):
        DecisionRequest(
            device_name="Danmini_Doorbell",
            features=bad_list,
            schema_header_sha256=VALID_HASH,
        )


def test_non_finite_feature_rejected(sample_feature_list):
    bad_list = list(sample_feature_list)
    bad_list[0] = float("nan")
    with pytest.raises(ValueError, match="must be a finite number"):
        DecisionRequest(
            device_name="Danmini_Doorbell",
            features=bad_list,
            schema_header_sha256=VALID_HASH,
        )


# ============================================================================
# 2. PERSISTENCE SEMANTICS (persist=true vs persist=false)
# ============================================================================


def test_persist_true_returns_event_id_and_stores_row(isolated_service, sample_feature_list):
    req = DecisionRequest(
        device_name="Danmini_Doorbell",
        features=sample_feature_list,
        schema_header_sha256=VALID_HASH,
        persist=True,
    )
    resp = isolated_service.evaluate_and_record(req)
    assert resp.persisted is True
    assert resp.event_id is not None
    assert resp.event_id.startswith("HN-AISS-DEMO-")
    assert resp.decision_record["event_id"] == resp.event_id
    assert resp.decision_record["record_role"] == "APPLICATION_DEMO_EVENT"

    stored = isolated_service.get_event(resp.event_id)
    assert stored is not None
    assert stored["event_id"] == resp.event_id
    assert stored["action_receipt"]["source_decision_id"] == resp.event_id
    assert stored["action_receipt"]["status"] == "SIMULATED"
    assert stored["action_receipt"]["requested_action"] == stored["final_action"]


def test_persist_false_semantics(isolated_service, sample_feature_list):
    req = DecisionRequest(
        device_name="Danmini_Doorbell",
        features=sample_feature_list,
        schema_header_sha256=VALID_HASH,
        persist=False,
    )
    resp = isolated_service.evaluate_and_record(req)
    assert resp.persisted is False
    assert resp.event_id is None

    # Decision record must not contain persistent event_id or record_role
    assert "event_id" not in resp.decision_record
    assert "record_role" not in resp.decision_record

    # Transient run id must use non-persistent HN-AISS-RUN namespace
    run_id = resp.service_metadata["decision_run_id"]
    assert run_id.startswith("HN-AISS-RUN-")

    # DB must have 0 rows
    assert isolated_service.event_store.count_events() == 0


# ============================================================================
# 3. EVENT STORE INVARIANTS ENFORCEMENT
# ============================================================================


def test_event_store_enforces_required_fields(tmp_path):
    store = SQLiteEventStore(tmp_path / "events.sqlite3")

    # Missing event_id
    with pytest.raises(ValueError, match="valid 'event_id'"):
        store.append_event({"created_at_utc": "2026-08-18T00:00:00Z"})

    # Wrong record_role
    with pytest.raises(ValueError, match="record_role must be 'APPLICATION_DEMO_EVENT'"):
        store.append_event({
            "event_id": "HN-AISS-DEMO-001",
            "created_at_utc": "2026-08-18T00:00:00Z",
            "record_role": "PUBLICATION_EXPERIMENT_EVENT",
        })

    # Missing AE seed
    with pytest.raises(ValueError, match="missing required detector_results.autoencoder.seed"):
        store.append_event({
            "event_id": "HN-AISS-DEMO-002",
            "created_at_utc": "2026-08-18T00:00:00Z",
            "record_role": "APPLICATION_DEMO_EVENT",
            "scientific_evidence_role": "NOT_PUBLICATION_EXPERIMENT_EVIDENCE",
            "mode": "OFFLINE_DEMO",
            "action_mode": "SIMULATED_OFFLINE",
            "device_name": "Danmini_Doorbell",
            "final_action": "MONITOR",
            "schema_version": "1.0.0",
        })


# ============================================================================
# 4. HEALTH & ERROR SANITIZATION TESTS
# ============================================================================


def test_api_health_sanitized_no_db_path(api_client):
    resp = api_client.get("/health")
    assert resp.status_code == 200
    data = resp.json()
    assert "db_path" not in data["persistence"]
    assert data["persistence"]["status"] == "HEALTHY"
    assert data["persistence"]["backend"] == "sqlite"


def test_error_response_contains_no_internal_paths(api_client):
    # Trigger 422
    resp = api_client.post(
        "/v1/decisions",
        json={"device_name": "Invalid_Device", "features": [0.0] * 115, "schema_header_sha256": VALID_HASH},
    )
    assert resp.status_code == 422
    text = resp.text
    assert "/home/" not in text
    assert "Traceback" not in text


# ============================================================================
# 5. CONFIGURATION PRECEDENCE & PORT/HOST VALIDATION
# ============================================================================


def test_config_defaults_to_loopback():
    cfg = ApplicationConfig.resolve()
    assert cfg.server_host == "127.0.0.1"
    assert cfg.server_port == 8000


def test_config_honors_env_variables(monkeypatch):
    monkeypatch.setenv("HOMENET_AISS_SERVER_HOST", "localhost")
    monkeypatch.setenv("HOMENET_AISS_SERVER_PORT", "9000")
    cfg = ApplicationConfig.resolve()
    assert cfg.server_host == "localhost"
    assert cfg.server_port == 9000


def test_config_cli_overrides_env(monkeypatch):
    monkeypatch.setenv("HOMENET_AISS_SERVER_HOST", "localhost")
    monkeypatch.setenv("HOMENET_AISS_SERVER_PORT", "9000")
    cfg = ApplicationConfig.resolve(cli_host="127.0.0.1", cli_port=8080)
    assert cfg.server_host == "127.0.0.1"
    assert cfg.server_port == 8080


def test_config_rejects_non_loopback():
    with pytest.raises(ValueError, match="Non-loopback bind host '0.0.0.0' is rejected"):
        ApplicationConfig.resolve(cli_host="0.0.0.0")


def test_config_rejects_invalid_port():
    with pytest.raises(ValueError, match="Server port must be between 1 and 65535"):
        ApplicationConfig.resolve(cli_port=70000)


def test_config_rejects_invalid_env_port(monkeypatch):
    monkeypatch.setenv("HOMENET_AISS_SERVER_PORT", "invalid_port")
    with pytest.raises(ValueError, match="Invalid HOMENET_AISS_SERVER_PORT"):
        ApplicationConfig.resolve()


# ============================================================================
# 6. EVENT FILTER VALIDATION
# ============================================================================


def test_api_events_filter_validation(api_client, sample_feature_dict):
    # Insert valid event
    api_client.post(
        "/v1/decisions",
        json={"device_name": "Danmini_Doorbell", "features": sample_feature_dict, "persist": True},
    )

    # Valid filters
    resp_dev = api_client.get("/v1/events?device=Danmini_Doorbell")
    assert resp_dev.status_code == 200

    resp_act = api_client.get("/v1/events?final_action=MONITOR")
    assert resp_act.status_code == 200

    # Invalid device filter
    resp_bad_dev = api_client.get("/v1/events?device=Unknown_Device")
    assert resp_bad_dev.status_code == 400

    # Invalid action filter
    resp_bad_act = api_client.get("/v1/events?final_action=INVALID_ACTION")
    assert resp_bad_act.status_code == 400


# ============================================================================
# 7. PARITY, SAFETY & REGRESSION
# ============================================================================


def test_b1_engine_equals_b2_service_parity(isolated_service, sample_feature_list):
    resolver = ArtifactResolver()
    artifacts = resolver.resolve_device("Danmini_Doorbell", ae_seed=42)
    engine = OfflineDecisionEngine(artifacts=artifacts)

    canonical = GovernedContractLoader.FROZEN_115_FEATURE_NAMES
    df = pd.DataFrame([sample_feature_list], columns=canonical)

    engine_records = engine.evaluate(df, v=1, d=1, policy="all")
    e_rec = engine_records[0]

    req = DecisionRequest(
        device_name="Danmini_Doorbell",
        features=sample_feature_list,
        schema_header_sha256=VALID_HASH,
        ae_seed=42,
        context_preset="CTX_HIGH",
        policy="all",
        persist=False,
    )
    service_resp = isolated_service.evaluate_and_record(req)
    s_rec = service_resp.decision_record

    assert e_rec["detector_results"]["isolation_forest"]["score"] == s_rec["detector_results"]["isolation_forest"]["score"]
    assert e_rec["detector_results"]["autoencoder"]["score"] == s_rec["detector_results"]["autoencoder"]["score"]
    assert e_rec["detector_results"]["detector_consensus"]["c"] == s_rec["detector_results"]["detector_consensus"]["c"]
    assert e_rec["policy_decisions"] == s_rec["policy_decisions"]
    assert e_rec["policy_severities"] == s_rec["policy_severities"]
    assert e_rec["final_action"] == s_rec["final_action"]


def test_capabilities_safety_markers(api_client):
    resp = api_client.get("/v1/runtime/capabilities")
    data = resp.json()
    assert data["network_enforcement_available"] is False
    assert data["live_capture_available"] is False
    assert data["action_mode"] == "SIMULATED_OFFLINE"


def test_stage_history_correlation_restart_and_atomic_rollback(isolated_service, sample_feature_list):
    import sqlite3
    from homenet_aiss.service.event_store import SQLiteEventStore

    req = DecisionRequest(device_name="Danmini_Doorbell", features=sample_feature_list,
                          schema_header_sha256=VALID_HASH, persist=True)
    response = isolated_service.evaluate_and_record(req)
    store = isolated_service.event_store
    stages, total = store.list_stages(correlation_id=response.event_id)
    assert total == 6
    assert [item["stage"] for item in stages] == ["INPUT", "VALIDATION", "DETECTION", "POLICY_DECISION", "ACTION_PROPOSED", "ACTION_SIMULATED"]
    assert len({item["event_id"] for item in stages}) == 6
    assert all(item["correlation_id"] == response.event_id for item in stages)
    assert stages[-1]["payload"]["mode"] == "SIMULATED_OFFLINE"
    assert SQLiteEventStore(store.db_path).list_stages(response.event_id)[1] == 6
    assert store.list_stages(response.event_id, stage="DETECTION", limit=1)[1] == 1
    with pytest.raises(ValueError):
        store.append_event(response.decision_record)
    with sqlite3.connect(store.db_path) as conn:
        conn.execute("CREATE TRIGGER fail_stage BEFORE INSERT ON pipeline_stages BEGIN SELECT RAISE(ABORT, 'test failure'); END")
    with pytest.raises(RuntimeError, match="persistence failed"):
        isolated_service.evaluate_and_record(req)
    assert store.count_events() == 1
    assert store.list_stages()[1] == 6


def test_artifact_failure_records_last_stage_without_decision(isolated_service, sample_feature_list, monkeypatch):
    def fail(*args, **kwargs):
        raise RuntimeError('private path must never appear in failure API')
    monkeypatch.setattr(isolated_service, 'get_artifacts', fail)
    req = DecisionRequest(device_name='Danmini_Doorbell', features=sample_feature_list,
                          schema_header_sha256=VALID_HASH, persist=True)
    with pytest.raises(RuntimeError):
        isolated_service.evaluate_and_record(req)
    failures, count = isolated_service.event_store.list_failures()
    assert count == 1 and failures[0]['failure_stage'] == 'ARTIFACT_RESOLUTION'
    assert failures[0]['last_confirmed_stage'] == 'NONE'
    assert 'private path' not in str(failures)
    assert isolated_service.event_store.count_events() == 0


def test_detector_and_action_failures_leave_no_committed_decision(isolated_service, sample_feature_list, monkeypatch):
    import homenet_aiss.service.decision_service as module
    req = DecisionRequest(device_name='Danmini_Doorbell', features=sample_feature_list,
                          schema_header_sha256=VALID_HASH, persist=True)
    original = module.OfflineDecisionEngine.evaluate
    monkeypatch.setattr(module.OfflineDecisionEngine, 'evaluate', lambda *args, **kwargs: (_ for _ in ()).throw(RuntimeError('detector')))
    with pytest.raises(RuntimeError):
        isolated_service.evaluate_and_record(req)
    failure = isolated_service.event_store.list_failures()[0][0]
    assert failure['last_confirmed_stage'] == 'VALIDATION' and failure['failure_stage'] == 'DETECTION_POLICY'
    monkeypatch.setattr(module.OfflineDecisionEngine, 'evaluate', original)
    monkeypatch.setattr(module, 'simulate_action', lambda *args, **kwargs: (_ for _ in ()).throw(RuntimeError('action')))
    with pytest.raises(RuntimeError):
        isolated_service.evaluate_and_record(req)
    failures, total = isolated_service.event_store.list_failures()
    assert total == 2 and failures[0]['failure_stage'] == 'ACTION_SIMULATION'
    assert failures[0]['last_confirmed_stage'] == 'POLICY_DECISION'
    assert isolated_service.event_store.count_events() == 0


def test_unavailable_database_reports_failed_recording_and_recovers(isolated_service, monkeypatch):
    store = isolated_service.event_store
    original = store._get_connection
    monkeypatch.setattr(store, '_get_connection', lambda: (_ for _ in ()).throw(OSError('unavailable')))
    client = TestClient(create_app(service=isolated_service))
    response = client.post('/v1/demo/run', json={'row_index': 999})
    assert response.status_code == 422
    assert response.headers['x-failure-recorded'] == 'false'
    assert client.get('/health').json()['status'] == 'DEGRADED'
    monkeypatch.setattr(store, '_get_connection', original)
    assert client.get('/health').json()['status'] == 'HEALTHY'
    assert store.list_failures()[1] == 0


def test_concurrent_real_demo_requests_commit_independent_traces(isolated_service, sample_feature_list):
    from concurrent.futures import ThreadPoolExecutor
    req = DecisionRequest(device_name='Danmini_Doorbell', features=sample_feature_list,
                          schema_header_sha256=VALID_HASH, persist=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        responses = list(pool.map(lambda _: isolated_service.evaluate_and_record(req), range(4)))
    ids = {response.event_id for response in responses}
    assert len(ids) == 4
    assert isolated_service.event_store.count_events() == 4
    for event_id in ids:
        assert isolated_service.event_store.list_stages(event_id)[1] == 6
