"""Phase B6-A feature contract tests — corrective review version.

Validates:
- Frozen 115-feature schema identity and ordering
- Corrected AfterImage semantic facts:
  - incStat initial w = 1e-20 (NOT 1)
  - Mathematical half-life = 1/lambda
  - Radius formula = sqrt(sum of var^2), not sqrt(sum of var)
  - Covariance is NOT simple E[xy] - mean_x*mean_y accumulator
  - std-vs-var unresolved status for HH/HpHp families
  - N-BaIoT exact extractor version unresolved
  - Matrix version is 2.0.0
- Lock document contains corrected sections
- No B6-B implementation exists
"""

from __future__ import annotations

import json
import math
from pathlib import Path
import pytest

from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.data.schema_verifier import SchemaVerifier

REPO_ROOT = Path(__file__).resolve().parents[1]
COMPAT_DIR = REPO_ROOT / "research" / "compatibility"


# ---------------------------------------------------------------------------
# Schema identity tests (unchanged from initial lock)
# ---------------------------------------------------------------------------

def test_frozen_115_feature_count_and_schema_hash():
    """Frozen feature list must have exactly 115 unique features with the governed hash."""
    loader = GovernedContractLoader(REPO_ROOT)
    features = loader.get_115_feature_names()
    assert len(features) == 115
    assert len(set(features)) == 115, "Feature names must be unique"

    digest = loader.get_frozen_schema_digest()
    assert digest == SchemaVerifier.FROZEN_SCHEMA_HEADER_SHA256
    assert digest == "5ca9a48b31986f98463a7b163c3a262f32cdaaf75059b20fb19b4aa55c547983"


