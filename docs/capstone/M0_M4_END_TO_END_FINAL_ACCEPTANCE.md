# M0–M4 end-to-end final acceptance

**Commit:** `ac873e20aecc80eb22500eebd76cc71fbf1f3d67`
**Branch:** `feat/issue16-operational-complete`
**Decision:** `PARTIAL_ACTIVE_BACKEND_PASS`

## Closeout decision

The supported backend path is implemented and verified rootlessly. It now
exercises packet metadata, bounded 18-feature windows, genuine operational IF
scores, contextual policy, typed simulated action receipts, SQLite persistence,
the digest-sealed lifecycle ledger, deception evidence correlation, API status,
and deferred adaptation governance. Runtime shutdown and restart-safe action
idempotency are bounded and tested.

This is not a full live-integration PASS. The mandatory observed trace from a
genuine detector decision through an authorized kernel action is not available:
the operational detector remains engineering-only, the production worker is
inactive, and the controller-death BLOCK interval is inconclusive. Existing
Stage-A/B/C evidence is retained as separately sealed scoped qualifications,
not collapsed into one autonomous claim.

## Independent gates

| Gate | Result |
|---|---|
| M0 service/API/runtime reliability | PASS, rootless |
| M1 real passive capture | PASS, prior Stage-A scope |
| M1 genuine operational inference and policy | PASS, engineering scope |
| M1 authorized BLOCK/RATE_LIMIT action layer | PASS, prior sealed scope |
| M1 genuine detector-triggered action | NOT_VALIDATED |
| M1 controller-crash recovery | INCONCLUSIVE / NOT_VALIDATED |
| M2 isolated deception and DNAT | PASS, prior sealed scope |
| M2 session/evidence correlation | PASS, rootless and prior scoped evidence |
| M3 provenance/adaptation barrier | PASS, default `DEFERRED` |
| M3 RQ3 scientific authorization | NO-GO / DEFERRED |
| M4 nonadaptive closed loop | PASS, rootless |
| M4 live detector-to-kernel loop | NOT_VALIDATED |
| Active backend regressions | PASS, 87-test focused suite |
| Historical frozen regressions | BLOCKED, 33 governed failures |
| Host preservation | PASS for prior sealed labs; no new mutation here |
| Evidence integrity | PASS for tracked and archived manifests |

M5/M6 were not started.
