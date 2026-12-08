# HomeNet-AiSS — Control Repository Index and Operating Contract

> **Current checkpoint, 2026-12-05:** PR #23 merged the M6 final dashboard release at `905657a69059aff585d85bb278e755f738d25139`; PR #24 merged the repository audit/control refresh. Current `main` includes PR #24 and subsequent documentation-consistency commits; fetch the live branch head before each task. M0–M5 engineering is scoped-closed with M5-L3 RATE_LIMIT inconclusive; M6 is `PASS_WITH_DOCUMENTED_LIMITATIONS` as a rootless, read-only dashboard release. RQ1/RQ2/RQ4 findings remain frozen, RQ3 is deferred/NO-GO, B6-B2 remains NO-GO, detector effectiveness and genuine detector-triggered containment are NOT_VALIDATED, and production enforcement remains NOT_AUTHORIZED. See [Current Control Status](CURRENT_CONTROL_STATUS_20261205.md) and [Repository Audit](REPOSITORY_AUDIT_20261205.md).

**Effective:** 2026-12-05  
**Active delivery:** Linux x86_64 laptop; final report and panel-demo preparation. No Jetson deployment.  
**Current engineering gate:** M0–M5 scoped closure and M6 merged engineering release; M5-L3 remains inconclusive.  
**Canonical source branch:** `main`; verify live HEAD before every task.  
**Historical implementation branch:** `feat/issue16-operational-complete`; do not assume it is the current integration ref.

## What to read first (in order)

| 0. Latest repository audit | [REPOSITORY_AUDIT_20261205.md](REPOSITORY_AUDIT_20261205.md) | Current GitHub HEAD, architecture inventory, control drift, open PR/issues, test-count discrepancy and local verification actions |
| Authority | File | What it controls |
|---|---|---|
| 1. Scientific | Project research roadmap and approved `research/gates/` research contracts | RQs, hypotheses, datasets, thresholds, experimental validity, publication claims, RQ3 deferral. Frozen findings cannot be changed by engineering convenience |
| 2. Active engineering | [HOMENET_AISS_REMAINING_VISION_ROADMAP.md](HOMENET_AISS_REMAINING_VISION_ROADMAP.md) | M0–M6 deliverables, exit gates, sequence, scope and authorized Codex shots |
| 3. Current control state | [`.planning/STATE.md`](../../.planning/STATE.md) | Historical state plus newest active continuation section. Older August YAML/status fields are **historical legacy fields**, not a license to restart B6-B2 |
| 4. Research / historical planning | [`.planning/ROADMAP.md`](../../.planning/ROADMAP.md), [`.planning/REQUIREMENTS.md`](../../.planning/REQUIREMENTS.md), [`.planning/CAPSTONE_COMPLETION_PLAN.md`](../../.planning/CAPSTONE_COMPLETION_PLAN.md) | Earlier research / B-phase planning; read for provenance, not as current implementation task list |
| 5. Evidence and release boundaries | [final-report/ACCEPTANCE_MATRIX.md](final-report/ACCEPTANCE_MATRIX.md), [final-report/LIMITATIONS.md](final-report/LIMITATIONS.md), [final-report/FULL_SUITE_RESULTS.md](final-report/FULL_SUITE_RESULTS.md) | Actual tested versus unsupported capabilities, regressions and scientific limitations |
| 6. Operator safety | [ISSUE16_STAGE_B_RUNBOOK.md](ISSUE16_STAGE_B_RUNBOOK.md), [FINAL_LAPTOP_OPERATIONAL_ACCEPTANCE.md](FINAL_LAPTOP_OPERATIONAL_ACCEPTANCE.md), `research/gates/s8-stage-b-action-approval-template.json` | Explicit namespace-only approvals, TTL, rollback, traffic-effect and host-state evidence |
| 7. Report handoff | [final-report/TEAMMATE_FINAL_REPORT_HANDOFF.md](final-report/TEAMMATE_FINAL_REPORT_HANDOFF.md) | Report inputs, benchmark plots, missing evidence and wording constraints |
| 8. S8 bridge | [S8_WORKER_BRIDGE_CONTRACT.md](S8_WORKER_BRIDGE_CONTRACT.md), [S8_BRIDGE_LIVE_AUTHORIZATION_TEMPLATE.md](S8_BRIDGE_LIVE_AUTHORIZATION_TEMPLATE.md) | Authenticated opt-in bridge contract and required per-run approval record |
| 9. Physical panel demo | [Live physical demo tracker](demo/LIVE_PHYSICAL_DEMO_TRACKER_20261205.md) | T3U/M5StickC Plus2/MacBook topology, read-only preflight, safety gates, packet-visibility qualification and evidence plan |

