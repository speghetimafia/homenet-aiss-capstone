# M5 experiment matrix

| Group | Workload | Repetitions | Result | Evidence |
|---|---|---:|---|---|
| M5-A | Synthetic PacketMetadata ingestion/extraction at 100/500/1,000 packets | 5 per level/config | PASS_SCOPED | `HN-AISS-M5-20261204-001`, `throughput_and_drops.csv` |
| M5-A live namespace / M5-L1 | Real packets in disposable topology, 3 offered intervals × 5 | 15 | PASS_SCOPED_INGESTION; RESOURCE_PARTIAL | `M5_LIVE_EXECUTION_RECORD_20261204.md`; external aggregate manifest `590258a843eb6101c72838ceb0d5a68353829d5545b4af09521121c66df8afcf` |
| M5-B | Operational IF cold load and warm inference | 5 runs; 64 warm scores/run | PASS_SCOPED | `inference_latency.csv` |
| M5-C | Policy, simulated gateway, SQLite receipt/lifecycle overhead | 5 per level | PASS_SCOPED | Raw samples and complete pipeline rows |
| M5-D / M5-L2 | S8 bridge/kernel BLOCK timing | 1 | PASS_ACTION_LAYER | `HN-AISS-M5-L2-20261205-81d02789`; detector trigger not observed |
| M5-E / M5-L3 | tc RATE_LIMIT | 1 | INCONCLUSIVE_KERNEL_COUNTERS | `HN-AISS-M5-L3-20261205-9895bc27`; filter `not_in_hw`, zero counters |
| M5-F | Loopback SSH/Telnet/HTTP deception | 5 | PASS_SCOPED | `deception_timing.csv`; ground truth UNKNOWN |
| M5-F DNAT / M5-L4 | Namespace DNAT timing | 1 | PASS_ACTION_LAYER_AND_DECEPTION | `HN-AISS-M5-L4-20261205-e5ea82c5`; ground truth UNKNOWN |
| M5-G / M5-L5 | Controller SIGKILL recovery | 1 | PASS_CONTROLLER_CRASH_RECOVERY | `HN-AISS-M5-L5-20261205-178575a0`; detector trigger not observed |
| M5-G | TestClient health/events/lifecycle/status APIs | 5 × 100 requests | PASS_SCOPED | `api_latency.csv` |
| M5-H | Full nonadaptive packet→feature→IF→policy→simulated receipt→SQLite | 5 per level | PASS_SCOPED | Complete pipeline rows |
| M5-I | Ledger append and restart recovery | 5 | PASS_SCOPED | `resilience_timing.csv` |

The M5 matrix does not combine rootless, live namespace, detector-effectiveness
or action-layer evidence into one performance claim.

The reviewed approval and live execution record are in
[`M5_L2_L5_INDEPENDENT_REVIEW_PACKET.md`](M5_L2_L5_INDEPENDENT_REVIEW_PACKET.md)
and [`M5_LIVE_EXECUTION_RECORD_20261205.md`](M5_LIVE_EXECUTION_RECORD_20261205.md).

The report-ready L1 summary and figures are
`derived/live_l1_summary.csv`, `derived/live_l1_latency.svg` and
`derived/live_l1_integrity.svg`. L2–L5 runtime evidence and the validated
independent approval are recorded in `M5_LIVE_EXECUTION_RECORD_20261205.md`.
