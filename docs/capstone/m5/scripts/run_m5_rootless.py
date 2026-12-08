#!/usr/bin/env python3
"""Run the reproducible rootless M5 engineering measurements.

The runner intentionally does not open capture sockets, create namespaces, or
invoke an action executor.  It measures the supported operational path with
synthetic ``PacketMetadata`` and loopback-only deception interactions.  Every
sample is retained; summary values are derived from the raw JSONL.
"""

from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import resource
import socket
import statistics
import sys
import tempfile
import time
from typing import Any, Callable

from fastapi.testclient import TestClient

from homenet_aiss.deception.contracts import IsolationContract
from homenet_aiss.deception.evidence import DeceptionEvidenceStore
from homenet_aiss.deception.provider import LoopbackDeceptionProvider
from homenet_aiss.ingestion.packet_types import PacketMetadata
from homenet_aiss.ingestion.sniffer import get_git_commit_sha
from homenet_aiss.operational_v1.action_boundary import ActionGateway, ActionRequest
from homenet_aiss.operational_v1.contracts import (
    OPERATIONAL_REPLAY_SOURCE_LABEL,
    OperationalWindowExtractor,
)
from homenet_aiss.operational_v1.detector import OperationalDetector
from homenet_aiss.operational_v1.metrics import OperationalMetrics
from homenet_aiss.operational_v1.pipeline import OperationalPipeline
from homenet_aiss.operational_v1.policy import OperationalRiskPolicy
from homenet_aiss.operational_v1.store import OperationalEventStore
from homenet_aiss.service.operational_api import create_operational_app


SCHEMA = "HOMENET_AISS_M5_ROOTLESS_SAMPLES_V1"
UTC_BASE = datetime(2026, 12, 4, tzinfo=timezone.utc).timestamp()


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def packet(session: str, index: int) -> PacketMetadata:
    stamp = UTC_BASE + index * 0.001
    protocol = ("ICMP", "TCP", "UDP", "ARP")[index % 4]
    return PacketMetadata(
        capture_session_id=session,
        timestamp_utc=datetime.fromtimestamp(stamp, timezone.utc).isoformat(),
        interface="m5-benchmark0",
        src_mac="02:00:00:00:00:01",
        dst_mac="02:00:00:00:00:02",
        src_ip="10.250.42.10",
        dst_ip="10.250.42.20",
        ip_version=4,
        protocol=protocol,
        packet_length=98 + index % 32,
    )


def percentiles(values: list[float]) -> dict[str, float | int | None]:
    if not values:
        return {"n": 0, "min_ms": None, "p50_ms": None, "p95_ms": None, "p99_ms": None, "max_ms": None}
    ordered = sorted(values)
    pick = lambda q: ordered[min(len(ordered) - 1, int(round((len(ordered) - 1) * q)))]
    return {"n": len(ordered), "min_ms": pick(0), "p50_ms": pick(.50), "p95_ms": pick(.95),
            "p99_ms": pick(.99), "max_ms": pick(1)}


def usage() -> dict[str, float | int]:
    value = resource.getrusage(resource.RUSAGE_SELF)
    scale = 1024 if os.name == "posix" else 1
    return {"cpu_user_seconds": value.ru_utime, "cpu_system_seconds": value.ru_stime,
            "peak_rss_bytes": int(value.ru_maxrss * scale)}


def sample_base(group: str, config: str, level: int, repetition: int) -> dict[str, Any]:
    return {"group": group, "config": config, "level": level, "repetition": repetition}


