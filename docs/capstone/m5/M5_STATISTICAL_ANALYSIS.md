# M5 statistical analysis

The independent unit is one complete run. Each configuration has five runs per
load level. Tables report arithmetic means and 95% normal-approximation
confidence intervals (`mean ± 1.96·s/√n`) for throughput. Percentiles are
computed within each run from monotonic-clock samples and then summarized as
run-level means. No hypothesis tests or significance claims were pre-registered
for this engineering benchmark, so none are reported.

The throughput sweep is monotonic with offered load because fixed model and
pipeline overhead is amortized over more packets; this is a systems observation,
not evidence of unbounded capacity. Zero observed drops applies only to the
three bounded synthetic levels in M5-001. Process peak RSS averaged roughly
231 MB and reached 238 MB, measured cumulatively with `ru_maxrss`; it is not a
per-component memory attribution.

The warm IF latency distribution was stable across five runs (p50 range
12.94–13.01 ms). Cold model-load p50 ranged 39.62–40.61 ms. API endpoint
variation and deception stop time are retained in the derived CSVs; no outlier
was silently discarded. A future live qualification must use packet-level
capture timestamps, kernel counters and independent namespace runs rather than
extrapolating these synthetic values.

## M5-L1 live-ingestion summary

The independent unit for L1 is one complete disposable-namespace session. There
are five sessions at each offered ICMP interval (15 sessions total), sourced
from the sealed aggregate summary at
`/home/user/HN-AISS-M5-L1-20261204-a473beb-final-aggregate-230730/`.
The table reports the arithmetic mean of the five run-level p50 values and a
95% normal-approximation interval (`mean ± 1.96·s/√n`). These values are
observational timing summaries, not capacity or detector-quality claims.

| Offered interval | n | Detector p50 mean (ms) | 95% CI (ms) | End-to-end p50 mean (ms) | 95% CI (ms) | Delivered/persisted | App/kernel drops |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 200 ms (`low`) | 5 | 13.363 | ±0.173 | 26.047 | ±0.383 | 25/25 | 0/0 |
| 50 ms (`medium`) | 5 | 13.650 | ±0.470 | 26.510 | ±0.385 | 25/25 | 0/0 |
| 10 ms (`high`) | 5 | 13.820 | ±0.574 | 26.334 | ±0.550 | 25/25 | 0/0 |

All sessions used Scapy 2.7.0 with `SO_TIMESTAMPNS_KERNEL`, `CLOCK_REALTIME`
and nanosecond precision in the capture events. The runtime process metadata
also carries the B5 application-observation UTC label; these are distinct
provenance fields and are not collapsed. The runner recorded
`UNAVAILABLE_IN_THIS_RUNNER` for RSS and did not collect file-descriptor
telemetry, so the L1 resource gate remains `RESOURCE_PARTIAL`.

The prior S8 action journal contains one non-pooled timing trace: 207.883 ms
`QUEUED→INSTALLING`, 15.207 ms `INSTALLING→ACTIVE`, and 7,913.937 ms
`ACTIVE→OBJECT_ABSENCE_VERIFIED`. Because this is one historical action and not
an M5 repetition set, no confidence interval or capacity statistic is reported
for it. Fresh M5-L2/L3/L4/L5 measurements are recorded separately in
`M5_LIVE_EXECUTION_RECORD_20261205.md` and are not pooled with L1 or prior
Stage-B/C/S8 evidence. L2, L4 and L5 have single bounded action-layer runs, so
no confidence interval is reported. L3 is an inconclusive single run: 100/100
ICMP replies, zero tc counters and `not_in_hw` read-back.
