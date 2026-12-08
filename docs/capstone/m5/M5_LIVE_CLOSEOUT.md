# M5 live systems benchmark closeout

## Scope and decision

This closeout retains the L1 result bound to
`a473beb26d8a82cbd850567562125c3baff4bbc9` and adds the independently approved
2026-12-05 L2–L5 execution record. The result is **PARTIAL**: L1 ingestion is
scoped-pass with a resource-telemetry limitation; L2, L4 and L5 passed bounded
action-layer criteria, while L3 is inconclusive.

Preflight evidence is outside Git at
`/home/user/HN-AISS-M5-LIVE-PREFLIGHT-20261204-c55e8bfb/` with manifest
SHA-256 `7557a53462071bd545b407cb1e6fd4b1176047f1a4cb34e47ab1a6062ae01771`.

Observed values:

- ordinary and externally checked PID-1 network namespace inode: `4026531833`;
- boot ID: `ee997f7b-7b41-4e0d-b4cf-13f803168d90`;
- kernel: `7.3.6-arch1-1`, x86_64;
- iproute2 `7.3.0`, nftables `1.1.7`, tcpdump/libpcap `4.99.7/1.11.0`;
- approved namespace inventory before and after: empty;
- semantic host links, addresses and nftables digests: equal before/after;
- routes: byte-equal before/after.

The sealed M5-001 raw run remains unchanged and verifies at
`/home/user/HN-AISS-M5-20261204-001/SHA256SUMS`.

## Live-group gate matrix

| Group | Decision | Evidence and limitation |
|---|---|---|
| M5-L1 live capture/ingestion | **PASS_SCOPED_INGESTION; RESOURCE_PARTIAL** | 15/15 bounded sessions passed with 5/5 packets and exact cleanup; RSS/FD telemetry was not collected. See `M5_LIVE_EXECUTION_RECORD_20261204.md`. |
| M5-L2 BLOCK timing | **PASS_ACTION_LAYER** | Fresh approved run; see `M5_LIVE_EXECUTION_RECORD_20261205.md`. |
| M5-L3 RATE_LIMIT | **INCONCLUSIVE_KERNEL_COUNTERS** | Fresh filter was `not_in_hw` with zero counters and no measured traffic effect. |
| M5-L4 DNAT/deception timing | **PASS_ACTION_LAYER_AND_DECEPTION** | Fresh approved run; ground truth remains UNKNOWN. |
| M5-L5 controller-crash recovery | **PASS_CONTROLLER_CRASH_RECOVERY** | Fresh approved controller SIGKILL/expiry run; detector trigger not observed. |

## Prior evidence retained as non-pooled references

The prior S8 journal recorded 207.883 ms from `QUEUED` to `INSTALLING`,
15.207 ms from `INSTALLING` to `ACTIVE`, and 7,913.937 ms from `ACTIVE` to
`OBJECT_ABSENCE_VERIFIED`. These are one prior action-layer run, not M5
repetitions and not detector-triggered evidence.

The prior Stage-B BLOCK effect was 3/3 → 0/3 → 3/3 ICMP replies. The prior
RATE_LIMIT effect was 0% baseline loss, 8% bounded-flood loss and 638 tc
drops/overlimits. The prior M2 run translated SSH, Telnet and HTTP sessions
through owner-scoped DNAT with `ground_truth=UNKNOWN`. These records remain in
their original evidence directories and are not combined with M5-001.

## Authorization package required before execution

The immutable records and the GitHub independent approval are preserved. Each
2026-12-05 run completed a separate runtime seal containing the actual boot ID,
namespace inode, owner/action identity, TTL, worker/watchdog identity, host
baseline, rollback and evidence manifest before the action request.

The permitted live commands are the reviewed `ip netns` topology plan,
receiver `ha-r0` capture with the ICMP-only filter
`ip and icmp and src host 10.250.42.10 and dst host 10.250.42.20`, bounded
traffic generated only inside the disposable source namespace, and exact
owned-resource cleanup. BLOCK, RATE_LIMIT and DNAT each require separate
records; no production worker or host firewall writer is permitted.

Any identity, watchdog, counter, timestamp, receipt, cleanup or host-baseline
uncertainty is a stop condition. No live-source qualification or detector
effectiveness claim follows from this closeout.

The actionable five-record package is
[`M5_LIVE_AUTHORIZATION_PACKAGE.md`](M5_LIVE_AUTHORIZATION_PACKAGE.md).

The four-record independent-review packet is
[`M5_L2_L5_INDEPENDENT_REVIEW_PACKET.md`](M5_L2_L5_INDEPENDENT_REVIEW_PACKET.md);
approval comment `7422370577` is recorded there.

The exact L1 execution record, run identifiers and external manifests are in
[`M5_LIVE_EXECUTION_RECORD_20261204.md`](M5_LIVE_EXECUTION_RECORD_20261204.md).

The report-ready consolidated handoff is
[`../final-report/HOMENET_AISS_COMPLETE_ENGINEERING_AND_RESULTS_HANDOFF.md`](../final-report/HOMENET_AISS_COMPLETE_ENGINEERING_AND_RESULTS_HANDOFF.md).
The independent-review requirement is mandatory: it is enforced by the S8
bridge contract and authorization fields, not an optional workflow convention.
