# M6 Phase 0 — FastAPI, Frontend and Dashboard Readiness Audit

**Audit status:** COMPLETE (documentation-only, no production source changes)
**Audited commit:** `ad530c6740ade1350afc887ea84ecf3822396c4a`
**Branch:** `feat/issue16-operational-complete`
**Audit date:** 2026-12-05 (Asia/Kolkata)

## 1. Scope and evidence boundary

This audit is the required M6 design input. It inventories the checked-in
FastAPI applications, operational runtime, persistence, telemetry and static
console. It does not implement a dashboard, add routes, install JavaScript
dependencies, change model behavior, or enable enforcement.

The controlling status remains:

| Gate | Status | Evidence/meaning |
|---|---|---|
| M0–M5 engineering baseline | `PASS_SCOPED_WITH_L3_INCONCLUSIVE` | M5-L2/L4/L5 passed; M5-L3 tc result is inconclusive. |
| Focused M1–M5 tests | `110 passed` | Rootless/contract coverage only. |
| Full historical suite | `548 passed, 33 governed failures` | The 33 failures are preserved artifact/workload blockers, not silently skipped. |
| Detector effectiveness | `NOT_VALIDATED` | No independent held-out effectiveness claim. |
| Autonomous detector-triggered containment | `NOT_VALIDATED` | Action-layer tests are separate from genuine detector evidence. |
| RQ3 adaptation | `DEFERRED` | Adaptation remains governed and disabled. |
| Production enforcement | `NOT_AUTHORIZED` | The operational API is read-only and simulated-only. |
| Temporary passwordless sudo | `REMOVED` | No privileged operation is required for this audit. |

`architecture_fixed.md` and `HomeNet-AiSS_PRD.md` are not present in this
worktree. They were not used as implicit assumptions. The available
controlling documents are `.planning/STATE.md`,
`docs/capstone/HOMENET_AISS_REMAINING_VISION_ROADMAP.md`, the M1–M5 closure
records, and the checked-in source/tests.

Read-only OpenAPI snapshots were generated from the two application factories
at this commit (without starting a server):

* [`M6_OPENAPI_OFFLINE.json`](M6_OPENAPI_OFFLINE.json), SHA-256
  `b153a59da74efb83f38a8eb58c9d593b4e647be7d3a61c27cdb2c77da68657a7`.
* [`M6_OPENAPI_OPERATIONAL.json`](M6_OPENAPI_OPERATIONAL.json), SHA-256
  `6ce3a9dc43cc200e0628b908e3d7eefe7ecbf1a9fcdd94f20b0938bbb206a4be`.

The snapshots are descriptive artifacts, not a new API contract.

## 2. Actual architecture and startup trace

There are two intentionally separate FastAPI factories:

```mermaid
flowchart TB
  Browser[Static vanilla console\nindex.html + app.js + app.css]
  OfflineFactory[service.api.create_app]
  OfflineStore[(DecisionService event store\nfixtures/stages/failures)]
  OfflineModels[Frozen 115-feature\nIF/AE artifacts]
  OfflineFactory --> OfflineStore
  OfflineFactory --> OfflineModels
  Browser -->|offline routes + POST demo actions| OfflineFactory

  Operator[operational_v1.service\nsupervised process]
  Capture[B5 LiveSniffer\noptional authorized passive-live]
  Runtime[OperationalRuntime\nbounded queue + 18-feature windows]
  Detector[Operational detector\nverified operational artifact]
  Policy[Contextual policy]
  Gateway[Typed action gateway\nsimulated by default]
  OpsStore[(operational_events.sqlite3\nWAL + FULL sync)]
  State[(service-state.json\nmetrics.json + service.log)]
  OpsAPI[service.operational_api.create_operational_app\nread-only telemetry]
  Browser -->|operational GET overlays| OpsAPI
  Operator --> Capture
  Capture --> Runtime --> Detector --> Policy --> Gateway
  Runtime --> OpsStore
  Detector --> OpsStore
  Policy --> OpsStore
  Gateway --> OpsStore
  Operator --> State
  OpsStore --> OpsAPI
  State --> OpsAPI
  Gateway -.->|separately authorized only| S8[S8 worker; unavailable here]
```

### Offline application startup

