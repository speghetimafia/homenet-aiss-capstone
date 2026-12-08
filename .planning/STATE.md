---
gsd_state_version: 1.0
milestone: v1.0
milestone_name: milestone
current_phase: B6B1
current_phase_name: clean-room-afterimage-core-reference-parity
status: B6B1_AFTERIMAGE_CORE_REFERENCE_PARITY_ACCEPTED
stopped_at: Phase B6-B1 Clean-Room AfterImage Core Reference Parity Accepted (B6-B2 Awaiting Human Authorization)
last_updated: "2026-12-05T23:59:00.000000+05:30"
last_activity: 2026-12-05
last_activity_desc: Repository control refresh after PR #23 merged M6 into main. Current delivery milestone M6_FINAL_ENGINEERING_RELEASE_MERGED; M0-M5 scoped engineering closure retained; research and live operational gates unchanged. Legacy GSD research phase B6-B1 remains a historical phase snapshot.
progress:
  total_phases: 12
  completed_phases: 6
  deferred_phases: 2
  pending_phases: 4
---

# Project State: HomeNet-AiSS

## Current authoritative delivery state — 2026-12-05

**Canonical branch:** `main`  
**Canonical HEAD:** latest `main` after PR #24 documentation/control refresh and follow-up consistency commits; fetch live HEAD before work.  
**Latest integrated increment:** PR #23 — M6 final dashboard release audit and hardening.  
**Current delivery milestone:** `M6_FINAL_ENGINEERING_RELEASE_MERGED`.

| Area | Current decision |
|---|---|
| M0–M4 | Scoped backend/runtime engineering acceptance preserved in dated records |
| M5 rootless | `PASS_SCOPED_ROOTLESS_ENGINEERING` |
| M5-L1 ingestion | `PASS_SCOPED_INGESTION; RESOURCE_PARTIAL` |
| M5-L2 BLOCK | `PASS_ACTION_LAYER` |
| M5-L3 RATE_LIMIT | `INCONCLUSIVE_KERNEL_COUNTERS` |
| M5-L4 DNAT/deception | `PASS_ACTION_LAYER_AND_DECEPTION` |
| M5-L5 controller crash | `PASS_CONTROLLER_CRASH_RECOVERY` |
| M6 dashboard | `PASS_WITH_DOCUMENTED_LIMITATIONS`; merged to main; read-only/rootless scope |
| RQ1 | H1 NOT_SUPPORTED |
| RQ2 | H2 SUPPORTED within governed offline evaluation |
| RQ3 | DEFERRED / NO-GO |
| RQ4 | Descriptive x86_64 operating-envelope findings |
| B6-B2 | NO-GO |
| Operational detector effectiveness | NOT_VALIDATED |
| Genuine detector-triggered containment | NOT_VALIDATED |
| Production enforcement | NOT_AUTHORIZED |

**Test-count reconciliation (verified by source-level audit):** The clean `origin/main` checkout collected **619** tests and completed with **580 passed, 38 governed frozen-input failures, 1 skipped**. Raw output and the failure classification are preserved in [SOURCE_LEVEL_AUDIT_20261205.md](../docs/capstone/SOURCE_LEVEL_AUDIT_20261205.md) and its external evidence directory. The focused M0–M6/action/runtime selection completed **282 passed, 1 skipped**. The historical 33-failure M0–M5 count remains unchanged as a dated result.

**Next work:** verify the raw M6 test log and update report material; finalize the teammate report handoff; prepare a repeatable, evidence-accurate panel demo. Do not reopen dashboard implementation without a demonstrated defect or approved requirement.

**Legacy GSD note:** The YAML `current_phase: B6B1` and the chronological entries below preserve the older research-phase tracker. They are not the current M0–M6 delivery status or an instruction to restart B6-B2. The active control entrypoints are [CONTROL_REPO_INDEX.md](../docs/capstone/CONTROL_REPO_INDEX.md), [CURRENT_CONTROL_STATUS_20261205.md](../docs/capstone/CURRENT_CONTROL_STATUS_20261205.md), [HOMENET_AISS_REMAINING_VISION_ROADMAP.md](../docs/capstone/HOMENET_AISS_REMAINING_VISION_ROADMAP.md), and [REPOSITORY_AUDIT_20261205.md](../docs/capstone/REPOSITORY_AUDIT_20261205.md).


> **V2 REAL HELD-OUT BENIGN TEST NEGATIVE (2026-12-02):** Hash-verified new owned-lab sessions yielded 33 train / 27 validation / 28 held-out benign eligible `LAB_WINDOW_V2` windows. Frozen `knn5_v2` artifact `aaf5b281dd55dcd6908b49ae0885cc06d7c5c5e65d74568802b3dbbc440a7789`, threshold `1.0736794584013813`, flagged **10/28 benign windows (35.7%)**. Uploaded PCAP/feature inspection and independent scoring reconstruction identify confounded rate/payload training coverage (legitimate `[10,0.5,58,1]` absent from train/validation) as likely mechanism. This **blocks automatic ML-triggered containment**; freeze V2 and design independent prospective full-factorial benign coverage with new validation/test, no test-set tuning. [Forensic record](../docs/capstone/inspection/LAB_WINDOW_V2_FIRST_BENIGN_HELDOUT_NEGATIVE_RESULT_2026-12-02.md).


> **V1 HELD-OUT ATTACK-EMULATION RESULT: NEGATIVE (2026-12-02):** Actual owned-lab nominal 200-request ICMP burst produced 400 packets, 3 real LAB_WINDOW_V1 shadow scores all `0.6729080670`, below frozen IF threshold `0.8593219366`: **0/3 flagged**. Independent capture comparison: 400/400 packet identities match, 29/33 numeric features exact, remaining 4 IAT-only near differences ≤6.473e-9; not yet an approved parity tolerance. Diagnostic confirmed max-validation threshold came from a sparse two-packet boundary window. **Preserve V1 negative, no test-set tuning**. Develop separately versioned V2 with explicit partial-window exclusion, diverse trusted-benign training and fresh unseen attack holdout; real S8 enforcement still independently blocked. [Evidence analysis](../docs/capstone/inspection/LAB_WINDOW_V1_HELDOUT_BURST_NEGATIVE_RESULT_2026-12-02.md).

> **TASK D LAB SHADOW CODE MERGED (2026-12-02):** PR #4 merged `c7b98df` as `228c07847d28efdffaa291c8c14b168e933fa904`; 5-second `LAB_WINDOW_V1` 11-feature event-time windows, manifest-bound trusted-benign Isolation Forest training, validation-only threshold, real numeric PCAP/capture-file scoring, SQLite `lab_shadow_v1` and source-labelled dashboard. Codex reports 127 rootless tests passing; synthetic fixtures/Chromium only. **NO real trusted-benign lab model, live detection outcome or kernel enforcement yet.** NEXT operator read-only namespace/environment preflight, then separate actual benign PCAP sessions and scored watch run. [Task D review](../docs/capstone/inspection/TASK_D_LAB_SHADOW_REVIEW_2026-12-02.md). Existing frozen N-BaIoT S6/S7 gate still NO-GO; current mode `SHADOW_NO_ACTION`.

> **TASK C MERGED, LIVE LAB PRODUCT ACCEPTANCE PENDING — 2026-12-02:** PR #3 merged read-only B5 capture JSONL dashboard and disabled nft PLAN journal into main (b2f14899cc179cac9cac1caf01dc5d7d8e1744c2). Codex reported 123 passing tests and Chromium **fake-source** smoke; real operator capture-to-browser not yet observed. No real kernel firewall apply/rollback or live frozen N-BaIoT model inference. Next: same-run lab capture→browser acceptance; parallel **new experimental lab-live model**, trained solely from trusted-benign windows with a frozen separate feature contract, initially shadow-only; S8-1 separately R3 gated. [Task C review](../docs/capstone/inspection/TASK_C_DEMONSTRATOR_CODE_REVIEW_2026-12-02.md).

> **PRODUCT-FIRST DELIVERY PIVOT (2026-12-02):** Owner requests one real end-product demonstrator, not an isolated S8 backend. [Product release contract](../docs/capstone/END_PRODUCT_RELEASE_PLAN_2026-12-02.md): additive live B5 observer in the existing loopback console, actual frozen **offline** IF/AE fixture decision/policy unchanged, and **conditional** real receiver-netns ICMP block+TTL+rollback displayed from a separate audited operator CLI after exact R3 gate; single coherent UI with honest mode/source labels. Do not imply live packet→115 frozen model inference, which S6-0 cannot validate. P1 UI live-observation integration, P2 S8-1 backend with independent watchdog and safety review, P3 acceptance/screenshot/runbook today if possible. Existing manuscripts, host and past evidence untouched.

> **S8-0 FAKE-ONLY EXECUTOR ACCEPTED AND MERGED (2026-12-02):** Codex user report: 115 rootless tests passed (6,057 dependency warnings). GitHub independent three-file source review verified DRY_RUN default, fake backend exact-type guard, approved-scope modeled LAB_EXECUTE, fake TTL/rollback/idempotence; NO actual firewall commands, watchdog process, durable ledger or namespace fd pinning. PR #2 merged into main as `894028c57472940b1ff5e7235e422f3d87c88d53`. **`S8_0_FAKE_EXECUTOR_ENGINEERING_ACCEPTED`**, but **`S8_1_NETWORK_ENFORCEMENT_ACCEPTED = NOT AUTHORIZED`**. Next implement separate hardened real namespace driver/watchdog under rootless tests, then independent R3 review and bounded operator test. See [S8-0 review](../docs/capstone/inspection/S8_0_FAKE_EXECUTOR_CODE_REVIEW_2026-12-02.md). S6 canonical and S7 remain blocked by absent 2018 vector oracle.

> **S6-0 CODEX SOURCE RESEARCH REVIEWED — NO-GO (2026-12-02):** 89-line read-only Codex Task A report reviewed against pinned upstream Kitsune commits (2018 Cython and 2020 Python): both public netStat variants omit H/emit 100, radius semantics changed from sqrt(var_a+var_b) to sqrt(var_a²+var_b²), 2D value ordering returns radius then magnitude while frozen schema is magnitude then radius, `std` labels mask variance in inspected implementations, H/HH shares state, B5 timestamp is processing time. Original N-BaIoT 2018 extractor not found. Contract Markdown 70/35/10 vs JSON 90/15/10 contradiction remains. `S6_0_ORACLE_RESEARCH_REVIEWED`, canonical S6 and S7 **NO-GO / NOT AUTHORIZED**. **NEXT: S8-0 executor rootless implementation/testing, no firewall application.** [Detailed source review](../docs/capstone/inspection/S6_0_ORACLE_PROVENANCE_REVIEW_2026-12-02.md).

> **OWNER S6–S8 COMPLETE EXECUTION MANDATE / GATED CRITICAL PATH — 2026-12-02:** User requests active work on S6, S7 and S8, not skipping to S9. [Locked plan](../docs/capstone/S6_S8_EXECUTION_CRITICAL_PATH_2026-12-02.md) starts **S6-0 independent N-BaIoT oracle/contract reconciliation immediately** and **S8-0 rootless namespace-only executor design in parallel**, then S6-1 canonical adapter only after reviewed research GO, S7 real packet-to-model chain only after 115-vector/device mapping parity, and S8-1 kernel apply/verify/rollback only after separate R3 safety review. S5 NO-GO still active, no false live inference or enforcement claims; S9 panel fallback remains supported.

> **S5 READ-ONLY FEATURE AUDIT COMPLETE — NO-GO (2026-12-02):** Frozen 115-column contract confirmed; pinned netStat emits 100 without H=15; original N-BaIoT extractor, HH/HpHp std-vs-var and pre/post-2020 radius semantics unresolved. B6-B1's 674 primitive comparisons are not full 115-vector parity. B5 processing-time timestamps differ from PCAP capture timestamps. **New explicit internal inconsistency:** B6-A narrative §10 reports 70 verified/35 inferred/10 unresolved, while the JSON matrix of 115 rows sums to 90/15/10. Do NOT silently reconcile; versioned corrective review required. **`S5_READ_ONLY_AUDIT_COMPLETED_NO_GO`; B6-B2/live detector remains NOT AUTHORIZED.** See [S5 audit](../docs/capstone/inspection/S5_FEATURE_COMPATIBILITY_AUDIT_2026-12-02.md). Prioritize S9 x86 measured demo readiness and original offline chain before 5 December; keep raw S2–S4 and frozen research evidence unchanged.

> **S4 REPLAY PARITY ACCEPTED — 2026-12-02:** S4 initial script replayed original immutable 12-frame S3-B PCAP twice with byte-identical JSONL outputs; assistant's malformed heredoc pipe prevented comparison and was preserved as a failed script checkpoint. Corrected S4-R1 reused existing files (no replay, new packets, or overwrites), verified original PCAP/JSONL hashes before/after, compared 12 ordered ICMP metadata records with the same-run B5 JSONL (6 each direction) and received `ORDERED_PACKET_METADATA_PARITY: PASS`, `S4_METADATA_REPLAY_VERIFIED: PASS`. Both derived outputs SHA256 `d600c34aeccae811f39a3030bcaf2d7f2afc7619f29ec7fc3fdc164b367bb91c`; comparison SHA256 `fe5b822e75ff33abc72e73fa1fd74311d32b77dde476b97f2bcdaa1a60f6a39d`. **`PCAP_REPLAY_VERIFIED` scoped to same-project parser on 12 ICMP packets; not independent 115-feature semantic or inference validation.** [S4 evidence](../docs/capstone/inspection/S4_PCAP_METADATA_REPLAY_2026-12-02.md). S5 feature-oracle review next, B6-B2 still independent research gate; panel offline demo preserved.

