# M1/M2 Stage-A disposable namespace and passive ICMP procedure

**Review state:** `STAGE_A_LIVE_QUALIFIED_BOUNDED_PASSIVE_ONLY`
**Reviewed source baseline:** `a58147a47c1e060f008b1ee59d5b34169ae0662c`
**Scope:** disposable namespace creation, passive ICMP qualification and exact
owned cleanup only. The completed acceptance record is
`docs/capstone/M1_M2_STAGE_A_ACCEPTANCE_20261204.md`; any future run still
requires a fresh action-specific authorization record.

Stage B enforcement (`BLOCK`, `RATE_LIMIT`, nftables/tc), Stage C deception or
redirect (`REDIRECT`, `DNAT`, honeypot listeners), the production worker and
any physical-network operation are out of scope. Historical M1/M2 acceptance
statuses and all prior evidence remain unchanged.

## 1. Preflight and authorization gate

Create a new unique evidence directory, for example
`~/HN-AISS-M1-M2-STAGE-A-20261204-<operator-token>`, with owner-only
permissions. Never reuse a sealed or failed evidence directory. Record:

- exact reviewed Git commit and a clean `git status`;
- UTC time, boot ID, kernel, architecture, Python and capture executable paths,
  versions and SHA-256 hashes;
- ordinary-account `/proc/self/ns/net` inode;
- externally established initial-host inode from the privileged read-only gate
  (this preflight observed `4026531833`, matching ordinary self inode);
- host links, addresses, routes, namespace inventory, processes and nftables
  JSON ruleset (`nft -j -a -y list ruleset`), with command status and hashes;
- absence of `hn-aiss-source`, `hn-aiss-gateway`, `hn-aiss-receiver` and
  `ha-s0`, `ha-gs`, `ha-gr`, `ha-r0`.

The watchdog host digest is the SHA-256 of canonical JSON for the host link
snapshot after removing only those four approved veth names, followed by the
exact IPv4 address and route-table outputs and a canonical nftables JSON
snapshot separated by newline.  In the nftables portion only mutable rule
counter `packets`/`bytes` values are omitted; the counter object and every
table, chain, handle, expression, policy and other configuration field remain
covered. In the link/address portions only known runtime telemetry is omitted:
bridge timer/FDB fields (`gc_timer`, `hello_timer`, `tcn_timer`,
`topology_change_timer`, `topology_change_detected`, `fdb_n_learned`) and DHCP
lease lifetimes (`valid_life_time`, `preferred_life_time`). Interface identity,
flags, addresses, routes and every other configuration field remain covered.
Any other difference is a restoration failure. This prevents normal
host-service telemetry from invalidating the preflight while retaining
fail-closed detection of configuration changes.

The ordinary-account check is not evidence that the process namespace is the
initial host namespace. The privileged PID-1 check and ordinary self check must
both be present and consistent with the signed authorization. If `/proc/1` is
unreadable, nftables inventory is denied, output is malformed, or any approved
identity is unavailable, stop before resource creation.

### Read-only commands requiring explicit approval

These are the only privileged preflight commands in this package. The current
owner-approved read-only run completed at `2026-12-04T04:09:46Z`; repeat them
only when the evidence is stale:

```text
sudo -n /usr/bin/stat -Lc '%i %F %n' /proc/1/ns/net
sudo -n /usr/bin/nft -j -a -y list ruleset
sudo -n /usr/bin/ip -j -d link show
sudo -n /usr/bin/ip -j -4 addr show
sudo -n /usr/bin/ip -j -4 route show table all
sudo -n /usr/bin/ip netns list
```

Do not persist a password or use it as blanket authorization.
Save each command's exact argv, exit code, stdout/stderr and executable hash.

## 2. Approved topology and packet path

The only permitted resources are:

```text
hn-aiss-source   10.250.42.10/29   ha-s0
hn-aiss-gateway  10.250.42.9/29 on ha-gs; 10.250.42.17/29 on ha-gr
hn-aiss-receiver 10.250.42.20/29   ha-r0
```

Veth peers are `ha-s0 ↔ ha-gs` and `ha-gr ↔ ha-r0`. The gateway forwards only
inside its namespace. The source route is `10.250.42.16/29 via 10.250.42.9`;
the receiver route is `10.250.42.8/29 via 10.250.42.17`. No default route,
physical interface, Wi-Fi/WARP path, host route, DNS, VPN, host firewall or
public egress may be added.

The reviewed implementation is `TopologyPlan.commands()` in
`src/homenet_aiss/ingestion/r3_lab.py`. Its exact fixed argv inventory is:

```text
ip netns add hn-aiss-source
ip netns add hn-aiss-gateway
ip netns add hn-aiss-receiver
ip link add ha-s0 type veth peer name ha-gs
ip link add ha-gr type veth peer name ha-r0
ip link set ha-s0 netns hn-aiss-source
ip link set ha-gs netns hn-aiss-gateway
ip link set ha-gr netns hn-aiss-gateway
ip link set ha-r0 netns hn-aiss-receiver
ip -n hn-aiss-source addr add 10.250.42.10/29 dev ha-s0
ip -n hn-aiss-gateway addr add 10.250.42.9/29 dev ha-gs
ip -n hn-aiss-gateway addr add 10.250.42.17/29 dev ha-gr
ip -n hn-aiss-receiver addr add 10.250.42.20/29 dev ha-r0
ip -n hn-aiss-source link set ha-s0 up
ip -n hn-aiss-gateway link set ha-gs up
ip -n hn-aiss-gateway link set ha-gr up
ip -n hn-aiss-receiver link set ha-r0 up
ip netns exec hn-aiss-gateway sysctl -w net.ipv4.ip_forward=1
ip -n hn-aiss-source route add 10.250.42.16/29 via 10.250.42.9
ip -n hn-aiss-receiver route add 10.250.42.8/29 via 10.250.42.17
```

