# M1 + M2 gap-closure matrix — 2026-12-04

This matrix records the final rootless engineering review and the blockers
that require a separate operator authorization or research evidence package.
It is not a live qualification record.

| Gap ID | Expected behavior | Observed behavior | Correction / decision | Test or evidence | Gate |
|---|---|---|---|---|---|
| M1-01 | Packet metadata produces an 18-feature vector and genuine IF score | Operational pipeline extracts complete windows and records model score/provenance | Retained existing pipeline; added explicit fail-closed evaluation workflow | `tests/test_m1_m2_integration.py`, `tests/test_operational_evaluation_workflow.py` | TESTED_ROOTLESS |
| M1-02 | Held-out effectiveness is independently measurable | No independently sealed benign and suspicious operational sessions are available | Do not tune, synthesize or claim effectiveness; workflow returns `DETECTOR_EFFECTIVENESS_NOT_VALIDATED` | Evaluation workflow negative gate | NOT_VALIDATED |
| M1-03 | Detector proposal is separated from kernel actuation | Default gateway is `SIMULATED_OFFLINE`; production worker is inactive | Preserve typed action boundary and require an exact authorization reference for `LAB_EXECUTE` | `tests/test_operational_actions.py`, `tests/test_network_actions.py` | NOT_AUTHORIZED |
| M1-04 | Authorized action has ownership, TTL, rollback and recovery | Fresh sealed M1 package bound exact namespaces, endpoints, 30-second TTL and independent watchdogs; both owned objects were removed and absence verified | Accept action-layer effect only; preserve detector and controller-crash gates separately | `/home/user/HN-AISS-M1-STAGE-B-20261204-a74kdq6w`, final qualification record | PASS_ACTION_LAYER_ONLY |
| M1-05 | End-to-end genuine detector-triggered containment is demonstrated | No qualifying detector-triggered action was run; correlation record is `NOT_OBSERVED` | Keep detector-triggered containment unvalidated; separately label action-layer evidence | `detector-correlation.json`, M1 acceptance report | NOT_VALIDATED |
| M1-06 | Controller termination is recovered independently | Watchdogs qualified deadline expiry and rollback; no controller-kill case was claimed | Require a fresh crash-specific run before making this claim | watchdog receipts and final qualification record | NOT_VALIDATED |
| M2-01 | Bounded SSH/Telnet-like and HTTP deception services | Loopback provider starts/stops, records sessions and bounded payload digests; no command execution | Hardened startup cleanup, bounded session/payload configuration and stop failure reporting | `tests/test_deception.py`, `tests/test_m1_m2_integration.py` | TESTED_ROOTLESS |
| M2-02 | Evidence survives restart and detects tampering | JSONL is fsynced and idempotent; external mutation is now detected before sealing | Fail closed when integrity is not `VERIFIED` | `test_evidence_seal_fails_closed_after_tampering` | TESTED_ROOTLESS |
| M2-03 | Redirect target is explicit and isolated | Prior contract accepted a non-protected address without an explicit approved destination scope | Added `approved_redirect_cidrs` and `redirect_interfaces`; default scope is empty and rejects real targets | Redirect scope negative tests | TESTED_ROOTLESS |
| M2-04 | Isolated honeypot has no protected-network or Internet reachability | Fresh three-namespace run had only private connected routes and no default route; host digest was unchanged | Accept bounded isolation proof only; no public exposure claim | Stage-C identity seal and host-restoration record | PASS_SCOPED |
| M2-05 | Real DNAT has verified traffic effect and rollback | Gateway `ha-gs` DNAT translated all three approved ports; manual rollback restored refusal and watchdog expiry removed the owned table | Keep default gateway dry-run; enable only through the explicit namespace executor and authorization | Stage-C action receipts, traffic results and watchdog receipt | PASS_SCOPED |
| M2-06 | Honeypot receives traffic on the approved packet path | Receiver listener at `10.250.42.20` received 7 source sessions; all three translated banners matched | Preserve UNKNOWN ground truth and source/action correlation; do not infer attack labels | Provider evidence manifest and Stage-C traffic results | PASS_SCOPED |
| SB-01 | Pre-creation approval binds actual host and tool identity | Self inode and tool versions are observed, but `/proc/1/ns/net` and unprivileged host nftables inventory are unavailable | Leave package `STAGE_A_PREPARED_NOT_APPROVED`; operator must supply external host identity and sign exact Stage-A scope/expiry | Read-only preflight record, Stage-A procedure and authorization template | BLOCKED |
| M1M2-01 | Complete qualification record is reproducible | M1 and M2 action-layer identity/effect evidence are sealed and manifest-verified; detector coupling remains absent | Ship bounded M1/M2 action-layer results, retain detector and REDIRECT gates separately | Final qualification record, correlation record and focused suite | M1 PASS_ACTION_LAYER_ONLY / M2 PASS_SCOPED |

## Acceptance summary

- `M1_ROOTLESS_ENGINEERING`: `PASS`
- `M1_DETECTOR_EFFECTIVENESS`: `NOT_VALIDATED`
- `M1_GENUINE_DETECTOR_TO_POLICY`: `TESTED_ROOTLESS`
- `M1_AUTHORIZED_EXECUTOR`: `PASS_ACTION_LAYER_ONLY`
- `M1_KERNEL_TRAFFIC_EFFECT`: `PASS_ACTION_LAYER_ONLY`
- `M1_WATCHDOG_RECOVERY`: `PASS` for deadline expiry and owned rollback; controller-crash recovery `NOT_VALIDATED`
- `M1_END_TO_END_QUALIFICATION`: `BLOCKED`
- `M2_ROOTLESS_PROVIDER`: `PASS`
- `M2_ISOLATED_HONEYPOT`: `PASS_SCOPED`
- `M2_SESSION_EVIDENCE`: `TESTED_ROOTLESS`
- `M2_PROTECTED_NETWORK_ISOLATION`: `PASS_SCOPED` (private routes/no-default-route proof; no public exposure claim)
- `M2_AUTHORIZED_REDIRECT`: `PASS_SCOPED` for DNAT; REDIRECT remains unimplemented
- `M2_TRAFFIC_EFFECT_AND_CORRELATION`: `PASS_SCOPED`
- `M2_ROLLBACK_AND_RECOVERY`: `PASS_SCOPED`
- `M2_END_TO_END_QUALIFICATION`: `PASS_SCOPED`; detector integration remains separate

The sealed action-layer evidence and exact gate distinctions are recorded in
[`M1_M2_FINAL_STAGE_BC_QUALIFICATION_20261204.md`](M1_M2_FINAL_STAGE_BC_QUALIFICATION_20261204.md).
