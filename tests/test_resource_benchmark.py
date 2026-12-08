"""Test suite for RQ1 detector-level resource profiling, workload generator, and target preflight guards."""

import json
import shutil
import tempfile
from pathlib import Path
import pytest
import numpy as np

from homenet_aiss.benchmarking.resource_profiler import HostType, JetsonTargetProbe, ResourceProfiler
from homenet_aiss.benchmarking.resource_benchmark_runner import BenchmarkExecutionMode, TrackAResourceBenchmarkRunner
from homenet_aiss.benchmarking.workload_generator import RepresentativeWorkloadGenerator
from homenet_aiss.core.config import ExecutionMode, PartitionRole
from homenet_aiss.core.errors import (
    ArtifactIntegrityError,
    ContractParityError,
    EvidenceOverwriteBlockedError,
    FinalTestAccessBlockedError,
    ManifestIntegrityError,
    ProvenanceIntegrityError,
    SplitIntegrityError,
    WorkloadIntegrityError,
)
from homenet_aiss.data.split_manager import SplitManager
import threadpoolctl
import torch


@pytest.fixture(autouse=True)
def enforce_single_threading_for_tests():
    torch.set_num_threads(1)
    with threadpoolctl.threadpool_limits(limits=1):
        yield




def test_workload_generator_exact_counts_and_disjoint_boundaries():
    generator = RepresentativeWorkloadGenerator()
    assert generator.GOVERNED_TOTAL_VALIDATION_ROWS == 111183
    assert len(generator.GOVERNED_VALIDATION_COUNTS) == 9

    manifest_p = Path("research/workloads/rq1-resource/workload-manifest.json")
    assert manifest_p.is_file()

    with open(manifest_p, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert data["workload_id"] == "WORKLOAD-RQ1-BENIGN-VAL-111183-V1"
    assert data["generator_version"] == "1.0.0"
    assert data["dataset_id"] == "DS-NBAIOT-UCI-2018"
    assert data["total_validation_rows"] == 111183
    assert data["final_test_rows_accessed"] == 0
    assert data["dtype"] == "<f4"
    assert len(data["device_fixtures"]) == 9

    for dev, exp_count in generator.GOVERNED_VALIDATION_COUNTS.items():
        dev_info = data["device_fixtures"][dev]
        assert dev_info["validation_row_count"] == exp_count
        assert dev_info["feature_count"] == 115
        assert len(dev_info["raw_semantic_sha256"]) == 64
        assert len(dev_info["preprocessed_semantic_sha256"]) == 64
        assert len(dev_info["raw_file_sha256"]) == 64
        assert len(dev_info["preprocessed_file_sha256"]) == 64
        assert dev_info["validation_range"][1] - dev_info["validation_range"][0] == exp_count


def test_workload_generator_validate_workload_dual_semantic_and_file_verification():
    generator = RepresentativeWorkloadGenerator()
    res = generator.validate_workload()
    assert res["verified"] is True
    assert res["semantic_fixtures_verified"] == 18
    assert res["file_hashes_verified"] == 18
    assert res["total_validation_rows_verified"] == 111183
    assert res["final_test_rows_accessed"] == 0


def test_workload_generator_detects_corrupted_file_bytes(tmp_path):
    # Copy workload directory to temp and corrupt file bytes
    src_dir = Path("research/workloads/rq1-resource")
    shutil.copytree(src_dir, tmp_path, dirs_exist_ok=True)

    # Corrupt a raw NPZ file's trailing byte
    target_npz = tmp_path / "workload_raw_Danmini_Doorbell.npz"
    with open(target_npz, "ab") as f:
        f.write(b"CORRUPTION_BYTES")

    gen = RepresentativeWorkloadGenerator(output_dir=tmp_path)
    with pytest.raises(WorkloadIntegrityError) as exc_info:
        gen.validate_workload()
    assert "Raw file SHA mismatch for Danmini_Doorbell" in str(exc_info.value)


def test_workload_generator_detects_tampered_array_content(tmp_path):
    src_dir = Path("research/workloads/rq1-resource")
    shutil.copytree(src_dir, tmp_path, dirs_exist_ok=True)

    # Load and alter raw array content, then re-save with same manifest (so file SHA will mismatch first)
    target_npz = tmp_path / "workload_raw_Danmini_Doorbell.npz"
    data = dict(np.load(target_npz))
    data["features"][0, 0] += 999.0
    np.savez_compressed(target_npz, **data)

    gen = RepresentativeWorkloadGenerator(output_dir=tmp_path)
    with pytest.raises(WorkloadIntegrityError):
        gen.validate_workload()


def test_explicit_little_endian_semantic_hash_two_generation_reproducibility():
    with tempfile.TemporaryDirectory() as tmp1, tempfile.TemporaryDirectory() as tmp2:
        g1 = RepresentativeWorkloadGenerator(output_dir=tmp1)
        r1 = g1.generate_and_serialize_fixtures()

        g2 = RepresentativeWorkloadGenerator(output_dir=tmp2)
        r2 = g2.generate_and_serialize_fixtures()

        for dev in g1.GOVERNED_VALIDATION_COUNTS:
            info1 = r1["device_fixtures"][dev]
            info2 = r2["device_fixtures"][dev]
            assert info1["raw_semantic_sha256"] == info2["raw_semantic_sha256"]
            assert info1["preprocessed_semantic_sha256"] == info2["preprocessed_semantic_sha256"]


def test_host_classification_matrix():
    # 1. Jetson Nano Developer Kit -> Accepted
    c1 = JetsonTargetProbe.classify_host(
        model_str="NVIDIA Jetson Nano Developer Kit",
        is_tegra=True,
        machine="aarch64",
    )
    assert c1 == HostType.JETSON_NANO_TARGET

    # 2. Jetson AGX Orin -> OTHER_JETSON (rejected for Nano formal mode)
    c2 = JetsonTargetProbe.classify_host(
        model_str="NVIDIA Jetson AGX Orin Developer Kit",
        is_tegra=True,
        machine="aarch64",
    )
    assert c2 == HostType.OTHER_JETSON

    # 3. Jetson Xavier NX -> OTHER_JETSON (rejected for Nano formal mode)
    c3 = JetsonTargetProbe.classify_host(
        model_str="NVIDIA Jetson Xavier NX Developer Kit",
        is_tegra=True,
        machine="aarch64",
    )
    assert c3 == HostType.OTHER_JETSON

    # 4. Tegra release without model -> UNKNOWN_HOST
    c4 = JetsonTargetProbe.classify_host(
        model_str=None,
        is_tegra=True,
        machine="aarch64",
    )
    assert c4 == HostType.UNKNOWN_HOST

    # 5. x86_64 development host -> DEVELOPMENT_HOST
    c5 = JetsonTargetProbe.classify_host(
        model_str=None,
        is_tegra=False,
        machine="x86_64",
    )
    assert c5 == HostType.DEVELOPMENT_HOST


def test_tegrastats_line_parser():
    sample_line = (
        "RAM 1422/3964MB (lfb 215x4MB) SWAP 0/1982MB (cached 0MB) CPU [25%@1479,15%@1479,10%@1479,8%@1479] "
        "EMC_FREQ 10%@1600 GR3D_FREQ 45%@921 AO@42C GPU@43.5C PMIC@100C AUX@41.5C CPU@44C thermal@43.2C POM_5V_IN 3150/3150"
    )
    parsed = ResourceProfiler.parse_tegrastats_line(sample_line)
    assert parsed["ram_used_mb"] == 1422.0
    assert parsed["ram_total_mb"] == 3964.0
    assert parsed["gr3d_percent"] == 45.0
    assert parsed["emc_percent"] == 10.0
    assert parsed["temperatures_c"]["GPU"] == 43.5
    assert parsed["temperatures_c"]["CPU"] == 44.0


def test_resource_profiler_telemetry_and_monotonic_timing():
    profiler = ResourceProfiler(device="cpu")
    telemetry = profiler.get_current_memory_telemetry()
    assert "rss_mb" in telemetry
    assert "system_ram_used_mb" in telemetry
    assert "swap_used_mb" in telemetry
    assert "process_cpu_percent" in telemetry
    assert "system_cpu_percent" in telemetry

    import time
    t0 = time.perf_counter_ns()
    time.sleep(0.005)
    t1 = time.perf_counter_ns()
    assert t1 > t0
    assert (t1 - t0) >= 4_000_000


def test_runner_permits_smoke_mode_on_development_host():
    runner = TrackAResourceBenchmarkRunner(mode=BenchmarkExecutionMode.DEVELOPMENT_SMOKE)
    guards = runner.verify_preflight_guards()
    assert guards["host_type"] in (HostType.DEVELOPMENT_HOST.value, HostType.UNKNOWN_HOST.value)
    assert guards["freeze_manifest_sha"] == "747f96f1064872c5d6fcae8bab35b2b8e05ddeebcbc1d108a256550130b2c85b"
    assert guards["workload_semantic_fixtures_verified"] == 18
    assert guards["workload_file_hashes_verified"] == 18
    assert guards["validation_rows"] == 111183
    assert guards["final_test_rows_accessed"] == 0


def test_runner_blocks_formal_jetson_mode_on_development_host():
    runner = TrackAResourceBenchmarkRunner(mode=BenchmarkExecutionMode.FORMAL_JETSON_RESOURCE)
    with pytest.raises(ProvenanceIntegrityError) as exc_info:
        runner.verify_preflight_guards()
    assert "requires JETSON_NANO_TARGET host" in str(exc_info.value)


def test_runner_blocks_existing_formal_attempt_directory(tmp_path):
    runner = TrackAResourceBenchmarkRunner(
        mode=BenchmarkExecutionMode.DEVELOPMENT_SMOKE,
        output_root=tmp_path,
    )
    # Create fake existing attempt directory
    exp_dir = tmp_path / "HN-AISS-R1-RES-20260816-001" / "attempt_001"
    exp_dir.mkdir(parents=True, exist_ok=True)

    with pytest.raises(EvidenceOverwriteBlockedError) as exc_info:
        runner.verify_preflight_guards(
            experiment_id="HN-AISS-R1-RES-20260816-001",
            attempt_id="attempt_001",
        )
    assert "Formal attempt directory already exists" in str(exc_info.value)


def test_runner_workload_validation_mode():
    runner = TrackAResourceBenchmarkRunner(mode=BenchmarkExecutionMode.WORKLOAD_VALIDATION)
    res = runner.execute_workload_validation_mode()
    assert res["status"] == "COMPLETED"
    assert res["semantic_fixtures_verified"] == 18
    assert res["file_hashes_verified"] == 18
    assert res["total_validation_rows_verified"] == 111183
    assert res["final_test_rows_accessed"] == 0


def test_development_smoke_benchmark_execution():
    runner = TrackAResourceBenchmarkRunner(mode=BenchmarkExecutionMode.DEVELOPMENT_SMOKE)
    res = runner.run_development_smoke_benchmark(
        device_name="Danmini_Doorbell",
        num_warmup=2,
        num_measured=5,
        replicates=1,
        batch_sizes=[1],
    )

    assert res["status"] == "COMPLETED"
    assert res["classification"] == "DEVELOPMENT_ONLY_NON_PUBLICATION_NON_JETSON"
    assert res["final_test_rows_accessed"] == 0
    assert res["total_observations"] == 5

    stats = res["summary_statistics"]
    assert "PREPROCESS" in stats
    assert "IF" in stats
    assert "AE" in stats
    assert "OR" in stats
    assert "AND" in stats
    assert "PIPELINE_FULL" in stats
    assert stats["PIPELINE_FULL"]["p50_us"] > 0.0


def test_development_host_fingerprint_capture_and_verification():
    from homenet_aiss.benchmarking.resource_profiler import DevelopmentHostFingerprint

    fp = DevelopmentHostFingerprint.capture_fingerprint()
    assert fp["fingerprint_schema_version"] == "1.2.0"
    assert "exact_required" in fp
    assert "recorded_context" in fp

    req = fp["exact_required"]
    assert req["architecture"] in ("x86_64", "AMD64")
    assert req["physical_cores"] == 6
    assert req["logical_threads"] == 12
    assert req["effective_thread_pool_limit"] == 1
    assert req["primary_execution_backend"] == "CPU_ONLY_SINGLE_THREAD"
    assert req["torch_intraop_threads"] == 1
    assert req["torch_interop_threads"] == 1
    assert req["virtualenv_active"] is True
    assert "python_prefix" in req
    assert "python_executable_invoked" in req
    assert "python_binary_realpath" in req

    # Test verification matches itself
    matches, mismatches = DevelopmentHostFingerprint.verify_fingerprint_match(fp, fp)
    assert matches is True
    assert len(mismatches) == 0

    # Test verification rejects architecture mismatch
    tampered = dict(fp)
    tampered["exact_required"] = dict(fp["exact_required"])
    tampered["exact_required"]["architecture"] = "aarch64"
    matches, mismatches = DevelopmentHostFingerprint.verify_fingerprint_match(tampered, fp)
    assert matches is False
    assert any("architecture" in m for m in mismatches)


def test_formal_cpu_resource_mode_rejects_cuda_device():
    with pytest.raises(ProvenanceIntegrityError) as exc_info:
        TrackAResourceBenchmarkRunner(
            mode=BenchmarkExecutionMode.FORMAL_DEVELOPMENT_HOST_RESOURCE,
            device="cuda",
        )
    assert "requires device='cpu'" in str(exc_info.value)


def test_formal_cpu_resource_mode_uses_cpu_even_when_cuda_available():
    runner = TrackAResourceBenchmarkRunner(
        mode=BenchmarkExecutionMode.FORMAL_DEVELOPMENT_HOST_RESOURCE
    )
    assert runner.device == "cpu"


def test_unauthorized_formal_rejection_when_fingerprint_not_authorized():
    runner = TrackAResourceBenchmarkRunner(
        mode=BenchmarkExecutionMode.FORMAL_DEVELOPMENT_HOST_RESOURCE
    )
    runner.recorder.provenance_tracker.get_git_status_clean = lambda path: True

    # When loader returns None (pending / unauthorized)
    runner.contract_loader.get_authorized_host_fingerprint_sha256 = lambda: None

    # Formal execution preflight MUST fail closed because no authorized fingerprint SHA exists
    with pytest.raises(ProvenanceIntegrityError) as exc_info:
        runner.verify_preflight_guards()
    assert "host fingerprint is not yet authorized in governing contract" in str(exc_info.value)


def test_formal_guards_pass_with_live_authorized_fingerprint():
    runner = TrackAResourceBenchmarkRunner(
        mode=BenchmarkExecutionMode.FORMAL_DEVELOPMENT_HOST_RESOURCE
    )
    runner.recorder.provenance_tracker.get_git_status_clean = lambda path: True

    audit = runner.verify_preflight_guards()
    assert audit["git_clean"] is True
    assert audit["validation_rows"] == 111183



def test_formal_guards_fail_on_fingerprint_sha_mismatch():
    runner = TrackAResourceBenchmarkRunner(
        mode=BenchmarkExecutionMode.FORMAL_DEVELOPMENT_HOST_RESOURCE
    )
    runner.recorder.provenance_tracker.get_git_status_clean = lambda path: True
    runner.contract_loader.get_authorized_host_fingerprint_sha256 = lambda: "WRONG_AUTHORIZED_SHA"

    with pytest.raises(ProvenanceIntegrityError) as exc_info:
        runner.verify_preflight_guards()
    assert "Candidate host fingerprint SHA mismatch" in str(exc_info.value)


def test_formal_guards_fail_on_cpu_model_or_core_mismatches(monkeypatch):
    from homenet_aiss.benchmarking.resource_profiler import DevelopmentHostFingerprint

    runner = TrackAResourceBenchmarkRunner(
        mode=BenchmarkExecutionMode.FORMAL_DEVELOPMENT_HOST_RESOURCE
    )
    runner.recorder.provenance_tracker.get_git_status_clean = lambda path: True
    cand_p = runner.repo_root / "research" / "environments" / "rq1-development-host-fingerprint-candidate.json"
    actual_sha = runner._compute_sha256(cand_p)
    runner.contract_loader.get_authorized_host_fingerprint_sha256 = lambda: actual_sha

    # Test CPU model mismatch
    orig_capture = DevelopmentHostFingerprint.capture_fingerprint
    def mock_capture_cpu(*args, **kwargs):
        fp = orig_capture(*args, **kwargs)
        fp["exact_required"]["cpu_model"] = "Intel Core i9-14900K"
        return fp

    monkeypatch.setattr(DevelopmentHostFingerprint, "capture_fingerprint", mock_capture_cpu)
    with pytest.raises(ProvenanceIntegrityError) as exc_info:
        runner.verify_preflight_guards()
    assert "cpu_model" in str(exc_info.value)


def test_formal_guards_fail_on_package_version_mismatch(monkeypatch):
    from homenet_aiss.benchmarking.resource_profiler import DevelopmentHostFingerprint

    runner = TrackAResourceBenchmarkRunner(
        mode=BenchmarkExecutionMode.FORMAL_DEVELOPMENT_HOST_RESOURCE
    )
    runner.recorder.provenance_tracker.get_git_status_clean = lambda path: True
    cand_p = runner.repo_root / "research" / "environments" / "rq1-development-host-fingerprint-candidate.json"
    actual_sha = runner._compute_sha256(cand_p)
    runner.contract_loader.get_authorized_host_fingerprint_sha256 = lambda: actual_sha

    # Test numpy version mismatch
    orig_capture = DevelopmentHostFingerprint.capture_fingerprint
    def mock_capture_pkg(*args, **kwargs):
        fp = orig_capture(*args, **kwargs)
        fp["exact_required"]["numpy_version"] = "9.9.9"
        return fp

    monkeypatch.setattr(DevelopmentHostFingerprint, "capture_fingerprint", mock_capture_pkg)
    with pytest.raises(ProvenanceIntegrityError) as exc_info:
        runner.verify_preflight_guards()
    assert "numpy_version" in str(exc_info.value)


def test_formal_guards_fail_on_venv_prefix_mismatch(monkeypatch):
    from homenet_aiss.benchmarking.resource_profiler import DevelopmentHostFingerprint

    runner = TrackAResourceBenchmarkRunner(
        mode=BenchmarkExecutionMode.FORMAL_DEVELOPMENT_HOST_RESOURCE
    )
    runner.recorder.provenance_tracker.get_git_status_clean = lambda path: True
    cand_p = runner.repo_root / "research" / "environments" / "rq1-development-host-fingerprint-candidate.json"
    actual_sha = runner._compute_sha256(cand_p)
    runner.contract_loader.get_authorized_host_fingerprint_sha256 = lambda: actual_sha

    orig_capture = DevelopmentHostFingerprint.capture_fingerprint
    def mock_capture_venv(*args, **kwargs):
        fp = orig_capture(*args, **kwargs)
        fp["exact_required"]["python_prefix"] = "/home/other/different_venv"
        return fp

    monkeypatch.setattr(DevelopmentHostFingerprint, "capture_fingerprint", mock_capture_venv)
    with pytest.raises(ProvenanceIntegrityError) as exc_info:
        runner.verify_preflight_guards()
    assert "python_prefix" in str(exc_info.value)


def test_formal_guards_fail_on_thread_pool_violation(monkeypatch):
    from homenet_aiss.benchmarking.resource_profiler import DevelopmentHostFingerprint

    runner = TrackAResourceBenchmarkRunner(
        mode=BenchmarkExecutionMode.FORMAL_DEVELOPMENT_HOST_RESOURCE
    )
    runner.recorder.provenance_tracker.get_git_status_clean = lambda path: True
    cand_p = runner.repo_root / "research" / "environments" / "rq1-development-host-fingerprint-candidate.json"
    actual_sha = runner._compute_sha256(cand_p)
    runner.contract_loader.get_authorized_host_fingerprint_sha256 = lambda: actual_sha

    monkeypatch.setattr(
        DevelopmentHostFingerprint,
        "verify_effective_single_threading",
        lambda: (False, ["Thread pool 'libgomp' has num_threads=4, expected 1"]),
    )
    with pytest.raises(ProvenanceIntegrityError) as exc_info:
        runner.verify_preflight_guards()
    assert "single-thread enforcement failed" in str(exc_info.value)


def test_formal_guards_fail_on_torch_intraop_threads_violation(monkeypatch):
    import torch
    from homenet_aiss.benchmarking.resource_profiler import DevelopmentHostFingerprint

    monkeypatch.setattr(torch, "get_num_threads", lambda: 4)
    valid, violations = DevelopmentHostFingerprint.verify_effective_single_threading()
    assert valid is False
    assert any("torch intra-op thread count" in v for v in violations)


def test_formal_guards_fail_on_torch_interop_threads_violation(monkeypatch):
    import torch
    from homenet_aiss.benchmarking.resource_profiler import DevelopmentHostFingerprint

    monkeypatch.setattr(torch, "get_num_interop_threads", lambda: 8)
    valid, violations = DevelopmentHostFingerprint.verify_effective_single_threading()
    assert valid is False
    assert any("torch inter-op thread count" in v for v in violations)


def test_formal_development_host_guards_reject_wrong_architecture():
    runner = TrackAResourceBenchmarkRunner(
        mode=BenchmarkExecutionMode.FORMAL_DEVELOPMENT_HOST_RESOURCE
    )
    runner.target_probe["machine"] = "aarch64"
    with pytest.raises(ProvenanceIntegrityError) as exc_info:
        runner.verify_preflight_guards()
    assert "requires x86_64 development host" in str(exc_info.value)


def test_formal_development_host_guards_reject_dirty_git():
    runner = TrackAResourceBenchmarkRunner(
        mode=BenchmarkExecutionMode.FORMAL_DEVELOPMENT_HOST_RESOURCE
    )
    runner.recorder.provenance_tracker.get_git_status_clean = lambda path: False
    with pytest.raises(ProvenanceIntegrityError) as exc_info:
        runner.verify_preflight_guards()
    assert "requires a clean Git working tree" in str(exc_info.value)


def test_formal_development_host_benchmark_execution_retains_5_ae_seeds_and_outputs(tmp_path):
    runner = TrackAResourceBenchmarkRunner(
        mode=BenchmarkExecutionMode.FORMAL_DEVELOPMENT_HOST_RESOURCE,
        output_root=tmp_path,
    )
    runner.recorder.provenance_tracker.get_git_status_clean = lambda path: True
    cand_p = runner.repo_root / "research" / "environments" / "rq1-development-host-fingerprint-candidate.json"
    actual_sha = runner._compute_sha256(cand_p)
    runner.contract_loader.get_authorized_host_fingerprint_sha256 = lambda: actual_sha

    res = runner.run_formal_development_host_benchmark(
        experiment_id="HN-AISS-R1-RES-X86-20260816-TEST",
        attempt_id="attempt_001",
        devices=["Danmini_Doorbell"],
        retained_seeds=[42, 1337, 2026, 7, 99],
        batch_sizes=[1],
        num_warmup=2,
        num_measured=5,
        replicates=1,
    )

    assert res["execution_mode"] == "FORMAL_DEVELOPMENT_HOST_RESOURCE"
    assert res["primary_measurement_platform"] == "DEVELOPMENT_HOST_X86_64"
    assert res["primary_execution_backend"] == "CPU_ONLY_SINGLE_THREAD"
    assert res["if_execution_device"] == "CPU"
    assert res["ae_execution_device"] == "CPU"
    assert res["retained_seeds"] == [42, 1337, 2026, 7, 99]
    assert res["final_test_rows_accessed"] == 0
    assert res["final_test_access_prohibited"] is True

    # 1 device * 5 seeds * 1 batch * 1 rep * 5 obs = 25 observations
    assert res["total_observations"] == 25

    derived_dir = tmp_path / "HN-AISS-R1-RES-X86-20260816-TEST" / "attempt_001" / "derived"
    raw_dir = tmp_path / "HN-AISS-R1-RES-X86-20260816-TEST" / "attempt_001" / "raw"

    assert (derived_dir / "preflight_audit.json").is_file()
    assert (derived_dir / "host_fingerprint.json").is_file()
    assert (derived_dir / "resource_benchmark_summary.json").is_file()
    assert (raw_dir / "raw_telemetry.csv").is_file()

    # Re-running to the same attempt directory must fail with EvidenceOverwriteBlockedError
    with pytest.raises(EvidenceOverwriteBlockedError):
        runner.run_formal_development_host_benchmark(
            experiment_id="HN-AISS-R1-RES-X86-20260816-TEST",
            attempt_id="attempt_001",
            devices=["Danmini_Doorbell"],
        )
