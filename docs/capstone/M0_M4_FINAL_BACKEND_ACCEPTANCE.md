# M0–M4 final backend acceptance

**Result:** `PARTIAL_ACTIVE_BACKEND_PASS`

The implemented and tested backend is ready for continued engineering. The
separately supervised operational-to-S8 worker bridge has now completed a
scoped disposable action-layer qualification; genuine detector-triggered
containment and production enforcement remain unaccepted.

## Verified

- M0 service/API/runtime reliability: 87 focused tests pass.
- Operational 18-feature model and policy proposal provenance.
- Durable SQLite, lifecycle ledger, restart-safe action idempotency.
- Prior Stage-A passive capture and Stage-B/C scoped action evidence.
- M3 fail-closed adaptation barrier and M4 rootless nonadaptive loop.
- Evidence SHA-256 inventory verification.
- Authenticated Unix-socket S8 bridge, durable request journal, provenance
  binding, worker-side scope checks and restart-safe pending-request recovery.

## Not accepted

- Genuine detector-triggered kernel action.
- Full packet→IF→policy→authorization→kernel→effect→rollback trace driven by
  a genuine anomaly (the genuine score selected MONITOR).
- Controller-death BLOCK recovery.
- Detector effectiveness or RQ3 support.
- Production enforcement.
- Detector-triggered live bridge qualification.

The preserved hardening run remains 537 passed / 33 governed failures. The
final exact-checkout full-tree rerun collected 578 tests, completed with 545
passed and the same 33 governed failures, and emitted 32,084 warnings. Its
raw log is
`evidence/final-observability/test-logs/HN-AISS-S8-bridge-final-20261204.txt`
with SHA-256
`a8126221b0928a96ad2d3bf3cd60dddb8a11f743e1ada000a00eb0df571a6c85`.
M5/M6 are not started.

## Final scoped S8 action-layer result

Experiment `HN-AISS-S8-ACTION-20261204-ecc16223` at commit
`48109b79b22865c4a3ea4d277618313cef8b5890` installed the exact receiver
ICMP BLOCK, observed 0/3 replies while active, independently rolled the owned
objects back, observed 3/3 replies afterward, and preserved host-state
equality. The namespace watchdog cleaned the disposable topology. Evidence
manifest SHA-256:
`690df3162d13a869b860da875476bf2691be23458eaf70e4aaa9c73fa50b5f85`.

This is `PASS_SCOPED_ACTION_LAYER`; the normal worker remains inactive and
`NOT_AUTHORIZED` outside a fresh reviewed disposable approval.
