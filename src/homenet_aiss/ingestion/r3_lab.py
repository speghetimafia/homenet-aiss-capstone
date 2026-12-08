"""Rootless planning and ownership checks for the disposable R3 topology.

The production boundary intentionally has no privileged command executor.  A
future operator-approved adapter may consume the exact argv plan returned here;
this module records and tests the plan without creating namespaces or changing
host networking.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from homenet_aiss.ingestion.r3_authorization import AuthorizationBundle, AuthorizationError


@dataclass(frozen=True)
class TopologyPlan:
    source_namespace: str = "hn-aiss-source"
    gateway_namespace: str = "hn-aiss-gateway"
    receiver_namespace: str = "hn-aiss-receiver"
    source_veth: str = "ha-s0"
    gateway_source_veth: str = "ha-gs"
    gateway_receiver_veth: str = "ha-gr"
    receiver_veth: str = "ha-r0"
    source_address: str = "10.250.42.10/29"
    receiver_address: str = "10.250.42.20/29"
    gateway_source_address: str = "10.250.42.9/29"
    gateway_receiver_address: str = "10.250.42.17/29"

    def commands(self) -> tuple[tuple[str, ...], ...]:
        # Every operation is an argv tuple.  No shell, interpolation, default
        # route, physical interface, firewall or DNS operation is represented.
        return (
            ("ip", "netns", "add", self.source_namespace),
            ("ip", "netns", "add", self.gateway_namespace),
            ("ip", "netns", "add", self.receiver_namespace),
            ("ip", "link", "add", self.source_veth, "type", "veth", "peer", "name", self.gateway_source_veth),
            ("ip", "link", "add", self.gateway_receiver_veth, "type", "veth", "peer", "name", self.receiver_veth),
            ("ip", "link", "set", self.source_veth, "netns", self.source_namespace),
            ("ip", "link", "set", self.gateway_source_veth, "netns", self.gateway_namespace),
            ("ip", "link", "set", self.gateway_receiver_veth, "netns", self.gateway_namespace),
            ("ip", "link", "set", self.receiver_veth, "netns", self.receiver_namespace),
            ("ip", "-n", self.source_namespace, "addr", "add", self.source_address, "dev", self.source_veth),
            ("ip", "-n", self.gateway_namespace, "addr", "add", self.gateway_source_address, "dev", self.gateway_source_veth),
            ("ip", "-n", self.gateway_namespace, "addr", "add", self.gateway_receiver_address, "dev", self.gateway_receiver_veth),
            ("ip", "-n", self.receiver_namespace, "addr", "add", self.receiver_address, "dev", self.receiver_veth),
            ("ip", "-n", self.source_namespace, "link", "set", self.source_veth, "up"),
            ("ip", "-n", self.gateway_namespace, "link", "set", self.gateway_source_veth, "up"),
            ("ip", "-n", self.gateway_namespace, "link", "set", self.gateway_receiver_veth, "up"),
            ("ip", "-n", self.receiver_namespace, "link", "set", self.receiver_veth, "up"),
            # ``ip netns add`` creates loopback with its address assigned but
            # administratively down.  The reviewed S8 receiver inventory
            # requires the complete namespace-local topology, including
            # 127.0.0.1/8, so make that state explicit and auditable.
            ("ip", "-n", self.source_namespace, "link", "set", "lo", "up"),
            ("ip", "-n", self.gateway_namespace, "link", "set", "lo", "up"),
            ("ip", "-n", self.receiver_namespace, "link", "set", "lo", "up"),
            ("ip", "netns", "exec", self.gateway_namespace, "sysctl", "-w", "net.ipv4.ip_forward=1"),
            ("ip", "-n", self.source_namespace, "route", "add", "10.250.42.16/29", "via", "10.250.42.9"),
            ("ip", "-n", self.receiver_namespace, "route", "add", "10.250.42.8/29", "via", "10.250.42.17"),
        )


class TopologyBackend(Protocol):
    def execute(self, argv: tuple[str, ...]) -> None: ...


class DisposableTopologyController:
    """Apply/rollback only through an explicitly supplied, testable backend."""

    def __init__(self, bundle: AuthorizationBundle, plan: TopologyPlan | None = None) -> None:
        self.bundle = bundle
        self.plan = plan or TopologyPlan()
        self._owned: list[tuple[str, ...]] = []

    def validate_plan(self, *, current_commit: str | None = None) -> None:
        if current_commit is None:
            raise AuthorizationError("current executable commit must be supplied")
        self.bundle.pre_creation.validate(current_commit=current_commit)
        pre = self.bundle.pre_creation
        expected_names = {self.plan.source_namespace, self.plan.gateway_namespace, self.plan.receiver_namespace}
        expected_interfaces = {self.plan.source_veth, self.plan.gateway_source_veth, self.plan.gateway_receiver_veth, self.plan.receiver_veth}
        if set(pre.namespace_names) != expected_names or set(pre.veth_interfaces) != expected_interfaces:
            raise AuthorizationError("topology plan differs from authorized resource scope")
        if tuple(self.plan.commands()) != pre.allowed_commands:
            raise AuthorizationError("topology command plan differs from authorized argv allowlist")

    def capture_ready(self, *, current_commit: str | None = None) -> None:
        """Require the post-creation seal before any capture/readiness action."""
        if not self.bundle.can_execute(current_commit=current_commit):
            raise AuthorizationError("post-creation identity seal is required before capture")

    def apply(self, backend: TopologyBackend, *, current_commit: str | None = None) -> tuple[tuple[str, ...], ...]:
        self.validate_plan(current_commit=current_commit)
        applied: list[tuple[str, ...]] = []
        try:
            for command in self.plan.commands():
                backend.execute(command)
                applied.append(command)
                self._owned.append(command)
        except BaseException:
            # A partial apply is immediately rolled back through the same
            # explicitly owned command list; no broad host cleanup is attempted.
            self.rollback(backend)
            raise
        return tuple(applied)

    def rollback(self, backend: TopologyBackend) -> tuple[tuple[str, ...], ...]:
        removed: list[tuple[str, ...]] = []
        for command in reversed(self._owned):
            inverse = self._inverse(command)
            if inverse is None:
                continue
            backend.execute(inverse)
            removed.append(inverse)
        self._owned.clear()
        return tuple(removed)

    @staticmethod
    def _inverse(command: tuple[str, ...]) -> tuple[str, ...] | None:
        if command[:3] == ("ip", "netns", "add"):
            return ("ip", "netns", "del", command[3])
        if command[:3] == ("ip", "link", "add"):
            return ("ip", "link", "delete", command[3])
        return None
