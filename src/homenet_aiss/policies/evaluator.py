"""Deterministic decision logic for RQ2 response policies (P0, P1, P2).

Policies:
  - P0 (Anomaly-only baseline):
      Inputs: A
      Logic: A=0 -> MONITOR; A=1 -> BLOCK_CONTAIN
  - P1 (Contextual baseline):
      Inputs: A, V, D (R = V + D)
      Logic: A=0 -> MONITOR; A=1 and R<=1 -> RATE_LIMIT; A=1 and R>=2 -> BLOCK_CONTAIN
  - P2 (Contextual + Consensus-gated policy):
      Inputs: A, V, D, C (R = V + D)
      Logic: A=0 -> MONITOR
             A=1 and R<=1 and C=1 -> RATE_LIMIT
             A=1 and R<=1 and C=0 -> MONITOR
             A=1 and R>=2 and C=1 -> BLOCK_CONTAIN
             A=1 and R>=2 and C=0 -> RATE_LIMIT

Structural Monotonicity Property:
  P2 differs from P1 ONLY through demotion on detector disagreement (C=0).
  Therefore, severity(P2) <= severity(P1) holds for all valid inputs.
  This structural demotion yields Delta_UCR <= 0, Delta_ACR <= 0, and Delta_ACS <= 0
  by mathematical construction.
"""

from __future__ import annotations

from typing import Final

from homenet_aiss.policies.actions import PolicyAction, get_action_severity

POLICY_RQ2_P0_ID: Final[str] = "POLICY-RQ2-P0-001"
POLICY_RQ2_P1_ID: Final[str] = "POLICY-RQ2-P1-001"
POLICY_RQ2_P2_ID: Final[str] = "POLICY-RQ2-P2-001"

SUPPORTED_POLICY_IDS: Final[frozenset[str]] = frozenset(
    {POLICY_RQ2_P0_ID, POLICY_RQ2_P1_ID, POLICY_RQ2_P2_ID, "P0", "P1", "P2"}
)


def _validate_binary_signal(name: str, val: int) -> int:
    """Validate that a signal is strictly integer 0 or 1."""
    if type(val) is not int or val not in (0, 1):
        raise ValueError(f"{name} must be integer 0 or 1, got {val!r} of type {type(val).__name__}")
    return val


def _validate_context_ordinal(name: str, val: int) -> int:
    """Validate that a contextual score is an integer in [0, 3]."""
    if type(val) is not int or not (0 <= val <= 3):
        raise ValueError(f"{name} must be integer in [0, 3], got {val!r} of type {type(val).__name__}")
    return val


def evaluate_p0(
    a: int,
    v: int | None = None,
    d: int | None = None,
    c: int | None = None,
) -> PolicyAction:
    """Evaluate Policy P0 (Anomaly-only baseline).

    P0 depends strictly on anomaly decision A. Context (V, D) and consensus C
    are completely ignored.
    """
    valid_a = _validate_binary_signal("A", a)
    return PolicyAction.BLOCK_CONTAIN if valid_a == 1 else PolicyAction.MONITOR


def evaluate_p1(
    a: int,
    v: int,
    d: int,
    c: int | None = None,
) -> PolicyAction:
    """Evaluate Policy P1 (Contextual baseline).

    P1 evaluates anomaly decision A and composite risk R = V + D.
    Detector consensus C is completely ignored.
    """
    valid_a = _validate_binary_signal("A", a)
    if valid_a == 0:
        return PolicyAction.MONITOR

    valid_v = _validate_context_ordinal("V", v)
    valid_d = _validate_context_ordinal("D", d)
    r = valid_v + valid_d

    return PolicyAction.RATE_LIMIT if r <= 1 else PolicyAction.BLOCK_CONTAIN


def evaluate_p2(
    a: int,
    v: int,
    d: int,
    c: int,
) -> PolicyAction:
    """Evaluate Policy P2 (Contextual + Consensus-gated policy).

    P2 evaluates anomaly decision A, composite risk R = V + D, and detector consensus C.
    When C=0 (disagreement / low reliability proxy), the action is demoted by 1 severity level:
      - Low risk (R<=1): RATE_LIMIT -> MONITOR
      - High risk (R>=2): BLOCK_CONTAIN -> RATE_LIMIT
    """
    valid_a = _validate_binary_signal("A", a)
    if valid_a == 0:
        return PolicyAction.MONITOR

    valid_v = _validate_context_ordinal("V", v)
    valid_d = _validate_context_ordinal("D", d)
    valid_c = _validate_binary_signal("C", c)
    r = valid_v + valid_d

    if r <= 1:
        return PolicyAction.RATE_LIMIT if valid_c == 1 else PolicyAction.MONITOR
    else:
        return PolicyAction.BLOCK_CONTAIN if valid_c == 1 else PolicyAction.RATE_LIMIT


def evaluate_policy(
    policy_id: str,
    a: int,
    v: int | None = None,
    d: int | None = None,
    c: int | None = None,
) -> PolicyAction:
    """Evaluate a governed policy by identifier with scalar inputs.

    Args:
        policy_id: Policy identifier ("POLICY-RQ2-P0-001" | "P0", "POLICY-RQ2-P1-001" | "P1", "POLICY-RQ2-P2-001" | "P2").
        a: Primary detector anomaly decision (0 or 1).
        v: Vulnerability score (0..3, required for P1 and P2).
        d: Device criticality score (0..3, required for P1 and P2).
        c: Detector consensus agreement proxy (0 or 1, required for P2).

    Returns:
        The evaluated PolicyAction.
    """
    if policy_id in (POLICY_RQ2_P0_ID, "P0"):
        return evaluate_p0(a=a, v=v, d=d, c=c)
    elif policy_id in (POLICY_RQ2_P1_ID, "P1"):
        if v is None or d is None:
            raise ValueError(f"Policy {policy_id} requires contextual inputs V and D.")
        return evaluate_p1(a=a, v=v, d=d, c=c)
    elif policy_id in (POLICY_RQ2_P2_ID, "P2"):
        if v is None or d is None:
            raise ValueError(f"Policy {policy_id} requires contextual inputs V and D.")
        if c is None:
            raise ValueError(f"Policy {policy_id} requires detector consensus input C.")
        return evaluate_p2(a=a, v=v, d=d, c=c)
    else:
        raise ValueError(f"Unsupported policy identifier: {policy_id!r}. Must be one of {sorted(SUPPORTED_POLICY_IDS)}")


def evaluate_policy_with_severity(
    policy_id: str,
    a: int,
    v: int | None = None,
    d: int | None = None,
    c: int | None = None,
) -> tuple[PolicyAction, int]:
    """Evaluate a governed policy and return both the Action and its severity weight."""
    action = evaluate_policy(policy_id=policy_id, a=a, v=v, d=d, c=c)
    severity = get_action_severity(action)
    return action, severity
