"""Test contract parity between runtime configuration and governed Phase 0 contracts."""

import json
from pathlib import Path
import pytest
from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.core.config import ExperimentConfig




def test_contract_loader_extracts_frozen_values():
    loader = GovernedContractLoader()
    
    # 1. Schema digest parity
    schema_digest = loader.get_frozen_schema_digest()
    assert schema_digest == "5ca9a48b31986f98463a7b163c3a262f32cdaaf75059b20fb19b4aa55c547983"
    
    # 2. Seeds list parity
    seeds = loader.get_frozen_seeds()
    assert seeds == [42, 1337, 2026, 7, 99]
    
    # 3. Split ratios parity
    split_ratios = loader.get_frozen_split_ratios()
    assert split_ratios["train"] == 0.60
    assert split_ratios["validation"] == 0.20
    assert split_ratios["final_test"] == 0.20
    
    # 4. Primary IF config parity
    if_config = loader.get_primary_if_config()
    assert if_config["n_estimators"] == 100
    assert if_config["max_samples"] == "auto"
    assert if_config["max_features"] == 1.0
    assert if_config["bootstrap"] is False
    assert if_config["contamination"] == "auto"
    
    # 5. AE training hyperparameters parity
    ae_params = loader.get_ae_training_hyperparameters()
    assert ae_params["batch_size"] == 256
    assert ae_params["max_epochs"] == 100
    assert ae_params["early_stopping_patience"] == 10
    assert ae_params["activation"] == "LeakyReLU"
    assert ae_params["initialization"] == "kaiming_uniform"

    # 6. Resource benchmark contract parity
    res_contract = loader.load_resource_benchmark_contract()
    assert res_contract["record_id"] == "rq1-resource-benchmark-contract-00"
    assert res_contract["contract_status"] == "proposed"
    assert res_contract["protocol_status"] == "frozen"
    assert res_contract["amendment"]["amendment_id"] == "AMENDMENT-RQ1-RES-PLATFORM-20260816-001"
    assert res_contract["amendment"]["primary_measurement_platform"] == "DEVELOPMENT_HOST_X86_64"
    assert res_contract["amendment"]["primary_execution_backend"] == "CPU_ONLY_SINGLE_THREAD"
    assert res_contract["amendment"]["development_host_fingerprint_status"] == "OBSERVED_AND_FROZEN"
    assert res_contract["amendment"]["authorized_development_host_fingerprint_sha256"] == "21abe649a5da84f3a38da649ed53129076038e8c8c314af5ca4bad6a4cad237f"
    spec = res_contract["records"][0]
    assert spec["record_id"] == "CONTRACT-RQ1-RESOURCE-BENCHMARK-001"
    assert spec["contract_status"] == "proposed"
    assert spec["protocol_status"] == "frozen"
    assert spec["primary_measurement_platform"] == "DEVELOPMENT_HOST_X86_64"
    assert spec["formal_resource_mode"] == "FORMAL_DEVELOPMENT_HOST_RESOURCE"
    assert spec["primary_execution_backend"] == "CPU_ONLY_SINGLE_THREAD"
    assert spec["if_execution_device"] == "CPU"
    assert spec["ae_execution_device"] == "CPU"
    assert spec["cuda_accelerated_x86_resource"] == "NOT_PRIMARY"
    assert spec["development_host_fingerprint_status"] == "OBSERVED_AND_FROZEN"
    assert spec["deployment_target"] == "NVIDIA Jetson Nano Developer Kit 4GB"
    assert spec["total_validation_rows"] == 111183
    assert loader.get_authorized_workload_manifest_sha256() == "278d58d1eed7cbe94dd5d8ecf17210c15befe77ab8c946ac2438dfc1850e8742"
    assert loader.get_authorized_host_fingerprint_sha256() == "21abe649a5da84f3a38da649ed53129076038e8c8c314af5ca4bad6a4cad237f"






def test_experiment_config_factory_matches_contract():
    config = ExperimentConfig.from_governed_contracts()
    assert config.dataset.schema_header_sha256 == "5ca9a48b31986f98463a7b163c3a262f32cdaaf75059b20fb19b4aa55c547983"

    assert config.seeds == (42, 1337, 2026, 7, 99)
    assert config.split.train_ratio == 0.60
    assert config.split.validation_ratio == 0.20
    assert config.split.final_test_ratio == 0.20
    assert config.isolation_forest.n_estimators == 100
    assert config.isolation_forest.max_samples == "auto"
    assert config.autoencoder.batch_size == 256
    assert config.autoencoder.max_epochs == 100
    assert config.autoencoder.early_stopping_patience == 10
    assert config.threshold.primary_target_fpr_q == 0.01
    assert config.threshold.ablation_target_fpr_q == 0.05
    assert config.threshold.interpolation_method == "linear"
    
    # Config hash must be deterministic
    h1 = config.compute_config_hash()
    h2 = config.compute_config_hash()
    assert len(h1) == 64
    assert h1 == h2


