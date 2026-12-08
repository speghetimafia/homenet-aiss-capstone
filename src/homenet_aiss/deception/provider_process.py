"""Bounded namespace-local deception provider process for the disposable lab."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import signal
import time

from .contracts import IsolationContract
from .evidence import DeceptionEvidenceStore
from .provider import NamespaceDeceptionProvider


def _write(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    with temp.open("rb") as stream:
        os.fsync(stream.fileno())
    temp.replace(path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, required=True)
    args = parser.parse_args(argv)
    config = json.loads(args.config.read_text(encoding="utf-8"))
    isolation = IsolationContract(**config["isolation"])
    evidence = DeceptionEvidenceStore(config["evidence_directory"])
    provider = NamespaceDeceptionProvider(
        isolation=isolation, evidence=evidence, ports=config["ports"],
        max_sessions=config.get("max_sessions", 16), max_payload_bytes=config.get("max_payload_bytes", 4096),
    )
    stopped = False

    def stop(_signum, _frame):
        nonlocal stopped
        stopped = True

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    health = provider.start()
    _write(Path(config["start_receipt"]), {
        "schema": "HOMENET_AISS_M2_PROVIDER_START_V1",
        "pid": os.getpid(), "executable": os.readlink("/proc/self/exe"),
        "executable_sha256": hashlib.sha256(Path(os.readlink("/proc/self/exe")).read_bytes()).hexdigest(),
        "started_at_utc": datetime.now(timezone.utc).isoformat(), "health": health,
    })
    while not stopped:
        time.sleep(0.05)
    final_health = provider.stop(timeout=3.0)
    manifest = evidence.seal(experiment_id=config["experiment_id"], git_commit=config["git_commit"], isolation=isolation.as_dict())
    _write(Path(config["stop_receipt"]), {
        "schema": "HOMENET_AISS_M2_PROVIDER_STOP_V1",
        "stopped_at_utc": datetime.now(timezone.utc).isoformat(),
        "health": final_health, "evidence_manifest": manifest,
    })
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
