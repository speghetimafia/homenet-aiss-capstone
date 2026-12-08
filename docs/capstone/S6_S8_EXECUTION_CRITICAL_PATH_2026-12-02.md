# HomeNet-AiSS — S6/S7/S8 completion critical path (x86 lab, Dec 2–5, 2026)

**Status:** EXECUTION PLAN LOCKED; implementation and gated experiments are **NOT** implied by this document.  
**Reviewed against:** `docs/capstone/LAPTOP_ONLY_CONTROLLED_TESTBED_ROADMAP.md`, `docs/capstone/HANDS_ON_VALIDATION_PROTOCOL.md`, `docs/capstone/RESEARCH_GATE_REVIEW_PACKAGE.md`, `research/compatibility/b6a-115-feature-compatibility-lock.md`, `research/compatibility/b6b1-reference-parity-contract.md`, current B5/S3 and S4 code/evidence, and accepted offline `DecisionService` / simulated action.  
**Authority:** Phase 0/research roadmap governs science; GSD Discuss → Plan → Execute → Verify → Ship governs scoped engineering. Bounded R2 network authorization does **not** waive separate R3 science/actuation gates.
**Hardware:** Owned single Archcraft x86_64 laptop; isolated `hn-aiss-sender`, `hn-aiss-receiver`, `hn-aiss-observer` testbed; do not change physical Wi-Fi, Cloudflare WARP, Docker/libvirt or USB networking. No Jetson/ARM claims.
**Local Git:** fix branch `fix/b5-capture-lifecycle` at `cdbb1d4a6c33d9fac6519f20bd3377c5f4b1f0a8` as last operator observed, with 16 pre-existing dirty manuscript files. Remote main is ahead; no blind pull, reset, clean, stash, branch switch or conflict resolution affecting manuscripts.

## Why the sequence changes from simple S5 → S6 → S7 → S8

Owner requires **working toward all S6–S8**, not ending after S5. Two parallel lanes are possible:

1. **Canonical feature research (S6) → conditional live model integration (S7):** Full compatibility with the frozen N-BaIoT 115-vector is an independent validation requirement, not guaranteed by matching output length. The S5 read-only evidence review established `S5_READ_ONLY_AUDIT_COMPLETED_NO_GO` to actual frozen-model scoring until resolved/reviewed.
2. **Independent contained action executor (S8):** Build and rootlessly test an **exact-namespace-only** enforcement abstraction, guardrails and rollback before and in parallel with S6 oracle investigations. An actual kernel firewall rule remains a distinct R3 operator-reviewed privilege test, and may be triggered by a **manual, labeled lab action** if S7 is not yet accepted. This verifies the action mechanism, **not** autonomous ML-triggered containment.

The original `architecture_fixed.md` depicts Jetson, Redis, 5-tuple FlowBuilder, honeypot and adaptation. The active x86 roadmap supersedes that execution target; more importantly a *completed 5-tuple flow vector is not the original N-BaIoT per-packet AfterImage input*. Do not force frozen models to consume unrelated flow features. The older B7/B8/B9 phase labels do not substitute for laptop-roadmap S6/S7/S8 acceptance.

## Dependency and interpretation

```text
S1–S4 (accepted) ──> S5 evidence review: NO-GO as of Dec 2
                            |
                       S6-0 oracle/contract lock [NOW]
                            |
                    human-science S5 GO review (R3)
                            |
                     S6-1 full 115 adapter + independent parity
                            |
                     S7 observed packets -> frozen models -> policy
                            |
                         full live-integrated demo

S1–S4 (accepted) ──> S8-0 executor design + rootless tests [PARALLEL NOW]
                            |
                     R3 actuation safety approval + host/netns precheck
                            |
                     S8-1 lab-only apply/verify/rollback test
                            |
                   optional S7-policy -> S8 actuation wiring
```

`S9` preflight/panel handoff runs alongside these gates. The offline accepted demo must stay operational as the deterministic fallback. No accepted research experiment or finding is rewritten.

## S6 — Canonical extraction / research compatibility

### S6-0: archaeological and contract pass (no actual inference, no network)

**Objective:** Replace source-uncertain assumptions with an auditable evidence and oracle decision.

