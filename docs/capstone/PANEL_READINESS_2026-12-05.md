# HomeNet-AiSS — 5 December 2026 panel readiness contract

**Established:** 2026-12-02
**Goal:** finish a reproducible, defensible x86 laptop demonstration and an evidence-accurate final presentation.
**Source authority:** [laptop-only roadmap](LAPTOP_ONLY_CONTROLLED_TESTBED_ROADMAP.md), [hands-on verification protocol](HANDS_ON_VALIDATION_PROTOCOL.md), [current status report](STATUS_REPORT_2026-12-01.md), [S2 inspection evidence](inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md).
**Research authority:** The original Phase 0/locked research protocols and frozen RQ findings are *not* modified by this demo preparation.

## Current evidence — do not overstate

| Capability | State before next operator run | Presentation wording |
|---|---|---|
| Accepted frozen offline IF/AE → context/policy → simulated receipt → SQLite/web demo | `DRY_RUN_CORE_ACCEPTED`; laptop S1 preflight accepted | **Verified offline end-to-end engineering demo** |
| S2 isolated owned sender/observer/receiver Linux netns topology | R2-A/B1/B2, R2-C0/C1, R2-D1/D2, R2-E1 accepted; R2-E2 exact-name teardown authorized, **not executed** | **Controlled x86 namespace networking with verified six ICMP requests and safe partial shutdown** |
| Dynamic S2 traffic | Three owned echo requests each direction: 3/3 replies each, 0% packet loss, 0.061 / 0.046 ms mean ping RTT | **Local connectivity samples, not detector latency** |
| S2 physical-NIC zero leakage | No host-facing lab veth/bridge port or lab default route; no contemporaneous physical-NIC capture | **Structural isolation supported; zero leakage not independently measured** |
| S3 passive controlled capture | Not yet validated on the new isolated lab | **Not claimed** |
| S4 live-lab PCAP ↔ metadata replay parity | Not yet measured | **Not claimed** |
| B6-B2 canonical 115-feature live adapter + detector | Blocked pending independent semantic/oracle research review | **Offline inference only; no live packet-to-ML claim** |
| Network enforcement | Simulated policy receipts only; no applied firewall actions | **SIMULATED, not VLAN quarantine or real blocking** |
| Jetson Nano / physical edge benchmarks | Not part of active laptop execution scope | **No Jetson/ARM hardware validation claimed** |

## Critical-path gates before 5 December

1. **R2-E2 teardown (next operator action):** Verify original named namespace inodes, exact DOWN-only device inventory, no resident processes; delete only two observer veth ends, one observer bridge and three named namespaces. Confirm no leftovers and compare host network snapshot. Preserve full pasted operator output. R2-E2 acceptance is evidence-dependent.
2. **S2 closure review:** If teardown passes, record bounded testbed engineering acceptance from S2's construction, static routing isolation, controlled ICMP exchange, structural no-uplink audit and restoration. Explicitly retain absence of measured physical-NIC leakage and distinguish script reproducibility from an independently rerun rebuild. Do **not** mark PASS if acceptance criteria remain unmet.
3. **S3 passive capture:** On a safely re-created and independently checked owned namespace testbed, run passive metadata collection only on the lab interface, using the existing B5 path. Keep the capture scoped, document permissions, packet/flow observation, loss counters and errors. No ARP spoofing, adversarial traffic or host-network sniffing. Each mutation needs its own safe verification block; standing operator permission covers only the already scoped lab-owned R2 work.
4. **S4 PCAP metadata replay:** Retain PCAP and JSONL/raw outputs in a named local evidence directory, hash source files, replay through the existing metadata replayer and compare packet counts/order/time/endpoint identity. Replay equivalence is **not** a 115-feature detector validation.
5. **S5 fail-closed decision:** Review the exact reference/100-vs-115 feature and N-BaIoT AfterImage semantic/oracle gap. If independent validation is not achievable before presentation, **do not** attempt live packet→model claims. Show the accepted offline detector demo **alongside** the separately verified passive-capture testbed.
6. **S9/panel freeze:** Run bounded, recorded x86 CPU/RAM/throughput/capture queue-loss diagnostics as feasible; run accepted offline demo/browser/SQLite smoke checks without mutating frozen research artifacts. Save a stable startup/runbook, known-good paths, hashes, diagrams and 1–2 backup screenshots/video. Note environment limitations and all unverified gates.

## Panel demonstration order

