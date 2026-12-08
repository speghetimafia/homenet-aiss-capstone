"""Unit tests for RQ2 PolicyMetrics and Hierarchical Macro Aggregation.

Covers:
  - PolicyTripletMetrics immutability and Delta (P2 - P1) convention
  - Row-level metric derivations and structural demotion bounds
  - Benign hierarchical aggregation: row -> device mean -> equal-device macro (1/9)
  - Attack hierarchical aggregation: row -> subtype mean -> family mean (equal subtype) -> device mean (50/50 or 100%) -> equal-device macro (1/9)
  - Mathematical proof that primary hierarchy differs from natural row prevalence (micro-average)
  - Formal completeness mode vs partial/development mode
  - Structural monotonicity invariants: Delta_UCR <= 0, Delta_ACR <= 0, Delta_ACS <= 0
  - Contract parity against rq2-policy-evaluation-contract.json
"""

from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pytest

from homenet_aiss.core.contract_loader import GovernedContractLoader
from homenet_aiss.evaluation.detector_adapter import DetectorSignals, GOVERNED_AE_SEEDS, GOVERNED_DEVICES
from homenet_aiss.evaluation.policy_metrics import (
    DUAL_FAMILY_DEVICES,
    SINGLE_FAMILY_DEVICES,
    DeviceAttackMetrics,
    DeviceBenignMetrics,
    FamilyAttackMetrics,
    HierarchicalMetricsSummary,
    PolicyMetricsAccumulator,
    PolicyTripletMetrics,
    SeedMacroMetrics,
    SubtypeAttackMetrics,
    canonicalize_family_name,
    canonicalize_subtype_name,
)
from homenet_aiss.evaluation.row_evaluator import MatchedRowEvaluator


def make_mock_row(
    device_name: str,
    ground_truth: int,
    a: int,
    ae_decision: int,
    ae_seed: int = 42,
    family: str | None = None,
    subtype: str | None = None,
    index: int = 0,
):
    """Creates a synthetic MatchedRowEvaluation."""
    evaluator = MatchedRowEvaluator()
    signals = DetectorSignals(
        device_name=device_name,
        ae_seed=ae_seed,
        a=a,
        if_decision=a,
        ae_decision=ae_decision,
        c=int(a == ae_decision),
        if_score=0.75 if a == 1 else 0.45,
        ae_score=0.08 if ae_decision == 1 else 0.02,
        tau_if_01=0.68,
        tau_ae_01=0.05,
    )
    return evaluator.evaluate_row(
        device_name=device_name,
        source_file_id="synthetic.csv",
        source_order_index=index,
        partition="BENIGN_VALIDATION" if ground_truth == 0 else "ATTACK_FINAL_TEST",
        ground_truth=ground_truth,
        attack_family=family,
        attack_subtype=subtype,
        signals=signals,
    )


def test_policy_triplet_metrics_delta_convention() -> None:
    """Verify Delta convention is strictly P2 - P1."""
    triplet = PolicyTripletMetrics(p0=0.8, p1=0.5, p2=0.3)
    assert triplet.p0 == 0.8
    assert triplet.p1 == 0.5
    assert triplet.p2 == 0.3
    assert triplet.delta_p2_p1 == pytest.approx(-0.2)


def test_canonicalize_family_and_subtype() -> None:
    """Verify family and subtype string normalization."""
    assert canonicalize_family_name("gafgyt") == "Gafgyt"
    assert canonicalize_family_name("GAFGYT") == "Gafgyt"
    assert canonicalize_family_name("bashlite") == "Gafgyt"
    assert canonicalize_family_name("mirai") == "Mirai"
    assert canonicalize_family_name("MIRAI") == "Mirai"
    assert canonicalize_family_name(None) is None

    assert canonicalize_subtype_name("COMBO") == "combo"
    assert canonicalize_subtype_name("  Scan  ") == "scan"
    assert canonicalize_subtype_name(None) is None


