"""Validation-only empirical quantile thresholding for anomaly scoring."""

from __future__ import annotations

import numpy as np


class ThresholdSelector:
    """Computes anomaly thresholds from validation anomaly scores using empirical quantiles."""

    @staticmethod
    def select_threshold(val_scores: np.ndarray, q: float = 0.01, method: str = "linear") -> float:
        """Computes threshold tau_d = Quantile(S_val, 1 - q, method='linear') targeting FPR q."""
        if len(val_scores) == 0:
            raise ValueError("Cannot compute threshold from empty validation scores.")
        # Target quantile percentile is (1 - q) (e.g. 0.99 for q=0.01)
        quantile_target = 1.0 - q
        threshold_val = float(np.quantile(val_scores, quantile_target, method=method))
        return threshold_val

    @staticmethod
    def apply_threshold(scores: np.ndarray, threshold: float) -> np.ndarray:
        """Computes binary anomaly decisions: 1 if score > threshold else 0."""
        return (scores > threshold).astype(np.int64)
