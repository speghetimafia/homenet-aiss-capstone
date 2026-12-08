# Final M0–M4 live closed-loop qualification

**Implementation baseline:** `58a67e453bea9d31c4d6146b6b1836b8f5c14da2`
**Bridge implementation commit:** `f371cbf3c06becca2a4d1bb103100bda3693b895`
**Final regression repair commit:** `c2ab28ba7d8ad8743d8394344f45e82b9fca9975`
**Final bridge provenance commit:** `602d08b269b6102f6a4361a9fbf62e3e10281735`
**Branch:** `feat/issue16-operational-complete`
**Decision:** `PASS_SCOPED_ACTION_LAYER; DETECTOR_TRIGGERED_CONTAINMENT_NOT_VALIDATED`

## Preflight

`sudo -n true` succeeded. Read-only preflight found no disposable namespaces.
Current host-only digests were captured for links
(`8a4021ea22f144bd1349ee6760354aa2557fd36a0ca6ed67bd2604550fb9d54f`), routes
(`faf8a7623d95a65735ac3a0cc3a7543b82f07cd4b7cba6a472fd522dfd4d519b`) and
nftables (`d9c38b4026ed8382c024729fa08bcc5d2bca92581ccb2d9ecc29cfc6a93fc089`).
No network mutation was performed.

## Execution-path finding

The operational path produces genuine 18-feature scores and policy proposals,
but its default `ActionGateway` remains `SIMULATED_OFFLINE`. The reviewed
`S8WorkerBridgeExecutor` provides a narrowly scoped authenticated Unix socket,
durable request journal and worker-side provenance/scope checks. It is opt-in
only; `executor/s8_1.py` remains fail-closed and `s8_worker.py` still requires
an exact root-owned approval file, durable journal, pinned namespace and
independent watchdog. The fresh action-layer qualification is recorded below;
the genuine detector selected `MONITOR`, so no detector-triggered kernel action
was claimed.

## Gate decisions

| Gate | Result |
|---|---|
| M0 backend reliability | PASS, 87 focused rootless tests |
| M1 real packet → operational model | PASS, prior Stage-A scoped evidence |
| M1 genuine policy decision | PASS, engineering proposal path |
| M1 detector-triggered kernel action | NOT_VALIDATED, genuine score selected MONITOR |
| M1 kernel traffic effect | PASS, fresh independently authorized action-layer evidence |
| M1 controller-crash recovery | INCONCLUSIVE / NOT_VALIDATED |
| M2 deception/DNAT | PASS_SCOPED, prior sealed evidence |
| M2 session/action correlation | PASS, rootless and prior scoped evidence |
| M3 adaptation barrier | PASS, default `DEFERRED` |
| M4 nonadaptive closed loop | PASS, rootless |
| S8 bridge rootless engineering | PASS |
| M4 live closed loop | PASS_SCOPED_ACTION_LAYER; detector-triggered path NOT_VALIDATED |
| Active backend regressions | PASS, focused suite |
| Historical frozen research suite | BLOCKED, 33 governed failures |
| Detector effectiveness | NOT_VALIDATED |
| RQ3 research status | NO-GO / DEFERRED |

No detector score, threshold, model artifact, research split or policy was
altered to induce an action. M5/M6 remain unopened.

The bridge contract and per-run authorization template are
`S8_WORKER_BRIDGE_CONTRACT.md` and `S8_BRIDGE_LIVE_AUTHORIZATION_TEMPLATE.md`.

## Final S8 live bridge qualification (2026-12-04)

Experiment `HN-AISS-S8-ACTION-20261204-ecc16223` ran at commit
`48109b79b22865c4a3ea4d277618313cef8b5890` in the disposable
`hn-aiss-source → hn-aiss-gateway → hn-aiss-receiver` topology. The approval
bound host namespace inode `4026531833`, receiver inode `4026533205`, boot ID,
owner `d4b8332723aa41cda87caf27d3932346`, the exact source/destination,
interface and ICMP echo-request scope, model digest
`0fb0e241c6b91233400b3dfedab1c7a0acd9461157e0476d57c3fa52a8ce16a7`, worker
and watchdog identities, and a 10-second action TTL. The independent namespace
watchdog was armed with a 30-second maximum and removed only its claimed
resources.

The genuine passive run that supplied the event and feature window is
`/home/user/HN-AISS-S8-BRIDGE-20261204-fb6e095c`; its real IF score was
`0.13032011728418125` below the frozen threshold `0.1416955166300703`, and
policy remained `MONITOR`. The separately authorized action-layer request was
therefore explicitly **not** a detector-triggered action. It did install the
owned receiver nftables BLOCK (`ACTION_VERIFIED`, `KERNEL_NFTABLES_BLOCK`),
changed the source probe from 3/3 replies to 0/3 while active, and the
independent action watchdog returned `ACTION_ROLLED_BACK`; 3/3 replies
returned afterward. The worker journal reached `OBJECT_ABSENCE_VERIFIED`, the
namespace watchdog persisted `CLEANED`, all namespaces/interfaces disappeared,
and the host baseline comparison was `True`.

Immutable action evidence is
`/home/user/HN-AISS-S8-ACTION-20261204-ecc16223` with manifest SHA-256
`690df3162d13a869b860da875476bf2691be23458eaf70e4aaa9c73fa50b5f85`.
This is a scoped disposable action-layer qualification only. Production worker
activation, detector effectiveness and genuine detector-triggered containment
remain `NOT_AUTHORIZED`/`NOT_VALIDATED`; canonical B6-B2 remains `NO-GO`.