**Inspect before changes:** `research/compatibility/b6a-115-feature-compatibility-lock.md`, `b6a-115-feature-compatibility-matrix.json`, `b6a-frozen-feature-manifest.json`, `b6a-source-log.md`, `b6b1-reference-parity-contract.md`, `src/homenet_aiss/ingestion/stream_stats.py`, `PacketParser`/`PacketMetadata`, upstream pinned `AfterImage.py` and `netStat.py`, available original N-BaIoT code/provenance. Source research must distinguish upstream 2020 reference from the 2018 N-BaIoT generator.

**Known facts:**
- Frozen 115 `float64` columns comprise `MI_dir=15`, `H=15`, `HH=35`, `HH_jit=15`, `HpHp=35`.
- Pinned modern upstream `netStat.updateGetStats` returns **100** columns because H statistics are commented out.
- Original N-BaIoT packet-to-115 generator and training-vector radius semantics are unverified. Ten `HH/HpHp_*_std` positions have variance-versus-standard-deviation ambiguity.
- B6-B1 primitive parity passed 674 governed comparisons; full packet-routing, correct time semantics and per-device feature attribution are not validated.
- `PacketParser.parse` stamps B5 observations using the current processing time, whereas PCAP replay preserves original packet timestamps. AfterImage decay/jitter needs an explicitly chosen, provenance-bound *packet event time*, not a silent substitution.
- B6-A prose counts say **70 verified/35 inferred/10 unresolved**, while the 115-row v2 JSON per-row statuses sum to **90 verified/15 inferred/10 unresolved**. Versioned reconciliation required; do not silently edit frozen science.

**Actions:** Reconcile the 70/35 vs 90/15 classification against code *per index*; attempt to locate the actual N-BaIoT generator/trace; label absent evidence; produce a source provenance dossier and risk register. Predeclare a small immutable golden-PCAP matrix (ICMP both directions, ARP, TCP, UDP, IPv6, non-IP L2, repeated/out-of-order times, mixed devices, stable warm-up/decay) with input hashes, independent reference executable/pin, tolerance contract, feature-order and state-key mapping, invalid/unknown fail-closed behavior, and no test-set tuning. Do not alter research outcomes.

**Gate:** A **human-reviewed research decision** must explicitly approve an original-generator-comparable oracle or a narrower reference-compatible experimental objective with non-equivalence to the original frozen model disclosed. This plan alone does NOT authorize full S6-B2 implementation or scoring.

### S6-1: narrow packet→vector adapter (conditional on S6-0 GO)

**Implementation scope:** Add minimum per-packet state/update adapter (proposed `src/homenet_aiss/ingestion/packet_feature_adapter.py`) on top of tested `stream_stats.py`, preserving the B5 capture lifecycle and event schema; use original packet capture timestamps where available. Add explicit state/session reset, bounded state, per-packet keys and protocol handling, exactly ordered named 115 positions, provenance and schema-hash validation, safe rejection of unknown devices/time/path. No hidden zeros, guessed features or placeholder vectors.

**Acceptance:** Independent reference oracle parity on a frozen suite with predeclared tolerances and per-index discrepancy report; 115/115 schema/order/finite value conditions (where defined); proper event-time/warmup/jitter/direction/ARP/TCP/UDP/IPv6 behavior; negative tests for unknown binding, state exhaustion, time reversal, corrupt input and wrong schema; no source-2018 identity claim unless proven. Record exact code SHA/config/fixture hashes/seeds/environment/raw vector outputs.

**Blocked fallback:** It is valid to build an isolated *reference-compatible feature-study artifact* behind explicit experimental flags, never score with the frozen N-BaIoT IF/AE or claim 115-vector training equivalence. If S5 remains NO-GO, mark `S6_REFERENCE_STUDY_ONLY`, not `S6_CANONICAL_ADAPTER_ACCEPTED`.

## S7 — End-to-end live inference, simulation and event lineage

**Hard dependency:** S6 full semantic/packet oracle acceptance and approved model binding. If absent, S7 full live inference is **NOT ACCEPTED** regardless of how well offline demonstrations work.

