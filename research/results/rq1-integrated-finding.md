# RQ1 Integrated Detection and Resource Finding

- **Research Question:** RQ1
- **Status:** `CLOSED (Approved by Human Governance Decision 2026-08-17)`
- **Gate Decision:** `APPROVED_INTEGRATED_EVIDENCE_COMPLETE`
- **Detection Source:** `HN-AISS-R1-20260816-001` (`attempt_002`, approved Track A evidence, execution commit `e2657131ff97b7c16a4055fdd36f7d328b0173be`)
- **Resource Source:** `HN-AISS-R1-RES-X86-20260817-001` (`attempt_001`, approved x86 resource evidence, execution commit `3ea42d2eeb145f184f78de976a7e5b4038907671`)
- **Forensic Evidence Audit:** `AUDIT-RQ1-RES-X86-ATTEMPT-001` (`research/audits/rq1-resource-attempt-001-evidence-audit.json`, commit `47ff3b16230496f5defbe038c6c490143e7057a0`)
- **Gate Closure Record:** `RQ1-GATE-CLOSURE-20260817` (`research/gates/rq1-gate-closure.json`)


---

## 1. Exact Governed Research Question

> **"How do retained lightweight anomaly-detector families compare empirically in detection behavior and resource cost under a reproducible home-IoT dataset, feature, split, and constrained-edge contract?"**

---

## 2. Authoritative Evidence Chain

### 2.1 Detection Findings (`HN-AISS-R1-20260816-001 / attempt_002`)
* Evaluated across 9 commercial home-IoT devices (N-BaIoT dataset, benign validation partition $N=111,183$, test evaluation on retained attack splits).
* Primary operating threshold rule: Upper $q=0.01$ quantile on benign validation scores ($\tau_{0.01}$).
* Governed Detection Results:
  * **Autoencoder (AE):** Macro-F1 = **$0.816423 \pm 0.010233$**, Macro-FPR = **$0.0097$**
  * **OR Ensemble (`IF | AE`):** Macro-F1 = **$0.816374 \pm 0.010233$**, Macro-FPR = **$0.0162$**
  * **AND Ensemble (`IF & AE`):** Macro-F1 = **$0.283247 \pm 0.000000$**, Macro-FPR = **$0.0023$**
  * **Isolation Forest (IF):** Macro-F1 = **$0.283235 \pm 0.000000$**, Macro-FPR = **$0.0088$**

### 2.2 Resource Findings (`HN-AISS-R1-RES-X86-20260817-001 / attempt_001`)
* Evaluated under strict single-threaded CPU execution on the governed development host (`AMD Ryzen 5 5600H`, Linux kernel `7.1.8-arch1-3`, Python `3.14.7`, PyTorch CPU single-thread).
* 1,125,000 timing observations across 9 devices, 5 AE seeds (`42, 1337, 2026, 7, 99`), 5 batch sizes (`1, 16, 64, 256, 1024`), and 5 replicates.
* Raw Telemetry SHA-256: `b802a84bf02c1fbe8b3f8114502c1f3bb972a205bde4031c75c0815815db568f`
* Summary SHA-256: `8b27bcd3e5fb375de10a4a52278792a2e4e961fbede5d81ab8984cade8ba74a8`
* Final test partition rows accessed: **`0`** (`final_test_access_prohibited: true`).

---

## 3. Integrated Detection and Resource Multi-Objective Analysis

The integrated evaluation analyzes four detection decision policies (`AE`, `IF`, `OR`, `AND`) across three distinct computational execution paths:
1. **`AE_ONLY` Path** (`Preprocess + AE`): Feature scaling and PyTorch Autoencoder forward pass.
2. **`IF_ONLY` Path** (`Preprocess + IF`): Feature scaling and Scikit-Learn Isolation Forest decision tree traversal.
3. **`COMBINED_IF_AE` Path** (`Preprocess + IF + AE + Decision`): Feature scaling, sequential execution of both detectors, and boolean reduction (shared computational path for both `OR` and `AND` policies).

### Comprehensive Multi-Objective Comparison (Batch Size $B=1$)

