"""Isolated Pure CPU Policy Decision Latency Micro-Benchmark for RQ2.

This module benchmarks the execution latency of the frozen scalar policy evaluation
logic (P0, P1, P2) in isolated CPU-only userspace.

Scientific & Engineering Boundary:
1. Measures POLICY_RULE_CPU_LATENCY only (scalar evaluate_policy execution in memory).
2. Does NOT measure end-to-end response latency, network containment latency, packet queueing,
   firewall enforcement (iptables/nftables), API transport, or scenario orchestration.
3. Zero dataset access, zero detector inference, zero feature extraction, zero I/O in the timed loop.
4. Input values are pre-resident in memory prior to timing.
5. Employs a null-timer baseline calibration and subtraction rule with unclipped signed values.
"""

from __future__ import annotations

from dataclasses import dataclass
import datetime
import gc
from pathlib import Path
import time
from typing import Any, Callable, Final, Sequence
import numpy as np

from homenet_aiss.core.provenance import EnvironmentProvenance
from homenet_aiss.policies.actions import PolicyAction
from homenet_aiss.policies.evaluator import (
    POLICY_RQ2_P0_ID,
    POLICY_RQ2_P1_ID,
    POLICY_RQ2_P2_ID,
    evaluate_p0,
    evaluate_p1,
    evaluate_p2,
    evaluate_policy,
)

FORMAL_WARMUP_COUNT: Final[int] = 10000
FORMAL_TIMED_COUNT: Final[int] = 100000
FORMAL_P99_METHOD: Final[str] = "linear"

# Pre-defined deterministic workloads covering the governed branch space
WORKLOAD_P0: Final[tuple[tuple[int, int, int, int], ...]] = (
    (0, 0, 0, 0),  # A=0 -> MONITOR
    (1, 0, 0, 0),  # A=1 -> BLOCK_CONTAIN
)

WORKLOAD_P1: Final[tuple[tuple[int, int, int, int], ...]] = (
    (0, 0, 0, 0),  # A=0 -> MONITOR
    (1, 0, 0, 0),  # A=1, R=0 (<=1) -> RATE_LIMIT
    (1, 1, 0, 0),  # A=1, R=1 (<=1) -> RATE_LIMIT
    (1, 1, 1, 0),  # A=1, R=2 (>=2) -> BLOCK_CONTAIN
    (1, 3, 3, 0),  # A=1, R=6 (>=2) -> BLOCK_CONTAIN
)

WORKLOAD_P2: Final[tuple[tuple[int, int, int, int], ...]] = (
    (0, 0, 0, 0),  # A=0, C=0 -> MONITOR
    (0, 0, 0, 1),  # A=0, C=1 -> MONITOR
    (1, 0, 0, 1),  # A=1, R=0, C=1 -> RATE_LIMIT
    (1, 0, 0, 0),  # A=1, R=0, C=0 -> MONITOR (demoted)
    (1, 1, 1, 1),  # A=1, R=2, C=1 -> BLOCK_CONTAIN
    (1, 1, 1, 0),  # A=1, R=2, C=0 -> RATE_LIMIT (demoted)
    (1, 3, 3, 1),  # A=1, R=6, C=1 -> BLOCK_CONTAIN
    (1, 3, 3, 0),  # A=1, R=6, C=0 -> RATE_LIMIT (demoted)
)


def _noop() -> None:
    """Minimal no-op callable for null timer baseline calibration."""
    pass


@dataclass(frozen=True)
class PolicyLatencySummary:
    """Statistical summary of latency observations in nanoseconds and microseconds."""

    mean_ns: float
    median_ns: float
    p99_ns: float
    mean_us: float
    median_us: float
    p99_us: float

    @classmethod
    def from_array(cls, values_ns: np.ndarray) -> PolicyLatencySummary:
        """Computes summary statistics from an array of nanosecond observations."""
        if len(values_ns) == 0:
            return cls(0.0, 0.0, 0.0, 0.0, 0.0, 0.0)

        mean_ns = float(np.mean(values_ns))
        median_ns = float(np.median(values_ns))
        p99_ns = float(np.quantile(values_ns, 0.99, method=FORMAL_P99_METHOD))

        return cls(
            mean_ns=mean_ns,
            median_ns=median_ns,
            p99_ns=p99_ns,
            mean_us=mean_ns / 1000.0,
            median_us=median_ns / 1000.0,
            p99_us=p99_ns / 1000.0,
        )

    def to_dict(self) -> dict[str, float]:
        return {
            "mean_ns": self.mean_ns,
            "median_ns": self.median_ns,
            "p99_ns": self.p99_ns,
            "mean_us": self.mean_us,
            "median_us": self.median_us,
            "p99_us": self.p99_us,
        }


