"""Deterministic, bounded feature contract for LIVE_OPERATIONAL_V1.

The contract deliberately uses only fields already exposed by ``PacketMetadata``.
It does not claim capture-kernel timestamp or N-BaIoT 115-feature equivalence.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
import hashlib
import json
import math
from statistics import mean, pvariance
from typing import Any

from homenet_aiss.ingestion.packet_types import PacketMetadata

OPERATIONAL_FEATURE_SCHEMA = "LIVE_OPERATIONAL_V1_FEATURES_2026-12-04"
OPERATIONAL_SOURCE_LABEL = "LIVE_PACKET_OBSERVATION"
OPERATIONAL_REPLAY_SOURCE_LABEL = "OFFLINE_REPLAY"
VALID_OPERATIONAL_SOURCE_LABELS = frozenset({OPERATIONAL_SOURCE_LABEL, OPERATIONAL_REPLAY_SOURCE_LABEL})
SOURCE_PROVENANCE_BY_LABEL = {
    OPERATIONAL_SOURCE_LABEL: "ACTUAL_LIVE",
    OPERATIONAL_REPLAY_SOURCE_LABEL: "OFFLINE_REPLAY",
}


def source_provenance_for_label(source_label: str) -> str:
    """Return the only truthful provenance value for an event source label."""
    return SOURCE_PROVENANCE_BY_LABEL.get(source_label, "UNKNOWN")
TIMESTAMP_ORIGIN = "B5_APPLICATION_OBSERVATION_UTC"
WINDOW_SECONDS = 5.0
INACTIVITY_TIMEOUT_SECONDS = 30.0
MAX_ACTIVE_WINDOWS = 1024
MAX_PACKETS_PER_WINDOW = 10_000

FEATURE_NAMES: tuple[str, ...] = (
    "packet_count",
    "byte_count",
    "flow_duration_seconds",
    "forward_packet_count",
    "reverse_packet_count",
    "forward_byte_count",
    "reverse_byte_count",
    "packet_size_mean",
    "packet_size_variance",
    "iat_mean_seconds",
    "iat_variance_seconds",
    "connection_frequency_hz",
    "destination_diversity",
    "source_activity_rate_hz",
    "protocol_icmp_ratio",
    "protocol_tcp_ratio",
    "protocol_udp_ratio",
    "protocol_arp_ratio",
)


def _parse_timestamp(value: str) -> float:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError) as exc:
        raise ValueError(f"timestamp_utc must be an ISO-8601 timestamp: {value!r}") from exc
    if parsed.tzinfo is None:
        raise ValueError("timestamp_utc must include an explicit timezone")
    epoch = parsed.timestamp()
    if not math.isfinite(epoch):
        raise ValueError("timestamp_utc must be finite")
    return epoch


@dataclass(frozen=True)
class OperationalPacket:
    """Validated packet observation with explicit timestamp provenance."""

    timestamp_utc: str
    interface: str
    src_ip: str | None
    dst_ip: str | None
    src_mac: str | None
    dst_mac: str | None
    protocol: str | None
    src_port: int | None
    dst_port: int | None
    packet_length: int
    capture_session_id: str
    parse_status: str = "PARSED"

    @classmethod
    def from_metadata(cls, metadata: PacketMetadata) -> "OperationalPacket":
        return cls(
            timestamp_utc=metadata.timestamp_utc,
            interface=metadata.interface,
            src_ip=metadata.src_ip,
            dst_ip=metadata.dst_ip,
            src_mac=metadata.src_mac,
            dst_mac=metadata.dst_mac,
            protocol=metadata.protocol,
            src_port=metadata.src_port,
            dst_port=metadata.dst_port,
            packet_length=metadata.packet_length,
            capture_session_id=metadata.capture_session_id,
            parse_status=metadata.parse_status,
        )

    def epoch_seconds(self) -> float:
        return _parse_timestamp(self.timestamp_utc)

    def endpoint_pair(self) -> tuple[str, str]:
        source = self.src_ip or self.src_mac
        destination = self.dst_ip or self.dst_mac
        if not source or not destination:
            raise ValueError("operational feature extraction requires source and destination identity")
        return str(source), str(destination)


@dataclass(frozen=True)
class OperationalFeatureVector:
    """One complete or explicitly uncertain flow/window vector."""

    window_id: str
    flow_id: str
    capture_session_id: str
    interface: str
    event_start_utc: str
    event_end_utc: str
    device_binding: str
    feature_schema: str
    source_label: str
    timestamp_origin: str
    features: tuple[float, ...]
    complete: bool
    uncertainty_reasons: tuple[str, ...] = ()
    provenance: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if len(self.features) != len(FEATURE_NAMES):
            raise ValueError(f"expected {len(FEATURE_NAMES)} operational features")
        if any(not math.isfinite(float(value)) for value in self.features):
            raise ValueError("operational features must be finite")
        if self.feature_schema != OPERATIONAL_FEATURE_SCHEMA:
            raise ValueError("unsupported operational feature schema")
        if self.source_label not in VALID_OPERATIONAL_SOURCE_LABELS:
            raise ValueError("invalid operational source label")

    def as_dict(self) -> dict[str, Any]:
        return {
            "window_id": self.window_id,
            "flow_id": self.flow_id,
            "capture_session_id": self.capture_session_id,
            "interface": self.interface,
            "event_start_utc": self.event_start_utc,
            "event_end_utc": self.event_end_utc,
            "device_binding": self.device_binding,
            "feature_schema": self.feature_schema,
            "source_label": self.source_label,
            "timestamp_origin": self.timestamp_origin,
            "feature_names": list(FEATURE_NAMES),
            "features": list(self.features),
            "complete": self.complete,
            "uncertainty_reasons": list(self.uncertainty_reasons),
            "provenance": self.provenance,
        }

    def digest(self) -> str:
        encoded = json.dumps(self.as_dict(), sort_keys=True, separators=(",", ":")).encode()
        return hashlib.sha256(encoded).hexdigest()


@dataclass
class _WindowState:
    first_epoch: float
    last_epoch: float
    packets: list[tuple[float, int, bool, str]] = field(default_factory=list)
    uncertainty: set[str] = field(default_factory=set)
    source_ids: set[str] = field(default_factory=set)
    destination_ids: set[str] = field(default_factory=set)
    capture_session_ids: set[str] = field(default_factory=set)
    interfaces: set[str] = field(default_factory=set)
    device_binding: str | None = None
    packet_keys: set[tuple[float, int, str, str, str | None, str | None]] = field(default_factory=set)


class OperationalWindowExtractor:
    """Bounded event-time flow/window aggregation.

    Windows are tumbling and keyed by a canonical bidirectional endpoint tuple.
    Late/out-of-order observations are retained but mark the resulting vector
    uncertain; callers must exclude uncertain vectors from qualification.
    """

    def __init__(
        self,
        *,
        window_seconds: float = WINDOW_SECONDS,
        inactivity_timeout_seconds: float = INACTIVITY_TIMEOUT_SECONDS,
        max_active_windows: int = MAX_ACTIVE_WINDOWS,
        max_packets_per_window: int = MAX_PACKETS_PER_WINDOW,
        source_label: str = OPERATIONAL_SOURCE_LABEL,
    ) -> None:
        if window_seconds <= 0 or inactivity_timeout_seconds <= 0:
            raise ValueError("window and inactivity timeout must be positive")
        self.window_seconds = float(window_seconds)
        self.inactivity_timeout_seconds = float(inactivity_timeout_seconds)
        self.max_active_windows = int(max_active_windows)
        self.max_packets_per_window = int(max_packets_per_window)
        if source_label not in VALID_OPERATIONAL_SOURCE_LABELS:
            raise ValueError(f"unsupported operational source label: {source_label}")
        self.source_label = source_label
        self._windows: dict[tuple[str, int], _WindowState] = {}
        self._last_epoch: float | None = None
        self.accepted_packets = 0
        self.rejected_packets = 0
        self.late_packets = 0
        self.overflow_packets = 0
        self.duplicate_packets = 0

    @staticmethod
    def _flow_identity(packet: OperationalPacket) -> tuple[str, bool, str, str, str]:
        source, destination = packet.endpoint_pair()
        src_port = packet.src_port if packet.src_port is not None else "-"
        dst_port = packet.dst_port if packet.dst_port is not None else "-"
        forward = (source, src_port, destination, dst_port)
        reverse = (destination, dst_port, source, src_port)
        canonical, is_forward = (forward, True) if forward <= reverse else (reverse, False)
        protocol = (packet.protocol or "UNKNOWN").upper()
        raw = json.dumps({"endpoints": canonical, "protocol": protocol}, separators=(",", ":"), sort_keys=True)
        return hashlib.sha256(raw.encode()).hexdigest()[:24], is_forward, source, destination, protocol

    def ingest(self, metadata: PacketMetadata | OperationalPacket) -> list[OperationalFeatureVector]:
        packet = metadata if isinstance(metadata, OperationalPacket) else OperationalPacket.from_metadata(metadata)
        if packet.parse_status != "PARSED" or packet.packet_length < 0:
            self.rejected_packets += 1
            return []
        try:
            epoch = packet.epoch_seconds()
            flow_id, forward, source, destination, protocol = self._flow_identity(packet)
        except ValueError:
            self.rejected_packets += 1
            return []
        if self._last_epoch is not None and epoch < self._last_epoch:
            self.late_packets += 1
        self._last_epoch = max(epoch, self._last_epoch or epoch)
        window_start = int(math.floor(epoch / self.window_seconds))
        key = (flow_id, window_start)
        state = self._windows.get(key)
        if state is None:
            if len(self._windows) >= self.max_active_windows:
                self.rejected_packets += 1
                self.overflow_packets += 1
                return []
            state = _WindowState(first_epoch=epoch, last_epoch=epoch)
            self._windows[key] = state
        if len(state.packets) >= self.max_packets_per_window:
            self.rejected_packets += 1
            self.overflow_packets += 1
            state.uncertainty.add("MAX_PACKETS_PER_WINDOW")
            return []
        packet_key = (epoch, int(packet.packet_length), source, destination, packet.protocol, packet.interface)
        if packet_key in state.packet_keys:
            self.rejected_packets += 1
            self.duplicate_packets += 1
            return []
        state.packet_keys.add(packet_key)
        if epoch < state.last_epoch:
            state.uncertainty.add("OUT_OF_ORDER_EVENT_TIME")
        state.first_epoch = min(state.first_epoch, epoch)
        state.last_epoch = max(state.last_epoch, epoch)
        state.packets.append((epoch, int(packet.packet_length), forward, protocol))
        state.source_ids.add(source)
        state.destination_ids.add(destination)
        if state.device_binding is None:
            state.device_binding = source
        state.capture_session_ids.add(packet.capture_session_id)
        state.interfaces.add(packet.interface)
        self.accepted_packets += 1
        return self._flush_expired(epoch)

    def flush(self, *, force: bool = True) -> list[OperationalFeatureVector]:
        if not force:
            return []
        vectors = [self._build_vector(key, state) for key, state in list(self._windows.items())]
        self._windows.clear()
        return vectors

    def _flush_expired(self, now_epoch: float) -> list[OperationalFeatureVector]:
        expired: list[tuple[str, int]] = []
        for key, state in self._windows.items():
            if now_epoch - state.last_epoch >= self.inactivity_timeout_seconds:
                expired.append(key)
        vectors = [self._build_vector(key, self._windows.pop(key)) for key in expired]
        return vectors

    def _build_vector(self, key: tuple[str, int], state: _WindowState) -> OperationalFeatureVector:
        flow_id, window_start = key
        packets = sorted(state.packets, key=lambda item: item[0])
        times = [item[0] for item in packets]
        lengths = [item[1] for item in packets]
        directions = [item[2] for item in packets]
        protocols = [item[3] for item in packets]
        count = len(packets)
        duration = (max(times) - min(times)) if count else 0.0
        iats = [b - a for a, b in zip(times, times[1:])]
        protocol_ratio = lambda name: protocols.count(name) / count if count else 0.0
        features = (
            float(count),
            float(sum(lengths)),
            float(duration),
            float(sum(directions)),
            float(count - sum(directions)),
            float(sum(length for length, direction in zip(lengths, directions) if direction)),
            float(sum(length for length, direction in zip(lengths, directions) if not direction)),
            float(mean(lengths) if lengths else 0.0),
            float(pvariance(lengths) if len(lengths) > 1 else 0.0),
            float(mean(iats) if iats else 0.0),
            float(pvariance(iats) if len(iats) > 1 else 0.0),
            float(count / max(duration, self.window_seconds)),
            float(len(state.destination_ids)),
            float(len(state.source_ids) / self.window_seconds),
            protocol_ratio("ICMP"),
            protocol_ratio("TCP"),
            protocol_ratio("UDP"),
            protocol_ratio("ARP"),
        )
        start = datetime.fromtimestamp(min(times), tz=timezone.utc).isoformat()
        end = datetime.fromtimestamp(max(times), tz=timezone.utc).isoformat()
        window_id = f"{flow_id}:{window_start}"
        reasons = set(state.uncertainty)
        if self.late_packets:
            reasons.add("LATE_PACKET_OBSERVED")
        return OperationalFeatureVector(
            window_id=window_id,
            flow_id=flow_id,
            capture_session_id=sorted(state.capture_session_ids)[0] if len(state.capture_session_ids) == 1 else "MULTI_SESSION_UNSUPPORTED",
            interface=sorted(state.interfaces)[0] if len(state.interfaces) == 1 else "MULTI_INTERFACE_UNSUPPORTED",
            event_start_utc=start,
            event_end_utc=end,
            device_binding=state.device_binding or "UNKNOWN",
            feature_schema=OPERATIONAL_FEATURE_SCHEMA,
            source_label=self.source_label,
            timestamp_origin=TIMESTAMP_ORIGIN,
            features=features,
            complete=not reasons,
            uncertainty_reasons=tuple(sorted(reasons)),
            provenance={
                "window_seconds": self.window_seconds,
                "inactivity_timeout_seconds": self.inactivity_timeout_seconds,
                "accepted_packets": self.accepted_packets,
                "rejected_packets": self.rejected_packets,
                "late_packets": self.late_packets,
                "overflow_packets": self.overflow_packets,
                "duplicate_packets": self.duplicate_packets,
            },
        )
