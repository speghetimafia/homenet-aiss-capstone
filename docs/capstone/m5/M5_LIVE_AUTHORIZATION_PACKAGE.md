# M5 live authorization package

This package is prepared for commit
`452652be0198ebd0e68eff3ba0c4a1929906d8df`. L2–L5 approval was validated from
GitHub comment `7422370577` by `reviewer`; the immutable records remain
unchanged and runtime seals are external. Each live group has an independent
record:

- [`M5-L1-passive-capture.json`](authorization/M5-L1-passive-capture.json)
- [`M5-L2-block.json`](authorization/M5-L2-block.json)
- [`M5-L3-rate-limit.json`](authorization/M5-L3-rate-limit.json)
- [`M5-L4-dnat-deception.json`](authorization/M5-L4-dnat-deception.json)
- [`M5-L5-controller-crash.json`](authorization/M5-L5-controller-crash.json)

## Facts established without mutation

The package uses the fresh read-only preflight at
`/home/user/HN-AISS-M5-LIVE-PREFLIGHT-20261204-c55e8bfb/`:

- host boot ID: `ee997f7b-7b41-4e0d-b4cf-13f803168d90`;
- host namespace inode: `4026531833`;
- semantic host baseline digest:
  `cc86fe69cf4e02d15cb87de5c473579e04d83783ab66f706e8fc667dce17e3ca`;
- preflight manifest:
  `7557a53462071bd545b407cb1e6fd4b1176047f1a4cb34e47ab1a6062ae01771`;
- no approved `hn-aiss-*` namespaces or `ha-*` interfaces currently exist;
- approved private topology is `10.250.42.0/29`, `10.250.42.8/29`,
  `10.250.42.16/29` with source `10.250.42.10`, gateway `.9/.17`, receiver
  `10.250.42.20`.

The current interpreter, `/usr/bin/ip`, `/usr/bin/nft`, `/usr/bin/tcpdump`,
and Scapy source hashes are recorded in the individual records. Namespace
inodes, interface MACs/ifindexes, worker PIDs/sockets, owner tokens, action
IDs, loaded-library identities, and post-creation evidence hashes are marked
`PENDING_POST_CREATION_SEAL` because they cannot be known before creation.

## Exact proposed command classes

The pre-creation plan permits only fixed argv operations:

1. `ip netns add` for the three named namespaces.
2. `ip link add` for `ha-s0↔ha-gs` and `ha-gr↔ha-r0`, followed by `ip link
   set` into the named namespaces.
3. Namespace-local address, loopback, route and gateway-forwarding setup for
   the three approved private segments.
4. Receiver `ha-r0` passive capture with the exact ICMP BPF filter.
5. Source-namespace bounded ICMP/TCP test traffic only.
6. For L2/L3/L4/L5, the separately approved owner-scoped executor and its
   independent watchdog, followed by exact owned-object rollback and read-back.
7. `ip netns del` for only the three claimed namespaces, then host baseline
   comparison.

Host firewall, physical interfaces, default routes, WARP/VPN/DNS, Docker,
production worker and public targets are outside every record.

## Approval boundary

Before any new run, an operator and independent reviewer must validate the
immutable record hash and complete the separate runtime seal with actual
post-creation identities, fresh expiry, watchdog readiness and host baseline.
The 2026-12-05 runs completed that seal; their exact evidence is in
`M5_LIVE_EXECUTION_RECORD_20261205.md`. General sudo availability or chat
instructions are not substitutes for this contract.

The prior package records and evidence remain preserved. The M5 one-shot operator instruction was used as the direct bounded
approval for the passive L1 execution only; its actual identities, watchdog
receipts and manifests are recorded in
[`M5_LIVE_EXECUTION_RECORD_20261204.md`](M5_LIVE_EXECUTION_RECORD_20261204.md).
No action-layer mutation was performed under that instruction.

The current-HEAD independent-review packet for L2-L5 is
[`M5_L2_L5_INDEPENDENT_REVIEW_PACKET.md`](M5_L2_L5_INDEPENDENT_REVIEW_PACKET.md).
It records the exact hashes and the required independent review; no record bytes
were rewritten after that approval.