`service.api.create_app(service=None)` constructs a `DecisionService`, a
`DemoFixtureLoader`, and a separate `OperationalEventStore` beneath the
configured runtime directory. It mounts the static console and exposes the
frozen decision/demo routes. Its module-level `app` falls back to the
operational app only when Torch is unavailable; an explicit `create_app()`
still has the strict offline artifact behavior.

### Operational application startup

`service.operational_api.create_operational_app(runtime_dir)` creates an
`OperationalEventStore`, `LifecycleLedger`, deferred `AdaptationPipeline`,
append-only `DeceptionEvidenceStore`, and a stopped loopback deception
provider. Construction opens no capture socket, starts no worker, and cannot
mutate networking. `operational_v1.service` is the supervised owner of the
runtime state, optional B5 sniffer, bounded queue, verified operational model,
and atomic state/metrics files.

### Runtime modes

| Mode | Source | Model path | Action boundary | Provenance |
|---|---|---|---|---|
| Offline app/demo | Built-in governed fixtures or submitted 115-vector | Frozen IF/AE artifacts | `SIMULATED_OFFLINE` | Fixture/source identifier; not live capture. |
| `operational-replay` | Replay/fixture callback | Verified operational artifact | Simulated gateway | `OFFLINE_REPLAY` / `REPLAY`. |
| `passive-live` | Authorized B5 callback on sealed `ha-r0` | Verified operational artifact | Simulated gateway | `LIVE_PACKET_OBSERVATION` / `ACTUAL_LIVE` only after readiness and authorization. |
| `authorized-lab` | Authorized passive source | Verified operational artifact | Still simulated unless a separate action boundary is supplied | Live source label; enforcement remains unavailable in this release. |

The API process itself never starts a capture worker and never invokes S8.

## 3. FastAPI endpoint inventory

The full machine-readable route inventories are in the two OpenAPI snapshots.
The following matrix records the ownership and design significance of every
application route. Function names refer to the checked-in factories.

### Offline `service.api.create_app`

| Method/path | Owner/function | Inputs and response | Persistence/mode | Dashboard suitability and risk |
|---|---|---|---|---|
| `GET /` | `get_console` | HTML file response | Static asset | Reusable shell; served by either app. |
| `GET /health` | `get_health` | None → `HealthResponse` | DecisionService health + offline store | Good liveness/readiness indicator, but offline semantics. |
| `GET /v1/runtime/capabilities` | `get_capabilities` | None → `RuntimeCapabilities` | Governed devices/seeds/policies/context; 115-feature contract | Supports offline filters; must not be used as live capability discovery. |
| `POST /v1/demo/policy-simulation` | `policy_simulation` | `PolicySimulationRequest` → simulation record | Hypothetical policy only; optional event-store persistence/idempotency | Safe demo control; never inference or action. |
| `GET /v1/demo/policy-simulations` | `list_policy_simulations` | `correlation_id`, `limit`, `offset` | Event-store history | Paginated simulation history. |
| `GET /v1/failures` | `list_failures` | `correlation_id`, `limit`, `offset` | Offline failure records | Useful error panel; not operational lifecycle. |
| `GET /v1/operational/events` | `list_operational_events` | `limit`, `offset` | Separate operational SQLite | **Finding:** aggregate `source_label` is hardcoded to `LIVE_PACKET_OBSERVATION`; this app is explicitly offline. Must be corrected or removed before a unified live view. |
| `GET /v1/operational/health` | `operational_health` | None | Separate operational SQLite; static not-authorized fields | Status overlay only; hardcoded engineering boundary is appropriate, source labeling is not. |
| `GET /v1/operational/actions` | `list_operational_actions` | `limit`, `offset` | Operational action lifecycle | Read-only; simulated/not-authorized. |
| `GET /v1/stages` | `list_stages` | correlation/stage/limit/offset | Offline stage records | Six-stage offline inspector; absent for operational events. |
| `GET /v1/devices` | `list_devices` | None → 9 governed IDs | Constants | Offline-only inventory. |
| `GET /v1/demo/fixtures` | `list_fixtures` | None → fixture metadata | Fixture loader; may require artifact | Offline-only and artifact-dependent. |
| `POST /v1/decisions` | `evaluate_decision` | `DecisionRequest` (115 list/dict, schema hash, device/context/policy) → `DecisionResponse` | Frozen IF/AE scoring; optional event persistence | Research/demo path; never accept live 18-feature events. |
| `POST /v1/demo/run` | `run_demo_fixture` | `DemoRunRequest` row 0–9/device/context/policy → `DecisionResponse` | Built-in Danmini fixture, optional persistence | Primary offline demo action; labels must remain `OFFLINE_DEMO`. |
| `GET /v1/events` | `list_events` | limit/offset/device/final_action → `EventListResponse` | Persisted offline decisions | Offline event table with filters. |
| `GET /v1/events/{event_id}` | `get_event` | path ID → event detail | Offline event store | Offline detail view only. |

