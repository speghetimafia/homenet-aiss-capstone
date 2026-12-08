"""Deterministic analysis script for RQ1 integrated detection and resource findings.

Computes hierarchical aggregation, consistent per-observation throughput,
and algorithmic multi-objective Pareto dominance across batch sizes.
"""

from __future__ import annotations

import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd


def compute_integrated_results(repo_root: Path | None = None) -> None:
    if repo_root is None:
        repo_root = Path(__file__).resolve().parents[2]

    raw_csv = repo_root / "experiments" / "track_a_resource" / "HN-AISS-R1-RES-X86-20260817-001" / "attempt_001" / "raw" / "raw_telemetry.csv"
    results_dir = repo_root / "research" / "results"
    results_dir.mkdir(parents=True, exist_ok=True)

    print(f"Loading raw telemetry from {raw_csv}...")
    df = pd.read_csv(raw_csv)
    print(f"Loaded {len(df)} observations.")

    # 1. Compute per-observation pipeline latencies and per-observation throughputs consistently
    # Pipeline latencies
    df["dt_pipe_if_us"] = df["dt_preproc_us"] + df["dt_if_us"]
    df["dt_pipe_ae_us"] = df["dt_preproc_us"] + df["dt_ae_us"]
    df["dt_combined_det_us"] = df["dt_if_us"] + df["dt_ae_us"] + df["dt_decision_us"]

    # Consistent per-observation throughputs (vectors per second = batch_size / (dt_us / 1e6))
    df["throughput_if_vec_per_sec"] = df["batch_size"] / (df["dt_pipe_if_us"] / 1e6)
    df["throughput_ae_vec_per_sec"] = df["batch_size"] / (df["dt_pipe_ae_us"] / 1e6)
    df["throughput_combined_vec_per_sec"] = df["batch_size"] / (df["dt_full_us"] / 1e6)

    # 2. Hierarchical Aggregation
    # Level 1: Mean per configuration (device, ae_seed, batch_size, replicate) across the 1000 observations
    config_level = df.groupby(["device", "ae_seed", "batch_size", "replicate"])[
        [
            "dt_preproc_us",
            "dt_if_us",
            "dt_ae_us",
            "dt_decision_us",
            "dt_combined_det_us",
            "dt_pipe_if_us",
            "dt_pipe_ae_us",
            "dt_full_us",
            "throughput_if_vec_per_sec",
            "throughput_ae_vec_per_sec",
            "throughput_combined_vec_per_sec",
            "rss_mb",
            "system_ram_used_mb",
            "swap_used_mb",
            "process_cpu_percent",
            "system_cpu_percent",
        ]
    ].mean().reset_index()

    # Level 2: Mean across the 5 replicates -> yields 45 (device, seed) performance points per batch size
    dev_seed_batch = config_level.groupby(["device", "ae_seed", "batch_size"])[
        [
            "dt_preproc_us",
            "dt_if_us",
            "dt_ae_us",
            "dt_decision_us",
            "dt_combined_det_us",
            "dt_pipe_if_us",
            "dt_pipe_ae_us",
            "dt_full_us",
            "throughput_if_vec_per_sec",
            "throughput_ae_vec_per_sec",
            "throughput_combined_vec_per_sec",
            "rss_mb",
            "system_ram_used_mb",
            "swap_used_mb",
            "process_cpu_percent",
            "system_cpu_percent",
        ]
    ].mean().reset_index()

    # Level 3: Summary table across the 45 device*seed evaluations per batch size
    macro_summary = []
    for b in [1, 16, 64, 256, 1024]:
        sub = dev_seed_batch[dev_seed_batch["batch_size"] == b]
        macro_summary.append({
            "batch_size": b,
            "dt_preproc_mean_us": sub["dt_preproc_us"].mean(),
            "dt_preproc_std_us": sub["dt_preproc_us"].std(ddof=1),
            "dt_preproc_per_vector_us": sub["dt_preproc_us"].mean() / b,
            "dt_if_mean_us": sub["dt_if_us"].mean(),
            "dt_if_std_us": sub["dt_if_us"].std(ddof=1),
            "dt_if_per_vector_us": sub["dt_if_us"].mean() / b,
            "dt_ae_mean_us": sub["dt_ae_us"].mean(),
            "dt_ae_std_us": sub["dt_ae_us"].std(ddof=1),
            "dt_ae_per_vector_us": sub["dt_ae_us"].mean() / b,
            "dt_decision_mean_us": sub["dt_decision_us"].mean(),
            "dt_decision_std_us": sub["dt_decision_us"].std(ddof=1),
            "dt_combined_det_mean_us": sub["dt_combined_det_us"].mean(),
            "dt_combined_det_std_us": sub["dt_combined_det_us"].std(ddof=1),
            "dt_combined_det_per_vector_us": sub["dt_combined_det_us"].mean() / b,
            "dt_pipe_if_mean_us": sub["dt_pipe_if_us"].mean(),
            "dt_pipe_if_std_us": sub["dt_pipe_if_us"].std(ddof=1),
            "dt_pipe_if_per_vector_us": sub["dt_pipe_if_us"].mean() / b,
            "dt_pipe_ae_mean_us": sub["dt_pipe_ae_us"].mean(),
            "dt_pipe_ae_std_us": sub["dt_pipe_ae_us"].std(ddof=1),
            "dt_pipe_ae_per_vector_us": sub["dt_pipe_ae_us"].mean() / b,
            "dt_pipe_full_mean_us": sub["dt_full_us"].mean(),
            "dt_pipe_full_std_us": sub["dt_full_us"].std(ddof=1),
            "dt_pipe_full_per_vector_us": sub["dt_full_us"].mean() / b,
            "throughput_if_only_mean_vec_per_sec": sub["throughput_if_vec_per_sec"].mean(),
            "throughput_if_only_std_vec_per_sec": sub["throughput_if_vec_per_sec"].std(ddof=1),
            "throughput_ae_only_mean_vec_per_sec": sub["throughput_ae_vec_per_sec"].mean(),
            "throughput_ae_only_std_vec_per_sec": sub["throughput_ae_vec_per_sec"].std(ddof=1),
            "combined_pipeline_throughput_mean_vectors_per_sec": sub["throughput_combined_vec_per_sec"].mean(),
            "combined_pipeline_throughput_std_vectors_per_sec": sub["throughput_combined_vec_per_sec"].std(ddof=1),
            "process_level_pipeline_rss_mean_mb": sub["rss_mb"].mean(),
        })

    macro_df = pd.DataFrame(macro_summary)
    macro_csv_p = results_dir / "rq1-resource-summary.csv"
    macro_df.to_csv(macro_csv_p, index=False)
    print(f"Saved {macro_csv_p}")

    # 3. Mechanically compute Pareto Dominance per Batch Size
    # Policies:
    # IF: Macro-F1 = 0.283235, FPR = 0.0088, latency = dt_pipe_if_us, throughput = throughput_if_vec_per_sec
    # AE: Macro-F1 = 0.816423, FPR = 0.0097, latency = dt_pipe_ae_us, throughput = throughput_ae_vec_per_sec
    # OR: Macro-F1 = 0.816374, FPR = 0.0162, latency = dt_full_us, throughput = throughput_combined_vec_per_sec
    # AND: Macro-F1 = 0.283247, FPR = 0.0023, latency = dt_full_us, throughput = throughput_combined_vec_per_sec

    # Coordinates:
    # f1: higher better
    # fpr: lower better
    # lat: lower better
    # tp: higher better

    pareto_records = []

    for b in [1, 16, 64, 256, 1024]:
        sub = dev_seed_batch[dev_seed_batch["batch_size"] == b]
        
        candidates = {
            "IF": {
                "policy": "IF",
                "computational_path": "IF_ONLY",
                "batch_size": b,
                "macro_f1_q01": 0.283235,
                "macro_f1_std": 0.000000,
                "macro_fpr_q01": 0.0088,
                "inference_latency_us": sub["dt_if_us"].mean(),
                "pipeline_latency_us": sub["dt_pipe_if_us"].mean(),
                "per_vector_pipeline_latency_us": sub["dt_pipe_if_us"].mean() / b,
                "throughput_vectors_per_sec": sub["throughput_if_vec_per_sec"].mean(),
            },
            "AE": {
                "policy": "AE",
                "computational_path": "AE_ONLY",
                "batch_size": b,
                "macro_f1_q01": 0.816423,
                "macro_f1_std": 0.010233,
                "macro_fpr_q01": 0.0097,
                "inference_latency_us": sub["dt_ae_us"].mean(),
                "pipeline_latency_us": sub["dt_pipe_ae_us"].mean(),
                "per_vector_pipeline_latency_us": sub["dt_pipe_ae_us"].mean() / b,
                "throughput_vectors_per_sec": sub["throughput_ae_vec_per_sec"].mean(),
            },
            "OR": {
                "policy": "OR",
                "computational_path": "COMBINED_IF_AE",
                "batch_size": b,
                "macro_f1_q01": 0.816374,
                "macro_f1_std": 0.010233,
                "macro_fpr_q01": 0.0162,
                "inference_latency_us": sub["dt_combined_det_us"].mean(),
                "pipeline_latency_us": sub["dt_full_us"].mean(),
                "per_vector_pipeline_latency_us": sub["dt_full_us"].mean() / b,
                "throughput_vectors_per_sec": sub["throughput_combined_vec_per_sec"].mean(),
            },
            "AND": {
                "policy": "AND",
                "computational_path": "COMBINED_IF_AE",
                "batch_size": b,
                "macro_f1_q01": 0.283247,
                "macro_f1_std": 0.000000,
                "macro_fpr_q01": 0.0023,
                "inference_latency_us": sub["dt_combined_det_us"].mean(),
                "pipeline_latency_us": sub["dt_full_us"].mean(),
                "per_vector_pipeline_latency_us": sub["dt_full_us"].mean() / b,
                "throughput_vectors_per_sec": sub["throughput_combined_vec_per_sec"].mean(),
            },
        }

        # Dominance function: A dominates B iff A is no worse on all 4 objectives and strictly better on at least one.
        def dominates(pA: dict, pB: dict) -> tuple[bool, str]:
            # A no worse than B:
            no_worse = (
                pA["macro_f1_q01"] >= pB["macro_f1_q01"]
                and pA["macro_fpr_q01"] <= pB["macro_fpr_q01"]
                and pA["pipeline_latency_us"] <= pB["pipeline_latency_us"]
                and pA["throughput_vectors_per_sec"] >= pB["throughput_vectors_per_sec"]
            )
            # A strictly better than B:
            strictly_better = (
                pA["macro_f1_q01"] > pB["macro_f1_q01"]
                or pA["macro_fpr_q01"] < pB["macro_fpr_q01"]
                or pA["pipeline_latency_us"] < pB["pipeline_latency_us"]
                or pA["throughput_vectors_per_sec"] > pB["throughput_vectors_per_sec"]
            )
            if no_worse and strictly_better:
                reasons = []
                if pA["macro_f1_q01"] > pB["macro_f1_q01"]:
                    reasons.append("higher_F1")
                if pA["macro_fpr_q01"] < pB["macro_fpr_q01"]:
                    reasons.append("lower_FPR")
                if pA["pipeline_latency_us"] < pB["pipeline_latency_us"]:
                    reasons.append("lower_latency")
                if pA["throughput_vectors_per_sec"] > pB["throughput_vectors_per_sec"]:
                    reasons.append("higher_throughput")
                return True, ";".join(reasons)
            return False, ""

        for name, cand in candidates.items():
            dominated_by_list = []
            dominates_list = []
            reasons_for_dominated = []

            for other_name, other_cand in candidates.items():
                if name == other_name:
                    continue
                is_dom, r = dominates(other_cand, cand)
                if is_dom:
                    dominated_by_list.append(other_name)
                    reasons_for_dominated.append(f"{other_name}_better_in_{r}")
                
                is_dom_other, r_other = dominates(cand, other_cand)
                if is_dom_other:
                    dominates_list.append(other_name)

            cand["is_pareto_optimal"] = (len(dominated_by_list) == 0)
            cand["dominated_by"] = ";".join(dominated_by_list) if dominated_by_list else "NONE"
            cand["dominates"] = ";".join(dominates_list) if dominates_list else "NONE"
            cand["dominance_reason"] = ";".join(reasons_for_dominated) if reasons_for_dominated else "NON_DOMINATED"
            
            pareto_records.append(cand)

    pareto_df = pd.DataFrame(pareto_records)
    pareto_csv_p = results_dir / "rq1-detection-resource-pareto.csv"
    pareto_df.to_csv(pareto_csv_p, index=False)
    print(f"Saved {pareto_csv_p}")
    print("\nPareto Analysis Table Preview:")
    print(pareto_df[["policy", "batch_size", "macro_f1_q01", "macro_fpr_q01", "pipeline_latency_us", "throughput_vectors_per_sec", "is_pareto_optimal", "dominated_by", "dominates"]])


if __name__ == "__main__":
    compute_integrated_results()
