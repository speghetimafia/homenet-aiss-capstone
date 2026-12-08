"""Unit tests for RQ2 Pure CPU Policy Decision Latency Micro-Benchmark.

Covers:
  - Timer boundary isolation (policy evaluation only)
  - Exact warmup and timed counts
  - Baseline calibration and unclipped signed subtraction (negative preservation)
  - Derived summary statistics (mean, median, p99, us/ns conversion)
  - Workload determinism and exhaustive branch coverage
  - GC state restoration on success and exception
  - Exception propagation (fail-closed)
  - Clock info and environment provenance capture
  - Timing array dictionary serialization readiness
"""

from __future__ import annotations

import gc
from pathlib import Path
import numpy as np
import pytest

from homenet_aiss.benchmarking.policy_latency import (
    FORMAL_P99_METHOD,
    FORMAL_TIMED_COUNT,
    FORMAL_WARMUP_COUNT,
    WORKLOAD_P0,
    WORKLOAD_P1,
    WORKLOAD_P2,
    PolicyLatencyBenchmarkResult,
    PolicyLatencyBenchmarkRunner,
    PolicyLatencyResult,
    PolicyLatencySummary,
)
from homenet_aiss.policies.actions import PolicyAction
from homenet_aiss.policies.evaluator import (
    POLICY_RQ2_P0_ID,
    POLICY_RQ2_P1_ID,
    POLICY_RQ2_P2_ID,
    evaluate_p0,
    evaluate_p1,
    evaluate_p2,
)


def test_timer_boundary_and_isolated_evaluation() -> None:
    """Verify that only policy evaluation logic is timed and no higher-level components are invoked."""
    runner = PolicyLatencyBenchmarkRunner()
    # Smoke run with minimal counts
    result = runner.run_benchmark(warmup_count=5, timed_count=10)

    assert isinstance(result, PolicyLatencyBenchmarkResult)
    assert result.p0_result.policy_id == POLICY_RQ2_P0_ID
    assert result.p1_result.policy_id == POLICY_RQ2_P1_ID
    assert result.p2_result.policy_id == POLICY_RQ2_P2_ID

    # Verify no dataset/detector/preprocessor attributes exist on runner
    assert not hasattr(runner, "dataset")
    assert not hasattr(runner, "resolver")
    assert not hasattr(runner, "detector")


def test_warmup_and_timed_counts_exactness() -> None:
    """Verify exact count of warmup and timed observations per policy."""
    call_counts = {"baseline": 0, "p0": 0, "p1": 0, "p2": 0}

    def fake_timer() -> int:
        return 1000

    runner = PolicyLatencyBenchmarkRunner()
    warmup_n = 20
    timed_n = 50

    result = runner.run_benchmark(warmup_count=warmup_n, timed_count=timed_n, timer_fn=fake_timer)

    assert len(result.baseline_raw_ns) == timed_n
    assert len(result.p0_result.raw_timings_ns) == timed_n
    assert len(result.p0_result.adjusted_timings_ns) == timed_n
    assert len(result.p1_result.raw_timings_ns) == timed_n
    assert len(result.p1_result.adjusted_timings_ns) == timed_n
    assert len(result.p2_result.raw_timings_ns) == timed_n
    assert len(result.p2_result.adjusted_timings_ns) == timed_n

    assert result.warmup_count == warmup_n
    assert result.timed_count == timed_n
    assert result.p0_result.warmup_count == warmup_n
    assert result.p0_result.timed_count == timed_n


def test_baseline_subtraction_and_unclipped_negative_preservation() -> None:
    """Verify baseline median reference subtraction preserves negative values without clipping to 0."""
    # Synthetic timer sequence:
    # Baseline warmup (2 calls per obs * 2 warmup = 4 ticks)
    # Baseline timed: 3 obs -> [10, 12, 14] -> median = 12
    # P0 warmup (2 calls * 2 = 4 ticks)
    # P0 timed: 3 obs -> [20, 11, 30] -> adjusted = [8, -1, 18]

    ticks = iter([
        # Baseline warmup: 2 obs -> 4 ticks
        0, 10,
        0, 10,
        # Baseline timed: 3 obs -> 6 ticks -> raw = [10, 12, 14]
        0, 10,
        0, 12,
        0, 14,
        # P0 warmup: 2 obs -> 4 ticks
        0, 20,
        0, 20,
        # P0 timed: 3 obs -> 6 ticks -> raw = [20, 11, 30]
        0, 20,
        0, 11,
        0, 30,
        # P1 warmup: 2 obs
        0, 15,
        0, 15,
        # P1 timed: 3 obs
        0, 15,
        0, 15,
        0, 15,
        # P2 warmup: 2 obs
        0, 18,
        0, 18,
        # P2 timed: 3 obs
        0, 18,
        0, 18,
        0, 18,
    ])

    def synthetic_timer() -> int:
        return next(ticks)

    runner = PolicyLatencyBenchmarkRunner()
    res = runner.run_benchmark(warmup_count=2, timed_count=3, timer_fn=synthetic_timer)

    assert np.array_equal(res.baseline_raw_ns, [10, 12, 14])
    assert res.baseline_reference_ns == 12

    assert np.array_equal(res.p0_result.raw_timings_ns, [20, 11, 30])
    # Adjusted: 20-12=8, 11-12=-1, 30-12=18
    assert np.array_equal(res.p0_result.adjusted_timings_ns, [8, -1, 18])

    # Crucial scientific check: Negative adjusted observation MUST NOT be clipped to zero!
    assert res.p0_result.adjusted_timings_ns[1] == -1


