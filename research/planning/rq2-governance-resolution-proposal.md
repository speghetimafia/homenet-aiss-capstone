# RQ2 Governance Resolution & Methodological Specification

**Date**: 2026-08-17
**Status**: `RQ2_METHOD_SPEC_READY_FOR_CONTRACT_FREEZE`
**Base Commit**: `e88b07dadd00c4dfdde2d55589d9a00b952162d6`
**Governed Research State**:
- RQ1: `CLOSED` (`APPROVED_INTEGRATED_EVIDENCE_COMPLETE`, `H1_NOT_SUPPORTED`)
- ARM64 Portability: `COMPLETE` (`ARM64_PASS_A_BIT_EXACT_ON_TESTED_FIXTURE`)
- Physical Jetson Benchmark: `DEFERRED_HARDWARE_UNAVAILABLE`
- RQ2: `NOT_STARTED` (No implementation or experiments authorized; specification for contract freezing)
- RQ3: `DEFERRED`

---

## 1. Executive Summary & Complete Specification

All methodological components of RQ2 have been forensically audited, derived, and frozen prior to experimental execution:
1. **AE Seed Policy**: `ALL_FIVE_RETAINED_SEEDS` (`[42, 1337, 2026, 7, 99]`) with stratified inference and sample $\text{Mean} \pm \text{SD}$ reporting across model realizations.
2. **Scenario Unit**: `ROW_LEVEL` (each 115-feature vector evaluated individually under controlled context).
3. **Controlled Context Protocol**: `CTX_LOW` ($V=0, D=0 \implies R=0$) and `CTX_HIGH` ($V=1, D=1 \implies R=2$) with equal $0.5/0.5$ within-unit weighting.
4. **Structural Monotonicity**: $\Delta\text{UCR} \le 0$ and $\Delta\text{ACR} \le 0$ proven by truth-table construction. Negative $\Delta\text{UCR}$ alone is not inferred as policy superiority; primary estimand is the empirical joint trade-off.
5. **ACR Safety Margin**: `ACR_NONINFERIORITY_MARGIN = NONE_JUSTIFIED` / `NO_POST_HOC_ACR_MARGIN_ALLOWED = TRUE` / `NO_NONINFERIORITY_CLAIM_AUTHORIZED = TRUE`.
6. **Dependence-Aware Resampling Protocol**:
   - Benign: **Moving Block Bootstrap (MBB)** with block length $L = 100$ rows derived from preserved `BENIGN_VALIDATION` autocorrelation decay (`research/analysis/rq2-benign-validation-dependence-analysis-20260817.json`).
   - Attack: **Stratified Subtype-Cluster Bootstrap** across 80 attack CSV files (`research/analysis/rq2-attack-cluster-inventory-20260817.json`).
   - 95% Percentile Block Bootstrap ($B = 2000$, RNG seed `20260817`).
   - Recorded formally in `AMEND-RQ2-STAT-20260817-002` and audited in `AUDIT-RQ2-RESAMPLING-20260817-001`.
7. **Decision Latency Boundary**: Scalar CPU policy evaluation timing via `time.perf_counter_ns()` with 10,000 warmup iterations, 100,000 timed evaluations, and baseline timer overhead subtraction.

---

## 2. Proposed Final RQ2 & H2 Wording

### Proposed Final RQ2 Wording
> *"Under a reproducible constrained home-IoT setting, does adding an explicitly non-calibrated detector-reliability/model-agreement signal to a matched contextual response policy reduce unnecessary containment, and what effect does it have on attack containment and action severity?"*

### Proposed Final H2 Wording
> *"Consensus-gated response demotion will reduce unnecessary BLOCK_CONTAIN actions relative to the matched contextual policy; the magnitude of that reduction and the associated changes in attack containment and action severity will be quantified under the governed controlled-context evaluation."*

---

## 3. Truth-Table Proof & Structural Monotonicity

### Mathematical Proof of Context-Averaged Differences
With equal 50/50 context weighting across `CTX_LOW` and `CTX_HIGH`:
1. **For Benign Rows ($y_i = \text{Benign}$)**:
   $$d^{\text{UCR}}_{i, s} = \text{UCR}_{i, s}(P2) - \text{UCR}_{i, s}(P1) = \begin{cases} -0.5 & \text{if } A_i = 1 \land C_{i, s} = 0 \\ 0.0 & \text{otherwise} \end{cases}$$
2. **For Attack Rows ($y_i = \text{Attack}$)**:
   $$d^{\text{ACR}}_{i, s} = \text{ACR}_{i, s}(P2) - \text{ACR}_{i, s}(P1) = \begin{cases} -0.5 & \text{if } A_i = 1 \land C_{i, s} = 0 \\ 0.0 & \text{otherwise} \end{cases}$$
3. **For Action Severity**:
   $$d^{\text{ACS}}_{i, s} = \text{ACS}_{i, s}(P2) - \text{ACS}_{i, s}(P1) = \begin{cases} -1.0 & \text{if } A_i = 1 \land C_{i, s} = 0 \\ 0.0 & \text{otherwise} \end{cases}$$

- **`RQ2_UCR_REDUCTION_STRUCTURALLY_MONOTONE_UNDER_P2 = TRUE`**
- **`RQ2_POLICY_SUPERIORITY_NOT_INFERRED_FROM_DELTA_UCR_ALONE = TRUE`**

