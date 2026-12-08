# M1/M2 Stage-A passive qualification acceptance

**Decision:** `PASS` for the bounded passive disposable source only.

This record is separate from the canonical B6-B2 and enforcement gates. It does
not qualify the N-BaIoT 115-feature path, detector effectiveness, BLOCK,
RATE_LIMIT, REDIRECT, DNAT, S8, or production-worker use.

## Sealed run

| Field | Observed value |
|---|---|
| Experiment | `R3-STAGE-A-20261204-gzlkqklc` |
| Git commit | `a58147a47c1e060f008b1ee59d5b34169ae0662c` |
| Evidence root | `/home/user/HN-AISS-M1-M2-STAGE-A-20261204-gzlkqklc` |
| Evidence manifest SHA-256 | `12848e0661e6b888ddc172de9bb79e82a37333627150aa1fbdcd5fe749c5e4e4` |
| Authorization SHA-256 | `a4dd104821ae9991f878a23998e4f45b293dcebec1b16cdee8d63fef8e87696c` |
| Host namespace inode | `4026531833` (PID 1 and ordinary self checks matched) |
| Topology | `hn-aiss-source` → `hn-aiss-gateway` → `hn-aiss-receiver`; `ha-s0`, `ha-gs`, `ha-gr`, `ha-r0` |
| Scope | `ha-r0`; `ip and icmp and src host 10.250.42.10 and dst host 10.250.42.20` |
| Maximum duration | 30 seconds; independent watchdog deadline fired and cleaned |

## Observed evidence

- 3/3 ICMP replies before capture and 5/5 during the bounded capture.
- Five transmitted ICMP requests were durably observed as ordinals 1–5 and
  sequences 1–5; five unique frame digests were persisted.
- Application queue drops: 0; parse errors: 0; ordinal/sequence gaps: 0;
  duplicates: 0; buffered/unaccounted: 0.
- Native Scapy `L2ListenSocket`, Scapy 2.7.0, `SO_TIMESTAMPNS_KERNEL`,
  `CLOCK_REALTIME`, nanosecond precision; Linux `PACKET_STATISTICS` reported
  five packets and zero kernel drops.
- Capture executable resolved to `/usr/bin/python3.14`; Scapy library hash is
  recorded in the capture receipt. The session is tagged with this commit.
- Independent watchdog receipt is `CLEANED` with reason `DEADLINE_EXPIRED`,
  removing only the three claimed namespaces and four claimed veths.
- Post-cleanup namespace inventory is empty. Canonical host digest before and
  after is `cc86fe69cf4e02d15cb87de5c473579e04d83783ab66f706e8fc667dce17e3ca`.
  Postflight links, addresses, routes and nftables snapshots are manifest-bound.

## Preserved failed attempts

Earlier attempts remain unchanged at:

- `/home/user/HN-AISS-M1-M2-STAGE-A-20261204-6djxca3n` — watchdog executable
  allowlist defect, no namespace creation.
- `/home/user/HN-AISS-M1-M2-STAGE-A-20261204-9sw2v5gs` — stale raw baseline,
  no namespace creation.
- `/home/user/HN-AISS-M1-M2-STAGE-A-20261204-q8kwjvs7` — runner used the
  invalid `ip netns identify <name>` form; watchdog cleaned created resources.
- `/home/user/HN-AISS-M1-M2-STAGE-A-20261204-336cs7hz` — same seal-command
  defect; watchdog cleaned created resources.
- `/home/user/HN-AISS-M1-M2-STAGE-A-20261204-266d2kcv` — four of five
  workload frames observed; preserved as coverage-inconclusive despite clean
  watchdog rollback.

No previous evidence directory was overwritten.

## Gate matrix

| Gate | Result |
|---|---|
| Read-only identity/preflight | PASS |
| Namespace/interface ownership | PASS |
| Passive ICMP path | PASS |
| B5 capture readiness/timestamps/loss | PASS |
| Durable evidence and manifest | PASS |
| Watchdog deadline cleanup | PASS |
| Host-network restoration | PASS |
| Canonical 115-feature live compatibility | NO-GO (unchanged) |
| Detector effectiveness | NOT EVALUATED |
| S8 enforcement/action | NOT AUTHORIZED |
