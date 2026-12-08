# M5 live execution record — bounded L1 and gated action groups

This record supplements the pre-creation authorization package without
rewriting it. The execution source was the reviewed clean worktree at commit
`a473beb26d8a82cbd850567562125c3baff4bbc9`, not the documentation-only tip of
`feat/issue16-operational-complete`.

## Authorization and safety boundary

The operator authorization was the M5 one-shot execution instruction received
in this run. It covers only the disposable three-namespace laboratory and does
not waive the independent-review fields required by the S8/tc/NAT contracts.
No host firewall, physical NIC, Wi-Fi, WARP, DNS, Docker, default route or
production worker was touched. L2–L5 were therefore not executed because the
required independent reviewer approval is absent; this is a genuine contract
gate, not a test failure.

Host identity and baseline used by the watchdog:

- PID-1/ordinary network namespace inode: `4026531833`.
- Boot ID: `ee997f7b-7b41-4e0d-b4cf-13f803168d90`.
- Disposable resources: `hn-aiss-source`, `hn-aiss-gateway`,
  `hn-aiss-receiver`; `ha-s0`, `ha-gs`, `ha-gr`, `ha-r0`.
- Capture: receiver `ha-r0`,
  `ip and icmp and src host 10.250.42.10 and dst host 10.250.42.20`.
- Watchdog: fixed-argv `IpNamespaceBackend`, 25-second deadline, exact
  namespace/interface ownership, durable `CLEANED` receipt.
- Model artifact: `/home/user/HN-AISS-R3-STAGE-A-20261204-tBZ5bY/operational-model.joblib`;
  SHA-256 `0fb0e241c6b91233400b3dfedab1c7a0acd9461157e0476d57c3fa52a8ce16a7`.

## M5-L1 result

Three offered ICMP intervals were run with five independent repetitions each:

| Level | Ping interval | Runs | Replies | Complete windows | Detector p50 mean | E2E p50 mean |
|---|---:|---:|---:|---:|---:|---:|
| low | 200 ms | 5 | 25/25 | 25 | 13.363 ms | 26.047 ms |
| medium | 50 ms | 5 | 25/25 | 25 | 13.650 ms | 26.510 ms |
| high | 10 ms | 5 | 25/25 | 25 | 13.820 ms | 26.334 ms |

All 15 sessions emitted `qualification_status=PASS` records. Every session
delivered and durably persisted five packets, with zero application queue
drops, parse errors, ordinal gaps, ICMP sequence gaps and kernel
`PACKET_STATISTICS` drops. Capture evidence records `SO_TIMESTAMPNS_KERNEL`,
`CLOCK_REALTIME`, nanosecond precision, Scapy 2.7.0 and the committed source
SHA. The operational runtime remained `SIMULATED_OFFLINE` with enforcement
`NOT_AUTHORIZED`.

The resource gate is **PARTIAL**: this runner did not collect per-process RSS
or file-descriptor telemetry, so those measurements remain `UNKNOWN` and no
M5 capacity claim is made.

Durable evidence (outside Git; originals preserved):

- low: `/home/user/HN-AISS-M5-L1-20261204-a473beb-cleanlow-230107/`, manifest
  `a10b15e1ad0a6ed1ffa55408c7c955cdbd5b806ae1c6e4999439a5fbff7592fc`;
- medium: `/home/user/HN-AISS-M5-L1-20261204-a473beb-cleanmedium-230603/`,
  manifest `9ad62347fb9bd126b7c97bd7cc6e8f2cd0da39c78843590e79b6776c5f01ddc4`;
- high: `/home/user/HN-AISS-M5-L1-20261204-a473beb-cleanhigh-230633/`,
  manifest `8af47e4070af2883979bc0445db3666bd58baefa4932dbc131d1cbe10c8ca4c1`;
- aggregate: `/home/user/HN-AISS-M5-L1-20261204-a473beb-final-aggregate-230730/`,
  manifest `590258a843eb6101c72838ceb0d5a68353829d5545b4af09521121c66df8afcf`.

Each level has before/after links, addresses, routes and nftables snapshots;
semantic host baselines were unchanged, namespaces were empty after cleanup,
and the watchdog receipt lists all exact owned resources as removed. The low
level uses the watchdog's validated baseline reference; the medium/high levels
also contain direct before/after snapshots.

Earlier attempts were retained unchanged and are not pooled into the result:

- `...-5d15edad`: capture rows completed, but the parent harness raised a
  permission error while hashing a root-owned high-load artifact before the
  watchdog receipt/manifest seal; exact owned cleanup was subsequently verified.
- `...-retry-c84ff229`: traffic rows completed, but the watchdog was armed
  after setup and refused the run because the required durable `ARMED` barrier
  was missing; cleanup was performed and recorded.
- `...-final-a88522ad`: the low slice completed, then the orchestration loop
  stopped before medium/high; it is preserved as an incomplete attempt.

## Action-group decisions

| Group | Decision | Reason |
|---|---|---|
| M5-L1 passive capture/ingestion | `PASS_SCOPED_INGESTION; RESOURCE_PARTIAL` | 15/15 bounded sessions and exact cleanup; RSS/FD telemetry missing, so not a full capacity qualification. |
| M5-L2 ICMP BLOCK | `BLOCKED_PENDING_INDEPENDENT_REVIEW` | No fresh action-specific reviewer approval recorded. Prior S8 3/3→0/3→3/3 remains separate. |
| M5-L3 tc RATE_LIMIT | `BLOCKED_PENDING_INDEPENDENT_REVIEW` | No fresh action-specific reviewer approval recorded. |
| M5-L4 DNAT/deception | `BLOCKED_PENDING_INDEPENDENT_REVIEW` | No fresh action-specific reviewer approval recorded. |
| M5-L5 controller-crash recovery | `BLOCKED_PENDING_INDEPENDENT_REVIEW` | No fresh crash-case reviewer approval; prior interval remains inconclusive. |

No detector-effectiveness or detector-triggered autonomous-containment claim
follows from L1. M6 is not started.

## Reproduction and stop conditions

Use the reviewed execution worktree at `a473beb...`, the exact model path and
the operator package's fixed topology commands. Arm the watchdog and wait for
the durable `ARMED` event before creating any namespace. Stop immediately on
identity mismatch, host-baseline drift, missing readiness, unknown ownership,
kernel-counter ambiguity, failed receipt, or non-empty post-cleanup namespace
inventory. Verify each level with `sha256sum -c SHA256SUMS` from its evidence
directory. Do not execute L2–L5 until their independent reviewer fields are
genuinely completed.
