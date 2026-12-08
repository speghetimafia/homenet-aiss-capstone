"""Namespace-local, owner-scoped tc RATE_LIMIT transport.

The production transport is command-array based and operates only through a
pinned receiver namespace descriptor. It is not started by FastAPI; the
rootless fake backend is the only path used by automated tests.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import json
import re
from typing import Any, Protocol

from homenet_aiss.executor.network_actions import ActionError, DESTINATION, INTERFACE, SOURCE
from homenet_aiss.executor.s8_1 import pinned_receiver
from homenet_aiss.executor.s8_kernel import COMMAND_TIMEOUT, IP, run

TC = "/usr/bin/tc"
OWNER = re.compile(r"[0-9a-f]{32}\Z")
MAX_RATE_KBIT = 100_000
MIN_RATE_KBIT = 16


@dataclass(frozen=True)
class RateLimitRequest:
    action_id: str
    owner: str
    rate_kbit: int
    ttl_seconds: int = 30
    namespace: str = "hn-aiss-receiver"
    interface: str = INTERFACE
    source: str = SOURCE
    destination: str = DESTINATION

    def validate(self) -> None:
        if not isinstance(self.action_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}\Z", self.action_id):
            raise ActionError("invalid rate-limit action ID")
        if not isinstance(self.owner, str) or not OWNER.fullmatch(self.owner):
            raise ActionError("invalid rate-limit owner")
        if self.namespace != "hn-aiss-receiver" or self.interface != INTERFACE:
            raise ActionError("rate-limit namespace or interface is not allowlisted")
        if self.source != SOURCE or self.destination != DESTINATION:
            raise ActionError("rate-limit endpoints are not allowlisted")
        if type(self.rate_kbit) is not int or not MIN_RATE_KBIT <= self.rate_kbit <= MAX_RATE_KBIT:
            raise ActionError("rate-limit is outside the approved bound")
        if type(self.ttl_seconds) is not int or not 1 <= self.ttl_seconds <= 30:
            raise ActionError("rate-limit TTL is outside the approved bound")


@dataclass(frozen=True)
class RateLimitAuthorization:
    owner: str
    receiver_inode: int
    host_inode: int
    valid_until_epoch: float
    approved: bool = False

    def validate(self, request: RateLimitRequest, *, now_epoch: float | None = None) -> None:
        request.validate()
        if not self.approved or self.owner != request.owner:
            raise ActionError("explicit rate-limit authorization is required")
        if type(self.receiver_inode) is not int or type(self.host_inode) is not int or self.receiver_inode == self.host_inode:
            raise ActionError("rate-limit namespace identity is invalid")
        if now_epoch is None:
            now_epoch = datetime.now(timezone.utc).timestamp()
        if not isinstance(self.valid_until_epoch, (int, float)) or now_epoch + request.ttl_seconds > self.valid_until_epoch:
            raise ActionError("rate-limit authorization expires before action TTL")


def rate_limit_commands(request: RateLimitRequest) -> tuple[tuple[str, ...], ...]:
    """Return exact argv tuples for an ingress police rule.

    The owner is encoded as a deterministic flower preference. The receiver
    ingress qdisc is namespace-local and only matches the approved endpoints.
    """
    request.validate()
    pref = str(1000 + (int(request.owner[:8], 16) % 50000))
    return (
        (TC, "qdisc", "add", "dev", request.interface, "ingress"),
        (TC, "filter", "replace", "dev", request.interface, "parent", "ffff:",
         "protocol", "ip", "pref", pref, "flower", "src_ip", request.source,
         "dst_ip", request.destination, "action", "police", "rate",
         f"{request.rate_kbit}kbit", "burst", "16kb", "conform-exceed", "drop"),
    )


class TcBackend(Protocol):
    def apply(self, request: RateLimitRequest) -> None: ...
    def verify(self, request: RateLimitRequest) -> bool: ...
    def remove(self, request: RateLimitRequest) -> None: ...


class FakeTcBackend:
    """Rootless state-only backend for action-layer tests."""

    def __init__(self) -> None:
        self.objects: dict[str, RateLimitRequest] = {}
        self.calls: list[tuple[str, str]] = []
        self.fail: str | None = None

    def apply(self, request: RateLimitRequest) -> None:
        self.calls.append(("apply", request.action_id))
        if self.fail == "apply":
            raise OSError("tc apply failure")
        if request.action_id in self.objects:
            raise OSError("foreign or duplicate tc object")
        self.objects[request.action_id] = request
        if self.fail == "partial":
            raise OSError("tc partial apply failure")

    def verify(self, request: RateLimitRequest) -> bool:
        self.calls.append(("verify", request.action_id))
        return self.objects.get(request.action_id) == request

    def remove(self, request: RateLimitRequest) -> None:
        self.calls.append(("remove", request.action_id))
        if self.fail == "remove":
            raise OSError("tc removal failure")
        current = self.objects.get(request.action_id)
        if current is not None and current.owner != request.owner:
            raise OSError("foreign tc object")
        self.objects.pop(request.action_id, None)
        if request.action_id in self.objects:
            raise OSError("tc object absence not verified")


class NamespaceTcKernel:
    """Read-back transport for the approved receiver namespace only."""

    def __init__(self, host_inode: int, receiver_inode: int, runner=run) -> None:
        self.host_inode = host_inode
        self.receiver_inode = receiver_inode
        self.runner = runner

    def _invoke(self, argv: list[str], *, fd: int) -> str:
        return self.runner(
            ["/usr/bin/nsenter", f"--net=/proc/self/fd/{fd}", "--", *argv],
            fd=fd,
        )

    def inventory(self) -> dict[str, Any]:
        with pinned_receiver(self.receiver_inode) as fd:
            if self.host_inode == self.receiver_inode:
                raise ActionError("host and receiver namespace identities collide")
            payload = json.loads(self._invoke([TC, "-j", "-s", "qdisc", "show", "dev", INTERFACE], fd=fd))
            filters = json.loads(self._invoke([TC, "-j", "-s", "filter", "show", "dev", INTERFACE, "ingress"], fd=fd))
            if not isinstance(payload, list) or not isinstance(filters, list):
                raise ActionError("unexpected tc JSON inventory")
            return {"qdisc": payload, "filters": filters}

    def apply(self, request: RateLimitRequest) -> None:
        with pinned_receiver(self.receiver_inode) as fd:
            baseline = self.inventory()
            ingress = [item for item in baseline["qdisc"] if item.get("kind") == "ingress"]
            if ingress or baseline["filters"]:
                raise ActionError("receiver ingress tc state is not the approved empty baseline")
            for argv in rate_limit_commands(request):
                self._invoke(list(argv), fd=fd)

    def verify(self, request: RateLimitRequest) -> bool:
        inventory = self.inventory()
        pref = 1000 + (int(request.owner[:8], 16) % 50000)
        text = json.dumps(inventory, sort_keys=True)
        return str(pref) in text and request.source in text and request.destination in text

    def remove(self, request: RateLimitRequest) -> None:
        pref = str(1000 + (int(request.owner[:8], 16) % 50000))
        with pinned_receiver(self.receiver_inode) as fd:
            if not self.verify(request):
                raise ActionError("owned tc rule is not verified; refusing deletion")
            self._invoke([TC, "filter", "del", "dev", INTERFACE, "parent", "ffff:", "pref", pref], fd=fd)
            # Delete only the ingress qdisc after confirming the owned filter
            # was addressed by preference; never flush the interface.
            self._invoke([TC, "qdisc", "del", "dev", INTERFACE, "ingress"], fd=fd)
            final = self.inventory()
            if any(item.get("kind") == "ingress" for item in final["qdisc"]) or final["filters"]:
                raise ActionError("owned tc rule remains after removal")


class RateLimitExecutor:
    """Owner-scoped state machine with explicit apply/verify/rollback."""

    def __init__(self, backend: TcBackend, *, allow_apply: bool = False,
                 authorization: RateLimitAuthorization | None = None) -> None:
        self.backend = backend
        self.allow_apply = allow_apply
        self.authorization = authorization
        self._active: dict[str, RateLimitRequest] = {}

    def execute(self, request: RateLimitRequest) -> dict[str, Any]:
        request.validate()
        if not self.allow_apply:
            raise ActionError("RATE_LIMIT real apply is disabled until Stage-B approval")
        if self.authorization is None:
            raise ActionError("RATE_LIMIT action-specific authorization is missing")
        self.authorization.validate(request)
        if request.action_id in self._active:
            if self._active[request.action_id] != request:
                raise ActionError("rate-limit action ID conflict")
            return {"status": "IDEMPOTENT", "effect": "RATE_LIMIT", "action_id": request.action_id}
        try:
            self.backend.apply(request)
            if not self.backend.verify(request):
                raise ActionError("tc read-back verification failed")
        except Exception:
            try:
                self.backend.remove(request)
            except Exception as rollback_error:
                raise ActionError(f"tc apply failed and rollback failed: {rollback_error}")
            raise
        self._active[request.action_id] = request
        return {"status": "VERIFIED", "effect": "RATE_LIMIT", "action_id": request.action_id}

    def rollback(self, action_id: str) -> dict[str, Any]:
        request = self._active.get(action_id)
        if request is None:
            return {"status": "NOOP", "effect": "NO_NETWORK_EFFECT", "action_id": action_id}
        self.backend.remove(request)
        self._active.pop(action_id, None)
        return {"status": "ROLLED_BACK", "effect": "RATE_LIMIT", "action_id": action_id}

