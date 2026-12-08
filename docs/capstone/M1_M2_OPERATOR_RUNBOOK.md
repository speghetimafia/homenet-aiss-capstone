# M1/M2 operator review and future qualification runbook

This is a review package, not permission to execute. The commands below are
templates and must be copied into a new action-specific authorization record
with the actual current commit, namespace inodes, interfaces, TTL and host
baseline. Do not use this document as a blanket sudo approval.

The detailed approval record is [`M1_M2_STAGE_B_AUTHORIZATION_TEMPLATE.md`](M1_M2_STAGE_B_AUTHORIZATION_TEMPLATE.md)
and is intentionally marked `STAGE_A_PREPARED_NOT_APPROVED`.
The Stage-A-only procedure is [`M1_M2_STAGE_A_PASSIVE_PROCEDURE.md`](M1_M2_STAGE_A_PASSIVE_PROCEDURE.md);
it remains `STAGE_A_PREPARED_NOT_APPROVED` until the operator signs the exact
resource, host-identity, watchdog, evidence and expiry fields.

## Rootless rehearsal

```bash
PYTHONPATH="$PWD/src" python -m pytest -q \
  tests/test_deception.py tests/test_operational_evaluation_workflow.py \
  tests/test_m1_m2_integration.py tests/test_operational_v1_api.py \
  tests/test_operational_actions.py --disable-warnings
```

The loopback provider is expected to bind only `127.0.0.1`, emit bounded
responses, write hashed JSONL evidence and stop cleanly. It must not be
started as a public service.

The rootless regression also checks that external evidence tampering is
detected and cannot be sealed, and that redirect destinations must belong to
an explicit approved deception CIDR. An empty approved CIDR list rejects all
redirect targets.

## Preconditions for a future isolated run

1. For Stage A, complete the privileged **read-only** host identity and
   nftables baseline gate in the Stage-A procedure; this is not a blanket sudo
   grant and must be separately approved.
2. Seal the exact Git commit, Python executable, capture/provider libraries,
   model manifest and evidence directory.
3. Record host namespace inode, disposable namespace inodes, veth and
   interface identities, private addresses, routes and empty rulesets.
4. Prove the namespace differs from the host and has no route to protected
   laptop resources or the public Internet.
5. Set bounded CPU, memory, session, payload, disk and duration limits.
6. Arm an independent watchdog and record its identity, expiry and emergency
   rollback before capture starts.
7. Run benign connectivity checks before/during/after, then remove only owned
   resources and verify absence. Stop on any uncertain ownership, topology,
   watchdog, journal or cleanup result.

Stage A creates no deception listener and does not select `redirect` versus
`dnat`. The loopback-only provider cannot receive packets arriving on `ha-r0`;
any M2 listener/NAT topology requires its own authorization package.

## REDIRECT review boundary

The only approved engineering target is a typed proposal with an explicit
deception namespace and non-protected destination. `LAB_EXECUTE` additionally
requires `allow_redirect=true` in the sealed isolation contract and an exact
authorization reference. A future real implementation must use a separate
namespace-local executor and prove route/DNS/host-firewall preservation. No
redirect command is supplied or executed by Shot 1.

The implementation must not guess between nftables `redirect` and `dnat`.
The upstream [nftables manual](https://netfilter.org/projects/nftables/manpage.html)
states that both are valid only in NAT chains; `redirect` rewrites a
destination to the local host while `dnat` changes the destination address.
The exact choice depends on the approved namespace topology, listener address
and return path, which are not authorized in this rootless increment.

## Stage-B stop and recovery

If any identity, ownership, watchdog, journal, route, filter, timeout or
cleanup check is uncertain, stop the experiment. Do not issue a broad host
firewall flush or delete an unqualified table. Use only the exact owned-object
rollback recorded in the signed authorization, then verify object absence,
three-of-three connectivity recovery and host-state equality. Preserve the
failed attempt and mark the qualification `INCONCLUSIVE` or `BLOCKED`.

## Recorded Stage-B result (2026-12-04)

The owner-authorized disposable action-layer run at commit
`887a70472c8ad8d6355b9a6789a36009db4871a` is sealed at
`/home/user/HN-AISS-M1-STAGE-B-20261204-a74kdq6w`. It observed BLOCK
0%→100%→0% loss and RATE_LIMIT 0% baseline/8% bounded-flood loss with
638 tc drops. Independent watchdogs removed only the owned nft table and tc
objects, and the canonical host digest matched before, after and post-cleanup.
This qualifies the action layer only; no detector-triggered action or
controller-crash recovery claim follows.

## Recorded Stage-C result (2026-12-04)

The owner-authorized bounded Stage-C run is sealed at
`/home/user/HN-AISS-M2-STAGE-C-20261204-puzzl7cv` with manifest SHA-256
`7cebe9ce7b3e55cea8610414ecc4c4296726a524a0017ea271be599de12d3236`.
It bound a receiver-namespace provider to `10.250.42.20`, verified direct and
translated SSH/Telnet/HTTP traffic, manually rolled back three owned DNAT
tables, stopped the provider before a second action's deadline, and verified
watchdog object absence. Host state and namespace cleanup were restored.
The selected mechanism was DNAT in gateway `prerouting`; REDIRECT remains
unimplemented for this topology. See
[`M2_STAGE_C_CORRELATION_20261204.md`](M2_STAGE_C_CORRELATION_20261204.md).

The result qualifies only the bounded namespace/deception action layer. Keep
the provider loopback-only by default, preserve `UNKNOWN` ground truth, and
do not connect detector scores or the production worker without a separate
authorization and held-out effectiveness gate.
