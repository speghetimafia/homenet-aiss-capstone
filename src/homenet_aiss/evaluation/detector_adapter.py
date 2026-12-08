"""Frozen detector signal adapter for RQ2 offline matched policy evaluation.

Extracts frozen Track A detector signals for one device and one governed AE seed:
  - Anomaly input A (primary Isolation Forest decision at q=0.01 threshold)
  - Autoencoder decision AE_decision_s (reconstruction MSE at q=0.01 threshold)
  - Detector consensus reliability proxy C_s (1 if A == AE_decision_s else 0)

Scientific Invariants:
  - Thresholds are loaded directly from the frozen Track A freeze manifest (no fitting/tuning).
  - Preprocessing is loaded from frozen Track A preprocessor artifact (no fit on evaluation data).
  - Decision rules use strict inequality: score > tau (equality evaluates to non-anomaly 0).
  - Supported AE seeds are strictly [42, 1337, 2026, 7, 99].
  - Consensus terminology: "detector consensus", "model agreement", "reliability proxy".
    Do NOT describe C as calibrated confidence or probability.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final, Sequence

import numpy as np
import torch
import joblib

from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.core.errors import ArtifactIntegrityError, ContractParityError
from homenet_aiss.data.preprocessing import TrackAPreprocessor
from homenet_aiss.evaluation.consensus import DetectorConsensusEvaluator
from homenet_aiss.models.autoencoder import PyTorchAutoencoderModule, TrackAAutoencoder

GOVERNED_AE_SEEDS: Final[tuple[int, ...]] = (42, 1337, 2026, 7, 99)

GOVERNED_DEVICES: Final[tuple[str, ...]] = (
    "Danmini_Doorbell",
    "Ecobee_Thermostat",
    "Ennio_Doorbell",
    "Philips_B120N10_Baby_Monitor",
    "Provision_PT_737E_Security_Camera",
    "Provision_PT_838_Security_Camera",
    "Samsung_SNH_1011_N_Webcam",
    "SimpleHome_XCS7_1002_WHT_Security_Camera",
    "SimpleHome_XCS7_1003_WHT_Security_Camera",
)


@dataclass(frozen=True)
class DetectorSignals:
    """Immutable record of detector signals for a single traffic unit."""

    device_name: str
    ae_seed: int
    a: int  # Anomaly input A (primary IF binary decision: 0 or 1)
    if_decision: int  # Identical to a
    ae_decision: int  # AE binary decision: 0 or 1
    c: int  # Detector consensus reliability proxy (1 if if_decision == ae_decision else 0)
    if_score: float  # S_IF = -score_samples(x)
    ae_score: float  # Reconstruction MSE over 115 features
    tau_if_01: float  # Frozen IF threshold at q=0.01
    tau_ae_01: float  # Frozen AE threshold at q=0.01

    def __post_init__(self) -> None:
        if self.a not in (0, 1):
            raise ValueError(f"a must be 0 or 1, got {self.a}")
        if self.if_decision != self.a:
            raise ValueError(f"if_decision ({self.if_decision}) must equal a ({self.a})")
        if self.ae_decision not in (0, 1):
            raise ValueError(f"ae_decision must be 0 or 1, got {self.ae_decision}")
        expected_c = int(self.if_decision == self.ae_decision)
        if self.c != expected_c:
            raise ValueError(f"Consensus proxy C ({self.c}) must equal int(IF == AE) ({expected_c})")
        if self.ae_seed not in GOVERNED_AE_SEEDS:
            raise ValueError(f"ae_seed {self.ae_seed} is not in governed seeds {GOVERNED_AE_SEEDS}")


class DetectorSignalAdapter:
    """Loads frozen Track A artifacts and evaluates detector signals on 115-feature traffic vectors."""

    def __init__(
        self,
        device_name: str,
        ae_seed: int,
        repo_root: Path | str | None = None,
        base_artifacts_dir: Path | str | None = None,
        preprocessor: TrackAPreprocessor | None = None,
        if_model: Any | None = None,
        ae_model: TrackAAutoencoder | None = None,
        tau_if_01: float | None = None,
        tau_ae_01: float | None = None,
        torch_device: str = "cpu",
    ) -> None:
        if device_name not in GOVERNED_DEVICES:
            raise ValueError(f"Unknown device {device_name!r}. Must be one of {GOVERNED_DEVICES}")
        if ae_seed not in GOVERNED_AE_SEEDS:
            raise ValueError(f"Unapproved AE seed {ae_seed!r}. Must be one of {GOVERNED_AE_SEEDS}")

        self.device_name = device_name
        self.ae_seed = ae_seed
        self.torch_device = torch_device

        if repo_root is None:
            self.repo_root = Path(__file__).resolve().parents[3]
        else:
            self.repo_root = Path(repo_root).resolve()

        # Contract loader and verification
        self.contract_loader = GovernedContractLoader(self.repo_root)

        # Allow injected models for unit tests without disk access
        if if_model is not None and ae_model is not None and tau_if_01 is not None and tau_ae_01 is not None:
            self.preprocessor = preprocessor
            self.if_model = if_model
            self.ae_model = ae_model
            self.tau_if_01 = float(tau_if_01)
            self.tau_ae_01 = float(tau_ae_01)
            return

        # Formal artifact loading path
        self._load_frozen_track_a_artifacts(base_artifacts_dir)

    def _compute_sha256(self, path: Path) -> str:
        with open(path, "rb") as f:
            return hashlib.sha256(f.read()).hexdigest()

    def _load_frozen_track_a_artifacts(self, base_artifacts_dir: Path | str | None) -> None:
        """Loads and verifies frozen Track A preprocessor, IF model, and AE model from freeze manifest."""
        manifest_data = self.contract_loader.load_track_a_freeze_manifest()
        dev_info = manifest_data["devices"][self.device_name]

        if base_artifacts_dir is None:
            source_exp = manifest_data.get("source_phase1b_experiment", {})
            exp_id = source_exp.get("experiment_id", "HN-AISS-P1B-20260816-001")
            att_id = source_exp.get("attempt_id", "attempt_001")
            base_artifacts_dir = self.repo_root / "experiments" / "track_a" / exp_id / att_id

        base_artifacts_p = Path(base_artifacts_dir).resolve()
        if not base_artifacts_p.is_dir():
            raise ArtifactIntegrityError(f"Base artifacts directory not found: {base_artifacts_p}")

        # 1. Load Preprocessor
        preproc_info = dev_info["preprocessor"]
        preproc_path = base_artifacts_p / preproc_info["relative_path"]
        if not preproc_path.is_file():
            raise ArtifactIntegrityError(f"Frozen preprocessor artifact missing: {preproc_path}")
        if self._compute_sha256(preproc_path) != preproc_info["sha256"]:
            raise ArtifactIntegrityError(f"Checksum mismatch for preprocessor at {preproc_path}")
        self.preprocessor = TrackAPreprocessor.load(preproc_path)

        # 2. Load Primary Isolation Forest
        if_info = dev_info["isolation_forest_primary"]
        if_path = base_artifacts_p / if_info["relative_path"]
        if not if_path.is_file():
            raise ArtifactIntegrityError(f"Frozen IF artifact missing: {if_path}")
        if self._compute_sha256(if_path) != if_info["sha256"]:
            raise ArtifactIntegrityError(f"Checksum mismatch for IF model at {if_path}")
        self.if_model = joblib.load(if_path)
        self.tau_if_01 = float(if_info["threshold_q01"])

        # 3. Load Selected Autoencoder for seed
        ae_dev_info = dev_info["autoencoder"]
        sel_arch = ae_dev_info["selected_architecture"]
        seed_str = str(self.ae_seed)
        seed_info = ae_dev_info["retained_seed_models"][seed_str]

        ckpt_path = base_artifacts_p / seed_info["checkpoint_relative_path"]
        if not ckpt_path.is_file():
            raise ArtifactIntegrityError(f"Frozen AE checkpoint missing for seed {self.ae_seed}: {ckpt_path}")
        if self._compute_sha256(ckpt_path) != seed_info["checkpoint_sha256"]:
            raise ArtifactIntegrityError(f"Checksum mismatch for AE checkpoint at {ckpt_path}")

        ae_wrapper = TrackAAutoencoder(
            architecture_id=sel_arch,
            seed=self.ae_seed,
            device=self.torch_device,
        )
        layers = ae_wrapper.CANDIDATE_ARCHITECTURES[sel_arch]
        module = PyTorchAutoencoderModule(layers).to(self.torch_device)
        module.load_state_dict(torch.load(ckpt_path, map_location=self.torch_device, weights_only=True))
        module.eval()
        ae_wrapper.module = module
        ae_wrapper.is_fitted = True
        self.ae_model = ae_wrapper
        self.tau_ae_01 = float(seed_info["threshold_q01"])

    def evaluate_signals(
        self,
        x: np.ndarray | Sequence[float],
        is_preprocessed: bool = False,
    ) -> DetectorSignals:
        """Evaluates detector signals for a single 115-feature traffic vector.

        Args:
            x: 1D array of 115 feature values or 2D array of shape (1, 115).
            is_preprocessed: True if x is already scaled via the frozen preprocessor.

        Returns:
            Immutable DetectorSignals record.
        """
        arr = np.asarray(x, dtype=np.float64)
        if arr.ndim == 1:
            if arr.shape[0] != 115:
                raise ValueError(f"Expected 115 features, got {arr.shape[0]}")
            arr_2d = arr.reshape(1, 115)
        elif arr.ndim == 2:
            if arr.shape != (1, 115):
                raise ValueError(f"Expected shape (1, 115), got {arr.shape}")
            arr_2d = arr
        else:
            raise ValueError(f"Expected 1D or 2D vector, got ndim={arr.ndim}")

        # Preprocessing if needed
        if not is_preprocessed:
            if self.preprocessor is None:
                raise ValueError("Preprocessor not provided and is_preprocessed is False.")
            import pandas as pd
            if not isinstance(x, pd.DataFrame):
                df_in = pd.DataFrame(arr_2d, columns=GovernedContractLoader.FROZEN_115_FEATURE_NAMES)
            else:
                df_in = x
            x_scaled = self.preprocessor.transform(df_in)
        else:
            x_scaled = arr_2d

        # 1. Primary IF evaluation: S_IF = -score_samples(x)
        if hasattr(self.if_model, "decision_function"):
            s_if = float(self.if_model.decision_function(x_scaled)[0])
        elif hasattr(self.if_model, "score_samples"):
            s_if = float(-self.if_model.score_samples(x_scaled)[0])
        else:
            raise TypeError(f"Unsupported IF model type: {type(self.if_model).__name__}")

        # Strict inequality: S_IF > tau
        a = 1 if s_if > self.tau_if_01 else 0

        # 2. AE evaluation: reconstruction MSE over 115 features
        if hasattr(self.ae_model, "decision_function"):
            ae_score = float(self.ae_model.decision_function(x_scaled)[0])
        elif hasattr(self.ae_model, "compute_reconstruction_errors"):
            ae_score = float(self.ae_model.compute_reconstruction_errors(x_scaled)[0])
        else:
            raise TypeError(f"Unsupported AE model type: {type(self.ae_model).__name__}")

        # Strict inequality: AE_score > tau
        ae_decision = 1 if ae_score > self.tau_ae_01 else 0

        # 3. Consensus reliability proxy: C = 1 iff IF decision == AE decision
        c = int(a == ae_decision)

        return DetectorSignals(
            device_name=self.device_name,
            ae_seed=self.ae_seed,
            a=a,
            if_decision=a,
            ae_decision=ae_decision,
            c=c,
            if_score=s_if,
            ae_score=ae_score,
            tau_if_01=self.tau_if_01,
            tau_ae_01=self.tau_ae_01,
        )

    def evaluate_signals_batch(
        self,
        X: np.ndarray,
        is_preprocessed: bool = False,
    ) -> list[DetectorSignals]:
        """Evaluates detector signals over a 2D batch of shape (N, 115)."""
        arr = np.asarray(X, dtype=np.float64)
        if arr.ndim != 2 or arr.shape[1] != 115:
            raise ValueError(f"Expected 2D array with 115 columns, got shape {arr.shape}")

        if not is_preprocessed:
            if self.preprocessor is None:
                raise ValueError("Preprocessor not provided and is_preprocessed is False.")
            import pandas as pd
            if not isinstance(X, pd.DataFrame):
                df_in = pd.DataFrame(arr, columns=GovernedContractLoader.FROZEN_115_FEATURE_NAMES)
            else:
                df_in = X
            X_scaled = self.preprocessor.transform(df_in)
        else:
            X_scaled = arr

        # IF scores: S_IF = -score_samples
        if hasattr(self.if_model, "decision_function"):
            s_if = self.if_model.decision_function(X_scaled)
        elif hasattr(self.if_model, "score_samples"):
            s_if = -self.if_model.score_samples(X_scaled)
        else:
            raise TypeError(f"Unsupported IF model type: {type(self.if_model).__name__}")

        a_decisions = (s_if > self.tau_if_01).astype(np.int64)

        # AE scores: reconstruction MSE
        if hasattr(self.ae_model, "decision_function"):
            ae_scores = self.ae_model.decision_function(X_scaled)
        elif hasattr(self.ae_model, "compute_reconstruction_errors"):
            ae_scores = self.ae_model.compute_reconstruction_errors(X_scaled)
        else:
            raise TypeError(f"Unsupported AE model type: {type(self.ae_model).__name__}")

        ae_decisions = (ae_scores > self.tau_ae_01).astype(np.int64)

        # Consensus
        c_signals = (a_decisions == ae_decisions).astype(np.int64)

        results: list[DetectorSignals] = []
        for i in range(arr.shape[0]):
            results.append(
                DetectorSignals(
                    device_name=self.device_name,
                    ae_seed=self.ae_seed,
                    a=int(a_decisions[i]),
                    if_decision=int(a_decisions[i]),
                    ae_decision=int(ae_decisions[i]),
                    c=int(c_signals[i]),
                    if_score=float(s_if[i]),
                    ae_score=float(ae_scores[i]),
                    tau_if_01=self.tau_if_01,
                    tau_ae_01=self.tau_ae_01,
                )
            )
        return results
