# M1 + M2 Stage-B authorization template (Stage-A precreation slice)

**Status: `STAGE_A_PREPARED_NOT_APPROVED`.** This is an operator-review
package, not permission to create namespaces, capture packets, install
nftables rules or redirect traffic. The current Codex increment executed only
the documented owner-authorized read-only probes; no privileged mutation was
run. Stage B enforcement and Stage C deception /
redirect are explicitly outside this package.

The historical Stage-A template remains unchanged as a reusable precreation
contract. The separately authorized M1 action-layer qualification executed at
commit `887a70472c8ad8d6355b9a6789a36009db4871a` is recorded in
[`M1_M2_FINAL_STAGE_BC_QUALIFICATION_20261204.md`](M1_M2_FINAL_STAGE_BC_QUALIFICATION_20261204.md);
it does not authorize detector-triggered actions or M2 redirect.

Read-only preflight completed at `2026-12-04T04:09:46Z` under the owner-approved
read-only gate. It is recorded in
[`M1_M2_STAGE_B_READ_ONLY_PREFLIGHT.md`](M1_M2_STAGE_B_READ_ONLY_PREFLIGHT.md)
and the immutable operator evidence directory
`/home/user/HN-AISS-M1-M2-STAGE-A-20261204-fg06TR/`.
The exact Stage-A command, verification, watchdog, cleanup and evidence
procedure is [`M1_M2_STAGE_A_PASSIVE_PROCEDURE.md`](M1_M2_STAGE_A_PASSIVE_PROCEDURE.md).

## Pre-creation approval

The operator must fill and sign every value below before resource creation.

| Field | Required value |
|---|---|
| Qualification source commit (reviewed implementation) | `474be1a0773c613d8d742c699dbccb457cdbfa00` |
| Package revision | Documentation-only refresh after the watchdog implementation; approval must bind the exact package HEAD and the reviewed implementation commit above |
| Host identity | Ordinary `/proc/self/ns/net` inode `4026531833`; privileged `/proc/1/ns/net` inode independently observed as `4026531833`; boot ID `1239d9ff-3e32-404d-8d4a-e45aa9429d4f` |
| Host nftables baseline | Privileged JSON snapshot succeeded: 176 entries; raw snapshot SHA-256 `bda2ff29e637f6a895e88ed019bfd165da53d1ad84cf4891c9ca04883363a284`; canonical host baseline SHA-256 `85be6df1db76d1f96501fbe1a29afe6c89b9b1a825d9a4394f5a03543577ec14` (only approved `ha-s0`, `ha-gs`, `ha-gr`, `ha-r0` are excluded while setup is in progress) |
| Namespaces | `hn-aiss-source`, `hn-aiss-gateway`, `hn-aiss-receiver` only |
| Veths | `ha-s0`, `ha-gs`, `ha-gr`, `ha-r0` only |
| Address segments | `10.250.42.0/29`, `10.250.42.8/29`, `10.250.42.16/29` only |
| Endpoints | source `10.250.42.10`, gateway `10.250.42.9`/`10.250.42.17`, receiver `10.250.42.20` |
| Capture scope | Receiver `ha-r0`; ICMP-only filter `ip and icmp and src host 10.250.42.10 and dst host 10.250.42.20` |
| Permitted actions | **Stage A only:** create/read/rollback only the three disposable namespaces and four veths, passive ICMP observation on receiver `ha-r0`, and no enforcement. No nftables/tc changes, S8 worker, BLOCK, RATE_LIMIT, REDIRECT, DNAT, deception listener, public service, or production worker. Stage B and M2 require separate packages. |
| Maximum duration | 30 seconds, with action TTL no greater than the approved value and no more than 30 seconds |
| Watchdog | `StageAWatchdog` / `IpNamespaceBackend`, source `src/homenet_aiss/ingestion/r3_watchdog.py`, SHA-256 `dbf36759d0962eb79bdaf6e6175ab364647fc9797bfdb4c0f19b5519160c22f9`; separate process via `StageAWatchdog.spawn()` or `python -m homenet_aiss.ingestion.r3_watchdog --config <signed-config>`; deadline <=30s |
| Evidence root | `/home/user/HN-AISS-M1-M2-STAGE-A-20261204-fg06TR/`; never reuse or modify sealed Stage-A/Stage-B evidence |
| Host baseline | Read-only links, routes, addresses, ruleset, firewall and process snapshots |
| Stop conditions | Any identity, ownership, route, filter, watchdog, journal, timeout or cleanup uncertainty |
| Proposed approval expiry | `2026-12-04T04:45:19Z` (30 minutes after this package refresh); regenerate if approval occurs later or the reviewed source/package changes |
| Approval | Named operator, reviewer, approval timestamp and expiry are still **PENDING** |

