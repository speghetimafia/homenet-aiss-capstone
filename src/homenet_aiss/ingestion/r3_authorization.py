"""Fail-closed, two-stage authorization records for disposable R3 labs.

This module is deliberately independent of privileged execution.  It validates
the operator's pre-creation scope and the identities observed after resources
exist, then binds the latter to the former with a digest.  Callers can use the
records to gate an eventual privileged runner without ever guessing an inode or
resource identity.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
import hashlib
import ipaddress
import json
import os
from pathlib import Path
import re
import tempfile
from typing import Any, Mapping


UNKNOWN = "UNKNOWN"
_NAME = re.compile(r"^[a-z][a-z0-9-]{0,30}$")
_IFACE = re.compile(r"^[a-z][a-z0-9-]{0,14}$")
_COMMIT = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
_SHA256 = re.compile(r"^[0-9a-f]{64}$")


class AuthorizationError(ValueError):
    """Raised whenever an R3 authorization cannot be proven safe."""


def _utc(value: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except (TypeError, ValueError) as exc:
        raise AuthorizationError("invalid UTC timestamp") from exc
    if parsed.tzinfo is None:
        raise AuthorizationError("authorization timestamps must include UTC offset")
    return parsed.astimezone(timezone.utc)


def _canonical(value: Mapping[str, Any]) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")


def _write_new(path: Path, payload: Mapping[str, Any]) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise FileExistsError(f"refusing to overwrite authorization: {path}")
    fd, temp = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(payload, stream, sort_keys=True, indent=2)
            stream.write("\n")
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
        dir_fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(dir_fd)
        finally:
            os.close(dir_fd)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


@dataclass(frozen=True)
class PreCreationApproval:
    """Operator-approved scope before any disposable resource is created."""

    experiment_id: str
    commit_sha: str
    namespace_names: tuple[str, ...]
    veth_interfaces: tuple[str, ...]
    private_cidrs: tuple[str, ...]
    allowed_commands: tuple[tuple[str, ...], ...]
    max_duration_seconds: int
    rollback_procedure: str
    host_baseline_sha256: str
    operator: str
    approved_at_utc: str
    expires_at_utc: str
    approved: bool = False
    schema: str = field(default="R3_PRE_CREATION_APPROVAL_V1", init=False)

    def validate(self, *, current_commit: str | None = None, now: datetime | None = None) -> None:
        if not self.experiment_id or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{2,100}", self.experiment_id):
            raise AuthorizationError("invalid experiment id")
        if not _COMMIT.fullmatch(self.commit_sha):
            raise AuthorizationError("commit must be a 40-character Git SHA-1 or 64-character object hash")
        if current_commit is not None and self.commit_sha != current_commit:
            raise AuthorizationError("approval commit does not match current commit")
        if not self.namespace_names or len(set(self.namespace_names)) != len(self.namespace_names):
            raise AuthorizationError("namespace scope must be non-empty and unique")
        if any(not _NAME.fullmatch(name) for name in self.namespace_names):
            raise AuthorizationError("invalid namespace name")
        if not self.veth_interfaces or len(set(self.veth_interfaces)) != len(self.veth_interfaces):
            raise AuthorizationError("veth scope must be non-empty and unique")
        if any(not _IFACE.fullmatch(name) for name in self.veth_interfaces):
            raise AuthorizationError("invalid veth interface name")
        networks: list[ipaddress.IPv4Network] = []
        for cidr in self.private_cidrs:
            try:
                network = ipaddress.ip_network(cidr, strict=True)
            except ValueError as exc:
                raise AuthorizationError("invalid private CIDR") from exc
            if network.version != 4 or not network.is_private:
                raise AuthorizationError("only private IPv4 CIDRs are allowed")
            networks.append(network)
        if not networks:
            raise AuthorizationError("at least one private IPv4 CIDR is required")
        if any(a.overlaps(b) for i, a in enumerate(networks) for b in networks[i + 1 :]):
            raise AuthorizationError("private CIDRs overlap")
        if not self.allowed_commands or any(not command or any(not arg for arg in command) for command in self.allowed_commands):
            raise AuthorizationError("allowed command argv list is required")
        if any(command[0] not in {"ip", "tcpdump", "python", "sha256sum", "sysctl"} for command in self.allowed_commands):
            raise AuthorizationError("command is outside the reviewed allowlist")
        if not 1 <= self.max_duration_seconds <= 30:
            raise AuthorizationError("Stage A duration must be between 1 and 30 seconds")
        if not self.rollback_procedure.strip() or not _SHA256.fullmatch(self.host_baseline_sha256):
            raise AuthorizationError("rollback procedure and host baseline hash are required")
        if not self.operator.strip():
            raise AuthorizationError("operator identity is required")
        approved = _utc(self.approved_at_utc)
        expires = _utc(self.expires_at_utc)
        if expires <= approved:
            raise AuthorizationError("approval expiry must follow approval time")
        if now is None:
            now = datetime.now(timezone.utc)
        if expires <= now.astimezone(timezone.utc):
            raise AuthorizationError("approval has expired")
        if not self.approved:
            raise AuthorizationError("operator approval is not granted")

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)

    def digest(self) -> str:
        return hashlib.sha256(_canonical(self.as_dict())).hexdigest()

    def write_atomic(self, path: Path) -> None:
        self.validate()
        _write_new(path, self.as_dict())


@dataclass(frozen=True)
class PostCreationIdentitySeal:
    """Observed identities after creation, never guessed from the plan."""

    pre_creation_digest: str
    host_namespace_inode: int
    namespace_inodes: dict[str, int]
    interfaces: dict[str, dict[str, str]]
    addresses: dict[str, tuple[str, ...]]
    routes: dict[str, tuple[str, ...]]
    capture_executable: str
    capture_executable_sha256: str
    capture_library: str
    capture_library_sha256: str
    bpf_filter: str
    evidence_dir: str
    cleanup_identity: str
    watchdog_identity: str
    sealed_at_utc: str
    schema: str = field(default="R3_POST_CREATION_IDENTITY_SEAL_V1", init=False)

    def validate(self, approval: PreCreationApproval) -> None:
        if self.pre_creation_digest != approval.digest():
            raise AuthorizationError("post-creation seal is not bound to pre-creation approval")
        if not isinstance(self.host_namespace_inode, int) or self.host_namespace_inode <= 0:
            raise AuthorizationError("externally pinned host namespace inode is required")
        if set(self.namespace_inodes) != set(approval.namespace_names) or any(not isinstance(v, int) or v <= 0 for v in self.namespace_inodes.values()):
            raise AuthorizationError("namespace inode set is incomplete or invalid")
        if self.host_namespace_inode in self.namespace_inodes.values():
            raise AuthorizationError("host and disposable namespace identities must differ")
        if set(self.interfaces) != set(approval.veth_interfaces):
            raise AuthorizationError("interface identity set is incomplete")
        approved_namespaces = set(approval.namespace_names)
        for value in self.interfaces.values():
            if value.get("namespace") not in approved_namespaces or not value.get("ifindex") or not value.get("mac"):
                raise AuthorizationError("interface identity is incomplete or foreign")
            try:
                if int(value["ifindex"]) <= 0:
                    raise ValueError
            except (KeyError, TypeError, ValueError) as exc:
                raise AuthorizationError("interface ifindex is invalid") from exc
        if set(self.addresses) != approved_namespaces or set(self.routes) != approved_namespaces:
            raise AuthorizationError("address/route identity set is incomplete")
        approved_networks = [ipaddress.ip_network(cidr) for cidr in approval.private_cidrs]
        for values in self.addresses.values():
            for address in values:
                try:
                    ip = ipaddress.ip_interface(address).ip
                except ValueError as exc:
                    raise AuthorizationError("malformed observed address") from exc
                # Every namespace has a namespace-local loopback address once
                # the reviewed topology brings ``lo`` up.  Permit only the
                # canonical 127.0.0.1/8 identity in addition to the approved
                # private lab segments; no other loopback or public address
                # can satisfy this seal.
                if not any(ip in network for network in approved_networks) and str(ip) != "127.0.0.1":
                    raise AuthorizationError("observed address is outside approved private ranges")
        if any(not isinstance(items, tuple) for items in self.routes.values()):
            raise AuthorizationError("routes must be immutable tuples")
        if not os.path.isabs(self.capture_executable) or not _SHA256.fullmatch(self.capture_executable_sha256):
            raise AuthorizationError("capture executable identity is incomplete")
        if not os.path.isabs(self.capture_library) or not _SHA256.fullmatch(self.capture_library_sha256):
            raise AuthorizationError("capture library identity is incomplete")
        expected_filter = "ip and icmp and src host 10.250.42.10 and dst host 10.250.42.20"
        if self.bpf_filter != expected_filter:
            raise AuthorizationError("capture filter is outside the approved ICMP scope")
        if not os.path.isabs(self.evidence_dir) or not self.cleanup_identity.strip() or not self.watchdog_identity.strip():
            raise AuthorizationError("evidence and independent cleanup identities are required")
        _utc(self.sealed_at_utc)

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class AuthorizationBundle:
    pre_creation: PreCreationApproval
    post_creation: PostCreationIdentitySeal | None = None

    def validate(self, *, current_commit: str | None = None, now: datetime | None = None) -> None:
        if current_commit is None:
            raise AuthorizationError("current executable commit must be supplied")
        self.pre_creation.validate(current_commit=current_commit, now=now)
        if self.post_creation is None:
            raise AuthorizationError("post-creation identity seal is required")
        self.post_creation.validate(self.pre_creation)

    def can_execute(self, *, current_commit: str | None = None, now: datetime | None = None) -> bool:
        try:
            self.validate(current_commit=current_commit, now=now)
        except AuthorizationError:
            return False
        return True
