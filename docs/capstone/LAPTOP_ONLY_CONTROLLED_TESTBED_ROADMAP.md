# HomeNet-AiSS — Laptop-only controlled testbed roadmap

**Status (2026-12-02):** S1–S4 accepted in limited engineering scope; S5 research-compatibility review completed NO-GO, B6-B2 not authorized; S9 x86 demo/handoff next
**Established:** 2026-11-29
**Host:** existing Linux x86_64 laptop only
**Baseline:** c1b7e7946edbace20c99705935edbeec8de37486 — DRY_RUN_CORE_ACCEPTED
**Authority:** Capstone execution scope directive from project owner. Not an authorization for the synthetic OOD research gate, B6-B2, privileged capture, or network enforcement.

## Goal and interpretation

Develop a defensible, observable laptop-hosted HomeNet-AiSS capstone demonstration. Preserve the accepted offline path as the primary fallback; develop isolated passive traffic observation and, only after separate research review, a compatible live packet-to-ML chain. No physical Jetson target is required. No Jetson/ARM performance claims will be made.

This is a **deployment/testbed execution amendment**, not a silent rewrite of the controlling research methodology in HomeNet_AiSS_Research_Roadmap_Context.md or the frozen research findings. The pre-existing GSD Phase 6 Jetson deliverable is superseded **for future execution only** by the x86 laptop validation track. Its original objectives and missing hardware evidence must remain visible in historical documents. RQ1/RQ2/RQ4 wording/results are unchanged until a separately documented methodological review authorizes a change.

## Boundaries and non-negotiable rules

- One owned Linux laptop is the only required physical test host. An additional laptop, IoT stick, switch or Jetson is not a prerequisite.
- Start with an isolated Linux network namespace + veth/virtual-bridge topology or equivalent proven isolation; do not bridge/NAT/forward into the laptop's physical Wi-Fi/Ethernet or an uncontrolled network. Inventory the host and choose the final topology before writing scripts or changing interfaces.
- Keep capture passive, scoped and least-privileged; no ARP spoofing. A PCAP metadata replay is **not** live ML inference.
- Only generated, owned lab endpoints may be stimulated. No uncontrolled attack traffic, malware propagation, or exposure of vulnerable services to the Internet.
- Actual firewall/rate-limit enforcement is a separate authorization and rollback gate; simulated receipts do not establish applied containment.
- The B6-B2 115-feature packet-to-model adapter is **not authorized**; its reference/version and semantic mismatch cannot be concealed by merely matching feature counts.
- The synthetic OOD demo is proposed and unapproved. Do not generate, inspect, or score its governed vector without the required review. Do not select demonstration inputs from ATTACK_FINAL_TEST.
- Leave frozen contracts, model artifacts, thresholds, prior experiments, RQ1/RQ2/RQ4 findings and deferred RQ3 unchanged.
- Every new validation run must have an ID, exact Git commit, config, environment, source-data hashes, output paths, and unmodified raw evidence; separate engineering demo logs from research experiments.
- GSD Discuss -> Plan -> Execute -> Verify -> Ship. Ship is engineering acceptance, not scientific evidence or gate approval.

## Traffic paths — keep separate

1. **ACCEPTED: Offline fixture path.** Approved 115-feature CSV -> frozen preprocessing and IF/AE -> policy -> simulated receipt -> correlated events -> dashboard.
2. **SUPPORTED COMPONENT: Offline PCAP observation path.** PCAP -> packet metadata -> JSONL and provenance. No 115-feature vector or inference.
3. **FUTURE, GATED: Controlled-live inference path.** Isolated owned traffic -> passive capture -> independently validated canonical 115-vector -> frozen model binding -> inference -> policy -> dashboard. This path must not be claimed before B6-B2 equivalence and end-to-end verification.

## Step-by-step gated execution

