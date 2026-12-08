"""Detector consensus reliability proxy and Track A ensemble combiners."""

from __future__ import annotations

import numpy as np


class DetectorConsensusEvaluator:
    """Computes binary consensus proxy C and Track A OR/AND ensemble decisions."""

    @staticmethod
    def compute_consensus(decisions_if: np.ndarray, decisions_ae: np.ndarray) -> np.ndarray:
        """Computes C = 1 when IF decision == AE decision, else 0 (reliability proxy / model agreement)."""
        if len(decisions_if) != len(decisions_ae):
            raise ValueError("IF and AE decision arrays must have identical length.")
        return (decisions_if == decisions_ae).astype(np.int64)

    @staticmethod
    def compute_or_ensemble(decisions_if: np.ndarray, decisions_ae: np.ndarray) -> np.ndarray:
        """Computes OR ensemble: 1 if either IF or AE flags an anomaly."""
        if len(decisions_if) != len(decisions_ae):
            raise ValueError("IF and AE decision arrays must have identical length.")
        return ((decisions_if == 1) | (decisions_ae == 1)).astype(np.int64)

    @staticmethod
    def compute_and_ensemble(decisions_if: np.ndarray, decisions_ae: np.ndarray) -> np.ndarray:
        """Computes AND ensemble: 1 only if both IF and AE flag an anomaly."""
        if len(decisions_if) != len(decisions_ae):
            raise ValueError("IF and AE decision arrays must have identical length.")
        return ((decisions_if == 1) & (decisions_ae == 1)).astype(np.int64)
