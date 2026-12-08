"""Comprehensive unit, integration, safety, and fail-closed schema tests for HomeNet-AiSS demo runtime."""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pandas as pd
import pytest

from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.demo.artifact_resolver import (
    ArtifactResolver,
    GOVERNED_AE_SEEDS,
    GOVERNED_DEVICES,
)
from homenet_aiss.demo.cli import load_input_data, main
from homenet_aiss.demo.engine import OfflineDecisionEngine
from homenet_aiss.policies.evaluator import evaluate_p0, evaluate_p1, evaluate_p2


@pytest.fixture
def sample_csv_fixture() -> Path:
    p = Path("fixtures/demo/danmini_validation_sample_10.csv")
    if not p.is_file():
        pytest.skip("Sample CSV fixture not found")
    return p


@pytest.fixture
def danmini_artifacts():
    resolver = ArtifactResolver()
    return resolver.resolve_device("Danmini_Doorbell", ae_seed=42)


# ============================================================================
# 1. CONTEXT DOMAIN & VALIDATION
# ============================================================================


def test_engine_accepts_v0_d0(danmini_artifacts, sample_csv_fixture):
    df = pd.read_csv(sample_csv_fixture).iloc[:1]
    engine = OfflineDecisionEngine(artifacts=danmini_artifacts)
    res = engine.evaluate(df, v=0, d=0, context_preset="CTX_LOW")
    assert res[0]["context"]["composite_risk_r"] == 0
    assert res[0]["context"]["vulnerability_score_v"] == 0
    assert res[0]["context"]["device_criticality_d"] == 0


def test_engine_accepts_v1_d1(danmini_artifacts, sample_csv_fixture):
    df = pd.read_csv(sample_csv_fixture).iloc[:1]
    engine = OfflineDecisionEngine(artifacts=danmini_artifacts)
    res = engine.evaluate(df, v=1, d=1, context_preset="CTX_HIGH")
    assert res[0]["context"]["composite_risk_r"] == 2
    assert res[0]["context"]["vulnerability_score_v"] == 1
    assert res[0]["context"]["device_criticality_d"] == 1


def test_engine_accepts_v1_d0_and_v0_d1(danmini_artifacts, sample_csv_fixture):
    df = pd.read_csv(sample_csv_fixture).iloc[:1]
    engine = OfflineDecisionEngine(artifacts=danmini_artifacts)

    res_10 = engine.evaluate(df, v=1, d=0)
    assert res_10[0]["context"]["composite_risk_r"] == 1

    res_01 = engine.evaluate(df, v=0, d=1)
    assert res_01[0]["context"]["composite_risk_r"] == 1


def test_engine_rejects_v2(danmini_artifacts, sample_csv_fixture):
    df = pd.read_csv(sample_csv_fixture).iloc[:1]
    engine = OfflineDecisionEngine(artifacts=danmini_artifacts)
    with pytest.raises(ValueError, match="Vulnerability context V must be binary"):
        engine.evaluate(df, v=2, d=0)


def test_engine_rejects_d2(danmini_artifacts, sample_csv_fixture):
    df = pd.read_csv(sample_csv_fixture).iloc[:1]
    engine = OfflineDecisionEngine(artifacts=danmini_artifacts)
    with pytest.raises(ValueError, match="Device context D must be binary"):
        engine.evaluate(df, v=0, d=2)


def test_cli_parser_rejects_v2(sample_csv_fixture):
    with pytest.raises(SystemExit):
        main(["--device", "Danmini_Doorbell", "--input", str(sample_csv_fixture), "-v", "2"])


def test_cli_parser_rejects_d3(sample_csv_fixture):
    with pytest.raises(SystemExit):
        main(["--device", "Danmini_Doorbell", "--input", str(sample_csv_fixture), "-d", "3"])


# ============================================================================
# 2. FAIL-CLOSED CSV SCHEMA VALIDATION
# ============================================================================


def test_csv_exact_frozen_115_schema_passes(danmini_artifacts, sample_csv_fixture):
    df = pd.read_csv(sample_csv_fixture)
    engine = OfflineDecisionEngine(artifacts=danmini_artifacts)
    records = engine.evaluate(df, v=0, d=0)
    assert len(records) == 10


