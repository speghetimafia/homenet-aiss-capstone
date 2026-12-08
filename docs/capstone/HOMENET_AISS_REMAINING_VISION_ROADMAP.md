# HomeNet-AiSS — Remaining Vision and Milestone Control

> **Current checkpoint, 2026-12-05:** M0–M5 engineering is scoped-closed with M5-L3 RATE_LIMIT inconclusive. M6 dashboard engineering is complete and merged with `PASS_WITH_DOCUMENTED_LIMITATIONS` (rootless/read-only scope). The source-level audit verified 619 collected / 580 passed / 38 governed frozen-input failures / 1 skipped, with raw logs preserved outside Git; see [Source-Level Audit](SOURCE_LEVEL_AUDIT_20261205.md). The next project work is final report evidence reconciliation and controlled panel-demo preparation—not another dashboard implementation sprint. Scientific gates remain unchanged: RQ1 H1 NOT_SUPPORTED; RQ2 H2 SUPPORTED within the governed offline evaluation; RQ3 DEFERRED/NO-GO; RQ4 descriptive x86_64 results; B6-B2 NO-GO; detector effectiveness and genuine detector-triggered containment NOT_VALIDATED; production enforcement NOT_AUTHORIZED.

**Decision date:** 2026-12-05  
**Status:** engineering milestones M0–M6 shipped within their scoped acceptance boundaries; research and operational qualification gates remain open where explicitly stated  
**Target:** Linux x86_64 laptop demonstration; no Jetson/JetPack/ARM64 deployment  
**Read with:** [Current Control Status](CURRENT_CONTROL_STATUS_20261205.md), [Control Repository Index](CONTROL_REPO_INDEX.md), `.planning/STATE.md`, research methodology/gates, [report acceptance matrix](final-report/ACCEPTANCE_MATRIX.md) and [limitations](final-report/LIMITATIONS.md).

## Current milestone status

| ID | Milestone | Current decision | Important boundary |
|---|---|---|---|
| M0 | Observability, service reliability and evidence control | **SCOPED ENGINEERING CLOSED** | Historical frozen-artifact/workload test failures remain classified; no artifact regeneration |
| M1 | Operational detector path and supervised defence boundary | **ENGINEERING/ACTION-LAYER SCOPE ACCEPTED** | Detector effectiveness and genuine detector-triggered containment NOT_VALIDATED |
| M2 | Deception and namespace DNAT | **SCOPED ACTION-LAYER/DECEPTION ACCEPTED** | No public exposure, detector coupling or deception-ground-truth claim |
| M3 | Governed adaptation barrier | **ENGINEERING BARRIER PASS; RQ3 DEFERRED/NO-GO** | No approved adaptation experiment or model update |
| M4 | Nonadaptive closed-loop integration | **ROOTLESS INTEGRATION PASS** | Does not qualify production worker or autonomous containment |
| M5 | Systems benchmarks and live qualification | **SCOPED: ROOTLESS PASS; L1 PASS/RESOURCE PARTIAL; L2 PASS; L3 INCONCLUSIVE; L4 PASS; L5 PASS** | L3 counters do not establish rate limiting; no detector-effectiveness claim |
| M6 | Read-only operational dashboard | **PASS_WITH_DOCUMENTED_LIMITATIONS; MERGED TO MAIN** | Rootless/replay-backed dashboard; live capture and production enforcement not qualified |

## Non-negotiable end state

HomeNet-AiSS is **not complete** merely because an operational anomaly monitor, isolated BLOCK/RATE_LIMIT drivers and dashboard are present. The original capstone vision requires experimentally defensible **detection → contextual decision → supervised autonomous defence → deception/honeypot evidence → governed adaptation → re-evaluation**, demonstrated on the laptop in a controlled network. The integrated capability must never be claimed functional, effective or autonomous until separately tested.

**Source priority:** The research roadmap/gates control scientific methodology, RQs and claims; this file controls the *remaining engineering delivery sequence*. Existing frozen outcomes and immutable experiments are not reopened by engineering milestones.

## Historical engineering baseline (2026-12-04; superseded by the current milestone table above)

