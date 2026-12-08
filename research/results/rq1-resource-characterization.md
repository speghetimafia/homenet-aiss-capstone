# RQ1 Development Host Resource Characterization Report

- **Experiment ID:** `HN-AISS-R1-RES-X86-20260817-001`
- **Attempt ID:** `attempt_001`
- **Execution Git Commit:** `3ea42d2eeb145f184f78de976a7e5b4038907671`
- **Evidence Audit Commit:** `47ff3b16230496f5defbe038c6c490143e7057a0`
- **Raw Telemetry SHA-256:** `b802a84bf02c1fbe8b3f8114502c1f3bb972a205bde4031c75c0815815db568f`
- **Stored Summary SHA-256:** `8b27bcd3e5fb375de10a4a52278792a2e4e961fbede5d81ab8984cade8ba74a8`
- **Audit Record SHA-256:** `3c18b7b5e4a33be92e5678a0f60c33ac4d4feab87133fda4a62d1046e594d991`
- **Evidence Classification:** `RQ1_X86_RESOURCE_ATTEMPT_001_VALID_PUBLICATION_GRADE_EVIDENCE`

---

## 1. Experimental Scope & Governance Boundary

This report presents the empirical resource characterization of the retained lightweight anomaly-detector families under the governed single-threaded development host environment.

> [!IMPORTANT]
> **Platform Scope Qualification:** All measured latencies, memory figures, and throughput values characterize the evaluated development host environment (`x86_64`, `AMD Ryzen 5 5600H`, Linux kernel `7.1.8-arch1-3`, Python `3.14.7`, PyTorch CPU single-thread). Under `AMENDMENT-RQ1-RES-PLATFORM-20260816-001`, computational resource transferability from x86_64 to physical ARM64 NVIDIA Jetson Nano hardware is **`UNKNOWN`**. No Jetson-specific performance claims are made.

---

## 2. Experimental Hierarchy & Aggregation Methodology

### 2.1 Experimental Matrix
The benchmark gathered **1,125,000 timing observations** across an exhaustive Cartesian grid:
* **9 Commercial Home-IoT Devices:** `Danmini_Doorbell`, `Ecobee_Thermostat`, `Ennio_Doorbell`, `Philips_B120N10_Baby_Monitor`, `Provision_PT_737E_Security_Camera`, `Provision_PT_838_Security_Camera`, `Samsung_SNH_1011_N_Webcam`, `SimpleHome_XCS7_1002_WHT_Security_Camera`, `SimpleHome_XCS7_1003_WHT_Security_Camera`.
* **5 Retained Autoencoder Seeds:** `42`, `1337`, `2026`, `7`, `99` (all seeds independently evaluated without selection or pruning).
* **5 Batch Sizes ($B$):** `1`, `16`, `64`, `256`, `1,024` vectors.
* **5 Replicates:** `0`, `1`, `2`, `3`, `4`.
* **1,000 Measurements** per configuration (following 100 warm-up iterations).

### 2.2 Hierarchical Aggregation Rule & $\pm$ Semantics
The aggregation follows a strict 3-tier hierarchy:
1. **Tier 1 (Configuration Mean):** For each `(device, seed, batch_size, replicate)`, timing observations and per-observation throughputs ($B / (T_{\text{obs}} / 10^6)$) are averaged across the 1,000 measurements.
2. **Tier 2 (Replicate Mean):** The replicate means are averaged across the 5 replicates to produce a single stable metric per `(device, seed, batch_size)`.
3. **Tier 3 (Macro Summary):** Summary statistics (mean and sample standard deviation) are computed across the resulting 45 `(device, seed)` evaluation configurations for each batch size.
* **Semantics of $\pm$ Values:** The reported standard deviations represent sample dispersion across the 45 device $\times$ seed evaluations, preserving true cross-device and cross-seed variation.

### 2.3 Evaluated Computational Components
* **`PREPROCESS`**: StandardScaler transformation over 115 features.
* **`IF` (Isolation Forest)**: Path length tree traversal with `n_jobs=1`.
* **`AE` (Autoencoder)**: PyTorch forward pass, MSE reconstruction error, and CPU synchronization.
* **`DECISION`**: Threshold comparison and boolean reduction.
* **`IF_ONLY Pipeline`**: `PREPROCESS + IF`.
* **`AE_ONLY Pipeline`**: `PREPROCESS + AE`.
* **`COMBINED Pipeline`**: `PREPROCESS + IF + AE + DECISION` (the shared execution path for both `OR` and `AND` detection policies).

---

