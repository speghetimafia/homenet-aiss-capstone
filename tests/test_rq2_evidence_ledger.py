"""Unit tests for RQ2 Append-Only Raw and Derived Evidence Ledger.

Covers:
  - Experiment and attempt directory layout creation
  - Attempt collision rejection (append-only enforcement)
  - Raw shard NPZ serialization with allow_pickle=False
  - Metric NA applicability preservation (None vs 0.0) across roundtrip
  - Source order and chunk-size boundary invariance
  - Completed attempt immutability
  - Failed attempt preservation
  - Derived hierarchical metrics and bootstrap distributions serialization
  - Hash manifest generation, verification, and tamper detection
  - Contract SHA, freeze ID, and amendment ID parity
"""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pytest

from homenet_aiss.core.errors import EvidenceOverwriteBlockedError, ManifestIntegrityError
from homenet_aiss.evaluation.detector_adapter import DetectorSignals, GOVERNED_AE_SEEDS, GOVERNED_DEVICES
from homenet_aiss.policies import ControlledContext, PolicyAction
from homenet_aiss.evaluation.row_evaluator import MatchedRowEvaluator, MatchedRowEvaluation
from homenet_aiss.ledger.rq2_evidence_ledger import (
    GOVERNED_AMENDMENT_ID,
    GOVERNED_CONTRACT_SHA256,
    GOVERNED_FREEZE_ID,
    RQ2_RAW_EVIDENCE_SCHEMA_VERSION,
    RQ2EvidenceLedger,
)


def make_mock_row(
    device_name: str,
    ground_truth: int,
    a: int,
    ae_decision: int,
    ae_seed: int = 42,
    family: str | None = None,
    subtype: str | None = None,
    index: int = 0,
) -> MatchedRowEvaluation:
    """Creates a synthetic MatchedRowEvaluation."""
    evaluator = MatchedRowEvaluator()
    signals = DetectorSignals(
        device_name=device_name,
        ae_seed=ae_seed,
        a=a,
        if_decision=a,
        ae_decision=ae_decision,
        c=int(a == ae_decision),
        if_score=0.75 if a == 1 else 0.45,
        ae_score=0.08 if ae_decision == 1 else 0.02,
        tau_if_01=0.68,
        tau_ae_01=0.05,
    )
    return evaluator.evaluate_row(
        device_name=device_name,
        source_file_id=f"{device_name}_source_{index}.csv",
        source_order_index=index,
        partition="BENIGN_VALIDATION" if ground_truth == 0 else "ATTACK_FINAL_TEST",
        ground_truth=ground_truth,
        attack_family=family,
        attack_subtype=subtype,
        signals=signals,
    )


def test_experiment_and_attempt_creation_and_collision_rejection(tmp_path: Path) -> None:
    """Verify attempt directory creation and append-only collision rejection."""
    ledger = RQ2EvidenceLedger(output_root=tmp_path)
    exp_id = ledger.generate_experiment_id(date_str="20260817", sequence_num=1)
    assert exp_id == "HN-AISS-R2-20260817-001"

    # 1. Create attempt_001
    res = ledger.create_attempt(exp_id, attempt_num=1)
    attempt_dir = res["attempt_dir"]
    assert attempt_dir.is_dir()
    assert (attempt_dir / "raw").is_dir()
    assert (attempt_dir / "derived").is_dir()
    assert (attempt_dir / "manifests" / "manifest.json").is_file()

    # 2. Collision rejection: Attempting to recreate attempt_001 must raise EvidenceOverwriteBlockedError
    with pytest.raises(EvidenceOverwriteBlockedError, match="Attempt directory already exists"):
        ledger.create_attempt(exp_id, attempt_num=1)

    # 3. Can create attempt_002
    res2 = ledger.create_attempt(exp_id, attempt_num=2)
    assert res2["attempt_dir"].is_dir()


