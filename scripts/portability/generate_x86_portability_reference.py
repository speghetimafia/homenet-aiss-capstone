#!/usr/bin/env python3
"""Reproducible script to generate governed x86 reference outputs for ARM64 portability validation.

Verifies frozen Track A artifact checksums, loads governed threshold provenance,
executes governed inference semantics (S_IF = -score_samples), and writes deterministic reference outputs.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from homenet_aiss.core.errors import ArtifactIntegrityError, FinalTestAccessBlockedError
from homenet_aiss.data.preprocessing import TrackAPreprocessor
from homenet_aiss.models.autoencoder import PyTorchAutoencoderModule


def compute_sha256(filepath: Path) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def generate_reference(repo_root: Path | None = None) -> tuple[Path, str]:
    if repo_root is None:
        repo_root = Path(__file__).resolve().parents[2]

    # 1. Load freeze manifest and verify governance
    freeze_manifest_path = repo_root / "research" / "contracts" / "track-a-freeze-manifest.json"
    with open(freeze_manifest_path, "r", encoding="utf-8") as f:
        freeze_manifest = json.load(f)

    device_name = "Danmini_Doorbell"
    dev_freeze = freeze_manifest["devices"][device_name]
    exp_track_a_dir = repo_root / "experiments" / "track_a" / "HN-AISS-P1B-20260816-001" / "attempt_001"

    # 2. Verify frozen artifact identities
    prep_rel = dev_freeze["preprocessor"]["relative_path"]
    prep_expected_sha = dev_freeze["preprocessor"]["sha256"]
    prep_path = exp_track_a_dir / prep_rel
    if not prep_path.is_file() or compute_sha256(prep_path) != prep_expected_sha:
        raise ArtifactIntegrityError(f"FROZEN_ARTIFACT_IDENTITY_MISMATCH: Preprocessor SHA mismatch for {prep_path}")

    if_rel = dev_freeze["isolation_forest_primary"]["relative_path"]
    if_expected_sha = dev_freeze["isolation_forest_primary"]["sha256"]
    if_path = exp_track_a_dir / if_rel
    if not if_path.is_file() or compute_sha256(if_path) != if_expected_sha:
        raise ArtifactIntegrityError(f"FROZEN_ARTIFACT_IDENTITY_MISMATCH: IF SHA mismatch for {if_path}")

    if_threshold_q01 = float(dev_freeze["isolation_forest_primary"]["threshold_q01"])

    ae_checkpoints: dict[int, dict[str, Any]] = {}
    governed_seeds = [42, 1337, 2026, 7, 99]
    for s in governed_seeds:
        seed_info = dev_freeze["autoencoder"]["retained_seed_models"][str(s)]
        ckpt_rel = seed_info["checkpoint_relative_path"]
        ckpt_expected_sha = seed_info["checkpoint_sha256"]
        ckpt_path = exp_track_a_dir / ckpt_rel
        if not ckpt_path.is_file() or compute_sha256(ckpt_path) != ckpt_expected_sha:
            raise ArtifactIntegrityError(f"FROZEN_ARTIFACT_IDENTITY_MISMATCH: AE seed {s} checkpoint SHA mismatch for {ckpt_path}")
        ae_checkpoints[s] = {
            "path": ckpt_path,
            "sha256": ckpt_expected_sha,
            "threshold_q01": float(seed_info["threshold_q01"]),
        }

    # 3. Load fixture and verify partition
    workload_dir = repo_root / "research" / "workloads" / "arm64-portability"
    fixture_path = workload_dir / "portability_fixture_100.npz"
    if not fixture_path.is_file():
        raise FileNotFoundError(f"Fixture file missing at {fixture_path}")

    fixture_npz = np.load(fixture_path)
    partition_name = str(fixture_npz["source_partition"])
    if "final_test" in partition_name.lower():
        raise FinalTestAccessBlockedError(f"Prohibited final-test partition detected in fixture: {partition_name}")

    raw_features = fixture_npz["features"].astype(np.float64)
    fixture_sha = compute_sha256(fixture_path)

    # 4. Execute Governed Track A Inference on x86
    # Preprocessing
    preprocessor = TrackAPreprocessor.load(prep_path)
    df_raw = pd.DataFrame(raw_features, columns=preprocessor.feature_names)
    X_scaled = preprocessor.transform(df_raw)

    # Isolation Forest: S_IF(x) = -score_samples(x)
    import joblib
    if_obj = joblib.load(if_path)
    if hasattr(if_obj, "model") and hasattr(if_obj.model, "score_samples"):
        raw_if_estimator = if_obj.model
    elif hasattr(if_obj, "score_samples"):
        raw_if_estimator = if_obj
    else:
        raise RuntimeError(f"Loaded IF object of type {type(if_obj)} does not provide score_samples")

    if_scores = -raw_if_estimator.score_samples(X_scaled)
    if_decisions = (if_scores > if_threshold_q01).astype(int)


    # Autoencoders: MSE(x, x_hat)
    ae_results: dict[str, Any] = {}
    for s in governed_seeds:
        ckpt_info = ae_checkpoints[s]
        ae_module = PyTorchAutoencoderModule(layer_dims=[115, 64, 32, 64, 115], negative_slope=0.1)
        state_dict = torch.load(ckpt_info["path"], map_location="cpu")
        ae_module.load_state_dict(state_dict)
        ae_module.eval()

        with torch.no_grad():
            x_tensor = torch.tensor(X_scaled, dtype=torch.float32)
            recon = ae_module(x_tensor)
            ae_scores = torch.mean((x_tensor - recon) ** 2, dim=1).cpu().numpy().astype(np.float64)

        tau_ae = ckpt_info["threshold_q01"]
        ae_decisions = (ae_scores > tau_ae).astype(int)
        or_dec = ((if_decisions | ae_decisions) > 0).astype(int)
        and_dec = ((if_decisions & ae_decisions) > 0).astype(int)

        ae_results[str(s)] = {
            "score_semantics": "PER_SAMPLE_RECONSTRUCTION_MSE_115",
            "checkpoint_sha256": ckpt_info["sha256"],
            "ae_threshold_q01": tau_ae,
            "ae_scores": ae_scores.tolist(),
            "ae_decisions": ae_decisions.tolist(),
            "or_decisions": or_dec.tolist(),
            "and_decisions": and_dec.tolist(),
        }

    x86_reference_data = {
        "reference_schema_version": "1.0.0",
        "reference_generation_date": "2026-08-17",
        "governed_environment": {
            "host_os": "linux",
            "host_arch": "x86_64",
            "python_version": sys.version,
            "torch_version": torch.__version__,
        },
        "fixture_provenance": {
            "fixture_id": "FIXTURE-ARM64-PORTABILITY-DANMINI-100",
            "fixture_file": "research/workloads/arm64-portability/portability_fixture_100.npz",
            "fixture_sha256": fixture_sha,
            "device": device_name,
            "source_partition": partition_name,
            "row_count": len(raw_features),
            "feature_count": 115,
            "final_test_rows_accessed": 0,
        },
        "artifact_provenance": {
            "preprocessor_sha256": prep_expected_sha,
            "isolation_forest_sha256": if_expected_sha,
            "freeze_manifest_sha256": compute_sha256(freeze_manifest_path),
        },
        "preprocessed_features": X_scaled.tolist(),
        "isolation_forest": {
            "score_semantics": "NEGATIVE_SCORE_SAMPLES",
            "if_threshold_q01": if_threshold_q01,
            "if_scores": if_scores.tolist(),
            "if_decisions": if_decisions.tolist(),
        },
        "autoencoder_seeds": ae_results,
    }

    out_path = workload_dir / "x86_reference_outputs.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(x86_reference_data, f, indent=2)

    new_ref_sha = compute_sha256(out_path)
    print(f"Generated new governed x86 reference at {out_path}")
    print(f"New x86 Reference SHA-256: {new_ref_sha}")

    # Update fixture manifest
    manifest_p = workload_dir / "fixture-manifest.json"
    manifest_data = {
        "manifest_id": "MANIFEST-ARM64-PORTABILITY-FIXTURE-001",
        "schema_version": "1.0.0",
        "generated_date": "2026-08-17",
        "device": device_name,
        "source_partition": partition_name,
        "row_count": len(raw_features),
        "feature_count": 115,
        "dtype": "float64",
        "final_test_rows_accessed": 0,
        "fixture_file": "research/workloads/arm64-portability/portability_fixture_100.npz",
        "fixture_sha256": fixture_sha,
        "x86_reference_file": "research/workloads/arm64-portability/x86_reference_outputs.json",
        "x86_reference_sha256": new_ref_sha,
        "old_reference_status": "SUPERSEDED_PRE_EXECUTION_REFERENCE_SEMANTICS_ERROR",
        "governed_seeds": governed_seeds,
    }
    with open(manifest_p, "w", encoding="utf-8") as f:
        json.dump(manifest_data, f, indent=2)

    return out_path, new_ref_sha


if __name__ == "__main__":
    generate_reference()
