"""Command-line interface for HomeNet-AiSS passive live network packet sniffer."""

from __future__ import annotations

import argparse
from pathlib import Path
import signal
import sys
import time
from typing import Any

from homenet_aiss.ingestion.device_registry import DeviceRegistry
from homenet_aiss.ingestion.sniffer import (
    LiveSniffer,
    generate_session_id,
    list_available_interfaces,
)


def build_parser() -> argparse.ArgumentParser:
    """Construct CLI argument parser for live ingestion sniffer."""
    parser = argparse.ArgumentParser(
        prog="homenet-aiss-sniffer",
        description="HomeNet-AiSS Passive Live Ingestion & Device Discovery Layer",
    )
    parser.add_argument(
        "--list-interfaces",
        action="store_true",
        help="List available network interfaces on this host and exit without capturing.",
    )
    parser.add_argument(
        "-i",
        "--interface",
        type=str,
        help="Network interface to capture traffic from (mandatory for capture mode).",
    )
    parser.add_argument(
        "-f",
        "--filter",
        type=str,
        default=None,
        help="Optional BPF capture filter expression (e.g. 'ip or arp').",
    )
    parser.add_argument(
        "-d",
        "--duration",
        type=float,
        default=None,
        help="Optional capture duration in seconds before stopping automatically.",
    )
    parser.add_argument(
        "-c",
        "--count",
        type=int,
        default=None,
        help="Optional maximum number of packets to capture before stopping.",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        default=None,
        help="Output structured JSONL log file destination.",
    )
    parser.add_argument(
        "--devices-config",
        type=Path,
        default=None,
        help="Path to manual device mapping YAML/JSON configuration file.",
    )
    parser.add_argument(
        "--queue-size",
        type=int,
        default=10000,
        help="Bounded packet ingestion queue capacity (default: 10000).",
    )
    parser.add_argument(
        "--session-id",
        type=str,
        default=None,
        help="Custom capture session identifier (default: HN-AISS-CAPTURE-<YYYYMMDD>-001).",
    )
    parser.add_argument(
        "--notes",
        type=str,
        default=None,
        help="Optional operator notes to attach to capture session record.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    """Main CLI entrypoint for passive sniffer."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.list_interfaces:
        ifaces = list_available_interfaces()
        print("Available network interfaces:")
        for idx, iface in enumerate(ifaces, 1):
            print(f"  {idx}. {iface}")
        return 0

    if not args.interface:
        parser.error(
            "An explicit capture interface is required (e.g. '--interface eth0' or '--interface lo'). "
            "Use '--list-interfaces' to view available interfaces."
        )

    # Initialize device registry and load mappings if provided
    registry = DeviceRegistry()
    if args.devices_config:
        if not args.devices_config.is_file():
            print(f"Error: Device mapping configuration file not found: {args.devices_config}", file=sys.stderr)
            return 1
        loaded_count = registry.load_manual_mappings(args.devices_config)
        print(f"[DeviceRegistry] Loaded {loaded_count} manual device mappings from {args.devices_config}")

    output_path = args.output
    if output_path is None:
        today_str = time.strftime("%Y%m%d")
        output_path = Path("runtime_data") / "capture" / f"capture_{today_str}.jsonl"

    session_id = args.session_id or generate_session_id()

    print(f"============================================================")
    print(f" HomeNet-AiSS Passive Live Ingestion & Device Discovery")
    print(f"============================================================")
    print(f" Capture Session ID:  {session_id}")
    print(f" Interface:           {args.interface}")
    print(f" BPF Filter:          {args.filter or 'None (capture all)'}")
    print(f" Output JSONL Log:    {output_path}")
    print(f" Duration Bound:      {f'{args.duration}s' if args.duration else 'None (unbounded)'}")
    print(f" Packet Count Limit:  {args.count or 'None (unbounded)'}")
    print(f" Queue Capacity:      {args.queue_size}")
    print(f" Mode:                PASSIVE_OBSERVATION (NO 115-FEATURE EXTRACTION)")
    print(f"============================================================")

    sniffer = LiveSniffer(
        interface=args.interface,
        bpf_filter=args.filter,
        capture_session_id=session_id,
        output_log_path=output_path,
        device_registry=registry,
        queue_size=args.queue_size,
        operator_notes=args.notes,
        duration_seconds=args.duration,
        packet_count_limit=args.count,
    )

    stop_requested = False

    def handle_signal(sig: int, frame: Any) -> None:
        nonlocal stop_requested
        print("\n[Signal] Capture interruption requested. Terminating cleanly...")
        stop_requested = True

    signal.signal(signal.SIGINT, handle_signal)
    signal.signal(signal.SIGTERM, handle_signal)

    sniffer.start()
    print(f"[*] Passive sniffer running on interface '{args.interface}'... (Press Ctrl+C to stop)")

    try:
        while sniffer.is_running and not stop_requested:
            time.sleep(0.5)
    except KeyboardInterrupt:
        pass
    finally:
        record = sniffer.stop()

    print(f"\n============================================================")
    print(f" Capture Session Summary")
    print(f"============================================================")
    print(f" Session ID:           {record.capture_session_id}")
    print(f" Start UTC:            {record.start_timestamp_utc}")
    print(f" Stop UTC:             {record.stop_timestamp_utc}")
    print(f" Observed Packets:     {record.observed_packet_count}")
    print(f" Parse Errors:         {record.parse_error_count}")
    print(f" Ingestion Drops:      {record.ingestion_queue_drop_count}")
    print(f" Discovered Devices:   {len(registry.get_all_devices())}")
    print(f" Log File:             {output_path}")
    print(f"============================================================")

    devices = registry.get_all_devices()
    if devices:
        print("\nObserved Devices:")
        for dev in devices:
            print(
                f"  - MAC: {dev.observed_mac} | IPs: {dev.observed_ips} | "
                f"OUI Hint: {dev.manufacturer_hint or 'Unknown'} | "
                f"Class: {dev.operator_assigned_device_class or 'UNKNOWN'} | "
                f"Source: {dev.mapping_source}"
            )

    return 0


if __name__ == "__main__":
    sys.exit(main())
