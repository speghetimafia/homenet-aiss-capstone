"""Rootless source-qualification instrumentation for the R3 live gate.

This module records evidence and deliberately refuses to infer unsupported
capture semantics.  It can be attached to ``LiveSniffer`` using the optional
``enqueue_observer`` and ``metadata_callback`` hooks, but it never opens a
socket, enters a namespace, invokes sudo, or changes network state.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import StrEnum
import hashlib
import json
import os
from pathlib import Path
import platform
import sys
import tempfile
import time
from typing import Any

from homenet_aiss.ingestion.packet_types import PacketMetadata
from homenet_aiss.ingestion.sniffer import get_git_commit_sha

UNKNOWN = "UNKNOWN"


class QualificationState(StrEnum):
    STARTING = "STARTING"
    RUNNING = "RUNNING"
    STOP_REQUESTED = "STOP_REQUESTED"
    BOUNDED_DRAIN = "BOUNDED_DRAIN"
    CLOSED = "CLOSED"
    SEALED = "SEALED"
    INCONCLUSIVE = "INCONCLUSIVE"


@dataclass(frozen=True)
class QualificationSourceConfig:
    interface: str
    bpf_filter: str
    max_duration_seconds: float = 30.0
    queue_capacity: int = 10_000
    expected_namespace: str = UNKNOWN
    expected_source: str = "10.250.42.10"
    expected_destination: str = "10.250.42.20"
    expected_protocol: str = "icmp-echo-request"

    def __post_init__(self) -> None:
        if not self.interface or not self.bpf_filter:
            raise ValueError("interface and BPF filter are required")
        if not 0 < self.max_duration_seconds <= 300:
            raise ValueError("maximum duration must be in (0, 300] seconds")
        if self.queue_capacity < 1:
            raise ValueError("queue capacity must be positive")

    def validate_interface(self, observed_interface: str) -> None:
        if observed_interface != self.interface:
            raise ValueError(f"capture interface mismatch: expected {self.interface!r}, got {observed_interface!r}")

    def validate_namespace(self, observed_inode: int | str, approved_inode: int | str) -> None:
        if observed_inode == UNKNOWN or approved_inode == UNKNOWN or observed_inode != approved_inode:
            raise ValueError("namespace identity is missing or does not match the approved inode")


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def executable_identity() -> dict[str, str]:
    """Return both the invoked interpreter path and the kernel-resolved path."""
    invoked = sys.executable or UNKNOWN
    try:
        proc_link = os.readlink("/proc/self/exe")
    except OSError:
        proc_link = UNKNOWN
    canonical = str(Path(invoked).resolve()) if invoked != UNKNOWN else UNKNOWN
    if proc_link != UNKNOWN:
        canonical = str(Path(proc_link).resolve())
    digest = UNKNOWN
    try:
        digest = _sha256_file(Path(canonical))
    except OSError:
        pass
    return {
        "invoked_executable": invoked,
        "canonical_executable": canonical,
        "proc_self_exe": proc_link,
        "executable_sha256": digest,
    }


def process_provenance() -> dict[str, Any]:
    """Capture process/executable identity without privileged inspection."""
    identity = executable_identity()
    try:
        namespace_inode = os.stat("/proc/self/ns/net").st_ino
    except OSError:
        namespace_inode = UNKNOWN
    return {
        "pid": os.getpid(),
        "executable": identity["proc_self_exe"],
        "invoked_executable": identity["invoked_executable"],
        "canonical_executable": identity["canonical_executable"],
        "proc_self_exe": identity["proc_self_exe"],
        "executable_sha256": identity["executable_sha256"],
        "python": sys.version,
        "platform": platform.platform(),
        "git_commit": get_git_commit_sha(),
        "process_namespace_inode": namespace_inode,
        "timestamp_origin": "B5_APPLICATION_OBSERVATION_UTC",
        "capture_timestamp_support": UNKNOWN,
        "capture_timestamp_clock_domain": UNKNOWN,
        "capture_timestamp_precision": UNKNOWN,
        "kernel_drop_counter": UNKNOWN,
        "kernel_drop_counter_source": UNKNOWN,
        "kernel_packet_count": UNKNOWN,
        "capture_ready": False,
        "capture_ready_utc": UNKNOWN,
        "capture_backend": UNKNOWN,
    }


@dataclass
class _PendingFrame:
    ordinal: int
    digest: str
    captured_length: int
    original_length: str = UNKNOWN
    truncation: str = UNKNOWN
    capture_timestamp_utc: str = UNKNOWN
    capture_timestamp_raw: str | int | float = UNKNOWN
    icmp_sequence: int | str = UNKNOWN


@dataclass
class QualificationSession:
    """Bounded append-only qualification evidence state machine."""

    session_id: str
    source: QualificationSourceConfig
    evidence_dir: Path
    process: dict[str, Any] = field(default_factory=process_provenance)
    state: QualificationState = QualificationState.STARTING
    termination_reason: str | None = None
    stop_deadline_monotonic: float | None = None
    enqueue_count: int = 0
    delivered_count: int = 0
    durable_count: int = 0
    application_queue_drops: int = 0
    parse_errors: int = 0
    buffered_or_unaccounted: int | str = 0
    duplicate_count: int = 0
    ordinal_gap_count: int = 0
    icmp_sequence_gap_count: int = 0
    _pending: dict[int, _PendingFrame] = field(default_factory=dict, repr=False)
    _events: list[dict[str, Any]] = field(default_factory=list, repr=False)
    _seen_digests: set[str] = field(default_factory=set, repr=False)
    _last_ordinal: int | None = field(default=None, repr=False)
    _last_icmp_sequence: int | None = field(default=None, repr=False)
    _started_monotonic: float | None = field(default=None, repr=False)

    def start(self) -> None:
        if self.state != QualificationState.STARTING:
            raise RuntimeError(f"cannot start from {self.state.value}")
        self._started_monotonic = time.monotonic()
        self.state = QualificationState.RUNNING

    def observe_enqueue(self, raw_packet: Any, ordinal: int) -> None:
        if self.state not in {QualificationState.RUNNING, QualificationState.STOP_REQUESTED}:
            raise RuntimeError(f"cannot observe enqueue from {self.state.value}")
        try:
            raw = bytes(raw_packet)
        except Exception:
            raw = repr(raw_packet).encode("utf-8", "replace")
        digest = hashlib.sha256(raw).hexdigest()
        capture_timestamp_raw: Any = getattr(raw_packet, "time", UNKNOWN)
        capture_timestamp_utc = UNKNOWN
        if capture_timestamp_raw != UNKNOWN:
            try:
                capture_timestamp_utc = datetime.fromtimestamp(float(capture_timestamp_raw), timezone.utc).isoformat()
            except (TypeError, ValueError, OverflowError, OSError):
                capture_timestamp_raw = UNKNOWN
        icmp_sequence: int | str = UNKNOWN
        try:
            icmp = raw_packet.getlayer("ICMP") if hasattr(raw_packet, "getlayer") else None
            value = getattr(icmp, "seq", None)
            if value is not None:
                icmp_sequence = int(value)
        except (TypeError, ValueError, AttributeError):
            icmp_sequence = UNKNOWN
        self.enqueue_count += 1
        if self._last_ordinal is not None and ordinal != self._last_ordinal + 1:
            self.ordinal_gap_count += max(1, ordinal - self._last_ordinal - 1)
        self._last_ordinal = ordinal
        if isinstance(icmp_sequence, int):
            if self._last_icmp_sequence is not None and icmp_sequence != self._last_icmp_sequence + 1:
                self.icmp_sequence_gap_count += max(1, icmp_sequence - self._last_icmp_sequence - 1)
            self._last_icmp_sequence = icmp_sequence
        if digest in self._seen_digests:
            self.duplicate_count += 1
        self._seen_digests.add(digest)
        self._pending[ordinal] = _PendingFrame(
            ordinal=ordinal,
            digest=digest,
            captured_length=len(raw),
            capture_timestamp_utc=capture_timestamp_utc,
            capture_timestamp_raw=capture_timestamp_raw,
            icmp_sequence=icmp_sequence,
        )
        if len(self._pending) > self.source.queue_capacity:
            self.buffered_or_unaccounted = UNKNOWN
            oldest = min(self._pending)
            self._pending.pop(oldest, None)

    def observe_metadata(self, metadata: PacketMetadata) -> None:
        if self.state not in {QualificationState.RUNNING, QualificationState.STOP_REQUESTED, QualificationState.BOUNDED_DRAIN}:
            raise RuntimeError(f"cannot observe metadata from {self.state.value}")
        self.delivered_count += 1
        ordinal = min(self._pending) if self._pending else None
        pending = self._pending.pop(ordinal) if ordinal is not None else None
        if metadata.parse_status != "PARSED":
            self.parse_errors += 1
        event = {
            "ordinal": ordinal if ordinal is not None else UNKNOWN,
            "capture_timestamp_utc": pending.capture_timestamp_utc if pending else UNKNOWN,
            "capture_timestamp_raw": pending.capture_timestamp_raw if pending else UNKNOWN,
            "application_observation_timestamp_utc": metadata.timestamp_utc,
            "timestamp_origin": "SO_TIMESTAMPNS_KERNEL" if pending and pending.capture_timestamp_utc != UNKNOWN else "B5_APPLICATION_OBSERVATION_UTC",
            "frame_digest_sha256": pending.digest if pending else UNKNOWN,
            "captured_length": pending.captured_length if pending else UNKNOWN,
            "original_length": pending.original_length if pending else UNKNOWN,
            "truncation": pending.truncation if pending else UNKNOWN,
            "icmp_sequence": pending.icmp_sequence if pending else UNKNOWN,
            "metadata": metadata.model_dump(),
        }
        self._events.append(event)

    def record_capture_ready(self, *, timestamp_utc: str | None = None) -> None:
        self.process["capture_ready"] = True
        self.process["capture_ready_utc"] = timestamp_utc or datetime.now(timezone.utc).isoformat()

    def record_backend_snapshot(self, snapshot: dict[str, Any]) -> None:
        self.process["capture_backend"] = snapshot
        self.process["capture_timestamp_support"] = snapshot.get("timestamp_support", UNKNOWN)
        self.process["capture_timestamp_clock_domain"] = snapshot.get("timestamp_clock_domain", UNKNOWN)
        self.process["capture_timestamp_precision"] = snapshot.get("timestamp_precision", UNKNOWN)
        self.process["kernel_drop_counter"] = snapshot.get("kernel_drop_count", UNKNOWN)
        self.process["kernel_drop_counter_source"] = snapshot.get("kernel_counter_source", UNKNOWN)
        self.process["kernel_packet_count"] = snapshot.get("kernel_packet_count", UNKNOWN)

    def record_queue_drop(self) -> None:
        self.application_queue_drops += 1

    def request_stop(self, reason: str = "OPERATOR_REQUEST", drain_seconds: float = 2.0) -> None:
        if self.state != QualificationState.RUNNING:
            raise RuntimeError(f"cannot request stop from {self.state.value}")
        self.termination_reason = reason
        self.stop_deadline_monotonic = time.monotonic() + max(0.0, drain_seconds)
        self.state = QualificationState.STOP_REQUESTED

    def finalize(self, *, buffered_or_unaccounted: int | str = 0) -> Path:
        if self.state not in {QualificationState.STOP_REQUESTED, QualificationState.RUNNING}:
            raise RuntimeError(f"cannot finalize from {self.state.value}")
        if self.state == QualificationState.RUNNING:
            self.request_stop("BOUNDED_DURATION")
        self.state = QualificationState.BOUNDED_DRAIN
        self.buffered_or_unaccounted = buffered_or_unaccounted
        if self.stop_deadline_monotonic is not None and time.monotonic() > self.stop_deadline_monotonic:
            self.termination_reason = "DRAIN_DEADLINE_EXPIRED"
        self.durable_count = len(self._events)
        self.state = QualificationState.CLOSED
        incomplete = (
            bool(self._pending)
            or self.buffered_or_unaccounted != 0
            or self.application_queue_drops > 0
            or self.ordinal_gap_count > 0
            or self.icmp_sequence_gap_count > 0
            or any(event["frame_digest_sha256"] == UNKNOWN for event in self._events)
            or not self.process.get("capture_ready", False)
            or self.process.get("capture_timestamp_support", UNKNOWN) == UNKNOWN
            or self.process.get("kernel_drop_counter", UNKNOWN) == UNKNOWN
        )
        if incomplete:
            self.state = QualificationState.INCONCLUSIVE
        payload = {
            "schema": "R3_LIVE_SOURCE_QUALIFICATION_V1",
            "session_id": self.session_id,
            "state": self.state.value,
            "qualification_status": "INCONCLUSIVE" if incomplete else "PASS",
            "source": self.source.__dict__,
            "process": self.process,
            "termination_reason": self.termination_reason,
            "counters": {
                "enqueued": self.enqueue_count,
                "delivered_to_callback": self.delivered_count,
                "durably_persisted": self.durable_count,
                "application_queue_drops": self.application_queue_drops,
                "kernel_capture_drops": self.process["kernel_drop_counter"],
                "parse_errors": self.parse_errors,
                "buffered_or_unaccounted": self.buffered_or_unaccounted,
                "duplicates": self.duplicate_count,
                "ordinal_gaps": self.ordinal_gap_count,
                "icmp_sequence_gaps": self.icmp_sequence_gap_count,
            },
            "events": self._events,
            "sealed_utc": datetime.now(timezone.utc).isoformat(),
        }
        self.evidence_dir.mkdir(parents=True, exist_ok=True)
        destination = self.evidence_dir / f"{self.session_id}.json"
        if destination.exists():
            raise FileExistsError(f"refusing to overwrite qualification evidence: {destination}")
        fd, temp_name = tempfile.mkstemp(prefix=f".{self.session_id}.", suffix=".tmp", dir=self.evidence_dir)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as stream:
                json.dump(payload, stream, sort_keys=True, indent=2)
                stream.write("\n")
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temp_name, destination)
            directory_fd = os.open(self.evidence_dir, os.O_RDONLY | os.O_DIRECTORY)
            try:
                os.fsync(directory_fd)
            finally:
                os.close(directory_fd)
        finally:
            if os.path.exists(temp_name):
                os.unlink(temp_name)
        return destination


class QualificationBridge:
    """Adapter for the two optional B5 observer callbacks."""

    def __init__(self, session: QualificationSession) -> None:
        self.session = session

    def on_enqueue(self, raw_packet: Any, ordinal: int) -> None:
        self.session.observe_enqueue(raw_packet, ordinal)

    def on_metadata(self, metadata: PacketMetadata) -> None:
        self.session.observe_metadata(metadata)

    def on_queue_drop(self) -> None:
        self.session.record_queue_drop()


__all__ = [
    "UNKNOWN",
    "QualificationBridge",
    "QualificationSourceConfig",
    "QualificationState",
    "QualificationSession",
    "process_provenance",
]
