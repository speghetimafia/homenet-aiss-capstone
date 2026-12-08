"""Authenticated, opt-in bridge between the operational controller and S8.

The controller never receives privileges and never invokes a shell.  It sends a
strictly scoped JSON request over a private Unix socket owned by the separately
supervised S8 worker.  The worker remains the only component that can submit an
approved journal intent or touch the kernel.  This module is usable rootlessly
with an injected transport for tests; the normal gateway still uses the
simulated executor.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import socket
import sqlite3
import stat
import struct
import threading
import time
from typing import Any, Protocol

from homenet_aiss.operational_v1.action_boundary import (
    ActionBoundaryError,
    ActionReceipt,
    ActionRequest,
    ActionState,
)


BRIDGE_SCHEMA = "HOMENET_AISS_S8_WORKER_BRIDGE_V1_2026-12-04"
MAX_FRAME = 64 * 1024
MAX_TTL_SECONDS = 30
_HEX64 = set("0123456789abcdef")


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _parse_utc(value: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError) as exc:
        raise ActionBoundaryError("approval expiry is not valid UTC") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ActionBoundaryError("approval expiry must be timezone-aware")
    return parsed.astimezone(timezone.utc)


def _hex64(value: Any, label: str) -> str:
    if not isinstance(value, str) or len(value) != 64 or set(value) - _HEX64 or int(value, 16) == 0:
        raise ActionBoundaryError(f"{label} must be a non-zero SHA-256 digest")
    return value


@dataclass(frozen=True)
class BridgeApproval:
    """Operator-supplied action binding; never inferred from a model request."""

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
    approval_reference: str
    expires_at_utc: str
    watchdog_id: str
    worker_identity: str
    model_provenance_sha256: str
    request_digest_sha256: str
    bridge_socket: str

    def validate(self, request: ActionRequest, *, now: datetime | None = None) -> None:
        request.validate()
        if request.action != "BLOCK_CONTAIN":
            raise ActionBoundaryError("S8 bridge supports only BLOCK_CONTAIN")
        if request.execution_mode != "LAB_EXECUTE":
            raise ActionBoundaryError("S8 bridge requires LAB_EXECUTE")
        if request.source_identity != "LIVE_PACKET_OBSERVATION":
            raise ActionBoundaryError("S8 bridge accepts only ACTUAL_LIVE packet provenance")
        if not request.authorization_reference or request.authorization_reference != self.approval_reference:
            raise ActionBoundaryError("request authorization does not match reviewed approval")
        if request.action_id != self.action_id:
            raise ActionBoundaryError("request action ID does not match reviewed approval")
        if type(self.host_inode) is not int or self.host_inode <= 0:
            raise ActionBoundaryError("approved namespace inode is invalid")
        if type(self.receiver_inode) is not int or self.receiver_inode <= 0 or self.receiver_inode == self.host_inode:
            raise ActionBoundaryError("approved receiver inode is invalid")
        if not self.owner or not self.watchdog_id or not self.worker_identity or not self.approval_reference:
            raise ActionBoundaryError("owner, approval, watchdog and worker identities are required")
        if not self.bridge_socket or not Path(self.bridge_socket).is_absolute():
            raise ActionBoundaryError("bridge socket must be an absolute path")
        expiry = _parse_utc(self.expires_at_utc)
        current = _utc_now() if now is None else now
        if current.tzinfo is None or current.utcoffset() is None or current >= expiry:
            raise ActionBoundaryError("approval is expired")
        if type(self.valid_until) is not int or abs(int(expiry.timestamp()) - self.valid_until) > 1:
            raise ActionBoundaryError("approval expiry is inconsistent with worker deadline")
        if request.ttl_seconds > MAX_TTL_SECONDS or current.timestamp() + request.ttl_seconds > expiry.timestamp():
            raise ActionBoundaryError("action TTL exceeds approval expiry")
        if request.digest() != self.request_digest_sha256:
            raise ActionBoundaryError("approved request digest does not match")
        if not request.model_version or request.model_provenance_sha256 != self.model_provenance_sha256:
            raise ActionBoundaryError("request model provenance is not approved")
        _hex64(self.model_provenance_sha256, "model provenance")
        _hex64(self.topology_sha256, "topology")
        _hex64(self.request_digest_sha256, "request")
        _hex64(self.timeout_evidence_sha256, "timeout evidence")
        _hex64(self.emergency_review_sha256, "emergency review")
        if request.ttl_seconds != self.ttl:
            raise ActionBoundaryError("request TTL does not match reviewed approval")


@dataclass(frozen=True)
class BridgeEnvelope:
    operation: str
    request: dict[str, Any]
    approval: dict[str, Any]
    source_provenance: str
    model_version: str
    model_provenance_sha256: str
    event_id: str
    feature_window_id: str

    def validate(self) -> None:
        if self.operation not in {"submit", "rollback", "status"}:
            raise ActionBoundaryError("unsupported bridge operation")
        if self.source_provenance != "ACTUAL_LIVE":
            raise ActionBoundaryError("bridge accepts only actual-live provenance")
        for label, value in (("model version", self.model_version), ("event ID", self.event_id),
                             ("feature window ID", self.feature_window_id)):
            if not isinstance(value, str) or not value.strip() or len(value) > 256:
                raise ActionBoundaryError(f"{label} is missing or unbounded")
        _hex64(self.model_provenance_sha256, "model provenance")
        if not isinstance(self.request, dict) or not isinstance(self.approval, dict):
            raise ActionBoundaryError("bridge request and approval must be objects")

    def wire(self) -> bytes:
        self.validate()
        payload = {"schema": BRIDGE_SCHEMA, **asdict(self)}
        encoded = (json.dumps(payload, sort_keys=True, separators=(",", ":")) + "\n").encode()
        if len(encoded) > MAX_FRAME:
            raise ActionBoundaryError("bridge request exceeds bounded frame size")
        return encoded

    @classmethod
    def from_wire(cls, raw: bytes) -> "BridgeEnvelope":
        if len(raw) > MAX_FRAME:
            raise ActionBoundaryError("bridge response exceeds bounded frame size")
        try:
            payload = json.loads(raw.decode("utf-8"))
            if payload.pop("schema") != BRIDGE_SCHEMA:
                raise ActionBoundaryError("bridge schema mismatch")
            result = cls(**payload)
            result.validate()
            return result
        except ActionBoundaryError:
            raise
        except (UnicodeError, json.JSONDecodeError, KeyError, TypeError) as exc:
            raise ActionBoundaryError("malformed bridge request") from exc


class BridgeTransport(Protocol):
    def request(self, envelope: BridgeEnvelope) -> dict[str, Any]: ...


class UnixSocketBridgeTransport:
    """Client transport with endpoint and response bounds checked before use."""

    def __init__(self, path: Path | str, *, timeout: float = 4.0, expected_uid: int = 0) -> None:
        self.path = Path(path)
        if not self.path.is_absolute():
            self.path = self.path.absolute()
        self.timeout = timeout
        self.expected_uid = expected_uid
        if not self.path.is_absolute() or timeout <= 0 or timeout > 30:
            raise ValueError("invalid bridge socket configuration")

    def _check_endpoint(self) -> None:
        try:
            info = self.path.lstat()
        except OSError as exc:
            raise ActionBoundaryError("S8 bridge socket is unavailable") from exc
        if not stat.S_ISSOCK(info.st_mode) or info.st_uid != self.expected_uid or info.st_mode & 0o002:
            raise ActionBoundaryError("S8 bridge socket ownership or permissions are unsafe")

    def request(self, envelope: BridgeEnvelope) -> dict[str, Any]:
        wire = envelope.wire()
        self._check_endpoint()
        try:
            with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as stream:
                stream.settimeout(self.timeout)
                stream.connect(str(self.path))
                stream.sendall(wire)
                chunks: list[bytes] = []
                size = 0
                while True:
                    chunk = stream.recv(4096)
                    if not chunk:
                        break
                    chunks.append(chunk)
                    size += len(chunk)
                    if size > MAX_FRAME:
                        raise ActionBoundaryError("S8 bridge response is too large")
                    if b"\n" in chunk:
                        break
            raw = b"".join(chunks).split(b"\n", 1)[0]
            payload = json.loads(raw.decode("utf-8"))
            if not isinstance(payload, dict) or payload.get("schema") != BRIDGE_SCHEMA:
                raise ActionBoundaryError("S8 bridge response schema mismatch")
            return payload
        except ActionBoundaryError:
            raise
        except (OSError, TimeoutError, UnicodeError, json.JSONDecodeError) as exc:
            raise ActionBoundaryError(f"S8 bridge transport failed: {exc}") from exc


class BridgeJournal:
    """Durable, idempotent request/receipt journal for the unprivileged client."""

    def __init__(self, path: Path | str) -> None:
        self.path = Path(path)
        if not self.path.is_absolute():
            self.path = self.path.absolute()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        with self._connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS bridge_action (
                action_id TEXT PRIMARY KEY, request_digest TEXT NOT NULL,
                approval_reference TEXT NOT NULL, state TEXT NOT NULL,
                receipt TEXT, created_at REAL NOT NULL, updated_at REAL NOT NULL
            )""")

    def _connect(self) -> sqlite3.Connection:
        db = sqlite3.connect(self.path, timeout=4)
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA synchronous=FULL")
        return db

    def reserve(self, request: ActionRequest) -> dict[str, Any] | None:
        digest = request.digest()
        now = time.time()
        with self._lock, self._connect() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT * FROM bridge_action WHERE action_id=?", (request.action_id,)).fetchone()
            if row is not None:
                if row[1] != digest:
                    raise ActionBoundaryError("action ID is already bound to a different request")
                try:
                    receipt = json.loads(row[4]) if row[4] else None
                except (TypeError, json.JSONDecodeError) as exc:
                    raise ActionBoundaryError("bridge journal receipt is corrupt") from exc
                if receipt is not None and not isinstance(receipt, dict):
                    raise ActionBoundaryError("bridge journal receipt is malformed")
                return {"action_id": row[0], "request_digest": row[1], "approval_reference": row[2],
                        "state": row[3], "receipt": receipt}
            db.execute("INSERT INTO bridge_action VALUES (?,?,?,?,?,?,?)",
                       (request.action_id, digest, request.authorization_reference or "", "PENDING", None, now, now))
        return None

    def seal(self, request: ActionRequest, receipt: ActionReceipt) -> None:
        with self._lock, self._connect() as db:
            cursor = db.execute("UPDATE bridge_action SET state=?, receipt=?, updated_at=? WHERE action_id=? AND request_digest=?",
                                (receipt.final_state, json.dumps(receipt.as_dict(), sort_keys=True), time.time(),
                                 request.action_id, request.digest()))
            if cursor.rowcount != 1:
                raise ActionBoundaryError("bridge journal reservation is missing")


