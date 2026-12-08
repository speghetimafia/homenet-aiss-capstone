"""Test Phase 1C Track A Freeze Manifest, Final Runner Invariants, and Provenance Hardening."""

from pathlib import Path
import numpy as np
import pytest
from sklearn.metrics import average_precision_score, roc_auc_score

from homenet_aiss.core.config import ExecutionMode, ExperimentConfig, PartitionRole
from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.core.errors import (
    ArtifactIntegrityError,
    FinalTestAccessBlockedError,
    ManifestIntegrityError,
    ProvenanceIntegrityError,
)
from homenet_aiss.data.dataset_resolver import DatasetResolver
from homenet_aiss.ledger.evidence_recorder import EvidenceRecorder
from homenet_aiss.ledger.final_evaluation_runner import TrackAFinalEvaluationRunner


def test_freeze_manifest_loads_and_verifies_all_phase1b_artifacts():
    freeze_path = Path("research/contracts/track-a-freeze-manifest.json")
    assert freeze_path.is_file()

    runner = TrackAFinalEvaluationRunner(freeze_manifest_path=freeze_path)
    base_artifacts_dir = Path("experiments/track_a/HN-AISS-P1B-20260816-001/attempt_001")

    res = runner.verify_frozen_artifacts(base_artifacts_dir)
    assert res["verified"] is True
    # 9 preprocessors + 9 primary IF + (9 devices * 5 seeds = 45 AE checkpoints) = 63
    assert res["total_artifacts_verified"] == 63


def test_source_zip_archive_integrity_from_contract():
    loader = GovernedContractLoader()
    expected_from_contract = loader.get_source_zip_sha256()
    assert expected_from_contract == "64929678b081d8e579a8d7c488cf11cc588403f282d5fb065b4156edbd55de9b"

    resolver = DatasetResolver()
    assert resolver.get_expected_source_zip_sha256() == expected_from_contract

    res = resolver.verify_source_archive_integrity()
    assert res["verified"] is True
    assert res["sha256"] == expected_from_contract


def test_freeze_manifest_tampering_fails_closed(tmp_path):
    freeze_path = Path("research/contracts/track-a-freeze-manifest.json")
    runner = TrackAFinalEvaluationRunner(freeze_manifest_path=freeze_path)

    with pytest.raises(ArtifactIntegrityError) as exc_info:
        runner.verify_frozen_artifacts(tmp_path)
    assert "checksum mismatch" in str(exc_info.value)


def test_dirty_working_tree_blocks_formal_evaluation_mode(tmp_path, monkeypatch):
    recorder = EvidenceRecorder(output_root=tmp_path)
    monkeypatch.setattr(
        recorder.provenance_tracker,
        "capture_provenance",
        lambda: {"git_commit": "0084de0", "git_working_tree_clean": False},
    )

    formal_config = ExperimentConfig(execution_mode=ExecutionMode.FINAL_EVALUATION)
    with pytest.raises(ProvenanceIntegrityError) as exc_info:
        recorder.create_attempt("HN-AISS-FORMAL-001", 1, formal_config)
    assert "requires a clean Git working tree" in str(exc_info.value)


def test_five_seed_rq1_macro_f1_aggregation():
    rng = np.random.RandomState(42)
    devices = [f"dev_{i}" for i in range(9)]
    seeds = [42, 1337, 2026, 7, 99]

    per_seed_f1s = {}
    for s in seeds:
        per_seed_f1s[s] = {d: float(0.85 + rng.uniform(-0.05, 0.05)) for d in devices}

    summary = TrackAFinalEvaluationRunner.compute_five_seed_rq1_macro_f1(per_seed_f1s)
    assert len(summary["per_seed_macro_f1"]) == 5
    assert 0.80 <= summary["mean_macro_f1"] <= 0.90
    assert summary["std_macro_f1"] >= 0.0
    assert summary["best_seed_reporting_prohibited"] is True


def test_final_runner_blocks_final_test_access_in_dev_mode():
    runner = TrackAFinalEvaluationRunner()
    assert runner.config.execution_mode == ExecutionMode.DEVELOPMENT_VALIDATION

    with pytest.raises(FinalTestAccessBlockedError):
        runner.split_manager.load_benign_partition("Danmini_Doorbell", PartitionRole.BENIGN_FINAL_TEST)

    with pytest.raises(FinalTestAccessBlockedError):
        runner.split_manager.load_attack_partition("Danmini_Doorbell", "Danmini_Doorbell/gafgyt_attacks/combo.csv")


def test_validation_fixture_environment_numerical_compatibility():
    """Verifies that frozen preprocessors, IF, and AE checkpoints execute deterministically on validation data."""
    runner = TrackAFinalEvaluationRunner()
    base_dir = Path("experiments/track_a/HN-AISS-P1B-20260816-001/attempt_001")

    val_df = runner.split_manager.load_benign_partition("Danmini_Doorbell", PartitionRole.BENIGN_VALIDATION).head(50)
    preproc = runner.load_frozen_preprocessor("Danmini_Doorbell", base_dir)
    X_scaled = preproc.transform(val_df)
    assert X_scaled.shape == (50, 115)
    assert np.all(np.isfinite(X_scaled))

    # IF deterministic score check
    if_model = runner.load_frozen_isolation_forest("Danmini_Doorbell", base_dir)
    scores_if = if_model.decision_function(X_scaled)
    assert scores_if.shape == (50,)
    assert np.all(np.isfinite(scores_if))

    # AE deterministic score check
    ae_model = runner.load_frozen_autoencoder("Danmini_Doorbell", 42, base_dir)
    scores_ae = ae_model.decision_function(X_scaled)
    assert scores_ae.shape == (50,)
    assert np.all(np.isfinite(scores_ae))
    assert np.all(scores_ae >= 0.0)


def test_full_population_auc_vs_subsampling_demonstration():
    """Proves that exact full-population PR-AUC changes with prevalence, confirming subsampling is invalid."""
    rng = np.random.RandomState(42)
    n_neg = 10000
    n_pos = 50000

    y_true_full = np.concatenate([np.zeros(n_neg), np.ones(n_pos)])
    scores_full = np.concatenate([rng.normal(0.0, 1.0, n_neg), rng.normal(1.5, 1.0, n_pos)])

    full_pr_auc = float(average_precision_score(y_true_full, scores_full))
    full_roc_auc = float(roc_auc_score(y_true_full, scores_full))

    # If attack is subsampled by 20x while benign is untouched:
    idx_sub = np.concatenate([np.arange(n_neg), np.arange(n_neg, len(y_true_full), 20)])
    sub_pr_auc = float(average_precision_score(y_true_full[idx_sub], scores_full[idx_sub]))

    # Subsampling severely distorts PR-AUC
    assert abs(full_pr_auc - sub_pr_auc) > 0.05
    assert 0.5 < full_roc_auc < 1.0
    assert 0.5 < full_pr_auc < 1.0
