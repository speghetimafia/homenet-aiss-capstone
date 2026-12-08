# HomeNet-AiSS — RQ4 Research Extension Positioning Document

**Document ID:** `POS-RQ4-EXTENSION-20260818-001`  
**Status:** `GOVERNED_RESEARCH_EXTENSION_POSITION`  
**Governance Scope:** `RQ4_ISOLATED_EXTENSION`  
**Date:** 2026-08-18  

---

## 1. Executive Summary & Opening Purpose

The HomeNet-AiSS program has formally closed the core detection and decision research questions under strict scientific governance:
- **RQ1:** `CLOSED` — Hypothesis $H_1$ `NOT_SUPPORTED`. Under the governed descriptive evaluation of lightweight detector families on the frozen dataset, feature, and split contract, Autoencoder showed the strongest observed detection/FPR balance at the primary operating point ($q=.01$: AE Macro-F1 $0.816423 \pm 0.010233$, TPR $0.7207$, FPR $0.0097$; IF Macro-F1 $0.283235$, TPR $0.2028$, FPR $0.0088$). The OR ensemble did not improve Macro-F1 and increased FPR ($0.0162$). Standalone detector inference throughput and whole-process memory on x86_64 were characterized.
- **RQ2:** `CLOSED` — Hypothesis $H_2$ `SUPPORTED` under governed controlled offline evaluation. Consensus-gated policy $P_2$ significantly reduced unnecessary benign containment relative to static contextual policy $P_1$ ($\Delta \text{UCR} = -0.003217 \pm 0.000038$, matched-null $p = 0.00050$, Benign $\Delta \text{ACS} = -0.006434 \pm 0.000076$). The observed attack-containment-rate difference was zero in this experiment ($\Delta \text{ACR} = 0.0 \pm 0.0$, Attack $\Delta \text{ACS} = 0.0 \pm 0.0$); this was not tested as a non-inferiority or equivalence hypothesis.
- **ARM64 Portability:** `COMPLETE` — Evaluated on tested fixture with bit-exact detector output parity (`PASS_A_BIT_EXACT_ON_TESTED_FIXTURE`).
- **Engineering Capstone (Phases B1, B2, B3):** `ACCEPTED` — Integrated demonstration runtime (`homenet_aiss.demo`), Application Service & SQLite persistence (`homenet_aiss.service`), and Web Operations Console (`static/index.html`) are implemented, tested, and verified under `SIMULATED_OFFLINE` action mode.

With the integrated decision pipeline fully instantiated and verified in code, **RQ4 (Integrated Systems Operating Envelope)** is formally opened as an **isolated research extension** to characterize the throughput, latency, queueing, CPU, memory, and input-record loss envelope of the integrated pipeline under reproducible increasing workloads.

---

## 2. Scientific Isolation from RQ1 and RQ2

RQ4 is governed under the `RQ4_ISOLATED_EXTENSION` invariant:
1. **RQ1 and RQ2 Evidence is Frozen and Immutable:** Existing dataset splits, model weights, anomaly thresholds, policy definitions ($P_0, P_1, P_2$), and scientific findings are permanent inputs to RQ4 and cannot be altered.
2. **Distinct Research Objectives:**
   - RQ1 evaluated statistical detector quality (Macro-F1, TPR, FPR) and standalone detector inference times.
   - RQ2 evaluated decision policy unnecessary containment reduction and operational accuracy under consensus gating.
   - RQ4 evaluates systems runtime dynamics, queuing behavior, resource consumption, and saturation points of the integrated multi-stage pipeline.
3. **Independent Scientific Validity:**
   - An RQ4 systems bottleneck or failure does *not* invalidate or weaken RQ1/RQ2 findings.
   - RQ4 throughput or latency success does *not* upgrade RQ1/RQ2 statistical or security claims.
4. **No Threshold or Policy Tuning:** Detector thresholds ($\tau_{\text{IF}}, \tau_{\text{AE}}$) and policy matrices cannot be adjusted to optimize throughput or latency metrics during RQ4.

---

## 3. Role of Prior Systems Evidence