The read-only preflight observed `/usr/bin/ip` (iproute2 7.3.0, SHA-256
`5a248dfb0f519ef09d637ce9aee20f1235209982e20ca5a95770f36237eaa5de`),
`/usr/bin/nft` 1.1.7 (SHA-256
`6888b11c43cb8b6700a210d4fc8341e11a3abfc057ac6c8adbd3d485d51df5a2`),
`/usr/bin/tcpdump` 4.99.7/libpcap 1.11.0 (SHA-256
`fa55684867833af00470e439920c0bf6b5981a8019a7daa0e24cbeaa7af503df`) and
`/usr/bin/python3.14` 3.14.10 (SHA-256
`2f02aa4f93265e0ad19d8ffaaef9703d515921c14474a451b8e2d83c583ca233`).
The first non-interactive probe was denied; the owner-authorized read-only
retry succeeded with zero state mutation. No approved namespace or `ha-*`
interface existed at the time of the snapshot.

### Narrow privileged read-only gate (completed; repeat if stale)

The ordinary account could not establish the initial-host identity or read the
host nftables ruleset. The owner-authorized retry ran these exact commands and
saved stdout, stderr, exit status, command path and executable hash in the
evidence directory above. Repeat the gate if the evidence is stale:

```text
sudo -n /usr/bin/stat -Lc '%i %F %n' /proc/1/ns/net
sudo -n /usr/bin/nft -j -a -y list ruleset
sudo -n /usr/bin/ip -j -d link show
sudo -n /usr/bin/ip -j -4 addr show
sudo -n /usr/bin/ip -j -4 route show table all
sudo -n /usr/bin/ip netns list
```

Do not persist a password or treat it as standing authorization. A missing
permission, malformed output, command error, or mismatch between the externally
read PID-1 inode and the approved host identity is a fail-closed stop. The ordinary-account
`/proc/self/ns/net` observation remains required and is not replaced by the
privileged check. No command above creates namespaces, changes links, changes
routes, changes nftables, or opens a capture socket.

The final package revision is documentation-only relative to the reviewed
implementation commit above. The operator must regenerate and re-sign the
package if the source or current HEAD changes before approval.

## Post-creation identity seal

Before any listener, capture socket, NAT/redirect or enforcement action, record
actual values rather than copying the plan:

- namespace inodes and retained descriptor identities;
- veth ifindexes, names, MACs and owning namespace;
- exact IPv4 addresses and routes in every namespace;
- empty receiver ruleset and host firewall snapshot;
- executable and loaded-library hashes for capture, provider and watchdog;
- exact BPF filter, socket timestamp mode and counter capability;
- journal/owner token, action ID, absolute expiry and rollback identity;
- evidence directory and manifest hash.

The seal must fail closed if `/proc/self/ns/net`, the externally established
host identity, or any post-creation namespace identity is missing, malformed or
equal to the wrong namespace. There is no host-namespace fallback.

## Honeypot and redirect resolution

The current loopback provider is **not** a Stage-B listener: a socket on
`127.0.0.1` in the controller namespace cannot receive traffic arriving on
`ha-r0` for `10.250.42.20`. M2 therefore requires either a provider running in
the receiver/deception namespace and binding its approved namespace-local
address, or a separately approved deception namespace plus a DNAT path. A
`redirect` rule is only appropriate when the service is local to the NAT
namespace; it is not a substitute for cross-namespace DNAT. No M2 redirect
operation is included in the current approval proposal.

## Stage-A bounded procedure

Follow [`M1_M2_STAGE_A_PASSIVE_PROCEDURE.md`](M1_M2_STAGE_A_PASSIVE_PROCEDURE.md)
exactly. It is limited to the three-namespace source → gateway → receiver
topology, passive ICMP observation and owned-resource cleanup. It does not arm
or invoke any S8 executor, nftables/tc transport, deception provider, redirect,
DNAT, or action worker. A separate action-specific authorization is required
for every later Stage-B or M2 operation.

No live command is executable from this template until the operator has
completed the fields and supplied specific approval for the exact action class.