def test_benign_hierarchical_macro_aggregation_unequal_volumes() -> None:
    """Verify benign device mean and equal-device macro weighting with unequal row counts."""
    # Construct synthetic 2-device dataset:
    # Device A (100 rows): 20 rows with A=1, C=0 (demoted); 80 rows with A=0 (monitor)
    # Device B (10 rows): 10 rows with A=1, C=0 (demoted)
    rows = []
    # Device A
    for i in range(20):
        rows.append(make_mock_row("Danmini_Doorbell", ground_truth=0, a=1, ae_decision=0, index=i))
    for i in range(20, 100):
        rows.append(make_mock_row("Danmini_Doorbell", ground_truth=0, a=0, ae_decision=0, index=i))

    # Device B
    for i in range(10):
        rows.append(make_mock_row("Ecobee_Thermostat", ground_truth=0, a=1, ae_decision=0, index=i))

    accumulator = PolicyMetricsAccumulator(formal_mode=False)
    accumulator.update_batch(rows)
    summary = accumulator.finalize()

    seed_42 = summary.seed_macros[0]
    dev_a = next(d for d in seed_42.device_benign if d.device_name == "Danmini_Doorbell")
    dev_b = next(d for d in seed_42.device_benign if d.device_name == "Ecobee_Thermostat")

    # Device A: 20 rows with P0=1.0, P1=0.5, P2=0.0; 80 rows with P0=0, P1=0, P2=0
    # UCR: P0 = (20*1.0)/100 = 0.20; P1 = (20*0.5)/100 = 0.10; P2 = 0.0
    assert dev_a.ucr.p0 == pytest.approx(0.20)
    assert dev_a.ucr.p1 == pytest.approx(0.10)
    assert dev_a.ucr.p2 == pytest.approx(0.0)
    assert dev_a.delta_ucr == pytest.approx(-0.10)

    # Device B: 10 rows with P0=1.0, P1=0.5, P2=0.0
    # UCR: P0 = 1.0; P1 = 0.5; P2 = 0.0
    assert dev_b.ucr.p0 == pytest.approx(1.0)
    assert dev_b.ucr.p1 == pytest.approx(0.50)
    assert dev_b.ucr.p2 == pytest.approx(0.0)
    assert dev_b.delta_ucr == pytest.approx(-0.50)

    # Equal-device macro: 0.5 * Dev_A + 0.5 * Dev_B
    # Macro UCR P1 = 0.5 * 0.10 + 0.5 * 0.50 = 0.30
    # Macro UCR P2 = 0.0
    # Delta Macro UCR = 0.0 - 0.30 = -0.30
    assert seed_42.macro_ucr.p1 == pytest.approx(0.30)
    assert seed_42.macro_ucr.p2 == pytest.approx(0.0)
    assert seed_42.delta_ucr == pytest.approx(-0.30)

    # Note: Micro/natural row prevalence would have been:
    # (20 * 0.5 + 10 * 0.5) / 110 = 15 / 110 = 0.13636 != 0.30!
    micro_ucr_p1 = (20 * 0.5 + 10 * 0.5) / 110.0
    assert seed_42.macro_ucr.p1 != pytest.approx(micro_ucr_p1)


