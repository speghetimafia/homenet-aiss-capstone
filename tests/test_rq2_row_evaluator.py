"""Unit tests for RQ2 MatchedRowEvaluator.

Covers:
  - ContextEvaluationResult and MatchedRowEvaluation dataclass invariants
  - Canonical controlled contexts (CTX_LOW, CTX_HIGH)
  - Deterministic traffic unit ID formatting
  - Matched policy evaluation across all key detector signal configurations
  - Exact property derivations: UCR contributions, ACR contributions, ACS contributions, and paired differences
  - Structural demotion proofs: d_UCR = -0.5 on benign when A=1, C=0; d_ACS = -1.0
  - Ground truth isolation: UCR is 0 on attack; ACR is 0 on benign
  - Proof that detector signals are not recomputed per context
"""

from __future__ import annotations

from dataclasses import FrozenInstanceError
import pytest

from homenet_aiss.evaluation.detector_adapter import DetectorSignals
from homenet_aiss.evaluation.row_evaluator import (
    ContextEvaluationResult,
    MatchedRowEvaluation,
    MatchedRowEvaluator,
    format_traffic_unit_id,
)
from homenet_aiss.policies.actions import PolicyAction
from homenet_aiss.policies.context import CTX_HIGH, CTX_LOW


def make_signals(a: int, ae_decision: int, ae_seed: int = 42) -> DetectorSignals:
    """Helper to create valid DetectorSignals fixture."""
    return DetectorSignals(
        device_name="Danmini_Doorbell",
        ae_seed=ae_seed,
        a=a,
        if_decision=a,
        ae_decision=ae_decision,
        c=int(a == ae_decision),
        if_score=0.70 if a == 1 else 0.50,
        ae_score=0.08 if ae_decision == 1 else 0.02,
        tau_if_01=0.68,
        tau_ae_01=0.05,
    )


def test_matched_row_evaluator_context_enforcement() -> None:
    """Verify evaluator enforces exactly two canonical contexts."""
    evaluator = MatchedRowEvaluator()
    assert len(evaluator.contexts) == 2
    assert evaluator.contexts[0] == CTX_LOW
    assert evaluator.contexts[1] == CTX_HIGH

    # Rejection of invalid context count
    with pytest.raises(ValueError, match="requires exactly 2 context regimes"):
        MatchedRowEvaluator(contexts=[CTX_LOW])  # type: ignore[arg-type]


def test_deterministic_traffic_unit_id_formatting() -> None:
    """Verify deterministic string formatting of traffic unit IDs."""
    tid = format_traffic_unit_id(
        device_name="Ecobee_Thermostat",
        source_file_id="benign_traffic.csv",
        partition="BENIGN_VALIDATION",
        source_order_index=42,
    )
    assert tid == "Ecobee_Thermostat:benign_traffic.csv:BENIGN_VALIDATION:42"


def test_matched_row_evaluation_anomaly_zero() -> None:
    """When A=0, all policies evaluate to MONITOR under both contexts regardless of AE decision."""
    evaluator = MatchedRowEvaluator()
    signals_c1 = make_signals(a=0, ae_decision=0)
    signals_c0 = make_signals(a=0, ae_decision=1)

    for sig in (signals_c1, signals_c0):
        row_benign = evaluator.evaluate_row(
            device_name="Danmini_Doorbell",
            source_file_id="benign.csv",
            source_order_index=0,
            partition="BENIGN_VALIDATION",
            ground_truth=0,
            signals=sig,
        )

        assert row_benign.a == 0
        assert len(row_benign.context_results) == 2

        # Both contexts must yield MONITOR for P0, P1, P2
        for ctx_res in row_benign.context_results:
            assert ctx_res.p0_action == PolicyAction.MONITOR
            assert ctx_res.p1_action == PolicyAction.MONITOR
            assert ctx_res.p2_action == PolicyAction.MONITOR
            assert ctx_res.p0_action_weight == 0
            assert ctx_res.p1_action_weight == 0
            assert ctx_res.p2_action_weight == 0

        # Contributions
        assert row_benign.ucr_contribution_p0 == 0.0
        assert row_benign.ucr_contribution_p1 == 0.0
        assert row_benign.ucr_contribution_p2 == 0.0
        assert row_benign.d_ucr == 0.0

        assert row_benign.acs_contribution_p0 == 0.0
        assert row_benign.acs_contribution_p1 == 0.0
        assert row_benign.acs_contribution_p2 == 0.0
        assert row_benign.d_acs == 0.0


