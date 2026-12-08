"""Unit and regression tests for ARM64 Linux userspace portability validation."""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pytest

from homenet_aiss.core.errors import EvidenceOverwriteBlockedError, FinalTestAccessForbiddenError
from homenet_aiss.portability.arm64_validator import (
    ARM64ArchitectureMismatchError,
    ARM64PortabilityValidator,
    FrozenArtifactIncompatibleError,
    PassADescriptiveMetrics,
)


def test_final_test_partition_access_rejected():
    validator = ARM64PortabilityValidator(allow_non_arm_for_testing=True)
    with pytest.raises(FinalTestAccessForbiddenError):
        validator.assert_no_final_test_access("Danmini_Doorbell_final_test.parquet")
    with pytest.raises(FinalTestAccessForbiddenError):
        validator.assert_no_final_test_access("BENIGN_FINAL_TEST")


def test_portability_fixture_determinism_and_sha():
    repo_root = Path(__file__).resolve().parents[1]
    fixture_path = repo_root / "research" / "workloads" / "arm64-portability" / "portability_fixture_100.npz"
    manifest_path = repo_root / "research" / "workloads" / "arm64-portability" / "fixture-manifest.json"

    assert fixture_path.is_file()
    assert manifest_path.is_file()

    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    data = np.load(fixture_path)
    assert data["features"].shape == (100, 115)
    assert data["features"].dtype == np.float64
    assert str(data["device"]) == "Danmini_Doorbell"
    assert str(data["source_partition"]) == "BENIGN_VALIDATION"
    assert manifest["final_test_rows_accessed"] == 0


def test_wrong_architecture_rejected_on_x86():
    import platform
    if platform.machine().lower() not in ("aarch64", "arm64"):
        with pytest.raises(ARM64ArchitectureMismatchError) as exc_info:
            ARM64PortabilityValidator(allow_non_arm_for_testing=False)
        assert "must run on an ARM64/aarch64 host" in str(exc_info.value)


def test_missing_artifacts_raise_file_not_found(tmp_path):
    validator = ARM64PortabilityValidator(allow_non_arm_for_testing=True)
    with pytest.raises(FileNotFoundError):
        validator.load_preprocessor(tmp_path / "nonexistent_prep.joblib")
    with pytest.raises(FileNotFoundError):
        validator.load_isolation_forest(tmp_path / "nonexistent_if.joblib")
    with pytest.raises(FileNotFoundError):
        validator.load_autoencoder_module(tmp_path / "nonexistent_ae.pt")


def test_corrupted_artifact_classified_as_incompatible(tmp_path):
    validator = ARM64PortabilityValidator(allow_non_arm_for_testing=True)
    corrupt_file = tmp_path / "corrupt.bin"
    corrupt_file.write_bytes(b"CORRUPTED_BINARY_DATA")

    with pytest.raises(FrozenArtifactIncompatibleError) as exc_prep:
        validator.load_preprocessor(corrupt_file)
    assert "FROZEN_PREPROCESSOR_ARTIFACT_RUNTIME_INCOMPATIBLE" in str(exc_prep.value)

    with pytest.raises(FrozenArtifactIncompatibleError) as exc_if:
        validator.load_isolation_forest(corrupt_file)
    assert "FROZEN_IF_ARTIFACT_RUNTIME_INCOMPATIBLE" in str(exc_if.value)

    with pytest.raises(FrozenArtifactIncompatibleError) as exc_ae:
        validator.load_autoencoder_module(corrupt_file)
    assert "FROZEN_AE_ARTIFACT_RUNTIME_INCOMPATIBLE" in str(exc_ae.value)


def test_pass_a_numeric_and_decision_delta_calculation():
    validator = ARM64PortabilityValidator(allow_non_arm_for_testing=True)

    arr1 = np.array([1.0, 2.0, 3.0, 4.0])
    arr2 = np.array([1.0, 2.0, 3.0, 4.5])  # diff of 0.5 on element 3

    comp = validator.compare_numeric_arrays("test_array", arr1, arr2)
    assert comp.count == 4
    assert comp.exact_matches == 3
    assert comp.max_abs_delta == 0.5
    assert comp.mean_abs_delta == 0.125

    dec1 = np.array([0, 1, 0, 1])
    dec2 = np.array([0, 1, 1, 1])  # 1 mismatch
    dec_comp = validator.compare_binary_decisions("test_decisions", dec1, dec2)
    assert dec_comp.count == 4
    assert dec_comp.agreement_count == 3
    assert dec_comp.mismatch_count == 1