> **S3-B2 LIVE PASS, B5 FIX MERGED; S4 NEXT — 2026-12-02:** The patched `fix/b5-capture-lifecycle` at `cdbb1d4` ran in rebuilt observer `ha-o0` and produced 12 ICMP `PACKET_OBSERVED` (6/6 directions), 1 `SESSION_START`, **1 final `SESSION_STOP`** with `stop_timestamp_utc=2026-12-01T19:18:22.272397+00:00`, 0 reported parser or queue drops, clean process exit. Original failed S3-B preserved separately. **`S3_B2_PATCHED_CAPTURE_ACCEPTED`, `PASSIVE_CAPTURE_ACCEPTED` within bounded owned low-volume x86 namespace scope.** New JSONL SHA-256 `4690d5d667cc78a64356f24de3df141b0c41969569e40fbbd2c2e94ce0d85e37`. PR #1 merged into remote `main` as `c111b2c1`; no local checkout mutation, 16 manuscript edits remain protected. Next S4: replay original **same-run** failed S3-B PCAP (12 frames, known SHA) into new independent S4 evidence dir and compare ordered metadata against original 12-row B5 JSONL, NOT S3-B2. See [S3 incident and S4 protocol](../docs/capstone/inspection/S3B_B5_SESSION_FINALIZATION_2026-12-02.md). Live 115-feature detector, lossless throughput and real enforcement remain unvalidated.

> **B5 STOP FIX CODE REVIEWED, LIVE RETEST PENDING (2026-12-02):** GitHub fix/b5-capture-lifecycle tip cdbb1d4 verified: 3 scoped source/test files; operator/Codex reports deterministic pre-fix overlap FAIL, post-fix PASS, and 52 targeted rootless tests passed. Draft PR #1 open, mergeable but unmerged. Stop lifecycle uses completion barrier and preserves driver/consumer/logger errors. Current S3-B failed-run PCAP/JSONL immutable; next S3-B2 bounded observer-only live session uses exact patched checkout/inodes with new unique evidence directory and 3+3 benign ICMP echo requests. PASSIVE_CAPTURE_ACCEPTED remains PENDING until one SESSION_STOP, non-null stop timestamp, 12 packet observations, zero reported drops/errors. See [incident and test contract](../docs/capstone/inspection/S3B_B5_SESSION_FINALIZATION_2026-12-02.md).

> **S3-B FORENSICS VERIFIED — 2026-12-02:** Independently read saved PCAP (12 owned ICMP frames, tcpdump 0 kernel drops) and B5 JSONL (12 observations, 6/6 directions, B5 0 reported parser/queue errors, but **SESSION_STOP absent**). CLI console recorded **Stop UTC: None**, confirming incomplete finalization. Original PCAP SHA-256 `4a2950a769192c7d78826da709f080cf31dca26665645ccc08db730def0a2131`; JSONL `fe9e1dc463dc2c7179162e4a17f3eb2d08c0c224f50ec545729536c6f94a7ae3`. **`S3_B_BOUNDED_PACKET_OBSERVATION_VERIFIED`; `S3_B_SESSION_FINALIZATION_FAILED`; full `PASSIVE_CAPTURE_ACCEPTED` blocked.** Timer/main-thread `LiveSniffer.stop()` race is the strongest code-supported hypothesis, not yet deterministically reproduced. Next scoped GSD/Codex lifecycle repair and rootless regression, plus independent S4 replay on existing immutable PCAP. [Incident/evidence](../docs/capstone/inspection/S3B_B5_SESSION_FINALIZATION_2026-12-02.md). Do not re-run packet test or touch original evidence.

> **S3-B PARTIAL — B5 SESSION_STOP MISSING (2026-12-02):** Bounded observer `ha-o0` capture saw 12 expected ICMP `PACKET_OBSERVED` entries (six each direction), 2 `DEVICE_OBSERVED`, 10 `DEVICE_UPDATED`; both 3/3 owned pings and B5/tcpdump process exit code 0. **No `SESSION_STOP` JSONL**, so S3-B failed finalization acceptance; independent PCAP count/hashes not yet inspected. Strong code-supported concurrency hypothesis: `LiveSniffer.stop()` publishes `_running=False` before completion, main CLI can return and terminate daemon timer thread. Do NOT rerun packet probes or fabricate footer. Preserve original evidence directory and perform only read-only forensic inspection in [S3-B incident log](../docs/capstone/inspection/S3B_B5_SESSION_FINALIZATION_2026-12-02.md), then scoped GSD/Codex repair/tests. `PASSIVE_CAPTURE_ACCEPTED` remains PENDING; S4 and B6-B2 not validated.

> **S3-B B5 CAPTURE AUTHORIZED / PENDING — 2026-12-02:** S3-A rebuilt three-owned-netns virtual lab passed. Scoped next single run uses `hn-aiss-observer/ha-o0` B5 passive JSONL sniffer plus raw `tcpdump` PCAP with IPv4 ICMP filter restricted to `10.250.42.0/24`; then 3 sender→receiver and 3 reverse echo requests, only after both capture processes are ready. Unique out-of-Git local raw evidence directory, SHA-256 and STOP/no-retry. **No S3-B result yet, S4 replay and live 115-feature inference not validated.** Exact command in [S2/S3 inspection log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md).

> **S3-A REBUILD PASS — 2026-12-02:** Operator recreated the exact 3-netns, 2-direct-veth, 1-observer-bridge topology after the prior verified deletion. New distinct namespace inodes sender `4026532844`, receiver `4026533149`, observer `4026533202`; endpoints `10.250.42.10/24` and `10.250.42.20/24`; lab links UP/LOWER_UP, all sampled external FIB lookups rejected, original host network snapshot unchanged. **`S3_A_LAB_REBUILD_ACCEPTED` (static/reproducibility only).** Next S3-B bounded B5 passive capture on observer `ha-o0` with owned-only traffic after capture runtime review; no new packet evidence yet. See [S2/S3 log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). Live 115-feature model inference, S4 parity, host enforcement and publication claims remain unvalidated.

> **S2 ENGINEERING ACCEPTED (QUALIFIED), S3-A PENDING — 2026-12-02:** R2-E4 identified the additional DOWN, unnumbered host interface as USB `ipheth` (vendor `05ac`, product `12a8`), not a lab veth. Original host IPv4 prefixes/WARP routes/forwarding preserved; named lab objects were deleted and checks passed. **`R2_E4_HOST_INTERFACE_CLASSIFIED`; `CONTROLLED_LAPTOP_LAB_ACCEPTED` for scoped x86 namespace construction, owned traffic, structural isolation and teardown, NOT measured physical-NIC zero leakage.** Local Git remains `c1b7e794` with 16 protected manuscript edits. S3-A rebuild of previously tested topology now specified in [S2/S3 transition log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). S3 capture, live 115 feature inference, R3, actuation and publication claims not yet accepted.

> **S2 R2-E3 READ-ONLY AUDIT — 2026-12-02:** Exactly three named lab namespaces absent, no host lab-veth/bridge names, original IPv4 interface/prefix pairs preserved, WARP and WLAN routing-policy pattern and forwarding settings match S1. Raw IPv4 address text drifted across two seconds while stable IP pairs remained unchanged, supporting (not proving) address-lifetime false mismatch in R2-E2. **Additional host interface `enp6s0f3u1c4i2` DOWN/no IPv4 was newly observed; source unknown.** `R2_E2_EXACT_OBJECT_TEARDOWN_VERIFIED`; `R2_E3_POST_TEARDOWN_AUDIT_PARTIAL` for exact host inventory; full S2 gate remains open pending R2-E4 read-only interface identification and S3 preflight. See [S2 log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). Do not rerun teardown or alter host interface.

> **S2 R2-E2 PARTIAL — 2026-12-02:** Operator successfully deleted both observer veth ends (and their endpoint peers), observer `br-ha0`, and exactly the three original named namespaces after matching inodes and link ownership. Namespace handle/name and host lab-interface checks passed. **STOP at full-text host `ip -o -4 addr show` comparison**, so host route/policy/forwarding comparisons were not executed. Decreasing address `valid_lft`/`preferred_lft` seconds could produce a false mismatch; genuine DHCP/address change also possible. **Do NOT rerun teardown. `R2_E2_CLEANUP_PARTIAL`; `CONTROLLED_LAPTOP_LAB_ACCEPTED` still pending.** Next R2-E3 read-only lifetime-independent address, WARP/routes, veth/bridge remnants and namespace inventory audit in [S2 log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). No S3 traffic/capture yet.

> **S2 R2-E2 AUTHORIZED — 2026-12-02:** Owner provided broad approval to continue bounded owned laptop-only testing toward Dec 5 and specifically approved the proposed **R2-E2 exact-name lab teardown**. Explicit R2-E2 guarded command records original namespace inode checks, 2/2/4 link inventory, down state, veth peer identity, exact object deletion and before/after host snapshot. **AWAITING OPERATOR EXECUTION**, not yet accepted. Standing approval does not waive R3 research/actuation gates, independently validate scientific results or permit physical Wi-Fi/WARP/firewall changes. See [S2 inspection log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). S2 overall PARTIAL until actual cleanup evidence.

> **S2 R2-E1 PASS — 2026-12-01:** Operator successfully brought DOWN exactly sender `ha-s0`, receiver `ha-r0`, observer `ha-o0`, `ha-o1`, `br-ha0`. All 3 namespace loopbacks remain UP, veth/bridge/three named namespaces and two IPv4 endpoint addresses remain intact; both bridge ports now `state disabled`, `M-DOWN`. Host in-script network snapshots matched. **`R2_E1_LAB_DEACTIVATION_ACCEPTED`; S2 overall PARTIAL.** Next proposed **R2-E2 exact-name deletion and host preservation**, not authorized without separate operator approval. See [S2 log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). No capture, B6-B2 or enforcement authorized.

> **S2 R2-E1 AUTHORIZED — 2026-12-01:** After `R2_D2_NO_UPLINK_TOPOLOGY_ACCEPTED`, owner approved *deactivation only* of the exact five lab interfaces sender `ha-s0`, receiver `ha-r0`, observer `ha-o0`, `ha-o1`, `br-ha0`. **R2-E1 PENDING OPERATOR EXECUTION**, no result yet. Preserve 3 named namespaces, bridge, 2 veth pairs and endpoint IPv4 assignments; leave all 3 loopbacks UP. [Guarded command and rollback scope](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). R2-E2 deletion, S3 capture, B6-B2 and enforcement NOT AUTHORIZED. S2 overall PARTIAL.

> **S2 R2-D2 PASS — 2026-12-01:** Operator's read-only post-ping bridge/neighbor inspection confirmed both veth cross-namespace peers, dynamic sender/receiver FDB entries on correct observer ports, correct ARP peer MACs (STALE), two observer bridge ports, no host veth/bridge members and no lab default routes. Host `ip route get` for lab IPs falls through to `wlan0` default route because there is no lab-facing host link; do not ping lab IPs from host. **`R2_D2_NO_UPLINK_TOPOLOGY_ACCEPTED` (structural); physical NIC zero-leakage not directly measured. S2 PARTIAL.** Next proposed R2-E1 deactivation-only; separate operator approval required, followed by exact-name teardown. See [S2 log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md).

> **S2 R2-D1 PASS — 2026-12-01:** Operator completed approved three ICMP echo requests each direction exclusively between owned sender `10.250.42.10` and receiver `10.250.42.20` via veth/observer bridge: **3/3 replies each way; 0% loss; mean RTTs 0.061 ms and 0.046 ms**. RX/TX packet counter deltas `+7/+7` on sender, receiver, observer `ha-o0` and `ha-o1`; host network snapshot unchanged. **`R2_D1_OWNED_BIDIRECTIONAL_ICMP_ACCEPTED`; S2 overall PARTIAL.** No proof of zero physical NIC leakage, no IDS latency result or packet capture. Next **R2-D2 read-only host/lab topology and neighbor/FDB check** in [S2 log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). No new traffic, S3, B6-B2 or enforcement authorized.

> **S2 R2-D1 OWNER AUTHORIZATION — 2026-12-01:** Owner approved exactly 3 benign IPv4 ICMP echo requests sender→receiver and 3 receiver→sender using only lab interfaces/IPs. **R2-D1 PENDING OPERATOR EXECUTION**, no observed packets yet. Guarded route/ownership prechecks, RX/TX counter changes, no-rerun and host checks recorded in [S2 log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). No external traffic probe, capture, host network changes, B6-B2 or enforcement authorized; S2 overall PARTIAL.

> **S2 R2-C1 PASS — 2026-12-01:** Operator verified active endpoint IPv4 addresses and links, standard per-namespace IPv4/IPv6 rules, no default routes, no namespace PIDs, observer-only two-port bridge, no named host lab endpoint; kernel sender→receiver and reverse FIB resolve `ha-s0`/`ha-r0`, while external IPv4 `1.1.1.1` and IPv6 `2606:4700:4700::1111` FIB lookups fail in all 3 namespaces. **`R2_C1_STATIC_ACTIVE_ISOLATION_ACCEPTED`; S2 overall PARTIAL (no actual controlled packets or teardown yet).** Proposed next `R2-D1`: exactly three IPv4 ICMP echo requests each way between owned endpoints, pending explicit operator authorization. See [S2 log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). No capture/B6-B2/enforcement authorized.

