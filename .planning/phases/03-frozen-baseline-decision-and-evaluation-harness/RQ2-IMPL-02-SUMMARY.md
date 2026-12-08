# RQ2-IMPL-02 Increment Summary: Frozen Detector Signal Adapter and Matched Row Evaluator

**Increment ID:** `RQ2-IMPL-02`  
**Phase:** `03-frozen-baseline-decision-and-evaluation-harness`  
**Base Commit:** `d14c46e92838b916db38a62c6b7f89b016b30da2`  
**Governing Contract:** `research/contracts/rq2-policy-evaluation-contract.json` (SHA-256: `6a76ddfbc625d5815be3c7466b5052deb1436a48d6fa3177d4aa4cb78b283c09`)  
**Track A Freeze Manifest:** `research/contracts/track-a-freeze-manifest.json` (SHA-256: `747f96f1064872c5d6fcae8bab35b2b8e05ddeebcbc1d108a256550130b2c85b`)  
**Freeze ID:** `RQ2-CONTRACT-FREEZE-20260817-001`  

---

## 1. Objective

Implement two strictly scoped components for RQ2 offline matched policy evaluation:
1. **Frozen Detector Signal Adapter** (`DetectorSignalAdapter`): Extracts frozen Track A detector signals ($A$, $\text{AE\_decision}_s$, $C_s$) for one device and one governed AE seed ($s \in \{42, 1337, 2026, 7, 99\}$) from a 115-feature traffic vector without retraining, architecture search, or threshold refitting.
2. **Deterministic Matched Row Evaluator** (`MatchedRowEvaluator`): Consumes a single traffic unit's detector signals and evaluates P0, P1, and P2 under BOTH canonical controlled contexts (`CTX_LOW` and `CTX_HIGH`) for one AE model realization, establishing unit-level contributions for UCR, ACR, and ACS.

---

## 2. Files Created and Modified

### Files Created:
* `src/homenet_aiss/evaluation/detector_adapter.py`: `DetectorSignalAdapter`, `DetectorSignals` dataclass, governed device/seed enums and loading logic.
* `src/homenet_aiss/evaluation/row_evaluator.py`: `MatchedRowEvaluator`, `MatchedRowEvaluation`, `ContextEvaluationResult`, and `format_traffic_unit_id`.
* `tests/test_rq2_detector_adapter.py`: 7 targeted unit test suites covering score orientation, threshold strict inequality, consensus truth table, fail-closed device/seed validation, batch parity, and real Danmini_Doorbell Track A loading.
* `tests/test_rq2_row_evaluator.py`: 6 targeted unit test suites covering context enforcement, deterministic traffic unit formatting, matched P0/P1/P2 evaluation, structural demotions ($d_{\text{UCR}} = -0.5, d_{\text{ACS}} = -1.0$), and a 10-row `BENIGN_VALIDATION` preflight across all 5 seeds.

### Files Modified:
* `src/homenet_aiss/core/contract_loader.py`: Added `load_rq2_contract`, `verify_rq2_contract_sha`, `load_track_a_freeze_manifest`, and `verify_track_a_freeze_manifest_sha`.
* `src/homenet_aiss/evaluation/__init__.py`: Exported adapter and evaluator classes.
* `.planning/STATE.md`: Updated GSD increment state.

---

## 3. Interfaces Added

### A. `DetectorSignals` (Immutable Dataclass)
```python
@dataclass(frozen=True)
class DetectorSignals:
    device_name: str
    ae_seed: int
    a: int               # Anomaly input A (primary IF binary decision: 0 or 1)
    if_decision: int     # Identical to a
    ae_decision: int     # AE binary decision: 0 or 1
    c: int               # Consensus reliability proxy: 1 if IF == AE else 0
    if_score: float      # S_IF = -score_samples(x)
    ae_score: float      # Per-sample MSE over 115 features
    tau_if_01: float     # Frozen IF threshold at q=0.01
    tau_ae_01: float     # Frozen AE threshold at q=0.01
```

### B. `DetectorSignalAdapter`
* `__init__(device_name, ae_seed, repo_root=None, base_artifacts_dir=None, ...)`
* `evaluate_signals(x, is_preprocessed=False) -> DetectorSignals`
* `evaluate_signals_batch(X, is_preprocessed=False) -> list[DetectorSignals]`

