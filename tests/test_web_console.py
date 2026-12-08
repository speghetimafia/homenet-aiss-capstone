"""Unit and integration tests for HomeNet-AiSS Web Operations Console & Demo Run API."""

from __future__ import annotations

from pathlib import Path
import json
import sqlite3
import pytest
from fastapi.testclient import TestClient

from homenet_aiss.service.api import create_app
from homenet_aiss.service.config import ApplicationConfig
from homenet_aiss.service.decision_service import DecisionService
from homenet_aiss.service.event_store import SQLiteEventStore


@pytest.fixture
def api_client(tmp_path) -> TestClient:
    db_p = tmp_path / "console_test_events.sqlite3"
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
    return TestClient(app)


def test_get_root_serves_html_console(api_client):
    resp = api_client.get("/")
    assert resp.status_code == 200
    assert "text/html" in resp.headers["content-type"]
    html = resp.text
    assert "HOMENET<span>AiSS</span>" in html
    assert "IoT SECURITY DECISION CONSOLE" in html
    assert "DEVICE IMPORTANCE D" in html
    assert "SIMULATED_OFFLINE" in html
    assert "Danmini_Doorbell" in html


def test_static_assets_served(api_client):
    css_resp = api_client.get("/static/app.css")
    assert css_resp.status_code == 200
    assert "--bg: #0e0e0f" in css_resp.text
    assert "--accent: #e2e240" in css_resp.text

    js_resp = api_client.get("/static/app.js")
    assert js_resp.status_code == 200
    assert "getHealth" in js_resp.text
    assert "runDemo" in js_resp.text


def test_post_demo_run_valid(api_client):
    payload = {
        "ae_seed": 42,
        "context_preset": "CTX_HIGH",
        "policy": "all",
        "row_index": 0,
        "persist": True,
    }
    resp = api_client.post("/v1/demo/run", json=payload)
    assert resp.status_code == 200
    data = resp.json()
    assert data["persisted"] is True
    assert data["event_id"] is not None
    assert data["event_id"].startswith("HN-AISS-DEMO-")
    assert data["decision_record"]["device_name"] == "Danmini_Doorbell"
    assert data["decision_record"]["source_identifier"] == "FIXTURE-DEMO-DANMINI-10-20260818:row:0"
    assert data["decision_record"]["context"]["composite_risk_r"] == 2
    assert data["decision_record"]["final_action"] == "MONITOR"


def test_post_demo_run_out_of_bounds_fails(api_client):
    payload = {
        "row_index": 100,  # Only 10 rows in sample
    }
    resp = api_client.post("/v1/demo/run", json=payload)
    assert resp.status_code == 422


def test_post_demo_run_mismatched_device_fails(api_client):
    payload = {
        "device_name": "Ecobee_Thermostat",
        "row_index": 0,
    }
    resp = api_client.post("/v1/demo/run", json=payload)
    assert resp.status_code == 422


def test_web_console_content_safeguards():
    static_dir = Path("src/homenet_aiss/service/static")
    html_content = (static_dir / "index.html").read_text()
    js_content = (static_dir / "app.js").read_text()
    css_content = (static_dir / "app.css").read_text()
    doc_content = Path("docs/web-console.md").read_text()

    combined = f"{html_content}\n{js_content}\n{css_content}"

    # Verify no SentinelTrack, Supabase, or fake tracking semantics remain
    assert "SentinelTrack" not in combined
    assert "Supabase" not in combined
    assert "fake_gps" not in combined
    assert "battery" not in combined
    assert "coordinates" not in combined
    assert "⚠️" not in combined

    # Verify zero innerHTML in app.js
    assert "innerHTML" not in js_content

    # Verify terminology safeguards
    assert "DEVICE IMPORTANCE D" in html_content
    assert "prevented a false disruption" not in combined
    assert "prevented a false positive" not in combined
    assert "vlan" not in combined.lower()
    assert "quarantine" not in combined.lower()

    # Verify docs polling terminology
    assert "Real-time summary" not in doc_content
    assert "WebSocket" not in doc_content
    assert "SSE" not in doc_content or "not mislabeled as SSE" in doc_content or "not sse" in doc_content.lower() or "not imply sse" in doc_content.lower()
    assert "POLL 3s" in html_content or "POLL 3s" in js_content


def test_policy_simulation_has_no_fabricated_scores(api_client):
    response = api_client.post('/v1/demo/policy-simulation', json={
        'if_decision': 1, 'ae_decision': 0, 'vulnerability': 1, 'importance': 1})
    assert response.status_code == 200
    data = response.json()
    assert data['mode'] == 'POLICY_SIMULATION'
    assert data['model_scores'] is None
    assert data['persisted'] is False
    assert data['policy_decisions'] == {'P0': 'BLOCK_CONTAIN', 'P1': 'BLOCK_CONTAIN', 'P2': 'RATE_LIMIT'}
    assert api_client.post('/v1/demo/policy-simulation', json={
        'if_decision': 2, 'ae_decision': 0, 'vulnerability': 1, 'importance': 1}).status_code == 422


