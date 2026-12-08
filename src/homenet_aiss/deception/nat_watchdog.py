"""Independent, namespace-pinned DNAT expiry worker for the M2 lab."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import time

from .redirect import NAT_NAMESPACE, NFT, NSENTER, NatAuthorization, nat_table, _pinned_gateway, _run


def _write_atomic(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
    with temp.open("rb") as stream:
        os.fsync(stream.fileno())
    temp.replace(path)
    directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def cleanup(*, namespace_inode: int, host_inode: int, owner: str, receipt: Path,
            action_id: str, deadline: float, poll: float = 0.05) -> int:
    authorization = NatAuthorization(namespace_inode, host_inode, deadline, approved=True)
    started = datetime.now(timezone.utc).isoformat()
    try:
        while time.time() < deadline:
            time.sleep(min(poll, max(0.0, deadline - time.time())))
        table = nat_table(owner)
        with _pinned_gateway(authorization) as fd:
            output = _run([NSENTER, f"--net=/proc/self/fd/{fd}", "--", NFT, "-j", "-a", "-y", "list", "ruleset"], fd=fd)
            data = json.loads(output)
            objects = [item for item in data.get("nftables", []) if isinstance(item, dict) and "metainfo" not in item]
            matching = []
            for item in objects:
                body = next(iter(item.values()), {}) if isinstance(item, dict) else {}
                if isinstance(body, dict) and (body.get("name") == table or body.get("table") == table):
                    matching.append(item)
            if not matching:
                status = "OBJECT_ABSENCE_VERIFIED"
            else:
                rule = next((item.get("rule") for item in matching if "rule" in item), None)
                if not rule or rule.get("comment") != "hn-aiss-nat-" + owner:
                    raise RuntimeError("foreign or ambiguous DNAT ownership")
                _run([NSENTER, f"--net=/proc/self/fd/{fd}", "--", NFT, "delete", "table", "ip", table], fd=fd)
                after = json.loads(_run([NSENTER, f"--net=/proc/self/fd/{fd}", "--", NFT, "-j", "-a", "-y", "list", "ruleset"], fd=fd))
                remains = []
                for item in after.get("nftables", []):
                    body = next(iter(item.values()), {}) if isinstance(item, dict) else {}
                    if isinstance(body, dict) and (body.get("name") == table or body.get("table") == table):
                        remains.append(item)
                if remains:
                    raise RuntimeError("owned DNAT table remains after cleanup")
                status = "OBJECT_ABSENCE_VERIFIED"
        _write_atomic(receipt, {"schema": "HOMENET_AISS_M2_WATCHDOG_V1", "action_id": action_id, "namespace": NAT_NAMESPACE, "namespace_inode": namespace_inode, "owner": owner, "status": status, "started_at_utc": started, "finished_at_utc": datetime.now(timezone.utc).isoformat()})
        return 0
    except Exception as exc:
        _write_atomic(receipt, {"schema": "HOMENET_AISS_M2_WATCHDOG_V1", "action_id": action_id, "namespace": NAT_NAMESPACE, "namespace_inode": namespace_inode, "owner": owner, "status": "RECOVERY_FAILED", "error": repr(exc), "started_at_utc": started, "finished_at_utc": datetime.now(timezone.utc).isoformat()})
        return 2


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--namespace-inode", type=int, required=True)
    parser.add_argument("--host-inode", type=int, required=True)
    parser.add_argument("--owner", required=True)
    parser.add_argument("--action-id", required=True)
    parser.add_argument("--deadline", type=float, required=True)
    parser.add_argument("--receipt", type=Path, required=True)
    parser.add_argument("--ready", type=Path)
    args = parser.parse_args(argv)
    try:
        authorization = NatAuthorization(args.namespace_inode, args.host_inode, args.deadline, approved=True)
        with _pinned_gateway(authorization) as fd:
            _run([NSENTER, f"--net=/proc/self/fd/{fd}", "--", NFT, "-j", "-a", "-y", "list", "ruleset"], fd=fd)
        if args.ready:
            _write_atomic(args.ready, {"status": "READY", "namespace": NAT_NAMESPACE, "namespace_inode": args.namespace_inode, "owner": args.owner, "action_id": args.action_id, "deadline": args.deadline})
        return cleanup(namespace_inode=args.namespace_inode, host_inode=args.host_inode, owner=args.owner, receipt=args.receipt, action_id=args.action_id, deadline=args.deadline)
    except Exception as exc:
        _write_atomic(args.receipt, {"schema": "HOMENET_AISS_M2_WATCHDOG_V1", "action_id": args.action_id, "namespace": NAT_NAMESPACE, "namespace_inode": args.namespace_inode, "owner": args.owner, "status": "NOT_READY", "error": repr(exc), "finished_at_utc": datetime.now(timezone.utc).isoformat()})
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
