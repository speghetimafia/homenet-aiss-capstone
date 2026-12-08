# HomeNet-AiSS Remaining Build and Validation Gap Audit

**Audit ID:** `AUDIT-REMAINING-BUILD-AND-VALIDATION-20260818`  
**Date:** `2026-08-18`  
**Governing Gate Record:** [`research/gates/research-scope-completion-decision.json`](file:///home/user/Documents/homenet-aiss/research/gates/research-scope-completion-decision.json)  
**Status:** `AUDIT_COMPLETE_AWAITING_HUMAN_DIRECTION`

---

## 1. Executive Summary

This audit establishes a rigorous boundary between:
1. **The Scientific Research Program (RQ1 & RQ2):** Formally complete, validated, and frozen under `RESEARCH_SCOPE_COMPLETE_WITH_DECLARED_DEFERRALS`.
2. **The Capstone / Product Engineering Build:** Partially implemented in offline replay and evaluation modes; real-time live network integration, GUI/dashboard, and physical hardware deployment remain incomplete or deferred.

No new research experimentation is authorized. Any addition of product engineering capabilities must not alter or invalidate frozen RQ1/RQ2 scientific evidence.

---

## 2. System Capability Gap Matrix

| System Capability | Classification | Implemented Location | Capstone Demo Need | Required for RQ1/RQ2? | Alters Frozen Science? | Requires New Experiment? |
|---|---|---|---|---|---|---|
| **Traffic Preprocessing & Imputation** | `IMPLEMENTED_AND_TESTED` | `src/homenet_aiss/data/preprocessing.py` | Required | Yes (Frozen) | No | No |
| **Dataset & Split Management** | `IMPLEMENTED_AND_TESTED` | `src/homenet_aiss/data/split_manager.py` | Required | Yes (Frozen) | No | No |
| **Isolation Forest Model** | `IMPLEMENTED_AND_TESTED` | `src/homenet_aiss/models/isolation_forest.py` | Required | Yes (Frozen) | No | No |
| **Autoencoder Model** | `IMPLEMENTED_AND_TESTED` | `src/homenet_aiss/models/autoencoder.py` | Required | Yes (Frozen) | No | No |
| **Detector Consensus Computation** | `IMPLEMENTED_AND_TESTED` | `src/homenet_aiss/evaluation/consensus.py` | Required | Yes (Frozen) | No | No |
| **Contextual Policy Engine (P0, P1, P2)** | `IMPLEMENTED_AND_TESTED` | `src/homenet_aiss/policies/evaluator.py` | Required | Yes (Frozen) | No | No |
| **Offline Evaluation & Metrics Ledger** | `IMPLEMENTED_AND_TESTED` | `src/homenet_aiss/ledger/rq2_runner.py` | Required | Yes (Frozen) | No | No |
| **CPU Resource Profiling** | `IMPLEMENTED_AND_TESTED` | `src/homenet_aiss/benchmarking/` | Required | Yes (Frozen) | No | No |
| **ARM64 Userspace Portability Harness**| `IMPLEMENTED_AND_TESTED` | `src/homenet_aiss/portability/` | Required | Yes (Frozen) | No | No |
| **Configuration & Contract Loader** | `IMPLEMENTED_AND_TESTED` | `src/homenet_aiss/core/contract_loader.py`| Required | Yes (Frozen) | No | No |
| **Evidence Ledger & Manifest Verification**| `IMPLEMENTED_AND_TESTED`| `src/homenet_aiss/core/provenance.py` | Required | Yes (Frozen) | No | No |
| **Action Simulation (MONITOR/RATE/BLOCK)**| `EXPERIMENT_ONLY` | `src/homenet_aiss/policies/actions.py` | Required | Yes (Frozen) | No | No |
| **Live Packet Capture (libpcap/scapy)** | `NOT_IMPLEMENTED` | N/A | Optional (Demo) | No (Offline replay) | If re-evaluated | Yes (New Gate Needed) |
| **Real-time 115-Feature Stream Extractor**| `DESIGN_ONLY` | N/A | Optional (Demo) | No | If re-evaluated | Yes |
| **Device Discovery & ARP/DHCP Fingerprint**| `DESIGN_ONLY` | N/A | Optional (Demo) | No | No | No |
| **Dynamic CVE/CVSS Risk Enrichment** | `DESIGN_ONLY` | N/A | Optional (Demo) | No | No | No |
| **Kernel Firewall Actuation (nftables/iptables)**| `NOT_IMPLEMENTED`| N/A | Optional (Demo) | No | If re-evaluated | Yes |
| **Kernel Traffic Shaping (tc/HTB)** | `NOT_IMPLEMENTED` | N/A | Optional (Demo) | No | If re-evaluated | Yes |
| **802.1Q VLAN Network Quarantine** | `DEFERRED_TO_V2` | N/A | Historical PRD | No | No | No |
| **Honeypot & Deception (Cowrie/Scapy)** | `DEFERRED_BY_RESEARCH_GOVERNANCE` | N/A | Deferred (RQ3) | No (RQ3 Deferred)| Yes | Yes (New Research Lock) |
| **Online Model Adaptation & Retraining** | `DEFERRED_BY_RESEARCH_GOVERNANCE` | N/A | Deferred (RQ3) | No (RQ3 Deferred)| Yes | Yes (New Research Lock) |
| **Event Persistence (Redis / DB)** | `NOT_IMPLEMENTED` | N/A | Optional (Demo) | No (NPZ/JSON used)| No | No |
| **REST API Backend (FastAPI)** | `NOT_IMPLEMENTED` | N/A | Optional (Demo) | No | No | No |
| **Web UI Dashboard (React/HTML)** | `NOT_IMPLEMENTED` | N/A | Optional (Demo) | No | No | No |
| **Observability / Prometheus / Grafana** | `NOT_IMPLEMENTED` | N/A | Historical PRD | No | No | No |
| **Docker / Container Deployment** | `PARTIALLY_IMPLEMENTED` | `Dockerfile.arm64` | Optional (Demo) | No | No | No |
| **Physical Jetson Nano Benchmarking** | `DEFERRED_HARDWARE_UNAVAILABLE` | N/A | Deferred | No | If benchmarked | Yes (New Protocol) |

---

## 3. Detailed Missing Capability Analysis

For each unbuilt capability:

1. **Live Packet Capture & Feature Extraction:**
   - *RQ1/RQ2 Requirement:* No. Offline contiguous N-BaIoT replay answered the RQs.
   - *Capstone Demo Requirement:* Optional/Desirable if a live demonstration is requested by evaluators.
   - *Scientific Impact:* None, provided it is treated strictly as an engineering demonstration without generating publication paper claims.

2. **Kernel Firewall & Traffic Shaping Actuation (`nftables` / `tc`):**
   - *RQ1/RQ2 Requirement:* No. Action mapping was evaluated analytically on discrete action severity weights ($0, 1, 2$).
   - *Capstone Demo Requirement:* Optional for live actuation demo.
   - *Scientific Impact:* Live actuation would require a live testbed and a newly authorized research protocol.

3. **Honeypots & Online Adaptation (RQ3):**
   - *RQ1/RQ2 Requirement:* Explicitly excluded.
   - *Governance Status:* `DEFERRED_BY_RESEARCH_GOVERNANCE`.
   - *Rule:* Must not be implemented as adaptive learning without a newly frozen Phase 0 research lock and malicious data isolation contract.

4. **Web Dashboard & REST API:**
   - *RQ1/RQ2 Requirement:* No.
   - *Capstone Demo Requirement:* Nice-to-have for live visualization; not strictly required if CLI replay inspection is used.

---

## 4. Test & Validation Gap Matrix

| Category | Current State | Coverage Target | Missing Tests / Gaps | Blocking for Paper? |
|---|---|---|---|---|
| **UNIT** | 31 contract tests, 12 pytest | 100% core logic | None for frozen core | **NO** |
| **INTEGRATION** | Replay runner verified | End-to-end pipeline | Live packet capture integration tests | **NO** |
| **SCHEMA** | Manifest & JSON validated | 100% schemas | None | **NO** |
| **REPRODUCIBILITY**| Bit-exact replay verified | 100% determinism | Multi-platform CI automation | **NO** |
| **DATA LEAKAGE** | Per-device source-order contiguous split checks | 100% train-only fit | None | **NO** |
| **MODEL LOADING** | PyTorch / scikit-learn verified | Save/load parity | Runtime ONNX model export tests | **NO** |
| **POLICY TRUTH TABLE**| Comprehensive unit tests | 100% (A, R, C) paths | None | **NO** |
| **NETWORK ACTION SAFETY**| Analytical checks | Safe boundary rules | Kernel iptables rollback / fail-open tests (if live built)| **NO** |
| **FAILURE HANDLING** | Coercion to NaN tested | Fault tolerance | Network interface drop / buffer overflow handling | **NO** |
| **RESOURCE** | 1,125,000 observations | x86 CPU profile | None for x86; Jetson deferred | **NO** |
| **ARM64** | Pass A fixture verified | Bit-exact Linux | Physical hardware tests (if hardware available) | **NO** |
| **END-TO-END OFFLINE**| Attempt_005 verified | 6,617,867 rows | None | **NO** |
| **LIVE SYSTEM** | None | Live network replay | Live gateway packet flow tests | **NO** |
| **SECURITY** | Memory safety / float checks | Input sanitation | Fuzzing on packet parsers (if live capture built) | **NO** |
| **REGRESSION** | Latency & Primary contrast | Zero drift | None | **NO** |

---

## 5. Survey & Human-Evaluation Audit

* **Audited Sources:** Capstone Proposal, PRD, `.planning/REQUIREMENTS.md`, `.planning/PROJECT.md`, `HomeNet_AiSS_Research_Roadmap_Context.md`.
* **Findings:** No questionnaire, user study, usability survey, expert panel, or stakeholder survey was ever promised, registered, or scientifically required by the research protocol.
* **Audit Outcome:** **`NO_SURVEY_REQUIRED_BY_CURRENT_RESEARCH_PROTOCOL`**
* **Governance Rule:** Do not design, distribute, or fabricate any survey data.

---

## 6. Recommended Remaining Program Roadmap

```mermaid
flowchart TD
    A["Phase A: Evidence Freeze & Reconciliation (COMPLETE)"] --> B["Phase B: Optional Capstone Live Demo CLI / Tooling"]
    A --> C["Phase C: External Literature & DOI Verification"]
    C --> D["Phase D: Springer Nature LaTeX Manuscript Assembly"]
    B -.-> E["Phase E: Live Actuation & Testbed (Optional Demo Only)"]
```

### Proposed Workstreams:

* **PHASE A (Complete):** Reconcile and freeze manuscript evidence registry and automated validators. (`CLOSED`)
* **PHASE B (Optional Engineering):** Minimal CLI live replay demonstration and lightweight packaging for capstone evaluator demonstration (without altering frozen research contracts).
* **PHASE C (Literature Readiness):** Resolve candidate records `P-0012` through `P-0033` with verified DOI metadata and format standard Springer Nature BibTeX entries.
* **PHASE D (Paper Assembly):** Assemble complete Springer Nature LaTeX manuscript from frozen manuscript evidence packs.
* **PHASE E (Deferred Future):** Physical Jetson benchmarking and online adaptive learning (RQ3), pending external hardware and new governance authorization.
