"""Explicit score-to-policy mapping for the separate operational detector."""

from __future__ import annotations

from dataclasses import dataclass

OPERATIONAL_POLICY_VERSION = "LIVE_OPERATIONAL_V1_POLICY_001"


@dataclass(frozen=True)
class OperationalRiskDecision:
    risk_level: str
    action_proposed: str
    score_interpretation: str
    validated_for_action: bool = False


class OperationalRiskPolicy:
    """Conservative mapping; no research-calibrated threshold is reused."""

    version = OPERATIONAL_POLICY_VERSION

    def evaluate(self, *, score: float, threshold: float) -> OperationalRiskDecision:
        if score <= threshold:
            return OperationalRiskDecision("OBSERVED_BASELINE", "MONITOR", "score_at_or_below_validation_threshold")
        return OperationalRiskDecision(
            "ELEVATED_ENGINEERING_SIGNAL",
            "BLOCK_CONTAIN_PROPOSED",
            "score_above_operational_validation_threshold_requires_stage_b_authorization",
        )

