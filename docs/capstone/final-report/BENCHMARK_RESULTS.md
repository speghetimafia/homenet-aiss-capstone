# Benchmark results

Results are from `HN-AISS-BENCH-20261204-002`; the raw run directory and
manifest are external to Git under `/tmp`. They must be copied to durable
evidence storage before publication. Numeric values below are populated from
that immutable run after the final code commit.

| Case | Repetitions | Mean throughput | Ingest p50 | Interpretation |
|---|---:|---:|---:|---|
| Metrics disabled | 5 | 15,860.14 packets/s | 0.030929 ms | matched baseline |
| Metrics enabled | 5 | 15,663.14 packets/s | 0.035091 ms | bounded telemetry overhead |

API health latency was 4.249758 ms p50, 4.801719 ms p95, 5.581190 ms p99
(500 loopback requests; min 3.837260 ms, max 22.462430 ms) and is retained in
the sealed manifest. The enabled case averaged 98.76% of the disabled
throughput in this run; this is an engineering overhead observation, not a
capacity SLO.

API health latency is reported as p50/p95/p99/min/max in
`manifests/HN-AISS-BENCH-20261204-002-api-latency.json`.
The generated F12 figure compares the two throughput distributions. These are
synthetic rootless performance measurements; they do not establish live
capture capacity, detector quality, or production performance.

