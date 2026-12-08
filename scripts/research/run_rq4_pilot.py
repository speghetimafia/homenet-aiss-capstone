#!/usr/bin/env python3
"""Governed RQ4 Systems Calibration Pilot Runner (Attempt 003).

Atomic Multiprocessing Queue Capacity, Attempt-ID Traceability, and Complete Artifact Persistence.
Characterizes throughput, latency distribution, queuing dynamics, resource consumption,
and input-record loss envelope for the integrated HomeNet-AiSS S4 decision pipeline.

Role: PILOT_ONLY (Calibration and Saturation Bracketing).
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import logging
import multiprocessing as mp
import os
import queue
import subprocess
import sys
import threading
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

import numpy as np
import torch

from homenet_aiss.benchmarking.resource_profiler import DevelopmentHostFingerprint, ResourceProfiler
from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.demo.artifact_resolver import ArtifactResolver, DeviceRuntimeArtifacts
from homenet_aiss.demo.engine import OfflineDecisionEngine

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("rq4_pilot")


# --- Threading & Environment Controls ---
def enforce_single_thread_controls() -> dict[str, Any]:
    """Enforces single-threaded CPU execution controls and records active settings."""
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["MKL_NUM_THREADS"] = "1"
    os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
    os.environ["NUMEXPR_NUM_THREADS"] = "1"

    torch.set_num_threads(1)
    try:
        torch.set_num_interop_threads(1)
    except RuntimeError:
        pass

    phys_cores, log_threads = DevelopmentHostFingerprint.detect_cpu_topology()

    return {
        "omp_num_threads": os.environ.get("OMP_NUM_THREADS"),
        "openblas_num_threads": os.environ.get("OPENBLAS_NUM_THREADS"),
        "mkl_num_threads": os.environ.get("MKL_NUM_THREADS"),
        "torch_threads": torch.get_num_threads(),
        "torch_interop_threads": torch.get_num_interop_threads(),
        "cpu_count_logical": log_threads,
        "cpu_count_physical": phys_cores,
        "cpu_affinity_state": "CPU_AFFINITY_NOT_CONTROLLED",
    }


def get_git_commit_sha() -> str:
    """Returns the current Git HEAD commit SHA for provenance capture."""
    try:
        res = subprocess.run(["git", "rev-parse", "HEAD"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        return res.stdout.strip()
    except Exception:
        return "UNKNOWN_GIT_COMMIT"


class S4PipelineEvaluator:
    """Evaluates the full integrated core decision pipeline (S4) on single flow records."""

    def __init__(self, artifacts: DeviceRuntimeArtifacts) -> None:
        self.artifacts = artifacts
        self.engine = OfflineDecisionEngine(artifacts)

    def evaluate_single_record(self, raw_115_features: np.ndarray, v: int = 1, d: int = 1) -> dict[str, Any]:
        """Executes full S4 pipeline on a 1D or 2D 115-element float array using the canonical OfflineDecisionEngine."""
        res_list = self.engine.evaluate(raw_input=raw_115_features, v=v, d=d, policy="all")
        record = res_list[0]
        return {
            "s_if": record["detector_results"]["isolation_forest"]["score"],
            "a_if": record["detector_results"]["isolation_forest"]["anomaly_decision"],
            "s_ae": record["detector_results"]["autoencoder"]["score"],
            "a_ae": record["detector_results"]["autoencoder"]["anomaly_decision"],
            "c": record["detector_results"]["detector_consensus"]["c"],
            "r": record["context"]["composite_risk_r"],
            "p0": record["policy_decisions"]["P0"],
            "p1": record["policy_decisions"]["P1"],
            "p2": record["policy_decisions"]["P2"],
        }


def atomic_producer_process(
    workload_features: np.ndarray,
    target_rate: float,
    duration_s: float,
    input_queue: mp.Queue,
    start_barrier: mp.Barrier,
    results_pipe: mp.connection.Connection,
) -> None:
    """Atomic load generator running in an isolated process. Enforces DROP_NEW strictly via queue.Full."""
    start_barrier.wait()

    total_rows = len(workload_features)
    interval_ns = int(1e9 / target_rate)
    start_ns = time.perf_counter_ns()
    end_ns = start_ns + int(duration_s * 1e9)

    idx = 0
    attempt_id = 0
    next_deadline_ns = start_ns

    submitted = 0
    accepted = 0
    dropped = 0
    accepted_ids: list[int] = []
    dropped_ids: list[int] = []
    lateness_samples: list[int] = []

    while time.perf_counter_ns() < end_ns:
        now = time.perf_counter_ns()
        sleep_remaining_s = (next_deadline_ns - now) / 1e9
        if sleep_remaining_s > 0.001:
            time.sleep(sleep_remaining_s - 0.0005)
        while time.perf_counter_ns() < next_deadline_ns:
            pass

        enqueue_time_ns = time.perf_counter_ns()
        lateness_ns = enqueue_time_ns - next_deadline_ns
        lateness_samples.append(lateness_ns)

        row = workload_features[idx % total_rows]
        curr_attempt_id = attempt_id
        attempt_id += 1
        submitted += 1

        # Atomic Queue Admission: pure put_nowait with queue.Full handling (NO qsize() precheck)
        try:
            input_queue.put_nowait((curr_attempt_id, enqueue_time_ns, next_deadline_ns, row))
            accepted += 1
            accepted_ids.append(curr_attempt_id)
        except queue.Full:
            dropped += 1
            dropped_ids.append(curr_attempt_id)

        idx += 1
        next_deadline_ns += interval_ns

    producer_end_ns = time.perf_counter_ns()
    results_pipe.send({
        "submitted": submitted,
        "accepted": accepted,
        "dropped": dropped,
        "accepted_ids": accepted_ids,
        "dropped_ids": dropped_ids,
        "producer_start_ns": start_ns,
        "producer_end_ns": producer_end_ns,
        "lateness_samples_ns": lateness_samples,
    })
    results_pipe.close()


class PhaseAwareResourceSampler(threading.Thread):
    """Samples process CPU% and RSS memory at regular intervals tagged by active execution phase."""

    def __init__(self, interval_s: float = 0.1) -> None:
        super().__init__(daemon=True)
        self.interval_s = interval_s
        self.profiler = ResourceProfiler(device="cpu")
        self.stop_event = threading.Event()
        self.current_phase = "WARMUP"
        self.condition_id = "INIT"
        self.samples: list[dict[str, Any]] = []

    def set_condition_context(self, condition_id: str, phase: str) -> None:
        self.condition_id = condition_id
        self.current_phase = phase

    def run(self) -> None:
        _ = self.profiler.get_current_memory_telemetry()
        while not self.stop_event.is_set():
            time.sleep(self.interval_s)
            now_ns = time.perf_counter_ns()
            mem_data = self.profiler.get_current_memory_telemetry()
            self.samples.append({
                "condition_id": self.condition_id,
                "timestamp_ns": now_ns,
                "phase": self.current_phase,
                "cpu_percent": mem_data.get("process_cpu_percent") or 0.0,
                "rss_mb": mem_data.get("rss_mb") or 0.0,
            })

    def stop(self) -> list[dict[str, Any]]:
        self.stop_event.set()
        self.join(timeout=1.0)
        return self.samples


def run_single_condition_attempt003(
    condition_id: str,
    evaluator: S4PipelineEvaluator,
    workload_features: np.ndarray,
    target_rate: float,
    duration_s: float = 10.0,
    queue_capacity: int = 1000,
    warmup_n: int = 100,
    drain_safety_timeout_s: float = 60.0,
) -> dict[str, Any]:
    """Runs a single condition with exact atomic queue capacity and attempt-ID tracking."""
    sampler = PhaseAwareResourceSampler(interval_s=0.1)
    sampler.set_condition_context(condition_id, "WARMUP")
    sampler.start()

    # 1. Warmup
    for i in range(warmup_n):
        evaluator.evaluate_single_record(workload_features[i % len(workload_features)])

    # 2. Setup Exact Multiprocessing Queue (maxsize == queue_capacity strictly)
    input_queue: mp.Queue = mp.Queue(maxsize=queue_capacity)
    start_barrier = mp.Barrier(2)
    parent_pipe, child_pipe = mp.Pipe()

    # 3. Launch Isolated Producer
    producer_proc = mp.Process(
        target=atomic_producer_process,
        args=(
            workload_features,
            target_rate,
            duration_s,
            input_queue,
            start_barrier,
            child_pipe,
        ),
        daemon=True,
    )
    producer_proc.start()

    # 4. Synchronize Start of MEASUREMENT Phase
    timing_records: list[dict[str, Any]] = []
    processed_attempt_ids: list[int] = []

    sampler.set_condition_context(condition_id, "MEASUREMENT")
    start_barrier.wait()
    measurement_start_ns = time.perf_counter_ns()
    measurement_end_target_ns = measurement_start_ns + int(duration_s * 1e9)

    # 5. Worker Loop (Measurement Window)
    while time.perf_counter_ns() < measurement_end_target_ns:
        try:
            item = input_queue.get(timeout=0.01)
        except queue.Empty:
            continue

        attempt_id, t_enqueue, t_sched, row = item
        t_start = time.perf_counter_ns()
        _ = evaluator.evaluate_single_record(row)
        t_end = time.perf_counter_ns()

        phase = "MEASUREMENT" if t_end <= measurement_end_target_ns else "DRAIN"
        timing_records.append({
            "attempt_id": attempt_id,
            "phase": phase,
            "enqueue_ns": t_enqueue,
            "sched_deadline_ns": t_sched,
            "start_ns": t_start,
            "end_ns": t_end,
        })
        processed_attempt_ids.append(attempt_id)

    measurement_actual_end_ns = time.perf_counter_ns()
    measurement_duration_s = (measurement_actual_end_ns - measurement_start_ns) / 1e9

    producer_proc.join(timeout=5.0)
    producer_report = parent_pipe.recv()
    parent_pipe.close()

    submitted = producer_report["submitted"]
    accepted = producer_report["accepted"]
    dropped = producer_report["dropped"]
    accepted_ids = producer_report["accepted_ids"]
    dropped_ids = producer_report["dropped_ids"]
    lateness_samples = np.array(producer_report["lateness_samples_ns"], dtype=np.int64)

    completed_during_measurement = len([r for r in timing_records if r["phase"] == "MEASUREMENT"])
    outstanding_accepted_work_at_measurement_end = accepted - completed_during_measurement

    # 6. DRAIN Phase (Drain all remaining accepted items)
    sampler.set_condition_context(condition_id, "DRAIN")
    drain_start_ns = time.perf_counter_ns()
    drain_deadline = time.time() + drain_safety_timeout_s
    drain_timed_out = False

    while len(timing_records) < accepted:
        if time.time() > drain_deadline:
            drain_timed_out = True
            break
        try:
            item = input_queue.get(timeout=0.05)
        except queue.Empty:
            if input_queue.empty() and len(timing_records) == accepted:
                break
            continue

        attempt_id, t_enqueue, t_sched, row = item
        t_start = time.perf_counter_ns()
        _ = evaluator.evaluate_single_record(row)
        t_end = time.perf_counter_ns()

        timing_records.append({
            "attempt_id": attempt_id,
            "phase": "DRAIN",
            "enqueue_ns": t_enqueue,
            "sched_deadline_ns": t_sched,
            "start_ns": t_start,
            "end_ns": t_end,
        })
        processed_attempt_ids.append(attempt_id)

    drain_end_ns = time.perf_counter_ns()
    drain_duration_s = (drain_end_ns - drain_start_ns) / 1e9
    resource_samples = sampler.stop()

    post_measurement_completions = len([r for r in timing_records if r["phase"] == "DRAIN"])
    total_processed = len(timing_records)
    residual_queue_final = accepted - total_processed

    # 7. Rigorous Invariant Validation
    accounting_status = "VALID"
    accounting_errors = []

    if submitted != accepted + dropped:
        accounting_errors.append(f"submitted ({submitted}) != accepted ({accepted}) + dropped ({dropped})")
    if total_processed != accepted:
        accounting_errors.append(f"total_processed ({total_processed}) != accepted ({accepted})")
    if residual_queue_final != 0:
        accounting_errors.append(f"residual_queue_final ({residual_queue_final}) != 0")
    if not set(accepted_ids).isdisjoint(set(dropped_ids)):
        accounting_errors.append("Accepted and dropped ID sets overlap")
    if set(accepted_ids) | set(dropped_ids) != set(range(submitted)):
        accounting_errors.append("Union of accepted and dropped IDs does not equal full submitted range")
    if processed_attempt_ids != accepted_ids:
        accounting_errors.append("Processed sequence IDs do not exactly match accepted ID sequence")
    if outstanding_accepted_work_at_measurement_end > queue_capacity + 1:
        accounting_errors.append(f"Outstanding backlog ({outstanding_accepted_work_at_measurement_end}) exceeded queue capacity ({queue_capacity})")
    if drain_timed_out:
        accounting_errors.append("DRAIN phase timed out")

    if accounting_errors:
        accounting_status = "INVALID"
        logger.error("Condition %s invariant errors: %s", condition_id, accounting_errors)

    # 8. Metric Calculation
    offered_rate = submitted / measurement_duration_s if measurement_duration_s > 0 else 0.0
    measurement_completion_rate = completed_during_measurement / measurement_duration_s if measurement_duration_s > 0 else 0.0
    measurement_drop_rate = dropped / submitted if submitted > 0 else 0.0

    all_service_ns = np.array([r["end_ns"] - r["start_ns"] for r in timing_records], dtype=np.int64)
    meas_queue_wait_ns = np.array([r["start_ns"] - r["enqueue_ns"] for r in timing_records if r["phase"] == "MEASUREMENT"], dtype=np.int64)
    all_queue_wait_ns = np.array([r["start_ns"] - r["enqueue_ns"] for r in timing_records], dtype=np.int64)

    meas_res = [s for s in resource_samples if s["phase"] == "MEASUREMENT"]
    meas_cpu = [s["cpu_percent"] for s in meas_res if s["cpu_percent"] > 0] or [0.0]
    meas_rss = [s["rss_mb"] for s in meas_res if s["rss_mb"] > 0] or [0.0]

    return {
        "condition_id": condition_id,
        "target_offered_rate": target_rate,
        "accounting_status": accounting_status,
        "accounting_errors": accounting_errors,
        "measurement_duration_s": measurement_duration_s,
        "drain_duration_s": drain_duration_s,
        "accounting": {
            "submitted": submitted,
            "accepted": accepted,
            "dropped": dropped,
            "completed_during_measurement": completed_during_measurement,
            "post_measurement_completions": post_measurement_completions,
            "total_processed": total_processed,
            "outstanding_accepted_work_at_measurement_end": outstanding_accepted_work_at_measurement_end,
            "residual_queue_final": residual_queue_final,
        },
        "rates": {
            "actual_offered_rate": offered_rate,
            "measurement_completion_rate": measurement_completion_rate,
            "measurement_drop_rate": measurement_drop_rate,
        },
        "scheduler_lateness_ns": {
            "median": float(np.median(lateness_samples)) if len(lateness_samples) > 0 else 0.0,
            "p95": float(np.percentile(lateness_samples, 95)) if len(lateness_samples) > 0 else 0.0,
            "p99": float(np.percentile(lateness_samples, 99)) if len(lateness_samples) > 0 else 0.0,
            "max": float(np.max(lateness_samples)) if len(lateness_samples) > 0 else 0.0,
        },
        "service_latency_ms": {
            "mean": float(np.mean(all_service_ns) / 1e6) if len(all_service_ns) > 0 else 0.0,
            "median": float(np.median(all_service_ns) / 1e6) if len(all_service_ns) > 0 else 0.0,
            "p95": float(np.percentile(all_service_ns, 95) / 1e6) if len(all_service_ns) > 0 else 0.0,
            "p99": float(np.percentile(all_service_ns, 99) / 1e6) if len(all_service_ns) > 0 else 0.0,
            "max": float(np.max(all_service_ns) / 1e6) if len(all_service_ns) > 0 else 0.0,
        },
        "queue_wait_ms": {
            "measurement_population": {
                "mean": float(np.mean(meas_queue_wait_ns) / 1e6) if len(meas_queue_wait_ns) > 0 else 0.0,
                "median": float(np.median(meas_queue_wait_ns) / 1e6) if len(meas_queue_wait_ns) > 0 else 0.0,
                "p95": float(np.percentile(meas_queue_wait_ns, 95) / 1e6) if len(meas_queue_wait_ns) > 0 else 0.0,
                "p99": float(np.percentile(meas_queue_wait_ns, 99) / 1e6) if len(meas_queue_wait_ns) > 0 else 0.0,
            },
            "all_accepted_population": {
                "mean": float(np.mean(all_queue_wait_ns) / 1e6) if len(all_queue_wait_ns) > 0 else 0.0,
                "median": float(np.median(all_queue_wait_ns) / 1e6) if len(all_queue_wait_ns) > 0 else 0.0,
                "p95": float(np.percentile(all_queue_wait_ns, 95) / 1e6) if len(all_queue_wait_ns) > 0 else 0.0,
                "p99": float(np.percentile(all_queue_wait_ns, 99) / 1e6) if len(all_queue_wait_ns) > 0 else 0.0,
            }
        },
        "resources_measurement_phase": {
            "cpu_percent_mean": float(np.mean(meas_cpu)),
            "cpu_percent_peak": float(np.max(meas_cpu)),
            "rss_mb_mean": float(np.mean(meas_rss)),
            "rss_mb_peak": float(np.max(meas_rss)),
        },
        "raw_timings": timing_records,
        "resource_samples": resource_samples,
        "scheduler_lateness_raw_ns": lateness_samples,
    }


def main():
    parser = argparse.ArgumentParser(description="RQ4 Pilot Calibration Benchmark (Attempt 003)")
    parser.add_argument("--device", default="Danmini_Doorbell", help="Governed device profile")
    parser.add_argument("--duration", type=float, default=10.0, help="Measurement duration per rate (s)")
    parser.add_argument("--repetitions", type=int, default=5, help="Repetitions per rate")
    parser.add_argument("--queue-capacity", type=int, default=1000, help="Bounded queue size")
    parser.add_argument("--output-dir", type=str, default="research/results/rq4/pilot/HN-AISS-R4-PILOT-20260818-001/attempt_003")
    args = parser.parse_args()

    out_dir = Path(args.output_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    utc_start = datetime.datetime.now(datetime.timezone.utc).isoformat()
    git_sha = get_git_commit_sha()
    thread_env = enforce_single_thread_controls()
    logger.info("Starting Attempt 003 at Git SHA: %s", git_sha)
    logger.info("Thread environment: %s", thread_env)

    # Baseline memory before artifact resolution
    proc = ResourceProfiler(device="cpu")
    baseline_mem_pre_load = proc.get_current_memory_telemetry().get("rss_mb")

    # Load artifacts and workload
    resolver = ArtifactResolver()
    artifacts = resolver.resolve_device(args.device, ae_seed=42)
    evaluator = S4PipelineEvaluator(artifacts)

    baseline_mem_post_load = proc.get_current_memory_telemetry().get("rss_mb")

    workload_path = Path("research/workloads/rq1-resource/workload_raw_Danmini_Doorbell.npz")
    workload_npz = np.load(workload_path)
    workload_features = workload_npz["features"]
    logger.info("Loaded workload: %d rows from %s", len(workload_features), workload_path)

    # Attempt 003 focused rates: 50, 60, 100, 200 rec/s
    candidate_rates = [50.0, 60.0, 100.0, 200.0]

    # Pre-generate deterministic run schedule BEFORE execution
    perm_schedules = [
        [50.0, 60.0, 100.0, 200.0],
        [200.0, 100.0, 60.0, 50.0],
        [60.0, 200.0, 50.0, 100.0],
        [100.0, 50.0, 200.0, 60.0],
        [50.0, 100.0, 60.0, 200.0],
    ]

    run_schedule = []
    cond_counter = 0
    for rep in range(args.repetitions):
        schedule = perm_schedules[rep % len(perm_schedules)]
        for rate in schedule:
            cond_counter += 1
            run_schedule.append({
                "condition_id": f"cond_{cond_counter:03d}_rep{rep+1}_rate{int(rate)}",
                "repetition": rep + 1,
                "target_rate": rate,
            })

    schedule_path = out_dir / "run_schedule.json"
    with open(schedule_path, "w", encoding="utf-8") as f:
        json.dump(run_schedule, f, indent=2)
    logger.info("Saved pre-generated run schedule (%d conditions) to %s", len(run_schedule), schedule_path)

    all_results: list[dict[str, Any]] = []
    raw_timing_dict: dict[str, Any] = {}
    accounting_validation: list[dict[str, Any]] = []
    all_resource_samples: list[dict[str, Any]] = []
    all_scheduler_samples: dict[str, Any] = {}

    logger.info("Executing RQ4 Pilot Calibration (Attempt 003) across %d conditions...", len(run_schedule))

    for item in run_schedule:
        cond_id = item["condition_id"]
        rep = item["repetition"]
        rate = item["target_rate"]

        logger.info("=== Running %s: Rate=%.1f rec/s, Rep=%d ===", cond_id, rate, rep)
        res = run_single_condition_attempt003(
            condition_id=cond_id,
            evaluator=evaluator,
            workload_features=workload_features,
            target_rate=rate,
            duration_s=args.duration,
            queue_capacity=args.queue_capacity,
            warmup_n=100,
        )

        timings = res.pop("raw_timings")
        res_samples = res.pop("resource_samples")
        lateness_raw = res.pop("scheduler_lateness_raw_ns")

        res_record = {
            "repetition": rep,
            **res,
        }
        all_results.append(res_record)

        raw_timing_dict[f"{cond_id}_attempt_id"] = np.array([r["attempt_id"] for r in timings], dtype=np.int64)
        raw_timing_dict[f"{cond_id}_phase"] = np.array([1 if r["phase"] == "MEASUREMENT" else 2 for r in timings], dtype=np.int8)
        raw_timing_dict[f"{cond_id}_enqueue_ns"] = np.array([r["enqueue_ns"] for r in timings], dtype=np.int64)
        raw_timing_dict[f"{cond_id}_sched_deadline_ns"] = np.array([r["sched_deadline_ns"] for r in timings], dtype=np.int64)
        raw_timing_dict[f"{cond_id}_start_ns"] = np.array([r["start_ns"] for r in timings], dtype=np.int64)
        raw_timing_dict[f"{cond_id}_end_ns"] = np.array([r["end_ns"] for r in timings], dtype=np.int64)
        raw_timing_dict[f"{cond_id}_scheduler_lateness_ns"] = lateness_raw

        all_resource_samples.extend(res_samples)
        all_scheduler_samples[cond_id] = {
            "target_rate": rate,
            "repetition": rep,
            "lateness_median_ns": float(np.median(lateness_raw)),
            "lateness_p99_ns": float(np.percentile(lateness_raw, 99)),
            "lateness_max_ns": float(np.max(lateness_raw)),
        }

        accounting_validation.append({
            "condition_id": cond_id,
            "repetition": rep,
            "target_rate": rate,
            "status": res["accounting_status"],
            "accounting": res["accounting"],
            "errors": res["accounting_errors"],
        })

        logger.info(
            "Finished %s: Offered=%.1f, MeasCompletionRate=%.1f, DropRate=%.2f%%, SvcMedian=%.2fms, OutstandingBacklog=%d, Status=%s",
            cond_id,
            res["rates"]["actual_offered_rate"],
            res["rates"]["measurement_completion_rate"],
            res["rates"]["measurement_drop_rate"] * 100,
            res["service_latency_ms"]["median"],
            res["accounting"]["outstanding_accepted_work_at_measurement_end"],
            res["accounting_status"],
        )

    utc_end = datetime.datetime.now(datetime.timezone.utc).isoformat()

    # Save raw timing arrays NPZ
    npz_path = out_dir / "raw_latency_samples.npz"
    np.savez_compressed(npz_path, **raw_timing_dict)
    logger.info("Saved raw timing arrays to %s", npz_path)

    # Save raw resource samples JSON
    res_path = out_dir / "resource_samples.json"
    with open(res_path, "w", encoding="utf-8") as f:
        json.dump(all_resource_samples, f, indent=2)
    logger.info("Saved %d raw resource samples to %s", len(all_resource_samples), res_path)

    # Save scheduler samples JSON
    sched_path = out_dir / "scheduler_samples.json"
    with open(sched_path, "w", encoding="utf-8") as f:
        json.dump(all_scheduler_samples, f, indent=2)

    # Save summary metrics JSON
    summary_path = out_dir / "summary_metrics.json"
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2)
    logger.info("Saved summary metrics to %s", summary_path)

    # Save accounting validation JSON
    acc_path = out_dir / "accounting_validation.json"
    with open(acc_path, "w", encoding="utf-8") as f:
        json.dump(accounting_validation, f, indent=2)

    # Save environment manifest
    env_path = out_dir / "environment_manifest.json"
    with open(env_path, "w", encoding="utf-8") as f:
        json.dump({
            "pilot_id": "HN-AISS-R4-PILOT-20260818-001",
            "attempt": "attempt_003",
            "git_commit_sha": git_sha,
            "utc_start": utc_start,
            "utc_end": utc_end,
            "os_name": os.uname().sysname,
            "os_release": os.uname().release,
            "machine": os.uname().machine,
            "cpu_physical_cores": thread_env["cpu_count_physical"],
            "cpu_logical_threads": thread_env["cpu_count_logical"],
            "python_version": sys.version,
            "numpy_version": np.__version__,
            "torch_version": torch.__version__,
            "thread_controls": thread_env,
            "cpu_affinity": thread_env["cpu_affinity_state"],
            "multiprocessing_start_method": mp.get_start_method(),
            "queue_implementation": f"multiprocessing.Queue(maxsize={args.queue_capacity})",
            "queue_capacity": args.queue_capacity,
            "baseline_rss_pre_load_mb": baseline_mem_pre_load,
            "baseline_rss_post_load_mb": baseline_mem_post_load,
        }, f, indent=2)

    # Save pilot configuration
    config_path = out_dir / "pilot_config.json"
    with open(config_path, "w", encoding="utf-8") as f:
        json.dump({
            "experiment_id": "HN-AISS-R4-PILOT-20260818-001",
            "attempt": "attempt_003",
            "role": "PILOT_ONLY",
            "device": args.device,
            "candidate_rates": candidate_rates,
            "measurement_duration_seconds": args.duration,
            "repetitions": args.repetitions,
            "queue_capacity": args.queue_capacity,
            "git_commit_sha": git_sha,
            "generator_isolation": "MULTIPROCESSING_PRODUCER",
            "thread_environment": thread_env,
        }, f, indent=2)

    logger.info("Attempt 003 execution complete. Summary ready.")


if __name__ == "__main__":
    main()