**Control audit:** [CONTROL_AUDIT_20261204.md](CONTROL_AUDIT_20261204.md) records reviewed surfaces, conflicts and corrections. It is a documentation audit, not a new test run.

## Latest M0–M6 engineering status

- M0–M4: scoped backend/runtime engineering acceptance is recorded in their dated acceptance reports.
- M5 rootless benchmark: `PASS_SCOPED_ROOTLESS_ENGINEERING`; M5-L1 ingestion: `PASS_SCOPED_INGESTION; RESOURCE_PARTIAL`.
- M5-L2 BLOCK: `PASS_ACTION_LAYER`; M5-L3 RATE_LIMIT: `INCONCLUSIVE_KERNEL_COUNTERS`; M5-L4 DNAT/deception: `PASS_ACTION_LAYER_AND_DECEPTION`; M5-L5 controller crash: `PASS_CONTROLLER_CRASH_RECOVERY`.
- M6 dashboard: `PASS_WITH_DOCUMENTED_LIMITATIONS`, merged to `main` by PR #23. Seven read-only views, bounded SQLite metric history, provenance-safe event pagination and responsive browser acceptance are documented in the final M6 report.
- M6/source-level audit selection: **282 passed, 1 skipped**. The clean `origin/main` full suite is verified as **619 collected / 580 passed / 38 governed frozen-input failures / 1 skipped**. Raw logs and the exact eight-file failure classification are in [SOURCE_LEVEL_AUDIT_20261205.md](SOURCE_LEVEL_AUDIT_20261205.md); the historical 33-failure M0–M5 classification remains unchanged.
- Research/operational gates remain separate: RQ3 DEFERRED/NO-GO; B6-B2 NO-GO; detector effectiveness NOT_VALIDATED; genuine detector-triggered containment NOT_VALIDATED; production enforcement NOT_AUTHORIZED.
- Physical panel demo workstream `DEMO-PHYSICAL-20261205-001` is in `PLANNING_AND_READ_ONLY_PREFLIGHT`; no AP, capture, packet-generation or host-network mutation has been executed. See [live physical demo tracker](demo/LIVE_PHYSICAL_DEMO_TRACKER_20261205.md).

The detailed GitHub tree, branch/PR inventory and documentation-drift findings are in [REPOSITORY_AUDIT_20261205.md](REPOSITORY_AUDIT_20261205.md).

## Historical M0–M4 engineering boundary snapshot

The following older entries are retained for implementation provenance; later M5/M6 acceptance and current control status supersede their earlier "next milestone" wording.

- Bounded live source observed and scoped isolated-lab nftables BLOCK and tc RATE_LIMIT were individually qualified. The independent BLOCK controller-death containment interval remains **INCONCLUSIVE**.
- A separately versioned 18-feature Isolation Forest runtime, policy *proposals*, supervised operator lifecycle, model artifact integrity checks, SQLite and versioned read-only API/metrics exist and have rootless test evidence.
- The normal operational service remains **SIMULATED_OFFLINE / NOT_AUTHORIZED** for kernel execution; this is deliberate. No genuine detector-triggered containment/effectiveness evaluation is accepted.
- M1 now has a fail-closed evaluation workflow and rootless proposal correlation, but effectiveness and autonomous containment remain `NOT_VALIDATED`.
- M2 now has a loopback-only replaceable deception provider, hashed interaction evidence and dry-run REDIRECT contracts; namespace isolation and real REDIRECT remain `BLOCKED`/`NOT_AUTHORIZED`.
- M3 now has a disabled-by-default provenance/candidate/promotion/rollback barrier; RQ3 remains `DEFERRED` and no trusted model is updated.
- M4 now has a rootless nonadaptive closed-loop ledger and read-only lifecycle/adaptation status surfaces; privileged detector-triggered containment remains `NOT_VALIDATED`.
- Historical canonical 115-feature B6-B2 remains **NO-GO**; separate 18-feature operational baseline is **not** N-BaIoT-equivalent.
- Latest rootless evidence: 175 scoped operational/action tests pass; final compatible full suite is 486 PASS / 33 frozen-artifact failures; synthetic telemetry benchmark 15,860.14 vs 15,663.14 packets/s for the matched configuration.
- Final M0–M4 backend acceptance (2026-12-04) adds a bounded/idempotent
  operational-runtime shutdown/idempotency repairs and 87-test focused integration gate.
  The exact committed-tree suite collected 570 tests: 537 passed and 33
  governed frozen-artifact/workload tests remained unavailable. See
  `M0_M4_FINAL_BACKEND_INTEGRATION_ACCEPTANCE.md`; this does not change the
  scoped live/action or scientific gates above.
