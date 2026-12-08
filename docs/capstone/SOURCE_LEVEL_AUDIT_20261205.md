# HomeNet-AiSS source-level audit — 5 December 2026

## Scope and baseline

This audit was performed in a clean worktree created from `origin/main` at
`7b84eae6671182a2583b02d5e6051e60e4d89260`, on branch
`audit/source-level-20261205`. The dirty manuscript worktree and its protected
files were not modified. No sudo, live capture, namespace, firewall, tc, DNAT,
model-training or artifact-regeneration operation was performed.

The audit covers the shipped M0–M6 source, APIs, dashboard, tests, packaging,
control documents and available evidence references. Historical acceptance
records remain historical; this document records only observations reproduced
from the current checkout.

## Executive decision

The repository is source-consistent for the accepted **rootless/read-only M6
engineering scope** after the two audit repairs recorded below. The operational
dashboard and replay runtime are testable and the focused M0–M6/action suite is
green. The full suite is **not all-green** because governed research inputs are
not present in a clean source checkout:

* **619 collected; 580 passed; 38 failed; 1 skipped; 29,730 warnings**.
* The 38 failures are confined to frozen model/workload/portability inputs and
  their dependent environment guards. They were not skipped, regenerated or
  weakened.
* Research and safety decisions are unchanged: M5-L3 remains
  `INCONCLUSIVE_KERNEL_COUNTERS`, RQ3 is deferred, B6-B2 is `NO-GO`, detector
  effectiveness is `NOT_VALIDATED`, and production enforcement is
  `NOT_AUTHORIZED`.

This is an engineering audit result, not scientific validation or live-system
qualification.

## Architecture and dependency inventory

### Offline application (`service.api.create_app`)

The offline application owns the frozen 115-feature demonstration and its
SQLite event/failure stores. It exposes `/health`, runtime capabilities,
governed fixture/demo decision routes, hypothetical policy simulation,
offline event/stage/failure queries, deception boundary status, and compatibility
views of the operational store. Model loading is digest- and schema-checked by
`demo/artifact_resolver.py`; no packet capture or privileged action is invoked
by the app.

### Operational application (`service.operational_api.create_operational_app`)

The operational app reads the supervised `operational_v1` runtime state,
SQLite event/action stores, lifecycle JSONL, deception evidence and bounded
metric history. It has no mutation or action-submission route. Event paging and
source/provenance filtering are performed in SQLite over the full retained
dataset. Provenance is derived from the validated `source_label`; a replay
record cannot be upgraded to live observation and unknown labels remain
`UNKNOWN`.

### Runtime, persistence and metrics

`operational_v1/runtime.py`, `service.py`, `cli.py` and
`operator_runtime.py` provide owner-checked process lifecycle, restart and
bounded shutdown. `OperationalEventStore` and the offline `EventStore` use
atomic SQLite transactions and idempotent identities. `MetricHistoryStore`
stores timestamped samples with explicit validity/provenance, migrates the
legacy table, and evicts complete `snapshot_id` groups under the 20,000-row
bound. Counter rates reset at runtime/session/source boundaries.

### Ingestion and feature/provenance boundaries

`ingestion/sniffer.py` and `capture_backend.py` provide B5 bounded capture,
queue accounting, lifecycle finalization and backend snapshots. `r3_*` modules
seal qualification identity, timestamp and loss evidence. The packet feature
adapter and stream statistics are retained for the separately gated canonical
115-feature research path; the accepted operational runtime uses its
independently versioned 18-feature window contract. No source claims canonical
115-feature live equivalence.

### Detector, policy and action boundary

`operational_v1/pipeline.py`, `detector.py` and `policy.py` implement the
operational IF score and contextual proposal path. `action_boundary.py` and
`service/live_integration_boundary.py` are fail-closed and default to
`SIMULATED_OFFLINE`. `executor/s8_bridge.py`, `s8_worker.py`, `s8_kernel.py`,
`nft_lab.py`, `tc_lab.py` and their watchdog/journal code are separately
authorization-gated; they are not activated by the dashboard or operational
API. Rootless tests exercise injected transports/backends only.