@dataclass(frozen=True)
class PolicyLatencyResult:
    """Full benchmark result for a single response policy."""

    policy_id: str
    warmup_count: int
    timed_count: int
    workload_cases: list[dict[str, int]]
    raw_timings_ns: np.ndarray  # int64
    adjusted_timings_ns: np.ndarray  # int64 (signed, unclipped)
    raw_summary: PolicyLatencySummary
    adjusted_summary: PolicyLatencySummary
    baseline_reference_ns: int
    gc_policy: str
    accumulator_checksum: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "policy_id": self.policy_id,
            "warmup_count": self.warmup_count,
            "timed_count": self.timed_count,
            "workload_cases": self.workload_cases,
            "raw_summary": self.raw_summary.to_dict(),
            "adjusted_summary": self.adjusted_summary.to_dict(),
            "baseline_reference_ns": self.baseline_reference_ns,
            "gc_policy": self.gc_policy,
            "accumulator_checksum": self.accumulator_checksum,
        }


@dataclass(frozen=True)
class PolicyLatencyBenchmarkResult:
    """Aggregate benchmark results for P0, P1, P2 along with baseline calibration and provenance."""

    benchmark_timestamp_utc: str
    warmup_count: int
    timed_count: int
    gc_policy: str
    p99_method: str
    clock_info: dict[str, Any]
    baseline_raw_ns: np.ndarray  # int64
    baseline_summary: PolicyLatencySummary
    baseline_reference_ns: int
    p0_result: PolicyLatencyResult
    p1_result: PolicyLatencyResult
    p2_result: PolicyLatencyResult
    provenance: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return {
            "benchmark_timestamp_utc": self.benchmark_timestamp_utc,
            "benchmark_type": "POLICY_RULE_CPU_LATENCY",
            "scope": "SCALAR_POLICY_EVALUATION_ONLY",
            "warmup_count": self.warmup_count,
            "timed_count": self.timed_count,
            "gc_policy": self.gc_policy,
            "p99_method": self.p99_method,
            "clock_info": self.clock_info,
            "baseline_summary": self.baseline_summary.to_dict(),
            "baseline_reference_ns": self.baseline_reference_ns,
            "p0": self.p0_result.to_dict(),
            "p1": self.p1_result.to_dict(),
            "p2": self.p2_result.to_dict(),
            "provenance": self.provenance,
        }

    def get_timing_arrays(self) -> dict[str, np.ndarray]:
        """Returns dictionary of raw and adjusted timing arrays for NPZ serialization."""
        return {
            "baseline_raw_ns": self.baseline_raw_ns,
            "p0_raw_ns": self.p0_result.raw_timings_ns,
            "p0_adjusted_ns": self.p0_result.adjusted_timings_ns,
            "p1_raw_ns": self.p1_result.raw_timings_ns,
            "p1_adjusted_ns": self.p1_result.adjusted_timings_ns,
            "p2_raw_ns": self.p2_result.raw_timings_ns,
            "p2_adjusted_ns": self.p2_result.adjusted_timings_ns,
        }


