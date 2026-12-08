# HomeNet-AiSS — Capstone status report

**As of:** 2026-11-29  
**Baseline checked:** origin/main commit c1b7e7946edbace20c99705935edbeec8de37486  
**Purpose:** Status prior to any laptop-network testbed implementation. This report summarizes *recorded repository evidence*; no new experiments or hardware tests were performed for this scope change.

## Executive summary

**The offline engineering demonstration is accepted. The live autonomous network-defence pipeline is not yet validated.** The project owner reports the available Jetson Nano is faulty and has removed physical Nano deployment from the active execution scope. A single Linux x86_64 laptop, initially with isolated virtual networking, is the required future test host. New x86 measurements must be labeled accordingly; no hardware-equivalence or Jetson claims follow.

## Verified engineering evidence (previous accepted sprint)

- DRY_RUN_CORE_ACCEPTED under FINAL_CAPSTONE_READINESS.md.
- Frozen Danmini benign IF/AE inference, policy evaluation, six correlated successful stage records, simulated action receipts, durable labeled hypothetical policy scenarios, failure records, SQLite recovery, FastAPI/dashboard and panel launcher.
- Isolated checkout regression: **281 passed**, with the documented three research-host/governed exclusions. Final targeted regression: **83 passed**. Do not add these as 364 distinct tests; scope/overlap was not evaluated.
- Chromium browser acceptance on desktop, tablet and mobile; **15 saved screenshots** with metadata and hashes. Non-editable wheel, preflight and HTTP smoke passed.
- PCAP metadata replay is implemented and tested, but is **not** an inferred 115-feature stream or a verified controlled-live capture session.
- These are recorded engineering-verification outcomes, not freshly rerun results or new publication evidence.

## Readiness matrix

| Capability | Current status | What is needed next |
|---|---|---|
| Offline replay + IF/AE + contextual policy + dashboard | **ACCEPTED** | Preserve as a reliable panel fallback |
| Correlated event/failure/simulated-action persistence | **ACCEPTED WITH OFFLINE SCOPE** | Extend only after a new contract is reviewed |
| PCAP-to-metadata replay | **IMPLEMENTED / OFFLINE** | Verify equivalence against newly captured isolated-lab PCAP |
| Live B5 capture | **PRIOR ENGINEERING ACCEPTANCE; NOT REVALIDATED IN LAB** | Build isolated single-laptop topology and validate safely |
| Synthetic OOD anomaly demonstration | **NOT AUTHORIZED** | Separate human research review and honest execution |
| Full packet-to-frozen 115-feature adapter | **B6-B2 NOT AUTHORIZED** | Resolve/bound extractor semantic uncertainties and approve oracle strategy |
| Real live packet-to-detector-to-dashboard chain | **NOT IMPLEMENTED/VERIFIED** | Requires B6-B2 validation and integration |
| Actual packet blocking / rate limiting | **NOT AUTHORIZED/TESTED** | Separate lab-only safety gate; keep simulation by default |
| Honeypot/adaptation RQ3 | **DEFERRED** | Do not imply automatic adaptation |
| Physical Jetson Nano | **REMOVED FROM ACTIVE TEST PLAN — USER-REPORTED HARDWARE FAILURE** | No Nano measurement or claim |
| Laptop x86 performance | **RQ4 PRIOR X86 ENVELOPE FROZEN** | New end-to-end laptop results are a distinct future evaluation |

## Frozen scientific state and impact

- Phase 0 research lock complete; RQ1/RQ2/RQ4 closed with frozen evidence, RQ3 deferred.
- RQ1: governed ensemble superiority hypothesis NOT SUPPORTED; avoid claiming ensemble wins.
- RQ2: contextual detector-consensus P2 improved the governed unnecessary-containment measure versus P1 within the controlled offline setting; do not claim live containment equivalence.
- RQ4: existing characterized x86 operating envelope is frozen and does not establish physical Jetson performance or final laptop live throughput.
- The old architecture/proposal expected Nano-class constrained deployment. The x86-only decision materially narrows hardware generalizability and may require a formal methodology amendment before publication claims. No RQ wording, thresholds or frozen results were altered.

## Current blockers and risks

1. **Model-input validity (critical):** B6-A is only partially compatible; H family, historical radius, std/var, and 100-vs-115 reference semantics remain unresolved. B6-B1's 674 primitive comparisons are not complete packet-vector equivalence.
2. **Network topology (high):** Single-laptop namespace/virtual bridge isolation must be proven, not presumed; no physical-interface forwarding, ARP spoofing or unapproved privileged network mutations.
3. **Demo interpretation (high):** Policy-only hypothetical outcomes and simulated responses must never look like detected live attacks or applied firewall rules.
4. **Artifact and provenance integrity (high):** Preserve trusted frozen models and test splits; isolate new PCAPs, run logs and derived metrics from historical results.
5. **Hardware scope (documented):** Nano unavailable per project owner; report limitation honestly.

## Immediate action

**S0: scope/roadmap/status documentation only.** Then begin **S1: non-destructive host inventory and offline preflight**, with an explanation of expected results and rollback before any Linux networking changes. No testing or network modification is authorized by this documentation update.

See LAPTOP_ONLY_CONTROLLED_TESTBED_ROADMAP.md for the stage-by-stage gates, HARDWARE_SCOPE_CHANGE_2026-11-29.md for the scoped methodological impact, and FINAL_CAPSTONE_READINESS.md for the accepted offline evidence.
