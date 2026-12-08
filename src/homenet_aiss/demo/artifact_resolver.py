"""Device runtime artifact resolver for HomeNet-AiSS offline decision demo.

Resolves pre-fitted preprocessors, Isolation Forest detectors, Autoencoder weights,
and calibrated quantile thresholds from frozen Phase 0 experiment artifacts.
"""

from __future__ import annotations

from homenet_aiss.core.resource_root import resource_root

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional

import joblib
import torch

from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.core.errors import ArtifactIntegrityError
from homenet_aiss.demo.constants import GOVERNED_AE_SEEDS, GOVERNED_DEVICES
from homenet_aiss.data.preprocessing import TrackAPreprocessor
from homenet_aiss.models.autoencoder import PyTorchAutoencoderModule, TrackAAutoencoder
from homenet_aiss.models.isolation_forest import TrackAIsolationForest


@dataclass(frozen=True)
class DeviceRuntimeArtifacts:
    """Resolved and loaded runtime artifacts for a specific governed IoT device."""

    device_name: str
    preprocessor: TrackAPreprocessor
    if_detector: TrackAIsolationForest
    if_threshold: float
    ae_detector: TrackAAutoencoder
    ae_threshold: float
    ae_seed: int
    ae_architecture: str
    manifest_id: str
    feature_schema_hash: str


class ArtifactResolver:
    """Resolves and validates per-device frozen runtime artifacts."""

    def __init__(self, repo_root: Path | str | None = None) -> None:
        if repo_root is None:
            self.repo_root = resource_root()
        else:
            self.repo_root = Path(repo_root).resolve()

        self.manifest_path = self.repo_root / "research" / "contracts" / "track-a-freeze-manifest.json"
        self.artifacts_root = self.repo_root / "experiments" / "track_a" / "HN-AISS-P1B-20260816-001" / "attempt_001"

        if not self.manifest_path.is_file():
            raise ArtifactIntegrityError(f"Track A freeze manifest not found: {self.manifest_path}")

        manifest_bytes = self.manifest_path.read_bytes()
        expected_manifest = "747f96f1064872c5d6fcae8bab35b2b8e05ddeebcbc1d108a256550130b2c85b"
        if hashlib.sha256(manifest_bytes).hexdigest() != expected_manifest:
            raise ArtifactIntegrityError("Track A freeze manifest SHA-256 mismatch")
        self.freeze_manifest: dict[str, Any] = json.loads(manifest_bytes)

    def _verify_sha256(self, file_path: Path, expected_sha256: str) -> None:
        """Verifies file integrity against expected SHA-256 digest."""
        if not file_path.is_file():
            raise ArtifactIntegrityError(f"Required artifact file missing: {file_path}")
        h = hashlib.sha256()
        with open(file_path, "rb") as f:
            while chunk := f.read(65536):
                h.update(chunk)
        actual_sha256 = h.hexdigest()
        if actual_sha256.lower() != expected_sha256.lower():
            raise ArtifactIntegrityError(
                f"Artifact hash mismatch for {file_path.name}: expected {expected_sha256}, got {actual_sha256}"
            )

    def resolve_device(self, device_name: str, ae_seed: int = 42) -> DeviceRuntimeArtifacts:
        """Loads and returns all runtime artifacts for the specified device and AE seed."""
        if device_name not in GOVERNED_DEVICES:
            raise ValueError(
                f"Unsupported or unknown device: '{device_name}'. Governed devices are: {GOVERNED_DEVICES}"
            )

        if ae_seed not in GOVERNED_AE_SEEDS:
            raise ValueError(
                f"Unsupported AE seed: {ae_seed}. Governed AE seeds are: {GOVERNED_AE_SEEDS}"
            )

        devices_entry = self.freeze_manifest.get("devices", {})
        if device_name not in devices_entry:
            raise ArtifactIntegrityError(f"Device '{device_name}' missing from Track A freeze manifest")

        dev_spec = devices_entry[device_name]

        # 1. Resolve & load preprocessor
        prep_spec = dev_spec["preprocessor"]
        prep_path = self.artifacts_root / prep_spec["relative_path"]
        self._verify_sha256(prep_path, prep_spec["sha256"])
        raw_preprocessor = joblib.load(prep_path)
        if isinstance(raw_preprocessor, TrackAPreprocessor):
            preprocessor = raw_preprocessor
        else:
            preprocessor = TrackAPreprocessor()
            preprocessor.train_medians = raw_preprocessor.train_medians
            preprocessor.scaler = raw_preprocessor.scaler
            preprocessor.feature_names = raw_preprocessor.feature_names
            preprocessor.is_fitted = True

        # 2. Resolve & load Isolation Forest
        if_spec = dev_spec["isolation_forest_primary"]
        if_path = self.artifacts_root / if_spec["relative_path"]
        self._verify_sha256(if_path, if_spec["sha256"])
        raw_if = joblib.load(if_path)
        if isinstance(raw_if, TrackAIsolationForest):
            if_detector = raw_if
        else:
            if_detector = TrackAIsolationForest()
            if_detector.model = raw_if
            if_detector.is_fitted = True
        if_threshold = float(if_spec["threshold_q01"])

        # 3. Resolve & load Autoencoder
        ae_dict = dev_spec.get("autoencoder", {})
        ae_arch_name = ae_dict.get("selected_architecture", "AE-115-64-32-64-115")
        seed_key = str(ae_seed)
        retained_models = ae_dict.get("retained_seed_models", {})
        ae_seed_spec = retained_models.get(seed_key)
        if not ae_seed_spec:
            raise ArtifactIntegrityError(f"No AE artifact spec for device '{device_name}' and seed {ae_seed}")

        ae_rel_path = ae_seed_spec.get("checkpoint_relative_path") or ae_seed_spec.get("relative_path")
        ae_sha = ae_seed_spec.get("checkpoint_sha256") or ae_seed_spec.get("sha256")
        ae_path = self.artifacts_root / ae_rel_path
        self._verify_sha256(ae_path, ae_sha)

        layer_dims = ae_dict.get("architecture_dimensions", [115, 64, 32, 64, 115])
        ae_module = PyTorchAutoencoderModule(layer_dims=layer_dims, negative_slope=0.1)
        state_dict = torch.load(ae_path, map_location="cpu", weights_only=True)
        ae_module.load_state_dict(state_dict)
        ae_module.eval()

        ae_detector = TrackAAutoencoder(architecture_id=ae_arch_name, seed=ae_seed)
        ae_detector.module = ae_module
        ae_detector.is_fitted = True
        ae_threshold = float(ae_seed_spec["threshold_q01"])

        return DeviceRuntimeArtifacts(
            device_name=device_name,
            preprocessor=preprocessor,
            if_detector=if_detector,
            if_threshold=if_threshold,
            ae_detector=ae_detector,
            ae_threshold=ae_threshold,
            ae_seed=ae_seed,
            ae_architecture=ae_arch_name,
            manifest_id=self.freeze_manifest.get("freeze_id", "TRACK-A-FREEZE"),
            feature_schema_hash=self.freeze_manifest["dataset"]["schema_header_sha256"],
        )
