"""Durable, disabled-by-default candidate adaptation pipeline."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from enum import Enum
import hashlib
import json
import os
from pathlib import Path
import threading
from typing import Any, Iterable

from homenet_aiss.adaptation.contracts import (
    ADAPTATION_SCHEMA,
    AdaptationAuthorization,
    AdaptationError,
    AdaptationEvidence,
    EvaluationGuard,
    EvidenceZone,
)


class CandidateStatus(str, Enum):
    CANDIDATE = "CANDIDATE"
    ACTIVE = "ACTIVE"
    ROLLED_BACK = "ROLLED_BACK"
    REJECTED = "REJECTED"


class AdaptationGateError(AdaptationError):
    pass


def _utc() -> str:
    return datetime.now(timezone.utc).isoformat()


@dataclass(frozen=True)
class CandidateVersion:
    candidate_id: str
    baseline_artifact_sha256: str
    candidate_artifact_sha256: str
    adversarial_evidence_ids: tuple[str, ...]
    guard: EvaluationGuard
    status: CandidateStatus
    created_at_utc: str
    artifact_path: str
    rollback_of: str | None = None

    def as_dict(self) -> dict[str, Any]:
        value = asdict(self)
        value["status"] = self.status.value
        value["adversarial_evidence_ids"] = list(self.adversarial_evidence_ids)
        value["guard"] = asdict(self.guard) | {"notes": list(self.guard.notes)}
        return value


class AdaptationPipeline:
    """Registry and gate for future RQ3 candidates.

    The default gate status is ``DEFERRED``.  It stores provenance and rejected
    attempts but cannot fit, promote or replace any detector while the research
    contract remains deferred.  ``TEST_ONLY_APPROVED`` is accepted solely for
    rootless contract tests and is never read from production configuration.
    """

    def __init__(self, root: Path | str, *, baseline_artifact_sha256: str = "UNKNOWN",
                 gate_status: str = "DEFERRED", clock: Any | None = None) -> None:
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.artifact_root = self.root / "candidates"
        self.artifact_root.mkdir(parents=True, exist_ok=True)
        self.journal_path = self.root / "audit.jsonl"
        self.baseline_artifact_sha256 = baseline_artifact_sha256
        self.gate_status = gate_status
        self.clock = clock or (lambda: datetime.now(timezone.utc).timestamp())
        self._lock = threading.RLock()
        self._evidence: dict[str, AdaptationEvidence] = {}
        self._candidates: dict[str, CandidateVersion] = {}
        self._active: str | None = None
        self._load()

    def _load(self) -> None:
        if not self.journal_path.exists():
            return
        try:
            for line in self.journal_path.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                item = json.loads(line)
                if item.get("kind") == "EVIDENCE_REGISTERED":
                    record = dict(item["evidence"])
                    record.pop("record_sha256", None)
                    record.pop("schema", None)
                    record["zone"] = EvidenceZone(record["zone"])
                    evidence = AdaptationEvidence(**record)
                    evidence.validate()
                    self._evidence[evidence.evidence_id] = evidence
                elif item.get("kind") == "CANDIDATE_CREATED":
                    guard = EvaluationGuard(**{**item["candidate"]["guard"], "notes": tuple(item["candidate"]["guard"].get("notes", ()))})
                    candidate_data = dict(item["candidate"])
                    candidate_data["status"] = CandidateStatus(candidate_data["status"])
                    candidate_data["adversarial_evidence_ids"] = tuple(candidate_data["adversarial_evidence_ids"])
                    candidate_data["guard"] = guard
                    candidate = CandidateVersion(**candidate_data)
                    self._candidates[candidate.candidate_id] = candidate
                elif item.get("kind") == "CANDIDATE_STATUS":
                    candidate_id = item["candidate_id"]
                    prior = self._candidates.get(candidate_id)
                    if prior:
                        self._candidates[candidate_id] = CandidateVersion(**{**prior.as_dict(), "status": CandidateStatus(item["status"]), "guard": prior.guard})
                        self._active = candidate_id if item["status"] == CandidateStatus.ACTIVE.value else self._active
        except (OSError, ValueError, TypeError, KeyError) as exc:
            raise AdaptationGateError(f"adaptation audit journal is unreadable: {exc}") from exc

    def _audit(self, kind: str, payload: dict[str, Any]) -> None:
        event = {"schema": ADAPTATION_SCHEMA, "kind": kind, "recorded_at_utc": _utc(), **payload}
        encoded = json.dumps(event, sort_keys=True, separators=(",", ":"))
        with self.journal_path.open("a", encoding="utf-8") as stream:
            stream.write(encoded + "\n")
            stream.flush()
            os.fsync(stream.fileno())

    def register_evidence(self, evidence: AdaptationEvidence) -> dict[str, Any]:
        evidence.validate()
        with self._lock:
            prior = self._evidence.get(evidence.evidence_id)
            if prior is not None:
                if prior.as_dict() != evidence.as_dict():
                    raise AdaptationGateError("evidence ID reused with different content")
                return evidence.as_dict()
            self._evidence[evidence.evidence_id] = evidence
            self._audit("EVIDENCE_REGISTERED", {"evidence": evidence.as_dict()})
            return evidence.as_dict()

    def create_candidate(
        self,
        artifact: bytes | bytearray | memoryview,
        *,
        adversarial_evidence_ids: Iterable[str],
        guard: EvaluationGuard,
        authorization: AdaptationAuthorization | None = None,
    ) -> CandidateVersion:
        """Create an immutable candidate only after every gate is explicit."""
        ids = tuple(adversarial_evidence_ids)
        try:
            if self.gate_status != "TEST_ONLY_APPROVED":
                raise AdaptationGateError("RQ3 adaptation gate is deferred")
            if authorization is None:
                raise AdaptationGateError("adaptation authorization is required")
            authorization.validate(now_epoch=self.clock())
            if not ids:
                raise AdaptationGateError("at least one confirmed-adversarial evidence record is required")
            guard.validate()
            evidence = [self._evidence.get(item) for item in ids]
            if any(item is None for item in evidence):
                raise AdaptationGateError("candidate references unregistered evidence")
            if any(item.zone != EvidenceZone.CONFIRMED_ADVERSARIAL or not item.confirmed_adversarial for item in evidence if item):
                raise AdaptationGateError("only confirmed-adversarial evidence may drive adaptation")
            if any(item.held_out_partition for item in evidence if item):
                raise AdaptationGateError("held-out evidence cannot enter candidate adaptation")
        except AdaptationError as exc:
            with self._lock:
                self._audit("CANDIDATE_REJECTED", {"reason": str(exc), "evidence_ids": list(ids)})
            raise
        data = bytes(artifact)
        candidate_hash = hashlib.sha256(data).hexdigest()
        candidate_id = "HN-AISS-ADAPT-CAND-" + candidate_hash[:24]
        destination = self.artifact_root / f"{candidate_id}.bin"
        with self._lock:
            if destination.exists() and destination.read_bytes() != data:
                raise AdaptationGateError("candidate artifact path is already owned by different bytes")
            if not destination.exists():
                temp = destination.with_suffix(".tmp")
                temp.write_bytes(data)
                with temp.open("rb") as stream:
                    os.fsync(stream.fileno())
                temp.replace(destination)
            guard.validate()
            candidate = CandidateVersion(candidate_id, self.baseline_artifact_sha256, candidate_hash,
                                         ids, guard, CandidateStatus.CANDIDATE, _utc(), str(destination))
            prior = self._candidates.get(candidate_id)
            if prior is not None and prior.as_dict() != candidate.as_dict():
                raise AdaptationGateError("candidate ID is already owned by different metadata")
            self._candidates[candidate_id] = candidate
            self._audit("CANDIDATE_CREATED", {"candidate": candidate.as_dict(), "authorization": asdict(authorization)})
            return candidate

    def promote(self, candidate_id: str, authorization: AdaptationAuthorization) -> CandidateVersion:
        with self._lock:
            candidate = self._candidates.get(candidate_id)
            if candidate is None:
                raise AdaptationGateError("candidate does not exist")
            authorization.validate(now_epoch=self.clock(), require_promotion=True)
            if candidate.status == CandidateStatus.ACTIVE:
                return candidate
            if candidate.status != CandidateStatus.CANDIDATE:
                raise AdaptationGateError("only an unpromoted candidate may be promoted")
            artifact = Path(candidate.artifact_path)
            if not artifact.is_file() or hashlib.sha256(artifact.read_bytes()).hexdigest() != candidate.candidate_artifact_sha256:
                raise AdaptationGateError("candidate artifact is missing or tampered")
            candidate.guard.validate()
            if self._active and self._active != candidate_id:
                previous = self._candidates[self._active]
                self._candidates[self._active] = CandidateVersion(**{**previous.as_dict(), "status": CandidateStatus.ROLLED_BACK, "guard": previous.guard})
                self._audit("CANDIDATE_STATUS", {"candidate_id": self._active, "status": CandidateStatus.ROLLED_BACK.value, "reason": "superseded"})
            updated = CandidateVersion(**{**candidate.as_dict(), "status": CandidateStatus.ACTIVE, "guard": candidate.guard})
            self._candidates[candidate_id] = updated
            self._active = candidate_id
            self._audit("CANDIDATE_STATUS", {"candidate_id": candidate_id, "status": CandidateStatus.ACTIVE.value})
            return updated

    def rollback(self, candidate_id: str, *, reason: str) -> CandidateVersion:
        if not reason or len(reason) > 512:
            raise AdaptationGateError("rollback reason is required and bounded")
        with self._lock:
            candidate = self._candidates.get(candidate_id)
            if candidate is None:
                raise AdaptationGateError("candidate does not exist")
            updated = CandidateVersion(**{**candidate.as_dict(), "status": CandidateStatus.ROLLED_BACK, "guard": candidate.guard})
            self._candidates[candidate_id] = updated
            if self._active == candidate_id:
                self._active = None
            self._audit("CANDIDATE_STATUS", {"candidate_id": candidate_id, "status": CandidateStatus.ROLLED_BACK.value, "reason": reason})
            return updated

    def status(self) -> dict[str, Any]:
        with self._lock:
            return {
                "schema": ADAPTATION_SCHEMA,
                "gate_status": self.gate_status,
                "research_claim": "NOT_VALIDATED",
                "active_candidate_id": self._active,
                "candidate_count": len(self._candidates),
                "evidence_count": len(self._evidence),
                "promotion_enabled": False if self.gate_status == "DEFERRED" else bool(self._active),
                "audit_path": str(self.journal_path),
            }

    def candidate(self, candidate_id: str) -> CandidateVersion | None:
        with self._lock:
            return self._candidates.get(candidate_id)
