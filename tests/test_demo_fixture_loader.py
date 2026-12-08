"""Unit tests for DemoFixtureLoader and demo fixture provenance enforcement."""

from __future__ import annotations

from pathlib import Path
import pytest
from fastapi.testclient import TestClient

from homenet_aiss.data.schema_verifier import SchemaVerifier
from homenet_aiss.demo.fixture_loader import DemoFixtureLoader
from homenet_aiss.service.api import create_app
from homenet_aiss.service.config import ApplicationConfig
from homenet_aiss.service.decision_service import DecisionService
from homenet_aiss.service.event_store import SQLiteEventStore
from homenet_aiss.service.schemas import DemoRunRequest


def test_fixture_loader_loads_and_verifies_manifest():
    loader = DemoFixtureLoader()
    fixture = loader.load()

    assert fixture.fixture_id == "FIXTURE-DEMO-DANMINI-10-20260818"
    assert fixture.role == "DEMO_ONLY"
    assert fixture.scientific_evidence_role == "NOT_NEW_SCIENTIFIC_EVIDENCE"
    assert fixture.device == "Danmini_Doorbell"
    assert fixture.row_count == 10
    assert fixture.feature_count == 115
    assert fixture.schema_header_sha256 == SchemaVerifier.FROZEN_SCHEMA_HEADER_SHA256
    assert fixture.csv_sha256 == "ddfd6eff94e690a58649c8e9398cfbbd409817a621cb11d1cd26142f8cdc0933"


def test_fixture_loader_get_row_bounds():
    loader = DemoFixtureLoader()
    fixture = loader.load()

    # Valid rows 0 to 9
    for i in range(10):
        row = fixture.get_row(i)
        assert len(row) == 115
        assert all(isinstance(x, (int, float)) for x in row)

    # Invalid rows
    with pytest.raises(ValueError, match="out of bounds"):
        fixture.get_row(10)

    with pytest.raises(ValueError, match="out of bounds"):
        fixture.get_row(-1)


def test_demo_run_request_rejects_non_danmini_device():
    # Valid
    req_valid = DemoRunRequest(device_name="Danmini_Doorbell")
    assert req_valid.device_name == "Danmini_Doorbell"

    req_none = DemoRunRequest(device_name=None)
    assert req_none.device_name is None

    # Invalid
    with pytest.raises(ValueError, match="Built-in demo fixture is for 'Danmini_Doorbell' only"):
        DemoRunRequest(device_name="Ecobee_Thermostat")


def test_api_demo_run_fixture_provenance_and_source_identifier(tmp_path):
    db_p = tmp_path / "fixture_test.sqlite3"
    config = ApplicationConfig(
        runtime_dir=tmp_path,
        db_path=db_p,
        server_host="127.0.0.1",
        server_port=8000,
        log_level="DEBUG",
    )
    store = SQLiteEventStore(db_path=db_p)
    service = DecisionService(config=config, event_store=store)
    app = create_app(service=service)
    client = TestClient(app)

    # Test GET /v1/demo/fixtures
    fixtures_resp = client.get("/v1/demo/fixtures")
    assert fixtures_resp.status_code == 200
    fixtures_data = fixtures_resp.json()
    assert len(fixtures_data) == 1
    assert fixtures_data[0]["fixture_id"] == "FIXTURE-DEMO-DANMINI-10-20260818"
    assert fixtures_data[0]["device"] == "Danmini_Doorbell"

    # Test POST /v1/demo/run with row 3
    resp = client.post(
        "/v1/demo/run",
        json={"row_index": 3, "context_preset": "CTX_LOW", "persist": True},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["persisted"] is True
    rec = data["decision_record"]
    assert rec["device_name"] == "Danmini_Doorbell"
    assert rec["source_identifier"] == "FIXTURE-DEMO-DANMINI-10-20260818:row:3"
    assert rec["record_role"] == "APPLICATION_DEMO_EVENT"
    assert rec["scientific_evidence_role"] == "NOT_PUBLICATION_EXPERIMENT_EVIDENCE"
    assert rec["mode"] == "OFFLINE_DEMO"
    assert rec["action_mode"] == "SIMULATED_OFFLINE"

    # Test POST /v1/demo/run rejecting mismatched device
    bad_dev_resp = client.post(
        "/v1/demo/run",
        json={"device_name": "Samsung_SNH_1011_N_Webcam", "row_index": 0},
    )
    assert bad_dev_resp.status_code == 422


def test_fixture_rejects_modified_manifest_even_when_csv_exists(tmp_path):
    import shutil
    src = Path('fixtures/demo')
    shutil.copytree(src, tmp_path / 'demo')
    manifest = tmp_path / 'demo/fixture-manifest.json'
    manifest.write_text(manifest.read_text() + ' ', encoding='utf-8')
    with pytest.raises(ValueError, match='manifest SHA-256 mismatch'):
        DemoFixtureLoader(tmp_path / 'demo').load()
