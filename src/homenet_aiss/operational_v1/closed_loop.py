"""Rootless M4 closed-loop orchestration and recovery ledger.

This façade composes the already reviewed observation, operational detector,
policy, typed action gateway, deception evidence and SQLite interfaces. The
default action gateway remains simulated and non-enforcing; any LAB_EXECUTE
executor must be explicitly injected and independently authorized.
"""

from __future__ import annotations

from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import threading
from typing import Any

from homenet_aiss.deception.evidence import DeceptionEvidenceStore
from homenet_aiss.ingestion.packet_types import PacketMetadata
from homenet_aiss.operational_v1.action_boundary import ActionGateway, ActionReceipt, ActionRequest
from homenet_aiss.operational_v1.pipeline import OperationalDecision, OperationalPipeline


CLOSED_LOOP_SCHEMA = "HOMENET_AISS_M4_CLOSED_LOOP_V1_2026-12-04"


class ClosedLoopError(RuntimeError):
    pass


def _utc() -> str:
    return datetime.now(timezone.utc).isoformat()


class LifecycleLedger:
    """Append-only, fsync'd and idempotent lifecycle events."""

    def __init__(self, path: Path | str) -> None:
        self.path = Path(path).resolve()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._events: dict[str, dict[str, Any]] = {}
        self._loaded_size: int = -1
        self._load()

    @staticmethod
    def _canonical(value: dict[str, Any]) -> str:
        return json.dumps(value, sort_keys=True, separators=(",", ":"))

    def _load(self) -> None:
        if not self.path.exists():
            self._loaded_size = -1
            return
        try:
            stat_size = self.path.stat().st_size
            loaded: dict[str, dict[str, Any]] = {}
            for line in self.path.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                record = json.loads(line)
                digest = record.pop("event_digest_sha256", None)
                if digest != hashlib.sha256(self._canonical(record).encode()).hexdigest():
                    raise ClosedLoopError("closed-loop ledger digest mismatch")
                event_id = str(record["event_id"])
                loaded[event_id] = {**record, "event_digest_sha256": digest}
            self._events = loaded
            self._loaded_size = stat_size
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise ClosedLoopError(f"closed-loop ledger is unreadable: {exc}") from exc

    def _sync(self) -> None:
        if not self.path.exists():
            return
        if self.path.stat().st_size != self._loaded_size:
            self._load()

    def append(self, event: dict[str, Any]) -> dict[str, Any]:
        required = ("event_id", "correlation_id", "stage", "recorded_at_utc")
        if any(not event.get(item) for item in required):
            raise ClosedLoopError("lifecycle event is missing required fields")
        body = {"schema": CLOSED_LOOP_SCHEMA, **event}
        digest = hashlib.sha256(self._canonical(body).encode()).hexdigest()
        record = {**body, "event_digest_sha256": digest}
        with self._lock:
            previous = self._events.get(record["event_id"])
            if previous is not None:
                if self._canonical({k: v for k, v in previous.items() if k != "event_digest_sha256"}) != self._canonical(body):
                    raise ClosedLoopError("lifecycle event ID reused with different content")
                return dict(previous)
            with self.path.open("a", encoding="utf-8") as stream:
                stream.write(self._canonical(record) + "\n")
                stream.flush()
                os.fsync(stream.fileno())
            self._events[record["event_id"]] = record
            self._loaded_size = self.path.stat().st_size
            return dict(record)

    def list(self, *, limit: int = 200) -> list[dict[str, Any]]:
        if not 1 <= limit <= 1000:
            raise ValueError("limit must be between 1 and 1000")
        with self._lock:
            self._sync()
            return list(self._events.values())[-limit:]

    def get(self, event_id: str) -> dict[str, Any] | None:
        with self._lock:
            self._sync()
            value = self._events.get(event_id)
            return dict(value) if value else None

    def action_receipt(self, action_id: str) -> ActionReceipt | None:
        """Recover a previously sealed receipt for restart-safe idempotency."""
        if not action_id:
            return None
        with self._lock:
            for event in reversed(tuple(self._events.values())):
                if event.get("stage") != "ACTION_RECEIPT":
                    continue
                payload = event.get("payload")
                if not isinstance(payload, dict) or payload.get("action_id") != action_id:
                    continue
                try:
                    return ActionReceipt(
                        action_id=str(payload["action_id"]),
                        status=str(payload["status"]),
                        effect=str(payload["effect"]),
                        execution_mode=str(payload["execution_mode"]),
                        final_state=str(payload["final_state"]),
                        expires_at_utc=payload.get("expires_at_utc"),
                        history=tuple(str(item) for item in payload.get("history", ())),
                        owner=payload.get("owner"),
                        error=payload.get("error"),
                    )
                except (KeyError, TypeError, ValueError):
                    raise ClosedLoopError("sealed action receipt is malformed") from None
        return None