def _receipt_from_payload(payload: dict[str, Any], request: ActionRequest, *, rollback: bool = False) -> ActionReceipt:
    try:
        status = str(payload["status"])
        effect = str(payload["effect"])
        owner = payload.get("owner")
        expires = payload.get("expires_at_utc")
        if rollback:
            final = ActionState.ACTION_ROLLED_BACK.value if status in {"ROLLED_BACK", "OBJECT_ABSENCE_VERIFIED"} else ActionState.ACTION_FAILED.value
            history = (ActionState.ACTION_ROLLED_BACK.value,) if final == ActionState.ACTION_ROLLED_BACK.value else (ActionState.ACTION_FAILED.value,)
        else:
            if status not in {"APPLIED", "VERIFIED", "ACTIVE"}:
                final = ActionState.ACTION_FAILED.value
                history = (ActionState.ACTION_FAILED.value,)
            else:
                final = ActionState.ACTION_VERIFIED.value
                history = (ActionState.ACTION_AUTHORIZED.value, ActionState.ACTION_SUBMITTED.value,
                           ActionState.ACTION_APPLIED.value, ActionState.ACTION_VERIFIED.value)
        return ActionReceipt(request.action_id, status, effect, "LAB_EXECUTE", final, expires, history, owner=owner,
                             error=payload.get("error"))
    except (KeyError, TypeError, ValueError) as exc:
        raise ActionBoundaryError("malformed S8 worker receipt") from exc


