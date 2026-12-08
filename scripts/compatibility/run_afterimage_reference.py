"""True Upstream Reference Oracle Harness for B6-B1 AfterImage Parity.

Executes exact upstream AfterImage.py (pinned commit 28a654b5, SHA256: baff6a4e...)
on deterministic single-event packet streams and produces immutable golden vector fixtures.

Usage:
    python scripts/compatibility/run_afterimage_reference.py
"""

from __future__ import annotations

import json
from pathlib import Path
import sys

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import numpy as np

# NumPy 2.0 compatibility shim for upstream AfterImage.py without mutating the exact upstream file
if not hasattr(np, "Inf"):
    np.Inf = np.inf
if not hasattr(np, "na"):
    np.na = np.nan

from tests.reference.AfterImage import incStat, incStat_cov, incStatDB


def generate_golden_vectors() -> dict:
    """Generate comprehensive golden test cases from exact upstream AfterImage implementation."""
    test_cases = []

    # -----------------------------------------------------------------------
    # Case 1: 1D Basic Stream (single lambda, multiple timestamps)
    # -----------------------------------------------------------------------
    for lam in [5.0, 3.0, 1.0, 0.1, 0.01]:
        stat = incStat(Lambda=lam, ID="stream_1", init_time=0.0, isTypeDiff=False)
        obs_sequence = [
            (100.0, 1.0),
            (150.0, 1.5),
            (200.0, 2.0),
            (250.0, 3.0),
            (300.0, 3.0),   # Equal timestamp delta (dt=0)
            (280.0, 2.8),   # Negative timestamp delta (dt < 0)
            (120.0, 5.0),   # Positive timestamp delta
        ]
        event_history = []
        for val, t in obs_sequence:
            stat.insert(val, t)
            event_history.append({
                "stream_id": "stream_1",
                "val": val,
                "timestamp": t,
                "weight": stat.weight(),
                "mean": stat.mean(),
                "var": stat.var(),
                "std": stat.std(),
            })
        test_cases.append({
            "case_id": f"1D_basic_lambda_{lam}",
            "type": "1D_standard",
            "lambda": lam,
            "is_type_diff": False,
            "events": event_history,
        })

    # -----------------------------------------------------------------------
    # Case 2: 1D Jitter Stream (isTypeDiff = True)
    # -----------------------------------------------------------------------
    for lam in [5.0, 1.0, 0.01]:
        stat_jit = incStat(Lambda=lam, ID="stream_jit", init_time=0.0, isTypeDiff=True)
        obs_sequence = [
            (0.0, 1.0),
            (0.0, 1.2),
            (0.0, 1.5),
            (0.0, 1.5),   # Equal timestamp (dt=0)
            (0.0, 1.4),   # Negative delta
            (0.0, 2.0),   # Positive delta
        ]
        event_history = []
        for val, t in obs_sequence:
            stat_jit.insert(val, t)
            event_history.append({
                "stream_id": "stream_jit",
                "val": val,
                "timestamp": t,
                "weight": stat_jit.weight(),
                "mean": stat_jit.mean(),
                "var": stat_jit.var(),
                "std": stat_jit.std(),
            })
        test_cases.append({
            "case_id": f"1D_jitter_lambda_{lam}",
            "type": "1D_jitter",
            "lambda": lam,
            "is_type_diff": True,
            "events": event_history,
        })

    # -----------------------------------------------------------------------
    # Case 3: 2D Event-Driven Covariance Interleaved Stream (A & B events)
    # -----------------------------------------------------------------------
    for lam in [5.0, 1.0, 0.01]:
        db = incStatDB(default_lambda=lam)
        # Register covariance link between A and B
        db.register_cov("src_A", "src_B", Lambda=lam, init_time=0.0)

        # Single-event stream sequence: interleaved A and B events
        event_stream = [
            ("src_A", 10.0, 1.0),
            ("src_B", 100.0, 1.0),   # B at same timestamp t=1.0
            ("src_A", 20.0, 2.0),
            ("src_B", 200.0, 2.0),   # B at t=2.0
            ("src_B", 250.0, 2.5),   # B-only burst event
            ("src_A", 15.0, 3.0),
            ("src_A", 30.0, 3.0),   # A-only burst event at same timestamp
            ("src_B", 300.0, 4.0),
            ("src_A", 5.0, 5.0),
        ]
        event_history = []
        for sid, val, t in event_stream:
            db.update(sid, t, val, Lambda=lam)

            # Retrieve internal incStat objects
            stat_A = db.HT[f"src_A_{lam}"]
            stat_B = db.HT[f"src_B_{lam}"]
            cov_stat = stat_A.covs[0]

            event_history.append({
                "stream_id": sid,
                "val": val,
                "timestamp": t,
                "weight_A": stat_A.weight(),
                "mean_A": stat_A.mean(),
                "var_A": stat_A.var(),
                "std_A": stat_A.std(),
                "weight_B": stat_B.weight(),
                "mean_B": stat_B.mean(),
                "var_B": stat_B.var(),
                "std_B": stat_B.std(),
                "CF3": cov_stat.CF3,
                "w3": cov_stat.w3,
                "last_res_A": cov_stat.lastRes[0],
                "last_res_B": cov_stat.lastRes[1],
                "cov": cov_stat.cov(),
                "pcc": cov_stat.pcc(),
                "radius": stat_A.radius([stat_B]),
                "magnitude": stat_A.magnitude([stat_B]),
            })
        test_cases.append({
            "case_id": f"2D_event_driven_cov_lambda_{lam}",
            "type": "2D_event_driven",
            "lambda": lam,
            "events": event_history,
        })

    # -----------------------------------------------------------------------
    # Case 4: Asymmetric Stream Bursts (A-heavy then B-heavy)
    # -----------------------------------------------------------------------
    db_asym = incStatDB(default_lambda=1.0)
    db_asym.register_cov("asym_A", "asym_B", Lambda=1.0, init_time=0.0)

    asym_sequence = [
        ("asym_A", 50.0, 1.0),
        ("asym_A", 60.0, 1.5),
        ("asym_A", 70.0, 2.0),
        ("asym_B", 500.0, 2.5),
        ("asym_B", 600.0, 3.0),
        ("asym_A", 80.0, 4.0),
    ]
    asym_history = []
    for sid, val, t in asym_sequence:
        db_asym.update(sid, t, val, Lambda=1.0)
        stat_A = db_asym.HT["asym_A_1.0"]
        stat_B = db_asym.HT["asym_B_1.0"]
        cov_stat = stat_A.covs[0]
        asym_history.append({
            "stream_id": sid,
            "val": val,
            "timestamp": t,
            "weight_A": stat_A.weight(),
            "mean_A": stat_A.mean(),
            "var_A": stat_A.var(),
            "std_A": stat_A.std(),
            "weight_B": stat_B.weight(),
            "mean_B": stat_B.mean(),
            "var_B": stat_B.var(),
            "std_B": stat_B.std(),
            "CF3": cov_stat.CF3,
            "w3": cov_stat.w3,
            "cov": cov_stat.cov(),
            "pcc": cov_stat.pcc(),
            "radius": stat_A.radius([stat_B]),
            "magnitude": stat_A.magnitude([stat_B]),
        })
    test_cases.append({
        "case_id": "2D_asymmetric_bursts",
        "type": "2D_asymmetric",
        "lambda": 1.0,
        "events": asym_history,
    })

    return {
        "metadata": {
            "reference_repository": "ymirsky/Kitsune-py",
            "reference_commit_AfterImage": "28a654b5813936380d264c0934136efda672174a",
            "raw_upstream_bytes_sha256": "baff6a4e490ced5c56eafdba49421b46040f9fb1b3bf268a5030aeb5cefc3836",
            "local_reference_file_sha256": "2046762b3db4abe92bcb792be78a5a2c30e086fddb0ba9687feb550f01738c42",
            "exact_byte_match": False,
            "semantic_source_match": True,
            "event_model": "TRUE_UPSTREAM_SINGLE_EVENT",
            "test_case_count": len(test_cases),
        },
        "test_cases": test_cases,
    }


def main():
    fixture_dir = REPO_ROOT / "tests" / "fixtures" / "b6b1"
    fixture_dir.mkdir(parents=True, exist_ok=True)
    out_file = fixture_dir / "golden_vectors.json"

    data = generate_golden_vectors()
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    total_events = sum(len(c["events"]) for c in data["test_cases"])
    print(f"True upstream golden vectors written to: {out_file}")
    print(f"Test cases: {data['metadata']['test_case_count']}, Total single-event states: {total_events}")


if __name__ == "__main__":
    main()