Offline error handlers sanitize tracebacks/paths and return `mode=OFFLINE_DEMO`
and `action_mode=SIMULATED_OFFLINE`. Validation for decision/demo inputs can
write a failure record and correlation header.

### Operational `service.operational_api.create_operational_app`

| Method/path | Owner/function | Inputs and response | Persistence/mode | Dashboard suitability and risk |
|---|---|---|---|---|
| `GET /` | `console` | HTML file response | Static asset | Same shell, but not the offline route contract. |
| `GET /health` | `health` | None → SQLite/service health | Operational store | Safe liveness; no capture start. |
| `GET /v1/operational/health` | `operational_health` | None → `HOMENET_AISS_OPERATIONAL_HEALTH_V1` | State/metrics JSON + operational SQLite | Primary live/replay status endpoint; unknown values remain `UNKNOWN`/`UNAVAILABLE`. |
| `GET /v1/operational/status` | `operational_status` | None → state-file view | `service-state.json` | Primary lifecycle/status endpoint. |
| `GET /v1/operational/events` | `operational_events` | limit/offset | Operational SQLite; provenance derived from validated label | Primary event feed; no time/device/action filters or event detail. |
| `GET /v1/operational/actions` | `operational_actions` | limit/offset | Operational action lifecycle table | Read-only transitions; cannot submit actions. |
| `GET /v1/operational/lifecycle` | `operational_lifecycle` | limit (1–1000) | JSONL `LifecycleLedger` | Read-only M4 lifecycle evidence. |
| `GET /v1/adaptation/status` | `adaptation_status` | None | Adaptation audit directory/status | Deferred gate; no mutation endpoint. |
| `GET /v1/deception/health` | `deception_health` | None | Stopped loopback provider | Shows `NOT_AUTHORIZED`, `network_effect=NONE`. |
| `GET /v1/deception/sessions` | `deception_sessions` | None | Provider session memory | Empty/stopped by default; not durable historical search. |
| `GET /v1/deception/evidence` | `deception_evidence_events` | limit/offset | Append-only hashed evidence store | Read-only integrity/pagination; no time/type/search filters. |
| `GET /v1/runtime/capabilities` | `capabilities` | None | Static operational capability contract | Deliberately empty device/seed/context lists; no frozen demo coupling. |
| `GET /v1/devices` | `devices` | None → `[]` | Static compatibility response | Prevents operational app from exposing offline devices. |
| `GET /v1/events` | `events` | limit/offset → empty page | Compatibility response | Prevents cross-store mixing; shared console therefore has an integration gap. |
| `GET /v1/failures` | `failures` | limit/offset → empty page | Compatibility response | Same gap; operational failure state is in health/state/log files. |

There are no operational POST/PUT/PATCH/DELETE routes. The application is
read-only by construction.

### Schema and error observations

`PolicySimulationRequest` is strict (`extra=forbid`) and binary IF/AE/V/D with
optional persistence/idempotency. `DecisionRequest` requires a governed device,
finite 115 values, the frozen schema header hash for list input, governed AE
seed, context and policy. `DemoRunRequest` is bound to the governed fixture.
Operational responses are mostly deliberately untyped dictionaries; the
schema names are embedded in response payloads rather than generated Pydantic
models. This is adequate for the current read-only boundary but makes client
code generation and compatibility checks weaker than the offline app.

## 4. Frontend audit

### Stack and layout

The console is a three-file, dependency-free vanilla browser application:

* `index.html` defines one console page: header/status strip, device/filter
  sidebar, overview metrics, six-stage decision pipeline, event table, selected
  event/provenance inspector, policy matrix, and operational status/history.
* `app.js` owns a small in-memory state object, a fetch wrapper, rendering via
  DOM APIs and `textContent`, modal submission for the demo/policy controls,
  event selection/filtering, and error/empty states.
