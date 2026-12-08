"""Rootless tests for the deferred, provenance-governed M3 barrier."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import json

import pytest

from homenet_aiss.adaptation import (
    AdaptationAuthorization,
    AdaptationEvidence,
    AdaptationError,
    AdaptationPipeline,
    CandidateStatus,
    EvidenceZone,
    EvaluationGuard,
)


NOW = "2026-12-04T00:00:00+00:00"


def _evidence(evidence_id: str = "adv-1", *, zone=EvidenceZone.CONFIRMED_ADVERSARIAL,
              confirmed=True, authority="controller-1", held_out=None) -> AdaptationEvidence:
    return AdaptationEvidence(
        evidence_id=evidence_id, zone=zone, source_kind="CONTROLLED_REPLAY",
        session_id=f"session-{evidence_id}", experiment_id="exp-1", git_commit="a" * 40,
        content_sha256=hashlib.sha256(evidence_id.encode()).hexdigest(),
        captured_at_start_utc=NOW, captured_at_end_utc=NOW,
        ground_truth_authority=authority, confirmed_adversarial=confirmed,
        held_out_partition=held_out, provenance={"isolation_boundary": "fixture-only"},
    )


def _guard(*, passed=True, fpr=0.01, contamination_free=True) -> EvaluationGuard:
    return EvaluationGuard(
        held_out_evaluation_id="holdout-1", held_out_pass=passed,
        benign_guard_evaluation_id="benign-guard-1", false_positive_rate=fpr,
        max_false_positive_rate=0.05, contamination_free=contamination_free,
        evaluated_at_utc=NOW, input_sha256=hashlib.sha256(b"evaluation").hexdigest(),
    )


def _auth(*, promotion=True, expiry=None) -> AdaptationAuthorization:
    return AdaptationAuthorization(
        gate_ref="RQ3-SAFETY-GATE-00", protocol_id="RQ3-TEST-PROTOCOL-00",
        approved=True, allow_candidate=True, allow_promotion=promotion,
        valid_until_utc=expiry or (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat(),
        operator_ref="operator-test",
    )


def test_deferred_gate_rejects_candidate_and_audits_attempt(tmp_path):
    pipeline = AdaptationPipeline(tmp_path, baseline_artifact_sha256="b" * 64)
    pipeline.register_evidence(_evidence())
    with pytest.raises(AdaptationError, match="deferred"):
        pipeline.create_candidate(b"candidate", adversarial_evidence_ids=("adv-1",), guard=_guard(), authorization=_auth())
    assert pipeline.status()["research_claim"] == "NOT_VALIDATED"
    assert "CANDIDATE_REJECTED" in (tmp_path / "audit.jsonl").read_text()


def test_ambiguous_honeypot_evidence_cannot_be_confirmed():
    evidence = _evidence(zone=EvidenceZone.UNKNOWN_OR_AMBIGUOUS, confirmed=False, authority=None)
    evidence.validate()
    with pytest.raises(AdaptationError, match="confirmed-adversarial"):
        AdaptationEvidence(**{**evidence.__dict__, "zone": EvidenceZone.CONFIRMED_ADVERSARIAL}).validate()


def test_candidate_requires_registered_confirmed_evidence_and_heldout_guard(tmp_path):
    pipeline = AdaptationPipeline(tmp_path, baseline_artifact_sha256="b" * 64, gate_status="TEST_ONLY_APPROVED")
    with pytest.raises(AdaptationError, match="unregistered"):
        pipeline.create_candidate(b"candidate", adversarial_evidence_ids=("adv-1",), guard=_guard(), authorization=_auth())
    pipeline.register_evidence(_evidence())
    pipeline.register_evidence(_evidence("adv-held", held_out=None))
    # A record explicitly placed in a held-out partition cannot be adaptation input.
    held_out = _evidence("adv-held-2", held_out="HOLDOUT-1")
    pipeline.register_evidence(held_out)
    with pytest.raises(AdaptationError, match="held-out"):
        pipeline.create_candidate(b"candidate", adversarial_evidence_ids=("adv-held-2",), guard=_guard(), authorization=_auth())


def test_candidate_is_immutable_and_promotes_only_with_explicit_authorization(tmp_path):
    pipeline = AdaptationPipeline(tmp_path, baseline_artifact_sha256="b" * 64, gate_status="TEST_ONLY_APPROVED")
    pipeline.register_evidence(_evidence())
    candidate = pipeline.create_candidate(b"candidate", adversarial_evidence_ids=("adv-1",), guard=_guard(), authorization=_auth())
    assert candidate.status == CandidateStatus.CANDIDATE
    with pytest.raises(AdaptationError, match="authorization"):
        pipeline.promote(candidate.candidate_id, _auth(promotion=False))
    promoted = pipeline.promote(candidate.candidate_id, _auth())
    assert promoted.status == CandidateStatus.ACTIVE
    destination = tmp_path / "candidates" / f"{candidate.candidate_id}.bin"
    assert destination.read_bytes() == b"candidate"
    destination.write_bytes(b"tampered")
    with pytest.raises(AdaptationError):
        pipeline.create_candidate(b"candidate", adversarial_evidence_ids=("adv-1",), guard=_guard(), authorization=_auth())


def test_rollback_is_audited_and_artifact_is_retained_across_restart(tmp_path):
    pipeline = AdaptationPipeline(tmp_path, baseline_artifact_sha256="b" * 64, gate_status="TEST_ONLY_APPROVED")
    pipeline.register_evidence(_evidence())
    candidate = pipeline.create_candidate(b"candidate", adversarial_evidence_ids=("adv-1",), guard=_guard(), authorization=_auth())
    pipeline.promote(candidate.candidate_id, _auth())
    rolled = pipeline.rollback(candidate.candidate_id, reason="benign degradation review")
    assert rolled.status == CandidateStatus.ROLLED_BACK
    restarted = AdaptationPipeline(tmp_path, baseline_artifact_sha256="b" * 64, gate_status="TEST_ONLY_APPROVED")
    assert restarted.candidate(candidate.candidate_id).status == CandidateStatus.ROLLED_BACK
    assert (tmp_path / "candidates" / f"{candidate.candidate_id}.bin").exists()


def test_guard_rejects_false_positive_or_contaminated_evaluation(tmp_path):
    pipeline = AdaptationPipeline(tmp_path, baseline_artifact_sha256="b" * 64, gate_status="TEST_ONLY_APPROVED")
    pipeline.register_evidence(_evidence())
    with pytest.raises(AdaptationError, match="false-positive"):
        pipeline.create_candidate(b"candidate", adversarial_evidence_ids=("adv-1",), guard=_guard(fpr=0.2), authorization=_auth())
    with pytest.raises(AdaptationError, match="contaminated"):
        pipeline.create_candidate(b"candidate", adversarial_evidence_ids=("adv-1",), guard=_guard(contamination_free=False), authorization=_auth())


def test_expired_authorization_fails_closed(tmp_path):
    pipeline = AdaptationPipeline(tmp_path, baseline_artifact_sha256="b" * 64, gate_status="TEST_ONLY_APPROVED")
    pipeline.register_evidence(_evidence())
    expired = _auth(expiry="2020-01-01T00:00:00+00:00")
    with pytest.raises(AdaptationError, match="expired"):
        pipeline.create_candidate(b"candidate", adversarial_evidence_ids=("adv-1",), guard=_guard(), authorization=expired)
