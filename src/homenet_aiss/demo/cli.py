"""CLI entry point for HomeNet-AiSS offline capstone decision demonstration runtime."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.data.schema_verifier import SchemaVerifier
from homenet_aiss.demo.artifact_resolver import (
    ArtifactResolver,
    GOVERNED_AE_SEEDS,
    GOVERNED_DEVICES,
)
from homenet_aiss.demo.engine import OfflineDecisionEngine


def load_input_data(input_path: Path) -> pd.DataFrame:
    """Loads and validates raw input data from CSV or NPZ fixture fail-closed."""
    if not input_path.is_file():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    suffix = input_path.suffix.lower()
    if suffix == ".csv":
        df = pd.read_csv(input_path)
        if len(df) == 0:
            raise ValueError(f"Input CSV '{input_path.name}' contains 0 rows.")
        cols = list(df.columns)
        valid, err = SchemaVerifier.validate_columns(cols)
        if not valid:
            missing = [c for c in GovernedContractLoader.FROZEN_115_FEATURE_NAMES if c not in cols]
            unexpected = [c for c in cols if c not in GovernedContractLoader.FROZEN_115_FEATURE_NAMES]
            details: list[str] = []
            if missing:
                details.append(f"missing {len(missing)} features (e.g. {missing[:3]})")
            if unexpected:
                details.append(f"unexpected {len(unexpected)} features (e.g. {unexpected[:3]})")
            if not missing and not unexpected and cols != GovernedContractLoader.FROZEN_115_FEATURE_NAMES:
                details.append("column ordering does not match canonical 115-feature order")
            detail_msg = f" ({'; '.join(details)})" if details else ""
            raise ValueError(f"Input CSV schema error: {err}{detail_msg}")
    elif suffix == ".npz":
        data = np.load(input_path)
        keys = list(data.keys())
        if "features" in data and "X_raw" in data:
            arr = data["features"]
        elif "features" in data:
            arr = data["features"]
        elif "X_raw" in data:
            arr = data["X_raw"]
        else:
            raise ValueError(
                f"NPZ archive '{input_path.name}' must contain 'features' or 'X_raw' array. Found keys: {keys}"
            )

        if not np.issubdtype(arr.dtype, np.number):
            raise ValueError(f"Input NPZ array must have numeric dtype, got non-numeric dtype '{arr.dtype}'")

        if arr.ndim == 1:
            arr = arr.reshape(1, -1)
        elif arr.ndim != 2:
            raise ValueError(f"Input NPZ array must be 1D or 2D, got {arr.ndim}D array")

        if arr.shape[1] != 115:
            raise ValueError(f"Expected 115 features in NPZ array, got shape {arr.shape}")

        if arr.shape[0] == 0:
            raise ValueError(f"Input NPZ '{input_path.name}' contains 0 rows.")

        # Note: raw ndarray input follows the canonical feature order by explicit caller contract.
        df = pd.DataFrame(arr, columns=GovernedContractLoader.FROZEN_115_FEATURE_NAMES)
    else:
        raise ValueError(f"Unsupported file format '{suffix}'. Expected .csv or .npz")

    return df


def format_single_record(rec: dict[str, Any]) -> str:
    """Formats one decision record for terminal display."""
    lines: list[str] = []
    lines.append(f"Row {rec['row_index']} Decision Record:")
    lines.append("-" * 60)

    # Detectors
    if_res = rec["detector_results"]["isolation_forest"]
    if_stat = "ANOMALY (1)" if if_res["anomaly_decision"] == 1 else "NORMAL (0)"
    lines.append(
        f"  Isolation Forest   : Score = {if_res['score']:.6f} | Threshold = {if_res['threshold']:.6f} -> {if_stat}"
    )

    ae_res = rec["detector_results"]["autoencoder"]
    ae_stat = "ANOMALY (1)" if ae_res["anomaly_decision"] == 1 else "NORMAL (0)"
    lines.append(
        f"  Autoencoder (s={ae_res['seed']}) : Score = {ae_res['score']:.6f} | Threshold = {ae_res['threshold']:.6f} -> {ae_stat}"
    )

    c_res = rec["detector_results"]["detector_consensus"]
    c_stat = "AGREEMENT (C=1)" if c_res["c"] == 1 else "DISAGREEMENT (C=0)"
    lines.append(f"  Detector Agreement : {c_stat}")

    # Context
    ctx = rec["context"]
    preset_str = f" [{ctx['preset']}]" if ctx.get("preset") else ""
    lines.append(
        f"  Context State      : V={ctx['vulnerability_score_v']}, D={ctx['device_criticality_d']} (Composite Risk R={ctx['composite_risk_r']}){preset_str}"
    )

    # Policies
    lines.append("  Policy Actions:")
    p = rec["policy_decisions"]
    lines.append(f"    - P0 (Anomaly-Only Baseline)      : {p['P0']}")
    lines.append(f"    - P1 (Contextual Baseline)        : {p['P1']}")
    lines.append(f"    - P2 (Consensus-Gated Contextual) : {p['P2']}")

    lines.append(f"  Selected Policy Action : {rec['final_action']}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="HomeNet-AiSS Offline Capstone Decision Demonstration Runtime",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Evaluate Danmini Doorbell with default CTX_LOW on a sample CSV:
  python -m homenet_aiss.demo --device Danmini_Doorbell --input fixtures/demo/danmini_validation_sample_10.csv

  # Evaluate with CTX_HIGH context preset and save JSON:
  python -m homenet_aiss.demo --device Danmini_Doorbell --input fixtures/demo/danmini_validation_sample_10.csv --context-preset CTX_HIGH --output-json output.json

  # Evaluate specific policy P2 with custom binary V and D indicators:
  python -m homenet_aiss.demo --device Danmini_Doorbell --input fixtures/demo/danmini_validation_sample_10.csv -v 1 -d 0 --policy P2
        """,
    )

    parser.add_argument(
        "--device",
        type=str,
        default="Danmini_Doorbell",
        choices=GOVERNED_DEVICES,
        help="Governed IoT device name (default: Danmini_Doorbell).",
    )
    parser.add_argument(
        "--input",
        "-i",
        type=str,
        required=True,
        help="Path to input CSV or NPZ file containing 115-feature vectors.",
    )
    parser.add_argument(
        "--ae-seed",
        type=int,
        default=42,
        choices=GOVERNED_AE_SEEDS,
        help="Autoencoder training seed (default: 42).",
    )
    parser.add_argument(
        "--context-preset",
        type=str,
        choices=["CTX_LOW", "CTX_HIGH"],
        default=None,
        help="Standard governed context regime preset (CTX_LOW: V=0,D=0; CTX_HIGH: V=1,D=1).",
    )
    parser.add_argument(
        "--vulnerability-context",
        "-v",
        type=int,
        default=0,
        choices=[0, 1],
        help="Binary vulnerability context indicator V (0 or 1, default: 0).",
    )
    parser.add_argument(
        "--device-criticality",
        "-d",
        type=int,
        default=0,
        choices=[0, 1],
        help="Binary device importance / criticality indicator D (0 or 1, default: 0).",
    )
    parser.add_argument(
        "--policy",
        "-p",
        type=str,
        default="all",
        choices=["P0", "P1", "P2", "all"],
        help="Policy to evaluate (default: all).",
    )
    parser.add_argument(
        "--row-index",
        type=int,
        default=None,
        help="Specific single row index to evaluate (default: evaluates from row 0 up to --limit).",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=10,
        help="Maximum rows to evaluate in batch replay (default: 10).",
    )
    parser.add_argument(
        "--output-json",
        "-o",
        type=str,
        default=None,
        help="Optional path to write structured JSON output record.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Verify input schema and load artifacts without executing evaluation.",
    )

    args = parser.parse_args(argv)

    # 1. Validate numerical limits
    if args.limit < 1:
        raise ValueError(f"--limit must be >= 1, got {args.limit}")
    if args.row_index is not None and args.row_index < 0:
        raise ValueError(f"--row-index must be >= 0, got {args.row_index}")

    # 2. Resolve context scores
    if args.context_preset == "CTX_LOW":
        v_score, d_score = 0, 0
    elif args.context_preset == "CTX_HIGH":
        v_score, d_score = 1, 1
    else:
        v_score = args.vulnerability_context
        d_score = args.device_criticality

    # 3. Resolve artifacts
    resolver = ArtifactResolver()
    artifacts = resolver.resolve_device(device_name=args.device, ae_seed=args.ae_seed)

    # 4. Load & validate input data
    input_path = Path(args.input)
    df_raw = load_input_data(input_path)

    if args.dry_run:
        print("=== HomeNet-AiSS Demo Preflight (Dry Run) ===")
        print(f"Device: {args.device}")
        print(f"AE Seed: {args.ae_seed}")
        print(
            f"Artifacts verified: Preprocessor, IF (tau={artifacts.if_threshold:.4f}), AE (tau={artifacts.ae_threshold:.4f})"
        )
        print(f"Input file verified: {input_path} ({len(df_raw)} rows, 115 features matching canonical schema)")
        print("Preflight Dry Run PASSED.")
        return 0

    # 5. Filter rows
    if args.row_index is not None:
        if args.row_index >= len(df_raw):
            raise IndexError(f"row-index {args.row_index} out of bounds for input with {len(df_raw)} rows")
        eval_df = df_raw.iloc[[args.row_index]].copy()
        row_offset = args.row_index
    else:
        eval_df = df_raw.iloc[: args.limit].copy()
        row_offset = 0

    # 6. Execute engine
    engine = OfflineDecisionEngine(artifacts=artifacts)
    records = engine.evaluate(
        raw_input=eval_df,
        v=v_score,
        d=d_score,
        policy=args.policy,
        context_preset=args.context_preset,
        row_offset=row_offset,
    )

    # 7. Display human-readable output
    print("=" * 60)
    print("HomeNet-AiSS Offline Decision Demonstration Runtime")
    print("Mode: OFFLINE_DEMO | Action Mode: SIMULATED_OFFLINE")
    print("=" * 60)
    print(f"Device: {args.device} | AE Seed: {args.ae_seed}")
    print(f"Evaluated Rows: {len(records)} from {input_path.name}")
    print("=" * 60)

    for rec in records:
        print(format_single_record(rec))
        print("=" * 60)

    # Action Summary
    if len(records) > 1:
        p2_actions = [r["policy_decisions"]["P2"] for r in records]
        agreements = sum(1 for r in records if r["detector_results"]["detector_consensus"]["c"] == 1)
        print("Batch Evaluation Summary:")
        print(f"  Total Processed : {len(records)}")
        print(f"  Model Agreements (C=1) : {agreements} / {len(records)}")
        print("  P2 Action Counts:")
        for act in ["MONITOR", "RATE_LIMIT", "BLOCK_CONTAIN"]:
            count = p2_actions.count(act)
            print(f"    - {act:<13}: {count}")
        print("=" * 60)

    # 8. Write output JSON if requested
    if args.output_json:
        out_p = Path(args.output_json)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        with open(out_p, "w", encoding="utf-8") as f:
            json.dump(records, f, indent=2)
        print(f"Structured decision records saved to: {out_p}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
