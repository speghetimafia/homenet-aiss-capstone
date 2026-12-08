"""Unit tests for RQ2 response policy primitives and controlled contexts.

Covers:
  - PolicyAction enum and severity weight mappings
  - ControlledContext immutability, validation, and canonical primary regimes
  - Exhaustive 64-case truth table verification across (A, V, D, C)
  - P0 invariance to (V, D, C)
  - P1 invariance to C
  - P2 exact 1-level demotion under detector disagreement (A=1, C=0)
  - Severity monotonicity invariant: severity(P2) <= severity(P1)
  - Strict input validation and rejection of invalid types/ranges
  - Direct contract parity against rq2-policy-evaluation-contract.json
"""

from __future__ import annotations

import json
from dataclasses import FrozenInstanceError
from pathlib import Path
import pytest

from homenet_aiss.policies.actions import (
    ACTION_SEVERITY_WEIGHTS,
    PolicyAction,
    get_action_severity,
)
from homenet_aiss.policies.context import (
    CTX_HIGH,
    CTX_LOW,
    PRIMARY_CONTROLLED_CONTEXTS,
    ControlledContext,
)
from homenet_aiss.policies.evaluator import (
    POLICY_RQ2_P0_ID,
    POLICY_RQ2_P1_ID,
    POLICY_RQ2_P2_ID,
    evaluate_p0,
    evaluate_p1,
    evaluate_p2,
    evaluate_policy,
    evaluate_policy_with_severity,
)


def test_action_enum_and_severity_weights() -> None:
    """Verify action representation and strict severity weights."""
    assert PolicyAction.MONITOR.value == 0
    assert PolicyAction.RATE_LIMIT.value == 1
    assert PolicyAction.BLOCK_CONTAIN.value == 2

    assert ACTION_SEVERITY_WEIGHTS[PolicyAction.MONITOR] == 0
    assert ACTION_SEVERITY_WEIGHTS[PolicyAction.RATE_LIMIT] == 1
    assert ACTION_SEVERITY_WEIGHTS[PolicyAction.BLOCK_CONTAIN] == 2

    assert get_action_severity(PolicyAction.MONITOR) == 0
    assert get_action_severity(PolicyAction.RATE_LIMIT) == 1
    assert get_action_severity(PolicyAction.BLOCK_CONTAIN) == 2

    with pytest.raises(TypeError, match="Expected PolicyAction"):
        get_action_severity("MONITOR")  # type: ignore[arg-type]


def test_controlled_context_primitives() -> None:
    """Verify canonical CTX_LOW and CTX_HIGH values, weights, and immutability."""
    assert CTX_LOW.context_id == "CTX_LOW"
    assert CTX_LOW.vulnerability_score == 0
    assert CTX_LOW.device_criticality == 0
    assert CTX_LOW.composite_risk == 0
    assert CTX_LOW.within_unit_weight == 0.5

    assert CTX_HIGH.context_id == "CTX_HIGH"
    assert CTX_HIGH.vulnerability_score == 1
    assert CTX_HIGH.device_criticality == 1
    assert CTX_HIGH.composite_risk == 2
    assert CTX_HIGH.within_unit_weight == 0.5

    # Sum of primary context weights must equal 1.0
    assert CTX_LOW.within_unit_weight + CTX_HIGH.within_unit_weight == 1.0
    assert len(PRIMARY_CONTROLLED_CONTEXTS) == 2

    # Immutability
    with pytest.raises(FrozenInstanceError):
        CTX_LOW.vulnerability_score = 2  # type: ignore[misc]