> **S2 R2-B2 PASS — 2026-12-01:** Operator configured `10.250.42.10/24` on sender `ha-s0` and `10.250.42.20/24` on receiver `ha-r0` and brought up approved endpoint, observer bridge/port and loopback links. Two observer bridge ports entered forwarding state; IPv4 has only lab-connected/loopback routes, IPv6 automatic link-local routes with **no default**. Observer `br-ha0` and `ha-o0` share a kernel IPv6 link-local address because of identical MACs; record for further review. Host in-script network snapshot unchanged. **`R2_B2_LAB_ACTIVATION_ACCEPTED`; S2 remains PARTIAL**. Next R0/R1 **R2-C1** static active-isolation inspection in [S2 log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md), without deliberate packet transmission. No R2-D, S3, B6-B2 or enforcement authorization.

> **S2 R2-B2 OWNER AUTHORIZATION — 2026-12-01:** Operator approved assigning `10.250.42.10/24` to sender and `10.250.42.20/24` to receiver and bringing up only the already owned three-namespace veth/observer bridge/loopback interfaces. **R2-B2 PENDING LOCAL EXECUTION** (not yet PASS). Guarded procedure and failure preservation in [S2 log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). Auto IPv6 link-local/control packets possible; no deliberate traffic, capture, host route/iptables/nft changes, or live ML inference permitted. After execution, R2-C1 static active-isolation review still required.

> **S2 R2-C0 PASS — 2026-12-01:** Operator independently verified sender `ha-s0 ifindex=2/iflink=3` ↔ observer `ha-o0 ifindex=3/iflink=2`, receiver `ha-r0 2/4` ↔ observer `ha-o1 4/2`. All lab interfaces DOWN; no IPv4/IPv6 addresses or routes reported, namespace PIDs empty, exactly two observer bridge ports and no host-visible named lab interface. **`R2_C0_OWNERSHIP_AUDIT_ACCEPTED` (inactive topology only).** Next proposal **R2-B2**: assign two lab-only IPv4 addresses and bring up approved interfaces; **NOT YET AUTHORIZED**. See [S2 inspection log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). Active isolation, traffic, capture and enforcement unverified.

> **S2 R2-B1 PASS — 2026-12-01:** Operator created two namespace-to-namespace veth pairs and observer-local `br-ha0`. Sender/receiver each have 2 links; observer has 4, all new links DOWN/unnumbered, bridge ports attached but disabled, no namespace routes, host snapshot unchanged during script. **`R2_B1_DOWN_ONLY_LINKS_ACCEPTED`; S2 overall PARTIAL**. Next read-only `R2-C0`: independent cross-namespace peer-index and address/route/bridge ownership audit; see [S2 log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). Link UP/IP configuration and traffic remain NOT AUTHORIZED.

> **S2 R2-B1 AUTHORIZATION — 2026-12-01:** Operator explicitly approved the next bounded change: two veth pairs with both endpoints directly in the accepted three namespaces plus observer-local bridge `br-ha0`, all newly created interfaces **DOWN, unnumbered**, no traffic. **R2-B1 AWAITING LOCAL EXECUTION**, not yet accepted. Guarded command and stop/rollback protocol in [S2 control log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). R2-B2 IP/link-UP, S3 capture, B6-B2 or network enforcement remain NOT AUTHORIZED.

> **S2 R2-A PASSED — 2026-12-01:** Operator completed approved namespace-only creation: host `net:[4026531833]`, sender inode `4026533173`, receiver `4026533233`, observer `4026533286`, only `lo DOWN` in each, IPv4/IPv6 route assertions and host before/after links/main-route/IPv4+IPv6 rule comparisons passed. **`R2_A_NAMESPACE_CREATION_ACCEPTED`**, leave namespaces intact. Next proposal `R2-B1` would add only internal veth pairs and unnumbered observer bridge, all DOWN; **NOT YET AUTHORIZED**. See [S2 log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). `CONTROLLED_LAPTOP_LAB_ACCEPTED` remains NOT ACCEPTED.

> **S2 R2-A AUTHORIZATION — 2026-12-01:** Operator explicitly approved *namespace-only* creation of `hn-aiss-sender`, `hn-aiss-receiver`, `hn-aiss-observer`. **R2-A PENDING LOCAL EXECUTION**, not accepted yet. The [S2 design log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md) contains a guarded sudo operator block and safe stop/rollback conditions. No veth/bridge, IP address, route, capture, traffic, host network changes, B6-B2 work, or enforcement authorized. Do not infer execution from approval.

> **S2 INSPECTION 2 UPDATE — 2026-12-01:** Host `bridge link show` and host `ip ... type veth` returned empty (no current host bridge members or host-visible veths), and shell netns inode was `net:[4026531833]`. Candidate isolated lab prefix `10.250.42.0/24` had **0 overlaps in the host's main IPv4 route table**, not a proof regarding WARP policy tables or isolation. **Inspection 2 PASS, S2 DESIGN ONLY / NO R2 AUTHORIZATION.** [Staged R2-A→R2-E implementation and rollback proposal](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md) is ready for operator review; do not execute privileged setup before explicit scoped approval.

> **S2 INSPECTION 1 UPDATE — 2026-12-01:** Operator found no named netns, existing bridges only `virbr0` and `docker0`, WLAN/WARP remain active, no visible lab-veth naming collisions, and all `ip`/`bridge`/`ss` tools available. Existing host main-table subnets were inspected; **`10.250.42.0/24` is a provisional candidate**, not isolation proof. **S2 DESIGN ONLY; `CONTROLLED_LAPTOP_LAB_ACCEPTED` NOT ACCEPTED.** Next R0 check: bridge ports, veth inventory, host main-table candidate overlap. See [S2 design log](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). No privileged network modification authorized.

> **ACTIVE EXECUTION CHECKPOINT — 2026-12-01:** `LAPTOP_S1_PREFLIGHT_ACCEPTED` for operator-verified x86 laptop inventory and offline application runtime: six hashes, benign IF/AE inference, persistent event/six stages, same-DB restart recovery, final process stop, two evidence SHA-256 checks, 16 protected manuscript-modified paths unchanged in Git status. Historical accepted dry-run policy simulation carried forward explicitly; it was not freshly rerun in S1. **NEXT: S2 DESIGN / R0 read-only inventory only.** No namespaces/veth created, no packet capture or containment authorized. Read [latest status report](../docs/capstone/STATUS_REPORT_2026-12-01.md), [S1 closure](../docs/capstone/inspection/S1_HOST_INSPECTION_2026-12-01.md) and [S2 topology design](../docs/capstone/inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). GSD research frontmatter below remains unchanged by this engineering gate.

> **S1 INSPECTION 11B UPDATE — 2026-12-01:** Same-DB restart retention verified by operator GET-only test: original event `HN-AISS-DEMO-20261201101332-ed6d11d6`, one event, original IF/AE scores and policy, simulated MONITOR receipt and all six correlated stages recovered. Summary at `/tmp/homenet-aiss-s1-Qszugt/service-inspection11b.json` SHA-256 `ea4b098412e53a8fa0050e5959d356f77e14c1d2edfaeca5a0ac0b800dc08477`. **Inspection 11B PASS; S1 final closure pending listener shutdown + evidence/worktree check.** Next: inspection 12 from [S1 log](../docs/capstone/inspection/S1_HOST_INSPECTION_2026-12-01.md). No S2 or gated live network actions authorized.

> **S1 INSPECTION 11A UPDATE — 2026-12-01:** Operator restarted the panel on `127.0.0.1:8765` reusing the same `/tmp/homenet-aiss-s1-Qszugt/panel-service.sqlite3`. Pinned inspection 9 summary checksum passed, prior listener was absent, frozen Danmini preflight passed and Uvicorn launched successfully. GETs of prior event stages returned HTTP 200, but payload/content verification remains pending. **Inspection 11A PASS (startup only); S1 PARTIAL.** Next: one GET-only retained-event/stages validation in [S1 log](../docs/capstone/inspection/S1_HOST_INSPECTION_2026-12-01.md). No new demo POST, lab topology, or enforcement.

> **S1 INSPECTION 10 UPDATE — 2026-12-01:** After operator shutdown, `ss` reported **no port 8765 listener** and all four dedicated S1 evidence files remained; the Inspection 9 summary SHA-256 still matched. The exact Uvicorn shutdown log was not supplied, so graceful termination details are not independently verified. **Inspection 10 PASS for observed checks; S1 PARTIAL.** Next: restart the panel with the **same** SQLite file, then GET-only verification of previously persisted event and six stages. See [S1 inspection log](../docs/capstone/inspection/S1_HOST_INSPECTION_2026-12-01.md). Do not create new events or build lab networking yet.

> **S1 INSPECTION 9 UPDATE — 2026-12-01:** Operator verified a genuine localhost POST on the accepted frozen Danmini row0: HTTP 200, event `HN-AISS-DEMO-20261201101332-ed6d11d6` persisted and retrieved, both detectors NORMAL, three policies MONITOR, simulated receipt, and six correlated pipeline stages. Dashboard corroborated one healthy event; summary SHA-256 recorded in the [S1 inspection log](../docs/capstone/inspection/S1_HOST_INSPECTION_2026-12-01.md). **Inspection 9 PASS; S1 PARTIAL / NOT ACCEPTED** pending graceful shutdown and restart retention test. No live packet inference or network enforcement.

> **S1 INSPECTION 8 UPDATE — 2026-12-01:** Operator reports that the loopback-only FastAPI/Uvicorn panel started at `127.0.0.1:8765`, with SQLite healthy and initially 0 events, 9 device profiles, OFFLINE_DEMO/SIMULATED_OFFLINE. Browser and standard API/static GETs returned 200; missing favicon returned harmless 404. **Inspection 8 PASS (startup only); S1 PARTIAL** until a controlled benign POST, persisted event and six correlated stages are confirmed. Next one-shot Terminal B command is in the [S1 inspection log](../docs/capstone/inspection/S1_HOST_INSPECTION_2026-12-01.md). No lab isolation or network enforcement was tested.

> **S1 INSPECTION 7 UPDATE — 2026-12-01:** Operator reported genuine approved Danmini row-0 IF=0.339593 (threshold 0.682872), AE=0.000393 (threshold 0.285892), both NORMAL, agreement C=1, CTX_LOW R=0, all P0/P1/P2 MONITOR. One JSON result saved under the isolated S1 /tmp directory with SHA-256 recorded in [S1 inspection log](../docs/capstone/inspection/S1_HOST_INSPECTION_2026-12-01.md). **Inspection 7 PASS; S1 PARTIAL.** Next: start a loopback-only panel against a separate temp DB; inspect durable correlated API records before S1 acceptance. No networking topology changes or model modifications.

> **S1 INSPECTION 6 UPDATE — 2026-12-01:** Operator-reported `panel_cli --check-only` PASS, exit code 0: trusted Danmini seed-42 fixture/artifacts loaded successfully; disposable SQLite at `/tmp/homenet-aiss-s1-Qszugt/panel-preflight.sqlite3` initialized (65,536 bytes); operating mode OFFLINE_DEMO / SIMULATED_OFFLINE. **S1 PARTIAL / NOT ACCEPTED.** Next R1 inspection: single approved benign row 0 actual model inference, saved under the existing disposable directory without overwriting past evidence. See [S1 log](../docs/capstone/inspection/S1_HOST_INSPECTION_2026-12-01.md).

> **S1 INSPECTION 5 UPDATE — 2026-12-01:** The operator reports PASS and exit code 0 for SHA-256 checks of both pinned manifests, the Danmini seed-42 preprocessor, Isolation Forest, autoencoder checkpoint and approved fixture CSV. **S1 PARTIAL / NOT ACCEPTED** until local model-loading/SQLite R1 preflight and a benign replay pass. Next: disposable-database offline `--check-only` in the [S1 log](../docs/capstone/inspection/S1_HOST_INSPECTION_2026-12-01.md). No networking mutations or research-gated actions.

> **S1 INSPECTION 4 UPDATE — 2026-12-01:** Both Python interpreters report 3.14.10, model-compatible scikit-learn is 1.9.0, required package metadata is present, 6.0 GiB RAM available and 87 GiB filesystem available. Frozen manifest, Danmini fixture and Track A directory are present but **not integrity-verified yet**. `homenet-aiss-panel --check-only` loads model artifacts and initializes/checks SQLite, so the next R0 check is manifest/artifact SHA-256 validation before R1 preflight. **S1 PARTIAL / NOT ACCEPTED.** See [S1 log](../docs/capstone/inspection/S1_HOST_INSPECTION_2026-12-01.md).

> **S1 INSPECTION 3 UPDATE — 2026-12-01:** Read-only route lookups confirmed unmarked IPv4/IPv6 select CloudflareWARP table 65743, while marked IPv4 selects wlan0. `unshare`, `nsenter`, `tcpdump`, and `ping` are present; 16 manuscript modifications remain protected. **S1 PARTIAL / NOT ACCEPTED**. Next: read-only Python/environment/artifact-presence inspection 4 from the [S1 inspection log](../docs/capstone/inspection/S1_HOST_INSPECTION_2026-12-01.md). No network changes or tests beyond routing lookups.

