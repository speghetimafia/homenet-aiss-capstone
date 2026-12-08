# Operational API contracts

The dashboard-facing operational surface is read-only and versioned. The
runtime directory used by the operator service and the API is the same
explicit path; the API never creates a second database or starts a worker.

## Endpoints

| Endpoint | Schema/contract | Semantics |
|---|---|---|
| `GET /v1/operational/health` | `HOMENET_AISS_OPERATIONAL_HEALTH_V1` | Flattened health, provenance, counters, queue, latency/resource metrics, policy/action availability |
| `GET /v1/operational/status` | `HOMENET_AISS_OPERATIONAL_STATUS_V1` | Atomic `service-state.json` view plus enforcement boundary |
| `GET /v1/operational/events` | paginated event list | Persisted operational events only; response labels are derived from stored items (`LIVE_PACKET_OBSERVATION`, `OFFLINE_REPLAY`, `MIXED`, or `UNKNOWN`) |
| `GET /v1/operational/actions` | paginated action list | Read-only simulated/action lifecycle history; never submits an action |
| `GET /v1/deception/health` | `HOMENET_AISS_DECEPTION_HEALTH_V1` | Loopback provider status; stopped and `NOT_AUTHORIZED` by default |
| `GET /v1/deception/sessions` | paginated session list | Interaction identity and unknown/ambiguous ground truth; no automatic attack label |
| `GET /v1/deception/evidence` | paginated interaction list | Append-only hashed evidence and integrity state |

All unsupported kernel counters are the string `UNKNOWN`; unavailable persisted
metrics are `UNAVAILABLE`. Stored replay events use `source_label` and
`source_provenance` `OFFLINE_REPLAY`; actual capture uses
`LIVE_PACKET_OBSERVATION` and `ACTUAL_LIVE` only after the explicit capture
authorization and backend start barrier. `enforcement_status` remains
`NOT_AUTHORIZED` for this release.

The M1/M2 deception and REDIRECT extension is specified separately in
[`../M1_M2_API_CONTRACT.md`](../M1_M2_API_CONTRACT.md). Its provider is
stopped by default and all REDIRECT execution remains authorization-gated.

## Example: idle runtime

```json
{
  "schema": "HOMENET_AISS_OPERATIONAL_HEALTH_V1",
  "runtime_state": "STOPPED",
  "collector_state": "NOT_RUNNING",
  "source_provenance": "UNKNOWN",
  "packet_counts": {"submitted": 0, "processed": 0, "application_drops": 0,
                     "parse_errors": "UNKNOWN", "kernel_packets": "UNKNOWN",
                     "kernel_drops": "UNKNOWN"},
  "action_mode": "SIMULATED_OFFLINE",
  "enforcement_status": "NOT_AUTHORIZED"
}
```

## Example: active replay

```json
{
  "schema": "HOMENET_AISS_OPERATIONAL_HEALTH_V1",
  "runtime_state": "RUNNING",
  "collector_state": "READY",
  "source_provenance": "REPLAY",
  "model_status": "READY",
  "artifact_sha256": "<verified-sha256>",
  "packet_counts": {"submitted": 4, "processed": 4,
                     "application_drops": 0, "kernel_packets": "UNKNOWN",
                     "kernel_drops": "UNKNOWN"},
  "action_mode": "SIMULATED_OFFLINE",
  "enforcement_status": "NOT_AUTHORIZED"
}
```

## Example: active capture and rejected authorization

An authorized passive-live state includes `capture_interface`, the exact BPF
filter, a capture session ID, `capture_socket_ready=true`, and
`source_provenance=ACTUAL_LIVE`. Missing or mismatched authorization never
produces that state; the service writes `FAILED` with a non-secret
`failure_reason` and performs bounded cleanup.

```json
{
  "schema": "HOMENET_AISS_OPERATIONAL_HEALTH_V1",
  "runtime_state": "FAILED",
  "collector_state": "FAILED",
  "source_provenance": "ACTUAL_LIVE",
  "authorization_state": "NOT_AUTHORIZED",
  "failure_reason": "authorization bundle rejected",
  "enforcement_status": "NOT_AUTHORIZED"
}
```

The API contract intentionally does not expose a successful kernel action or
watchdog receipt from this increment. Those remain separately authorized S8
interfaces and are reported as unavailable here.
