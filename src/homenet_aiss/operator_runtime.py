"""Process ownership and lifecycle helpers for the safe operator CLI."""

from __future__ import annotations

from dataclasses import dataclass, asdict
import json
import os
from pathlib import Path
import secrets
import signal
import subprocess
import sys
import time
from urllib.request import urlopen


class OperatorRuntimeError(RuntimeError):
    pass


@dataclass
class OwnerRecord:
    pid: int
    starttime: str
    token: str
    mode: str
    runtime_dir: str
    db: str
    model: str | None
    manifest: str | None
    interface: str | None
    bpf_filter: str | None
    authorization: str | None
    duration: float | None
    port: int | None
    command: list[str]
    replay_input: str | None = None
    replay_interval_ms: float | None = None


class RuntimeSupervisor:
    def __init__(self, runtime_dir: Path) -> None:
        self.runtime_dir = runtime_dir.expanduser().resolve()
        self.runtime_dir.mkdir(parents=True, exist_ok=True)
        self.owner_path = self.runtime_dir / "service.owner.json"
        self.pid_path = self.runtime_dir / "service.pid"
        self.log_path = self.runtime_dir / "service.log"

    @staticmethod
    def process_starttime(pid: int) -> str | None:
        try:
            text = Path(f"/proc/{pid}/stat").read_text(encoding="utf-8")
            tail = text.rsplit(")", 1)[1].split()
            if tail[0] == "Z":
                return None
            return tail[19]
        except (OSError, IndexError, ValueError):
            return None

    @staticmethod
    def process_cmdline(pid: int) -> list[str]:
        try:
            raw = Path(f"/proc/{pid}/cmdline").read_bytes()
            return [item.decode(errors="replace") for item in raw.split(b"\0") if item]
        except OSError:
            return []

    def load_owner(self) -> OwnerRecord | None:
        try:
            value = json.loads(self.owner_path.read_text(encoding="utf-8"))
            return OwnerRecord(**value)
        except (OSError, ValueError, TypeError):
            return None

    def owns(self, owner: OwnerRecord | None) -> bool:
        if owner is None or owner.pid <= 0:
            return False
        if self.process_starttime(owner.pid) != owner.starttime:
            return False
        cmdline = self.process_cmdline(owner.pid)
        joined = " ".join(cmdline)
        operational = "homenet_aiss.operational_v1.service" in joined and owner.runtime_dir in joined
        offline = "homenet_aiss.service.cli" in joined and owner.db in joined
        return bool(cmdline and (operational or offline))

    def clear_metadata(self) -> None:
        for path in (self.owner_path, self.pid_path):
            try:
                path.unlink()
            except FileNotFoundError:
                pass

    def stale_recover(self) -> None:
        owner = self.load_owner()
        if owner is not None and not self.owns(owner):
            self.clear_metadata()

    def write_owner(self, owner: OwnerRecord) -> None:
        temp = self.owner_path.with_name(f".{self.owner_path.name}.{os.getpid()}.tmp")
        temp.write_text(json.dumps(asdict(owner), sort_keys=True, indent=2) + "\n", encoding="utf-8")
        os.replace(temp, self.owner_path)
        self.pid_path.write_text(f"{owner.pid}\n", encoding="utf-8")

    def start(self, *, mode: str, db: Path, model: Path | None = None,
              manifest: Path | None = None, interface: str | None = None,
              bpf_filter: str | None = None, authorization: Path | None = None,
              duration: float | None = None, port: int | None = None,
              replay_input: Path | None = None, replay_interval_ms: float | None = None,
              wait_seconds: float = 12.0) -> OwnerRecord:
        self.stale_recover()
        current = self.load_owner()
        if self.owns(current):
            raise OperatorRuntimeError(f"service already running with pid {current.pid}")
        if current is not None:
            self.clear_metadata()
        token = secrets.token_hex(16)
        if mode == "offline":
            if port is None:
                raise OperatorRuntimeError("offline mode requires a loopback port")
            command = [sys.executable, "-m", "homenet_aiss.service.cli",
                       "--host", "127.0.0.1", "--port", str(port), "--db-path", str(db)]
        else:
            if model is None:
                raise OperatorRuntimeError("operational model artifact is required; refusing auto-fit")
            command = [sys.executable, "-m", "homenet_aiss.operational_v1.service",
                       "--mode", mode, "--runtime-dir", str(self.runtime_dir), "--db", str(db),
                       "--model", str(model)]
            if manifest:
                command += ["--manifest", str(manifest)]
            if interface:
                command += ["--interface", interface]
            if bpf_filter:
                command += ["--filter", bpf_filter]
            if authorization:
                command += ["--authorization", str(authorization)]
            if duration is not None:
                command += ["--duration", str(duration)]
            if replay_input is not None:
                command += ["--replay-input", str(replay_input)]
            if replay_interval_ms is not None:
                command += ["--replay-interval-ms", str(replay_interval_ms)]
        log_fd = os.open(self.log_path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600)
        try:
            process = subprocess.Popen(command, stdout=log_fd, stderr=log_fd,
                                       start_new_session=True, close_fds=True)
        finally:
            os.close(log_fd)
        owner = OwnerRecord(process.pid, self.process_starttime(process.pid) or "", token,
                            mode, str(self.runtime_dir), str(db), str(model) if model else None,
                            str(manifest) if manifest else None, interface, bpf_filter,
                            str(authorization) if authorization else None, duration, port, command,
                            str(replay_input) if replay_input else None, replay_interval_ms)
        self.write_owner(owner)
        deadline = time.monotonic() + wait_seconds
        while time.monotonic() < deadline:
            if process.poll() is not None:
                self.clear_metadata()
                raise OperatorRuntimeError(f"service exited during startup (code {process.returncode}); see {self.log_path}")
            if mode == "offline":
                try:
                    with urlopen(f"http://127.0.0.1:{port}/health", timeout=0.3) as response:
                        if response.status == 200:
                            return owner
                except Exception:
                    pass
            else:
                try:
                    state = json.loads((self.runtime_dir / "service-state.json").read_text(encoding="utf-8"))
                    if state.get("state") == "RUNNING":
                        return owner
                    if state.get("state") == "FAILED":
                        process.wait(timeout=1)
                        self.clear_metadata()
                        raise OperatorRuntimeError(state.get("error", "service failed during startup"))
                except FileNotFoundError:
                    pass
            time.sleep(0.1)
        self.stop(owner, timeout=3)
        raise OperatorRuntimeError(f"service did not become ready within {wait_seconds:g}s; see {self.log_path}")

    def status(self) -> dict:
        owner = self.load_owner()
        owned = self.owns(owner)
        state = None
        state_path = self.runtime_dir / "service-state.json"
        try:
            state = json.loads(state_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            pass
        if state is None and owned and owner is not None:
            state = {"state": "RUNNING", "mode": owner.mode,
                     "source_provenance": "OFFLINE", "action_mode": "SIMULATED_OFFLINE",
                     "enforcement_status": "NOT_AUTHORIZED"}
        return {"schema": "HOMENET_AISS_OPERATOR_STATUS_V1", "owned": owned,
                "state": state or {"state": "STOPPED"},
                "owner": asdict(owner) if owner else None}

    def stop(self, owner: OwnerRecord | None = None, *, timeout: float = 8.0) -> bool:
        owner = owner or self.load_owner()
        if owner is None:
            self.clear_metadata()
            return True
        if not self.owns(owner):
            self.clear_metadata()
            return True
        os.kill(owner.pid, signal.SIGTERM)
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if self.process_starttime(owner.pid) is None:
                self.clear_metadata()
                return True
            time.sleep(0.1)
        if self.owns(owner):
            os.kill(owner.pid, signal.SIGKILL)
        deadline = time.monotonic() + 2.0
        while time.monotonic() < deadline and self.process_starttime(owner.pid) is not None:
            time.sleep(0.1)
        stopped = self.process_starttime(owner.pid) is None
        if stopped:
            self.clear_metadata()
        return stopped