def test_csv_wrong_115_column_names_fails(danmini_artifacts):
    wrong_cols = [f"custom_feature_{i}" for i in range(115)]
    df = pd.DataFrame(np.zeros((2, 115)), columns=wrong_cols)
    engine = OfflineDecisionEngine(artifacts=danmini_artifacts)
    with pytest.raises(ValueError, match="schema mismatch"):
        engine.evaluate(df)


def test_csv_one_renamed_feature_fails(danmini_artifacts):
    cols = list(GovernedContractLoader.FROZEN_115_FEATURE_NAMES)
    cols[0] = "RENAMED_FIRST_FEATURE"
    df = pd.DataFrame(np.zeros((2, 115)), columns=cols)
    engine = OfflineDecisionEngine(artifacts=danmini_artifacts)
    with pytest.raises(ValueError, match="schema mismatch"):
        engine.evaluate(df)


def test_csv_missing_and_unexpected_feature_fails(danmini_artifacts):
    cols = list(GovernedContractLoader.FROZEN_115_FEATURE_NAMES[:-1]) + ["UNEXPECTED_EXTRA"]
    df = pd.DataFrame(np.zeros((2, 115)), columns=cols)
    engine = OfflineDecisionEngine(artifacts=danmini_artifacts)
    with pytest.raises(ValueError, match="schema mismatch"):
        engine.evaluate(df)


def test_csv_correct_features_wrong_order_fails(danmini_artifacts):
    cols = list(reversed(GovernedContractLoader.FROZEN_115_FEATURE_NAMES))
    df = pd.DataFrame(np.zeros((2, 115)), columns=cols)
    engine = OfflineDecisionEngine(artifacts=danmini_artifacts)
    with pytest.raises(ValueError, match="column ordering does not match"):
        engine.evaluate(df)


# ============================================================================
# 3. FAIL-CLOSED NPZ VALIDATION
# ============================================================================


def test_npz_features_key_passes(tmp_path):
    arr = np.zeros((3, 115), dtype=np.float64)
    npz_p = tmp_path / "valid_features.npz"
    np.savez(npz_p, features=arr)
    df = load_input_data(npz_p)
    assert len(df) == 3
    assert list(df.columns) == GovernedContractLoader.FROZEN_115_FEATURE_NAMES


def test_npz_x_raw_key_passes(tmp_path):
    arr = np.zeros((3, 115), dtype=np.float64)
    npz_p = tmp_path / "valid_x_raw.npz"
    np.savez(npz_p, X_raw=arr)
    df = load_input_data(npz_p)
    assert len(df) == 3


def test_npz_unknown_first_key_fails(tmp_path):
    arr = np.zeros((3, 115), dtype=np.float64)
    npz_p = tmp_path / "unknown_key.npz"
    np.savez(npz_p, random_array=arr)
    with pytest.raises(ValueError, match="must contain 'features' or 'X_raw'"):
        load_input_data(npz_p)


def test_npz_114_features_fails(tmp_path):
    arr = np.zeros((3, 114), dtype=np.float64)
    npz_p = tmp_path / "underflow_114.npz"
    np.savez(npz_p, features=arr)
    with pytest.raises(ValueError, match="Expected 115 features"):
        load_input_data(npz_p)


def test_npz_116_features_fails(tmp_path):
    arr = np.zeros((3, 116), dtype=np.float64)
    npz_p = tmp_path / "overflow_116.npz"
    np.savez(npz_p, features=arr)
    with pytest.raises(ValueError, match="Expected 115 features"):
        load_input_data(npz_p)


def test_npz_object_array_fails(tmp_path):
    arr = np.array([["test"] * 115] * 2, dtype="<U10")
    npz_p = tmp_path / "str_dtype.npz"
    np.savez(npz_p, features=arr)
    with pytest.raises(ValueError, match="must have numeric dtype"):
        load_input_data(npz_p)


# ============================================================================
# 4. DRY RUN, LIMIT & EMPTY INPUT VALIDATION
# ============================================================================