def test_raw_shard_roundtrip_and_allow_pickle_false(tmp_path: Path) -> None:
    """Verify that raw shard saves and loads losslessly with allow_pickle=False."""
    ledger = RQ2EvidenceLedger(output_root=tmp_path)
    exp_id = "HN-AISS-R2-20260817-001"
    attempt = ledger.create_attempt(exp_id, attempt_num=1)
    attempt_dir = attempt["attempt_dir"]

    # Generate synthetic rows (benign normal, benign anomaly, attack agree, attack disagree)
    rows = [
        make_mock_row("Danmini_Doorbell", ground_truth=0, a=0, ae_decision=0, index=0),
        make_mock_row("Danmini_Doorbell", ground_truth=0, a=1, ae_decision=0, index=1),
        make_mock_row("Danmini_Doorbell", ground_truth=1, a=1, ae_decision=1, family="Gafgyt", subtype="combo", index=2),
        make_mock_row("Danmini_Doorbell", ground_truth=1, a=1, ae_decision=0, family="Gafgyt", subtype="junk", index=3),
    ]

    shard_path = ledger.write_raw_shard(
        attempt_dir=attempt_dir,
        partition="BENIGN_VALIDATION",
        device_name="Danmini_Doorbell",
        ae_seed=42,
        chunk_index=0,
        evaluations=rows,
    )

    assert shard_path.is_file()

    # Verify allow_pickle=False loading
    loaded_rows = ledger.load_raw_shard(shard_path)
    assert len(loaded_rows) == 4

    for orig, loaded in zip(rows, loaded_rows):
        assert orig.traffic_unit_id == loaded.traffic_unit_id
        assert orig.device_name == loaded.device_name
        assert orig.source_order_index == loaded.source_order_index
        assert orig.ground_truth == loaded.ground_truth
        assert orig.attack_family == loaded.attack_family
        assert orig.attack_subtype == loaded.attack_subtype
        assert orig.a == loaded.a
        assert orig.if_decision == loaded.if_decision
        assert orig.ae_decision == loaded.ae_decision
        assert orig.c == loaded.c

        # Metric values
        assert orig.ucr_contribution_p0 == loaded.ucr_contribution_p0
        assert orig.ucr_contribution_p1 == loaded.ucr_contribution_p1
        assert orig.ucr_contribution_p2 == loaded.ucr_contribution_p2
        assert orig.d_ucr == loaded.d_ucr

        assert orig.acr_contribution_p0 == loaded.acr_contribution_p0
        assert orig.acr_contribution_p1 == loaded.acr_contribution_p1
        assert orig.acr_contribution_p2 == loaded.acr_contribution_p2
        assert orig.d_acr == loaded.d_acr

        assert orig.acs_contribution_p0 == loaded.acs_contribution_p0
        assert orig.acs_contribution_p1 == loaded.acs_contribution_p1
        assert orig.acs_contribution_p2 == loaded.acs_contribution_p2
        assert orig.d_acs == loaded.d_acs


def test_metric_na_applicability_roundtrip(tmp_path: Path) -> None:
    """Verify that None (NOT_APPLICABLE) is preserved distinctly from 0.0 across NPZ serialization."""
    ledger = RQ2EvidenceLedger(output_root=tmp_path)
    exp_id = "HN-AISS-R2-20260817-001"
    attempt = ledger.create_attempt(exp_id, attempt_num=1)
    attempt_dir = attempt["attempt_dir"]

    # Row 0: Benign with A=0 -> UCR = 0.0 (applicable), ACR = None (not applicable)
    benign_row = make_mock_row("Danmini_Doorbell", ground_truth=0, a=0, ae_decision=0, index=0)
    # Row 1: Attack with A=0 -> ACR = 0.0 (applicable), UCR = None (not applicable)
    attack_row = make_mock_row("Danmini_Doorbell", ground_truth=1, a=0, ae_decision=0, family="Gafgyt", subtype="combo", index=1)

    shard_path = ledger.write_raw_shard(
        attempt_dir=attempt_dir,
        partition="MIXED_TEST",
        device_name="Danmini_Doorbell",
        ae_seed=42,
        chunk_index=0,
        evaluations=[benign_row, attack_row],
    )

    loaded = ledger.load_raw_shard(shard_path)
    loaded_b, loaded_a = loaded[0], loaded[1]

    # Benign assertions
    assert loaded_b.ucr_contribution_p0 == 0.0
    assert loaded_b.d_ucr == 0.0
    assert loaded_b.acr_contribution_p0 is None
    assert loaded_b.d_acr is None

    # Attack assertions
    assert loaded_a.acr_contribution_p0 == 0.0
    assert loaded_a.d_acr == 0.0
    assert loaded_a.ucr_contribution_p0 is None
    assert loaded_a.d_ucr is None


