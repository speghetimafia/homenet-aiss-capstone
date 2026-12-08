# M1/M2 API contract (engineering-only, 2026-12-04)

This contract extends the existing read-only operational API without enabling
privileged enforcement, deception startup, or REDIRECT. All new endpoints are
truthful status/evidence views.

| Endpoint | Schema / fields | Boundary |
|---|---|---|
| `GET /v1/deception/health` | `HOMENET_AISS_DECEPTION_HEALTH_V1` fields plus `execution_status` and `network_effect` | Provider is constructed but stopped by default; `NOT_AUTHORIZED`, `NONE` |
| `GET /v1/deception/sessions` | `items`, `total_count`, session/provider/protocol/state/provenance/ground_truth | Unknown ground truth is preserved; no automatic malicious label |
| `GET /v1/deception/evidence` | paginated interaction records, event digests, `integrity` | JSONL evidence is append-only and hash-checked |
| `GET /v1/operational/events` | existing event list with derived source provenance | Replay cannot be returned as actual live capture |
| `GET /v1/operational/actions` | existing action lifecycle list | Read-only; proposals and receipts do not imply kernel effect |

## REDIRECT contract

`RedirectProposal` requires an exact deception namespace, an allowlisted
interface, a destination inside an explicit `approved_redirect_cidrs` scope,
bounded TTL and an authorization reference for `LAB_EXECUTE`.
`RedirectGateway` defaults to `DRY_RUN` and
`NO_NETWORK_EFFECT`. No route, DNS, Wi-Fi, host firewall or default route is
changed by this API.

## Provenance values

- `OBSERVED_INTERACTION`: bytes arrived at the loopback provider.
- `FIXTURE_ONLY`: deterministic test evidence only.
- `UNKNOWN` / `AMBIGUOUS`: retained when source or ground truth is not known.

M1 detector scores remain `LIVE_OPERATIONAL_V1` engineering outputs. The API
does not claim held-out effectiveness or authorize detector-triggered action.