- Branch `feat/issue16-operational-complete`; observability baseline commit `7cbc5be1fe197d5d8e249e6432f72932369a6f70`; M0 report/evidence cleanup commit `e1ed1818603ab01fc36849750542eb4168e7e44a`. Verify current HEAD and latest Codex evidence before the next phase; this is not a fixed future HEAD.
- Stage-A bounded live packet capture: previously qualified.
- Separate `LIVE_OPERATIONAL_V1` bounded 18-feature Isolation Forest, policy proposals, safe supervised laptop service, artifact verification, SQLite, versioned read-only APIs, telemetry and capture-readiness barrier: engineering implemented/tested.
- Namespace-only nftables BLOCK: the fresh Stage-B run measured 0% → 100% → 0% loss; tc RATE_LIMIT measured 0% baseline, 8% bounded-flood loss and 638 tc drops, then restored. Both are **scoped isolated action-layer results**, not evidence of detector-triggered defence. Sealed evidence: `/home/user/HN-AISS-M1-STAGE-B-20261204-a74kdq6w`.
- tc controller-death recovery qualified. BLOCK watchdog cleanup/object absence qualified, but controller-death containment interval was **INCONCLUSIVE** (1/3 replies).
- M0 cleanup: 175 scoped tests passed, and the final M0–M4 committed-tree rerun collected 569 tests with 536 passing / 33 failures tied to missing governed frozen artifacts/workloads. Historical 475/41 and 36/5 classifications remain preserved; the raw archive is under ignored `evidence/final-observability/` with a tracked SHA-256 inventory. One root-owned Stage-A JSON remains unreadable.
- M1/M2 gap-closure repair adds bounded provider lifecycle, tamper-detecting evidence sealing and explicit redirect destination/interface scope. M1 action-layer BLOCK/RATE_LIMIT and M2 namespace-local deception/DNAT are now qualified in the disposable namespace with watchdog rollback; independent detector effectiveness and controller-crash recovery remain unvalidated. M2 REDIRECT (as distinct from DNAT), public exposure and detector coupling remain unavailable.
- Final M0–M4 hardening adds durable action-receipt recovery across controller restarts, preventing duplicate submission of a previously sealed action ID; the focused integration gate remains green at 87 tests.
- Final live closed-loop review confirms the remaining gap is the authorized
  bridge from operational proposals to the independent S8 worker. Live
  detector-triggered containment is therefore `BLOCKED`, while prior scoped
  Stage-A/B/C evidence remains unchanged; M5/M6 are not started.
- Engineering model effectiveness: **NOT_VALIDATED**. Genuine detector-triggered containment: **NOT_VALIDATED**. Default enforcement: `SIMULATED_OFFLINE`, `NOT_AUTHORIZED`, worker inactive.
- M5 rootless systems measurements are **PASS_SCOPED** and the bounded L1 live
  ingestion slice is **PASS_SCOPED_INGESTION; RESOURCE_PARTIAL** under
  `docs/capstone/m5/M5_FINAL_ACCEPTANCE.md` and
  `docs/capstone/m5/M5_LIVE_EXECUTION_RECORD_20261204.md`; L2–L5 action timing,
  detector effectiveness and M6 remain separately gated. M6 is not started.
- Frozen canonical 115-feature B6-B2: **NO-GO**; never silently reconnect it to the independent 18-feature operational model.
- Research RQ1: H1 NOT_SUPPORTED; RQ2: H2 SUPPORTED; RQ4 findings closed; RQ3 adaptation DEFERRED and requires separate protocol approval.

## Historical milestone plan and original exit criteria