---

## 4. Reconciled Populations & Authoritative Counts

- **`BENIGN_VALIDATION`**: 111,183 rows (used strictly for preflight audits, pipeline unit tests, and runtime verification; zero final-test access).
- **`BENIGN_FINAL_TEST`**: 111,193 rows across 9 devices.
- **`ATTACK_FINAL_TEST`**: 6,506,674 rows across 80 CSV files and 9 devices.
- **Strict Rule**: No policy weights, thresholds, window lengths, or statistical parameters may be tuned or selected using final-test data.

---

## 5. Frozen Dependence-Aware Bootstrap Resampling Protocol

### A. Benign Resampling (Moving Block Bootstrap)
- **Method**: Non-circular Moving Block Bootstrap (MBB).
- **Frozen Block Length**: **$L = 100$ rows**, derived from `BENIGN_VALIDATION` empirical autocorrelation analysis across 115 features.
- **Algorithm**:
  1. For device $d$ with length $n_d$ in `BENIGN_FINAL_TEST`, sample $K_d = \lceil n_d / 100 \rceil$ starting indices $j \in \{0, 1, \dots, n_d - 100\}$ uniformly with replacement.
  2. Concatenate the contiguous 100-row blocks.
  3. Truncate sequence to exactly $n_d$ rows.

### B. Attack Resampling (Stratified Subtype-Cluster Bootstrap)
- **Method**: Subtype-cluster bootstrap within device and family strata.
- **Algorithm**:
  1. For device $d$ and family $f \in \{\text{Gafgyt}, \text{Mirai}\}$, let $M_{df}$ be the number of available subtypes ($M_{df} = 5$ where present).
  2. Sample $M_{df}$ subtype files with replacement from that exact device/family stratum.
  3. Each sampled subtype contributes all of its rows.
  4. Compute equal unweighted average across resampled subtypes to obtain $\text{ACR}_{d, f, s}^{(b)}$.
  5. Apply governed family weights:
     - 7 dual-family devices: $\text{ACR}_{d, s}^{(b)} = 0.5 \cdot \text{ACR}_{d, \text{Gafgyt}, s}^{(b)} + 0.5 \cdot \text{ACR}_{d, \text{Mirai}, s}^{(b)}$
     - 2 single-family devices: $\text{ACR}_{d, s}^{(b)} = \text{ACR}_{d, \text{Gafgyt}, s}^{(b)}$

### C. Macro Aggregation per Replicate
For replicate $b \in \{1, \dots, 2000\}$ and AE seed $s \in \{42, 1337, 2026, 7, 99\}$:
$$T_b^{\text{UCR}, s} = \frac{1}{9}\sum_{d=1}^9 \Delta\text{UCR}_{d, s}^{(b)}, \quad T_b^{\text{ACR}, s} = \frac{1}{9}\sum_{d=1}^9 \Delta\text{ACR}_{d, s}^{(b)}$$

### D. Primary Confidence Intervals
- **Method**: **95% Percentile Block Bootstrap CI** ($[\hat{q}_{0.025}, \hat{q}_{0.975}]$).
- **Replicate Count**: $B = 2000$.
- **Master RNG Seed**: `20260817`.

### E. Exact Matched Null Test
- For device $d$ and seed $s$, compute row-level observed paired differences $d_{i, s} = \text{UCR}_{i, s}(P2) - \text{UCR}_{i, s}(P1) \in \{-0.5, 0\}$.
- Define row-level null-centered series:
  $$d_{i, s}^{\text{null}} = d_{i, s} - \bar{d}_{d, s}$$
- Resample contiguous 100-row blocks from $d_{i, s}^{\text{null}}$ using the exact governed MBB algorithm to produce resampled device means $T_{b, d}^{\text{null}, s}$.
- Compute macro-averaged null statistic $T_b^{\text{null}, s} = \frac{1}{9}\sum_{d=1}^9 T_{b, d}^{\text{null}, s}$.
- Calculate exact one-sided empirical $p$-value:
  $$p_s = \frac{1 + \sum_{b=1}^B \mathbb{I}(T_b^{\text{null}, s} \le T_{\text{obs}}^{\text{UCR}, s})}{B + 1}$$
- Special cases: No usable units $\rightarrow p = \text{NA}$; all paired differences zero $\rightarrow p = 1.0$.

---

## 6. Decision Latency Timing Boundary

- **Scope**: Scalar policy-rule invocation `evaluate_policy(P, A, V, D, C)`.
- **Timer API**: `time.perf_counter_ns()`.
- **Measurement Protocol**: 10,000 warmup iterations, 100,000 timed evaluations.
- **Baseline Calibration**: Null-function timer overhead measured over 100,000 iterations and subtracted from raw timings.
- **Reported Statistics**: Mean, Median, and 99th Percentile latency (in $\mu\text{s}$ and $\text{ns}$). Excludes detector inference and network actuation.

---

## 7. Blocker Status & Classification

### Remaining Blocker Count
* **`0`** (All methodological decisions, estimands, populations, algorithms, audit evidence, and governance amendments are fully specified and frozen).

### Classification
### **`RQ2_METHOD_SPEC_READY_FOR_CONTRACT_FREEZE`**
