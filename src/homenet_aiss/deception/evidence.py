"""Append-only, hashed deception interaction evidence."""

from __future__ import annotations

from dataclasses import asdict
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import threading
from typing import Any

from homenet_aiss.deception.contracts import DECEPTION_SCHEMA, DeceptionInteraction


class DeceptionEvidenceError(RuntimeError):
    pass


class DeceptionEvidenceStore:
    """Durable JSONL store with idempotent interaction identities and sealing."""

    def __init__(self, root: Path | str) -> None:
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.events_path = self.root / "interactions.jsonl"
        self.manifest_path = self.root / "evidence-manifest.json"
        self._lock = threading.RLock()
        self._records: dict[str, dict[str, Any]] = {}
        self._load()

    def _load(self) -> None:
        if not self.events_path.exists():
            return
        try:
            for line in self.events_path.read_text(encoding="utf-8").splitlines():
                if not line.strip():
                    continue
                record = json.loads(line)
                self._records[str(record["interaction_id"])] = record
        except (OSError, ValueError, KeyError) as exc:
            raise DeceptionEvidenceError(f"deception evidence is unreadable: {exc}") from exc

    @staticmethod
    def _canonical(record: dict[str, Any]) -> str:
        return json.dumps(record, sort_keys=True, separators=(",", ":"))

    def append(self, interaction: DeceptionInteraction) -> dict[str, Any]:
        interaction.validate()
        payload = asdict(interaction)
        payload["ground_truth"] = interaction.ground_truth.value
        payload["schema"] = DECEPTION_SCHEMA
        encoded = self._canonical(payload)
        record = dict(payload)
        record["event_digest_sha256"] = hashlib.sha256(encoded.encode()).hexdigest()
        with self._lock:
            previous = self._records.get(interaction.interaction_id)
            if previous is not None:
                if self._canonical({k: v for k, v in previous.items() if k != "event_digest_sha256"}) != encoded:
                    raise DeceptionEvidenceError("interaction ID reused with different content")
                return dict(previous)
            with self.events_path.open("a", encoding="utf-8") as stream:
                stream.write(self._canonical(record) + "\n")
                stream.flush()
                import os
                os.fsync(stream.fileno())
            self._records[interaction.interaction_id] = record
            return dict(record)

    def list(self, *, limit: int = 100, offset: int = 0) -> tuple[list[dict[str, Any]], int]:
        if not 1 <= limit <= 500 or offset < 0:
            raise ValueError("invalid deception evidence pagination")
        with self._lock:
            records = sorted(self._records.values(), key=lambda item: (item.get("observed_at_utc", ""), item["interaction_id"]), reverse=True)
            return [dict(item) for item in records[offset:offset + limit]], len(records)

    def health(self) -> dict[str, Any]:
        with self._lock:
            try:
                on_disk: dict[str, dict[str, Any]] = {}
                if self.events_path.exists():
                    for line in self.events_path.read_text(encoding="utf-8").splitlines():
                        if not line.strip():
                            continue
                        item = json.loads(line)
                        on_disk[str(item["interaction_id"])] = item
                if on_disk != self._records:
                    return {"status": "UNHEALTHY", "integrity": "FAILED", "event_count": len(self._records)}
                for item in on_disk.values():
                    digest = item.get("event_digest_sha256")
                    body = {k: v for k, v in item.items() if k != "event_digest_sha256"}
                    if digest != hashlib.sha256(self._canonical(body).encode()).hexdigest():
                        return {"status": "UNHEALTHY", "integrity": "FAILED", "event_count": len(self._records)}
                return {"status": "HEALTHY", "integrity": "VERIFIED", "event_count": len(self._records), "path": str(self.events_path)}
            except Exception:
                return {"status": "UNHEALTHY", "integrity": "UNKNOWN", "event_count": len(self._records)}

    def seal(self, *, experiment_id: str, git_commit: str, isolation: dict[str, Any]) -> dict[str, Any]:
        if not experiment_id or not git_commit:
            raise ValueError("experiment_id and git_commit are required to seal evidence")
        with self._lock:
            integrity = self.health().get("integrity", "UNKNOWN")
            if integrity != "VERIFIED":
                raise DeceptionEvidenceError("cannot seal evidence with failed or unknown integrity")
            data = self.events_path.read_bytes() if self.events_path.exists() else b""
            manifest = {
                "schema": DECEPTION_SCHEMA,
                "experiment_id": experiment_id,
                "git_commit": git_commit,
                "sealed_at_utc": datetime.now(timezone.utc).isoformat(),
                "event_count": len(self._records),
                "interactions_sha256": hashlib.sha256(data).hexdigest(),
                "isolation": isolation,
                "integrity": integrity,
            }
            temp = self.manifest_path.with_suffix(".tmp")
            import os
            with temp.open("w", encoding="utf-8") as stream:
                stream.write(json.dumps(manifest, sort_keys=True, indent=2) + "\n")
                stream.flush()
                os.fsync(stream.fileno())
            temp.replace(self.manifest_path)
            directory = os.open(self.root, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(directory)
            finally:
                os.close(directory)
            return manifest
