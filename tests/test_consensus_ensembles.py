"""Test consensus C, OR ensemble, and AND ensemble truth tables."""

import numpy as np
import pytest
from homenet_aiss.evaluation.consensus import DetectorConsensusEvaluator
from homenet_aiss.evaluation.metrics import EvaluationMetrics


def test_consensus_and_ensembles_truth_table():
    # IF: [0, 0, 1, 1]
    # AE: [0, 1, 0, 1]
    dec_if = np.array([0, 0, 1, 1])
    dec_ae = np.array([0, 1, 0, 1])

    # Consensus C = 1 when IF == AE else 0
    c = DetectorConsensusEvaluator.compute_consensus(dec_if, dec_ae)
    assert np.array_equal(c, np.array([1, 0, 0, 1]))

    # OR ensemble = 1 when IF == 1 or AE == 1
    ens_or = DetectorConsensusEvaluator.compute_or_ensemble(dec_if, dec_ae)
    assert np.array_equal(ens_or, np.array([0, 1, 1, 1]))

    # AND ensemble = 1 when IF == 1 and AE == 1
    ens_and = DetectorConsensusEvaluator.compute_and_ensemble(dec_if, dec_ae)
    assert np.array_equal(ens_and, np.array([0, 0, 0, 1]))


def test_evaluation_metrics_macro_f1():
    y_true = np.array([0, 0, 1, 1])
    y_pred = np.array([0, 1, 1, 1])

    metrics = EvaluationMetrics.compute_metrics(y_true, y_pred)
    assert metrics["TP"] == 2
    assert metrics["FP"] == 1
    assert metrics["TN"] == 1
    assert metrics["FN"] == 0
    assert np.isclose(metrics["precision"], 2 / 3)
    assert np.isclose(metrics["recall"], 1.0)
    assert np.isclose(metrics["FPR"], 0.5)

    device_f1s = {
        "dev1": 0.90,
        "dev2": 0.80,
        "dev3": 0.70,
    }
    macro_f1 = EvaluationMetrics.compute_macro_f1(device_f1s)
    assert np.isclose(macro_f1, 0.80)
