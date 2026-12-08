"""Contracts for provenance-governed experimental adaptation.

The contract separates trusted-benign normality, confirmed-adversarial evidence,
held-out evaluation and ambiguous evidence.  In particular, deception
interactions with UNKNOWN ground truth can never be adaptation input.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from enum import Enum
import hashlib
import ipaddress
import json
import re
from typing import Any


ADAPTATION_SCHEMA = "HOMENET_AISS_ADAPTATION_V1_2026-12-04"
_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}\Z")
_SHA256 = re.compile(r"[0-9a-f]{64}\Z")


class AdaptationError(ValueError):
    """Raised for a provenance, split or promotion-gate violation."""


class EvidenceZone(str, Enum):
    TRUSTED_BENIGN_NORMALITY = "TRUSTED_BENIGN_NORMALITY"
    CONFIRMED_ADVERSARIAL = "CONFIRMED_ADVERSARIAL"
    HELD_OUT_EVALUATION = "HELD_OUT_EVALUATION"
    UNKNOWN_OR_AMBIGUOUS = "UNKNOWN_OR_AMBIGUOUS"


def _aware_epoch(value: str) -> float:
    try:
        stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise AdaptationError("timestamps must be ISO-8601") from exc
    if stamp.tzinfo is None or stamp.utcoffset() is None:
        raise AdaptationError("timestamps must include a timezone")
    return stamp.astimezone(timezone.utc).timestamp()


def _id(value: str, field: str) -> None:
    if not isinstance(value, str) or not _ID.fullmatch(value):
        raise AdaptationError(f"{field} is invalid")


def _digest(value: str, field: str) -> None:
    if not isinstance(value, str) or not _SHA256.fullmatch(value):
        raise AdaptationError(f"{field} must be a lowercase SHA-256 digest")


@dataclass(frozen=True)
class AdaptationEvidence:
    """Sealed evidence metadata; raw bytes remain outside the registry."""

    evidence_id: str
    zone: EvidenceZone
    source_kind: str
    session_id: str
    experiment_id: str
    git_commit: str
    content_sha256: str
    captured_at_start_utc: str
    captured_at_end_utc: str
    ground_truth_authority: str | None = None
    confirmed_adversarial: bool = False
    held_out_partition: str | None = None
    provenance: dict[str, Any] = field(default_factory=dict)

    def validate(self) -> None:
        for value, field_name in ((self.evidence_id, "evidence_id"), (self.source_kind, "source_kind"),
                                  (self.session_id, "session_id"), (self.experiment_id, "experiment_id"),
                                  (self.git_commit, "git_commit")):
            _id(value, field_name)
        _digest(self.content_sha256, "content_sha256")
        start = _aware_epoch(self.captured_at_start_utc)
        end = _aware_epoch(self.captured_at_end_utc)
        if end < start:
            raise AdaptationError("evidence interval is reversed")
        if self.zone == EvidenceZone.CONFIRMED_ADVERSARIAL:
            if not self.confirmed_adversarial or not self.ground_truth_authority:
                raise AdaptationError("confirmed-adversarial evidence requires an authority")
        elif self.confirmed_adversarial:
            raise AdaptationError("only confirmed-adversarial evidence may carry that flag")
        if self.zone == EvidenceZone.UNKNOWN_OR_AMBIGUOUS:
            if self.confirmed_adversarial or self.ground_truth_authority:
                raise AdaptationError("ambiguous evidence cannot carry confirmed labels")
        if self.zone == EvidenceZone.HELD_OUT_EVALUATION and not self.held_out_partition:
            raise AdaptationError("held-out evidence requires a protected partition")
        if not isinstance(self.provenance, dict):
            raise AdaptationError("provenance must be an object")

    def as_dict(self) -> dict[str, Any]:
        self.validate()
        result = asdict(self)
        result["zone"] = self.zone.value
        result["schema"] = ADAPTATION_SCHEMA
        result["record_sha256"] = hashlib.sha256(
            json.dumps(result, sort_keys=True, separators=(",", ":")).encode()
        ).hexdigest()
        return result


@dataclass(frozen=True)
class EvaluationGuard:
    """Metrics and split barriers required before candidate promotion."""

    held_out_evaluation_id: str
    held_out_pass: bool
    benign_guard_evaluation_id: str
    false_positive_rate: float
    max_false_positive_rate: float
    contamination_free: bool
    evaluated_at_utc: str
    input_sha256: str
    notes: tuple[str, ...] = ()

    def validate(self) -> None:
        _id(self.held_out_evaluation_id, "held_out_evaluation_id")
        _id(self.benign_guard_evaluation_id, "benign_guard_evaluation_id")
        _digest(self.input_sha256, "input_sha256")
        _aware_epoch(self.evaluated_at_utc)
        if not 0.0 <= self.false_positive_rate <= 1.0:
            raise AdaptationError("false_positive_rate must be in [0, 1]")
        if not 0.0 <= self.max_false_positive_rate <= 1.0:
            raise AdaptationError("max_false_positive_rate must be in [0, 1]")
        if self.false_positive_rate > self.max_false_positive_rate:
            raise AdaptationError("benign false-positive guard failed")
        if not self.contamination_free:
            raise AdaptationError("evaluation is contaminated")
        if not self.held_out_pass:
            raise AdaptationError("held-out evaluation did not pass")


@dataclass(frozen=True)
class AdaptationAuthorization:
    """Explicit research authorization; absent or expired means NO-GO."""

    gate_ref: str
    protocol_id: str
    approved: bool
    allow_candidate: bool
    allow_promotion: bool
    valid_until_utc: str
    operator_ref: str

    def validate(self, *, now_epoch: float | None = None, require_promotion: bool = False) -> None:
        _id(self.gate_ref, "gate_ref")
        _id(self.protocol_id, "protocol_id")
        _id(self.operator_ref, "operator_ref")
        expires = _aware_epoch(self.valid_until_utc)
        if now_epoch is None:
            now_epoch = datetime.now(timezone.utc).timestamp()
        if not self.approved or not self.allow_candidate or (require_promotion and not self.allow_promotion):
            raise AdaptationError("RQ3 adaptation authorization is not granted")
        if now_epoch >= expires:
            raise AdaptationError("adaptation authorization has expired")

