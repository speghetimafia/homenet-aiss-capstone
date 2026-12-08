# M6 Telemetry and Chart Feasibility

Audited baseline: merge commit `e736205c5634cfbae638c09e4c1e0179403e0f83`
plus the M6 final-audit metric-history amendments.

## Available fields

| Field/group | Source | Type/units | Semantics and persistence | Chart feasibility |
|---|---|---|---|---|
| `submitted_packets`, `processed_packets` | `OperationalMetrics` + `MetricHistoryStore` | cumulative integer | Sampled once per supervised service-loop interval; bounded SQLite history | Packet-rate series derived from valid elapsed intervals only. |
| `application_queue_drops`, `parse_errors` | `OperationalMetrics` + `MetricHistoryStore` | cumulative integer | Application counters are sampled; kernel counters remain separate | Loss summary and bounded history; never confused with kernel drops. |
| `windows_emitted`, `complete_windows`, `incomplete_windows` | `OperationalMetrics` | cumulative integer | Process-local; snapshot | Current-session window summary. |
| `database_commits`, `action_dispatches` | `OperationalMetrics` | cumulative integer | Process-local; snapshot | Current-session summary. |
| `queue_depth`, `queue_high_water` | `OperationalMetrics` + `MetricHistoryStore` | gauge integer | Timestamped bounded samples; high-water remains a gauge/high-water mark | Queue-depth line; high-water comparison line. |
| `kernel_packets`, `kernel_drops` | capture/metrics | integer or `UNKNOWN` | Unsupported counters intentionally remain `UNKNOWN` | Do not chart as zero; display state. |
| `last_*_timestamp_utc` | metrics/runtime | ISO-8601 UTC | Last observed/processed/successful event | Freshness/staleness indicator. |
| `capture_session_id`, `capture_timestamp_origin` | B5/runtime | string | Session identity and timestamp declaration | Provenance badge, not numeric chart. |
| latency series | `OperationalMetrics` + `MetricHistoryStore` | bounded ms summary (min/p50/p95/p99/max) | Current-run percentile summaries sampled into bounded history | p50/p95/p99 line when timestamped samples exist; otherwise explicit empty state. |
| CPU user/system, peak RSS | `resource.getrusage` | seconds/bytes | Process cumulative CPU and peak RSS at snapshot | Current run resource card; not host-wide utilization. |
| model/version/schema/artifact digest | runtime state | strings | Verified artifact identity | Provenance panel. |
| policy/action/authorization | event/state | enums/nullable | Action proposal and explicit not-authorized boundary | State timeline if retained as events. |
| deception evidence | append-only hashed store | records/timestamps | Durable, paginated evidence metadata | Session timeline after filter API exists. |

## Missing or insufficient for dashboard charts

The M6.1 increment adds a bounded `MetricHistoryStore` SQLite table and the
read-only `/v1/operational/metrics/history` route. It retains sampler rows with
sample identity, UTC capture time, runtime/session, source provenance, metric,
value or unknown reason, units, counter/gauge semantics, validity, sequence and
snapshot identity. Retention deletes complete snapshot groups only; legacy
tables are migrated with a per-row snapshot identity.
The default retention bound is 20,000 rows and the UI supports 60/300/900-second
windows. Counter rates reset at runtime/session/source boundaries and on rollover.
Per-device throughput, watchdog history, API request history and host-wide
utilization remain unsupported.

## Implemented bounded chart contract

The service-loop sampler writes a bounded SQLite table with: `sample_id`,
`captured_at_utc`, `sample_sequence`, `runtime_id`, `session_id`, source
provenance, metric name, numeric value, unit, counter/gauge semantics,
`validity`, freshness, `snapshot_id` and explicit unknown reason. The chart endpoint is
read-only and never starts capture or inference. Unsupported kernel values are
stored as `UNKNOWN`, not zero.

## Source/provenance rules

* `LIVE_PACKET_OBSERVATION` is permitted only after the authorized B5 start
  barrier; `OFFLINE_REPLAY` is never a live chart series.
* `SIMULATED_OFFLINE` action receipts are visually distinct from kernel action.
* M5-L3 `INCONCLUSIVE` and `NOT_AUTHORIZED` must be chart annotations, not
  successful capability indicators.
* `UNKNOWN`, `UNAVAILABLE`, empty and stale are distinct states.
