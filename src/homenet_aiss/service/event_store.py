"""Durable local event store for HomeNet-AiSS demonstration decision events."""

from __future__ import annotations

import json
import logging
import sqlite3
import uuid
from abc import ABC, abstractmethod
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Tuple

from homenet_aiss.demo.constants import GOVERNED_AE_SEEDS, GOVERNED_DEVICES

logger = logging.getLogger(__name__)


class EventStore(ABC):
    """Abstract interface for demonstration event persistence."""

    @abstractmethod
    def append_event(self, event_record: dict[str, Any]) -> str:
        """Appends one demonstration decision event atomically."""
        pass

    @abstractmethod
    def get_event(self, event_id: str) -> dict[str, Any] | None:
        """Retrieves one demonstration decision event by identifier."""
        pass

    @abstractmethod
    def list_events(
        self,
        limit: int = 50,
        offset: int = 0,
        device: str | None = None,
        final_action: str | None = None,
    ) -> tuple[list[dict[str, Any]], int]:
        """Lists events with pagination and optional filtering, returning (items, total_count)."""
        pass

    @abstractmethod
    def count_events(self, device: str | None = None, final_action: str | None = None) -> int:
        """Counts stored demonstration events matching optional filter criteria."""
        pass

    @abstractmethod
    def health(self) -> dict[str, Any]:
        """Returns sanitized persistence backend health status."""
        pass


