#!/usr/bin/env python3
"""Governed RQ4 Primary Systems Evaluation Benchmark Runner and Execution Engine.

Full 9-Device Operating Envelope Characterization across 8 Load Points x 5 Repetitions (360 Conditions).
Enforces exact half-open measurement interval [start_ns, scheduled_end_ns), gate authorization checks,
atomic queue capacity (1000 DROP_NEW), attempt-ID disjointness accounting closures,
timestamp-bounded resource metric isolation, nonblocking producer completion, safe queue drain,
reaping after complete drain, real drain timeout guards, S4 decision parity,
effective thread-pool limits (threadpoolctl limits=1), evaluator-ready post-load RSS,
consecutive-condition evaluator reuse, device-load event provenance,
and frozen resource metrics schema validation.

Role: PRIMARY_RQ4_SYSTEMS_EVIDENCE_RUNNER
"""

from __future__ import annotations

import os

# 1. CRITICAL: Configure single-thread and CPU-only environment variables BEFORE importing numerical libraries
os.environ["CUDA_VISIBLE_DEVICES"] = ""
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
os.environ["NUMEXPR_NUM_THREADS"] = "1"

import argparse
import datetime
import hashlib
import json
import logging
import multiprocessing as mp
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

import numpy as np
import torch
from threadpoolctl import threadpool_info, threadpool_limits

# Apply global threadpool limiter at module import time
GLOBAL_THREADPOOL_LIMITER = threadpool_limits(limits=1)
torch.set_num_threads(1)
try:
    torch.set_num_interop_threads(1)
except RuntimeError:
    pass

from homenet_aiss.benchmarking.resource_profiler import DevelopmentHostFingerprint, ResourceProfiler
from homenet_aiss.data.split_manager import FROZEN_BENIGN_COUNTS
from homenet_aiss.demo.artifact_resolver import ArtifactResolver, DeviceRuntimeArtifacts
from homenet_aiss.demo.engine import OfflineDecisionEngine

logger = logging.getLogger("rq4_primary")

CONTRACT_REL_PATH = "research/contracts/rq4-systems-evaluation-contract.json"
GATE_REL_PATH = "research/gates/rq4-extension-readiness.json"
WORKLOAD_DIR_REL_PATH = "research/workloads/rq1-resource"
WORKLOAD_MANIFEST_REL_PATH = "research/workloads/rq1-resource/workload-manifest.json"
TRACK_A_FREEZE_MANIFEST_REL_PATH = "research/contracts/track-a-freeze-manifest.json"
EXPECTED_CONTRACT_SHA256 = "4ccd739e1ce62d180d595dda3cf39b918085ce4c581991bef20028ac82314ef5"

EXPERIMENT_ID_REGEX = re.compile(r"^HN-AISS-R4-\d{8}-\d{3}$")
ATTEMPT_ID_REGEX = re.compile(r"^attempt_\d{3}$")

FROZEN_RESULT_REQUIRED_METRIC_FIELDS = [
    "target_offered_rate",
    "actual_offered_rate",
    "measurement_completion_rate",
    "measurement_drop_rate",
    "submitted",
    "accepted",
    "dropped",
    "completed_during_measurement",
    "post_measurement_completions",
    "outstanding_accepted_work_at_measurement_end",
    "drain_duration",
    "residual_queue_final",
    "service_time_p50_ms",
    "service_time_p95_ms",
    "service_time_p99_ms",
    "queue_wait_p50_ms",
    "queue_wait_p95_ms",
    "queue_wait_p99_ms",
    "total_latency_p50_ms",
    "total_latency_p95_ms",
    "total_latency_p99_ms",
    "scheduler_lateness_p99_ms",
    "s4_worker_cpu_percent_mean",
    "s4_worker_cpu_percent_peak",
    "s4_worker_rss_pre_load_mb",
    "s4_worker_rss_post_load_mb",
    "s4_worker_rss_mean_mb",
    "s4_worker_rss_peak_mb",
]


def validate_primary_result_schema(result: dict[str, Any]) -> None:
    """Validates that all required frozen metric fields are present in condition result."""
    missing = [k for k in FROZEN_RESULT_REQUIRED_METRIC_FIELDS if k not in result]
    if missing:
        raise ValueError(f"PRIMARY_RESULT_SCHEMA_VIOLATION: Missing required frozen metric fields: {missing}")


