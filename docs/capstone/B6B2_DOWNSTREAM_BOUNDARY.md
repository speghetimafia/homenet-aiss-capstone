# B6-B2 downstream boundary contract

The branch contains no S8 worker or privileged executor. The only new
downstream code is a rootless in-memory seam:

- `FrozenInferenceGate` rejects disabled or non-canonical vectors before any
  IF/AE evaluator call.
- `LiveIntegrationBoundary.publish_detection` carries a detection event with
  source label, qualification status, vector digest and device identity.
- `LiveIntegrationBoundary.request_action` requires both an enabled transport
  and explicit authorization, uses action IDs for idempotency, and reports
  disabled, unauthorized, unavailable-sink and sink-failure receipts.
- `dashboard_events()` exposes immutable receipts for a read-only dashboard
  feed. It does not invoke the S8 worker or alter `action_simulator.py`.

The rootless tests inject event/action sinks and verify duplicate requests,
failure propagation and simulated receipts. Production construction remains
disabled and unauthorized. A future live connection requires an independently
reviewed B6-B2 semantic qualification and separate S8/R3 authorization.