def run_pipeline(detector: OperationalDetector, *, packets: int, repetition: int,
                 config: str, root: Path | None = None) -> dict[str, Any]:
    metrics = OperationalMetrics()
    store = OperationalEventStore(root / f"events-{config}-{packets}-{repetition}.sqlite3") if root else None
    pipeline = OperationalPipeline(
        detector=detector,
        store=store,
        metrics=metrics,
        extractor=OperationalWindowExtractor(source_label=OPERATIONAL_REPLAY_SOURCE_LABEL),
        action_gateway=ActionGateway(store=store),
    )
    started = time.monotonic()
    per_packet: list[float] = []
    for index in range(packets):
        t0 = time.monotonic()
        pipeline.ingest(packet(f"HN-AISS-M5-{config}-{packets}-{repetition:02d}", index))
        per_packet.append((time.monotonic() - t0) * 1000.0)
    flush_started = time.monotonic()
    decisions = pipeline.flush()
    flush_ms = (time.monotonic() - flush_started) * 1000.0
    elapsed_ms = (time.monotonic() - started) * 1000.0
    snap = metrics.snapshot()
    extractor = pipeline.extractor
    row = sample_base("M5-A/B/C/H", config, packets, repetition)
    row.update({
        "input_packets": packets,
        "accepted_packets": extractor.accepted_packets,
        "rejected_packets": extractor.rejected_packets,
        "overflow_packets": extractor.overflow_packets,
        "duplicate_packets": extractor.duplicate_packets,
        "feature_windows": snap["counters"]["windows_emitted"],
        "complete_windows": snap["counters"]["complete_windows"],
        "queue_drops": snap["counters"]["application_queue_drops"],
        "decisions": len(decisions),
        "elapsed_ms": elapsed_ms,
        "throughput_pps": packets / max(elapsed_ms / 1000.0, 1e-9),
        "ingest_p50_ms": percentiles(per_packet)["p50_ms"],
        "ingest_p95_ms": percentiles(per_packet)["p95_ms"],
        "flush_ms": flush_ms,
        "feature_latency": snap["latency"].get("metadata_to_window"),
        "detector_latency": snap["latency"].get("detector"),
        "policy_latency": snap["latency"].get("policy"),
        "action_latency": snap["latency"].get("action_dispatch"),
        "database_latency": snap["latency"].get("database_commit"),
        "end_to_end_latency": snap["latency"].get("event_end_to_end"),
        **usage(),
    })
    return row


def run_inference(detector_path: Path, detector: OperationalDetector, repetition: int) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    features = [packet("M5-INF", i) for i in range(64)]
    extractor = OperationalWindowExtractor(source_label=OPERATIONAL_REPLAY_SOURCE_LABEL)
    for item in features:
        extractor.ingest(item)
    vectors = extractor.flush()
    vector_features = vectors[0].features if vectors else tuple([0.0] * 18)
    cold: list[float] = []
    for _ in range(5):
        t0 = time.monotonic(); loaded = OperationalDetector.load(detector_path); cold.append((time.monotonic() - t0) * 1000.0)
        loaded.score(vector_features)
    warm: list[float] = []
    for _ in range(64):
        t0 = time.monotonic(); detector.score(vector_features); warm.append((time.monotonic() - t0) * 1000.0)
    score = detector.score(vector_features)
    rows.append({**sample_base("M5-B", "cold_model_load", 1, repetition), "model_load_latency": percentiles(cold),
                 "model_sha256": detector.artifact_sha256, "threshold": score.threshold,
                 **usage()})
    rows.append({**sample_base("M5-B", "warm_inference", len(warm), repetition), "inference_latency": percentiles(warm),
                 "throughput_pps": len(warm) / max(sum(warm) / 1000.0, 1e-9),
                 "score_min": score.score, "score_max": score.score, "threshold": score.threshold,
                 **usage()})
    return rows


def run_api(root: Path, repetition: int) -> list[dict[str, Any]]:
    client = TestClient(create_operational_app(root / f"api-{repetition}"))
    rows: list[dict[str, Any]] = []
    for route in ("/v1/operational/health", "/v1/operational/events", "/v1/operational/lifecycle", "/v1/adaptation/status"):
        timings: list[float] = []
        for _ in range(100):
            t0 = time.monotonic(); response = client.get(route); timings.append((time.monotonic() - t0) * 1000.0)
            if response.status_code != 200:
                raise RuntimeError(f"{route}: {response.status_code}")
        rows.append({**sample_base("M5-G", "testclient_" + route.rsplit("/", 1)[-1], 100, repetition),
                     "api_latency": percentiles(timings), "throughput_rps": 100 / max(sum(timings) / 1000.0, 1e-9), **usage()})
    return rows


def run_deception(root: Path, repetition: int) -> dict[str, Any]:
    evidence = DeceptionEvidenceStore(root / f"deception-{repetition}")
    isolation = IsolationContract(namespace="rootless-m5", namespace_inode=2, host_namespace_inode=1)
    provider = LoopbackDeceptionProvider(isolation=isolation, evidence=evidence)
    t0 = time.monotonic(); health = provider.start(); startup_ms = (time.monotonic() - t0) * 1000.0
    connection_ms: list[float] = []
    for protocol in ("ssh", "telnet", "http"):
        t1 = time.monotonic()
        with socket.create_connection(("127.0.0.1", health["ports"][protocol]), timeout=2.0) as client:
            if protocol == "http":
                client.sendall(b"GET / HTTP/1.0\r\nHost: localhost\r\n\r\n")
            else:
                client.sendall(b"help\n")
            client.recv(1024)
        connection_ms.append((time.monotonic() - t1) * 1000.0)
    t2 = time.monotonic(); stopped = provider.stop(); stop_ms = (time.monotonic() - t2) * 1000.0
    return {**sample_base("M5-F", "loopback_deception", 3, repetition), "startup_ms": startup_ms,
            "stop_ms": stop_ms, "connection_latency": percentiles(connection_ms),
            "event_count": evidence.health().get("event_count"), "evidence_integrity": evidence.health().get("integrity"),
            "provider_ports": health["ports"], "state_after": stopped["state"], **usage()}


