"""Rootless LIVE_OPERATIONAL_V1 rehearsal command.

The command intentionally accepts fixture replay only. A live capture command
requires a separately reviewed operator procedure and is not exposed here.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

from homenet_aiss.ingestion.packet_types import PacketMetadata
from homenet_aiss.operational_v1.contracts import FEATURE_NAMES, OPERATIONAL_REPLAY_SOURCE_LABEL, OperationalWindowExtractor
from homenet_aiss.operational_v1.detector import OperationalDetector
from homenet_aiss.operational_v1.pipeline import OperationalPipeline
from homenet_aiss.operational_v1.store import OperationalEventStore
from homenet_aiss.operational_v1.closed_loop import LifecycleLedger
from homenet_aiss.adaptation.pipeline import AdaptationPipeline


def _fixture_packet(index: int) -> PacketMetadata:
    stamp = datetime(2026, 12, 4, tzinfo=timezone.utc).timestamp() + index
    timestamp = datetime.fromtimestamp(stamp, timezone.utc).isoformat()
    return PacketMetadata(
        capture_session_id="HN-AISS-OPS-FIXTURE-001",
        timestamp_utc=timestamp,
        interface="fixture0",
        src_mac="02:00:00:00:00:01",
        dst_mac="02:00:00:00:00:02",
        src_ip="10.0.0.1",
        dst_ip="10.0.0.2",
        ip_version=4,
        protocol="ICMP",
        packet_length=96 + index,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the rootless LIVE_OPERATIONAL_V1 lifecycle")
    parser.add_argument("command", nargs="?", choices=("preflight", "start", "replay", "health", "events", "actions", "lifecycle", "adaptation-status", "logs", "shutdown"), default="replay")
    parser.add_argument("--db", type=Path, default=Path("runtime_data/operational_events.sqlite3"))
    parser.add_argument("--runtime-dir", type=Path, default=Path("runtime_data"))
    args = parser.parse_args(argv)
    store = OperationalEventStore(args.db)
    if args.command == "preflight":
        print(json.dumps({"mode": "LIVE_OPERATIONAL_V1", "db": str(args.db), "action_mode": "SIMULATED_OFFLINE", "enforcement_status": "NOT_AUTHORIZED"}, sort_keys=True))
        return 0
    if args.command == "health":
        print(json.dumps(store.health(), sort_keys=True))
        return 0
    if args.command == "events":
        items, total = store.list()
        print(json.dumps({"items": items, "total_count": total}, sort_keys=True))
        return 0
    if args.command == "actions":
        items, total = store.list_action_events()
        print(json.dumps({"items": items, "total_count": total,
                          "execution_mode": "SIMULATED_OFFLINE",
                          "enforcement_status": "NOT_AUTHORIZED"}, sort_keys=True))
        return 0
    if args.command == "lifecycle":
        ledger = LifecycleLedger(args.runtime_dir / "closed-loop" / "events.jsonl")
        print(json.dumps({"items": ledger.list(), "execution_mode": "SIMULATED_OFFLINE",
                          "enforcement_status": "NOT_AUTHORIZED"}, sort_keys=True))
        return 0
    if args.command == "adaptation-status":
        print(json.dumps(AdaptationPipeline(args.runtime_dir / "adaptation").status(), sort_keys=True))
        return 0
    if args.command == "logs":
        print(json.dumps({"db": str(args.db), "log_source": "SQLite operational event store", "evidence": "NO_RAW_CAPTURE"}, sort_keys=True))
        return 0
    if args.command == "shutdown":
        print("LIVE_OPERATIONAL_V1 shutdown is idempotent; no background process is owned by this command")
        return 0
    if args.command == "start":
        print("LIVE_OPERATIONAL_V1 start requires a fitted operator artifact; use replay for the rootless fixture")
        return 0

    train = [[float(i + j) for j in range(len(FEATURE_NAMES))] for i in range(4)]
    validation = [[float(i + j) for j in range(len(FEATURE_NAMES))] for i in range(4, 8)]
    detector = OperationalDetector()
    detector.fit(train, validation, dataset_id="CLI_FIXTURE_ONLY")
    pipeline = OperationalPipeline(
        detector=detector,
        store=OperationalEventStore(args.db),
        extractor=OperationalWindowExtractor(source_label=OPERATIONAL_REPLAY_SOURCE_LABEL),
    )
    for index in range(3):
        pipeline.ingest(_fixture_packet(index))
    records = pipeline.flush()
    print(f"LIVE_OPERATIONAL_V1 fixture records={len(records)} db={args.db}")
    print("action_mode=SIMULATED_OFFLINE enforcement_status=NOT_AUTHORIZED")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
