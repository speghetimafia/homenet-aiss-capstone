"""Application decision service for HomeNet-AiSS demonstration runtime."""

from __future__ import annotations

import hashlib
import logging
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.demo.artifact_resolver import (
    ArtifactResolver,
    DeviceRuntimeArtifacts,
    GOVERNED_AE_SEEDS,
    GOVERNED_DEVICES,
)
from homenet_aiss.demo.engine import OfflineDecisionEngine
from homenet_aiss.service.action_simulator import simulate_action
from homenet_aiss.service.config import ApplicationConfig
from homenet_aiss.service.event_store import EventStore, SQLiteEventStore
from homenet_aiss.service.schemas import (
    DecisionRequest,
    DecisionResponse,
    EventListResponse,
    HealthResponse,
    PersistenceHealth,
    RuntimeCapabilities,
)

logger = logging.getLogger(__name__)


def compute_canonical_feature_hash(arr: np.ndarray) -> str:
    """Computes deterministic SHA-256 hash over canonical float64 feature bytes."""
    float64_arr = np.ascontiguousarray(arr, dtype=np.float64)
    return hashlib.sha256(float64_arr.tobytes()).hexdigest()


class DecisionService:
    """Orchestrates request validation, cached artifact resolution, decision execution, and persistence."""

    def __init__(
        self,
        config: ApplicationConfig | None = None,
        event_store: EventStore | None = None,
        artifact_resolver: ArtifactResolver | None = None,
    ) -> None:
        self.config = config or ApplicationConfig.from_env()
        self.event_store = event_store or SQLiteEventStore(self.config.db_path)
        self.artifact_resolver = artifact_resolver or ArtifactResolver()

        self._artifact_cache: dict[tuple[str, int], DeviceRuntimeArtifacts] = {}
        self._cache_lock = threading.Lock()

    def get_artifacts(self, device_name: str, ae_seed: int) -> DeviceRuntimeArtifacts:
        """Retrieves or loads device runtime artifacts with thread-safe process-local caching."""
        cache_key = (device_name, ae_seed)
        with self._cache_lock:
            if cache_key not in self._artifact_cache:
                logger.info("Resolving artifacts for device='%s', ae_seed=%d", device_name, ae_seed)
                artifacts = self.artifact_resolver.resolve_device(device_name, ae_seed)
                self._artifact_cache[cache_key] = artifacts
            return self._artifact_cache[cache_key]

    def evaluate_and_record(self, request: DecisionRequest) -> DecisionResponse:
        """Track failures independently of the atomic successful decision transaction."""
        correlation = f"HN-AISS-DEMO-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:8]}"
        progress = {"last_confirmed_stage": "NONE", "failure_stage": "ARTIFACT_RESOLUTION"}
        try:
            return self._evaluate_and_record(request, correlation, progress)
        except Exception as err:
            recorded = self.record_failure(correlation, progress["last_confirmed_stage"], progress["failure_stage"])
            setattr(err, "correlation_id", correlation)
            setattr(err, "failure_recorded", recorded)
            raise

    def record_failure(self, correlation: str, last_stage: str, failure_stage: str) -> bool:
        record = {"event_id": "HN-AISS-FAIL-" + uuid.uuid4().hex, "correlation_id": correlation,
                  "created_at_utc": datetime.now(timezone.utc).isoformat(), "status": "FAILED",
                  "mode": "OFFLINE_REPLAY", "failure_stage": failure_stage,
                  "last_confirmed_stage": last_stage, "message": "Pipeline failed; no decision was committed."}
        try:
            self.event_store.append_failure(record)
            return True
        except Exception:
            logger.exception("Failure record could not be persisted for correlation %s", correlation)
            return False

    def _evaluate_and_record(self, request: DecisionRequest, correlation: str, progress: dict[str, str]) -> DecisionResponse:
        artifacts = self.get_artifacts(request.device_name, request.ae_seed)
        progress.update(last_confirmed_stage="ARTIFACT_RESOLUTION", failure_stage="VALIDATION")

        # 1. Resolve context scores
        if request.context_preset == "CTX_LOW":
            v_score, d_score = 0, 0
        elif request.context_preset == "CTX_HIGH":
            v_score, d_score = 1, 1
        else:
            v_score = request.vulnerability_context if request.vulnerability_context is not None else 0
            d_score = request.device_criticality if request.device_criticality is not None else 0

        # 2. Format features as DataFrame in exact canonical order
        canonical_names = GovernedContractLoader.FROZEN_115_FEATURE_NAMES
        if isinstance(request.features, list):
            raw_array = np.array(request.features, dtype=np.float64).reshape(1, 115)
        elif isinstance(request.features, dict):
            # Reconstruct list strictly in frozen canonical feature order
            raw_array = np.array([request.features[c] for c in canonical_names], dtype=np.float64).reshape(1, 115)
        else:
            raise TypeError(f"Unsupported features type: {type(request.features).__name__}")

        df_input = pd.DataFrame(raw_array, columns=canonical_names)
        input_hash = compute_canonical_feature_hash(raw_array)

        progress.update(last_confirmed_stage="VALIDATION", failure_stage="DETECTION_POLICY")

        # 3. Evaluate decision via frozen B1 engine
        engine = OfflineDecisionEngine(artifacts=artifacts)
        records = engine.evaluate(
            raw_input=df_input,
            v=v_score,
            d=d_score,
            policy=request.policy,
            context_preset=request.context_preset,
            row_offset=0,
        )
        base_record = records[0]
        progress.update(last_confirmed_stage="POLICY_DECISION", failure_stage="ACTION_SIMULATION")

        now_utc = datetime.now(timezone.utc).isoformat()
        decision_run_id = f"HN-AISS-RUN-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}-{uuid.uuid4().hex[:8]}"

        # 4. Handle persistence semantics
        if request.persist:
            event_id = correlation
            event_record: dict[str, Any] = {
                "event_id": event_id,
                "created_at_utc": now_utc,
                "record_role": "APPLICATION_DEMO_EVENT",
                "scientific_evidence_role": "NOT_PUBLICATION_EXPERIMENT_EVIDENCE",
                "source_identifier": request.source_identifier,
                "canonical_input_hash": input_hash,
                "canonical_input_hash_algo": "SHA256",
                "canonical_input_serialization": "FLOAT64_C_ORDER_FROZEN_115_SCHEMA_V1",
                **base_record,
                "action_receipt": simulate_action(event_id, request.device_name, base_record["final_action"]),
            }
            progress.update(last_confirmed_stage="ACTION_SIMULATED", failure_stage="PERSISTENCE")
            try:
                self.event_store.append_event(event_record)
                logger.info("Persisted demo event '%s' (action=%s)", event_id, base_record["final_action"])
            except Exception as err:
                logger.error("Failed to persist event '%s': %s", event_id, err)
                raise RuntimeError(f"Event persistence failed: {err}") from err

            return DecisionResponse(
                event_id=event_id,
                persisted=True,
                decision_record=event_record,
                service_metadata={
                    "mode": "OFFLINE_DEMO",
                    "action_mode": "SIMULATED_OFFLINE",
                    "service": "HomeNet-AiSS Decision Service",
                    "decision_run_id": decision_run_id,
                    "evaluated_at_utc": now_utc,
                },
            )
        else:
            # Transient non-persisted decision: do NOT mint or store an event_id in decision_record
            transient_record: dict[str, Any] = {
                "source_identifier": request.source_identifier,
                "canonical_input_hash": input_hash,
                "canonical_input_hash_algo": "SHA256",
                "canonical_input_serialization": "FLOAT64_C_ORDER_FROZEN_115_SCHEMA_V1",
                **base_record,
                "action_receipt": simulate_action(decision_run_id, request.device_name, base_record["final_action"]),
            }
            return DecisionResponse(
                event_id=None,
                persisted=False,
                decision_record=transient_record,
                service_metadata={
                    "mode": "OFFLINE_DEMO",
                    "action_mode": "SIMULATED_OFFLINE",
                    "service": "HomeNet-AiSS Decision Service",
                    "decision_run_id": decision_run_id,
                    "evaluated_at_utc": now_utc,
                },
            )

    def get_event(self, event_id: str) -> dict[str, Any] | None:
        """Retrieves a persisted demonstration event by identifier."""
        return self.event_store.get_event(event_id)

    def list_events(
        self,
        limit: int = 50,
        offset: int = 0,
        device: str | None = None,
        final_action: str | None = None,
    ) -> EventListResponse:
        """Queries stored demonstration events with pagination and filtering."""
        items, total = self.event_store.list_events(
            limit=limit, offset=offset, device=device, final_action=final_action
        )
        return EventListResponse(items=items, total_count=total, limit=limit, offset=offset)

    def get_capabilities(self) -> RuntimeCapabilities:
        """Returns the immutable runtime capabilities specification."""
        return RuntimeCapabilities()

    def health(self) -> HealthResponse:
        """Returns sanitized service and persistence health status."""
        p_health = self.event_store.health()
        return HealthResponse(
            status="HEALTHY" if p_health.get("status") == "HEALTHY" else "DEGRADED",
            persistence=PersistenceHealth(
                status=p_health.get("status", "UNHEALTHY"),
                backend=p_health.get("backend", "sqlite"),
                event_count=p_health.get("event_count", 0),
                writable=p_health.get("writable", False),
            ),
        )