* `app.css` supplies the dark monospace visual system and responsive breakpoints
  at 1050px and 600px; table overflow is retained on narrow screens and
  `prefers-reduced-motion` disables animations.

No React/Vue/Svelte framework, package manager, chart library, bundler, source
map, service worker or additional page/component exists. Browser API usage is
standard `fetch`, DOM events, CSS grid/flex and `setInterval`; it is suitable
for current Chromium/Firefox-class browsers but has no compiled compatibility
target or automated browser test in this repository.

### Client request/polling behavior

`app.js` fetches, in order, `/v1/health`, `/v1/runtime/capabilities`,
`/v1/devices`, `/v1/events`, `/v1/failures`, `/v1/operational/health`,
`/v1/operational/events`, `/v1/operational/actions`, and `/v1/stages` for the
selected event. It polls every 3 seconds, serializes refreshes with a
`refreshInProgress` flag, and shows degraded/offline status on errors. It does
not use SSE/WebSocket, cursor/event IDs, cache validators, backoff, or request
cancellation.

### What is accurate and reusable

* Safe DOM rendering uses `textContent` and created elements rather than HTML
  interpolation for event data.
* The event table, filters, selected-event inspector and six-stage history are
  useful offline-demo components.
* Loading/empty/error states and reduced-motion styles are present.
* The 3-second polling loop can be retained for a low-rate status screen after
  its data-source contract is made explicit.

### Offline assumptions and misleading labels

The primary panels are hard-wired to the offline 115-feature demonstration:
  governed nine-device inventory, 115-feature pipeline cards, IF/AE scores,
  fixture demo buttons, offline event filtering, and six offline stages. The
  operational endpoint overlay exposes a separate 18-feature pipeline but does
  not expose detector score/threshold in the operational API (both are `null`),
  and the operational app returns empty compatibility devices/events/failures.

The label `REAL_MODEL_INFERENCE / OFFLINE_REPLAY` is ambiguous: it combines
model-inference wording with a replay source and sits beside `OFFLINE_DEMO` and
`SIMULATED_OFFLINE`. It should become source-specific labels such as
`OFFLINE_DEMO`, `OFFLINE_REPLAY`, `LIVE_PACKET_OBSERVATION`, `SHADOW_NO_ACTION`,
and `NOT_AUTHORIZED`, each rendered from an API provenance field. The console
must never imply that a fixture decision is live packet inference or that an
action receipt is kernel enforcement.

### Accessibility, security and performance observations

Focus-visible styling, semantic tables/buttons, labels and responsive layouts
are present. A future pass should verify keyboard modal focus trapping, screen
reader announcements for polling updates, table header associations, color
contrast and reduced-motion behavior with an automated browser audit.

The current DOM construction avoids the principal reflected-XSS risk, but the
future log explorer must continue to render untrusted event text as text and
must not expose raw packet bodies or deception payloads. Three-second full-page
polling is acceptable for a demo-sized store but will duplicate reads and
rerender the table as history grows; cursor pagination, bounded windows and
incremental updates are required before unattended operation.

## 5. Telemetry, persistence and chart feasibility

`OperationalMetrics` is process-local until snapshots are written. It retains
bounded counters, gauges, a maximum-4096 sample deque per latency series,
`resource.getrusage` CPU/RSS, and explicit last-value fields. The service writes
atomic `metrics.json` approximately once per second and writes atomic
`service-state.json`; `service.log` is append-only text. SQLite uses WAL and
`synchronous=FULL` for operational event/action records.

Available metrics include submitted/processed packets, application queue drops,
parse errors, emitted/complete/incomplete windows, database commits, action
dispatches, queue depth/high-water, capture session ID, timestamp origin,
socket readiness, kernel packets/drops (`UNKNOWN` when unsupported), latency
series (metadata-to-window, extraction, detector, policy, dispatch, database,
end-to-end and API), CPU user/system seconds, and peak RSS. Runtime state adds
model schema/version/artifact digest, interface/filter, source provenance,
capture state and failure reason.

This supports current-session summary cards and bounded p50/p95/p99 charts.
It does not support historical time-series charts after rotation/restart,
arbitrary time-range queries, per-device throughput, detector score history,
threshold history, action latency history, watchdog series, or API request
latency history beyond the in-memory/snapshot fields. Unsupported kernel values
must remain `UNKNOWN`, never plotted as zero.

