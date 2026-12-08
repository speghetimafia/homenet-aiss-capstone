# Benchmark methodology

The benchmark uses experiment ID `HN-AISS-BENCH-20261204-002`, the exact Git
commit recorded in `environment.json`, the sealed operational artifact digest,
Python/kernel/CPU/RAM metadata, seed 2026, and a synthetic bounded ICMP
`PacketMetadata` workload. It is a performance workload, not a detector
effectiveness dataset.

Five repetitions of 500 packets were run in one rootless Python process. The
matched cases use the same detector, packet sequence and window extractor:

1. telemetry sink disabled (`NullOperationalMetrics`);
2. bounded operational metrics enabled (`OperationalMetrics`).

Durations use `CLOCK_MONOTONIC`. Per-packet ingest, flush, detector, policy,
action, database and end-to-end samples are retained where available. API
latency uses 500 loopback FastAPI `TestClient` health requests. CPU and peak
RSS are recorded from `resource.getrusage`; queue high-water and counters are
bounded. No raw packet payloads or network sockets are used.

Run command:

```bash
PYTHONPATH=/tmp/homenet-aiss-release-deps-1796345169:src \
python docs/capstone/final-report/scripts/benchmark_operational.py \
  --model /absolute/path/operational-model.joblib \
  --output /tmp/HN-AISS-BENCH-20261204-002 \
  --packets 500 --repetitions 5
```

The plot script consumes only the generated CSV:

```bash
python docs/capstone/final-report/scripts/plot_benchmark.py \
  --input /tmp/HN-AISS-BENCH-20261204-002 \
  --output docs/capstone/final-report/figures
```

