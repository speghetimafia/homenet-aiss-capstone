"""Independent, fail-closed watchdog for the disposable Stage-A topology.

The watchdog is deliberately separate from :mod:`r3_stage_a` and the
controller.  It owns only identities recorded in a Stage-A journal, verifies
the host namespace and baseline before cleanup, and never falls back to the
current process namespace.  The default backend is an injected boundary; the
fixed-argv ``IpNamespaceBackend`` is available for a separately authorized
operator process but is never constructed implicitly by the application.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
import multiprocessing
import os
import argparse
from pathlib import Path
import subprocess
import tempfile
import threading
import time
from typing import Any, Callable, Mapping, Protocol


class WatchdogError(RuntimeError):
    """Raised when ownership, identity or restoration cannot be proven."""


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def _canonical(value: Mapping[str, Any]) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _canonical_nft_ruleset(raw: str) -> str:
    """Canonicalize a read-only nft snapshot without treating counters as config.

    Rule packet/byte counters are mutable kernel telemetry and can change
    between the preflight and the watchdog's first read even when no process
    modified the ruleset.  Preserve the counter object and every other field,
    but remove only those two dynamic values.  Any table, chain, rule,
    expression, handle, policy, or other structural change remains visible.
    """
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise WatchdogError("malformed host nftables JSON") from exc

    def scrub(value: Any) -> Any:
        if isinstance(value, list):
            return [scrub(item) for item in value]
        if isinstance(value, dict):
            result = {key: scrub(item) for key, item in value.items()}
            counter = result.get("counter")
            if isinstance(counter, dict):
                counter.pop("packets", None)
                counter.pop("bytes", None)
            return result
        return value

    return json.dumps(scrub(payload), sort_keys=True, separators=(",", ":"))


def _canonical_host_links(raw: str) -> str:
    """Canonicalize ``ip -j -d link`` while excluding runtime-only telemetry."""
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise WatchdogError("malformed host link JSON") from exc
    if not isinstance(payload, list):
        raise WatchdogError("unexpected host link JSON")
    dynamic = {
        "gc_timer",
        "hello_timer",
        "tcn_timer",
        "topology_change_timer",
        "topology_change_detected",
        "fdb_n_learned",
    }

    def scrub(value: Any, key: str | None = None) -> Any:
        if key in dynamic:
            return None
        if isinstance(value, list):
            return [scrub(item) for item in value]
        if isinstance(value, dict):
            return {k: scrub(item, k) for k, item in value.items() if k not in dynamic}
        return value

    return json.dumps(scrub(payload), sort_keys=True, separators=(",", ":"))


def _canonical_host_addresses(raw: str) -> str:
    """Canonicalize IPv4 addresses while excluding DHCP lifetime telemetry."""
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise WatchdogError("malformed host address JSON") from exc
    if not isinstance(payload, list):
        raise WatchdogError("unexpected host address JSON")
    dynamic = {"valid_life_time", "preferred_life_time"}

    def scrub(value: Any) -> Any:
        if isinstance(value, list):
            return [scrub(item) for item in value]
        if isinstance(value, dict):
            return {k: scrub(item) for k, item in value.items() if k not in dynamic}
        return value

    return json.dumps(scrub(payload), sort_keys=True, separators=(",", ":"))


def _write_atomic(path: Path, payload: Mapping[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(payload, stream, sort_keys=True, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp_name, path)
        directory = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)


@dataclass(frozen=True)
class TopologySnapshot:
    """Read-only identity snapshot supplied by the backend."""

    host_namespace_inode: int
    namespaces: dict[str, int]
    interfaces: dict[str, dict[str, str]]
    host_state_digest: str

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class WatchdogScope:
    """The only names and identities this watchdog may remove."""

    host_namespace_inode: int
    namespace_names: tuple[str, ...]
    interface_names: tuple[str, ...]
    host_before_digest: str
    owner_token: str

    def validate(self) -> None:
        if self.host_namespace_inode <= 0:
            raise WatchdogError("host namespace identity is required")
        if not self.namespace_names or len(set(self.namespace_names)) != len(self.namespace_names):
            raise WatchdogError("namespace ownership scope is empty or duplicated")
        if not self.interface_names or len(set(self.interface_names)) != len(self.interface_names):
            raise WatchdogError("interface ownership scope is empty or duplicated")
        if len(self.host_before_digest) != 64 or any(c not in "0123456789abcdef" for c in self.host_before_digest):
            raise WatchdogError("host baseline digest is invalid")
        if not self.owner_token or any(c not in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._-" for c in self.owner_token):
            raise WatchdogError("owner token is invalid")


@dataclass(frozen=True)
class WatchdogReceipt:
    status: str
    reason: str
    owner_token: str
    started_utc: str
    finished_utc: str | None
    removed_namespaces: tuple[str, ...] = ()
    removed_interfaces: tuple[str, ...] = ()
    error: str | None = None

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


class WatchdogBackend(Protocol):
    def snapshot(self) -> TopologySnapshot: ...

    def remove_owned(self, namespaces: tuple[str, ...], interfaces: tuple[str, ...]) -> None: ...


class StageAWatchdog:
    """A bounded watchdog that can be run by an independent process.

    ``arm`` is safe to call before topology creation and records the exact
    absence precondition. ``claim`` is called after each successful setup
    boundary (or once after complete setup) so a partial topology can still be
    cleaned without guessing. ``cleanup`` is idempotent after a verified
    success, but every identity/restoration failure remains terminal.
    """

    INIT = "INIT"
    ARMED = "ARMED"
    CLEANING = "CLEANING"
    CLEANED = "CLEANED"
    FAILED = "FAILED"

    def __init__(
        self,
        backend: WatchdogBackend,
        scope: WatchdogScope,
        evidence_dir: Path,
        *,
        deadline_monotonic: float,
        clock: Callable[[], float] = time.monotonic,
        utc_clock: Callable[[], str] = _utc_now,
        controller_alive: Callable[[], bool] | None = None,
    ) -> None:
        scope.validate()
        if deadline_monotonic <= clock():
            raise WatchdogError("watchdog deadline must be in the future")
        self.backend = backend
        self.scope = scope
        self.evidence_dir = Path(evidence_dir)
        self.deadline_monotonic = deadline_monotonic
        self.clock = clock
        self.utc_clock = utc_clock
        self.controller_alive = controller_alive or (lambda: True)
        self._state = self.INIT
        self._claimed_namespaces: dict[str, int] = {}
        self._claimed_interfaces: dict[str, dict[str, str]] = {}
        self._receipt: WatchdogReceipt | None = None
        self._lock = threading.RLock()

    @property
    def state(self) -> str:
        return self._state

    @property
    def receipt(self) -> WatchdogReceipt | None:
        return self._receipt

    @property
    def journal_path(self) -> Path:
        return self.evidence_dir / "watchdog" / "events.jsonl"

    @property
    def receipt_path(self) -> Path:
        return self.evidence_dir / "watchdog" / "receipt.json"

    def _event(self, state: str, **extra: Any) -> None:
        path = self.journal_path
        path.parent.mkdir(parents=True, exist_ok=True)
        os.chmod(path.parent, 0o700)
        event = {"schema": "R3_STAGE_A_WATCHDOG_EVENT_V1", "utc": self.utc_clock(), "state": state, **extra}
        with path.open("a", encoding="utf-8") as stream:
            stream.write(json.dumps(event, sort_keys=True) + "\n")
            stream.flush()
            os.fsync(stream.fileno())

    def _host_matches(self, snapshot: TopologySnapshot) -> None:
        if snapshot.host_namespace_inode != self.scope.host_namespace_inode:
            raise WatchdogError("host namespace identity changed")
        if snapshot.host_state_digest != self.scope.host_before_digest:
            raise WatchdogError("host restoration baseline changed")

    def arm(self) -> None:
        with self._lock:
            if self._state != self.INIT:
                raise WatchdogError(f"cannot arm from {self._state}")
            snapshot = self.backend.snapshot()
            self._host_matches(snapshot)
            preexisting_names = set(snapshot.namespaces).intersection(self.scope.namespace_names)
            preexisting_interfaces = set(snapshot.interfaces).intersection(self.scope.interface_names)
            if preexisting_names or preexisting_interfaces:
                raise WatchdogError("approved resources were not absent at watchdog arm")
            self._state = self.ARMED
            self._event("ARMED", owner_token=self.scope.owner_token, deadline_monotonic=self.deadline_monotonic)

    def claim(self, snapshot: TopologySnapshot | None = None) -> None:
        """Persist actual identities after setup; partial claims are allowed."""
        with self._lock:
            if self._state != self.ARMED:
                raise WatchdogError(f"cannot claim from {self._state}")
            snapshot = snapshot or self.backend.snapshot()
            self._host_matches(snapshot)
            for name in self.scope.namespace_names:
                if name in snapshot.namespaces:
                    inode = snapshot.namespaces[name]
                    if not isinstance(inode, int) or inode <= 0:
                        raise WatchdogError("malformed namespace identity")
                    self._claimed_namespaces[name] = inode
            for name in self.scope.interface_names:
                if name in snapshot.interfaces:
                    identity = snapshot.interfaces[name]
                    if not identity.get("namespace") or not identity.get("ifindex") or not identity.get("mac"):
                        raise WatchdogError("malformed interface identity")
                    self._claimed_interfaces[name] = dict(identity)
            self._event(
                "CLAIMED",
                namespaces=self._claimed_namespaces,
                interfaces=self._claimed_interfaces,
            )

    def _fail_without_cleanup(self, reason: str, error: BaseException) -> WatchdogReceipt:
        started = self.utc_clock()
        self._state = self.FAILED
        self._receipt = WatchdogReceipt(
            status="FAILED",
            reason=reason,
            owner_token=self.scope.owner_token,
            started_utc=started,
            finished_utc=self.utc_clock(),
            error=str(error),
        )
        self._event("FAILED", error=str(error), receipt=self._receipt.as_dict())
        _write_atomic(self.receipt_path, self._receipt.as_dict())
        return self._receipt

    def _verify_owned(self, snapshot: TopologySnapshot) -> None:
        self._host_matches(snapshot)
        if not self._claimed_namespaces and not self._claimed_interfaces:
            raise WatchdogError("no actual resource identities were claimed")
        for name, inode in self._claimed_namespaces.items():
            if snapshot.namespaces.get(name) != inode:
                raise WatchdogError(f"namespace ownership mismatch: {name}")
        for name, identity in self._claimed_interfaces.items():
            if snapshot.interfaces.get(name) != identity:
                raise WatchdogError(f"interface ownership mismatch: {name}")

    def cleanup(self, reason: str) -> WatchdogReceipt:
        with self._lock:
            if self._state == self.CLEANED and self._receipt is not None:
                return self._receipt
            if self._state == self.FAILED and self._receipt is not None:
                return self._receipt
            if self._state != self.ARMED:
                raise WatchdogError(f"cannot clean up from {self._state}")
            started = self.utc_clock()
            self._state = self.CLEANING
            self._event("CLEANING", reason=reason)
            try:
                before = self.backend.snapshot()
                self._verify_owned(before)
                namespaces = tuple(self._claimed_namespaces)
                interfaces = tuple(self._claimed_interfaces)
                self.backend.remove_owned(namespaces, interfaces)
                after = self.backend.snapshot()
                self._host_matches(after)
                if any(name in after.namespaces for name in namespaces):
                    raise WatchdogError("owned namespace remains after cleanup")
                if any(name in after.interfaces for name in interfaces):
                    raise WatchdogError("owned interface remains after cleanup")
                self._state = self.CLEANED
                self._receipt = WatchdogReceipt(
                    status="CLEANED",
                    reason=reason,
                    owner_token=self.scope.owner_token,
                    started_utc=started,
                    finished_utc=self.utc_clock(),
                    removed_namespaces=namespaces,
                    removed_interfaces=interfaces,
                )
                self._event("CLEANED", receipt=self._receipt.as_dict())
            except BaseException as exc:
                self._state = self.FAILED
                self._receipt = WatchdogReceipt(
                    status="FAILED",
                    reason=reason,
                    owner_token=self.scope.owner_token,
                    started_utc=started,
                    finished_utc=self.utc_clock(),
                    error=str(exc),
                )
                self._event("FAILED", error=str(exc), receipt=self._receipt.as_dict())
            _write_atomic(self.receipt_path, self._receipt.as_dict())
            return self._receipt

    def tick(self) -> WatchdogReceipt | None:
        """Trigger cleanup on controller death or the approved deadline."""
        with self._lock:
            if self._state in {self.CLEANED, self.FAILED}:
                return self._receipt
            if self._state != self.ARMED:
                return None
            if self.clock() >= self.deadline_monotonic:
                return self.cleanup("DEADLINE_EXPIRED")
            if not self.controller_alive():
                return self.cleanup("CONTROLLER_EXITED")
            return None

    def run_until_terminal(self, *, poll_seconds: float = 0.05) -> WatchdogReceipt:
        while True:
            if self._state == self.ARMED:
                try:
                    # Observe setup progress independently of the controller.
                    # An empty snapshot is valid before namespace creation;
                    # malformed or changed identities are terminal failures.
                    self.claim(self.backend.snapshot())
                except WatchdogError as exc:
                    return self._fail_without_cleanup("IDENTITY_UNCERTAIN", exc)
            result = self.tick()
            if result is not None:
                return result
            time.sleep(poll_seconds)

    def spawn(self, *, poll_seconds: float = 0.05) -> multiprocessing.Process:
        """Run the watchdog in a distinct process using the supplied backend."""
        if self._state != self.ARMED:
            raise WatchdogError("watchdog must be armed before spawning")
        context = multiprocessing.get_context("fork")
        process = context.Process(target=_watchdog_child, args=(self, poll_seconds), daemon=False)
        process.start()
        return process


def _watchdog_child(watchdog: StageAWatchdog, poll_seconds: float) -> None:
    # The child owns its own watchdog state and writes durable evidence. Any
    # exception is converted to a failed receipt rather than being swallowed.
    try:
        watchdog.run_until_terminal(poll_seconds=poll_seconds)
    except BaseException as exc:
        try:
            watchdog._state = watchdog.FAILED
            watchdog._receipt = WatchdogReceipt(
                status="FAILED",
                reason="WATCHDOG_PROCESS_ERROR",
                owner_token=watchdog.scope.owner_token,
                started_utc=watchdog.utc_clock(),
                finished_utc=watchdog.utc_clock(),
                error=str(exc),
            )
            watchdog._event("FAILED", error=str(exc), receipt=watchdog._receipt.as_dict())
            _write_atomic(watchdog.receipt_path, watchdog._receipt.as_dict())
        finally:
            raise


def main(argv: list[str] | None = None) -> int:
    """Run the independent fixed-backend watchdog from an operator config.

    The config is deliberately narrow and must be created from a signed
    authorization record.  This entry point never creates resources; it only
    observes the approved names and can delete them after identity checks.
    """
    parser = argparse.ArgumentParser(prog="homenet-aiss-stage-a-watchdog")
    parser.add_argument("--config", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        payload = json.loads(args.config.read_text(encoding="utf-8"))
        scope = WatchdogScope(
            host_namespace_inode=int(payload["host_namespace_inode"]),
            namespace_names=tuple(payload["namespace_names"]),
            interface_names=tuple(payload["interface_names"]),
            host_before_digest=str(payload["host_before_digest"]),
            owner_token=str(payload["owner_token"]),
        )
        backend = IpNamespaceBackend(
            ip_path=str(payload.get("ip_path", "/usr/bin/ip")),
            nft_path=str(payload.get("nft_path", "/usr/bin/nft")),
            host_namespace_inode=scope.host_namespace_inode,
            host_state_digest=scope.host_before_digest,
        )
        watchdog = StageAWatchdog(
            backend,
            scope,
            Path(payload["evidence_dir"]),
            deadline_monotonic=time.monotonic() + min(float(payload["max_duration_seconds"]), 30.0),
        )
        watchdog.arm()
        receipt = watchdog.run_until_terminal(poll_seconds=0.1)
        return 0 if receipt.status == "CLEANED" else 2
    except (KeyError, TypeError, ValueError, OSError, WatchdogError, json.JSONDecodeError) as exc:
        print(f"stage-a watchdog refused to run: {exc}", flush=True)
        return 2


class IpNamespaceBackend:
    """Fixed-argv backend for a separately authorized operator watchdog.

    It intentionally accepts no arbitrary command strings and only removes the
    exact namespace names passed by an already verified ``WatchdogScope``.
    The backend is not invoked by the service or tests automatically.
    """

    def __init__(
        self,
        *,
        ip_path: str = "/usr/bin/ip",
        nft_path: str = "/usr/bin/nft",
        host_namespace_inode: int,
        host_state_digest: str,
    ) -> None:
        if not os.path.isabs(ip_path) or not os.path.isabs(nft_path) or not host_namespace_inode or len(host_state_digest) != 64:
            raise WatchdogError("invalid fixed backend identity")
        self.ip_path = ip_path
        self.nft_path = nft_path
        self.host_namespace_inode = host_namespace_inode
        self.host_state_digest = host_state_digest

    def _run(self, argv: tuple[str, ...]) -> str:
        # The backend uses only the two operator-pinned read/cleanup tools:
        # ``ip`` for namespace/topology operations and ``nft`` for the
        # read-only host baseline.  No other executable may cross this
        # boundary, and callers cannot substitute an arbitrary command path.
        if not argv or argv[0] not in {self.ip_path, self.nft_path}:
            raise WatchdogError("backend attempted an unapproved executable")
        result = subprocess.run(argv, check=True, capture_output=True, text=True, timeout=3)
        return result.stdout

    def _host_digest(self) -> str:
        raw_links = self._run((self.ip_path, "-j", "-d", "link", "show"))
        try:
            links = json.loads(raw_links)
        except json.JSONDecodeError as exc:
            raise WatchdogError("malformed host link JSON") from exc
        if not isinstance(links, list):
            raise WatchdogError("unexpected host link JSON")
        # A setup in progress may briefly expose an approved veth on the host.
        # Exclude only the four fixed Stage-A names; every other host-link
        # change remains visible in the baseline digest and fails closed.
        filtered_links = [
            link for link in links
            if not isinstance(link, dict) or link.get("ifname") not in {"ha-s0", "ha-gs", "ha-gr", "ha-r0"}
        ]
        parts = [
            _canonical_host_links(json.dumps(filtered_links)),
            _canonical_host_addresses(self._run((self.ip_path, "-j", "-4", "addr", "show"))),
            self._run((self.ip_path, "-j", "-4", "route", "show", "table", "all")),
            _canonical_nft_ruleset(self._run((self.nft_path, "-j", "-a", "-y", "list", "ruleset"))),
        ]
        return hashlib.sha256("\n".join(parts).encode("utf-8")).hexdigest()

    def snapshot(self) -> TopologySnapshot:
        try:
            host_inode = os.stat("/proc/1/ns/net").st_ino
        except OSError as exc:
            raise WatchdogError("cannot establish PID-1 host namespace identity") from exc
        if host_inode != self.host_namespace_inode:
            raise WatchdogError("PID-1 host namespace identity changed")
        try:
            raw_namespaces = self._run((self.ip_path, "netns", "list"))
        except subprocess.CalledProcessError as exc:
            raise WatchdogError("cannot inventory network namespaces") from exc
        namespaces: dict[str, int] = {}
        interfaces: dict[str, dict[str, str]] = {}
        for line in raw_namespaces.splitlines():
            if not line.strip():
                continue
            name = line.split()[0]
            if not name.startswith("hn-aiss-"):
                continue
            if any(not character.isalnum() and character != "-" for character in name):
                raise WatchdogError("malformed namespace inventory")
            try:
                namespaces[name] = os.stat(f"/var/run/netns/{name}").st_ino
                links = json.loads(self._run((self.ip_path, "-n", name, "-j", "-d", "link", "show")))
            except (OSError, json.JSONDecodeError, subprocess.CalledProcessError) as exc:
                raise WatchdogError(f"cannot inspect namespace {name}") from exc
            if not isinstance(links, list):
                raise WatchdogError("malformed namespace link JSON")
            for link in links:
                if isinstance(link, dict) and isinstance(link.get("ifname"), str):
                    interfaces[link["ifname"]] = {
                        "namespace": name,
                        "ifindex": str(link.get("ifindex", "")),
                        "mac": str(link.get("address", "")),
                    }
        return TopologySnapshot(host_inode, namespaces, interfaces, self._host_digest())

    def remove_owned(self, namespaces: tuple[str, ...], interfaces: tuple[str, ...]) -> None:
        if not namespaces:
            raise WatchdogError("refusing cleanup without owned namespaces")
        # Deleting a named namespace removes its veth peers. Only exact names
        # are accepted; interface arguments are verification metadata, not a
        # wildcard cleanup instruction.
        for name in reversed(namespaces):
            if name not in {"hn-aiss-source", "hn-aiss-gateway", "hn-aiss-receiver"}:
                raise WatchdogError("namespace is outside the Stage-A scope")
            self._run((self.ip_path, "netns", "del", name))


__all__ = [
    "IpNamespaceBackend",
    "StageAWatchdog",
    "TopologySnapshot",
    "WatchdogBackend",
    "WatchdogError",
    "WatchdogReceipt",
    "WatchdogScope",
    "main",
]


if __name__ == "__main__":  # pragma: no cover - exercised by operator process
    raise SystemExit(main())
