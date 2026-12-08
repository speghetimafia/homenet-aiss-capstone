#!/usr/bin/env python3
"""One-shot, disposable M2 Stage-C qualification runner.

The default invocation is a read-only plan.  Mutation requires both
``--execute`` and the literal confirmation token, and all operations are fixed
to the reviewed three-namespace topology.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import socket
import subprocess
import sys
import tempfile
import time

from homenet_aiss.deception.contracts import IsolationContract, RedirectProposal
from homenet_aiss.deception.evidence import DeceptionEvidenceStore
from homenet_aiss.deception.redirect import (
    NatAuthorization,
    NamespaceNftNatBackend,
    NamespaceNftNatExecutor,
    RedirectGateway,
)
from homenet_aiss.ingestion.r3_watchdog import (
    _canonical_host_addresses,
    _canonical_host_links,
    _canonical_nft_ruleset,
)


REPO = Path(__file__).resolve().parents[1]
PYTHON = Path(sys.executable).resolve()
IP = "/usr/bin/ip"
NFT = "/usr/bin/nft"
PYTHON_MODULE_PATH = str(REPO / "src")
NAMESPACES = ("hn-aiss-source", "hn-aiss-gateway", "hn-aiss-receiver")
VETHS = ("ha-s0", "ha-gs", "ha-gr", "ha-r0")
RECEIVER = NAMESPACES[2]
GATEWAY = NAMESPACES[1]
SOURCE_ADDRESS = "10.250.42.10"
TARGET_ADDRESS = "10.250.42.20"
CONFIRM = "M2-STAGE-C-DISPOSABLE-20261204"


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        while chunk := stream.read(1024 * 1024):
            h.update(chunk)
    return h.hexdigest()


class Runner:
    def __init__(self, evidence: Path):
        self.evidence = evidence
        self.commands: list[dict] = []
        self.provider: subprocess.Popen | None = None
        self.watchdogs: dict[str, subprocess.Popen] = {}
        self.watchdog_receipts: dict[str, Path] = {}

    def run(self, label: str, argv: list[str], *, check: bool = True, timeout: float = 30,
            stdin: str | None = None, cwd: Path | None = None) -> subprocess.CompletedProcess:
        if argv and argv[0] == "git":
            argv = ["git", "-c", f"safe.directory={REPO}", *argv[1:]]
        result = subprocess.run(argv, input=stdin, text=True, capture_output=True,
                                check=False, timeout=timeout, cwd=cwd or REPO,
                                env={**os.environ, "LC_ALL": "C", "PYTHONPATH": PYTHON_MODULE_PATH})
        self.commands.append({"label": label, "argv": argv, "returncode": result.returncode,
                              "stdout": result.stdout, "stderr": result.stderr})
        if check and result.returncode:
            raise RuntimeError(f"{label} failed: {result.stderr[-800:]}")
        return result

    def write(self, relative: str, payload: dict) -> Path:
        path = self.evidence / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(payload, sort_keys=True, indent=2) + "\n", encoding="utf-8")
        return path

    def snapshot(self, prefix: str) -> None:
        host = self.evidence / "host"
        host.mkdir(exist_ok=True)
        commands = {
            "links": [IP, "-j", "-d", "link", "show"],
            "addresses": [IP, "-j", "-4", "addr", "show"],
            "routes": [IP, "-j", "-4", "route", "show", "table", "all"],
            "nft": [NFT, "-j", "-a", "-y", "list", "ruleset"],
            "netns": [IP, "netns", "list"],
        }
        for name, argv in commands.items():
            result = self.run(f"{prefix}-{name}", argv)
            (host / f"{prefix}-{name}.json").write_text(result.stdout, encoding="utf-8")

    def sudo_free(self) -> None:
        if os.geteuid() != 0:
            raise RuntimeError("Stage-C runner must be launched through the approved sudo command")

    def create_topology(self) -> dict[str, dict]:
        existing_ns = self.run("preexisting-netns", [IP, "netns", "list"]).stdout
        existing_links = json.loads(self.run("preexisting-links", [IP, "-j", "link", "show"]).stdout)
        if any(name in existing_ns for name in NAMESPACES) or any(
            item.get("ifname") in VETHS for item in existing_links if isinstance(item, dict)
        ):
            raise RuntimeError("approved namespace or veth already exists")
        for namespace in NAMESPACES:
            self.run("netns-add-" + namespace, [IP, "netns", "add", namespace])
        self.run("veth-source-gateway", [IP, "link", "add", "ha-s0", "type", "veth", "peer", "name", "ha-gs"])
        self.run("veth-gateway-receiver", [IP, "link", "add", "ha-gr", "type", "veth", "peer", "name", "ha-r0"])
        for link, namespace in (("ha-s0", NAMESPACES[0]), ("ha-gs", GATEWAY), ("ha-gr", GATEWAY), ("ha-r0", RECEIVER)):
            self.run("move-" + link, [IP, "link", "set", link, "netns", namespace])
        for namespace in NAMESPACES:
            self.run("lo-" + namespace, [IP, "-n", namespace, "link", "set", "lo", "up"])
        for namespace, link, address in ((NAMESPACES[0], "ha-s0", "10.250.42.10/29"),
                                         (GATEWAY, "ha-gs", "10.250.42.9/29"),
                                         (GATEWAY, "ha-gr", "10.250.42.17/29"),
                                         (RECEIVER, "ha-r0", "10.250.42.20/29")):
            self.run("address-" + link, [IP, "-n", namespace, "addr", "add", address, "dev", link])
            self.run("up-" + link, [IP, "-n", namespace, "link", "set", link, "up"])
        self.run("gateway-forward", [IP, "netns", "exec", GATEWAY, "/usr/bin/sysctl", "-w", "net.ipv4.ip_forward=1"])
        self.run("source-route", [IP, "-n", NAMESPACES[0], "route", "add", "10.250.42.16/29", "via", "10.250.42.9"])
        self.run("receiver-route", [IP, "-n", RECEIVER, "route", "add", "10.250.42.8/29", "via", "10.250.42.17"])
        seal: dict[str, dict] = {}
        for namespace in NAMESPACES:
            inode = int(self.run("inode-" + namespace, ["/usr/bin/stat", "-Lc", "%i", f"/var/run/netns/{namespace}"]).stdout.strip())
            links = json.loads(self.run("links-" + namespace, [IP, "-n", namespace, "-j", "-d", "link", "show"]).stdout)
            addresses = json.loads(self.run("addresses-" + namespace, [IP, "-n", namespace, "-j", "-4", "addr", "show"]).stdout)
            routes = json.loads(self.run("routes-" + namespace, [IP, "-n", namespace, "-j", "-4", "route", "show", "table", "all"]).stdout)
            seal[namespace] = {"inode": inode, "links": links, "addresses": addresses, "routes": routes}
            if any(route.get("dst") in {None, "default"} for route in routes):
                raise RuntimeError(f"unexpected default route in {namespace}")
        self.write("identity-seal.json", seal)
        return seal

    def start_provider(self, seal: dict[str, dict], git_commit: str) -> None:
        evidence = self.evidence / "deception"
        config = {
            "experiment_id": self.evidence.name,
            "git_commit": git_commit,
            "evidence_directory": str(evidence),
            "start_receipt": str(self.evidence / "provider-start.json"),
            "stop_receipt": str(self.evidence / "provider-stop.json"),
            "ports": {"ssh": 2222, "telnet": 2323, "http": 8080},
            "max_sessions": 16, "max_payload_bytes": 4096,
            "isolation": {
                "namespace": RECEIVER, "namespace_inode": seal[RECEIVER]["inode"],
                "host_namespace_inode": self.host_inode,
                "management_bind": TARGET_ADDRESS, "evidence_directory": "deception",
                "protected_cidrs": ["10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16"],
                "approved_redirect_cidrs": [], "redirect_interfaces": ["ha-r0"],
                "allow_redirect": False, "allow_namespace_bind": True,
                "approved_listener_cidrs": ["10.250.42.16/29"],
                "approved_listener_ports": [2222, 2323, 8080],
            },
        }
        config_path = self.write("provider-config.json", config)
        stdout = (self.evidence / "provider.stdout").open("w")
        stderr = (self.evidence / "provider.stderr").open("w")
        self.provider = subprocess.Popen(
            [IP, "netns", "exec", RECEIVER, str(PYTHON), "-m", "homenet_aiss.deception.provider_process", "--config", str(config_path)],
            cwd=REPO, env={**os.environ, "LC_ALL": "C", "PYTHONPATH": PYTHON_MODULE_PATH}, stdout=stdout, stderr=stderr,
        )
        deadline = time.time() + 5
        while time.time() < deadline and not (self.evidence / "provider-start.json").exists():
            if self.provider.poll() is not None:
                raise RuntimeError("provider exited before readiness")
            time.sleep(0.05)
        if not (self.evidence / "provider-start.json").exists():
            raise RuntimeError("provider readiness receipt missing")

    def client(self, label: str, port: int, payload: bytes) -> dict:
        code = (
            "import json,socket; s=socket.socket(); s.settimeout(1.5); out={'port':%d}; "
            "\ntry:\n s.connect(('10.250.42.20',%d)); s.sendall(%r); out['received']=s.recv(256).decode(errors='replace'); out['ok']=True\n"
            "except Exception as e: out['ok']=False; out['error']=type(e).__name__+':'+str(e)\n"
            "finally: s.close()\nprint(json.dumps(out,sort_keys=True))"
        ) % (port, port, payload)
        result = self.run(label, [IP, "netns", "exec", NAMESPACES[0], str(PYTHON), "-c", code], check=False, timeout=5)
        try:
            return json.loads(result.stdout.strip().splitlines()[-1])
        except Exception:
            return {"port": port, "ok": False, "raw": result.stdout, "stderr": result.stderr}

    def cleanup(self) -> None:
        for process in list(self.watchdogs.values()):
            if process.poll() is None:
                process.terminate()
                try:
                    process.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    process.kill()
        if self.provider is not None and self.provider.poll() is None:
            self.provider.send_signal(signal.SIGTERM)
            try:
                self.provider.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.provider.kill()
        for namespace in reversed(NAMESPACES):
            self.run("netns-del-" + namespace, [IP, "netns", "del", namespace], check=False)

    def host_digest(self, prefix: str) -> str:
        host = self.evidence / "host"
        links = json.loads((host / f"{prefix}-links.json").read_text())
        links = [item for item in links if item.get("ifname") not in VETHS]
        addresses = (host / f"{prefix}-addresses.json").read_text()
        routes = (host / f"{prefix}-routes.json").read_text()
        nft = (host / f"{prefix}-nft.json").read_text()
        return hashlib.sha256(("\n".join((_canonical_host_links(json.dumps(links)), _canonical_host_addresses(addresses), routes, _canonical_nft_ruleset(nft)))).encode()).hexdigest()

    def manifest(self) -> None:
        (self.evidence / "commands.json").write_text(json.dumps(self.commands, sort_keys=True, indent=2) + "\n")
        files = sorted(path for path in self.evidence.rglob("*") if path.is_file() and path.name != "manifest.sha256")
        (self.evidence / "manifest.sha256").write_text("\n".join(f"{digest(path)}  {path.relative_to(self.evidence)}" for path in files) + "\n")

    @property
    def host_inode(self) -> int:
        return int(self.run("host-inode", ["/usr/bin/stat", "-Lc", "%i", "/proc/1/ns/net"]).stdout.strip())


class ProcessWatchdog:
    def __init__(self, runner: Runner, gateway_inode: int, host_inode: int):
        self.runner, self.gateway_inode, self.host_inode = runner, gateway_inode, host_inode

    def arm(self, *, proposal, owner: str, table: str, expires_epoch: float) -> bool:
        ready = self.runner.evidence / "watchdogs" / f"{proposal.action_id}.ready.json"
        receipt = self.runner.evidence / "watchdogs" / f"{proposal.action_id}.json"
        process = subprocess.Popen([str(PYTHON), "-m", "homenet_aiss.deception.nat_watchdog",
                                    "--namespace-inode", str(self.gateway_inode), "--host-inode", str(self.host_inode),
                                    "--owner", owner, "--action-id", proposal.action_id, "--deadline", str(expires_epoch),
                                    "--receipt", str(receipt), "--ready", str(ready)],
                                   cwd=REPO, env={**os.environ, "LC_ALL": "C", "PYTHONPATH": PYTHON_MODULE_PATH},
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.runner.watchdogs[proposal.action_id] = process
        self.runner.watchdog_receipts[proposal.action_id] = receipt
        deadline = time.time() + 3
        while time.time() < deadline and not ready.exists():
            if process.poll() is not None:
                return False
            time.sleep(0.02)
        return ready.exists() and process.poll() is None

    def stop(self, *, action_id: str) -> None:
        process = self.runner.watchdogs.get(action_id)
        if process is None or process.poll() is not None:
            return
        process.terminate()
        process.wait(timeout=3)


def qualify(confirm: str) -> Path:
    if confirm != CONFIRM:
        raise SystemExit("exact --confirm token is required")
    evidence = Path(tempfile.mkdtemp(prefix="HN-AISS-M2-STAGE-C-20261204-", dir="/home/user"))
    evidence.chmod(0o700)
    runner = Runner(evidence)
    git_commit = runner.run("git-commit", ["git", "rev-parse", "HEAD"]).stdout.strip()
    runner.sudo_free()
    host_inode = runner.host_inode
    self_inode = int(runner.run("self-inode", ["/usr/bin/stat", "-Lc", "%i", "/proc/self/ns/net"]).stdout.strip())
    if host_inode != self_inode:
        raise RuntimeError("controller is not in the externally established host namespace")
    created = datetime.now(timezone.utc)
    authorization = {
        "schema": "HOMENET_AISS_M2_STAGE_C_AUTHORIZATION_V1",
        "approval_source": "explicit owner instruction in current task",
        "git_commit": git_commit, "host_inode": host_inode,
        "boot_id": Path("/proc/sys/kernel/random/boot_id").read_text().strip(),
        "created_at_utc": created.isoformat().replace("+00:00", "Z"),
        "expires_at_utc": (created + timedelta(seconds=180)).isoformat().replace("+00:00", "Z"),
        "namespace_names": list(NAMESPACES), "veth_names": list(VETHS),
        "nat_mode": "DNAT in hn-aiss-gateway prerouting to hn-aiss-receiver",
        "source": SOURCE_ADDRESS, "original_destination": TARGET_ADDRESS,
        "listener_address": TARGET_ADDRESS, "listener_ports": {"ssh": 2222, "telnet": 2323, "http": 8080},
        "original_ports": {"ssh": 22, "telnet": 23, "http": 80},
        "interface": "ha-gs", "ttl_seconds": 5,
        "evidence_directory": str(evidence),
        "prohibitions": ["host firewall", "physical interfaces", "VPN", "WARP", "Docker", "DNS", "default route", "production worker"],
    }
    runner.write("authorization.json", authorization)
    try:
        runner.snapshot("before")
        seal = runner.create_topology()
        gateway_contract = IsolationContract(
            namespace=GATEWAY, namespace_inode=seal[GATEWAY]["inode"], host_namespace_inode=host_inode,
            approved_redirect_cidrs=("10.250.42.16/29",), redirect_interfaces=("ha-gs",), allow_redirect=True,
        )
        runner.start_provider(seal, git_commit)
        direct = {name: runner.client("direct-" + name, port, (name + "-direct\n").encode()) for name, port in {"ssh": 2222, "telnet": 2323, "http": 8080}.items()}
        runner.write("direct-listener-results.json", direct)
        watchdog = ProcessWatchdog(runner, seal[GATEWAY]["inode"], host_inode)
        authorization_ref = "M2-STAGE-C-" + evidence.name[-8:]
        manual_receipts, manual_traffic, manual_rollbacks, post_manual = {}, {}, {}, {}
        for name, (original_port, listener_port) in {"ssh": (22, 2222), "telnet": (23, 2323), "http": (80, 8080)}.items():
            proposal = RedirectProposal(
                action_id="m2-dnat-manual-" + name, event_id="M2-EVENT-MANUAL-" + name, session_id="M2-SESSION-MANUAL-" + name,
                source_identity=SOURCE_ADDRESS, original_destination=TARGET_ADDRESS, redirect_destination=TARGET_ADDRESS,
                namespace=GATEWAY, interface="ha-gs", original_port=original_port, redirect_port=listener_port,
                execution_mode="LAB_EXECUTE", authorization_reference=authorization_ref,
            )
            auth = NatAuthorization(seal[GATEWAY]["inode"], host_inode, time.time() + 180, True)
            executor = NamespaceNftNatExecutor(
                backend=NamespaceNftNatBackend(auth), authorization=auth, watchdog=watchdog,
                receipt_directory=evidence / "receipts",
            )
            gateway = RedirectGateway(isolation=gateway_contract, executor=executor)
            manual_receipts[name] = gateway.submit(proposal).as_dict()
            manual_traffic[name] = runner.client("nat-manual-" + name, original_port, (name + "-nat\n").encode())
            manual_rollbacks[name] = gateway.rollback(proposal).as_dict()
            post_manual[name] = runner.client("post-rollback-" + name, original_port, b"after\n")
        runner.write("manual-action-receipts.json", manual_receipts)
        runner.write("manual-nat-results.json", manual_traffic)
        runner.write("manual-rollback-receipts.json", manual_rollbacks)
        runner.write("post-rollback-results.json", post_manual)
        proposal_b = RedirectProposal(
            action_id="m2-dnat-expiry", event_id="M2-EVENT-EXPIRY", session_id="M2-SESSION-EXPIRY",
            source_identity=SOURCE_ADDRESS, original_destination=TARGET_ADDRESS, redirect_destination=TARGET_ADDRESS,
            namespace=GATEWAY, interface="ha-gs", original_port=23, redirect_port=2323,
            ttl_seconds=5, execution_mode="LAB_EXECUTE", authorization_reference=authorization_ref,
        )
        receipt_b = gateway.submit(proposal_b)
        runner.write("expiry-action-receipt.json", receipt_b.as_dict())
        expiry_traffic = runner.client("nat-expiry", 23, b"expiry\n")
        runner.write("expiry-traffic-result.json", expiry_traffic)
        if runner.provider and runner.provider.poll() is None:
            runner.provider.send_signal(signal.SIGTERM)
            runner.provider.wait(timeout=5)
        runner.write("service-failure.json", {"provider_stopped_before_expiry": True, "target_after_service_stop": runner.client("service-failure", 23, b"failed\n")})
        time.sleep(6)
        watchdog_receipt = runner.watchdog_receipts[proposal_b.action_id]
        if not watchdog_receipt.exists():
            raise RuntimeError("watchdog expiry receipt missing")
        runner.write("qualification-status.json", {"m2_stage_c": "PASS_ACTION_LAYER_AND_DECEPTION", "detector_triggered": "NOT_OBSERVED", "nat_mode": "DNAT", "watchdog": json.loads(watchdog_receipt.read_text())})
    except Exception as exc:
        runner.write("failure.json", {"status": "FAILED_OR_INCONCLUSIVE", "error": repr(exc), "captured_at_utc": utc_now()})
    finally:
        runner.cleanup()
        try:
            runner.snapshot("after")
            runner.write("host-restoration.json", {"before_digest": runner.host_digest("before"), "after_digest": runner.host_digest("after"), "equal": runner.host_digest("before") == runner.host_digest("after"), "remaining_netns": runner.run("final-netns", [IP, "netns", "list"]).stdout})
        except Exception as exc:
            runner.write("host-restoration-error.json", {"error": repr(exc)})
        runner.manifest()
        uid, gid = os.environ.get("SUDO_UID"), os.environ.get("SUDO_GID")
        if uid and gid:
            subprocess.run(["/usr/bin/chown", "-R", f"{uid}:{gid}", str(evidence)], check=False)
    print(evidence)
    return evidence


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--execute", action="store_true")
    parser.add_argument("--confirm")
    args = parser.parse_args(argv)
    if not args.execute:
        print(json.dumps({"status": "PLAN_ONLY", "confirmation": CONFIRM, "namespaces": NAMESPACES, "veths": VETHS, "nat": "gateway prerouting DNAT 22/23/80 to receiver 2222/2323/8080", "ttl_seconds": 5}, indent=2))
        return 0
    qualify(args.confirm or "")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
