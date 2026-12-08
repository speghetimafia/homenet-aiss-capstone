# M4 integrated closed-loop acceptance

Date: 2026-12-04
Implementation commit: `36f01ddb0bececd64f7db7801c6052e109a5fcd7`
Experiment: `HN-AISS-M3-M4-ROOTLESS-20261204`

## Decision

**`M4_ROOTLESS_NONADAPTIVE_INTEGRATION_PASS / LIVE_CONTAINMENT_NOT_VALIDATED`**

`ClosedLoopController` and `LifecycleLedger` compose the existing seams:

```text
B5 PacketMetadata
  → bounded operational window
  → genuine operational IF score
  → contextual policy proposal
  → typed ActionGateway
  → SIMULATED_OFFLINE receipt
  → SQLite operational event
  → digest-sealed lifecycle ledger
  → optional sealed deception correlation
```

The new API/CLI surfaces are read-only:

- `GET /v1/operational/lifecycle`
- `GET /v1/adaptation/status`
- `homenet-aiss-operational lifecycle`
- `homenet-aiss-operational adaptation-status`

Rootless tests cover persistence, restart ledger loading, ledger tamper
detection, duplicate action idempotency, authorization rejection, rollback
and expiry records, pending-action recovery without automatic application,
NAT/action failure propagation through the injected gateway, and deception
correlation that preserves `UNKNOWN` ground truth.

The default action mode remains `SIMULATED_OFFLINE`; enforcement remains
`NOT_AUTHORIZED`; the production worker is inactive. No new namespace, nftables,
tc, capture, detector-triggered anomaly, or privileged experiment was run in
this increment. Existing scoped M1/M2 action-layer evidence remains separate.

## Verification

```bash
PYTHONPATH=src .venv/bin/pytest -q \
  tests/test_m3_adaptation.py tests/test_m4_closed_loop.py \
  tests/test_operational_v1.py tests/test_operational_actions.py \
  tests/test_operational_v1_api.py tests/test_m1_m2_integration.py \
  --disable-warnings
```

Result: **43 passed**. With `-W default`, the actionable warnings reduced to
the existing Starlette/httpx deprecation and NumPy/joblib deprecation; the
previous SQLite `ResourceWarning` leak was repaired by closing connections on
commit/rollback. `-W error::ResourceWarning` passes for the same subset.