> **S1 INSPECTION 2 UPDATE — 2026-12-01:** Local `main` is still `c1b7e794` (accepted offline sprint), behind newer documentation commits on remote. IPv4/IPv6 WARP policy uses rule priority 32765 and route table 65743 for unmarked traffic; IPv4 forwarding is **enabled** and IPv6 forwarding is disabled in the inspected global setting. No isolated network has been created. **S1 PARTIAL — NOT ACCEPTED.** The next read-only route-selection/tool check is specified in [S1 log](../docs/capstone/inspection/S1_HOST_INSPECTION_2026-12-01.md). Keep Wi-Fi/WARP/Docker/libvirt untouched.

> **HAND-OPERATED VALIDATION CHECKPOINT — 2026-12-01:** S0 scope lock complete; **S1 PARTIAL, NOT ACCEPTED** after initial read-only host inventory. Active host: Archcraft Linux `7.3.6-arch1-1` x86_64, uid 1000; `wlan0` uplink and active `CloudflareWARP`; `virbr0` and `docker0` exist; no named netns listed. Local Git HEAD and WARP/policy routing need read-only verification. See [protocol](../docs/capstone/HANDS_ON_VALIDATION_PROTOCOL.md) and [sanitized S1 inspection log](../docs/capstone/inspection/S1_HOST_INSPECTION_2026-12-01.md). No lab network changes, live capture, feature adapter or enforcement have been performed in S1.

> **CURRENT EXECUTION DIRECTIVE (2026-11-29):** DRY_RUN_CORE_ACCEPTED on Linux x86_64; Jetson Nano removed from active scope following the owner's report of faulty hardware. Execute the [laptop-only S0–S9 roadmap](../docs/capstone/LAPTOP_ONLY_CONTROLLED_TESTBED_ROADMAP.md) step by step, beginning with S1 laptop inventory *after* S0 documentation review. B6-B2 remains NOT_AUTHORIZED, synthetic OOD remains NOT_AUTHORIZED, and actual enforcement remains disabled. GSD frontmatter and historical B6-B1 research state are intentionally retained; see [hardware-scope decision](../docs/capstone/HARDWARE_SCOPE_CHANGE_2026-11-29.md) and [status report](../docs/capstone/STATUS_REPORT_2026-11-29.md). Historical follow-up lines predate the accepted 2026-11-29 offline sprint.
> **CURRENT STATUS ENTRYPOINT (2026-12-04):** [Control Repository Index](../docs/capstone/CONTROL_REPO_INDEX.md) and [Remaining Vision Roadmap](../docs/capstone/HOMENET_AISS_REMAINING_VISION_ROADMAP.md). **M0 is complete; M1 + M2 rootless engineering is delivered, while isolated qualification/effectiveness remain blocked or not validated.** The historical GSD YAML and older B6-B1 / Jetson sections below are retained as snapshots and are not the current development task. Next batches: **M3+M4 → M5+M6**, each with separate acceptance gates.

## Current offline engineering acceptance (2026-11-29)

DRY_RUN_CORE_ACCEPTED for the tested offline engineering scope; evidence and independent gate status are recorded in `docs/capstone/FINAL_CAPSTONE_READINESS.md` and `TEST_EVIDENCE.md`. Synthetic OOD remains unapproved, B6-B2 remains NOT_AUTHORIZED, and no live enforcement or Jetson performance claim is made.


## Project Reference

See: .planning/PROJECT.md (updated 2026-08-14)

**Core value:** Produce defensible, reproducible evidence for whether a contextual detector-consensus-aware response policy reduces unnecessary IoT containment while preserving attack-containment effectiveness on edge-constrained home-network infrastructure.
**Current focus:** Capstone Completion & Live Testbed Demonstration Roadmap (Phase B6-B1 Clean-Room AfterImage Core)

## Current Position

Phase: B6-B1 (clean-room-afterimage-core-reference-parity) — PARITY ACCEPTED
Status: B6B1_AFTERIMAGE_CORE_REFERENCE_PARITY_ACCEPTED (B6-B2: NOT_AUTHORIZED)
Last activity: 2026-08-20 — Phase B6-B1 clean-room core implemented and validated against the corrected reference oracle (674 comparisons within predeclared tolerance).

Progress: ░░░░░░░░░░ [██████████] 100% of approved offline research scope; Phase B6-B1 reference parity accepted.

## Execution State Summary

- [Phase 00]: Complete & Closed.
- [RQ1]: RQ1 is CLOSED with APPROVED_INTEGRATED_EVIDENCE_COMPLETE. Governed H1 is NOT_SUPPORTED.
- [Portability]: ARM64 Linux Userspace Portability is COMPLETE with APPROVED_VALID_WITH_DOCUMENTED_POST_RUN_DERIVED_SUPPLEMENT. Physical Jetson resource benchmark is DEFERRED_HARDWARE_UNAVAILABLE.
- [RQ2]: RQ2 is CLOSED with APPROVED_INTEGRATED_EVIDENCE_COMPLETE. Governed H2 is SUPPORTED.
- [RQ3]: RQ3 remains DEFERRED.
- [Capstones B1-B3]: B1, B2, B3 ACCEPTED under SIMULATED_OFFLINE action mode.
- [RQ4 Extension]: Primary Attempt 004 accepted, systems envelope characterized, findings frozen under research/findings/rq4/RQ4-FINDING-FREEZE-20260820-001.json. Gate is RQ4_CLOSED_WITH_FROZEN_FINDINGS.
- [Capstone Completion Lock (Phase B4 Final)]: ACCEPTED_AND_CLOSED (37 source requirements mapped across Proposal Objectives and PRD FRs/NFRs: 16 verified, 3 not live-validated, 9 design-only, 6 not implemented, 3 deferred).
- [Phase B5 (Live Ingestion & Device Identity)]: ACCEPTED_AND_CLOSED (ENGINEERING_INCREMENT_ACCEPTED).
- [Phase B6-A (Live 115-Feature Semantic Compatibility Lock)]: ACCEPTED_AND_CLOSED (B6A_CORRECTIVE_REVIEW_COMPLETE, Disposition: B6A_PARTIALLY_COMPATIBLE_REQUIRES_ADAPTER_WORK).
- [Phase B6-B1 (Clean-Room AfterImage Core & Reference Oracle)]:
  - Status: B6B1_AFTERIMAGE_CORE_REFERENCE_PARITY_ACCEPTED.
  - Reference Baseline: ymirsky/Kitsune-py commit 28a654b5 (AfterImage.py) / f3cef35c (netStat.py).
  - Parity Result: 674 comparisons within predeclared rtol=1e-12 and atol=1e-12 (maximum relative error 3.62e-14); some primitives bit-exact. Attempt 001 and its 432/432 claim were invalidated; see research/compatibility/b6b1-attempt-history.md.
  - B6-B2 Authorization: NOT_AUTHORIZED (full 115-vector packet adapter and detector inference remain pending authorization).
- [Manuscript Fast-Track (PAPER-PASS-FINAL-01)]: PAPER_PASS_FINAL_01_EVIDENCE_AND_PROMPTS_READY (Reconciled all registries, 10 reproducible tables T1-T10, 8 figures F1-F8, 15 claims, 17 prohibitions, 30 blocks, 10 constrained Claude prompt packs; status MANUSCRIPT_IN_PREPARATION).

## Pending Todos

- Await human authorization for B6-B after B6-A corrective review.

## Blockers/Concerns

- [Physical Jetson] Physical hardware validation remains DEFERRED_HARDWARE_UNAVAILABLE. Live demo will execute on verified x86 host.
- [115-Feature Extractor] Live demo requires AfterImage-equivalent per-packet stream-statistics adapter in Phase B6 to bridge live packets to frozen model input dimensions (B6-B implementation awaiting human authorization).

## Deferred Items

| Category | Item | Status | Deferred At |
|---|---|---|---|
| Hardware validation | Physical NVIDIA Jetson Nano hardware resource benchmarking | DEFERRED_HARDWARE_UNAVAILABLE | 2026-08-17 |
| Research | RQ3 (Self-learning / adaptation) | DEFERRED | 2026-08-15 |
| Productization | Dashboard/cloud/SIEM/mobile/IAM, Kubernetes, and production VLAN orchestration | v2 | 2026-08-14 |
| Research extension | Broad transfer claims, production-grade CVE attribution, and large-scale residential deployment | v2 | 2026-08-14 |

## Dry-run release candidate engineering follow-up (2026-11-29)

Core acceptance remains pending saved browser screenshots and completion of the required browser/recovery matrix. A separate isolated 274-test regression and clean-wheel offline service/restart check passed; see `docs/capstone/TEST_EVIDENCE.md`. The synthetic OOD protocol remains proposed and B6-B2 remains NOT_AUTHORIZED. This engineering status changes no frozen research outcome.

## B6-B2 semantic qualification increment (2026-12-04)

Scoped offline engineering authorization is recorded in
`research/gates/b6b2-engineering-authorization-20261203.json`. The complete
115-position mapping and pinned AfterImage comparison are recorded in
`research/compatibility/b6b2-semantic-mapping.md`,
`research/compatibility/b6b2-oracle-results.json`, and
`docs/capstone/B6B2_PROVENANCE_DOSSIER.md`; the signed decision record is
`research/gates/b6b2-semantic-qualification-20261204.json`.

**Status:** `B6B2_CANONICAL_SEMANTIC_QUALIFICATION_NO_GO`.

The engineering adapter remains available only as
`ENGINEERING_UNQUALIFIED`; `STRICT_CANONICAL` remains fail-closed. Frozen-model
packet inference, live capture, S8 activation, and enforcement remain disabled
and unauthorized. This increment changes no frozen model, threshold, dataset,
manuscript finding, or prior evidence.

## LIVE_OPERATIONAL_V1 engineering increment (2026-12-04)

`LIVE_OPERATIONAL_V1` is a separately governed engineering path. It uses a
bounded five-second flow/window extractor over B5 packet metadata, a newly
versioned Isolation Forest baseline, a separate SQLite operational event store,
and read-only API/dashboard telemetry. The timestamp origin is explicitly
`B5_APPLICATION_OBSERVATION_UTC`; no kernel timestamp or N-BaIoT equivalence is
claimed.

Status: `ROOTLESS_INTEGRATION_PASS_LIVE_SOURCE_PENDING`.

The operational path is never connected to the frozen 115-feature IF/AE engine,
the accepted offline decision store, or S8 enforcement. Records are labeled
`LIVE_PACKET_OBSERVATION` with `ENGINEERING_ONLY`, `SIMULATED_OFFLINE`, and
`NOT_AUTHORIZED` boundaries. Live acquisition, threshold tuning, privileged
networking, and containment require separate operator authorization.

## R3 LIVE_SOURCE qualification readiness (2026-12-04)

Rootless qualification instrumentation now records process/executable identity,
pre-enqueue ordinals, raw-frame digests, application observation timestamps,
queue drops, duplicate/gap evidence, bounded drain state, and immutable JSON
evidence. Unsupported capture-time timestamps and kernel-loss counters remain
`UNKNOWN`; such sessions are explicitly `INCONCLUSIVE`.

Status: `R3_PROCEDURE_READY_BLOCKED_NOT_AUTHORIZED`.

The disposable topology, preflight, watchdog, rollback, and authorization
template are reviewable, but no namespace, capture socket, traffic generator,
firewall, or production worker has been executed. `LIVE_SOURCE_QUALIFIED`
remains pending a completed immutable operator authorization and observed
evidence package.

The R3 Stage-A tooling now enforces a two-stage authorization boundary:
`PreCreationApproval` gates only the exact disposable namespace/argv plan;
`PostCreationIdentitySeal` binds actual inodes, interfaces, routes, capture
provenance, watchdog and cleanup identities before capture. Rootless topology
planning, fail-closed gating, callback wiring, and immutable templates are
covered by `tests/test_r3_authorization.py` and `tests/test_r3_stage_a.py`.
No privileged operation or live packet capture has been executed.

## R3 Stage-A authorized execution attempt (2026-12-04)

Experiment `R3-STAGE-A-20261204-zwx2lfwm` was authorized in the operator task
message and reached read-only preflight at commit
`2a422ca2031cd85fda47034800ff4be7b121faa3`. No namespace, veth, route,
forwarding, capture socket, traffic probe, or firewall operation was executed.
Preflight stopped because non-interactive sudo required a password and the host
nftables baseline could not be read without privilege. Immutable evidence is
preserved at `/home/user/HN-AISS-R3-STAGE-A-20261204-zwx2lfwm` with
`preflight.json` SHA-256
`2aaf56b809301a0ea6297ad7d16b8340dba05a1d9269efe616283fd3fb6eed5c`.

Status: `R3_STAGE_A_PREFLIGHT_BLOCKED_LOCAL_PRIVILEGE_UNAVAILABLE`.
`LIVE_SOURCE_QUALIFIED` remains pending; no inference or dashboard evidence
was generated by this attempt.

## R3 Stage-A live qualification (2026-12-04)

Authorized experiment `R3-STAGE-A-20261204-yI2oVA` executed at commit
`3f5325d5dce6efeaefe3f41a3bcbc2856c7686b3` using the reviewed disposable
source → gateway → receiver topology. Pre/post host links, addresses, routes,
and nftables snapshots were unchanged; 3/3 ICMP checks passed before and
during capture; owned namespaces, veths, and capture processes were removed
and the 70-file evidence manifest verified.

