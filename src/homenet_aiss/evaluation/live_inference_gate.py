"""Fail-closed boundary for a future validated packet-derived detector path.

The current B6-B2 record type is never canonical-qualified, so this boundary
cannot reach the frozen detector in the present release. Tests inject a fake
evaluator to verify the interface without loading models or capturing packets.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

import numpy as np

from homenet_aiss.core.errors import SemanticCompatibilityError
from homenet_aiss.ingestion.packet_feature_adapter import FeatureVectorRecord


CANONICAL_QUALIFICATION_STATUS = "B6B2_SEMANTIC_QUALIFIED"


@dataclass(frozen=True)
class ValidatedInferenceResult:
    """Detector result carrying the source vector identity."""

    device_name: str
    ae_seed: int
    vector_sha256: str
    detector_signals: Any


class FrozenInferenceGate:
    """Explicitly disabled-by-default adapter to the existing detector API."""

    def __init__(self, evaluator: Callable[..., Any], *, enabled: bool = False) -> None:
        self.evaluator = evaluator
        self.enabled = bool(enabled)

    def evaluate(
        self,
        record: FeatureVectorRecord,
        *,
        device_name: str,
        ae_seed: int,
    ) -> ValidatedInferenceResult:
        if not self.enabled:
            raise SemanticCompatibilityError("packet-derived frozen inference is disabled")
        if record.qualification_status != CANONICAL_QUALIFICATION_STATUS or not record.is_qualified:
            raise SemanticCompatibilityError(
                "packet-derived vector is not canonically qualified; frozen inference remains blocked"
            )
        vector = np.asarray(record.vector, dtype=np.float64)
        if vector.shape != (115,) or not np.isfinite(vector).all():
            raise SemanticCompatibilityError("qualified vector failed finite 115-feature validation")
        signals = self.evaluator(vector, device_name=device_name, ae_seed=ae_seed)
        return ValidatedInferenceResult(device_name, ae_seed, record.vector_sha256, signals)


__all__ = ["CANONICAL_QUALIFICATION_STATUS", "FrozenInferenceGate", "ValidatedInferenceResult"]
