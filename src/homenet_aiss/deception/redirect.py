"""Typed deception redirect boundary and owner-scoped lab DNAT transport."""

from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import subprocess
from typing import Any, Callable, Protocol

from homenet_aiss.deception.contracts import IsolationContract, RedirectProposal, RedirectReceipt


class RedirectAuthorizationError(RuntimeError):
    pass


class RedirectExecutor(Protocol):
    def execute(self, proposal: RedirectProposal, isolation: IsolationContract) -> RedirectReceipt: ...
    def rollback(self, proposal: RedirectProposal, isolation: IsolationContract) -> RedirectReceipt: ...


class SimulatedRedirectExecutor:
    """Default executor: records a proposal and never changes routing."""

    def execute(self, proposal: RedirectProposal, isolation: IsolationContract) -> RedirectReceipt:
        proposal.validate(isolation)
        if proposal.execution_mode != "DRY_RUN":
            raise RedirectAuthorizationError("real REDIRECT requires a separately authorized executor")
        expires = (datetime.now(timezone.utc) + timedelta(seconds=proposal.ttl_seconds)).isoformat()
        return RedirectReceipt(proposal.action_id, "PROPOSED", "NO_NETWORK_EFFECT", "DRY_RUN", "AUTHORIZATION_REQUIRED", expires, proposal.event_id)

    def rollback(self, proposal: RedirectProposal, isolation: IsolationContract) -> RedirectReceipt:
        proposal.validate(isolation)
        return RedirectReceipt(proposal.action_id, "NOOP", "NO_NETWORK_EFFECT", proposal.execution_mode, "ROLLED_BACK", None, proposal.event_id)


@dataclass(frozen=True)
class NatAuthorization:
    """Machine-verifiable authorization for one gateway-namespace DNAT."""

    namespace_inode: int
    host_namespace_inode: int
    valid_until_epoch: float
    approved: bool = False

    def validate(self, proposal: RedirectProposal, *, now_epoch: float | None = None) -> None:
        if not self.approved:
            raise RedirectAuthorizationError("explicit DNAT authorization is required")
        if type(self.namespace_inode) is not int or type(self.host_namespace_inode) is not int:
            raise RedirectAuthorizationError("namespace identities are malformed")
        if self.namespace_inode <= 0 or self.host_namespace_inode <= 0 or self.namespace_inode == self.host_namespace_inode:
            raise RedirectAuthorizationError("namespace identities are unsafe")
        if now_epoch is None:
            now_epoch = datetime.now(timezone.utc).timestamp()
        if not isinstance(self.valid_until_epoch, (int, float)) or now_epoch + proposal.ttl_seconds > self.valid_until_epoch:
            raise RedirectAuthorizationError("DNAT authorization expires before action TTL")


OWNER = re.compile(r"[0-9a-f]{32}\Z")
NAT_NAMESPACE = "hn-aiss-gateway"
NAT_INTERFACE = "ha-gs"
SOURCE = "10.250.42.10"
TARGET = "10.250.42.20"
MAX_TTL = 30
NFT = "/usr/bin/nft"
NSENTER = "/usr/bin/nsenter"


def _run(argv: list[str], *, stdin: str | None = None, fd: int | None = None) -> str:
    return subprocess.run(
        argv, input=stdin, text=True, encoding="utf-8", capture_output=True,
        timeout=3, check=True, pass_fds=() if fd is None else (fd,),
        env={"PATH": "/usr/bin", "LC_ALL": "C"},
    ).stdout


def nat_table(owner: str) -> str:
    if not isinstance(owner, str) or not OWNER.fullmatch(owner):
        raise RedirectAuthorizationError("invalid DNAT owner token")
    return "hn_aiss_nat_" + owner


def nat_transaction(proposal: RedirectProposal, owner: str, ttl_seconds: int) -> str:
    if proposal.namespace != NAT_NAMESPACE or proposal.interface != NAT_INTERFACE:
        raise RedirectAuthorizationError("DNAT namespace or interface is not allowlisted")
    if proposal.execution_mode != "LAB_EXECUTE" or proposal.nat_mode != "DNAT":
        raise RedirectAuthorizationError("only authorized DNAT may be rendered")
    if type(ttl_seconds) is not int or not 1 <= ttl_seconds <= MAX_TTL:
        raise RedirectAuthorizationError("invalid DNAT TTL")
    table = nat_table(owner)
    return (
        f"add table ip {table}\n"
        f"add chain ip {table} prerouting {{ type nat hook prerouting priority -100; policy accept; }}\n"
        f"add rule ip {table} prerouting iifname \"{NAT_INTERFACE}\" ip saddr {SOURCE} "
        f"ip daddr {proposal.original_destination} tcp dport {proposal.original_port} "
        f"dnat to {proposal.redirect_destination}:{proposal.redirect_port} "
        f"comment \"hn-aiss-nat-{owner}\"\n"
    )


