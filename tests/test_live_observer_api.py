"""Read-only B5 observation: no privileged capture or traffic."""
import json
import os
from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient
from scapy.layers.inet import IP, ICMP
from scapy.layers.l2 import Ether

from homenet_aiss.ingestion.sniffer import LiveSniffer
from homenet_aiss.service.api import create_app
from homenet_aiss.service.config import ApplicationConfig
from homenet_aiss.service.decision_service import DecisionService
from homenet_aiss.service.event_store import SQLiteEventStore
from homenet_aiss.service.live_observer import snapshot


class FakeSniffer:
    def __init__(self, **kwargs): pass
    def start(self): pass
    def stop(self): pass


def client(tmp_path):
    config = ApplicationConfig(runtime_dir=tmp_path, db_path=tmp_path / 'events.sqlite3')
    service = DecisionService(config=config, event_store=SQLiteEventStore(config.db_path))
    return TestClient(create_app(service))


def test_rootless_capture_log_visible_and_no_inference(tmp_path, monkeypatch):
    monkeypatch.setenv('HOME', str(tmp_path))
    root = tmp_path / 'evidence'
    root.mkdir(mode=0o700)
    monkeypatch.setenv('HOMENET_AISS_OBSERVER_ROOT', str(root))
    monkeypatch.setenv('HOMENET_AISS_OBSERVER_FILE', 'capture.jsonl')
    c = client(tmp_path)
    assert c.get('/v1/lab/observation').json()['status'] == 'NOT_AVAILABLE'
    sniffer = LiveSniffer(interface='ha-o0', output_log_path=root / 'capture.jsonl',
                          capture_session_id='test-observer', sniffer_factory=FakeSniffer)
    sniffer.start()
    sniffer._packet_callback(Ether(src='02:00:00:00:00:01', dst='02:00:00:00:00:02') / IP(src='10.250.42.10', dst='10.250.42.20') / ICMP())
    sniffer._queue.join()
    data = c.get('/v1/lab/observation?path=/etc/passwd').json()
    assert data['source'] == 'LIVE_PACKET_OBSERVATION' and data['status'] == 'ACTIVE'
    assert data['inference'] == 'NOT_PERFORMED' and data['packet_count'] == 1
    assert data['packets'][0]['src_ip'] == '10.250.42.10'
    assert data['devices'][0]['mac'] == '02:00:00:00:00:01'
    assert 'scores' not in data and data['timestamp_basis'] == 'B5_PROCESSING_TIME'
    sniffer.stop()
    assert c.get('/v1/lab/observation').json()['status'] == 'STOPPED'
    assert c.get('/v1/lab/observation').json()['packet_count'] == 1
    assert 'LIVE_PACKET_OBSERVATION' in c.get('/').text


def test_stale_malformed_and_path_safety(tmp_path, monkeypatch):
    monkeypatch.setenv('HOME', str(tmp_path))
    root = tmp_path / 'evidence'; root.mkdir(mode=0o700)
    path = root / 'capture.jsonl'
    sniffer = LiveSniffer(interface='ha-o0', output_log_path=path, capture_session_id='s', sniffer_factory=FakeSniffer)
    sniffer.start()
    future = datetime.now(timezone.utc) + timedelta(seconds=30)
    assert snapshot(str(root), path.name, now=future)['status'] == 'STALE'
    assert snapshot(str(root), '../capture.jsonl')['status'] == 'ERROR'
    (root / 'link.jsonl').symlink_to(path)
    assert snapshot(str(root), 'link.jsonl')['status'] == 'ERROR'
    path.write_text('{broken}\n')
    assert snapshot(str(root), path.name)['status'] == 'ERROR'
    sniffer.stop()


def test_rejects_untrusted_or_oversize_files(tmp_path, monkeypatch):
    monkeypatch.setenv('HOME', str(tmp_path))
    root = tmp_path / 'evidence'; root.mkdir(mode=0o700)
    path = root / 'capture.jsonl'; path.write_bytes(b'x' * (4 * 1024 * 1024 + 1))
    assert snapshot(str(root), path.name)['status'] == 'ERROR'
    path.write_text('{}\n'); os.chmod(root, 0o777)
    assert snapshot(str(root), path.name)['status'] == 'ERROR'
