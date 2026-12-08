"""Unit and integration tests for RQ4 pilot calibration runner components (Attempt 003)."""

from __future__ import annotations

import multiprocessing as mp
import os
import queue
import sys
import threading
import time
from pathlib import Path
import numpy as np
import pytest

# Ensure repository root is on sys.path
repo_root = Path(__file__).resolve().parents[1]
if str(repo_root) not in sys.path:
    sys.path.insert(0, str(repo_root))

from homenet_aiss.demo.artifact_resolver import ArtifactResolver
from homenet_aiss.demo.engine import OfflineDecisionEngine
from scripts.research.run_rq4_pilot import (
    PhaseAwareResourceSampler,
    S4PipelineEvaluator,
    enforce_single_thread_controls,
    get_git_commit_sha,
    run_single_condition_attempt003,
)


def test_thread_environment_controls():
    env = enforce_single_thread_controls()
    assert env["omp_num_threads"] == "1"
    assert env["openblas_num_threads"] == "1"
    assert env["mkl_num_threads"] == "1"
    assert env["torch_threads"] == 1
    assert env["torch_interop_threads"] == 1
    assert env["cpu_affinity_state"] == "CPU_AFFINITY_NOT_CONTROLLED"


def test_git_commit_sha_capture():
    sha = get_git_commit_sha()
    assert len(sha) == 40, f"Expected 40-char SHA, got {sha}"


def test_s4_pipeline_parity_with_demo_engine():
    resolver = ArtifactResolver()
    artifacts = resolver.resolve_device("Danmini_Doorbell", ae_seed=42)

    pilot_evaluator = S4PipelineEvaluator(artifacts)
    demo_engine = OfflineDecisionEngine(artifacts)

    fixture_path = Path("fixtures/demo/danmini_validation_sample_10.csv")
    import pandas as pd
    df = pd.read_csv(fixture_path)

    for i in range(len(df)):
        row_arr = df.iloc[i].to_numpy(dtype=np.float64)

        pilot_res = pilot_evaluator.evaluate_single_record(row_arr, v=1, d=1)
        demo_res = demo_engine.evaluate(row_arr, v=1, d=1, policy="all")[0]

        assert pytest.approx(pilot_res["s_if"]) == demo_res["detector_results"]["isolation_forest"]["score"]
        assert pilot_res["a_if"] == demo_res["detector_results"]["isolation_forest"]["anomaly_decision"]
        assert pytest.approx(pilot_res["s_ae"]) == demo_res["detector_results"]["autoencoder"]["score"]
        assert pilot_res["a_ae"] == demo_res["detector_results"]["autoencoder"]["anomaly_decision"]
        assert pilot_res["c"] == demo_res["detector_results"]["detector_consensus"]["c"]
        assert pilot_res["r"] == demo_res["context"]["composite_risk_r"]
        assert pilot_res["p0"] == demo_res["policy_decisions"]["P0"]
        assert pilot_res["p1"] == demo_res["policy_decisions"]["P1"]
        assert pilot_res["p2"] == demo_res["policy_decisions"]["P2"]


def test_run_single_condition_attempt003_atomic_queue_and_id_accounting():
    resolver = ArtifactResolver()
    artifacts = resolver.resolve_device("Danmini_Doorbell", ae_seed=42)
    evaluator = S4PipelineEvaluator(artifacts)

    dummy_features = np.zeros((20, 115), dtype=np.float64)

    # 1. Sub-saturation condition (10 rec/s for 1s, queue cap 50)
    res_sub = run_single_condition_attempt003(
        condition_id="test_sub_001",
        evaluator=evaluator,
        workload_features=dummy_features,
        target_rate=10.0,
        duration_s=1.0,
        queue_capacity=50,
        warmup_n=5,
        drain_safety_timeout_s=5.0,
    )
    assert res_sub["accounting_status"] == "VALID"
    acc_sub = res_sub["accounting"]
    assert acc_sub["submitted"] == acc_sub["accepted"]
    assert acc_sub["dropped"] == 0
    assert acc_sub["total_processed"] == acc_sub["accepted"]
    assert acc_sub["residual_queue_final"] == 0

    # 2. Overload condition with strict queue cap 5 (200 rec/s for 0.5s)
    res_over = run_single_condition_attempt003(
        condition_id="test_over_001",
        evaluator=evaluator,
        workload_features=dummy_features,
        target_rate=200.0,
        duration_s=0.5,
        queue_capacity=5,
        warmup_n=5,
        drain_safety_timeout_s=10.0,
    )
    assert res_over["accounting_status"] == "VALID"
    acc_over = res_over["accounting"]
    assert acc_over["submitted"] == acc_over["accepted"] + acc_over["dropped"]
    assert acc_over["dropped"] > 0
    assert acc_over["total_processed"] == acc_over["accepted"]
    assert acc_over["residual_queue_final"] == 0
    assert acc_over["outstanding_accepted_work_at_measurement_end"] <= 5 + 1


def test_resource_sampler_condition_and_phase_tagging():
    sampler = PhaseAwareResourceSampler(interval_s=0.02)
    sampler.set_condition_context("cond_001", "WARMUP")
    sampler.start()
    time.sleep(0.05)
    sampler.set_condition_context("cond_001", "MEASUREMENT")
    time.sleep(0.05)
    sampler.set_condition_context("cond_001", "DRAIN")
    time.sleep(0.05)
    samples = sampler.stop()

    phases = set(s["phase"] for s in samples)
    conds = set(s["condition_id"] for s in samples)
    assert "WARMUP" in phases
    assert "MEASUREMENT" in phases
    assert "DRAIN" in phases
    assert "cond_001" in conds