- State the research question, realistic threat model, evaluation boundaries and why the laptop replaces the originally proposed edge hardware.
- Explain architecture with **three paths distinguished**: controlled passive capture; accepted offline 115-feature IF/AE inference; policy and simulated receipts/dashboard. Do not draw an unverified live connection between capture and 115-feature inference.
- Demonstrate accepted offline startup: approved benign fixture → actual frozen IF/AE scores and thresholds → context/policy → simulated receipt → persisted SQLite stages → dashboard filtering/restart.
- Show the S2 controlled-netns evidence and the verified ping/bridge FDB/route results, labeled as *network engineering verification*, not IDS attack detection.
- If S3/S4 pass, present the live isolated-lab capture and replay evidence; otherwise use existing validated offline PCAP metadata replay, with scope clearly labeled.
- Close with frozen RQ findings as documented, negatives/limitations, and future work (canonical live adapter, real containment, ARM deployment).

## Stop conditions and preservation

- Do not use `git reset`, `git clean`, or `git pull` against the current local checkout with pre-existing manuscript edits. Remote doc commits are not a reason to overwrite local changes.
- Do not re-run a failing partial network mutation automatically.
- Keep new raw engineering evidence outside Git in a distinct local directory, never overwrite failed runs, record exact local Git SHA and tool/version environment. Remote documentation commits are not substitutes for raw local evidence.
- Frozen model/preprocessor hashes, research splits/thresholds, RQ1/RQ2/RQ4 findings, RQ3 deferral and unapproved R3 gates remain unchanged.
- Never call a demo `publication-grade`, `fully agentic`, `live detection`, `guaranteed isolated` or `production enforced` without the corresponding accepted evidence.

**Overall go/no-go:** A defensible panel-ready capstone can use the **accepted offline demonstration** with separately labeled controlled-network and capture/replay evidence. It does not require fabricating an anomaly alert, forcing a premature B6-B2 adapter, or claiming physical Jetson performance.

---

## 2026-12-02 R2-E2 execution checkpoint

The operator completed both veth-pair removals, observer-bridge deletion and exact three-namespace deletion, with named-object absence checked. The host namespace and host link listing checks passed. The script then stopped on raw `ip -o -4 addr show` text mismatch; this can be ordinary address lifetime aging, but no before/after diff was saved and actual address change is unresolved. **R2-E2 is PARTIAL; no R2-E2 clean-host PASS and no `CONTROLLED_LAPTOP_LAB_ACCEPTED`** pending R2-E3 read-only host audit. Do not rerun teardown, change WARP or reconstruct evidence.

---

## 2026-12-02 R2-E3 evidence update

Owned lab teardown is independently substantiated: three named namespaces absent, no host lab links, original IPv4 prefixes intact, host routing/policy/forwarding consistent with baseline. The original R2-E2 raw-text IPv4 mismatch cannot be reconstructed, but two-second address output changes while address/prefix pairs do not, supporting a lifetime-field false-positive hypothesis. Additional DOWN, unnumbered `enp6s0f3u1c4i2` now exists on host, absent from prior S1/R2-D2 host inventory; origin unknown. Do not delete it. R2-E4 non-mutating host classification + capture CLI preflight pending; controlled full S2 gate pending final review. The offline demo remains the reliable presentation baseline.

---

## 2026-12-02 R2-E4/S2 scoped acceptance

R2-E4 confirmed additional host device is Apple USB `ipheth` (VID/PID `05ac:12a8`), DOWN/no route or address, not the lab veth. Original 16 manuscript modifications and local baseline `c1b7e794` unchanged. S2 build/verify/owned-traffic/shutdown/deletion sequence accepted in **limited engineering scope**, with absent contemporaneous physical-NIC packet trace disclosed. S3-A will separately reconstruct the same lab and verify static isolation before introducing capture. Do not advertise this as measured zero leak or live 115-feature IDS.

---

## 2026-12-02 S3-A clean rebuild accepted

The same owned lab was recreated after teardown, with three new namespace identities, two direct veth pairs, observer bridge, expected IPv4 FIB, no external/default lab routes and unchanged host networking snapshot. This is **repeatable engineering setup**, not yet a captured packet/session, PCAP replay or live N-BaIoT feature inference. Next gated step S3-B tests B5 passive capture on `hn-aiss-observer/ha-o0` with restricted owned traffic only.

---

## S3-B capture protocol locked; evidence not yet observed

On clean-rebuilt lab, one bounded run captures owned IPv4 ICMP on observer `ha-o0` using existing B5 Scapy metadata JSONL and `tcpdump` raw PCAP simultaneously. Exactly 3 ICMP echo requests each direction are proposed after capture-ready checks, with 12 ICMP frames expected on the observer port. Unique evidence directory, local SHA, source PCAP hash, B5 session drop/error counters and no-retry failure treatment included. **Not yet executed**; S3 and S4 remain unaccepted until reviewed. This is not packet→115-feature live IDS.