| Step | Engineering objective | Required evidence / pass condition | Gate or stop condition |
|---|---|---|---|
| **S0 — Scope and baseline lock** | Record Jetson removal, the accepted offline baseline, x86-only target, unaffected science and remaining gates. | Controlling roadmap, GSD state, readiness and status report agree; documentation-only commit. | **This document update only.** No network activity. |
| **S1 — Laptop and offline preflight** | Inventory OS, interfaces, privileges, Python/dependencies, system capacity and trusted artifact availability; demonstrate the accepted offline launcher without altering prior evidence. | Saved inventory (redacted), preflight output, clean-start benign decision and simulation IDs, logs in new engineering directory. | Stop on absent artifacts, unsupported environment or unexpected active interfaces. |
| **S2 — Isolated lab design and proof** | Design one-host sender/receiver/observer using namespaces, veth and isolated bridge, without an external uplink. Document traffic ownership, safety, cleanup and emergency stop. | Before/after routes/interfaces; controlled connectivity **inside** lab; independent evidence of **no** path to physical NIC/Internet; reproducible teardown. | No traffic generation until isolation independently verified; privileged changes need operator approval. |
| **S3 — Passive capture acceptance** | Run existing B5 metadata/identity capture in the approved virtual lab on named interface; measure queues, observable drops and error paths. | Actual owned packets mapped to capture/JSONL, timestamps, capture rights, loss counters or explicit unavailable markers, no packet injection from sniffer. | Capture only after S2; do not infer detector outcomes. |
| **S4 — PCAP replay equivalence** | Save new lab PCAP, replay with existing offline metadata replayer, compare count/order/time/endpoint provenance and failure cases. | Immutable PCAP hashes, JSONL, comparison results, replay logs and limits. | Metadata agreement is not feature agreement. |
| **S5 — B6-B2 research-compatibility decision** | Review exact N-BaIoT extractor provenance, H-family 15 positions, HH/HpHp std-vs-var and pre/post radius semantics, 100-vs-115 reference output, independent oracle and device mapping. | Written human review and explicitly accepted oracle, bounded uncertainties, golden PCAP matrix, tolerances and fail-closed policy. | **STOP:** no full adapter or live model connection before authorization. If unsolved, retain offline core + passive-capture demo. |
| **S6 — Conditional canonical adapter** | Only if S5 is approved, implement the smallest packet-metadata -> ordered 115-feature adapter and device-to-model binding, using independent oracle comparisons. | Golden-vector parity; schema and model hashes; negative tests for unknown devices, reorderings, time anomalies and semantic uncertainty. | No self-oracle, silent feature fabrication or threshold changes. |
| **S7 — Conditional live end-to-end dry test** | Only if S6 passes, connect observed virtual-lab packets to actual frozen IF/AE inference, policy, correlated action simulation, SQLite and browser. | Trace from specific packet session to input vector, model scores, thresholds, decision and simulated receipt; latency measurements; repeatable benign scenario. | A controlled traffic change may remain normal; never force an alert or call it a detected attack without evidence. |
| **S8 — Optional gated containment test** | If authorized separately, restrict executor to owned namespace/test interface; TTL, unique rule ownership, explicit probe, rollback and emergency cleanup. | Execute/verify/rollback receipts and independently measured reachability before/after; no host connectivity change. | Default is SIMULATED_OFFLINE; no firewall mutations otherwise. |
| **S9 — x86 system profile and panel handoff** | Benchmark controlled CPU/RAM, throughput, queue/capture loss and latencies on actual laptop, then freeze demo runbook, diagrams, scripts and evidence. | Environment-specific x86 metrics, limitations, reproducible results, updated panel-ready summary and unchanged frozen scientific evidence. | No Jetson claims or replacement of frozen RQ4 research outputs. |

## One-step-at-a-time collaboration protocol

**ACTIVE PROTOCOL — 2026-12-01:** Operator-run bounded commands -> paste output -> evidence review -> explicit gate decision. [HANDS_ON_VALIDATION_PROTOCOL.md](HANDS_ON_VALIDATION_PROTOCOL.md) controls. **S1 ACCEPTED** with operator evidence, see [S1 closure](inspection/S1_HOST_INSPECTION_2026-12-01.md). **S2 design in progress; not implemented or authorized for privileged execution.** Read the [S2 namespace topology proposal](inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md) before any lab commands. Do not use Codex for routine operator inspections.

At the start of each step: explain (a) why it matters, (b) expected behavior, (c) what we will observe, (d) failure modes, (e) safe rollback. Produce a narrowly scoped Codex task only for that step. Inspect its commit, tests, logs and evidence before approving the next step. Stop when a prerequisite or human/scientific gate is unresolved; continue only independent authorized tasks.

