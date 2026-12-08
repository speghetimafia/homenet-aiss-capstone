"""Small, explicitly operational anomaly detector.

The detector is not a replacement for the frozen IF/AE research artifacts and
does not emit canonical N-BaIoT vectors.  A caller must fit it from a trusted
benign train split and a separate benign validation split before scoring.
"""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import math
from pathlib import Path
from typing import Sequence

import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
import joblib

from homenet_aiss.operational_v1.contracts import FEATURE_NAMES, OPERATIONAL_FEATURE_SCHEMA

OPERATIONAL_MODEL_SCHEMA = "LIVE_OPERATIONAL_V1_IF_MODEL_2026-12-04"


@dataclass(frozen=True)
class OperationalScore:
    model_schema: str
    model_version: str
    feature_schema: str
    score: float
    threshold: float
    anomaly: bool
    training_provenance: dict[str, str]


def _matrix(rows: Sequence[Sequence[float]]) -> np.ndarray:
    array = np.asarray(rows, dtype=np.float64)
    if array.ndim != 2 or array.shape[1] != len(FEATURE_NAMES) or array.shape[0] < 2:
        raise ValueError(f"expected at least two rows of {len(FEATURE_NAMES)} features")
    if not np.isfinite(array).all():
        raise ValueError("detector input must contain only finite values")
    return array


class OperationalDetector:
    """Isolation Forest baseline with frozen-in-process preprocessing metadata."""

    def __init__(self, *, model_version: str = "LIVE_OPERATIONAL_V1_IF_001", random_state: int = 2026) -> None:
        self.model_version = model_version
        self.random_state = int(random_state)
        self.scaler: StandardScaler | None = None
        self.model: IsolationForest | None = None
        self.threshold: float | None = None
        self.training_provenance: dict[str, str] = {}
        self.artifact_sha256: str | None = None

    @property
    def ready(self) -> bool:
        return self.scaler is not None and self.model is not None and self.threshold is not None

    def fit(
        self,
        benign_train: Sequence[Sequence[float]],
        benign_validation: Sequence[Sequence[float]],
        *,
        threshold_quantile: float = 0.99,
        dataset_id: str = "operator-supplied-benign-v1",
    ) -> dict[str, str]:
        if not 0.5 <= threshold_quantile <= 1.0:
            raise ValueError("threshold_quantile must be between 0.5 and 1.0")
        train = _matrix(benign_train)
        validation = _matrix(benign_validation)
        self.scaler = StandardScaler().fit(train)
        self.model = IsolationForest(
            n_estimators=100,
            contamination="auto",
            random_state=self.random_state,
            n_jobs=1,
        ).fit(self.scaler.transform(train))
        validation_scores = -self.model.decision_function(self.scaler.transform(validation))
        self.threshold = float(np.quantile(validation_scores, threshold_quantile, method="linear"))
        self.training_provenance = {
            "dataset_id": dataset_id,
            "train_sha256": hashlib.sha256(train.tobytes()).hexdigest(),
            "validation_sha256": hashlib.sha256(validation.tobytes()).hexdigest(),
            "threshold_rule": f"validation_quantile_{threshold_quantile:.6f}",
            "feature_schema": OPERATIONAL_FEATURE_SCHEMA,
            "research_claim": "NOT_N_BAIOT_REPRODUCTION",
        }
        return dict(self.training_provenance)

    def score(self, features: Sequence[float]) -> OperationalScore:
        if not self.ready:
            raise RuntimeError("operational detector is not fitted")
        row = np.asarray(features, dtype=np.float64)
        if row.shape != (len(FEATURE_NAMES),) or not np.isfinite(row).all():
            raise ValueError(f"expected {len(FEATURE_NAMES)} finite operational features")
        assert self.scaler is not None and self.model is not None and self.threshold is not None
        score = float(-self.model.decision_function(self.scaler.transform(row.reshape(1, -1)))[0])
        return OperationalScore(
            model_schema=OPERATIONAL_MODEL_SCHEMA,
            model_version=self.model_version,
            feature_schema=OPERATIONAL_FEATURE_SCHEMA,
            score=score,
            threshold=self.threshold,
            anomaly=bool(score > self.threshold),
            training_provenance=dict(self.training_provenance),
        )

    def manifest(self) -> dict[str, object]:
        if not self.ready:
            raise RuntimeError("operational detector is not fitted")
        return {
            "model_schema": OPERATIONAL_MODEL_SCHEMA,
            "model_version": self.model_version,
            "feature_schema": OPERATIONAL_FEATURE_SCHEMA,
            "feature_names": list(FEATURE_NAMES),
            "threshold": self.threshold,
            "random_state": self.random_state,
            "training_provenance": dict(self.training_provenance),
        }

    def manifest_json(self) -> str:
        return json.dumps(self.manifest(), sort_keys=True, separators=(",", ":"))

    def save(self, path: Path | str) -> dict[str, object]:
        """Persist a reviewed operational artifact; never overwrites silently."""
        if not self.ready:
            raise RuntimeError("operational detector is not fitted")
        destination = Path(path)
        if destination.exists():
            raise FileExistsError(f"refusing to overwrite operational artifact: {destination}")
        destination.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(
            {
                "manifest": self.manifest(),
                "scaler": self.scaler,
                "model": self.model,
                "threshold": self.threshold,
            },
            destination,
        )
        digest = hashlib.sha256(destination.read_bytes()).hexdigest()
        self.artifact_sha256 = digest
        return {**self.manifest(), "artifact_sha256": digest}

    @classmethod
    def load(cls, path: Path | str) -> "OperationalDetector":
        payload = joblib.load(Path(path))
        manifest = payload.get("manifest", {})
        if manifest.get("model_schema") != OPERATIONAL_MODEL_SCHEMA or manifest.get("feature_schema") != OPERATIONAL_FEATURE_SCHEMA:
            raise ValueError("operational artifact schema mismatch")
        if manifest.get("feature_names") != list(FEATURE_NAMES):
            raise ValueError("operational artifact feature names mismatch")
        detector = cls(model_version=str(manifest["model_version"]), random_state=int(manifest["random_state"]))
        detector.scaler = payload["scaler"]
        detector.model = payload["model"]
        detector.threshold = float(payload["threshold"])
        detector.training_provenance = dict(manifest.get("training_provenance", {}))
        detector.artifact_sha256 = hashlib.sha256(Path(path).read_bytes()).hexdigest()
        return detector

    def provenance_digest(self) -> str:
        """Return the loaded artifact digest, or a manifest digest in memory."""
        if not self.ready:
            raise RuntimeError("operational detector is not fitted")
        if self.artifact_sha256:
            return self.artifact_sha256
        return hashlib.sha256(self.manifest_json().encode()).hexdigest()
