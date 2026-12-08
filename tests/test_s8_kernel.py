"""Use the production transport, renderer, read-back and worker with injected subprocess output."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import json
from types import SimpleNamespace

import pytest

from homenet_aiss.executor import s8_kernel as driver, s8_worker as worker
from homenet_aiss.executor.network_actions import ActionError


OWNER = "a" * 32
TOPOLOGY = {
    "links": [{"ifname": "lo"}, {"ifname": "ha-r0", "flags": ["UP"], "linkinfo": {"info_kind": "veth"}}],
    "addresses": [{"ifname": "lo", "addr_info": [{"local": "127.0.0.1", "prefixlen": 8}]},
                  {"ifname": "ha-r0", "addr_info": [{"local": "10.250.42.20", "prefixlen": 29}]}],
    "routes": [], "ipv6_routes": [], "rules": [],
}
APPROVED = worker.Approval("test", OWNER, 1, 42, "boot", "kernel", "nft",
                           driver.sha256(TOPOLOGY), "b"*64, "c"*64, "reviewer", 200, 30)


def installed(ttl):
    table = "hn_aiss_" + OWNER
    pos = {"family": "ip", "table": table}
    return [
        {"table": {"family": "ip", "name": table, "handle": 4}},
        {"chain": {**pos, "name": "input", "handle": 5, "type": "filter", "hook": "input", "prio": 0, "policy": "accept"}},
        {"set": {**pos, "name": "timed_src", "handle": 6, "type": "ipv4_addr", "flags": ["timeout"],
                 "elem": [{"elem": {"val": "10.250.42.10", "timeout": ttl, "expires": ttl-1}}]}},
        {"rule": {**pos, "chain": "input", "handle": 7, "comment": table,
                  "expr": driver.rule_matches() + [{"counter": {"packets": 0, "bytes": 0}}, {"drop": None}]}},
    ]


class Commands:
    def __init__(self):
        self.objects = []
        self.calls = []
        self.failure = None
        self.topology = TOPOLOGY

    def __call__(self, argv, *, stdin, fd):
        assert argv[:3] == ["/usr/bin/nsenter", "--net=/proc/self/fd/9", "--"]
        assert fd == 9
        self.calls.append((argv, stdin))
        command = argv[3:]
        if command == [driver.NFT, "-j", "-a", "-y", "list", "ruleset"]:
            return json.dumps({"nftables": self.objects})
        if command == [driver.NFT, "-f", "-"]:
            if stdin.startswith("create table"):
                self.objects = installed(int(stdin.split(" timeout ")[1].split("s ")[0]))
                if self.failure == "partial":
                    raise TimeoutError("transaction acknowledgement lost")
            elif stdin == "delete table ip handle 4\n":
                if self.failure == "remove":
                    raise OSError("delete failed")
                self.objects = []
            else:
                pytest.fail(stdin)
            return ""
        mapping = {
            ("-j", "-d", "link", "show"): "links",
            ("-j", "-4", "addr", "show"): "addresses",
            ("-j", "-4", "route", "show", "table", "all"): "routes",
            ("-j", "-6", "route", "show", "table", "all"): "ipv6_routes",
            ("-j", "-4", "rule", "show"): "rules",
        }
        if "get" in command:
            assert command == [driver.IP, "-j", "-4", "route", "get", "10.250.42.10", "from", "10.250.42.20"]
            return json.dumps([{"dev": "ha-r0", "dst": "10.250.42.10", "gateway": "10.250.42.17"}])
        assert command[0] == driver.IP
        return json.dumps(self.topology[mapping[tuple(command[1:])]])


@pytest.fixture
def kernel(monkeypatch):
    monkeypatch.setattr(driver, "os", SimpleNamespace(
        fstat=lambda fd: SimpleNamespace(st_ino=42, st_dev=9),
        stat=lambda *args, **kwargs: SimpleNamespace(st_ino=42, st_dev=9),
    ))
    commands = Commands()
    yield driver.Kernel(9, 42, commands), commands
    monkeypatch.undo()


def queued(db):
    with db:
        db.execute("INSERT INTO lease VALUES (1,?,?,?)", (APPROVED.digest, 11, 100))
    worker.submit(db, APPROVED, wall=100, boot=100)


def test_transaction_expiry_and_exact_deletion(kernel, tmp_path):
    active, commands = kernel
    with worker.journal(tmp_path/"journal") as db:
        queued(db)
        worker.tick(db, APPROVED, active, wall=lambda: 101, boot=lambda: 101)
        assert worker.row(db)["state"] == "ACTIVE"
        transaction = next(stdin for _, stdin in commands.calls if stdin)
        assert "hook input priority 0; policy accept" in transaction
        assert 'iifname "ha-r0" ip saddr 10.250.42.10 ip saddr @timed_src ip daddr 10.250.42.20 icmp type echo-request' in transaction
        assert "timeout 23s" in transaction and transaction.count(" drop ") == 1
        commands.objects[2]["set"].pop("elem")
        worker.tick(db, APPROVED, active, wall=lambda: 130, boot=lambda: 130)
        assert worker.row(db)["state"] == "OBJECT_ABSENCE_VERIFIED"
        assert commands.objects == []
        assert "traffic recovery requires independent" in db.execute("SELECT detail FROM events ORDER BY sequence DESC").fetchone()[0]


def test_partial_apply_and_worker_restart_recovery(kernel, tmp_path):
    active, commands = kernel
    path = tmp_path/"journal"
    with worker.journal(path) as db:
        queued(db)
        commands.failure = "partial"
        with pytest.raises(TimeoutError):
            worker.tick(db, APPROVED, active, wall=lambda: 101, boot=lambda: 101)
        assert not commands.objects
        assert db.execute("SELECT count(*) FROM events WHERE state='RECOVERY_FAILED'").fetchone()[0] == 1
        # Recreate the exact durable state seen after a worker dies during commit.
        with db:
            worker.record(db, "INSTALLING")
        commands.objects = installed(23)
    with worker.journal(path) as db:
        worker.recover(db, APPROVED, active)
        assert worker.row(db)["state"] == "OBJECT_ABSENCE_VERIFIED"
        assert not commands.objects


@pytest.mark.parametrize("change", ["handle", "owner", "extra"])
def test_foreign_or_changed_objects_are_never_deleted(kernel, tmp_path, change):
    active, commands = kernel
    with worker.journal(tmp_path/"journal") as db:
        queued(db)
        worker.tick(db, APPROVED, active, wall=lambda: 101, boot=lambda: 101)
        if change == "handle":
            commands.objects[3]["rule"]["handle"] = 9
        elif change == "owner":
            commands.objects[3]["rule"]["comment"] = "foreign"
        else:
            commands.objects.append({"table": {"name": "foreign"}})
        with pytest.raises(ActionError):
            worker.recover(db, APPROVED, active)
        assert worker.row(db)["state"] == "RECOVERY_FAILED"
        assert not any(stdin and stdin.startswith("delete") for _, stdin in commands.calls)


def test_unready_worker_evidence_and_namespace_replacement(kernel, monkeypatch, tmp_path):
    active, commands = kernel
    with worker.journal(tmp_path/"journal") as db:
        with pytest.raises(ActionError, match="worker is not ready"):
            worker.submit(db, APPROVED, wall=100, boot=100)
        with pytest.raises(ActionError, match="evidence"):
            worker.submit(db, replace(APPROVED, timeout_evidence_sha256="0"*64), wall=100, boot=100)
        queued(db)
        monkeypatch.setattr(driver.os, "stat", lambda *args, **kwargs: SimpleNamespace(st_ino=43, st_dev=9))
        with pytest.raises(ActionError, match="changed"):
            worker.tick(db, APPROVED, active, wall=lambda: 101, boot=lambda: 101)
        assert not commands.calls


def test_parallel_submission_allows_one_intent(tmp_path):
    path = tmp_path/"journal"
    with worker.journal(path) as db, db:
        db.execute("INSERT INTO lease VALUES (1,?,?,?)", (APPROVED.digest, 1, 100))

    def submit():
        with worker.journal(path) as db:
            try:
                worker.submit(db, APPROVED, wall=100, boot=100)
            except ActionError:
                return False
            return True

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(lambda _: submit(), range(2))) == [False, True]


def test_topology_mismatch_blocks_worker_start(kernel, tmp_path):
    active, commands = kernel
    commands.topology = {**TOPOLOGY, "routes": [{"dst": "default"}]}
    with worker.journal(tmp_path/"journal") as db:
        with pytest.raises(ActionError, match="default"):
            worker.serve(db, APPROVED, active, pause=lambda _: pytest.fail("worker became ready"))
        assert db.execute("SELECT count(*) FROM lease").fetchone()[0] == 0
        assert not any(stdin for _, stdin in commands.calls)


def test_reviewed_receiver_gateway_route_is_accepted(kernel):
    active, commands = kernel
    commands.topology = {
        **TOPOLOGY,
        "routes": [{
            "dst": "10.250.42.8/29",
            "gateway": "10.250.42.17",
            "dev": "ha-r0",
            "flags": [],
        }],
    }
    assert active.inventory()["routes"] == commands.topology["routes"]


def test_recovery_failure_remains_visible_and_retries(kernel, tmp_path):
    active, commands = kernel
    path = tmp_path/"journal"
    with worker.journal(path) as db:
        queued(db)
        worker.tick(db, APPROVED, active, wall=lambda: 101, boot=lambda: 101)
        commands.failure = "remove"
        with pytest.raises(OSError):
            worker.recover(db, APPROVED, active)
        assert worker.row(db)["state"] == "RECOVERY_FAILED"
    with worker.journal(path) as db:
        commands.failure = None
        worker.recover(db, APPROVED, active)
        assert worker.row(db)["state"] == "OBJECT_ABSENCE_VERIFIED"
        assert not commands.objects


def test_corrupt_journal_and_changed_identity_block_mutation(kernel, tmp_path):
    active, commands = kernel
    path = tmp_path/"journal"
    with worker.journal(path) as db:
        queued(db)
        with pytest.raises(ActionError, match="journal"):
            worker.tick(db, replace(APPROVED, owner="d"*32), active)
    path.write_bytes(b"not sqlite")
    with pytest.raises(worker.sqlite3.DatabaseError):
        with worker.journal(path):
            pytest.fail("corrupt journal opened")
    assert not commands.calls


def test_unapproved_host_prevents_transport(monkeypatch):
    from contextlib import nullcontext

    monkeypatch.setattr(driver, "pinned_receiver", lambda inode: nullcontext(9))
    monkeypatch.setattr(driver, "os", SimpleNamespace(stat=lambda p: SimpleNamespace(st_ino=3)))
    with pytest.raises(ActionError, match="approved host"):
        with driver.receiver(1, 42):
            pytest.fail("entered from wrong host")