def get_git_commit_sha() -> str:
    """Returns the current Git HEAD commit SHA for provenance capture."""
    try:
        res = subprocess.run(["git", "rev-parse", "HEAD"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        return res.stdout.strip()
    except Exception:
        return "UNKNOWN_GIT_COMMIT"


def check_git_cleanliness() -> tuple[bool, str]:
    """Verifies that the git working tree is completely clean."""
    try:
        res = subprocess.run(["git", "status", "--porcelain"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        out = res.stdout.strip()
        clean = (len(out) == 0)
        return clean, out
    except Exception as e:
        return False, str(e)


def check_git_head_equals_origin_main() -> tuple[bool, str, str]:
    """Verifies that local HEAD equals origin/main commit SHA."""
    try:
        head = subprocess.run(["git", "rev-parse", "HEAD"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True).stdout.strip()
        origin_main = subprocess.run(["git", "rev-parse", "origin/main"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True).stdout.strip()
        return (head == origin_main), head, origin_main
    except Exception as e:
        return False, "ERROR", str(e)


def enforce_single_thread_controls() -> dict[str, Any]:
    """Enforces single-threaded CPU execution controls and records active settings."""
    global GLOBAL_THREADPOOL_LIMITER
    os.environ["CUDA_VISIBLE_DEVICES"] = ""
    os.environ["OMP_NUM_THREADS"] = "1"
    os.environ["OPENBLAS_NUM_THREADS"] = "1"
    os.environ["MKL_NUM_THREADS"] = "1"
    os.environ["VECLIB_MAXIMUM_THREADS"] = "1"
    os.environ["NUMEXPR_NUM_THREADS"] = "1"

    GLOBAL_THREADPOOL_LIMITER = threadpool_limits(limits=1)

    torch.set_num_threads(1)
    try:
        torch.set_num_interop_threads(1)
    except RuntimeError:
        pass

    phys_cores, log_threads = DevelopmentHostFingerprint.detect_cpu_topology()
    loaded_pools = threadpool_info()

    return {
        "requested_thread_controls": {
            "CUDA_VISIBLE_DEVICES": os.environ.get("CUDA_VISIBLE_DEVICES"),
            "OMP_NUM_THREADS": os.environ.get("OMP_NUM_THREADS"),
            "OPENBLAS_NUM_THREADS": os.environ.get("OPENBLAS_NUM_THREADS"),
            "MKL_NUM_THREADS": os.environ.get("MKL_NUM_THREADS"),
            "VECLIB_MAXIMUM_THREADS": os.environ.get("VECLIB_MAXIMUM_THREADS"),
            "NUMEXPR_NUM_THREADS": os.environ.get("NUMEXPR_NUM_THREADS"),
            "torch_threads": torch.get_num_threads(),
            "torch_interop_threads": torch.get_num_interop_threads(),
        },
        "observed_effective_thread_pools": loaded_pools,
        "effective_thread_control_status": "VERIFIED_ALL_APPLICABLE_POOLS_LE_1"
        if all(p.get("num_threads", 1) <= 1 for p in loaded_pools)
        else "VIOLATION_POOLS_EXCEED_1",
        "cpu_count_logical": log_threads,
        "cpu_count_physical": phys_cores,
        "cpu_affinity_state": "CPU_AFFINITY_NOT_CONTROLLED",
    }


def verify_effective_thread_limits() -> None:
    """Fail-closed assertion that all loaded numerical thread pools report num_threads <= 1 and CUDA is disabled."""
    if os.environ.get("CUDA_VISIBLE_DEVICES") != "":
        raise RuntimeError(
            f"PRIMARY_CPU_ONLY_BACKEND_VIOLATION: CUDA_VISIBLE_DEVICES must be empty for CPU-only primary execution, got '{os.environ.get('CUDA_VISIBLE_DEVICES')}'"
        )

    torch_threads = torch.get_num_threads()
    torch_interop = torch.get_num_interop_threads()
    if torch_threads > 1 or torch_interop > 1:
        raise RuntimeError(
            f"PRIMARY_EFFECTIVE_THREAD_CONTROL_VIOLATION: PyTorch threads exceed 1 (threads={torch_threads}, interop={torch_interop})"
        )

    pools = threadpool_info()
    for pool in pools:
        n_threads = pool.get("num_threads")
        if n_threads is not None and n_threads > 1:
            raise RuntimeError(
                f"PRIMARY_EFFECTIVE_THREAD_CONTROL_VIOLATION: Loaded pool '{pool.get('internal_api')}' ({pool.get('user_api')}) "
                f"reports num_threads={n_threads} > 1"
            )


class ContractLoader:
    """Loads and cryptographically validates the governing RQ4 research contract."""

    @staticmethod
    def load_and_verify(repo_root: Path) -> dict[str, Any]:
        contract_path = repo_root / CONTRACT_REL_PATH
        if not contract_path.exists():
            raise FileNotFoundError(f"Contract file missing: {contract_path}")

        contract_bytes = contract_path.read_bytes()
        actual_sha = hashlib.sha256(contract_bytes).hexdigest()

        if actual_sha != EXPECTED_CONTRACT_SHA256:
            raise ValueError(f"Contract SHA-256 mismatch! Expected {EXPECTED_CONTRACT_SHA256}, got {actual_sha}")

        data = json.loads(contract_bytes.decode("utf-8"))

        if data.get("record_version") != 3:
            raise ValueError(f"Contract record_version must be 3, got {data.get('record_version')}")
        if data.get("artifact_status") != "FROZEN_FOR_PRIMARY_EXECUTION":
            raise ValueError(f"Contract artifact_status must be FROZEN_FOR_PRIMARY_EXECUTION, got {data.get('artifact_status')}")

        # Check gate
        gate_path = repo_root / GATE_REL_PATH
        if not gate_path.exists():
            raise FileNotFoundError(f"Readiness gate file missing: {gate_path}")
        gate_data = json.loads(gate_path.read_text(encoding="utf-8"))

        if gate_data.get("active_contract_sha256") != actual_sha:
            raise ValueError(f"Gate active_contract_sha256 ({gate_data.get('active_contract_sha256')}) does not match contract SHA ({actual_sha})")

        return data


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
    """Atomic load generator running in an isolated process.

    Enforces exact half-open offered interval [start_ns, scheduled_measurement_end_ns)
    and atomic queue admission with DROP_NEW strictly via queue.Full.
    Guarantees queue-feeder delivery integrity without cancel_join_thread().
    """
    start_barrier.wait()

    total_rows = len(workload_features)
    interval_ns = int(1e9 / target_rate)
    start_ns = time.perf_counter_ns()
    scheduled_measurement_end_ns = start_ns + int(duration_s * 1e9)

    idx = 0
    attempt_id = 0
    next_deadline_ns = start_ns

    submitted = 0
    accepted = 0
    dropped = 0
    accepted_ids: list[int] = []
    dropped_ids: list[int] = []
    lateness_samples: list[int] = []

    while True:
        # Strict half-open boundary check: dispatch ONLY if deadline is strictly before scheduled end
        if next_deadline_ns >= scheduled_measurement_end_ns:
            break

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

    producer_stop_ns = time.perf_counter_ns()
    results_pipe.send({
        "submitted": submitted,
        "accepted": accepted,
        "dropped": dropped,
        "accepted_ids": accepted_ids,
        "dropped_ids": dropped_ids,
        "producer_start_ns": start_ns,
        "scheduled_measurement_end_ns": scheduled_measurement_end_ns,
        "producer_stop_ns": producer_stop_ns,
        "lateness_samples_ns": lateness_samples,
    })
    results_pipe.close()


class PhaseAwareResourceSampler(threading.Thread):
    """Samples process CPU% and RSS memory for the S4 worker process tagged by timestamp boundaries."""

    def __init__(self, interval_s: float = 0.05) -> None:
        super().__init__(daemon=True)
        self.interval_s = interval_s
        self.profiler = ResourceProfiler(device="cpu")
        self.stop_event = threading.Event()
        self.condition_id = "INIT"
        self.measurement_start_ns: Optional[int] = None
        self.scheduled_measurement_end_ns: Optional[int] = None
        self.samples: list[dict[str, Any]] = []

    def set_condition_context(
        self,
        condition_id: str,
        measurement_start_ns: Optional[int] = None,
        scheduled_measurement_end_ns: Optional[int] = None,
    ) -> None:
        self.condition_id = condition_id
        self.measurement_start_ns = measurement_start_ns
        self.scheduled_measurement_end_ns = scheduled_measurement_end_ns

    def run(self) -> None:
        _ = self.profiler.get_current_memory_telemetry()
        while not self.stop_event.is_set():
            now_ns = time.perf_counter_ns()
            mem_data = self.profiler.get_current_memory_telemetry()

            # Derive phase dynamically from timestamp boundaries
            if self.measurement_start_ns is not None and self.scheduled_measurement_end_ns is not None:
                if now_ns < self.measurement_start_ns:
                    phase = "PREMEASUREMENT"
                elif now_ns < self.scheduled_measurement_end_ns:
                    phase = "MEASUREMENT"
                else:
                    phase = "DRAIN"
            else:
                phase = "MEASUREMENT"

            self.samples.append({
                "condition_id": self.condition_id,
                "timestamp_ns": now_ns,
                "phase": phase,
                "cpu_percent": mem_data.get("process_cpu_percent") or 0.0,
                "rss_mb": mem_data.get("rss_mb") or 0.0,
            })
            time.sleep(self.interval_s)

    def stop(self) -> list[dict[str, Any]]:
        self.stop_event.set()
        self.join(timeout=1.0)
        return self.samples


def run_primary_condition(
    condition_id: str,
    device: str,
    load_id: str,
    target_rate: float,
    repetition: int,
    workload_features: np.ndarray,
    evaluator: S4PipelineEvaluator,
    duration_s: float = 10.0,
    warmup_decisions: int = 100,
    queue_capacity: int = 1000,
    v: int = 1,
    d: int = 1,
    drain_timeout_s: float = 60.0,
    rss_pre_load_mb: float = 0.0,
    rss_post_load_mb: float = 0.0,
    device_load_event_id: Optional[str] = None,
) -> dict[str, Any]:
    """Executes a single publication-grade benchmark condition with warmup, atomic queueing, and full drain."""
    # Enforce runtime threadpool limits fail-closed
    verify_effective_thread_limits()

    # 1. Warmup Phase (100 S4 decisions outside measurement window using passed evaluator)
    total_workload_rows = len(workload_features)
    for w_idx in range(warmup_decisions):
        w_row = workload_features[w_idx % total_workload_rows]
        _ = evaluator.evaluate_single_record(w_row, v=v, d=d)

    # 2. Setup Multiprocessing Channels
    input_queue = mp.Queue(maxsize=queue_capacity)
    start_barrier = mp.Barrier(2)
    results_pipe_recv, results_pipe_send = mp.Pipe(duplex=False)

    producer = mp.Process(
        target=atomic_producer_process,
        args=(workload_features, target_rate, duration_s, input_queue, start_barrier, results_pipe_send),
        daemon=True,
    )

    sampler_interval = min(0.05, duration_s / 5.0) if duration_s < 0.5 else 0.05
    sampler = PhaseAwareResourceSampler(interval_s=sampler_interval)

    producer_started = False
    sampler_started = False

    try:
        producer.start()
        producer_started = True

        # 3. Synchronize start barrier
        start_barrier.wait()
        parent_start_ns = time.perf_counter_ns()
        parent_scheduled_end_ns = parent_start_ns + int(duration_s * 1e9)

        sampler.set_condition_context(
            condition_id,
            measurement_start_ns=parent_start_ns,
            scheduled_measurement_end_ns=parent_scheduled_end_ns,
        )
        sampler.start()
        sampler_started = True

        processed_ids: list[int] = []
        service_times_ms: list[float] = []
        queue_waits_ms: list[float] = []
        total_latencies_ms: list[float] = []
        raw_timings: list[dict[str, Any]] = []

        # 4. Processing Loop: Nonblocking Producer Completion + Continuous Queue Drain
        producer_scheduling_complete = False
        producer_results: Optional[dict[str, Any]] = None

        while True:
            # Poll producer metadata nonblockingly (DO NOT join while backlog remains)
            if not producer_scheduling_complete:
                if results_pipe_recv.poll():
                    producer_results = results_pipe_recv.recv()
                    producer_scheduling_complete = True
                elif not producer.is_alive():
                    # Producer terminated prematurely before delivering metadata
                    producer.join(timeout=1.0)
                    if producer.exitcode != 0:
                        raise RuntimeError(f"CONDITION_INVALID_PRODUCER_FAILURE: Producer process exited prematurely with code {producer.exitcode}")
                    else:
                        raise RuntimeError("CONDITION_INVALID_PRODUCER_METADATA_MISSING: Producer process exited with code 0 before delivering results metadata")

            # Check drain safety timeout starting from parent_scheduled_end_ns
            now_ns = time.perf_counter_ns()
            if now_ns > parent_scheduled_end_ns:
                elapsed_drain_s = (now_ns - parent_scheduled_end_ns) / 1e9
                if elapsed_drain_s > drain_timeout_s:
                    if producer_results is not None and len(processed_ids) < producer_results["accepted"]:
                        raise TimeoutError(
                            f"CONDITION_INVALID_DRAIN_TIMEOUT: Drain phase exceeded safety timeout ({drain_timeout_s}s) "
                            f"with {producer_results['accepted'] - len(processed_ids)} items remaining"
                        )
                    elif producer_results is None:
                        raise TimeoutError(f"CONDITION_INVALID_DRAIN_TIMEOUT: Drain phase exceeded safety timeout ({drain_timeout_s}s) before producer metadata received")

            # Pop item from queue
            try:
                item = input_queue.get(timeout=0.02)
                attempt_id, enqueue_time_ns, deadline_ns, row = item

                service_start_ns = time.perf_counter_ns()
                eval_res = evaluator.evaluate_single_record(row, v=v, d=d)
                service_end_ns = time.perf_counter_ns()

                service_ms = (service_end_ns - service_start_ns) / 1e6
                queue_wait_ms = (service_start_ns - enqueue_time_ns) / 1e6
                total_lat_ms = (service_end_ns - enqueue_time_ns) / 1e6

                processed_ids.append(attempt_id)
                service_times_ms.append(service_ms)
                queue_waits_ms.append(queue_wait_ms)
                total_latencies_ms.append(total_lat_ms)

                raw_timings.append({
                    "attempt_id": attempt_id,
                    "scheduled_deadline_ns": deadline_ns,
                    "enqueue_time_ns": enqueue_time_ns,
                    "service_start_ns": service_start_ns,
                    "service_end_ns": service_end_ns,
                    "completed_phase": "PENDING",
                })
            except queue.Empty:
                pass

            # Safe completion: break ONLY when metadata is received AND all accepted work is processed
            if producer_scheduling_complete and producer_results is not None:
                if len(processed_ids) == producer_results["accepted"]:
                    break

        drain_end_ns = time.perf_counter_ns()
        resource_samples = sampler.stop()
        sampler_started = False

        if producer_results is None:
            raise RuntimeError("CONDITION_INVALID_PRODUCER_METADATA_MISSING: Producer metadata missing upon drain loop termination")

        # 5. Join and Reap Producer Process ONLY AFTER Accepted Work is Fully Drained
        producer.join(timeout=5.0)
        if producer.is_alive():
            producer.terminate()
            producer.join(timeout=1.0)
            raise RuntimeError(f"CONDITION_INVALID_PRODUCER_DID_NOT_EXIT: Producer process remained alive after all {producer_results['accepted']} accepted items were drained")

        if producer.exitcode != 0:
            raise RuntimeError(f"CONDITION_INVALID_PRODUCER_FAILURE: Producer process exited with code {producer.exitcode}")

        # Authoritative measurement window from producer timestamps
        meas_start_ns_auth = producer_results["producer_start_ns"]
        meas_end_ns_auth = producer_results["scheduled_measurement_end_ns"]
        actual_meas_duration_s = (meas_end_ns_auth - meas_start_ns_auth) / 1e9

        # 6. Classify Completion Population with Authoritative Half-Open Interval [start, end)
        completed_during_measurement = 0
        completed_during_drain = 0

        for timing in raw_timings:
            s_end = timing["service_end_ns"]
            if meas_start_ns_auth <= s_end < meas_end_ns_auth:
                timing["completed_phase"] = "MEASUREMENT"
                completed_during_measurement += 1
            else:
                timing["completed_phase"] = "DRAIN"
                completed_during_drain += 1

        # 7. Authoritative Invariant Proof (processed == accepted and producer exitcode == 0)
        submitted = producer_results["submitted"]
        accepted = producer_results["accepted"]
        dropped = producer_results["dropped"]
        accepted_ids = set(producer_results["accepted_ids"])
        dropped_ids = set(producer_results["dropped_ids"])
        processed_set = set(processed_ids)

        disjoint_closure = (len(accepted_ids.intersection(dropped_ids)) == 0)
        union_closure = (len(accepted_ids.union(dropped_ids)) == submitted)
        processed_closure = (processed_set == accepted_ids)
        no_duplicate_processed = (len(processed_ids) == len(processed_set))
        exact_count_match = (len(processed_ids) == accepted)
        producer_exit_ok = (producer.exitcode == 0)
        residual_queue_final = accepted - len(processed_ids)

        accounting_valid = (
            disjoint_closure
            and union_closure
            and processed_closure
            and no_duplicate_processed
            and exact_count_match
            and producer_exit_ok
            and (submitted == accepted + dropped)
            and (residual_queue_final == 0)
        )

        if not accounting_valid:
            raise ValueError(
                f"Accounting validation failed for {condition_id}: submitted={submitted}, accepted={accepted}, "
                f"dropped={dropped}, processed={len(processed_ids)}, disjoint={disjoint_closure}, union={union_closure}"
            )

        # 8. Strictly Timestamp-Bounded Resource Metric Filtering
        measurement_res_samples = [
            s for s in resource_samples
            if meas_start_ns_auth <= s["timestamp_ns"] < meas_end_ns_auth
        ]
        if not measurement_res_samples:
            raise ValueError(
                f"CONDITION_INVALID_RESOURCE_SAMPLES_EMPTY: No valid resource samples captured during authoritative "
                f"MEASUREMENT interval [{meas_start_ns_auth}, {meas_end_ns_auth}) for {condition_id}"
            )

        meas_cpus = [s["cpu_percent"] for s in measurement_res_samples]
        meas_rss = [s["rss_mb"] for s in measurement_res_samples]

        actual_offered_rate = submitted / actual_meas_duration_s
        measurement_completion_rate = completed_during_measurement / actual_meas_duration_s
        drop_rate = (dropped / submitted) if submitted > 0 else 0.0
        outstanding_at_measurement_end = accepted - completed_during_measurement
        drain_duration_s = (drain_end_ns - meas_end_ns_auth) / 1e9 if drain_end_ns > meas_end_ns_auth else 0.0

        lateness_samples_ms = [l / 1e6 for l in producer_results["lateness_samples_ns"]]

        result_payload = {
            "condition_id": condition_id,
            "device": device,
            "device_load_event_id": device_load_event_id,
            "load_id": load_id,
            "target_offered_rate": target_rate,
            "target_rate_rec_per_sec": target_rate,
            "actual_offered_rate": actual_offered_rate,
            "actual_offered_rate_rec_per_sec": actual_offered_rate,
            "measurement_completion_rate": measurement_completion_rate,
            "measurement_completion_rate_rec_per_sec": measurement_completion_rate,
            "measurement_drop_rate": drop_rate,
            "repetition": repetition,
            "status": "VALID",
            "duration_configured_s": duration_s,
            "actual_measurement_duration_s": actual_meas_duration_s,
            "measurement_start_ns": meas_start_ns_auth,
            "scheduled_measurement_end_ns": meas_end_ns_auth,
            "producer_stop_ns": producer_results["producer_stop_ns"],
            "drain_end_ns": drain_end_ns,
            "drain_duration": drain_duration_s,
            "drain_duration_s": drain_duration_s,
            "submitted": submitted,
            "accepted": accepted,
            "dropped": dropped,
            "completed_during_measurement": completed_during_measurement,
            "post_measurement_completions": completed_during_drain,
            "completed_during_drain": completed_during_drain,
            "processed_total": len(processed_ids),
            "outstanding_accepted_work_at_measurement_end": outstanding_at_measurement_end,
            "outstanding_at_measurement_end": outstanding_at_measurement_end,
            "residual_queue_final": residual_queue_final,
            "scheduler_lateness_p50_ms": float(np.percentile(lateness_samples_ms, 50)) if lateness_samples_ms else 0.0,
            "scheduler_lateness_p95_ms": float(np.percentile(lateness_samples_ms, 95)) if lateness_samples_ms else 0.0,
            "scheduler_lateness_p99_ms": float(np.percentile(lateness_samples_ms, 99)) if lateness_samples_ms else 0.0,
            "scheduler_lateness_max_ms": float(np.max(lateness_samples_ms)) if lateness_samples_ms else 0.0,
            "service_time_p50_ms": float(np.percentile(service_times_ms, 50)) if service_times_ms else 0.0,
            "service_time_p95_ms": float(np.percentile(service_times_ms, 95)) if service_times_ms else 0.0,
            "service_time_p99_ms": float(np.percentile(service_times_ms, 99)) if service_times_ms else 0.0,
            "queue_wait_p50_ms": float(np.percentile(queue_waits_ms, 50)) if queue_waits_ms else 0.0,
            "queue_wait_p95_ms": float(np.percentile(queue_waits_ms, 95)) if queue_waits_ms else 0.0,
            "queue_wait_p99_ms": float(np.percentile(queue_waits_ms, 99)) if queue_waits_ms else 0.0,
            "total_latency_p50_ms": float(np.percentile(total_latencies_ms, 50)) if total_latencies_ms else 0.0,
            "total_latency_p95_ms": float(np.percentile(total_latencies_ms, 95)) if total_latencies_ms else 0.0,
            "total_latency_p99_ms": float(np.percentile(total_latencies_ms, 99)) if total_latencies_ms else 0.0,
            "s4_worker_cpu_percent_mean": float(np.mean(meas_cpus)),
            "s4_worker_cpu_percent_peak": float(np.max(meas_cpus)),
            "s4_worker_rss_pre_load_mb": rss_pre_load_mb,
            "s4_worker_rss_post_load_mb": rss_post_load_mb,
            "s4_worker_rss_mean_mb": float(np.mean(meas_rss)),
            "s4_worker_rss_peak_mb": float(np.max(meas_rss)),
            "accounting_validation": {
                "disjoint_closure": disjoint_closure,
                "union_closure": union_closure,
                "processed_closure": processed_closure,
                "no_duplicate_processed": no_duplicate_processed,
                "exact_count_match": exact_count_match,
                "producer_exit_ok": producer_exit_ok,
                "residual_queue_final_zero": (residual_queue_final == 0),
                "diagnostic_queue_empty_observation": bool(input_queue.empty()),
            },
            "raw_timings": raw_timings,
            "resource_samples": resource_samples,
        }

        validate_primary_result_schema(result_payload)
        return result_payload

    finally:
        # Failure & Resource Cleanup: guarantees no orphan threads or processes
        if sampler_started:
            try:
                sampler.stop()
            except Exception:
                pass
        if producer_started and producer.is_alive():
            try:
                producer.terminate()
                producer.join(timeout=1.0)
            except Exception:
                pass
        try:
            results_pipe_recv.close()
        except Exception:
            pass
        try:
            results_pipe_send.close()
        except Exception:
            pass
        try:
            input_queue.close()
        except Exception:
            pass


def generate_balanced_run_schedule(devices: list[str], load_points: list[dict[str, Any]], repetitions: int = 5) -> list[dict[str, Any]]:
    """Pre-generates a balanced deterministic 360-condition schedule across devices, loads, and repetitions."""
    rates = [lp["target_rate_rec_per_sec"] for lp in load_points]
    load_ids = {lp["target_rate_rec_per_sec"]: lp["load_id"] for lp in load_points}

    rate_permutations = [
        [1.0, 20.0, 40.0, 50.0, 60.0, 80.0, 100.0, 200.0],
        [200.0, 100.0, 80.0, 60.0, 50.0, 40.0, 20.0, 1.0],
        [50.0, 80.0, 20.0, 100.0, 1.0, 60.0, 40.0, 200.0],
        [80.0, 40.0, 200.0, 1.0, 60.0, 20.0, 100.0, 50.0],
        [60.0, 200.0, 50.0, 80.0, 20.0, 1.0, 40.0, 100.0],
    ]

    schedule = []
    cond_counter = 0

    for rep in range(1, repetitions + 1):
        perm = rate_permutations[(rep - 1) % len(rate_permutations)]
        for dev_idx, dev in enumerate(devices):
            dev_rates = perm[dev_idx % len(perm):] + perm[:dev_idx % len(perm)]
            for rate in dev_rates:
                cond_counter += 1
                load_id = load_ids[rate]
                cond_id = f"cond_{cond_counter:03d}_{dev}_rep{rep}_{load_id}_rate{int(rate)}"
                schedule.append({
                    "condition_id": cond_id,
                    "repetition": rep,
                    "device": dev,
                    "load_id": load_id,
                    "target_rate_rec_per_sec": rate,
                })

    return schedule


def verify_execution_inputs(repo_root: Path, preflight_version: str = "preflight_002", check_git: bool = True) -> dict[str, Any]:
    """Validates all execution inputs against committed preflight_002 manifest and contracts."""
    # 1. Contract & Gate check
    contract = ContractLoader.load_and_verify(repo_root)

    # 2. Git Cleanliness & Origin Sync check
    head_sha = get_git_commit_sha()
    if check_git:
        git_clean, git_status_out = check_git_cleanliness()
        if not git_clean:
            raise RuntimeError(f"PRIMARY_INPUT_CHECK_FAILED: Git working tree is dirty: {git_status_out}")
        head_synced, head_sha, origin_sha = check_git_head_equals_origin_main()
        if not head_synced:
            raise RuntimeError(f"PRIMARY_INPUT_CHECK_FAILED: Git HEAD ({head_sha}) does not match origin/main ({origin_sha})")

    # 3. Effective Thread Limits Verification
    verify_effective_thread_limits()

    # 4. Preflight Directory & SHA-256 Manifest Verification
    preflight_dir = repo_root / f"research/preflight/rq4-primary/{preflight_version}"
    if not preflight_dir.exists():
        raise FileNotFoundError(f"Missing preflight directory: {preflight_dir}")

    sha_manifest_path = preflight_dir / "sha256_manifest.json"
    if not sha_manifest_path.exists():
        raise FileNotFoundError(f"Missing preflight SHA manifest: {sha_manifest_path}")

    expected_sha_map = json.loads(sha_manifest_path.read_text(encoding="utf-8"))
    for filename, exp_sha in expected_sha_map.items():
        file_path = preflight_dir / filename
        if not file_path.exists():
            raise FileNotFoundError(f"Preflight file missing: {file_path}")
        actual_sha = hashlib.sha256(file_path.read_bytes()).hexdigest()
        if actual_sha != exp_sha:
            raise ValueError(f"Preflight SHA mismatch for {filename}: expected {exp_sha}, got {actual_sha}")

    # 5. Workload Manifest & File Hash Lock Verification
    workload_manifest_file = preflight_dir / "device_workload_manifest.json"
    device_workloads = json.loads(workload_manifest_file.read_text(encoding="utf-8"))

    if len(device_workloads) != 9:
        raise ValueError(f"Expected 9 devices in workload manifest, got {len(device_workloads)}")

    for dev, dev_meta in device_workloads.items():
        w_path = repo_root / dev_meta["path"]
        if not w_path.exists():
            raise FileNotFoundError(f"Workload file missing: {w_path}")
        w_sha = hashlib.sha256(w_path.read_bytes()).hexdigest()
        if w_sha != dev_meta["file_sha256"]:
            raise ValueError(f"PRIMARY_INPUT_WORKLOAD_HASH_MISMATCH for {dev}: expected {dev_meta['file_sha256']}, got {w_sha}")
        npz = np.load(w_path)
        feats = npz["features"]
        exp_rows = FROZEN_BENIGN_COUNTS[dev]["validation"]
        if feats.shape[0] != exp_rows or feats.shape[1] != 115:
            raise ValueError(f"{dev}: shape mismatch {feats.shape}, expected ({exp_rows}, 115)")

    # 6. Device Artifact Manifest & Identity Lock Verification (including non-null AE seed 42)
    artifact_manifest_file = preflight_dir / "device_artifact_manifest.json"
    device_artifacts = json.loads(artifact_manifest_file.read_text(encoding="utf-8"))

    resolver = ArtifactResolver(repo_root=repo_root)

    for dev, art_meta in device_artifacts.items():
        if not art_meta.get("governed_preprocessor_sha256"):
            raise ValueError(f"PRIMARY_ARTIFACT_IDENTITY_MISMATCH: {dev} preprocessor sha256 is null")
        if not art_meta.get("governed_if_model_sha256"):
            raise ValueError(f"PRIMARY_ARTIFACT_IDENTITY_MISMATCH: {dev} IF model sha256 is null")
        if not art_meta.get("governed_ae_model_sha256"):
            raise ValueError(f"PRIMARY_ARTIFACT_IDENTITY_MISMATCH: {dev} AE model sha256 is null")

        resolved = resolver.resolve_device(dev, ae_seed=42)
        if resolved.ae_seed != 42 or resolved.feature_schema_hash != contract["workload_contract"]["frozen_schema_hash"]:
            raise ValueError(f"{dev}: ArtifactResolver returned mismatched metadata")

    # 7. Schedule File & Semantics Verification
    schedule_file = preflight_dir / "run_schedule_360.json"
    schedule = json.loads(schedule_file.read_text(encoding="utf-8"))
    if len(schedule) != 360:
        raise ValueError(f"Expected 360 scheduled conditions, got {len(schedule)}")
    cond_ids = [c["condition_id"] for c in schedule]
    if len(set(cond_ids)) != 360:
        raise ValueError("Duplicate condition IDs found in schedule!")

    return {
        "status": "PASS_EXECUTION_INPUTS_LOCKED",
        "preflight_version": preflight_version,
        "runner_git_sha": head_sha,
        "contract_sha256": EXPECTED_CONTRACT_SHA256,
        "preflight_sha_manifest_sha256": hashlib.sha256(sha_manifest_path.read_bytes()).hexdigest(),
        "workload_manifest_sha256": hashlib.sha256(workload_manifest_file.read_bytes()).hexdigest(),
        "artifact_manifest_sha256": hashlib.sha256(artifact_manifest_file.read_bytes()).hexdigest(),
        "schedule_sha256": hashlib.sha256(schedule_file.read_bytes()).hexdigest(),
        "effective_thread_control": "VERIFIED_EFFECTIVE_SINGLE_THREAD_ENFORCED",
        "observed_effective_thread_pools": threadpool_info(),
    }


def run_runtime_readiness_precheck(repo_root: Path) -> dict[str, Any]:
    """Inspects S4 runtime construction and effective threadpool verification across all 9 devices."""
    logger.info("--- Executing Non-Scientific RQ4 Runtime Readiness Precheck ---")
    contract = ContractLoader.load_and_verify(repo_root)
    devices = contract["device_scope"]["devices"]
    resolver = ArtifactResolver(repo_root=repo_root)
    profiler = ResourceProfiler(device="cpu")

    device_reports = []

    with threadpool_limits(limits=1):
        verify_effective_thread_limits()

        for dev in devices:
            pre_load_telemetry = profiler.get_current_memory_telemetry()
            rss_pre_load_mb = float(pre_load_telemetry.get("rss_mb") or 0.0)

            artifacts = resolver.resolve_device(dev, ae_seed=42)
            evaluator = S4PipelineEvaluator(artifacts)

            verify_effective_thread_limits()

            post_load_telemetry = profiler.get_current_memory_telemetry()
            rss_post_load_mb = float(post_load_telemetry.get("rss_mb") or 0.0)

            pools = threadpool_info()
            all_le_1 = all(p.get("num_threads", 1) <= 1 for p in pools)

            device_reports.append({
                "device": dev,
                "runtime_status": "DEVICE_RUNTIME_READY",
                "rss_pre_load_mb": rss_pre_load_mb,
                "rss_post_load_mb": rss_post_load_mb,
                "threadpool_status": "EFFECTIVE_THREAD_CONTROL_VERIFIED" if all_le_1 else "THREAD_CONTROL_FAILED",
                "pool_count": len(pools),
            })

    all_ready = all(r["runtime_status"] == "DEVICE_RUNTIME_READY" and r["threadpool_status"] == "EFFECTIVE_THREAD_CONTROL_VERIFIED" for r in device_reports)

    summary = {
        "status": "PASS_ALL_9_DEVICES_RUNTIME_READY" if all_ready else "FAIL_DEVICE_RUNTIME_NOT_READY",
        "device_count": len(device_reports),
        "devices_verified": device_reports,
    }
    return summary


def execute_primary_benchmark_loop(
    repo_root: Path,
    experiment_id: str,
    attempt_id: str = "attempt_002",
    preflight_version: str = "preflight_002",
) -> None:
    """Executes the full 360-condition primary benchmark loop under threadpool limits when authorized."""
    logger.info("--- Initiating Primary RQ4 Systems Evaluation Benchmark (%s) ---", attempt_id)

    # 1. Experiment ID & Attempt Format Validation
    if not EXPERIMENT_ID_REGEX.match(experiment_id):
        raise ValueError(f"Invalid experiment_id format '{experiment_id}'. Must match {EXPERIMENT_ID_REGEX.pattern}")
    if not ATTEMPT_ID_REGEX.match(attempt_id):
        raise ValueError(f"Invalid attempt_id format '{attempt_id}'. Must match {ATTEMPT_ID_REGEX.pattern}")

    # 2. Check Gate Authorization
    gate_path = repo_root / GATE_REL_PATH
    if not gate_path.exists():
        raise FileNotFoundError(f"Readiness gate file missing: {gate_path}")
    gate = json.loads(gate_path.read_text(encoding="utf-8"))
    if not gate.get("authorization_state", {}).get("primary_benchmark_authorized", False):
        raise RuntimeError("PRIMARY_EXECUTION_NOT_AUTHORIZED: Readiness gate indicates primary benchmark execution is NOT authorized.")

    # 3. Verify Execution Inputs & Integrity Locks (includes threadpool check)
    input_lock_meta = verify_execution_inputs(repo_root, preflight_version=preflight_version, check_git=True)

    # 4. Target Directory Non-Overwrite Enforcement
    out_dir = repo_root / f"research/results/rq4/primary/{experiment_id}/{attempt_id}"
    if out_dir.exists():
        raise FileExistsError(f"Target attempt directory already exists: {out_dir}")

    # 5. Create Target Attempt Directory Only After All Checks Pass
    out_dir.mkdir(parents=True, exist_ok=False)
    raw_dir = out_dir / "raw"
    raw_dir.mkdir(parents=True, exist_ok=True)

    file_handler = logging.FileHandler(out_dir / "execution.log")
    file_handler.setLevel(logging.INFO)
    logger.addHandler(file_handler)

    start_utc = datetime.datetime.now(datetime.timezone.utc).isoformat()

    # 6. Write Initial Attempt Status and Provenance Snapshots
    preflight_dir = repo_root / f"research/preflight/rq4-primary/{preflight_version}"

    shutil.copy2(preflight_dir / "device_workload_manifest.json", out_dir / "device_workload_manifest.json")
    shutil.copy2(preflight_dir / "device_artifact_manifest.json", out_dir / "device_artifact_manifest.json")
    shutil.copy2(preflight_dir / "run_schedule_360.json", out_dir / "run_schedule.json")

    contract = ContractLoader.load_and_verify(repo_root)
    thread_env = enforce_single_thread_controls()
    fingerprint = DevelopmentHostFingerprint.capture_fingerprint(repo_root=repo_root)

    exp_config = {
        "experiment_id": experiment_id,
        "attempt_id": attempt_id,
        "contract_id": contract["contract_id"],
        "contract_record_version": contract["record_version"],
        "contract_sha256": EXPECTED_CONTRACT_SHA256,
        "amendment_id": contract.get("amendment_history", [{}])[0].get("amendment_id"),
        "execution_runner_git_sha": input_lock_meta["runner_git_sha"],
        "preflight_version": preflight_version,
        "preflight_manifest_sha256": input_lock_meta["preflight_sha_manifest_sha256"],
        "schedule_sha256": input_lock_meta["schedule_sha256"],
        "device_count": len(contract["device_scope"]["devices"]),
        "devices": contract["device_scope"]["devices"],
        "ae_seed": contract["device_scope"]["ae_seed"],
        "vulnerability_context_v": contract["context_contract"]["vulnerability_context_v"],
        "device_importance_d": contract["context_contract"]["device_importance_d"],
        "composite_risk_r": contract["context_contract"]["composite_risk_r"],
        "policy_evaluation_mode": contract["context_contract"]["policy_evaluation_mode"],
        "workload_partition": contract["workload_contract"]["partition"],
        "load_points": contract["workload_contract"]["load_points"],
        "repetitions_per_condition": contract["execution_contract"]["repetitions_per_condition"],
        "measurement_duration_seconds": contract["execution_contract"]["measurement_duration_seconds"],
        "warmup_decisions_per_condition": contract["execution_contract"]["warmup_decisions_per_condition"],
        "queue_capacity": contract["execution_contract"]["queue_contract"]["queue_capacity"],
        "queue_overflow_policy": contract["execution_contract"]["queue_contract"]["overflow_policy"],
        "thread_controls": contract["platform_specification"]["thread_controls"],
        "cpu_affinity": contract["platform_specification"]["cpu_affinity"],
    }
    with open(out_dir / "experiment_config.json", "w", encoding="utf-8") as f:
        json.dump(exp_config, f, indent=2)

    env_manifest = {
        "start_utc": start_utc,
        "fingerprint": fingerprint,
        "thread_environment": thread_env,
        "execution_runner_git_sha": input_lock_meta["runner_git_sha"],
    }
    with open(out_dir / "environment_manifest.json", "w", encoding="utf-8") as f:
        json.dump(env_manifest, f, indent=2)

    attempt_status = {
        "status": "RUNNING",
        "experiment_id": experiment_id,
        "attempt_id": attempt_id,
        "start_utc": start_utc,
        "execution_runner_git_sha": input_lock_meta["runner_git_sha"],
        "contract_sha256": EXPECTED_CONTRACT_SHA256,
        "preflight_version": preflight_version,
        "preflight_manifest_sha256": input_lock_meta["preflight_sha_manifest_sha256"],
    }
    with open(out_dir / "attempt_status.json", "w", encoding="utf-8") as f:
        json.dump(attempt_status, f, indent=2)

    # 7. Execute 360 Conditions under threadpool_limits(limits=1) with device load event lifecycle
    schedule = json.loads((out_dir / "run_schedule.json").read_text(encoding="utf-8"))
    resolver = ArtifactResolver(repo_root=repo_root)

    loaded_device: Optional[str] = None
    loaded_evaluator: Optional[S4PipelineEvaluator] = None
    workload_cache: dict[str, np.ndarray] = {}
    workload_dir = repo_root / WORKLOAD_DIR_REL_PATH
    condition_summaries: list[dict[str, Any]] = []

    device_runtime_load_events: list[dict[str, Any]] = []
    load_event_counter = 0
    current_load_event_id: Optional[str] = None
    current_rss_pre_load_mb: float = 0.0
    current_rss_post_load_mb: float = 0.0

    profiler = ResourceProfiler(device="cpu")

    try:
        with threadpool_limits(limits=1):
            verify_effective_thread_limits()

            for cond_idx, cond in enumerate(schedule, start=1):
                dev = cond["device"]
                rate = cond["target_rate_rec_per_sec"]
                cond_id = cond["condition_id"]

                if dev not in workload_cache:
                    raw_path = workload_dir / f"workload_raw_{dev}.npz"
                    npz = np.load(raw_path)
                    workload_cache[dev] = npz["features"]

                if dev != loaded_device:
                    load_event_counter += 1
                    current_load_event_id = f"load_event_{load_event_counter:03d}_{dev}"
                    event_timestamp_utc = datetime.datetime.now(datetime.timezone.utc).isoformat()

                    # 1. Capture pre-load RSS immediately before resolving/loading device runtime
                    pre_load_telemetry = profiler.get_current_memory_telemetry()
                    current_rss_pre_load_mb = float(pre_load_telemetry.get("rss_mb") or 0.0)

                    # 2. Resolve device artifacts and construct S4 pipeline evaluator
                    loaded_artifacts = resolver.resolve_device(dev, ae_seed=42)
                    loaded_evaluator = S4PipelineEvaluator(loaded_artifacts)

                    # 3. Verify effective thread limits after S4 runtime construction
                    verify_effective_thread_limits()

                    # 4. Capture post-load RSS after runtime is ready (before condition warmup)
                    post_load_telemetry = profiler.get_current_memory_telemetry()
                    current_rss_post_load_mb = float(post_load_telemetry.get("rss_mb") or 0.0)

                    pools_after_load = threadpool_info()
                    effective_pools_ok = all(p.get("num_threads", 1) <= 1 for p in pools_after_load)

                    device_runtime_load_events.append({
                        "device_load_event_id": current_load_event_id,
                        "device": dev,
                        "timestamp_utc": event_timestamp_utc,
                        "s4_worker_rss_pre_load_mb": current_rss_pre_load_mb,
                        "s4_worker_rss_post_load_mb": current_rss_post_load_mb,
                        "threadpool_info_after_runtime_load": pools_after_load,
                        "effective_thread_control_status": "VERIFIED_ALL_APPLICABLE_POOLS_LE_1"
                        if effective_pools_ok
                        else "VIOLATION_POOLS_EXCEED_1",
                    })

                    loaded_device = dev

                assert loaded_evaluator is not None

                cond_result = run_primary_condition(
                    condition_id=cond_id,
                    device=dev,
                    load_id=cond["load_id"],
                    target_rate=rate,
                    repetition=cond["repetition"],
                    workload_features=workload_cache[dev],
                    evaluator=loaded_evaluator,
                    duration_s=contract["execution_contract"]["measurement_duration_seconds"],
                    warmup_decisions=contract["execution_contract"]["warmup_decisions_per_condition"],
                    queue_capacity=contract["execution_contract"]["queue_contract"]["queue_capacity"],
                    v=contract["context_contract"]["vulnerability_context_v"],
                    d=contract["context_contract"]["device_importance_d"],
                    rss_pre_load_mb=current_rss_pre_load_mb,
                    rss_post_load_mb=current_rss_post_load_mb,
                    device_load_event_id=current_load_event_id,
                )

                with open(raw_dir / f"{cond_id}.json", "w", encoding="utf-8") as f:
                    json.dump(cond_result, f, indent=2)

                summary_entry = {k: v for k, v in cond_result.items() if k not in ["raw_timings", "resource_samples"]}
                condition_summaries.append(summary_entry)

        # 8. Attempt-Level Aggregate Accounting & Load Events Artifact
        sum_submitted = sum(c["submitted"] for c in condition_summaries)
        sum_accepted = sum(c["accepted"] for c in condition_summaries)
        sum_dropped = sum(c["dropped"] for c in condition_summaries)
        sum_processed = sum(c["processed_total"] for c in condition_summaries)

        accounting_summary = {
            "conditions_expected": 360,
            "conditions_completed": len(condition_summaries),
            "conditions_valid": sum(1 for c in condition_summaries if c["status"] == "VALID"),
            "conditions_invalid": sum(1 for c in condition_summaries if c["status"] != "VALID"),
            "total_submitted": sum_submitted,
            "total_accepted": sum_accepted,
            "total_dropped": sum_dropped,
            "total_processed": sum_processed,
            "all_conditions_satisfied_closures": all(c["accounting_validation"]["disjoint_closure"] and c["accounting_validation"]["union_closure"] for c in condition_summaries),
        }
        with open(out_dir / "accounting_validation.json", "w", encoding="utf-8") as f:
            json.dump(accounting_summary, f, indent=2)

        with open(out_dir / "device_runtime_load_events.json", "w", encoding="utf-8") as f:
            json.dump(device_runtime_load_events, f, indent=2)

        with open(out_dir / "condition_summaries.json", "w", encoding="utf-8") as f:
            json.dump(condition_summaries, f, indent=2)

        env_manifest["end_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        with open(out_dir / "environment_manifest.json", "w", encoding="utf-8") as f:
            json.dump(env_manifest, f, indent=2)

        attempt_status["status"] = "COMPLETE_AWAITING_AUDIT"
        attempt_status["end_utc"] = env_manifest["end_utc"]
        with open(out_dir / "attempt_status.json", "w", encoding="utf-8") as f:
            json.dump(attempt_status, f, indent=2)

        sha_manifest = {}
        for root_p, _, files in os.walk(out_dir):
            for file_n in files:
                if file_n == "sha256_manifest.json":
                    continue
                full_p = Path(root_p) / file_n
                rel_p = full_p.relative_to(out_dir)
                sha_manifest[str(rel_p)] = hashlib.sha256(full_p.read_bytes()).hexdigest()

        with open(out_dir / "sha256_manifest.json", "w", encoding="utf-8") as f:
            json.dump(sha_manifest, f, indent=2)

        logger.info("Primary benchmark execution COMPLETE_AWAITING_AUDIT (360 conditions).")

    except (KeyboardInterrupt, SystemExit) as e:
        attempt_status["status"] = "INCOMPLETE_INTERRUPTED"
        attempt_status["interrupted_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        with open(out_dir / "attempt_status.json", "w", encoding="utf-8") as f:
            json.dump(attempt_status, f, indent=2)
        raise e
    except Exception as e:
        attempt_status["status"] = "INVALID_EXECUTION_FAILURE"
        attempt_status["failure_reason"] = str(e)
        attempt_status["failed_utc"] = datetime.datetime.now(datetime.timezone.utc).isoformat()
        with open(out_dir / "attempt_status.json", "w", encoding="utf-8") as f:
            json.dump(attempt_status, f, indent=2)
        raise e


def run_preflight_verification(repo_root: Path, preflight_version: str = "preflight_002") -> dict[str, Any]:
    """Executes full preflight verification across all 9 devices, workloads, contracts, and S4 parity."""
    logger.info("--- Starting RQ4 Primary Runner Preflight Verification (%s) ---", preflight_version)

    git_clean_before, git_porcelain_before = check_git_cleanliness()
    head_equals_origin_before, head_sha_before, origin_sha_before = check_git_head_equals_origin_main()

    contract = ContractLoader.load_and_verify(repo_root)
    gate_path = repo_root / GATE_REL_PATH
    gate = json.loads(gate_path.read_text(encoding="utf-8"))

    workload_manifest_path = repo_root / WORKLOAD_MANIFEST_REL_PATH
    workload_manifest_data = json.loads(workload_manifest_path.read_text(encoding="utf-8")) if workload_manifest_path.exists() else {}

    freeze_manifest_path = repo_root / TRACK_A_FREEZE_MANIFEST_REL_PATH
    freeze_manifest_data = json.loads(freeze_manifest_path.read_text(encoding="utf-8")) if freeze_manifest_path.exists() else {}

    thread_env = enforce_single_thread_controls()
    fingerprint = DevelopmentHostFingerprint.capture_fingerprint(repo_root=repo_root)

    devices = contract["device_scope"]["devices"]
    if len(devices) != 9:
        raise ValueError(f"Expected 9 devices in contract, got {len(devices)}")

    resolver = ArtifactResolver(repo_root=repo_root)
    device_workloads: dict[str, Any] = {}
    artifact_manifest: dict[str, Any] = {}
    parity_results: dict[str, Any] = {}

    workload_dir = repo_root / WORKLOAD_DIR_REL_PATH

    for dev in devices:
        artifacts = resolver.resolve_device(dev, ae_seed=42)
        dev_freeze_meta = freeze_manifest_data.get("devices", {}).get(dev, {})
        ae_seed_meta = dev_freeze_meta.get("autoencoder", {}).get("retained_seed_models", {}).get("42", {})

        governed_ae_sha = ae_seed_meta.get("checkpoint_sha256") or ae_seed_meta.get("sha256")
        if not governed_ae_sha:
            raise ValueError(f"Missing governed AE seed-42 SHA256 in freeze manifest for {dev}")

        artifact_manifest[dev] = {
            "device_name": artifacts.device_name,
            "manifest_id": artifacts.manifest_id,
            "ae_seed": artifacts.ae_seed,
            "ae_architecture": artifacts.ae_architecture,
            "feature_schema_hash": artifacts.feature_schema_hash,
            "if_threshold": artifacts.if_threshold,
            "ae_threshold": artifacts.ae_threshold,
            "governed_preprocessor_sha256": dev_freeze_meta.get("preprocessor", {}).get("sha256"),
            "governed_if_model_sha256": dev_freeze_meta.get("isolation_forest_primary", {}).get("sha256"),
            "governed_ae_model_sha256": governed_ae_sha,
            "governed_ae_checkpoint_relative_path": ae_seed_meta.get("checkpoint_relative_path"),
        }

        raw_workload_path = workload_dir / f"workload_raw_{dev}.npz"
        if not raw_workload_path.exists():
            raise FileNotFoundError(f"Missing workload file: {raw_workload_path}")

        raw_bytes = raw_workload_path.read_bytes()
        workload_sha = hashlib.sha256(raw_bytes).hexdigest()

        npz = np.load(raw_workload_path)
        feats = npz["features"]

        expected_rows = FROZEN_BENIGN_COUNTS[dev]["validation"]
        actual_rows = feats.shape[0]
        actual_cols = feats.shape[1]

        if actual_rows != expected_rows:
            raise ValueError(f"{dev}: Expected {expected_rows} validation rows, got {actual_rows}")
        if actual_cols != 115:
            raise ValueError(f"{dev}: Expected 115 features, got {actual_cols}")

        nan_count = int(np.isnan(feats).sum())
        pos_inf_count = int(np.isposinf(feats).sum())
        neg_inf_count = int(np.isneginf(feats).sum())

        dev_workload_meta = workload_manifest_data.get("device_fixtures", {}).get(dev, {})

        device_workloads[dev] = {
            "device": dev,
            "partition": "BENIGN_VALIDATION",
            "path": str(raw_workload_path.relative_to(repo_root)),
            "row_count": actual_rows,
            "feature_count": actual_cols,
            "dtype": str(feats.dtype),
            "file_sha256": workload_sha,
            "governed_workload_manifest_sha256": dev_workload_meta.get("raw_file_sha256"),
            "workload_sha256_match": (workload_sha == dev_workload_meta.get("raw_file_sha256")),
            "dataset_source": workload_manifest_data.get("dataset_id", "DS-NBAIOT-UCI-2018"),
            "schema_hash": contract["workload_contract"]["frozen_schema_hash"],
            "schema_provenance_source": "research/workloads/rq1-resource/workload-manifest.json",
            "expected_validation_count": expected_rows,
            "actual_validation_count": actual_rows,
            "validation_count_match": True,
            "nan_count": nan_count,
            "pos_inf_count": pos_inf_count,
            "neg_inf_count": neg_inf_count,
            "artifact_resolution_status": "VERIFIED_RESOLVED",
        }

        evaluator = S4PipelineEvaluator(artifacts)
        demo_engine = OfflineDecisionEngine(artifacts)

        row0 = feats[0]
        eval_res = evaluator.evaluate_single_record(row0, v=1, d=1)
        demo_res = demo_engine.evaluate(row0, v=1, d=1, policy="all")[0]

        parity_match = (
            eval_res["a_if"] == demo_res["detector_results"]["isolation_forest"]["anomaly_decision"]
            and eval_res["a_ae"] == demo_res["detector_results"]["autoencoder"]["anomaly_decision"]
            and eval_res["c"] == demo_res["detector_results"]["detector_consensus"]["c"]
            and eval_res["r"] == demo_res["context"]["composite_risk_r"]
            and eval_res["p0"] == demo_res["policy_decisions"]["P0"]
            and eval_res["p1"] == demo_res["policy_decisions"]["P1"]
            and eval_res["p2"] == demo_res["policy_decisions"]["P2"]
            and eval_res["r"] == 2
        )
        if not parity_match:
            raise ValueError(f"{dev}: S4 decision parity check failed against OfflineDecisionEngine!")

        parity_results[dev] = {
            "status": "EXACT_PARITY_VERIFIED",
            "evaluated_row": 0,
            "context_v": 1,
            "context_d": 1,
            "composite_risk_r": eval_res["r"],
            "policy_decisions": {
                "P0": eval_res["p0"],
                "P1": eval_res["p1"],
                "P2": eval_res["p2"],
            },
        }

    load_points = contract["workload_contract"]["load_points"]
    if len(load_points) != 8:
        raise ValueError(f"Expected 8 load points, got {len(load_points)}")

    schedule = generate_balanced_run_schedule(devices, load_points, repetitions=5)
    if len(schedule) != 360:
        raise ValueError(f"Expected 360 scheduled conditions, got {len(schedule)}")

    preflight_report = {
        "preflight_status": "PASS_READY_FOR_EXECUTION_AUTHORIZATION",
        "preflight_version": preflight_version,
        "preflight_timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "runner_git_commit_sha": head_sha_before,
        "git_clean_before_preflight": git_clean_before,
        "git_head_equals_origin_main_before_preflight": head_equals_origin_before,
        "runner_execution_engine_present": True,
        "contract_sha256": EXPECTED_CONTRACT_SHA256,
        "gate_status_at_preflight": gate.get("gate_status"),
        "primary_execution_authorized": gate.get("authorization_state", {}).get("primary_benchmark_authorized", False),
        "governed_devices_verified_count": len(devices),
        "total_scheduled_conditions": len(schedule),
        "governed_devices": devices,
        "artifact_manifest": artifact_manifest,
        "device_workload_manifest": device_workloads,
        "s4_parity_verification": parity_results,
        "environment_manifest": {
            "fingerprint": fingerprint,
            "thread_environment": thread_env,
        },
    }

    preflight_dir = repo_root / f"research/preflight/rq4-primary/{preflight_version}"
    preflight_dir.mkdir(parents=True, exist_ok=True)

    report_path = preflight_dir / "preflight-report.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(preflight_report, f, indent=2)

    workload_manifest_path = preflight_dir / "device_workload_manifest.json"
    with open(workload_manifest_path, "w", encoding="utf-8") as f:
        json.dump(device_workloads, f, indent=2)

    artifact_manifest_path = preflight_dir / "device_artifact_manifest.json"
    with open(artifact_manifest_path, "w", encoding="utf-8") as f:
        json.dump(artifact_manifest, f, indent=2)

    schedule_path = preflight_dir / "run_schedule_360.json"
    with open(schedule_path, "w", encoding="utf-8") as f:
        json.dump(schedule, f, indent=2)

    env_path = preflight_dir / "environment_manifest.json"
    with open(env_path, "w", encoding="utf-8") as f:
        json.dump(preflight_report["environment_manifest"], f, indent=2)

    sha_manifest = {}
    for p in sorted(preflight_dir.iterdir()):
        if p.is_file() and p.name != "sha256_manifest.json":
            sha_manifest[p.name] = hashlib.sha256(p.read_bytes()).hexdigest()
    with open(preflight_dir / "sha256_manifest.json", "w", encoding="utf-8") as f:
        json.dump(sha_manifest, f, indent=2)

    logger.info("Preflight verification completed successfully (STATUS: PASS_READY_FOR_EXECUTION_AUTHORIZATION).")
    logger.info("Saved preflight artifacts to %s", preflight_dir)

    return preflight_report


def main():
    parser = argparse.ArgumentParser(description="RQ4 Primary Systems Evaluation Runner")
    parser.add_argument("--preflight", action="store_true", help="Run preflight validation checks without executing benchmark")
    parser.add_argument("--preflight-version", type=str, default="preflight_002", help="Preflight directory version")
    parser.add_argument("--execution-precheck", action="store_true", help="Perform complete pre-execution input integrity lock check")
    parser.add_argument("--runtime-readiness-precheck", action="store_true", help="Perform non-scientific S4 runtime readiness check across 9 devices")
    parser.add_argument("--execute", action="store_true", help="Execute 360-condition primary benchmark (requires explicit gate authorization)")
    parser.add_argument("--experiment-id", type=str, default=None, help="Experiment identifier (e.g. HN-AISS-R4-20260818-001)")
    parser.add_argument("--attempt", type=str, default="attempt_002", help="Attempt identifier (default: attempt_002)")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parents[2]

    if args.preflight:
        run_preflight_verification(repo_root, preflight_version=args.preflight_version)
        sys.exit(0)

    if args.runtime_readiness_precheck:
        res = run_runtime_readiness_precheck(repo_root)
        print(f"RUNTIME_READINESS_PRECHECK: {res['status']}")
        print(f"Verified devices: {res['device_count']}")
        for d in res["devices_verified"]:
            print(f"  - {d['device']}: {d['runtime_status']} | {d['threadpool_status']} | pre_rss={d['rss_pre_load_mb']:.1f}MB post_rss={d['rss_post_load_mb']:.1f}MB")
        sys.exit(0 if res["status"] == "PASS_ALL_9_DEVICES_RUNTIME_READY" else 1)

    if args.execution_precheck:
        res = verify_execution_inputs(repo_root, preflight_version=args.preflight_version, check_git=True)
        print(f"EXECUTION_PRECHECK: {res['status']}")
        print(f"Preflight version: {res['preflight_version']}")
        print(f"Runner Git SHA: {res['runner_git_sha']}")
        print(f"Schedule SHA: {res['schedule_sha256']}")
        print(f"Workload manifest SHA: {res['workload_manifest_sha256']}")
        print(f"Artifact manifest SHA: {res['artifact_manifest_sha256']}")
        print(f"Effective thread control: {res['effective_thread_control']}")
        print("Loaded thread pools:")
        for pool in res["observed_effective_thread_pools"]:
            print(f"  - {pool.get('internal_api')}: {pool.get('user_api')} num_threads={pool.get('num_threads')}")
        sys.exit(0)

    if args.execute:
        if not args.experiment_id:
            logger.error("--experiment-id is required for --execute")
            sys.exit(1)

        execute_primary_benchmark_loop(repo_root, experiment_id=args.experiment_id, attempt_id=args.attempt, preflight_version=args.preflight_version)
        sys.exit(0)

    parser.print_help()
    sys.exit(1)


if __name__ == "__main__":
    main()
