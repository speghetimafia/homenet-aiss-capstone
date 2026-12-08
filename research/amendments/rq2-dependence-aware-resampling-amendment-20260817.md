# Formal Statistical Governance Amendment: RQ2 Dependence-Aware Resampling Protocol

**Amendment ID**: `AMEND-RQ2-STAT-20260817-001`  
**Date**: 2026-08-17  
**Status**: `GOVERNANCE_AMENDMENT_FROZEN_PRE_OUTCOME`  
**Base Commit**: `27e5336489cff2b88a9f3c8f28af8973a80c578e`  
**Phase**: Pre-Execution Methodology Specification (Pre-Outcome, Pre-Execution)

---

## 1. Original Phase 0 Text & Location

- **Document Ref**: `research/evaluation/evaluation-protocol.md` and `research/contracts/rq1-resource-benchmark-contract.json`
- **Original Phrase**:
  > *"95% BCa Bootstrap CI (B=2000 replicates resampled at independent scenario/run level)"*

---

## 2. Reason for Amendment

During the pre-outcome methodological reconstruction of RQ2, dataset structure analysis established that:
1. N-BaIoT CSV rows are continuous rolling-window summary statistics (with decay half-lives up to 60 seconds) without TCP session or flow IDs.
2. Contiguous rows from the same capture file exhibit significant temporal autocorrelation ($\rho(k) > 0.05$ across lags up to 100+ rows in high-frequency streaming devices).
3. Naive row-level IID bootstrap resampling would ignore serial dependence, severely underestimating standard errors and producing artificially narrow confidence intervals (overprecision/pseudoreplication).
4. For benign evaluation, each device possesses exactly 1 contiguous capture file in `BENIGN_FINAL_TEST`, meaning whole-file resampling provides zero degrees of freedom within device strata.
5. For attack evaluation, 80 distinct capture files exist across the 9 devices, naturally supporting device-stratified cluster resampling.

---

## 3. Amended Exact Statistical Protocol

### A. Benign Traffic Resampling: Moving Block Bootstrap (MBB)
- **Method**: Moving Block Bootstrap (Künsch 1989).
- **Block Length ($L$)**: Globally frozen at **$L = 100$ rows**, derived conservatively from empirical autocorrelation analysis on `BENIGN_VALIDATION` (spanning the 90th percentile decorrelation lag across devices without accessing final-test data).
- **Algorithm**:
  1. For each device $d$ with sequence length $n_d$ in `BENIGN_FINAL_TEST`, draw $K_d = \lceil n_d / L \rceil$ starting indices $j \sim \text{Uniform}(\{0, 1, \dots, n_d - L\})$ with replacement.
  2. Concatenate the $K_d$ contiguous blocks of length $L$ (preserving chronological order within each block).
  3. Truncate the concatenated sequence to exactly $n_d$ rows.

### B. Attack Traffic Resampling: Device-Stratified Source-File Cluster Bootstrap
- **Method**: Cluster bootstrap over the 80 attack CSV files stratified by device.
- **Algorithm**:
  1. For each device $d$ with $M_d$ attack CSV files, draw $M_d$ files uniformly with replacement.
  2. Each sampled file contributes all of its constituent feature vectors.
  3. Apply frozen family weighting (50% Gafgyt / 50% Mirai on 7 dual-family devices; 100% Gafgyt on 2 single-family devices) and equal subtype weighting within each family.

### C. Macro Aggregation & Bootstrap Distribution
- For each bootstrap replicate $b \in \{1, \dots, 2000\}$ and AE seed $s \in \{42, 1337, 2026, 7, 99\}$:
  $$T_b^{\text{UCR}, s} = \frac{1}{9}\sum_{d=1}^9 \Delta\text{UCR}_{d, s}^{(b)}, \quad T_b^{\text{ACR}, s} = \frac{1}{9}\sum_{d=1}^9 \Delta\text{ACR}_{d, s}^{(b)}$$

### D. Confidence Interval & Fallback
- Primary CI: 95% BCa Bootstrap CI ($B = 2000$).
- Deterministic Fallback: If BCa acceleration or bias-correction is numerically degenerate (e.g. zero jackknife variance or adjusted quantile outside $[0, 1]$), deterministically compute the **95% Percentile Block Bootstrap CI** ($[\hat{q}_{0.025}, \hat{q}_{0.975}]$).
- Master RNG Seed: `20260817`.

---

## 4. Scientific Justification & Integrity Guarantee

1. **Pre-Outcome Timing**: This amendment is authored and frozen **BEFORE** any RQ2 policy code implementation, scenario generation, or final-test outcome inspection.
2. **Zero Outcome Dependency**: Block length $L = 100$ was computed strictly from `BENIGN_VALIDATION` autocorrelation decay. Zero final-test data and zero detector/policy outcomes were examined.
3. **Hypothesis Neutrality**: The structural directionality ($\Delta\text{UCR} \le 0, \Delta\text{ACR} \le 0$) and candidate hypotheses remain unchanged. This amendment purely corrects the variance estimation mechanics to prevent pseudoreplication.
