# M6 Owner Design Decisions

Status: **PENDING OWNER DECISION**. This file records decisions that must be
made before implementation; it is not an authorization to change source.

| Decision | Options | Audit recommendation | Owner decision |
|---|---|---|---|
| Browser composition | Dual-mode shell / facade / separate apps | Dual-mode shell first | PENDING |
| Operational API evolution | Add detail + cursor/filter routes / keep snapshots only | Add read-only detail and cursor routes | PENDING |
| Historical telemetry | Snapshot-only / bounded metric samples | Bounded samples with explicit unknowns | PENDING |
| Chart scope | Summary cards / current-session charts / retained history | Summary + current-session first | PENDING |
| Frontend stack | Vanilla / framework | Retain vanilla until requirements prove otherwise | PENDING |
| Offline demo placement | Separate route/tab / remove from operational launch | Separate clearly labeled tab | PENDING |
| Log explorer sensitivity | Metadata-only / raw payloads | Metadata-only with hashes | PENDING |
| Browser support target | Chromium/Firefox current / pinned browser matrix | State a supported laptop browser matrix | PENDING |

Any selected option must preserve `OFFLINE_DEMO`, `OFFLINE_REPLAY`,
`LIVE_PACKET_OBSERVATION`, `SHADOW_NO_ACTION`, `NOT_AUTHORIZED`, and
`INCONCLUSIVE` distinctions.
