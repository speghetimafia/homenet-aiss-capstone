# Exact approval request for the next live increment

This remains a review package for canonical/live promotion. The operator has
authorized the bounded offline engineering slice in
`research/gates/b6b2-engineering-authorization-20261203.json`; that record is
not a research acceptance or live-source authorization, and its independent
reviewer field is intentionally empty.

## B6-B2 research/engineering authorization

Approve a separately versioned, non-publication engineering increment with:

1. An independently sourced or explicitly bounded packet-to-115 oracle,
   including the exact N-BaIoT extractor provenance decision.
2. A frozen feature mapping for all 115 positions, including H-family presence,
   HH/HpHp `std` versus variance, radius semantics, protocol keys, packet
   timestamp source, and directionality.
3. A fixed PCAP/packet fixture set covering direction changes, repeated events,
   timestamp ties, non-IP/ARP/ICMP, malformed/truncated frames, reset and
   restart behavior.
4. Predeclared tolerances, comparison outputs, failure handling, and a rule that
   semantic uncertainty excludes a window from inference.
5. Device-to-model binding and provenance fields: source bytes, capture tool,
   executable/library identity, Git commit, feature schema hash, model manifest,
   and window identity.
6. A separate output directory and explicit statement that the result is
   engineering/live-lab evidence, not RQ1/RQ2/RQ4 publication evidence.

Canonical approval must still name the reviewer, timestamp, scope, artifact
hashes, and authorization expiry. The engineering adapter may exist only as an
explicitly unqualified fixture/replay component until that approval is granted.

The completed engineering review is recorded as
`research/gates/b6b2-semantic-qualification-20261204.json` with status `NO_GO`:
the complete-vector comparison preserved 129 mismatches out of 575 comparisons,
and the exact 2018 extractor lineage remains unavailable.

## S8/R3 action authorization

This is a second, independent approval. It must specify:

* owned namespace names and pinned inodes;
* exact interfaces, addresses, protocols and maximum TTL;
* executor/rollback-service commit and binary identity;
* namespace-local nftables/tc object ownership and read-back checks;
* pre/post host snapshots proving no host-state change;
* benign and bounded suspicious workloads restricted to owned endpoints;
* emergency cleanup commands and failure-stop conditions;
* operator identity and explicit authorization for each action class.

S8 production worker activation, host firewall changes, host routing/DNS/VPN
changes, and external traffic remain outside this request and require separate
approval.

## Next implementation contract after approval

Only after both gates are recorded should the next branch implement, in order:

1. fixture-only adapter/oracle parity;
2. rootless replay-to-frozen-model integration with explicit provenance;
3. namespace preflight and fake executor tests;
4. reviewed disposable namespace topology;
5. bounded live capture and detector shadow mode;
6. separately authorized namespace-local enforcement and rollback;
7. dashboard labels and acceptance evidence.

No step may silently promote a lower gate to a higher one.