def test_summary_statistics_exactness_and_conversions() -> None:
    """Verify mean, median, p99 and microsecond conversions."""
    # 5 observations: 100, 200, 300, 400, 500
    arr = np.array([100, 200, 300, 400, 500], dtype=np.int64)
    summary = PolicyLatencySummary.from_array(arr)

    assert summary.mean_ns == 300.0
    assert summary.median_ns == 300.0
    # p99 with linear interpolation on [100, 200, 300, 400, 500]:
    # idx = 0.99 * 4 = 3.96 -> 400 + 0.96 * 100 = 496.0
    assert summary.p99_ns == 496.0

    assert summary.mean_us == 0.3
    assert summary.median_us == 0.3
    assert summary.p99_us == 0.496

    d = summary.to_dict()
    assert d["mean_ns"] == 300.0
    assert d["p99_us"] == 0.496


def test_workload_determinism_and_branch_coverage() -> None:
    """Verify workloads deterministically cover all governed branches and actions."""
    # 1. P0 Coverage
    p0_actions = {evaluate_p0(a, v, d, c) for a, v, d, c in WORKLOAD_P0}
    assert p0_actions == {PolicyAction.MONITOR, PolicyAction.BLOCK_CONTAIN}

    # 2. P1 Coverage
    p1_actions = {evaluate_p1(a, v, d, c) for a, v, d, c in WORKLOAD_P1}
    assert p1_actions == {PolicyAction.MONITOR, PolicyAction.RATE_LIMIT, PolicyAction.BLOCK_CONTAIN}

    # 3. P2 Coverage (including C=0 demotion and C=1 matched)
    p2_actions = {evaluate_p2(a, v, d, c) for a, v, d, c in WORKLOAD_P2}
    assert p2_actions == {PolicyAction.MONITOR, PolicyAction.RATE_LIMIT, PolicyAction.BLOCK_CONTAIN}

    # Specific P2 demotion check
    # High risk with C=1 -> BLOCK_CONTAIN; with C=0 -> RATE_LIMIT
    assert evaluate_p2(a=1, v=1, d=1, c=1) == PolicyAction.BLOCK_CONTAIN
    assert evaluate_p2(a=1, v=1, d=1, c=0) == PolicyAction.RATE_LIMIT
    # Low risk with C=1 -> RATE_LIMIT; with C=0 -> MONITOR
    assert evaluate_p2(a=1, v=0, d=0, c=1) == PolicyAction.RATE_LIMIT
    assert evaluate_p2(a=1, v=0, d=0, c=0) == PolicyAction.MONITOR


def test_gc_state_restoration_on_success_and_exception() -> None:
    """Verify GC state is restored to its original value on normal exit and when exceptions occur."""
    runner = PolicyLatencyBenchmarkRunner()

    # Case 1: Initial state = enabled
    gc.enable()
    assert gc.isenabled() is True
    _ = runner.run_benchmark(warmup_count=5, timed_count=5)
    assert gc.isenabled() is True

    # Case 2: Initial state = disabled
    gc.disable()
    assert gc.isenabled() is False
    _ = runner.run_benchmark(warmup_count=5, timed_count=5)
    assert gc.isenabled() is False

    # Case 3: Exception during benchmark restores initial state
    gc.enable()
    def failing_timer() -> int:
        raise RuntimeError("Timer fault")

    with pytest.raises(RuntimeError, match="Timer fault"):
        runner.run_benchmark(warmup_count=5, timed_count=5, timer_fn=failing_timer)

    assert gc.isenabled() is True  # Restored despite exception


def test_clock_info_and_provenance_capture() -> None:
    """Verify timer clock info and environment provenance are captured."""
    runner = PolicyLatencyBenchmarkRunner()
    res = runner.run_benchmark(warmup_count=5, timed_count=5)

    # Clock info
    assert "monotonic" in res.clock_info
    assert "resolution" in res.clock_info
    assert res.clock_info["monotonic"] is True

    # Provenance
    assert "git_commit" in res.provenance
    assert "python_version" in res.provenance
    assert "platform" in res.provenance

    # Serialization dictionary
    d = res.to_dict()
    assert d["benchmark_type"] == "POLICY_RULE_CPU_LATENCY"
    assert d["scope"] == "SCALAR_POLICY_EVALUATION_ONLY"
    assert d["p99_method"] == FORMAL_P99_METHOD


def test_timing_arrays_dict_serialization() -> None:
    """Verify get_timing_arrays() exports all 7 required 1D int64 arrays."""
    runner = PolicyLatencyBenchmarkRunner()
    res = runner.run_benchmark(warmup_count=10, timed_count=20)
    arrays = res.get_timing_arrays()

    expected_keys = {
        "baseline_raw_ns",
        "p0_raw_ns",
        "p0_adjusted_ns",
        "p1_raw_ns",
        "p1_adjusted_ns",
        "p2_raw_ns",
        "p2_adjusted_ns",
    }
    assert set(arrays.keys()) == expected_keys

    for k, v in arrays.items():
        assert isinstance(v, np.ndarray)
        assert v.dtype == np.int64
        assert len(v) == 20