def test_pass_a_prohibits_epsilon_parameter():
    validator = ARM64PortabilityValidator(allow_non_arm_for_testing=True)
    with pytest.raises(ValueError) as exc_info:
        validator.evaluate_pass_a(arm64_outputs={}, x86_reference={}, epsilon=1e-5)
    assert "Supplying an epsilon tolerance parameter is PROHIBITED" in str(exc_info.value)


def test_pass_a_bit_exact_vs_drift_classification():
    validator = ARM64PortabilityValidator(allow_non_arm_for_testing=True)

    seeds = [42, 1337, 2026, 7, 99]
    x86_ref = {
        "preprocessed_features": [[1.0, 2.0], [3.0, 4.0]],
        "isolation_forest": {"if_scores": [0.5, 0.6], "if_decisions": [0, 1]},
        "autoencoder_seeds": {
            str(s): {
                "ae_scores": [0.1, 0.2],
                "ae_decisions": [0, 0],
                "or_decisions": [0, 1],
                "and_decisions": [0, 0],
            }
            for s in seeds
        },
    }

    # Case 1: Bit-exact clone
    metrics_exact = validator.evaluate_pass_a(x86_ref, x86_ref)
    assert metrics_exact.is_bit_exact is True
    assert metrics_exact.overall_classification == "ARM64_PASS_A_BIT_EXACT_ON_TESTED_FIXTURE"

    # Case 2: Numerical drift in one float
    drift_output = {
        "preprocessed_features": [[1.0, 2.0], [3.0, 4.00001]],
        "isolation_forest": {"if_scores": [0.5, 0.6], "if_decisions": [0, 1]},
        "autoencoder_seeds": {
            str(s): {
                "ae_scores": [0.1, 0.2],
                "ae_decisions": [0, 0],
                "or_decisions": [0, 1],
                "and_decisions": [0, 0],
            }
            for s in seeds
        },
    }
    metrics_drift = validator.evaluate_pass_a(drift_output, x86_ref)
    assert metrics_drift.is_bit_exact is False
    assert metrics_drift.overall_classification == "NUMERICAL_DRIFT_OBSERVED_REQUIRES_TOLERANCE_GOVERNANCE"



def test_attempt_directory_overwrite_blocked(tmp_path):
    validator = ARM64PortabilityValidator(allow_non_arm_for_testing=True)
    exp_id = "HN-AISS-PORT-ARM64-20260817-001"
    
    # Create attempt 1
    d1 = validator.create_attempt_dir(tmp_path, exp_id, "attempt_001")
    assert d1.is_dir()

    # Attempt to create duplicate attempt must raise EvidenceOverwriteBlockedError
    with pytest.raises(EvidenceOverwriteBlockedError):
        validator.create_attempt_dir(tmp_path, exp_id, "attempt_001")


def test_arm64_portability_contract_governance():
    repo_root = Path(__file__).resolve().parents[1]
    contract_path = repo_root / "research" / "contracts" / "arm64-portability-contract.json"
    assert contract_path.is_file()

    with open(contract_path, "r", encoding="utf-8") as f:
        contract = json.load(f)

    assert contract["contract_id"] == "CONTRACT-ARM64-USERSPACE-PORTABILITY-001"
    assert contract["activity_kind"] == "DEPLOYMENT_COMPATIBILITY_VALIDATION"
    assert contract["scientific_rq"] == "NONE"
    assert contract["rq1_status"] == "CLOSED"
    assert contract["rq2_status"] == "NOT_STARTED"
    assert contract["target_platform"] == "linux/arm64"
    assert contract["execution_mode"] == "QEMU_CONTAINER_EMULATION"
    assert contract["deployment_target"] == "NVIDIA Jetson Nano Developer Kit 4GB"
    assert contract["claim_scope"] == "ARM64_LINUX_USERSPACE_PORTABILITY_ONLY"
    assert contract["physical_jetson_validation"] == "NOT_PERFORMED"
    assert contract["performance_claims_from_emulation"] == "PROHIBITED"
    assert contract["final_test_access_prohibited"] is True
    assert contract["source_partition"] == "BENIGN_VALIDATION"
    assert contract["arm64_formal_execution_status"] == "APPROVED_VALID_WITH_DOCUMENTED_POST_RUN_DERIVED_SUPPLEMENT"
    assert contract["activity_status"] == "COMPLETE"
    assert contract["arm64_result"] == "ARM64_PASS_A_BIT_EXACT_ON_TESTED_FIXTURE"
    assert contract["pass_b_status"] == "NOT_REQUIRED"
    assert contract["five_seed_policy"]["retained_seeds"] == [42, 1337, 2026, 7, 99]

    assert contract["x86_reference_specification"]["if_score_semantics"] == "S_IF(x) = -score_samples(x)"
    assert contract["x86_reference_specification"]["old_reference_status"] == "SUPERSEDED_PRE_EXECUTION_REFERENCE_SEMANTICS_ERROR"