**Design:** Owned netns `ha-o0` captured packet → timestamp- and identity-preserving record → independently validated 115 ordered vector → approved device-to-frozen-model binding → frozen scaler/IF/AE → consensus and contextual policy → **simulated** receipt → SQLite six-stage/correlation persistence → loopback FastAPI/dashboard.

**Scope safeguards:** Unknown observed MAC/OUI is not evidence of Danmini or any specific N-BaIoT trained device; fail closed unless mapping is evidence-backed and approved. No automatic detector confidence calibration; IF/AE consensus remains agreement. Actual S7 packets may score **normal**. No forced anomaly/attack outcomes, test-set-selected demo samples, altered thresholds or synthetic scoring without separate approval. Do not add Redis/deception/GUI churn merely to satisfy diagrams.

**Acceptance:** For a new unique run, trace real capture session/source packet hash, device identity, validated vector input/schema, model/scaler hashes, scores, frozen thresholds, policy reason, simulated receipt and SQLite/browser correlation. Assert no model scored on unresolved/unknown binding; test failure/duplicate/restart paths and bounded CPU/RAM/latency without confusing ping RTT with IDS latency. Store separated raw vs derived outputs.

**If blocked:** Build and test *provenance-only handoff/simulation wiring* with an explicit `LIVE_INFERENCE_UNAVAILABLE` status and separately show the accepted offline IF/AE workflow. This work can ship as engineering scaffolding, **not** `LIVE_PIPELINE_ACCEPTED`.

## S8 — Safe namespace-only enforcement / rollback

### S8-0: parallel rootless executor engineering (can start before S6)

**Objective:** Implement a safe, disabled-by-default action boundary, not a real host firewall service.

**Proposed modules:** `src/homenet_aiss/executor/network_actions.py` and `tests/test_network_actions.py` **only after inspecting actual repo layout**; do not change the existing `service/action_simulator.py` contract or its deterministic `SIMULATED_OFFLINE` receipt semantics.

**Contract:** Modes `DRY_RUN` / explicitly approved `LAB_EXECUTE`; strict exact namespace allowlist (initial candidate `hn-aiss-receiver` only), interface/IP allowlist, owned source/destination pair, action ID/TTL, driver availability and capability checks, explicit idempotent rule ownership, operation receipts (`PROPOSED`, `EXECUTED`, `VERIFIED`, `FAILED`, `ROLLED_BACK`) and error preservation. No host namespace, Wi-Fi/WARP, Docker, libvirt, network NAT, host firewall or broad DROP. Rule listing/deletion must identify only our owned lab object. A `BLOCK_CONTAIN` receipt is NOT VLAN quarantine.

**Rootless verification:** Unit tests with fake command runner assert exact argv/no shell, fail-closed namespace validation, malformed targets and process failures, atomic/idempotent rollback, TTL expiry, repeated requests, required capability/lock conditions, and that absence of `LAB_EXECUTE` cannot alter any namespace. Do not call sudo or iptables/nftables in these tests.

### S8-1: bounded R3 namespace actuation test (separately safety-approved)

**Required preflight:** Confirm exact currently owned namespace inode/name/device/IP inventory, no host-facing lab path, host network snapshot and required `nft` or `iptables` support. Identify exact transient rule/chain and unconditional emergency clean-up procedure **before** apply. Approval must name namespace, interface/target, reversible rule, TTL, verification and operator rollback. A broad prior R2 permission is insufficient.

**Candidate lab mechanism:** Use a uniquely named rule in receiver namespace **INPUT**, scoped to IPv4 ICMP `echo-request` from sender `10.250.42.10` to receiver `10.250.42.20`; never apply to the host namespace or shared `FORWARD`. This avoids bridge-nf ambiguity. Require independent baseline 3/3 ping reachability before apply; expected inhibited requests **only during the rule** (probe failure is expected but must be distinguished from a dead lab); remove rule via owned identifier/TTL and demonstrate restored 3/3 replies. Collect nft/iptables counters and before/after host snapshot; a standalone rollback watchdog and manual emergency command must work if the controlling process crashes. Preserve failed runs without deleting original raw evidence.