The bounded B5 capture delivered and durably persisted 2 packets with zero
application queue drops and zero parse errors. One operational 18-feature
Isolation Forest event reached SQLite and the read-only API/dashboard fixture;
policy remained `MONITOR`, `SIMULATED_OFFLINE`, and `NOT_AUTHORIZED`.

The immutable decision is `LIVE_SOURCE_INCONCLUSIVE`, not qualified: only 2 of
3 probe frames were observed, B5 capture timestamp support/precision and kernel
drop counters are `UNKNOWN`, and the sealed venv executable path differed from
the process `/proc/self/exe` path. Evidence:
`/home/user/HN-AISS-R3-STAGE-A-20261204-yI2oVA`.

## R3 Stage-A corrective qualification (2026-12-04)

Corrective experiment `R3-STAGE-A-20261204-tBZ5bY` executed at commit
`9962ca6f28d433f47f971d3c847257cfd91191bb` under a fresh authorization bundle.
The instrumented socket emitted a readiness record before traffic release.
Three source ICMP transmissions were correlated to receiver packets with
sequence IDs 1, 2, and 3; all three were durably observed with ordinals 1–3,
zero application queue drops, and Linux `PACKET_STATISTICS` reporting three
packets and zero kernel drops. Native Scapy `L2ListenSocket` proved
`SO_TIMESTAMPNS_KERNEL`, `CLOCK_REALTIME`, and nanosecond precision.

The canonical executable (`/usr/bin/python3.14`) and Scapy library path/hash
matched the process and post-creation seal. One expected five-second
operational feature window produced one IF score, simulated policy decision,
SQLite event, and read-only API/dashboard record. Host links, addresses,
routes, and nftables were unchanged; cleanup and the 73-file evidence manifest
passed.

Decision: `LIVE_SOURCE_QUALIFIED` for this bounded passive Stage-A source only.
This does not qualify the canonical 115-feature path, authorize S8, or claim
attack-detection effectiveness or containment. Evidence:
`/home/user/HN-AISS-R3-STAGE-A-20261204-tBZ5bY`.

## R3 Stage-A final passive qualification (2026-12-04)

The final authorized bounded passive run is recorded in
`docs/capstone/M1_M2_STAGE_A_ACCEPTANCE_20261204.md`.

Experiment `R3-STAGE-A-20261204-gzlkqklc` ran at commit
`a58147a47c1e060f008b1ee59d5b34169ae0662c` in the approved disposable
source → gateway → receiver topology. Five source ICMP requests (sequences
1–5) were all durably observed on receiver `ha-r0`, with kernel timestamp
support, five kernel packets, zero kernel drops, zero application drops,
zero parse errors, no duplicate or ordinal/sequence gaps, and a verified
capture-ready barrier. Three of three probes passed before and five of five
passed during capture. The independent watchdog expired at the 30-second
deadline, removed only its claimed resources, and persisted a `CLEANED`
receipt. Post-cleanup namespaces are absent and the canonical host digest is
equal before and after. The immutable evidence manifest is
`12848e0661e6b888ddc172de9bb79e82a37333627150aa1fbdcd5fe749c5e4e4` at
`/home/user/HN-AISS-M1-M2-STAGE-A-20261204-gzlkqklc`.

Decision: `LIVE_SOURCE_QUALIFIED` for this bounded passive Stage-A source
only. Canonical B6-B2 remains NO-GO; no detector-effectiveness, enforcement,
production-worker, or M3/M4 claim follows from this run.

## Final operational backend integration (2026-12-04)

The operational 18-feature detector now has a typed, fail-closed
detector-to-action boundary in `src/homenet_aiss/operational_v1/action_boundary.py`.
Inference records remain `SIMULATED_OFFLINE` and `NOT_AUTHORIZED`; action
lifecycle transitions are persisted in a separate SQLite table and exposed
read-only at `/v1/operational/actions`. The reviewed S8-1B nftables transport
and supervised worker are available as an independently gated operator seam,
with a rootless adapter for fake-backend tests only. No production worker,
firewall rule, namespace mutation, or policy-triggered live action was run.

Status: `OPERATIONAL_BACKEND_ROOTLESS_PASS_STAGE_B_BLOCKED`.
See `docs/capstone/FINAL_OPERATIONAL_BACKEND_ACCEPTANCE.md` for the acceptance
matrix and exact preflight boundary. Canonical B6-B2 remains NO-GO.

## Issue #16 completion increment (2026-12-04)

Added an explicit operational score-to-risk policy, a namespace-local `tc`
RATE_LIMIT transport with owner-scoped read-back/rollback, action-specific
authorization validation, and the safe CLI `actions`/`logs` surfaces. Rootless
BLOCK, RATE_LIMIT, watchdog, persistence, API and lifecycle seams remain
passing. No Stage-B kernel action was executed: the required fresh approval
must bind exact namespace/interface identities, owner, TTL, timeout evidence,
watchdog, rollback and host snapshots.

Status: `ISSUE16_STAGE_B_BLOCK_RATE_LIMIT_PASS_DETECTOR_VALIDATION_PENDING`.

## Final laptop operational acceptance increment (2026-12-04)

Added `tc_worker.py`, a durable independently runnable lease/watchdog worker
for the namespace-local RATE_LIMIT transport. Rootless lifecycle, duplicate,
foreign-owner, partial-apply and startup-race tests pass.

Fresh disposable qualification at commit `c933c5272fcbdbb9850f63dd9c73bf31908e08a7`
used a new action owner and 12-second TTL. The receiver ingress police rule
changed a 100-packet ICMP workload from 100/100 delivered to 15/100, with tc
read-back reporting 85 drops and 122800 bytes. The intent-writing controller
was SIGKILLed after `ACTIVE`; the separate watchdog removed the owned
filter/qdisc, restored 100/100 delivery, and persisted
`OBJECT_ABSENCE_VERIFIED`. Evidence:
`/tmp/homenet-aiss-stageb-tc-copYGL` (SHA256SUMS digest
`3212169ce3c61529132806303a7cfcda5d4c261db0fa10814d54d6310f89d0b6`).

Detector effectiveness remains `NOT_VALIDATED`: the available artifact is
trained from the controlled Stage-A baseline and explicitly marks
`NOT_N_BAIOT_REPRODUCTION`; no independently sealed held-out operational data
is available. Genuine detector-triggered containment remains unvalidated.

## Issue #16 Stage-B BLOCK qualification (2026-12-04)

At commit `6829547d717bbfe6eb0b1c8f99c0554b6b8c456d`, an action-specific
approval bound the reviewed receiver namespace (`4026533203`), host identity,
owner token, 10-second absolute expiry, topology hash, timeout evidence and
emergency review. The disposable source→gateway→receiver topology passed
3/3 ICMP before apply, 0/3 during the receiver-only nftables BLOCK, and 3/3
after exact owned-table rollback. The journal ended in
`OBJECT_ABSENCE_VERIFIED`; receiver read-back was metainfo-only after cleanup.
Host links/routes/rules were exact, host nftables were structurally identical
when dynamic counters were ignored, and all owned namespaces were removed.
Immutable evidence: `/tmp/homenet-aiss-stageb-N9bHfv` (SHA256SUMS digest
`70adff9c99cda8817d561b093fc33f0e9487a87dce9467fe98fae7be8aef521a`).

This is a scoped disposable BLOCK result only. RATE_LIMIT was not run;
independent crash-surviving watchdog behavior and live detector-triggered
actions remain pending and unauthorized. Canonical B6-B2 remains NO-GO.

## Issue #16 final BLOCK watchdog qualification increment (2026-12-04)

A fresh action-specific approval created a new disposable source → gateway →
receiver topology and bound owner `eeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee`, the
actual receiver namespace inode, host identity, topology digest, kernel-timeout
evidence, emergency review and a 12-second absolute expiry. The independent
watchdog observed the journal transition `QUEUED → INSTALLING → ACTIVE`, then
the controller was SIGKILLed. It removed the owned nftables table and persisted
`OBJECT_ABSENCE_VERIFIED`; receiver connectivity was restored and the host
comparison passed for links, addresses, routes, rules, structural nftables,
namespace inventory and owned-resource absence.

Evidence is immutable at `/tmp/homenet-aiss-stageb-block-watch-Ewe8Pu` with
SHA256SUMS digest
`e54538f85b455fa997106ccc11630e7914fb9385710b80e6c6b1bd5e1021e209`.
The recovery mechanics are accepted as a scoped disposable watchdog result.
The three-packet during probe observed one reply (1/3), so the containment
interval is explicitly `INCONCLUSIVE`; the prior static BLOCK evidence at
`/tmp/homenet-aiss-stageb-N9bHfv` remains the authoritative 0/3 traffic-effect
qualification. This does not qualify detector-triggered containment or enable
the production worker.

## P0 software integration and stabilization (2026-12-04)

The operational backend now has a real supervised process lifecycle in
`src/homenet_aiss/operator_runtime.py` and
`src/homenet_aiss/operational_v1/service.py`. `homenet-aiss` owns and verifies
PID/start-time/command identity, performs bounded stop/restart/recovery, removes
only stale self-owned metadata, and fails closed on startup errors. Modes are
explicitly `offline`, `operational-replay`, `passive-live`, and
`authorized-lab`; operational startup requires a verified model artifact and
passive/live capture additionally requires an exact R3 authorization bundle.

`operational_v1/provisioning.py` verifies artifact digest, schema, feature
names, preprocessing/model readiness and threshold provenance before load; it
never fits a model during startup. The operational API now reports versioned
runtime, capture, model, provenance, counter, policy, authorization, watchdog,
rollback and failure fields, with unsupported kernel drops represented as
`UNKNOWN`.

Rootless P0 lifecycle/model/API tests pass. All enforcement remains
`SIMULATED_OFFLINE` and `NOT_AUTHORIZED`; the operational detector remains
`NOT_VALIDATED` for effectiveness and the canonical B6-B2 gate remains
NO-GO. See `docs/capstone/FINAL_P0_OPERATIONAL_ACCEPTANCE.md`.

## Final observability stabilization and handoff (2026-12-04)

Added bounded thread-safe operational metrics, explicit B5 backend-start
readiness reporting, atomic metrics publication, and versioned read-only
health/status schemas. The report handoff is under
`docs/capstone/final-report/`, with a rootless synthetic overhead benchmark
and generated F12 figure. Metrics distinguish application queue drops and
unsupported kernel counters (`UNKNOWN`); they do not claim capture
completeness or detector effectiveness.

The scoped rootless verification command passed 175 tests, including replay/live
provenance regressions. The dependency-aware baseline full-suite rerun in an
isolated CPU-only Torch environment completed with 475 passed and 41 failed
(36 missing/integrity-invalid frozen inputs and 5 scikit-learn pin failures).
A separate environment with scikit-learn 1.9.0 resolved those five failures;
the exact committed-code rerun completed with 486 passed and 33 frozen
artifact/workload failures. Exact reports are
in `docs/capstone/final-report/FULL_SUITE_RESULTS.md` and
`FROZEN_ARTIFACT_INVENTORY.md`.
No privileged experiment was run in this increment. Detector effectiveness and genuine detector-triggered containment remain
`NOT_VALIDATED`; the production worker is inactive and `NOT_AUTHORIZED`;
canonical B6-B2 remains `NO-GO`.

Final rootless benchmark `HN-AISS-BENCH-20261204-002` was run against commit
`16c2f9bcbe452dfdbf92e6adbe259b53b69f4be1` using the sealed operational model
digest `0fb0e241c6b91233400b3dfedab1c7a0acd9461157e0476d57c3fa52a8ce16a7`.
Five repetitions of 500 synthetic metadata packets measured 15,860.14 pps
without telemetry and 15,663.14 pps with telemetry; this is overhead evidence
only, not live capacity or detector validation. API health latency was 4.249758
ms p50, 4.801719 ms p95 and 5.581190 ms p99 over 500 loopback requests.

## Final evidence and provenance cleanup (2026-12-04)

Copied benchmark runs, full-suite logs, and prior Stage-A/Stage-B evidence into
the ignored project-controlled archive `evidence/final-observability/`, with
tracked `README.md` and SHA-256 inventory. Originals were not modified. One
root-owned Stage-A session JSON remains unreadable to the ordinary user and is
explicitly recorded as a preservation gap; no substitute was generated.

Replay provenance was corrected: fixture/service replay vectors now use
`source_label=OFFLINE_REPLAY` and `source_provenance=OFFLINE_REPLAY`, while
actual authorized capture retains `LIVE_PACKET_OBSERVATION`/`ACTUAL_LIVE`.
The operational events API derives labels from stored records and reports
`MIXED`/`UNKNOWN` rather than defaulting to live.

The compatible scikit-learn 1.9.0 environment resolved the five version-pin
failures. The original 475/41 baseline and its 36/5 classification remain
preserved; the intermediate compatible rerun was 485 passed / 33 failed, and
the exact committed-code rerun was 486 passed / 33 failed, with only frozen
artifact/workload blockers remaining. See the report handoff index and frozen
artifact CSV for exact paths and expected hashes.

## Active continuation milestone control (2026-12-04)

**Canonical remaining engineering plan:** `docs/capstone/HOMENET_AISS_REMAINING_VISION_ROADMAP.md` (M0–M6). Current gate: **M0 complete; M1/M2 rootless engineering delivered, with isolated qualification/effectiveness still blocked or not validated**; M3 adaptation (RQ3 protocol still DEFERRED), M4 closed loop, M5 evaluation, M6 dashboard and laptop IoT demo remain ahead. See roadmap for exact exit criteria. This does not supersede frozen scientific gates.

