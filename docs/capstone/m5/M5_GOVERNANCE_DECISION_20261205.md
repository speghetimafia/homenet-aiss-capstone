# M5-L2–L5 governance decision

**Decision date:** 2026-12-05  
**Branch:** `feat/issue16-operational-complete`  
**Reviewed source:** `452652be0198ebd0e68eff3ba0c4a1929906d8df`

## Question

Can the project owner’s disposable-laboratory authorization replace the
independent-review field for M5-L2 BLOCK, M5-L3 RATE_LIMIT, M5-L4 DNAT and
M5-L5 controller-crash experiments?

## Governing sources

1. [`S8_WORKER_BRIDGE_CONTRACT.md`](../S8_WORKER_BRIDGE_CONTRACT.md) requires
   fresh action-specific approval containing actual namespace identities,
   watchdog/worker identities, expiry, rollback and host-restoration evidence.
2. [`S8_BRIDGE_LIVE_AUTHORIZATION_TEMPLATE.md`](../S8_BRIDGE_LIVE_AUTHORIZATION_TEMPLATE.md)
   requires both `operator` and `reviewer` fields and states that the record
   must be completed before a bridge request reaches the worker.
3. [`ISSUE16_STAGE_B_RUNBOOK.md`](../ISSUE16_STAGE_B_RUNBOOK.md) requires
   separate action approvals and an independently reviewed rollback path.
4. The four M5 records encode `PENDING_INDEPENDENT_REVIEWER`,
   `approved: false`, pending action ownership and pending post-creation seals.
   Prior records and evidence remain preserved; the refreshed records in this
   commit are still unapproved pre-creation packages.
5. `src/homenet_aiss/executor/s8_bridge.py` and `s8_worker.py` bind requests to
   approval, reviewer, owner, watchdog, worker, expiry, provenance and exact
   scope; no owner-only bypass is implemented.

The frozen research governance documents control scientific claims and are not
being amended. The M5 action-layer requirement is additionally a project
security contract. No repository document defines an owner-only amendment or
an alternate self-review process.

## Decision

`INDEPENDENT_REVIEW_REMAINS_MANDATORY`.

The project owner’s instruction authorizes the experiment scope and necessary
privileges, but it does not replace the separate reviewer required by the
security contract. No reviewer identity, signature or approval is fabricated.
The owner-only alternative is therefore **not available** under the current
governance. Introducing a second privileged owner-only path would require its
own security review and an explicit governance amendment; none exists here.
The existing S8 path is unchanged. M5-L2 through M5-L5 remain
`BLOCKED_PENDING_GENUINE_INDEPENDENT_REVIEW`.

## Exact unblock requirements

For each experiment, a genuine independent reviewer must review and sign a
fresh record bound to this source commit (or a later reviewed commit), with:

- unique experiment/action ID and owner token;
- current boot ID and independently verified host namespace identity;
- exact disposable namespace/interface/action scope and TTL;
- worker, bridge socket and watchdog identities/readiness evidence;
- fresh evidence directory and absolute expiry;
- rollback commands, stop conditions and host baseline comparator;
- operator authorization plus reviewer identity, timestamp and approval;
- post-creation namespace/interface seals before action application.

Until those fields are present and validated, no `ip netns`, `ip link`, nft,
tc, DNAT, listener, worker or bridge mutation is permitted.

## Safe work completed in this increment

- Focused M5/S8/watchdog/action regressions: 50 passed.
- Full suite: 581 collected, 548 passed, 33 governed frozen-artifact/workload
  failures; no tests were weakened or skipped.
- Existing M5, M5-L1 and preflight SHA-256 manifests: all verified.
- Read-only approved-resource inventory: no `hn-aiss-*` namespaces or `ha-*`
  interfaces present.
- No privileged mutation or external-target traffic was executed.

This decision preserves the prior rootless and M5-L1 evidence and does not
change frozen research findings, model thresholds, authorization checks or the
M5 acceptance matrix.
