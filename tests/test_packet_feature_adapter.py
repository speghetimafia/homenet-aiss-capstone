from __future__ import annotations

import math

import pytest

from homenet_aiss.core.errors import AdapterInputError, SemanticCompatibilityError
from homenet_aiss.ingestion.packet_feature_adapter import (
    B6B2_PACKET_ADAPTER_VERSION,
    ENGINEERING_UNQUALIFIED,
    PacketFeatureAdapter,
    STRICT_CANONICAL,
    UNRESOLVED_SEMANTICS,
    frozen_schema_sha256,
)
from homenet_aiss.ingestion.packet_types import PacketMetadata


def packet(*, timestamp: str = "2026-01-01T00:00:00+00:00", protocol: str = "ICMP", **kwargs):
    values = dict(
        capture_session_id="capture-test-1",
        timestamp_utc=timestamp,
        interface="lab0",
        src_mac="aa:bb:cc:dd:ee:01",
        dst_mac="aa:bb:cc:dd:ee:02",
        src_ip="10.250.42.10",
        dst_ip="10.250.42.20",
        ip_version=4,
        protocol=protocol,
        packet_length=64,
    )
    values.update(kwargs)
    return PacketMetadata(**values)


def test_strict_profile_fails_closed_before_canonical_emission():
    adapter = PacketFeatureAdapter(profile=STRICT_CANONICAL)
    adapter.process(packet())
    with pytest.raises(SemanticCompatibilityError, match="unresolved semantics"):
        adapter.feature_vector()


def test_engineering_profile_emits_a_deterministic_unqualified_115_vector():
    events = [
        packet(),
        packet(timestamp="2026-01-01T00:00:00.500000+00:00", packet_length=128),
        packet(
            timestamp="2026-01-01T00:00:01+00:00",
            protocol="UDP",
            src_port=1234,
            dst_port=5678,
            packet_length=96,
        ),
    ]
    left = PacketFeatureAdapter(profile=ENGINEERING_UNQUALIFIED, expected_interface="lab0")
    right = PacketFeatureAdapter(profile=ENGINEERING_UNQUALIFIED, expected_interface="lab0")
    for event in events:
        left.process(event)
        right.process(event)
    first, second = left.record(), right.record()
    assert len(first.vector) == 115
    assert first.vector == second.vector
    assert first.vector_sha256 == second.vector_sha256
    assert first.feature_schema_sha256 == frozen_schema_sha256(first.feature_names)
    assert first.adapter_version == B6B2_PACKET_ADAPTER_VERSION
    assert first.qualification_status == "UNQUALIFIED_SEMANTICS_PENDING"
    assert first.is_qualified is False
    assert set(UNRESOLVED_SEMANTICS).issubset(first.unresolved_semantics)
    assert all(math.isfinite(value) for value in first.vector)


def test_timestamp_and_scope_validation_is_fail_closed():
    adapter = PacketFeatureAdapter(profile=ENGINEERING_UNQUALIFIED, expected_interface="lab0")
    with pytest.raises(AdapterInputError, match="timezone"):
        adapter.process(packet(timestamp="2026-01-01T00:00:00"))
    with pytest.raises(AdapterInputError, match="interface"):
        adapter.process(packet(interface="host0"))
    adapter.process(packet())
    with pytest.raises(AdapterInputError, match="out-of-order"):
        adapter.process(packet(timestamp="2025-12-31T23:59:59+00:00"))


def test_malformed_and_unparsed_packets_never_mutate_feature_state():
    adapter = PacketFeatureAdapter(profile=ENGINEERING_UNQUALIFIED)
    with pytest.raises(AdapterInputError, match="parse-error"):
        adapter.process(packet(parse_status="PARSE_ERROR", error_message="bad frame"))
    assert adapter.packet_count == 0
    with pytest.raises(AdapterInputError, match="invalid src_ip"):
        adapter.process(packet(src_ip="not-an-ip"))
    assert adapter.packet_count == 0
    with pytest.raises(AdapterInputError, match="src_mac"):
        adapter.process(packet(src_mac=None))
    assert adapter.packet_count == 0


def test_arp_uses_mac_endpoint_identity_without_fabricating_ports():
    adapter = PacketFeatureAdapter(profile=ENGINEERING_UNQUALIFIED)
    adapter.process(
        packet(
            protocol="ARP",
            ip_version=None,
            src_ip=None,
            dst_ip=None,
            arp_operation="who-has",
            src_port=None,
            dst_port=None,
        )
    )
    record = adapter.record()
    assert record.packet_count == 1
    assert record.source["live_inference_allowed"] is False


def test_empty_and_bounded_windows_are_explicit():
    adapter = PacketFeatureAdapter(profile=ENGINEERING_UNQUALIFIED, max_packets=1)
    with pytest.raises(AdapterInputError, match="empty window"):
        adapter.feature_vector()
    assert adapter.process(packet()) == 1
    with pytest.raises(AdapterInputError, match="packet limit"):
        adapter.process(packet(timestamp="2026-01-01T00:00:01+00:00"))
    adapter.reset()
    with pytest.raises(AdapterInputError, match="empty window"):
        adapter.record()
