"""Fail-closed, reproducible evaluation workflow for LIVE_OPERATIONAL_V1."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from typing import Any, Sequence

from homenet_aiss.operational_v1.contracts import FEATURE_NAMES, OPERATIONAL_FEATURE_SCHEMA
from homenet_aiss.operational_v1.detector import OperationalDetector
from homenet_aiss.operational_v1.evaluation import EvaluationWindow, evaluate_detector, validate_split_disjointness


class EvaluationWorkflowError(ValueError):
    pass


@dataclass(frozen=True)
class EvaluationRunConfig:
    experiment_id: str
    git_commit: str
    dataset_id: str
    dataset_sha256: str
    model_artifact_sha256: str
    random_seed: int
    evidence_status: str = "UNAVAILABLE"
    environment: str = "UNSPECIFIED"

    def validate(self) -> None:
        if not self.experiment_id or not self.git_commit or not self.dataset_id:
            raise EvaluationWorkflowError("experiment, commit and dataset identities are required")
        for name, value in (("dataset_sha256", self.dataset_sha256), ("model_artifact_sha256", self.model_artifact_sha256)):
            if value != "UNKNOWN" and (len(value) != 64 or any(char not in "0123456789abcdef" for char in value)):
                raise EvaluationWorkflowError(f"{name} must be lowercase SHA-256 or UNKNOWN")
        if self.evidence_status not in {"UNAVAILABLE", "FIXTURE_ONLY", "SEALED"}:
            raise EvaluationWorkflowError("unknown evidence status")


def _window_payload(windows: Sequence[EvaluationWindow]) -> list[dict[str, Any]]:
    return [{"features": list(item.features), "session_id": item.session_id, "event_timestamp_utc": item.event_timestamp_utc, "label": item.label} for item in windows]


def run_operational_evaluation(
    detector: OperationalDetector,
    *,
    config: EvaluationRunConfig,
    benign_train: Sequence[Sequence[float]],
    benign_validation: Sequence[Sequence[float]],
    benign_test: Sequence[EvaluationWindow],
    suspicious_test: Sequence[EvaluationWindow],
) -> dict[str, Any]:
    """Fit only on train/validation and evaluate a disjoint held-out split.

    Missing or fixture-only evidence returns an explicit NOT_VALIDATED report;
    it never turns synthetic data into a research or attack-detection claim.
    """
    config.validate()
    if config.evidence_status != "SEALED":
        return {
            "schema": "LIVE_OPERATIONAL_V1_EVALUATION_V1",
            "status": "DETECTOR_EFFECTIVENESS_NOT_VALIDATED",
            "reason": "independent sealed benign/held-out operational evidence is unavailable",
            "experiment_id": config.experiment_id,
            "git_commit": config.git_commit,
            "dataset_id": config.dataset_id,
            "dataset_sha256": config.dataset_sha256,
            "model_artifact_sha256": config.model_artifact_sha256,
            "feature_schema": OPERATIONAL_FEATURE_SCHEMA,
            "feature_count": len(FEATURE_NAMES),
            "evidence_status": config.evidence_status,
            "limitations": ["No effectiveness claim", "No detector-triggered enforcement", "B6-B2 remains NO-GO"],
        }
    if not benign_test or not suspicious_test:
        raise EvaluationWorkflowError("sealed evaluation requires non-empty benign and suspicious held-out sessions")
    train_sessions = [EvaluationWindow(tuple(row), f"train-{index}", "1970-01-01T00:00:00+00:00", 0) for index, row in enumerate(benign_train)]
    validation_sessions = [EvaluationWindow(tuple(row), f"validation-{index}", "1970-01-01T00:00:00+00:00", 0) for index, row in enumerate(benign_validation)]
    validate_split_disjointness(train_sessions, validation_sessions, benign_test, suspicious_test)
    provenance = detector.fit(benign_train, benign_validation, dataset_id=config.dataset_id)
    result = evaluate_detector(detector, benign_test, suspicious_test).as_dict()
    payload = {**result, "train": _window_payload(train_sessions), "validation": _window_payload(validation_sessions), "config": asdict(config)}
    payload["input_sha256"] = hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    return {
        "schema": "LIVE_OPERATIONAL_V1_EVALUATION_V1",
        "status": "ENGINEERING_EVALUATION_COMPLETE",
        "experiment_id": config.experiment_id,
        "git_commit": config.git_commit,
        "dataset_id": config.dataset_id,
        "dataset_sha256": config.dataset_sha256,
        "model_artifact_sha256": config.model_artifact_sha256,
        "feature_schema": OPERATIONAL_FEATURE_SCHEMA,
        "feature_count": len(FEATURE_NAMES),
        "environment": config.environment,
        "random_seed": config.random_seed,
        "training_provenance": provenance,
        "metrics": result,
        "input_sha256": payload["input_sha256"],
        "limitations": ["Engineering result only; no N-BaIoT equivalence", "No production enforcement authorization"],
    }


def write_evaluation_report(report: dict[str, Any], path: Path | str) -> Path:
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    temp = destination.with_name(f".{destination.name}.tmp")
    temp.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    temp.replace(destination)
    return destination
