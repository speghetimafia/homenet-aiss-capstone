"""S8-0 simulated namespace action boundary, with no real command driver.

S8-0 never invokes nft, iptables, ip, sudo, a shell, or a namespace syscall.
LAB_EXECUTE models the proposed protocol through an injected *test* backend;
its receipts explicitly identify fake effects. A production backend, durable
journal, namespace-fd pinning, and independently operating watchdog require
separate S8-1 design, implementation, review and authorization.

S8-1 review contract (design only; no executable procedure in S8-0):
1. Independently inventory the host network/firewall and lab topology. Pin an
   open receiver namespace descriptor; compare its inode with the approved
   current namespace and prove it differs from the host. Verify ha-r0,
   10.250.42.10 -> 10.250.42.20, ICMP echo-request, privileges and isolation.
   Abort on any mismatch or unapproved namespace recreation.
2. Persist and fsync an action-specific intent, owner token, namespace inode,
   rule identity and absolute expiry before any apply. Establish exclusive
   cross-process ownership. Pre-arm an independent privileged rollback worker
   that survives controller death; verify its identity, deadline and ability to
   operate the pinned namespace before applying. A kernel-expiring match, when
   available and independently tested, is a second fail-open layer, not a
   substitute for removal and verification of all owned objects.
3. Use a separately reviewed atomic driver. Only a receiver INPUT rule scoped
   to the exact interface, addresses and protocol is eligible. Never fall back
   to the host namespace. Verify identity and rule ownership after application.
4. On expiry or emergency stop, the independent worker and operator each verify
   the pinned namespace and exact action/owner token before removing only that
   owned object. Verify its absence, preserve the journal and compare host
   snapshots. If ownership, inode, worker health or removal is uncertain, stop
   and report failure; do not remove a foreign object or declare rollback.
5. A new, separate R3 approval must identify the exact executable commands,
   kernel/tool versions, owner, TTL, immutable snapshot, watchdog and operator
   emergency procedure before any live use. S8-0 provides none of those commands.

The fake watchdog tick and FakeLedger cannot survive a real process crash.
The in-process lock does not coordinate processes; namespace checks here do not
prevent real name-to-inode races. These are blockers to a privileged backend.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from ipaddress import IPv4Address, ip_address
import re
import threading
import uuid

NAMESPACE = "hn-aiss-receiver"
INTERFACE = "ha-r0"
SOURCE = "10.250.42.10"
DESTINATION = "10.250.42.20"
PROTOCOL = "icmp-echo-request"
MAX_TTL_SECONDS = 300
_ACTION_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}\Z")


@dataclass(frozen=True)
class ActionRequest:
    action_id: str
    namespace: str = NAMESPACE
    interface: str = INTERFACE
    source: str = SOURCE
    destination: str = DESTINATION
    protocol: str = PROTOCOL
    ttl_seconds: int = 30


@dataclass(frozen=True)
class Authorization:
    """Exact per-action S8-0 test authorization, not an R3 approval."""
    action: ActionRequest
    namespace_inode: int
    expires_at: datetime
    approved: bool = False


@dataclass(frozen=True)
class Environment:
    namespace: str
    namespace_inode: int
    host_namespace_inode: int
    interfaces: frozenset[str]


@dataclass(frozen=True)
class Receipt:
    action_id: str
    mode: str
    status: str
    effect: str
    owner: str | None = None
    expires_at: datetime | None = None
    history: tuple[str, ...] = ()
    error: str | None = None


class ActionError(RuntimeError):
    def __init__(self, message: str, receipt: Receipt | None = None):
        super().__init__(message)
        self.receipt = receipt


class FakeCommandBackend:
    """In-memory test backend; it cannot invoke a system command or watchdog."""
    def __init__(self, environment: Environment):
        self.env = environment
        self.objects: dict[str, str] = {}
        self.watchdogs: dict[str, tuple[str, datetime]] = {}
        self.calls: list[tuple] = []
        self.fail: str | None = None
        self.armed = True

    def environment(self, namespace: str) -> Environment:
        self.calls.append(("environment", namespace))
        return self.env

    def arm_watchdog(self, request: ActionRequest, owner: str, expires_at: datetime) -> None:
        self.calls.append(("arm", request.action_id, owner, expires_at))
        if self.fail == "arm":
            raise OSError("arm failure")
        self.watchdogs[request.action_id] = (owner, expires_at)

    def watchdog_armed(self, request: ActionRequest, owner: str, expires_at: datetime) -> bool:
        self.calls.append(("watchdog_armed", request.action_id, owner, expires_at))
        return self.armed and self.watchdogs.get(request.action_id) == (owner, expires_at)

    def apply(self, request: ActionRequest, owner: str) -> None:
        self.calls.append(("apply", request.action_id, owner, request.namespace, request.interface,
                           request.source, request.destination, request.protocol))
        if self.fail == "apply":
            raise OSError("apply failure")
        self.objects[request.action_id] = owner
        if self.fail == "partial":
            raise OSError("partial apply failure")

    def owner(self, request: ActionRequest) -> str | None:
        self.calls.append(("owner", request.action_id))
        return self.objects.get(request.action_id)

    def remove(self, request: ActionRequest, owner: str) -> None:
        self.calls.append(("remove", request.action_id, owner))
        if self.fail == "remove":
            raise OSError("remove failure")
        if self.objects.get(request.action_id) != owner:
            raise OSError("atomic owner mismatch")
        del self.objects[request.action_id]

    def disarm_watchdog(self, request: ActionRequest, owner: str) -> None:
        self.calls.append(("disarm", request.action_id, owner))
        item = self.watchdogs.get(request.action_id)
        if item and item[0] == owner:
            del self.watchdogs[request.action_id]

    def simulate_watchdog_tick(self, now: datetime) -> None:
        """Model an external expiry service in tests; no independent process exists."""
        for action_id, (owner, expires) in list(self.watchdogs.items()):
            if expires <= now:
                if self.objects.get(action_id) == owner:
                    del self.objects[action_id]
                del self.watchdogs[action_id]


@dataclass
class _Entry:
    request: ActionRequest
    inode: int
    receipt: Receipt


@dataclass
class FakeLedger:
    """Shared in-memory test ledger, not a durable or interprocess lock."""
    entries: dict[str, _Entry] = field(default_factory=dict)
    lock: threading.RLock = field(default_factory=threading.RLock)


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _aware(value: datetime) -> bool:
    return isinstance(value, datetime) and value.tzinfo is not None and value.utcoffset() is not None


def _validate(request: ActionRequest) -> None:
    if not isinstance(request.action_id, str) or not _ACTION_ID.fullmatch(request.action_id):
        raise ActionError("invalid action ID")
    if request.namespace != NAMESPACE or request.interface != INTERFACE:
        raise ActionError("namespace or interface is not allowlisted")
    try:
        src, dst = ip_address(request.source), ip_address(request.destination)
    except (ValueError, TypeError) as exc:
        raise ActionError("malformed IP address") from exc
    if not isinstance(src, IPv4Address) or not isinstance(dst, IPv4Address):
        raise ActionError("IPv4 is required")
    if str(src) != SOURCE or str(dst) != DESTINATION or request.protocol != PROTOCOL:
        raise ActionError("source, destination or protocol is not allowlisted")
    if type(request.ttl_seconds) is not int or not 1 <= request.ttl_seconds <= MAX_TTL_SECONDS:
        raise ActionError("TTL must be an integer between 1 and 300 seconds")


class NetworkActionExecutor:
    """Test-only S8-0 state machine; no production command backend exists."""
    def __init__(self, *, mode: str = "DRY_RUN", backend: FakeCommandBackend | None = None,
                 ledger: FakeLedger | None = None, clock=_now):
        if mode not in {"DRY_RUN", "LAB_EXECUTE"}:
            raise ValueError("unknown mode")
        self.mode = mode
        self.backend = backend
        self.ledger = ledger if ledger is not None else FakeLedger()
        self.clock = clock

    def _environment(self, inode: int) -> None:
        if type(self.backend) is not FakeCommandBackend:
            raise ActionError("only the in-memory fake backend is supported; real execution unavailable")
        env = self.backend.environment(NAMESPACE)
        if (env.namespace != NAMESPACE or type(inode) is not int or inode <= 0
                or type(env.host_namespace_inode) is not int or env.host_namespace_inode <= 0
                or env.namespace_inode != inode or env.namespace_inode == env.host_namespace_inode
                or INTERFACE not in env.interfaces):
            raise ActionError("namespace identity or interface verification failed")

    def execute(self, request: ActionRequest, authorization: Authorization | None = None) -> Receipt:
        _validate(request)
        with self.ledger.lock:
            old = self.ledger.entries.get(request.action_id)
            if old:
                if old.request != request or old.receipt.mode != self.mode:
                    raise ActionError("action ID already belongs to a different request")
                if old.receipt.status == "FAILED":
                    raise ActionError(old.receipt.error or "previous action failed", old.receipt)
                if old.receipt.mode == "LAB_EXECUTE" and old.receipt.status != "ROLLED_BACK":
                    now = self.clock()
                    if not _aware(now) or old.receipt.expires_at is None or now >= old.receipt.expires_at:
                        raise ActionError("action expired; recovery required", old.receipt)
                return old.receipt
            if self.mode == "DRY_RUN":
                result = Receipt(request.action_id, self.mode, "PROPOSED", "NO_SIDE_EFFECT", history=("PROPOSED",))
                self.ledger.entries[request.action_id] = _Entry(request, 0, result)
                return result
            now = self.clock()
            if (not isinstance(authorization, Authorization) or authorization.approved is not True
                    or authorization.action != request or not _aware(now)
                    or not _aware(authorization.expires_at) or authorization.expires_at <= now):
                raise ActionError("explicit, unexpired, exact-scope test authorization required")
            inode = authorization.namespace_inode
            self._environment(inode)
            owner = "hn-aiss-" + uuid.uuid4().hex
            expires = now + timedelta(seconds=request.ttl_seconds)
            if expires > authorization.expires_at:
                raise ActionError("action TTL exceeds authorization expiry")
            history = ["PROPOSED"]
            entry = _Entry(request, inode, Receipt(request.action_id, self.mode, "PROPOSED", "FAKE_BACKEND_ONLY", owner, expires, tuple(history)))
            self.ledger.entries[request.action_id] = entry
            try:
                assert self.backend is not None
                if self.backend.owner(request) is not None:
                    raise ActionError("action object already exists; refusing adoption")
                self.backend.arm_watchdog(request, owner, expires)
                if not self.backend.watchdog_armed(request, owner, expires):
                    raise ActionError("independent fake watchdog not armed")
                self._environment(inode)
                apply_time = self.clock()
                if not _aware(apply_time) or apply_time >= expires:
                    raise ActionError("action expired before apply")
                self.backend.apply(request, owner)
                history.append("EXECUTED")
                self._environment(inode)
                verify_time = self.clock()
                if not _aware(verify_time) or verify_time >= expires:
                    raise ActionError("action expired before verification")
                if self.backend.owner(request) != owner:
                    raise ActionError("fake ownership verification failed")
                history.append("VERIFIED")
                entry.receipt = Receipt(request.action_id, self.mode, "VERIFIED", "FAKE_BACKEND_ONLY", owner, expires, tuple(history))
                return entry.receipt
            except Exception as exc:
                cleanup_error = None
                try:
                    self._remove_owned(entry)
                    history.append("ROLLED_BACK")
                except Exception as cleanup:
                    cleanup_error = str(cleanup)
                msg = str(exc) + (f"; cleanup failed: {cleanup_error}" if cleanup_error else "")
                history.append("FAILED")
                entry.receipt = Receipt(request.action_id, self.mode, "FAILED", "FAKE_BACKEND_ONLY", owner, expires, tuple(history), msg)
                raise ActionError(msg, entry.receipt) from exc

    def _remove_owned(self, entry: _Entry) -> None:
        self._environment(entry.inode)
        assert self.backend is not None
        owner = entry.receipt.owner
        assert owner is not None
        current = self.backend.owner(entry.request)
        if current is not None and current != owner:
            raise ActionError("foreign object: refusing removal")
        if current == owner:
            self._environment(entry.inode)
            self.backend.remove(entry.request, owner)
            if self.backend.owner(entry.request) is not None:
                raise ActionError("owned object removal not verified")
        self.backend.disarm_watchdog(entry.request, owner)

    def rollback(self, action_id: str) -> Receipt:
        with self.ledger.lock:
            entry = self.ledger.entries.get(action_id)
            if entry is None or entry.receipt.mode != "LAB_EXECUTE":
                raise ActionError("unknown lab action")
            if entry.receipt.status == "ROLLED_BACK":
                return entry.receipt
            try:
                self._remove_owned(entry)
            except Exception as exc:
                previous = entry.receipt
                entry.receipt = Receipt(action_id, previous.mode, "FAILED", previous.effect, previous.owner,
                                        previous.expires_at, previous.history + ("FAILED",), str(exc))
                raise ActionError(str(exc), entry.receipt) from exc
            previous = entry.receipt
            entry.receipt = Receipt(action_id, previous.mode, "ROLLED_BACK", previous.effect, previous.owner,
                                    previous.expires_at, previous.history + ("ROLLED_BACK",))
            return entry.receipt

    def recover_expired(self) -> list[Receipt]:
        """Exercise recovery with a shared fake ledger, not a real watchdog."""
        now = self.clock()
        if not _aware(now):
            raise ActionError("aware clock required")
        with self.ledger.lock:
            ids = [key for key, entry in self.ledger.entries.items()
                   if entry.receipt.mode == "LAB_EXECUTE" and entry.receipt.status != "ROLLED_BACK"
                   and entry.receipt.expires_at is not None and entry.receipt.expires_at <= now]
            return [self.rollback(key) for key in ids]
