"""Safe HomeNet-AiSS operator lifecycle entrypoint.

Only the non-enforcing operational service is launched here. Lab execution
still requires a separate, exact authorization bundle and never falls back to
the host namespace or the FastAPI process.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import os
import shutil
import sys

from homenet_aiss.operator_runtime import OperatorRuntimeError, RuntimeSupervisor


def _default_runtime() -> Path:
    return Path(os.environ.get("HOMENET_AISS_RUNTIME_DIR", "runtime_data/operator"))


def _default_db() -> Path:
    value = os.environ.get("HOMENET_AISS_OPERATIONAL_DB")
    return Path(value) if value else (_default_runtime() / "operational_events.sqlite3")


def _default_model() -> Path | None:
    value = os.environ.get("HOMENET_AISS_OPERATIONAL_MODEL")
    return Path(value) if value else None


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="homenet-aiss")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("doctor", help="check local runtime prerequisites")
    model = commands.add_parser("model", help="verify an installed operational model")
    model_sub = model.add_subparsers(dest="model_command", required=True)
    verify = model_sub.add_parser("verify")
    verify.add_argument("--model", type=Path, default=_default_model())
    verify.add_argument("--manifest", type=Path)
    verify.add_argument("--sha256")
    start = commands.add_parser("start", help="start an owned, supervised service")
    start.add_argument("--mode", choices=("offline", "operational-replay", "passive-live", "authorized-lab"), required=True)
    start.add_argument("--runtime-dir", type=Path, default=_default_runtime())
    start.add_argument("--db", type=Path, default=_default_db())
    start.add_argument("--model", type=Path, default=_default_model())
    start.add_argument("--manifest", type=Path)
    start.add_argument("--interface")
    start.add_argument("--filter", dest="bpf_filter")
    start.add_argument("--authorization", type=Path)
    start.add_argument("--duration", type=float)
    start.add_argument("--replay-input", type=Path)
    start.add_argument("--replay-interval-ms", type=float, default=25.0)
    start.add_argument("--port", type=int, default=int(os.environ.get("HOMENET_AISS_SERVER_PORT", "8000")))
    for name in ("status", "health", "stop", "restart", "recovery"):
        command = commands.add_parser(name, help=f"{name} the owned service")
        command.add_argument("--runtime-dir", type=Path, default=_default_runtime())
        if name in {"health", "logs"}:
            command.add_argument("--db", type=Path, default=_default_db())
    lab = commands.add_parser("lab", help="read-only disposable-lab controls")
    lab.add_argument("lab_command", choices=("preflight", "up", "verify", "scenario", "action", "status", "down"))
    lab.add_argument("scenario_name", nargs="?")
    actions = commands.add_parser("actions", help="list persisted action lifecycle events")
    actions.add_argument("--db", type=Path, default=_default_db())
    logs = commands.add_parser("logs", help="show service log and evidence locations")
    logs.add_argument("--db", type=Path, default=_default_db())
    logs.add_argument("--runtime-dir", type=Path, default=_default_runtime())
    commands.add_parser("emergency-recover", help="show the separately authorized emergency procedure")
    return parser


def _optional_version(name: str) -> str | None:
    try:
        module = __import__(name)
        return str(getattr(module, "__version__", "available"))
    except Exception:
        return None


def _doctor() -> int:
    checks = {
        "python": sys.executable,
        "nft": shutil.which("nft"),
        "ip": shutil.which("ip"),
        "scapy": _optional_version("scapy"),
        "operational_model_env": os.environ.get("HOMENET_AISS_OPERATIONAL_MODEL"),
        "mode_default": "SIMULATED_OFFLINE",
        "production_worker": "INACTIVE_BY_DEFAULT",
        "enforcement": "NOT_AUTHORIZED",
    }
    print(json.dumps(checks, sort_keys=True))
    return 0


def _supervisor(runtime_dir: Path) -> RuntimeSupervisor:
    return RuntimeSupervisor(runtime_dir)


def _start(args: argparse.Namespace) -> int:
    try:
        owner = _supervisor(args.runtime_dir).start(
            mode=args.mode, db=args.db, model=args.model, manifest=args.manifest,
            interface=args.interface, bpf_filter=args.bpf_filter,
            authorization=args.authorization, duration=args.duration, port=args.port,
            replay_input=getattr(args, "replay_input", None),
            replay_interval_ms=getattr(args, "replay_interval_ms", None),
        )
    except (OperatorRuntimeError, OSError, ValueError) as exc:
        print(f"start failed: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({"status": "RUNNING", "pid": owner.pid, "mode": owner.mode,
                      "runtime_dir": owner.runtime_dir, "db": owner.db,
                      "enforcement": "NOT_AUTHORIZED"}, sort_keys=True))
    return 0


def _status(args: argparse.Namespace, *, health: bool = False) -> int:
    supervisor = _supervisor(args.runtime_dir)
    result = supervisor.status()
    if health:
        db = args.db.resolve()
        try:
            from homenet_aiss.operational_v1.store import OperationalEventStore
            result["sqlite"] = OperationalEventStore(db).health()
        except Exception as exc:
            result["sqlite"] = {"status": "UNHEALTHY", "error": str(exc)}
        result["enforcement"] = "NOT_AUTHORIZED"
    print(json.dumps(result, sort_keys=True))
    return 0 if result["owned"] else 1


def _stop(args: argparse.Namespace) -> int:
    supervisor = _supervisor(args.runtime_dir)
    if not supervisor.stop(timeout=8.0):
        print("stop failed: owned process did not terminate", file=sys.stderr)
        return 1
    print(json.dumps({"status": "STOPPED", "runtime_dir": str(args.runtime_dir.resolve())}, sort_keys=True))
    return 0


def _logs(args: argparse.Namespace) -> int:
    path = args.runtime_dir.resolve() / "service.log"
    payload = {"runtime_dir": str(args.runtime_dir.resolve()), "log_path": str(path),
               "db": str(args.db.resolve()), "raw_capture": "owned runtime capture directory"}
    if path.is_file():
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        payload["tail"] = lines[-40:]
    else:
        payload["tail"] = []
    print(json.dumps(payload, sort_keys=True))
    return 0


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "doctor":
        return _doctor()
    if args.command == "model":
        if args.model is None:
            print("model verify failed: --model or HOMENET_AISS_OPERATIONAL_MODEL is required", file=sys.stderr)
            return 1
        try:
            from homenet_aiss.operational_v1.provisioning import verify_and_load_model
            verified = verify_and_load_model(args.model, manifest_path=args.manifest,
                                             expected_sha256=args.sha256)
            print(json.dumps({"status": "READY", "artifact": str(verified.artifact_path),
                              "artifact_sha256": verified.artifact_sha256,
                              "manifest": verified.manifest,
                              "source_provenance": "OPERATOR_SUPPLIED_OPERATIONAL_MODEL",
                              "enforcement": "NOT_AUTHORIZED"}, sort_keys=True))
            return 0
        except Exception as exc:
            print(f"model verify failed: {exc}", file=sys.stderr)
            return 1
    if args.command == "start":
        return _start(args)
    if args.command == "status":
        return _status(args)
    if args.command == "health":
        return _status(args, health=True)
    if args.command == "stop":
        return _stop(args)
    if args.command == "restart":
        supervisor = _supervisor(args.runtime_dir)
        owner = supervisor.load_owner()
        if owner is None:
            print("restart failed: no owned service configuration exists", file=sys.stderr)
            return 1
        if not supervisor.stop(owner):
            print("restart failed: old service did not stop", file=sys.stderr)
            return 1
        args.mode, args.db = owner.mode, Path(owner.db)
        args.model = Path(owner.model) if owner.model else None
        args.manifest = Path(owner.manifest) if owner.manifest else None
        args.interface, args.bpf_filter = owner.interface, owner.bpf_filter
        args.authorization = Path(owner.authorization) if owner.authorization else None
        args.duration, args.port = owner.duration, owner.port or 8000
        args.replay_input = Path(owner.replay_input) if owner.replay_input else None
        args.replay_interval_ms = owner.replay_interval_ms
        return _start(args)
    if args.command == "recovery":
        supervisor = _supervisor(args.runtime_dir)
        supervisor.stale_recover()
        print(json.dumps(supervisor.status(), sort_keys=True))
        return 0
    if args.command == "logs":
        return _logs(args)
    if args.command == "lab":
        if args.lab_command == "status":
            print(json.dumps({"mode": "DISPOSABLE_LAB", "status": "OPERATOR_AUTHORIZATION_REQUIRED",
                              "enforcement": "NOT_AUTHORIZED"}, sort_keys=True))
            return 0
        print("lab resource mutation is unavailable from the safe entrypoint; use the separately approved R3/S8 runbook", file=sys.stderr)
        return 2
    if args.command == "actions":
        from homenet_aiss.operational_v1.store import OperationalEventStore
        items, total = OperationalEventStore(args.db).list_action_events()
        print(json.dumps({"items": items, "total_count": total,
                          "execution_mode": "SIMULATED_OFFLINE",
                          "enforcement_status": "NOT_AUTHORIZED"}, sort_keys=True))
        return 0
    if args.command == "emergency-recover":
        print("emergency recovery requires the exact approved namespace/action identity and the supervised S8 worker", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())

