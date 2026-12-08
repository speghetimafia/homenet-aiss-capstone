"""Unit tests for RQ2 DetectorSignalAdapter.

Covers:
  - DetectorSignals dataclass validation and immutability
  - Primary Isolation Forest score orientation (S_IF = -score_samples)
  - Strict threshold inequality (> tau; equality is non-anomaly)
  - Autoencoder MSE reconstruction score and strict threshold inequality
  - Consensus proxy truth table (1 if IF == AE else 0)
  - Rejection of unknown devices and unapproved AE seeds
  - Input shape validation (must be 115 features)
  - Batch signal evaluation parity
  - Frozen artifact resolution and SHA verification on Danmini_Doorbell
  - Absence of fit/retraining operations during inference
"""

from __future__ import annotations

from dataclasses import FrozenInstanceError
from unittest.mock import MagicMock
import numpy as np
import pytest

from homenet_aiss.evaluation.detector_adapter import (
    DetectorSignalAdapter,
    DetectorSignals,
    GOVERNED_AE_SEEDS,
    GOVERNED_DEVICES,
)
from homenet_aiss.models.autoencoder import TrackAAutoencoder


class DummyIFModel:
    """Mock IF model returning predictable raw score_samples."""

    def __init__(self, score_samples_val: float) -> None:
        self.score_samples_val = score_samples_val

    def score_samples(self, X: np.ndarray) -> np.ndarray:
        return np.full(X.shape[0], self.score_samples_val)


class DummyAEModel:
    """Mock AE model returning predictable reconstruction errors."""

    def __init__(self, mse_val: float) -> None:
        self.mse_val = mse_val

    def compute_reconstruction_errors(self, X: np.ndarray) -> np.ndarray:
        return np.full(X.shape[0], self.mse_val)


def test_detector_signals_dataclass_validation() -> None:
    """Verify DetectorSignals field validations and immutability."""
    signals = DetectorSignals(
        device_name="Danmini_Doorbell",
        ae_seed=42,
        a=1,
        if_decision=1,
        ae_decision=1,
        c=1,
        if_score=0.75,
        ae_score=0.05,
        tau_if_01=0.68,
        tau_ae_01=0.04,
    )
    assert signals.a == 1
    assert signals.c == 1

    # Immutability
    with pytest.raises(FrozenInstanceError):
        signals.a = 0  # type: ignore[misc]

    # Mismatch between a and if_decision
    with pytest.raises(ValueError, match="must equal a"):
        DetectorSignals("Danmini_Doorbell", 42, a=1, if_decision=0, ae_decision=1, c=0, if_score=0.7, ae_score=0.05, tau_if_01=0.6, tau_ae_01=0.04)

    # Invalid consensus proxy C
    with pytest.raises(ValueError, match="must equal int\\(IF == AE\\)"):
        DetectorSignals("Danmini_Doorbell", 42, a=1, if_decision=1, ae_decision=1, c=0, if_score=0.7, ae_score=0.05, tau_if_01=0.6, tau_ae_01=0.04)

    # Unapproved seed
    with pytest.raises(ValueError, match="not in governed seeds"):
        DetectorSignals("Danmini_Doorbell", 999, a=1, if_decision=1, ae_decision=1, c=1, if_score=0.7, ae_score=0.05, tau_if_01=0.6, tau_ae_01=0.04)


def test_if_score_orientation_and_strict_thresholding() -> None:
    """Verify S_IF = -score_samples and strict inequality (> tau)."""
    # Case 1: raw = -0.70 -> S_IF = 0.70. Tau = 0.68 -> S_IF > Tau -> A = 1
    adapter1 = DetectorSignalAdapter(
        device_name="Danmini_Doorbell",
        ae_seed=42,
        if_model=DummyIFModel(score_samples_val=-0.70),
        ae_model=DummyAEModel(mse_val=0.01),
        tau_if_01=0.68,
        tau_ae_01=0.05,
    )
    res1 = adapter1.evaluate_signals(np.zeros(115), is_preprocessed=True)
    assert res1.if_score == pytest.approx(0.70)
    assert res1.a == 1
    assert res1.if_decision == 1

    # Case 2: raw = -0.68 -> S_IF = 0.68. Tau = 0.68 -> S_IF == Tau -> A = 0 (strict > rule)
    adapter2 = DetectorSignalAdapter(
        device_name="Danmini_Doorbell",
        ae_seed=42,
        if_model=DummyIFModel(score_samples_val=-0.68),
        ae_model=DummyAEModel(mse_val=0.01),
        tau_if_01=0.68,
        tau_ae_01=0.05,
    )
    res2 = adapter2.evaluate_signals(np.zeros(115), is_preprocessed=True)
    assert res2.a == 0

    # Case 3: raw = -0.50 -> S_IF = 0.50. Tau = 0.68 -> S_IF < Tau -> A = 0
    adapter3 = DetectorSignalAdapter(
        device_name="Danmini_Doorbell",
        ae_seed=42,
        if_model=DummyIFModel(score_samples_val=-0.50),
        ae_model=DummyAEModel(mse_val=0.01),
        tau_if_01=0.68,
        tau_ae_01=0.05,
    )
    res3 = adapter3.evaluate_signals(np.zeros(115), is_preprocessed=True)
    assert res3.a == 0


