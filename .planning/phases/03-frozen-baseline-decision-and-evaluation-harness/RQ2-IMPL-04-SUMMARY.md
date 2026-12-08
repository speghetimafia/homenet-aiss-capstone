# RQ2-IMPL-04 Increment Summary: Governed Dependence-Aware Resampling and Paired Contrast Statistics

**Increment ID:** `RQ2-IMPL-04`  
**Phase:** `03-frozen-baseline-decision-and-evaluation-harness`  
**Base Commit:** `3fc705084afec265590875940f1771a50bc9a7dd`  
**Governing Contract:** `research/contracts/rq2-policy-evaluation-contract.json` (SHA-256: `6a76ddfbc625d5815be3c7466b5052deb1436a48d6fa3177d4aa4cb78b283c09`)  
**Freeze ID:** `RQ2-CONTRACT-FREEZE-20260817-001`  
**Controlling Statistical Amendment:** `AMEND-RQ2-STAT-20260817-002`  
**Forensic Audit Reference:** `AUDIT-RQ2-RESAMPLING-20260817-001`  

---

## 1. Objective

Implement the complete, frozen dependence-aware resampling and inferential statistical machinery for RQ2:
1. **Benign Moving Block Bootstrap (MBB):** Block length $L=100$, non-circular start sampling from $\{0, \dots, n-L\}$, contiguous slicing, length truncation to $n_d$, order preservation within blocks.
2. **Attack Stratified Subtype-Cluster Bootstrap:** Resampling $M_{df}$ subtype files with replacement within each device/family stratum, preserving the 4-level hierarchy.
3. **95% Percentile Confidence Intervals:** $[q_{0.025}, q_{0.975}]$, $B=2000$ replicates, linear quantile interpolation method. No BCa, no normal approximation.
4. **Matched Null Test for $\Delta \text{UCR}$:** Device-level paired difference centering prior to resampling ($d_{i,s}^{\text{null}} = d_{i,s} - \bar{d}_{d,s}$), MBB over null-centered series with $L=100$, one-sided left-tail exact $p$-value formula $p_s = \frac{1 + \text{count}(T_b^{\text{null}, s} \le T_{\text{obs}}^{\text{UCR}, s})}{B + 1}$.
5. **Deterministic Keyed RNG Stream Management:** Master seed `20260817` with deterministic `numpy.random.SeedSequence([master_seed, analysis_code, ae_seed, device_code, stratum_code, replicate])` derivation.

---

## 2. Files Created and Modified

### Files Created:
* `src/homenet_aiss/evaluation/resampling.py`: `PercentileConfidenceInterval`, `BenignMBBResult`, `MatchedNullTestResult`, `AttackClusterBootstrapResult`, `generate_moving_block_indices`, `resample_moving_blocks_1d`, `compute_percentile_ci`, `get_child_rng`, `run_benign_moving_block_bootstrap`, `run_matched_null_test_ucr`, `run_attack_cluster_bootstrap`, `run_combined_acs_bootstrap`.
* `tests/test_rq2_resampling.py`: 11 comprehensive test suites covering MBB exact fixture, short sequence rejection, formal mode enforcement ($L=100, B=2000$), equal-device macro weighting, null centering and special cases, attack hierarchy and sufficient statistic equivalence, percentile CI linear method, RNG reproducibility, ACS combined safeguard, and contract/amendment parity.
* `.planning/phases/03-frozen-baseline-decision-and-evaluation-harness/RQ2-IMPL-04-SUMMARY.md`: This summary artifact.

### Files Modified:
* `src/homenet_aiss/evaluation/__init__.py`: Exported all resampling dataclasses and public functions.
* `.planning/STATE.md`: Updated GSD state.

---

## 3. Algorithm Specifications and Mathematical Invariants