def test_b6a_frozen_manifest_integrity():
    """The frozen feature manifest must match loader and schema verifier."""
    manifest_p = COMPAT_DIR / "b6a-frozen-feature-manifest.json"
    assert manifest_p.is_file(), f"Manifest file missing at {manifest_p}"

    with open(manifest_p, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert data["total_feature_count"] == 115
    assert data["schema_header_sha256"] == SchemaVerifier.FROZEN_SCHEMA_HEADER_SHA256

    features = [item["name"] for item in data["features"]]
    assert features == GovernedContractLoader.FROZEN_115_FEATURE_NAMES

    # Verify family counts
    families = data["feature_families"]
    assert families["MI_dir"]["feature_count"] == 15
    assert families["H"]["feature_count"] == 15
    assert families["HH"]["feature_count"] == 35
    assert families["HH_jit"]["feature_count"] == 15
    assert families["HpHp"]["feature_count"] == 35


# ---------------------------------------------------------------------------
# Corrected AfterImage semantic tests
# ---------------------------------------------------------------------------

def test_incstat_initial_weight_is_1e_minus_20():
    """AfterImage reference: incStat initial weight is 1e-20, not 1.
    Source: ymirsky/Kitsune-py/AfterImage.py commit 28a654b5813936380d264c0934136efda672174a
    """
    matrix_p = COMPAT_DIR / "b6a-115-feature-compatibility-matrix.json"
    assert matrix_p.is_file(), f"Matrix missing at {matrix_p}"

    with open(matrix_p, "r", encoding="utf-8") as f:
        data = json.load(f)

    items = data["matrix"]
    # Verify that the init documentation states 1e-20 for weight
    weight_items = [it for it in items if it["feature_name"].endswith("_weight")]
    assert len(weight_items) == 25, f"Expected 25 weight features (5 lambdas * 5 families), got {len(weight_items)}"

    for it in weight_items:
        init = it.get("incStat_init", {})
        assert init.get("w") == "1e-20", (
            f"Feature {it['feature_name']}: incStat_init.w must be '1e-20', got {init.get('w')}"
        )


def test_mathematical_half_life_equals_reciprocal_of_lambda():
    """Mathematical half-life of 2^(-lambda*t)=1/2 is t_half=1/lambda, not the paper approximate windows."""
    lambdas = [5.0, 3.0, 1.0, 0.1, 0.01]
    expected_half_lives = {5.0: 0.2, 3.0: 1.0/3.0, 1.0: 1.0, 0.1: 10.0, 0.01: 100.0}

    for lam in lambdas:
        # Verify mathematically
        t_half = 1.0 / lam
        decay = 2.0 ** (-lam * t_half)
        assert abs(decay - 0.5) < 1e-12, f"lambda={lam}: 2^(-lambda*t_half) should be 0.5, got {decay}"
        assert abs(expected_half_lives[lam] - t_half) < 1e-10

    # Cross-check against matrix entries
    matrix_p = COMPAT_DIR / "b6a-115-feature-compatibility-matrix.json"
    with open(matrix_p, "r", encoding="utf-8") as f:
        data = json.load(f)

    for item in data["matrix"]:
        lam = item["required_window_or_decay"]["decay_factor_lambda"]
        half_life = item["required_window_or_decay"]["mathematical_half_life_seconds"]
        assert abs(half_life - 1.0/lam) < 1e-10, (
            f"Feature {item['feature_name']}: mathematical_half_life={half_life}, expected {1.0/lam}"
        )


def test_radius_formula_uses_squares_of_variance():
    """AfterImage incStat.radius computes sqrt(var_src^2 + var_dst^2), not sqrt(var_src + var_dst).
    Source: AfterImage.py commit 28a654b5813936380d264c0934136efda672174a, incStat.radius().
    """
    matrix_p = COMPAT_DIR / "b6a-115-feature-compatibility-matrix.json"
    with open(matrix_p, "r", encoding="utf-8") as f:
        data = json.load(f)

    radius_items = [it for it in data["matrix"] if it["feature_name"].endswith("_radius")]
    assert len(radius_items) == 10, f"Expected 10 radius features (5 lambdas * 2 families), got {len(radius_items)}"

    for it in radius_items:
        eq = it["required_update_equation"]
        # Must mention squaring (^2 or **2)
        assert "var_src^2" in eq or "var^2" in eq or "**2" in eq or "^2" in eq, (
            f"Feature {it['feature_name']}: radius equation must reference squared variances, got: {eq}"
        )
        # Must NOT claim the old wrong formula (sqrt of plain sum of variances without squaring)
        assert "sqrt(var_src + var_dst)" not in eq, (
            f"Feature {it['feature_name']}: radius must not use unsquared sum formula"
        )


def test_covariance_is_not_simple_Exy_minus_product_of_means():
    """Covariance uses residual-product estimator (CF3/w3 via lastRes), not E[xy]-mean_x*mean_y.
    Source: incStat_cov.update_cov() in AfterImage.py commit 28a654b5.
    """
    matrix_p = COMPAT_DIR / "b6a-115-feature-compatibility-matrix.json"
    with open(matrix_p, "r", encoding="utf-8") as f:
        data = json.load(f)

    cov_items = [it for it in data["matrix"] if it["feature_name"].endswith("_covariance")]
    assert len(cov_items) == 10, f"Expected 10 covariance features, got {len(cov_items)}"

    for it in cov_items:
        eq = it["required_update_equation"]
        # Must reference CF3 and w3 (residual-product estimator)
        assert "CF3" in eq or "residual" in eq, (
            f"Feature {it['feature_name']}: covariance equation must reference CF3 or residual estimator"
        )
        # Must NOT claim the simple centered accumulator
        assert "E[xy]" not in eq and "S_xy = decay*S_xy + v_src*v_dst" not in eq, (
            f"Feature {it['feature_name']}: covariance must not use simple E[xy] accumulator"
        )
        # Verify incStat_cov_init is documented
        init = it.get("incStat_cov_init", {})
        assert init.get("CF3") == 0, f"Feature {it['feature_name']}: CF3 init must be 0"
        assert init.get("w3") == "1e-20", f"Feature {it['feature_name']}: w3 init must be '1e-20'"


def test_std_vs_var_is_unresolved_for_hh_hphp():
    """The std-vs-var discrepancy for HH and HpHp must be marked UNRESOLVED.
    allstats_1D() returns variance, but frozen column names say '_std'. Cannot resolve without N-BaIoT extractor.
    """
    matrix_p = COMPAT_DIR / "b6a-115-feature-compatibility-matrix.json"
    with open(matrix_p, "r", encoding="utf-8") as f:
        data = json.load(f)

    std_items = [
        it for it in data["matrix"]
        if (it["frozen_feature_family"] in ("HH", "HpHp")
            and (it["feature_name"].endswith("_std")
                 or "_std" in it["feature_name"]))
    ]
    # Identify by position: 3rd stat in each 7-stat 2D block
    # HH and HpHp each have 5 lambdas * 1 std position = 10 features
    hh_std = [it for it in data["matrix"] if it["feature_name"].startswith("HH_L") and "std" in it["feature_name"].split("_")[-1]]
    hphp_std = [it for it in data["matrix"] if it["feature_name"].startswith("HpHp_L") and "std" in it["feature_name"].split("_")[-1]]

    # Alternatively find by feature names directly
    all_std = [it for it in data["matrix"] if it["feature_name"].endswith("_std")]
    assert len(all_std) == 10, f"Expected 10 std-named features (5 HH + 5 HpHp), got {len(all_std)}"

    for it in all_std:
        assert it["live_reproducibility_status"] == "UNRESOLVED", (
            f"Feature {it['feature_name']}: std-vs-var discrepancy must be UNRESOLVED, got {it['live_reproducibility_status']}"
        )


def test_nbaiot_extractor_version_is_unresolved():
    """N-BaIoT exact extractor version must be marked UNRESOLVED in the matrix metadata."""
    matrix_p = COMPAT_DIR / "b6a-115-feature-compatibility-matrix.json"
    with open(matrix_p, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert data.get("n_baiot_extractor_version") == "UNRESOLVED", (
        f"n_baiot_extractor_version must be UNRESOLVED, got: {data.get('n_baiot_extractor_version')}"
    )

    # At minimum, H family must note the unresolved extractor version
    h_items = [it for it in data["matrix"] if it["frozen_feature_family"] == "H"]
    assert len(h_items) == 15
    for it in h_items:
        assert it["live_reproducibility_status"] == "INFERRED_FROM_SCHEMA_AND_REFERENCE", (
            f"H feature {it['feature_name']}: must be INFERRED_FROM_SCHEMA_AND_REFERENCE"
        )


def test_corrected_matrix_version_and_reference_commits():
    """Corrected matrix must be version 2.0.0 and record AfterImage reference commit SHA."""
    matrix_p = COMPAT_DIR / "b6a-115-feature-compatibility-matrix.json"
    with open(matrix_p, "r", encoding="utf-8") as f:
        data = json.load(f)

    assert data.get("matrix_version") == "2.0.0", (
        f"Matrix version must be 2.0.0, got {data.get('matrix_version')}"
    )
    assert data.get("reference_commit_AfterImage") == "28a654b5813936380d264c0934136efda672174a", (
        f"AfterImage commit SHA missing or wrong"
    )
    assert data.get("reference_commit_netStat") == "f3cef35c8aff2ca1e6d96bc56fd3901576f73bb0", (
        f"netStat commit SHA missing or wrong"
    )


def test_corrected_matrix_status_distribution():
    """Corrected matrix must show UNRESOLVED status for 10 features, not 0."""
    matrix_p = COMPAT_DIR / "b6a-115-feature-compatibility-matrix.json"
    with open(matrix_p, "r", encoding="utf-8") as f:
        data = json.load(f)

    dist = data.get("status_distribution", {})
    assert dist.get("UNRESOLVED", 0) == 10, (
        f"Expected 10 UNRESOLVED features (HH+HpHp std-vs-var), got {dist.get('UNRESOLVED', 0)}"
    )
    assert dist.get("INFERRED_FROM_SCHEMA_AND_REFERENCE", 0) == 15, (
        f"Expected 15 INFERRED features (H family), got {dist.get('INFERRED_FROM_SCHEMA_AND_REFERENCE', 0)}"
    )
    total = sum(dist.values())
    assert total == 115


def test_b6a_lock_document_corrected_structure():
    """Corrected lock document must contain all mandatory corrected sections."""
    lock_p = COMPAT_DIR / "b6a-115-feature-compatibility-lock.md"
    assert lock_p.is_file(), f"Lock document missing at {lock_p}"

    text = lock_p.read_text(encoding="utf-8")
    mandatory = [
        "B6A_CORRECTIVE_REVIEW_COMPLETE",
        "B6B_AWAITING_HUMAN_AUTHORIZATION",
        "B6A_PARTIALLY_COMPATIBLE_REQUIRES_ADAPTER_WORK",
        "1e-20",                               # Corrected w init
        "timeDiff > 0",                        # Corrected decay condition
        "var_src^2",                           # Corrected radius formula
        "residual-product",                    # Corrected covariance semantics
        "N_BAIOT_EXACT_EXTRACTOR_VERSION = UNRESOLVED",
        "HH_HPHP_STD_VS_VAR_SEMANTIC = UNRESOLVED",
        "APPROXIMATE_EFFECTIVE_HISTORY_WINDOW",
        "mathematical half-life",
    ]
    for item in mandatory:
        assert item in text, f"Lock document missing required content: {item!r}"


def test_b6b2_adapter_presence_is_version_aware():
    """The historical B6-A absence gate is retained while scoped B6-B2 may exist."""
    import os

    forbidden_paths = [
        REPO_ROOT / "src" / "homenet_aiss" / "ingestion" / "packet_feature_adapter.py",
        REPO_ROOT / "tests" / "test_packet_feature_adapter.py",
    ]
    if os.environ.get("HOMENET_AISS_COMPATIBILITY_PHASE", "B6B2") == "B6B1":
        import subprocess

        historical_commit = "e0a0f3af7783a1c9444a56fdbb4e833a211ee218"
        for p in forbidden_paths:
            relative = p.relative_to(REPO_ROOT).as_posix()
            result = subprocess.run(
                ["git", "cat-file", "-e", f"{historical_commit}:{relative}"],
                cwd=REPO_ROOT,
                check=False,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            assert result.returncode != 0, f"historical B6-B1 tree unexpectedly contains {relative}"
    else:
        assert all(p.exists() for p in forbidden_paths), "scoped B6-B2 adapter/test files are missing"
