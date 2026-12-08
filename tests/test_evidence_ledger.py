"""Test evidence ledger unique attempt generation, fail-on-overwrite, failure preservation, and checksums."""

import json
from pathlib import Path
import pytest
from homenet_aiss.core.config import ExperimentConfig
from homenet_aiss.core.errors import EvidenceOverwriteBlockedError
from homenet_aiss.ledger.evidence_recorder import EvidenceRecorder


def test_evidence_recorder_lifecycle(tmp_path):
    recorder = EvidenceRecorder(output_root=tmp_path)
    config = ExperimentConfig.from_governed_contracts()

    exp_id = recorder.generate_experiment_id(date_str="20260815", sequence_num=1)
    assert exp_id == "HN-AISS-P1A-20260815-001"

    # Create attempt 1
    attempt_info = recorder.create_attempt(
        experiment_id=exp_id,
        attempt_num=1,
        config=config,
    )

    attempt_dir = attempt_info["attempt_dir"]
    raw_dir = attempt_info["raw_dir"]
    manifest_path = attempt_info["manifest_path"]

    assert attempt_dir.is_dir()
    assert raw_dir.is_dir()
    assert manifest_path.is_file()

    # Write a test raw artifact
    dummy_raw_file = raw_dir / "test_artifact.bin"
    with open(dummy_raw_file, "wb") as f:
        f.write(b"SAMPLE_RAW_BINARY_DATA")

    # Complete attempt
    recorder.record_attempt_completion(
        attempt_dir=attempt_dir,
        status="COMPLETED",
        derived_metrics={"f1": 0.95},
    )

    with open(manifest_path, "r", encoding="utf-8") as f:
        saved_manifest = json.load(f)

    assert saved_manifest["status"] == "COMPLETED"
    assert "raw_checksums" in saved_manifest
    assert "raw/test_artifact.bin" in saved_manifest["raw_checksums"]


def test_evidence_recorder_fail_on_collision(tmp_path):
    recorder = EvidenceRecorder(output_root=tmp_path)
    exp_id = "HN-AISS-P1A-20260815-001"

    recorder.create_attempt(experiment_id=exp_id, attempt_num=1)

    # Attempt to create duplicate attempt must raise EvidenceOverwriteBlockedError
    with pytest.raises(EvidenceOverwriteBlockedError) as exc_info:
        recorder.create_attempt(experiment_id=exp_id, attempt_num=1)
    assert "Attempt directory already exists" in str(exc_info.value)


def test_rq1_resource_attempt_001_audit_record():
    repo_root = Path(__file__).resolve().parents[1]
    audit_p = repo_root / "research" / "audits" / "rq1-resource-attempt-001-evidence-audit.json"
    assert audit_p.is_file()

    with open(audit_p, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert data["record_id"] == "AUDIT-RQ1-RES-X86-ATTEMPT-001"
    assert data["experiment_id"] == "HN-AISS-R1-RES-X86-20260817-001"
    assert data["attempt_id"] == "attempt_001"
    assert data["classification"] == "RQ1_X86_RESOURCE_ATTEMPT_001_VALID_PUBLICATION_GRADE_EVIDENCE"
    assert data["verification_results"]["row_count"] == 1125000
    assert data["verification_results"]["cartesian_coverage"] == "EXACT_1125000_KEYS"
    assert data["verification_results"]["duplicate_keys"] == 0
    assert data["verification_results"]["missing_keys"] == 0
    assert data["verification_results"]["unexpected_keys"] == 0
    assert data["verification_results"]["derived_summary_matches"] == 360
    assert data["verification_results"]["derived_summary_mismatches"] == 0
    assert data["verification_results"]["final_test_rows_accessed"] == 0