- The final live-loop review confirms the operational-to-S8 worker bridge is
  implemented and rootless-verified but remains opt-in and disabled; genuine
  detector-triggered kernel execution remains `BLOCKED` pending fresh
  action-specific authorization and live kernel evidence. See
  `S8_WORKER_BRIDGE_CONTRACT.md`.

## Approved implementation batches

**M0 closeout → Shot 1 [M1 + M2] → Shot 2 [M3 + M4] → final Shot [M5 + M6].**

Each paired shot may share one Codex master prompt **but each individual milestone has its own PASS / FAIL / INCONCLUSIVE / BLOCKED / NOT_VALIDATED gate**. No milestone may borrow another's evidence to claim autonomous protection, deception effectiveness, adaptation success or performance.

Internal execution: **Inspect → GSD Discuss → Plan → Execute → unit/contract tests → integration tests → separately approved isolated live qualification → Verify → raw evidence freeze → Ship**.

M1 detector must use an independently sealed benign/held-out evaluation and frozen validation-only thresholds. M2 should use isolated replaceable deception components, preserve sessions and verify isolation before any REDIRECT. M3 cannot claim or run adaptation hypothesis testing without approved RQ3 protocol/held-out/leakage and benign-safety gate; M4 can test nonadaptive accepted paths while M3 remains blocked. M5 needs traceable measured results, not fabricated plots. M6 laptop + M5StickC Plus2/hotspot topology must demonstrate actual capture/control placement; do not assume traffic visibility. No Jetson/JetPack/ARM64 deployment required.

## Next-session / Codex startup checklist

1. Read this index, active roadmap and newest STATE continuation, then verify branch, SHA, `git status`, local dirty manuscripts and open/pending Codex changes. **Never force-reset or overwrite ongoing milestone work.**
2. Verify the M0 report, hashes and durability of raw evidence (especially files previously under `/tmp`) before relying on it for later milestones.
3. Confirm accepted research gates and RQ3 status, then inspect implementation and design a scoped M1+M2 batch without silently enabling production firewall or claiming model accuracy.
4. Every new privileged action needs **fresh, action-specific operator authorization** and exact namespace/interface/command/TTL/watchdog/rollback/host baseline. Rootless tests are not kernel action qualification.
5. Record each experiment's ID + commit + config + dataset/workload/hash + seed + environment + raw outputs; preserve failures, publish figures from measured data only.
6. Before shipping: update active roadmap M-status, STATE current-section, acceptance/limitations and claim-evidence ledger; commit and push scoped changes; report actual test failures and blocked approvals.
7. When documentation conflicts, distinguish **historical** from **current** and **engineering scope** from **scientific authority**. Stop on unresolved scientific contradiction.

## Explicit exclusions and claim discipline

No Jetson deployment; no uncontrolled host LAN/Internet mutation; no ARP spoofing as preferred scientific capture; no fake alert results; no calling DROP VLAN isolation; no claiming IF/AE agreement calibrated confidence; no treating vendor-risk guesses as exact CVE/CVSS; no mixing malicious honeypot data into trusted-benign normality training. Prior RQ1 H1 NOT_SUPPORTED, RQ2 H2 SUPPORTED and RQ4 frozen results remain unchanged. RQ3 remains deferred.

**This index summarizes current control decisions; it is not an operator authorization, a grant of research approval, or a claim that the full vision has passed.**

## Host privilege status

The M1–M5 closure preserves evidence that the temporary unrestricted passwordless sudo rule was removed and that noninteractive sudo was denied at that historical cleanup checkpoint. The M6 final acceptance could not inspect current `/etc/sudoers.d` contents without privilege and therefore records `HOST_SUDO_CURRENT_STATE=UNVERIFIED`. Do not state that the host's present sudoers state is verified from the historical cleanup record, and do not re-enable unrestricted passwordless sudo.

Any future privileged lab action still requires its exact action-specific scope, owner, namespace/interface identity, TTL, watchdog, rollback and host-baseline evidence. This repository audit did not run privileged operations.

**Control boundary:** This index is not an operator authorization, a grant of research approval, or a claim that the full autonomous-defence vision has passed.
