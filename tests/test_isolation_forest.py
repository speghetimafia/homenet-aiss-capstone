"""Test Isolation Forest detector, deterministic seeds, score orientation, and ablations."""

import numpy as np
import pytest
from homenet_aiss.models.isolation_forest import TrackAIsolationForest


def test_if_frozen_parameters_and_deterministic_output():
    rng = np.random.RandomState(42)
    X = rng.randn(100, 115)

    if1 = TrackAIsolationForest.create_primary(seed=42)
    if1.fit(X)
    scores1 = if1.decision_function(X)

    if2 = TrackAIsolationForest.create_primary(seed=42)
    if2.fit(X)
    scores2 = if2.decision_function(X)

    # Same seed -> exact deterministic output
    assert np.allclose(scores1, scores2)
    assert if1.n_estimators == 100
    assert if1.max_samples == "auto"
    assert if1.max_features == 1.0
    assert if1.bootstrap is False
    assert if1.contamination == "auto"


def test_if_score_orientation():
    rng = np.random.RandomState(42)
    # Normality distribution
    X_train = rng.randn(200, 115)
    model = TrackAIsolationForest.create_primary(seed=42)
    model.fit(X_train)

    # Normal samples vs extreme anomalous outliers
    normal_samples = rng.randn(10, 115)
    extreme_outliers = rng.randn(10, 115) * 50.0 + 100.0

    normal_scores = model.decision_function(normal_samples)
    outlier_scores = model.decision_function(extreme_outliers)

    # Anomaly scores must be higher for outliers (S_IF = -score_samples)
    assert np.mean(outlier_scores) > np.mean(normal_scores)


def test_if_ablations():
    abl_est200 = TrackAIsolationForest.create_ablation_est200(seed=42)
    assert abl_est200.n_estimators == 200
    assert abl_est200.max_samples == "auto"

    abl_samp512 = TrackAIsolationForest.create_ablation_samp512(seed=42)
    assert abl_samp512.n_estimators == 100
    assert abl_samp512.max_samples == 512