### A. Benign Moving Block Bootstrap (MBB)
* **Block Length:** Strictly $L=100$.
* **Start Indices:** Drawn uniformly with replacement from $\{0, \dots, n-L\}$ where $K = \lceil n / L \rceil$.
* **Boundary Handling:** Non-circular (no wrap-around). Contiguous blocks concatenated and truncated to length $n$.
* **Order Preservation:** Row order is strictly preserved within each sampled block.
* **Fail-Closed on Short Sequences:** If $n < L$, raises explicit `ValueError` without silent fallback.
* **Statistic:** For each replicate $b$, $\Delta \text{UCR}_{d,s}^{(b)} = \text{mean}(\text{resampled}_d)$. Macro statistic $T_{b,\text{UCR},s} = \frac{1}{9} \sum_{d=1}^9 \Delta \text{UCR}_{d,s}^{(b)}$.

### B. Matched Null Test for $\Delta \text{UCR}$
* **Centering:** Row-level differences centered per device *before* resampling: $x_{d,\text{null}} = x_d - \bar{d}_{d,s}$.
* **Resampling:** MBB with $L=100$ applied to $x_{d,\text{null}}$.
* **Exact $p$-value:** $p_s = \frac{1 + \sum_{b=0}^{B-1} \mathbb{I}(T_{b,\text{null},s} \le T_{\text{obs},s})}{B + 1}$.
* **Special Cases:** All-zero $\Delta \text{UCR} \implies p = 1.0$; No units $\implies p = \text{None}$.
* **Interpretation:** `EVIDENCE_OF_NONZERO_UCR_REDUCTION_UNDER_PREDECLARED_POLICY`.

### C. Attack Stratified Subtype-Cluster Bootstrap
* **Cluster Unit:** Subtype capture file (80 total files across 9 devices in N-BaIoT, 1 file per subtype).
* **Stratification:** Resamples $M_{df}$ subtype files with replacement within each device/family stratum.
* **Sufficient-Statistic Equivalence Proof:** Because the primary hierarchy computes the unweighted mean across available subtypes within a family, sampling subtype cluster means with replacement is mathematically identical to sampling all raw cluster rows with replacement, eliminating RAM overhead on 6.5M+ attack rows.
* **Weighting:** Subtypes equal-weighted within family $\rightarrow$ Families 50/50 for dual-family devices and 100% Gafgyt for single-family devices (`Ennio_Doorbell`, `Samsung_SNH_1011_N_Webcam`) $\rightarrow$ Equal-device macro $\frac{1}{9} \sum_{d=1}^9 \text{ACR}_{d,s}^{(b)}$.
* **Documented Limitation:** Quantifies uncertainty induced by governed subtype-cluster composition; does not estimate within-subtype between-capture variability.

### D. Action Severity (ACS) Scope
* Benign ACS uses Benign MBB ($L=100$).
* Attack ACS uses Stratified Subtype-Cluster Bootstrap.
* Combined ACS is strictly prohibited: `run_combined_acs_bootstrap` raises `ValueError("COMBINED_ACS_POPULATION_WEIGHTING is NOT_DEFINED by contract")`.

---

## 4. Verification and Contract Parity

1. **Targeted Resampling Suite:** 11 / 11 tests passed in `tests/test_rq2_resampling.py`.
2. **Total RQ2 Test Suite:** 40 / 40 tests passed across all 5 RQ2 modules.
3. **Contract and Amendment Parity:** 100% field parity against `rq2-policy-evaluation-contract.json` and `rq2-dependence-aware-resampling-amendment-20260817-002.json`.
4. **No BCa Confirmation:** BCa is not implemented; percentile interval $[q_{0.025}, q_{0.975}]$ is enforced with linear quantile interpolation.
5. **No ACR Non-Inferiority Confirmation:** No non-inferiority margin or hypothesis decision rules are implemented for ACR.

---

## 5. Dataset and Artifact Boundaries

* **Real Dataset Rows Accessed:** **0 rows** (Synthetic statistical fixtures only).
* **Final-Test Rows Accessed:** **0 rows** (`BENIGN_FINAL_TEST` and `ATTACK_FINAL_TEST` strictly untouched).
* **RQ2 Empirical Results:** **UNKNOWN / NOT_STARTED** (Statistical implementation only).

---

## 6. Next Dependency

`RQ2-IMPL-05` — Latency Benchmark Harness, Evidence Ledger, and Multi-Seed RQ2 Runner (pre-flight validation on `BENIGN_VALIDATION`, immutable ledger generation, formal dry-run verification).
