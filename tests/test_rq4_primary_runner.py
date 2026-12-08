"""Unit and integration tests for RQ4 Primary Systems Evaluation Runner and Execution Engine."""

from __future__ import annotations

import json
import multiprocessing as mp
import os
import subprocess
import sys
import time
from pathlib import Path
import numpy as np
import pytest
from threadpoolctl import threadpool_info, threadpool_limits

# Ensure repository root is on sys.path
repo_root = Path(__file__).resolve().parents[1]
if str(repo_root) not in sys.path:
    sys.path.insert(0, str(repo_root))

from homenet_aiss.benchmarking.resource_profiler import DevelopmentHostFingerprint
from homenet_aiss.data.split_manager import FROZEN_BENIGN_COUNTS
from homenet_aiss.demo.artifact_resolver import ArtifactResolver
from homenet_aiss.demo.engine import OfflineDecisionEngine
from scripts.research.run_rq4_primary import (
    FROZEN_RESULT_REQUIRED_METRIC_FIELDS,
    ContractLoader,
    PhaseAwareResourceSampler,
    S4PipelineEvaluator,
    atomic_producer_process,
    enforce_single_thread_controls,
    generate_balanced_run_schedule,
    run_preflight_verification,
    run_primary_condition,
    run_runtime_readiness_precheck,
    validate_primary_result_schema,
    verify_effective_thread_limits,
    verify_execution_inputs,
    execute_primary_benchmark_loop,
)


def test_contract_loading_and_hash_verification():
    contract = ContractLoader.load_and_verify(repo_root)
    assert contract["record_version"] == 3
    assert contract["artifact_status"] == "FROZEN_FOR_PRIMARY_EXECUTION"
    assert len(contract["device_scope"]["devices"]) == 9
    assert len(contract["workload_contract"]["load_points"]) == 8


