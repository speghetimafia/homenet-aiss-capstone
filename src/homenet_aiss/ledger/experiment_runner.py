"""Track A development and validation experiment runner."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Optional
import numpy as np
import pandas as pd

from homenet_aiss.core.config import ExecutionMode, ExperimentConfig, PartitionRole
from homenet_aiss.core.errors import FinalTestAccessBlockedError
from homenet_aiss.data.dataset_resolver import DatasetResolver
from homenet_aiss.data.preprocessing import TrackAPreprocessor
from homenet_aiss.data.split_manager import SplitManager
from homenet_aiss.evaluation.consensus import DetectorConsensusEvaluator
from homenet_aiss.evaluation.thresholding import ThresholdSelector
from homenet_aiss.ledger.evidence_recorder import EvidenceRecorder
from homenet_aiss.models.autoencoder import TrackAAutoencoder
from homenet_aiss.models.isolation_forest import TrackAIsolationForest


class TrackAExperimentRunner:
    """Orchestrates Phase 1A development and validation runs strictly on training and validation partitions."""

    def __init__(
        self,
        config: ExperimentConfig | None = None,
        data_dir: Path | str | None = None,
        output_root: Path | str | None = None,
        repo_root: Path | str | None = None,
    ) -> None:
        self.config = config or ExperimentConfig.from_governed_contracts(repo_root)
        self.resolver = DatasetResolver(data_dir=data_dir, repo_root=repo_root)
        self.split_manager = SplitManager(resolver=self.resolver, execution_mode=self.config.execution_mode)
        self.recorder = EvidenceRecorder(output_root=output_root, repo_root=repo_root)

    def run_development_validation_smoke(
        self,
        device_name: str = "Danmini_Doorbell",
        sequence_num: int = 1,
        attempt_num: int = 1,
        sample_rows_limit: int | None = 1000,
    ) -> dict[str, Any]:
        """Runs a development validation smoke run on BENIGN_TRAIN and BENIGN_VALIDATION only."""
        if self.config.execution_mode != ExecutionMode.DEVELOPMENT_VALIDATION:
            raise FinalTestAccessBlockedError("Smoke runs must use DEVELOPMENT_VALIDATION mode.")

        exp_id = self.recorder.generate_experiment_id(sequence_num=sequence_num)
        attempt_info = self.recorder.create_attempt(
            experiment_id=exp_id,
            attempt_num=attempt_num,
            config=self.config,
        )

        attempt_dir = attempt_info["attempt_dir"]
        raw_dir = attempt_info["raw_dir"]
        derived_dir = attempt_info["derived_dir"]

        try:
            # 1. Load BENIGN_TRAIN and BENIGN_VALIDATION
            train_df = self.split_manager.get_train_data(device_name)
            val_df = self.split_manager.get_validation_data(device_name)

            if sample_rows_limit is not None:
                train_df = train_df.iloc[:sample_rows_limit].copy()
                val_df = val_df.iloc[:sample_rows_limit].copy()

            # 2. Preprocess
            preprocessor = TrackAPreprocessor()
            X_train_scaled = preprocessor.fit_transform(train_df)
            X_val_scaled = preprocessor.transform(val_df)

            # Save preprocessor artifact in raw/
            preproc_path = raw_dir / "preprocessor.joblib"
            preprocessor.save(preproc_path)

            # 3. Fit Primary Isolation Forest (seed 42)
            if_model = TrackAIsolationForest.create_primary(seed=self.config.seeds[0])
            if_model.fit(X_train_scaled)
            val_scores_if = if_model.decision_function(X_val_scaled)

            # 4. Fit Autoencoder (seed 42, fast epochs for smoke verification)
            ae_model = TrackAAutoencoder(
                architecture_id=self.config.autoencoder.architecture_id,
                batch_size=min(self.config.autoencoder.batch_size, len(X_train_scaled)),
                max_epochs=5,
                early_stopping_patience=3,
                seed=self.config.seeds[0],
            )
            ae_model.fit(X_train_scaled, X_val_scaled)
            val_scores_ae = ae_model.decision_function(X_val_scaled)

            # 5. Threshold Selection from BENIGN_VALIDATION (q=0.01)
            tau_if = ThresholdSelector.select_threshold(val_scores_if, q=self.config.threshold.primary_target_fpr_q)
            tau_ae = ThresholdSelector.select_threshold(val_scores_ae, q=self.config.threshold.primary_target_fpr_q)

            # 6. Binary Decisions on Validation
            val_pred_if = ThresholdSelector.apply_threshold(val_scores_if, tau_if)
            val_pred_ae = ThresholdSelector.apply_threshold(val_scores_ae, tau_ae)

            # 7. Consensus & Ensembles
            consensus_c = DetectorConsensusEvaluator.compute_consensus(val_pred_if, val_pred_ae)
            ensemble_or = DetectorConsensusEvaluator.compute_or_ensemble(val_pred_if, val_pred_ae)
            ensemble_and = DetectorConsensusEvaluator.compute_and_ensemble(val_pred_if, val_pred_ae)

            derived_results = {
                "device_name": device_name,
                "train_rows_evaluated": len(train_df),
                "val_rows_evaluated": len(val_df),
                "threshold_if": tau_if,
                "threshold_ae": tau_ae,
                "val_empirical_fpr_if": float(np.mean(val_pred_if)),
                "val_empirical_fpr_ae": float(np.mean(val_pred_ae)),
                "consensus_agreement_rate": float(np.mean(consensus_c)),
                "ensemble_or_rate": float(np.mean(ensemble_or)),
                "ensemble_and_rate": float(np.mean(ensemble_and)),
            }

            # Save derived metrics in derived/
            metrics_path = derived_dir / "smoke_metrics.json"
            with open(metrics_path, "w", encoding="utf-8") as f:
                json.dump(derived_results, f, indent=2)

            self.recorder.record_attempt_completion(
                attempt_dir=attempt_dir,
                status="COMPLETED",
                derived_metrics=derived_results,
            )

            return {
                "status": "COMPLETED",
                "experiment_id": exp_id,
                "attempt_dir": str(attempt_dir),
                "derived_results": derived_results,
            }

        except Exception as exc:
            self.recorder.record_attempt_completion(
                attempt_dir=attempt_dir,
                status="FAILED",
                error_info=str(exc),
            )
            raise
