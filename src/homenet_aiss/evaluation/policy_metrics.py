"""Governed policy metrics and hierarchical macro aggregation for RQ2.

Calculates row-level and hierarchical macro metrics:
  - UCR (Unnecessary Containment Rate on benign traffic)
  - ACR (Attack Containment Rate on attack traffic)
  - ACS (Action Severity Score on benign/attack traffic)
  - Paired contrasts: Delta_UCR, Delta_ACR, Delta_ACS (P2 - P1)

Governed Aggregation Hierarchies:
  - Benign:
      row -> device mean -> equal-device macro (1/9 per device)
  - Attack:
      row -> subtype mean -> family mean (equal subtype weighting)
          -> device mean (50/50 for dual-family, 100% Gafgyt for single-family)
          -> equal-device macro (1/9 per device)

Scientific & Engineering Invariants:
  - Metric contrasts are strictly P2 - P1.
  - d_UCR <= 0, d_ACR <= 0, d_ACS <= 0 for all valid inputs.
  - Streaming accumulator design: O(1) memory per stratum for 6.5M+ attack rows.
  - Formal vs partial mode: formal mode strictly requires all 9 devices.
  - No resampling, bootstrap, or hypothesis testing in this layer.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Final, Iterable, Sequence

from homenet_aiss.evaluation.detector_adapter import GOVERNED_AE_SEEDS, GOVERNED_DEVICES
from homenet_aiss.evaluation.row_evaluator import MatchedRowEvaluation

# Single-family devices only have Gafgyt (no Mirai)
SINGLE_FAMILY_DEVICES: Final[frozenset[str]] = frozenset(
    {"Ennio_Doorbell", "Samsung_SNH_1011_N_Webcam"}
)

DUAL_FAMILY_DEVICES: Final[frozenset[str]] = frozenset(
    set(GOVERNED_DEVICES) - SINGLE_FAMILY_DEVICES
)

# Combined ACS weighting across distinct benign/attack populations is intentionally not defined by contract
COMBINED_ACS_POPULATION_WEIGHTING: Final[str] = "NOT_DEFINED"


def canonicalize_family_name(family: str | None) -> str | None:
    """Normalizes attack family name to canonical TitleCase ('Gafgyt', 'Mirai')."""
    if family is None:
        return None
    cleaned = family.strip().lower()
    if cleaned in ("gafgyt", "bashlite"):
        return "Gafgyt"
    elif cleaned == "mirai":
        return "Mirai"
    return family.strip()


def canonicalize_subtype_name(subtype: str | None) -> str | None:
    """Normalizes attack subtype name to lowercase."""
    if subtype is None:
        return None
    return subtype.strip().lower()


@dataclass(frozen=True)
class PolicyTripletMetrics:
    """Metric values for policies P0, P1, and P2."""

    p0: float
    p1: float
    p2: float

    @property
    def delta_p2_p1(self) -> float:
        """Paired difference: P2 - P1."""
        return self.p2 - self.p1


@dataclass(frozen=True)
class DeviceBenignMetrics:
    """Aggregated benign metrics for a single device and AE seed."""

    device_name: str
    ae_seed: int
    row_count: int
    ucr: PolicyTripletMetrics
    acs: PolicyTripletMetrics

    @property
    def delta_ucr(self) -> float:
        return self.ucr.delta_p2_p1

    @property
    def delta_acs(self) -> float:
        return self.acs.delta_p2_p1


@dataclass(frozen=True)
class SubtypeAttackMetrics:
    """Aggregated attack metrics for a single (device, family, subtype, seed) stratum."""

    device_name: str
    family_name: str
    subtype_name: str
    ae_seed: int
    row_count: int
    acr: PolicyTripletMetrics
    acs: PolicyTripletMetrics

    @property
    def delta_acr(self) -> float:
        return self.acr.delta_p2_p1

    @property
    def delta_acs(self) -> float:
        return self.acs.delta_p2_p1


@dataclass(frozen=True)
class FamilyAttackMetrics:
    """Aggregated attack metrics for a family within a device (equal subtype weighting)."""

    device_name: str
    family_name: str
    ae_seed: int
    subtypes: tuple[SubtypeAttackMetrics, ...]
    acr: PolicyTripletMetrics
    acs: PolicyTripletMetrics

    @property
    def delta_acr(self) -> float:
        return self.acr.delta_p2_p1

    @property
    def delta_acs(self) -> float:
        return self.acs.delta_p2_p1


@dataclass(frozen=True)
class DeviceAttackMetrics:
    """Aggregated attack metrics for a device (50/50 family weighting or 100% Gafgyt)."""

    device_name: str
    ae_seed: int
    families: tuple[FamilyAttackMetrics, ...]
    acr: PolicyTripletMetrics
    acs: PolicyTripletMetrics

    @property
    def delta_acr(self) -> float:
        return self.acr.delta_p2_p1

    @property
    def delta_acs(self) -> float:
        return self.acs.delta_p2_p1


@dataclass(frozen=True)
class SeedMacroMetrics:
    """Macro-aggregated metrics across 9 devices for a single AE seed realization."""

    ae_seed: int
    device_benign: tuple[DeviceBenignMetrics, ...]
    device_attack: tuple[DeviceAttackMetrics, ...]
    macro_ucr: PolicyTripletMetrics
    macro_acr: PolicyTripletMetrics
    macro_benign_acs: PolicyTripletMetrics
    macro_attack_acs: PolicyTripletMetrics

    @property
    def delta_ucr(self) -> float:
        """Primary Macro Delta_UCR_s = Macro_UCR(P2) - Macro_UCR(P1)."""
        return self.macro_ucr.delta_p2_p1

    @property
    def delta_acr(self) -> float:
        """Primary Macro Delta_ACR_s = Macro_ACR(P2) - Macro_ACR(P1)."""
        return self.macro_acr.delta_p2_p1

    @property
    def delta_benign_acs(self) -> float:
        """Macro Delta_ACS_s on Benign = Macro_ACS_Benign(P2) - Macro_ACS_Benign(P1)."""
        return self.macro_benign_acs.delta_p2_p1

    @property
    def delta_attack_acs(self) -> float:
        """Macro Delta_ACS_s on Attack = Macro_ACS_Attack(P2) - Macro_ACS_Attack(P1)."""
        return self.macro_attack_acs.delta_p2_p1


@dataclass(frozen=True)
class HierarchicalMetricsSummary:
    """Complete multi-seed hierarchical evaluation summary."""

    seed_macros: tuple[SeedMacroMetrics, ...]
    is_formal_complete: bool


class _StratumAccumulator:
    """Internal O(1) streaming accumulator for a single leaf stratum."""

    def __init__(self) -> None:
        self.count: int = 0
        self.sum_ucr_p0: float = 0.0
        self.sum_ucr_p1: float = 0.0
        self.sum_ucr_p2: float = 0.0
        self.sum_acr_p0: float = 0.0
        self.sum_acr_p1: float = 0.0
        self.sum_acr_p2: float = 0.0
        self.sum_acs_p0: float = 0.0
        self.sum_acs_p1: float = 0.0
        self.sum_acs_p2: float = 0.0

    def update(self, row: MatchedRowEvaluation) -> None:
        self.count += 1
        if row.ground_truth == 0:
            if (
                row.ucr_contribution_p0 is None
                or row.ucr_contribution_p1 is None
                or row.ucr_contribution_p2 is None
            ):
                raise ValueError(f"Benign row {row.traffic_unit_id} must have non-None UCR contributions.")
            self.sum_ucr_p0 += row.ucr_contribution_p0
            self.sum_ucr_p1 += row.ucr_contribution_p1
            self.sum_ucr_p2 += row.ucr_contribution_p2
        elif row.ground_truth == 1:
            if (
                row.acr_contribution_p0 is None
                or row.acr_contribution_p1 is None
                or row.acr_contribution_p2 is None
            ):
                raise ValueError(f"Attack row {row.traffic_unit_id} must have non-None ACR contributions.")
            self.sum_acr_p0 += row.acr_contribution_p0
            self.sum_acr_p1 += row.acr_contribution_p1
            self.sum_acr_p2 += row.acr_contribution_p2
        else:
            raise ValueError(f"Invalid ground_truth {row.ground_truth} for row {row.traffic_unit_id}")

        self.sum_acs_p0 += row.acs_contribution_p0
        self.sum_acs_p1 += row.acs_contribution_p1
        self.sum_acs_p2 += row.acs_contribution_p2


class PolicyMetricsAccumulator:
    """Streaming, memory-efficient accumulator for RQ2 hierarchical metric aggregation."""

    def __init__(self, formal_mode: bool = False) -> None:
        self.formal_mode = formal_mode
        # Benign accumulators: (device_name, ae_seed) -> _StratumAccumulator
        self._benign_accum: dict[tuple[str, int], _StratumAccumulator] = {}
        # Attack accumulators: (device_name, family_name, subtype_name, ae_seed) -> _StratumAccumulator
        self._attack_accum: dict[tuple[str, str, str, int], _StratumAccumulator] = {}

    def update(self, row: MatchedRowEvaluation) -> None:
        """Accumulates a single matched row evaluation."""
        if row.ground_truth not in (0, 1):
            raise ValueError(f"Unknown ground_truth: {row.ground_truth}")

        dev = row.device_name
        seed = row.ae_seed

        if row.ground_truth == 0:
            key_b = (dev, seed)
            if key_b not in self._benign_accum:
                self._benign_accum[key_b] = _StratumAccumulator()
            self._benign_accum[key_b].update(row)
        else:
            fam = canonicalize_family_name(row.attack_family)
            sub = canonicalize_subtype_name(row.attack_subtype)
            if fam is None or sub is None:
                raise ValueError(f"Attack row missing family ({row.attack_family}) or subtype ({row.attack_subtype})")
            key_a = (dev, fam, sub, seed)
            if key_a not in self._attack_accum:
                self._attack_accum[key_a] = _StratumAccumulator()
            self._attack_accum[key_a].update(row)

    def update_batch(self, rows: Iterable[MatchedRowEvaluation]) -> None:
        """Accumulates a sequence of matched row evaluations."""
        for row in rows:
            self.update(row)

    def finalize(self) -> HierarchicalMetricsSummary:
        """Computes hierarchical macro aggregations across all accumulated seeds and devices."""
        # Find all active seeds
        benign_seeds = {s for (_, s) in self._benign_accum.keys()}
        attack_seeds = {s for (_, _, _, s) in self._attack_accum.keys()}
        all_seeds = sorted(benign_seeds | attack_seeds)

        if not all_seeds:
            all_seeds = list(GOVERNED_AE_SEEDS) if self.formal_mode else []

        seed_summaries: list[SeedMacroMetrics] = []

        for seed in all_seeds:
            # 1. Benign Device Aggregations
            dev_benign_list: list[DeviceBenignMetrics] = []
            active_benign_devs = sorted({d for (d, s) in self._benign_accum.keys() if s == seed})
            if self.formal_mode:
                active_benign_devs = list(GOVERNED_DEVICES)

            for dev in active_benign_devs:
                acc_b = self._benign_accum.get((dev, seed))
                if acc_b is None or acc_b.count == 0:
                    if self.formal_mode:
                        raise ValueError(f"Formal mode missing benign rows for device {dev} seed {seed}")
                    continue
                n = float(acc_b.count)
                dev_benign_list.append(
                    DeviceBenignMetrics(
                        device_name=dev,
                        ae_seed=seed,
                        row_count=acc_b.count,
                        ucr=PolicyTripletMetrics(
                            p0=acc_b.sum_ucr_p0 / n,
                            p1=acc_b.sum_ucr_p1 / n,
                            p2=acc_b.sum_ucr_p2 / n,
                        ),
                        acs=PolicyTripletMetrics(
                            p0=acc_b.sum_acs_p0 / n,
                            p1=acc_b.sum_acs_p1 / n,
                            p2=acc_b.sum_acs_p2 / n,
                        ),
                    )
                )

            # 2. Attack Hierarchy Aggregation: Subtype -> Family -> Device
            dev_attack_list: list[DeviceAttackMetrics] = []
            active_attack_devs = sorted({d for (d, _, _, s) in self._attack_accum.keys() if s == seed})
            if self.formal_mode:
                active_attack_devs = list(GOVERNED_DEVICES)

            for dev in active_attack_devs:
                # Find families for this device
                fam_names = sorted({f for (d, f, _, s) in self._attack_accum.keys() if d == dev and s == seed})
                if self.formal_mode:
                    if dev in SINGLE_FAMILY_DEVICES:
                        fam_names = ["Gafgyt"]
                    else:
                        fam_names = ["Gafgyt", "Mirai"]

                fam_list: list[FamilyAttackMetrics] = []
                for fam in fam_names:
                    # Find subtypes for this family
                    sub_names = sorted(
                        {sub for (d, f, sub, s) in self._attack_accum.keys() if d == dev and f == fam and s == seed}
                    )
                    sub_list: list[SubtypeAttackMetrics] = []
                    for sub in sub_names:
                        acc_a = self._attack_accum.get((dev, fam, sub, seed))
                        if acc_a is None or acc_a.count == 0:
                            if self.formal_mode:
                                raise ValueError(f"Formal mode missing attack stratum: {dev}/{fam}/{sub} seed {seed}")
                            continue
                        na = float(acc_a.count)
                        sub_list.append(
                            SubtypeAttackMetrics(
                                device_name=dev,
                                family_name=fam,
                                subtype_name=sub,
                                ae_seed=seed,
                                row_count=acc_a.count,
                                acr=PolicyTripletMetrics(
                                    p0=acc_a.sum_acr_p0 / na,
                                    p1=acc_a.sum_acr_p1 / na,
                                    p2=acc_a.sum_acr_p2 / na,
                                ),
                                acs=PolicyTripletMetrics(
                                    p0=acc_a.sum_acs_p0 / na,
                                    p1=acc_a.sum_acs_p1 / na,
                                    p2=acc_a.sum_acs_p2 / na,
                                ),
                            )
                        )

                    if not sub_list:
                        if self.formal_mode:
                            raise ValueError(f"Formal mode missing attack subtypes for {dev}/{fam}")
                        continue

                    # Equal subtype unweighted average
                    k_sub = float(len(sub_list))
                    fam_acr = PolicyTripletMetrics(
                        p0=sum(s.acr.p0 for s in sub_list) / k_sub,
                        p1=sum(s.acr.p1 for s in sub_list) / k_sub,
                        p2=sum(s.acr.p2 for s in sub_list) / k_sub,
                    )
                    fam_acs = PolicyTripletMetrics(
                        p0=sum(s.acs.p0 for s in sub_list) / k_sub,
                        p1=sum(s.acs.p1 for s in sub_list) / k_sub,
                        p2=sum(s.acs.p2 for s in sub_list) / k_sub,
                    )
                    fam_list.append(
                        FamilyAttackMetrics(
                            device_name=dev,
                            family_name=fam,
                            ae_seed=seed,
                            subtypes=tuple(sub_list),
                            acr=fam_acr,
                            acs=fam_acs,
                        )
                    )

                if not fam_list:
                    if self.formal_mode:
                        raise ValueError(f"Formal mode missing attack families for {dev}")
                    continue

                # Family weighting within device: 50/50 for dual-family, 100% Gafgyt for single-family
                if dev in SINGLE_FAMILY_DEVICES or len(fam_list) == 1:
                    dev_acr = fam_list[0].acr
                    dev_acs = fam_list[0].acs
                else:
                    gafgyt_fam = next((f for f in fam_list if f.family_name == "Gafgyt"), None)
                    mirai_fam = next((f for f in fam_list if f.family_name == "Mirai"), None)
                    if gafgyt_fam is not None and mirai_fam is not None:
                        dev_acr = PolicyTripletMetrics(
                            p0=0.5 * gafgyt_fam.acr.p0 + 0.5 * mirai_fam.acr.p0,
                            p1=0.5 * gafgyt_fam.acr.p1 + 0.5 * mirai_fam.acr.p1,
                            p2=0.5 * gafgyt_fam.acr.p2 + 0.5 * mirai_fam.acr.p2,
                        )
                        dev_acs = PolicyTripletMetrics(
                            p0=0.5 * gafgyt_fam.acs.p0 + 0.5 * mirai_fam.acs.p0,
                            p1=0.5 * gafgyt_fam.acs.p1 + 0.5 * mirai_fam.acs.p1,
                            p2=0.5 * gafgyt_fam.acs.p2 + 0.5 * mirai_fam.acs.p2,
                        )
                    else:
                        # Fallback for partial fixtures
                        k_fam = float(len(fam_list))
                        dev_acr = PolicyTripletMetrics(
                            p0=sum(f.acr.p0 for f in fam_list) / k_fam,
                            p1=sum(f.acr.p1 for f in fam_list) / k_fam,
                            p2=sum(f.acr.p2 for f in fam_list) / k_fam,
                        )
                        dev_acs = PolicyTripletMetrics(
                            p0=sum(f.acs.p0 for f in fam_list) / k_fam,
                            p1=sum(f.acs.p1 for f in fam_list) / k_fam,
                            p2=sum(f.acs.p2 for f in fam_list) / k_fam,
                        )

                dev_attack_list.append(
                    DeviceAttackMetrics(
                        device_name=dev,
                        ae_seed=seed,
                        families=tuple(fam_list),
                        acr=dev_acr,
                        acs=dev_acs,
                    )
                )

            # 3. Macro Equal-Device Unweighted Averaging (1/9 per device in formal mode)
            n_b_devs = float(len(dev_benign_list)) if dev_benign_list else 1.0
            macro_ucr = PolicyTripletMetrics(
                p0=sum(d.ucr.p0 for d in dev_benign_list) / n_b_devs if dev_benign_list else 0.0,
                p1=sum(d.ucr.p1 for d in dev_benign_list) / n_b_devs if dev_benign_list else 0.0,
                p2=sum(d.ucr.p2 for d in dev_benign_list) / n_b_devs if dev_benign_list else 0.0,
            )
            macro_b_acs = PolicyTripletMetrics(
                p0=sum(d.acs.p0 for d in dev_benign_list) / n_b_devs if dev_benign_list else 0.0,
                p1=sum(d.acs.p1 for d in dev_benign_list) / n_b_devs if dev_benign_list else 0.0,
                p2=sum(d.acs.p2 for d in dev_benign_list) / n_b_devs if dev_benign_list else 0.0,
            )

            n_a_devs = float(len(dev_attack_list)) if dev_attack_list else 1.0
            macro_acr = PolicyTripletMetrics(
                p0=sum(d.acr.p0 for d in dev_attack_list) / n_a_devs if dev_attack_list else 0.0,
                p1=sum(d.acr.p1 for d in dev_attack_list) / n_a_devs if dev_attack_list else 0.0,
                p2=sum(d.acr.p2 for d in dev_attack_list) / n_a_devs if dev_attack_list else 0.0,
            )
            macro_a_acs = PolicyTripletMetrics(
                p0=sum(d.acs.p0 for d in dev_attack_list) / n_a_devs if dev_attack_list else 0.0,
                p1=sum(d.acs.p1 for d in dev_attack_list) / n_a_devs if dev_attack_list else 0.0,
                p2=sum(d.acs.p2 for d in dev_attack_list) / n_a_devs if dev_attack_list else 0.0,
            )

            seed_summaries.append(
                SeedMacroMetrics(
                    ae_seed=seed,
                    device_benign=tuple(dev_benign_list),
                    device_attack=tuple(dev_attack_list),
                    macro_ucr=macro_ucr,
                    macro_acr=macro_acr,
                    macro_benign_acs=macro_b_acs,
                    macro_attack_acs=macro_a_acs,
                )
            )

        is_complete = self.formal_mode and len(seed_summaries) == 5
        return HierarchicalMetricsSummary(
            seed_macros=tuple(seed_summaries),
            is_formal_complete=is_complete,
        )