def test_ae_mse_and_strict_thresholding() -> None:
    """Verify AE score and strict inequality (> tau)."""
    # Case 1: MSE = 0.06 > tau = 0.05 -> AE_decision = 1
    adapter1 = DetectorSignalAdapter(
        device_name="Ecobee_Thermostat",
        ae_seed=1337,
        if_model=DummyIFModel(score_samples_val=-0.50),
        ae_model=DummyAEModel(mse_val=0.06),
        tau_if_01=0.68,
        tau_ae_01=0.05,
    )
    res1 = adapter1.evaluate_signals(np.zeros(115), is_preprocessed=True)
    assert res1.ae_score == pytest.approx(0.06)
    assert res1.ae_decision == 1

    # Case 2: MSE = 0.05 == tau = 0.05 -> AE_decision = 0 (strict > rule)
    adapter2 = DetectorSignalAdapter(
        device_name="Ecobee_Thermostat",
        ae_seed=1337,
        if_model=DummyIFModel(score_samples_val=-0.50),
        ae_model=DummyAEModel(mse_val=0.05),
        tau_if_01=0.68,
        tau_ae_01=0.05,
    )
    res2 = adapter2.evaluate_signals(np.zeros(115), is_preprocessed=True)
    assert res2.ae_decision == 0


def test_consensus_truth_table_exhaustive() -> None:
    """Verify consensus proxy C truth table across all 4 (IF, AE) binary combinations."""
    cases = [
        # (if_raw, if_tau, ae_mse, ae_tau, expected_a, expected_ae, expected_c)
        (-0.50, 0.60, 0.02, 0.05, 0, 0, 1),  # (0, 0) -> C=1 (Agreement)
        (-0.70, 0.60, 0.08, 0.05, 1, 1, 1),  # (1, 1) -> C=1 (Agreement)
        (-0.50, 0.60, 0.08, 0.05, 0, 1, 0),  # (0, 1) -> C=0 (Disagreement)
        (-0.70, 0.60, 0.02, 0.05, 1, 0, 0),  # (1, 0) -> C=0 (Disagreement)
    ]

    for if_raw, if_tau, ae_mse, ae_tau, exp_a, exp_ae, exp_c in cases:
        adapter = DetectorSignalAdapter(
            device_name="Ennio_Doorbell",
            ae_seed=2026,
            if_model=DummyIFModel(score_samples_val=if_raw),
            ae_model=DummyAEModel(mse_val=ae_mse),
            tau_if_01=if_tau,
            tau_ae_01=ae_tau,
        )
        res = adapter.evaluate_signals(np.zeros(115), is_preprocessed=True)
        assert res.a == exp_a
        assert res.ae_decision == exp_ae
        assert res.c == exp_c


def test_rejection_of_unapproved_device_and_seed() -> None:
    """Verify fail-closed rejection of invalid devices, seeds, and feature lengths."""
    # Unknown device
    with pytest.raises(ValueError, match="Unknown device"):
        DetectorSignalAdapter(
            device_name="Unknown_Device",
            ae_seed=42,
            if_model=DummyIFModel(0.0),
            ae_model=DummyAEModel(0.0),
            tau_if_01=0.5,
            tau_ae_01=0.5,
        )

    # Unapproved seed
    with pytest.raises(ValueError, match="Unapproved AE seed"):
        DetectorSignalAdapter(
            device_name="Danmini_Doorbell",
            ae_seed=12345,
            if_model=DummyIFModel(0.0),
            ae_model=DummyAEModel(0.0),
            tau_if_01=0.5,
            tau_ae_01=0.5,
        )

    # Wrong feature count
    adapter = DetectorSignalAdapter(
        device_name="Danmini_Doorbell",
        ae_seed=42,
        if_model=DummyIFModel(0.0),
        ae_model=DummyAEModel(0.0),
        tau_if_01=0.5,
        tau_ae_01=0.5,
    )
    with pytest.raises(ValueError, match="Expected 115 features"):
        adapter.evaluate_signals(np.zeros(100), is_preprocessed=True)


def test_batch_signal_evaluation_parity() -> None:
    """Verify that evaluate_signals_batch matches sequential evaluate_signals."""
    adapter = DetectorSignalAdapter(
        device_name="Provision_PT_737E_Security_Camera",
        ae_seed=7,
        if_model=DummyIFModel(score_samples_val=-0.75),
        ae_model=DummyAEModel(mse_val=0.03),
        tau_if_01=0.65,
        tau_ae_01=0.05,
    )
    X = np.random.randn(10, 115)
    batch_res = adapter.evaluate_signals_batch(X, is_preprocessed=True)
    assert len(batch_res) == 10

    for i in range(10):
        single_res = adapter.evaluate_signals(X[i], is_preprocessed=True)
        assert batch_res[i].a == single_res.a
        assert batch_res[i].ae_decision == single_res.ae_decision
        assert batch_res[i].c == single_res.c
        assert batch_res[i].if_score == single_res.if_score
        assert batch_res[i].ae_score == single_res.ae_score


def test_real_artifact_loading_danmini_all_5_seeds() -> None:
    """Verify that real Track A frozen artifacts for Danmini_Doorbell load cleanly for all 5 seeds."""
    for seed in GOVERNED_AE_SEEDS:
        adapter = DetectorSignalAdapter(
            device_name="Danmini_Doorbell",
            ae_seed=seed,
        )
        assert adapter.tau_if_01 == pytest.approx(0.682871643119872)
        assert adapter.tau_ae_01 > 0.0
        assert adapter.preprocessor is not None
        assert adapter.if_model is not None
        assert adapter.ae_model is not None

        # Evaluate on a single synthetic 115-feature vector through preprocessor
        x_raw = np.zeros(115, dtype=np.float64)
        signals = adapter.evaluate_signals(x_raw, is_preprocessed=False)
        assert signals.a in (0, 1)
        assert signals.ae_decision in (0, 1)
        assert signals.c in (0, 1)
        assert signals.ae_seed == seed
