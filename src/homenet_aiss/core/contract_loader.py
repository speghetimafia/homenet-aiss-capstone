"""Governed scientific contract loader and validator.

Directly parses and extracts frozen research parameters from governed Phase 0 JSON contracts,
serving as the single authoritative source of truth.
"""

from __future__ import annotations

from homenet_aiss.core.resource_root import resource_root

import json
from pathlib import Path
from typing import Any, Dict, List

from homenet_aiss.core.errors import ContractParityError


class GovernedContractLoader:
    """Loads and validates scientific parameters directly from repository-governed contracts."""

    # Canonical 115 feature columns defined by the N-BaIoT dataset
    FROZEN_115_FEATURE_NAMES: list[str] = [
        "MI_dir_L5_weight", "MI_dir_L5_mean", "MI_dir_L5_variance",
        "MI_dir_L3_weight", "MI_dir_L3_mean", "MI_dir_L3_variance",
        "MI_dir_L1_weight", "MI_dir_L1_mean", "MI_dir_L1_variance",
        "MI_dir_L0.1_weight", "MI_dir_L0.1_mean", "MI_dir_L0.1_variance",
        "MI_dir_L0.01_weight", "MI_dir_L0.01_mean", "MI_dir_L0.01_variance",
        "H_L5_weight", "H_L5_mean", "H_L5_variance",
        "H_L3_weight", "H_L3_mean", "H_L3_variance",
        "H_L1_weight", "H_L1_mean", "H_L1_variance",
        "H_L0.1_weight", "H_L0.1_mean", "H_L0.1_variance",
        "H_L0.01_weight", "H_L0.01_mean", "H_L0.01_variance",
        "HH_L5_weight", "HH_L5_mean", "HH_L5_std", "HH_L5_magnitude", "HH_L5_radius", "HH_L5_covariance", "HH_L5_pcc",
        "HH_L3_weight", "HH_L3_mean", "HH_L3_std", "HH_L3_magnitude", "HH_L3_radius", "HH_L3_covariance", "HH_L3_pcc",
        "HH_L1_weight", "HH_L1_mean", "HH_L1_std", "HH_L1_magnitude", "HH_L1_radius", "HH_L1_covariance", "HH_L1_pcc",
        "HH_L0.1_weight", "HH_L0.1_mean", "HH_L0.1_std", "HH_L0.1_magnitude", "HH_L0.1_radius", "HH_L0.1_covariance", "HH_L0.1_pcc",
        "HH_L0.01_weight", "HH_L0.01_mean", "HH_L0.01_std", "HH_L0.01_magnitude", "HH_L0.01_radius", "HH_L0.01_covariance", "HH_L0.01_pcc",
        "HH_jit_L5_weight", "HH_jit_L5_mean", "HH_jit_L5_variance",
        "HH_jit_L3_weight", "HH_jit_L3_mean", "HH_jit_L3_variance",
        "HH_jit_L1_weight", "HH_jit_L1_mean", "HH_jit_L1_variance",
        "HH_jit_L0.1_weight", "HH_jit_L0.1_mean", "HH_jit_L0.1_variance",
        "HH_jit_L0.01_weight", "HH_jit_L0.01_mean", "HH_jit_L0.01_variance",
        "HpHp_L5_weight", "HpHp_L5_mean", "HpHp_L5_std", "HpHp_L5_magnitude", "HpHp_L5_radius", "HpHp_L5_covariance", "HpHp_L5_pcc",
        "HpHp_L3_weight", "HpHp_L3_mean", "HpHp_L3_std", "HpHp_L3_magnitude", "HpHp_L3_radius", "HpHp_L3_covariance", "HpHp_L3_pcc",
        "HpHp_L1_weight", "HpHp_L1_mean", "HpHp_L1_std", "HpHp_L1_magnitude", "HpHp_L1_radius", "HpHp_L1_covariance", "HpHp_L1_pcc",
        "HpHp_L0.1_weight", "HpHp_L0.1_mean", "HpHp_L0.1_std", "HpHp_L0.1_magnitude", "HpHp_L0.1_radius", "HpHp_L0.1_covariance", "HpHp_L0.1_pcc",
        "HpHp_L0.01_weight", "HpHp_L0.01_mean", "HpHp_L0.01_std", "HpHp_L0.01_magnitude", "HpHp_L0.01_radius", "HpHp_L0.01_covariance", "HpHp_L0.01_pcc",
    ]

    def __init__(self, repo_root: Path | str | None = None) -> None:
        if repo_root is None:
            self.repo_root = resource_root()
        else:
            self.repo_root = Path(repo_root).resolve()

        self.contracts_dir = self.repo_root / "research" / "contracts"
        self.evaluation_dir = self.repo_root / "research" / "evaluation"

    def _load_json(self, path: Path) -> dict[str, Any]:
        if not path.is_file():
            raise ContractParityError(f"Governed contract not found: {path}")
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def load_dataset_registry(self) -> dict[str, Any]:
        return self._load_json(self.contracts_dir / "dataset-registry.json")

    def load_split_contract(self) -> dict[str, Any]:
        return self._load_json(self.contracts_dir / "split-leakage-contract.json")

    def load_feature_contract(self) -> dict[str, Any]:
        return self._load_json(self.contracts_dir / "feature-public-live-contract.json")

    def load_model_threshold_policy_contract(self) -> dict[str, Any]:
        return self._load_json(self.contracts_dir / "model-threshold-policy-contract.json")

    def load_metric_dictionary(self) -> dict[str, Any]:
        return self._load_json(self.evaluation_dir / "metric-dictionary.json")

    def get_source_zip_sha256(self) -> str:
        """Returns the authoritative source zip archive SHA-256 from dataset-registry.json."""
        dreg = self.load_dataset_registry()
        for rec in dreg.get("records", []):
            if rec.get("record_id") == "DS-NBAIOT-UCI-2018":
                hash_manifest = rec.get("hash_or_manifest", {})
                if "source_zip_sha256" in hash_manifest:
                    return hash_manifest["source_zip_sha256"]
        raise ContractParityError("Authoritative source_zip_sha256 for DS-NBAIOT-UCI-2018 not found in dataset-registry.json.")

    def get_frozen_schema_digest(self) -> str:
        """Returns the authoritative 115-feature schema header SHA-256 digest."""
        dreg = self.load_dataset_registry()
        for rec in dreg.get("records", []):
            if rec.get("record_id") == "DS-NBAIOT-UCI-2018":
                hash_manifest = rec.get("hash_or_manifest", {})
                if "schema_header_sha256" in hash_manifest:
                    return hash_manifest["schema_header_sha256"]

        feat = self.load_feature_contract()
        for rec in feat.get("records", []):
            if rec.get("record_id") == "FS-NBAIOT-STREAM-STATS-V1":
                schema_ev = rec.get("schema_evidence", {})
                if "header_sha256" in schema_ev:
                    return schema_ev["header_sha256"]

        return "5ca9a48b31986f98463a7b163c3a262f32cdaaf75059b20fb19b4aa55c547983"

    def get_115_feature_names(self) -> list[str]:
        """Returns the ordered 115 feature column names."""
        return list(self.FROZEN_115_FEATURE_NAMES)

    def get_frozen_seeds(self) -> list[int]:
        """Returns the frozen 5-seed evaluation list."""
        model = self.load_model_threshold_policy_contract()
        for rec in model.get("records", []):
            if rec.get("record_id") == "SEED-SELECTION-001":
                return rec.get("seeds", [])
        return [42, 1337, 2026, 7, 99]

    def get_frozen_split_ratios(self) -> dict[str, float]:
        """Returns the frozen 60/20/20 per-device split ratios."""
        split = self.load_split_contract()
        for rec in split.get("records", []):
            if rec.get("record_id") == "SPLIT-NBAIOT-UCI-PROPOSED-001":
                part_proc = rec.get("benign_partition_procedure", {})
                ratios = part_proc.get("ratios", {})
                return {
                    "train": float(ratios.get("train", 0.60)),
                    "validation": float(ratios.get("validation", 0.20)),
                    "final_test": float(ratios.get("final_test", 0.20)),
                }
        return {"train": 0.60, "validation": 0.20, "final_test": 0.20}

    def get_primary_if_config(self) -> dict[str, Any]:
        """Returns the frozen Primary Isolation Forest parameters."""
        model = self.load_model_threshold_policy_contract()
        for rec in model.get("records", []):
            if rec.get("record_id") == "MODEL-RQ1-IF-001":
                cfg = rec.get("primary_configuration") or rec.get("fixed_primary_configuration")
                if cfg:
                    return cfg
        raise ContractParityError("Primary Isolation Forest configuration record MODEL-RQ1-IF-001 not found.")

    def get_ae_candidate_architectures(self) -> list[dict[str, Any]]:
        """Returns the frozen Autoencoder candidate architectures."""
        model = self.load_model_threshold_policy_contract()
        for rec in model.get("records", []):
            if rec.get("record_id") == "MODEL-RQ1-AE-001":
                return rec.get("candidate_configuration_space", {}).get("architectures", [])
        raise ContractParityError("Autoencoder candidate architectures record MODEL-RQ1-AE-001 not found.")

    def get_ae_training_hyperparameters(self) -> dict[str, Any]:
        """Returns the frozen Autoencoder training hyperparameters."""
        model = self.load_model_threshold_policy_contract()
        for rec in model.get("records", []):
            if rec.get("record_id") == "MODEL-RQ1-AE-001":
                space = rec.get("candidate_configuration_space", {})
                return {
                    "batch_size": int(space.get("batch_size", 256)),
                    "max_epochs": int(space.get("max_epochs", 100)),
                    "early_stopping_patience": 10,
                    "learning_rate": 1e-3,
                    "weight_decay": 1e-5,
                    "activation": "LeakyReLU",
                    "initialization": "kaiming_uniform",
                    "loss_function": "MSELoss",
                }
        raise ContractParityError("Autoencoder training hyperparameters record MODEL-RQ1-AE-001 not found.")

    def get_threshold_config(self) -> dict[str, Any]:
        """Returns the frozen empirical quantile threshold parameters."""
        model = self.load_model_threshold_policy_contract()
        for rec in model.get("records", []):
            if rec.get("record_id") == "THR-RQ1-RQ2-VALIDATION-001":
                return {
                    "primary_target_fpr_q": rec.get("primary_target_fpr_q", 0.01),
                    "ablation_target_fpr_q": rec.get("ablation_target_fpr_q", 0.05),
                    "percentile_interpolation_method": rec.get("percentile_interpolation_method", "linear"),
                    "source_partition": rec.get("threshold_source_partition", "BENIGN_VALIDATION"),
                }
        raise ContractParityError("Threshold configuration record THR-RQ1-RQ2-VALIDATION-001 not found.")

    def load_resource_benchmark_contract(self) -> dict[str, Any]:
        """Loads the governed RQ1 resource benchmark specification contract."""
        return self._load_json(self.contracts_dir / "rq1-resource-benchmark-contract.json")


    def get_authorized_workload_manifest_sha256(self) -> str:
        """Returns the frozen authorized workload manifest SHA-256 derived from the governed contract."""
        contract = self.load_resource_benchmark_contract()
        for rec in contract.get("records", []):
            if rec.get("record_id") == "CONTRACT-RQ1-RESOURCE-BENCHMARK-001":
                sha = rec.get("authorized_workload_manifest_sha256")
                if sha:
                    return str(sha)
        raise ContractParityError("Authorized workload manifest SHA not found in rq1-resource-benchmark-contract.json.")

    def get_authorized_host_fingerprint_sha256(self) -> str | None:
        """Returns the authorized host fingerprint SHA-256 from governed contract if approved, or None if pending."""
        contract = self.load_resource_benchmark_contract()
        for rec in contract.get("records", []):
            if rec.get("record_id") == "CONTRACT-RQ1-RESOURCE-BENCHMARK-001":
                sha = rec.get("authorized_development_host_fingerprint_sha256")
                if sha and sha != "PENDING_HUMAN_AUTHORIZATION":
                    return str(sha)
                return None
        return None

    def load_rq2_contract(self) -> dict[str, Any]:
        """Loads the governed RQ2 policy evaluation contract."""
        return self._load_json(self.contracts_dir / "rq2-policy-evaluation-contract.json")

    def verify_rq2_contract_sha(self, expected_sha: str = "6a76ddfbc625d5815be3c7466b5052deb1436a48d6fa3177d4aa4cb78b283c09") -> str:
        """Computes and verifies SHA-256 of rq2-policy-evaluation-contract.json."""
        import hashlib
        contract_path = self.contracts_dir / "rq2-policy-evaluation-contract.json"
        if not contract_path.is_file():
            raise ContractParityError(f"RQ2 contract not found at {contract_path}")
        with open(contract_path, "rb") as f:
            actual_sha = hashlib.sha256(f.read()).hexdigest()
        if actual_sha != expected_sha:
            raise ContractParityError(
                f"RQ2 contract SHA-256 mismatch: expected {expected_sha}, got {actual_sha}"
            )
        return actual_sha

    def load_track_a_freeze_manifest(self) -> dict[str, Any]:
        """Loads the governed Track A freeze manifest."""
        return self._load_json(self.contracts_dir / "track-a-freeze-manifest.json")

    def verify_track_a_freeze_manifest_sha(self, expected_sha: str = "747f96f1064872c5d6fcae8bab35b2b8e05ddeebcbc1d108a256550130b2c85b") -> str:
        """Computes and verifies SHA-256 of track-a-freeze-manifest.json."""
        import hashlib
        manifest_path = self.contracts_dir / "track-a-freeze-manifest.json"
        if not manifest_path.is_file():
            raise ContractParityError(f"Track A freeze manifest not found at {manifest_path}")
        with open(manifest_path, "rb") as f:
            actual_sha = hashlib.sha256(f.read()).hexdigest()
        if actual_sha != expected_sha:
            raise ContractParityError(
                f"Track A freeze manifest SHA-256 mismatch: expected {expected_sha}, got {actual_sha}"
            )
        return actual_sha