def test_shard_boundary_invariance_and_source_order(tmp_path: Path) -> None:
    """Verify that chunk size does not alter reconstructed rows or order."""
    ledger = RQ2EvidenceLedger(output_root=tmp_path)
    exp_id = "HN-AISS-R2-20260817-001"
    attempt1 = ledger.create_attempt(exp_id, attempt_num=1)
    attempt2 = ledger.create_attempt(exp_id, attempt_num=2)

    rows = [
        make_mock_row("Danmini_Doorbell", ground_truth=0, a=0, ae_decision=0, index=i)
        for i in range(10)
    ]

    # Shard into 5 chunks of 2 rows in attempt 1
    for chunk_idx in range(5):
        chunk_rows = rows[chunk_idx * 2 : (chunk_idx + 1) * 2]
        ledger.write_raw_shard(
            attempt_dir=attempt1["attempt_dir"],
            partition="BENIGN_VALIDATION",
            device_name="Danmini_Doorbell",
            ae_seed=42,
            chunk_index=chunk_idx,
            evaluations=chunk_rows,
        )

    # Shard into 2 chunks of 5 rows in attempt 2
    for chunk_idx in range(2):
        chunk_rows = rows[chunk_idx * 5 : (chunk_idx + 1) * 5]
        ledger.write_raw_shard(
            attempt_dir=attempt2["attempt_dir"],
            partition="BENIGN_VALIDATION",
            device_name="Danmini_Doorbell",
            ae_seed=42,
            chunk_index=chunk_idx,
            evaluations=chunk_rows,
        )

    # Reconstruct all rows
    loaded1 = list(ledger.load_all_raw_shards(attempt1["attempt_dir"]))
    loaded2 = list(ledger.load_all_raw_shards(attempt2["attempt_dir"]))

    assert len(loaded1) == 10
    assert len(loaded2) == 10

    # Source order matches original exactly
    for orig, r1, r2 in zip(rows, loaded1, loaded2):
        assert orig.source_order_index == r1.source_order_index == r2.source_order_index
        assert orig.traffic_unit_id == r1.traffic_unit_id == r2.traffic_unit_id


def test_completed_attempt_immutability(tmp_path: Path) -> None:
    """Verify that completed attempt cannot be modified or re-finalized."""
    ledger = RQ2EvidenceLedger(output_root=tmp_path)
    exp_id = "HN-AISS-R2-20260817-001"
    attempt = ledger.create_attempt(exp_id, attempt_num=1)
    attempt_dir = attempt["attempt_dir"]

    # Write a shard
    row = make_mock_row("Danmini_Doorbell", ground_truth=0, a=0, ae_decision=0, index=0)
    ledger.write_raw_shard(attempt_dir, "BENIGN_VALIDATION", "Danmini_Doorbell", 42, 0, [row])

    # Mark completed
    ledger.mark_attempt_completed(attempt_dir, derived_summary={"status": "all_passed"})

    # Writing new shard after completion raises EvidenceOverwriteBlockedError
    with pytest.raises(EvidenceOverwriteBlockedError, match="already in terminal state"):
        ledger.write_raw_shard(attempt_dir, "BENIGN_VALIDATION", "Danmini_Doorbell", 42, 1, [row])

    # Re-completing raises EvidenceOverwriteBlockedError
    with pytest.raises(EvidenceOverwriteBlockedError, match="already COMPLETED"):
        ledger.mark_attempt_completed(attempt_dir)


def test_failed_attempt_preservation(tmp_path: Path) -> None:
    """Verify that failed attempts preserve partial raw evidence and record failure log."""
    ledger = RQ2EvidenceLedger(output_root=tmp_path)
    exp_id = "HN-AISS-R2-20260817-001"
    attempt = ledger.create_attempt(exp_id, attempt_num=1)
    attempt_dir = attempt["attempt_dir"]

    # Write 1 raw shard
    row = make_mock_row("Danmini_Doorbell", ground_truth=0, a=0, ae_decision=0, index=0)
    shard_path = ledger.write_raw_shard(attempt_dir, "BENIGN_VALIDATION", "Danmini_Doorbell", 42, 0, [row])
    assert shard_path.is_file()

    # Mark failed
    hash_manifest_path = ledger.mark_attempt_failed(attempt_dir, error_info="Synthetic test failure")

    # Verify shard still exists
    assert shard_path.is_file()
    assert (attempt_dir / "logs" / "failure.log").is_file()
    assert hash_manifest_path.is_file()

    # Verify manifest status is FAILED
    with open(attempt_dir / "manifests" / "manifest.json", "r") as f:
        meta = json.load(f)
    assert meta["status"] == "FAILED"
    assert meta["error_info"] == "Synthetic test failure"