| ID | Milestone | Entry | Exit evidence / acceptance | Status |
|---|---|---|---|---|
| **M0** | Observability stabilization and durable report evidence | Existing operational baseline | API/data provenance consistent; trustworthy capture readiness; regressions classified; benchmark raw evidence durable and hashed; teammate handoff accurate | **ENGINEERING CLOSEOUT ACCEPTED WITH LIMITATIONS** — final M0–M4 rerun 536 PASS / 33 frozen-input FAIL; ignored raw archive locally verified, one root-owned Stage-A JSON unreadable |
| **M1** | Trusted-benign detector evaluation and supervised autonomous defence integration | M0 closed; isolate owned lab; approved action contract | Sealed train/validation/held-out sessions, false-positive/attack-variant metrics where data permits; frozen model/threshold; genuine packet→score→policy→authorization→kernel effect→rollback→receipt trace. Unvalidated scores may **propose**, never trigger uncontrolled blocking | **ACTION-LAYER QUALIFIED; EFFECTIVENESS NOT_VALIDATED / DETECTOR-TRIGGERED CONTAINMENT NOT_VALIDATED** |
| **M2** | Isolated deception and honeypots | M1 safety interfaces; separate deception threat/isolation contract | IoT-like SSH/Telnet and HTTP profiles if approved; isolated services, audit of interactions, session/event correlation; independently approved NAT with before/after evidence, no protected-network reachability | **BOUNDED NAMESPACE DECEPTION + DNAT QUALIFIED; DETECTOR/PUBLIC EXPOSURE NOT_AUTHORIZED; REDIRECT NOT_IMPLEMENTED** |
| **M3** | Governed deception-assisted adaptation | M2 evidence; explicit reopening and approval of deferred RQ3 protocol | Confirmed-adversarial provenance, separate adaptation mechanism, immutable candidate and baseline, frozen held-out variants, before/after effect and benign FP impact; rollback of harmful updates | **ENGINEERING BARRIER PASS; RQ3 DEFERRED / NO-GO** |
| **M4** | Integrated closed-loop and failure testing | M1–M3 engineering where approved | Controlled full chain: detection→decision→defence/deception→evidence→governed update→re-evaluation, restart/failure/action conflicts, isolation and rollback; unsupported branches labeled separately | **ROOTLESS NONADAPTIVE PASS; PRIVILEGED CONTAINMENT NOT_VALIDATED** |
| **M5** | Reproducible research/systems evaluation and reporting | Relevant experiments approved and implemented | IDs, commits, configs, seeds, artifact/data hashes, raw output, held-out evaluation, baselines and ablations, CPU/RAM/throughput/latency/drop/recovery metrics, statistics, figure scripts and claim-to-evidence ledger | **PARTIAL: ROOTLESS PASS_SCOPED + L1 INGESTION PASS_SCOPED; L2–L5 BLOCKED** |
| **M6** | Dashboard and laptop physical demo | Stable truth-preserving operational APIs; tested functionality | Real status for capture/model/actions/watchdog/honeypot/adaptation, clear LIVE/REPLAY/SIMULATED/UNKNOWN badges; verified laptop + M5StickC Plus2/hotspot topology and repeatable demo; no fabricated alerts | **NOT STARTED** |

Milestones can deliver a **partial or negative result**; do not declare PASS where gates remain BLOCKED/NOT_VALIDATED. Dashboard engineering is now merged; it does not substitute for unresolved M1/M5 detector-effectiveness or live-source research validation. The active **batched Codex execution order** is specified below; all individual milestone acceptance gates remain independent.

## Historical Codex implementation workflow (approved 2026-12-04; batches now delivered)

**Delivery batches:** **M0 → [M1 + M2] → [M3 + M4] → [M5 + M6].** One Codex master prompt per paired batch, with an internal sequence and separately recorded results for each milestone. The brackets indicate a **shared engineering workstream**, not scientific approval, unconditional dependency removal, or permission to bypass safety gates.

| Codex shot | Scope | Required deliverable and separate gates |
|---|---|---|
| **Completed — M0 closeout** | Finish observability, regression, durable raw evidence, API/telemetry and teammate handoff cleanup | **Engineering closeout accepted subject to explicit archive/suite limitations**; shipped at `e1ed181`; preserve ignored raw archive, unreadable Stage-A file and 33 frozen-input blockers |
| **Shot 1 — M1 + M2** | Detector evaluation and authorization-gated autonomous defence wiring **plus** isolated SSH/Telnet/HTTP deception, interaction logging, session correlation and reviewed NAT | M1: genuine detector evaluation and packet→policy→action→rollback acceptance; M2: independently safe honeypot/NAT and evidence acceptance; combined end-to-end test. If data/approval unavailable, mark relevant gate BLOCKED/NOT_VALIDATED while delivering independent safe engineering |
| **Shot 2 — M3 + M4** | Provenance-governed deception-assisted adaptation **plus** integration of defence/deception/evidence/re-evaluation and controlled fault tests | M3: only hypothesis/effectiveness evaluation if separate RQ3 research protocol is approved; otherwise gated implementation with NO adaptation claims. M4: end-to-end tests of every authorized/implemented branch, failure/restart/rollback and honest unimplemented-path labels |
| **Final shot — M5 + M6** | Research/system benchmarks, statistics and teammate report update **plus** dashboard and laptop/M5StickC Plus2 demo | M5: raw evidence, baselines, ablations, plots, traceable findings. M6: truthful operational dashboard, physically grounded capture/control topology and repeatable laptop demo. Independent completion decisions |

