"""Instrumented native Linux packet-socket backend for R3 qualification.

Scapy's native Linux ``L2ListenSocket`` is retained as the capture engine.  A
small factory wrapper records when the socket is actually constructed, enables
the existing kernel ``SO_TIMESTAMPNS`` path, and reads Linux
``PACKET_STATISTICS`` on close.  It does not alter ordinary B5 behavior unless
the factory is explicitly supplied by the R3 runner.
"""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
from pathlib import Path
import socket
import struct
import threading
from typing import Any

try:
    import scapy
    from scapy.arch.linux import L2ListenSocket
    from scapy.config import conf
except ImportError:  # pragma: no cover
    scapy = None  # type: ignore[assignment]
    L2ListenSocket = None  # type: ignore[assignment,misc]
    conf = None  # type: ignore[assignment]


SOL_PACKET = getattr(socket, "SOL_PACKET", 263)
PACKET_STATISTICS = 6


@dataclass(frozen=True)
class CaptureBackendSnapshot:
    backend: str
    scapy_version: str
    scapy_use_pcap: bool | str
    timestamp_support: str
    timestamp_clock_domain: str
    timestamp_precision: str
    kernel_packet_count: int | str
    kernel_drop_count: int | str
    kernel_counter_source: str
    ready: bool
    capture_library: str
    capture_library_sha256: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "backend": self.backend,
            "scapy_version": self.scapy_version,
            "scapy_use_pcap": self.scapy_use_pcap,
            "timestamp_support": self.timestamp_support,
            "timestamp_clock_domain": self.timestamp_clock_domain,
            "timestamp_precision": self.timestamp_precision,
            "kernel_packet_count": self.kernel_packet_count,
            "kernel_drop_count": self.kernel_drop_count,
            "kernel_counter_source": self.kernel_counter_source,
            "ready": self.ready,
            "capture_library": self.capture_library,
            "capture_library_sha256": self.capture_library_sha256,
        }


def _scapy_identity() -> tuple[str, str]:
    path = Path(getattr(scapy, "__file__", "UNKNOWN")) if scapy is not None else Path("UNKNOWN")
    if not path.is_file():
        return "UNKNOWN", "UNKNOWN"
    return str(path.resolve()), hashlib.sha256(path.read_bytes()).hexdigest()


class InstrumentedL2ListenSocket(L2ListenSocket):
    """Native PF_PACKET socket with explicit readiness and statistics hooks."""

    def __init__(self, *args: Any, ready_event: threading.Event, **kwargs: Any) -> None:
        self._r3_ready_event = ready_event
        self._r3_packets: int | str = "UNKNOWN"
        self._r3_drops: int | str = "UNKNOWN"
        self._r3_closed = False
        super().__init__(*args, **kwargs)
        self._r3_timestamp_support = "SO_TIMESTAMPNS_KERNEL" if getattr(self, "auxdata_available", False) else "UNKNOWN"
        self._r3_ready_event.set()

    def _read_statistics(self) -> None:
        try:
            raw = self.ins.getsockopt(SOL_PACKET, PACKET_STATISTICS, 8)
            packets, drops = struct.unpack("=II", raw)
            self._r3_packets = int(packets)
            self._r3_drops = int(drops)
        except (OSError, struct.error, AttributeError):
            self._r3_packets = "UNKNOWN"
            self._r3_drops = "UNKNOWN"

    def snapshot(self) -> CaptureBackendSnapshot:
        library, library_sha256 = _scapy_identity()
        return CaptureBackendSnapshot(
            backend="scapy.arch.linux.L2ListenSocket",
            scapy_version=str(getattr(scapy, "__version__", "UNKNOWN")),
            scapy_use_pcap=bool(getattr(conf, "use_pcap", False)) if conf is not None else "UNKNOWN",
            timestamp_support=self._r3_timestamp_support,
            timestamp_clock_domain="CLOCK_REALTIME" if self._r3_timestamp_support != "UNKNOWN" else "UNKNOWN",
            timestamp_precision="nanoseconds" if self._r3_timestamp_support != "UNKNOWN" else "UNKNOWN",
            kernel_packet_count=self._r3_packets,
            kernel_drop_count=self._r3_drops,
            kernel_counter_source="LINUX_PACKET_STATISTICS",
            ready=self._r3_ready_event.is_set(),
            capture_library=library,
            capture_library_sha256=library_sha256,
        )

    def close(self) -> None:
        if not self._r3_closed:
            self._read_statistics()
            self._r3_closed = True
        super().close()


class InstrumentedSocketFactory:
    """Callable accepted by Scapy AsyncSniffer as its ``L2socket`` class."""

    def __init__(self) -> None:
        self.ready_event = threading.Event()
        self.socket: InstrumentedL2ListenSocket | None = None

    def __call__(self, *args: Any, **kwargs: Any) -> InstrumentedL2ListenSocket:
        self.socket = InstrumentedL2ListenSocket(*args, ready_event=self.ready_event, **kwargs)
        return self.socket

    def snapshot(self) -> CaptureBackendSnapshot:
        library, library_sha256 = _scapy_identity()
        if self.socket is None:
            return CaptureBackendSnapshot(
                backend="scapy.arch.linux.L2ListenSocket",
                scapy_version=str(getattr(scapy, "__version__", "UNKNOWN")),
                scapy_use_pcap=bool(getattr(conf, "use_pcap", False)) if conf is not None else "UNKNOWN",
                timestamp_support="UNKNOWN",
                timestamp_clock_domain="UNKNOWN",
                timestamp_precision="UNKNOWN",
                kernel_packet_count="UNKNOWN",
                kernel_drop_count="UNKNOWN",
                kernel_counter_source="UNKNOWN",
                ready=False,
                capture_library=library,
                capture_library_sha256=library_sha256,
            )
        return self.socket.snapshot()