---

## 2026-12-02 S3-B capture: partial, B5 footer missing

Actual owned pings 3/3 in both directions with 12 B5 captured ICMP metadata records (6 each direction); both B5 and tcpdump exit codes 0. The B5 JSONL lacked `SESSION_STOP`, blocking capture acceptance, and the verification script did not reach PCAP count/hash. Hypothesis from source: daemon timer/main-thread `stop()` race; evidence postmortem and rootless regression repair required. Original artifacts remain in operator-local `$HOME/homenet-aiss-evidence/S3B-20261201T185856Z-dAOXonwF`. Panel demo still uses the accepted offline path. No packet rerun until the lifecycle issue has been diagnosed, fixed and tested.

---

## 2026-12-02 S3-B forensic evidence finalized

Postmortem confirms: 12 matching IPv4 ICMP frames present in retained raw PCAP, 12 B5 metadata records matching 6/6 flow directions, tcpdump reported zero kernel drops, B5 console 0 parse and queue drops. B5 console `Stop UTC: None`, JSONL `SESSION_STOP` absent; full B5 lifecycle failed despite exit 0. Exact SHA-256 for PCAP and JSONL in [S3-B incident report](inspection/S3B_B5_SESSION_FINALIZATION_2026-12-02.md). Next fix: deterministic rootless regression plus thread-safe `LiveSniffer.stop()` completion barrier, then a unique validation run. Independently replay retained PCAP for S4 without waiting for more traffic. No live IDS inference or attack claim.


---

## B5 repair / integration checkpoint — 2026-12-02

GitHub-verified fix branch cdbb1d4 changes only sniffer.py, cli.py and test_live_ingestion.py; 52 rootless tests passed according to operator/Codex. Draft PR #1 is open and mergeable, unmerged until unique S3-B2 duration-stop observation demonstrates one final SESSION_STOP, complete 12-packet count and no reported errors. No change to frozen research findings, model or presentation boundaries. The original 12-packet PCAP can undergo S4 replay independently.

---

## 2026-12-02 S3-B2 and B5 integration accepted

The repaired B5 on observer ha-o0 produced exactly 12 ICMP metadata observations (six each direction), unique SESSION_STOP with valid end UTC, zero reported parser/queue drops, clean exit. Original failed run retained; new S3-B2 run hash recorded in [incident log](inspection/S3B_B5_SESSION_FINALIZATION_2026-12-02.md). Fix integrated to main by PR #1 merge `c111b2c1`. Scoped passive capture now engineering-accepted; **S4 replay remains pending**, to use the original 12-frame source PCAP and same-run B5 packet records. Never claim packet-to-115-feature inference from capture alone. Final offline demo remains backup for 5 December.


---

## 2026-12-02 S4 PCAP replay acceptance

Two replays of original immutable 12-frame S3-B PCAP produced byte-identical JSONL (`d600c34a...` SHA-256 each). After correcting an assistant shell heredoc syntax error without rerunning replay, S4-R1 compared all 12 packet metadata records in order against same-run B5 capture, with 6/6 directions, and verified original hashes unchanged. `PCAP_REPLAY_VERIFIED` accepted for bounded metadata consistency; not independent parser correctness or compatible 115-feature online IF/AE. Source and derived hashes documented in [S4 inspection](inspection/S4_PCAP_METADATA_REPLAY_2026-12-02.md). Next work: S5 feature/oracle decision and presentation-grade resource/readiness, keeping original offline demo fallback.


---

## 2026-12-02 S5 research/feature interoperability review — NO-GO

The frozen N-BaIoT schema requires 115 ordered features; pinned modern netStat emits 100 without H. Clean-room B6-B1 primitives pass 674 reference comparisons, but full live packet-to-vector routing/model binding is not implemented or proved equivalent. Exact 2018 extractor, HH/HpHp std vs variance and radius-version semantics remain unresolved, and the B6-A narrative has a 70/35/10 vs JSON 90/15/10 classification discrepancy. S5 safely records NO-GO pending a separate human-controlled B6-B2 decision. Presentation claim: **offline ML workflow demonstrated, isolated live passive capture and deterministic PCAP metadata replay independently validated; full live packet-to-ML pipeline not validated.** Prioritize S9 runbook/profiling/recovery rather than inventing live detection. See [S5 audit](inspection/S5_FEATURE_COMPATIBILITY_AUDIT_2026-12-02.md).