**Current delivery target:** Linux laptop only; no Jetson deployment. Previously implemented isolated network-control drivers and observability are **not** equivalent to integrated autonomous defence or honeypot/adaptation functionality. Keep default execution non-enforcing. Verify branch and latest evidence before updating milestone status.


## Approved batched Codex delivery strategy (2026-12-04)

The binding execution order is **M0 closeout → Codex Shot 1 (M1 + M2) → Codex Shot 2 (M3 + M4) → final Codex shot (M5 + M6)**. This updates *engineering work batching*, not scientific RQs or research gates. Follow `docs/capstone/HOMENET_AISS_REMAINING_VISION_ROADMAP.md#binding-codex-execution-workflow-approved-2026-12-04` for objectives, scoped authorization, internal sequence and independent milestone exit criteria.

Every shot uses **Inspect → GSD Discuss → Plan → Execute → focused unit/contract tests → integration tests → separately authorized isolated live qualification → Verify → evidence freeze → Ship**. M1 and M2 must each be graded independently even when implemented in one prompt; same for M3/M4 and M5/M6. RQ3 remains deferred without protocol approval, and unvalidated detector decisions cannot activate uncontrolled enforcement. Shot 1 may ship rootless engineering while preserving its independent blocked/not-validated qualification gates.

## Codex Shot 1 M1 + M2 rootless increment (2026-12-04)

M0 evidence/report cleanup is complete at `e1ed1818603ab01fc36849750542eb4168e7e44a`.
Shot 1 added a fail-closed operational evaluation workflow, preserving the
18-feature model boundary and requiring disjoint train/validation/held-out
sessions. Missing or fixture-only evidence returns
`DETECTOR_EFFECTIVENESS_NOT_VALIDATED`; no threshold or frozen research result
was changed.

M1 result: `ROOTLESS_ENGINEERING_DELIVERED`, `TESTED_ROOTLESS`, but detector
effectiveness and genuine detector-triggered containment remain
`NOT_VALIDATED`; production execution is `NOT_AUTHORIZED`.

M2 result: `ROOTLESS_PROVIDER_DELIVERED`, `TESTED_ROOTLESS`. The loopback-only
SSH/Telnet/HTTP provider records bounded interaction digests in append-only
hashed JSONL evidence. Typed REDIRECT proposals default to `DRY_RUN` and
`NO_NETWORK_EFFECT`; isolated namespace qualification and real redirect remain
`BLOCKED`/`NOT_AUTHORIZED` pending a fresh action-specific authorization.

The combined rootless integration preserves separate detector/action and
deception evidence identities. No sudo, namespace mutation, live capture,
firewall operation, public honeypot exposure or protected-network redirect was
performed. See `docs/capstone/M1_AUTONOMOUS_DEFENCE_ACCEPTANCE.md`,
`M2_DECEPTION_ACCEPTANCE.md` and `M1_M2_INTEGRATION_REPORT.md`.

## M1 + M2 final gap-closure review (2026-12-04)

The rootless repair tightened deception lifecycle cleanup, bounded provider
configuration, external evidence-tamper detection and explicit approved
redirect CIDR/interface scope. Focused contract tests passed 11 tests; the
complete applicable M1/M2/action subset passed 102 tests. These are safety and
provenance improvements only. No independent held-out operational dataset,
detector-triggered kernel action, isolated honeypot, real REDIRECT or fresh
Stage-B authorization exists. The acceptance matrix is recorded in
`docs/capstone/M1_M2_GAP_CLOSURE_MATRIX.md`, and the draft approval package is
`docs/capstone/M1_M2_STAGE_B_AUTHORIZATION_TEMPLATE.md`.

M1 remains `ROOTLESS_ENGINEERING_DELIVERED`, effectiveness
`NOT_VALIDATED`, and genuine containment `NOT_AUTHORIZED`/`BLOCKED`. M2
remains `ROOTLESS_PROVIDER_DELIVERED`, isolated qualification `BLOCKED`, and
real REDIRECT `NOT_AUTHORIZED`. Do not begin M3/M4 from this result.

## Stage-B read-only preflight (2026-12-04)

At commit `705485f1d9ee89aef7fe53640201d864a40dd83c`, read-only host preflight
observed process namespace inode `4026531833`, but `/proc/1/ns/net` was not
readable by the ordinary account and unprivileged nftables inventory returned
`Operation not permitted`. No disposable namespaces or approved `ha-*` veths
exist. The candidate topology plan remains unexecuted. The current loopback
deception provider cannot receive traffic arriving on `ha-r0`; M2 requires a
namespace-local listener or a separately approved DNAT topology. The package is
`STAGE_A_PREPARED_NOT_APPROVED` with a proposed expiry and must be signed with an
external host identity before any privileged action.

## Stage-A package refresh (2026-12-04)

The Stage-A-only disposable namespace and passive ICMP package was refreshed
against reviewed implementation commit
`474be1a0773c613d8d742c699dbccb457cdbfa00`. The package is
`STAGE_A_PREPARED_NOT_APPROVED`; its proposed expiry is
`2026-12-04T04:45:19Z`. The owner-authorized read-only preflight independently
observed PID-1 and ordinary self namespace inode `4026531833`, a 176-entry
nftables baseline, no approved namespaces/interfaces, and host baseline digest
`85be6df1db76d1f96501fbe1a29afe6c89b9b1a825d9a4394f5a03543577ec14` (the
watchdog digest excludes only approved veth names while setup is in progress).
The package adds an exact fixed-argv topology procedure, post-creation identity
seal, 30-second bounded capture, independent `StageAWatchdog`, owned cleanup
and host-state comparison in
`docs/capstone/M1_M2_STAGE_A_PASSIVE_PROCEDURE.md`.

The ordinary-account `/proc/self/ns/net` observation was independently matched
to `/proc/1/ns/net` using the owner-authorized read-only check. No namespace,
interface, route, forwarding, firewall, capture socket or traffic generator
was executed. Stage-B enforcement and Stage-C deception/redirect remain out
of scope, and the historical M1/M2 gate statuses and evidence are unchanged.

## M1/M2 final Stage-B and Stage-C qualification (2026-12-04)

At reviewed commit `887a70472c8ad8d6355b9a6789a36009db4871a`, the owner-
authorized disposable action-layer run is sealed at
`/home/user/HN-AISS-M1-STAGE-B-20261204-a74kdq6w`. Namespace-local BLOCK
measured 0% → 100% → 0% ICMP loss; RATE_LIMIT measured 0% baseline, 8%
bounded-flood loss and 638 tc drops, then recovered. Independent watchdogs
verified exact owned-object absence, post-cleanup namespaces were absent, and
the canonical host digest matched before/after/post-cleanup. This is
`M1_ACTION_LAYER_PASS` only: detector correlation is `NOT_OBSERVED`, detector
effectiveness and controller-crash recovery are `NOT_VALIDATED`, and the
production worker stayed inactive.

M2 Stage-C remains `BLOCKED`: the only provider binds loopback and the only
redirect executor is the explicit dry-run path, so no real listener, NAT,
traffic effect or rollback was executed. The complete gate record is
`docs/capstone/M1_M2_FINAL_STAGE_BC_QUALIFICATION_20261204.md`. B6-B2 remains
NO-GO and no M3/M4 work is entered.

## M2 Stage-C bounded qualification (2026-12-04)

The repaired namespace-local provider and owner-scoped DNAT backend were
qualified at implementation commit
`2756eb1302948b4527fd021100a3c748ddae3c15`. Evidence is sealed at
`/home/user/HN-AISS-M2-STAGE-C-20261204-puzzl7cv`; manifest SHA-256 is
`7cebe9ce7b3e55cea8610414ecc4c4296726a524a0017ea271be599de12d3236`.
Direct and translated SSH/Telnet/HTTP traffic succeeded; manual rollback,
provider-stop failure handling, independent expiry and exact object absence
were observed. Seven interaction records were integrity-verified with
`UNKNOWN` ground truth. Host digest before/after matched and all namespaces
were removed.

Status: `M2_PASS_SCOPED_NAMESPACE_DECEPTION_DNAT`. REDIRECT remains
unimplemented for this cross-namespace topology; detector-triggered action,
detector effectiveness, public exposure, and M3/M4 remain gated.

## Codex Shot 2 — M3 + M4 (2026-12-04)

The M3 engineering barrier is implemented in `src/homenet_aiss/adaptation/`.
It records sealed evidence provenance, rejects UNKNOWN/ambiguous deception
records and held-out contamination, requires benign false-positive and
held-out guards, uses immutable candidate bytes, and persists audit/promotion/
rollback events. Its default status is `DEFERRED`; `TEST_ONLY_APPROVED` exists
only inside rootless contract tests. The frozen RQ3 adaptation contract remains
unchanged and no trusted-benign IF/AE model, threshold or policy was modified.

The M4 rootless nonadaptive closed loop is implemented in
`src/homenet_aiss/operational_v1/closed_loop.py`. It composes B5 metadata,
18-feature windows, genuine operational IF scoring, policy, the typed action
gateway, SQLite persistence, lifecycle recovery evidence and sealed deception
correlation. Duplicate actions, authorization rejection, rollback/expiry,
ledger tamper, restart and pending-action recovery are covered by rootless
tests. Read-only API/CLI status surfaces expose lifecycle and adaptation state.

Focused M3/M4 tests: 16 passed; broader operational/M1/M2 subset: 43 passed;
full repository run: 532 passed, 33 preserved governed frozen-artifact or
workload failures and 73 warnings with warnings enabled. The SQLite resource
leak and workload-generator file leak were fixed; remaining warnings are
joblib/NumPy and Starlette deprecations plus existing subprocess/file/database
cleanup warnings in historical service/worker tests. Evidence manifest:
`docs/capstone/M3_M4_ROOTLESS_EVIDENCE_20261204.json`.

Status: `M3_ENGINEERING_BARRIER_PASS_RQ3_DEFERRED` /
`M4_ROOTLESS_NONADAPTIVE_INTEGRATION_PASS`. Privileged detector-triggered
containment, adaptive promotion, M5 and M6 remain out of scope and unvalidated.

## Final M0–M4 backend integration acceptance (2026-12-04)

The final acceptance increment repaired `OperationalRuntime.stop()` so queue
sentinel insertion and worker join are deadline-bounded, concurrent stop callers
wait for the same finalized result, and worker/finalization errors propagate as
`FAILED` rather than a false successful shutdown. Three regression tests cover
concurrent idempotent stop, bounded queue backpressure and worker failure
recovery.

The focused M0–M4 gate passed 86 tests, including service/CLI/API/SQLite
restart, 18-feature operational inference, action boundaries, Stage-A/B/C
contracts, M3 governance, M4 lifecycle, and runtime shutdown tests. The exact
committed-code full suite collected 569 tests and completed with 536 passed,
33 failures and 32,084 warnings. All 33 failures remain the governed missing or
integrity-invalid research artifact/workload class; no artifacts were
regenerated and no assertions were weakened. The fresh log is preserved at
`evidence/final-observability/test-logs/HN-AISS-M0-M4-final-20261204.txt` and
passes the tracked SHA-256 inventory.

Decision: `PARTIAL_ACTIVE_BACKEND_PASS_WITH_LIMITATIONS`. M0 rootless backend,
M1/M2 scoped prior action-layer evidence, M3 engineering barrier and M4
rootless nonadaptive workflow pass their declared scopes. Detector
effectiveness, genuine detector-triggered containment, controller-death
containment, canonical B6-B2 inference, RQ3 adaptation, and production S8
remain NOT_VALIDATED/NO-GO/NOT_AUTHORIZED. M5/M6 were not started. See
`docs/capstone/M0_M4_FINAL_BACKEND_INTEGRATION_ACCEPTANCE.md`, the test matrix,
failure log and performance report.

## Final M0–M4 end-to-end hardening continuation (2026-12-04)

The lifecycle ledger now reconstructs sealed action receipts after controller
restart. `ClosedLoopController.dispatch()` consults that durable receipt before
calling an executor, preventing duplicate kernel submission for a reused action
ID. The restart-idempotency regression passes with the focused suite.

Final closeout documents are `M0_M4_END_TO_END_FINAL_ACCEPTANCE.md`,
`M0_M4_LIVE_INTEGRATION_EVIDENCE.md`, `M0_M4_FINAL_REGRESSION_MATRIX.md` and
`M0_M4_DEFECT_REPAIR_LOG.md`. The active result remains
`PARTIAL_ACTIVE_BACKEND_PASS`: all supported rootless backend behavior passes,
while genuine detector-triggered containment, controller-death recovery,
historical frozen inputs, RQ3 adaptation and production enforcement remain
separate blocked/not-validated gates. M5/M6 were not started.

The hardening rerun after durable receipt recovery passed 87 focused tests and
the exact full tree collected 570 tests with 537 passed, 33 governed failures
and 32,084 warnings. Its raw log is
`evidence/final-observability/test-logs/HN-AISS-M0-M4-final-hardening-20261204.txt`.

## Final live closed-loop qualification review (2026-12-04)

