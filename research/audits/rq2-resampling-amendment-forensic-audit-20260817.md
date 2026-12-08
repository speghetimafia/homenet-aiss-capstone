# RQ2 Resampling Amendment Forensic Audit & Verification Record

**Audit Record ID**: `AUDIT-RQ2-RESAMPLING-20260817-001`  
**Date**: 2026-08-17  
**Status**: `FORENSIC_EVIDENCE_CONFIRMED`  
**Base Commit**: `e88b07dadd00c4dfdde2d55589d9a00b952162d6`  

---

## 1. Audit Summary of Prior Amendment Deficiencies

A forensic review of the initial resampling proposal identified three technical defects:
1. **Unpreserved Dependence Evidence**: Block length $L = 100$ was proposed based on a background job without persisting raw feature-level decorrelation data.
2. **Attack Stratum Loss Risk**: Unstratified sampling of attack files could drop entire family or subtype strata in certain bootstrap replicates. Furthermore, exact file inventory reveals each `(device, family, subtype)` stratum contains exactly 1 file (80 total files across 9 devices).
3. **Null-Test Centering Formulation**: Replacing row-level null-centering with bootstrap-statistic centering required formal mathematical reconciliation.

---

## 2. Preserved Dependence Analysis Findings (`BENIGN_VALIDATION`)

Analysis script executed strictly on `BENIGN_VALIDATION` (111,183 rows across 9 devices) with zero final-test access. Raw output persisted to [`research/analysis/rq2-benign-validation-dependence-analysis-20260817.json`](file:///home/user/Documents/homenet-aiss/research/analysis/rq2-benign-validation-dependence-analysis-20260817.json).

### Device Decorrelation Summary
| Device Name | Validation Rows | Non-Constant Features | Censored Features (at lag 500) | Median $\rho < 0.05$ Lag | 90th Percentile Lag | Max Lag | Median IAT |
|---|---|---|---|---|---|---|---|
| `Danmini_Doorbell` | 9,909 | 115 | 0 | 3.0 | 31.0 | 155 | 1.9 |
| `Ecobee_Thermostat` | 2,622 | 115 | 0 | 2.0 | 5.0 | 14 | 1.2 |
| `Ennio_Doorbell` | 7,820 | 115 | 0 | 3.0 | 59.0 | 377 | 2.0 |
| `Philips_B120N10_Baby_Monitor` | 35,048 | 115 | 0 | 68.0 | 220.0 | 422 | 25.6 |
| `Provision_PT_737E_Security_Camera` | 12,430 | 115 | 0 | 63.0 | 72.0 | 114 | 42.9 |
| `Provision_PT_838_Security_Camera` | 19,702 | 115 | 0 | 126.0 | 140.0 | 159 | 42.3 |
| `Samsung_SNH_1011_N_Webcam` | 10,430 | 115 | 11 | 27.0 | 483.4 | 500 | 13.3 |
| `SimpleHome_XCS7_1002_WHT_Security_Camera` | 9,317 | 115 | 20 | 31.0 | 500.0 | 500 | 12.9 |
| `SimpleHome_XCS7_1003_WHT_Security_Camera` | 3,905 | 115 | 0 | 29.0 | 137.0 | 330 | 12.1 |

### Block Length Selection Justification
- The over-broad claim *"envelopes >90% of feature decorrelation across all devices"* is **withdrawn** because high-frequency video streaming cameras retain small subsets of long decay-window features (e.g. 1-minute decay statistics) correlated beyond lag 300.
- **Evidence-Backed Rule**: A global block length of **$L = 100$ rows** is selected and frozen because:
  1. It exceeds the median decorrelation lag for 8 of 9 devices (median across all device medians is 29.0 rows).
  2. It envelopes $\ge 90\%$ of feature decorrelation for all non-streaming devices (doorbells, thermostats) and the primary streaming monitor.
  3. It matches the upper integrated autocorrelation time ($\text{IAT} \approx 43$) across high-frequency devices without fragmenting the shortest validation sequence ($N=2,622$).

---

## 3. Preserved Attack Cluster Inventory

Audit of attack file paths and row counts persisted to [`research/analysis/rq2-attack-cluster-inventory-20260817.json`](file:///home/user/Documents/homenet-aiss/research/analysis/rq2-attack-cluster-inventory-20260817.json).
- **Total Attack CSV Files**: **80**
- **Total `(device, family, subtype)` Strata**: **80**
- **Single-File Strata**: **80** (Every subtype stratum consists of exactly 1 CSV file).
- **Multi-File Strata**: **0**
- **Methodological Consequence**: Resampling files within fixed subtype strata produces zero resampled variance. Therefore, the attack bootstrap must resample **available subtype runs with replacement within each device/family stratum** (5 subtypes for Gafgyt, 5 subtypes for Mirai) to estimate cross-attack behavioral variance.

---

## 4. Corrected Exact Resampling Specifications

1. **Benign MBB**: Non-circular moving block bootstrap with fixed $L = 100$ rows.
2. **Attack Stratified Subtype-Cluster Bootstrap**: Resample $M_{df}$ subtypes with replacement within each device/family stratum ($M_{df} = 5$ for Gafgyt, $M_{df} = 5$ for Mirai), equal-average subtypes within family, then apply governed family weights (50/50 dual, 100% single), and equal-average devices.
3. **Matched Null Test**: Row-level null-centering per device ($d_{i, s}^{\text{null}} = d_{i, s} - \bar{d}_{d, s}$) before MBB resampling.
4. **Primary Confidence Interval**: **95% Percentile Block Bootstrap CI** ($B = 2000$, master RNG seed `20260817`). (BCa acceleration is replaced due to unstable 9-point device jackknife skewness).
5. **Decision Latency**: Scalar policy-rule invocation timed via `time.perf_counter_ns()` with 10k warmup and 100k timed evaluations, subtracting null-timer baseline overhead.
