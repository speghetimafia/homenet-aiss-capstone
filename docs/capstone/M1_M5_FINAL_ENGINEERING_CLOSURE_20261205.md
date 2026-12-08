# M1–M5 final engineering closure — 2026-12-05

## Decision

The supported M1–M5 engineering baseline is **CLOSED WITH EXPLICIT LIMITATIONS**.
The nonadaptive pipeline, safety barriers, bounded deception/action layers and
approved live experiments are evidenced. M5-L3 RATE_LIMIT remains
`INCONCLUSIVE_KERNEL_COUNTERS`; it is not promoted to PASS. Detector
effectiveness, genuine detector-triggered containment, canonical B6-B2
compatibility and RQ3 adaptation remain unsupported/deferred. M6 dashboard work
is not started by this closure.

## Requirement-to-evidence matrix

| Requirement | Implementation | Tests | Real evidence | Acceptance | Remaining issue |
|---|---|---|---|---|---|
| B5 capture lifecycle and provenance | `src/homenet_aiss/ingestion/` | live-ingestion, lifecycle and watchdog suites | R3 Stage-A; M5-L1 aggregate | PASS_SCOPED_INGESTION; RESOURCE_PARTIAL | RSS/FD telemetry is UNKNOWN |
| Operational feature/scoring path | `operational_v1/` | M1/M4/operational suites | M5 rootless; prior live score | PASS_ENGINEERING | no effectiveness claim |
| Fail-closed model/artifact checks | provisioning and runtime contracts | artifact/provenance negative tests | governed manifests | PASS_ENGINEERING | frozen artifacts unavailable in 33 tests |
| Contextual policy and simulated action | policy/action boundary | M1/M4 and simulator tests | M5 rootless | PASS_SCOPED | no automatic actuation |
| S8 owner-scoped BLOCK | `executor/s8_*` | 55 focused S8/tc/R3 tests | M5-L2 external evidence | PASS_ACTION_LAYER | detector did not trigger it |
| tc RATE_LIMIT | `executor/tc_lab.py`, `tc_worker.py` | tc and worker tests | M5-L3 external evidence | INCONCLUSIVE | `not_in_hw`, zero counters, 100/100 replies |
| Namespace DNAT/deception | `deception/`, NAT executor | M2/deception tests | M5-L4 external evidence | PASS_ACTION_LAYER_AND_DECEPTION | ground truth UNKNOWN |
| Controller crash recovery | supervised worker/watchdog | worker/recovery tests | M5-L5 external evidence | PASS_CONTROLLER_CRASH_RECOVERY | not detector-triggered |
| M3 adaptation barrier | `adaptation/` | M3 adversarial tests | M3/M4 rootless evidence | ENGINEERING_PASS; RQ3 NO-GO | no approved protocol/evaluation |
| M4 nonadaptive closed loop | runtime/API/ledger | M4 and integration tests | rootless evidence | PASS_SCOPED | production worker inactive |
| Host safety and cleanup | namespace identity/snapshot contracts | R3/S8 tests | all M5-L2–L5 manifests | PASS_SCOPED | no host-wide change observed |

## M5 live evidence

The independent approval is GitHub issue comment `7422370577` by
`reviewer` at `2026-12-04T19:46:42Z`. The exact execution results,
manifest digests and external evidence paths are in
[`m5/M5_LIVE_EXECUTION_RECORD_20261205.md`](m5/M5_LIVE_EXECUTION_RECORD_20261205.md).

L2 BLOCK, L4 DNAT/deception and L5 controller-crash recovery passed their
bounded action-layer criteria. L3 was stopped at the evidence boundary: the
approved ingress flower/police rule read back with `not_in_hw`, zero packet and
byte counters, and the bounded source flood returned 100/100 ICMP replies.
This observation is compatible with several unresolved explanations and does
not identify a single root cause:

1. ingress attachment may not be the packet path actually carrying the test;
2. flower predicates may not match the delivered frame representation;
3. the sample may be below the effective police/burst threshold;
4. the kernel may expose software-only statistics differently from the queried
   JSON object; or
5. installation/read-back and traffic timing may have raced.

No replacement policing implementation was guessed. A fresh action-specific
approval is required before any new privileged L3 diagnostic or repair run.

## Regression and governed artifacts

The M1–M5 focused gate collected **110 passed** tests. The full repository suite
collected **581 tests: 548 passed and 33 governed frozen-artifact/workload
failures**. The 33 failures are preserved; no artifacts, hashes, thresholds or
research results were regenerated or weakened. Missing files include governed
portability/workload fixtures and frozen model checkpoints; their recovery is a
research-governance task, not an engineering substitute.

## Historical contradictions

Older M5 closeout and claim-index passages still describe L2–L5 as pending
review or unevaluated. Those passages are historical snapshots. The current
2026-12-05 addenda, M5 acceptance, experiment matrix and execution record are
authoritative for the reviewed runs; prior evidence remains unpooled.

## Security cleanup

The temporary `/etc/sudoers.d/homenet-aiss` unrestricted rule was removed after
the privileged experiments. Its pre-removal SHA-256 is recorded outside Git at
`/home/user/HN-AISS-M5-SUDO-CLEANUP-20261205/rule.sha256`; the file is absent
and `sudo -n -k true` now correctly requires a password. `visudo` reported only
pre-existing permission warnings for unrelated sudoers files.

## Final gates

- Engineering M1–M5: **PASS_SCOPED_WITH_L3_INCONCLUSIVE**
- M5-L3 RATE_LIMIT: **INCONCLUSIVE; fresh authorized repair required**
- Detector effectiveness: **NOT_VALIDATED**
- Genuine detector-triggered containment: **NOT_VALIDATED**
- Canonical B6-B2 115-feature path: **NO-GO**
- RQ3 adaptation: **DEFERRED/NO-GO**
- Production enforcement: **NOT_AUTHORIZED**
- M6 dashboard: **READY ONLY AFTER OWNER REVIEW; NOT STARTED HERE**

---

## Later M6 supersession note — 2026-12-05

This M1–M5 closure remains the authoritative historical acceptance for M1–M5 and its scoped M5 measurements. Its statement that M6 was not started describes the state at the time this document was written and is superseded by the later M6 implementation and final release.

M6 dashboard engineering was subsequently accepted with documented limitations and merged to `main` by PR #23, merge commit `905657a69059aff585d85bb278e755f738d25139`. See [M6 final release acceptance](m6/M6_FINAL_RELEASE_ACCEPTANCE_20261205.md) and [repository audit](REPOSITORY_AUDIT_20261205.md).

No M1–M5 result changes: M5-L3 remains inconclusive; detector effectiveness and genuine detector-triggered containment remain NOT_VALIDATED; B6-B2 remains NO-GO; RQ3 remains deferred; production enforcement remains NOT_AUTHORIZED.
