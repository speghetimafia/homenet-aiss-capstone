"""Reproducible evaluation contract for LIVE_OPERATIONAL_V1 detectors."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
from typing import Sequence

import numpy as np

from homenet_aiss.operational_v1.contracts import FEATURE_NAMES, OPERATIONAL_FEATURE_SCHEMA
from homenet_aiss.operational_v1.detector import OperationalDetector


@dataclass(frozen=True)
class EvaluationWindow:
    """A frozen vector plus session/time provenance used only for evaluation."""

    features: tuple[float, ...]
    session_id: str
    event_timestamp_utc: str
    label: int


@dataclass(frozen=True)
class OperationalEvaluation:
    model_version: str
    feature_schema: str
    benign_test_count: int
    suspicious_test_count: int
    false_positive_rate: float
    detection_rate: float
    benign_scores: tuple[float, ...]
    suspicious_scores: tuple[float, ...]
    input_sha256: str
    limitations: tuple[str, ...]

    def as_dict(self) -> dict[str, object]:
        return {
            "model_version": self.model_version,
            "feature_schema": self.feature_schema,
            "benign_test_count": self.benign_test_count,
            "suspicious_test_count": self.suspicious_test_count,
            "false_positive_rate": self.false_positive_rate,
            "detection_rate": self.detection_rate,
            "benign_scores": list(self.benign_scores),
            "suspicious_scores": list(self.suspicious_scores),
            "input_sha256": self.input_sha256,
            "limitations": list(self.limitations),
        }


def validate_split_disjointness(*splits: Sequence[EvaluationWindow]) -> None:
    """Reject session leakage across train/validation/test partitions."""
    seen: set[str] = set()
    for index, split in enumerate(splits):
        current = {item.session_id for item in split}
        overlap = seen & current
        if overlap:
            raise ValueError(f"session leakage across evaluation splits {index}: {sorted(overlap)}")
        seen.update(current)


def _matrix(windows: Sequence[EvaluationWindow]) -> np.ndarray:
    if not windows:
        raise ValueError("evaluation split must not be empty")
    values = np.asarray([window.features for window in windows], dtype=np.float64)
    if values.shape[1] != len(FEATURE_NAMES) or not np.isfinite(values).all():
        raise ValueError("evaluation vectors do not match the operational schema")
    if any(window.label not in (0, 1) for window in windows):
        raise ValueError("evaluation labels must be binary")
    return values


def evaluate_detector(
    detector: OperationalDetector,
    benign_test: Sequence[EvaluationWindow],
    suspicious_test: Sequence[EvaluationWindow],
) -> OperationalEvaluation:
    """Score held-out sets without changing the fitted threshold."""
    validate_split_disjointness(benign_test, suspicious_test)
    benign = _matrix(benign_test)
    suspicious = _matrix(suspicious_test)
    if any(window.label != 0 for window in benign_test) or any(window.label != 1 for window in suspicious_test):
        raise ValueError("benign_test and suspicious_test labels must match their split")
    benign_results = [detector.score(row) for row in benign]
    suspicious_results = [detector.score(row) for row in suspicious]
    benign_scores = tuple(result.score for result in benign_results)
    suspicious_scores = tuple(result.score for result in suspicious_results)
    false_positive_rate = sum(result.anomaly for result in benign_results) / len(benign_results)
    detection_rate = sum(result.anomaly for result in suspicious_results) / len(suspicious_results)
    serialized = json.dumps(
        {"benign": benign_test, "suspicious": suspicious_test},
        default=lambda obj: obj.__dict__,
        sort_keys=True,
        separators=(",", ":"),
    ).encode()
    return OperationalEvaluation(
        model_version=detector.model_version,
        feature_schema=OPERATIONAL_FEATURE_SCHEMA,
        benign_test_count=len(benign_test),
        suspicious_test_count=len(suspicious_test),
        false_positive_rate=float(false_positive_rate),
        detection_rate=float(detection_rate),
        benign_scores=benign_scores,
        suspicious_scores=suspicious_scores,
        input_sha256=hashlib.sha256(serialized).hexdigest(),
        limitations=(
            "Engineering evaluation only; no claim of N-BaIoT equivalence.",
            "Attack workload representativeness requires separately sealed lab data.",
        ),
    )