def test_if_score_semantics_matches_negative_score_samples():
    validator = ARM64PortabilityValidator(allow_non_arm_for_testing=True)
    from sklearn.ensemble import IsolationForest

    # Dummy fitted IF
    X_dummy = np.array([[1.0, 2.0], [3.0, 4.0], [5.0, 6.0]])
    model = IsolationForest(n_estimators=10, random_state=42).fit(X_dummy)

    expected_scores = -model.score_samples(X_dummy)
    actual_scores = validator.score_isolation_forest(model, X_dummy)

    np.testing.assert_allclose(actual_scores, expected_scores)


def test_pass_a_fails_closed_on_missing_seeds_or_sections():
    validator = ARM64PortabilityValidator(allow_non_arm_for_testing=True)

    # Reference with all 5 seeds
    x86_ref = {
        "preprocessed_features": [[1.0, 2.0]],
        "isolation_forest": {"if_scores": [0.5], "if_decisions": [0]},
        "autoencoder_seeds": {
            str(s): {"ae_scores": [0.1], "ae_decisions": [0], "or_decisions": [0], "and_decisions": [0]}
            for s in [42, 1337, 2026, 7, 99]
        },
    }

    # Case 1: Incomplete seeds in ARM64 output (only seed 42)
    arm64_incomplete_seeds = {
        "preprocessed_features": [[1.0, 2.0]],
        "isolation_forest": {"if_scores": [0.5], "if_decisions": [0]},
        "autoencoder_seeds": {
            "42": {"ae_scores": [0.1], "ae_decisions": [0], "or_decisions": [0], "and_decisions": [0]}
        },
    }
    with pytest.raises(ValueError) as exc_info:
        validator.evaluate_pass_a(arm64_incomplete_seeds, x86_ref)
    assert "missing required governed seeds" in str(exc_info.value)

    # Case 2: Missing preprocessed section
    arm64_missing_prep = {
        "isolation_forest": {"if_scores": [0.5], "if_decisions": [0]},
        "autoencoder_seeds": x86_ref["autoencoder_seeds"],
    }
    with pytest.raises(ValueError) as exc_info:
        validator.evaluate_pass_a(arm64_missing_prep, x86_ref)
    assert "missing 'preprocessed_features' section" in str(exc_info.value)


def test_pass_a_rejects_nan_and_inf_numeric_outputs():
    validator = ARM64PortabilityValidator(allow_non_arm_for_testing=True)

    valid_arr = np.array([1.0, 2.0, 3.0])
    nan_arr = np.array([1.0, np.nan, 3.0])
    inf_arr = np.array([1.0, np.inf, 3.0])

    with pytest.raises(ValueError) as exc_nan:
        validator.compare_numeric_arrays("test_nan", nan_arr, valid_arr)
    assert "Non-finite values" in str(exc_nan.value)

    with pytest.raises(ValueError) as exc_inf:
        validator.compare_numeric_arrays("test_inf", inf_arr, valid_arr)
    assert "Non-finite values" in str(exc_inf.value)


def test_artifact_identity_sha_verification(tmp_path):
    validator = ARM64PortabilityValidator(allow_non_arm_for_testing=True)
    test_file = tmp_path / "model.bin"
    test_file.write_bytes(b"VALID_BYTES")
    valid_sha = validator.compute_sha256(test_file)

    # Matching SHA succeeds
    validator.verify_frozen_artifact_identity(test_file, valid_sha)

    # Mismatched SHA raises ArtifactIntegrityError
    from homenet_aiss.core.errors import ArtifactIntegrityError
    with pytest.raises(ArtifactIntegrityError) as exc_info:
        validator.verify_frozen_artifact_identity(test_file, "0" * 64)
    assert "FROZEN_ARTIFACT_IDENTITY_MISMATCH" in str(exc_info.value)


