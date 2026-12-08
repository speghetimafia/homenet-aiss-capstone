# M5 benchmark results

## Rootless ingestion and complete pipeline

| Configuration | Input packets | Mean throughput (packets/s) | 95% CI | Mean accepted | Mean rejected |
|---|---:|---:|---:|---:|---:|
| `complete_nonadaptive` | 100 | 1,261.76 | ±50.03 | 100 | 0 |
| `complete_nonadaptive` | 500 | 5,056.29 | ±120.27 | 500 | 0 |
| `complete_nonadaptive` | 1,000 | 8,244.25 | ±64.96 | 1,000 | 0 |
| `inference_policy_simulated` | 100 | 1,604.96 | ±37.05 | 100 | 0 |
| `inference_policy_simulated` | 500 | 6,038.07 | ±61.85 | 500 | 0 |
| `inference_policy_simulated` | 1,000 | 9,430.83 | ±121.56 | 1,000 | 0 |

The generator emits exactly the declared input count. Queue drops, duplicate
rejections and overflow rejections were zero in these bounded workloads.
These are rootless synthetic engineering measurements, not live capacity or
detection-quality results.

## Detector

The frozen operational threshold was `0.1416955166300703`; the artifact digest
was `0fb0e241c6b91233400b3dfedab1c7a0acd9461157e0476d57c3fa52a8ce16a7`.
Cold model-load p50 averaged 40.27 ms across five runs. Warm score latency p50
averaged 12.97 ms over 64 scores per run, with approximately 76.85 scores/s
under this single-threaded measurement. Scores are engineering outputs; no
precision, recall, F1 or detector-effectiveness claim is made.

## Policy, persistence and API

The complete nonadaptive pipeline recorded feature, detector, policy, simulated
receipt and SQLite timings in the raw samples. Mean policy p50 was below 0.01
ms in the measured rows; database commit p50 was approximately 0.69 ms in the
complete configuration. TestClient API p50/p95/p99 means were:

| Endpoint | p50 (ms) | p95 (ms) | p99 (ms) | Requests/run |
|---|---:|---:|---:|---:|
| `/v1/operational/health` | 3.225 | 3.570 | 4.400 | 100 |
| `/v1/operational/events` | 3.257 | 3.674 | 3.950 | 100 |
| `/v1/operational/lifecycle` | 2.611 | 2.946 | 3.259 | 100 |
| `/v1/adaptation/status` | 2.574 | 2.923 | 3.235 | 100 |

These are in-process TestClient measurements and must not be reported as
loopback HTTP-server latency.

## Deception and resilience

Loopback provider startup averaged 0.723 ms; the three protocol connection
latencies were sub-3 ms p95 per run; stop averaged 500.78 ms because the
provider uses bounded server shutdown. Five runs persisted three hashed events
each with `integrity=VERIFIED` and `ground_truth=UNKNOWN`. Ledger append
averaged 0.302 ms and restart recovery averaged 0.184 ms.

## Historical comparison

`HN-AISS-BENCH-20261204-002` remains a separate historical reference (15,860.14
packets/s disabled metrics; 15,663.14 enabled; API health p50 4.249758 ms).
It is not pooled with M5-001, which uses the current bridge-enabled checkout,
different workload sweep and explicit complete-pipeline persistence.

## Live closeout

The bounded M5-L1 execution used the reviewed `a473beb...` source in a
disposable three-namespace topology. Fifteen sessions (three offered ICMP
intervals × five) delivered and durably persisted five packets each with zero
application/kernel drops and complete windows. Watchdog receipts were
`CLEANED`; semantic host snapshots were restored. Kernel timestamp support was
`SO_TIMESTAMPNS_KERNEL` / `CLOCK_REALTIME` / nanoseconds. RSS and file-descriptor
telemetry were not collected, so this is not a full capacity qualification.
The external aggregate manifest is
`590258a843eb6101c72838ceb0d5a68353829d5545b4af09521121c66df8afcf`; exact
paths and failed attempts are in
[`M5_LIVE_EXECUTION_RECORD_20261204.md`](M5_LIVE_EXECUTION_RECORD_20261204.md).

L2 BLOCK, L3 RATE_LIMIT, L4 DNAT and L5 crash recovery were not executed:
their independent-review gates remain incomplete. Prior Stage-A/B/C and S8
results remain separate references and are not pooled with these L1 samples.

## L1 report-ready table

| Experiment | Offered interval | Repetitions | Detector p50 mean (ms) | End-to-end p50 mean (ms) | Delivered/persisted | App drops | Kernel drops | Decision |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| `HN-AISS-M5-L1-20261204-a473beb` low | 200 ms | 5 | 13.363 | 26.047 | 25/25 | 0 | 0 | PASS_SCOPED_INGESTION |
| `HN-AISS-M5-L1-20261204-a473beb` medium | 50 ms | 5 | 13.650 | 26.510 | 25/25 | 0 | 0 | PASS_SCOPED_INGESTION |
| `HN-AISS-M5-L1-20261204-a473beb` high | 10 ms | 5 | 13.820 | 26.334 | 25/25 | 0 | 0 | PASS_SCOPED_INGESTION |

The L1 evidence is independently sealed at the three level directories and the
aggregate directory listed in `M5_RAW_EVIDENCE_INDEX.md`. RSS and file-descriptor
telemetry are explicitly UNKNOWN; therefore the aggregate decision remains
`PASS_SCOPED_INGESTION; RESOURCE_PARTIAL`.
