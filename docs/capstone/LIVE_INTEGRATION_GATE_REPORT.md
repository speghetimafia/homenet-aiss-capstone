# Full live-system integration gate report

Date: 2026-12-04
Baseline: `e0a0f3af7783a1c9444a56fdbb4e833a211ee218`
Branch: `recovery/live-integration-gated`

## Reconciliation

### Scoped B6-B2 engineering authorization (2026-12-03)

The operator directive for this increment authorizes **offline adapter engineering,
fixture/oracle tests, and deterministic replay only**. It does not authorize live
capture, frozen-model inference, namespace work, S8 activation, or containment.
The immutable authorization record is
`research/gates/b6b2-engineering-authorization-20261203.json`. It intentionally
has no independent reviewer and therefore remains
`AUTHORIZED_ENGINEERING_SCOPE_REVIEW_PENDING`. The historical B6-B1
`NOT_AUTHORIZED` outcome is preserved; the new adapter is version-aware and
cannot be used to claim canonical compatibility.

| Module | Current implementation | Required live interface | Defect/blocker | Gate | Decision |
| --- | --- | --- | --- | --- | --- |
| B5 ingestion | `ingestion/sniffer.py`, packet metadata, bounded lifecycle | Capture event source for feature windows | Produces observations only; no governed 115-vector adapter | B5 accepted separately | Reuse only after B6-B2 approval |
| B6-B1 statistics | `ingestion/stream_stats.py` | Primitive stream-stat operations | 674 primitive comparisons accepted; full vector semantics still unresolved | B6-B1 accepted | Safe to test as oracle only |
| B6-B2 adapter | Versioned `ingestion/packet_feature_adapter.py` | Engineering packet-to-115 mapping | N-BaIoT extractor provenance, H family, and HH/HpHp std/variance semantics remain unresolved; strict profile fails closed | Scoped engineering authorization | **UNQUALIFIED / NO-GO for canonical use** |
| Frozen IF/AE | `demo/engine.py`, `ArtifactResolver` | Validated live feature vector input | Works only with governed offline vectors; no live source binding | B6-B2 prerequisite | Keep offline-only |
| Decision service | `service/decision_service.py` | Live detector event to policy | Accepts explicit 115-feature requests and demo fixtures only | No live source authorization | Keep offline-only |
| Executor | Absent from recovery branch; implementations exist only in separate S8 worktrees | Namespace-local kernel action | No integrated, authorized worker on this branch | S8 `NOT_AUTHORIZED` | Do not merge/activate |
| Dashboard | FastAPI/static console | Live event stream and enforcement receipt | Current labels correctly describe offline simulation; no live event transport | Depends on B6/S8 | No live labels added |
| Lab topology | No owned namespaces on this branch | Reproducible source→gateway→target path | Creating namespaces/traffic is unnecessary while B6-B2 is blocked | Separate R3/S8 procedure | Not executed |

## Verified facts

* `.planning/STATE.md` records B6-B1 parity accepted and B6-B2 **NOT_AUTHORIZED**.
* `research/compatibility/b6b1-reference-parity-contract.md` explicitly says no
  full 115-vector adapter and no live detector inference.
* `tests/test_stream_stats_reference_parity.py::test_b6b2_adapter_gate_is_version_aware`
  preserves the old absence assertion under `HOMENET_AISS_COMPATIBILITY_PHASE=B6B1`
  and checks the strict B6-B2 engineering gate by default.
* `research/gates/b6b2-engineering-authorization-20261203.json` records the
  scoped operator authorization without promoting the research gate.
* The recovery branch contains no live executor or lab topology integration.
* The supported offline runtime remains intact and its API advertises
  `live_capture_available=false` and `network_enforcement_available=false`.

## Permitted verification

From a clean worktree, the following rootless suite passed:

```sh
PYTHONPATH=src .venv/bin/pytest -q \
  tests/test_stream_stats_reference_parity.py \
  tests/test_runtime_launcher.py tests/test_demo_runtime.py \
  tests/test_capstone_running_service.py tests/test_service_and_api.py \
  tests/test_web_console.py tests/test_panel_cli.py tests/test_pcap_replay.py
```

Result: **86 passed before the adapter increment**. This verifies the B6-B1
primitive oracle, offline frozen IF/AE path, persistence, dashboard/API behavior,
and replay metadata. The post-increment suite is reported with the new adapter
tests below. No root, sudo, namespace, firewall,
traffic-generation, live capture, or model-inference operation was run.

Post-increment rootless verification:

```sh
PYTHONPATH=src /home/user/Documents/homenet-aiss/.venv/bin/pytest -q \
  tests/test_packet_feature_adapter.py tests/test_stream_stats_reference_parity.py \
  tests/test_b6a_feature_contract.py tests/test_runtime_launcher.py \
  tests/test_demo_runtime.py tests/test_capstone_running_service.py \
  tests/test_service_and_api.py tests/test_web_console.py tests/test_panel_cli.py \
  tests/test_pcap_replay.py
```

Result: **104 passed, 15132 warnings** in 67.05 seconds. The warnings are
existing dependency deprecations/joblib warnings; no test was skipped. The
adapter tests are fixture-only and no frozen model or network-action module is
imported by the adapter.

## Gate matrix

| Gate | Result | Reason |
| --- | --- | --- |
| Offline engineering regression | **PASS** | 104 rootless tests passed |
| B5 passive observation | **PRESERVED** | Existing accepted implementation untouched |
| B6-B1 primitive parity | **PASS** | Existing 674-comparison oracle suite passed |
| B6-B2 engineering adapter | **PASS (scoped)** | Rootless implementation and deterministic tests pass; canonical semantic gate remains unresolved |
| B6-B2 canonical live adapter | **NO-GO** | H-family lineage and HH/HpHp std/variance meaning unresolved |
| Frozen-model live inference | **BLOCKED** | Depends on B6-B2 adapter |
| Decision-to-executor integration | **BLOCKED** | No authorized live detector command source |
| S8 namespace-local enforcement | **NOT AUTHORIZED** | Existing S8 worker must remain inactive |
| Live dashboard qualification | **BLOCKED** | Depends on blocked live events |
| Full milestone | **NO-GO / BLOCKED** | Mandatory live gates are not satisfied |

## Safety result

No privileged operation was needed. No host networking, namespaces, firewall,
routes, Docker/VPN state, or external endpoints were changed. No prior evidence,
frozen model, manuscript file, or research result was modified.

The subsequent complete-vector comparison is recorded in
`research/compatibility/b6b2-oracle-results.json`: 575 values compared at
`rtol=atol=1e-12`, with 129 mismatches concentrated in H/HH state wiring.
The signed decision record is
`research/gates/b6b2-semantic-qualification-20261204.json`. This preserves the
canonical **NO-GO** decision and does not authorize frozen detector integration.