class ClosedLoopController:
    """Compose packet observation, scoring, policy, action and evidence seams."""

    def __init__(self, *, pipeline: OperationalPipeline, ledger: LifecycleLedger,
                 action_gateway: ActionGateway | None = None) -> None:
        self.pipeline = pipeline
        self.ledger = ledger
        self.action_gateway = action_gateway or pipeline.action_gateway
        self._lock = threading.RLock()
        self._correlation: str | None = None
        self._session_id: str | None = None
        self._sequence = 0
        self._action_receipts: dict[str, ActionReceipt] = {}

    def _correlation_for(self, packet: PacketMetadata) -> str:
        if self._correlation is None or self._session_id != packet.capture_session_id:
            raw = f"{packet.capture_session_id}|{packet.interface}|{packet.timestamp_utc}"
            self._correlation = "HN-AISS-M4-" + hashlib.sha256(raw.encode()).hexdigest()[:20]
            self._session_id = packet.capture_session_id
        return self._correlation

    def _record(self, correlation: str, stage: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        self._sequence += 1
        event_id = f"{correlation}:{self._sequence:06d}:{stage}"
        return self.ledger.append({
            "event_id": event_id,
            "correlation_id": correlation,
            "stage": stage,
            "recorded_at_utc": _utc(),
            "payload": payload or {},
        })

    def observe(self, packet: PacketMetadata) -> list[OperationalDecision]:
        correlation = self._correlation_for(packet)
        self._record(correlation, "OBSERVATION_ACCEPTED", {
            "capture_session_id": packet.capture_session_id,
            "timestamp_utc": packet.timestamp_utc,
            "interface": packet.interface,
            "source_label": self.pipeline.extractor.source_label,
            "source_provenance": "ACTUAL_LIVE" if self.pipeline.extractor.source_label == "LIVE_PACKET_OBSERVATION" else "OFFLINE_REPLAY",
        })
        try:
            decisions = self.pipeline.ingest(packet)
            self._record(correlation, "FEATURE_AND_POLICY_PROCESSED", {
                "decision_count": len(decisions),
                "event_ids": [item.event_id for item in decisions],
                "action_mode": "SIMULATED_OFFLINE",
                "enforcement_status": "NOT_AUTHORIZED",
            })
            self._record_decision_stages(correlation, decisions)
            return decisions
        except Exception as exc:
            self._record(correlation, "FAILED", {"error": f"{type(exc).__name__}: {exc}"})
            raise

    def flush(self) -> list[OperationalDecision]:
        correlation = self._correlation or "HN-AISS-M4-UNBOUND"
        self._record(correlation, "BOUNDED_FLUSH_REQUESTED")
        try:
            decisions = self.pipeline.flush()
            self._record(correlation, "FEATURE_AND_POLICY_PROCESSED", {
                "decision_count": len(decisions),
                "event_ids": [item.event_id for item in decisions],
                "action_mode": "SIMULATED_OFFLINE",
                "enforcement_status": "NOT_AUTHORIZED",
            })
            self._record_decision_stages(correlation, decisions)
            return decisions
        except Exception as exc:
            self._record(correlation, "FAILED", {"error": f"{type(exc).__name__}: {exc}"})
            raise

    def dispatch(self, request: ActionRequest) -> ActionReceipt:
        correlation = self._correlation or request.event_id
        prior = self._action_receipts.get(request.action_id)
        if prior is None:
            prior = self.ledger.action_receipt(request.action_id)
            if prior is not None:
                self._action_receipts[request.action_id] = prior
        if prior is not None:
            self._record(correlation, "ACTION_IDEMPOTENT", {"action_id": request.action_id, **prior.as_dict()})
            return prior
        self._record(correlation, "ACTION_REQUESTED", {"action_id": request.action_id, "action": request.action,
                                                         "execution_mode": request.execution_mode})
        try:
            receipt = self.action_gateway.submit(request)
        except Exception as exc:
            self._record(correlation, "ACTION_FAILED", {"action_id": request.action_id, "error": str(exc)})
            raise
        self._record(correlation, "ACTION_RECEIPT", {"action_id": request.action_id, **receipt.as_dict()})
        self._action_receipts[request.action_id] = receipt
        return receipt

    def _record_decision_stages(self, correlation: str, decisions: list[OperationalDecision]) -> None:
        for decision in decisions:
            record = decision.record
            self._record(correlation, "FEATURE_WINDOW_FINALIZED", {
                "event_id": decision.event_id,
                "window_id": record.get("feature_vector", {}).get("window_id"),
                "feature_digest_sha256": record.get("feature_digest_sha256"),
                "source_label": record.get("source_label"),
            })
            self._record(correlation, "MODEL_SCORED", {
                "event_id": decision.event_id,
                "model_version": record.get("detector", {}).get("model_version"),
                "score": record.get("detector", {}).get("score"),
                "anomaly": record.get("detector", {}).get("anomaly"),
            })
            self._record(correlation, "POLICY_DECIDED", {
                "event_id": decision.event_id,
                "action_proposed": record.get("policy", {}).get("action_proposed"),
                "action_mode": record.get("action_mode"),
            })
            self._record(correlation, "ACTION_DISPATCHED", {
                "event_id": decision.event_id,
                "action_id": record.get("action_id"),
                "status": record.get("action_receipt", {}).get("status"),
                "execution_mode": record.get("action_mode"),
            })
            self._record(correlation, "PERSISTED", {
                "event_id": decision.event_id,
                "store": "OperationalEventStore" if self.pipeline.store is not None else "NONE",
            })

    def rollback(self, request: ActionRequest, *, expired: bool = False) -> ActionReceipt:
        correlation = self._correlation or request.event_id
        self._record(correlation, "ROLLBACK_REQUESTED", {"action_id": request.action_id, "expired": expired})
        try:
            receipt = self.action_gateway.rollback(request, expired=expired)
        except Exception as exc:
            self._record(correlation, "ROLLBACK_FAILED", {"action_id": request.action_id, "error": str(exc)})
            raise
        self._record(correlation, "ROLLBACK_RECEIPT", {"action_id": request.action_id, **receipt.as_dict()})
        return receipt

    def correlate_deception(self, *, event_id: str, interaction_id: str,
                            evidence: DeceptionEvidenceStore) -> dict[str, Any]:
        if self.pipeline.store is None or self.pipeline.store.get(event_id) is None:
            raise ClosedLoopError("cannot correlate deception evidence to an unknown operational event")
        matches, _ = evidence.list(limit=500)
        match = next((item for item in matches if item.get("interaction_id") == interaction_id), None)
        if match is None:
            raise ClosedLoopError("deception interaction is not present in the sealed evidence store")
        if match.get("ground_truth") not in {"UNKNOWN", "BENIGN", "CONFIRMED_ADVERSARIAL", "AMBIGUOUS"}:
            raise ClosedLoopError("deception ground truth is invalid")
        correlation = self._correlation or event_id
        payload = {"event_id": event_id, "interaction_id": interaction_id,
                   "payload_sha256": match.get("payload_sha256"),
                   "ground_truth": match.get("ground_truth"),
                   "evidence_integrity": evidence.health().get("integrity", "UNKNOWN")}
        if payload["evidence_integrity"] != "VERIFIED":
            raise ClosedLoopError("deception evidence integrity is not verified")
        self._record(correlation, "DECEPTION_CORRELATED", payload)
        return payload

    def recover(self) -> dict[str, Any]:
        """Record restart recovery; never auto-applies an action."""
        events = self.ledger.list(limit=1000)
        requested = {item.get("payload", {}).get("action_id") for item in events if item.get("stage") == "ACTION_REQUESTED"}
        completed = {item.get("payload", {}).get("action_id") for item in events if item.get("stage") in {"ACTION_RECEIPT", "ACTION_FAILED"}}
        pending = sorted(item for item in requested - completed if item)
        correlation = self._correlation or "HN-AISS-M4-RECOVERY"
        result = {"status": "RECOVERED" if not pending else "RECOVERY_REQUIRES_OPERATOR_ROLLBACK",
                  "pending_action_ids": pending, "action_mode": "SIMULATED_OFFLINE",
                  "enforcement_status": "NOT_AUTHORIZED"}
        self._record(correlation, "RECOVERED", result)
        return result
