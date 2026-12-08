"""
tests/test_rq4_analysis.py
Unit and regression tests for primary RQ4 dataset analysis script (scripts/research/analyze_rq4_primary.py).
"""

from __future__ import annotations

import csv
import json
import hashlib
import sys
import subprocess
from pathlib import Path
import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.research.analyze_rq4_primary import (
    analyze_rq4,
    GOVERNED_DEVICES,
    LOAD_GRID,
    LOAD_IDS,
    EXPECTED_CONDITION_COUNT,
    compute_descriptive_stats,
)


def test_compute_descriptive_stats():
    vals = [10.0, 20.0, 30.0, 40.0, 50.0]
    res = compute_descriptive_stats(vals)
    assert res["mean"] == 30.0
    assert res["median"] == 30.0
    assert res["min"] == 10.0
    assert res["max"] == 50.0
    assert abs(res["std"] - 15.8113883) < 1e-4


def test_analyze_rq4_execution_and_schema_counts(tmp_path):
    payload = analyze_rq4(REPO_ROOT, output_dir=tmp_path)
    assert payload["analysis_meta"]["total_conditions"] == EXPECTED_CONDITION_COUNT
    assert payload["analysis_meta"]["governed_devices_count"] == 9
    assert payload["analysis_meta"]["load_points_count"] == 8
    assert payload["analysis_meta"]["repetitions_count"] == 5

    # Keep generated outputs separate from the frozen research record.
    analysis_dir = tmp_path

    # Condition metrics CSV: 1 header + 360 rows
    cond_csv = analysis_dir / "attempt_004-condition-metrics.csv"
    with open(cond_csv, "r", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    assert len(rows) == 361

    # Device summary CSV: 1 header + 72 rows (9 devices x 8 loads)
    dev_csv = analysis_dir / "attempt_004-device-load-summary.csv"
    with open(dev_csv, "r", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    assert len(rows) == 73

    # Equal-device macro CSV: 1 header + 8 rows
    macro_csv = analysis_dir / "attempt_004-equal-device-macro.csv"
    with open(macro_csv, "r", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    assert len(rows) == 9

    # Saturation brackets CSV: 1 header + 9 rows
    sat_csv = analysis_dir / "attempt_004-saturation-brackets.csv"
    with open(sat_csv, "r", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    assert len(rows) == 10


def test_saturation_bracket_direct_descriptive_evidence():
    """Verifies that saturation bracket records direct empirical evidence across the tested grid."""
    sat_csv = REPO_ROOT / "research/results/rq4/analysis/attempt_004-saturation-brackets.csv"
    with open(sat_csv, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        sat_rows = list(reader)

    assert len(sat_rows) == 9
    for r in sat_rows:
        # All devices transition between tested 50 and 60 rec/s
        assert r["transition_bracket"] == "50–60 rec/s"
        assert float(r["highest_tested_unsaturated_load"]) == 50.0
        assert float(r["lowest_tested_saturated_load"]) == 60.0
        assert r["classification_basis"] == "DIRECT_DESCRIPTIVE_EVIDENCE_ACROSS_TESTED_LOAD_GRID"
        assert r["governance_status"] == "HUMAN_REVIEWED_DESCRIPTIVE_TRANSITION_BRACKET"
        assert "completion=" in r["evidence_at_50_recs"]
        assert "drop=0.0%" in r["evidence_at_50_recs"]
        assert "backlog=" in r["evidence_at_60_recs"]
        assert "drain=" in r["evidence_at_60_recs"]
        assert r["drop_onset_load"] == "200 rec/s"


def test_equal_device_macro_ordering_and_monotonicity():
    """Verifies that equal-device macro properly averages device means."""
    macro_csv = REPO_ROOT / "research/results/rq4/analysis/attempt_004-equal-device-macro.csv"
    with open(macro_csv, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        macro_rows = list(reader)

    assert len(macro_rows) == 8
    target_rates = [float(r["target_offered_rate"]) for r in macro_rows]
    assert target_rates == [1.0, 20.0, 40.0, 50.0, 60.0, 80.0, 100.0, 200.0]

    # Rates 1, 20, 40, 50 sustain completion equal to offered rate
    for i in range(4):
        offered = float(macro_rows[i]["target_offered_rate"])
        comp = float(macro_rows[i]["macro_completion_rate_mean"])
        assert abs(offered - comp) < 0.1
        assert float(macro_rows[i]["macro_drop_rate_mean"]) == 0.0

    # Rates 60, 80, 100, 200 plateau around 57.2 - 57.8 rec/s
    for i in range(4, 8):
        comp = float(macro_rows[i]["macro_completion_rate_mean"])
        assert 56.0 <= comp <= 59.0


def test_analysis_determinism_and_hash_identity(tmp_path):
    """Verifies that repeated execution of analyze_rq4 produces bit-exact identical outputs."""
    analysis_dir = tmp_path
    target_files = [
        "attempt_004-condition-metrics.csv",
        "attempt_004-device-load-summary.csv",
        "attempt_004-equal-device-macro.csv",
        "attempt_004-saturation-brackets.csv",
        "figures/fig_rq4_01_completion_vs_offered.csv",
        "figures/fig_rq4_02_queue_wait_p99.csv",
        "figures/fig_rq4_03_input_record_drop_rate.csv",
        "figures/fig_rq4_04_worker_cpu_mean.csv",
        "figures/fig_rq4_05_worker_rss.csv",
        "figures/fig_rq4_06_macro_envelope.csv",
    ]

    hashes_run1 = {}
    analyze_rq4(REPO_ROOT, output_dir=analysis_dir)
    for fname in target_files:
        hashes_run1[fname] = hashlib.sha256((analysis_dir / fname).read_bytes()).hexdigest()

    hashes_run2 = {}
    analyze_rq4(REPO_ROOT, output_dir=analysis_dir)
    for fname in target_files:
        hashes_run2[fname] = hashlib.sha256((analysis_dir / fname).read_bytes()).hexdigest()

    assert hashes_run1 == hashes_run2


def test_analysis_provenance_and_git_commit_resolution():
    """Verifies that analysis_code_git_sha resolves in git and is distinct from evidence_commit_sha."""
    prov_path = REPO_ROOT / "research/results/rq4/analysis/analysis_provenance.json"
    prov = json.loads(prov_path.read_text(encoding="utf-8"))

    analysis_sha = prov["analysis_code_git_sha"]
    evidence_sha = prov["evidence_commit_sha"]
    runner_sha = prov["execution_runner_git_sha"]

    assert len(analysis_sha) == 40
    assert len(evidence_sha) == 40
    assert len(runner_sha) == 40

    # The three identities must be distinct
    assert analysis_sha != evidence_sha
    assert analysis_sha != runner_sha
    assert evidence_sha != runner_sha

    # Verify that analysis_code_git_sha resolves as a commit in git
    res = subprocess.run(["git", "cat-file", "-t", analysis_sha], cwd=REPO_ROOT, capture_output=True, text=True)
    assert res.returncode == 0
    assert res.stdout.strip() == "commit"

    # Verify that the commit contains scripts/research/analyze_rq4_primary.py
    res_show = subprocess.run(["git", "show", "--stat", analysis_sha], cwd=REPO_ROOT, capture_output=True, text=True)
    assert "scripts/research/analyze_rq4_primary.py" in res_show.stdout


def test_finding_freeze_record_integrity():
    """Verifies that finding freeze record declares no predefined numeric thresholds and reflects frozen contract."""
    finding_path = REPO_ROOT / "research/findings/rq4/RQ4-FINDING-FREEZE-20260820-001.json"
    assert finding_path.exists()
    finding = json.loads(finding_path.read_text(encoding="utf-8"))

    assert finding["finding_status"] == "HUMAN_REVIEWED_AND_FROZEN"
    assert finding["saturation_transition_bracket"] == "50_TO_60_REC_PER_SEC"
    assert finding["classification_basis"] == "DIRECT_DESCRIPTIVE_EVIDENCE_ACROSS_TESTED_LOAD_GRID"
    assert finding["predefined_numeric_saturation_threshold"] is None
    assert finding["post_hoc_threshold_used_for_hypothesis_test"] is False
    assert finding["hypothesis_disposition"]["disposition"] == "H5_NOT_FORMALLY_TESTABLE_AGAINST_PREDEFINED_ACCEPTABILITY_THRESHOLD"
    assert finding["governed_devices_count"] == 9
