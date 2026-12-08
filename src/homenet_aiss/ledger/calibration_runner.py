"""Phase 1B: Full Track A Train/Validation Calibration Runner across all 9 devices."""

from __future__ import annotations

import csv
import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd
import torch

from homenet_aiss.core.config import ExecutionMode, ExperimentConfig, PartitionRole
from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.core.errors import FinalTestAccessBlockedError
from homenet_aiss.data.dataset_resolver import DatasetResolver
from homenet_aiss.data.preprocessing import TrackAPreprocessor
from homenet_aiss.data.split_manager import SplitManager
from homenet_aiss.evaluation.consensus import DetectorConsensusEvaluator
from homenet_aiss.evaluation.thresholding import ThresholdSelector
from homenet_aiss.ledger.evidence_recorder import EvidenceRecorder
from homenet_aiss.models.autoencoder import TrackAAutoencoder
from homenet_aiss.models.isolation_forest import TrackAIsolationForest


class TrackACalibrationRunner:
    """Orchestrates Phase 1B training and validation calibration across all 9 N-BaIoT devices."""

    def __init__(
        self,
        config: ExperimentConfig | None = None,
        data_dir: Path | str | None = None,
        output_root: Path | str | None = None,
        repo_root: Path | str | None = None,
        device: str | None = None,
    ) -> None:
        self.config = config or ExperimentConfig.from_governed_contracts(repo_root)
        self.resolver = DatasetResolver(data_dir=data_dir, repo_root=repo_root)
        self.split_manager = SplitManager(resolver=self.resolver, execution_mode=self.config.execution_mode)
        self.recorder = EvidenceRecorder(output_root=output_root, repo_root=repo_root)
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")

    def calibrate_device(
        self,
        device_name: str,
        raw_dir: Path,
        derived_dir: Path,
    ) -> dict[str, Any]:
        """Calibrates Preprocessor, Primary IF, and 5-seed AE candidate architectures on one device."""
        dev_raw = raw_dir / device_name
        dev_derived = derived_dir / device_name
        dev_raw.mkdir(parents=True, exist_ok=True)
        dev_derived.mkdir(parents=True, exist_ok=True)

        # 1. Load BENIGN_TRAIN and BENIGN_VALIDATION strictly
        train_df = self.split_manager.get_train_data(device_name)
        val_df = self.split_manager.get_validation_data(device_name)

        # 2. Fit Preprocessor strictly on BENIGN_TRAIN only
        preprocessor = TrackAPreprocessor()
        X_train_scaled = preprocessor.fit_transform(train_df)
        X_val_scaled = preprocessor.transform(val_df)

        preproc_path = dev_raw / "preprocessor.joblib"
        preproc_sha256 = preprocessor.save(preproc_path)

        # 3. Fit Primary Isolation Forest on BENIGN_TRAIN
        if_seed = self.config.seeds[0]
        if_model = TrackAIsolationForest.create_primary(seed=if_seed)
        if_model.fit(X_train_scaled)

        val_scores_if = if_model.decision_function(X_val_scaled)
        tau_if_01 = ThresholdSelector.select_threshold(val_scores_if, q=self.config.threshold.primary_target_fpr_q)
        tau_if_05 = ThresholdSelector.select_threshold(val_scores_if, q=self.config.threshold.ablation_target_fpr_q)

        val_pred_if = ThresholdSelector.apply_threshold(val_scores_if, tau_if_01)
        val_fpr_if = float(np.mean(val_pred_if))

        # Save IF model and threshold artifacts
        if_path = dev_raw / "isolation_forest_primary.joblib"
        import joblib
        joblib.dump(if_model, if_path)

        # 4. Train AE Candidate Architectures across 5 seeds
        ae_architectures = list(TrackAAutoencoder.CANDIDATE_ARCHITECTURES.keys())
        ae_results: dict[str, dict[int, dict[str, Any]]] = {}
        arch_mean_mse: dict[str, float] = {}
        arch_std_mse: dict[str, float] = {}

        selection_rows: list[dict[str, Any]] = []

        for arch_id in ae_architectures:
            ae_results[arch_id] = {}
            val_mses: list[float] = []

            for seed in self.config.seeds:
                ae_model = TrackAAutoencoder(
                    architecture_id=arch_id,
                    learning_rate=self.config.autoencoder.learning_rate,
                    weight_decay=self.config.autoencoder.weight_decay,
                    batch_size=self.config.autoencoder.batch_size,
                    max_epochs=self.config.autoencoder.max_epochs,
                    early_stopping_patience=self.config.autoencoder.early_stopping_patience,
                    seed=seed,
                    device=self.device,
                )
                ae_model.fit(X_train_scaled, X_val_scaled)

                val_scores = ae_model.decision_function(X_val_scaled)
                val_mse = float(np.mean(val_scores))
                val_mses.append(val_mse)

                # Save checkpoint
                ckpt_path = dev_raw / f"ae_{arch_id}_seed_{seed}.pt"
                if ae_model.module is not None:
                    torch.save(ae_model.module.state_dict(), ckpt_path)

                ae_results[arch_id][seed] = {
                    "val_mse": val_mse,
                    "early_stop_epoch": ae_model.best_epoch,
                    "best_val_loss": ae_model.best_val_loss,
                    "checkpoint_path": str(ckpt_path),
                }

            mean_mse = float(np.mean(val_mses))
            std_mse = float(np.std(val_mses))
            arch_mean_mse[arch_id] = mean_mse
            arch_std_mse[arch_id] = std_mse

        # 5. Select AE Architecture: minimum 5-seed mean validation MSE
        # Tie-break rule: lower parameter count (smaller architecture), then lower index in architecture list
        min_mse = min(arch_mean_mse.values())
        candidate_ties = [arch for arch, mse in arch_mean_mse.items() if np.isclose(mse, min_mse, atol=1e-7)]
        tie_break_applied = len(candidate_ties) > 1

        # Parameter counts for candidate architectures:
        # 64-32-64: (115*64 + 64) + (64*32 + 32) + (32*64 + 64) + (64*115 + 115) = 7424 + 2080 + 2112 + 7475 = 19091
        # 48-16-48: (115*48 + 48) + (48*16 + 16) + (16*48 + 48) + (48*115 + 115) = 5568 + 784 + 816 + 5635 = 12803
        # 32-8-32: (115*32 + 32) + (32*8 + 8) + (8*32 + 32) + (32*115 + 115) = 3712 + 264 + 288 + 3795 = 8059
        param_counts = {
            "AE-115-32-8-32-115": 8059,
            "AE-115-48-16-48-115": 12803,
            "AE-115-64-32-64-115": 19091,
        }
        if tie_break_applied:
            selected_arch = min(candidate_ties, key=lambda a: param_counts.get(a, 999999))
        else:
            selected_arch = min(arch_mean_mse, key=arch_mean_mse.get)

        # Build selection table rows
        for arch_id in ae_architectures:
            is_selected = (arch_id == selected_arch)
            for seed in self.config.seeds:
                seed_info = ae_results[arch_id][seed]
                selection_rows.append({
                    "device": device_name,
                    "architecture": arch_id,
                    "seed": seed,
                    "validation_MSE": seed_info["val_mse"],
                    "early_stop_epoch": seed_info["early_stop_epoch"],
                    "candidate_mean_validation_MSE": arch_mean_mse[arch_id],
                    "candidate_std_validation_MSE": arch_std_mse[arch_id],
                    "selected_architecture": is_selected,
                    "tie_break_applied": tie_break_applied,
                })

        # 6. Selected-Architecture Retained Seed Models & Validation Thresholds
        retained_ae_models: dict[int, dict[str, Any]] = {}
        for seed in self.config.seeds:
            # Reconstruct fitted selected model
            sel_model = TrackAAutoencoder(
                architecture_id=selected_arch,
                seed=seed,
                device=self.device,
            )
            ckpt_path = dev_raw / f"ae_{selected_arch}_seed_{seed}.pt"
            sel_model.module = sel_model.CANDIDATE_ARCHITECTURES[selected_arch]
            # Load weights
            from homenet_aiss.models.autoencoder import PyTorchAutoencoderModule
            sel_module = PyTorchAutoencoderModule(TrackAAutoencoder.CANDIDATE_ARCHITECTURES[selected_arch]).to(self.device)
            sel_module.load_state_dict(torch.load(ckpt_path, map_location=self.device, weights_only=True))
            sel_model.module = sel_module
            sel_model.is_fitted = True

            val_scores_ae = sel_model.decision_function(X_val_scaled)
            tau_ae_01 = ThresholdSelector.select_threshold(val_scores_ae, q=self.config.threshold.primary_target_fpr_q)
            tau_ae_05 = ThresholdSelector.select_threshold(val_scores_ae, q=self.config.threshold.ablation_target_fpr_q)

            val_pred_ae = ThresholdSelector.apply_threshold(val_scores_ae, tau_ae_01)
            val_fpr_ae = float(np.mean(val_pred_ae))

            consensus_c = DetectorConsensusEvaluator.compute_consensus(val_pred_if, val_pred_ae)
            ensemble_or = DetectorConsensusEvaluator.compute_or_ensemble(val_pred_if, val_pred_ae)
            ensemble_and = DetectorConsensusEvaluator.compute_and_ensemble(val_pred_if, val_pred_ae)

            retained_ae_models[seed] = {
                "threshold_q01": tau_ae_01,
                "threshold_q05": tau_ae_05,
                "val_empirical_fpr_q01": val_fpr_ae,
                "consensus_agreement_rate": float(np.mean(consensus_c)),
                "ensemble_or_rate": float(np.mean(ensemble_or)),
                "ensemble_and_rate": float(np.mean(ensemble_and)),
            }

        device_summary = {
            "device_name": device_name,
            "train_rows_fitted": len(train_df),
            "val_rows_calibrated": len(val_df),
            "preprocessor_sha256": preproc_sha256,
            "if_primary": {
                "threshold_q01": tau_if_01,
                "threshold_q05": tau_if_05,
                "val_empirical_fpr_q01": val_fpr_if,
            },
            "ae_selection": {
                "candidate_mean_mse": arch_mean_mse,
                "candidate_std_mse": arch_std_mse,
                "selected_architecture": selected_arch,
                "tie_break_applied": tie_break_applied,
                "retained_seed_models": retained_ae_models,
            },
        }

        # Save per-device summary
        with open(dev_derived / "device_calibration_summary.json", "w", encoding="utf-8") as f:
            json.dump(device_summary, f, indent=2)

        return {
            "summary": device_summary,
            "selection_rows": selection_rows,
        }

    def run_full_calibration(
        self,
        date_str: str | None = None,
        sequence_num: int = 1,
        attempt_num: int = 1,
    ) -> dict[str, Any]:
        """Runs full Phase 1B calibration on real data across all 9 frozen N-BaIoT devices."""
        if self.config.execution_mode != ExecutionMode.DEVELOPMENT_VALIDATION:
            raise FinalTestAccessBlockedError("Phase 1B calibration must run in DEVELOPMENT_VALIDATION mode.")

        # Ensure unique Phase 1B experiment ID
        if date_str is None:
            import datetime
            date_str = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d")
        exp_id = f"HN-AISS-P1B-{date_str}-{sequence_num:03d}"

        attempt_info = self.recorder.create_attempt(
            experiment_id=exp_id,
            attempt_num=attempt_num,
            config=self.config,
        )

        attempt_dir = attempt_info["attempt_dir"]
        raw_dir = attempt_info["raw_dir"]
        derived_dir = attempt_info["derived_dir"]

        start_time = time.time()
        all_selection_rows: list[dict[str, Any]] = []
        device_summaries: dict[str, Any] = {}
        completed_devices: list[str] = []
        failed_devices: list[str] = []

        try:
            for dev in self.resolver.DEVICES:
                dev_start = time.time()
                try:
                    res = self.calibrate_device(dev, raw_dir, derived_dir)
                    device_summaries[dev] = res["summary"]
                    all_selection_rows.extend(res["selection_rows"])
                    completed_devices.append(dev)
                except Exception as exc:
                    failed_devices.append(dev)
                    raise

            # Save full selection table JSON & CSV in derived/
            sel_json_path = derived_dir / "ae_architecture_selection_table.json"
            with open(sel_json_path, "w", encoding="utf-8") as f:
                json.dump(all_selection_rows, f, indent=2)

            sel_csv_path = derived_dir / "ae_architecture_selection_table.csv"
            if all_selection_rows:
                fieldnames = list(all_selection_rows[0].keys())
                with open(sel_csv_path, "w", newline="", encoding="utf-8") as f:
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(all_selection_rows)

            # Master calibration summary
            total_duration = time.time() - start_time
            master_summary = {
                "experiment_id": exp_id,
                "execution_mode": self.config.execution_mode.value,
                "total_duration_seconds": total_duration,
                "completed_devices_count": len(completed_devices),
                "completed_devices": completed_devices,
                "failed_devices": failed_devices,
                "device_summaries": device_summaries,
            }

            master_path = derived_dir / "phase1b_calibration_summary.json"
            with open(master_path, "w", encoding="utf-8") as f:
                json.dump(master_summary, f, indent=2)

            self.recorder.record_attempt_completion(
                attempt_dir=attempt_dir,
                status="COMPLETED",
                derived_metrics=master_summary,
            )

            return {
                "status": "COMPLETED",
                "experiment_id": exp_id,
                "attempt_dir": str(attempt_dir),
                "master_summary": master_summary,
                "selection_table_csv": str(sel_csv_path),
            }

        except Exception as exc:
            self.recorder.record_attempt_completion(
                attempt_dir=attempt_dir,
                status="FAILED",
                error_info=str(exc),
            )
            raise