Raw persisted sources are distinct: operational event rows, action lifecycle
rows, lifecycle JSONL, deception evidence JSONL/hash chain, adaptation audit
records, state/metrics snapshots, and external immutable experiment evidence.
The API currently exposes only selected operational/action/lifecycle/deception
views; it does not expose process stdout/stderr or arbitrary experiment files.

## 6. Log/event exploration audit

| Source | Durable? | Current API | Correlation/filtering | Sensitive-data boundary |
|---|---|---|---|---|
| Operational event rows | SQLite/WAL | `/v1/operational/events` | limit/offset only; ordered by creation time | Structured feature/provenance/action metadata; no packet bodies. |
| Action lifecycle rows | SQLite/WAL | `/v1/operational/actions` | limit/offset only; at-most-once `action_id:state` | Authorization/reference fields require redaction policy in any future UI. |
| Runtime state/metrics | Atomic JSON | `/v1/operational/health`, `/status` | Latest snapshot only | PID/interface/filter/model digest are operational metadata. |
| Lifecycle ledger | JSONL | `/v1/operational/lifecycle` | limit only | Structured M4 transition records. |
| Deception sessions | Provider memory | `/v1/deception/sessions` | No filters; empty while stopped | Session identity only; listener remains not authorized. |
| Deception evidence | Append-only hashed store | `/v1/deception/evidence` | limit/offset + integrity | Hashed interaction metadata; payload exposure must remain bounded. |
| Adaptation audit | Durable adaptation directory | `/v1/adaptation/status` only | No event API | RQ3/adaptation remains deferred. |
| Failure records | Offline event store | Offline `/v1/failures`; operational compatibility route is empty | correlation/limit/offset offline only | Sanitized error text. |
| Process logs | `service.log`/stdout/stderr | Not exposed | None | Must not be dumped into browser without sanitization. |
| Experiment evidence | External project-controlled paths | Not exposed | Manifest/index driven | Immutable research evidence, not an operational query source. |

Minimum future read-only log-explorer API (M6 implementation decision, not
implemented here):

* `GET /v1/operational/events/{event_id}` with immutable event detail and
  source/provenance enforcement.
* Cursor-based `GET /v1/operational/events` filters for time interval, device,
  source label, action, severity/status and correlation ID.
* A common paginated lifecycle/failure endpoint with event type and severity.
* `GET /v1/operational/metrics` for bounded current-window series and explicit
  units/unknowns, rather than parsing health payloads in the browser.
* An evidence-manifest endpoint returning references and hashes only, never raw
  packet/deception bodies.

All remain read-only and must preserve `NOT_AUTHORIZED` enforcement.

## 7. Integration findings and risks

1. **Two-app console mismatch (high):** one static console targets offline
   POST/demo and 115-feature routes while the operational app intentionally
   supplies only read-only telemetry and empty compatibility routes. Serving
   the console from the operational app therefore renders an empty offline
   view and makes demo buttons fail with 404. A future dashboard must select a
   mode-specific route adapter or a deliberate composition gateway.
2. **Offline operational provenance label (high):** `service.api` hardcodes
   `/v1/operational/events` aggregate `source_label=LIVE_PACKET_OBSERVATION`
   even though its app description and action mode are offline. This is a
   schema-integrity defect to repair before a unified live view; this audit
   intentionally leaves production source unchanged.
3. **Provenance rendering (high):** the browser currently derives labels from
   endpoint context and text, not a single immutable source contract. Future
   UI must display `source_label`, `source_provenance`, capture session,
   authorization/qualification status and enforcement status together.
4. **Historical telemetry (medium):** metrics are snapshots, not a retained
   time-series store. Chart requirements need a bounded retention design.
5. **Operational detail/search (medium):** no event detail, date/device/action
   filters or cursor pagination exists for operational records.
6. **Action semantics (high):** M5-L3 is inconclusive and production
   enforcement is not authorized. UI must show this as a gate/result, never as
   a successful RATE_LIMIT capability.
7. **Artifact availability (medium):** offline fixture/model endpoints depend
   on governed artifacts. Empty/error states must preserve the artifact gate,
   not substitute generated data.
8. **Browser verification (medium):** no automated browser/accessibility or
   cross-browser suite is present.