class S8WorkerBridgeExecutor:
    """ActionExecutor implementation backed by the supervised worker socket."""

    def __init__(self, *, transport: BridgeTransport, approval: BridgeApproval,
                 journal: BridgeJournal, clock=_utc_now) -> None:
        self.transport = transport
        self.approval = approval
        self.journal = journal
        self.clock = clock

    def _envelope(self, request: ActionRequest, operation: str) -> BridgeEnvelope:
        self.approval.validate(request, now=self.clock())
        return BridgeEnvelope(operation, asdict(request), asdict(self.approval), "ACTUAL_LIVE",
                              request.model_version or "", self.approval.model_provenance_sha256,
                              request.event_id, request.feature_window_id)

    def execute(self, request: ActionRequest) -> ActionReceipt:
        request.validate()
        if request.action != "BLOCK_CONTAIN":
            raise ActionBoundaryError("S8 bridge supports only BLOCK_CONTAIN")
        envelope = self._envelope(request, "submit")
        previous = self.journal.reserve(request)
        if previous is not None and previous.get("receipt") is not None:
            payload = previous["receipt"]
            return ActionReceipt(action_id=str(payload["action_id"]), status=str(payload["status"]), effect=str(payload["effect"]),
                                 execution_mode=str(payload["execution_mode"]), final_state=str(payload["final_state"]),
                                 expires_at_utc=payload.get("expires_at_utc"), history=tuple(payload.get("history", ())),
                                 owner=payload.get("owner"), error=payload.get("error"))
        if previous is not None:
            # A controller may have died after reserving the durable request but
            # before sealing its receipt.  Ask the worker for the existing
            # action instead of submitting a conflicting duplicate.
            status_envelope = self._envelope(request, "status")
            response = None
            for _ in range(100):
                response = self.transport.request(status_envelope)
                payload = response.get("receipt", response)
                if payload.get("state") not in {"QUEUED", "INSTALLING"}:
                    break
                time.sleep(0.05)
            if response is None or response.get("status") == "ERROR":
                raise ActionBoundaryError(str((response or {}).get("error", "S8 worker status failed")))
            receipt = _receipt_from_payload(response.get("receipt", response), request)
            if receipt.final_state == ActionState.ACTION_FAILED.value:
                raise ActionBoundaryError(receipt.error or "S8 worker failed action")
            self.journal.seal(request, receipt)
            return receipt
        response = self.transport.request(envelope)
        if response.get("status") == "ERROR":
            raise ActionBoundaryError(str(response.get("error", "S8 worker rejected request")))
        receipt = _receipt_from_payload(response.get("receipt", response), request)
        if receipt.final_state == ActionState.ACTION_FAILED.value:
            raise ActionBoundaryError(receipt.error or "S8 worker failed action",)
        self.journal.seal(request, receipt)
        return receipt

    def rollback(self, request: ActionRequest) -> ActionReceipt:
        request.validate()
        envelope = self._envelope(request, "rollback")
        response = self.transport.request(envelope)
        if response.get("status") == "ERROR":
            raise ActionBoundaryError(str(response.get("error", "S8 worker rejected rollback")))
        receipt = _receipt_from_payload(response.get("receipt", response), request, rollback=True)
        if receipt.final_state == ActionState.ACTION_FAILED.value:
            raise ActionBoundaryError(receipt.error or "S8 worker rollback failed")
        self.journal.seal(request, receipt)
        return receipt