| Policy | Computational Path | Macro-F1 ($q=0.01$) $\uparrow$ | Macro-FPR ($q=0.01$) $\downarrow$ | Pipeline Latency ($\mu$s) $\downarrow$ | Per-Vector Latency ($\mu$s) $\downarrow$ | Pipeline Throughput (vec/s) $\uparrow$ | Pareto Frontier Status |
|---|---|---|---|---|---|---|---|
| **`AE`** | `AE_ONLY` | **$0.816423 \pm 0.0102$** | **$0.0097$** | **$1,451.79 \pm 157.66$** | **$1,451.79$** | **$703.64 \pm 73.91$** | **Non-Dominated (Strictly Dominates OR)** |
| **`OR`** | `COMBINED_IF_AE` | **$0.816374 \pm 0.0102$** | **$0.0162$** | **$15,846.50 \pm 419.36$** | **$15,846.50$** | **$63.34 \pm 1.61$** | **Dominated by AE** |
| **`IF`** | `IF_ONLY` | **$0.283235 \pm 0.0000$** | **$0.0088$** | **$15,364.41 \pm 360.50$** | **$15,364.41$** | **$65.31 \pm 1.52$** | **Non-Dominated (Trade-off: Lower FPR, Lower F1, High Latency)** |
| **`AND`** | `COMBINED_IF_AE` | **$0.283247 \pm 0.0000$** | **$0.0023$** | **$15,846.50 \pm 419.36$** | **$15,846.50$** | **$63.34 \pm 1.61$** | **Non-Dominated (Trade-off: Lowest FPR, Lower F1, High Latency)** |

---

## 4. Algorithmic Pareto Dominance Analysis

Evaluated under the explicit 4-objective coordinate vector:
$$\mathbf{O} = (\text{Macro-F1} \uparrow, \text{FPR} \downarrow, \text{Latency} \downarrow, \text{Throughput} \uparrow)$$

A policy $A$ strictly dominates policy $B$ ($A \succ B$) if and only if $A$ is no worse than $B$ on all 4 coordinates and strictly better on at least one coordinate.

### 4.1 Strict Dominance of Autoencoder (AE) over OR Ensemble
* **Macro-F1:** `AE` observed mean is $0.816423$ vs $0.816374$ for `OR` ($\Delta = +0.000049$).
* **FPR:** `AE` achieves **$0.0097$** vs **$0.0162$** for `OR` ($40.1\%$ lower false alarm rate for AE).
* **Pipeline Latency ($B=1$):** `AE` executes in **$1.45$ ms** ($1,451.79\ \mu$s) vs **$15.85$ ms** ($15,846.50\ \mu$s) for `OR` ($10.9\times$ lower latency).
* **Pipeline Throughput ($B=1$):** `AE` achieves **$703.64$ vec/s** vs **$63.34$ vec/s** for `OR` ($11.1\times$ higher throughput).
* **Result:** **`AE` strictly dominates `OR`** across every evaluated batch size ($B \in \{1, 16, 64, 256, 1024\}$).

### 4.2 Non-Dominated Trade-Off Configurations
1. **`AE` vs. `AND`**:
   * `AND` exhibits a lower false positive rate ($0.0023$ vs $0.0097$).
   * Because `AND` is strictly superior on the FPR coordinate, **`AE` does not dominate `AND`**.
   * `AND` remains on the mathematical Pareto frontier as an ultra-low false-alarm trade-off, though it exhibits substantially lower Macro-F1 ($0.2832$) and $10.9\times$ higher latency.
2. **`AE` vs. `IF`**:
   * `IF` exhibits a marginally lower false positive rate ($0.0088$ vs $0.0097$).
   * Because `IF` is strictly superior on the FPR coordinate, **`AE` does not dominate `IF`**.
   * `IF` remains on the mathematical Pareto frontier, though it incurs a severe Macro-F1 deficit ($0.2832$) and $10.6\times$ higher latency.
3. **Pareto Frontier Summary**:
   * **Non-Dominated Pareto Set:** $\{\text{AE}, \text{IF}, \text{AND}\}$
   * **Dominated Set:** $\{\text{OR}\}$ (dominated by $\text{AE}$)

---

## 5. Resolution of Governed Hypothesis H1

* **Exact Governed Hypothesis H1:**
  > *"The combined anomaly ensemble will produce a better detection / false-positive trade-off than either Isolation Forest or Autoencoder alone."*

* **Empirical Resolution:**
  * At primary operating threshold $q=0.01$:
    * The `OR` ensemble produced no observed improvement in primary Macro-F1 over Autoencoder alone (mean Macro-F1 was $0.000049$ lower than AE) and exhibited an increased false positive rate ($0.0162$ vs. $0.0097$).
    * The `AND` ensemble reduced false positive rate ($0.0023$), but severely degraded Macro-F1 ($0.2832$).
    * The combined execution path incurred an $\approx 11\times$ computational latency penalty relative to standalone Autoencoder.
  * **Hypothesis Outcome:** **`H1 = NOT_SUPPORTED`**.

