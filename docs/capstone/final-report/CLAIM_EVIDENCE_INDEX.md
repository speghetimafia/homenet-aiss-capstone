# Claim-to-evidence index

| Claim | Implementation | Experiment/evidence | Decision | Safe report wording |
|---|---|---|---|---|
| Operational service restarts safely | `operator_runtime.py`, `operational_v1/service.py` | P0 rootless lifecycle tests and smoke | PASS | “The laptop service has owner-verified restart and bounded shutdown.” |
| Model artifact is traceable | `provisioning.py` | Sealed artifact SHA-256 and manifest | PASS | “The engineering model load is digest/schema/provenance checked.” |
| B5 source is bounded and qualified | Existing R3 Stage-A implementation | Corrective Stage-A evidence | PASS, scoped | “A bounded passive source was qualified in the disposable lab.” |
| Receiver BLOCK works | S8 nft backend | `/tmp/homenet-aiss-stageb-N9bHfv` | PASS, scoped | “Receiver-only BLOCK changed approved lab traffic and rolled back.” |
| Detector catches attacks | Operational IF artifact | No independent held-out data | NOT_VALIDATED | Do not claim detection effectiveness. |
| Autonomous containment works | Policy/action path | No valid detector-triggered action | NOT_VALIDATED | Do not claim autonomous response. |
| Production firewall protection exists | S8 worker | Worker inactive and unauthorized | NOT_AUTHORIZED | State enforcement is unavailable by default. |
| Operational detector effectiveness | `operational_v1/evaluation_workflow.py` | No independently sealed operational benign/held-out dataset | NOT_VALIDATED | The workflow fails closed and records the missing-evidence gate. |
| Deception interaction evidence | `deception/` provider and evidence store | Stage-C sealed receiver namespace run, 7 events, manifest-verified | PASS_SCOPED | Describe bounded namespace interaction evidence with UNKNOWN ground truth. |
| Real DNAT | `NamespaceNftNatExecutor` / `NamespaceNftNatBackend` | Stage-C sealed gateway prerouting actions and traffic results | PASS_SCOPED | Report only the private disposable DNAT action layer. |
| Real REDIRECT | `RedirectProposal` / `RedirectGateway` | REDIRECT remains unimplemented; DNAT was selected for the cross-namespace path | NOT_IMPLEMENTED | Do not describe DNAT as REDIRECT. |
| M1/M2 final gap closure | `M1_M2_GAP_CLOSURE_MATRIX.md` and sealed Stage-B/Stage-C evidence | M1 action-layer plus M2 namespace/DNAT qualification | M1 PASS_ACTION_LAYER_ONLY / M2 PASS_SCOPED | Separate action-layer evidence from detector and scientific claims. |
| Governed adaptation barrier | `adaptation/contracts.py`, `adaptation/pipeline.py` | `M3_M4_ROOTLESS_EVIDENCE_20261204.json`, rootless contract tests | ENGINEERING PASS / RQ3 NO-GO | Candidate provenance, held-out and benign gates exist; no adaptation claim or promotion follows. |
| Nonadaptive closed loop | `operational_v1/closed_loop.py`, `operational_api.py` | `M3_M4_ROOTLESS_EVIDENCE_20261204.json`, M4 acceptance record | ROOTLESS PASS / LIVE ACTION NOT_VALIDATED | Packet→score→policy→simulated gateway→SQLite/lifecycle/deception correlation is tested; enforcement remains unavailable. |
| M0–M4 active backend integration | `operational_v1/runtime.py`, M3/M4 seams and cross-component harness | `docs/capstone/M0_M4_END_TO_END_FINAL_ACCEPTANCE.md`, 87-test focused gate, SHA-verified full-suite log | PARTIAL / ACTIVE BACKEND PASS | Backend seams and recovery are verified in declared rootless scope; 33 governed historical inputs and live/scientific gates remain blocked. |
| Restart-safe action idempotency | `operational_v1/closed_loop.py` ledger receipt recovery | `M0_M4_END_TO_END_FINAL_ACCEPTANCE.md`, restart-idempotency regression | PASS, rootless | A sealed action receipt is returned after controller restart; no duplicate executor submission is claimed beyond the injected/rootless boundary. |
| Final live closed-loop qualification | `M0_M4_LIVE_CLOSED_LOOP_QUALIFICATION.md`, `S8_WORKER_BRIDGE_CONTRACT.md` and live experiment matrix | `HN-AISS-S8-ACTION-20261204-ecc16223`, manifest `690df3162d13a869b860da875476bf2691be23458eaf70e4aaa9c73fa50b5f85` | PASS_SCOPED_ACTION_LAYER | Authenticated disposable BLOCK changed approved traffic and independently rolled back with host equality. Genuine detector selected MONITOR; do not claim autonomous containment or production enforcement. |
| M5 systems measurements | `m5/M5_FINAL_ACCEPTANCE.md`, protocol and derived tables | `HN-AISS-M5-20261204-001`, raw manifest `53947268f369340112fa8cb6438001393774d2e0d696bd5f6a0b6da95c6287de` | PASS_SCOPED_ROOTLESS_ENGINEERING | Five-run synthetic ingestion, IF latency, policy/SQLite, API, loopback deception and ledger-recovery measurements. Live namespace/action timing and detector effectiveness remain separate/not evaluated. |
| M5-L1 live ingestion | `m5/M5_LIVE_EXECUTION_RECORD_20261204.md`, B5 capture/runtime contracts | `HN-AISS-M5-L1-20261204-a473beb`, aggregate manifest `590258a843eb6101c72838ceb0d5a68353829d5545b4af09521121c66df8afcf` | PASS_SCOPED_INGESTION; RESOURCE_PARTIAL | Fifteen bounded disposable-namespace sessions delivered and persisted 75/75 packets with zero measured application/kernel drops; RSS/file-descriptor telemetry is UNKNOWN and no detector-effectiveness or action claim follows. |
| M5 live closeout preflight | `m5/M5_LIVE_CLOSEOUT.md` | `/home/user/HN-AISS-M5-LIVE-PREFLIGHT-20261204-c55e8bfb`, manifest `7557a53462071bd545b407cb1e6fd4b1176047f1a4cb34e47ab1a6062ae01771` | PARTIAL / AUTHORIZATION PENDING | Host identity and semantic before/after preservation verified; no fresh privileged live measurement claimed. |