def test_formal_mode_rejects_x86_and_disallows_bypass():
    import platform
    if platform.machine().lower() not in ("aarch64", "arm64"):
        # In formal mode, allow_non_arm_for_testing=True is ignored and must raise ARM64ArchitectureMismatchError
        with pytest.raises(ARM64ArchitectureMismatchError):
            ARM64PortabilityValidator(is_formal_mode=True, allow_non_arm_for_testing=True)


def test_formal_preflight_audit_success_and_schema():
    repo_root = Path(__file__).resolve().parents[1]
    validator = ARM64PortabilityValidator(repo_root=repo_root, allow_non_arm_for_testing=True)

    contract_p = repo_root / "research" / "contracts" / "arm64-portability-contract.json"
    freeze_manifest_p = repo_root / "research" / "contracts" / "track-a-freeze-manifest.json"
    fixture_manifest_p = repo_root / "research" / "workloads" / "arm64-portability" / "fixture-manifest.json"
    fixture_p = repo_root / "research" / "workloads" / "arm64-portability" / "portability_fixture_100.npz"
    ref_p = repo_root / "research" / "workloads" / "arm64-portability" / "x86_reference_outputs.json"
    models_dir = repo_root / "experiments" / "track_a" / "HN-AISS-P1B-20260816-001" / "attempt_001" / "raw" / "Danmini_Doorbell"

    audit = validator.run_preflight_audit(
        contract_path=contract_p,
        freeze_manifest_path=freeze_manifest_p,
        fixture_manifest_path=fixture_manifest_p,
        fixture_path=fixture_p,
        reference_path=ref_p,
        models_dir=models_dir,
    )

    assert audit["experiment_id"] == "HN-AISS-PORT-ARM64-20260817-001"
    assert audit["attempt_id"] == "attempt_001"
    assert audit["preflight_status"] == "PASSED"
    assert audit["fixture_integrity"]["final_test_rows_accessed"] == 0
    assert audit["fixture_integrity"]["row_count"] == 100
    assert audit["fixture_integrity"]["feature_count"] == 115
    assert audit["governed_seeds"] == [42, 1337, 2026, 7, 99]
    assert "contract_sha256" in audit["governed_checksums"]
    assert audit["governed_checksums"]["freeze_manifest_sha256"] == "747f96f1064872c5d6fcae8bab35b2b8e05ddeebcbc1d108a256550130b2c85b"
    assert audit["governed_checksums"]["fixture_sha256"] == "76eb57b704b02fdd83ca1a399d6d08fe1211e0549d3b1787d342824ca33f5d48"
    assert audit["governed_checksums"]["x86_reference_sha256"] == "48bf4465debab925d255c0bd2c10cdadcfc0e2f15533139537dd78ac58712abb"


def test_formal_preflight_fails_on_missing_governance_file(tmp_path):
    repo_root = Path(__file__).resolve().parents[1]
    validator = ARM64PortabilityValidator(repo_root=repo_root, allow_non_arm_for_testing=True)
    from homenet_aiss.core.errors import ArtifactIntegrityError

    contract_p = repo_root / "research" / "contracts" / "arm64-portability-contract.json"
    freeze_manifest_p = repo_root / "research" / "contracts" / "track-a-freeze-manifest.json"
    fixture_manifest_p = repo_root / "research" / "workloads" / "arm64-portability" / "fixture-manifest.json"
    fixture_p = repo_root / "research" / "workloads" / "arm64-portability" / "portability_fixture_100.npz"
    ref_p = repo_root / "research" / "workloads" / "arm64-portability" / "x86_reference_outputs.json"
    models_dir = repo_root / "experiments" / "track_a" / "HN-AISS-P1B-20260816-001" / "attempt_001" / "raw" / "Danmini_Doorbell"

    # Missing freeze manifest fails closed
    with pytest.raises(ArtifactIntegrityError) as exc_info:
        validator.run_preflight_audit(
            contract_path=contract_p,
            freeze_manifest_path=tmp_path / "missing_freeze.json",
            fixture_manifest_path=fixture_manifest_p,
            fixture_path=fixture_p,
            reference_path=ref_p,
            models_dir=models_dir,
        )
    assert "Track A Freeze Manifest missing" in str(exc_info.value)