---

## 6. Batch-Size Scaling & Throughput Dynamics

Consistent per-observation throughput aggregation across batch sizes $B \in \{1, 16, 64, 256, 1024\}$:

```
Batch Size (B)    AE-Only Latency    Combined Latency    AE-Only Throughput    Combined Throughput
--------------------------------------------------------------------------------------------------
B = 1                 1.45 ms            15.85 ms          703.64 vec/s            63.34 vec/s
B = 16                1.55 ms            15.48 ms       10,538.05 vec/s         1,037.16 vec/s
B = 64                1.67 ms            15.95 ms       38,924.46 vec/s         4,024.16 vec/s
B = 256               2.13 ms            17.69 ms      121,813.70 vec/s        14,511.79 vec/s
B = 1024              3.85 ms            22.94 ms      267,547.73 vec/s        44,746.65 vec/s
```

* Under batching, Autoencoder vectorization amortizes fixed overhead, scaling AE-only throughput from $703.64$ vec/s ($B=1$) to $267,547.73$ vec/s ($B=1024$).

---

## 7. Platform Qualifications & Limitations

1. **Host Execution Boundary:** Resource metrics reflect the governed single-threaded x86_64 CPU development environment (`AMD Ryzen 5 5600H`).
2. **Transferability Limitation:** Per `AMENDMENT-RQ1-RES-PLATFORM-20260816-001`, resource speedups and absolute execution latencies have **`UNKNOWN`** quantitative transferability to physical ARM64 NVIDIA Jetson Nano hardware.
3. **Execution Context:** Resource observations were gathered under a `powersave` CPU governor, initial load average of $4.09$, battery discharging, initial thermal state of $62.0^\circ$C, over a duration of $5.88$ hours.

---

## 8. Authoritative Answer to Governed RQ1

Under the governed home-IoT dataset (N-BaIoT), 115-feature standard extraction, benign validation calibration split, and single-threaded CPU execution environment:

1. **Detection Behavior:** Retained Autoencoders provide substantially higher observed anomaly detection accuracy ($\text{Macro-F1} = 0.8164 \pm 0.0102$, $\text{FPR} = 0.0097$) than Isolation Forests ($\text{Macro-F1} = 0.2832$, $\text{FPR} = 0.0088$). At the frozen $q=0.01$ operating threshold, Isolation Forest exhibited low thresholded recall across multiple attack partitions, constraining its Macro-F1.
2. **Resource Cost:** Autoencoder inference is substantially faster and more computationally efficient than Isolation Forest ($0.47$ ms vs. $14.38$ ms at $B=1$; $1.45$ ms vs. $15.36$ ms end-to-end pipeline latency).
3. **Multi-Objective Trade-Off:** The `OR` ensemble combination is strictly dominated by standalone Autoencoder across accuracy, false positive rate, latency, and throughput. `IF` and `AND` maintain non-dominated trade-off positions solely due to lower false positive rates ($0.0088$ and $0.0023$), but at the cost of losing over $53$ percentage points in Macro-F1 and incurring substantial computational latency.
4. **Architectural Balance:** Under the evaluated x86_64 CPU-only environment, the standalone Autoencoder provided the strongest observed balance of the primary Macro-F1 endpoint and computational cost.

---

## 9. Paper-Claim-Safe Summary

* *"Under the evaluated single-threaded x86_64 CPU benchmark environment, lightweight Autoencoders achieved substantially higher observed Macro-F1 ($0.8164$) than Isolation Forests ($0.2832$) while requiring less than one-tenth of the online pipeline latency ($1.45$ ms vs. $15.36$ ms at batch size 1)."*
* *"The OR ensemble combination produced no observed improvement in primary Macro-F1 over Autoencoder alone and was strictly dominated in multi-objective evaluation by standalone Autoencoder, failing to support Hypothesis H1."*

---

## 10. Approved Governance Gate Decision

```
RQ1_STATUS = CLOSED
RQ1_GATE_DECISION = APPROVED_INTEGRATED_EVIDENCE_COMPLETE
HUMAN_DECISION_DATE = 2026-08-17
GATE_CLOSURE_RECORD = research/gates/rq1-gate-closure.json
```
