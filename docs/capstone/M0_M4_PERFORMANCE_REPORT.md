# M0–M4 backend performance and resource report

This report separates measured synthetic rootless workloads from live or production claims. No new benchmark was invented during this acceptance run.

## Existing measured workload

Experiment `HN-AISS-BENCH-20261204-002` used five repetitions of the matched synthetic metadata workload. Raw outputs and the API latency manifest are preserved in the final-report handoff package.

| Case | Repetitions | Throughput | Ingest p50 | API health |
|---|---:|---:|---:|---|
| Metrics disabled | 5 | 15,860.14 packets/s | 0.030929 ms | — |
| Metrics enabled | 5 | 15,663.14 packets/s | 0.035091 ms | — |
| API health (500 loopback requests) | — | — | — | p50 4.249758 ms; p95 4.801719 ms; p99 5.581190 ms |

Telemetry-enabled throughput was 98.76% of the disabled case in that run. These are engineering observations only: they do not establish live capture capacity, detector quality, kernel action latency, honeypot capacity or an SLO.

## Runtime resource controls

The operational runtime uses a caller-declared bounded queue, bounded metric sample series (default 4096), deterministic SQLite transactions, and finite shutdown deadlines. `OperationalMetrics` records CPU time, peak RSS, queue high water and p50/p95/p99 latency summaries. Unsupported kernel counters remain `UNKNOWN` rather than zero. The focused stress tests exercise queue overflow, repeated start/stop and concurrent stop finalization.

## Measurement gaps

No live packet throughput, detector effectiveness, kernel-application latency, controller-crash recovery interval, or production-capacity measurement is claimed. Those require separately authorized, sealed experiments and are outside this rootless acceptance increment.
