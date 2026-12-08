"""Stage-A orchestration boundary for an approved disposable lab.

The runner is intentionally inert until both authorization stages are present.
It wires the reviewed B5 callbacks into qualification evidence and the existing
operational runtime, while leaving enforcement in simulated mode.  Rootless
tests inject a fake sniffer; no namespace or socket is created by this module
on import or during planning.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import time
from typing import Any, Callable

from homenet_aiss.ingestion.r3_authorization import AuthorizationBundle, AuthorizationError
from homenet_aiss.ingestion.capture_backend import InstrumentedSocketFactory
from homenet_aiss.ingestion.r3_qualification import QualificationBridge, QualificationSession, QualificationSourceConfig
from homenet_aiss.ingestion.sniffer import LiveSniffer, get_git_commit_sha
from homenet_aiss.operational_v1.runtime import OperationalRuntime


@dataclass(frozen=True)
class StageAConfig:
    interface: str = "ha-r0"
    bpf_filter: str = "ip and icmp and src host 10.250.42.10 and dst host 10.250.42.20"
    max_duration_seconds: float = 30.0
    evidence_dir: Path = Path("evidence/r3-stage-a")
    session_id: str = "R3-STAGE-A-PENDING"
    readiness_timeout_seconds: float = 5.0
    readiness_path: Path | None = None

    def source(self) -> QualificationSourceConfig:
        return QualificationSourceConfig(
            interface=self.interface,
            bpf_filter=self.bpf_filter,
            max_duration_seconds=self.max_duration_seconds,
            expected_namespace="hn-aiss-receiver",
        )


class StageARunner:
    """Prepare and execute Stage A only after a complete identity seal."""

    def __init__(
        self,
        bundle: AuthorizationBundle,
        config: StageAConfig | None = None,
        *,
        runtime: OperationalRuntime | None = None,
        current_commit: str | None = None,
        sniffer_factory: Callable[..., Any] | None = None,
    ) -> None:
        self.bundle = bundle
        self.config = config or StageAConfig()
        self.runtime = runtime
        self.current_commit = current_commit or get_git_commit_sha()
        self.sniffer_factory = sniffer_factory

    def prepare(self) -> None:
        source = self.config.source()
        # The seal's key is the authoritative interface identity.  A missing
        # or differently named interface must never be guessed.
        if self.bundle.post_creation is None or source.interface not in self.bundle.post_creation.interfaces:
            raise AuthorizationError("capture interface is not present in the identity seal")
        if self.bundle.post_creation.interfaces[source.interface].get("namespace") != source.expected_namespace:
            raise AuthorizationError("capture interface is not in the approved receiver namespace")
        if self.config.bpf_filter != "ip and icmp and src host 10.250.42.10 and dst host 10.250.42.20":
            raise AuthorizationError("Stage A permits only the reviewed ICMP filter")
        if not self.bundle.can_execute(current_commit=self.current_commit):
            raise AuthorizationError("Stage A is blocked until approval and identity seal validate")

    def run(self) -> Path:
        self.prepare()
        source = self.config.source()
        session = QualificationSession(
            session_id=self.config.session_id,
            source=source,
            evidence_dir=self.config.evidence_dir,
        )
        bridge = QualificationBridge(session)
        runtime_started = False
        capture_backend = InstrumentedSocketFactory() if self.sniffer_factory is None else None
        capture_started = False
        evidence: Path
        try:
            if self.runtime is not None:
                self.runtime.start()
                runtime_started = True
            sniffer = LiveSniffer(
                interface=source.interface,
                bpf_filter=source.bpf_filter,
                capture_session_id=session.session_id,
                duration_seconds=source.max_duration_seconds,
                sniffer_factory=self.sniffer_factory,
                capture_socket_factory=capture_backend,
                enqueue_observer=bridge.on_enqueue,
                metadata_callback=self._runtime_callback(bridge),
                queue_drop_observer=bridge.on_queue_drop,
            )
            session.start()
            try:
                sniffer.start()
                capture_started = True
                if capture_backend is not None:
                    if not capture_backend.ready_event.wait(timeout=self.config.readiness_timeout_seconds):
                        raise TimeoutError("capture socket did not become ready before workload release")
                session.record_capture_ready()
                if self.config.readiness_path is not None:
                    self.config.readiness_path.parent.mkdir(parents=True, exist_ok=True)
                    self.config.readiness_path.write_text(
                        json.dumps({"session_id": session.session_id, "ready_utc": session.process["capture_ready_utc"]}, sort_keys=True) + "\n",
                        encoding="utf-8",
                    )
                deadline = time.monotonic() + source.max_duration_seconds + 1.0
                while sniffer.is_running and time.monotonic() < deadline:
                    time.sleep(0.05)
                if sniffer.is_running:
                    sniffer.stop()
            except BaseException:
                if capture_started and sniffer.is_running:
                    try:
                        sniffer.stop()
                    except BaseException:
                        pass
                if session.state.value == "RUNNING":
                    session.request_stop("CAPTURE_ERROR")
                evidence = session.finalize(buffered_or_unaccounted="UNKNOWN")
            else:
                if session.state.value == "RUNNING":
                    session.request_stop("BOUNDED_DURATION")
                if sniffer.capture_backend_snapshot is not None:
                    session.record_backend_snapshot(sniffer.capture_backend_snapshot)
                elif capture_backend is not None:
                    session.record_backend_snapshot(capture_backend.snapshot().as_dict())
                evidence = session.finalize()
        finally:
            if runtime_started and self.runtime is not None and self.runtime.state.value == "RUNNING":
                self.runtime.stop()
        return evidence

    def _runtime_callback(self, bridge: QualificationBridge) -> Callable[[Any], None]:
        def callback(metadata: Any) -> None:
            bridge.on_metadata(metadata)
            if self.runtime is not None:
                self.runtime.submit(metadata)

        return callback
