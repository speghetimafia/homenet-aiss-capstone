"""Torch-free FastAPI app for the LIVE_OPERATIONAL_V1 rootless runtime.

The historical offline API remains in ``service.api`` and keeps its frozen
artifact behavior.  This app exposes only operational telemetry and therefore
cannot load, score, or mutate frozen IF/AE artifacts.
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
from typing import Any

from fastapi import FastAPI, Query
from fastapi.responses import FileResponse, HTMLResponse

from homenet_aiss.operational_v1.contracts import source_provenance_for_label
from homenet_aiss.operational_v1.store import OperationalEventStore
from homenet_aiss.operational_v1.metric_history import MetricHistoryStore, derive_counter_rates
from homenet_aiss.operational_v1.closed_loop import LifecycleLedger
from homenet_aiss.adaptation.pipeline import AdaptationPipeline
from homenet_aiss.deception.contracts import IsolationContract
from homenet_aiss.deception.evidence import DeceptionEvidenceStore
from homenet_aiss.deception.provider import LoopbackDeceptionProvider


def create_operational_app(
    runtime_dir: Path | str | None = None,
    db_path: Path | str | None = None,
) -> FastAPI:
    resolved_runtime = (
        runtime_dir
        if runtime_dir is not None
        else os.environ.get("HOMENET_AISS_RUNTIME_DIR", "runtime_data/operator")
    )
    root = Path(resolved_runtime).resolve()
    if db_path is not None:
        resolved_db = Path(db_path).resolve()
    elif runtime_dir is None and os.environ.get("HOMENET_AISS_OPERATIONAL_DB"):
        resolved_db = Path(os.environ["HOMENET_AISS_OPERATIONAL_DB"]).resolve()
    else:
        resolved_db = root / "operational_events.sqlite3"
    store = OperationalEventStore(resolved_db)
    metric_history = MetricHistoryStore(root / "metrics_history.sqlite3")
    lifecycle = LifecycleLedger(root / "closed-loop" / "events.jsonl")
    adaptation = AdaptationPipeline(root / "adaptation")
    deception_evidence = DeceptionEvidenceStore(root / "deception")
    # Construction is read-only and does not open sockets. Starting any
    # provider or redirect executor requires a separate operator authorization.
    deception_provider = LoopbackDeceptionProvider(
        isolation=IsolationContract(namespace="rootless-fixture", namespace_inode=2, host_namespace_inode=1),
        evidence=deception_evidence,
    )
    app = FastAPI(
        title="HomeNet-AiSS LIVE_OPERATIONAL_V1 Runtime",
        version="LIVE_OPERATIONAL_V1",
        description="Rootless operational observation telemetry; enforcement is unavailable.",
    )
    static_dir = Path(__file__).resolve().parent / "static"

    def runtime_state() -> dict[str, Any]:
        path = root / "service-state.json"
        try:
            value = json.loads(path.read_text(encoding="utf-8"))
            result = value if isinstance(value, dict) else {}
            try:
                metrics = json.loads((root / "metrics.json").read_text(encoding="utf-8"))
                if isinstance(metrics, dict):
                    result["metrics"] = metrics
            except (OSError, ValueError):
                result.setdefault("metrics", {"status": "UNAVAILABLE"})
            return result
        except (OSError, ValueError):
            return {}
    if static_dir.is_dir():
        from fastapi.staticfiles import StaticFiles

        app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

    @app.get("/", response_class=HTMLResponse, response_model=None, include_in_schema=False)
    def console() -> Any:
        index = static_dir / "index.html"
        return FileResponse(str(index), media_type="text/html") if index.is_file() else HTMLResponse("LIVE_OPERATIONAL_V1")

    @app.get("/health")
    def health() -> dict[str, Any]:
        return {
            **store.health(),
            "status": "HEALTHY",
            "service": "HomeNet-AiSS LIVE_OPERATIONAL_V1 Runtime",
            "mode": "LIVE_OPERATIONAL_V1",
            "action_mode": "SIMULATED_OFFLINE",
        }

    @app.get("/v1/operational/health")
    def operational_health() -> dict[str, Any]:
        state = runtime_state()
        runtime = state.get("runtime") if isinstance(state.get("runtime"), dict) else {}
        capture = state.get("capture") if isinstance(state.get("capture"), dict) else {}
        metrics = state.get("metrics") if isinstance(state.get("metrics"), dict) else {}
        metric_counters = metrics.get("counters") if isinstance(metrics.get("counters"), dict) else {}
        metric_gauges = metrics.get("gauges") if isinstance(metrics.get("gauges"), dict) else {}
        metric_last = metrics.get("last") if isinstance(metrics.get("last"), dict) else {}
        latest_items, _ = store.list(limit=1, offset=0)
        latest_event = latest_items[0] if latest_items else None
        latest_detector = (
            latest_event.get("detector")
            if isinstance(latest_event, dict) and isinstance(latest_event.get("detector"), dict)
            else {}
        )
        latest_policy = (
            latest_event.get("policy")
            if isinstance(latest_event, dict) and isinstance(latest_event.get("policy"), dict)
            else {}
        )
        latest_risk = (
            latest_policy.get("risk_context")
            if isinstance(latest_policy.get("risk_context"), dict)
            else {}
        )
        return {
            "schema": "HOMENET_AISS_OPERATIONAL_HEALTH_V1",
            **store.health(),
            "inference_mode": "LIVE_OPERATIONAL_V1",
            "runtime_state": state.get("state", "STOPPED"),
            "collector_state": state.get("capture_state", "NOT_RUNNING"),
            "extractor_state": "READY_FOR_CALLBACKS" if state.get("state") in {"RUNNING", "STOPPING"} else "NOT_RUNNING",
            "model_status": state.get("model_status", "OPERATOR_ARTIFACT_REQUIRED"),
            "model_schema": state.get("model_schema"),
            "model_version": state.get("model_version"),
            "feature_schema": state.get("feature_schema"),
            "artifact_sha256": state.get("artifact_sha256"),
            "source_provenance": state.get("source_provenance", "UNKNOWN"),
            "capture_interface": state.get("capture_interface"),
            "capture_filter": state.get("capture_filter"),
            "packet_counts": {
                "submitted": metric_counters.get("submitted_packets", runtime.get("submitted_packets", capture.get("observed_packet_count"))),
                "processed": metric_counters.get("processed_packets", runtime.get("processed_packets", capture.get("observed_packet_count"))),
                "application_drops": metric_counters.get("application_queue_drops", runtime.get("dropped_packets", capture.get("ingestion_queue_drop_count"))),
                "parse_errors": metric_counters.get("parse_errors", "UNKNOWN"),
                "kernel_packets": metric_last.get("kernel_packets", "UNKNOWN"),
                "kernel_drops": metric_last.get("kernel_drops", "UNKNOWN"),
            },
            "active_feature_windows": metric_gauges.get("active_feature_windows", "UNKNOWN"),
            "metrics": metrics or {"status": "UNAVAILABLE"},
            "queue_depth": metric_gauges.get("queue_depth", runtime.get("queue_depth", "UNKNOWN")),
            "queue_high_water": metric_gauges.get("queue_high_water", "UNKNOWN"),
            "last_observed_packet_timestamp_utc": metric_last.get("last_observed_packet_timestamp_utc"),
            "last_processed_timestamp_utc": metric_last.get("last_processed_timestamp_utc"),
            "last_successful_processing_timestamp_utc": metric_last.get("last_successful_processing_timestamp_utc"),
            "detector": {
                "score": latest_detector.get("score"),
                "threshold": latest_detector.get("threshold"),
                "anomaly": latest_detector.get("anomaly"),
                "model_version": latest_detector.get("model_version"),
            },
            "policy": {
                "risk": latest_risk.get("risk_level"),
                "proposed_action": latest_policy.get("action_proposed"),
            },
            "authorization_state": "NOT_AUTHORIZED",
            "applied_kernel_action_state": "NOT_AUTHORIZED",
            "action_ttl_seconds": None,
            "watchdog_status": "NOT_AUTHORIZED",
            "rollback_state": "NOT_APPLICABLE",
            "failure_reason": state.get("error"),
            "qualification_status": state.get("qualification_status", "ENGINEERING_ONLY"),
            "action_mode": state.get("action_mode", "SIMULATED_OFFLINE"),
            "enforcement_status": "NOT_AUTHORIZED",
            "action_executor": "SIMULATED_ACTION_GATEWAY",
        }

    @app.get("/v1/operational/status")
    def operational_status() -> dict[str, Any]:
        return {"schema": "HOMENET_AISS_OPERATIONAL_STATUS_V1", **runtime_state(),
                "enforcement_status": "NOT_AUTHORIZED"}

    @app.get("/v1/operational/events")
    def operational_events(limit: int = Query(50, ge=1, le=500), offset: int = Query(0, ge=0),
                            source_label: str | None = Query(None),
                            source_provenance: str | None = Query(None)) -> dict[str, Any]:
        try:
            raw_items, total, labels = store.list_filtered(
                limit=limit,
                offset=offset,
                source_label=source_label,
                source_provenance=source_provenance,
            )
        except ValueError as exc:
            from fastapi import HTTPException
            raise HTTPException(status_code=422, detail=str(exc)) from exc
        # Derive provenance from the validated source label.  Never trust a
        # persisted free-form provenance field to turn replay into live data.
        items = []
        for raw_item in raw_items:
            item = dict(raw_item)
            item["source_provenance"] = source_provenance_for_label(item.get("source_label", "UNKNOWN"))
            items.append(item)
        provenance = sorted({source_provenance_for_label(label) for label in labels})
        return {
            "items": items,
            "total_count": total,
            "limit": limit,
            "offset": offset,
            "source_label": labels[0] if len(labels) == 1 else ("MIXED" if labels else "UNKNOWN"),
            "source_provenance": provenance[0] if len(provenance) == 1 else ("MIXED" if provenance else "UNKNOWN"),
            "enforcement_status": "NOT_AUTHORIZED",
        }

    @app.get("/v1/operational/metrics/history")
    def operational_metric_history(
        window_seconds: int = Query(300, ge=1, le=900),
        source_provenance: str | None = Query(None),
    ) -> dict[str, Any]:
        """Read bounded metric samples and safely derived counter rates."""
        samples = metric_history.list_samples(window_seconds=window_seconds, source_provenance=source_provenance)
        series: dict[str, list[dict[str, Any]]] = {}
        for counter in ("submitted_packets", "processed_packets", "application_queue_drops"):
            series[f"{counter}_per_second"] = derive_counter_rates(samples, counter)
        for row in samples:
            name = row.get("metric_name")
            if not isinstance(name, str) or name in {"submitted_packets", "processed_packets", "application_queue_drops"}:
                continue
            if row.get("validity") != "VALID":
                continue
            series.setdefault(name, []).append({
                "captured_at_utc": row.get("captured_at_utc"),
                "value": row.get("numeric_value"),
                "unit": row.get("unit"),
                "validity": row.get("validity"),
                "source_provenance": row.get("source_provenance", "UNKNOWN"),
                "runtime_id": row.get("runtime_id"),
                "session_id": row.get("session_id"),
            })
        provenance = sorted({row.get("source_provenance", "UNKNOWN") for row in samples})
        return {
            "schema": "HOMENET_AISS_METRIC_HISTORY_V1",
            "status": "ACTIVE" if samples else "EMPTY",
            "window_seconds": window_seconds,
            "source_provenance": provenance[0] if len(provenance) == 1 else ("MIXED" if provenance else "UNKNOWN"),
            "items": samples,
            "series": series,
            "retention": metric_history.health(),
        }

    @app.get("/v1/operational/events/{event_id}")
    def operational_event(event_id: str) -> dict[str, Any]:
        item = store.get(event_id)
        if item is None:
            from fastapi import HTTPException
            raise HTTPException(status_code=404, detail="Operational event not found")
        result = dict(item)
        result["source_provenance"] = source_provenance_for_label(result.get("source_label", "UNKNOWN"))
        return result

    @app.get("/v1/operational/actions")
    def operational_actions(limit: int = Query(100, ge=1, le=500), offset: int = Query(0, ge=0)) -> dict[str, Any]:
        """Read-only action lifecycle history; never submits an action."""
        items, total = store.list_action_events(limit=limit, offset=offset)
        return {
            "items": items,
            "total_count": total,
            "limit": limit,
            "offset": offset,
            "execution_mode": "SIMULATED_OFFLINE",
            "enforcement_status": "NOT_AUTHORIZED",
        }

    @app.get("/v1/operational/lifecycle")
    def operational_lifecycle(limit: int = Query(200, ge=1, le=1000)) -> dict[str, Any]:
        """Read-only M4 lifecycle evidence; this endpoint never dispatches actions."""
        return {
            "schema": "HOMENET_AISS_M4_CLOSED_LOOP_V1_2026-12-04",
            "items": lifecycle.list(limit=limit),
            "execution_mode": "SIMULATED_OFFLINE",
            "enforcement_status": "NOT_AUTHORIZED",
        }

    @app.get("/v1/adaptation/status")
    def adaptation_status() -> dict[str, Any]:
        """Expose the deferred adaptation gate without exposing mutation APIs."""
        return adaptation.status()

    @app.get("/v1/deception/health")
    def deception_health() -> dict[str, Any]:
        return {**deception_provider.health(), "execution_status": "NOT_AUTHORIZED", "network_effect": "NONE"}

    @app.get("/v1/deception/sessions")
    def deception_sessions() -> dict[str, Any]:
        items = deception_provider.sessions()
        return {"items": items, "total_count": len(items), "execution_status": "NOT_AUTHORIZED"}

    @app.get("/v1/deception/evidence")
    def deception_evidence_events(limit: int = Query(100, ge=1, le=500), offset: int = Query(0, ge=0)) -> dict[str, Any]:
        items, total = deception_evidence.list(limit=limit, offset=offset)
        return {
            "items": items,
            "total_count": total,
            "limit": limit,
            "offset": offset,
            "integrity": deception_evidence.health().get("integrity", "UNKNOWN"),
            "execution_status": "NOT_AUTHORIZED",
        }

    # The existing console polls these read-only compatibility routes.  They
    # deliberately expose no frozen demo events or governed devices.
    @app.get("/v1/runtime/capabilities")
    def capabilities() -> dict[str, Any]:
        return {
            "mode": "LIVE_OPERATIONAL_V1",
            "action_mode": "SIMULATED_OFFLINE",
            "supported_devices": [],
            "supported_ae_seeds": [],
            "supported_policies": ["LIVE_OPERATIONAL_V1_POLICY_001"],
            "supported_context_presets": [],
            "context_domain": {},
        }

    @app.get("/v1/devices")
    def devices() -> list[str]:
        return []

    @app.get("/v1/events")
    def events(limit: int = Query(50, ge=1, le=500), offset: int = Query(0, ge=0)) -> dict[str, Any]:
        return {"items": [], "total_count": 0, "limit": limit, "offset": offset}

    @app.get("/v1/failures")
    def failures(limit: int = Query(50, ge=1, le=500), offset: int = Query(0, ge=0)) -> dict[str, Any]:
        return {"items": [], "total_count": 0, "limit": limit, "offset": offset}

    return app


app = create_operational_app()


def main(argv: list[str] | None = None) -> int:
    import uvicorn

    parser = argparse.ArgumentParser(description="Run the read-only LIVE_OPERATIONAL_V1 FastAPI server.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=int(os.environ.get("HOMENET_AISS_SERVER_PORT", "8000")))
    parser.add_argument("--runtime-dir", type=Path, default=None)
    parser.add_argument("--db", type=Path, default=None)
    args = parser.parse_args(argv)
    if args.host not in {"127.0.0.1", "localhost", "::1"}:
        raise SystemExit("operational API refuses non-loopback binding")
    operational_app = create_operational_app(runtime_dir=args.runtime_dir, db_path=args.db)
    uvicorn.run(operational_app, host=args.host, port=args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
