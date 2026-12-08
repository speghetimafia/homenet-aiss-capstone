"""Rootless tests for the safe local demonstration launcher."""
from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "homenet-aiss.sh"
def _port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


def _env(tmp_path: Path, port: int) -> dict[str, str]:
    env = os.environ.copy()
    # Governed Track-A artifacts are intentionally external to a source
    # checkout.  Preserve an operator-supplied trusted resource root instead
    # of binding the launcher tests to a developer's filesystem or to the
    # checkout's absent ignored artifacts.
    resource_root = env.get("HOMENET_AISS_RESOURCE_ROOT", str(ROOT))
    env.update({
        # Use the interpreter running pytest; never encode a developer's path.
        "HOMENET_AISS_PYTHON": os.environ.get("HOMENET_AISS_PYTHON", sys.executable),
        "HOMENET_AISS_DEMO_DIR": str(tmp_path / "runtime"),
        "HOMENET_AISS_SERVER_PORT": str(port),
        "HOMENET_AISS_RESOURCE_ROOT": resource_root,
    })
    return env


def _run(args: list[str], env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run([str(SCRIPT), *args], cwd=ROOT, env=env, text=True,
                          capture_output=True, timeout=90)


def test_verify_is_loopback_offline_and_rejects_other_modes(tmp_path):
    env = _env(tmp_path, _port())
    verified = _run(["verify", "--mode", "demo"], env)
    assert verified.returncode == 0, verified.stderr
    assert "OFFLINE_DEMO" in verified.stdout
    blocked = _run(["verify", "--mode", "live"], env)
    assert blocked.returncode != 0
    assert "only offline demo is enabled" in blocked.stderr


def test_up_status_demo_and_down_use_actual_pipeline(tmp_path):
    env = _env(tmp_path, _port())
    started = _run(["up", "--mode", "demo"], env)
    assert started.returncode == 0, started.stderr
    assert "Started offline demo" in started.stdout
    runtime = tmp_path / "runtime"
    try:
        status = _run(["status"], env)
        assert status.returncode == 0, status.stderr
        assert "RUNNING" in status.stdout and "SIMULATED_OFFLINE" in status.stdout
        payload = json.loads((runtime / "last-demo.json").read_text())
        assert payload["persisted"] is True
        event_id = payload["event_id"]
        assert payload["decision_record"]["record_role"] == "APPLICATION_DEMO_EVENT"
        assert payload["decision_record"]["scientific_evidence_role"] == "NOT_PUBLICATION_EXPERIMENT_EVIDENCE"
        assert payload["decision_record"]["manifest_id"] == "HN-AISS-FREEZE-TRACK-A-20260816-001"
        assert payload["decision_record"]["feature_schema_hash"]
        assert payload["decision_record"]["detector_results"]["autoencoder"]["seed"] == 42
        assert payload["decision_record"]["action_receipt"]["status"] == "SIMULATED"
        assert payload["decision_record"]["action_receipt"]["source_decision_id"] == event_id
        base = f"http://127.0.0.1:{env['HOMENET_AISS_SERVER_PORT']}"
        with urllib.request.urlopen(f"{base}/v1/events/{event_id}", timeout=5) as response:
            persisted = json.load(response)
        assert persisted["event_id"] == event_id
        with urllib.request.urlopen(f"{base}/v1/stages?correlation_id={event_id}", timeout=5) as response:
            stages = json.load(response)
        assert stages["total_count"] == 6
        assert stages["items"][-1]["stage"] == "ACTION_SIMULATED"
        health = _run(["health"], env)
        assert health.returncode == 0
        health_payload = json.loads(health.stdout)
        assert health_payload["mode"] == "OFFLINE_DEMO"
        assert health_payload["action_mode"] == "SIMULATED_OFFLINE"
        stopped_once = _run(["down"], env)
        assert stopped_once.returncode == 0, stopped_once.stderr
        restarted = _run(["up", "--mode", "demo"], env)
        assert restarted.returncode == 0, restarted.stderr
        restarted_payload = json.loads((runtime / "last-demo.json").read_text())
        assert restarted_payload["event_id"] != event_id
        assert restarted_payload["persisted"] is True
    finally:
        stopped = _run(["down"], env)
        assert stopped.returncode == 0, stopped.stderr
    assert _run(["status"], env).returncode != 0


def test_stale_owner_is_recovered_without_signalling_foreign_process(tmp_path):
    env = _env(tmp_path, _port())
    runtime = tmp_path / "runtime"
    runtime.mkdir()
    foreign = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(20)"])
    try:
        (runtime / "server.pid").write_text(f"{foreign.pid}\n")
        (runtime / "server.owner").write_text("starttime=1\nport=1\ndb_path=/foreign.sqlite3\n")
        started = _run(["up", "--mode", "demo"], env)
        assert started.returncode == 0, started.stderr
        assert foreign.poll() is None
    finally:
        _run(["down"], env)
        foreign.terminate()
        foreign.wait(timeout=5)


def test_port_conflict_cleans_owned_metadata(tmp_path):
    port = _port()
    env = _env(tmp_path, port)
    holder = subprocess.Popen(
        [sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1"],
        cwd=tmp_path, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        started = _run(["up", "--mode", "demo"], env)
        assert started.returncode != 0
        runtime = tmp_path / "runtime"
        assert not (runtime / "server.pid").exists()
        assert not (runtime / "server.owner").exists()
        assert holder.poll() is None
    finally:
        holder.terminate()
        holder.wait(timeout=5)
