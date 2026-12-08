"""Controlled context value objects for RQ2 offline matched policy evaluation.

Primary Context Protocol:
  - CTX_LOW: V=0, D=0 -> R=0 (within-unit weight = 0.5)
  - CTX_HIGH: V=1, D=1 -> R=2 (within-unit weight = 0.5)

Scientific Boundary:
  Controlled contexts are experimental factors providing deterministic coverage
  across policy decision branches (R <= 1 vs R >= 2). They are NOT empirical
  estimates of real-world device vulnerability (CVE/CVSS) or asset risk prevalence.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final, Tuple


@dataclass(frozen=True)
class ControlledContext:
    """Immutable controlled context regime."""

    context_id: str
    vulnerability_score: int  # V in {0, 1, 2, 3}
    device_criticality: int  # D in {0, 1, 2, 3}
    composite_risk: int  # R = V + D in {0, 1, 2, 3, 4, 5, 6}
    within_unit_weight: float  # weight in (0.0, 1.0]

    def __post_init__(self) -> None:
        if type(self.vulnerability_score) is not int or not (0 <= self.vulnerability_score <= 3):
            raise ValueError(f"Vulnerability score V must be an int in [0, 3], got {self.vulnerability_score!r}")
        if type(self.device_criticality) is not int or not (0 <= self.device_criticality <= 3):
            raise ValueError(f"Device criticality D must be an int in [0, 3], got {self.device_criticality!r}")
        expected_r = self.vulnerability_score + self.device_criticality
        if self.composite_risk != expected_r:
            raise ValueError(
                f"Composite risk R must equal V + D ({expected_r}), got {self.composite_risk!r}"
            )
        if not (0.0 < self.within_unit_weight <= 1.0):
            raise ValueError(
                f"within_unit_weight must be in (0.0, 1.0], got {self.within_unit_weight!r}"
            )


# Canonical governed primary context regimes
CTX_LOW: Final[ControlledContext] = ControlledContext(
    context_id="CTX_LOW",
    vulnerability_score=0,
    device_criticality=0,
    composite_risk=0,
    within_unit_weight=0.5,
)

CTX_HIGH: Final[ControlledContext] = ControlledContext(
    context_id="CTX_HIGH",
    vulnerability_score=1,
    device_criticality=1,
    composite_risk=2,
    within_unit_weight=0.5,
)

PRIMARY_CONTROLLED_CONTEXTS: Final[Tuple[ControlledContext, ControlledContext]] = (
    CTX_LOW,
    CTX_HIGH,
)
