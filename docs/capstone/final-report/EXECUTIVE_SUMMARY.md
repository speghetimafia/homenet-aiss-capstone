# Executive summary

HomeNet-AiSS is a Linux laptop security-observation and response prototype for
owned smart-home testbed traffic. The accepted implementation provides bounded
B5 passive capture, an explicitly separate 18-feature operational window
schema, versioned Isolation Forest scoring, policy proposals, durable SQLite
records, read-only FastAPI telemetry, and separately gated namespace-local S8
network actions.

The P0 observability increment adds a supervised operator process, verified
model provisioning, truthful runtime/capture state, bounded metrics and a
repeatable rootless benchmark. Existing disposable-lab evidence separately
supports receiver-only BLOCK and RATE_LIMIT behavior and watchdog cleanup.

What is demonstrated: source-qualified bounded capture, operational replay and
model loading, policy/action authorization rejection, SQLite/API persistence,
owner-safe restart/recovery, scoped kernel action behavior, and host-state
preservation.

What is not demonstrated: canonical N-BaIoT 115-feature compatibility (B6-B2
is NO-GO), statistically valid attack-detection effectiveness, genuine
detector-triggered containment, Jetson deployment, or physical IoT testing.
The production worker remains inactive and unauthorized.

