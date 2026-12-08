"""Detection metrics, confusion counts, and macro aggregation across devices."""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional
import numpy as np


class EvaluationMetrics:
    """Computes binary classification metrics with zero-denominator safety and macro aggregation."""

    @staticmethod
    def compute_confusion_counts(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, int]:
        tp = int(np.sum((y_true == 1) & (y_pred == 1)))
        fp = int(np.sum((y_true == 0) & (y_pred == 1)))
        tn = int(np.sum((y_true == 0) & (y_pred == 0)))
        fn = int(np.sum((y_true == 1) & (y_pred == 0)))
        return {"TP": tp, "FP": fp, "TN": tn, "FN": fn}

    @classmethod
    def compute_metrics(cls, y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, float]:
        counts = cls.compute_confusion_counts(y_true, y_pred)
        tp = counts["TP"]
        fp = counts["FP"]
        tn = counts["TN"]
        fn = counts["FN"]

        precision = tp / (tp + fp) if (tp + fp) > 0 else float("nan")
        recall = tp / (tp + fn) if (tp + fn) > 0 else float("nan")
        specificity = tn / (tn + fp) if (tn + fp) > 0 else float("nan")
        fpr = fp / (fp + tn) if (fp + tn) > 0 else float("nan")

        if not math.isnan(precision) and not math.isnan(recall) and (precision + recall) > 0:
            f1 = 2 * (precision * recall) / (precision + recall)
        else:
            f1 = float("nan")

        balanced_accuracy = (
            0.5 * (recall + specificity)
            if not math.isnan(recall) and not math.isnan(specificity)
            else float("nan")
        )

        return {
            "TP": float(tp),
            "FP": float(fp),
            "TN": float(tn),
            "FN": float(fn),
            "precision": precision,
            "recall": recall,
            "specificity": specificity,
            "FPR": fpr,
            "F1": f1,
            "balanced_accuracy": balanced_accuracy,
        }

    @staticmethod
    def compute_macro_f1(device_f1_scores: dict[str, float]) -> float:
        """Computes unweighted arithmetic mean of per-device F1 scores across valid devices."""
        valid_scores = [score for score in device_f1_scores.values() if not math.isnan(score)]
        if not valid_scores:
            return float("nan")
        return float(np.mean(valid_scores))


# Alias
DetectionMetrics = EvaluationMetrics
