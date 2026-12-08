"""Typed, fail-closed detector-to-action boundary for LIVE_OPERATIONAL_V1.

The operational detector is allowed to produce a policy proposal, but it is
never allowed to mutate a network by default.  This module makes each
lifecycle transition explicit and gives rootless tests a deterministic fake
executor.  A real executor must be supplied by a separately approved Stage-B
operator process; no shell command or privileged operation is performed here.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from enum import Enum
import hashlib
import json
from typing import Any, Protocol


ACTION_SCHEMA = "LIVE_OPERATIONAL_V1_ACTIONS_2026-12-04"
MAX_TTL_SECONDS = 300


class ActionState(str, Enum):
    DETECTION_OBSERVED = "DETECTION_OBSERVED"
    DECISION_SELECTED = "DECISION_SELECTED"
    ACTION_AUTHORIZED = "ACTION_AUTHORIZED"
    ACTION_SUBMITTED = "ACTION_SUBMITTED"
    ACTION_APPLIED = "ACTION_APPLIED"
    ACTION_VERIFIED = "ACTION_VERIFIED"
    ACTION_EXPIRED = "ACTION_EXPIRED"
    ACTION_ROLLED_BACK = "ACTION_ROLLED_BACK"
    ACTION_AUTHORIZATION_REJECTED = "ACTION_AUTHORIZATION_REJECTED"
    ACTION_FAILED = "ACTION_FAILED"


class ActionBoundaryError(RuntimeError):
    """A fail-closed action boundary or executor error."""


@dataclass(frozen=True)
class ActionRequest:
    action_id: str
    event_id: str
    device_identity: str
    source_identity: str
    feature_window_id: str
    action: str
    namespace: str = "hn-aiss-receiver"
    interface: str = "ha-r0"
    source: str = "10.250.42.10"
    destination: str = "10.250.42.20"
    protocol: str = "icmp-echo-request"
    ttl_seconds: int = 30
    authorization_reference: str | None = None
    execution_mode: str = "SIMULATED_OFFLINE"
    model_version: str | None = None
    model_provenance_sha256: str | None = None

    def validate(self) -> None:
        if not self.action_id or len(self.action_id) > 128:
            raise ActionBoundaryError("action_id is required and bounded")
        if not self.event_id or not self.feature_window_id or not self.device_identity:
            raise ActionBoundaryError("event, feature-window and device identities are required")
        if self.action not in {"MONITOR", "BLOCK_CONTAIN", "RATE_LIMIT", "REDIRECT"}:
            raise ActionBoundaryError("unsupported action")
        if self.namespace != "hn-aiss-receiver" or self.interface != "ha-r0":
            raise ActionBoundaryError("namespace or interface is not allowlisted")
        if self.source != "10.250.42.10" or self.destination != "10.250.42.20":
            raise ActionBoundaryError("source or destination is not allowlisted")
        if self.protocol != "icmp-echo-request":
            raise ActionBoundaryError("protocol is not allowlisted")
        if type(self.ttl_seconds) is not int or not 1 <= self.ttl_seconds <= MAX_TTL_SECONDS:
            raise ActionBoundaryError("TTL is outside the approved bound")
        if self.execution_mode not in {"SIMULATED_OFFLINE", "LAB_EXECUTE"}:
            raise ActionBoundaryError("unknown execution mode")
        if self.execution_mode == "LAB_EXECUTE" and not self.authorization_reference:
            raise ActionBoundaryError("LAB_EXECUTE requires an authorization reference")
        if self.model_version is not None and (not isinstance(self.model_version, str) or not self.model_version.strip() or len(self.model_version) > 256):
            raise ActionBoundaryError("model version is invalid")
        if self.model_provenance_sha256 is not None and (
                not isinstance(self.model_provenance_sha256, str)
                or len(self.model_provenance_sha256) != 64
                or any(char not in "0123456789abcdef" for char in self.model_provenance_sha256)):
            raise ActionBoundaryError("model provenance digest is invalid")

    def digest(self) -> str:
        self.validate()
        return hashlib.sha256(json.dumps(asdict(self), sort_keys=True, separators=(",", ":")).encode()).hexdigest()


@dataclass(frozen=True)
class ActionReceipt:
    action_id: str
    status: str
    effect: str
    execution_mode: str
    final_state: str
    expires_at_utc: str | None
    history: tuple[str, ...]
    owner: str | None = None
    error: str | None = None

    def as_dict(self) -> dict[str, Any]:
        return asdict(self) | {"history": list(self.history)}


class ActionExecutor(Protocol):
    def execute(self, request: ActionRequest) -> ActionReceipt: ...

    def rollback(self, request: ActionRequest) -> ActionReceipt: ...


class SimulatedActionExecutor:
    """Deterministic executor used by default; it has no network side effect."""

    def __init__(self) -> None:
        self._receipts: dict[str, ActionReceipt] = {}

    def execute(self, request: ActionRequest) -> ActionReceipt:
        request.validate()
        prior = self._receipts.get(request.action_id)
        if prior is not None:
            if prior.effect != "NO_NETWORK_EFFECT":
                raise ActionBoundaryError("action ID is already owned by another effect")
            return prior
        expires = datetime.now(timezone.utc).timestamp() + request.ttl_seconds
        expires_at = datetime.fromtimestamp(expires, timezone.utc).isoformat()
        if request.action == "MONITOR":
            history = (ActionState.ACTION_AUTHORIZED.value, ActionState.ACTION_VERIFIED.value)
            status, final = "SIMULATED", ActionState.ACTION_VERIFIED.value
        else:
            # A proposed enforcement action cannot be presented as applied when
            # the production worker is inactive and no Stage-B approval exists.
            history = (ActionState.ACTION_AUTHORIZATION_REJECTED.value,)
            status, final = "REJECTED", ActionState.ACTION_AUTHORIZATION_REJECTED.value
        receipt = ActionReceipt(
            action_id=request.action_id,
            status=status,
            effect="NO_NETWORK_EFFECT",
            execution_mode="SIMULATED_OFFLINE",
            final_state=final,
            expires_at_utc=expires_at,
            history=history,
            owner="simulated-offline",
            error=None if request.action == "MONITOR" else "LAB_ACTION_AUTHORIZATION_REQUIRED",
        )
        self._receipts[request.action_id] = receipt
        return receipt

    def rollback(self, request: ActionRequest) -> ActionReceipt:
        request.validate()
        prior = self._receipts.get(request.action_id)
        if prior is None:
            return ActionReceipt(request.action_id, "NOOP", "NO_NETWORK_EFFECT", "SIMULATED_OFFLINE",
                                 ActionState.ACTION_ROLLED_BACK.value, None, (ActionState.ACTION_ROLLED_BACK.value,),
                                 owner="simulated-offline")
        return ActionReceipt(request.action_id, "SIMULATED", "NO_NETWORK_EFFECT", "SIMULATED_OFFLINE",
                             ActionState.ACTION_ROLLED_BACK.value, prior.expires_at_utc,
                             prior.history + (ActionState.ACTION_ROLLED_BACK.value,), owner=prior.owner)


class ActionGateway:
    """Records lifecycle events and delegates only through an injected executor."""

    def __init__(self, *, executor: ActionExecutor | None = None, store: Any | None = None) -> None:
        self.executor = executor or SimulatedActionExecutor()
        self.store = store

    def _record(self, request: ActionRequest, state: ActionState, *, detail: str | None = None) -> None:
        if self.store is not None:
            self.store.append_action_event({
                "schema": ACTION_SCHEMA,
                "action_id": request.action_id,
                "event_id": request.event_id,
                "device_identity": request.device_identity,
                "source_identity": request.source_identity,
                "feature_window_id": request.feature_window_id,
                "action": request.action,
                "authorization_reference": request.authorization_reference,
                "execution_mode": request.execution_mode,
                "request_digest_sha256": request.digest(),
                "state": state.value,
                "detail": detail,
                "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
            })

    def submit(self, request: ActionRequest) -> ActionReceipt:
        request.validate()
        seen_states: set[ActionState] = set()

        def record_once(state: ActionState, *, detail: str | None = None) -> None:
            if state in seen_states:
                return
            self._record(request, state, detail=detail)
            seen_states.add(state)

        record_once(ActionState.DETECTION_OBSERVED)
        record_once(ActionState.DECISION_SELECTED)
        if request.action != "MONITOR" and request.execution_mode != "LAB_EXECUTE":
            record_once(ActionState.ACTION_AUTHORIZATION_REJECTED, detail="Stage-B approval required")
        try:
            receipt = self.executor.execute(request)
        except Exception as exc:
            record_once(ActionState.ACTION_FAILED, detail=str(exc))
            raise
        for state in receipt.history:
            try:
                record_once(ActionState(state))
            except ValueError:
                record_once(ActionState.ACTION_FAILED, detail=f"unknown executor state: {state}")
        return receipt

    def rollback(self, request: ActionRequest, *, expired: bool = False) -> ActionReceipt:
        """Request owned-object rollback; expiry is an explicit lifecycle state."""
        request.validate()
        state = ActionState.ACTION_EXPIRED if expired else ActionState.ACTION_ROLLED_BACK
        self._record(request, state)
        try:
            receipt = self.executor.rollback(request)
        except Exception as exc:
            self._record(request, ActionState.ACTION_FAILED, detail=str(exc))
            raise
        for item in receipt.history:
            try:
                self._record(request, ActionState(item))
            except ValueError:
                self._record(request, ActionState.ACTION_FAILED, detail=f"unknown rollback state: {item}")
        return receipt

