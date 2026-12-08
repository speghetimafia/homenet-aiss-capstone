"""Passive live packet capture engine using Scapy AsyncSniffer with bounded queue decoupling."""

from __future__ import annotations

from datetime import datetime, timezone
import os
import platform
import queue
import subprocess
import threading
import time
from pathlib import Path
from typing import Any, Callable

try:
    import scapy
    from scapy.interfaces import get_if_list
    from scapy.layers.inet import ICMP, IP, TCP, UDP
    from scapy.layers.inet6 import IPv6
    from scapy.layers.l2 import ARP, Ether
    from scapy.packet import Packet
    from scapy.sendrecv import AsyncSniffer
except ImportError:  # pragma: no cover
    scapy = None  # type: ignore[assignment]
    AsyncSniffer = None  # type: ignore[assignment,misc]
    Packet = None  # type: ignore[assignment,misc]

from homenet_aiss.ingestion.capture_log import CaptureLogger
from homenet_aiss.ingestion.device_identity import normalize_mac
from homenet_aiss.ingestion.device_registry import DeviceRegistry
from homenet_aiss.ingestion.packet_types import (
    CaptureSessionRecord,
    PacketMetadata,
    get_utc_timestamp_iso,
)


def get_git_commit_sha(repo_root: Path | str | None = None) -> str | None:
    """Retrieve current Git commit SHA safely if within a Git repository."""
    try:
        root = str(repo_root) if repo_root else os.getcwd()
        res = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode == 0:
            return res.stdout.strip()
    except Exception:
        pass
    return None


def generate_session_id(counter: int = 1) -> str:
    """Generate reproducible capture session ID in standard format HN-AISS-CAPTURE-<YYYYMMDD>-<NNN>."""
    today_str = datetime.now(timezone.utc).strftime("%Y%m%d")
    return f"HN-AISS-CAPTURE-{today_str}-{counter:03d}"


def list_available_interfaces() -> list[str]:
    """Return list of network interface names available on the host."""
    if get_if_list is not None:
        try:
            return list(get_if_list())
        except Exception:
            pass

    # Fallback to os.listdir on Linux sysfs
    sys_net = Path("/sys/class/net")
    if sys_net.is_dir():
        return [p.name for p in sys_net.iterdir()]

    return ["lo"]


