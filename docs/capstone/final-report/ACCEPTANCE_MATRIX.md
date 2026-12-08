# Acceptance matrix

| Gate | Decision | Basis |
|---|---|---|
| API/runtime configuration binding | PASS | Shared explicit runtime, DB, model and state paths |
| Capture readiness reporting | PASS (engineering) | Explicit interface/auth/filter checks and B5 start barrier |
| Operational metrics | PASS (rootless) | Bounded counters, gauges, latency samples and UNKNOWN kernel values |
| Operator lifecycle | PASS (rootless) | Start/status/health/restart/stop/recovery tests |
| Model integrity | PASS (engineering) | Digest/schema/provenance verification |
| Rootless regression | PASS | 175 scoped rootless tests; replay/live provenance regressions included |
| Full historical suite | BLOCKED | Baseline 475/41 (36/5 classification); final compatible 1.9.0 rerun 486/33, with 33 frozen artifact/workload failures |
| Stage-A live source | PASS, prior evidence | Corrective qualification evidence |
| BLOCK | PASS, scoped prior evidence | Clean static effect; watchdog interval separately INCONCLUSIVE |
| RATE_LIMIT | PASS, scoped prior evidence | Traffic effect and rollback evidence |
| Detector effectiveness | NOT_VALIDATED | No independent held-out operational dataset |
| Genuine detector-triggered containment | NOT_VALIDATED | Genuine live score selected MONITOR; no score/action was forced |
| S8 disposable action layer | PASS_SCOPED | Authenticated BLOCK, independent rollback, traffic recovery and host equality; evidence `HN-AISS-S8-ACTION-20261204-ecc16223` |

## 2026-12-05 M5 live addendum

The current M5-L2–L5 decisions supersede older pending-review rows while
retaining their historical evidence: L2 `PASS_ACTION_LAYER`, L3
`INCONCLUSIVE_KERNEL_COUNTERS`, L4 `PASS_ACTION_LAYER_AND_DECEPTION`, and L5
`PASS_CONTROLLER_CRASH_RECOVERY`. See
[`../m5/M5_LIVE_EXECUTION_RECORD_20261205.md`](../m5/M5_LIVE_EXECUTION_RECORD_20261205.md).
| Production enforcement | NOT_AUTHORIZED | Worker inactive by default |
| B6-B2 canonical path | NO-GO | Frozen research decision |