def test_dry_run_malformed_csv_fails(tmp_path):
    bad_csv = tmp_path / "bad.csv"
    bad_csv.write_text("colA,colB\n1.0,2.0\n")
    with pytest.raises(ValueError, match="Input CSV schema error"):
        main(["--device", "Danmini_Doorbell", "--input", str(bad_csv), "--dry-run"])


def test_dry_run_valid_fixture_passes(sample_csv_fixture):
    code = main(["--device", "Danmini_Doorbell", "--input", str(sample_csv_fixture), "--dry-run"])
    assert code == 0


def test_limit_zero_fails(sample_csv_fixture):
    with pytest.raises(ValueError, match="--limit must be >= 1"):
        main(["--device", "Danmini_Doorbell", "--input", str(sample_csv_fixture), "--limit", "0"])


def test_negative_row_index_fails(sample_csv_fixture):
    with pytest.raises(ValueError, match="--row-index must be >= 0"):
        main(["--device", "Danmini_Doorbell", "--input", str(sample_csv_fixture), "--row-index", "-1"])


def test_empty_csv_fails(tmp_path):
    empty_csv = tmp_path / "empty.csv"
    empty_csv.write_text(",".join(GovernedContractLoader.FROZEN_115_FEATURE_NAMES) + "\n")
    with pytest.raises(ValueError, match="contains 0 rows"):
        load_input_data(empty_csv)


def test_empty_npz_fails(tmp_path):
    empty_npz = tmp_path / "empty.npz"
    np.savez(empty_npz, features=np.zeros((0, 115), dtype=np.float64))
    with pytest.raises(ValueError, match="contains 0 rows"):
        load_input_data(empty_npz)


# ============================================================================
# 5. REGRESSION, SAFETY & DETERMINISM
# ============================================================================


def test_original_demo_fixture_deterministic_output(danmini_artifacts, sample_csv_fixture):
    df = pd.read_csv(sample_csv_fixture).iloc[:5]
    engine = OfflineDecisionEngine(artifacts=danmini_artifacts)

    run_1 = engine.evaluate(df, v=1, d=1, policy="all")
    run_2 = engine.evaluate(df, v=1, d=1, policy="all")

    for r1, r2 in zip(run_1, run_2):
        assert r1["detector_results"]["isolation_forest"]["score"] == r2["detector_results"]["isolation_forest"]["score"]
        assert r1["detector_results"]["autoencoder"]["score"] == r2["detector_results"]["autoencoder"]["score"]
        assert r1["detector_results"]["detector_consensus"]["c"] == r2["detector_results"]["detector_consensus"]["c"]
        assert r1["policy_decisions"] == r2["policy_decisions"]
        assert r1["final_action"] == r2["final_action"]


def test_action_mode_remains_simulated_offline(danmini_artifacts, sample_csv_fixture):
    df = pd.read_csv(sample_csv_fixture).iloc[:2]
    engine = OfflineDecisionEngine(artifacts=danmini_artifacts)
    records = engine.evaluate(df, v=0, d=0, policy="all")
    for r in records:
        assert r["action_mode"] == "SIMULATED_OFFLINE"
        assert r["mode"] == "OFFLINE_DEMO"
        assert r["final_action"] in ("MONITOR", "RATE_LIMIT", "BLOCK_CONTAIN")


def test_artifact_resolver_unsupported_device_and_seed_fails():
    resolver = ArtifactResolver()
    with pytest.raises(ValueError, match="Unsupported or unknown device"):
        resolver.resolve_device("Unknown_IoT_Device")
    with pytest.raises(ValueError, match="Unsupported AE seed"):
        resolver.resolve_device("Danmini_Doorbell", ae_seed=999)


def test_artifact_resolver_rejects_modified_freeze_manifest_before_loading(tmp_path):
    import shutil
    from homenet_aiss.core.errors import ArtifactIntegrityError
    manifest = tmp_path / 'research/contracts/track-a-freeze-manifest.json'
    manifest.parent.mkdir(parents=True)
    shutil.copyfile('research/contracts/track-a-freeze-manifest.json', manifest)
    manifest.write_bytes(manifest.read_bytes() + b' ')
    with pytest.raises(ArtifactIntegrityError, match='manifest SHA-256 mismatch'):
        ArtifactResolver(tmp_path)