class PacketParser:
    """Deterministic parser extracting PacketMetadata and device identity observations from raw packets."""

    @staticmethod
    def parse(packet: Any, interface: str, session_id: str) -> PacketMetadata:
        """Parse a Scapy packet into a structured PacketMetadata record."""
        ts = get_utc_timestamp_iso()
        pkt_len = len(packet) if hasattr(packet, "__len__") else 0

        src_mac: str | None = None
        dst_mac: str | None = None
        src_ip: str | None = None
        dst_ip: str | None = None
        ip_version: int | None = None
        protocol: str | None = None
        src_port: int | None = None
        dst_port: int | None = None
        arp_op: str | None = None

        try:
            # 1. Ethernet Layer (L2)
            if hasattr(packet, "haslayer") and packet.haslayer(Ether):
                eth = packet[Ether]
                if eth.src:
                    try:
                        src_mac = normalize_mac(eth.src)
                    except ValueError:
                        src_mac = str(eth.src).lower()
                if eth.dst:
                    try:
                        dst_mac = normalize_mac(eth.dst)
                    except ValueError:
                        dst_mac = str(eth.dst).lower()

            # 2. ARP Layer
            if hasattr(packet, "haslayer") and packet.haslayer(ARP):
                arp = packet[ARP]
                protocol = "ARP"
                if arp.hwsrc:
                    try:
                        src_mac = normalize_mac(arp.hwsrc)
                    except ValueError:
                        src_mac = str(arp.hwsrc).lower()
                if arp.hwdst:
                    try:
                        dst_mac = normalize_mac(arp.hwdst)
                    except ValueError:
                        dst_mac = str(arp.hwdst).lower()
                src_ip = str(arp.psrc) if arp.psrc else None
                dst_ip = str(arp.pdst) if arp.pdst else None

                op_val = getattr(arp, "op", None)
                if op_val == 1:
                    arp_op = "who-has"
                elif op_val == 2:
                    arp_op = "is-at"
                elif op_val is not None:
                    arp_op = f"op_{op_val}"

            # 3. IPv4 Layer
            elif hasattr(packet, "haslayer") and packet.haslayer(IP):
                ip_layer = packet[IP]
                ip_version = 4
                src_ip = str(ip_layer.src)
                dst_ip = str(ip_layer.dst)

                if packet.haslayer(TCP):
                    tcp = packet[TCP]
                    protocol = "TCP"
                    src_port = int(tcp.sport)
                    dst_port = int(tcp.dport)
                elif packet.haslayer(UDP):
                    udp = packet[UDP]
                    protocol = "UDP"
                    src_port = int(udp.sport)
                    dst_port = int(udp.dport)
                elif packet.haslayer(ICMP):
                    protocol = "ICMP"
                else:
                    protocol = f"IP_PROTO_{ip_layer.proto}"

            # 4. IPv6 Layer
            elif hasattr(packet, "haslayer") and packet.haslayer(IPv6):
                ip6_layer = packet[IPv6]
                ip_version = 6
                src_ip = str(ip6_layer.src)
                dst_ip = str(ip6_layer.dst)

                if packet.haslayer(TCP):
                    tcp = packet[TCP]
                    protocol = "TCP"
                    src_port = int(tcp.sport)
                    dst_port = int(tcp.dport)
                elif packet.haslayer(UDP):
                    udp = packet[UDP]
                    protocol = "UDP"
                    src_port = int(udp.sport)
                    dst_port = int(udp.dport)
                else:
                    protocol = f"IPV6_NH_{ip6_layer.nh}"

            # 5. Generic Fallback
            else:
                if protocol is None and hasattr(packet, "name"):
                    protocol = packet.name

            return PacketMetadata(
                capture_session_id=session_id,
                timestamp_utc=ts,
                interface=interface,
                src_mac=src_mac,
                dst_mac=dst_mac,
                src_ip=src_ip,
                dst_ip=dst_ip,
                ip_version=ip_version,
                protocol=protocol,
                src_port=src_port,
                dst_port=dst_port,
                packet_length=pkt_len,
                arp_operation=arp_op,
                parse_status="PARSED",
                error_message=None,
            )
        except Exception as err:
            return PacketMetadata(
                capture_session_id=session_id,
                timestamp_utc=ts,
                interface=interface,
                src_mac=src_mac,
                dst_mac=dst_mac,
                src_ip=src_ip,
                dst_ip=dst_ip,
                ip_version=ip_version,
                protocol=protocol,
                src_port=src_port,
                dst_port=dst_port,
                packet_length=pkt_len,
                arp_operation=arp_op,
                parse_status="PARSE_ERROR",
                error_message=str(err),
            )


