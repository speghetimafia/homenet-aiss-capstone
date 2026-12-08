#!/usr/bin/env python3
"""Runner script for ARM64 Linux userspace portability validation and formal attempt harness."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import sys
from dataclasses import asdict
from pathlib import Path


import numpy as np
import pandas as pd
import torch

from homenet_aiss.core.errors import ArtifactIntegrityError, EvidenceOverwriteBlockedError, ProvenanceIntegrityError
from homenet_aiss.portability.arm64_validator import (
    ARM64ArchitectureMismatchError,
    ARM64PortabilityValidator,
    FrozenArtifactIncompatibleError,
)


def compute_file_sha256(filepath: Path | str) -> str:
    h = hashlib.sha256()
    with open(Path(filepath), "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description="ARM64 Linux userspace compatibility validation runner.")
    parser.add_argument("--mode", type=str, default="DEVELOPMENT", choices=["DEVELOPMENT", "FORMAL_ARM64_PASS_A"], help="Execution mode.")
    parser.add_argument("--repo-root", type=str, default="/app", help="Path to repository root.")
    parser.add_argument("--fixture-path", type=str, default=None, help="Path to portability fixture NPZ.")
    parser.add_argument("--x86-ref-path", type=str, default=None, help="Path to x86 reference JSON.")
    parser.add_argument("--models-dir", type=str, default=None, help="Path to Danmini_Doorbell frozen models dir.")
    parser.add_argument("--output-dir", type=str, default=None, help="Custom output directory root for formal attempt.")
    parser.add_argument("--handoff-path", type=str, default=None, help="Path to host provenance handoff JSON.")
    parser.add_argument("--allow-non-arm", action="store_true", help="Allow non-ARM architecture (for testing only).")
    args = parser.parse_args()

    repo_root = Path(args.repo_root).resolve()
    is_formal = args.mode == "FORMAL_ARM64_PASS_A"

    print(f"=== ARM64 Portability Validation Runner ===")
    print(f"Execution Mode: {args.mode}")
    print(f"Host machine: {platform.machine()}")
    print(f"Python version: {sys.version}")
    print(f"PyTorch version: {torch.__version__}")

    try:
        validator = ARM64PortabilityValidator(
            repo_root=repo_root,
            is_formal_mode=is_formal,
            allow_non_arm_for_testing=args.allow_non_arm,
        )
    except (ARM64ArchitectureMismatchError, ProvenanceIntegrityError) as err:
        print(f"ERROR: {err}", file=sys.stderr)
        return 2

    # Paths
    contract_p = repo_root / "research" / "contracts" / "arm64-portability-contract.json"
    freeze_manifest_p = repo_root / "research" / "contracts" / "track-a-freeze-manifest.json"
    fixture_manifest_p = repo_root / "research" / "workloads" / "arm64-portability" / "fixture-manifest.json"
    fixture_p = Path(args.fixture_path) if args.fixture_path else repo_root / "research" / "workloads" / "arm64-portability" / "portability_fixture_100.npz"
    ref_p = Path(args.x86_ref_path) if args.x86_ref_path else repo_root / "research" / "workloads" / "arm64-portability" / "x86_reference_outputs.json"
    models_dir = Path(args.models_dir) if args.models_dir else repo_root / "experiments" / "track_a" / "HN-AISS-P1B-20260816-001" / "attempt_001" / "raw" / "Danmini_Doorbell"
    handoff_p = Path(args.handoff_path) if args.handoff_path else repo_root / "research" / "workloads" / "arm64-portability" / "host_provenance_handoff.json"

    # 1. Run Preflight Audit
    print("Running Preflight Audit...")
    try:
        preflight_audit = validator.run_preflight_audit(
            contract_path=contract_p,
            freeze_manifest_path=freeze_manifest_p,
            fixture_manifest_path=fixture_manifest_p,
            fixture_path=fixture_p,
            reference_path=ref_p,
            models_dir=models_dir,
            handoff_path=handoff_p if (is_formal or args.handoff_path) else None,
        )
        print("Preflight audit PASSED.")
    except (ArtifactIntegrityError, ProvenanceIntegrityError) as err:
        print(f"FAILED PREFLIGHT: {err}", file=sys.stderr)
        return 1


    # Load x86 reference
    with open(ref_p, "r", encoding="utf-8") as f:
        x86_ref = json.load(f)

    # Load fixture
    npz_data = np.load(fixture_p)
    raw_features = npz_data["features"]
    print(f"Loaded fixture: {raw_features.shape}, dtype: {raw_features.dtype}")

    # Create Attempt Directory if formal
    attempt_dir: Path | None = None
    if is_formal:
        output_root = Path(args.output_dir) if args.output_dir else repo_root / "experiments" / "portability"
        try:
            attempt_dir = validator.create_attempt_dir(
                output_root=output_root,
                experiment_id=validator.FORMAL_EXPERIMENT_ID,
                attempt_id=validator.FORMAL_ATTEMPT_ID,
            )
            print(f"Created formal attempt directory at {attempt_dir}")
        except EvidenceOverwriteBlockedError as err:
            print(f"FAILED: {err}", file=sys.stderr)
            return 7

        # Persist preflight audit
        preflight_file = attempt_dir / "preflight" / "preflight-audit.json"
        with open(preflight_file, "w", encoding="utf-8") as f:
            json.dump(preflight_audit, f, indent=2)

    # 2. Load preprocessor & transform
    print("Loading preprocessor directly...")
    try:
        preprocessor = validator.load_preprocessor(models_dir / "preprocessor.joblib")
        df_100 = pd.DataFrame(raw_features, columns=preprocessor.feature_names)
        X_scaled = preprocessor.transform(df_100)
    except FrozenArtifactIncompatibleError as err:
        print(f"FAILED: {err}", file=sys.stderr)
        return 3

    # 3. Load IF & score using -score_samples
    print("Loading Isolation Forest directly...")
    try:
        if_model = validator.load_isolation_forest(models_dir / "isolation_forest_primary.joblib")
        if_scores = validator.score_isolation_forest(if_model, X_scaled)
        if_tau = x86_ref["isolation_forest"]["if_threshold_q01"]
        if_decisions = (if_scores > if_tau).astype(int)
    except FrozenArtifactIncompatibleError as err:
        print(f"FAILED: {err}", file=sys.stderr)
        return 4

    # 4. Load Autoencoders & score
    print("Loading Autoencoders for all 5 seeds directly...")
    ae_results = {}
    seeds = [42, 1337, 2026, 7, 99]

    for s in seeds:
        ckpt_path = models_dir / f"ae_AE-115-64-32-64-115_seed_{s}.pt"
        try:
            ae_module = validator.load_autoencoder_module(ckpt_path)
            with torch.no_grad():
                x_tensor = torch.tensor(X_scaled, dtype=torch.float32)
                recon = ae_module(x_tensor)
                scores = torch.mean((x_tensor - recon) ** 2, dim=1).cpu().numpy().astype(np.float64)

            tau = x86_ref["autoencoder_seeds"][str(s)]["ae_threshold_q01"]
            decisions = (scores > tau).astype(int)
            or_dec = ((if_decisions | decisions) > 0).astype(int)
            and_dec = ((if_decisions & decisions) > 0).astype(int)

            ae_results[str(s)] = {
                "score_semantics": "PER_SAMPLE_RECONSTRUCTION_MSE_115",
                "checkpoint_sha256": validator.compute_sha256(ckpt_path),
                "ae_scores": scores.tolist(),
                "ae_threshold_q01": tau,
                "ae_decisions": decisions.tolist(),
                "or_decisions": or_dec.tolist(),
                "and_decisions": and_dec.tolist(),
            }
        except FrozenArtifactIncompatibleError as err:
            print(f"FAILED: {err}", file=sys.stderr)
            return 5

    arm64_outputs = {
        "fixture_provenance": {
            "device": "Danmini_Doorbell",
            "source_partition": "BENIGN_VALIDATION",
            "row_count": len(raw_features),
            "feature_count": 115,
            "final_test_rows_accessed": 0,
        },
        "preprocessed_features": X_scaled.tolist(),
        "isolation_forest": {
            "score_semantics": "NEGATIVE_SCORE_SAMPLES",
            "if_scores": if_scores.tolist(),
            "if_threshold_q01": if_tau,
            "if_decisions": if_decisions.tolist(),
        },
        "autoencoder_seeds": ae_results,
        "captured_load_warnings": validator.captured_warnings,
    }

    # 5. Pass A Evaluation
    print("Evaluating Pass A descriptive deltas...")
    try:
        pass_a_metrics = validator.evaluate_pass_a(arm64_outputs, x86_ref)
    except ValueError as err:
        print(f"FAILED PASS A EVALUATION: {err}", file=sys.stderr)
        return 6

    print(f"Overall Classification: {pass_a_metrics.overall_classification}")
    print(f"Is bit-exact: {pass_a_metrics.is_bit_exact}")

    for nc in pass_a_metrics.numeric_comparisons:
        print(f"  Numeric {nc.name}: max_abs={nc.max_abs_delta:.2e}, exact={nc.exact_matches}/{nc.count}")
    for dc in pass_a_metrics.decision_comparisons:
        print(f"  Decision {dc.name}: mismatches={dc.mismatch_count}/{dc.count}")

    if pass_a_metrics.captured_warnings:
        print(f"Captured warnings during load ({len(pass_a_metrics.captured_warnings)}):")
        for w in pass_a_metrics.captured_warnings:
            print(f"  - {w}")

    # If formal, persist raw outputs, derived comparison, and manifest
    if is_formal and attempt_dir is not None:
        raw_out_file = attempt_dir / "raw" / "arm64_outputs.json"
        with open(raw_out_file, "w", encoding="utf-8") as f:
            json.dump(arm64_outputs, f, indent=2)
        raw_out_sha = compute_file_sha256(raw_out_file)

        derived_comp = {
            "overall_classification": pass_a_metrics.overall_classification,
            "is_bit_exact": pass_a_metrics.is_bit_exact,
            "final_test_rows_accessed": 0,
            "numeric_comparisons": [asdict(nc) for nc in pass_a_metrics.numeric_comparisons],
            "decision_comparisons": [asdict(dc) for dc in pass_a_metrics.decision_comparisons],
            "captured_warnings": pass_a_metrics.captured_warnings,
        }
        derived_comp_file = attempt_dir / "derived" / "pass_a_comparison.json"
        with open(derived_comp_file, "w", encoding="utf-8") as f:
            json.dump(derived_comp, f, indent=2)
        derived_comp_sha = compute_file_sha256(derived_comp_file)

        preflight_sha = compute_file_sha256(attempt_dir / "preflight" / "preflight-audit.json")

        attempt_manifest = {
            "manifest_id": f"MANIFEST-{validator.FORMAL_EXPERIMENT_ID}-{validator.FORMAL_ATTEMPT_ID}",
            "experiment_id": validator.FORMAL_EXPERIMENT_ID,
            "attempt_id": validator.FORMAL_ATTEMPT_ID,
            "classification": pass_a_metrics.overall_classification,
            "evidence_files": {
                "preflight_audit_sha256": preflight_sha,
                "raw_outputs_sha256": raw_out_sha,
                "pass_a_comparison_sha256": derived_comp_sha,
            },
            "source_provenance": preflight_audit["governed_checksums"],
            "governed_seeds": preflight_audit["governed_seeds"],
            "final_test_rows_accessed": 0,
        }
        attempt_manifest_file = attempt_dir / "derived" / "attempt-manifest.json"
        with open(attempt_manifest_file, "w", encoding="utf-8") as f:
            json.dump(attempt_manifest, f, indent=2)

        print(f"Formal attempt evidence persisted at {attempt_dir}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
