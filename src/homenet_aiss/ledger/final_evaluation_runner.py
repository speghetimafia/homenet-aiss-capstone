"""Phase 1C: Formal Track A Final Evaluation Runner (Consumes Frozen Artifacts Only)."""

from __future__ import annotations

import csv
import datetime
import hashlib
import json
import math
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd
import torch
from sklearn.metrics import average_precision_score, roc_auc_score

from homenet_aiss.core.config import ExecutionMode, ExperimentConfig, PartitionRole
from homenet_aiss.core.errors import (
    ArtifactIntegrityError,
    FinalTestAccessBlockedError,
    ManifestIntegrityError,
    ProvenanceIntegrityError,
    SplitIntegrityError,
)
from homenet_aiss.data.dataset_resolver import DatasetResolver
from homenet_aiss.data.preprocessing import TrackAPreprocessor
from homenet_aiss.data.schema_verifier import SchemaVerifier
from homenet_aiss.data.split_manager import SplitManager
from homenet_aiss.evaluation.consensus import DetectorConsensusEvaluator
from homenet_aiss.evaluation.metrics import DetectionMetrics
from homenet_aiss.evaluation.thresholding import ThresholdSelector
from homenet_aiss.ledger.evidence_recorder import EvidenceRecorder
from homenet_aiss.models.autoencoder import PyTorchAutoencoderModule, TrackAAutoencoder
from homenet_aiss.models.isolation_forest import TrackAIsolationForest