def test_attack_hierarchical_aggregation_four_levels_unequal_volumes() -> None:
    """Verify attack hierarchy: row -> subtype -> family (equal subtype) -> device (50/50) -> macro (1/9)."""
    # Create synthetic dual-family device (Danmini_Doorbell):
    # Gafgyt:
    #   combo (100 rows): all A=1, C=1 -> ACR P1=0.5, P2=0.5
    #   junk (10 rows): all A=1, C=0 -> ACR P1=0.5, P2=0.0
    # Mirai:
    #   ack (50 rows): all A=1, C=1 -> ACR P1=0.5, P2=0.5
    #
    # Create single-family device (Ennio_Doorbell):
    # Gafgyt:
    #   combo (20 rows): all A=1, C=0 -> ACR P1=0.5, P2=0.0

    rows = []
    # Danmini - Gafgyt - combo (100 rows)
    for i in range(100):
        rows.append(make_mock_row("Danmini_Doorbell", ground_truth=1, a=1, ae_decision=1, family="gafgyt", subtype="combo", index=i))
    # Danmini - Gafgyt - junk (10 rows)
    for i in range(10):
        rows.append(make_mock_row("Danmini_Doorbell", ground_truth=1, a=1, ae_decision=0, family="gafgyt", subtype="junk", index=i))
    # Danmini - Mirai - ack (50 rows)
    for i in range(50):
        rows.append(make_mock_row("Danmini_Doorbell", ground_truth=1, a=1, ae_decision=1, family="mirai", subtype="ack", index=i))

    # Ennio - Gafgyt - combo (20 rows)
    for i in range(20):
        rows.append(make_mock_row("Ennio_Doorbell", ground_truth=1, a=1, ae_decision=0, family="gafgyt", subtype="combo", index=i))

    accumulator = PolicyMetricsAccumulator(formal_mode=False)
    accumulator.update_batch(rows)
    summary = accumulator.finalize()

    seed_42 = summary.seed_macros[0]
    dev_danmini = next(d for d in seed_42.device_attack if d.device_name == "Danmini_Doorbell")
    dev_ennio = next(d for d in seed_42.device_attack if d.device_name == "Ennio_Doorbell")

    # Check Danmini Subtypes:
    fam_gaf = next(f for f in dev_danmini.families if f.family_name == "Gafgyt")
    sub_combo = next(s for s in fam_gaf.subtypes if s.subtype_name == "combo")
    sub_junk = next(s for s in fam_gaf.subtypes if s.subtype_name == "junk")

    assert sub_combo.acr.p1 == pytest.approx(0.5)
    assert sub_combo.acr.p2 == pytest.approx(0.5)
    assert sub_junk.acr.p1 == pytest.approx(0.5)
    assert sub_junk.acr.p2 == pytest.approx(0.0)

    # Gafgyt family mean: equal unweighted average of (combo, junk) -> 0.5 * 0.5 + 0.5 * 0.0 = 0.25 for P2
    assert fam_gaf.acr.p1 == pytest.approx(0.5)
    assert fam_gaf.acr.p2 == pytest.approx(0.25)

    # Mirai family mean: ack only -> P1=0.5, P2=0.5
    fam_mir = next(f for f in dev_danmini.families if f.family_name == "Mirai")
    assert fam_mir.acr.p1 == pytest.approx(0.5)
    assert fam_mir.acr.p2 == pytest.approx(0.5)

    # Danmini device mean: 50% Gafgyt + 50% Mirai
    # P1 = 0.5 * 0.5 + 0.5 * 0.5 = 0.5
    # P2 = 0.5 * 0.25 + 0.5 * 0.5 = 0.375
    # Delta_ACR = 0.375 - 0.5 = -0.125
    assert dev_danmini.acr.p1 == pytest.approx(0.5)
    assert dev_danmini.acr.p2 == pytest.approx(0.375)
    assert dev_danmini.delta_acr == pytest.approx(-0.125)

    # Ennio device mean: Single-family device -> 100% Gafgyt
    # Gafgyt has combo (P1=0.5, P2=0.0) -> Device ACR P1=0.5, P2=0.0
    assert dev_ennio.acr.p1 == pytest.approx(0.5)
    assert dev_ennio.acr.p2 == pytest.approx(0.0)
    assert dev_ennio.delta_acr == pytest.approx(-0.5)

    # Macro ACR across these 2 devices: 0.5 * Danmini + 0.5 * Ennio
    # Macro P1 = 0.5 * 0.5 + 0.5 * 0.5 = 0.5
    # Macro P2 = 0.5 * 0.375 + 0.5 * 0.0 = 0.1875
    # Delta Macro ACR = 0.1875 - 0.5 = -0.3125
    assert seed_42.macro_acr.p1 == pytest.approx(0.5)
    assert seed_42.macro_acr.p2 == pytest.approx(0.1875)
    assert seed_42.delta_acr == pytest.approx(-0.3125)