The reviewed argv runner must execute these tuples without `shell=True`,
string interpolation, arbitrary targets or fallback to the host namespace.
Before the first create command, re-check that every namespace and interface
name is absent. Any pre-existing name is an immediate stop; never overwrite it.

## 3. Post-creation identity seal and passive checks

After creation and before traffic, record actual (not planned) values:

- namespace inode and retained descriptor for each namespace;
- interface ifindex, MAC, owner namespace and link state;
- exact IPv4 addresses and routes, including absence of default routes;
- gateway forwarding state, with no host forwarding change;
- empty rulesets in the disposable namespaces;
- capture executable, Python/Scapy/libpcap paths and hashes;
- exact filter `ip and icmp and src host 10.250.42.10 and dst host 10.250.42.20`;
- timestamp origin/precision and kernel-counter capability, using `UNKNOWN`
  rather than zero when unsupported;
- watchdog identity, journal owner token, evidence path and deadline.

Run three bounded benign ICMP checks before capture and record actual packet
identities. The traffic generator executable and hash must be listed in the
signed approval; the current approval does not silently allow an unreviewed
generator. No attack traffic is permitted.

Start the reviewed B5 `LiveSniffer`/qualification session only on receiver
`ha-r0` with the exact filter above. Maximum capture duration is 30 seconds.
Require a readiness record before releasing traffic, then record capture
ordinals, frame digests, observed timestamps, delivered/persisted counts,
application queue drops, kernel drops or `UNKNOWN`, duplicate/gap evidence,
bounded drain state and an immutable manifest. A successful nonblocking read of
zero is not proof of complete capture; incomplete or ambiguous intervals are
`INCONCLUSIVE` and excluded from qualification.

The passive gate can only produce `LIVE_SOURCE_QUALIFIED` when all approved
identity, coverage, timestamp, loss, persistence and cleanup requirements pass.
It cannot qualify the canonical 115-feature path, detector effectiveness,
enforcement or M2.

## 4. Independent watchdog

The Stage-A watchdog is `StageAWatchdog` with the fixed-argv
`IpNamespaceBackend` in `src/homenet_aiss/ingestion/r3_watchdog.py` (source
SHA-256 `9b5643b03b3c1a199177b3679c1c68a2ff06941644dd3c4428121d9e5f3b7ba2`).
It is separate from the controller and can be started as a distinct process
with `StageAWatchdog.spawn()` or the reviewed module command:

```text
sudo -n /usr/bin/python3.14 -m homenet_aiss.ingestion.r3_watchdog --config <signed-config.json>
```

The signed config must contain only the approved host inode, namespace/interface
names, baseline digest, owner token, evidence directory, fixed `/usr/bin/ip`
and `/usr/bin/nft` paths, and a maximum duration no greater than 30 seconds.
The supervisor arms before resource creation, observes actual identities, and:

1. verify the signed authorization and preflight evidence before readiness;
2. observe capture and controller liveness without sharing their in-process
   timer;
3. on expiry, crash or missing heartbeat, stop capture and remove only namespace
   and veth identities recorded by this run;
4. refuse cleanup when ownership or identity is uncertain;
5. verify namespace/interface absence and host-state equality;
6. write watchdog start, deadline, trigger, cleanup result and exit status to
   durable evidence before sealing.

The watchdog refuses cleanup on any host/resource identity mismatch, missing
claim, malformed snapshot or failed restoration. It writes an fsynced JSONL
journal and atomic receipt. An in-process timer, unverified `systemd` unit,
broad `ip netns delete`, or host-wide firewall flush is not an acceptable
substitute.

## 5. Cleanup and host-preservation verification

Stop capture, complete bounded drain, close and hash logs, then verify that
each namespace and veth still matches the post-creation seal. Remove only the
owned resources in reverse dependency order:

```text
ip netns del hn-aiss-receiver
ip netns del hn-aiss-gateway
ip netns del hn-aiss-source
```

If a recorded veth remains after namespace deletion, delete only that exact
owned link by name after identity verification. Never use broad globs or delete
an unrecorded link. On any uncertainty, stop and invoke the reviewed emergency
operator procedure rather than guessing.

After cleanup, repeat the host links, addresses, routes, namespace, process and
nftables snapshots. Compare structurally and byte-for-byte where the command
format is stable; Stage A expects no firewall change at all. Record differences
and classify the run `FAILED` or `INCONCLUSIVE` if equality cannot be
established. Verify the evidence manifest and preserve all failed attempts.

## 6. Evidence layout and fail-closed conditions

The evidence root must contain:

```text
authorization.json
preflight/                 # host identity, nftables and tool snapshots
host-before/               # links, addresses, routes, namespace/process state
topology/                  # argv log, namespace seals, routes and interfaces
capture/                   # B5 JSONL, receipt, raw packet evidence and counters
watchdog/                  # independent supervisor identity and lifecycle
cleanup/                   # owned deletion log and post-cleanup snapshots
host-after/
qualification-status.json
manifest.sha256
```

Stop before creation or mark the interval `INCONCLUSIVE` on any missing or
malformed host identity, nft baseline, pre-existing name, namespace/interface
mismatch, unexpected route or physical interface, filter mismatch, unsupported
timestamp/loss semantics, queue/disk/deadline exhaustion, watchdog failure,
incomplete receipt, uncertain ownership, failed rollback or host-state drift.

The package is ready for human review only. A fresh exact action-specific
approval must name the evidence directory, current package/source commit,
host identity, resource list, command inventory, maximum duration, watchdog,
cleanup and expiry before namespace creation or capture is run.