class BridgeServer:
    """Small authenticated Unix-socket server used by the supervised worker."""

    def __init__(self, path: Path | str, handler, *, allowed_uid: int, backlog: int = 4) -> None:
        self.path = Path(path)
        if not self.path.is_absolute():
            self.path = self.path.absolute()
        self.handler = handler
        self.allowed_uid = allowed_uid
        self.backlog = backlog
        self._stop = threading.Event()
        self._socket: socket.socket | None = None
        self._socket_identity: tuple[int, int] | None = None

    def _peer_uid(self, conn: socket.socket) -> int:
        raw = conn.getsockopt(socket.SOL_SOCKET, socket.SO_PEERCRED, struct.calcsize("3i"))
        _pid, uid, _gid = struct.unpack("3i", raw)
        return uid

    def _serve_connection(self, conn: socket.socket) -> None:
        with conn:
            conn.settimeout(5.0)
            if self._peer_uid(conn) != self.allowed_uid:
                return
            chunks: list[bytes] = []
            size = 0
            while b"\n" not in b"".join(chunks):
                chunk = conn.recv(4096)
                if not chunk:
                    break
                chunks.append(chunk)
                size += len(chunk)
                if size > MAX_FRAME:
                    return
            raw = b"".join(chunks)
            try:
                envelope = BridgeEnvelope.from_wire(raw.split(b"\n", 1)[0])
                result = self.handler(envelope)
                payload = {"schema": BRIDGE_SCHEMA, "status": "OK", **result}
            except Exception as exc:
                payload = {"schema": BRIDGE_SCHEMA, "status": "ERROR", "error": str(exc)}
            conn.sendall((json.dumps(payload, sort_keys=True, separators=(",", ":")) + "\n").encode())

    def serve_once(self, *, timeout: float = 0.2) -> bool:
        if self._socket is None:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            if self.path.exists():
                raise ActionBoundaryError("refusing to replace an existing bridge socket")
            sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            sock.bind(str(self.path))
            os.chmod(self.path, 0o660)
            # The supervised worker is root while the controller is not.  A
            # root-owned 0660 socket would pass peer-credential policy but
            # deny the approved client before it can connect.  Bind the
            # socket group to the exact approved client UID (the supported
            # laptop lab uses a matching primary GID); SO_PEERCRED remains
            # the authoritative authentication check.
            if os.geteuid() == 0:
                try:
                    os.chown(self.path, 0, self.allowed_uid)
                except OSError as exc:
                    sock.close()
                    self.path.unlink(missing_ok=True)
                    raise ActionBoundaryError("cannot bind bridge socket to approved client group") from exc
            info = self.path.lstat()
            self._socket_identity = (info.st_dev, info.st_ino)
            sock.listen(self.backlog)
            sock.settimeout(timeout)
            self._socket = sock
        try:
            conn, _ = self._socket.accept()
        except socket.timeout:
            return False
        self._serve_connection(conn)
        return True

    def close(self) -> None:
        self._stop.set()
        if self._socket is not None:
            self._socket.close()
            self._socket = None
        try:
            info = self.path.lstat()
            if self._socket_identity == (info.st_dev, info.st_ino):
                self.path.unlink()
        except FileNotFoundError:
            pass
        finally:
            self._socket_identity = None
