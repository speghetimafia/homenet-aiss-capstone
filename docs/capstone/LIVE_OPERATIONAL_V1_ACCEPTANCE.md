# LIVE_OPERATIONAL_V1 acceptance report

## Scope

Commit `LIVE_OPERATIONAL_V1` introduces a separate bounded feature schema,
operational Isolation Forest baseline, evaluation harness, supervised runtime,
event store, callback seam, Torch-free API feed, dashboard status, and
rootless fixture CLI. It does not modify frozen model
artifacts, frozen thresholds, B6-B2 findings, or S8 code paths.

## Gate matrix

| Gate | Decision | Evidence |
| --- | --- | --- |
| Operational schema and bounded aggregation | PASS | `tests/test_operational_v1.py` |
| Deterministic feature vectors and explicit uncertainty | PASS | ten rootless tests |
| Detector fit/scoring and provenance | PASS | detector/evaluation tests + fixture CLI |
| Durable/idempotent operational history | PASS | store/pipeline test |
| Supervised runtime lifecycle/restart | PASS | runtime start/replay/stop/restart test |
| B5 regression | PASS | `tests/test_live_ingestion.py`: 31 passed |
| Offline frozen 115-feature behavior | PRESERVED | existing decision service unchanged |
| API/dashboard operational feed | PASS | Torch-free operational API test; status/events fields verified |
| R3 qualification instrumentation | PASS (rootless) | `tests/test_r3_qualification.py`; unknown capture/kernel semantics fail closed |
| Two-stage authorization and disposable topology plan | PASS (rootless) | `tests/test_r3_authorization.py`, `tests/test_r3_stage_a.py`, package/runbook |
| LIVE_SOURCE_QUALIFICATION | PASS (bounded Stage-A source) | corrective evidence `HN-AISS-R3-STAGE-A-20261204-tBZ5bY`; prior inconclusive evidence preserved |
| B6-B2 canonical compatibility | NO-GO | prior signed qualification remains authoritative |
| S8 enforcement | NOT_AUTHORIZED | no worker/action dispatch or networking performed |

## Commands

```bash
PYTHONPATH=src .venv/bin/pytest -q tests/test_r3_authorization.py tests/test_r3_stage_a.py tests/test_r3_qualification.py tests/test_operational_v1.py tests/test_operational_v1_api.py tests/test_live_ingestion.py tests/test_action_simulator.py tests/test_b6a_feature_contract.py tests/test_b6b2_semantic_oracle.py tests/test_packet_feature_adapter.py tests/test_pcap_replay.py tests/test_stream_stats_reference_parity.py
# 98 passed in the current rootless focused suite (including Stage-A authorization/topology tests).
PYTHONPATH=src .venv/bin/python -m homenet_aiss.operational_v1.cli --db /tmp/ops.sqlite3
# LIVE_OPERATIONAL_V1 fixture records=1 ... action_mode=SIMULATED_OFFLINE enforcement_status=NOT_AUTHORIZED
python -m py_compile src/homenet_aiss/operational_v1/*.py tests/test_operational_v1*.py
git diff --check
```

The legacy frozen-model API and research tests still require the separately
provisioned Torch artifact environment. The new operational API does not import
Torch and is tested independently.

## Remaining blockers

An operator must separately review and authorize a real capture source,
capture-time timestamp provenance, kernel loss counters, benign/held-out data,
model artifact sealing, owned-lab topology, external expiry/watchdog, and S8
rollback before any live action. Until then all operational records remain
engineering/demo records and all actions remain simulated/unavailable.

Supporting documents: `LIVE_OPERATIONAL_V1_RUNBOOK.md`,
`LIVE_OPERATIONAL_V1_ENVIRONMENT.md`, and
`LIVE_OPERATIONAL_V1_R3_PACKAGE.md` in this directory.
