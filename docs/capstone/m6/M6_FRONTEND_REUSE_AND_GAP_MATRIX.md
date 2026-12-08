# M6 Frontend Reuse and Gap Matrix

Audited commit: `ad530c6740ade1350afc887ea84ecf3822396c4a`.

| Existing element | Evidence | Reuse decision | Required future work |
|---|---|---|---|
| Static shell/header/status strip | `static/index.html`, `app.css` | Reuse | Add explicit mode/source badge. |
| Device sidebar and filters | `app.js`, `/v1/devices` | Retain offline-only | Operational view needs a separate device/source contract. |
| Overview counters | `renderOverviewMetrics` | Reuse renderer, refactor data adapter | Do not mix offline event totals with operational totals. |
| Six-stage pipeline cards | index + stage API | Retain as `OFFLINE_DEMO` | Build separate 18-feature operational stages if required; do not relabel. |
| Event table/selected inspector | `renderEventTable`, `renderSelectedEvent` | Reuse components | Add server-derived provenance and operational detail route. |
| Policy matrix/modal | demo policy-simulation POST | Retain hypothetical demo | Label `HYPOTHETICAL`, never inference/action. |
| Operational status/history strip | `operationalHealth/events/actions` polling | Refactor and promote to operational view | Add stale/error/unknown semantics and route-mode selection. |
| 3-second polling | `state.pollIntervalMs` | Reuse for bounded demo | Add backoff, AbortController, cursor/incremental refresh later. |
| DOM rendering | `textContent`/created nodes | Reuse | Preserve XSS-safe rendering for logs/evidence. |
| Responsive breakpoints | 1050px/600px CSS | Reuse | Browser/accessibility test on supported widths. |
| Charts | None | New only after metric retention decision | Current telemetry supports summary cards, not history. |
| Log explorer | None | New view | Requires read-only query API and severity/time/correlation filters. |
| Framework/build | None | Defer | Avoid dependency expansion before owner decision. |

## Explicit label changes required before a unified dashboard

Replace ambiguous `REAL_MODEL_INFERENCE / OFFLINE_REPLAY` with an API-derived
set: `OFFLINE_DEMO`, `OFFLINE_REPLAY`, `LIVE_PACKET_OBSERVATION`,
`SHADOW_NO_ACTION`, `NOT_AUTHORIZED`, `INCONCLUSIVE`, and `UNKNOWN` as
applicable. Labels must be rendered from validated fields, not inferred from
route names or client text.
