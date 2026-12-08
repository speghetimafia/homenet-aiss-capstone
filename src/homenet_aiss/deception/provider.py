"""Loopback-only deception provider with bounded, non-executing services."""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import http.server
import os
import socketserver
import threading
import uuid
from typing import Any, Protocol

from homenet_aiss.deception.contracts import (
    DeceptionGroundTruth,
    DeceptionInteraction,
    DeceptionSession,
    DeceptionSessionState,
    IsolationContract,
)
from homenet_aiss.deception.evidence import DeceptionEvidenceStore


class DeceptionProvider(Protocol):
    def start(self) -> dict[str, Any]: ...
    def stop(self, timeout: float = 5.0) -> dict[str, Any]: ...
    def health(self) -> dict[str, Any]: ...


class _ReusableTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True


class LoopbackDeceptionProvider:
    """SSH-like, Telnet-like and HTTP listeners bound only to loopback.

    The SSH/Telnet listeners emit a banner and record bytes; they never parse
    or execute commands. HTTP serves a static device-like response. This is a
    rootless rehearsal provider, not an internet-facing honeypot.
    """

    provider_name = "loopback-deception-v1"

    def __init__(self, *, isolation: IsolationContract, evidence: DeceptionEvidenceStore,
                 ports: dict[str, int] | None = None, max_sessions: int = 64,
                 max_payload_bytes: int = 4096, _allow_non_loopback: bool = False) -> None:
        isolation.validate()
        if isolation.management_bind != "127.0.0.1" and not _allow_non_loopback:
            raise ValueError("loopback provider requires management_bind=127.0.0.1")
        self.isolation = isolation
        self.evidence = evidence
        self.ports = {"ssh": 0, "telnet": 0, "http": 0} | (ports or {})
        if set(self.ports) != {"ssh", "telnet", "http"} or any(type(value) is not int or not 0 <= value <= 65535 for value in self.ports.values()):
            raise ValueError("ports must contain bounded ssh, telnet and http integers")
        self.max_sessions = max_sessions
        self.max_payload_bytes = max_payload_bytes
        if type(max_sessions) is not int or not 1 <= max_sessions <= 1024:
            raise ValueError("max_sessions must be between 1 and 1024")
        if type(max_payload_bytes) is not int or not 1 <= max_payload_bytes <= 1_048_576:
            raise ValueError("max_payload_bytes must be between 1 and 1048576")
        self._servers: dict[str, socketserver.TCPServer] = {}
        self._threads: list[threading.Thread] = []
        self._sessions: dict[str, DeceptionSession] = {}
        self._lock = threading.RLock()
        self._state = DeceptionSessionState.STOPPED

    def _record(self, *, protocol: str, client: str, event_type: str, payload: bytes, session_id: str) -> None:
        now = datetime.now(timezone.utc).isoformat()
        interaction = DeceptionInteraction(
            interaction_id="HN-AISS-DECEPTION-EVENT-" + uuid.uuid4().hex[:20],
            session_id=session_id,
            event_type=event_type,
            observed_at_utc=now,
            source_identity=client or "UNKNOWN",
            payload_sha256=hashlib.sha256(payload).hexdigest(),
            provider=self.provider_name,
            provenance="OBSERVED_INTERACTION",
            ground_truth=DeceptionGroundTruth.UNKNOWN,
        )
        self.evidence.append(interaction)

    def _handler(self, protocol: str):
        provider = self

        class Handler(socketserver.BaseRequestHandler):
            def handle(self) -> None:
                with provider._lock:
                    if len(provider._sessions) >= provider.max_sessions:
                        return
                    session_id = "HN-AISS-DECEPTION-SESSION-" + uuid.uuid4().hex[:20]
                    session = DeceptionSession(
                        session_id=session_id,
                        provider=provider.provider_name,
                        protocol=protocol,
                        started_at_utc=datetime.now(timezone.utc).isoformat(),
                        state=DeceptionSessionState.RUNNING,
                        source_identity=str(self.client_address[0]),
                        isolation_namespace=provider.isolation.namespace,
                    )
                    session.validate()
                    provider._sessions[session_id] = session
                banner = {
                    "ssh": b"SSH-2.0-HomeNet-AiSS-Deception\r\n",
                    "telnet": b"HomeNet-AiSS Telnet\r\nlogin: ",
                    "http": b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: 28\r\nConnection: close\r\n\r\nHomeNet-AiSS device emulator\n",
                }[protocol]
                try:
                    self.request.settimeout(0.75)
                    self.request.sendall(banner)
                    payload = self.request.recv(provider.max_payload_bytes)
                except OSError:
                    payload = b""
                provider._record(protocol=protocol, client=str(self.client_address[0]), event_type="REQUEST", payload=payload, session_id=session_id)
                with provider._lock:
                    provider._sessions[session_id] = DeceptionSession(
                        **{**session.__dict__, "state": DeceptionSessionState.STOPPED}
                    )

        return Handler

    def start(self) -> dict[str, Any]:
        with self._lock:
            if self._state in {DeceptionSessionState.STARTING, DeceptionSessionState.RUNNING}:
                return self.health()
            self._state = DeceptionSessionState.STARTING
            try:
                for protocol in ("ssh", "telnet", "http"):
                    server = _ReusableTCPServer((self.isolation.management_bind, self.ports[protocol]), self._handler(protocol))
                    self._servers[protocol] = server
                    self.ports[protocol] = int(server.server_address[1])
                    thread = threading.Thread(target=server.serve_forever, name=f"homenet-aiss-deception-{protocol}", daemon=True)
                    thread.start()
                    self._threads.append(thread)
                self._state = DeceptionSessionState.RUNNING
                return self.health()
            except Exception:
                servers = list(self._servers.values())
                threads = list(self._threads)
                for server in servers:
                    try:
                        server.shutdown()
                    except Exception:
                        pass
                    server.server_close()
                for thread in threads:
                    thread.join(timeout=1.0)
                self._servers.clear()
                self._threads.clear()
                self._state = DeceptionSessionState.FAILED
                raise

    def stop(self, timeout: float = 5.0) -> dict[str, Any]:
        with self._lock:
            if self._state == DeceptionSessionState.STOPPED:
                return self.health()
            self._state = DeceptionSessionState.STOPPING
            servers = list(self._servers.values())
            threads = list(self._threads)
        for server in servers:
            server.shutdown()
            server.server_close()
        for thread in threads:
            thread.join(timeout=max(0.0, timeout))
        with self._lock:
            self._servers.clear()
            self._threads.clear()
            self._state = DeceptionSessionState.STOPPED if not any(thread.is_alive() for thread in threads) else DeceptionSessionState.FAILED
            if self._state == DeceptionSessionState.FAILED:
                raise TimeoutError("deception provider did not stop before deadline")
            return self.health()

    def health(self) -> dict[str, Any]:
        with self._lock:
            return {
                "schema": "HOMENET_AISS_DECEPTION_HEALTH_V1",
                "provider": self.provider_name,
                "state": self._state.value,
                "bind": self.isolation.management_bind,
                "ports": dict(self.ports),
                "session_count": len(self._sessions),
                "max_sessions": self.max_sessions,
                "evidence": self.evidence.health(),
                "isolation_namespace": self.isolation.namespace,
                "redirect_status": "NOT_AUTHORIZED" if not self.isolation.allow_redirect else "AUTHORIZATION_REQUIRED",
            }

    def sessions(self) -> list[dict[str, Any]]:
        with self._lock:
            return [{**session.__dict__, "state": session.state.value, "ground_truth": session.ground_truth.value} for session in self._sessions.values()]


