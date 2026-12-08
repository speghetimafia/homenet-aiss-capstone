# Formal Statistical Governance Amendment: RQ2 Dependence-Aware Resampling Protocol (Corrected)

**Amendment ID**: `AMEND-RQ2-STAT-20260817-002`  
**Supersedes**: `AMEND-RQ2-STAT-20260817-001`  
**Date**: 2026-08-17  
**Status**: `GOVERNANCE_AMENDMENT_FROZEN_PRE_OUTCOME`  
**Base Commit**: `e88b07dadd00c4dfdde2d55589d9a00b952162d6`  
**Audit Ref**: `AUDIT-RQ2-RESAMPLING-20260817-001`  
**Data Artifacts**:
- `research/analysis/rq2-benign-validation-dependence-analysis-20260817.json`
- `research/analysis/rq2-attack-cluster-inventory-20260817.json`

---

## 1. Original Phase 0 Text & Location

- **Document Ref**: `research/evaluation/evaluation-protocol.md`
- **Original Phrase**:
  > *"95% BCa Bootstrap CI (B=2000 replicates resampled at independent scenario/run level)"*

---

## 2. Reason for Amendment & Audit Findings

Pre-outcome forensic analysis established that:
1. N-BaIoT CSV rows possess rolling decay window correlation up to 100+ rows on streaming devices. Naive IID row resampling underestimates standard errors (overprecision).
2. For benign evaluation, each device possesses exactly 1 capture file in `BENIGN_FINAL_TEST`. Moving Block Bootstrap (MBB) is required to estimate within-device sequence variance.
3. For attack evaluation, each of the 80 `(device, family, subtype)` strata consists of exactly 1 CSV file. Therefore, resampling files within fixed subtype strata produces zero resampled variance. Resampling must occur at the **subtype run level within device/family strata**.
4. In a 9-device macro estimand, BCa acceleration ($a$) estimation via delete-one-device jackknife produces high variance due to small sample size ($n=9$). Following time-series bootstrap standards (Lahiri 2003), the primary confidence interval is amended to **95% Percentile Block Bootstrap**.

---

## 3. Amended Exact Statistical Protocol

### A. Benign Traffic Resampling: Moving Block Bootstrap (MBB)
- **Method**: Non-circular Moving Block Bootstrap (Künsch 1989).
- **Frozen Block Length ($L$)**: **$L = 100$ rows**, derived from empirical autocorrelation analysis on `BENIGN_VALIDATION` (exceeding median decorrelation lag for 8 of 9 devices and matching empirical IAT).
- **Algorithm**:
  1. For device $d$ with length $n_d$ in `BENIGN_FINAL_TEST`, sample $K_d = \lceil n_d / 100 \rceil$ start indices $j \in \{0, 1, \dots, n_d - 100\}$ uniformly with replacement.
  2. Concatenate the $K_d$ contiguous 100-row blocks.
  3. Truncate sequence to exactly $n_d$ rows.

### B. Attack Traffic Resampling: Stratified Subtype-Cluster Bootstrap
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

## 4. Decision Latency Specification

- **Unit**: Scalar policy-rule invocation `evaluate_policy(P, A, V, D, C)`.
- **Timer API**: `time.perf_counter_ns()`.
- **Measurement Protocol**: 10,000 warmup iterations, 100,000 timed evaluations.
- **Baseline Calibration**: Null-function timer overhead measured over 100,000 iterations and subtracted from raw timings.
- **Reported Statistics**: Mean, Median, and 99th Percentile latency (in $\mu\text{s}$ and $\text{ns}$).
