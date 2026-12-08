"""Isolation Forest detector implementation adhering to frozen Phase 0 parameters."""

from __future__ import annotations

from typing import Any, Optional, Union
import numpy as np
from sklearn.ensemble import IsolationForest

from homenet_aiss.models.base import BaseDetector


class TrackAIsolationForest(BaseDetector):
    """Isolation Forest normality detector with frozen Phase 0 configurations and score orientation."""

    def __init__(
        self,
        n_estimators: int = 100,
        max_samples: str | int = "auto",
        max_features: float = 1.0,
        bootstrap: bool = False,
        contamination: str | float = "auto",
        random_state: int = 42,
        n_jobs: int = -1,
    ) -> None:
        self.n_estimators = n_estimators
        self.max_samples = max_samples
        self.max_features = max_features
        self.bootstrap = bootstrap
        self.contamination = contamination
        self.random_state = random_state
        self.n_jobs = n_jobs

        self.model: IsolationForest | None = None
        self.is_fitted: bool = False

    def fit(self, X: np.ndarray) -> TrackAIsolationForest:
        """Fits Isolation Forest on standardized benign training feature representations."""
        self.model = IsolationForest(
            n_estimators=self.n_estimators,
            max_samples=self.max_samples,
            max_features=self.max_features,
            bootstrap=self.bootstrap,
            contamination=self.contamination,
            random_state=self.random_state,
            n_jobs=self.n_jobs,
        )
        self.model.fit(X)
        self.is_fitted = True
        return self

    def decision_function(self, X: np.ndarray) -> np.ndarray:
        """Computes continuous anomaly score S_IF(x) = -score_samples(x) (higher = more anomalous)."""
        if not self.is_fitted or self.model is None:
            raise RuntimeError("Detector must be fitted before computing anomaly scores.")
        # In sklearn, score_samples returns opposite of anomaly score (higher = more normal)
        # Therefore, S_IF(x) = -score_samples(x) ensures higher = more anomalous
        return -self.model.score_samples(X)

    @classmethod
    def create_primary(cls, seed: int = 42) -> TrackAIsolationForest:
        """Factory for Primary Isolation Forest (MODEL-RQ1-IF-001)."""
        return cls(
            n_estimators=100,
            max_samples="auto",
            max_features=1.0,
            bootstrap=False,
            contamination="auto",
            random_state=seed,
            n_jobs=-1,
        )

    @classmethod
    def create_ablation_est200(cls, seed: int = 42) -> TrackAIsolationForest:
        """Factory for IF-ABLATION-EST200 (n_estimators=200)."""
        return cls(
            n_estimators=200,
            max_samples="auto",
            max_features=1.0,
            bootstrap=False,
            contamination="auto",
            random_state=seed,
            n_jobs=-1,
        )

    @classmethod
    def create_ablation_samp512(cls, seed: int = 42) -> TrackAIsolationForest:
        """Factory for IF-ABLATION-SAMP512 (max_samples=512)."""
        return cls(
            n_estimators=100,
            max_samples=512,
            max_features=1.0,
            bootstrap=False,
            contamination="auto",
            random_state=seed,
            n_jobs=-1,
        )