**Acceptance:** `ACTION_EXECUTED`, independent before/during/after `ACTION_VERIFIED`, `ACTION_ROLLED_BACK`, empty owned rule/chain after cleanup, no host network state drift. This is *manually triggered lab containment verification* if S7 is not accepted; it is not a live detector-triggered autonomous action or VLAN isolation. Never mark `NETWORK_ENFORCEMENT_ACCEPTED` unless this exact evidence exists.

### S8-2: optional controlled-policy integration (conditional on S7 and S8-1)

Only after S7 is truly accepted and S8 executor gate is passed may the existing decision be mapped to a guarded lab-only action. Require explicit mode and operator actuation enablement, allowlisted identity/namespace/target and rollback, never implicit live enforcement. Re-test benign false action and failure handling.

## Parallel execution and Dec 5 panel decision table

| Time window (target, not guarantee) | Lane A: S6/S7 | Lane B: S8 | Panel/S9 |
|---|---|---|---|
| Dec 2 | S6-0 archaeology, independent oracle contract and human review package | S8-0 implementation contract and rootless test design | Guard accepted offline demo |
| Dec 3 | Conditional S6-1 adapter and golden parity only if authorized | Implement/test dry-run executor; prepare explicit R3 approval scope | Offline smoke and evidence backups |
| Dec 4 | Conditional S7 end-to-end tracing/measurement after S6 GO | Conditional tightly scoped receiver-netns apply/verify/rollback with emergency cleanup | Systems snapshot, runbook, contingency rehearsal |
| Dec 5 | Present only gates actually passed | If actuation succeeded, show exact namespace-only receipt; otherwise simulated | Primary accepted offline demo plus S2–S4 verifiable evidence |

**Priority is complete honest engineering evidence, not cosmetic green status.** If generator/oracle archaeology cannot close, S6/S7 may remain appropriately unaccepted while S8 can still be tested independently under its separate safety gate. This is not an excuse to stop implementing S8; it is a separation of scientifically distinct claims.

## GSD acceptance and immutable artifacts

Every implementation PR requires: Objective, research context, exact relevant files, constraints, acceptance criteria, negative/failure tests, evidence paths and “must not change” list. Codex inspects before changing code; use scoped branches/PRs and preserve 16 local manuscript modifications. Never silently change frozen threshold/model/schema/results, rerun final-test research or rewrite original S3 failed-run evidence.

Run IDs follow `HN-AISS-<PHASE>-<YYYYMMDD>-<NNN>` for science-grade experiments; all engineering acceptance checks should also record unique run name, commit, config, timestamp, environment and SHA-256 of new input/raw/derived artifacts. Failed runs are retained.

**Immediate next Codex task:** S6-0 **read-only** source archaeology, explicit 70/35 vs 90/15 classification reconciliation proposal, packet-event time/length & device mapping specification and research authorization packet. In parallel a separate S8-0 **design-first** scoped executor PR can be prepared. No live detector connection or firewall apply commands until their respective research/safety gates.


## 2026-12-02 S6-0 Codex Task A review complete

Codex's read-only source archaeology confirmed the lack of a provenance-bound 2018 N-BaIoT generator and surfaced additional radius/magnitude positional mismatch, H/HH shared-state double-update risk, and timestamp semantic mismatch. Independent assistant primary source inspection corroborated these specific findings. Canonical 115 adapter and S7 frozen-model live inference still NO-GO; Task A was only the research investigation. **Next task is S8-0 rootless executor implementation/testing** in safe isolated worktree, with R3 firewall-actuation gate still closed. [Full S6-0 review](inspection/S6_0_ORACLE_PROVENANCE_REVIEW_2026-12-02.md).


## 2026-12-02 S8-0 delivered; S8-1 next

Codex built a deliberately fake-only namespace executor (`network_actions.py` + rootless tests) and reported 115 passing tests. Independent GitHub code review verified no real command driver can be injected; PR #2 merged into main. S8-0 is an accepted *test-only design increment*. S8-1 real kernel backend, durable journal, independent watchdog, exact namespace-fd pinning, and explicit R3 operator approval remain required before applying any rule. [S8-0 code review and next contract](inspection/S8_0_FAKE_EXECUTOR_CODE_REVIEW_2026-12-02.md). S6 and S7 remain separate science-gated workstreams.