def test_formal_preflight_fails_on_corrupted_fixture_sha(tmp_path):
    repo_root = Path(__file__).resolve().parents[1]
    validator = ARM64PortabilityValidator(repo_root=repo_root, allow_non_arm_for_testing=True)
    from homenet_aiss.core.errors import ArtifactIntegrityError

    contract_p = repo_root / "research" / "contracts" / "arm64-portability-contract.json"
    freeze_manifest_p = repo_root / "research" / "contracts" / "track-a-freeze-manifest.json"
    fixture_manifest_p = repo_root / "research" / "workloads" / "arm64-portability" / "fixture-manifest.json"
    ref_p = repo_root / "research" / "workloads" / "arm64-portability" / "x86_reference_outputs.json"
    models_dir = repo_root / "experiments" / "track_a" / "HN-AISS-P1B-20260816-001" / "attempt_001" / "raw" / "Danmini_Doorbell"

    corrupted_fixture = tmp_path / "corrupt_fixture.npz"
    corrupted_fixture.write_bytes(b"CORRUPT_BYTES")

    with pytest.raises(ArtifactIntegrityError) as exc_info:
        validator.run_preflight_audit(
            contract_path=contract_p,
            freeze_manifest_path=freeze_manifest_p,
            fixture_manifest_path=fixture_manifest_p,
            fixture_path=corrupted_fixture,
            reference_path=ref_p,
            models_dir=models_dir,
        )
    assert "Fixture SHA mismatch" in str(exc_info.value)


def test_formal_preflight_fails_on_dirty_git(monkeypatch):
    repo_root = Path(__file__).resolve().parents[1]
    validator = ARM64PortabilityValidator(repo_root=repo_root, allow_non_arm_for_testing=True)
    validator.is_formal_mode = True  # force formal mode for test

    import subprocess
    from homenet_aiss.core.errors import ProvenanceIntegrityError

    def fake_check_output(cmd, **kwargs):
        if "rev-parse" in cmd:
            return "dummy_head_sha\n"
        if "status" in cmd:
            return " M some_dirty_file.py\n"
        return ""

    monkeypatch.setattr(subprocess, "check_output", fake_check_output)

    with pytest.raises(ProvenanceIntegrityError) as exc_info:
        validator.check_git_provenance()
    assert "clean working tree" in str(exc_info.value)


def test_formal_attempt_directory_and_manifest_schema_in_temp_dir(tmp_path):
    repo_root = Path(__file__).resolve().parents[1]
    validator = ARM64PortabilityValidator(repo_root=repo_root, allow_non_arm_for_testing=True)

    attempt_dir = validator.create_attempt_dir(
        output_root=tmp_path,
        experiment_id="HN-AISS-PORT-ARM64-20260817-001",
        attempt_id="attempt_001",
    )
    assert (attempt_dir / "preflight").is_dir()
    assert (attempt_dir / "raw").is_dir()
    assert (attempt_dir / "derived").is_dir()

    # Collision test
    from homenet_aiss.core.errors import EvidenceOverwriteBlockedError
    with pytest.raises(EvidenceOverwriteBlockedError):
        validator.create_attempt_dir(
            output_root=tmp_path,
            experiment_id="HN-AISS-PORT-ARM64-20260817-001",
            attempt_id="attempt_001",
        )


