"""Bounded, durable metric samples for the operational dashboard.

Sampling happens from the supervised service loop, never from the packet
callback.  Every row carries its runtime/session and source identity so a
counter reset or a mode boundary cannot be interpreted as traffic.
"""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

VALID_PROVENANCE = frozenset({"ACTUAL_LIVE", "OFFLINE_REPLAY", "UNKNOWN"})


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _finite_number(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value)


class MetricHistoryStore:
    """SQLite-backed metric samples with a hard row retention bound."""

    def __init__(self, db_path: Path | str, *, max_rows: int = 20_000) -> None:
        if max_rows < 1:
            raise ValueError("max_rows must be positive")
        self.db_path = Path(db_path).resolve()
        self.max_rows = int(max_rows)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connection() as conn:
            conn.execute(
                """CREATE TABLE IF NOT EXISTS metric_samples (
                    sample_id TEXT PRIMARY KEY,
                    snapshot_id TEXT NOT NULL,
                    captured_at_utc TEXT NOT NULL,
                    runtime_id TEXT NOT NULL,
                    session_id TEXT,
                    source_provenance TEXT NOT NULL,
                    metric_name TEXT NOT NULL,
                    numeric_value REAL,
                    unavailable_reason TEXT,
                    unit TEXT NOT NULL,
                    semantics TEXT NOT NULL,
                    validity TEXT NOT NULL,
                    freshness TEXT NOT NULL,
                    sample_sequence INTEGER NOT NULL
                )"""
            )
            columns = {row[1] for row in conn.execute("PRAGMA table_info(metric_samples)").fetchall()}
            if "snapshot_id" not in columns:
                conn.execute("ALTER TABLE metric_samples ADD COLUMN snapshot_id TEXT NOT NULL DEFAULT ''")
                conn.execute("UPDATE metric_samples SET snapshot_id = sample_id WHERE snapshot_id = ''")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_metric_samples_time ON metric_samples(captured_at_utc, sample_sequence)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_metric_samples_metric ON metric_samples(metric_name, captured_at_utc)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_metric_samples_snapshot ON metric_samples(snapshot_id, sample_sequence)")

    @contextmanager
    def _connection(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(str(self.db_path), timeout=10.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA synchronous=FULL")
        try:
            yield conn
            conn.commit()
        except BaseException:
            conn.rollback()
            raise
        finally:
            conn.close()

    def append_snapshot(
        self,
        snapshot: dict[str, Any],
        *,
        runtime_id: str,
        source_provenance: str,
        session_id: str | None = None,
        captured_at_utc: str | None = None,
    ) -> int:
        """Persist one bounded snapshot and return the first sequence number."""
        if not runtime_id:
            raise ValueError("runtime_id is required")
        if source_provenance not in VALID_PROVENANCE:
            raise ValueError("source_provenance is invalid")
        captured_at_utc = captured_at_utc or _utc_now()
        counters = snapshot.get("counters") if isinstance(snapshot.get("counters"), dict) else {}
        gauges = snapshot.get("gauges") if isinstance(snapshot.get("gauges"), dict) else {}
        last = snapshot.get("last") if isinstance(snapshot.get("last"), dict) else {}
        latency = snapshot.get("latency") if isinstance(snapshot.get("latency"), dict) else {}
        definitions: tuple[tuple[str, Any, str, str], ...] = (
            ("submitted_packets", counters.get("submitted_packets"), "packets", "counter"),
            ("processed_packets", counters.get("processed_packets"), "packets", "counter"),
            ("application_queue_drops", counters.get("application_queue_drops"), "packets", "counter"),
            ("kernel_drops", last.get("kernel_drops"), "packets", "counter"),
            ("queue_depth", gauges.get("queue_depth"), "packets", "gauge"),
            ("queue_high_water", gauges.get("queue_high_water"), "packets", "gauge"),
        )
        for name, summary in latency.items():
            if not isinstance(summary, dict):
                continue
            for percentile in ("p50_ms", "p95_ms", "p99_ms", "max_ms"):
                definitions += ((f"latency_{name}_{percentile}", summary.get(percentile), "milliseconds", "gauge"),)
        with self._connection() as conn:
            row = conn.execute("SELECT COALESCE(MAX(sample_sequence), 0) FROM metric_samples").fetchone()
            sequence = int(row[0])
            first_sequence = sequence + 1
            snapshot_id = hashlib.sha256(f"{runtime_id}|{captured_at_utc}|{first_sequence}".encode()).hexdigest()
            for metric_name, raw_value, unit, semantics in definitions:
                sequence += 1
                numeric_value = _finite_number(raw_value)
                validity = "VALID" if numeric_value is not None else "UNKNOWN"
                reason = None if numeric_value is not None else "COUNTER_UNSUPPORTED_OR_NOT_REPORTED"
                sample_id = hashlib.sha256(f"{runtime_id}|{captured_at_utc}|{sequence}|{metric_name}".encode()).hexdigest()
                conn.execute(
                    """INSERT INTO metric_samples
                    (sample_id, snapshot_id, captured_at_utc, runtime_id, session_id, source_provenance,
                     metric_name, numeric_value, unavailable_reason, unit, semantics,
                     validity, freshness, sample_sequence)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                    (sample_id, snapshot_id, captured_at_utc, runtime_id, session_id, source_provenance,
                     metric_name, numeric_value, reason, unit, semantics, validity, "FRESH", sequence),
                )
            # Evict complete snapshots only.  A chart must never receive a
            # partial metric group that looks like a valid counter interval.
            while int(conn.execute("SELECT COUNT(*) FROM metric_samples").fetchone()[0]) > self.max_rows:
                oldest = conn.execute("SELECT snapshot_id FROM metric_samples GROUP BY snapshot_id ORDER BY MIN(sample_sequence) LIMIT 1").fetchone()
                if oldest is None:
                    break
                conn.execute("DELETE FROM metric_samples WHERE snapshot_id = ?", (oldest[0],))
        return first_sequence

    def list_samples(
        self,
        *,
        window_seconds: int = 300,
        source_provenance: str | None = None,
        metric_names: tuple[str, ...] = (),
        limit: int = 20_000,
    ) -> list[dict[str, Any]]:
        if not 1 <= window_seconds <= 900:
            raise ValueError("window_seconds must be between 1 and 900")
        if not 1 <= limit <= 20_000:
            raise ValueError("limit is out of bounds")
        where = ["julianday(captured_at_utc) >= julianday('now', ?)"]
        params: list[Any] = [f"-{window_seconds} seconds"]
        if source_provenance:
            if source_provenance not in VALID_PROVENANCE:
                raise ValueError("source_provenance is invalid")
            where.append("source_provenance = ?")
            params.append(source_provenance)
        if metric_names:
            placeholders = ",".join("?" for _ in metric_names)
            where.append(f"metric_name IN ({placeholders})")
            params.extend(metric_names)
        params.append(limit)
        query = (
            "SELECT * FROM ("
            f"SELECT * FROM metric_samples WHERE {' AND '.join(where)} "
            "ORDER BY sample_sequence DESC LIMIT ?"
            ") ORDER BY sample_sequence ASC"
        )
        with self._connection() as conn:
            rows = conn.execute(query, params).fetchall()
        return [dict(row) for row in rows]

    def health(self) -> dict[str, Any]:
        try:
            with self._connection() as conn:
                count = int(conn.execute("SELECT COUNT(*) FROM metric_samples").fetchone()[0])
            return {"status": "HEALTHY", "sample_count": count, "max_rows": self.max_rows, "retention": "bounded"}
        except Exception as exc:  # pragma: no cover - defensive API path
            return {"status": "UNAVAILABLE", "sample_count": 0, "max_rows": self.max_rows, "retention": "bounded", "error": type(exc).__name__}


def derive_counter_rates(samples: list[dict[str, Any]], metric_name: str) -> list[dict[str, Any]]:
    """Derive rates without crossing runtime/session/source boundaries."""
    rows = [row for row in samples if row.get("metric_name") == metric_name]
    rows.sort(key=lambda row: (row.get("captured_at_utc", ""), int(row.get("sample_sequence", 0))))
    points: list[dict[str, Any]] = []
    previous: dict[str, Any] | None = None
    for row in rows:
        value = _finite_number(row.get("numeric_value"))
        if value is None:
            previous = None
            continue
        if previous is not None:
            try:
                elapsed = (datetime.fromisoformat(row["captured_at_utc"].replace("Z", "+00:00")) - datetime.fromisoformat(previous["captured_at_utc"].replace("Z", "+00:00"))).total_seconds()
            except (KeyError, TypeError, ValueError):
                elapsed = 0.0
            same_boundary = all(row.get(key) == previous.get(key) for key in ("runtime_id", "session_id", "source_provenance"))
            delta = value - float(previous.get("numeric_value", 0.0))
            if elapsed > 0 and same_boundary and delta >= 0:
                points.append({
                    "captured_at_utc": row["captured_at_utc"],
                    "value": round(delta / elapsed, 6),
                    "unit": "packets_per_second",
                    "validity": "VALID",
                    "source_provenance": row.get("source_provenance", "UNKNOWN"),
                    "runtime_id": row.get("runtime_id"),
                    "session_id": row.get("session_id"),
                })
        previous = row
    return points

