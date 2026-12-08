import hashlib
import json

import pytest
from scapy.all import Ether, IP, UDP, wrpcap

from homenet_aiss.ingestion.pcap_replay import replay


def test_replay_preserves_source_and_is_deterministic(tmp_path):
    packet = Ether(src='02:00:00:00:00:01', dst='02:00:00:00:00:02') / IP(src='192.0.2.1', dst='192.0.2.2') / UDP(sport=1234, dport=53)
    packet.time = 1700000000.25
    pcap = tmp_path / 'test.pcap'
    wrpcap(str(pcap), [packet])
    first, second = tmp_path / 'first.jsonl', tmp_path / 'second.jsonl'
    assert replay(pcap, first) == replay(pcap, second) == 1
    assert first.read_bytes() == second.read_bytes()
    event = json.loads(first.read_text())
    assert event['mode'] == 'PCAP_REPLAY' and event['packet_index'] == 0
    assert event['source_sha256'] == hashlib.sha256(pcap.read_bytes()).hexdigest()
    assert event['metadata']['timestamp_utc'] == '2023-11-14T22:13:20.250000+00:00'
    assert event['metadata']['src_ip'] == '192.0.2.1' and event['metadata']['protocol'] == 'UDP'
    assert event['model_inference'] == 'NOT_PERFORMED'
    with pytest.raises(FileExistsError):
        replay(pcap, first)
    with pytest.raises(FileNotFoundError):
        replay(tmp_path / 'missing.pcap', tmp_path / 'out.jsonl')


def test_invalid_pcap_does_not_create_output(tmp_path):
    bad = tmp_path / 'bad.pcap'
    bad.write_bytes(b'not a pcap')
    output = tmp_path / 'out.jsonl'
    with pytest.raises(Exception):
        replay(bad, output)
    assert not output.exists()
