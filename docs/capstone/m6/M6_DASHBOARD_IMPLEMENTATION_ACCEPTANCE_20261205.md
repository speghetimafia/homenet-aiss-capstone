# M6 Dashboard Implementation Acceptance

Status: `MERGED_ACCEPTED_WITH_DOCUMENTED_LIMITATIONS` (final release accepted by PR #23; see `M6_FINAL_RELEASE_ACCEPTANCE_20261205.md`)
> **Release note — 2026-12-05:** This implementation report is retained as the incremental M6 delivery record. The final M6 audit was merged to `main` by PR #23 at `905657a69059aff585d85bb278e755f738d25139`. The controlling final decision is in [M6_FINAL_RELEASE_ACCEPTANCE_20261205.md](M6_FINAL_RELEASE_ACCEPTANCE_20261205.md). M6 is accepted only as rootless/read-only dashboard engineering; live capture, detector effectiveness and autonomous enforcement remain outside this acceptance.


Implementation baseline: `e736205c5634cfbae638c09e4c1e0179403e0f83` (normal
merge of current `origin/main`); final audit amendments are recorded in
`M6_FINAL_RELEASE_ACCEPTANCE_20261205.md`.

This increment delivers the read-only M6 operator console on the `feat/m6-dashboard`
branch. It does not enable live packet inference, kernel enforcement, S8 actions,
or any privileged networking operation.

## Product boundary

The console is a local, source-labelled evidence viewer for two supported modes:

- `OFFLINE_DEMO` / `SIMULATED_OFFLINE`: governed fixture inference and policy simulation.
- `LIVE_PACKET_OBSERVATION`: only when an operational event was actually persisted
  with the validated live source label.

Experimental shadow output remains `SHADOW_NO_ACTION`; enforcement remains
`NOT_AUTHORIZED`. The UI never submits an action, starts a worker, or invokes a
firewall route.

## Implemented surface

- Overview: service state, retained event count, latest decision, source boundary,
  timeline and recent activity.
- Network monitoring: current counters and an explicit unsupported-history state;
  no fabricated historical telemetry.
- Detection and policy: model/provenance state, decision inspector and policy
  boundary.
- Action lifecycle: read-only lifecycle table and unavailable enforcement state.
- Deception evidence: provider health/session/evidence view with safe stopped state.
- Event explorer: bounded source/action/status filters and detail panel.
- Offline research demo: existing governed fixture, stage history, lab shadow and
  policy-simulation workflows preserved.

The frontend uses safe DOM construction (`textContent`/DOM nodes), visibility-aware
3-second polling, hash-addressable views, keyboard focus styles, and responsive
layouts at desktop, tablet and mobile widths. The visual system follows the M6
owner decisions: graphite neutral ramp, restrained yellow signal accent, 4px
spacing rhythm, no gradients/glows/emoji, and explicit `UNKNOWN`/empty states.

## Provenance repair

`GET /v1/operational/events` and the new detail route
`GET /v1/operational/events/{event_id}` derive provenance from the validated source
label on the server. Client-supplied or stored `source_provenance` fields cannot
upgrade an offline replay to live observation. Unknown labels remain `UNKNOWN`.
Both APIs provide bounded source-label/provenance filtering. Offline mode now also
exposes read-only deception health/evidence routes so the console does not turn a
missing endpoint into an ambiguous operational state.

## Verification

Trusted artifact root used for tests (outside the repository):
`/home/user/Documents/homenet-aiss`.

Focused and integration regression command:

```text
HOMENET_AISS_RESOURCE_ROOT=/home/user/Documents/homenet-aiss \
PYTHONPATH=src:. .venv/bin/pytest -q \
  tests/test_web_console.py tests/test_operational_v1_api.py \
  tests/test_service_and_api.py tests/test_operator_service.py \
  tests/test_demo_runtime.py tests/test_demo_fixture_loader.py \
  tests/test_operational_v1.py --disable-warnings
```

Result: `102 passed` (the trusted model artifact is intentionally external and
not copied into Git).

Additional checks:

- `node --check src/homenet_aiss/service/static/app.js` — passed.
- Playwright browser probe against a local service — passed at 1440, 1280, 1024,
  768 and 390 pixel widths; zero console errors; zero missing API requests; no
  horizontal overflow. Evidence: `/home/user/HN-AISS-M6-BROWSER-20261205-023400/`.
- Provenance regression tests cover tampered replay metadata and unrecognized
  source labels.
- `git diff --check` — passed.

Without the external trusted artifact root, two pre-existing launcher tests fail
because `experiments/track_a/.../preprocessor.joblib` is intentionally ignored;
no artifact was regenerated or committed.

## Evidence and limitations

The browser evidence directory is outside Git and is preserved as local handoff
evidence. No manuscript files, sealed S9/Milestone A evidence, frozen models,
thresholds or research findings were changed. No privileged operations were run.

The console does not claim detector effectiveness, live-source qualification,
autonomous containment, historical metric availability, or production readiness.
Those remain gated by the existing research and operational contracts.

The implementation is ready for the next dashboard review and for a separately
authorized live-source workstream; it is not an authorization to begin that work.

## M6.1 chart increment

The supervised operational service now samples counters and gauges once per
service-loop interval into a bounded SQLite `MetricHistoryStore` (20,000 rows by
default). `GET /v1/operational/metrics/history` returns source/session-bound
samples and derives submitted/processed/application-drop rates only across
valid elapsed intervals. Counter rollover, restart and source changes are
represented as gaps. Kernel drops, when unsupported, remain `UNKNOWN`.

The dashboard adds packet throughput, queue depth/high-water, loss summaries,
latency percentile, operational score/threshold, categorical risk and
source-separated action charts. Native SVG keeps the client lightweight and
tooltips expose real timestamps/units. Empty, idle, mixed-source and unknown
states remain explicit. The offline application returns an unavailable history
rather than inventing samples.

## M6.2 end-to-end backend integration and browser validation

M6.2 integrates the supervised `operational-replay` backend, SQLite event and
metric stores, read-only operational FastAPI (`service.operational_api`), and
browser console without mocks or privileged operations.

### Root causes identified and fixed

1. **Runtime/DB path mismatch**: `operator_cli.py` defaulted `runtime_dir` to
   `runtime_data/operator` and `db` to `runtime_data/operational_events.sqlite3`,
   while `service.operational_api` hardcoded `runtime_data` and ignored
   `HOMENET_AISS_RUNTIME_DIR` / `HOMENET_AISS_OPERATIONAL_DB`. Fixed both to
   default consistently to `<runtime_dir>/operational_events.sqlite3`, added env
   support and CLI flags (`--host`, `--port`, `--runtime-dir`, `--db`) to
   `operational_api.main`, and added the safe rootless launcher
   `scripts/homenet-aiss-operational.sh`.
2. **Missing replay feeder**: `OperationalService.run()` in
   `operational-replay` mode did not submit replay packets. Added `--replay-input`
   (`.pcap`/`.jsonl`) and `--replay-interval-ms` support with fail-closed input
   validation, bounded queue submission, EOF `OperationalRuntime.flush()`,
   correlated M4 `LifecycleLedger` stage persistence, consistent
   `source_provenance="OFFLINE_REPLAY"`, and preserved model provenance across
   `STOPPING`/`STOPPED` state transitions.
3. **Cross-process lifecycle sync and history truncation**:
   `LifecycleLedger.list()` now syncs incremental JSONL appends across processes
   with SHA-256 verification, and `MetricHistoryStore.list_samples()` uses a
   newest-first subquery (`ORDER BY sample_sequence DESC LIMIT ?` re-sorted ASC)
   so long-running or restarted sessions never truncate newer metric samples.
4. **Operational FastAPI vs frontend integration**: `app.js` now detects
   `LIVE_OPERATIONAL_V1` mode, skips offline-only `/v1/lab/*` polls (eliminating
   404s), drives Overview/Recent Activity/Decision Timeline/Event Explorer from
   `/v1/operational/events` + `/v1/operational/lifecycle` +
   `/v1/adaptation/status`, fixes fractional SVG Y-axis scaling (`autoRange` for
   scores and latency), breaks SVG paths at runtime/session/gap boundaries,
   supports clickable score rows and operational 18-feature detail inspection,
   and adds `[hidden] { display: none !important; }` and `.activity-row` dark
   surface styling in `app.css`.

### Supported rootless startup and configuration

- **Runtime directory**: `/home/user/Documents/homenet-aiss-m6/runtime_data/operator`
- **Operational events DB**: `/home/user/Documents/homenet-aiss-m6/runtime_data/operator/operational_events.sqlite3`
- **Metrics history DB**: `/home/user/Documents/homenet-aiss-m6/runtime_data/operator/metrics_history.sqlite3`
- **Lifecycle ledger**: `/home/user/Documents/homenet-aiss-m6/runtime_data/operator/closed-loop/events.jsonl`
- **Verified model**: `/home/user/HN-AISS-R3-STAGE-A-20261204-tBZ5bY/operational-model.joblib`
  (SHA-256 `0fb0e241c6b91233400b3dfedab1c7a0acd9461157e0476d57c3fa52a8ce16a7`,
  `LIVE_OPERATIONAL_V1_IF_MODEL_2026-12-04`, `LIVE_OPERATIONAL_V1_IF_001`,
  `LIVE_OPERATIONAL_V1_FEATURES_2026-12-04`, threshold `0.1416955166300703`)
- **Replay input**: `/home/user/HN-AISS-BENIGN-20261201T204725Z-I6Yvid/test.pcap` (90 ICMP packets, 10 five-second windows)
- **Dashboard URL**: `http://127.0.0.1:8000/` (loopback-only FastAPI `operational_api`)
- **Ownership**: `scripts/homenet-aiss-operational.sh` verifies `/proc/<pid>/stat` starttime + cmdline for both `operational_v1.service` (`service.owner.json`) and `operational_api` (`api.owner.json`).

```bash
export HOMENET_AISS_RUNTIME_DIR=/home/user/Documents/homenet-aiss-m6/runtime_data/operator
export HOMENET_AISS_OPERATIONAL_DB=/home/user/Documents/homenet-aiss-m6/runtime_data/operator/operational_events.sqlite3
export HOMENET_AISS_OPERATIONAL_MODEL=/home/user/HN-AISS-R3-STAGE-A-20261204-tBZ5bY/operational-model.joblib
export HOMENET_AISS_OPERATIONAL_MANIFEST=/home/user/HN-AISS-R3-STAGE-A-20261204-tBZ5bY/operational-model-manifest.json
export HOMENET_AISS_REPLAY_INPUT=/home/user/HN-AISS-BENIGN-20261201T204725Z-I6Yvid/test.pcap
export HOMENET_AISS_REPLAY_INTERVAL_MS=60
export HOMENET_AISS_SERVER_PORT=8000
./scripts/homenet-aiss-operational.sh start
```

### Verification and screenshots

- Regression suite (`HOMENET_AISS_RESOURCE_ROOT=/home/user/Documents/homenet-aiss PYTHONPATH=src:. .venv/bin/pytest -q ...`): **128 passed**.
- `node --check src/homenet_aiss/service/static/app.js`: **passed**.
- Headless Chromium (Playwright) validation against `http://127.0.0.1:8000/` across all 7 views and widths `1440, 1280, 1024, 768, 390`: **0 console errors, 0 page errors, 0 failed API requests, 0 horizontal overflow**. Note: Antigravity's Chrome DevTools `browser` subagent could not attach because `/home/user/.config/google-chrome/DevToolsActivePort` was not enabled on the user's running Chrome session (`chrome://inspect/#remote-debugging`), so real headless Chromium via Playwright was used and screenshots were visually inspected.
- Saved screenshots: `/home/user/HN-AISS-M6-BROWSER-M62/` (`overview-desktop.png`, `monitoring.png`, `detection.png`, `actions.png`, `deception.png`, `events.png`, `offline.png`, `overview-1280.png`, `overview-1024.png`, `overview-768.png`, `overview-mobile-390.png`, `browser-report.json`).
- End-to-end correlated trace example: session `PCAP-REPLAY-4f1f899507b6cd09` → window `33ee03d3ef1c410dfab831d8:359231646` → 18-feature digest `6e02412f37ac8f065487c46c73379273834f004c0743250eb3fd3e20ce3b351a` → detector score `0.131081` (`<= 0.141696`) → policy `MONITOR` (`OBSERVED_BASELINE`, `validated_for_action=false`) → simulated receipt `HN-AISS-OPS-RECEIPT-6c63e5a92a2aa252e155` (`SIMULATED_OFFLINE`, `NO_NETWORK_EFFECT`) → SQLite event `HN-AISS-OPS-13c919999a92c1b4916afe79` → `/v1/operational/events` + dashboard Event Explorer & Detection charts.
- Limitations: `LIVE_CAPTURE_QUALIFICATION = NOT_EXECUTED` and `AUTONOMOUS_ENFORCEMENT = NOT_AUTHORIZED` in this M6.2 rootless demonstration. All 10 windows of the benign `test.pcap` replay scored below the operational threshold (`MONITOR`); anomalous `BLOCK_CONTAIN_PROPOSED` visual rendering on real traffic requires a separately approved workload.

## M6 final audit addendum (2026-12-05)

The final audit merged current `origin/main` normally and repaired two
retention/query correctness gaps. Operational event filtering and counts now
execute in SQLite over the complete retained dataset, including offsets beyond
the first 500 records. Metric retention evicts complete snapshot groups under
the 20,000-row bound and migrates pre-M6 tables with a per-row legacy snapshot
identity. The launcher test keeps the caller's explicit trusted artifact root;
no ignored research artifact is copied into the checkout.

Focused M6/runtime verification passed **131 tests** with one warning. The
full checkout rerun on the pushed implementation collected 618 tests:
**580 passed, 38 governed artifact/workload failures, 1 skipped**. The exact
classification and limitations are in
[`M6_FINAL_RELEASE_ACCEPTANCE_20261205.md`](M6_FINAL_RELEASE_ACCEPTANCE_20261205.md).

Fresh Playwright checks against the loopback operational service covered all
seven views at 1440, 1280, 1024, 768 and 390 pixels with zero console/page/API
errors and no horizontal overflow. Browser screenshots were preserved outside
Git under `/home/user/HN-AISS-M6-FINAL-BROWSER-20261205/`; prior M6.2 sealed evidence
remains preserved. Current host sudoers contents were not readable without
privilege; a noninteractive sudo check was denied, so
`HOST_SUDO_CURRENT_STATE=UNVERIFIED` and the historical cleanup record remains
the only committed security evidence.

## Source-level audit supersession — 2026-12-05

The clean `origin/main` audit run collected **619** tests and completed with
**580 passed, 38 governed frozen-input failures, and 1 skipped**. Focused
M0–M6/action/runtime checks completed **282 passed, 1 skipped**. Raw logs and
browser evidence are preserved at
`/home/user/HN-AISS-SOURCE-AUDIT-20261205-7b84eae/`; see
`docs/capstone/SOURCE_LEVEL_AUDIT_20261205.md` for the exact classification.
