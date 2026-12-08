"""Separate durable store for LIVE_OPERATIONAL_V1 engineering records."""

from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator

from homenet_aiss.operational_v1.contracts import VALID_OPERATIONAL_SOURCE_LABELS, source_provenance_for_label


class OperationalEventStore:
    """Atomic, idempotent SQLite persistence isolated from frozen demo events."""

    def __init__(self, db_path: Path | str) -> None:
        self.db_path = Path(db_path).resolve()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connection() as conn:
            conn.execute(
                """CREATE TABLE IF NOT EXISTS operational_events (
                    event_id TEXT PRIMARY KEY,
                    created_at_utc TEXT NOT NULL,
                    source_label TEXT NOT NULL,
                    record_json TEXT NOT NULL
                )"""
            )
            conn.execute(
                """CREATE TABLE IF NOT EXISTS operational_action_events (
                    action_event_id TEXT PRIMARY KEY,
                    action_id TEXT NOT NULL,
                    event_id TEXT NOT NULL,
                    state TEXT NOT NULL,
                    recorded_at_utc TEXT NOT NULL,
                    record_json TEXT NOT NULL
                )"""
            )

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

    def append(self, record: dict[str, Any]) -> str:
        event_id = record.get("event_id")
        if not isinstance(event_id, str) or not event_id.startswith("HN-AISS-OPS-"):
            raise ValueError("operational event_id must start with HN-AISS-OPS-")
        if record.get("source_label") not in VALID_OPERATIONAL_SOURCE_LABELS:
            raise ValueError("operational source_label is invalid")
        if "source_provenance" in record and record.get("source_provenance") != source_provenance_for_label(record["source_label"]):
            raise ValueError("operational source_provenance does not match source_label")
        if record.get("action_mode") != "SIMULATED_OFFLINE":
            raise ValueError("operational records are simulated-only")
        if record.get("enforcement_status") != "NOT_AUTHORIZED":
            raise ValueError("operational enforcement must remain NOT_AUTHORIZED")
        encoded = json.dumps(record, sort_keys=True, separators=(",", ":"))
        with self._connection() as conn:
            row = conn.execute("SELECT record_json FROM operational_events WHERE event_id=?", (event_id,)).fetchone()
            if row is not None:
                # A process restart may retry the same deterministic fixture or
                # window.  Runtime persistence timestamps are intentionally
                # refreshed on each attempt, but every identity, feature,
                # detector, policy and receipt field must remain byte-stable.
                # Compare a narrowly canonicalized form rather than weakening
                # idempotency for arbitrary content changes.
                previous = json.loads(row["record_json"])
                if self._retry_canonical(previous) != self._retry_canonical(record):
                    raise ValueError("operational event id reused with different content")
                return event_id
            conn.execute(
                "INSERT INTO operational_events(event_id, created_at_utc, source_label, record_json) VALUES(?,?,?,?)",
                (event_id, record.get("created_at_utc", ""), record["source_label"], encoded),
            )
        return event_id

    @staticmethod
    def _retry_canonical(record: dict[str, Any]) -> str:
        """Return the retry-comparison form for an operational event.

        Only persistence-time fields are volatile across a restart.  Stable
        event IDs, packet/window provenance, model output, policy and receipt
        identity remain part of the comparison and therefore cannot be
        replaced by a different event under the same ID.
        """
        canonical = json.loads(json.dumps(record, sort_keys=True))
        canonical.pop("created_at_utc", None)
        receipt = canonical.get("action_receipt")
        if isinstance(receipt, dict):
            receipt.pop("expires_at_utc", None)
        return json.dumps(canonical, sort_keys=True, separators=(",", ":"))

    def get(self, event_id: str) -> dict[str, Any] | None:
        with self._connection() as conn:
            row = conn.execute("SELECT record_json FROM operational_events WHERE event_id=?", (event_id,)).fetchone()
        return json.loads(row["record_json"]) if row is not None else None

    def list(self, *, limit: int = 100, offset: int = 0) -> tuple[list[dict[str, Any]], int]:
        items, total, _ = self.list_filtered(limit=limit, offset=offset)
        return items, total

    def list_filtered(
        self,
        *,
        limit: int = 100,
        offset: int = 0,
        source_label: str | None = None,
        source_provenance: str | None = None,
    ) -> tuple[list[dict[str, Any]], int, tuple[str, ...]]:
        """Filter and page in SQLite over the complete retained event set."""
        if not 1 <= limit <= 500 or offset < 0:
            raise ValueError("invalid operational event pagination")
        where: list[str] = []
        params: list[Any] = []
        if source_label:
            where.append("source_label = ?")
            params.append(source_label)
        if source_provenance:
            if source_provenance == "ACTUAL_LIVE":
                where.append("source_label = ?")
                params.append("LIVE_PACKET_OBSERVATION")
            elif source_provenance == "OFFLINE_REPLAY":
                where.append("source_label = ?")
                params.append("OFFLINE_REPLAY")
            elif source_provenance == "UNKNOWN":
                where.append("source_label NOT IN (?, ?)")
                params.extend(("LIVE_PACKET_OBSERVATION", "OFFLINE_REPLAY"))
            else:
                raise ValueError("source_provenance is invalid")
        predicate = f" WHERE {' AND '.join(where)}" if where else ""
        with self._connection() as conn:
            total = int(conn.execute(f"SELECT COUNT(*) FROM operational_events{predicate}", params).fetchone()[0])
            label_rows = conn.execute(
                f"SELECT DISTINCT source_label FROM operational_events{predicate} ORDER BY source_label",
                params,
            ).fetchall()
            page_params = [*params, limit, offset]
            rows = conn.execute(
                f"SELECT record_json FROM operational_events{predicate} ORDER BY created_at_utc DESC, event_id DESC LIMIT ? OFFSET ?",
                page_params,
            ).fetchall()
        return [json.loads(row["record_json"]) for row in rows], total, tuple(row["source_label"] for row in label_rows)

    def health(self) -> dict[str, Any]:
        try:
            with self._connection() as conn:
                count = int(conn.execute("SELECT COUNT(*) FROM operational_events").fetchone()[0])
                action_count = int(conn.execute("SELECT COUNT(*) FROM operational_action_events").fetchone()[0])
            return {"status": "HEALTHY", "backend": "sqlite", "event_count": count,
                    "action_event_count": action_count, "writable": True}
        except Exception:
            return {"status": "UNHEALTHY", "backend": "sqlite", "event_count": 0,
                    "action_event_count": 0, "writable": False}

    def append_action_event(self, event: dict[str, Any]) -> str:
        """Persist one idempotent action lifecycle transition.

        Action events are intentionally separate from operational inference
        records so the historical simulated-only event contract is preserved.
        """
        required = ("schema", "action_id", "event_id", "state", "recorded_at_utc")
        if any(not event.get(key) for key in required):
            raise ValueError("action lifecycle event is missing required fields")
        action_event_id = f"{event['action_id']}:{event['state']}"
        encoded = json.dumps(event, sort_keys=True, separators=(",", ":"))
        with self._connection() as conn:
            row = conn.execute(
                "SELECT record_json FROM operational_action_events WHERE action_event_id=?",
                (action_event_id,),
            ).fetchone()
            if row is not None:
                previous = json.loads(row["record_json"])
                immutable = ("schema", "action_id", "event_id", "state", "device_identity",
                             "source_identity", "feature_window_id", "action",
                             "authorization_reference", "execution_mode", "request_digest_sha256")
                if any(previous.get(key) != event.get(key) for key in immutable):
                    raise ValueError("action lifecycle id reused with different identity")
                if previous.get("detail") != event.get("detail"):
                    raise ValueError("action lifecycle id reused with different detail")
                # Lifecycle transitions are at-most-once.  Retries may carry a
                # fresh timestamp or detail, but can never create a second
                # transition for the same action/state pair.
                return action_event_id
            conn.execute(
                "INSERT INTO operational_action_events(action_event_id, action_id, event_id, state, recorded_at_utc, record_json) VALUES(?,?,?,?,?,?)",
                (action_event_id, event["action_id"], event["event_id"], event["state"], event["recorded_at_utc"], encoded),
            )
        return action_event_id

    def list_action_events(self, *, limit: int = 100, offset: int = 0) -> tuple[list[dict[str, Any]], int]:
        if not 1 <= limit <= 500 or offset < 0:
            raise ValueError("invalid action event pagination")
        with self._connection() as conn:
            total = int(conn.execute("SELECT COUNT(*) FROM operational_action_events").fetchone()[0])
            rows = conn.execute(
                "SELECT record_json FROM operational_action_events ORDER BY recorded_at_utc DESC, action_event_id DESC LIMIT ? OFFSET ?",
                (limit, offset),
            ).fetchall()
        return [json.loads(row["record_json"]) for row in rows], total
