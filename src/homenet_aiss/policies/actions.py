"""Governed action vocabulary and severity weights for RQ2 response policies."""

from __future__ import annotations

from enum import IntEnum
from typing import Final


class PolicyAction(IntEnum):
    """Governed response policy action enumeration with intrinsic severity ordering.

    Severity Ordering:
      - MONITOR (0): Passive observation; no traffic restriction.
      - RATE_LIMIT (1): Constrained bandwidth/connection throttling.
      - BLOCK_CONTAIN (2): Host firewall packet filtering (DROP).

    Terminology Note:
      BLOCK_CONTAIN denotes host-level firewall containment / traffic dropping.
      It does NOT denote VLAN isolation, network quarantine, or physical disconnection.
      REDIRECT is reserved and not exercised in primary RQ2.
    """

    MONITOR = 0
    RATE_LIMIT = 1
    BLOCK_CONTAIN = 2


ACTION_SEVERITY_WEIGHTS: Final[dict[PolicyAction, int]] = {
    PolicyAction.MONITOR: 0,
    PolicyAction.RATE_LIMIT: 1,
    PolicyAction.BLOCK_CONTAIN: 2,
}


def get_action_severity(action: PolicyAction) -> int:
    """Return the integer severity weight for a governed policy action."""
    if not isinstance(action, PolicyAction):
        raise TypeError(f"Expected PolicyAction, got {type(action).__name__}")
    return ACTION_SEVERITY_WEIGHTS[action]
