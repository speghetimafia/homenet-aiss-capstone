"""Supervised S8-1B worker and root-only operator interface."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
from dataclasses import dataclass
import fcntl
import json
import hashlib
import math
import os
from pathlib import Path
import sqlite3
import stat
import sys
import threading
import time

from .network_actions import ActionError, ActionRequest, _validate
from .s8_kernel import COMMAND_TIMEOUT, MAX_TTL, NFT, receiver, run, sha256, table_name
from .s8_bridge import BridgeEnvelope, BridgeServer

ROOT = Path("/var/lib/homenet-s8")
APPROVAL = ROOT / "approval.json"
DB = ROOT / "journal.sqlite3"
LOCK = ROOT / "worker.lock"
LEASE = 8
UNRESOLVED = {"INSTALLING", "ACTIVE", "RECOVERY_FAILED"}


def elapsed():
    return time.clock_gettime(time.CLOCK_BOOTTIME)


@dataclass(frozen=True)
class Approval:
    action_id: str
    owner: str
    host_inode: int
    receiver_inode: int
    boot_id: str
    kernel: str
    nft_version: str
    topology_sha256: str
    timeout_evidence_sha256: str
    emergency_review_sha256: str
    reviewer: str
    valid_until: int
    ttl: int
    # These fields are optional for backwards-compatible offline approvals.
    # They become mandatory when the worker bridge is enabled.
    request_digest_sha256: str = ""
    model_provenance_sha256: str = ""
    bridge_socket: str = ""
    approval_reference: str = ""
    expires_at_utc: str = ""
    watchdog_id: str = ""
    worker_identity: str = ""

    def validate(self):
        _validate(ActionRequest(self.action_id, ttl_seconds=self.ttl))
        table_name(self.owner)
        if not 10 <= self.ttl <= MAX_TTL:
            raise ActionError("approved requested TTL must be 10–30 seconds")
        if (type(self.host_inode) is not int or type(self.receiver_inode) is not int
                or min(self.host_inode, self.receiver_inode) <= 0 or self.host_inode == self.receiver_inode):
            raise ActionError("invalid approved namespace identity")
        for digest in (self.topology_sha256, self.timeout_evidence_sha256, self.emergency_review_sha256):
            if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest) or int(digest, 16) == 0:
                raise ActionError("reviewed topology, timeout and emergency evidence required")
        if not isinstance(self.reviewer, str) or not self.reviewer.strip() or type(self.valid_until) is not int:
            raise ActionError("named R3 reviewer and expiry required")

    def validate_bridge(self, envelope: BridgeEnvelope):
        """Bind a bridge request to this exact root-owned approval."""
        envelope.validate()
        if envelope.approval != self.__dict__:
            raise ActionError("bridge approval does not match the worker approval")
        request = envelope.request
        required = {"action_id", "event_id", "device_identity", "source_identity", "feature_window_id",
                    "action", "namespace", "interface", "source", "destination", "protocol",
                    "ttl_seconds", "authorization_reference", "execution_mode",
                    "model_version", "model_provenance_sha256"}
        if set(request) != required:
            raise ActionError("bridge request fields are not exact")
        if request["action"] != "BLOCK_CONTAIN" or request["execution_mode"] != "LAB_EXECUTE":
            raise ActionError("bridge action is not an approved BLOCK_CONTAIN")
        if request["source_identity"] != "LIVE_PACKET_OBSERVATION":
            raise ActionError("bridge source is not actual live packet observation")
        if (request["action_id"] != self.action_id or not self.approval_reference
                or request["authorization_reference"] != self.approval_reference):
            raise ActionError("bridge action or authorization ID mismatch")
        low = ActionRequest(action_id=self.action_id, ttl_seconds=request["ttl_seconds"])
        _validate(low)
        if not self.request_digest_sha256 or sha256(request) != self.request_digest_sha256:
            raise ActionError("bridge request digest is not approved")
        if (envelope.model_provenance_sha256 != self.model_provenance_sha256
                or request["model_provenance_sha256"] != self.model_provenance_sha256
                or not request["model_version"] or not self.model_provenance_sha256):
            raise ActionError("bridge model provenance is not approved")
        if not self.watchdog_id or not self.worker_identity or not self.bridge_socket or not self.expires_at_utc:
            raise ActionError("bridge approval is missing watchdog, worker or socket identity")
        if envelope.model_version != request["model_version"]:
            raise ActionError("bridge model version does not match request")
        if envelope.source_provenance != "ACTUAL_LIVE":
            raise ActionError("bridge source is not actual live capture")
        if type(request["ttl_seconds"]) is not int or request["ttl_seconds"] != self.ttl:
            raise ActionError("bridge TTL does not match approval")
        if not envelope.event_id == request["event_id"] or not envelope.feature_window_id == request["feature_window_id"]:
            raise ActionError("bridge correlation does not match request")
        # Keep this explicit so a future refactor cannot silently broaden the
        # fixed receiver scope accepted by the worker.
        if (request["namespace"], request["interface"], request["source"], request["destination"], request["protocol"]) != (
                "hn-aiss-receiver", "ha-r0", "10.250.42.10", "10.250.42.20", "icmp-echo-request"):
            raise ActionError("bridge target scope is not approved")

    @property
    def digest(self):
        return sha256(self.__dict__)


def private_file(path, flags):
    fd = os.open(path, flags | os.O_CLOEXEC | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    info = os.fstat(fd)
    if (not stat.S_ISREG(info.st_mode) or info.st_uid != 0
            or info.st_mode & 0o077 or info.st_nlink != 1):
        os.close(fd)
        raise ActionError("expected a private root-owned regular file")
    return fd


def require_root_directory():
    info = ROOT.lstat()
    if os.geteuid() != 0 or not stat.S_ISDIR(info.st_mode) or info.st_uid != 0 or info.st_mode & 0o077:
        raise ActionError("requires a private root-owned state directory")


def approval(*, verify_evidence=True):
    fd = private_file(APPROVAL, os.O_RDONLY)
    with os.fdopen(fd, "rb") as stream:
        raw = stream.read(16385)
    if len(raw) > 16384:
        raise ActionError("approval too large")
    result = Approval(**json.loads(raw))
    result.validate()
    evidence_files = (("timeout-evidence.json", result.timeout_evidence_sha256),
                      ("emergency-review.json", result.emergency_review_sha256))
    for name, expected in evidence_files if verify_evidence else ():
        with os.fdopen(private_file(ROOT / name, os.O_RDONLY), "rb") as stream:
            evidence = stream.read(1024 * 1024 + 1)
        if len(evidence) > 1024 * 1024 or hashlib.sha256(evidence).hexdigest() != expected:
            raise ActionError("R3 evidence digest mismatch")
    if result.boot_id != boot_id():
        raise ActionError("approval belongs to a different boot")
    return result


def boot_id():
    return Path("/proc/sys/kernel/random/boot_id").read_text().strip()


@contextmanager
def journal(path):
    db = sqlite3.connect(path, timeout=4)
    db.row_factory = sqlite3.Row
    try:
        db.execute("PRAGMA synchronous=FULL")
        db.executescript("""
            CREATE TABLE IF NOT EXISTS action (
                slot INTEGER PRIMARY KEY CHECK(slot=1), approval TEXT NOT NULL,
                state TEXT NOT NULL, deadline REAL NOT NULL, boot_deadline REAL NOT NULL,
                identity TEXT NOT NULL,
                handles TEXT, cancel INTEGER NOT NULL DEFAULT 0
            );
            CREATE TABLE IF NOT EXISTS lease (slot INTEGER PRIMARY KEY CHECK(slot=1),
                approval TEXT NOT NULL, pid INTEGER NOT NULL, stamp REAL NOT NULL);
            CREATE TABLE IF NOT EXISTS events (
                sequence INTEGER PRIMARY KEY, epoch REAL NOT NULL, state TEXT NOT NULL, detail TEXT);
        """)
        yield db
    finally:
        db.close()


def row(db):
    return db.execute("SELECT * FROM action WHERE slot=1").fetchone()


def record(db, state, detail=None, handles=None):
    db.execute("UPDATE action SET state=?, handles=coalesce(?, handles) WHERE slot=1",
               (state, json.dumps(handles) if handles is not None else None))
    db.execute("INSERT INTO events(epoch,state,detail) VALUES (?,?,?)", (time.time(), state, detail))


def check_identity(current, approved):
    if current is not None and (current["approval"] != approved.digest
                                or json.loads(current["identity"]) != approved.__dict__):
        raise ActionError("journal does not belong to this approval")


def submit(db, approved, *, wall=None, boot=None):
    wall = time.time() if wall is None else wall
    boot = elapsed() if boot is None else boot
    approved.validate()
    with db:
        db.execute("BEGIN IMMEDIATE")
        current = row(db)
        check_identity(current, approved)
        if current is not None or wall + approved.ttl > approved.valid_until:
            raise ActionError("action already used or approval expires before its deadline")
        lease = db.execute("SELECT * FROM lease WHERE slot=1").fetchone()
        if lease is None or lease["approval"] != approved.digest or not 0 <= boot - lease["stamp"] < LEASE:
            raise ActionError("supervised worker is not ready")
        db.execute("INSERT INTO action VALUES (1,?,'QUEUED',?,?,?,NULL,0)",
                   (approved.digest, wall + approved.ttl, boot + approved.ttl, json.dumps(approved.__dict__)))
        record(db, "QUEUED")


def recover(db, approved, kernel):
    current = row(db)
    check_identity(current, approved)
    if current is None:
        return
    if current["state"] == "QUEUED":
        with db:
            record(db, "CANCELLED")
        return
    if current["state"] in {"CANCELLED", "OBJECT_ABSENCE_VERIFIED"}:
        return
    if current["state"] not in UNRESOLVED:
        raise ActionError("unexpected journal state")
    try:
        handles = json.loads(current["handles"]) if current["handles"] else None
        kernel.remove(approved.owner, handles)
    except Exception as exc:
        with db:
            record(db, "RECOVERY_FAILED", str(exc))
        raise
    with db:
        record(db, "OBJECT_ABSENCE_VERIFIED", "traffic recovery requires independent operator evidence")


def tick(db, approved, kernel, *, wall=time.time, boot=elapsed):
    current = row(db)
    check_identity(current, approved)
    if current is None:
        return
    state = current["state"]
    if state == "QUEUED":
        if current["cancel"]:
            recover(db, approved, kernel)
            return
        if sha256(kernel.inventory()) != approved.topology_sha256:
            raise ActionError("receiver topology differs from approved inventory")
        if (not math.isfinite(current["deadline"]) or not math.isfinite(current["boot_deadline"])
                or current["deadline"] > approved.valid_until or current["deadline"] - wall() > approved.ttl
                or current["boot_deadline"] - boot() > approved.ttl):
            raise ActionError("invalid or expired approved deadline")
        remaining = math.floor(min(current["deadline"] - wall(), current["boot_deadline"] - boot()))
        # Reserve time for the baseline read and atomic apply subprocess.
        ttl = min(approved.ttl, remaining) - 2 * COMMAND_TIMEOUT
        if ttl < 1:
            recover(db, approved, kernel)
            return
        with db:
            db.execute("BEGIN IMMEDIATE")
            if row(db)["cancel"]:
                record(db, "CANCELLED")
                return
            record(db, "INSTALLING", f"requested kernel timeout {ttl}s")
        try:
            handles = kernel.install(approved.owner, ttl)
            with db:
                record(db, "ACTIVE", handles=handles)
        except Exception as exc:
            with db:
                record(db, "RECOVERY_FAILED", f"apply or read-back failed: {exc}")
            recover(db, approved, kernel)
            raise
    elif state == "ACTIVE":
        if current["cancel"] or wall() >= current["deadline"] or boot() >= current["boot_deadline"]:
            recover(db, approved, kernel)
    elif state in UNRESOLVED:
        recover(db, approved, kernel)
    elif state not in {"CANCELLED", "OBJECT_ABSENCE_VERIFIED"}:
        raise ActionError("unexpected journal state")


def _bridge_receipt(db, approved, *, status):
    current = row(db)
    if status == "ACTIVE":
        return {"status": "APPLIED", "effect": "KERNEL_NFTABLES_BLOCK", "owner": approved.owner,
                "expires_at_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(current["deadline"])),
                "state": status}
    if status == "OBJECT_ABSENCE_VERIFIED":
        return {"status": "ROLLED_BACK", "effect": "KERNEL_NFTABLES_BLOCK_REMOVED", "owner": approved.owner,
                "expires_at_utc": None, "state": status}
    return {"status": status, "effect": "UNKNOWN", "owner": approved.owner, "expires_at_utc": None, "state": status}


def _handle_bridge(db_path, approved, kernel, envelope):
    """Handle one authenticated bridge request from a non-privileged client."""
    approved.validate_bridge(envelope)
    deadline = time.monotonic() + min(approved.ttl + LEASE, 12)
    if envelope.operation == "submit":
        with journal(db_path) as db:
            submit(db, approved)
        wanted = "ACTIVE"
    elif envelope.operation == "rollback":
        with journal(db_path) as db:
            current = row(db)
            check_identity(current, approved)
            if current is None:
                raise ActionError("no approved action in journal")
            with db:
                db.execute("UPDATE action SET cancel=1 WHERE slot=1")
        wanted = "OBJECT_ABSENCE_VERIFIED"
    elif envelope.operation == "status":
        wanted = None
    else:
        raise ActionError("unsupported bridge operation")
    while time.monotonic() < deadline:
        with journal(db_path) as db:
            current = row(db)
            check_identity(current, approved)
            state = current["state"] if current is not None else None
            if wanted is None or state in {wanted, "RECOVERY_FAILED", "CANCELLED"}:
                if state is None:
                    raise ActionError("no approved action in journal")
                if state == "RECOVERY_FAILED":
                    raise ActionError("worker recovery failed")
                if state == "CANCELLED" and wanted != "OBJECT_ABSENCE_VERIFIED":
                    raise ActionError("worker cancelled action")
                return {"receipt": _bridge_receipt(db, approved, status=state)}
        time.sleep(0.05)
    raise ActionError("worker did not reach a bounded bridge state")


def serve(db, approved, kernel, pause=time.sleep, *, bridge_socket=None, bridge_uid=None, db_path=None):
    with db:
        db.execute("DELETE FROM lease")
    # Never replay a queued or uncertain apply after a worker restart.
    recover(db, approved, kernel)
    if sha256(kernel.inventory()) != approved.topology_sha256 or kernel.objects():
        raise ActionError("receiver baseline differs from reviewed empty ruleset/topology")
    bridge = None
    bridge_thread = None
    bridge_failure = []
    if bridge_socket is not None:
        if bridge_uid is None or db_path is None:
            raise ActionError("bridge socket requires an exact client UID and journal path")
        bridge = BridgeServer(bridge_socket, lambda envelope: _handle_bridge(db_path, approved, kernel, envelope),
                              allowed_uid=bridge_uid)
        def _bridge_loop():
            while True:
                try:
                    bridge.serve_once()
                except (ActionError, OSError) as exc:
                    if bridge is None or bridge._stop.is_set():
                        return
                    bridge_failure.append(exc)
                    return
        bridge_thread = threading.Thread(target=_bridge_loop, name="homenet-s8-bridge", daemon=True)
        bridge_thread.start()
    try:
        while True:
            if bridge_failure:
                raise ActionError(f"bridge listener failed: {bridge_failure[0]}")
            if row(db) is None and time.time() >= approved.valid_until:
                raise ActionError("approval expired")
            with db:
                db.execute("INSERT OR REPLACE INTO lease VALUES (1,?,?,?)",
                           (approved.digest, os.getpid(), elapsed()))
            tick(db, approved, kernel)
            pause(0.2)
    finally:
        if bridge is not None:
            bridge.close()
            if bridge_thread is not None:
                bridge_thread.join(timeout=2)
        with db:
            db.execute("DELETE FROM lease")
        recover(db, approved, kernel)


@contextmanager
def guarded_receiver(db, approved):
    with db:
        db.execute("DELETE FROM lease")
    try:
        with receiver(approved.host_inode, approved.receiver_inode) as kernel:
            yield kernel
    except Exception as exc:
        current = row(db)
        check_identity(current, approved)
        if current is not None and current["state"] in UNRESOLVED:
            with db:
                record(db, "RECOVERY_FAILED", str(exc))
        raise


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("inventory", "worker", "submit", "status", "rollback", "emergency"))
    parser.add_argument("--wait", action="store_true", help="keep the submitter attached until action terminates")
    parser.add_argument("--host-inode", type=int)
    parser.add_argument("--receiver-inode", type=int)
    parser.add_argument("--bridge-socket", type=Path)
    parser.add_argument("--bridge-uid", type=int)
    args = parser.parse_args(argv)
    try:
        if args.command == "inventory":
            with receiver(args.host_inode, args.receiver_inode) as kernel:
                topology = kernel.inventory()
                print(json.dumps({"boot_id": boot_id(), "kernel": os.uname().release,
                                  "nft_version": run([NFT, "--version"]).strip(),
                                  "topology": topology, "topology_sha256": sha256(topology),
                                  "ruleset": kernel.objects()}, indent=2))
            return 0
        require_root_directory()
        fd = private_file(DB, os.O_RDWR | os.O_CREAT)
        os.close(fd)
        directory = os.open(ROOT, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
        approved = approval(verify_evidence=args.command == "submit")
        if args.command in {"worker", "emergency"}:
            fd = private_file(LOCK, os.O_RDWR | os.O_CREAT)
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                with journal(DB) as db, guarded_receiver(db, approved) as kernel:
                    if args.command == "emergency":
                        recover(db, approved, kernel)
                    else:
                        # Cleanup must remain possible when activation prerequisites fail.
                        if approved.kernel != os.uname().release or approved.nft_version != run([NFT, "--version"]).strip():
                            recover(db, approved, kernel)
                            raise ActionError("kernel or nft version differs from reviewed evidence")
                        recover(db, approved, kernel)
                        if approval() != approved:
                            raise ActionError("approval changed during worker startup")
                        serve(db, approved, kernel, bridge_socket=args.bridge_socket,
                              bridge_uid=args.bridge_uid, db_path=DB)
            finally:
                os.close(fd)
        else:
            with journal(DB) as db:
                if args.command == "submit":
                    lock_fd = private_file(LOCK, os.O_RDONLY)
                    try:
                        try:
                            fcntl.flock(lock_fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                        except BlockingIOError:
                            submit(db, approved)
                        else:
                            raise ActionError("worker lock is not held")
                    finally:
                        os.close(lock_fd)
                    if args.wait:
                        deadline = elapsed() + approved.ttl + LEASE
                        while elapsed() < deadline:
                            state = row(db)["state"]
                            if state not in {"QUEUED", "INSTALLING", "ACTIVE"}:
                                print(state)
                                return 0 if state == "OBJECT_ABSENCE_VERIFIED" else 1
                            time.sleep(0.2)
                        raise ActionError("worker has not reported an outcome")
                elif args.command == "rollback":
                    with db:
                        db.execute("BEGIN IMMEDIATE")
                        current = row(db)
                        check_identity(current, approved)
                        if current is None:
                            raise ActionError("no approved action in journal")
                        db.execute("UPDATE action SET cancel=1 WHERE slot=1")
                else:
                    current = row(db)
                    check_identity(current, approved)
                    print(json.dumps({"action": dict(current) if current else None,
                                      "worker": [dict(x) for x in db.execute("SELECT * FROM lease")],
                                      "events": [dict(x) for x in db.execute("SELECT * FROM events ORDER BY sequence")]},
                                     indent=2))
        return 0
    except Exception as exc:
        print(f"S8-1B: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