## 2026-12-05 source-level audit

The engineering consistency audit is recorded in
[`../SOURCE_LEVEL_AUDIT_20261205.md`](../SOURCE_LEVEL_AUDIT_20261205.md). It
verified the clean `origin/main` source at `7b84eae6671182a2583b02d5e6051e60e4d89260`,
the exact full-suite result (**619 collected / 580 passed / 38 governed
frozen-input failures / 1 skipped**), focused rootless result (**282 passed / 1
skipped**), OpenAPI snapshot parity, and browser acceptance. This is an
engineering audit claim only; it does not alter detector, RQ3, B6-B2 or
production-enforcement gates.

## 2026-12-05 M5-L2–L5 addendum

The independent approval and fresh external evidence are indexed in
[`../m5/M5_LIVE_EXECUTION_RECORD_20261205.md`](../m5/M5_LIVE_EXECUTION_RECORD_20261205.md):
L2 BLOCK is `PASS_ACTION_LAYER`, L3 RATE_LIMIT is
`INCONCLUSIVE_KERNEL_COUNTERS`, L4 DNAT/deception is
`PASS_ACTION_LAYER_AND_DECEPTION`, and L5 controller-crash recovery is
`PASS_CONTROLLER_CRASH_RECOVERY`. These are action-layer measurements only;
detector effectiveness and autonomous containment remain `NOT_VALIDATED`.

## Final M1 Stage-B / M2 Stage-C qualification (2026-12-04)

The owner-authorized disposable Stage-B run at commit
`887a70472c8ad8d6355b9a6789a36009db4871a` is sealed at
`/home/user/HN-AISS-M1-STAGE-B-20261204-a74kdq6w` and documented in
`docs/capstone/M1_M2_FINAL_STAGE_BC_QUALIFICATION_20261204.md`. BLOCK and
RATE_LIMIT are **PASS_ACTION_LAYER_ONLY** with exact owned-object watchdog
rollback and host-state equality. The detector correlation is
`NOT_OBSERVED`; no genuine detector-triggered containment or controller-crash
recovery is claimed. M2 is **PASS_SCOPED** for the namespace provider and
DNAT path; REDIRECT, detector coupling and public-network exposure remain
unavailable.

