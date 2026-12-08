#!/usr/bin/env python3
"""Rootless LIVE_OPERATIONAL_V1 benchmark; writes an immutable run directory."""

from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import statistics
import sys
import time

from homenet_aiss.ingestion.packet_types import PacketMetadata
from homenet_aiss.ingestion.sniffer import get_git_commit_sha
from homenet_aiss.operational_v1.contracts import FEATURE_NAMES, OPERATIONAL_REPLAY_SOURCE_LABEL, OperationalWindowExtractor
from homenet_aiss.operational_v1.detector import OperationalDetector
from homenet_aiss.operational_v1.metrics import NullOperationalMetrics, OperationalMetrics
from homenet_aiss.operational_v1.pipeline import OperationalPipeline
from homenet_aiss.operational_v1.store import OperationalEventStore
from homenet_aiss.service.operational_api import create_operational_app
from fastapi.testclient import TestClient


def _digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def _packet(session: str, index: int) -> PacketMetadata:
    stamp = datetime(2026, 12, 4, tzinfo=timezone.utc).timestamp() + (index * 0.001)
    return PacketMetadata(
        capture_session_id=session,
        timestamp_utc=datetime.fromtimestamp(stamp, timezone.utc).isoformat(),
        interface="benchmark0", src_mac="02:00:00:00:00:01", dst_mac="02:00:00:00:00:02",
        src_ip="10.250.42.10", dst_ip="10.250.42.20", ip_version=4, protocol="ICMP",
        packet_length=98 + (index % 4),
    )


def _percentiles(values: list[float]) -> dict[str, float | int]:
    ordered = sorted(values)
    return {"count": len(ordered), "min_ms": min(ordered), "p50_ms": ordered[int(.50 * (len(ordered) - 1))],
            "p95_ms": ordered[int(.95 * (len(ordered) - 1))], "p99_ms": ordered[int(.99 * (len(ordered) - 1))],
            "max_ms": max(ordered)}


def _environment(model: Path, experiment_id: str, commit: str | None) -> dict[str, object]:
    memory = "UNKNOWN"
    try:
        for line in Path("/proc/meminfo").read_text().splitlines():
            if line.startswith("MemTotal:"):
                memory = line.split(":", 1)[1].strip()
                break
    except OSError:
        pass
    return {
        "experiment_id": experiment_id, "git_commit": commit, "utc_started": datetime.now(timezone.utc).isoformat(),
        "python": sys.version, "platform": platform.platform(), "kernel": platform.release(),
        "machine": platform.machine(), "cpu_count": os.cpu_count(), "memory_total": memory,
        "model_path": str(model), "model_sha256": _digest(model), "workload": "synthetic_bounded_icmp_metadata",
        "workload_note": "performance workload only; not detector effectiveness evidence",
        "seed": 2026, "clock": "CLOCK_MONOTONIC for durations",
    }


def run_case(detector: OperationalDetector, *, packets: int, repetitions: int, instrumented: bool) -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []
    for repetition in range(repetitions):
        metrics = OperationalMetrics() if instrumented else NullOperationalMetrics()
        pipeline = OperationalPipeline(
            detector=detector,
            metrics=metrics,
            extractor=OperationalWindowExtractor(source_label=OPERATIONAL_REPLAY_SOURCE_LABEL),
        )
        ingest_latencies: list[float] = []
        session = f"HN-AISS-BENCH-{repetition:03d}"
        started = time.monotonic()
        for index in range(packets):
            t0 = time.monotonic()
            pipeline.ingest(_packet(session, index))
            ingest_latencies.append((time.monotonic() - t0) * 1000.0)
        flush_t0 = time.monotonic()
        decisions = pipeline.flush()
        flush_ms = (time.monotonic() - flush_t0) * 1000.0
        elapsed_ms = (time.monotonic() - started) * 1000.0
        snapshot = metrics.snapshot()
        rows.append({"repetition": repetition, "instrumented": instrumented, "packets": packets,
                     "elapsed_ms": elapsed_ms, "packets_per_second": packets / max(elapsed_ms / 1000.0, 1e-9),
                     "ingest_p50_ms": statistics.median(ingest_latencies),
                     "ingest_p95_ms": sorted(ingest_latencies)[int(.95 * (len(ingest_latencies) - 1))],
                     "flush_ms": flush_ms, "decisions": len(decisions),
                     "metrics": snapshot})
    return rows


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--packets", type=int, default=1000)
    parser.add_argument("--repetitions", type=int, default=5)
    args = parser.parse_args()
    if args.packets < 2 or args.repetitions < 1:
        raise SystemExit("packets must be >=2 and repetitions >=1")
    args.output.mkdir(parents=True, exist_ok=False)
    commit = get_git_commit_sha()
    experiment_id = args.output.name
    verified = OperationalDetector.load(args.model)
    env = _environment(args.model, experiment_id, commit)
    (args.output / "environment.json").write_text(json.dumps(env, indent=2, sort_keys=True) + "\n")
    config = {"packets": args.packets, "repetitions": args.repetitions, "warmup": "none; first repetition retained",
              "instrumentation_cases": ["disabled", "enabled"], "persistence": "not in matched overhead cases",
              "isolation": "single process, rootless, no network socket"}
    (args.output / "config.json").write_text(json.dumps(config, indent=2, sort_keys=True) + "\n")
    rows = run_case(verified, packets=args.packets, repetitions=args.repetitions, instrumented=False)
    rows += run_case(verified, packets=args.packets, repetitions=args.repetitions, instrumented=True)
    with (args.output / "samples.jsonl").open("w", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, sort_keys=True) + "\n")
    with (args.output / "samples.csv").open("w", newline="", encoding="utf-8") as stream:
        fields = ["repetition", "instrumented", "packets", "elapsed_ms", "packets_per_second", "ingest_p50_ms", "ingest_p95_ms", "flush_ms", "decisions"]
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows({key: row[key] for key in fields} for row in rows)
    grouped: dict[str, dict[str, object]] = {}
    for enabled in (False, True):
        subset = [row for row in rows if row["instrumented"] is enabled]
        grouped["enabled" if enabled else "disabled"] = {
            "n": len(subset), "throughput_mean_pps": statistics.mean(float(row["packets_per_second"]) for row in subset),
            "throughput_min_pps": min(float(row["packets_per_second"]) for row in subset),
            "throughput_max_pps": max(float(row["packets_per_second"]) for row in subset),
            "ingest_p50_ms": statistics.median(float(row["ingest_p50_ms"]) for row in subset),
        }
    (args.output / "summary.json").write_text(json.dumps({"schema": "HOMENET_AISS_BENCHMARK_V1", "environment": env,
                                                           "summary": grouped}, indent=2, sort_keys=True) + "\n")
    api = TestClient(create_operational_app(args.output / "api-runtime"))
    api_samples: list[float] = []
    for _ in range(args.packets):
        t0 = time.monotonic(); response = api.get("/v1/operational/health"); api_samples.append((time.monotonic() - t0) * 1000.0)
        if response.status_code != 200:
            raise RuntimeError(response.status_code)
    (args.output / "api-latency.json").write_text(json.dumps(_percentiles(api_samples), indent=2, sort_keys=True) + "\n")
    print(json.dumps({"experiment_id": experiment_id, "output": str(args.output), "samples": len(rows),
                      "api_latency": _percentiles(api_samples)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