## 8. Reuse/refactor/replacement recommendation

| Area | Recommendation for M6 | Reason |
|---|---|---|
| Static shell, typography, responsive CSS | Reuse with accessibility review | Dependency-free and already bounded. |
| Offline demo event table/inspector | Retain as a separate `OFFLINE_DEMO` view | It is useful and contractually distinct. |
| Operational status cards | Refactor behind an explicit operational API client | Current overlay is the only shared piece. |
| Operational event feed | Replace route assumptions, add provenance/detail/cursor contract | Current compatibility routes are empty. |
| Six-stage offline pipeline | Retain as research/demo inspector, not live pipeline | 115-feature stages do not represent operational 18-feature windows. |
| Three-second polling | Reuse for initial bounded demo; later add cursor/backoff | Avoid a new streaming architecture before requirements are chosen. |
| Charts | Add only after retention/units contract is selected | Current data supports summaries, not history. |
| Log explorer | New read-only view/API adapter | No existing unified query surface. |
| Framework/build system | Defer decision to owner | No evidence yet that a framework is needed. |

## 9. Architecture options for owner decision

| Option | Shape | Benefits | Costs/risks | M6 Phase 1 suitability |
|---|---|---|---|---|
| A. Two explicit views in one static shell | Offline and operational tabs with separate clients/contracts | Minimal change; strongest provenance separation | Some duplicated components; no unified search | **Recommended default** for first implementation. |
| B. Read-only composition API | A new server-side facade returns mode-tagged offline + operational sections | One browser contract and unified navigation | New API surface, aggregation/error semantics, more tests | Viable after owner approves contract. |
| C. Separate offline and operational pages/apps | Keep factories and assets independently deployed | Maximum isolation and truthful labels | Less convenient demo, duplicated styling | Safest if mixed-mode confusion is unacceptable. |
| D. Framework rebuild | Introduce SPA/build pipeline and typed client | Better component/testing ecosystem | Dependency/build/security scope expansion | Not justified by this audit; defer. |

No option authorizes live enforcement or changes frozen research gates.

## 10. Proposed M6 acceptance gates (for future implementation)

* Every displayed record has an API-derived source label/provenance and cannot
  be reclassified by client text.
* Offline 115-feature decisions, operational 18-feature observations and
  simulated/action-layer receipts occupy separate views and counters.
* Operational routes remain read-only; enforcement remains `NOT_AUTHORIZED`.
* Unknown kernel/drop/resource values render as `UNKNOWN`/`UNAVAILABLE`.
* Empty, stale, failed, artifact-missing and restart states are explicit.
* API responses are versioned and cursor/pagination behavior is tested.
* Dashboard tests cover provenance, mode separation, XSS-safe rendering,
  restart/stale state and error handling.
* No source changes are accepted until the owner selects an architecture and
  approves the API additions.

## 11. Verification performed

Read-only checks performed for this audit:

* `git status --short --branch` and `git rev-parse HEAD` — clean branch at the
  audited commit.
* Route enumeration and OpenAPI generation for both factories — 15 offline
  application paths and 14 operational application paths (excluding static,
  root-console and docs metadata), with snapshots committed beside this report.
  A fresh `app.openapi()` comparison against both snapshots was equal at
  verification time.
* Source inspection of `api.py`, `operational_api.py`, `schemas.py`,
  `operational_v1/service.py`, `runtime.py`, `metrics.py`, `store.py`,
  `pipeline.py`, ingestion/deception/adaptation/executor boundaries, and
  static assets.
* Existing focused API/console/operator/M4 tests were executed with
  `PYTHONPATH=src /home/user/Documents/homenet-aiss/.venv/bin/pytest -q
  tests/test_service_and_api.py tests/test_operational_v1_api.py
  tests/test_web_console.py tests/test_operator_service.py
  tests/test_runtime_launcher.py tests/test_m4_closed_loop.py
  tests/test_m0_m4_integrated_harness.py`: **62 passed** in 61.83 seconds.
  Pytest reported 6,661 deprecation warnings (FastAPI/Starlette/httpx and
  NumPy/joblib); no test failed. A compact TestClient probe returned 200 for
  the documented health/capability/event/device routes in both factories.
  No privileged operation, live capture, namespace mutation, model training,
  or enforcement was performed.

The next step is an owner design decision. This document intentionally stops
before M6 implementation.
