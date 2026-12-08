"""Governed, disabled-by-default adaptation primitives.

This package deliberately implements the *engineering* barrier around RQ3;
it does not reopen the deferred research protocol or update a trusted model.
"""

from homenet_aiss.adaptation.contracts import (
    AdaptationAuthorization,
    AdaptationError,
    AdaptationEvidence,
    EvidenceZone,
    EvaluationGuard,
)
from homenet_aiss.adaptation.pipeline import AdaptationPipeline, CandidateStatus

__all__ = [
    "AdaptationAuthorization",
    "AdaptationError",
    "AdaptationEvidence",
    "AdaptationPipeline",
    "CandidateStatus",
    "EvidenceZone",
    "EvaluationGuard",
]
