"""Rootless, in-memory transport boundary for future live integration.

This is a protocol/authorization test seam, not an executor and not a live
worker. Production construction is disabled and unauthorized by default.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable


@dataclass(frozen=True)
class DetectionEvent:
    event_id: str
    source_label: str
    qualification_status: str
    vector_sha256: str
    device_name: str
    detector_status: str = "SHADOW_NO_ACTION"


@dataclass(frozen=True)
class ActionRequest:
    action_id: str
    detection_event_id: str
    target: str
    action: str


@dataclass(frozen=True)
class BoundaryReceipt:
    receipt_id: str
    status: str
    reason: str
    object_id: str


class LiveIntegrationBoundary:
    """Idempotent, fail-closed event/action seam with injectable sinks."""

    def __init__(
        self,
        *,
        enabled: bool = False,
        authorized: bool = False,
        event_sink: Callable[[DetectionEvent], None] | None = None,
        action_sink: Callable[[ActionRequest], Any] | None = None,
    ) -> None:
        self.enabled = bool(enabled)
        self.authorized = bool(authorized)
        self.event_sink = event_sink
        self.action_sink = action_sink
        self._events: dict[str, BoundaryReceipt] = {}
        self._actions: dict[str, BoundaryReceipt] = {}

    def publish_detection(self, event: DetectionEvent) -> BoundaryReceipt:
        existing = self._events.get(event.event_id)
        if existing:
            return existing
        if not self.enabled:
            receipt = BoundaryReceipt(f"receipt:{event.event_id}", "REJECTED", "DISABLED", event.event_id)
        elif event.qualification_status != "B6B2_SEMANTIC_QUALIFIED":
            receipt = BoundaryReceipt(f"receipt:{event.event_id}", "REJECTED", "UNQUALIFIED_VECTOR", event.event_id)
        else:
            if self.event_sink is not None:
                self.event_sink(event)
            receipt = BoundaryReceipt(f"receipt:{event.event_id}", "ACCEPTED", "DETECTION_RECORDED", event.event_id)
        self._events[event.event_id] = receipt
        return receipt

    def request_action(self, request: ActionRequest) -> BoundaryReceipt:
        existing = self._actions.get(request.action_id)
        if existing:
            return existing
        if not self.enabled:
            receipt = BoundaryReceipt(f"receipt:{request.action_id}", "REJECTED", "DISABLED", request.action_id)
        elif not self.authorized:
            receipt = BoundaryReceipt(f"receipt:{request.action_id}", "REJECTED", "NOT_AUTHORIZED", request.action_id)
        elif self.action_sink is None:
            receipt = BoundaryReceipt(f"receipt:{request.action_id}", "FAILED", "ACTION_SINK_UNAVAILABLE", request.action_id)
        else:
            try:
                self.action_sink(request)
            except Exception:
                receipt = BoundaryReceipt(f"receipt:{request.action_id}", "FAILED", "ACTION_SINK_FAILURE", request.action_id)
            else:
                receipt = BoundaryReceipt(f"receipt:{request.action_id}", "ACCEPTED", "ACTION_DISPATCHED", request.action_id)
        self._actions[request.action_id] = receipt
        return receipt

    def dashboard_events(self) -> tuple[BoundaryReceipt, ...]:
        """Return immutable receipts suitable for a read-only dashboard feed."""

        return tuple((*self._events.values(), *self._actions.values()))


__all__ = ["ActionRequest", "BoundaryReceipt", "DetectionEvent", "LiveIntegrationBoundary"]