class LiveSniffer:
    """Passive packet capture manager encapsulating Scapy AsyncSniffer with bounded queueing."""

    def __init__(
        self,
        interface: str,
        bpf_filter: str | None = None,
        capture_session_id: str | None = None,
        output_log_path: Path | str | None = None,
        device_registry: DeviceRegistry | None = None,
        queue_size: int = 10000,
        git_commit_sha: str | None = None,
        operator_notes: str | None = None,
        duration_seconds: float | None = None,
        packet_count_limit: int | None = None,
        sniffer_factory: Callable[..., Any] | None = None,
        capture_socket_factory: Callable[..., Any] | None = None,
        metadata_callback: Callable[[PacketMetadata], None] | None = None,
        enqueue_observer: Callable[[Any, int], None] | None = None,
        queue_drop_observer: Callable[[], None] | None = None,
    ) -> None:
        if not interface or not isinstance(interface, str):
            raise ValueError(
                f"Capture interface must be an explicit non-empty string, got {interface!r}"
            )

        self.interface = interface
        self.bpf_filter = bpf_filter
        self.session_id = capture_session_id or generate_session_id()
        self.output_log_path = output_log_path
        self.device_registry = device_registry or DeviceRegistry()
        self.queue_size = max(1, queue_size)
        self.git_commit_sha = git_commit_sha or get_git_commit_sha()
        self.operator_notes = operator_notes
        self.duration_seconds = duration_seconds
        self.packet_count_limit = packet_count_limit
        self._sniffer_factory = sniffer_factory or AsyncSniffer
        self.capture_socket_factory = capture_socket_factory
        self.capture_backend_snapshot: dict[str, Any] | None = None
        # Optional downstream observer.  When unset, the accepted B5 behavior
        # and event format are unchanged.  Observers must be non-enforcing.
        self.metadata_callback = metadata_callback
        self.enqueue_observer = enqueue_observer
        self.queue_drop_observer = queue_drop_observer
        self._enqueue_ordinal = 0

        self._lock = threading.RLock()
        self._running = False
        self._stopping = False
        self._stop_done = threading.Event()
        self._producer_done = threading.Event()
        self._stop_error: BaseException | None = None
        self._consumer_error: BaseException | None = None
        self._count_stop_requested = False
        self._queue: queue.Queue[Any] = queue.Queue(maxsize=self.queue_size)
        self._consumer_thread: threading.Thread | None = None
        self._timer: threading.Timer | None = None
        self._sniffer_instance: Any = None
        self._capture_ready = threading.Event()

        self.logger = CaptureLogger(
            output_path=self.output_log_path,
            capture_session_id=self.session_id,
        )

        host_fp = f"{platform.system()}-{platform.release()}-{platform.machine()}"
        self.session_record = CaptureSessionRecord(
            capture_session_id=self.session_id,
            git_commit_sha=self.git_commit_sha,
            host_platform=host_fp,
            capture_interface=self.interface,
            configured_filter=self.bpf_filter,
            start_timestamp_utc=get_utc_timestamp_iso(),
            stop_timestamp_utc=None,
            observed_packet_count=0,
            parse_error_count=0,
            ingestion_queue_drop_count=0,
            operator_notes=self.operator_notes,
        )

    @property
    def is_running(self) -> bool:
        """Return boolean indicator if capture session is actively running."""
        with self._lock:
            return self._running

    @property
    def capture_ready(self) -> bool:
        """Whether the capture backend has completed its start barrier."""
        return self._capture_ready.is_set()

    def wait_capture_ready(self, timeout: float = 2.0) -> bool:
        return self._capture_ready.wait(timeout)

    def _packet_callback(self, pkt: Any) -> None:
        """Producer callback invoked by Scapy AsyncSniffer on packet reception."""
        enqueued = False
        with self._lock:
            if not self._running:
                return
            self._enqueue_ordinal += 1
            enqueue_ordinal = self._enqueue_ordinal
            try:
                self._queue.put_nowait(pkt)
                enqueued = True
            except queue.Full:
                self.session_record.ingestion_queue_drop_count += 1
                if self.queue_drop_observer is not None:
                    try:
                        self.queue_drop_observer()
                    except BaseException as err:
                        self._consumer_error = err
                drops = self.session_record.ingestion_queue_drop_count
                try:
                    self.logger.log_queue_drop(total_drops=drops, queue_size=self.queue_size)
                except Exception as err:
                    self._consumer_error = err
                    threading.Thread(target=self._background_stop, daemon=True).start()
        if enqueued and self.enqueue_observer is not None:
            try:
                self.enqueue_observer(pkt, enqueue_ordinal)
            except BaseException as err:
                with self._lock:
                    self._consumer_error = err
                threading.Thread(target=self._background_stop, daemon=True).start()

    def _consumer_worker(self) -> None:
        try:
            self._consume_packets()
        except BaseException as err:
            self._consumer_error = err
            threading.Thread(target=self._background_stop, daemon=True).start()

    def _consume_packets(self) -> None:
        """Consumer worker loop processing queued packets, updating device registry, and emitting logs."""
        while True:
            try:
                pkt = self._queue.get(timeout=0.2)
            except queue.Empty:
                if self._producer_done.is_set():
                    break
                continue

            if pkt is None:
                # Sentinel to cleanly terminate consumer
                self._queue.task_done()
                break

            try:
                meta = PacketParser.parse(
                    packet=pkt,
                    interface=self.interface,
                    session_id=self.session_id,
                )

                with self._lock:
                    if meta.parse_status == "PARSE_ERROR":
                        self.session_record.parse_error_count += 1
                    else:
                        self.session_record.observed_packet_count += 1
                    current_count = self.session_record.observed_packet_count

                dev = None
                if meta.src_mac:
                    existing = self.device_registry.get_device(meta.src_mac)
                    is_update = existing is not None
                    dev = self.device_registry.register_observation(
                        mac=meta.src_mac,
                        ip=meta.src_ip,
                        timestamp_utc=meta.timestamp_utc,
                    )
            except Exception as err:
                with self._lock:
                    self.session_record.parse_error_count += 1
                self.logger.log_parse_error(
                    interface=self.interface,
                    error_msg=str(err),
                    packet_len=len(pkt) if hasattr(pkt, "__len__") else 0,
                )
            else:
                if dev:
                    self.logger.log_device_observed(dev, is_update=is_update)
                self.logger.log_packet(meta)
                if self.metadata_callback is not None:
                    self.metadata_callback(meta)
                if (
                    self.packet_count_limit is not None
                    and current_count >= self.packet_count_limit
                    and not self._count_stop_requested
                ):
                    self._count_stop_requested = True
                    threading.Thread(target=self._background_stop, daemon=True).start()
            finally:
                self._queue.task_done()

    def start(self) -> None:
        """Start passive packet capture and consumer worker thread."""
        with self._lock:
            if self._running:
                return
            if self._stopping or self._stop_done.is_set():
                raise RuntimeError("Capture sessions cannot be restarted after stopping")

            self._running = True
            self.session_record.start_timestamp_utc = get_utc_timestamp_iso()
            self.logger.log_session_start(self.session_record)

            # Start consumer worker thread
            self._consumer_thread = threading.Thread(
                target=self._consumer_worker,
                name=f"LiveSnifferConsumer-{self.session_id}",
                daemon=True,
            )
            self._consumer_thread.start()

            # Start Scapy AsyncSniffer
            if self._sniffer_factory is not None:
                sniffer_kwargs: dict[str, Any] = {
                    "iface": self.interface,
                    "prn": self._packet_callback,
                    "store": False,
                }
                if self.bpf_filter:
                    sniffer_kwargs["filter"] = self.bpf_filter
                if self.capture_socket_factory is not None:
                    sniffer_kwargs["L2socket"] = self.capture_socket_factory

                self._sniffer_instance = self._sniffer_factory(**sniffer_kwargs)
                if hasattr(self._sniffer_instance, "start"):
                    self._sniffer_instance.start()
                self._capture_ready.set()

            # Start duration timer if bound specified
            if self.duration_seconds and self.duration_seconds > 0:
                self._timer = threading.Timer(self.duration_seconds, self._background_stop)
                self._timer.daemon = True
                self._timer.start()

    def _background_stop(self) -> None:
        """Retain background shutdown errors for the foreground stop caller."""
        try:
            self.stop()
        except Exception:
            pass  # stop() stores the exception and every subsequent caller re-raises it.

    def stop(self) -> CaptureSessionRecord:
        """Stop packet capture cleanly, drain consumer queue, and finalize session record."""
        with self._lock:
            if not self._running and not self._stopping and not self._stop_done.is_set():
                return self.session_record
            owner = not self._stopping and not self._stop_done.is_set()
            if owner:
                self._stopping = True
                self._running = False
                timer = self._timer
                self._timer = None
                driver = self._sniffer_instance
                self._sniffer_instance = None

        if not owner:
            self._stop_done.wait()
            if self._stop_error is not None:
                raise self._stop_error
            return self.session_record

        error: BaseException | None = None
        try:
            if timer:
                timer.cancel()
            try:
                if driver is not None and hasattr(driver, "stop"):
                    driver.stop()
            except BaseException as err:
                error = err
            finally:
                if self.capture_socket_factory is not None and hasattr(self.capture_socket_factory, "snapshot"):
                    try:
                        snapshot = self.capture_socket_factory.snapshot()
                        self.capture_backend_snapshot = snapshot.as_dict() if hasattr(snapshot, "as_dict") else dict(snapshot)
                    except BaseException as err:
                        if error is None:
                            error = err
                self._producer_done.set()
                self._capture_ready.clear()

            if self._consumer_thread:
                self._consumer_thread.join()
            if self._consumer_error is not None and error is None:
                error = self._consumer_error

            self.session_record.stop_timestamp_utc = get_utc_timestamp_iso()
            try:
                self.logger.log_session_stop(self.session_record)
            except BaseException as err:
                if error is None:
                    error = err
            finally:
                try:
                    self.logger.close()
                except BaseException as err:
                    if error is None:
                        error = err
        except BaseException as err:
            if error is None:
                error = err
        finally:
            with self._lock:
                self._stop_error = error
                self._stopping = False
                self._stop_done.set()
        if error is not None:
            raise error
        return self.session_record

    def __enter__(self) -> LiveSniffer:
        self.start()
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.stop()


if __name__ == "__main__":
    import sys
    from homenet_aiss.ingestion.cli import main
    sys.exit(main())

