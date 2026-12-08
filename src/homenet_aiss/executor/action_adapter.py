"""Legacy rootless adapter between operational requests and S8 test doubles.

This module deliberately remains fake-backend-only. The separately reviewed
opt-in production seam is :mod:`homenet_aiss.executor.s8_bridge`; the normal
FastAPI process still has no privileges and defaults to simulation.
"""

from __future__ import annotations

from homenet_aiss.executor.network_actions import (
    ActionError,
    ActionRequest as S8ActionRequest,
    Authorization,
    NetworkActionExecutor,
)
from homenet_aiss.executor.tc_lab import RateLimitExecutor, RateLimitRequest
from homenet_aiss.operational_v1.action_boundary import (
    ActionBoundaryError,
    ActionReceipt,
    ActionRequest,
    ActionState,
)


class S8ActionExecutorAdapter:
    """Rootless adapter for the reviewed S8 fake backend and lifecycle tests."""

    def __init__(self, executor: NetworkActionExecutor, authorization: Authorization | None = None) -> None:
        self.executor = executor
        self.authorization = authorization

    @staticmethod
    def _request(request: ActionRequest) -> S8ActionRequest:
        return S8ActionRequest(
            action_id=request.action_id,
            namespace=request.namespace,
            interface=request.interface,
            source=request.source,
            destination=request.destination,
            protocol=request.protocol,
            ttl_seconds=request.ttl_seconds,
        )

    def execute(self, request: ActionRequest) -> ActionReceipt:
        request.validate()
        if request.action != "BLOCK_CONTAIN":
            raise ActionBoundaryError("S8 adapter supports only the reviewed BLOCK_CONTAIN action")
        if self.executor.mode != "LAB_EXECUTE":
            raise ActionBoundaryError("S8 adapter requires explicit LAB_EXECUTE mode")
        if not request.authorization_reference or self.authorization is None:
            raise ActionBoundaryError("S8 adapter requires an exact Stage-B authorization")
        try:
            low = self.executor.execute(self._request(request), self.authorization)
        except ActionError as exc:
            raise ActionBoundaryError(str(exc)) from exc
        return ActionReceipt(
            action_id=request.action_id,
            status=low.status,
            effect=low.effect,
            execution_mode=low.mode,
            final_state=ActionState.ACTION_VERIFIED.value if low.status == "VERIFIED" else ActionState.ACTION_FAILED.value,
            expires_at_utc=low.expires_at.isoformat() if low.expires_at else None,
            history=tuple(
                ActionState.ACTION_AUTHORIZED.value if item == "PROPOSED" else
                ActionState.ACTION_APPLIED.value if item == "EXECUTED" else
                ActionState.ACTION_VERIFIED.value if item == "VERIFIED" else
                ActionState.ACTION_ROLLED_BACK.value if item == "ROLLED_BACK" else item
                for item in low.history
            ),
            owner=low.owner,
            error=low.error,
        )

    def rollback(self, request: ActionRequest) -> ActionReceipt:
        try:
            low = self.executor.rollback(request.action_id)
        except ActionError as exc:
            raise ActionBoundaryError(str(exc)) from exc
        return ActionReceipt(
            action_id=request.action_id,
            status=low.status,
            effect=low.effect,
            execution_mode=low.mode,
            final_state=ActionState.ACTION_ROLLED_BACK.value if low.status == "ROLLED_BACK" else ActionState.ACTION_FAILED.value,
            expires_at_utc=low.expires_at.isoformat() if low.expires_at else None,
            history=tuple(ActionState.ACTION_ROLLED_BACK.value if item == "ROLLED_BACK" else item for item in low.history),
            owner=low.owner,
            error=low.error,
        )


class S8RateLimitActionExecutorAdapter:
    """Rootless adapter for the reviewed tc fake/transport boundary."""

    def __init__(self, executor: RateLimitExecutor, *, owner: str) -> None:
        self.executor = executor
        self.owner = owner

    def _request(self, request: ActionRequest) -> RateLimitRequest:
        if not request.authorization_reference:
            raise ActionBoundaryError("RATE_LIMIT requires an exact Stage-B authorization")
        return RateLimitRequest(
            action_id=request.action_id,
            owner=self.owner,
            rate_kbit=256,
            ttl_seconds=request.ttl_seconds,
            namespace=request.namespace,
            interface=request.interface,
            source=request.source,
            destination=request.destination,
        )

    def execute(self, request: ActionRequest) -> ActionReceipt:
        request.validate()
        if request.action != "RATE_LIMIT":
            raise ActionBoundaryError("tc adapter supports only RATE_LIMIT")
        low = self.executor.execute(self._request(request))
        return ActionReceipt(request.action_id, low["status"], low["effect"], "LAB_EXECUTE",
                             ActionState.ACTION_VERIFIED.value if low["status"] in {"VERIFIED", "IDEMPOTENT"} else ActionState.ACTION_FAILED.value,
                             None, (ActionState.ACTION_AUTHORIZED.value, ActionState.ACTION_APPLIED.value,
                                    ActionState.ACTION_VERIFIED.value), owner=request.authorization_reference)

    def rollback(self, request: ActionRequest) -> ActionReceipt:
        low = self.executor.rollback(request.action_id)
        return ActionReceipt(request.action_id, low["status"], low["effect"], "LAB_EXECUTE",
                             ActionState.ACTION_ROLLED_BACK.value, None,
                             (ActionState.ACTION_ROLLED_BACK.value,), owner=request.authorization_reference)

