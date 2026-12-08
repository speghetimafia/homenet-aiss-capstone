# GSD Implementation Plan: RQ2 Offline Matched Policy Evaluation System

**Phase**: Phase 3 — Frozen Baseline Decision and Evaluation Harness  
**Plan ID**: `PLAN-RQ2-IMPL-20260817-001`  
**Authoritative Contract**: [`research/contracts/rq2-policy-evaluation-contract.json`](file:///home/user/Documents/homenet-aiss/research/contracts/rq2-policy-evaluation-contract.json)  
**Contract SHA-256**: `6a76ddfbc625d5815be3c7466b5052deb1436a48d6fa3177d4aa4cb78b283c09`  
**Freeze ID**: `RQ2-CONTRACT-FREEZE-20260817-001`  
**Governing Amendment**: `AMEND-RQ2-STAT-20260817-002`  
**Status**: `PLAN_APPROVED_AWAITING_HUMAN_AUTHORIZATION_TO_EXECUTE`  

---

## 1. Executive Summary & Research State

### 1.1 Scientific Governance State
- **Phase 0 Research Lock**: `CLOSED`
- **RQ1 Status**: `CLOSED` (`APPROVED_INTEGRATED_EVIDENCE_COMPLETE`, `H1_NOT_SUPPORTED`)
- **ARM64 Userspace Portability**: `COMPLETE` (`ARM64_PASS_A_BIT_EXACT_ON_TESTED_FIXTURE`)
- **Physical Jetson Benchmark**: `DEFERRED_HARDWARE_UNAVAILABLE`
- **RQ2 Method Governance**: `FROZEN`
- **RQ2 Formal Contract**: `FROZEN`
- **RQ2 Implementation**: `AUTHORIZED_NOT_STARTED`
- **RQ2 Experiment**: `NOT_STARTED`
- **RQ2 Results**: `UNKNOWN` (Zero final-test access occurred)
- **RQ3 Status**: `DEFERRED`

### 1.2 Schema Freeze-Record Semantics Confirmation
In [`research/contracts/rq2-policy-evaluation-contract.json`](file:///home/user/Documents/homenet-aiss/research/contracts/rq2-policy-evaluation-contract.json):
- `artifact_status = "NON-FINAL"`: Strictly denotes pre-publication status under HomeNet-AiSS meta-schema; prevents premature embedding of post-outcome empirical findings.
- `contract_status = "frozen"` & `protocol_status = "frozen"`: Denotes that methodological rules, inputs, policy truth tables, statistical resampling parameters, and claim boundaries are fully locked.
- `research_gate_status = "pending"`: Denotes that final experimental approval gate is pending execution.
- **Conclusion**: There is **zero conflict** with `RQ2_FORMAL_CONTRACT_FROZEN`.

---

## 2. Frozen Contract Invariants & Boundaries

1. **Exact RQ2 Wording**:
   > *"Under a reproducible constrained home-IoT setting, does adding an explicitly non-calibrated detector-reliability/model-agreement signal to a matched contextual response policy reduce unnecessary containment, and what effect does it have on attack containment and action severity?"*
2. **Exact H2 Wording**:
   > *"Consensus-gated response demotion will reduce unnecessary BLOCK_CONTAIN actions relative to the matched contextual policy; the magnitude of that reduction and the associated changes in attack containment and action severity will be quantified under the governed controlled-context evaluation."*
3. **Policies**:
   - **P0**: Inputs $\{A\}$. Logic: $A=0 \rightarrow \text{MONITOR}$; $A=1 \rightarrow \text{BLOCK\_CONTAIN}$.
   - **P1**: Inputs $\{A, V, D\}$, $R = V + D$. Logic: $A=0 \rightarrow \text{MONITOR}$; $A=1 \land R \le 1 \rightarrow \text{RATE\_LIMIT}$; $A=1 \land R \ge 2 \rightarrow \text{BLOCK\_CONTAIN}$.
   - **P2**: Inputs $\{A, V, D, C\}$, $R = V + D$. Logic: $A=0 \rightarrow \text{MONITOR}$; $A=1 \land R \le 1 \land C=1 \rightarrow \text{RATE\_LIMIT}$; $A=1 \land R \le 1 \land C=0 \rightarrow \text{MONITOR}$; $A=1 \land R \ge 2 \land C=1 \rightarrow \text{BLOCK\_CONTAIN}$; $A=1 \land R \ge 2 \land C=0 \rightarrow \text{RATE\_LIMIT}$.
   - **Severity Weights**: `MONITOR = 0`, `RATE_LIMIT = 1`, `BLOCK_CONTAIN = 2`. `REDIRECT` is reserved and unexercised.
4. **Structural Monotonicity**:
   $d^{\text{UCR}} \le 0, d^{\text{ACR}} \le 0, d^{\text{ACS}} \le 0$ everywhere ($-0.5, -0.5, -1.0$ if $A=1 \land C=0$, else 0). Negative $\Delta\text{UCR}$ alone is a mathematical consequence of demotion on disagreement and is **never inferred as policy superiority**.
5. **Detector Inputs & Consensus**:
   - $A$: Primary Isolation Forest binary decision at validation quantile threshold $q=0.01$ ($S_{\text{IF}}(x) > \tau_{\text{IF}, d}$).
   - $C_s$: Binary agreement indicator $\mathbb{I}(\text{Decision}_{\text{IF}} == \text{Decision}_{\text{AE}, s})$.
   - AE Seeds: All 5 retained seeds $[42, 1337, 2026, 7, 99]$.
6. **Controlled Context Protocol**:
   - `CTX_LOW`: $V=0, D=0 \implies R=0$ (weight = 0.5 within unit).
   - `CTX_HIGH`: $V=1, D=1 \implies R=2$ (weight = 0.5 within unit).
   - Real-world context prevalence claim is **prohibited**.
7. **Primary Aggregation**:
   - Equal-device unweighted macro arithmetic mean ($\frac{1}{9}\sum_{d=1}^9$).
   - Attack weighting: 50% Gafgyt / 50% Mirai on 7 dual-family devices; 100% Gafgyt on Ennio and Samsung; equal subtype weighting within family.
8. **Dependence-Aware Resampling**:
   - Benign: Moving Block Bootstrap (MBB, $L=100$ rows, non-circular, length truncation to $n_d$). Evidence SHA: `70d2350ecbc921966a3dbe8e6b36ef97063d893eb98a728f3214a1a38481ae61`.
   - Attack: Stratified Subtype-Cluster Bootstrap (resampling $M_{df}$ subtype files with replacement within device/family strata).
   - Confidence Interval: 95% Percentile Bootstrap CI ($B=2000$).
   - Master RNG: `numpy.random.SeedSequence(20260817)`.
   - Matched Null Test: Row-level paired difference null-centering ($d_{i,s}^{\text{null}} = d_{i,s} - \bar{d}_{d,s}$) resampled with $L=100$ MBB.
9. **Claim Boundaries**:
   - `ACR_NONINFERIORITY_MARGIN = NONE_JUSTIFIED`, `NO_NONINFERIORITY_CLAIM_AUTHORIZED = TRUE`.
   - Latency: CPU scalar invocation only (`time.perf_counter_ns()`, 10k warmup, 100k timed, baseline subtraction).

---

## 3. Codebase Inventory & Classification

| Module / Component | Classification | Description & Action |
| :--- | :--- | :--- |
| `src/homenet_aiss/core/contract_loader.py` | `EXTEND` | Add `get_rq2_contract()` and schema validator helper for contract SHA verification. |
| `src/homenet_aiss/core/provenance.py` | `REUSE_AS_IS` | Environment fingerprinting and execution metadata capture. |
| `src/homenet_aiss/data/dataset_resolver.py` | `REUSE_AS_IS` | Locates raw N-BaIoT CSV files and validates partition paths. |
| `src/homenet_aiss/data/split_manager.py` | `REUSE_AS_IS` | Strict partition boundary resolver and row slice manager. |
| `src/homenet_aiss/data/preprocessing.py` | `REUSE_AS_IS` | Governed 7-step scaling pipeline with training-only statistics. |
| `src/homenet_aiss/models/isolation_forest.py` | `REUSE_AS_IS` | Primary IF model wrapper and score computation ($S = -\text{score\_samples}$). |
| `src/homenet_aiss/models/autoencoder.py` | `REUSE_AS_IS` | PyTorch Autoencoder wrapper for 5 seeds. |
| `src/homenet_aiss/evaluation/consensus.py` | `REUSE_AS_IS` | `DetectorConsensusEvaluator.compute_consensus` logic ($C = \mathbb{I}(\text{IF} == \text{AE})$). |
| `src/homenet_aiss/evaluation/thresholding.py` | `REUSE_AS_IS` | Quantile threshold extraction ($q=0.01$). |
| `src/homenet_aiss/ledger/evidence_recorder.py` | `REUSE_AS_IS` | Base append-only file and hash manifest recorder. |
| `src/homenet_aiss/policies/` | `NEW_MODULE_REQUIRED` | Policy primitives (`actions.py`, `context.py`, `evaluator.py`). |
| `src/homenet_aiss/evaluation/row_evaluator.py` | `NEW_MODULE_REQUIRED` | Matched row-level evaluator generating traffic unit records. |
| `src/homenet_aiss/evaluation/policy_metrics.py` | `NEW_MODULE_REQUIRED` | Hierarchical UCR/ACR/ACS metric calculator and macro aggregator. |
| `src/homenet_aiss/evaluation/resampling.py` | `NEW_MODULE_REQUIRED` | MBB, Stratified Subtype-Cluster Bootstrap, Percentile CI, and Null Test. |
| `src/homenet_aiss/ledger/rq2_evidence_ledger.py` | `NEW_MODULE_REQUIRED` | Sharded NPZ/compressed raw evidence writer and derived report generator. |
| `src/homenet_aiss/benchmarking/policy_latency.py`| `NEW_MODULE_REQUIRED` | CPU scalar policy evaluation latency benchmark. |
| `src/homenet_aiss/ledger/rq2_runner.py` | `NEW_MODULE_REQUIRED` | Development-validation pipeline runner with strict final-test guards. |

---

## 4. Architectural Decomposition

```
src/homenet_aiss/
├── policies/
│   ├── __init__.py
│   ├── actions.py           # Action enum (MONITOR=0, RATE_LIMIT=1, BLOCK_CONTAIN=2)
│   ├── context.py           # CTX_LOW, CTX_HIGH value objects (0.5 weights)
│   └── evaluator.py         # P0, P1, P2 deterministic rule functions
├── evaluation/
│   ├── detector_adapter.py  # Frozen Track A artifact loader & IF/AE signal extractor
│   ├── row_evaluator.py     # Matched row-level unit evaluator across (traffic, context, seed)
│   ├── policy_metrics.py    # UCR, ACR, ACS and equal-device hierarchical macro aggregator
│   └── resampling.py        # Dependence-aware MBB, subtype bootstrap, percentile CI, null test
├── benchmarking/
│   └── policy_latency.py    # Pure CPU scalar policy latency micro-benchmark
└── ledger/
    ├── rq2_evidence_ledger.py # Sharded NPZ raw evidence serializer & derived JSON builder
    └── rq2_runner.py          # Orchestration pipeline with development/formal execution modes
```

---

## 5. Proposed GSD Implementation Increments

### Increment 1: `RQ2-IMPL-01` — Policy Primitives and Controlled Context
- **Objective**: Implement core policy types, action enumerations, context value objects, and deterministic evaluation functions for P0, P1, and P2.
- **Files/Modules**:
  - `src/homenet_aiss/policies/actions.py`
  - `src/homenet_aiss/policies/context.py`
  - `src/homenet_aiss/policies/evaluator.py`
  - `tests/test_rq2_policy_primitives.py`
- **Acceptance Criteria**:
  - Truth table exhaustive tests match contract for P0, P1, P2 across all $(A, V, D, C)$ combinations.
  - Severity weights match: `MONITOR=0`, `RATE_LIMIT=1`, `BLOCK_CONTAIN=2`.
  - P0 ignores $V, D, C$; P1 ignores $C$; P2 differs from P1 only when $C=0$.
  - Structural monotonicity holds: $d^{\text{UCR}} \le 0, d^{\text{ACR}} \le 0, d^{\text{ACS}} \le 0$ everywhere.
  - No network actuation or live execution dependencies.

### Increment 2: `RQ2-IMPL-02` — Detector Signal Adapter and Matched Row Evaluator
- **Objective**: Implement adapter to load frozen Track A models/thresholds and evaluate matched row-level traffic units.
- **Files/Modules**:
  - `src/homenet_aiss/evaluation/detector_adapter.py`
  - `src/homenet_aiss/evaluation/row_evaluator.py`
  - `tests/test_rq2_row_evaluator.py`
- **Acceptance Criteria**:
  - Extracts $A$ from primary IF ($q=0.01$).
  - Extracts $C_s$ for all 5 AE seeds ($[42, 1337, 2026, 7, 99]$).
  - Evaluates each row under both `CTX_LOW` and `CTX_HIGH` for P0, P1, P2.
  - Produces structured unit evaluations preserving row indices and metadata without modifying raw features.

### Increment 3: `RQ2-IMPL-03` — Policy Metrics and Hierarchical Macro Aggregation
- **Objective**: Implement context-averaged unit metrics ($UCR_{i,s}, ACR_{i,s}, ACS_{i,s}$) and hierarchical macro aggregation.
- **Files/Modules**:
  - `src/homenet_aiss/evaluation/policy_metrics.py`
  - `tests/test_rq2_policy_metrics.py`
- **Acceptance Criteria**:
  - Benign macro aggregation: $row \rightarrow device \rightarrow macro$ (1/9 equal-device weighting).
  - Attack macro aggregation: $row \rightarrow subtype \rightarrow family \rightarrow device \rightarrow macro$ with 50/50 Gafgyt/Mirai (100% Gafgyt for Ennio/Samsung).
  - Unit paired differences match exact formulas: $d^{\text{UCR}} = \text{UCR}(P2) - \text{UCR}(P1)$, etc.

### Increment 4: `RQ2-IMPL-04` — Dependence-Aware Resampling and Matched Inference
- **Objective**: Implement Moving Block Bootstrap ($L=100$), Stratified Subtype-Cluster Bootstrap, Percentile CI ($B=2000$), and row-level null-centered MBB test.
- **Files/Modules**:
  - `src/homenet_aiss/evaluation/resampling.py`
  - `tests/test_rq2_resampling.py`
- **Acceptance Criteria**:
  - Non-circular MBB with uniform starting indices and length truncation to $n_d$.
  - Attack bootstrap preserves 80 device/family/subtype strata.
  - 95% Percentile Bootstrap CI ($B=2000$).
  - Master RNG `numpy.random.SeedSequence(20260817)` produces deterministic child streams.
  - Null test uses row-level null-centering per device ($d_{i,s}^{\text{null}} = d_{i,s} - \bar{d}_{d,s}$); returns $p=1.0$ if all zero, $p=\text{NA}$ if no units.

### Increment 5: `RQ2-IMPL-05` — Raw and Derived Evidence Ledger
- **Objective**: Implement chunked NPZ/compressed tabular raw evidence serialization and derived report generator.
- **Files/Modules**:
  - `src/homenet_aiss/ledger/rq2_evidence_ledger.py`
  - `tests/test_rq2_evidence_ledger.py`
- **Acceptance Criteria**:
  - Raw evidence stores all 26 required fields in chunked NPZ files per device/seed.
  - Derived report serializes point estimates, CIs, null test $p$-values, and Mean $\pm$ SD across seeds.
  - Append-only attempt lifecycle: `HN-AISS-R2-<YYYYMMDD>-<NNN>/attempt_<NNN>/`.
  - Collision rejection prevents overwriting existing attempts.

### Increment 6: `RQ2-IMPL-06` — Pure CPU Decision-Latency Micro-Benchmark
- **Objective**: Implement isolated CPU scalar policy evaluation latency benchmark.
- **Files/Modules**:
  - `src/homenet_aiss/benchmarking/policy_latency.py`
  - `tests/test_rq2_policy_latency.py`
- **Acceptance Criteria**:
  - Measures scalar `evaluate_policy(P, A, V, D, C)` using `time.perf_counter_ns()`.
  - 10,000 warmup runs, 100,000 timed evaluations, with null-timer baseline subtraction.
  - Excludes feature computation, preprocessing, detector inference, and network I/O.
  - Reports Mean, Median, and p99 in ns and $\mu$s.

### Increment 7: `RQ2-IMPL-07` — Development-Validation Integration Runner
- **Objective**: Implement end-to-end integration runner for `BENIGN_VALIDATION` (111,183 rows) with hard fail-closed final-test protection.
- **Files/Modules**:
  - `src/homenet_aiss/ledger/rq2_runner.py`
  - `tests/test_rq2_runner_dev_mode.py`
- **Acceptance Criteria**:
  - Runs full pipeline on `BENIGN_VALIDATION` in development mode.
  - Throws `FinalTestAccessBlockedError` if `BENIGN_FINAL_TEST` or `ATTACK_FINAL_TEST` is accessed.
  - Validates contract SHA `6a76ddfbc625d5815be3c7466b5052deb1436a48d6fa3177d4aa4cb78b283c09` at startup.

### Increment 8: `RQ2-IMPL-08` — Verification Suite and Human Execution Gate
- **Objective**: Verify end-to-end implementation correctness against contract criteria and establish the formal execution authorization gate.
- **Files/Modules**:
  - `tests/test_rq2_end_to_end_verification.py`
  - `research/gates/rq2-implementation-verification.json`
- **Acceptance Criteria**:
  - 100% test suite pass across all unit and integration tests.
  - Node contract validators pass cleanly.
  - Formal execution remains blocked until human reviewer authorizes `RQ2_FINAL_EXECUTION_AUTHORIZED`.

---

## 6. Raw Evidence Storage & Memory Strategy

### 6.1 Data Volume Estimation
- **Benign**: $111,193 \text{ rows} \times 2 \text{ contexts} \times 5 \text{ seeds} \times 3 \text{ policies} = 3,335,790 \text{ policy evaluations}$.
- **Attack**: $6,506,674 \text{ rows} \times 2 \text{ contexts} \times 5 \text{ seeds} \times 3 \text{ policies} = 195,200,220 \text{ policy evaluations}$.
- **Storage Recommendation**: Chunked NumPy compressed archives (`.npz`) per device and partition.
  - Binary decisions, actions, and weights are stored as `int8` / `float32`.
  - Total compressed raw storage estimate: $\approx 150 - 250 \text{ MB}$ (compared to $>15 \text{ GB}$ for uncompressed CSV).
  - Preserves exact row indices, metadata, and hashability.

### 6.2 Streaming & Memory Bounding
- Process one device partition at a time.
- Process attack files in chunks of 50,000 rows.
- Compute running metric accumulators and bootstrap sample summaries on-the-fly to maintain peak RAM $< 2 \text{ GB}$.

---

## 7. Risk Management & Unresolved Items

| Risk | Mitigation |
| :--- | :--- |
| Accidental final-test access during debugging | `SplitManager` and `RQ2Runner` enforce fail-closed checks against `ExecutionMode.DEVELOPMENT_VALIDATION`. |
| Random number generator divergence across OS / PyTorch | Master seed `20260817` with NumPy `SeedSequence` spawning dedicated child generators for every device, seed, and bootstrap replicate. |
| Excessive memory consumption on 6.5M attack rows | Chunked streaming evaluation and compact NPZ serialization. |
| Semantic conflation of consensus with confidence | Strict terminology assertions in test suite and derived reports. |

---

## 8. Summary of Next Actions
1. Await human authorization of this implementation plan.
2. Upon approval, begin **`RQ2-IMPL-01`** (Policy Primitives and Controlled Context).