class SQLiteEventStore(EventStore):
    """SQLite-backed durable local demonstration event persistence."""

    def __init__(self, db_path: Path | str) -> None:
        self.db_path = Path(db_path).resolve()
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    @contextmanager
    def _get_connection(self) -> Iterator[sqlite3.Connection]:
        """Creates a thread-safe connection configured with WAL journaling."""
        conn = sqlite3.connect(str(self.db_path), timeout=10.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode = WAL;")
        conn.execute("PRAGMA synchronous = NORMAL;")
        try:
            yield conn
            conn.commit()
        except BaseException:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _init_db(self) -> None:
        """Initializes tables and indexes."""
        with self._get_connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS demo_events (
                    event_id TEXT PRIMARY KEY,
                    created_at_utc TEXT NOT NULL,
                    device_name TEXT NOT NULL,
                    ae_seed INTEGER NOT NULL,
                    final_action TEXT NOT NULL,
                    schema_version TEXT NOT NULL,
                    record_json TEXT NOT NULL
                );
                """
            )
            conn.execute("""CREATE TABLE IF NOT EXISTS pipeline_stages (
                event_id TEXT PRIMARY KEY,
                correlation_id TEXT NOT NULL,
                stage_index INTEGER NOT NULL,
                stage TEXT NOT NULL,
                created_at_utc TEXT NOT NULL,
                record_json TEXT NOT NULL,
                UNIQUE(correlation_id, stage_index)
            )""")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_stages_correlation ON pipeline_stages(correlation_id, stage_index)")
            conn.execute("""CREATE TABLE IF NOT EXISTS policy_simulations (
                simulation_id TEXT PRIMARY KEY, correlation_id TEXT NOT NULL UNIQUE,
                idempotency_key TEXT UNIQUE, request_json TEXT NOT NULL, created_at_utc TEXT NOT NULL,
                record_json TEXT NOT NULL)""")
            conn.execute("""CREATE TABLE IF NOT EXISTS pipeline_failures (
                event_id TEXT PRIMARY KEY, correlation_id TEXT NOT NULL, created_at_utc TEXT NOT NULL,
                failure_stage TEXT NOT NULL, record_json TEXT NOT NULL)""")

            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_demo_events_created ON demo_events (created_at_utc);"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_demo_events_device ON demo_events (device_name);"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_demo_events_action ON demo_events (final_action);"
            )

    def append_event(self, event_record: dict[str, Any]) -> str:
        """Appends one demonstration decision event atomically, enforcing strict non-research invariants."""
        # 1. Enforce required event fields without silent defaulting
        event_id = event_record.get("event_id")
        if not event_id or not isinstance(event_id, str) or not event_id.startswith("HN-AISS-DEMO-"):
            raise ValueError("Event record must contain a valid 'event_id' starting with 'HN-AISS-DEMO-'")

        created_at = event_record.get("created_at_utc")
        if not created_at or not isinstance(created_at, str):
            raise ValueError("Event record is missing required 'created_at_utc' timestamp string")

        if event_record.get("record_role") != "APPLICATION_DEMO_EVENT":
            raise ValueError(
                f"Event record_role must be 'APPLICATION_DEMO_EVENT', got {event_record.get('record_role')!r}"
            )

        if event_record.get("scientific_evidence_role") != "NOT_PUBLICATION_EXPERIMENT_EVIDENCE":
            raise ValueError(
                "Event scientific_evidence_role must be 'NOT_PUBLICATION_EXPERIMENT_EVIDENCE'"
            )

        if event_record.get("mode") != "OFFLINE_DEMO":
            raise ValueError(f"Event mode must be 'OFFLINE_DEMO', got {event_record.get('mode')!r}")

        if event_record.get("action_mode") != "SIMULATED_OFFLINE":
            raise ValueError(f"Event action_mode must be 'SIMULATED_OFFLINE', got {event_record.get('action_mode')!r}")

        device_name = event_record.get("device_name")
        if device_name not in GOVERNED_DEVICES:
            raise ValueError(f"Event device_name '{device_name}' must be one of {GOVERNED_DEVICES}")

        # Explicitly check AE seed without defaulting
        ae_results = event_record.get("detector_results", {}).get("autoencoder")
        if not ae_results or "seed" not in ae_results:
            raise ValueError("Event record is missing required detector_results.autoencoder.seed")
        ae_seed = ae_results["seed"]
        if ae_seed not in GOVERNED_AE_SEEDS:
            raise ValueError(f"Event AE seed {ae_seed} must be one of {GOVERNED_AE_SEEDS}")

        final_action = event_record.get("final_action")
        if final_action not in ("MONITOR", "RATE_LIMIT", "BLOCK_CONTAIN"):
            raise ValueError(f"Event final_action '{final_action}' must be in ('MONITOR', 'RATE_LIMIT', 'BLOCK_CONTAIN')")

        schema_version = event_record.get("schema_version")
        if schema_version != "1.0.0":
            raise ValueError(f"Event schema_version must be '1.0.0', got {schema_version!r}")

        record_json = json.dumps(event_record, sort_keys=True)

        with self._get_connection() as conn:
            try:
                conn.execute(
                    """
                    INSERT INTO demo_events (
                        event_id, created_at_utc, device_name, ae_seed,
                        final_action, schema_version, record_json
                    ) VALUES (?, ?, ?, ?, ?, ?, ?);
                    """,
                    (
                        event_id,
                        created_at,
                        device_name,
                        ae_seed,
                        final_action,
                        schema_version,
                        record_json,
                    ),
                )
                # Insert stage records in the same transaction as the legacy event.
                # These are completion records, timestamped at persistence, not stage latency measurements.
                payloads = [
                    ("INPUT", {"source_identifier": event_record.get("source_identifier"), "input_hash": event_record.get("canonical_input_hash")}),
                    ("VALIDATION", {"feature_schema_hash": event_record.get("feature_schema_hash")}),
                    ("DETECTION", event_record["detector_results"]),
                    ("POLICY_DECISION", {"context": event_record["context"], "policies": event_record["policy_decisions"]}),
                    ("ACTION_PROPOSED", {"action": final_action}),
                    ("ACTION_SIMULATED", event_record["action_receipt"]),
                ]
                for index, (stage, payload) in enumerate(payloads):
                    stage_id = str(uuid.uuid5(uuid.NAMESPACE_URL, f"homenet-aiss-stage:{event_id}:{index}"))
                    stage_record = {"event_id": stage_id, "correlation_id": event_id,
                                    "stage_index": index, "stage": stage,
                                    "created_at_utc": created_at, "status": "COMPLETED",
                                    "input_mode": "OFFLINE_REPLAY", "inference_mode": "REAL_MODEL_INFERENCE",
                                    "action_mode": "SIMULATED_OFFLINE", "device_name": device_name,
                                    "payload": payload}
                    conn.execute("INSERT INTO pipeline_stages VALUES (?, ?, ?, ?, ?, ?)",
                                 (stage_id, event_id, index, stage, created_at, json.dumps(stage_record, sort_keys=True)))
                conn.commit()
            except sqlite3.IntegrityError as err:
                raise ValueError(f"Event with ID '{event_id}' already exists: {err}") from err

        return event_id

    def save_simulation(self, record: dict[str, Any], request: dict[str, Any], key: str | None) -> dict[str, Any]:
        """Persist an isolated hypothetical run, or return the identical idempotent run."""
        request_json = json.dumps(request, sort_keys=True)
        with self._get_connection() as conn:
            conn.execute("BEGIN IMMEDIATE")
            if key:
                row = conn.execute("SELECT request_json, record_json FROM policy_simulations WHERE idempotency_key = ?", (key,)).fetchone()
                if row:
                    if row["request_json"] != request_json:
                        raise ValueError("Idempotency key already used with different inputs")
                    return json.loads(row["record_json"])
            conn.execute("INSERT INTO policy_simulations VALUES (?, ?, ?, ?, ?, ?)",
                         (record["simulation_id"], record["correlation_id"], key, request_json,
                          record["created_at_utc"], json.dumps(record, sort_keys=True)))
        return record

    def list_simulations(self, correlation_id: str | None = None, limit: int = 50, offset: int = 0):
        if not 1 <= limit <= 500 or offset < 0:
            raise ValueError("Invalid simulation pagination")
        where = " WHERE correlation_id = ?" if correlation_id else ""
        args = [correlation_id] if correlation_id else []
        with self._get_connection() as conn:
            total = conn.execute("SELECT COUNT(*) FROM policy_simulations" + where, args).fetchone()[0]
            rows = conn.execute("SELECT record_json FROM policy_simulations" + where +
                                " ORDER BY created_at_utc DESC, simulation_id DESC LIMIT ? OFFSET ?", [*args, limit, offset]).fetchall()
        return [json.loads(row[0]) for row in rows], total

    def append_failure(self, record: dict[str, Any]) -> None:
        with self._get_connection() as conn:
            conn.execute("INSERT INTO pipeline_failures VALUES (?, ?, ?, ?, ?)",
                         (record["event_id"], record["correlation_id"], record["created_at_utc"],
                          record["failure_stage"], json.dumps(record, sort_keys=True)))

    def list_failures(self, correlation_id: str | None = None, limit: int = 50, offset: int = 0):
        if not 1 <= limit <= 500 or offset < 0:
            raise ValueError("Invalid failure pagination")
        where = " WHERE correlation_id = ?" if correlation_id else ""
        args = [correlation_id] if correlation_id else []
        with self._get_connection() as conn:
            total = conn.execute("SELECT COUNT(*) FROM pipeline_failures" + where, args).fetchone()[0]
            rows = conn.execute("SELECT record_json FROM pipeline_failures" + where +
                                " ORDER BY created_at_utc DESC, event_id DESC LIMIT ? OFFSET ?", [*args, limit, offset]).fetchall()
        return [json.loads(row[0]) for row in rows], total

    def list_stages(self, correlation_id: str | None = None, stage: str | None = None,
                    limit: int = 100, offset: int = 0) -> tuple[list[dict[str, Any]], int]:
        """Return bounded stage history; legacy records have no invented stages."""
        if not 1 <= limit <= 500 or offset < 0:
            raise ValueError("Invalid stage pagination")
        allowed = {"INPUT", "VALIDATION", "DETECTION", "POLICY_DECISION", "ACTION_PROPOSED", "ACTION_SIMULATED"}
        if stage is not None and stage not in allowed:
            raise ValueError("Unknown stage")
        clauses, params = [], []
        if correlation_id is not None:
            clauses.append("correlation_id = ?")
            params.append(correlation_id)
        if stage is not None:
            clauses.append("stage = ?")
            params.append(stage)
        where = " WHERE " + " AND ".join(clauses) if clauses else ""
        with self._get_connection() as conn:
            total = conn.execute("SELECT COUNT(*) FROM pipeline_stages" + where, params).fetchone()[0]
            rows = conn.execute("SELECT record_json FROM pipeline_stages" + where +
                                " ORDER BY created_at_utc DESC, correlation_id DESC, stage_index ASC LIMIT ? OFFSET ?",
                                [*params, limit, offset]).fetchall()
        return [json.loads(row[0]) for row in rows], total

    def get_event(self, event_id: str) -> dict[str, Any] | None:
        """Retrieves one demonstration decision event by identifier."""
        with self._get_connection() as conn:
            cursor = conn.execute(
                "SELECT record_json FROM demo_events WHERE event_id = ?;", (event_id,)
            )
            row = cursor.fetchone()
            if row is None:
                return None
            return json.loads(row["record_json"])

    def list_events(
        self,
        limit: int = 50,
        offset: int = 0,
        device: str | None = None,
        final_action: str | None = None,
    ) -> tuple[list[dict[str, Any]], int]:
        """Lists events with pagination and optional filtering, returning (items, total_count)."""
        if limit < 1 or limit > 500:
            raise ValueError(f"limit must be between 1 and 500, got {limit}")
        if offset < 0:
            raise ValueError(f"offset must be >= 0, got {offset}")

        if device is not None and device not in GOVERNED_DEVICES:
            raise ValueError(f"Unknown filter device '{device}'. Must be one of {GOVERNED_DEVICES}")

        if final_action is not None and final_action not in ("MONITOR", "RATE_LIMIT", "BLOCK_CONTAIN"):
            raise ValueError(
                f"Unknown filter final_action '{final_action}'. Must be in ('MONITOR', 'RATE_LIMIT', 'BLOCK_CONTAIN')"
            )

        where_clauses: list[str] = []
        params: list[Any] = []

        if device:
            where_clauses.append("device_name = ?")
            params.append(device)
        if final_action:
            where_clauses.append("final_action = ?")
            params.append(final_action)

        where_sql = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""

        with self._get_connection() as conn:
            # Get total count
            count_cursor = conn.execute(f"SELECT COUNT(*) AS total FROM demo_events {where_sql};", params)
            total = count_cursor.fetchone()["total"]

            # Query page
            query_sql = f"""
                SELECT record_json FROM demo_events
                {where_sql}
                ORDER BY created_at_utc DESC, event_id DESC
                LIMIT ? OFFSET ?;
            """
            cursor = conn.execute(query_sql, params + [limit, offset])
            rows = cursor.fetchall()
            items = [json.loads(r["record_json"]) for r in rows]

        return items, total

    def count_events(self, device: str | None = None, final_action: str | None = None) -> int:
        """Counts stored demonstration events matching optional filter criteria."""
        where_clauses: list[str] = []
        params: list[Any] = []

        if device:
            where_clauses.append("device_name = ?")
            params.append(device)
        if final_action:
            where_clauses.append("final_action = ?")
            params.append(final_action)

        where_sql = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""

        with self._get_connection() as conn:
            cursor = conn.execute(f"SELECT COUNT(*) AS total FROM demo_events {where_sql};", params)
            return int(cursor.fetchone()["total"])

    def health(self) -> dict[str, Any]:
        """Returns sanitized persistence backend health status without exposing filesystem paths or raw exceptions."""
        try:
            with self._get_connection() as conn:
                cursor = conn.execute("SELECT COUNT(*) AS total FROM demo_events;")
                count = cursor.fetchone()["total"]
                # Acquire a write transaction without modifying persistent data.
                conn.execute("BEGIN IMMEDIATE")
                conn.rollback()
            return {
                "status": "HEALTHY",
                "backend": "sqlite",
                "event_count": count,
                "writable": True,
            }
        except Exception as err:
            logger.error("SQLite persistence health check failed on path %s: %s", self.db_path, err)
            return {
                "status": "UNHEALTHY",
                "backend": "sqlite",
                "event_count": 0,
                "writable": False,
            }