def _load_host_launcher_class():
    import importlib.util
    repo_root = Path(__file__).resolve().parents[1]
    launcher_path = repo_root / "scripts" / "portability" / "run_formal_arm64_pass_a.py"
    spec = importlib.util.spec_from_file_location("run_formal_arm64_pass_a", launcher_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.HostFormalPortabilityLauncher


def test_host_launcher_rejects_pending_authorization():
    HostFormalPortabilityLauncher = _load_host_launcher_class()
    from homenet_aiss.core.errors import ProvenanceIntegrityError

    launcher = HostFormalPortabilityLauncher(authorized_commit_override=None)
    with pytest.raises(ProvenanceIntegrityError) as exc_info:
        launcher.verify_host_git_state("PENDING_HUMAN_AUTHORIZATION")
    assert "FORMAL_ARM64_EXECUTION_COMMIT_PENDING_HUMAN_AUTHORIZATION" in str(exc_info.value)


def test_host_launcher_rejects_commit_mismatch(monkeypatch):
    HostFormalPortabilityLauncher = _load_host_launcher_class()
    from homenet_aiss.core.errors import ProvenanceIntegrityError
    import subprocess

    launcher = HostFormalPortabilityLauncher()

    def fake_check_output(cmd, **kwargs):
        if "rev-parse" in cmd:
            return "different_commit_sha_12345\n"
        if "status" in cmd:
            return ""
        return ""

    monkeypatch.setattr(subprocess, "check_output", fake_check_output)

    with pytest.raises(ProvenanceIntegrityError) as exc_info:
        launcher.verify_host_git_state("authorized_commit_abcde")
    assert "does not match authorized formal execution commit" in str(exc_info.value)


def test_host_launcher_docker_command_has_writable_mount():
    HostFormalPortabilityLauncher = _load_host_launcher_class()

    repo_root = Path(__file__).resolve().parents[1]
    launcher = HostFormalPortabilityLauncher(repo_root=repo_root)
    cmd = launcher.build_docker_run_command(repo_root / "research" / "workloads" / "arm64-portability" / "host_provenance_handoff.json")

    cmd_str = " ".join(cmd)
    assert "--platform linux/arm64" in cmd_str
    assert ":ro" in cmd_str
    assert "experiments/portability:/app/experiments/portability:rw" in cmd_str
    assert "--mode FORMAL_ARM64_PASS_A" in cmd_str



def test_container_validator_requires_valid_handoff_in_formal_mode(tmp_path):
    repo_root = Path(__file__).resolve().parents[1]
    validator = ARM64PortabilityValidator(repo_root=repo_root, is_formal_mode=False, allow_non_arm_for_testing=True)
    validator.is_formal_mode = True  # force formal mode for test

    contract_p = repo_root / "research" / "contracts" / "arm64-portability-contract.json"
    freeze_manifest_p = repo_root / "research" / "contracts" / "track-a-freeze-manifest.json"
    fixture_manifest_p = repo_root / "research" / "workloads" / "arm64-portability" / "fixture-manifest.json"
    fixture_p = repo_root / "research" / "workloads" / "arm64-portability" / "portability_fixture_100.npz"
    ref_p = repo_root / "research" / "workloads" / "arm64-portability" / "x86_reference_outputs.json"
    models_dir = repo_root / "experiments" / "track_a" / "HN-AISS-P1B-20260816-001" / "attempt_001" / "raw" / "Danmini_Doorbell"

    # Missing handoff fails
    from homenet_aiss.core.errors import ProvenanceIntegrityError
    with pytest.raises(ProvenanceIntegrityError) as exc_missing:
        validator.run_preflight_audit(
            contract_path=contract_p,
            freeze_manifest_path=freeze_manifest_p,
            fixture_manifest_path=fixture_manifest_p,
            fixture_path=fixture_p,
            reference_path=ref_p,
            models_dir=models_dir,
            handoff_path=None,
        )
    assert "requires a verified host provenance handoff" in str(exc_missing.value)

    # Mismatched commit in handoff fails
    bad_handoff = tmp_path / "bad_handoff.json"
    with open(bad_handoff, "w") as f:
        json.dump({
            "source_provenance": {
                "authorized_git_commit": "AUTH_123",
                "observed_host_git_commit": "DIFFERENT_456",
                "host_git_clean": True,
            }
        }, f)

    with pytest.raises(ProvenanceIntegrityError) as exc_mismatch:
        validator.run_preflight_audit(
            contract_path=contract_p,
            freeze_manifest_path=freeze_manifest_p,
            fixture_manifest_path=fixture_manifest_p,
            fixture_path=fixture_p,
            reference_path=ref_p,
            models_dir=models_dir,
            handoff_path=bad_handoff,
        )
    assert "DIFFERENT_456" in str(exc_mismatch.value)


def test_forensic_evidence_audit_record_integrity():
    repo_root = Path(__file__).resolve().parents[1]
    audit_file = repo_root / "research" / "audits" / "arm64-pass-a-attempt-001-evidence-audit.json"
    assert audit_file.is_file()

    with open(audit_file, "r", encoding="utf-8") as f:
        audit = json.load(f)

    assert audit["audit_id"] == "AUDIT-ARM64-PASS-A-ATTEMPT-001-20260817"
    assert audit["target_experiment"] == "HN-AISS-PORT-ARM64-20260817-001"
    assert audit["target_attempt"] == "attempt_001"
    assert audit["formal_execution_commit"] == "46d11276501a4a113e33543f66b4866d614f7b62"
    assert audit["audit_classification"] == "ARM64_PASS_A_ATTEMPT_001_VALID_WITH_DOCUMENTED_POST_RUN_DERIVED_SUPPLEMENT"
    assert audit["scientific_result"] == "ARM64_PASS_A_BIT_EXACT_ON_TESTED_FIXTURE"
    assert audit["independent_recomputation"]["is_bit_exact"] is True
    assert audit["final_test_audit"]["final_test_rows_accessed"] == 0