def run_resilience(root: Path, repetition: int) -> list[dict[str, Any]]:
    timings: list[dict[str, Any]] = []
    ledger = root / f"resilience-{repetition}.jsonl"
    from homenet_aiss.operational_v1.closed_loop import LifecycleLedger
    started = time.monotonic(); instance = LifecycleLedger(ledger)
    instance.append({"event_id": f"m5-{repetition}-start", "correlation_id": f"m5-{repetition}", "stage": "START", "recorded_at_utc": datetime.now(timezone.utc).isoformat()})
    timings.append({**sample_base("M5-I", "ledger_append", 1, repetition), "latency_ms": (time.monotonic() - started) * 1000.0})
    t0 = time.monotonic(); reopened = LifecycleLedger(ledger); recovery_ms = (time.monotonic() - t0) * 1000.0
    timings.append({**sample_base("M5-I", "ledger_restart_recovery", 1, repetition), "latency_ms": recovery_ms, "events": len(reopened.list())})
    return timings


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repetitions", type=int, default=5)
    parser.add_argument("--levels", default="100,500,1000")
    args = parser.parse_args()
    levels = [int(item) for item in args.levels.split(",")]
    if args.repetitions < 5 or not levels or any(level < 10 for level in levels):
        raise SystemExit("M5 requires at least five repetitions and bounded levels >= 10")
    args.output.mkdir(parents=True, exist_ok=False)
    detector = OperationalDetector.load(args.model)
    commit = get_git_commit_sha()
    env = {
        "schema": SCHEMA, "experiment_id": args.output.name, "git_commit": commit,
        "started_utc": datetime.now(timezone.utc).isoformat(), "python": sys.version,
        "platform": platform.platform(), "kernel": platform.release(), "machine": platform.machine(),
        "cpu_count": os.cpu_count(), "model": str(args.model.resolve()), "model_sha256": digest(args.model),
        "model_version": detector.model_version, "threshold": detector.threshold,
        "seed": 2026, "clock": "CLOCK_MONOTONIC", "workload": "synthetic PacketMetadata; loopback deception only",
        "privileged_groups": {"M5-D": "NOT_RUN_IN_ROOTLESS_RUNNER", "M5-E": "NOT_RUN_IN_ROOTLESS_RUNNER"},
    }
    (args.output / "environment.json").write_text(json.dumps(env, indent=2, sort_keys=True) + "\n")
    rows: list[dict[str, Any]] = []
    with tempfile.TemporaryDirectory(prefix="homenet-aiss-m5-") as temp:
        root = Path(temp)
        for repetition in range(args.repetitions):
            for level in levels:
                rows.append(run_pipeline(detector, packets=level, repetition=repetition, config="complete_nonadaptive", root=root))
                rows.append(run_pipeline(detector, packets=level, repetition=repetition, config="inference_policy_simulated", root=None))
            rows.extend(run_inference(args.model, detector, repetition))
            rows.extend(run_api(root, repetition))
            rows.append(run_deception(root, repetition))
            rows.extend(run_resilience(root, repetition))
    with (args.output / "samples.jsonl").open("w", encoding="utf-8") as stream:
        for row in rows:
            stream.write(json.dumps(row, sort_keys=True) + "\n")
    fields = sorted({key for row in rows for key in row})
    with (args.output / "samples.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, extrasaction="ignore"); writer.writeheader(); writer.writerows(rows)
    summary: dict[str, Any] = {"schema": "HOMENET_AISS_M5_SUMMARY_V1", "experiment_id": args.output.name,
                               "git_commit": commit, "rows": len(rows), "groups": {}, "raw_samples": "samples.jsonl"}
    for group in sorted({str(row.get("group")) for row in rows}):
        subset = [row for row in rows if row.get("group") == group]
        elapsed = [float(row["elapsed_ms"]) for row in subset if row.get("elapsed_ms") is not None]
        throughput = [float(row["throughput_pps"]) for row in subset if row.get("throughput_pps") is not None]
        latency = [float(row["latency_ms"]) for row in subset if row.get("latency_ms") is not None]
        summary["groups"][group] = {"n": len(subset), "elapsed_ms": percentiles(elapsed), "throughput_pps": percentiles(throughput),
                                    "latency_ms": percentiles(latency), "configs": sorted({row.get("config") for row in subset})}
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"experiment_id": args.output.name, "rows": len(rows), "output": str(args.output)}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