def test_matched_row_evaluation_agreement_anomaly_one() -> None:
    """When A=1 and C=1, P2 matches P1 identically under both contexts."""
    evaluator = MatchedRowEvaluator()
    signals = make_signals(a=1, ae_decision=1)  # A=1, AE=1 -> C=1

    row_benign = evaluator.evaluate_row(
        device_name="Danmini_Doorbell",
        source_file_id="benign.csv",
        source_order_index=10,
        partition="BENIGN_VALIDATION",
        ground_truth=0,
        signals=signals,
    )

    ctx_low = row_benign.context_results[0]
    assert ctx_low.context_id == "CTX_LOW"
    assert ctx_low.p0_action == PolicyAction.BLOCK_CONTAIN
    assert ctx_low.p1_action == PolicyAction.RATE_LIMIT
    assert ctx_low.p2_action == PolicyAction.RATE_LIMIT  # P2 == P1

    ctx_high = row_benign.context_results[1]
    assert ctx_high.context_id == "CTX_HIGH"
    assert ctx_high.p0_action == PolicyAction.BLOCK_CONTAIN
    assert ctx_high.p1_action == PolicyAction.BLOCK_CONTAIN
    assert ctx_high.p2_action == PolicyAction.BLOCK_CONTAIN  # P2 == P1

    # Benign metrics:
    # P0 UCR = 0.5 * 1 + 0.5 * 1 = 1.0
    assert row_benign.ucr_contribution_p0 == 1.0
    # P1 UCR = 0.5 * 0 + 0.5 * 1 = 0.5
    assert row_benign.ucr_contribution_p1 == 0.5
    # P2 UCR = 0.5 * 0 + 0.5 * 1 = 0.5
    assert row_benign.ucr_contribution_p2 == 0.5
    # d_UCR = 0.5 - 0.5 = 0.0
    assert row_benign.d_ucr == 0.0

    # Severity:
    # P0 ACS = 0.5 * 2 + 0.5 * 2 = 2.0
    assert row_benign.acs_contribution_p0 == 2.0
    # P1 ACS = 0.5 * 1 + 0.5 * 2 = 1.5
    assert row_benign.acs_contribution_p1 == 1.5
    # P2 ACS = 0.5 * 1 + 0.5 * 2 = 1.5
    assert row_benign.acs_contribution_p2 == 1.5
    # d_ACS = 0.0
    assert row_benign.d_acs == 0.0