@contextmanager
def _pinned_gateway(authorization: NatAuthorization):
    path = "/run/netns/hn-aiss-gateway"
    try:
        fd = os.open(path, os.O_RDONLY | os.O_CLOEXEC | os.O_NOFOLLOW)
        actual = os.fstat(fd).st_ino
        current = os.stat("/proc/self/ns/net").st_ino
        pid1 = os.stat("/proc/1/ns/net").st_ino
    except OSError as exc:
        raise RedirectAuthorizationError("namespace identity unavailable") from exc
    try:
        if actual != authorization.namespace_inode or current != authorization.host_namespace_inode:
            raise RedirectAuthorizationError("gateway or controller namespace identity mismatch")
        if actual in {current, pid1} or pid1 != authorization.host_namespace_inode:
            raise RedirectAuthorizationError("gateway namespace aliases host namespace")
        yield fd
        if os.stat(path, follow_symlinks=False).st_ino != actual:
            raise RedirectAuthorizationError("gateway namespace was recreated")
    finally:
        os.close(fd)


class NamespaceNftNatBackend:
    """Pinned gateway namespace nft backend with exact owned-object checks."""

    def __init__(self, authorization: NatAuthorization, runner: Callable[..., str] = _run) -> None:
        self.authorization = authorization
        self.runner = runner

    def _invoke(self, fd: int, argv: list[str], stdin: str | None = None) -> str:
        return self.runner([NSENTER, f"--net=/proc/self/fd/{fd}", "--", *argv], stdin=stdin, fd=fd)

    def _objects(self, fd: int) -> list[dict[str, Any]]:
        payload = json.loads(self._invoke(fd, [NFT, "-j", "-a", "-y", "list", "ruleset"]))
        if set(payload) != {"nftables"} or not isinstance(payload["nftables"], list):
            raise RedirectAuthorizationError("unexpected gateway nft inventory")
        return [item for item in payload["nftables"] if isinstance(item, dict) and "metainfo" not in item]

    def apply(self, proposal: RedirectProposal, owner: str, ttl_seconds: int) -> None:
        with _pinned_gateway(self.authorization) as fd:
            if self._objects(fd):
                raise RedirectAuthorizationError("gateway nft baseline is not empty; refusing foreign-state adoption")
            self._invoke(fd, [NFT, "-f", "-"], nat_transaction(proposal, owner, ttl_seconds))
            if not self.verify(proposal, owner):
                raise RedirectAuthorizationError("gateway DNAT read-back verification failed")

    def verify(self, proposal: RedirectProposal, owner: str) -> bool:
        table = nat_table(owner)
        with _pinned_gateway(self.authorization) as fd:
            objects = self._objects(fd)
        if len(objects) != 3:
            return False
        table_obj = next((x["table"] for x in objects if "table" in x), None)
        chain_obj = next((x["chain"] for x in objects if "chain" in x), None)
        rule_obj = next((x["rule"] for x in objects if "rule" in x), None)
        if not table_obj or not chain_obj or not rule_obj:
            return False
        return (
            table_obj.get("family") == "ip" and table_obj.get("name") == table and
            chain_obj.get("family") == "ip" and chain_obj.get("table") == table and
            chain_obj.get("name") == "prerouting" and chain_obj.get("hook") == "prerouting" and
            rule_obj.get("family") == "ip" and rule_obj.get("table") == table and
            rule_obj.get("chain") == "prerouting" and
            rule_obj.get("comment") == "hn-aiss-nat-" + owner
        )

    def remove(self, proposal: RedirectProposal, owner: str) -> None:
        table = nat_table(owner)
        with _pinned_gateway(self.authorization) as fd:
            if not self.verify(proposal, owner):
                raise RedirectAuthorizationError("owned DNAT object is not verified; refusing removal")
            self._invoke(fd, [NFT, "delete", "table", "ip", table])
            if self._objects(fd):
                raise RedirectAuthorizationError("gateway nft state was not restored to empty baseline")


class Watchdog(Protocol):
    def arm(self, *, proposal: RedirectProposal, owner: str, table: str, expires_epoch: float) -> bool: ...
    def stop(self, *, action_id: str) -> None: ...


