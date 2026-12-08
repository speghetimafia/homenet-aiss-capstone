# M5 final acceptance

**Run:** `HN-AISS-M5-20261204-001`  
**Commit:** `17f09f3d9bf1481fba8ea1b5698db5cf1345b450`  
**Decision:** `PASS_SCOPED_ROOTLESS_ENGINEERING; LIVE/ACTION GROUPS SEPARATE`

| Gate | Decision | Evidence / limitation |
|---|---|---|
| Synthetic ingestion/extraction | PASS_SCOPED | Five repetitions at three bounded levels; zero drops |
| Live namespace ingestion | PASS_SCOPED_INGESTION; RESOURCE_PARTIAL | 15 bounded sessions passed; RSS/file-descriptor telemetry remains UNKNOWN. See `M5_LIVE_EXECUTION_RECORD_20261204.md`. |
| Operational IF load/inference | PASS_SCOPED | Frozen operational artifact; no effectiveness claim |
| Policy/persistence overhead | PASS_SCOPED | Matched rootless pipeline and SQLite samples |
| API/SQLite | PASS_SCOPED | TestClient only; no loopback-server claim |
| S8 bridge timing | PASS_ACTION_LAYER | Fresh M5-L2 bridge evidence; detector trigger not observed |
| RATE_LIMIT | INCONCLUSIVE | Fresh object installed/read back, but `not_in_hw` and zero counters gave no traffic effect |
| Deception provider | PASS_SCOPED | Loopback-only, five runs, hashed evidence, ground truth UNKNOWN |
| DNAT timing | PASS_ACTION_LAYER | Fresh M5-L4 namespace-local deception run; ground truth UNKNOWN |
| Fault/recovery | PASS_SCOPED | Ledger restart/idempotency timing; kernel recovery remains prior evidence |
| Evidence integrity | PASS | Raw run SHA-256 manifest verifies |
| Reproducibility | PASS_SCOPED | Script, command, environment and seed retained |
| Frozen RQ traceability | PASS | Frozen findings and B6-B2 NO-GO unchanged |
| Detector effectiveness | NOT_VALIDATED | No independent held-out operational dataset |

M5 is accepted only for the supported rootless engineering scope. This record
does not authorize M6, production enforcement, model promotion, threshold
tuning, RQ3 adaptation, or a claim of autonomous detector-triggered response.

The report-ready consolidated handoff is
[`../final-report/HOMENET_AISS_COMPLETE_ENGINEERING_AND_RESULTS_HANDOFF.md`](../final-report/HOMENET_AISS_COMPLETE_ENGINEERING_AND_RESULTS_HANDOFF.md).

## Addendum — independent-review execution (2026-12-05)

GitHub comment `7422370577` by `reviewer` approved the immutable L2–L5
records. The resulting runtime seals and manifests are recorded in
`M5_LIVE_EXECUTION_RECORD_20261205.md`. L2, L4 and L5 passed their bounded
action-layer criteria; L3 is `INCONCLUSIVE` because the approved tc filter was
reported `not_in_hw` with zero counters. This addendum does not claim detector
effectiveness, autonomous containment or production authorization.
It includes the separately sealed M5-L1 live-ingestion tables and figures.

## Live systems closeout

The required read-only preflight passed at
`/home/user/HN-AISS-M5-LIVE-PREFLIGHT-20261204-c55e8bfb/` (manifest
`7557a53462071bd545b407cb1e6fd4b1176047f1a4cb34e47ab1a6062ae01771`). M5-L1
was then executed under the one-shot operator authorization in the reviewed
`a473beb...` worktree; its external manifests and limitations are recorded in
`M5_LIVE_EXECUTION_RECORD_20261204.md`. Fresh M5-L2, M5-L4 and M5-L5 results,
plus the M5-L3 inconclusive result, are recorded in
`M5_LIVE_EXECUTION_RECORD_20261205.md`.
See
[`M5_LIVE_CLOSEOUT.md`](M5_LIVE_CLOSEOUT.md).

## Regression verification

The final repository run collected 581 tests: 548 passed and 33 governed
frozen-artifact/workload failures. The failures remain preserved and are not
skipped, regenerated or reclassified. The focused bridge/kernel suite and
operational M0–M4 suite remain passing as recorded in the preceding S8
qualification. Raw output is
`evidence/final-observability/test-logs/HN-AISS-M5-full-suite-20261204.txt`
(SHA-256 `fdfa43a914245f19df3b3bc4274748c3e1a957e6098074b68c4635fd626eeb01`).