class PolicyLatencyBenchmarkRunner:
    """Runs isolated micro-benchmarks measuring scalar policy evaluation CPU latency."""

    def __init__(self, repo_root: Path | str | None = None) -> None:
        self.repo_root = Path(repo_root or Path(__file__).resolve().parents[3]).resolve()
        self.provenance_tracker = EnvironmentProvenance(self.repo_root)

    def _benchmark_null_baseline(
        self,
        warmup_count: int,
        timed_count: int,
        timer_fn: Callable[[], int] = time.perf_counter_ns,
    ) -> np.ndarray:
        """Executes warmup and timed loops for null timer baseline."""
        # 1. Warmup
        for _ in range(warmup_count):
            t0 = timer_fn()
            _noop()
            t1 = timer_fn()
            _ = t1 - t0

        # 2. Timed observations
        timings = np.empty(timed_count, dtype=np.int64)
        for i in range(timed_count):
            t0 = timer_fn()
            _noop()
            t1 = timer_fn()
            timings[i] = t1 - t0

        return timings

    def _benchmark_policy(
        self,
        policy_id: str,
        eval_fn: Callable[..., PolicyAction],
        workload: Sequence[tuple[int, int, int, int]],
        warmup_count: int,
        timed_count: int,
        baseline_reference_ns: int,
        gc_policy_str: str,
        timer_fn: Callable[[], int] = time.perf_counter_ns,
    ) -> PolicyLatencyResult:
        """Executes warmup and timed loops for a single policy."""
        n_workload = len(workload)
        workload_cases = [
            {"a": item[0], "v": item[1], "d": item[2], "c": item[3]}
            for item in workload
        ]

        # 1. Warmup loop
        warmup_checksum = 0
        for i in range(warmup_count):
            a, v, d, c = workload[i % n_workload]
            t0 = timer_fn()
            action = eval_fn(a, v, d, c)
            t1 = timer_fn()
            _ = t1 - t0
            warmup_checksum += int(action.value)

        # 2. Timed loop
        raw_timings = np.empty(timed_count, dtype=np.int64)
        timed_checksum = 0

        for i in range(timed_count):
            a, v, d, c = workload[i % n_workload]
            t0 = timer_fn()
            action = eval_fn(a, v, d, c)
            t1 = timer_fn()
            raw_timings[i] = t1 - t0
            timed_checksum += int(action.value)

        # 3. Compute adjusted timings (signed, unclipped)
        adjusted_timings = raw_timings - baseline_reference_ns

        # 4. Derived summaries
        raw_summary = PolicyLatencySummary.from_array(raw_timings)
        adjusted_summary = PolicyLatencySummary.from_array(adjusted_timings)

        return PolicyLatencyResult(
            policy_id=policy_id,
            warmup_count=warmup_count,
            timed_count=timed_count,
            workload_cases=workload_cases,
            raw_timings_ns=raw_timings,
            adjusted_timings_ns=adjusted_timings,
            raw_summary=raw_summary,
            adjusted_summary=adjusted_summary,
            baseline_reference_ns=baseline_reference_ns,
            gc_policy=gc_policy_str,
            accumulator_checksum=timed_checksum,
        )

    def run_benchmark(
        self,
        warmup_count: int = FORMAL_WARMUP_COUNT,
        timed_count: int = FORMAL_TIMED_COUNT,
        timer_fn: Callable[[], int] = time.perf_counter_ns,
    ) -> PolicyLatencyBenchmarkResult:
        """Executes the full policy decision latency micro-benchmark suite."""
        timestamp_utc = datetime.datetime.now(datetime.timezone.utc).isoformat()
        clock_info = vars(time.get_clock_info("perf_counter"))
        gc_policy_str = "GC_DISABLED_DURING_TIMING_RESTORED_AFTERWARD"

        # Preserve initial GC state
        gc_was_enabled = gc.isenabled()
        gc.disable()

        try:
            # 1. Null timer baseline
            baseline_raw = self._benchmark_null_baseline(
                warmup_count=warmup_count,
                timed_count=timed_count,
                timer_fn=timer_fn,
            )
            baseline_summary = PolicyLatencySummary.from_array(baseline_raw)
            baseline_ref_ns = int(baseline_summary.median_ns)

            # 2. Benchmark P0
            p0_result = self._benchmark_policy(
                policy_id=POLICY_RQ2_P0_ID,
                eval_fn=lambda a, v, d, c: evaluate_p0(a=a, v=v, d=d, c=c),
                workload=WORKLOAD_P0,
                warmup_count=warmup_count,
                timed_count=timed_count,
                baseline_reference_ns=baseline_ref_ns,
                gc_policy_str=gc_policy_str,
                timer_fn=timer_fn,
            )

            # 3. Benchmark P1
            p1_result = self._benchmark_policy(
                policy_id=POLICY_RQ2_P1_ID,
                eval_fn=lambda a, v, d, c: evaluate_p1(a=a, v=v, d=d, c=c),
                workload=WORKLOAD_P1,
                warmup_count=warmup_count,
                timed_count=timed_count,
                baseline_reference_ns=baseline_ref_ns,
                gc_policy_str=gc_policy_str,
                timer_fn=timer_fn,
            )

            # 4. Benchmark P2
            p2_result = self._benchmark_policy(
                policy_id=POLICY_RQ2_P2_ID,
                eval_fn=lambda a, v, d, c: evaluate_p2(a=a, v=v, d=d, c=c),
                workload=WORKLOAD_P2,
                warmup_count=warmup_count,
                timed_count=timed_count,
                baseline_reference_ns=baseline_ref_ns,
                gc_policy_str=gc_policy_str,
                timer_fn=timer_fn,
            )
        finally:
            # Always restore GC state
            if gc_was_enabled:
                gc.enable()

        provenance_data = self.provenance_tracker.capture_provenance()

        return PolicyLatencyBenchmarkResult(
            benchmark_timestamp_utc=timestamp_utc,
            warmup_count=warmup_count,
            timed_count=timed_count,
            gc_policy=gc_policy_str,
            p99_method=FORMAL_P99_METHOD,
            clock_info=clock_info,
            baseline_raw_ns=baseline_raw,
            baseline_summary=baseline_summary,
            baseline_reference_ns=baseline_ref_ns,
            p0_result=p0_result,
            p1_result=p1_result,
            p2_result=p2_result,
            provenance=provenance_data,
        )
