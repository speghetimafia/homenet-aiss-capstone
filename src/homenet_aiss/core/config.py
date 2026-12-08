"""Immutable dataclass configuration objects for HomeNet-AiSS.

All scientific parameters are initialized from the governed contracts via GovernedContractLoader.
"""

from __future__ import annotations

import dataclasses
import hashlib
import json
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from homenet_aiss.core.contract_loader import GovernedContractLoader


class ExecutionMode(str, Enum):
    """Execution mode governing partition accessibility."""
    DEVELOPMENT_VALIDATION = "development_validation"
    FINAL_EVALUATION = "final_evaluation"


class PartitionRole(str, Enum):
    """Dataset partition roles."""
    BENIGN_TRAIN = "BENIGN_TRAIN"
    BENIGN_VALIDATION = "BENIGN_VALIDATION"
    BENIGN_FINAL_TEST = "BENIGN_FINAL_TEST"
    ATTACK_FINAL_TEST = "ATTACK_FINAL_TEST"


@dataclasses.dataclass(frozen=True)
class DatasetConfig:
    dataset_id: str = "DS-NBAIOT-UCI-2018"
    dataset_role: str = "ACTIVE_FROZEN"
    manifest_id: str = "MANIFEST-DS-NBAIOT-UCI-2018-20260815-A1B"
    schema_header_sha256: str = "5ca9a48b31986f98463a7b163c3a262f32cdaaf75059b20fb19b4aa55c547983"
    num_features: int = 115
    num_devices: int = 9


@dataclasses.dataclass(frozen=True)
class SplitConfig:
    train_ratio: float = 0.60
    validation_ratio: float = 0.20
    final_test_ratio: float = 0.20
    random_mixing_prohibited: bool = True
    split_type: str = "per_device_contiguous"


@dataclasses.dataclass(frozen=True)
class PreprocessingConfig:
    imputation_strategy: str = "median"
    median_fit_partition: str = "BENIGN_TRAIN"
    scaler_type: str = "StandardScaler"
    scaler_fit_partition: str = "BENIGN_TRAIN"
    retain_all_115_columns: bool = True
    zero_variance_scale: float = 1.0


@dataclasses.dataclass(frozen=True)
class IFModelConfig:
    n_estimators: int = 100
    max_samples: Any = "auto"
    max_features: float = 1.0
    bootstrap: bool = False
    contamination: Any = "auto"
    n_jobs: int = -1
    score_orientation: str = "negative_score_samples"


@dataclasses.dataclass(frozen=True)
class AEModelConfig:
    architecture_id: str = "AE-115-64-32-64-115"
    encoder_dims: tuple[int, ...] = (115, 64, 32)
    decoder_dims: tuple[int, ...] = (32, 64, 115)
    activation: str = "LeakyReLU"
    leaky_relu_alpha: float = 0.1
    initialization: str = "kaiming_uniform"
    learning_rate: float = 1e-3
    weight_decay: float = 1e-5
    batch_size: int = 256
    max_epochs: int = 100
    early_stopping_patience: int = 10
    loss_function: str = "MSELoss"


@dataclasses.dataclass(frozen=True)
class ThresholdConfig:
    primary_target_fpr_q: float = 0.01
    ablation_target_fpr_q: float = 0.05
    interpolation_method: str = "linear"
    threshold_source_partition: str = "BENIGN_VALIDATION"