Read-only preflight confirmed passwordless sudo, no disposable namespaces and
unchanged host-only link/route/nftables digests. Source inspection established
that `ClosedLoopController` remains executor-injectable, but the operational
default is simulated and the only S8 adapter is fake-only; `s8_worker` requires
an independent root-owned approval/journal/watchdog boundary. No fresh
detector-triggered action-specific authorization or safe bridge exists in this
branch, so live closed-loop qualification is `BLOCKED`, not PASS. Prior
Stage-A/B/C evidence and the 1/3 controller-death observation remain separate
scoped/inconclusive records. M5/M6 were not started.

## S8 worker bridge implementation (2026-12-04)

`src/homenet_aiss/executor/s8_bridge.py` now provides an opt-in,
authenticated Unix-socket bridge with bounded frames, exact live provenance,
model/request digest binding, durable idempotency and pending-request recovery.
`s8_worker` exposes the corresponding optional listener only after its existing
root-owned approval, pinned receiver, topology and empty-ruleset checks pass.
The normal operational gateway remains simulated and the production worker is
inactive. Rootless bridge/worker-handler tests pass; no live bridge, namespace,
nftables rule or detector-triggered action was executed. Live M0–M4 remains
`BLOCKED` pending fresh action-specific approval and kernel qualification.

The post-bridge full-tree rerun at the final checkout collected 578 tests: 545
passed and 33 governed frozen-artifact/workload tests failed, with 32,084
warnings. The raw log is
`evidence/final-observability/test-logs/HN-AISS-S8-bridge-final-20261204.txt`
(SHA-256 `a8126221b0928a96ad2d3bf3cd60dddb8a11f743e1ada000a00eb0df571a6c85`).
No historical artifact or research assertion was regenerated or weakened.

## Final S8 live bridge qualification (2026-12-04)

The authenticated bridge was qualified in a fresh disposable source → gateway
→ receiver topology at commit `48109b79b22865c4a3ea4d277618313cef8b5890`.
Experiment `HN-AISS-S8-ACTION-20261204-ecc16223` bound the actual host and
receiver namespace identities, owner, exact ICMP scope, model/request digests,
worker identity, independent action watchdog, and a 30-second namespace lease.

The genuine B5/operational run supplied a real 18-feature window and IF score
`0.13032011728418125` below the frozen threshold, so policy selected `MONITOR`.
No detector-triggered action was fabricated or claimed. A separately authorized
action-layer request installed the exact receiver-owned nftables BLOCK, changed
the source probe from 3/3 replies to 0/3, rolled back through the independent
watchdog to `ACTION_ROLLED_BACK`/`OBJECT_ABSENCE_VERIFIED`, restored 3/3 replies,
and then let the namespace watchdog remove all claimed resources. Host before /
after state was equal. Immutable evidence is at
`/home/user/HN-AISS-S8-ACTION-20261204-ecc16223` with manifest
`801c362e950702e64a00eeaaa79a25e1645069a58e1dad89b4b869651203ea07`.

Status: `S8_ACTION_LAYER_QUALIFIED_SCOPED; DETECTOR_TRIGGERED_CONTAINMENT_NOT_VALIDATED`.
Production enforcement remains inactive and unauthorized; canonical B6-B2 and
RQ3 decisions are unchanged; M5/M6 were not started.

## M5 reproducible systems measurements (2026-12-04)

Run `HN-AISS-M5-20261204-001` executed the versioned rootless M5 runner at
commit `17f09f3d9bf1481fba8ea1b5698db5cf1345b450` using five repetitions at
100, 500 and 1,000 synthetic `PacketMetadata` observations. The operational
18-feature artifact was loaded read-only with its sealed digest. The run
measured ingestion/extraction, IF cold/warm latency, policy/simulated receipt
and SQLite persistence, API TestClient latency, loopback-only deception, and
ledger restart recovery. Raw evidence is outside Git at
`/home/user/HN-AISS-M5-20261204-001`; its manifest is
`53947268f369340112fa8cb6438001393774d2e0d696bd5f6a0b6da95c6287de`.

Decision: `M5_PASS_SCOPED_ROOTLESS_ENGINEERING`. Live namespace ingestion,
fresh S8/tc/DNAT timing, and independent detector effectiveness were not
evaluated in this rootless run; prior live/action evidence remains separate.
M6 and the teammate handoff were not started. See
`docs/capstone/m5/M5_FINAL_ACCEPTANCE.md` and the M5 experiment matrix.
The exact post-M5 full suite collected 581 tests: 548 passed and the same 33
governed failures; its raw log is
`evidence/final-observability/test-logs/HN-AISS-M5-full-suite-20261204.txt`.

## M5 live systems closeout (2026-12-04)

Read-only preflight at commit `259724f55c7e5b5cb86ff03f61d2255b8fd1ce13`
verified sudo availability, host namespace inode `4026531833`, boot ID
`ee997f7b-7b41-4e0d-b4cf-13f803168d90`, an empty approved namespace inventory,
and equal semantic host links/addresses/nftables plus byte-equal routes before
and after. Evidence is outside Git at
`/home/user/HN-AISS-M5-LIVE-PREFLIGHT-20261204-c55e8bfb/` with manifest
`7557a53462071bd545b407cb1e6fd4b1176047f1a4cb34e47ab1a6062ae01771`.

No privileged mutation was performed because a fresh completed
action-specific approval record was not present. M5-L1 live capture is
`BLOCKED_PENDING_AUTHORIZATION`; fresh M5-L2 BLOCK, M5-L3 RATE_LIMIT and M5-L4
DNAT timing are `NOT_EVALUATED`; prior M5-L5 controller-death recovery remains
`INCONCLUSIVE`. Rootless M5 remains `PASS_SCOPED_ROOTLESS_ENGINEERING`; M6 was
not started.

## M5 live authorization package (2026-12-04)

Five separate pre-creation records were prepared for the current commit in
`docs/capstone/m5/authorization/` and indexed by
`docs/capstone/m5/M5_LIVE_AUTHORIZATION_PACKAGE.md`. Read-only facts are
populated; namespace/action identities, owner tokens, worker/watchdog runtime
identities, reviewer approval, and expiry are explicitly pending. No
privileged mutation is authorized until the relevant record is completed,
reviewed and sealed after resource creation.

## M5 one-shot execution increment (2026-12-04)

The operator's one-shot M5 instruction authorized the disposable passive L1
slice. It was executed from the reviewed clean worktree at commit
`a473beb26d8a82cbd850567562125c3baff4bbc9`, using a fresh independent
`StageAWatchdog` and the exact three-namespace/four-interface scope. Fifteen
sessions (low/medium/high offered ICMP intervals, five repetitions each)
delivered and durably persisted five packets per session with zero application
queue drops, parse errors, ordinal gaps, ICMP sequence gaps and kernel
`PACKET_STATISTICS` drops. All watchdog receipts were `CLEANED`, and semantic
host restoration was verified. L1 status is
`PASS_SCOPED_INGESTION; RESOURCE_PARTIAL` because RSS/file-descriptor telemetry
was not collected by the runner.

Evidence is outside Git at
`/home/user/HN-AISS-M5-L1-20261204-a473beb-final-aggregate-230730/`, manifest
`590258a843eb6101c72838ceb0d5a68353829d5545b4af09521121c66df8afcf`; failed
attempts remain preserved under the matching `5d15edad`, `c84ff229` and
`a88522ad` directories. Fresh L2 BLOCK, L3 RATE_LIMIT, L4 DNAT and L5 crash
recovery remain `BLOCKED_PENDING_INDEPENDENT_REVIEW`; no action-layer mutation
was executed in this increment. Detector effectiveness, autonomous
containment and M6 remain unvalidated/not started. See
`docs/capstone/m5/M5_LIVE_EXECUTION_RECORD_20261204.md`.

## Final M5 report handoff (2026-12-05)

The final M5 handoff is
`docs/capstone/final-report/HOMENET_AISS_COMPLETE_ENGINEERING_AND_RESULTS_HANDOFF.md`.
It consolidates the verified rootless M5-001 measurements and the sealed
M5-L1 live-ingestion slice without pooling them with prior action-layer or
scientific evidence. New tracked derived files are
`docs/capstone/m5/derived/live_l1_summary.csv`,
`live_l1_latency.svg` and `live_l1_integrity.svg`; all values are sourced from
the aggregate L1 summary and retain experiment/commit scope.

The authorization audit confirms that independent review is mandatory for
M5-L2 through M5-L5: the S8 bridge contract, Stage-B runbook and authorization
records require a genuine named reviewer, fresh exact-commit records, TTL,
watchdog, ownership and rollback verification. Passwordless sudo or operator
instructions do not replace that contract. The consolidated request remains in
`docs/capstone/m5/M5_L2_L5_INDEPENDENT_REVIEW_PACKET.md`; no reviewer approval
was fabricated and no L2–L5 privileged mutation was run.

Current M5 decision: `PARTIAL` — rootless engineering PASS_SCOPED and L1
`PASS_SCOPED_INGESTION; RESOURCE_PARTIAL`; L2–L5 blocked pending genuine
independent review; detector effectiveness and autonomous containment remain
`NOT_VALIDATED`; M6 is not started.
The dated governance resolution is
`docs/capstone/m5/M5_GOVERNANCE_DECISION_20261205.md`; owner authorization does
not replace the mandatory independent reviewer under the current S8 contract.

On 2026-12-05 the genuine independent approval in GitHub comment `7422370577`
by `reviewer` was validated against the four immutable record hashes.
Fresh bounded runs were then executed with separate runtime seals and external
manifests. L2 BLOCK passed, L4 DNAT/deception passed, L5 controller-crash
recovery passed, and L3 RATE_LIMIT is inconclusive because the approved tc
flower/police filter was `not_in_hw` with zero counters and no traffic effect.
Results and evidence locations are recorded in
`docs/capstone/m5/M5_LIVE_EXECUTION_RECORD_20261205.md`. The original hashed
records were not edited. Detector-triggered containment remains
`NOT_VALIDATED`, production enforcement remains `NOT_AUTHORIZED`, and M6 was
not started.

## M6 final dashboard/runtime audit (2026-12-05)

The active `feat/m6-dashboard` worktree merged current `origin/main` normally
at `e736205c5634cfbae638c09e4c1e0179403e0f83`. The read-only rootless M6
dashboard/runtime increment is accepted with limitations: storage-layer
operational-event pagination, complete-snapshot metric retention, trusted
artifact-root launcher tests, legacy shadow contract markers and mobile
overflow containment were verified. Focused M6/runtime tests passed 131; the
full checkout remains intentionally non-green because governed historical
artifact/workload inputs are absent. Current final acceptance is
`M6_FINAL_ENGINEERING_RELEASE=PASS_WITH_DOCUMENTED_LIMITATIONS`.

This does not change B6-B2 (`NO-GO`), RQ3 (`DEFERRED/NO-GO`), operational
detector effectiveness (`NOT_VALIDATED`), live-source qualification
(`NOT_EXECUTED`) or production enforcement (`NOT_AUTHORIZED`). Host sudoers
contents were not readable without privilege and the noninteractive check was
denied; current host status is `UNVERIFIED`, while historical cleanup evidence
remains preserved.


## Live physical panel-demo workstream (2026-12-05)

Opened tracking record `DEMO-PHYSICAL-20261205-001` in
`docs/capstone/demo/LIVE_PHYSICAL_DEMO_TRACKER_20261205.md`. The workstream
is at `D2_AP_STARTED_CLIENT_ASSOCIATION_PENDING`. Operator output confirms
`hostapd v2.12-hostap_2_12+` reached `AP-ENABLED` on `wlan2` (channel 6,
2437 MHz); interface UP, no IPv4 address, and no associated stations in the
reported station dump. DHCP, bridging, NAT, routes, firewall and capture have
not been configured or changed.

Operator-supplied baseline: TP-Link USB NIC `2357:0138`, driver
`rtw88_8822bu`, firmware `30.20.0`, kernel `7.3.6-arch1-1`; `wlan2`
DOWN/disconnected and NetworkManager-managed; `hostapd v2.12-hostap_2_12+` installed but not started; `dnsmasq` present; `wlan0` connected
to `EACCESS-M1`; Cloudflare WARP active with policy-routing table 65743;
IPv4 forwarding already enabled and IPv6 forwarding disabled. The full
nftables/legacy firewall state is unknown and must be inspected read-only
before AP planning. Current sudoers state remains `UNVERIFIED`.

Do not modify `wlan0`, WARP, the default route, global forwarding or
unrelated host networking. No AP package install/configuration, DHCP start,
packet generation, live capture, firewall action or S8 operation is approved
by this tracker. Existing namespace-specific R3/M5 authorization does not
cover the physical `wlan2` interface.

The attempted interface-combination extraction returned no matching section; AP/monitor concurrency remains unknown. A `fixed 2000` mBm transmit-power request emitted no visible error, but `iw dev wlan2 info` still reported 30.00 dBm; treat the requested cap as NOT VERIFIED and actual/configured TX power as UNKNOWN. Resolve this before client qualification. AP-only operation does not require a concurrent monitor interface; capture visibility must be tested empirically.

Next: finish D0 read-only host/firewall/routing/NetworkManager audit; draft
and review a fresh physical-interface-specific topology, isolation and
rollback record; then qualify AP/client association and actual packet
visibility before any live backend integration. Preserve the separate
18-feature operational and 115-feature offline research paths. The planned
demo uses genuine operational scores and the frozen threshold with
`SIMULATED_OFFLINE` actions only; no detector-effectiveness or autonomous
containment claim is supported by a single demo.