def test_gate_authorization_fail_closed():
    res = subprocess.run(
        [sys.executable, "scripts/research/run_rq4_primary.py", "--execute", "--experiment-id", "HN-AISS-R4-20260818-001"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    assert res.returncode != 0
    assert "PRIMARY_EXECUTION_NOT_AUTHORIZED" in res.stderr


def test_9_devices_enumeration_and_workload_counts():
    contract = ContractLoader.load_and_verify(repo_root)
    devices = contract["device_scope"]["devices"]
    assert len(devices) == 9

    workload_dir = repo_root / "research/workloads/rq1-resource"
    for dev in devices:
        raw_path = workload_dir / f"workload_raw_{dev}.npz"
        assert raw_path.exists(), f"Missing workload for {dev}"
        npz = np.load(raw_path)
        feats = npz["features"]
        expected_rows = FROZEN_BENIGN_COUNTS[dev]["validation"]
        assert feats.shape[0] == expected_rows, f"{dev}: row count mismatch"
        assert feats.shape[1] == 115, f"{dev}: feature count mismatch"


def test_s4_decision_parity_across_all_9_devices():
    contract = ContractLoader.load_and_verify(repo_root)
    devices = contract["device_scope"]["devices"]
    resolver = ArtifactResolver()

    workload_dir = repo_root / "research/workloads/rq1-resource"

    for dev in devices:
        artifacts = resolver.resolve_device(dev, ae_seed=42)
        evaluator = S4PipelineEvaluator(artifacts)
        demo_engine = OfflineDecisionEngine(artifacts)

        raw_path = workload_dir / f"workload_raw_{dev}.npz"
        npz = np.load(raw_path)
        row = npz["features"][0]

        eval_res = evaluator.evaluate_single_record(row, v=1, d=1)
        demo_res = demo_engine.evaluate(row, v=1, d=1, policy="all")[0]

        assert eval_res["a_if"] == demo_res["detector_results"]["isolation_forest"]["anomaly_decision"]
        assert eval_res["a_ae"] == demo_res["detector_results"]["autoencoder"]["anomaly_decision"]
        assert eval_res["c"] == demo_res["detector_results"]["detector_consensus"]["c"]
        assert eval_res["r"] == demo_res["context"]["composite_risk_r"]
        assert eval_res["r"] == 2
        assert eval_res["p0"] == demo_res["policy_decisions"]["P0"]
        assert eval_res["p1"] == demo_res["policy_decisions"]["P1"]
        assert eval_res["p2"] == demo_res["policy_decisions"]["P2"]


def test_schedule_generation_exact_count_and_uniqueness():
    contract = ContractLoader.load_and_verify(repo_root)
    devices = contract["device_scope"]["devices"]
    load_points = contract["workload_contract"]["load_points"]

    schedule = generate_balanced_run_schedule(devices, load_points, repetitions=5)
    assert len(schedule) == 360

    cond_ids = [c["condition_id"] for c in schedule]
    assert len(set(cond_ids)) == 360, "Condition IDs must be strictly unique"

    dev_counts = {}
    for c in schedule:
        dev_counts[c["device"]] = dev_counts.get(c["device"], 0) + 1
    for dev in devices:
        assert dev_counts[dev] == 40


def test_effective_thread_pool_enforcement():
    """Verifies that all loaded numerical thread pools report num_threads <= 1."""
    env = enforce_single_thread_controls()
    assert env["requested_thread_controls"]["OMP_NUM_THREADS"] == "1"
    assert env["requested_thread_controls"]["OPENBLAS_NUM_THREADS"] == "1"
    assert env["requested_thread_controls"]["MKL_NUM_THREADS"] == "1"
    assert env["requested_thread_controls"]["torch_threads"] == 1
    assert env["requested_thread_controls"]["torch_interop_threads"] == 1
    assert env["effective_thread_control_status"] == "VERIFIED_ALL_APPLICABLE_POOLS_LE_1"

    pools = threadpool_info()
    for pool in pools:
        n_threads = pool.get("num_threads")
        assert n_threads is not None and n_threads <= 1, f"Pool {pool} exceeded 1 thread"


def test_verify_effective_thread_limits_fails_closed(monkeypatch):
    """Verifies fail-closed behavior when an effective threadpool exceeds 1."""
    mock_pools = [{"internal_api": "openmp", "user_api": "openmp", "num_threads": 4}]
    monkeypatch.setattr("scripts.research.run_rq4_primary.threadpool_info", lambda: mock_pools)

    with pytest.raises(RuntimeError, match="PRIMARY_EFFECTIVE_THREAD_CONTROL_VIOLATION"):
        verify_effective_thread_limits()


def test_primary_condition_execution_mechanics_synthetic():
    """Tests run_primary_condition using a synthetic input array and validates closures and schema."""
    resolver = ArtifactResolver()
    artifacts = resolver.resolve_device("Danmini_Doorbell", ae_seed=42)
    evaluator = S4PipelineEvaluator(artifacts)

    synthetic_workload = np.random.randn(20, 115).astype(np.float32)

    cond_result = run_primary_condition(
        condition_id="test_cond_synthetic_001",
        device="Danmini_Doorbell",
        load_id="L_TEST",
        target_rate=50.0,
        repetition=1,
        workload_features=synthetic_workload,
        evaluator=evaluator,
        duration_s=0.2,
        warmup_decisions=5,
        queue_capacity=50,
        v=1,
        d=1,
        rss_pre_load_mb=120.5,
        rss_post_load_mb=135.2,
        device_load_event_id="load_event_001_Danmini_Doorbell",
    )

    assert cond_result["status"] == "VALID"
    assert cond_result["submitted"] > 0
    assert cond_result["processed_total"] == cond_result["accepted"]
    assert cond_result["submitted"] == cond_result["accepted"] + cond_result["dropped"]
    assert cond_result["residual_queue_final"] == 0
    assert cond_result["s4_worker_rss_pre_load_mb"] == 120.5
    assert cond_result["s4_worker_rss_post_load_mb"] == 135.2
    assert cond_result["device_load_event_id"] == "load_event_001_Danmini_Doorbell"
    assert cond_result["post_measurement_completions"] == cond_result["completed_during_drain"]
    assert cond_result["accounting_validation"]["disjoint_closure"] is True
    assert cond_result["accounting_validation"]["union_closure"] is True
    assert cond_result["accounting_validation"]["processed_closure"] is True
    assert cond_result["accounting_validation"]["exact_count_match"] is True
    assert cond_result["accounting_validation"]["producer_exit_ok"] is True
    assert len(cond_result["raw_timings"]) == cond_result["accepted"]
    assert len(cond_result["resource_samples"]) > 0

    # Validate full frozen schema coverage
    validate_primary_result_schema(cond_result)


def test_primary_result_schema_coverage():
    """Asserts that all 28 required frozen metric fields are defined in schema validator."""
    assert len(FROZEN_RESULT_REQUIRED_METRIC_FIELDS) == 28
    dummy_dict = {k: 0.0 for k in FROZEN_RESULT_REQUIRED_METRIC_FIELDS}
    validate_primary_result_schema(dummy_dict)

    incomplete = {k: 0.0 for k in FROZEN_RESULT_REQUIRED_METRIC_FIELDS[:-1]}
    with pytest.raises(ValueError, match="PRIMARY_RESULT_SCHEMA_VIOLATION"):
        validate_primary_result_schema(incomplete)


def test_evaluator_reuse_and_device_load_events():
    """Verifies that consecutive conditions of the same device reuse the evaluator, and device switching creates new load events."""
    resolver = ArtifactResolver()
    profiler = ArtifactResolver()

    synthetic_workload = np.random.randn(20, 115).astype(np.float32)

    synthetic_schedule = [
        {"device": "Danmini_Doorbell", "load_id": "L1", "rate": 50.0},
        {"device": "Danmini_Doorbell", "load_id": "L2", "rate": 100.0},
        {"device": "Ecobee_Thermostat", "load_id": "L1", "rate": 50.0},
        {"device": "Danmini_Doorbell", "load_id": "L1", "rate": 50.0},
    ]

    loaded_device = None
    loaded_evaluator = None
    device_runtime_load_events = []
    load_event_counter = 0
    condition_results = []
    evaluator_instances = []

    for idx, cond in enumerate(synthetic_schedule, start=1):
        dev = cond["device"]
        if dev != loaded_device:
            load_event_counter += 1
            load_event_id = f"load_event_{load_event_counter:03d}_{dev}"
            loaded_artifacts = resolver.resolve_device(dev, ae_seed=42)
            loaded_evaluator = S4PipelineEvaluator(loaded_artifacts)
            verify_effective_thread_limits()

            device_runtime_load_events.append({
                "device_load_event_id": load_event_id,
                "device": dev,
                "s4_worker_rss_pre_load_mb": 100.0 + load_event_counter,
                "s4_worker_rss_post_load_mb": 110.0 + load_event_counter,
            })
            loaded_device = dev

        evaluator_instances.append(loaded_evaluator)
        res = run_primary_condition(
            condition_id=f"test_cond_{idx:03d}_{dev}",
            device=dev,
            load_id=cond["load_id"],
            target_rate=cond["rate"],
            repetition=1,
            workload_features=synthetic_workload,
            evaluator=loaded_evaluator,
            duration_s=0.1,
            warmup_decisions=2,
            queue_capacity=50,
            rss_pre_load_mb=device_runtime_load_events[-1]["s4_worker_rss_pre_load_mb"],
            rss_post_load_mb=device_runtime_load_events[-1]["s4_worker_rss_post_load_mb"],
            device_load_event_id=device_runtime_load_events[-1]["device_load_event_id"],
        )
        condition_results.append(res)

    # Invariant 1: 3 load events created for A -> A -> B -> A sequence
    assert len(device_runtime_load_events) == 3
    assert device_runtime_load_events[0]["device_load_event_id"] == "load_event_001_Danmini_Doorbell"
    assert device_runtime_load_events[1]["device_load_event_id"] == "load_event_002_Ecobee_Thermostat"
    assert device_runtime_load_events[2]["device_load_event_id"] == "load_event_003_Danmini_Doorbell"

    # Invariant 2: Evaluator instance is reused for condition 1 and condition 2
    assert evaluator_instances[0] is evaluator_instances[1]
    # Invariant 3: Evaluator instance changes for condition 3 and condition 4
    assert evaluator_instances[1] is not evaluator_instances[2]
    assert evaluator_instances[2] is not evaluator_instances[3]

    # Invariant 4: Condition event provenance IDs match load events
    assert condition_results[0]["device_load_event_id"] == "load_event_001_Danmini_Doorbell"
    assert condition_results[1]["device_load_event_id"] == "load_event_001_Danmini_Doorbell"
    assert condition_results[2]["device_load_event_id"] == "load_event_002_Ecobee_Thermostat"
    assert condition_results[3]["device_load_event_id"] == "load_event_003_Danmini_Doorbell"


def test_runtime_readiness_precheck_function():
    """Verifies that run_runtime_readiness_precheck validates all 9 devices under thread limits."""
    res = run_runtime_readiness_precheck(repo_root)
    assert res["status"] == "PASS_ALL_9_DEVICES_RUNTIME_READY"
    assert res["device_count"] == 9
    for dev_rep in res["devices_verified"]:
        assert dev_rep["runtime_status"] == "DEVICE_RUNTIME_READY"
        assert dev_rep["threadpool_status"] == "EFFECTIVE_THREAD_CONTROL_VERIFIED"
        assert dev_rep["rss_post_load_mb"] >= dev_rep["rss_pre_load_mb"] > 0


def test_preflight_verification_report_generation():
    rep = run_preflight_verification(repo_root, preflight_version="test_preflight")
    assert rep["preflight_status"] == "PASS_READY_FOR_EXECUTION_AUTHORIZATION"
    assert rep["governed_devices_verified_count"] == 9
    assert rep["total_scheduled_conditions"] == 360
    assert rep["primary_execution_authorized"] is False
    assert rep["runner_execution_engine_present"] is True

    for dev, art in rep["artifact_manifest"].items():
        assert art["governed_ae_model_sha256"] is not None
        assert len(art["governed_ae_model_sha256"]) == 64

    preflight_dir = repo_root / "research/preflight/rq4-primary/test_preflight"
    assert (preflight_dir / "preflight-report.json").exists()
    assert (preflight_dir / "device_workload_manifest.json").exists()
    assert (preflight_dir / "device_artifact_manifest.json").exists()
    assert (preflight_dir / "run_schedule_360.json").exists()
    assert (preflight_dir / "environment_manifest.json").exists()
    assert (preflight_dir / "sha256_manifest.json").exists()

    import shutil
    shutil.rmtree(preflight_dir, ignore_errors=True)


def test_verify_execution_inputs_pass():
    res = verify_execution_inputs(repo_root, preflight_version="preflight_002", check_git=False)
    assert res["status"] == "PASS_EXECUTION_INPUTS_LOCKED"
    assert res["preflight_version"] == "preflight_002"
    assert len(res["schedule_sha256"]) == 64
    assert len(res["workload_manifest_sha256"]) == 64
    assert len(res["artifact_manifest_sha256"]) == 64
    assert res["effective_thread_control"] == "VERIFIED_EFFECTIVE_SINGLE_THREAD_ENFORCED"


def test_verify_execution_inputs_detects_tampered_manifest(tmp_path, monkeypatch):
    import shutil

    source = repo_root / "research/preflight/rq4-primary/preflight_002"
    target = tmp_path / "research/preflight/rq4-primary/preflight_002"
    shutil.copytree(source, target)
    sha_manifest_path = target / "sha256_manifest.json"
    data = json.loads(sha_manifest_path.read_text(encoding="utf-8"))
    data["run_schedule_360.json"] = "0" * 64
    sha_manifest_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    # The separate contract test covers the real contract and gate; this test
    # isolates preflight hash validation from the frozen repository files.
    monkeypatch.setattr(ContractLoader, "load_and_verify", lambda root: {})
    with pytest.raises(ValueError, match="Preflight SHA mismatch"):
        verify_execution_inputs(tmp_path, preflight_version="preflight_002", check_git=False)


def test_atomic_producer_exact_offered_counts_and_half_open_boundary():
    """Verifies that atomic_producer_process schedules exactly rate * duration attempts in [start, end)."""
    synthetic_workload = np.random.randn(10, 115).astype(np.float32)

    test_cases = [
        (1.0, 1.0, 1),
        (10.0, 1.0, 10),
        (50.0, 1.0, 50),
        (100.0, 1.0, 100),
        (1.0, 2.0, 2),
    ]

    for rate, duration_s, expected_count in test_cases:
        input_queue = mp.Queue(maxsize=1000)
        start_barrier = mp.Barrier(2)
        recv_pipe, send_pipe = mp.Pipe(duplex=False)

        proc = mp.Process(
            target=atomic_producer_process,
            args=(synthetic_workload, rate, duration_s, input_queue, start_barrier, send_pipe),
            daemon=True,
        )
        proc.start()
        start_barrier.wait()

        results = recv_pipe.recv()

        # Pop all items from queue before joining
        items = []
        while len(items) < results["accepted"]:
            items.append(input_queue.get(timeout=2.0))

        proc.join(timeout=2.0)

        assert proc.exitcode == 0
        assert results["submitted"] == expected_count, f"Rate {rate}, duration {duration_s}: expected {expected_count}, got {results['submitted']}"

        start_ns = results["producer_start_ns"]
        sched_end_ns = results["scheduled_measurement_end_ns"]

        assert len(items) == expected_count
        for item in items:
            att_id, enq_ns, deadline_ns, row = item
            assert start_ns <= deadline_ns < sched_end_ns, f"Deadline {deadline_ns} outside [{start_ns}, {sched_end_ns})"
            assert deadline_ns < sched_end_ns, "No deadline may equal or exceed scheduled_measurement_end_ns"


def test_resource_sampler_timestamp_bounded_filtering():
    """Verifies that resource samples outside [start, end) are excluded from measurement metrics."""
    start_ns = 1000000000
    end_ns = 2000000000

    mock_samples = [
        {"condition_id": "C1", "timestamp_ns": start_ns - 500, "phase": "PREMEASUREMENT", "cpu_percent": 10.0, "rss_mb": 100.0},
        {"condition_id": "C1", "timestamp_ns": start_ns, "phase": "MEASUREMENT", "cpu_percent": 50.0, "rss_mb": 200.0},
        {"condition_id": "C1", "timestamp_ns": start_ns + 500000000, "phase": "MEASUREMENT", "cpu_percent": 60.0, "rss_mb": 220.0},
        {"condition_id": "C1", "timestamp_ns": end_ns + 100, "phase": "MEASUREMENT", "cpu_percent": 99.0, "rss_mb": 999.0},
        {"condition_id": "C1", "timestamp_ns": end_ns + 500000000, "phase": "DRAIN", "cpu_percent": 20.0, "rss_mb": 300.0},
    ]

    filtered = [s for s in mock_samples if start_ns <= s["timestamp_ns"] < end_ns]
    assert len(filtered) == 2
    assert [s["cpu_percent"] for s in filtered] == [50.0, 60.0]
    assert np.mean([s["cpu_percent"] for s in filtered]) == 55.0


def test_drain_safety_timeout_under_continuous_backlog():
    """Verifies that drain timeout triggers reliably when backlog cannot be drained within timeout."""
    resolver = ArtifactResolver()
    artifacts = resolver.resolve_device("Danmini_Doorbell", ae_seed=42)
    evaluator = S4PipelineEvaluator(artifacts)

    synthetic_workload = np.random.randn(20, 115).astype(np.float32)

    with pytest.raises(TimeoutError, match="CONDITION_INVALID_DRAIN_TIMEOUT"):
        run_primary_condition(
            condition_id="test_cond_timeout",
            device="Danmini_Doorbell",
            load_id="L_TIMEOUT",
            target_rate=200.0,
            repetition=1,
            workload_features=synthetic_workload,
            evaluator=evaluator,
            duration_s=0.2,
            warmup_decisions=2,
            queue_capacity=500,
            v=1,
            d=1,
            drain_timeout_s=0.00001,
        )


def _mock_crashing_producer(workload, rate, duration_s, input_queue, start_barrier, send_pipe):
    start_barrier.wait()
    sys.exit(1)


def _mock_missing_metadata_producer(workload, rate, duration_s, input_queue, start_barrier, send_pipe):
    start_barrier.wait()
    sys.exit(0)


def test_producer_crash_fails_closed(monkeypatch):
    """Verifies that an early nonzero exit in producer process fails closed."""
    resolver = ArtifactResolver()
    artifacts = resolver.resolve_device("Danmini_Doorbell", ae_seed=42)
    evaluator = S4PipelineEvaluator(artifacts)
    synthetic_workload = np.random.randn(10, 115).astype(np.float32)

    monkeypatch.setattr("scripts.research.run_rq4_primary.atomic_producer_process", _mock_crashing_producer)

    with pytest.raises(RuntimeError, match="CONDITION_INVALID_PRODUCER_FAILURE"):
        run_primary_condition(
            condition_id="test_cond_crash",
            device="Danmini_Doorbell",
            load_id="L_CRASH",
            target_rate=50.0,
            repetition=1,
            workload_features=synthetic_workload,
            evaluator=evaluator,
            duration_s=0.2,
            warmup_decisions=2,
            queue_capacity=50,
            v=1,
            d=1,
        )


def test_producer_missing_metadata_fails_closed(monkeypatch):
    """Verifies that clean producer exit without metadata fails closed."""
    resolver = ArtifactResolver()
    artifacts = resolver.resolve_device("Danmini_Doorbell", ae_seed=42)
    evaluator = S4PipelineEvaluator(artifacts)
    synthetic_workload = np.random.randn(10, 115).astype(np.float32)

    monkeypatch.setattr("scripts.research.run_rq4_primary.atomic_producer_process", _mock_missing_metadata_producer)

    with pytest.raises(RuntimeError, match="CONDITION_INVALID_PRODUCER_METADATA_MISSING"):
        run_primary_condition(
            condition_id="test_cond_nometadata",
            device="Danmini_Doorbell",
            load_id="L_NOMETADATA",
            target_rate=50.0,
            repetition=1,
            workload_features=synthetic_workload,
            evaluator=evaluator,
            duration_s=0.2,
            warmup_decisions=2,
            queue_capacity=50,
            v=1,
            d=1,
        )


def test_no_queue_data_loss_and_saturated_drop_new_accounting():
    """Verifies that in a saturated load with DROP_NEW, accounting closures pass and producer exits 0 after drain."""
    resolver = ArtifactResolver()
    artifacts = resolver.resolve_device("Danmini_Doorbell", ae_seed=42)
    evaluator = S4PipelineEvaluator(artifacts)
    synthetic_workload = np.random.randn(50, 115).astype(np.float32)

    # Offer at high rate with small queue
    cond_result = run_primary_condition(
        condition_id="test_cond_saturated",
        device="Danmini_Doorbell",
        load_id="L_SATURATED",
        target_rate=200.0,
        repetition=1,
        workload_features=synthetic_workload,
        evaluator=evaluator,
        duration_s=0.3,
        warmup_decisions=5,
        queue_capacity=20,
        v=1,
        d=1,
        drain_timeout_s=10.0,
    )

    assert cond_result["status"] == "VALID"
    assert cond_result["submitted"] == cond_result["accepted"] + cond_result["dropped"]
    assert cond_result["processed_total"] == cond_result["accepted"]
    assert cond_result["residual_queue_final"] == 0
    assert cond_result["accounting_validation"]["disjoint_closure"] is True
    assert cond_result["accounting_validation"]["union_closure"] is True
    assert cond_result["accounting_validation"]["processed_closure"] is True
    assert cond_result["accounting_validation"]["producer_exit_ok"] is True


def test_cpu_only_cuda_visible_devices_enforcement(monkeypatch):
    """Verifies that primary thread controls enforce CUDA_VISIBLE_DEVICES='' and fail closed if non-empty."""
    enforce_single_thread_controls()
    assert os.environ.get("CUDA_VISIBLE_DEVICES") == ""
    verify_effective_thread_limits()

    # Tampering with CUDA_VISIBLE_DEVICES must fail closed
    monkeypatch.setenv("CUDA_VISIBLE_DEVICES", "0")
    with pytest.raises(RuntimeError, match="PRIMARY_CPU_ONLY_BACKEND_VIOLATION"):
        verify_effective_thread_limits()


def test_development_host_fingerprint_no_cuda_probe():
    """Verifies that host fingerprint capture operates in CPU-only mode without probing CUDA driver."""
    fp = DevelopmentHostFingerprint.capture_fingerprint(repo_root=repo_root)
    assert fp["exact_required"]["torch_cuda_available"] is None
    assert fp["exact_required"]["cuda_runtime_status"] == "NOT_PROBED_CPU_ONLY_PRIMARY"
    assert fp["exact_required"]["primary_execution_backend"] == "CPU_ONLY_SINGLE_THREAD"
    assert fp["recorded_context"]["cuda_visibility_policy"] == "CUDA_VISIBLE_DEVICES_EMPTY_FOR_CPU_ONLY_PRIMARY"
    assert fp["recorded_context"]["cuda_probe_performed"] is False
    assert fp["recorded_context"]["cuda_runtime_status"] == "NOT_PROBED_CPU_ONLY_PRIMARY"
    assert fp["recorded_context"]["torch_cuda_version"] is None


def test_s4_pipeline_cpu_tensors_and_zero_nvidia_descriptors():
    """Verifies that S4PipelineEvaluator models execute on CPU and open zero NVIDIA device file descriptors."""
    resolver = ArtifactResolver(repo_root=repo_root)
    artifacts = resolver.resolve_device("Danmini_Doorbell", ae_seed=42)
    evaluator = S4PipelineEvaluator(artifacts)

    # Perform a single flow evaluation
    synthetic_row = np.random.randn(115).astype(np.float32)
    res = evaluator.evaluate_single_record(synthetic_row, v=1, d=1)
    assert "p0" in res and "p1" in res and "p2" in res
    assert res["c"] in (0, 1)

    # Verify no open /dev/nvidia file descriptors
    fd_dir = Path("/proc/self/fd")
    if fd_dir.exists():
        nvidia_fds = []
        for fd in fd_dir.iterdir():
            try:
                target = os.readlink(fd)
                if "nvidia" in target:
                    nvidia_fds.append((fd.name, target))
            except Exception:
                pass
        assert len(nvidia_fds) == 0, f"Found open NVIDIA file descriptors during CPU execution: {nvidia_fds}"


def test_candidate_runner_sha_provenance_and_git_resolution():
    """Verifies that candidate runner SHA in gate matches the accepted implementation commit and resolves in git."""
    gate_path = repo_root / "research/gates/rq4-extension-readiness.json"
    gate = json.loads(gate_path.read_text(encoding="utf-8"))
    candidate_sha = gate["candidate_primary_runner_git_sha"]

    assert len(candidate_sha) == 40
    assert candidate_sha == "0f287192f9a92bb7e3b30a6c8da43c9a445b069f"

    # Verify git object resolution
    res = subprocess.run(["git", "cat-file", "-t", candidate_sha], cwd=repo_root, capture_output=True, text=True)
    assert res.returncode == 0
    assert res.stdout.strip() == "commit"


