"""Structured JSONL logging for capture sessions, packet metadata, and device events."""

from __future__ import annotations

import json
from pathlib import Path
import threading
from typing import Any, TextIO

from homenet_aiss.ingestion.device_identity import DeviceIdentity
from homenet_aiss.ingestion.packet_types import (
    CaptureEvent,
    CaptureSessionRecord,
    PacketMetadata,
    get_utc_timestamp_iso,
)


class CaptureLogger:
    """Thread-safe JSONL logger writing capture session records and observations."""

    def __init__(
        self,
        output_path: Path | str | None,
        capture_session_id: str,
        auto_flush: bool = True,
    ) -> None:
        self.capture_session_id = capture_session_id
        self.output_path = Path(output_path).resolve() if output_path else None
        self.auto_flush = auto_flush
        self._lock = threading.RLock()
        self._file: TextIO | None = None

        if self.output_path:
            self.output_path.parent.mkdir(parents=True, exist_ok=True)
            self._file = open(self.output_path, "a", encoding="utf-8")

    def log_event(self, event_type: str, data: dict[str, Any]) -> CaptureEvent:
        """Write an arbitrary structured event to the JSONL log file."""
        event = CaptureEvent(
            capture_session_id=self.capture_session_id,
            timestamp_utc=get_utc_timestamp_iso(),
            event_type=event_type,  # type: ignore[arg-type]
            data=data,
        )
        payload = event.model_dump()
        line = json.dumps(payload) + "\n"

        with self._lock:
            if self._file and not self._file.closed:
                self._file.write(line)
                if self.auto_flush:
                    self._file.flush()

        return event

    def log_session_start(self, session_record: CaptureSessionRecord) -> CaptureEvent:
        """Log capture session initialization event."""
        return self.log_event("SESSION_START", session_record.model_dump())

    def log_session_stop(self, session_record: CaptureSessionRecord) -> CaptureEvent:
        """Log capture session termination event."""
        return self.log_event("SESSION_STOP", session_record.model_dump())

    def log_packet(self, packet_metadata: PacketMetadata) -> CaptureEvent:
        """Log packet observation event (metadata only, no raw payload)."""
        return self.log_event("PACKET_OBSERVED", packet_metadata.model_dump())

    def log_device_observed(self, device: DeviceIdentity, is_update: bool = False) -> CaptureEvent:
        """Log device identity discovery or state update."""
        event_type = "DEVICE_UPDATED" if is_update else "DEVICE_OBSERVED"
        return self.log_event(event_type, device.model_dump())

    def log_queue_drop(self, total_drops: int, queue_size: int) -> CaptureEvent:
        """Log bounded queue drop event."""
        return self.log_event(
            "INGESTION_QUEUE_DROP",
            {
                "total_drops": total_drops,
                "queue_capacity": queue_size,
                "status": "INGESTION_QUEUE_DROP",
            },
        )

    def log_parse_error(self, interface: str, error_msg: str, packet_len: int = 0) -> CaptureEvent:
        """Log packet parsing failure without halting the sniffer."""
        return self.log_event(
            "PARSE_ERROR",
            {
                "interface": interface,
                "packet_length": packet_len,
                "error_message": error_msg,
            },
        )

    def flush(self) -> None:
        """Flush the underlying file buffer."""
        with self._lock:
            if self._file and not self._file.closed:
                self._file.flush()

    def close(self) -> None:
        """Close the underlying file."""
        with self._lock:
            if self._file and not self._file.closed:
                self._file.flush()
                self._file.close()
                self._file = None

    def __enter__(self) -> CaptureLogger:
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.close()
