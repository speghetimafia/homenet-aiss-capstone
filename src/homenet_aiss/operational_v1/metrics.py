"""Bounded, thread-safe runtime observability for LIVE_OPERATIONAL_V1."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, field
import os
import resource
import threading
import time
from typing import Any


@dataclass
class _MetricSeries:
    values: deque[float] = field(default_factory=lambda: deque(maxlen=4096))

    def add(self, value: float) -> None:
        if value >= 0:
            self.values.append(float(value))

    def summary(self) -> dict[str, float | int | None]:
        if not self.values:
            return {"count": 0, "min_ms": None, "p50_ms": None, "p95_ms": None, "p99_ms": None, "max_ms": None}
        values = sorted(self.values)

        def percentile(q: float) -> float:
            index = min(len(values) - 1, int(round((len(values) - 1) * q)))
            return round(values[index] * 1000.0, 6)

        return {"count": len(values), "min_ms": round(values[0] * 1000.0, 6),
                "p50_ms": percentile(0.50), "p95_ms": percentile(0.95),
                "p99_ms": percentile(0.99), "max_ms": round(values[-1] * 1000.0, 6)}


class OperationalMetrics:
    """Low-overhead counters and bounded latency samples.

    Metrics are process-local until a caller snapshots them. Unsupported
    kernel values are represented as ``UNKNOWN`` rather than zero.
    """

    def __init__(self, *, sample_limit: int = 4096) -> None:
        if sample_limit < 1:
            raise ValueError("sample_limit must be positive")
        self._lock = threading.Lock()
        self._sample_limit = sample_limit
        self._series: dict[str, _MetricSeries] = {}
        self._counters: dict[str, int] = {
            "submitted_packets": 0, "processed_packets": 0,
            "application_queue_drops": 0, "parse_errors": 0,
            "windows_emitted": 0, "complete_windows": 0,
            "incomplete_windows": 0, "database_commits": 0,
            "action_dispatches": 0,
        }
        self._gauges: dict[str, int | float] = {"queue_depth": 0, "queue_high_water": 0}
        self._last: dict[str, Any] = {
            "last_observed_packet_timestamp_utc": None,
            "last_processed_timestamp_utc": None,
            "last_successful_processing_timestamp_utc": None,
            "capture_session_id": None,
            "capture_timestamp_origin": "B5_APPLICATION_OBSERVATION_UTC",
            "kernel_packets": "UNKNOWN", "kernel_drops": "UNKNOWN",
            "capture_socket_ready": False,
            "capture_error": None,
            "degraded_reason": None,
        }
        self._series = {name: _MetricSeries(deque(maxlen=sample_limit)) for name in (
            "metadata_to_window", "feature_extraction", "detector", "policy",
            "action_dispatch", "database_commit", "event_end_to_end", "api_response",
        )}

    def increment(self, name: str, amount: int = 1) -> None:
        with self._lock:
            self._counters[name] = self._counters.get(name, 0) + int(amount)

    def observe(self, name: str, seconds: float) -> None:
        with self._lock:
            self._series.setdefault(name, _MetricSeries(deque(maxlen=self._sample_limit))).add(seconds)

    def gauge(self, name: str, value: int | float) -> None:
        with self._lock:
            self._gauges[name] = value

    def gauge_max(self, name: str, value: int | float) -> None:
        with self._lock:
            if value > self._gauges.get(name, value):
                self._gauges[name] = value

    def set_last(self, name: str, value: Any) -> None:
        with self._lock:
            self._last[name] = value

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            counters = dict(self._counters)
            gauges = dict(self._gauges)
            last = dict(self._last)
            latency = {name: series.summary() for name, series in self._series.items()}
        usage = resource.getrusage(resource.RUSAGE_SELF)
        rss_bytes = int(usage.ru_maxrss * (1024 if os.name == "posix" else 1))
        return {
            "schema": "HOMENET_AISS_OPERATIONAL_METRICS_V1",
            "counters": counters,
            "gauges": gauges,
            "latency": latency,
            "resource": {"cpu_user_seconds": round(usage.ru_utime, 6),
                          "cpu_system_seconds": round(usage.ru_stime, 6),
                          "peak_rss_bytes": rss_bytes},
            "last": last,
            "sampling": {"max_samples_per_series": self._sample_limit,
                          "clock": "CLOCK_MONOTONIC for durations"},
        }


class NullOperationalMetrics:
    """Matched no-op sink used only for overhead comparison benchmarks."""

    def increment(self, name: str, amount: int = 1) -> None:
        return None

    def observe(self, name: str, seconds: float) -> None:
        return None

    def gauge(self, name: str, value: int | float) -> None:
        return None

    def gauge_max(self, name: str, value: int | float) -> None:
        return None

    def set_last(self, name: str, value: Any) -> None:
        return None

    def snapshot(self) -> dict[str, Any]:
        return {"status": "DISABLED", "schema": "HOMENET_AISS_OPERATIONAL_METRICS_V1"}


def monotonic() -> float:
    return time.monotonic()

