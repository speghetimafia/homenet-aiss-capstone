"""Unit tests for RQ2 Development-Validation Integration Runner.

Covers:
  - Fail-closed blocking of FINAL_EVALUATION and final-test partitions
  - Contract parity / drift verification before data access
  - Development integration pipeline on BENIGN_VALIDATION slice
  - All 5 AE seeds execution and detector signal reuse across contexts
  - Chunk size invariance across streaming evaluation
  - Failure handling and partial evidence preservation
  - Metric classification and governance labeling
  - Frozen benign validation counts parity
"""

from __future__ import annotations

import json
from pathlib import Path
import unittest.mock as mock
import pytest

from homenet_aiss.core.config import ExecutionMode, PartitionRole
from homenet_aiss.core.errors import (
    ContractParityError,
    FinalTestAccessBlockedError,
)
from homenet_aiss.evaluation.detector_adapter import GOVERNED_AE_SEEDS, GOVERNED_DEVICES
from homenet_aiss.ledger.rq2_evidence_ledger import (
    GOVERNED_AMENDMENT_ID,
    GOVERNED_CONTRACT_SHA256,
    GOVERNED_FREEZE_ID,
    RQ2EvidenceLedger,
)
from homenet_aiss.ledger.rq2_runner import (
    FROZEN_BENIGN_VALIDATION_COUNTS,
    TOTAL_BENIGN_VALIDATION_ROWS,
    RQ2DevelopmentRunResult,
    RQ2Runner,
)


def test_final_test_mode_strictly_blocked(tmp_path: Path) -> None:
    """Verify that attempting to run in FINAL_EVALUATION mode is fail-closed blocked when unauthorized."""
    with mock.patch("homenet_aiss.ledger.rq2_runner.RQ2Runner._verify_formal_authorization_gates") as mock_gate:
        mock_gate.side_effect = FinalTestAccessBlockedError("Final-test access blocked")
        with pytest.raises(FinalTestAccessBlockedError, match="Final-test access blocked"):
            RQ2Runner(execution_mode=ExecutionMode.FINAL_EVALUATION, output_root=tmp_path)


def test_contract_drift_fails_closed(tmp_path: Path) -> None:
    """Verify that contract SHA or freeze ID mismatch fails closed before data access."""
    runner = RQ2Runner(output_root=tmp_path)

    with mock.patch("homenet_aiss.ledger.rq2_runner.GOVERNED_CONTRACT_SHA256", "corrupted_sha"):
        with pytest.raises(ContractParityError, match="Contract SHA mismatch"):
            runner.run_development_validation(max_rows_per_device=5)


def test_development_run_small_slice(tmp_path: Path) -> None:
    """Verify end-to-end development integration execution on a slice of Benign Validation."""
    runner = RQ2Runner(output_root=tmp_path, chunk_size=5)
    result = runner.run_development_validation(
        devices=["Danmini_Doorbell"],
        ae_seeds=[42],
        max_rows_per_device=10,
        attempt_num=1,
    )

    assert isinstance(result, RQ2DevelopmentRunResult)
    assert result.status == "COMPLETED"
    assert result.final_test_rows_accessed == 0
    assert result.total_source_rows_processed == 10
    assert result.total_row_evaluations == 10
    assert result.shards_written == 2  # 10 rows / chunk_size 5 = 2 shards
    assert result.metric_classification == "DEVELOPMENT_ENGINEERING_METRIC"

    # Verify attempt directory and manifests
    ledger = RQ2EvidenceLedger(output_root=tmp_path)
    assert ledger.verify_attempt_integrity(result.attempt_dir) is True