### Deception and adaptation

`deception/provider.py`, `evidence.py` and `nat_watchdog.py` provide bounded
loopback/namespace deception and hashed evidence records. `adaptation/` enforces
candidate provenance, held-out/benign guards, promotion authorization and
rollback. RQ3 adaptation remains deferred and has no production promotion
route.

### Dashboard, packaging and deployment

`service/static/index.html`, `app.css` and `app.js` implement a read-only
seven-view console with explicit source/action/enforcement labels. The Python
package exposes offline, operational and observer CLIs. `requirements.lock`
contains the research/Torch environment; the operational service is Torch-free,
but the offline demo needs the external trusted artifacts. The ARM64 Dockerfile
is a packaging/portability path only; no Jetson execution was performed. No
Docker compose or host-network startup path is present.

### Intentional duplication and dead paths

The offline and operational apps intentionally duplicate compatibility routes so
the same static console can run in either mode. The dashboard still references
the removed `#hdr-event-count` element as a harmless no-op; visible counts use
`#metric-total-events`. This is a cleanup candidate, not a capability or safety
failure. No route was found that dispatches an action from the browser.

## API and OpenAPI reconciliation

The committed OpenAPI snapshots were stale relative to the application
factories: the offline factory exposed 22 paths while its snapshot listed 15,
and the operational factory exposed 16 while its snapshot listed 14. The audit
regenerated both snapshots from `create_app()` and
`create_operational_app()` without starting a server.

New snapshot hashes:

* `docs/capstone/m6/M6_OPENAPI_OFFLINE.json` —
  `b153a59da74efb83f38a8eb58c9d593b4e647be7d3a61c27cdb2c77da68657a7`
* `docs/capstone/m6/M6_OPENAPI_OPERATIONAL.json` —
  `6ce3a9dc43cc200e0628b908e3d7eefe7ecbf1a9fcdd94f20b0938bbb206a4be`

The route matrix now agrees with the source: operational detail and metric
history routes are present, and the offline lab/deception compatibility routes
are represented. Relative Markdown link validation checked 363 links with zero
missing targets (16 absolute `file://` links remain intentionally machine-
specific historical references).

## Defect and repair log

### Audit repair 1 — browser acceptance selectors

The shipped UI had evolved from the original M6 browser test. The test looked
for hidden uppercase compatibility markers, a removed `.provenance-panel`, a
removed `.final-action-strip`, a removed `#hdr-event-count`, and uppercase
`RECEIPT`/`UNAVAILABLE` text. It also selected filters while the Event Explorer
view was hidden and assumed the demo button was the first tab stop. These were
test-harness defects, not UI capability failures.

The test now targets visible/scoped selectors, focuses the control explicitly
before keyboard activation, navigates to Event Explorer before filtering, and
uses the API total count where the old header element no longer exists.

Verification: the repaired browser acceptance produced 15 screenshots and
`metadata.json` with no assertion, console, page or request errors. Evidence is
outside Git at:
`/home/user/HN-AISS-SOURCE-AUDIT-20261205-7b84eae/`.

### Audit repair 2 — OpenAPI snapshot drift

The two snapshots were regenerated from the actual factories and their hashes
were updated in `M6_PRE_DESIGN_FASTAPI_FRONTEND_AUDIT.md`. No API behavior was
changed.

## Test matrix and raw evidence

All commands ran with Python 3.14.10, pytest 9.1.1, Node v26.13.1 and the
existing project environment. The source was imported with `PYTHONPATH=src:.`.