@dataclasses.dataclass(frozen=True)
class ExperimentConfig:
    """Master immutable experiment configuration model."""
    experiment_id_prefix: str = "HN-AISS-P1A"
    execution_mode: ExecutionMode = ExecutionMode.DEVELOPMENT_VALIDATION
    seeds: tuple[int, ...] = (42, 1337, 2026, 7, 99)
    dataset: DatasetConfig = dataclasses.field(default_factory=DatasetConfig)
    split: SplitConfig = dataclasses.field(default_factory=SplitConfig)
    preprocessing: PreprocessingConfig = dataclasses.field(default_factory=PreprocessingConfig)
    isolation_forest: IFModelConfig = dataclasses.field(default_factory=IFModelConfig)
    autoencoder: AEModelConfig = dataclasses.field(default_factory=AEModelConfig)
    threshold: ThresholdConfig = dataclasses.field(default_factory=ThresholdConfig)

    def to_dict(self) -> dict[str, Any]:
        """Serializes dataclass configuration to a clean dictionary."""
        def _serialize(obj: Any) -> Any:
            if dataclasses.is_dataclass(obj):
                return {k: _serialize(v) for k, v in dataclasses.asdict(obj).items()}
            elif isinstance(obj, Enum):
                return obj.value
            elif isinstance(obj, tuple):
                return list(obj)
            return obj
        return _serialize(self)

    def compute_config_hash(self) -> str:
        """Computes deterministic SHA-256 digest of the serialized configuration."""
        dumped = json.dumps(self.to_dict(), sort_keys=True, indent=2)
        return hashlib.sha256(dumped.encode("utf-8")).hexdigest()

    def config_hash(self) -> str:
        """Returns compute_config_hash() for backward compatibility."""
        return self.compute_config_hash()

    @classmethod
    def from_governed_contracts(cls, repo_root: Path | str | None = None) -> ExperimentConfig:
        """Factory method building ExperimentConfig strictly from repository-governed contracts."""
        loader = GovernedContractLoader(repo_root)
        seeds = tuple(loader.get_frozen_seeds())
        schema_digest = loader.get_frozen_schema_digest()
        split_ratios = loader.get_frozen_split_ratios()
        if_params = loader.get_primary_if_config()
        ae_hyperparams = loader.get_ae_training_hyperparameters()
        thr_params = loader.get_threshold_config()

        dataset_cfg = DatasetConfig(
            schema_header_sha256=schema_digest,
        )
        split_cfg = SplitConfig(
            train_ratio=split_ratios["train"],
            validation_ratio=split_ratios["validation"],
            final_test_ratio=split_ratios["final_test"],
        )
        if_cfg = IFModelConfig(
            n_estimators=if_params.get("n_estimators", 100),
            max_samples=if_params.get("max_samples", "auto"),
            max_features=float(if_params.get("max_features", 1.0)),
            bootstrap=bool(if_params.get("bootstrap", False)),
            contamination=if_params.get("contamination", "auto"),
            n_jobs=if_params.get("n_jobs", -1),
        )
        ae_cfg = AEModelConfig(
            learning_rate=float(ae_hyperparams.get("learning_rate", 1e-3)),
            weight_decay=float(ae_hyperparams.get("weight_decay", 1e-5)),
            batch_size=int(ae_hyperparams.get("batch_size", 256)),
            max_epochs=int(ae_hyperparams.get("max_epochs", 100)),
            early_stopping_patience=int(ae_hyperparams.get("early_stopping_patience", 10)),
            activation=ae_hyperparams.get("activation", "LeakyReLU"),
            initialization=ae_hyperparams.get("initialization", "kaiming_uniform"),
            loss_function=ae_hyperparams.get("loss_function", "MSELoss"),
        )
        thr_cfg = ThresholdConfig(
            primary_target_fpr_q=float(thr_params.get("primary_target_fpr_q", 0.01)),
            ablation_target_fpr_q=float(thr_params.get("ablation_target_fpr_q", 0.05)),
            interpolation_method=thr_params.get("percentile_interpolation_method", "linear"),
            threshold_source_partition=thr_params.get("source_partition", "BENIGN_VALIDATION"),
        )

        return cls(
            seeds=seeds,
            dataset=dataset_cfg,
            split=split_cfg,
            isolation_forest=if_cfg,
            autoencoder=ae_cfg,
            threshold=thr_cfg,
        )