def test_derived_evidence_and_bootstrap_persistence(tmp_path: Path) -> None:
    """Verify serialization of derived hierarchical metrics and B=2000 bootstrap arrays."""
    ledger = RQ2EvidenceLedger(output_root=tmp_path)
    exp_id = "HN-AISS-R2-20260817-001"
    attempt = ledger.create_attempt(exp_id, attempt_num=1)
    attempt_dir = attempt["attempt_dir"]

    # 1. Save hierarchical metrics JSON
    mock_summary = {"macro_delta_ucr": -0.12, "macro_delta_acr": -0.05}
    sum_path = ledger.save_derived_hierarchical_summary(attempt_dir, mock_summary)
    assert sum_path.is_file()

    # 2. Save statistical results & B=2000 distributions
    stat_summary = {
        "Delta_UCR": {"observed": -0.12, "ci_95": [-0.15, -0.09], "p_value": 0.001},
        "Delta_ACR": {"observed": -0.05, "ci_95": [-0.08, -0.02]},
    }
    boot_dist = {
        "delta_ucr_seed_42": np.random.default_rng(42).normal(-0.12, 0.01, size=2000),
        "delta_acr_seed_42": np.random.default_rng(42).normal(-0.05, 0.01, size=2000),
    }

    stat_path, dist_path = ledger.save_derived_statistical_results(attempt_dir, stat_summary, boot_dist)
    assert stat_path.is_file()
    assert dist_path.is_file()

    # Verify loading without pickle
    loaded_dist = np.load(dist_path, allow_pickle=False)
    assert len(loaded_dist["delta_ucr_seed_42"]) == 2000
    assert len(loaded_dist["delta_acr_seed_42"]) == 2000


def test_hash_manifest_and_tamper_detection(tmp_path: Path) -> None:
    """Verify hash manifest generation, verification, and tamper detection."""
    ledger = RQ2EvidenceLedger(output_root=tmp_path)
    exp_id = "HN-AISS-R2-20260817-001"
    attempt = ledger.create_attempt(exp_id, attempt_num=1)
    attempt_dir = attempt["attempt_dir"]

    # Write a shard and save derived summary
    row = make_mock_row("Danmini_Doorbell", ground_truth=0, a=0, ae_decision=0, index=0)
    shard_path = ledger.write_raw_shard(attempt_dir, "BENIGN_VALIDATION", "Danmini_Doorbell", 42, 0, [row])
    ledger.save_derived_hierarchical_summary(attempt_dir, {"status": "ok"})

    # Mark completed
    ledger.mark_attempt_completed(attempt_dir)

    # Verification passes cleanly
    assert ledger.verify_attempt_integrity(attempt_dir) is True

    # Tamper with 1 byte in the raw shard
    with open(shard_path, "r+b") as f:
        f.seek(10)
        byte = f.read(1)
        f.seek(10)
        f.write(bytes([byte[0] ^ 0xFF]))

    # Verification must detect tampering and fail closed
    with pytest.raises(ManifestIntegrityError, match="SHA-256 mismatch"):
        ledger.verify_attempt_integrity(attempt_dir)


def test_contract_parity_against_rq2_contract() -> None:
    """Verify governed contract hashes, freeze IDs, and amendment IDs."""
    assert GOVERNED_CONTRACT_SHA256 == "6a76ddfbc625d5815be3c7466b5052deb1436a48d6fa3177d4aa4cb78b283c09"
    assert GOVERNED_FREEZE_ID == "RQ2-CONTRACT-FREEZE-20260817-001"
    assert GOVERNED_AMENDMENT_ID == "AMEND-RQ2-STAT-20260817-002"
    assert RQ2_RAW_EVIDENCE_SCHEMA_VERSION == "1.0.0"
