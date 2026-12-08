"""Fail-closed M1 evaluation workflow tests."""

from __future__ import annotations

from homenet_aiss.operational_v1.contracts import FEATURE_NAMES
from homenet_aiss.operational_v1.detector import OperationalDetector
from homenet_aiss.operational_v1.evaluation import EvaluationWindow
from homenet_aiss.operational_v1.evaluation_workflow import EvaluationRunConfig, run_operational_evaluation, write_evaluation_report


def _rows(offset: int, count: int = 4):
    return [[float(offset + i + j) for j in range(len(FEATURE_NAMES))] for i in range(count)]


def test_missing_or_fixture_evidence_is_not_validated(tmp_path):
    detector = OperationalDetector()
    report = run_operational_evaluation(
        detector,
        config=EvaluationRunConfig("M1-001", "a" * 40, "operator-fixture", "UNKNOWN", "UNKNOWN", 2026, evidence_status="FIXTURE_ONLY"),
        benign_train=_rows(0), benign_validation=_rows(10), benign_test=[], suspicious_test=[],
    )
    assert report["status"] == "DETECTOR_EFFECTIVENESS_NOT_VALIDATED"
    destination = write_evaluation_report(report, tmp_path / "evaluation.json")
    assert destination.is_file()


def test_sealed_workflow_uses_disjoint_sessions_and_validation_threshold():
    detector = OperationalDetector()
    benign = [EvaluationWindow(tuple(row), f"benign-{i}", f"2026-12-04T00:0{i}:00+00:00", 0) for i, row in enumerate(_rows(20, 2))]
    suspicious = [EvaluationWindow(tuple(row), f"suspicious-{i}", f"2026-12-04T00:1{i}:00+00:00", 1) for i, row in enumerate(_rows(100, 2))]
    report = run_operational_evaluation(
        detector,
        config=EvaluationRunConfig("M1-SEALED-001", "b" * 40, "sealed-benign-and-heldout", "c" * 64, "d" * 64, 2026, evidence_status="SEALED", environment="rootless-test"),
        benign_train=_rows(0), benign_validation=_rows(10), benign_test=benign, suspicious_test=suspicious,
    )
    assert report["status"] == "ENGINEERING_EVALUATION_COMPLETE"
    assert report["metrics"]["benign_test_count"] == 2
    assert report["training_provenance"]["threshold_rule"] == "validation_quantile_0.990000"
