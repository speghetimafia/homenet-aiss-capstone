# LIVE_OPERATIONAL_V1 disposable qualification package

This is a review package only. It was not executed. It does not authorize raw
capture, namespace creation, traffic generation, nftables, or S8 activation.

## Candidate topology (requires independent approval)

| Role | Candidate identity | Required proof |
| --- | --- | --- |
| source workload | owned sender namespace/process | namespace inode, owner record |
| gateway/observer | owned laptop namespace | externally pinned namespace inode |
| receiver | `hn-aiss-receiver` / `ha-r0` | inode and interface identity |
| source IPv4 | `10.250.42.10` | read-only address snapshot |
| receiver IPv4 | `10.250.42.20` | read-only address snapshot |
| traffic | IPv4 ICMP echo-request only | generator command and packet filter |

These values are carried forward from the reviewed R3/S8 lab design and are
not assumed to exist on this checkout. Any mismatch is an immediate stop.

## Read-only preflight inventory

The operator must record command paths, versions, hashes, and exit status before
creating any namespace or opening a capture socket:

```bash
uname -a
id -u; id -g; id
command -v ip; ip -V
command -v nft; nft --version
command -v tcpdump; tcpdump --version | head -1
python --version
readlink /proc/self/ns/net
ip -br link
ip -br addr
ip netns list
```

The approved observer process must verify its own namespace inode and the
externally pinned host identity without assuming `/proc/1` is host PID 1. The
source/receiver namespace inode, interface MAC, IPv4 address, and route must be
captured into a signed preflight record. The host ruleset snapshot must be
saved before and after and compared byte-for-byte except for explicitly
documented dynamic counters.

## Capture-source contract

* candidate source: the reviewed B5 `LiveSniffer` callback path;
* BPF filter: `ip and icmp and src host 10.250.42.10 and dst host 10.250.42.20`;
* maximum duration: 30 seconds until a separate review changes it;
* queue: bounded, with application drops recorded separately;
* timestamp: must be proven to be capture-time with precision and origin;
* kernel loss: explicit counter or `UNKNOWN`;
* process: pinned executable, loaded library hashes, and immutable receipt;
* stop: finite socket deadline, bounded drain, durable seal, and explicit
  inconclusive status when completeness cannot be established.

The current operational extractor labels B5 timestamps
`B5_APPLICATION_OBSERVATION_UTC`; therefore it is not yet a qualified source.

## Allowed workload and measurements

Only an operator-approved sender may issue bounded ICMP echo requests. Record
baseline, during, and after connectivity checks (three successful checks per
phase), packet counts, duplicate/ordinal gaps, timestamps, application queue
drops, kernel loss, and host namespace/firewall snapshots. No attack traffic or
held-out research data may be generated or used for threshold tuning.

## Failure-stop criteria

Stop immediately on namespace/interface/address mismatch, unknown ownership,
unsupported timestamp or kernel-counter semantics, process deadline expiry,
queue overflow, incomplete finalization, host ruleset change, watchdog loss,
foreign firewall object, unexpected route, or any uncertainty about rollback.

## External watchdog and recovery design

The watchdog must be a separately supervised process with a durable action/run
ID and absolute expiry. It must verify namespace inode and ownership before any
operation, record failed recovery instead of claiming success, and remove only
objects carrying the approved action owner. Controller termination must be
tested with `SIGKILL`; expiry and emergency rollback must be verified from a
fresh process. No in-process timer alone is sufficient.

## Authorization record template

The approving operator must fill a new immutable record containing: experiment
ID, commit SHA, executable/library hashes, namespace/interface/inode inventory,
source/destination/filter, maximum TTL, watchdog identity, authorized action
class, rollback command, host snapshots, connectivity checks, evidence path,
and explicit `R3_AUTHORIZED=true`. Without that record the result is
`BLOCKED_NOT_AUTHORIZED`.

The repository contains the unapproved placeholder
`research/gates/live-operational-v1-r3-authorization-template.json`. It has no
operator, inode, binary hash, watchdog, evidence directory, or approval time;
it cannot authorize execution.

## Two-stage authorization and disposable topology

Authorization is split at the point where resource identities become
observable. A pre-creation approval authorizes only the exact resource names
and argv tuples needed to create the disposable lab. It contains the current
commit SHA, `hn-aiss-source`, `hn-aiss-gateway`, `hn-aiss-receiver`, the four
veth names `ha-s0`, `ha-gs`, `ha-gr`, `ha-r0`, private `/29` ranges, a
30-second maximum, host-baseline hash, rollback text, operator identity, and
expiry. `TopologyPlan.commands()` is the canonical no-shell command inventory:
it contains no host default route, physical NIC, firewall, VPN, DNS, or host
routing operation. The source-side gateway is `10.250.42.9/29` (same subnet
as `10.250.42.10`); the receiver-side gateway is `10.250.42.17/29`.
Forwarding is enabled only inside the approved gateway namespace.

The pre-creation record is validated before resource creation. After creation,
the operator must independently record the externally pinned host namespace
inode, actual namespace inodes, interface ifindexes/MACs, addresses, routes,
executable and loaded capture-library
hashes, exact BPF filter, evidence directory, and independent cleanup/watchdog
identities in a post-creation identity seal. The seal digest must match the
pre-creation digest. A capture runner refuses to proceed when the seal is
absent, expired, mismatched, incomplete, or outside the approved scope. There
is no fallback to `/proc/1`, the host namespace, or a guessed inode.

The rootless implementation is `ingestion.r3_authorization`,
`ingestion.r3_lab`, and `ingestion.r3_stage_a`. The topology controller accepts
only an injected backend in tests; no privileged backend is provided or
invoked by this increment. `StageARunner` wires B5 callbacks to immutable R3
evidence and the existing operational runtime, while timestamp and kernel-loss
capabilities remain `UNKNOWN` until the actual operator host proves them. Such
evidence is `INCONCLUSIVE`, never success.

## Exact operator execution sequence (not executed here)

1. Run the read-only inventory above and hash the complete baseline; stop if
   host identity, tool path, or baseline cannot be established.
2. Fill and immutably seal the pre-creation approval against the exact commit.
   Verify command tuples byte-for-byte with `TopologyPlan.commands()` and
   obtain explicit approval before creating anything.
3. Execute only those approved `ip` argv tuples through a separately reviewed
   privilege boundary. Do not use shell strings. Record every exit status.
4. Re-run read-only inspection inside each owned namespace. Record actual
   inode/interface/MAC/IP/route values and executable/library hashes into the
   post-creation seal. Abort and remove only owned resources on any mismatch.
5. Verify the seal, watchdog identity, cleanup identity, evidence directory,
   interface and exact ICMP BPF filter in a fresh process. Only then start
   `StageARunner` for at most 30 seconds; actions remain simulated.
6. At expiry, verify bounded drain, durable evidence, API/dashboard records,
   and that unsupported timestamp or kernel counters make the result
   `INCONCLUSIVE`.
7. From a fresh process execute reviewed reverse-order cleanup. Compare
   namespace, route, link and host firewall snapshots byte-for-byte and stop
   on any unexpected change. Preserve all logs, including failed attempts.

No command in this sequence has been executed by this increment; completed
operator approval is still required.
