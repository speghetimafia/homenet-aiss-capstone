"""Receiver-only nftables transport and owned object verification."""
from __future__ import annotations

from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

from .network_actions import ActionError, DESTINATION, INTERFACE, SOURCE
from .s8_1 import pinned_receiver

NFT = "/usr/bin/nft"
IP = "/usr/bin/ip"
COMMAND_TIMEOUT = 3
PREFIX = "hn_aiss_"
OWNER = re.compile(r"[0-9a-f]{32}\Z")
MAX_TTL = 30


def sha256(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def run(argv, *, stdin=None, fd=None):
    result = subprocess.run(
        argv, input=stdin, text=True, encoding="utf-8", capture_output=True,
        timeout=COMMAND_TIMEOUT, check=True, pass_fds=() if fd is None else (fd,),
        env={"PATH": "/usr/bin", "LC_ALL": "C"},
    )
    return result.stdout


@contextmanager
def receiver(host_inode, receiver_inode, runner=run):
    with pinned_receiver(receiver_inode) as fd:
        if os.stat("/proc/self/ns/net").st_ino != host_inode or host_inode == receiver_inode:
            raise ActionError("controller is outside the independently approved host namespace")
        yield Kernel(fd, receiver_inode, runner)


class Kernel:
    def __init__(self, fd, inode, runner=run):
        self.fd = fd
        self.inode = inode
        self.runner = runner

    def _invoke(self, argv, stdin=None):
        pinned = os.fstat(self.fd)
        if pinned.st_ino != self.inode:
            raise ActionError("pinned namespace descriptor changed")
        named = os.stat("/run/netns/hn-aiss-receiver", follow_symlinks=False)
        if (named.st_dev, named.st_ino) != (pinned.st_dev, self.inode):
            raise ActionError("named receiver namespace changed")
        return self.runner(
            ["/usr/bin/nsenter", f"--net=/proc/self/fd/{self.fd}", "--", *argv],
            stdin=stdin, fd=self.fd,
        )

    def inventory(self):
        topology = {}
        for name, argv in (
            ("links", ["-j", "-d", "link", "show"]),
            ("addresses", ["-j", "-4", "addr", "show"]),
            ("routes", ["-j", "-4", "route", "show", "table", "all"]),
            ("ipv6_routes", ["-j", "-6", "route", "show", "table", "all"]),
            ("rules", ["-j", "-4", "rule", "show"]),
        ):
            topology[name] = json.loads(self._invoke([IP, *argv]))
        links = {item["ifname"]: item for item in topology["links"]}
        if (set(links) != {"lo", INTERFACE}
                or links[INTERFACE].get("linkinfo", {}).get("info_kind") != "veth"
                or "UP" not in links[INTERFACE].get("flags", [])
                or links[INTERFACE].get("master")):
            raise ActionError("unexpected receiver link topology")
        addresses = [(item["ifname"], addr["local"], addr["prefixlen"])
                     for item in topology["addresses"] for addr in item["addr_info"]]
        # The reviewed disposable R3 topology uses the receiver's isolated
        # /29 segment (10.250.42.16/29), not a host-wide /24.
        if set(addresses) != {("lo", "127.0.0.1", 8), (INTERFACE, DESTINATION, 29)}:
            raise ActionError("unexpected receiver IPv4 addresses")
        for route in topology["routes"] + topology["ipv6_routes"]:
            if route.get("dst") in (None, "default") or "nexthops" in route:
                raise ActionError("unexpected default or multipath route")
            # The reviewed disposable source→gateway→receiver topology needs
            # exactly one receiver route back to the source segment.  Permit
            # that route only; never generalize this to arbitrary gateways.
            if "gateway" in route and route != {
                "dst": "10.250.42.8/29",
                "gateway": "10.250.42.17",
                "dev": INTERFACE,
                "flags": [],
            }:
                raise ActionError("unexpected receiver gateway route")
        peer = json.loads(self._invoke([IP, "-j", "-4", "route", "get", SOURCE, "from", DESTINATION]))
        if (len(peer) != 1 or peer[0].get("dev") != INTERFACE
                or peer[0].get("dst") != SOURCE
                or peer[0].get("gateway") != "10.250.42.17"):
            raise ActionError("unexpected route to approved sender")
        return topology

    def objects(self):
        output = json.loads(self._invoke([NFT, "-j", "-a", "-y", "list", "ruleset"]))
        if set(output) != {"nftables"} or not isinstance(output["nftables"], list):
            raise ActionError("unexpected nftables inventory")
        objects = []
        for item in output["nftables"]:
            if not isinstance(item, dict) or len(item) != 1:
                raise ActionError("unexpected nftables object")
            kind, obj = next(iter(item.items()))
            if not isinstance(obj, dict):
                raise ActionError("unexpected nftables object body")
            if kind != "metainfo":
                objects.append((kind, obj))
        return objects

    def baseline(self):
        return sha256(self.objects())

    def install(self, owner, ttl):
        if self.objects():
            raise ActionError("receiver ruleset must match the approved empty baseline")
        self._invoke([NFT, "-f", "-"], transaction(owner, ttl))
        return self.owned_handle(owner, active_ttl=ttl)

    def owned_handle(self, owner, active_ttl=None):
        table = table_name(owner)
        objects = self.objects()
        if not objects:
            if active_ttl is not None:
                raise ActionError("installed rule missing")
            return None
        if sorted(kind for kind, _ in objects) != ["chain", "rule", "set", "table"]:
            raise ActionError("unexpected receiver ruleset contents")
        items = dict(objects)
        expected = {
            "table": {"family": "ip", "name": table},
            "chain": {"family": "ip", "table": table, "name": "input",
                      "type": "filter", "hook": "input", "prio": 0, "policy": "accept"},
            "set": {"family": "ip", "table": table, "name": "timed_src",
                    "type": "ipv4_addr", "flags": ["timeout"]},
            "rule": {"family": "ip", "table": table, "chain": "input",
                     "comment": PREFIX + owner},
        }
        handle = items["table"].get("handle")
        for kind, obj in items.items():
            if type(obj.get("handle")) is not int or obj["handle"] <= 0:
                raise ActionError("missing or invalid nft handle")
            ignored = {"handle"} | ({"elem"} if kind == "set" else {"expr"} if kind == "rule" else set())
            if {k: v for k, v in obj.items() if k not in ignored} != expected[kind]:
                raise ActionError("foreign or unexpected nft object")
        elements = items["set"].get("elem", [])
        if elements:
            if not isinstance(elements, list) or len(elements) != 1 or set(elements[0]) != {"elem"}:
                raise ActionError("unexpected timeout set elements")
            elem = elements[0]["elem"]
            if (set(elem) != {"val", "timeout", "expires"} or elem["val"] != SOURCE
                    or type(elem["timeout"]) is not int or type(elem["expires"]) is not int
                    or not 0 <= elem["expires"] <= elem["timeout"] <= MAX_TTL
                    or (active_ttl is not None and (elem["timeout"] != active_ttl or elem["expires"] <= 0))):
                raise ActionError("foreign or invalid timed element")
        elif active_ttl is not None:
            raise ActionError("active timed element missing")
        expressions = items["rule"].get("expr")
        if not isinstance(expressions, list) or len(expressions) != 7:
            raise ActionError("unexpected rule expressions")
        counter = expressions[5].get("counter") if isinstance(expressions[5], dict) else None
        matches = expressions[:5]
        expected_matches = rule_matches()
        # libnftables can render an implicit lookup as "in" and ICMP symbols by name.
        lookup = {"match": {**expected_matches[2]["match"], "op": "in"}}
        echo = {"match": {**expected_matches[4]["match"], "right": "echo-request"}}
        if matches[2] == lookup:
            matches[2] = expected_matches[2]
        if matches[4] == echo:
            matches[4] = expected_matches[4]
        if (matches != expected_matches or expressions[6] != {"drop": None}
                or set(expressions[5]) != {"counter"} or not isinstance(counter, dict)
                or set(counter) != {"packets", "bytes"}
                or any(type(v) is not int or v < 0 for v in counter.values())):
            raise ActionError("unexpected containment match or verdict")
        return handle, items["rule"]["handle"]

    def remove(self, owner, expected_handle=None):
        handles = self.owned_handle(owner)
        if handles is None:
            return
        if expected_handle is not None and handles != tuple(expected_handle):
            raise ActionError("owned object handles changed")
        self._invoke([NFT, "-f", "-"], f"delete table ip handle {handles[0]}\n")
        if self.objects():
            raise ActionError("receiver ruleset did not return to the empty baseline")


def table_name(owner):
    if not isinstance(owner, str) or not OWNER.fullmatch(owner):
        raise ActionError("invalid action owner")
    return PREFIX + owner


def transaction(owner, ttl):
    table = table_name(owner)
    if type(ttl) is not int or not 1 <= ttl <= MAX_TTL:
        raise ActionError("invalid timed-set lifetime")
    return (
        f"create table ip {table}\n"
        f"add chain ip {table} input {{ type filter hook input priority 0; policy accept; }}\n"
        f"add set ip {table} timed_src {{ type ipv4_addr; flags timeout; }}\n"
        f"create element ip {table} timed_src {{ {SOURCE} timeout {ttl}s }}\n"
        f'add rule ip {table} input iifname "{INTERFACE}" ip saddr {SOURCE} ip saddr @timed_src '
        f'ip daddr {DESTINATION} icmp type echo-request counter drop comment "{PREFIX}{owner}"\n'
    )


def rule_matches():
    def match(left, right):
        return {"match": {"op": "==", "left": left, "right": right}}

    def payload(proto, field):
        return {"payload": {"protocol": proto, "field": field}}

    return [
        match({"meta": {"key": "iifname"}}, INTERFACE),
        match(payload("ip", "saddr"), SOURCE),
        match(payload("ip", "saddr"), "@timed_src"),
        match(payload("ip", "daddr"), DESTINATION),
        match(payload("icmp", "type"), 8),
    ]