Physical demo TX-power qualification: The requested TX-power cap is NOT VERIFIED: `fixed 2000` and `limit 2000` mBm returned without visible error, but `iw dev wlan2 info` remains at 30.00 dBm. A September 2026 rtw88 patch discussion documents a possible silent-ignore behavior for requested power on RTL8822BU-class hardware; exact local-kernel applicability is unknown. No driver/module changes. Do not claim 20 dBm or RF compliance from software readback.


> **PHYSICAL DEMO D2 UPDATE — 2026-12-05:** Operator stopped the stale hostapd process and restarted the AP. Uploaded debug log confirms `wlan2: AP-ENABLED`, setup complete on channel 6 / 2437 MHz, and probe request/probe response handling. This is operator-supplied, unsealed console evidence; it does not prove client association. No DHCP, client IP assignment, routing, bridge, NAT, firewall or packet capture is evidenced. The shorter temporary WPA2 credential is configured but intentionally not stored in Git. TX-power cap remains NOT VERIFIED because readback remains 30.00 dBm. Next: associate the authorized MacBook and M5Stick, then verify station entries and RX/TX counters before any IP, DHCP, routing or backend changes. Preserve `wlan0`, WARP, Docker, libvirt and existing host routes.


> **PHYSICAL DEMO D2 STATION/USB DIAGNOSTIC — 2026-12-05:** Current AP remains UP on channel 6 / 2437 MHz; `iw` readback reports 20.00 dBm (not an RF measurement). One station is authenticated/authorized/associated, identity not mapped to either test client. Signal -25 dBm; connected 444 s; inactive 209111 ms; station RX 4,057 packets / 198,121 bytes; TX 38 packets / 6,765 bytes; retries 0; TX failures 18; RX miscellaneous drops 98. Interface counters show zero RX/TX errors and drops. Kernel log shows TP-Link USB ID 2357:0138 disconnect/re-enumeration and `rtw88_8822bu write register 0xc4 failed with -110`. USB/driver interruption is a plausible stability contributor but not proven root cause. Do not modify driver/channel/security or configure DHCP/routing/NAT/firewall yet. Next: map the associated station to the MacBook or M5Stick, inspect `lsusb -t` and recent USB/driver events, then observe one controlled connection attempt for the second client. Keep `wlan0`, WARP, Docker, libvirt and existing host routes untouched.


> **PHYSICAL DEMO USB TOPOLOGY RECHECK — 2026-12-05:** `lsusb -t` reports the T3U on USB 002/002 at `5000M` SuperSpeed, using `rtw88_8822bu`; recent 15-minute kernel filter returned no matching USB/driver events. Current USB transport appears healthy; prior 06:42 disconnect remains unexplained and may have been deliberate reconnect (confirmation pending). Do not change driver, kernel or USB power management based on current evidence. Investigate station identity, WPA association lifecycle, hostapd events and idle/power-save behavior next.


> **PHYSICAL DEMO D2 FIVE-SAMPLE CHECK — 2026-12-05:** Five `iw dev wlan2 station dump` samples at 10-second intervals from 07:58:00 to 07:58:40 IST were empty. Hostapd logged a probe request from unidentified MAC `c2:b3:d9:af:94:b9`, reported signal -85, and issued a probe response request with `noack=1`; driver command acceptance does not prove over-air ACK. A foreign-interface scan event on `wlan0` was also logged and is not itself an AP failure. No client association, DHCP, IP, data packet, capture or backend inference is evidenced. Diagnose the pre-association stage by connecting one identified client at close range while observing hostapd events and station state; do not change driver or network configuration yet.


> **PHYSICAL DEMO D2 M5STICK WPA2 ASSOCIATION — 2026-12-05:** Operator reports `WiFi offline` on the M5Stick. Supplied hostapd excerpt for station `f0:24:f9:9b:33:b4` proves successful AP-side WPA2 handshake: EAPOL 2/4 received, 3/4 sent, 4/4 received, `PTKINITDONE`, `authorized=1`, `AP-STA-CONNECTED`, RSN pairwise-key handshake completed and `EAPOL-4WAY-HS-COMPLETED`. MAC-to-device identity is not independently verified. No DHCP lease/IP, ARP, gateway, DNS, Internet or backend reachability is evidenced. This supersedes the earlier pre-association diagnosis for this attempt; the next fault boundary is post-association IP/connectivity, with exact Bruce `WiFi offline` semantics unknown. Inspect AP IPv4 address and dnsmasq configuration/process/listener/leases, then passively observe DHCP and ARP during one controlled reconnect. Do not introduce NAT/firewall/routing changes yet.


> **PHYSICAL DEMO D2 DHCP/IP DIAGNOSIS — 2026-12-05:** `ip -4 addr show dev wlan2` returned no IPv4 address. M5Stick station `f0:24:f9:9b:33:b4` was authorized/associated for 179 seconds, signal -24 dBm (average -21 dBm), RX 1,263 packets and TX 33 packets. Running dnsmasq processes are libvirt instances using `/var/lib/libvirt/dnsmasq/default.conf`; UDP/67 is bound only to `virbr0`. No DHCP service for `wlan2` is evidenced. Wi-Fi/WPA2 works; AP-side IPv4/DHCP is missing. No DHCP exchange, client IP, routing, NAT, firewall, pod simulation or backend connection has been demonstrated. Preferred next design is physical M5Stick + T3U AP + isolated `wlan2` subnet/DHCP, with backend optionally containerized. Pods-only would be a distinct simulated experiment, not a physical Wi-Fi demo. Await explicit approval before configuring `wlan2` addressing/DHCP.


> **PHYSICAL DEMO D3/D4 APPROVED SCOPE — 2026-12-05:** Operator approved configuring only the isolated AP interface: `wlan2=192.168.77.1/24` and a dedicated dnsmasq DHCP pool `192.168.77.100-192.168.77.150` bound only to `wlan2` / `192.168.77.1`. Do not touch `wlan0`, `virbr0`, libvirt dnsmasq, default routes, IP forwarding, NAT, bridges, firewall rules or upstream DNS. Fresh route/interface preflight required before applying. Approval is not execution evidence; require observed M5Stick lease and local reachability before marking D3/D4 PASS.


> **PHYSICAL DEMO D3 INTERFACE DISAPPEARANCE — 2026-12-05:** The D3 preflight shell exited before address assignment. Follow-up: NetworkManager reports `wlan2` not found; `iw dev wlan2 station dump` returns `No such device (-19)`; no 192.168.77.0/24 route exists. Libvirt dnsmasq processes remain on virbr0. hostapd process PIDs 277620/277625/277626 remain in process list, but the wireless netdev is not currently visible through the supplied NetworkManager/nl80211 checks. Cause unknown: USB disconnect/reset, interface rename/removal or stale hostapd process. No AP address, DHCP, route, NAT, forwarding, bridge or firewall change occurred. Re-identify T3U USB presence, wireless interfaces and kernel events before further mutation; D3/D4 blocked.


> **PHYSICAL DEMO D3 T3U RE-ENUMERATION — 2026-12-05:** Correction: `lsusb -nn` is invalid on this host, so its `T3U NOT DETECTED` line is not evidence. `lsusb -t` shows USB bus 002/port 002 at 5000M with `rtw88_8822bu`. `iw dev` exposes `phy#6 / wlan6` in managed mode; `wlan6` is DOWN, `wlan2` is absent, and the prior hostapd process is gone. Driver modules remain loaded. Kernel history shows repeated USB disconnect/re-enumeration and register-write timeout (-110) events. Verify sysfs/ethtool mapping of wlan6 to the T3U before any configuration. No AP address, DHCP, route, NAT, forwarding, bridge or firewall change has been applied. D3/D4 remain blocked.


> **PHYSICAL DEMO D3 T3U MAPPING CONFIRMED — 2026-12-05:** USB ID 2357:0138 at bus 002/device 004 maps to `wlan6/phy6` via sysfs USB path `.../usb2/2-2/2-2:1.0`. Driver `rtw88_8822bu` v7.3.6-arch1-1, firmware 30.20.0, bus-info 2-2:1.0. Permanent MAC 30:68:93:b5:1d:80; current MAC 06:55:e5:55:05:71. AP mode supported. wlan6 currently DOWN/managed; wlan2 and old hostapd process absent. Adapter identity is confirmed. Recreate AP using a separate hostapd config copy with interface=wlan6; verify AP-ENABLED before adding 192.168.77.1/24 and dedicated DHCP. Do not modify wlan0, virbr0, default route, NAT, forwarding or firewall.


> **PHYSICAL DEMO D3 HOSTAPD AP-ENABLED — 2026-12-05:** Operator-provided hostapd debug log for `/etc/homenet-aiss-demo/hostapd-wlan6.conf` confirms successful physical AP activation on T3U interface `wlan6`. hostapd initialized rtw88_8822bu/phy6, set AP mode, configured SSID HomeNet-AiSS-Lab, channel 6 (2437 MHz), WPA2-PSK, and reported `wlan6: AP-ENABLED` followed by `Setup of interface done.` The `ctrl_iface not configured!` notice is not an activation failure. This is only AP-layer PASS. IPv4, DHCP, M5Stick association/reachability, packet capture, backend ingestion and live dashboard telemetry remain unverified. Next perform read-only checks for wlan6 IPv4, 192.168.77.0/24 route and UDP/67 listener before assigning AP IP and launching dedicated DHCP. Preserve wlan0/default route, virbr0, NAT, forwarding and firewall.


> **PHYSICAL DEMO D4 AP IPV4 ASSIGNED — 2026-12-05:** Operator output confirms wlan6 has 192.168.77.1/24 and connected route 192.168.77.0/24 via wlan6. AP IPv4 assignment PASS. `sudo dnsmasq --test --conf-file=/etc/homenet-aiss-demo/dnsmasq-wlan6.conf` returned Permission denied reading the config. Root cause unknown; DHCP is not running and no client lease is evidenced. Next inspect namei path permissions, stat ownership/mode, ACLs and root readability. Do not recursively chmod or modify libvirt dnsmasq.


> **PHYSICAL DEMO D4 APPARMOR DENIAL — 2026-12-05:** File ownership/modes are root:root 0700 directory and root:root 0600 config; `sudo head` can read it. Kernel audit explicitly shows AppArmor DENIED open/read under profile `dnsmasq` for `/etc/homenet-aiss-demo/dnsmasq-wlan6.conf`. Thus the cause is the dnsmasq AppArmor policy, not ordinary Unix permissions. DHCP remains stopped; no lease exists. Inspect loaded profile/local include and allowed config/lease paths. Prefer an allowed config directory if profile confirms it; otherwise add narrow exact-path local policy rules. Never disable AppArmor, unconfine dnsmasq or modify libvirt dnsmasq.


> **PHYSICAL DEMO D4 ASSOCIATION PASS DHCP PENDING — 2026-12-05:** wlan6 AP active; client MAC f0:24:f9:9b:33:b4 is authenticated, associated and authorized (signal avg -21 dBm). Dedicated dnsmasq runs with UDP/67 bound to wlan6; libvirt dnsmasq remains on virbr0. Dedicated lease file is empty; neighbour entry 192.168.77.136 FAILED. Wi-Fi/WPA association PASS, DHCP lease NOT ESTABLISHED. Next capture DHCP/ARP on wlan6 during M5 reconnect and inspect dnsmasq logs. Do not alter network configuration before evidence identifies the failure.


> **TWO-LAPTOP FINAL DEMO FALLBACK — 2026-12-05:** Avoid further M5Stick DHCP troubleshooting for the final-demo critical path. Preferred: Linux laptop runs T3U AP on wlan6 (192.168.77.1/24), HomeNet host and packet observer; MacBook joins with static IPv4 192.168.77.2/24, router/DNS blank. This bypasses DHCP while reusing the active isolated WPA2 AP. Direct Ethernet/static IP is alternative; phone hotspot only if client isolation is ruled out. Two-laptop traffic proves connectivity/packet observation only, not IoT-device validation, detector inference/effectiveness, autonomous containment or dashboard live ingestion. Existing M6/source audit says operational APIs are read-only and live capture/packet-to-detector qualification is absent. Keep live packet evidence distinct from explicitly labelled offline dashboard events.


> **SELECTED TWO-LAPTOP LIVE B5 OBSERVER PANEL — 2026-12-05:** Owner selected Linux laptop + T3U AP (`wlan6=192.168.77.1/24`) and MacBook static client (`192.168.77.2/24`, no router/DNS). Existing offline console provides `GET /v1/lab/observation`, a bounded read-only B5 JSONL viewer; frontend polls every 3 seconds in offline mode. The loader explicitly reports `inference=NOT_PERFORMED` and B5 processing-time timestamps. The operational LIVE_OPERATIONAL_V1 frontend disables this panel; launch offline console separately on loopback (e.g. port 8001). B5 CLI is passive metadata observation only (no 115-feature extraction). A bounded, low-rate TCP connect scan from MacBook to Linux lab host should move the observer panel's packet count/latest packet list only. It does NOT update detector score/risk/action charts or prove attack detection, B6-B2, autonomous containment or M5Stick behavior. Keep capture JSONL owner UID aligned with API; do not run API as root or grant CAP_NET_RAW to shared system Python. This is a selected design, not yet executed. Mac static connectivity, capture, UI update, clean SESSION_STOP and hashes remain pending.