def test_controlled_context_validation() -> None:
    """Verify ControlledContext constructor validations."""
    # R must equal V + D
    with pytest.raises(ValueError, match="Composite risk R must equal V \\+ D"):
        ControlledContext("INVALID", vulnerability_score=1, device_criticality=1, composite_risk=5, within_unit_weight=0.5)

    # V out of bounds
    with pytest.raises(ValueError, match="Vulnerability score V must be an int in \\[0, 3\\]"):
        ControlledContext("INVALID", vulnerability_score=4, device_criticality=0, composite_risk=4, within_unit_weight=0.5)

    # D out of bounds
    with pytest.raises(ValueError, match="Device criticality D must be an int in \\[0, 3\\]"):
        ControlledContext("INVALID", vulnerability_score=0, device_criticality=-1, composite_risk=-1, within_unit_weight=0.5)

    # Invalid weight
    with pytest.raises(ValueError, match="within_unit_weight must be in"):
        ControlledContext("INVALID", vulnerability_score=0, device_criticality=0, composite_risk=0, within_unit_weight=0.0)


def test_exhaustive_truth_table_64_combinations() -> None:
    """Enumerate all 64 combinations of (A, C, V, D) and verify exact policy behavior."""
    evaluated_count = 0

    for a in (0, 1):
        for c in (0, 1):
            for v in range(4):
                for d in range(4):
                    r = v + d
                    evaluated_count += 1

                    # Evaluate P0
                    p0_action = evaluate_p0(a=a, v=v, d=d, c=c)
                    if a == 0:
                        assert p0_action == PolicyAction.MONITOR
                    else:
                        assert p0_action == PolicyAction.BLOCK_CONTAIN

                    # Evaluate P1
                    p1_action = evaluate_p1(a=a, v=v, d=d, c=c)
                    if a == 0:
                        assert p1_action == PolicyAction.MONITOR
                    elif r <= 1:
                        assert p1_action == PolicyAction.RATE_LIMIT
                    else:
                        assert p1_action == PolicyAction.BLOCK_CONTAIN

                    # Evaluate P2
                    p2_action = evaluate_p2(a=a, v=v, d=d, c=c)
                    if a == 0:
                        assert p2_action == PolicyAction.MONITOR
                    elif r <= 1:
                        if c == 1:
                            assert p2_action == PolicyAction.RATE_LIMIT
                        else:
                            assert p2_action == PolicyAction.MONITOR
                    else:  # r >= 2
                        if c == 1:
                            assert p2_action == PolicyAction.BLOCK_CONTAIN
                        else:
                            assert p2_action == PolicyAction.RATE_LIMIT

                    # Severity monotonicity: severity(P2) <= severity(P1)
                    sev_p0 = get_action_severity(p0_action)
                    sev_p1 = get_action_severity(p1_action)
                    sev_p2 = get_action_severity(p2_action)
                    assert sev_p2 <= sev_p1

                    # C=1 parity: P2 == P1
                    if c == 1:
                        assert p2_action == p1_action
                        assert sev_p2 == sev_p1

                    # C=0 & A=1 structural 1-level demotion
                    if a == 1 and c == 0:
                        assert sev_p2 == sev_p1 - 1

                    # Evaluate through generic evaluate_policy interface
                    assert evaluate_policy(POLICY_RQ2_P0_ID, a=a, v=v, d=d, c=c) == p0_action
                    assert evaluate_policy(POLICY_RQ2_P1_ID, a=a, v=v, d=d, c=c) == p1_action
                    assert evaluate_policy(POLICY_RQ2_P2_ID, a=a, v=v, d=d, c=c) == p2_action

                    # Evaluate with severity
                    act, sev = evaluate_policy_with_severity(POLICY_RQ2_P2_ID, a=a, v=v, d=d, c=c)
                    assert act == p2_action
                    assert sev == sev_p2

    assert evaluated_count == 64


def test_p0_invariance_to_context_and_consensus() -> None:
    """Verify that P0 produces identical outputs regardless of (V, D, C)."""
    for a in (0, 1):
        expected = PolicyAction.BLOCK_CONTAIN if a == 1 else PolicyAction.MONITOR
        for v in range(4):
            for d in range(4):
                for c in (0, 1):
                    assert evaluate_p0(a=a, v=v, d=d, c=c) == expected