**Inside each Codex shot:** Inspect repository + frozen architecture/research context → GSD Discuss → Plan with scoped objectives/interfaces/gates → Execute smallest viable changes → focused unit/contract tests → integration tests → individually authorized isolated live qualification where needed → Verify evidence and safety, including host preservation and failure outcomes → freeze raw evidence/manifests/claim index → Ship reviewed commits and update roadmap + state. Do not stop at another plan unless genuinely blocked; do not overrun safety/research gates.

**Dependency gates still apply within batches:** First implement and test the M1 boundaries before permitting M2 REDIRECT integration; M2 deception provenance must be accepted before M3 consumes its evidence; M3 may only modify experimental adaptation pathways after research approval; M4 should exercise permitted frozen/non-adaptive paths even if M3 is BLOCKED. M5 can benchmark previously qualified components independently of blocked research claims; M6 can display those as BLOCKED/NOT_VALIDATED without faking success.

**Codex authorization:** The user authorizes ordinary source changes, tests, dependency provisioning and safe rootless workloads. Each *new* privileged live action requires a fresh, exact, operator-approved scope with identities, TTL, watchdog, rollback, host baselines and evidence; blanket approval or a prior Stage-B receipt is insufficient.

**Batch handoff contract:** For each paired shot, report separate M-statuses, exact branch/commit, test classifications, experiment identifiers, raw manifests/hashes, supported claims, blocked capabilities, command-tested reproduction, and next batch entry conditions. Commit planning changes and preserve historical results. No Jetson/ARM64 deployment.


## M0 engineering closeout decision (2026-12-04)

**Decision:** M0 `ENGINEERING_CLOSEOUT_ACCEPTED_WITH_LIMITATIONS`; move engineering planning focus to the combined **M1 + M2** batch. This accepts the documented rootless backend observability/provenance closeout; it does **not** approve detector effectiveness, genuine autonomous defence, production actions, RQ3 adaptation, historical artifacts, or physical testbed deployment.

Evidence: `docs/capstone/final-report/REPORT_HANDOFF_INDEX.md`, `FULL_SUITE_RESULTS.md`, `FROZEN_ARTIFACT_INVENTORY.md`, `ACCEPTANCE_MATRIX.md` and `evidence/final-observability/README.md` + tracked `SHA256SUMS`. User/Codex reported 373 matching local hashes; GitHub review verified only the tracked index, not ignored raw bytes. One root-owned Stage-A JSON remains inaccessible to the ordinary account. All 33 remaining full-suite failures depend on missing governed historical files; **do not relabel the full suite PASS**. Keep the archive durable beyond its current laptop location and record any future verification changes without overwriting prior evidence.

Before M1/M2 execution, inspect current head and clean/dirty state and independently validate local accessible evidence. Design M1 and M2 gates separately; no blanket root authorization.

## Safety, methodology and scope locks

1. Laptop-only deployment; **no Jetson Nano, JetPack or ARM64 delivery/benchmarking**. Historical evidence remains intact. Physical device/hotspot demo is M6, not current work.
2. Scoped root/sudo only after **fresh action-specific, operator-approved** identity, resources, commands, TTL, independent rollback and host-baseline evidence. No host firewall, Wi-Fi/VPN/DNS/default-route manipulation or public targets.
3. Baseline benign normality learning is separate from malicious honeypot evidence. No blind honeypot-driven IF/AE retraining. If RQ3 remains deferred, M3 can only deliver gated tooling/prototypes without a supported adaptation research claim.
4. Do not tune thresholds on final test data; don't label IF/AE agreement calibrated confidence; manufacturer-risk heuristic is not exact CVE/CVSS; DROP is BLOCK/CONTAIN, not VLAN isolation.
5. Don't invent novelty, attack detections, dataset properties, timings, plots, figures or significance. Preserve negative runs and raw evidence. Engineering Ship != research evidence supported.
6. Each claimed result must trace: research gap → RQ/hypothesis → implementation → experiment ID + exact commit + config + dataset/hash + seed/environment → raw evidence → statistics → finding → manuscript claim.
7. In isolated-lab experiments, differentiate forced action-layer qualification from **genuine detector-triggered action**. Default service is non-enforcing until separately validated/approved.
8. Never introduce deception networking that exposes protected host/network resources; prove containment and recovery.