def test_all_five_seeds_and_context_signal_reuse(tmp_path: Path) -> None:
    """Verify all 5 AE seeds are evaluated and produce consistent matched context evaluations."""
    runner = RQ2Runner(output_root=tmp_path, chunk_size=10)
    result = runner.run_development_validation(
        devices=["Danmini_Doorbell"],
        ae_seeds=GOVERNED_AE_SEEDS,
        max_rows_per_device=6,
        attempt_num=1,
    )

    assert result.status == "COMPLETED"
    assert result.seeds_processed == list(GOVERNED_AE_SEEDS)
    assert result.total_source_rows_processed == 6
    assert result.total_row_evaluations == 30  # 6 rows * 5 seeds

    # Load reconstructed shards from ledger
    ledger = RQ2EvidenceLedger(output_root=tmp_path)
    rows = list(ledger.load_all_raw_shards(result.attempt_dir))
    assert len(rows) == 30

    # Verify each row evaluation has both CTX_LOW and CTX_HIGH
    for row in rows:
        assert len(row.context_results) == 2
        ctx_low = row.context_results[0]
        ctx_high = row.context_results[1]
        assert ctx_low.context_id == "CTX_LOW"
        assert ctx_high.context_id == "CTX_HIGH"


def test_chunk_size_invariance(tmp_path: Path) -> None:
    """Verify that chunk size variation yields bit-identical reconstructed row evaluations."""
    runner_c2 = RQ2Runner(output_root=tmp_path / "run_c2", chunk_size=2)
    runner_c5 = RQ2Runner(output_root=tmp_path / "run_c5", chunk_size=5)

    res_c2 = runner_c2.run_development_validation(
        devices=["Danmini_Doorbell"],
        ae_seeds=[42],
        max_rows_per_device=10,
        attempt_num=1,
    )
    res_c5 = runner_c5.run_development_validation(
        devices=["Danmini_Doorbell"],
        ae_seeds=[42],
        max_rows_per_device=10,
        attempt_num=1,
    )

    ledger_c2 = RQ2EvidenceLedger(output_root=tmp_path / "run_c2")
    ledger_c5 = RQ2EvidenceLedger(output_root=tmp_path / "run_c5")

    rows_c2 = list(ledger_c2.load_all_raw_shards(res_c2.attempt_dir))
    rows_c5 = list(ledger_c5.load_all_raw_shards(res_c5.attempt_dir))

    assert len(rows_c2) == 10
    assert len(rows_c5) == 10

    for r2, r5 in zip(rows_c2, rows_c5):
        assert r2.traffic_unit_id == r5.traffic_unit_id
        assert r2.source_order_index == r5.source_order_index
        assert r2.a == r5.a
        assert r2.if_decision == r5.if_decision
        assert r2.ae_decision == r5.ae_decision
        assert r2.c == r5.c
        assert r2.ucr_contribution_p0 == r5.ucr_contribution_p0
        assert r2.ucr_contribution_p1 == r5.ucr_contribution_p1
        assert r2.ucr_contribution_p2 == r5.ucr_contribution_p2
        assert r2.d_ucr == r5.d_ucr


def test_failure_handling_and_evidence_preservation(tmp_path: Path) -> None:
    """Verify that errors mid-run mark the attempt FAILED and preserve partial evidence."""
    runner = RQ2Runner(output_root=tmp_path, chunk_size=2)

    with mock.patch("homenet_aiss.data.preprocessing.TrackAPreprocessor.transform", side_effect=RuntimeError("Feature extraction error")):
        with pytest.raises(RuntimeError, match="Feature extraction error"):
            runner.run_development_validation(
                devices=["Danmini_Doorbell"],
                ae_seeds=[42],
                max_rows_per_device=4,
                attempt_num=1,
            )

    # Verify attempt directory exists with FAILED status and failure log
    attempt_dir = tmp_path / "DEV-RQ2-INTEGRATION-20260817-001" / "attempt_001"
    # Or find whichever attempt dir was created
    attempt_dirs = list(tmp_path.glob("*/attempt_001"))
    assert len(attempt_dirs) == 1
    att_dir = attempt_dirs[0]

    with open(att_dir / "manifests" / "manifest.json", "r") as f:
        meta = json.load(f)
    assert meta["status"] == "FAILED"
    assert "Feature extraction error" in meta["error_info"]
    assert (att_dir / "logs" / "failure.log").is_file()


def test_frozen_benign_validation_counts_parity() -> None:
    """Verify frozen per-device validation counts sum to exactly 111,183."""
    total = sum(FROZEN_BENIGN_VALIDATION_COUNTS.values())
    assert total == TOTAL_BENIGN_VALIDATION_ROWS
    assert total == 111183
    assert len(FROZEN_BENIGN_VALIDATION_COUNTS) == 9