def test_p1_invariance_to_consensus() -> None:
    """Verify that P1 produces identical outputs regardless of consensus C."""
    for a in (0, 1):
        for v in range(4):
            for d in range(4):
                out_c0 = evaluate_p1(a=a, v=v, d=d, c=0)
                out_c1 = evaluate_p1(a=a, v=v, d=d, c=1)
                assert out_c0 == out_c1


def test_input_validation_and_rejection() -> None:
    """Verify strict rejection of invalid input types and out-of-range values."""
    # Invalid A
    with pytest.raises(ValueError, match="A must be integer 0 or 1"):
        evaluate_p0(a=2)
    with pytest.raises(ValueError, match="A must be integer 0 or 1"):
        evaluate_p0(a=-1)
    with pytest.raises(ValueError, match="A must be integer 0 or 1"):
        evaluate_p0(a=True)  # type: ignore[arg-type] # Python bool is subtype of int; strict type check rejects

    # Missing inputs in evaluate_policy
    with pytest.raises(ValueError, match="requires contextual inputs V and D"):
        evaluate_policy(POLICY_RQ2_P1_ID, a=1, v=None, d=0)
    with pytest.raises(ValueError, match="requires detector consensus input C"):
        evaluate_policy(POLICY_RQ2_P2_ID, a=1, v=0, d=0, c=None)

    # Invalid V and D
    with pytest.raises(ValueError, match="V must be integer in \\[0, 3\\]"):
        evaluate_p1(a=1, v=4, d=0)
    with pytest.raises(ValueError, match="D must be integer in \\[0, 3\\]"):
        evaluate_p2(a=1, v=0, d=-1, c=1)

    # Invalid C
    with pytest.raises(ValueError, match="C must be integer 0 or 1"):
        evaluate_p2(a=1, v=0, d=0, c=2)

    # Unsupported policy
    with pytest.raises(ValueError, match="Unsupported policy identifier"):
        evaluate_policy("POLICY-RQ2-P3-001", a=1, v=0, d=0, c=1)


def test_contract_parity() -> None:
    """Assert direct parity with research/contracts/rq2-policy-evaluation-contract.json."""
    repo_root = Path(__file__).resolve().parents[1]
    contract_path = repo_root / "research" / "contracts" / "rq2-policy-evaluation-contract.json"
    assert contract_path.is_file(), f"Contract file not found at {contract_path}"

    with open(contract_path, "r", encoding="utf-8") as f:
        contract = json.load(f)

    policies = contract["policy_definitions"]
    assert policies["P0"]["policy_id"] == POLICY_RQ2_P0_ID
    assert policies["P1"]["policy_id"] == POLICY_RQ2_P1_ID
    assert policies["P2"]["policy_id"] == POLICY_RQ2_P2_ID

    # Severity weights
    weights = policies["action_severity_weights"]
    assert weights["MONITOR"] == ACTION_SEVERITY_WEIGHTS[PolicyAction.MONITOR]
    assert weights["RATE_LIMIT"] == ACTION_SEVERITY_WEIGHTS[PolicyAction.RATE_LIMIT]
    assert weights["BLOCK_CONTAIN"] == ACTION_SEVERITY_WEIGHTS[PolicyAction.BLOCK_CONTAIN]

    # Contexts
    contexts = contract["scenario_and_context_protocol"]["context_regimes"]
    assert contexts["CTX_LOW"]["V"] == CTX_LOW.vulnerability_score
    assert contexts["CTX_LOW"]["D"] == CTX_LOW.device_criticality
    assert contexts["CTX_LOW"]["R"] == CTX_LOW.composite_risk
    assert contexts["CTX_LOW"]["within_unit_weight"] == CTX_LOW.within_unit_weight

    assert contexts["CTX_HIGH"]["V"] == CTX_HIGH.vulnerability_score
    assert contexts["CTX_HIGH"]["D"] == CTX_HIGH.device_criticality
    assert contexts["CTX_HIGH"]["R"] == CTX_HIGH.composite_risk
    assert contexts["CTX_HIGH"]["within_unit_weight"] == CTX_HIGH.within_unit_weight