def test_rq1_integrated_results_artifacts_exist_and_match():
    repo_root = Path(__file__).resolve().parents[1]
    res_dir = repo_root / "research" / "results"

    char_p = res_dir / "rq1-resource-characterization.md"
    int_p = res_dir / "rq1-integrated-finding.md"
    sum_p = res_dir / "rq1-resource-summary.csv"
    pareto_p = res_dir / "rq1-detection-resource-pareto.csv"

    assert char_p.is_file()
    assert int_p.is_file()
    assert sum_p.is_file()
    assert pareto_p.is_file()

    import pandas as pd
    pareto_df = pd.read_csv(pareto_p)
    assert len(pareto_df) == 20  # 4 policies * 5 batch sizes
    assert set(pareto_df["policy"]) == {"IF", "AE", "OR", "AND"}
    assert set(pareto_df["batch_size"]) == {1, 16, 64, 256, 1024}

    # Verify Pareto frontier logic across all batch sizes
    for b in [1, 16, 64, 256, 1024]:
        sub = pareto_df[pareto_df["batch_size"] == b]
        ae = sub[sub["policy"] == "AE"].iloc[0]
        o_r = sub[sub["policy"] == "OR"].iloc[0]
        i_f = sub[sub["policy"] == "IF"].iloc[0]
        and_p = sub[sub["policy"] == "AND"].iloc[0]

        # AE strictly dominates OR
        assert ae["is_pareto_optimal"] is True or ae["is_pareto_optimal"] == 1
        assert o_r["is_pareto_optimal"] is False or o_r["is_pareto_optimal"] == 0
        assert o_r["dominated_by"] == "AE"
        assert ae["dominates"] == "OR"

        # AND and IF are Pareto-optimal (non-dominated due to lower FPR)
        assert and_p["is_pareto_optimal"] is True or and_p["is_pareto_optimal"] == 1
        assert i_f["is_pareto_optimal"] is True or i_f["is_pareto_optimal"] == 1
        assert and_p["dominated_by"] == "NONE"
        assert i_f["dominated_by"] == "NONE"

    # Verify integrated finding text integrity
    with open(int_p, "r", encoding="utf-8") as f:
        text = f.read()

    # Exact governed H1 wording
    assert "The combined anomaly ensemble will produce a better detection / false-positive trade-off than either Isolation Forest or Autoencoder alone." in text
    assert "H1 = NOT_SUPPORTED" in text

    # Provenance
    assert "e2657131ff97b7c16a4055fdd36f7d328b0173be" in text
    assert "3ea42d2eeb145f184f78de976a7e5b4038907671" in text
    assert "47ff3b16230496f5defbe038c6c490143e7057a0" in text

    # No forbidden overclaims
    assert "statistical parity" not in text
    assert "statistical equivalence" not in text
    assert "no significant difference" not in text
    assert "zero loss in detection accuracy" not in text
    assert "optimal anomaly detection architecture" not in text

    # Verify RQ1 gate closure record
    closure_p = repo_root / "research" / "gates" / "rq1-gate-closure.json"
    assert closure_p.is_file()
    with open(closure_p, "r", encoding="utf-8") as f:
        closure = json.load(f)
    assert closure["rq1_status"] == "CLOSED"
    assert closure["rq1_gate_decision"] == "APPROVED_INTEGRATED_EVIDENCE_COMPLETE"
    assert closure["h1_outcome"] == "H1_NOT_SUPPORTED"
    assert closure["approved_pareto_analysis"]["or_strictly_dominated_by_ae"] is True
    assert closure["platform_qualifications"]["resource_measurement_platform"] == "DEVELOPMENT_HOST_X86_64"
    assert closure["platform_qualifications"]["arm64_portability_status"] == "NOT_STARTED"
    assert closure["platform_qualifications"]["rq2_status"] == "NOT_STARTED"


def test_arm64_portability_contract_parity():
    repo_root = Path(__file__).resolve().parents[1]
    contract_p = repo_root / "research" / "contracts" / "arm64-portability-contract.json"
    assert contract_p.is_file()

    with open(contract_p, "r", encoding="utf-8") as f:
        spec = json.load(f)

    assert spec["contract_id"] == "CONTRACT-ARM64-USERSPACE-PORTABILITY-001"
    assert spec["activity_kind"] == "DEPLOYMENT_COMPATIBILITY_VALIDATION"
    assert spec["scientific_rq"] == "NONE"
    assert spec["rq1_status"] == "CLOSED"
    assert spec["rq2_status"] == "NOT_STARTED"
    assert spec["target_platform"] == "linux/arm64"
    assert spec["execution_mode"] == "QEMU_CONTAINER_EMULATION"
    assert spec["deployment_target"] == "NVIDIA Jetson Nano Developer Kit 4GB"
    assert spec["claim_scope"] == "ARM64_LINUX_USERSPACE_PORTABILITY_ONLY"
    assert spec["physical_jetson_validation"] == "NOT_PERFORMED"
    assert spec["performance_claims_from_emulation"] == "PROHIBITED"
    assert spec["final_test_access_prohibited"] is True
    assert spec["arm64_formal_execution_status"] == "APPROVED_VALID_WITH_DOCUMENTED_POST_RUN_DERIVED_SUPPLEMENT"
    assert spec["activity_status"] == "COMPLETE"
    assert spec["arm64_result"] == "ARM64_PASS_A_BIT_EXACT_ON_TESTED_FIXTURE"
    assert spec["pass_b_status"] == "NOT_REQUIRED"