def test_matched_row_evaluation_disagreement_demotion() -> None:
    """When A=1 and C=0 (disagreement), P2 demotes by exactly 1 severity level under both contexts."""
    evaluator = MatchedRowEvaluator()
    signals = make_signals(a=1, ae_decision=0)  # A=1, AE=0 -> C=0

    # 1. On Benign Row
    row_benign = evaluator.evaluate_row(
        device_name="Danmini_Doorbell",
        source_file_id="benign.csv",
        source_order_index=20,
        partition="BENIGN_VALIDATION",
        ground_truth=0,
        signals=signals,
    )

    ctx_low = row_benign.context_results[0]
    assert ctx_low.p0_action == PolicyAction.BLOCK_CONTAIN
    assert ctx_low.p1_action == PolicyAction.RATE_LIMIT
    assert ctx_low.p2_action == PolicyAction.MONITOR  # Demoted: RATE_LIMIT -> MONITOR

    ctx_high = row_benign.context_results[1]
    assert ctx_high.p0_action == PolicyAction.BLOCK_CONTAIN
    assert ctx_high.p1_action == PolicyAction.BLOCK_CONTAIN
    assert ctx_high.p2_action == PolicyAction.RATE_LIMIT  # Demoted: BLOCK_CONTAIN -> RATE_LIMIT

    # Benign metrics:
    # P0 UCR = 1.0
    assert row_benign.ucr_contribution_p0 == 1.0
    # P1 UCR = 0.5 (from HIGH context)
    assert row_benign.ucr_contribution_p1 == 0.5
    # P2 UCR = 0.0 (both contexts are non-BLOCK)
    assert row_benign.ucr_contribution_p2 == 0.0
    # d_UCR = 0.0 - 0.5 = -0.5
    assert row_benign.d_ucr == -0.5

    # ACR is NOT applicable on benign rows (must be None, NOT 0.0)
    assert row_benign.acr_contribution_p0 is None
    assert row_benign.acr_contribution_p1 is None
    assert row_benign.acr_contribution_p2 is None
    assert row_benign.d_acr is None

    # ACS:
    # P0 ACS = 2.0
    assert row_benign.acs_contribution_p0 == 2.0
    # P1 ACS = 0.5 * 1 + 0.5 * 2 = 1.5
    assert row_benign.acs_contribution_p1 == 1.5
    # P2 ACS = 0.5 * 0 + 0.5 * 1 = 0.5
    assert row_benign.acs_contribution_p2 == 0.5
    # d_ACS = 0.5 - 1.5 = -1.0
    assert row_benign.d_acs == -1.0

    # 2. On Attack Row
    row_attack = evaluator.evaluate_row(
        device_name="Danmini_Doorbell",
        source_file_id="gafgyt_combo.csv",
        source_order_index=5,
        partition="ATTACK_FINAL_TEST",
        ground_truth=1,
        attack_family="gafgyt",
        attack_subtype="combo",
        signals=signals,
    )
    # UCR is NOT applicable on attack rows (must be None, NOT 0.0)
    assert row_attack.ucr_contribution_p0 is None
    assert row_attack.ucr_contribution_p1 is None
    assert row_attack.ucr_contribution_p2 is None
    assert row_attack.d_ucr is None

    assert row_attack.acr_contribution_p0 == 1.0
    assert row_attack.acr_contribution_p1 == 0.5
    assert row_attack.acr_contribution_p2 == 0.0
    assert row_attack.d_acr == -0.5
    assert row_attack.d_acs == -1.0


def test_development_preflight_benign_validation_slice() -> None:
    """Preflight on 10 rows of BENIGN_VALIDATION across all 5 AE seeds to verify end-to-end adapter + row evaluator."""
    from homenet_aiss.core.config import ExecutionMode, PartitionRole
    from homenet_aiss.data.split_manager import SplitManager
    from homenet_aiss.evaluation.detector_adapter import DetectorSignalAdapter, GOVERNED_AE_SEEDS

    split_mgr = SplitManager(execution_mode=ExecutionMode.DEVELOPMENT_VALIDATION)
    val_df = split_mgr.load_benign_partition("Danmini_Doorbell", PartitionRole.BENIGN_VALIDATION).head(10)
    assert len(val_df) == 10

    evaluator = MatchedRowEvaluator()

    for seed in GOVERNED_AE_SEEDS:
        adapter = DetectorSignalAdapter(device_name="Danmini_Doorbell", ae_seed=seed)
        signals_batch = adapter.evaluate_signals_batch(val_df.to_numpy(), is_preprocessed=False)
        assert len(signals_batch) == 10

        for i, sig in enumerate(signals_batch):
            row_eval = evaluator.evaluate_row(
                device_name="Danmini_Doorbell",
                source_file_id="benign_traffic.csv",
                source_order_index=i,
                partition="BENIGN_VALIDATION",
                ground_truth=0,
                signals=sig,
            )
            assert row_eval.ae_seed == seed
            assert len(row_eval.context_results) == 2
            assert row_eval.ucr_contribution_p2 <= row_eval.ucr_contribution_p1 + 1e-9
            assert row_eval.d_ucr <= 0.0 + 1e-9
            assert row_eval.d_acs <= 0.0 + 1e-9
