# M5-L2 through M5-L5 independent-review packet

## Review status

`APPROVED_FOR_BOUNDED_EXECUTION — REVIEW COMMENT 7422370577`

Prepared from branch `feat/issue16-operational-complete` at reviewed source
`452652be0198ebd0e68eff3ba0c4a1929906d8df`. The records below are immutable
pre-creation packages; the validated GitHub approval and post-creation runtime
seals authorize the bounded runs documented in the 2026-12-05 execution record.

The four records remain immutable hashed pre-creation packages. Approval was
validated from GitHub comment `7422370577`, authored by `reviewer` at
`2026-12-04T19:46:42Z`, and explicitly covers L2–L5, the exact hashes below,
TTL, watchdog, namespace scope, rollback and host preservation. Runtime seals
are recorded separately in `M5_LIVE_EXECUTION_RECORD_20261205.md`.

## Records presented for review

| Group | Record | SHA-256 | Scope | TTL | Evidence root |
|---|---|---|---|---:|---|
| M5-L2 | [`M5-L2-block.json`](authorization/M5-L2-block.json) | `4a374e1cfc8fca967d04e3c8cfd2d45eac05df73c5b394085aaf80bbc2fe7022` | Authenticated namespace-local ICMP BLOCK, `10.250.42.10 → 10.250.42.20`, `ha-r0` | 10 s | `/home/user/HN-AISS-M5-L2-20261205-452652b` |
| M5-L3 | [`M5-L3-rate-limit.json`](authorization/M5-L3-rate-limit.json) | `7d912bb2d097a3aac4ae168c36e0bbe087eaf82b04cfa65e36aaf0a229ec6c7e` | Namespace-local tc RATE_LIMIT on `ha-r0`, 16 kbit/s bounded ICMP lab traffic | 30 s | `/home/user/HN-AISS-M5-L3-20261205-452652b` |
| M5-L4 | [`M5-L4-dnat-deception.json`](authorization/M5-L4-dnat-deception.json) | `ec947c74e18dc65cc030ba0cf65496e60997342738b075b28828274584bec8ca` | Gateway-local owner-scoped DNAT to receiver `10.250.42.20`, ports 22/23/80 | 30 s | `/home/user/HN-AISS-M5-L4-20261205-452652b` |
| M5-L5 | [`M5-L5-controller-crash.json`](authorization/M5-L5-controller-crash.json) | `bda85c0ba065f767d762dec5993a84cff02f0c7e522fa9ad50892e67dc7cc4bd` | Namespace-local ICMP BLOCK followed by controller `SIGKILL` after active read-back | 10 s | `/home/user/HN-AISS-M5-L5-20261205-452652b` |

The authorization-record index remains sealed in
`docs/capstone/m5/authorization/SHA256SUMS`; runtime evidence is external and
listed in `M5_LIVE_EXECUTION_RECORD_20261205.md`.

## Common safety contract

The only permitted resources are `hn-aiss-source`, `hn-aiss-gateway`,
`hn-aiss-receiver` and `ha-s0`, `ha-gs`, `ha-gr`, `ha-r0` on the private
`10.250.42.0/29`, `10.250.42.8/29`, and `10.250.42.16/29` segments. Host
firewall, physical interfaces, Wi-Fi, WARP/VPN, DNS, Docker, default routes,
public targets and production workers are prohibited.

Each reviewer approval must bind the exact source commit, fresh evidence path,
boot ID, host namespace identity, executable/model hashes, unique action owner
and ID, post-creation namespace/interface seals, worker and watchdog identity,
absolute expiry, rollback commands, and stop conditions. Approval must be
recorded by the genuine designated reviewer; operator authorization alone does
not satisfy this gate.

## Why this review is mandatory

This is a contract gate, not a workflow preference. The S8 bridge template
requires an independent reviewer field and a signed action-specific record;
`S8_WORKER_BRIDGE_CONTRACT.md` requires a fresh approval containing the exact
namespace identities, action scope, expiry, watchdog and rollback evidence;
the Stage-B runbook requires separate approvals for BLOCK and RATE_LIMIT; and
the M5 records encode `PENDING_INDEPENDENT_REVIEWER` with `approved: false`.
The implementation therefore rejects an unreviewed or stale record even when
the operating-system account has passwordless sudo. The reviewer must be a
genuine separate person or the project's established independent review
mechanism, not the operator or this chat.

## Consolidated approval request

The pre-creation records were validated against the approved executable source,
and the GitHub comment is the recorded independent approval. Actual inodes,
interfaces, owners, worker/watchdog identities and expiries are sealed in the
external runtime records. The immutable records listed above remain preserved
reference material; they were not rewritten after approval.

The dated governance resolution is
[`M5_GOVERNANCE_DECISION_20261205.md`](M5_GOVERNANCE_DECISION_20261205.md):
the owner’s authorization does not replace the mandatory independent reviewer
under the current S8 security contract.

## Reviewer checklist

- [x] Reviewed source and exact record hashes validated from comment 7422370577.
- [x] Independent reviewer identity and approval timestamp recorded.
- [x] Operator/runtime expiry and action owners sealed externally.
- [x] Fresh evidence directory per group assigned.
- [x] Worker/watchdog readiness and namespace/interface seals recorded.
- [x] Exact action object ownership and rollback read-back verified.
- [x] Host before/after snapshots and semantic comparator verified.
- [x] Resource limits and bounded traffic procedure exercised.
- [x] Failure-stop conditions enforced; L3 stopped at unsupported effect.

The resulting decisions are:

| Group | Decision |
|---|---|
| M5-L2 | `PASS_ACTION_LAYER` |
| M5-L3 | `INCONCLUSIVE_KERNEL_COUNTERS` |
| M5-L4 | `PASS_ACTION_LAYER_AND_DECEPTION` |
| M5-L5 | `PASS_CONTROLLER_CRASH_RECOVERY` |

The raw results and manifests are external immutable evidence; they are not
derived from prior L1 or historical S8/M1/M2 runs.
