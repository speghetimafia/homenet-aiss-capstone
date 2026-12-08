# M6 Read-only Log Explorer Requirements

This is a design input only. No log-explorer route or UI was implemented in
Phase 0.

## Sources and boundaries

The explorer may index structured operational events, action lifecycle rows,
runtime state/metrics snapshots, lifecycle transitions, deception evidence
metadata, adaptation audit status and sanitized failure records. It must not
expose arbitrary files, raw packet payloads, raw deception transcripts, model
artifacts, credentials or unrestricted SQL.

## Minimum query contract

Each result needs an immutable event ID, event type, created/recorded UTC time,
source label/provenance, runtime/session ID, device/window/correlation IDs when
present, status/severity, a safe summary, and a reference to an evidence
manifest/hash when applicable. The server, not the browser, derives source
provenance from the validated source label.

Required filters: bounded time interval, source/provenance, device identity,
action/state, event type, severity/status and correlation ID. Use cursor
pagination with a hard maximum page and stable `(timestamp, id)` ordering.

## UX states

The UI must represent loading, empty, stale, failed, integrity-invalid,
`UNKNOWN`, `UNAVAILABLE`, replay, live observation, simulated action and
not-authorized enforcement separately. A missing operational store is not an
empty successful live feed.

## Retention/export

Provide bounded export of structured metadata plus SHA-256 references, never
unbounded raw logs. Preserve rotation boundaries and runtime IDs so a restart
cannot create a false continuous timeline.

## Security and accessibility

Render all log content as text; escape/limit error summaries; avoid direct
filesystem paths unless explicitly safe. Keep the API read-only and local to
the approved management surface. The browser view needs keyboard navigation,
focus management, table headers, screen-reader announcements and reduced-motion
support.
