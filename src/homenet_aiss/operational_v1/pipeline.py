"""Rootless operational inference and simulated decision pipeline."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
from typing import Any

from homenet_aiss.ingestion.packet_types import PacketMetadata
from homenet_aiss.operational_v1.action_boundary import ActionGateway, ActionRequest
from homenet_aiss.operational_v1.contracts import OperationalFeatureVector, OperationalWindowExtractor
from homenet_aiss.operational_v1.detector import OperationalDetector
from homenet_aiss.operational_v1.store import OperationalEventStore
from homenet_aiss.operational_v1.policy import OPERATIONAL_POLICY_VERSION, OperationalRiskPolicy
from homenet_aiss.operational_v1.metrics import OperationalMetrics, monotonic


@dataclass(frozen=True)
class OperationalDecision:
    event_id: str
    record: dict[str, Any]


def _stable_id(vector: OperationalFeatureVector, model_version: str) -> str:
    raw = f"{vector.capture_session_id}|{vector.window_id}|{vector.digest()}|{model_version}"
    return "HN-AISS-OPS-" + hashlib.sha256(raw.encode()).hexdigest()[:24]


class OperationalPipeline:
    """Connect B5 metadata to operational features and a non-enforcing policy."""

    def __init__(
        self,
        *,
        extractor: OperationalWindowExtractor | None = None,
        detector: OperationalDetector | None = None,
        store: OperationalEventStore | None = None,
        action_gateway: ActionGateway | None = None,
        policy: OperationalRiskPolicy | None = None,
        metrics: OperationalMetrics | None = None,
        lifecycle_ledger: Any | None = None,
        action_execution_mode: str = "SIMULATED_OFFLINE",
        action_authorization_reference: str | None = None,
    ) -> None:
        self.extractor = extractor or OperationalWindowExtractor()
        self.detector = detector or OperationalDetector()
        self.store = store
        self.action_gateway = action_gateway or ActionGateway(store=store)
        self.policy = policy or OperationalRiskPolicy()
        self.metrics = metrics or OperationalMetrics()
        self.lifecycle_ledger = lifecycle_ledger
        if action_execution_mode not in {"SIMULATED_OFFLINE", "LAB_EXECUTE"}:
            raise ValueError("unsupported action execution mode")
        if action_execution_mode == "LAB_EXECUTE" and not action_authorization_reference:
            raise ValueError("LAB_EXECUTE requires an action-specific authorization reference")
        self.action_execution_mode = action_execution_mode
        self.action_authorization_reference = action_authorization_reference

    def ingest(self, packet: PacketMetadata) -> list[OperationalDecision]:
        received = monotonic()
        self.metrics.set_last("last_observed_packet_timestamp_utc", packet.timestamp_utc)
        self.metrics.set_last("capture_session_id", packet.capture_session_id)
        decisions = self._evaluate(self.extractor.ingest(packet))
        self.metrics.gauge("active_feature_windows", len(getattr(self.extractor, "_windows", {})))
        self.metrics.observe("metadata_to_window", monotonic() - received)
        self.metrics.set_last("last_processed_timestamp_utc", datetime.now(timezone.utc).isoformat())
        return decisions

    def flush(self) -> list[OperationalDecision]:
        started = monotonic()
        decisions = self._evaluate(self.extractor.flush())
        self.metrics.gauge("active_feature_windows", len(getattr(self.extractor, "_windows", {})))
        self.metrics.observe("metadata_to_window", monotonic() - started)
        return decisions

    def _evaluate(self, vectors: list[OperationalFeatureVector]) -> list[OperationalDecision]:
        decisions: list[OperationalDecision] = []
        for vector in vectors:
            evaluation_started = monotonic()
            self.metrics.increment("windows_emitted")
            self.metrics.increment("complete_windows" if vector.complete else "incomplete_windows")
            if not vector.complete:
                continue
            detector_started = monotonic()
            score = self.detector.score(vector.features)
            self.metrics.observe("detector", monotonic() - detector_started)
            policy_started = monotonic()
            risk = self.policy.evaluate(score=score.score, threshold=score.threshold)
            self.metrics.observe("policy", monotonic() - policy_started)
            action = risk.action_proposed
            event_id = _stable_id(vector, score.model_version)
            action_id = "HN-AISS-ACTION-" + hashlib.sha256(f"{event_id}|{action}".encode()).hexdigest()[:24]
            requested_action = "BLOCK_CONTAIN" if action == "BLOCK_CONTAIN_PROPOSED" else "MONITOR"
            model_provenance_sha256 = self.detector.provenance_digest()
            request_mode = self.action_execution_mode if requested_action == "BLOCK_CONTAIN" else "SIMULATED_OFFLINE"
            action_request = ActionRequest(
                action_id=action_id,
                event_id=event_id,
                device_identity=vector.device_binding,
                source_identity=vector.source_label,
                feature_window_id=vector.window_id,
                action=requested_action,
                execution_mode=request_mode,
                authorization_reference=self.action_authorization_reference if request_mode == "LAB_EXECUTE" else None,
                model_version=score.model_version,
                model_provenance_sha256=model_provenance_sha256,
            )
            action_started = monotonic()
            receipt = self.action_gateway.submit(action_request)
            self.metrics.observe("action_dispatch", monotonic() - action_started)
            self.metrics.increment("action_dispatches")
            now = datetime.now(timezone.utc).isoformat()
            receipt_id = "HN-AISS-OPS-RECEIPT-" + hashlib.sha256(event_id.encode()).hexdigest()[:20]
            record = {
                "event_id": event_id,
                "created_at_utc": now,
                "record_role": "LIVE_OPERATIONAL_V1_EVENT",
                "scientific_evidence_role": "ENGINEERING_DEMO_ONLY",
                "source_label": vector.source_label,
                "source_provenance": "ACTUAL_LIVE" if vector.source_label == "LIVE_PACKET_OBSERVATION" else "OFFLINE_REPLAY",
                "inference_mode": "LIVE_OPERATIONAL_V1",
                "qualification_status": "ENGINEERING_ONLY",
                "feature_vector": vector.as_dict(),
                "feature_digest_sha256": vector.digest(),
                "detector": {
                    "model_schema": score.model_schema,
                    "model_version": score.model_version,
                    "feature_schema": score.feature_schema,
                    "score": score.score,
                    "threshold": score.threshold,
                    "anomaly": score.anomaly,
                    "training_provenance": score.training_provenance,
                },
                "policy": {
                    "policy_version": OPERATIONAL_POLICY_VERSION,
                    "action_proposed": action,
                    "context_source": "OPERATOR_SUPPLIED_NOT_RESEARCH_CONTEXT",
                    "risk_context": {
                        "source": "OPERATOR_SUPPLIED_NOT_RESEARCH_CONTEXT",
                        "risk_level": risk.risk_level,
                        "score_interpretation": risk.score_interpretation,
                        "validated_for_action": risk.validated_for_action,
                    },
                },
                "action_request": asdict(action_request),
                "authorization_reference": action_request.authorization_reference,
                "action_id": action_id,
                "action_mode": action_request.execution_mode,
                "enforcement_status": "AUTHORIZED_EXECUTION" if receipt.execution_mode == "LAB_EXECUTE" else "NOT_AUTHORIZED",
                "action_receipt": {
                    "receipt_id": receipt_id,
                    **receipt.as_dict(),
                    "requested_action": action,
                    "mode": receipt.execution_mode,
                    "message": "Operational proposal was routed through the explicitly configured action boundary.",
                },
            }
            if self.store is not None:
                db_started = monotonic()
                self.store.append(record)
                self.metrics.observe("database_commit", monotonic() - db_started)
                self.metrics.increment("database_commits")
            if self.lifecycle_ledger is not None:
                self._record_lifecycle_stages(event_id=event_id, record=record, recorded_at_utc=now)
            self.metrics.set_last("last_successful_processing_timestamp_utc", now)
            self.metrics.observe("event_end_to_end", monotonic() - evaluation_started)
            decisions.append(OperationalDecision(event_id=event_id, record=record))
        return decisions

    def _record_lifecycle_stages(self, *, event_id: str, record: dict[str, Any], recorded_at_utc: str) -> None:
        """Append idempotent M4 closed-loop stages for one persisted operational decision."""
        stages = (
            ("FEATURE_WINDOW_FINALIZED", {
                "event_id": event_id,
                "window_id": record.get("feature_vector", {}).get("window_id"),
                "feature_digest_sha256": record.get("feature_digest_sha256"),
                "source_label": record.get("source_label"),
            }),
            ("MODEL_SCORED", {
                "event_id": event_id,
                "model_version": record.get("detector", {}).get("model_version"),
                "score": record.get("detector", {}).get("score"),
                "threshold": record.get("detector", {}).get("threshold"),
                "anomaly": record.get("detector", {}).get("anomaly"),
            }),
            ("POLICY_DECIDED", {
                "event_id": event_id,
                "action_proposed": record.get("policy", {}).get("action_proposed"),
                "risk_level": record.get("policy", {}).get("risk_context", {}).get("risk_level"),
                "action_mode": record.get("action_mode"),
            }),
            ("ACTION_DISPATCHED", {
                "event_id": event_id,
                "action_id": record.get("action_id"),
                "receipt_id": record.get("action_receipt", {}).get("receipt_id"),
                "status": record.get("action_receipt", {}).get("status"),
                "execution_mode": record.get("action_mode"),
            }),
            ("PERSISTED", {
                "event_id": event_id,
                "store": "OperationalEventStore" if self.store is not None else "NONE",
            }),
        )
        for index, (stage, payload) in enumerate(stages, start=1):
            stage_id = f"{event_id}:{index:02d}:{stage}"
            if self.lifecycle_ledger.get(stage_id) is not None:
                continue
            self.lifecycle_ledger.append({
                "event_id": stage_id,
                "correlation_id": event_id,
                "stage": stage,
                "recorded_at_utc": recorded_at_utc,
                "payload": payload,
            })