def test_structural_monotonicity_invariants() -> None:
    """Verify Delta_UCR <= 0, Delta_ACR <= 0, Delta_ACS <= 0 across exhaustive states."""
    rows = []
    for a in (0, 1):
        for ae in (0, 1):
            for gt in (0, 1):
                rows.append(
                    make_mock_row(
                        device_name="Danmini_Doorbell",
                        ground_truth=gt,
                        a=a,
                        ae_decision=ae,
                        family="Gafgyt" if gt == 1 else None,
                        subtype="combo" if gt == 1 else None,
                    )
                )

    accumulator = PolicyMetricsAccumulator(formal_mode=False)
    accumulator.update_batch(rows)
    summary = accumulator.finalize()

    macro = summary.seed_macros[0]
    assert macro.delta_ucr <= 0.0 + 1e-9
    assert macro.delta_acr <= 0.0 + 1e-9
    assert macro.delta_benign_acs <= 0.0 + 1e-9
    assert macro.delta_attack_acs <= 0.0 + 1e-9


def test_formal_completeness_mode_enforcement() -> None:
    """Verify that formal_mode=True requires all 9 devices and raises ValueError if incomplete."""
    accumulator = PolicyMetricsAccumulator(formal_mode=True)
    # Provide only 1 device
    row = make_mock_row("Danmini_Doorbell", ground_truth=0, a=0, ae_decision=0)
    accumulator.update(row)

    with pytest.raises(ValueError, match="Formal mode missing"):
        accumulator.finalize()


def test_contract_parity_against_rq2_contract() -> None:
    """Verify 100% field parity against rq2-policy-evaluation-contract.json."""
    loader = GovernedContractLoader()
    contract = loader.load_rq2_contract()

    metrics_cfg = contract["metrics_and_aggregation"]
    assert metrics_cfg["primary_aggregation"] == "EQUAL_DEVICE_UNWEIGHTED_MACRO"
    assert metrics_cfg["attack_subtype_weighting"] == "EQUAL_SUBTYPE_WEIGHTING_WITHIN_FAMILY"

    dual_fam = metrics_cfg["attack_family_weighting"]["dual_family_devices"]
    assert dual_fam["Gafgyt"] == 0.5
    assert dual_fam["Mirai"] == 0.5

    single_fam = metrics_cfg["attack_family_weighting"]["single_family_devices"]
    assert single_fam["Ennio_Doorbell"] == {"Gafgyt": 1.0}
    assert single_fam["Samsung_SNH_1011_N_Webcam"] == {"Gafgyt": 1.0}
    assert DUAL_FAMILY_DEVICES == frozenset(set(GOVERNED_DEVICES) - {"Ennio_Doorbell", "Samsung_SNH_1011_N_Webcam"})


def test_metric_applicability_distinction_from_zero() -> None:
    """Verify that metric non-applicability evaluates to None and is distinct from 0.0."""
    # 1. Benign row with A=0 -> UCR is APPLICABLE and evaluates to 0.0; ACR is NOT APPLICABLE (None)
    benign_normal = make_mock_row("Danmini_Doorbell", ground_truth=0, a=0, ae_decision=0)
    assert benign_normal.ucr_contribution_p0 == 0.0
    assert benign_normal.ucr_contribution_p1 == 0.0
    assert benign_normal.ucr_contribution_p2 == 0.0
    assert benign_normal.d_ucr == 0.0

    assert benign_normal.acr_contribution_p0 is None
    assert benign_normal.acr_contribution_p1 is None
    assert benign_normal.acr_contribution_p2 is None
    assert benign_normal.d_acr is None

    # ACS is applicable on benign
    assert benign_normal.acs_contribution_p0 == 0.0
    assert benign_normal.d_acs == 0.0

    # 2. Attack row with A=0 -> ACR is APPLICABLE and evaluates to 0.0; UCR is NOT APPLICABLE (None)
    attack_missed = make_mock_row(
        "Danmini_Doorbell",
        ground_truth=1,
        a=0,
        ae_decision=0,
        family="Gafgyt",
        subtype="combo",
    )
    assert attack_missed.acr_contribution_p0 == 0.0
    assert attack_missed.acr_contribution_p1 == 0.0
    assert attack_missed.acr_contribution_p2 == 0.0
    assert attack_missed.d_acr == 0.0

    assert attack_missed.ucr_contribution_p0 is None
    assert attack_missed.ucr_contribution_p1 is None
    assert attack_missed.ucr_contribution_p2 is None
    assert attack_missed.d_ucr is None

    # ACS is applicable on attack
    assert attack_missed.acs_contribution_p0 == 0.0
    assert attack_missed.d_acs == 0.0