**Current execution point (2026-12-01):** S0 complete, **S1 `LAPTOP_S1_PREFLIGHT_ACCEPTED`**, S2-DESIGN initial R0 inventory next; `CONTROLLED_LAPTOP_LAB_ACCEPTED` remains NOT ACCEPTED. Do not configure namespaces, capture traffic, generate attacks or activate network actions until separately scoped R2/R3 permissions and validations.

## Reporting

Maintain separate statuses: DRY_RUN_CORE_ACCEPTED (already accepted), CONTROLLED_LAPTOP_LAB_ACCEPTED, PASSIVE_CAPTURE_ACCEPTED, PCAP_REPLAY_VERIFIED, B6_B2_LIVE_INFERENCE_ACCEPTED, LIVE_PIPELINE_ACCEPTED, NETWORK_ENFORCEMENT_ACCEPTED and ANOMALY_INFERENCE_DEMO_ACCEPTED. Mark an item accepted only from relevant saved evidence. See [current STATUS_REPORT_2026-12-01.md](STATUS_REPORT_2026-12-01.md) and [hardware scope](HARDWARE_SCOPE_CHANGE_2026-11-29.md).


## Active progress update — 2026-12-02

S0 complete; S1 `LAPTOP_S1_PREFLIGHT_ACCEPTED`; S2 `CONTROLLED_LAPTOP_LAB_ACCEPTED` for scoped x86 isolated namespace engineering after operator verification of owned ICMP, structural no-uplink paths and exact teardown. **Physical NIC leakage was not captured; this is not a zero-egress measurement.** Additional host link identified as USB `ipheth`, DOWN and unnumbered. S3-A next: rebuild identical 3-netns 2-veth 1-bridge topology with exact-name isolation and host-snapshot checks, **no deliberate traffic/capture yet**. Then validate B5 passive capture, followed by PCAP replay. This progress update supersedes stale 'S2 design only' text above; historical step descriptions are retained as such.


## 2026-12-02 S4 gate update

S3 scoped observer passive capture and full B5 session lifecycle accepted after 12-packet repaired run; B5 fix merged to main. **S4 PCAP metadata replay accepted:** 12 ordered packet records matched same-run B5 metadata; two replay outputs byte-identical, immutable source hash retained. This is not canonical N-BaIoT 115-feature live inference. S5 remains human scientific oracle review; systems measurements/panel checks to follow without changing frozen research protocol. Detailed evidence: [S4 inspection](inspection/S4_PCAP_METADATA_REPLAY_2026-12-02.md).


## 2026-12-02 S5 decision update — documented no-go

Read-only primary-code and governed-contract audit found frozen 115 vector vs pinned 100-feature extractor, unresolved 2018 generator/std-versus-var/historical radius uncertainty, no independent full-vector oracle, B5 parse timestamp vs PCAP packet-event timestamp distinction, and an internal B6-A prose 70/35/10 versus matrix 90/15/10 contradiction. `S5_READ_ONLY_AUDIT_COMPLETED_NO_GO` is an evidence-based stop, **not** `B6_B2_LIVE_INFERENCE_ACCEPTED`. S6–S8 remain conditional and unapproved. Work next on S9 read-only resource snapshot, accepted offline demo smoke/recovery, panel evidence/limitations and freeze. [S5 audit](inspection/S5_FEATURE_COMPATIBILITY_AUDIT_2026-12-02.md).


## 2026-12-02 S6–S8 critical-path execution update

The owner explicitly prioritizes completing S6–S8, not stopping at S5 and proceeding solely to S9. See [detailed gated parallel-lane execution plan](S6_S8_EXECUTION_CRITICAL_PATH_2026-12-02.md). S6-0 read-only oracle/semantics lock and S8-0 disabled-by-default rootless executor design proceed immediately in parallel. S6-1 and S7 depend on a separate science authorization and independent 115-vector parity; S8-1 actual namespace-only enforcement needs separate R3 rule-specific rollback/TTL safety review. S9 offline demo remains the safe panel fallback. No gate is silently approved.
