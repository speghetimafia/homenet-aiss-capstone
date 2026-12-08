# RQ2-IMPL-03 / IMPL-03A Increment Summary: Governed Policy Metrics, Metric Applicability, and Hierarchical Macro Aggregation

**Increment ID:** `RQ2-IMPL-03` / `RQ2-IMPL-03A`  
**Phase:** `03-frozen-baseline-decision-and-evaluation-harness`  
**Base Commit:** `1947f4840b90224e59c882f93ffaf99e5d0398da`  
**Governing Contract:** `research/contracts/rq2-policy-evaluation-contract.json` (SHA-256: `6a76ddfbc625d5815be3c7466b5052deb1436a48d6fa3177d4aa4cb78b283c09`)  
**Freeze ID:** `RQ2-CONTRACT-FREEZE-20260817-001`  

---

## 1. Objective and Semantic Defect Correction (RQ2-IMPL-03A)

### Original Defect:
In the initial `RQ2-IMPL-03` implementation, `MatchedRowEvaluation` properties returned `0.0` for non-applicable populations (e.g. `ucr_contribution_p0 = 0.0` on attack rows, `acr_contribution_p0 = 0.0` on benign rows). This conflated `NOT_APPLICABLE` with `APPLICABLE_AND_ZERO`.

### Scientific Correction:
1. **Explicit Metric Applicability (`Optional[float]` / `None`):**
   - **Benign Traffic (`ground_truth == 0`):**
     - `ucr_contribution_p0/p1/p2`: `float` ($\in [0.0, 1.0]$)
     - `d_ucr`: `float` ($\in [-0.5, 0.0]$)
     - `acr_contribution_p0/p1/p2`: `None` (**NOT APPLICABLE**)
     - `d_acr`: `None` (**NOT APPLICABLE**)
   - **Attack Traffic (`ground_truth == 1`):**
     - `acr_contribution_p0/p1/p2`: `float` ($\in [0.0, 1.0]$)
     - `d_acr`: `float` ($\in [-0.5, 0.0]$)
     - `ucr_contribution_p0/p1/p2`: `None` (**NOT APPLICABLE**)
     - `d_ucr`: `None` (**NOT APPLICABLE**)
   - **Both Populations:**
     - `acs_contribution_p0/p1/p2`: `float` ($\in [0.0, 2.0]$)
     - `d_acs`: `float` ($\in [-1.0, 0.0]$)
2. **Aggregator Safety:** `PolicyMetricsAccumulator` explicitly routes rows by ground truth and strictly checks that applicable metrics are not `None`, preventing any non-applicable metrics from entering accumulators or denominators.
3. **ACS Aggregation Scope:** Explicitly defined `COMBINED_ACS_POPULATION_WEIGHTING = "NOT_DEFINED"`. Primary ACS is aggregated and reported separately as `macro_benign_acs` and `macro_attack_acs`.

---

## 2. Files Created and Modified

### Files Created/Updated:
* `src/homenet_aiss/evaluation/row_evaluator.py`: Updated `MatchedRowEvaluation` properties to return `float | None`.
* `src/homenet_aiss/evaluation/policy_metrics.py`: `PolicyTripletMetrics`, `DeviceBenignMetrics`, `SubtypeAttackMetrics`, `FamilyAttackMetrics`, `DeviceAttackMetrics`, `SeedMacroMetrics`, `HierarchicalMetricsSummary`, `PolicyMetricsAccumulator`, `COMBINED_ACS_POPULATION_WEIGHTING`.
* `tests/test_rq2_row_evaluator.py`: Updated assertions testing `None` returns on non-applicable metrics.
* `tests/test_rq2_policy_metrics.py`: Added `test_metric_applicability_distinction_from_zero` and full suite.
* `src/homenet_aiss/evaluation/__init__.py`: Exported all metric classes and constants.
* `.planning/STATE.md`: Updated GSD state.

---

## 3. Aggregation Hierarchies

### Benign Hierarchy:
$$\text{row} \rightarrow \text{device mean} \rightarrow \text{equal-device unweighted macro } (1/9 \text{ per device})$$

### Attack Hierarchy:
$$\text{row} \rightarrow \text{subtype mean} \rightarrow \text{family mean (equal subtype weighting)} \rightarrow \text{device mean (50/50 for dual-family, 100\% Gafgyt for single-family)} \rightarrow \text{equal-device unweighted macro } (1/9 \text{ per device})$$

---

## 4. Verification Results

* **Targeted RQ2 Test Suite:** 29 / 29 passed in 6.54s.
* **Node Contract Validators:** 31 / 31 passed.
* **Metric Applicability Proofs:**
  - On Benign: UCR is float (e.g. 0.0 or 1.0), ACR is `None`, $d_{\text{UCR}}$ is float, $d_{\text{ACR}}$ is `None`.
  - On Attack: ACR is float (e.g. 0.0 or 1.0), UCR is `None`, $d_{\text{ACR}}$ is float, $d_{\text{UCR}}$ is `None`.
  - Zero is never used to represent non-applicability.
* **Structural Invariants:** $\Delta UCR \le 0, \Delta ACR \le 0, \Delta ACS \le 0$ confirmed across all valid states.
* **Dataset Rows Accessed:** **0** (Synthetic fixtures only).
* **Final-Test Rows Accessed:** **0**.

---

## 5. Next Dependency

`RQ2-IMPL-04` — Dependence-Aware Resampling and Paired Contrast Statistics (MBB with $L=100$, Stratified Subtype-Cluster Bootstrap, percentile CIs, and matched null permutation test).
