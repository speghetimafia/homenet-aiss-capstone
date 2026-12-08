from __future__ import annotations

import pytest

from homenet_aiss.core.errors import SemanticCompatibilityError
from homenet_aiss.evaluation.live_inference_gate import FrozenInferenceGate
from homenet_aiss.ingestion.packet_feature_adapter import ENGINEERING_UNQUALIFIED, PacketFeatureAdapter
from homenet_aiss.ingestion.packet_types import PacketMetadata
from homenet_aiss.service.live_integration_boundary import (
    ActionRequest,
    DetectionEvent,
    LiveIntegrationBoundary,
)


def _record():
    adapter = PacketFeatureAdapter(profile=ENGINEERING_UNQUALIFIED)
    adapter.process(
        PacketMetadata(
            capture_session_id="boundary",
            timestamp_utc="2026-01-01T00:00:00+00:00",
            interface="fixture0",
            src_mac="aa:bb:cc:dd:ee:01",
            dst_mac="aa:bb:cc:dd:ee:02",
            src_ip="10.0.0.1",
            dst_ip="10.0.0.2",
            ip_version=4,
            protocol="ICMP",
            packet_length=64,
        )
    )
    return adapter.record()


def test_frozen_inference_gate_rejects_unqualified_record_even_when_enabled():
    calls = []
    gate = FrozenInferenceGate(lambda *a, **k: calls.append((a, k)), enabled=True)
    with pytest.raises(SemanticCompatibilityError, match="not canonically qualified"):
        gate.evaluate(_record(), device_name="Danmini_Doorbell", ae_seed=42)
    assert calls == []


def test_boundary_default_rejects_detection_and_action_without_sinks():
    boundary = LiveIntegrationBoundary()
    event = DetectionEvent("d1", "B5_PACKET_METADATA", "UNQUALIFIED_SEMANTICS_PENDING", "hash", "Danmini_Doorbell")
    action = ActionRequest("a1", "d1", "hn-aiss-receiver", "CONTAIN")
    assert boundary.publish_detection(event).reason == "DISABLED"
    assert boundary.request_action(action).reason == "DISABLED"
    assert boundary.dashboard_events()


def test_boundary_rejects_unqualified_event_when_transport_enabled():
    boundary = LiveIntegrationBoundary(enabled=True)
    event = DetectionEvent("d2", "B5_PACKET_METADATA", "UNQUALIFIED_SEMANTICS_PENDING", "hash", "Danmini_Doorbell")
    assert boundary.publish_detection(event).reason == "UNQUALIFIED_VECTOR"


def test_detection_and_action_are_idempotent_and_failure_propagates():
    seen = []
    boundary = LiveIntegrationBoundary(enabled=True, authorized=True, event_sink=seen.append, action_sink=lambda _: (_ for _ in ()).throw(RuntimeError("boom")))
    event = DetectionEvent("d3", "QUALIFIED_FIXTURE", "B6B2_SEMANTIC_QUALIFIED", "hash", "Danmini_Doorbell")
    action = ActionRequest("a3", "d3", "owned-target", "TEST_ONLY")
    first = boundary.publish_detection(event)
    assert first.status == "ACCEPTED" and seen == [event]
    assert boundary.publish_detection(event) == first and seen == [event]
    failed = boundary.request_action(action)
    assert failed.status == "FAILED" and failed.reason == "ACTION_SINK_FAILURE"
    assert boundary.request_action(action) == failed
