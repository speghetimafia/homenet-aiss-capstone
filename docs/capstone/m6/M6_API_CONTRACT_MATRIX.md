# M6 API Contract Matrix

Audited baseline: M6 final release merged to `main` at `905657a69059aff585d85bb278e755f738d25139` (PR #23). The route inventory below reflects the final audit amendments recorded in `M6_FINAL_RELEASE_ACCEPTANCE_20261205.md`.
The source of truth for route shape is the paired OpenAPI snapshots in this
directory; this matrix adds mode, persistence and dashboard interpretation.

## Offline application (`service.api.create_app`)

| Method | Path | Request | Response/data source | Mutates? | Mode label |
|---|---|---|---|---|---|
| GET | `/health` | none | `HealthResponse`, DecisionService/event store | no | `OFFLINE_DEMO` |
| GET | `/v1/runtime/capabilities` | none | `RuntimeCapabilities`, governed constants | no | `OFFLINE_DEMO` |
| POST | `/v1/demo/policy-simulation` | `PolicySimulationRequest` | hypothetical policy record; optional simulation persistence | yes, optional | `SIMULATED_OFFLINE` |
| GET | `/v1/demo/policy-simulations` | correlation/limit/offset | persisted simulations | no | `OFFLINE_DEMO` |
| GET | `/v1/failures` | correlation/limit/offset | failure records | no | `OFFLINE_DEMO` |
| GET | `/v1/operational/events` | limit/offset/source_label/source_provenance | separate operational store; SQLite filters/counts/pages the complete retained set; provenance is re-derived from the validated source label | no | `LIVE_PACKET_OBSERVATION`, `OFFLINE_REPLAY`, or `UNKNOWN` per record |
| GET | `/v1/operational/events/{event_id}` | event ID | separate operational store; provenance is re-derived | no | source-labelled event detail |
| GET | `/v1/operational/health` | none | operational store health + static boundary | no | `SIMULATED_OFFLINE` |
| GET | `/v1/operational/metrics/history` | window_seconds/source_provenance | bounded SQLite metric snapshots with group-coherent retention; empty `UNAVAILABLE` history in offline mode | no | explicit idle/unsupported state |
| GET | `/v1/operational/actions` | limit/offset | operational action rows | no | `SIMULATED_OFFLINE` |
| GET | `/v1/stages` | correlation/stage/limit/offset | six offline stage records | no | `OFFLINE_DEMO` |
| GET | `/v1/devices` | none | nine governed device constants | no | `OFFLINE_DEMO` |
| GET | `/v1/demo/fixtures` | none | fixture metadata/artifact loader | no | `OFFLINE_DEMO` |
| POST | `/v1/decisions` | strict `DecisionRequest` | frozen IF/AE `DecisionResponse`, optional event persistence | yes, optional | `OFFLINE_DEMO` |
| POST | `/v1/demo/run` | strict `DemoRunRequest` | governed fixture decision, optional event persistence | yes, optional | `OFFLINE_DEMO` |
| GET | `/v1/events` | limit/offset/device/final_action | offline event rows | no | `OFFLINE_DEMO` |
| GET | `/v1/events/{event_id}` | event ID | offline event detail | no | `OFFLINE_DEMO` |

`/` and `/static` are static asset routes; `/docs` and `/redoc` are FastAPI
documentation routes.

## Operational application (`service.operational_api.create_operational_app`)

| Method | Path | Request | Response/data source | Mutates? | Dashboard meaning |
|---|---|---|---|---|---|
| GET | `/health` | none | SQLite/service health | no | liveness only |
| GET | `/v1/operational/health` | none | state/metrics + SQLite | no | primary telemetry summary |
| GET | `/v1/operational/metrics/history` | window_seconds/source_provenance | bounded SQLite metric samples, complete-snapshot retention and safely derived counter rates | no | packet, queue and latency charts |
| GET | `/v1/operational/status` | none | atomic service state | no | lifecycle/status detail |
| GET | `/v1/operational/events` | limit/offset/source_label/source_provenance | validated operational rows; server-side provenance derivation, bounded SQLite filtering and full-dataset counts | no | event history + derived provenance |
| GET | `/v1/operational/events/{event_id}` | event ID | validated operational row; server-side provenance derivation | no | event detail + provenance |
| GET | `/v1/operational/actions` | limit/offset | action lifecycle rows | no | action history; not submission |
| GET | `/v1/operational/lifecycle` | limit | lifecycle JSONL | no | M4 transitions |
| GET | `/v1/adaptation/status` | none | adaptation gate/audit status | no | deferred RQ3 gate |
| GET | `/v1/deception/health` | none | stopped loopback provider | no | deception boundary |
| GET | `/v1/deception/sessions` | none | provider session memory | no | bounded session list |
| GET | `/v1/deception/evidence` | limit/offset | hashed evidence store | no | evidence references/integrity |
| GET | `/v1/runtime/capabilities` | none | static operational capabilities | no | no offline fixture coupling |
| GET | `/v1/devices` | none | empty list | no | compatibility route only |
| GET | `/v1/events` | limit/offset | empty page | no | compatibility route only |
| GET | `/v1/failures` | limit/offset | empty page | no | compatibility route only |

The operational app has no mutation route, authentication middleware, or
successful enforcement response. It is intended for a local controlled runtime
and remains `NOT_AUTHORIZED` for kernel action.

## Remaining API gaps after M6 release

| Need | Current state | Remaining contract work |
|---|---|---|
| Operational event search/filter | Implemented: bounded `limit`/`offset`, full-dataset count, `source_label` and `source_provenance` filters, deterministic ordering | Time range, device, action, status and correlation filters are not listed as implemented in the final contract; add only against a concrete operator/report requirement. Cursor pagination is not the current contract. |
| Operational failure explorer | Not implemented as a dedicated operational route | A future `GET /v1/operational/failures` would need severity, stage, correlation, sanitized error text and bounded pagination. |
| General evidence index | Not implemented as a general operational evidence route; deception evidence has its own `/v1/deception/evidence` route | Any future index should expose bounded hash/path references, never unrestricted filesystem access. |

These are future enhancements, not M6 release blockers. The operational app
remains read-only and `NOT_AUTHORIZED` for kernel action.