class TrackAFinalEvaluationRunner:
    """Orchestrates formal Track A RQ1 evaluation strictly using pre-calibrated frozen artifacts.

    Invariants:
    1. Zero fitting or training calls.
    2. Zero threshold selection or quantile calibration calls.
    3. Zero architecture selection calls.
    4. Mandatory cryptographic verification of all frozen artifact digests prior to evaluation.
    5. Source dataset ZIP digest verification against dataset-registry.json prior to evaluation.
    6. Clean Git working tree required for formal evaluation execution.
    7. Raw per-sample score and prediction evidence serialized to disk in raw/ without data loss.
    8. Exact ROC-AUC and PR-AUC computed over 100% of all evaluated final-test samples (no subsampling).
    9. Boolean ensembles record AUC as 'NA (binary ensemble)'.
    """

    def __init__(
        self,
        freeze_manifest_path: Path | str | None = None,
        config: ExperimentConfig | None = None,
        data_dir: Path | str | None = None,
        output_root: Path | str | None = None,
        repo_root: Path | str | None = None,
        device: str | None = None,
    ) -> None:
        self.repo_root = Path(repo_root or Path(__file__).resolve().parents[3]).resolve()
        if freeze_manifest_path is None:
            self.freeze_manifest_path = self.repo_root / "research" / "contracts" / "track-a-freeze-manifest.json"
        else:
            self.freeze_manifest_path = Path(freeze_manifest_path).resolve()

        self.config = config or ExperimentConfig(execution_mode=ExecutionMode.DEVELOPMENT_VALIDATION)
        self.resolver = DatasetResolver(data_dir=data_dir, repo_root=self.repo_root)
        self.split_manager = SplitManager(resolver=self.resolver, execution_mode=self.config.execution_mode)
        self.recorder = EvidenceRecorder(output_root=output_root, repo_root=self.repo_root)
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")

        self.freeze_manifest = self._load_and_verify_freeze_manifest()

    def _load_and_verify_freeze_manifest(self) -> dict[str, Any]:
        if not self.freeze_manifest_path.is_file():
            raise ArtifactIntegrityError(f"Freeze manifest not found: {self.freeze_manifest_path}")
        with open(self.freeze_manifest_path, "r", encoding="utf-8") as f:
            return json.load(f)

    @staticmethod
    def _compute_sha256(file_path: Path) -> str:
        h = hashlib.sha256()
        with open(file_path, "rb") as f:
            while chunk := f.read(65536):
                h.update(chunk)
        return h.hexdigest()

    def verify_frozen_artifacts(self, base_artifacts_dir: Path | str) -> dict[str, bool]:
        """Validates that all frozen preprocessors, IF models, and AE checkpoints match manifest digests."""
        base_dir = Path(base_artifacts_dir).resolve()
        devices = self.freeze_manifest.get("devices", {})
        verified_count = 0
        total_count = 0

        for dev_name, dev_info in devices.items():
            # 1. Preprocessor
            preproc_rel = dev_info["preprocessor"]["relative_path"]
            preproc_exp_sha = dev_info["preprocessor"]["sha256"]
            preproc_p = base_dir / preproc_rel
            total_count += 1
            if not preproc_p.is_file() or self._compute_sha256(preproc_p) != preproc_exp_sha:
                raise ArtifactIntegrityError(f"Preprocessor checksum mismatch for {dev_name} at {preproc_p}")
            verified_count += 1

            # 2. Isolation Forest
            if_rel = dev_info["isolation_forest_primary"]["relative_path"]
            if_exp_sha = dev_info["isolation_forest_primary"]["sha256"]
            if_p = base_dir / if_rel
            total_count += 1
            if not if_p.is_file() or self._compute_sha256(if_p) != if_exp_sha:
                raise ArtifactIntegrityError(f"Primary IF checksum mismatch for {dev_name} at {if_p}")
            verified_count += 1

            # 3. AE Checkpoints across seeds
            for seed_str, s_info in dev_info["autoencoder"]["retained_seed_models"].items():
                ckpt_rel = s_info["checkpoint_relative_path"]
                ckpt_exp_sha = s_info["checkpoint_sha256"]
                ckpt_p = base_dir / ckpt_rel
                total_count += 1
                if not ckpt_p.is_file() or self._compute_sha256(ckpt_p) != ckpt_exp_sha:
                    raise ArtifactIntegrityError(f"AE checkpoint mismatch for {dev_name} seed {seed_str} at {ckpt_p}")
                verified_count += 1

        return {
            "verified": True,
            "total_artifacts_verified": verified_count,
            "expected_count": total_count,
        }

    def load_frozen_preprocessor(self, device_name: str, base_artifacts_dir: Path | str) -> TrackAPreprocessor:
        """Loads a frozen preprocessor without performing any fitting."""
        dev_info = self.freeze_manifest["devices"][device_name]
        preproc_path = Path(base_artifacts_dir) / dev_info["preprocessor"]["relative_path"]
        exp_sha = dev_info["preprocessor"]["sha256"]
        if self._compute_sha256(preproc_path) != exp_sha:
            raise ArtifactIntegrityError(f"Frozen preprocessor checksum mismatch for {device_name}")
        return TrackAPreprocessor.load(preproc_path)

    def load_frozen_isolation_forest(self, device_name: str, base_artifacts_dir: Path | str) -> TrackAIsolationForest:
        """Loads a frozen Isolation Forest model without performing any fitting."""
        import joblib
        dev_info = self.freeze_manifest["devices"][device_name]
        if_path = Path(base_artifacts_dir) / dev_info["isolation_forest_primary"]["relative_path"]
        exp_sha = dev_info["isolation_forest_primary"]["sha256"]
        if self._compute_sha256(if_path) != exp_sha:
            raise ArtifactIntegrityError(f"Frozen IF model checksum mismatch for {device_name}")
        return joblib.load(if_path)

    def load_frozen_autoencoder(
        self,
        device_name: str,
        seed: int,
        base_artifacts_dir: Path | str,
    ) -> TrackAAutoencoder:
        """Loads a frozen Autoencoder checkpoint for the selected architecture and seed without training."""
        dev_info = self.freeze_manifest["devices"][device_name]
        sel_arch = dev_info["autoencoder"]["selected_architecture"]
        seed_info = dev_info["autoencoder"]["retained_seed_models"][str(seed)]

        ckpt_path = Path(base_artifacts_dir) / seed_info["checkpoint_relative_path"]
        exp_sha = seed_info["checkpoint_sha256"]
        if self._compute_sha256(ckpt_path) != exp_sha:
            raise ArtifactIntegrityError(f"Frozen AE checkpoint checksum mismatch for {device_name} seed {seed}")

        ae_model = TrackAAutoencoder(
            architecture_id=sel_arch,
            seed=seed,
            device=self.device,
        )
        layers = ae_model.CANDIDATE_ARCHITECTURES[sel_arch]
        module = PyTorchAutoencoderModule(layers).to(self.device)
        module.load_state_dict(torch.load(ckpt_path, map_location=self.device, weights_only=True))
        module.eval()
        ae_model.module = module
        ae_model.is_fitted = True
        return ae_model

    @staticmethod
    def compute_five_seed_rq1_macro_f1(
        per_seed_device_f1s: dict[int, dict[str, float]],
    ) -> dict[str, Any]:
        """Computes per-seed 9-device Macro-F1 and summarizes across 5 seeds using mean and sample standard deviation.

        Best-seed selection or reporting is structurally prohibited.
        """
        seeds = sorted(per_seed_device_f1s.keys())
        if len(seeds) != 5:
            raise ValueError(f"Expected exactly 5 reporting seeds, got {len(seeds)}")

        per_seed_macro_f1 = {}
        for s in seeds:
            dev_f1s = list(per_seed_device_f1s[s].values())
            if len(dev_f1s) != 9:
                raise ValueError(f"Expected 9 devices for seed {s}, got {len(dev_f1s)}")
            per_seed_macro_f1[s] = float(np.mean(dev_f1s))

        macro_values = list(per_seed_macro_f1.values())
        mean_macro_f1 = float(np.mean(macro_values))
        std_macro_f1 = float(np.std(macro_values, ddof=1))  # Sample standard deviation (N-1)

        return {
            "per_seed_macro_f1": per_seed_macro_f1,
            "mean_macro_f1": mean_macro_f1,
            "std_macro_f1": std_macro_f1,
            "best_seed_reporting_prohibited": True,
        }

    def evaluate_device_final_test(
        self,
        device_name: str,
        base_artifacts_dir: Path | str,
        raw_output_dir: Path | None = None,
        chunk_size: int = 50000,
    ) -> dict[str, Any]:
        """Evaluates frozen models on BENIGN_FINAL_TEST and ATTACK_FINAL_TEST for one device with exact full-population metrics."""
        if self.config.execution_mode != ExecutionMode.FINAL_EVALUATION:
            raise FinalTestAccessBlockedError("Final test evaluation requires FINAL_EVALUATION mode.")

        dev_info = self.freeze_manifest["devices"][device_name]
        seeds = self.freeze_manifest["seeds"]

        dev_raw_dir = (raw_output_dir / device_name) if raw_output_dir is not None else None
        if dev_raw_dir is not None:
            dev_raw_dir.mkdir(parents=True, exist_ok=True)

        # Load frozen preprocessor
        preprocessor = self.load_frozen_preprocessor(device_name, base_artifacts_dir)

        # Load frozen primary IF
        if_model = self.load_frozen_isolation_forest(device_name, base_artifacts_dir)
        tau_if_01 = dev_info["isolation_forest_primary"]["threshold_q01"]
        tau_if_05 = dev_info["isolation_forest_primary"]["threshold_q05_ablation"]

        # Load frozen AE models (5 seeds)
        ae_models: dict[int, TrackAAutoencoder] = {}
        tau_ae_01: dict[int, float] = {}
        tau_ae_05: dict[int, float] = {}
        for s in seeds:
            ae_models[s] = self.load_frozen_autoencoder(device_name, s, base_artifacts_dir)
            tau_ae_01[s] = dev_info["autoencoder"]["retained_seed_models"][str(s)]["threshold_q01"]
            tau_ae_05[s] = dev_info["autoencoder"]["retained_seed_models"][str(s)]["threshold_q05_ablation"]

        variants = ["IF"] + [f"AE_{s}" for s in seeds] + [f"OR_{s}" for s in seeds] + [f"AND_{s}" for s in seeds]
        confusion_counts: dict[str, dict[str, dict[str, int]]] = {
            "q01": {v: {"TP": 0, "FP": 0, "TN": 0, "FN": 0} for v in variants},
            "q05": {v: {"TP": 0, "FP": 0, "TN": 0, "FN": 0} for v in variants},
        }

        # Full population arrays for exact full-dataset ROC-AUC and PR-AUC computation
        all_ground_truth_chunks: list[np.ndarray] = []
        all_scores_if_chunks: list[np.ndarray] = []
        all_scores_ae_chunks: dict[int, list[np.ndarray]] = {s: [] for s in seeds}

        # 1. Evaluate BENIGN_FINAL_TEST (ground truth = 0 / negative)
        benign_test_df = self.split_manager.load_benign_partition(device_name, PartitionRole.BENIGN_FINAL_TEST)
        benign_count = len(benign_test_df)
        X_benign_scaled = preprocessor.transform(benign_test_df)

        scores_if_benign = if_model.decision_function(X_benign_scaled)
        pred_if_01_benign = scores_if_benign > tau_if_01
        pred_if_05_benign = scores_if_benign > tau_if_05

        confusion_counts["q01"]["IF"]["FP"] += int(np.sum(pred_if_01_benign))
        confusion_counts["q01"]["IF"]["TN"] += int(np.sum(~pred_if_01_benign))
        confusion_counts["q05"]["IF"]["FP"] += int(np.sum(pred_if_05_benign))
        confusion_counts["q05"]["IF"]["TN"] += int(np.sum(~pred_if_05_benign))

        # Retain full benign scores
        all_ground_truth_chunks.append(np.zeros(benign_count, dtype=np.int8))
        all_scores_if_chunks.append(scores_if_benign.astype(np.float32))

        shard_dict: dict[str, Any] = {
            "device": device_name,
            "source_partition": "BENIGN_FINAL_TEST",
            "source_file": "benign_traffic.csv",
            "row_start_offset": int(dev_info.get("benign_final_test_start_idx", 0)),
            "row_end_offset": int(dev_info.get("benign_final_test_start_idx", 0)) + benign_count,
            "row_indices": np.arange(benign_count, dtype=np.int64),
            "ground_truth": np.zeros(benign_count, dtype=np.int8),
            "score_if": scores_if_benign.astype(np.float32),
            "pred_if_01": pred_if_01_benign.astype(bool),
            "pred_if_05": pred_if_05_benign.astype(bool),
        }

        for s in seeds:
            scores_ae_b = ae_models[s].decision_function(X_benign_scaled)
            pred_ae_01_b = scores_ae_b > tau_ae_01[s]
            pred_ae_05_b = scores_ae_b > tau_ae_05[s]

            pred_or_01_b = pred_if_01_benign | pred_ae_01_b
            pred_or_05_b = pred_if_05_benign | pred_ae_05_b
            pred_and_01_b = pred_if_01_benign & pred_ae_01_b
            pred_and_05_b = pred_if_05_benign & pred_ae_05_b

            confusion_counts["q01"][f"AE_{s}"]["FP"] += int(np.sum(pred_ae_01_b))
            confusion_counts["q01"][f"AE_{s}"]["TN"] += int(np.sum(~pred_ae_01_b))
            confusion_counts["q05"][f"AE_{s}"]["FP"] += int(np.sum(pred_ae_05_b))
            confusion_counts["q05"][f"AE_{s}"]["TN"] += int(np.sum(~pred_ae_05_b))

            confusion_counts["q01"][f"OR_{s}"]["FP"] += int(np.sum(pred_or_01_b))
            confusion_counts["q01"][f"OR_{s}"]["TN"] += int(np.sum(~pred_or_01_b))
            confusion_counts["q05"][f"OR_{s}"]["FP"] += int(np.sum(pred_or_05_b))
            confusion_counts["q05"][f"OR_{s}"]["TN"] += int(np.sum(~pred_or_05_b))

            confusion_counts["q01"][f"AND_{s}"]["FP"] += int(np.sum(pred_and_01_b))
            confusion_counts["q01"][f"AND_{s}"]["TN"] += int(np.sum(~pred_and_01_b))
            confusion_counts["q05"][f"AND_{s}"]["FP"] += int(np.sum(pred_and_05_b))
            confusion_counts["q05"][f"AND_{s}"]["TN"] += int(np.sum(~pred_and_05_b))

            all_scores_ae_chunks[s].append(scores_ae_b.astype(np.float32))
            shard_dict[f"score_ae_{s}"] = scores_ae_b.astype(np.float32)
            shard_dict[f"pred_ae_01_{s}"] = pred_ae_01_b.astype(bool)
            shard_dict[f"pred_ae_05_{s}"] = pred_ae_05_b.astype(bool)
            shard_dict[f"pred_or_01_{s}"] = pred_or_01_b.astype(bool)
            shard_dict[f"pred_or_05_{s}"] = pred_or_05_b.astype(bool)
            shard_dict[f"pred_and_01_{s}"] = pred_and_01_b.astype(bool)
            shard_dict[f"pred_and_05_{s}"] = pred_and_05_b.astype(bool)

        if dev_raw_dir is not None:
            np.savez_compressed(dev_raw_dir / "predictions_benign_final_test.npz", **shard_dict)

        # 2. Evaluate ATTACK_FINAL_TEST (ground truth = 1 / positive) in streaming chunks
        attack_files = self.resolver.list_attack_csv_paths(device_name)
        attack_total_count = 0
        shard_idx = 0

        for atk_path in attack_files:
            atk_name = atk_path.stem
            file_row_offset = 0
            for chunk_df in pd.read_csv(atk_path, chunksize=chunk_size):
                cleaned_chunk = SchemaVerifier.clean_and_validate_dataframe(chunk_df)
                chunk_len = len(cleaned_chunk)
                if chunk_len == 0:
                    continue

                attack_total_count += chunk_len
                X_atk_scaled = preprocessor.transform(cleaned_chunk)

                scores_if_atk = if_model.decision_function(X_atk_scaled)
                pred_if_01_atk = scores_if_atk > tau_if_01
                pred_if_05_atk = scores_if_atk > tau_if_05

                confusion_counts["q01"]["IF"]["TP"] += int(np.sum(pred_if_01_atk))
                confusion_counts["q01"]["IF"]["FN"] += int(np.sum(~pred_if_01_atk))
                confusion_counts["q05"]["IF"]["TP"] += int(np.sum(pred_if_05_atk))
                confusion_counts["q05"]["IF"]["FN"] += int(np.sum(~pred_if_05_atk))

                # Retain full attack scores without subsampling
                all_ground_truth_chunks.append(np.ones(chunk_len, dtype=np.int8))
                all_scores_if_chunks.append(scores_if_atk.astype(np.float32))

                atk_shard_dict: dict[str, Any] = {
                    "device": device_name,
                    "source_partition": "ATTACK_FINAL_TEST",
                    "source_file": atk_path.name,
                    "shard_index": shard_idx,
                    "row_start_offset": file_row_offset,
                    "row_end_offset": file_row_offset + chunk_len,
                    "row_indices": np.arange(file_row_offset, file_row_offset + chunk_len, dtype=np.int64),
                    "ground_truth": np.ones(chunk_len, dtype=np.int8),
                    "score_if": scores_if_atk.astype(np.float32),
                    "pred_if_01": pred_if_01_atk.astype(bool),
                    "pred_if_05": pred_if_05_atk.astype(bool),
                }

                for s in seeds:
                    scores_ae_a = ae_models[s].decision_function(X_atk_scaled)
                    pred_ae_01_a = scores_ae_a > tau_ae_01[s]
                    pred_ae_05_a = scores_ae_a > tau_ae_05[s]

                    pred_or_01_a = pred_if_01_atk | pred_ae_01_a
                    pred_or_05_a = pred_if_05_atk | pred_ae_05_a
                    pred_and_01_a = pred_if_01_atk & pred_ae_01_a
                    pred_and_05_a = pred_if_05_atk & pred_ae_05_a

                    confusion_counts["q01"][f"AE_{s}"]["TP"] += int(np.sum(pred_ae_01_a))
                    confusion_counts["q01"][f"AE_{s}"]["FN"] += int(np.sum(~pred_ae_01_a))
                    confusion_counts["q05"][f"AE_{s}"]["TP"] += int(np.sum(pred_ae_05_a))
                    confusion_counts["q05"][f"AE_{s}"]["FN"] += int(np.sum(~pred_ae_05_a))

                    confusion_counts["q01"][f"OR_{s}"]["TP"] += int(np.sum(pred_or_01_a))
                    confusion_counts["q01"][f"OR_{s}"]["FN"] += int(np.sum(~pred_or_01_a))
                    confusion_counts["q05"][f"OR_{s}"]["TP"] += int(np.sum(pred_or_05_a))
                    confusion_counts["q05"][f"OR_{s}"]["FN"] += int(np.sum(~pred_or_05_a))

                    confusion_counts["q01"][f"AND_{s}"]["TP"] += int(np.sum(pred_and_01_a))
                    confusion_counts["q01"][f"AND_{s}"]["FN"] += int(np.sum(~pred_and_01_a))
                    confusion_counts["q05"][f"AND_{s}"]["TP"] += int(np.sum(pred_and_05_a))
                    confusion_counts["q05"][f"AND_{s}"]["FN"] += int(np.sum(~pred_and_05_a))

                    all_scores_ae_chunks[s].append(scores_ae_a.astype(np.float32))
                    atk_shard_dict[f"score_ae_{s}"] = scores_ae_a.astype(np.float32)
                    atk_shard_dict[f"pred_ae_01_{s}"] = pred_ae_01_a.astype(bool)
                    atk_shard_dict[f"pred_ae_05_{s}"] = pred_ae_05_a.astype(bool)
                    atk_shard_dict[f"pred_or_01_{s}"] = pred_or_01_a.astype(bool)
                    atk_shard_dict[f"pred_or_05_{s}"] = pred_or_05_a.astype(bool)
                    atk_shard_dict[f"pred_and_01_{s}"] = pred_and_01_a.astype(bool)
                    atk_shard_dict[f"pred_and_05_{s}"] = pred_and_05_a.astype(bool)

                file_row_offset += chunk_len

                if dev_raw_dir is not None:
                    shard_file = dev_raw_dir / f"predictions_attack_{atk_name}_shard_{shard_idx:03d}.npz"
                    np.savez_compressed(shard_file, **atk_shard_dict)
                    shard_idx += 1

        # 3. Exact full-population AUC computation across 100% of samples (NO subsampling)
        y_full = np.concatenate(all_ground_truth_chunks)
        scores_if_full = np.concatenate(all_scores_if_chunks)

        roc_auc_if = float(roc_auc_score(y_full, scores_if_full)) if len(np.unique(y_full)) > 1 else float("nan")
        pr_auc_if = float(average_precision_score(y_full, scores_if_full)) if len(np.unique(y_full)) > 1 else float("nan")

        roc_auc_ae: dict[int, float] = {}
        pr_auc_ae: dict[int, float] = {}
        for s in seeds:
            scores_ae_full = np.concatenate(all_scores_ae_chunks[s])
            roc_auc_ae[s] = float(roc_auc_score(y_full, scores_ae_full)) if len(np.unique(y_full)) > 1 else float("nan")
            pr_auc_ae[s] = float(average_precision_score(y_full, scores_ae_full)) if len(np.unique(y_full)) > 1 else float("nan")

        # 4. Compute derived metric tables for all variants
        device_metrics: dict[str, dict[str, dict[str, Any]]] = {"q01": {}, "q05": {}}
        for q_level in ("q01", "q05"):
            for var in variants:
                counts = confusion_counts[q_level][var]
                tp = counts["TP"]
                fp = counts["FP"]
                tn = counts["TN"]
                fn = counts["FN"]

                prec = tp / (tp + fp) if (tp + fp) > 0 else float("nan")
                rec = tp / (tp + fn) if (tp + fn) > 0 else float("nan")
                spec = tn / (tn + fp) if (tn + fp) > 0 else float("nan")
                fpr = fp / (fp + tn) if (fp + tn) > 0 else float("nan")
                f1 = 2 * (prec * rec) / (prec + rec) if (not math.isnan(prec) and not math.isnan(rec) and (prec + rec) > 0) else float("nan")
                bal_acc = 0.5 * (rec + spec) if (not math.isnan(rec) and not math.isnan(spec)) else float("nan")

                # Attach exact AUC
                if var == "IF":
                    r_auc = roc_auc_if
                    p_auc = pr_auc_if
                elif var.startswith("AE_"):
                    s_int = int(var.split("_")[1])
                    r_auc = roc_auc_ae[s_int]
                    p_auc = pr_auc_ae[s_int]
                else:
                    r_auc = "NA (binary ensemble)"
                    p_auc = "NA (binary ensemble)"

                device_metrics[q_level][var] = {
                    "TP": float(tp),
                    "FP": float(fp),
                    "TN": float(tn),
                    "FN": float(fn),
                    "precision": prec,
                    "recall": rec,
                    "specificity": spec,
                    "FPR": fpr,
                    "F1": f1,
                    "balanced_accuracy": bal_acc,
                    "ROC_AUC": r_auc,
                    "PR_AUC": p_auc,
                }

        return {
            "device_name": device_name,
            "benign_final_test_rows": benign_count,
            "attack_final_test_rows": attack_total_count,
            "confusion_counts": confusion_counts,
            "metrics": device_metrics,
        }

    def run_formal_rq1_evaluation(
        self,
        base_artifacts_dir: Path | str = "experiments/track_a/HN-AISS-P1B-20260816-001/attempt_001",
        date_str: str | None = None,
        sequence_num: int = 1,
        attempt_num: int = 2,
    ) -> dict[str, Any]:
        """Executes full formal publication-grade Track A RQ1 evaluation across all 9 devices."""
        # 1. Pre-flight verification of source zip, freeze artifacts, and working tree
        self.resolver.verify_source_archive_integrity()
        self.verify_frozen_artifacts(base_artifacts_dir)

        if self.config.execution_mode != ExecutionMode.FINAL_EVALUATION:
            raise FinalTestAccessBlockedError("Formal evaluation must execute under FINAL_EVALUATION mode.")

        if date_str is None:
            date_str = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d")
        exp_id = f"HN-AISS-R1-{date_str}-{sequence_num:03d}"

        attempt_info = self.recorder.create_attempt(
            experiment_id=exp_id,
            attempt_num=attempt_num,
            config=self.config,
        )

        attempt_dir = attempt_info["attempt_dir"]
        raw_dir = attempt_info["raw_dir"]
        derived_dir = attempt_info["derived_dir"]

        start_time = time.time()
        per_device_results: dict[str, Any] = {}
        total_benign_rows = 0
        total_attack_rows = 0

        seeds = self.freeze_manifest["seeds"]
        devices = list(self.freeze_manifest["devices"].keys())

        f1_trackers: dict[str, dict[int, dict[str, float]]] = {
            "IF": {s: {} for s in seeds},
            "AE": {s: {} for s in seeds},
            "OR": {s: {} for s in seeds},
            "AND": {s: {} for s in seeds},
        }

        detailed_metric_rows: list[dict[str, Any]] = []

        try:
            for dev in devices:
                dev_res = self.evaluate_device_final_test(
                    device_name=dev,
                    base_artifacts_dir=base_artifacts_dir,
                    raw_output_dir=raw_dir,
                )
                per_device_results[dev] = dev_res
                total_benign_rows += dev_res["benign_final_test_rows"]
                total_attack_rows += dev_res["attack_final_test_rows"]

                # Populate trackers for q01 (primary)
                m_q01 = dev_res["metrics"]["q01"]
                for s in seeds:
                    f1_trackers["IF"][s][dev] = m_q01["IF"]["F1"]
                    f1_trackers["AE"][s][dev] = m_q01[f"AE_{s}"]["F1"]
                    f1_trackers["OR"][s][dev] = m_q01[f"OR_{s}"]["F1"]
                    f1_trackers["AND"][s][dev] = m_q01[f"AND_{s}"]["F1"]

                # Build CSV rows
                for q_level in ("q01", "q05"):
                    for var_name, v_metrics in dev_res["metrics"][q_level].items():
                        row = {
                            "experiment_id": exp_id,
                            "attempt_id": f"attempt_{attempt_num:03d}",
                            "threshold_level": q_level,
                            "device": dev,
                            "variant": var_name,
                            **v_metrics,
                        }
                        detailed_metric_rows.append(row)

            # Verification of exact total benign rows accessed
            if total_benign_rows != 111193:
                raise SplitIntegrityError(f"Exact total BENIGN_FINAL_TEST rows mismatch: expected 111193, got {total_benign_rows}")

            # Compute Macro-F1 summaries across 9 devices and 5 seeds
            macro_f1_summaries = {}
            for det in ("IF", "AE", "OR", "AND"):
                macro_f1_summaries[det] = self.compute_five_seed_rq1_macro_f1(f1_trackers[det])

            duration = time.time() - start_time

            # Master results summary
            master_results = {
                "experiment_id": exp_id,
                "attempt_id": f"attempt_{attempt_num:03d}",
                "freeze_id": self.freeze_manifest["freeze_id"],
                "execution_mode": self.config.execution_mode.value,
                "total_duration_seconds": duration,
                "devices_evaluated": len(devices),
                "total_benign_final_test_rows": total_benign_rows,
                "total_attack_final_test_rows": total_attack_rows,
                "macro_f1_summaries": macro_f1_summaries,
                "per_device_results": per_device_results,
            }

            # Save derived metrics artifacts in derived/
            metrics_json_p = derived_dir / "rq1_final_evaluation_summary.json"
            with open(metrics_json_p, "w", encoding="utf-8") as f:
                json.dump(master_results, f, indent=2)

            metrics_csv_p = derived_dir / "rq1_detailed_device_metrics.csv"
            if detailed_metric_rows:
                fieldnames = list(detailed_metric_rows[0].keys())
                with open(metrics_csv_p, "w", newline="", encoding="utf-8") as f:
                    writer = csv.DictWriter(f, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(detailed_metric_rows)

            self.recorder.record_attempt_completion(
                attempt_dir=attempt_dir,
                status="COMPLETED",
                derived_metrics=master_results,
            )

            return {
                "status": "COMPLETED",
                "experiment_id": exp_id,
                "attempt_dir": str(attempt_dir),
                "master_results": master_results,
            }

        except Exception as exc:
            self.recorder.record_attempt_completion(
                attempt_dir=attempt_dir,
                status="FAILED",
                error_info=str(exc),
            )
            raise