### C. `MatchedRowEvaluation` (Immutable Dataclass)
```python
@dataclass(frozen=True)
class MatchedRowEvaluation:
    traffic_unit_id: str
    device_name: str
    source_file_id: str
    source_order_index: int
    partition: str
    ground_truth: int    # 0 = Benign, 1 = Attack
    attack_family: str | None
    attack_subtype: str | None
    ae_seed: int
    a: int
    if_decision: int
    ae_decision: int
    c: int
    context_results: tuple[ContextEvaluationResult, ...]
    
    # Unit contribution properties:
    # ucr_contribution_p0, ucr_contribution_p1, ucr_contribution_p2, d_ucr
    # acr_contribution_p0, acr_contribution_p1, acr_contribution_p2, d_acr
    # acs_contribution_p0, acs_contribution_p1, acs_contribution_p2, d_acs
```

### D. `MatchedRowEvaluator`
* `evaluate_row(device_name, source_file_id, source_order_index, partition, ground_truth, signals, ...) -> MatchedRowEvaluation`

---

## 4. Track A Artifact Resolution

All Track A model checkpoints, scalers, and thresholds resolve deterministically from `research/contracts/track-a-freeze-manifest.json` and are verified via SHA-256 checksums:
* Base artifacts directory: `experiments/track_a/HN-AISS-P1B-20260816-001/attempt_001/`
* All 9 devices supported: `Danmini_Doorbell`, `Ecobee_Thermostat`, `Ennio_Doorbell`, `Philips_B120N10_Baby_Monitor`, `Provision_PT_737E_Security_Camera`, `Provision_PT_838_Security_Camera`, `Samsung_SNH_1011_N_Webcam`, `SimpleHome_XCS7_1002_WHT_Security_Camera`, `SimpleHome_XCS7_1003_WHT_Security_Camera`.
* All 5 seeds supported: `42`, `1337`, `2026`, `7`, `99`.

---

## 5. Verification and Preflight Results

* **Targeted Pytest Suite:** 21 / 21 passed in 5.57s.
  - `tests/test_rq2_detector_adapter.py`: 7 passed
  - `tests/test_rq2_row_evaluator.py`: 6 passed
  - `tests/test_rq2_policy_primitives.py`: 8 passed
* **Node Contract Validators:** 31 / 31 passed.
* **Development Preflight (`BENIGN_VALIDATION`):** 10 rows on `Danmini_Doorbell` across all 5 seeds evaluated end-to-end.
* **Dataset Rows Accessed:**
  - `BENIGN_VALIDATION`: 10 rows (development preflight verification only).
  - `BENIGN_FINAL_TEST`: **0 rows** (strictly blocked in development mode).
  - `ATTACK_FINAL_TEST`: **0 rows** (strictly blocked in development mode).
* **Models Retrained / Thresholds Refit:** **0** (strictly read-only from Track A freeze).

---

## 6. Constraints Preserved

1. **Strict Score Inequality:** Binary decision rules evaluate as `score > tau` (equality is classified as non-anomaly 0).
2. **Consensus Semantics:** $C$ is strictly defined as $\mathbb{I}(\text{Decision}_{\text{IF}} == \text{Decision}_{\text{AE}})$ and documented as a reliability proxy / agreement indicator, never as calibrated confidence.
3. **Matched Evaluation Invariant:** Detector signals are computed once per traffic unit/seed and reused identically across `CTX_LOW` and `CTX_HIGH`.
4. **Structural Severity Monotonicity:** $\text{severity}(P2) \le \text{severity}(P1)$ preserved across all inputs; $d_{\text{UCR}} \le 0, d_{\text{ACR}} \le 0, d_{\text{ACS}} \le 0$.
5. **No Final Test Access:** Protected partitions remain inaccessible in development mode.

---

## 7. Next Dependency

`RQ2-IMPL-03` — Scenario Metrics Aggregation and Paired Difference Engine (calculating macro UCR, ACR, ACS, and paired differences $\Delta UCR, \Delta ACR, \Delta ACS$ across device populations).