Existing resource measurements in the repository (from `research/manuscript-evidence/evidence-registry.json`):
- `HN-AISS-R1-RES-X86-20260817-001 / attempt_001` (Single-threaded AMD Ryzen 5 5600H x86_64 host):
  - Batch-size 1 throughput: IF $65.3127\text{ rows/s}$, AE $703.6431\text{ rows/s}$, Combined $63.3378\text{ rows/s}$.
  - Batch-size 1024 throughput: IF $48554.3894\text{ rows/s}$, AE $267547.7323\text{ rows/s}$, Combined $44746.6467\text{ rows/s}$.
  - Batch-size 1 latency: IF $15364.41\ \mu\text{s}$, AE $1451.79\ \mu\text{s}$, Combined $15846.50\ \mu\text{s}$.
  - Whole-process RSS: $1222.4 \pm 10.2\text{ MB}$.
- `HN-AISS-R2-20260817-001 / attempt_005`:
  - Policy execution mean latency: $P_0 = 335.9192\text{ ns}$, $P_1 = 641.51076\text{ ns}$, $P_2 = 721.60112\text{ ns}$.
  - $P_2 - P_1$ mean difference: $80.09036\text{ ns}$ (median difference: $119.0\text{ ns}$).
- `HN-AISS-PORT-ARM64-20260817-001 / attempt_001`:
  - ARM64 userspace deterministic execution on 100-row fixture ($100.0\%$ match rate).

**Usage Boundaries:**
- These prior records are classified as **`PRIOR_SYSTEMS_EVIDENCE`**.
- They serve exclusively as engineering references for workload calibration, load-point pre-registration, and bottleneck hypothesis formation.
- They **cannot** be directly re-labeled or submitted as primary RQ4 benchmark evidence.
- Existing experiment IDs and evidence files remain unchanged.

---

## 4. Platform Classification & Hardware Reality

Platform availability is explicitly classified according to repository reality:

* **Current Deployment Environment:** **`PLATFORM_C: X86_ONLY_AVAILABLE`**
  - Host: AMD Ryzen 5 5600H (6 physical cores, 12 threads), 14 GiB RAM, Linux 7.1.8 x86_64.
  - Python 3.14.7, PyTorch 2.6.0+cpu, scikit-learn 1.6.1.
* **Physical NVIDIA Jetson Nano:** **`DEFERRED_HARDWARE_UNAVAILABLE`**
  - Physical Jetson hardware was unavailable during the research execution window.
* **Governance Invariant on Platform Claims:**
  - If RQ4 is executed on x86_64, the results **must not** be described as "Jetson", "JetPack", "L4T", or "embedded edge benchmark".
  - The evaluation is strictly scoped and reported as an *integrated systems operating envelope on the verified host platform*.

---

## 5. Permitted vs. Prohibited Claims for RQ4

| Claim Category | Prohibited Language | Permitted / Defensible Language |
|---|---|---|
| **Performance** | "Real-time", "Zero-overhead", "Ultra-fast" | "At load point $C_i$, measured p99 core latency was $X\text{ ms}$ (median $Y\text{ ms}$)." |
| **Capacity** | "Scalable to enterprise networks", "Lossless at wire rate" | "The tested single-worker pipeline sustained $R\text{ records/sec}$ before input queue saturation occurred." |
| **Memory** | "Detector uses only 20MB RAM" | "Whole-process RSS was $M\text{ MB}$ under sustained workload." |
| **Platform** | "Edge-ready for IoT routers", "Jetson-validated" | "Evaluated under controlled single-threaded CPU execution on Linux x86_64 host." |
| **Loss** | "Zero packet loss" | "Zero input-record drops observed below load point $C_k$; queue-drop rate reached $D\%$ under overload." |

---

## 6. Manuscript Evidence Integration

- **No Manuscript Changes During Setup:** `evidence-registry.json`, `claim-registry.json`, table registries, and figure registries remain unmodified during the contract and governance phase.
- **Eventual Integration:** If and when RQ4 primary benchmarks are executed, audited, and accepted under a frozen contract, a dedicated manuscript evidence update will add the systems envelope results into the experimental evaluation section without modifying prior frozen RQ1/RQ2 records.

---

## 7. Deferred Research Elements

* **RQ3 (Online Model Adaptation & Deception Detection):** Remains formally **`DEFERRED`** under the Phase 00 charter. No online model updating, weight adaptation, or synthetic deception experiments are permitted.
* **Live Kernel Actuation (iptables/tc):** Remains **`DEFERRED`**. Action mode remains strictly `SIMULATED_OFFLINE`.
