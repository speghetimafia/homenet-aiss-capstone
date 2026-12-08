# M1 autonomous-defence acceptance — Stage-B qualification

Date: 2026-12-04. Branch: `feat/issue16-operational-complete`. Current
review commit: `887a70472c8ad8d6355b9a6789a36009db4871a`.

## Independent gate

**Decision: `PASS_ACTION_LAYER_ONLY`; detector effectiveness and genuine
detector-triggered containment remain unvalidated.**

| Capability | Status | Evidence / limitation |
|---|---|---|
| 18-feature schema and model provenance | `IMPLEMENTED`, `TESTED_ROOTLESS` | Existing `OperationalDetector`, manifest and provenance tests |
| Train/validation/held-out evaluation workflow | `IMPLEMENTED`, `TESTED_ROOTLESS` | `evaluation_workflow.py`; split/session leakage checks; atomic report writer |
| Missing evidence handling | `IMPLEMENTED` | Returns `DETECTOR_EFFECTIVENESS_NOT_VALIDATED`; no fabricated metrics |
| Packet → score → policy proposal | `IMPLEMENTED`, `TESTED_ROOTLESS` | Existing pipeline plus M1/M2 integration test |
| Proposal → authorization → executor boundary | `IMPLEMENTED`, `TESTED_ROOTLESS` | `ActionGateway`, typed receipts and negative authorization tests |
| Namespace-local BLOCK | `PASS_ACTION_LAYER_ONLY` | Fresh sealed run: 0% → 100% → 0% loss; exact owned table removed by independent watchdog |
| Namespace-local RATE_LIMIT | `PASS_ACTION_LAYER_ONLY` | Fresh sealed run: 0% baseline, 8% bounded-flood loss, 638 tc drops; exact owned filter/qdisc removed |
| Kernel BLOCK/RATE_LIMIT from genuine detector output | `NOT_VALIDATED` | `detector-correlation.json` is `NOT_OBSERVED`; no score or policy was forced |
| Controller-crash recovery | `NOT_VALIDATED` | The run qualified watchdog expiry, not controller termination |
| Autonomous containment effectiveness | `NOT_VALIDATED` | No independent sealed operational held-out dataset |
| Production worker | `NOT_AUTHORIZED` | Remains inactive and outside FastAPI/detector process |

## Gap-closure update

The rootless review added explicit destination/interface scope to the REDIRECT
contract and fail-closed detection of tampered interaction logs before sealing.
These changes improve safety but do not create an independent held-out
operational dataset or authorize detector-triggered kernel execution. The full
matrix is in [`M1_M2_GAP_CLOSURE_MATRIX.md`](M1_M2_GAP_CLOSURE_MATRIX.md).

The Stage-B sealed evidence is recorded in
[`M1_M2_FINAL_STAGE_BC_QUALIFICATION_20261204.md`](M1_M2_FINAL_STAGE_BC_QUALIFICATION_20261204.md)
and remains outside Git at `/home/user/HN-AISS-M1-STAGE-B-20261204-a74kdq6w`.
The evaluation workflow trains only on the declared benign train split, selects
the threshold from benign validation, and scores disjoint held-out sessions.
`FIXTURE_ONLY` or unavailable evidence produces an explicit negative gate.
No synthetic fixture result is presented as attack-detection effectiveness.

## Required next authorization

The action-layer qualification does not authorize detector-triggered
containment, the production worker, or host enforcement. Any future
detector-triggered or crash-recovery experiment requires a fresh exact
namespace/interface/action scope, detector artifact and evidence manifest,
maximum TTL, independent watchdog, rollback command and host baseline.