def test_stage_history_api_filters_and_pages(api_client):
    response = api_client.post('/v1/demo/run', json={'row_index': 0, 'persist': True})
    assert response.status_code == 200
    correlation = response.json()['event_id']
    stages = api_client.get('/v1/stages', params={'correlation_id': correlation, 'limit': 2, 'offset': 2})
    assert stages.status_code == 200
    assert stages.json()['total_count'] == 6
    assert [s['stage'] for s in stages.json()['items']] == ['DETECTION', 'POLICY_DECISION']
    assert api_client.get('/v1/stages', params={'stage': 'ACTION_EXECUTED'}).status_code == 400


def test_policy_simulation_durable_idempotent_and_separate(api_client):
    payload = {'if_decision': 1, 'ae_decision': 0, 'vulnerability': 1, 'importance': 1,
               'persist': True, 'idempotency_key': 'repeat-1'}
    first = api_client.post('/v1/demo/policy-simulation', json=payload)
    assert first.status_code == 200
    record = first.json()
    assert record['persisted'] is True and record['model_scores'] is None
    assert record['mode'] == 'POLICY_SIMULATION'
    assert api_client.post('/v1/demo/policy-simulation', json=payload).json() == record
    assert api_client.post('/v1/demo/policy-simulation', json={**payload, 'importance': 0}).status_code == 400
    page = api_client.get('/v1/demo/policy-simulations', params={'correlation_id': record['correlation_id'], 'limit': 1}).json()
    assert page['total_count'] == 1 and page['items'][0] == record
    assert api_client.get('/v1/events').json()['total_count'] == 0
    assert api_client.get('/v1/stages').json()['total_count'] == 0


def test_operational_event_api_derives_source_provenance_and_never_upgrades_replay(tmp_path):
    db_p = tmp_path / "console_test_events.sqlite3"
    config = ApplicationConfig(runtime_dir=tmp_path, db_path=db_p, server_host="127.0.0.1", server_port=8000)
    service = DecisionService(config=config, event_store=SQLiteEventStore(db_path=db_p))
    client = TestClient(create_app(service=service))
    operational_db = tmp_path / "operational_events.sqlite3"
    record = {
        "event_id": "HN-AISS-OPS-REPLAY-CONSOLE-001",
        "created_at_utc": "2026-12-05T00:00:00+00:00",
        "source_label": "OFFLINE_REPLAY",
        "source_provenance": "ACTUAL_LIVE",  # stale/tampered value must be ignored
        "action_mode": "SIMULATED_OFFLINE",
        "enforcement_status": "NOT_AUTHORIZED",
    }
    with sqlite3.connect(operational_db) as conn:
        conn.execute("INSERT INTO operational_events(event_id, created_at_utc, source_label, record_json) VALUES (?,?,?,?)",
                     (record["event_id"], record["created_at_utc"], record["source_label"], json.dumps(record)))
    response = client.get("/v1/operational/events")
    assert response.status_code == 200
    payload = response.json()
    assert payload["source_label"] == "OFFLINE_REPLAY"
    assert payload["source_provenance"] == "OFFLINE_REPLAY"
    assert payload["items"][0]["source_provenance"] == "OFFLINE_REPLAY"
    detail = client.get(f"/v1/operational/events/{record['event_id']}")
    assert detail.status_code == 200
    assert detail.json()["source_provenance"] == "OFFLINE_REPLAY"


def test_operational_event_api_marks_unrecognized_source_unknown(tmp_path):
    db_p = tmp_path / "console_test_events.sqlite3"
    config = ApplicationConfig(runtime_dir=tmp_path, db_path=db_p, server_host="127.0.0.1", server_port=8000)
    service = DecisionService(config=config, event_store=SQLiteEventStore(db_path=db_p))
    client = TestClient(create_app(service=service))
    operational_db = tmp_path / "operational_events.sqlite3"
    record = {
        "event_id": "HN-AISS-OPS-UNKNOWN-CONSOLE-001",
        "created_at_utc": "2026-12-05T00:00:01+00:00",
        "source_label": "UNRECOGNIZED_SOURCE",
        "source_provenance": "ACTUAL_LIVE",
        "action_mode": "SIMULATED_OFFLINE",
        "enforcement_status": "NOT_AUTHORIZED",
    }
    with sqlite3.connect(operational_db) as conn:
        conn.execute("INSERT INTO operational_events(event_id, created_at_utc, source_label, record_json) VALUES (?,?,?,?)",
                     (record["event_id"], record["created_at_utc"], record["source_label"], json.dumps(record)))
    payload = client.get("/v1/operational/events").json()
    assert payload["source_label"] == "UNRECOGNIZED_SOURCE"
    assert payload["source_provenance"] == "UNKNOWN"
    assert payload["items"][0]["source_provenance"] == "UNKNOWN"


def test_invalid_request_creates_sanitized_failure(api_client):
    response = api_client.post('/v1/demo/run', json={'row_index': 999})
    assert response.status_code == 422
    failures = api_client.get('/v1/failures').json()
    assert failures['total_count'] == 1
    failure = failures['items'][0]
    assert failure['status'] == 'FAILED' and failure['last_confirmed_stage'] == 'NONE'
    assert failure['failure_stage'] == 'REQUEST_VALIDATION'
    assert 'traceback' not in str(failure).lower()
