"""Base anomaly detector interface for HomeNet-AiSS."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Optional
import numpy as np


class BaseDetector(ABC):
    """Abstract base class for all Track A normality anomaly detectors."""

    @abstractmethod
    def fit(self, X: np.ndarray) -> BaseDetector:
        """Fits the anomaly detector on benign training representations."""
        pass

    @abstractmethod
    def decision_function(self, X: np.ndarray) -> np.ndarray:
        """Computes continuous anomaly scores S(x) where higher values indicate greater anomaly."""
        pass

    def predict(self, X: np.ndarray, threshold: float) -> np.ndarray:
        """Computes binary anomaly decisions: 1 if S(x) > threshold else 0."""
        scores = self.decision_function(X)
        return (scores > threshold).astype(np.int64)