| Gate | Command/result |
|---|---|
| Collection | `pytest --collect-only -q` → **619 collected** |
| Focused M0–M6/action/runtime | 283 selected → **282 passed, 1 skipped** |
| Full checkout | **580 passed, 38 failed, 1 skipped, 29,730 warnings** |
| Python compilation | `python -m compileall -q src` → PASS |
| JavaScript syntax | `node --check src/homenet_aiss/service/static/app.js` → PASS |
| Packaging dependencies | `python -m pip check` → PASS |
| Diff whitespace | `git diff --check` → PASS |
| OpenAPI route comparison | factories vs regenerated snapshots → PASS |
| Relative Markdown links | 363 checked, 0 missing → PASS |
| Browser acceptance | 15 screenshots, desktop/tablet/mobile, restart/degraded/recovery → PASS |

Raw logs, browser metadata/screenshots and SHA-256 manifest:
`/home/user/HN-AISS-SOURCE-AUDIT-20261205-7b84eae/`.

### Full-suite failure classification

| Test file | Failing tests | Dependency classification |
|---|---:|---|
| `test_arm64_portability.py` | 4 | Missing governed ARM64 portability fixture and/or external Track-A model directory |
| `test_final_evaluation_runner.py` | 2 | Missing frozen Track-A preprocessor/model artifacts |
| `test_resource_benchmark.py` | 19 | Missing governed RQ1 workload `.npz` files and Track-A artifact set; downstream guard tests fail at the first missing input |
| `test_rq2_detector_adapter.py` | 1 | Missing Danmini frozen artifacts |
| `test_rq2_end_to_end_verification.py` | 1 | Missing complete frozen artifact set |
| `test_rq2_row_evaluator.py` | 1 | Missing governed workload fixture |
| `test_rq2_runner_dev_mode.py` | 4 | Missing governed workload/artifact inputs |
| `test_rq4_primary_runner.py` | 6 | Missing RQ1 workload files and frozen Track-A models |
| **Total** | **38** | No product-source regression established |

Representative raw failures are `FileNotFoundError` for
`research/workloads/rq1-resource/workload_raw_Danmini_Doorbell.npz`, missing
`research/workloads/arm64-portability/portability_fixture_100.npz`, and missing
`experiments/track_a/.../raw/Danmini_Doorbell/preprocessor.joblib`. The
trusted external resource root is available for selected runtime/demo paths,
but the governed research tests intentionally resolve their inputs from the
checkout and must not be satisfied by regeneration or substitution.

## Evidence-manifest verification

The audit evidence directory contains the complete pytest collection, focused
and full raw logs, browser output and `SHA256SUMS`; the manifest verifies with
`sha256sum -c`. Existing M0–M5 and S9 evidence directories were not modified or
rehashed in place. External root-owned or unreadable historical evidence
remains listed as an operator limitation rather than being replaced.

## Gate decisions

| Gate | Decision |
|---|---|
| Source/API/dashboard consistency | **PASS after scoped audit repairs** |
| Rootless M0–M6 engineering regression | **PASS: 282/282, 1 intentional skip** |
| Full repository engineering suite | **PARTIAL: 580/619 passed; 38 governed input failures, 1 skip** |
| Scientific research validity | **UNCHANGED / NOT a result of this audit** |
| Live capture qualification | **NOT EXECUTED** |
| Detector effectiveness | **NOT VALIDATED** |
| B6-B2 canonical live compatibility | **NO-GO** |
| Production enforcement | **NOT AUTHORIZED** |

## Remaining risks and next authorized work

1. Provision the exact trusted frozen research resource bundle in a separate
   compatible environment if a full historical suite is required; verify its
   hashes before running it. Do not regenerate or alter governed artifacts.
2. Remove the temporary unrestricted host `NOPASSWD` rule if it still exists,
   validate with `visudo -c`, invalidate cached credentials with `sudo -k`, and
   keep `HOST_UNRESTRICTED_NOPASSWD_REMOVAL=PENDING_OPERATOR_VERIFICATION`
   until the operator verifies it. This audit did not inspect or change sudoers.
3. Any live capture, model qualification, namespace action or enforcement
   requires its own action-specific authorization and evidence seal.
4. CI/branch protection and disposition of historical open PRs/issues remain
   owner decisions; this audit did not merge or close them.