class NamespaceDeceptionProvider(LoopbackDeceptionProvider):
    """Bounded deception listeners running inside one sealed lab namespace.

    The process must itself run in the approved namespace.  Non-loopback
    binding is accepted only with an explicit private listener CIDR and port
    allowlist in ``IsolationContract``; the normal provider remains loopback
    only.
    """

    provider_name = "namespace-deception-v1"

    def __init__(self, *, isolation: IsolationContract, evidence: DeceptionEvidenceStore,
                 ports: dict[str, int], max_sessions: int = 64,
                 max_payload_bytes: int = 4096) -> None:
        if not isolation.allow_namespace_bind:
            raise ValueError("namespace listener requires explicit namespace-bind authorization")
        if isolation.management_bind == "127.0.0.1":
            raise ValueError("namespace provider requires an approved private listener address")
        if not isolation.approved_listener_ports:
            raise ValueError("namespace listener port allowlist is required")
        if set(ports) != {"ssh", "telnet", "http"} or any(
            type(value) is not int or value not in isolation.approved_listener_ports
            for value in ports.values()
        ):
            raise ValueError("namespace listener ports are not allowlisted")
        super().__init__(isolation=isolation, evidence=evidence, ports=ports,
                         max_sessions=max_sessions, max_payload_bytes=max_payload_bytes,
                         _allow_non_loopback=True)
        self._verify_namespace_identity()

    def _verify_namespace_identity(self) -> None:
        try:
            process_inode = os.stat("/proc/self/ns/net").st_ino
        except OSError as exc:
            raise ValueError("process network namespace identity is unavailable") from exc
        if process_inode != self.isolation.namespace_inode:
            raise ValueError("process is not running in the sealed deception namespace")
        if process_inode == self.isolation.host_namespace_inode:
            raise ValueError("deception provider would bind in the host namespace")

    def start(self) -> dict[str, Any]:
        self._verify_namespace_identity()
        return super().start()
