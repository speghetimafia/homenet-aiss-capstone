"""Deterministic matched row evaluator for RQ2 offline policy evaluation.

Consumes a traffic unit's detector signals and evaluates P0, P1, and P2
under BOTH canonical controlled contexts (CTX_LOW, CTX_HIGH) for one AE model realization.

Invariants:
  - Detector signals (A, AE_decision, C) are computed ONCE per traffic unit / seed.
  - Context is a controlled experimental factor, not an input to detector inference.
  - Policy decisions delegate strictly to the pure policy primitives (actions, evaluator).
  - Severity weights match: MONITOR=0, RATE_LIMIT=1, BLOCK_CONTAIN=2.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final, Sequence

from homenet_aiss.evaluation.detector_adapter import DetectorSignals
from homenet_aiss.policies.actions import PolicyAction, get_action_severity
from homenet_aiss.policies.context import (
    CTX_HIGH,
    CTX_LOW,
    PRIMARY_CONTROLLED_CONTEXTS,
    ControlledContext,
)
from homenet_aiss.policies.evaluator import evaluate_p0, evaluate_p1, evaluate_p2


@dataclass(frozen=True)
class ContextEvaluationResult:
    """Evaluation result for one controlled context regime."""

    context_id: str
    vulnerability_score: int
    device_criticality: int
    composite_risk: int
    within_unit_weight: float
    p0_action: PolicyAction
    p1_action: PolicyAction
    p2_action: PolicyAction
    p0_action_weight: int
    p1_action_weight: int
    p2_action_weight: int


@dataclass(frozen=True)
class MatchedRowEvaluation:
    """Immutable record of matched P0/P1/P2 evaluation across controlled contexts for one traffic unit."""

    traffic_unit_id: str
    device_name: str
    source_file_id: str
    source_order_index: int
    partition: str
    ground_truth: int  # 0 = Benign, 1 = Attack
    attack_family: str | None
    attack_subtype: str | None
    ae_seed: int
    a: int
    if_decision: int
    ae_decision: int
    c: int
    context_results: tuple[ContextEvaluationResult, ...]

    def __post_init__(self) -> None:
        if len(self.context_results) != 2:
            raise ValueError(f"Expected exactly 2 context results (CTX_LOW, CTX_HIGH), got {len(self.context_results)}")
        if self.ground_truth not in (0, 1):
            raise ValueError(f"ground_truth must be 0 or 1, got {self.ground_truth}")

    @property
    def ucr_contribution_p0(self) -> float | None:
        """Weighted BLOCK_CONTAIN indicator on benign traffic for P0 (None if attack / not applicable)."""
        if self.ground_truth != 0:
            return None
        return sum(
            ctx.within_unit_weight * float(ctx.p0_action == PolicyAction.BLOCK_CONTAIN)
            for ctx in self.context_results
        )

    @property
    def ucr_contribution_p1(self) -> float | None:
        """Weighted BLOCK_CONTAIN indicator on benign traffic for P1 (None if attack / not applicable)."""
        if self.ground_truth != 0:
            return None
        return sum(
            ctx.within_unit_weight * float(ctx.p1_action == PolicyAction.BLOCK_CONTAIN)
            for ctx in self.context_results
        )

    @property
    def ucr_contribution_p2(self) -> float | None:
        """Weighted BLOCK_CONTAIN indicator on benign traffic for P2 (None if attack / not applicable)."""
        if self.ground_truth != 0:
            return None
        return sum(
            ctx.within_unit_weight * float(ctx.p2_action == PolicyAction.BLOCK_CONTAIN)
            for ctx in self.context_results
        )

    @property
    def acr_contribution_p0(self) -> float | None:
        """Weighted BLOCK_CONTAIN indicator on attack traffic for P0 (None if benign / not applicable)."""
        if self.ground_truth != 1:
            return None
        return sum(
            ctx.within_unit_weight * float(ctx.p0_action == PolicyAction.BLOCK_CONTAIN)
            for ctx in self.context_results
        )

    @property
    def acr_contribution_p1(self) -> float | None:
        """Weighted BLOCK_CONTAIN indicator on attack traffic for P1 (None if benign / not applicable)."""
        if self.ground_truth != 1:
            return None
        return sum(
            ctx.within_unit_weight * float(ctx.p1_action == PolicyAction.BLOCK_CONTAIN)
            for ctx in self.context_results
        )

    @property
    def acr_contribution_p2(self) -> float | None:
        """Weighted BLOCK_CONTAIN indicator on attack traffic for P2 (None if benign / not applicable)."""
        if self.ground_truth != 1:
            return None
        return sum(
            ctx.within_unit_weight * float(ctx.p2_action == PolicyAction.BLOCK_CONTAIN)
            for ctx in self.context_results
        )

    @property
    def acs_contribution_p0(self) -> float:
        """Weighted Action Severity score for P0 (applicable to all traffic)."""
        return sum(
            ctx.within_unit_weight * float(ctx.p0_action_weight)
            for ctx in self.context_results
        )

    @property
    def acs_contribution_p1(self) -> float:
        """Weighted Action Severity score for P1 (applicable to all traffic)."""
        return sum(
            ctx.within_unit_weight * float(ctx.p1_action_weight)
            for ctx in self.context_results
        )

    @property
    def acs_contribution_p2(self) -> float:
        """Weighted Action Severity score for P2 (applicable to all traffic)."""
        return sum(
            ctx.within_unit_weight * float(ctx.p2_action_weight)
            for ctx in self.context_results
        )

    @property
    def d_ucr(self) -> float | None:
        """Paired UCR difference: UCR(P2) - UCR(P1) (in [-0.5, 0.0] for benign; None for attack / not applicable)."""
        if self.ground_truth != 0:
            return None
        assert self.ucr_contribution_p2 is not None and self.ucr_contribution_p1 is not None
        return self.ucr_contribution_p2 - self.ucr_contribution_p1

    @property
    def d_acr(self) -> float | None:
        """Paired ACR difference: ACR(P2) - ACR(P1) (in [-0.5, 0.0] for attack; None for benign / not applicable)."""
        if self.ground_truth != 1:
            return None
        assert self.acr_contribution_p2 is not None and self.acr_contribution_p1 is not None
        return self.acr_contribution_p2 - self.acr_contribution_p1

    @property
    def d_acs(self) -> float:
        """Paired ACS difference: ACS(P2) - ACS(P1) (in [-1.0, 0.0] for all traffic)."""
        return self.acs_contribution_p2 - self.acs_contribution_p1


def format_traffic_unit_id(
    device_name: str,
    source_file_id: str,
    partition: str,
    source_order_index: int,
) -> str:
    """Constructs a deterministic canonical traffic unit identifier."""
    return f"{device_name}:{source_file_id}:{partition}:{source_order_index}"


class MatchedRowEvaluator:
    """Evaluates matched policies P0, P1, and P2 across governed controlled contexts."""

    def __init__(
        self,
        contexts: Sequence[ControlledContext] = PRIMARY_CONTROLLED_CONTEXTS,
    ) -> None:
        if len(contexts) != 2:
            raise ValueError(f"MatchedRowEvaluator requires exactly 2 context regimes, got {len(contexts)}")
        self.contexts = tuple(contexts)

    def evaluate_row(
        self,
        device_name: str,
        source_file_id: str,
        source_order_index: int,
        partition: str,
        ground_truth: int,
        signals: DetectorSignals,
        attack_family: str | None = None,
        attack_subtype: str | None = None,
        traffic_unit_id: str | None = None,
    ) -> MatchedRowEvaluation:
        """Evaluates matched policies P0, P1, and P2 under both contexts for a single traffic unit.

        Args:
            device_name: Canonical device identifier.
            source_file_id: Canonical source file identifier.
            source_order_index: 0-indexed row position in source file.
            partition: Dataset partition (e.g. BENIGN_VALIDATION, BENIGN_FINAL_TEST, ATTACK_FINAL_TEST).
            ground_truth: 0 for Benign normality, 1 for Attack.
            signals: Precomputed DetectorSignals record for this row and AE seed.
            attack_family: Optional attack family ("gafgyt", "mirai", or None for benign).
            attack_subtype: Optional attack subtype (e.g. "combo", "scan", or None for benign).
            traffic_unit_id: Optional explicit traffic unit ID (constructed deterministically if omitted).

        Returns:
            Immutable MatchedRowEvaluation record.
        """
        if traffic_unit_id is None:
            traffic_unit_id = format_traffic_unit_id(
                device_name=device_name,
                source_file_id=source_file_id,
                partition=partition,
                source_order_index=source_order_index,
            )

        context_evaluations: list[ContextEvaluationResult] = []

        for ctx in self.contexts:
            # P0: Anomaly only (ignores V, D, C)
            p0_act = evaluate_p0(a=signals.a)
            # P1: Contextual (ignores C)
            p1_act = evaluate_p1(a=signals.a, v=ctx.vulnerability_score, d=ctx.device_criticality)
            # P2: Contextual + Consensus-gated
            p2_act = evaluate_p2(
                a=signals.a,
                v=ctx.vulnerability_score,
                d=ctx.device_criticality,
                c=signals.c,
            )

            p0_wt = get_action_severity(p0_act)
            p1_wt = get_action_severity(p1_act)
            p2_wt = get_action_severity(p2_act)

            context_evaluations.append(
                ContextEvaluationResult(
                    context_id=ctx.context_id,
                    vulnerability_score=ctx.vulnerability_score,
                    device_criticality=ctx.device_criticality,
                    composite_risk=ctx.composite_risk,
                    within_unit_weight=ctx.within_unit_weight,
                    p0_action=p0_act,
                    p1_action=p1_act,
                    p2_action=p2_act,
                    p0_action_weight=p0_wt,
                    p1_action_weight=p1_wt,
                    p2_action_weight=p2_wt,
                )
            )

        return MatchedRowEvaluation(
            traffic_unit_id=traffic_unit_id,
            device_name=device_name,
            source_file_id=source_file_id,
            source_order_index=source_order_index,
            partition=partition,
            ground_truth=ground_truth,
            attack_family=attack_family,
            attack_subtype=attack_subtype,
            ae_seed=signals.ae_seed,
            a=signals.a,
            if_decision=signals.if_decision,
            ae_decision=signals.ae_decision,
            c=signals.c,
            context_results=tuple(context_evaluations),
        )
