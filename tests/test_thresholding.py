"""Test validation empirical quantile thresholding (q=0.01, q=0.05) with linear interpolation."""

import numpy as np
import pytest
from homenet_aiss.evaluation.thresholding import ThresholdSelector


def test_threshold_selection_linear_quantile():
    # 1000 uniform random scores between 0 and 1
    scores = np.linspace(0.001, 1.0, 1000)

    tau_01 = ThresholdSelector.select_threshold(scores, q=0.01, method="linear")
    tau_05 = ThresholdSelector.select_threshold(scores, q=0.05, method="linear")

    # 1 - 0.01 = 0.99th quantile, 1 - 0.05 = 0.95th quantile
    assert np.isclose(tau_01, 0.99, atol=0.01)
    assert np.isclose(tau_05, 0.95, atol=0.01)
    assert tau_01 > tau_05

    # Binary decisions
    decisions = ThresholdSelector.apply_threshold(scores, tau_01)
    # Approximately 10 samples (1%) should exceed tau_01
    assert np.sum(decisions == 1) == 10