class NamespaceNftNatExecutor:
    """Explicitly authorized DNAT executor with durable receipt and watchdog gate."""

    def __init__(self, *, backend: Any, authorization: NatAuthorization,
                 watchdog: Watchdog | None = None, receipt_directory: Path | str | None = None,
                 owner_factory: Callable[[], str] | None = None,
                 clock: Callable[[], float] | None = None) -> None:
        self.backend = backend
        self.authorization = authorization
        self.watchdog = watchdog
        self.receipt_directory = Path(receipt_directory).resolve() if receipt_directory else None
        self.owner_factory = owner_factory or (lambda: os.urandom(16).hex())
        self.clock = clock or (lambda: datetime.now(timezone.utc).timestamp())
        self._active: dict[str, tuple[RedirectProposal, str, float]] = {}

    def _persist(self, receipt: RedirectReceipt) -> RedirectReceipt:
        if self.receipt_directory is None:
            return receipt
        self.receipt_directory.mkdir(parents=True, exist_ok=True)
        path = self.receipt_directory / f"{receipt.action_id}.json"
        temp = path.with_suffix(".tmp")
        temp.write_text(json.dumps(receipt.as_dict(), sort_keys=True, indent=2) + "\n", encoding="utf-8")
        with temp.open("rb") as stream:
            os.fsync(stream.fileno())
        temp.replace(path)
        directory = os.open(self.receipt_directory, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)
        return RedirectReceipt(**{**receipt.as_dict(), "receipt_path": str(path)})

    def execute(self, proposal: RedirectProposal, isolation: IsolationContract) -> RedirectReceipt:
        proposal.validate(isolation)
        if proposal.execution_mode != "LAB_EXECUTE" or proposal.nat_mode != "DNAT":
            raise RedirectAuthorizationError("real executor requires LAB_EXECUTE DNAT")
        self.authorization.validate(proposal, now_epoch=self.clock())
        if self.watchdog is None:
            raise RedirectAuthorizationError("independent DNAT watchdog is required")
        prior = self._active.get(proposal.action_id)
        if prior:
            if prior[0] != proposal:
                raise RedirectAuthorizationError("action ID is already owned by a different proposal")
            return self._persist(RedirectReceipt(proposal.action_id, "IDEMPOTENT", "DNAT", "LAB_EXECUTE", "ACTIVE", datetime.fromtimestamp(prior[2], timezone.utc).isoformat(), proposal.event_id, owner=prior[1], rule_table=nat_table(prior[1]), watchdog_status="ARMED"))
        owner = self.owner_factory()
        if not OWNER.fullmatch(owner):
            raise RedirectAuthorizationError("owner factory returned an invalid token")
        now = self.clock()
        expires = now + proposal.ttl_seconds
        if expires > self.authorization.valid_until_epoch:
            raise RedirectAuthorizationError("action TTL exceeds authorization expiry")
        table = nat_table(owner)
        if not self.watchdog.arm(proposal=proposal, owner=owner, table=table, expires_epoch=expires):
            raise RedirectAuthorizationError("independent DNAT watchdog is not ready")
        try:
            self.backend.apply(proposal, owner, proposal.ttl_seconds)
            if not self.backend.verify(proposal, owner):
                raise RedirectAuthorizationError("DNAT ownership read-back failed")
        except Exception as exc:
            try:
                self.backend.remove(proposal, owner)
            except Exception as rollback_error:
                raise RedirectAuthorizationError(f"DNAT apply failed and rollback failed: {rollback_error}") from exc
            self.watchdog.stop(action_id=proposal.action_id)
            raise
        self._active[proposal.action_id] = (proposal, owner, expires)
        return self._persist(RedirectReceipt(proposal.action_id, "APPLIED", "DNAT", "LAB_EXECUTE", "ACTIVE", datetime.fromtimestamp(expires, timezone.utc).isoformat(), proposal.event_id, owner=owner, rule_table=table, watchdog_status="ARMED"))

    def rollback(self, proposal: RedirectProposal, isolation: IsolationContract) -> RedirectReceipt:
        proposal.validate(isolation)
        item = self._active.get(proposal.action_id)
        if item is None:
            return self._persist(RedirectReceipt(proposal.action_id, "NOOP", "NO_NETWORK_EFFECT", proposal.execution_mode, "ROLLED_BACK", None, proposal.event_id))
        _, owner, _ = item
        self.backend.remove(proposal, owner)
        if self.watchdog is not None:
            self.watchdog.stop(action_id=proposal.action_id)
        self._active.pop(proposal.action_id, None)
        return self._persist(RedirectReceipt(proposal.action_id, "ROLLED_BACK", "DNAT", "LAB_EXECUTE", "ROLLED_BACK", None, proposal.event_id, owner=owner, rule_table=nat_table(owner), watchdog_status="DISARMED"))


class RedirectGateway:
    def __init__(self, *, isolation: IsolationContract, executor: RedirectExecutor | None = None) -> None:
        isolation.validate()
        self.isolation = isolation
        self.executor = executor or SimulatedRedirectExecutor()
        self._receipts: dict[str, RedirectReceipt] = {}

    def submit(self, proposal: RedirectProposal) -> RedirectReceipt:
        proposal.validate(self.isolation)
        prior = self._receipts.get(proposal.action_id)
        if prior is not None:
            return prior
        receipt = self.executor.execute(proposal, self.isolation)
        self._receipts[proposal.action_id] = receipt
        return receipt

    def rollback(self, proposal: RedirectProposal) -> RedirectReceipt:
        proposal.validate(self.isolation)
        receipt = self.executor.rollback(proposal, self.isolation)
        self._receipts[proposal.action_id] = receipt
        return receipt