## 3. Macro Resource Summary Across Batch Sizes

The table below summarizes macro-averaged component latencies, derived per-vector pipeline latencies, and consistently aggregated throughput values (from [`research/results/rq1-resource-summary.csv`](file:///home/user/Documents/homenet-aiss/research/results/rq1-resource-summary.csv)):

| Batch Size ($B$) | Preprocess ($\mu$s) | IF Inference ($\mu$s) | AE Inference ($\mu$s) | AE-Only Pipeline ($\mu$s) | IF-Only Pipeline ($\mu$s) | Combined Pipeline ($\mu$s) | AE-Only Throughput (vec/s) | Combined Throughput (vec/s) |
|---|---|---|---|---|---|---|---|---|
| **$B = 1$** | $985.02 \pm 86.09$ | $14,379.39 \pm 293.06$ | $466.77 \pm 71.82$ | $1,451.79 \pm 157.66$ | $15,364.41 \pm 360.50$ | $15,846.50 \pm 419.36$ | $703.64 \pm 73.91$ | $63.34 \pm 1.61$ |
| **$B = 16$** | $1,026.05 \pm 85.92$ | $13,912.74 \pm 283.18$ | $522.04 \pm 73.60$ | $1,548.10 \pm 159.23$ | $14,938.79 \pm 352.31$ | $15,476.75 \pm 414.00$ | $10,538.05 \pm 1,029.07$ | $1,037.16 \pm 26.93$ |
| **$B = 64$** | $1,084.77 \pm 86.45$ | $14,262.85 \pm 260.70$ | $587.51 \pm 73.39$ | $1,672.27 \pm 159.51$ | $15,347.62 \pm 330.95$ | $15,951.28 \pm 393.47$ | $38,924.46 \pm 3,463.38$ | $4,024.16 \pm 95.52$ |
| **$B = 256$** | $1,291.55 \pm 84.93$ | $15,545.63 \pm 277.95$ | $838.25 \pm 73.44$ | $2,129.80 \pm 157.29$ | $16,837.18 \pm 340.46$ | $17,692.24 \pm 403.37$ | $121,813.70 \pm 8,634.33$ | $14,511.79 \pm 323.77$ |
| **$B = 1024$** | $2,069.66 \pm 98.73$ | $19,076.21 \pm 522.17$ | $1,776.89 \pm 64.94$ | $3,846.56 \pm 163.10$ | $21,145.88 \pm 566.96$ | $22,942.20 \pm 607.44$ | $267,547.73 \pm 10,691.07$ | $44,746.65 \pm 1,158.19$ |

---

## 4. Key Component Findings

1. **Isolation Forest Tree Traversal Overhead:**
   * Single-threaded evaluation of 100 decision trees over 115 features required **$14.38$ ms** at $B=1$, representing **$90.7\%$** of total combined pipeline latency.
2. **Autoencoder Execution Efficiency:**
   * Autoencoder PyTorch inference required **$0.47$ ms** ($466.77\ \mu$s) at $B=1$, executing **$30.8\times$ faster** than Isolation Forest inference alone.
   * Under batching ($B=1024$), Autoencoder vector amortization reduced per-vector inference latency to **$1.74\ \mu$s**, yielding an AE-only throughput of **$267,547.7$ vectors/sec**.
3. **Pipeline Comparison:**
   * At online batch size $B=1$, the standalone AE-only pipeline ($1.45$ ms) is **$10.6\times$ faster** than the IF-only pipeline ($15.36$ ms) and **$10.9\times$ faster** than the full combined pipeline ($15.85$ ms).

---

## 5. System Context, Memory & CPU Telemetry

1. **Process-Level Pipeline RSS (`PROCESS_LEVEL_PIPELINE_RSS`):**
   * Instantaneous resident memory averaged **$1,222.4 \pm 10.2$ MB** across the macro evaluations. This reflects the whole-process memory footprint of the benchmark runner (Python runtime, PyTorch backend, Scikit-Learn structures, and observation storage), not isolated per-detector memory.
2. **CPU Telemetry:**
   * Process execution strictly adhered to `CPU_ONLY_SINGLE_THREAD` (`torch_intraop=1`, `torch_interop=1`, BLAS/OpenMP threadpool limits=1).
   * Process CPU utilization averaged ~98.8% on a single active core.
3. **Recorded System Limitations:**
   * CPU Governor: `powersave`
   * Initial host load average: `4.09, 3.58, 3.25`
   * Initial thermal state: `62.0°C`
   * Benchmark duration: `21,196.81 seconds` (~$5.88$ hours)