## Future chat / Codex startup protocol

1. Read **this file**, `.planning/STATE.md`, `.planning/ROADMAP.md`, relevant research gates/roadmap, `docs/capstone/final-report/ACCEPTANCE_MATRIX.md`, `LIMITATIONS.md` and latest issue/commit/evidence. Verify current branch/HEAD, dirty worktrees, and whether Codex has unpushed modifications.
2. State **current M milestone and gate**, verified evidence, blockers, and next scoped GSD task before coding.
3. Never treat the old GSD August Phase 0–6 roadmap as newer than this dated implementation-continuation decision. Do **not** silently modify the old scientific research contract.
4. When finishing a milestone, update this table, `.planning/STATE.md` and the claim/evidence matrix with actual acceptance, keeping blocked gates visible. Commit changes for future chats.
5. If current source, previous acceptance, and scientific gates conflict: stop and reconcile explicitly, not by making a test green.

## Final host-security cleanup gate — temporary NOPASSWD rule

**OPEN (operator-reported, not independently verified):** On 2026-12-04 the operator enabled unrestricted `NOPASSWD: ALL` for local account `user` to allow HomeNet-AiSS testing. This applies to all processes under that account, not solely Codex. It must **not** be treated as permission to bypass action-specific topology, ownership, TTL, watchdog, rollback, or host-preservation gates.

**Mandatory final reminder:** At M6/final project completion and final GSD Ship/handoff, explicitly prompt the operator to **remove the temporary unrestricted passwordless sudo rule**; recommend reverting sooner when privileged experiments finish. Verify the exact originating sudoers rule, remove only that temporary rule, run `visudo -c`, invalidate sudo credentials with `sudo -k`, and confirm unrestricted noninteractive sudo no longer works (evaluate other permitted rules before interpreting `sudo -n true`). Preserve only sanitized verification evidence, without copying sensitive sudoers or credentials into Git.

**Final security gate:** `HOST_UNRESTRICTED_NOPASSWD_REMOVAL = PENDING_OPERATOR_VERIFICATION` until host-side evidence is provided. Never mark this PASS from a documentation edit alone. It is a host hardening closeout obligation, not an M1/M2 research-result claim.



## Controlled physical panel-demo workstream (opened 2026-12-05)

M0–M6 engineering acceptance remains unchanged. The current presentation
preparation is tracked separately in
[the live physical demo tracker](demo/LIVE_PHYSICAL_DEMO_TRACKER_20261205.md)
under `DEMO-PHYSICAL-20261205-001`.

The candidate testbed uses the Linux laptop, TP-Link Archer T3U
(`2357:0138`, `rtw88_8822bu`), M5StickC Plus2 and an operator-authorized
MacBook. The initial operator-supplied snapshot reports `wlan2` DOWN,
`hostapd` absent, `dnsmasq` installed, Cloudflare WARP and `wlan0`
active, and `net.ipv4.ip_forward=1`. The nftables/legacy firewall baseline
has not yet been captured. Therefore the AP topology is not yet authorized
or configured.

The immediate sequence is: (D0) read-only host/firewall/routing audit; (D1)
exact isolated-AP topology and rollback authorization; (D2) AP/client
qualification; (D3) empirical station-to-station packet-visibility
qualification; (D4) approved live ingestion; (D5) verified operational
18-feature score/policy/persistence/dashboard trace; (D6) bounded rehearsal,
cleanup and evidence sealing.

Do not assume that AP mode guarantees that unicast traffic between wireless
stations is visible to the host capture hook. Prove packet visibility and
reconcile sender, receiver and capture counters before integrating the
operational detector. Do not change `wlan0`, Cloudflare WARP, the default
route, global forwarding or unrelated host networking as a shortcut. No
Internet bridge, NAT/uplink forwarding, S8 action or production enforcement
is in scope. The operational action gateway remains
`SIMULATED_OFFLINE`.

The physical demonstration is an engineering presentation, not a new
research experiment unless a separate protocol and approval explicitly
define it. Preserve the existing 18-feature/115-feature separation, frozen
thresholds and all research claim boundaries. A successful GSD Ship gate
does not validate detector effectiveness or autonomous defence.
