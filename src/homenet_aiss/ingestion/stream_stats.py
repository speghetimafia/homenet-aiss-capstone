"""Phase B6-B1 Clean-Room AfterImage Damped Stream Statistics Engine (Event-Driven).

Provides clean-room Python primitives for damped incremental 1D and 2D statistics
strictly adhering to the governed AfterImage event-driven reference semantics locked in B6-A & B6-B1.

Reference Baseline:
- Repository: ymirsky/Kitsune-py
- AfterImage.py commit: 28a654b5813936380d264c0934136efda672174a (raw_upstream_sha256: baff6a4e..., local_normalized_sha256: 2046762b...)
- netStat.py commit: f3cef35c8aff2ca1e6d96bc56fd3901576f73bb0

NOTICE: Clean-room implementation — does NOT import upstream codebase files.
"""

from __future__ import annotations

import math
from typing import Dict, List


class DampedStat1D:
    """Clean-room implementation of 1D damped exponential incremental statistic (event-driven)."""

    def __init__(self, decay_lambda: float, stream_id: str = "0", init_time: float = 0.0, is_type_diff: bool = False) -> None:
        self.stream_id: str = str(stream_id)
        self.decay_lambda: float = float(decay_lambda)
        self.is_type_diff: bool = bool(is_type_diff)
        self.CF1: float = 0.0
        self.CF2: float = 0.0
        self.w: float = 1e-20
        self.last_timestamp: float = float(init_time)
        self.covs: List[DampedCovariance] = []

    def insert(self, v: float, t: float = 0.0) -> None:
        """Insert scalar v at timestamp t, triggering linked covariance updates."""
        t = float(t)
        v = float(v)

        if self.is_type_diff:
            dif = t - self.last_timestamp
            v = dif if dif > 0 else 0.0

        self.process_decay(t)

        self.CF1 += v
        self.CF2 += v ** 2
        self.w += 1.0

        for cov in self.covs:
            cov.update_cov(self.stream_id, v, t)

    def process_decay(self, timestamp: float) -> float:
        """Decay 1D state by 2^(-lambda * time_diff) if timestamp > last_timestamp."""
        timestamp = float(timestamp)
        factor = 1.0
        time_diff = timestamp - self.last_timestamp
        if time_diff > 0:
            factor = 2.0 ** (-self.decay_lambda * time_diff)
            self.CF1 *= factor
            self.CF2 *= factor
            self.w *= factor
            self.last_timestamp = timestamp
        return factor

    @property
    def weight(self) -> float:
        """Current total weight (decayed accumulator)."""
        return self.w

    @property
    def mean(self) -> float:
        """Current decayed mean."""
        return self.CF1 / self.w

    @property
    def variance(self) -> float:
        """Current decayed variance: abs(CF2 / w - mean^2)."""
        m = self.mean
        return abs(self.CF2 / self.w - m ** 2)

    @property
    def std(self) -> float:
        """Current decayed standard deviation: sqrt(variance)."""
        return math.sqrt(self.variance)


class DampedCovariance:
    """Clean-room implementation of 2D damped residual covariance statistic (event-driven)."""

    def __init__(self, stat_a: DampedStat1D, stat_b: DampedStat1D, init_time: float = 0.0) -> None:
        self.stats: List[DampedStat1D] = [stat_a, stat_b]
        self.CF3: float = 0.0
        self.w3: float = 1e-20
        self.last_residual: List[float] = [0.0, 0.0]
        self.last_timestamp_cf3: float = float(init_time)

    def update_cov(self, stream_id: str, v: float, t: float) -> None:
        """Update covariance state when stream_id emits event v at timestamp t."""
        if stream_id == self.stats[0].stream_id:
            inc = 0
        elif stream_id == self.stats[1].stream_id:
            inc = 1
        else:
            return

        other_inc = 1 - inc
        # Decay other 1D stat to timestamp t
        self.stats[other_inc].process_decay(t)

        # Decay residual product accumulator to timestamp t
        self.process_decay(t, inc)

        # Compute residuals using new mean of current stream and previous residual of other stream
        res = v - self.stats[inc].mean
        resid = res * self.last_residual[other_inc]

        self.CF3 += resid
        self.w3 += 1.0
        self.last_residual[inc] = res

    def process_decay(self, t: float, micro_inc_idx: int) -> float:
        """Decay 2D covariance state by 2^(-lambda * time_diff) if t > last_timestamp_cf3."""
        factor = 1.0
        time_diff = t - self.last_timestamp_cf3
        if time_diff > 0:
            factor = 2.0 ** (-self.stats[micro_inc_idx].decay_lambda * time_diff)
            self.CF3 *= factor
            self.w3 *= factor
            self.last_timestamp_cf3 = t
            self.last_residual[micro_inc_idx] *= factor
        return factor

    @property
    def covariance(self) -> float:
        """Current decayed covariance: CF3 / w3."""
        return self.CF3 / self.w3

    @property
    def pcc(self) -> float:
        """Current Pearson Correlation Coefficient: cov / (std_a * std_b) if std_a * std_b != 0 else 0."""
        ss = self.stats[0].std * self.stats[1].std
        if ss != 0.0:
            return self.covariance / ss
        return 0.0

    @property
    def radius(self) -> float:
        """Current reference radius: sqrt(var_a^2 + var_b^2)."""
        return math.sqrt(self.stats[0].variance ** 2 + self.stats[1].variance ** 2)

    @property
    def magnitude(self) -> float:
        """Current reference magnitude: sqrt(mean_a^2 + mean_b^2)."""
        return math.sqrt(self.stats[0].mean ** 2 + self.stats[1].mean ** 2)


class StreamStatDatabase:
    """Deterministic key-managed state database for event-driven stream statistics."""

    def __init__(self, max_capacity: int = 100000) -> None:
        self.max_capacity: int = max_capacity
        self.HT: Dict[str, DampedStat1D] = {}

    def register_1d(
        self, stream_id: str, decay_lambda: float, init_time: float = 0.0, is_type_diff: bool = False
    ) -> DampedStat1D:
        key = f"{stream_id}_{decay_lambda}_{is_type_diff}"
        stat = self.HT.get(key)
        if stat is None:
            if len(self.HT) >= self.max_capacity:
                raise RuntimeError(f"StreamStatDatabase capacity limit ({self.max_capacity}) reached.")
            stat = DampedStat1D(decay_lambda=decay_lambda, stream_id=stream_id, init_time=init_time, is_type_diff=is_type_diff)
            self.HT[key] = stat
        return stat

    def register_cov(
        self, stream_id_a: str, stream_id_b: str, decay_lambda: float, init_time: float = 0.0
    ) -> DampedCovariance:
        stat_a = self.register_1d(stream_id_a, decay_lambda, init_time, is_type_diff=False)
        stat_b = self.register_1d(stream_id_b, decay_lambda, init_time, is_type_diff=False)

        for cov in stat_a.covs:
            if cov.stats[0].stream_id == stream_id_b or cov.stats[1].stream_id == stream_id_b:
                return cov

        cov_stat = DampedCovariance(stat_a, stat_b, init_time=init_time)
        stat_a.covs.append(cov_stat)
        stat_b.covs.append(cov_stat)
        return cov_stat

    def update(
        self, stream_id: str, timestamp: float, val: float, decay_lambda: float = 1.0, is_type_diff: bool = False
    ) -> DampedStat1D:
        stat = self.register_1d(stream_id, decay_lambda, timestamp, is_type_diff)
        stat.insert(val, timestamp)
        return stat
