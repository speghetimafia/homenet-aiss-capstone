# P0 operational service stabilization

Date: 2026-12-04 (Asia/Calcutta)

This increment adds a real, owned process lifecycle around the existing
LIVE_OPERATIONAL_V1 pipeline. It does not qualify detector effectiveness,
enable autonomous containment, or change the frozen B6-B2 decision.

## Lifecycle contract

`homenet-aiss start` now starts a child process and waits for an explicit
`RUNNING` state (or a loopback `/health` response for the historical offline
service). PID, `/proc` start-time and command identity are persisted in an
owner-only runtime directory. `status`, `health`, `logs`, `stop`, `restart`,
and `recovery` operate only on that owned process. Stale metadata is removed
without signalling a foreign PID. Stop is bounded and verifies process
absence; a failed startup removes its own metadata.

Operational modes are explicit:

- `offline`: existing frozen IF/AE demonstration service, dependent on the
  trusted Torch/model environment;
- `operational-replay`: supervised operational IF service with no capture and
  no network effect;
- `passive-live`: actual B5 capture into the operational window extractor,
  requiring an explicit interface, model artifact, and complete R3
  authorization bundle;
- `authorized-lab`: the same capture boundary with an action-specific bundle;
  the process still keeps actions simulated until a separately reviewed
  executor integration is supplied.

## Model gate

`homenet-aiss model verify` and service startup verify the artifact SHA-256,
embedded schema, external manifest (when supplied), feature names,
preprocessing/model readiness, threshold and training provenance. Missing or
incompatible artifacts fail closed. Startup never fits a model and never
loads historical N-BaIoT artifacts implicitly.

The default package dependency set is Torch-free for this operational path;
install `.[dev]` for operational work. Historical frozen IF/AE demonstrations
and their research tests require the separately provisioned `.[dev,research]`
environment.

## API contract

`/v1/operational/health` now exposes a versioned health response containing
runtime/capture state, source provenance, model identity, artifact digest,
packet/application-drop counters, explicit `UNKNOWN` kernel drops, policy and
authorization fields, watchdog state, rollback state, and failure reason.
`/v1/operational/status` exposes the persisted service state. Existing
read-only event/action endpoints are unchanged.

## Verification

Rootless tests cover model tampering, missing model, stale PID ownership,
service startup, bounded stop, restart, API state propagation, replay
idempotency and foreign-process protection. The service process never starts
the S8 worker and all operational actions remain
`SIMULATED_OFFLINE`/`NOT_AUTHORIZED`.

## Explicit limitations

The available operational artifact is a controlled Stage-A baseline and is
marked `NOT_N_BAIOT_REPRODUCTION`; detector effectiveness remains
`NOT_VALIDATED` without independently sealed benign/suspicious/held-out data.
The real S8 executor/watchdogs remain separately qualified components, not an
automatic consequence of starting this service. Privileged capture and
authorized-lab execution require a fresh operator bundle and are not run by
the normal CLI.

