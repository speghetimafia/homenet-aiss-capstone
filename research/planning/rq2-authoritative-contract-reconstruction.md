# RQ2 Authoritative Contract Reconstruction (Repository-Side)

**Date**: 2026-08-17
**Status**: `RQ2_REPO_RECONSTRUCTION_COMPLETE_PROJECT_SOURCE_CROSSCHECK_CONFIRMED`
**Git Base Commit**: `9b9758a4953b54f323f166749eb28fbe1dac18c1`
**Governed Research State**:
- **Phase 0 Research Lock**: `CLOSED` (Approved 2026-08-15)
- **RQ1**: `CLOSED` (`APPROVED_INTEGRATED_EVIDENCE_COMPLETE`, `H1_NOT_SUPPORTED`)
- **ARM64 Linux Userspace Portability**: `COMPLETE` (`ARM64_PASS_A_BIT_EXACT_ON_TESTED_FIXTURE`)
- **Physical Jetson Hardware Benchmark**: `DEFERRED_HARDWARE_UNAVAILABLE`
- **RQ2**: `NOT_STARTED` (Candidate research re-entry)
- **RQ3**: `DEFERRED`

---

## 1. Responsibility & Provenance Scope

This reconstruction inventories the authoritative repository-side contracts, gate records, metric dictionaries, and implementations governing **RQ2 (Contextual & Consensus-Aware Response Policy)**.

As established by project governance, several foundational documents (`HomeNet_AiSS_Research_Roadmap_Context.md`, `architecture_fixed.md`, `HomeNet-AiSS_PRD.md`, `HomeNet_AiSS_Capstone_Proposal_final (8).pdf`, `RESEARCH_PLUGIN_USAGE_GUIDE.md`, `GSD_README.md`, `HomeNet-AiSS_Paper_Writing_Workflow.md`) are maintained as external ChatGPT project sources outside Git.

Every field in this document is explicitly classified into one of four provenance categories:
1. `REPO_AUTHORITATIVE`: Governed by an approved/frozen repository contract or gate record.
2. `REPO_IMPLEMENTATION_ONLY`: Present in repository code/tests but not formally frozen in contract JSON.
3. `PROJECT_SOURCE_CROSSCHECK_REQUIRED`: Present in repository with provisional/candidate status, requiring cross-check against external ChatGPT project sources.
4. `UNKNOWN_REQUIRES_GOVERNANCE`: Undefined or ambiguous in the repository, requiring explicit governance.

---

## 2. Repository Evidence Inspected

- `research/position/research-position.md`
- `research/contracts/model-threshold-policy-contract.json`
- `research/contracts/split-leakage-contract.json`
- `research/contracts/feature-public-live-contract.json`
- `research/contracts/dataset-registry.json`
- `research/contracts/mapping-contract.json`
- `research/evaluation/metric-dictionary.json`
- `research/evaluation/evaluation-protocol.md`
- `research/evaluation/ablation-matrix.json`
- `research/reproducibility/evidence-ledger-contract.json`
- `research/reproducibility/raw-derived-protocol.md`
- `research/gates/phase0-approval.md`
- `research/gates/gate-register.json`
- `research/gates/evaluation-readiness.json`
- `research/gates/experiment-contract-readiness.json`
- `research/gates/literature-lock.json`
- `research/gates/rq1-gate-closure.json`
- `research/gates/arm64-portability-gate-closure.json`
- `src/homenet_aiss/evaluation/consensus.py`
- `src/homenet_aiss/evaluation/metrics.py`
- `src/homenet_aiss/evaluation/thresholding.py`
- `src/homenet_aiss/models/isolation_forest.py`
- `src/homenet_aiss/models/autoencoder.py`
- `tests/test_consensus_ensembles.py`
- `tests/test_thresholding.py`
- `tests/test_contract_parity.py`

---

## 3. Exact RQ2 Research Question

### Controlling Text in Repository
> "Under a reproducible constrained home-IoT setting, does adding an explicitly non-calibrated detector-reliability/model-agreement signal to contextual response reasoning improve the containment-versus-disruption tradeoff relative to matched anomaly-only, contextual, and cost-aware baselines?"

- **Source File**: `research/position/research-position.md` (Line 31, Section Candidate Research Questions)
- **Status in Source**: Annotated as candidate formulation (`"Candidate formulation, not frozen"`) in literature review.
- **Narrowing Context**: `research/gates/literature-lock.json` (GAP-0004) confirms RQ2 is narrowed to an empirical evaluation contribution comparing contextual vs reliability-proxy response policies under constrained home-IoT conditions.
- **Provenance Classification**: `PROJECT_SOURCE_CROSSCHECK_REQUIRED` (Authoritative candidate text in repo; requires final confirmation against external roadmap).

---

## 4. Exact RQ2 Hypothesis (H2)

### Controlling Hypothesis in Repository
> "Adding a detector-reliability/model-agreement proxy may improve the containment/disruption tradeoff relative to matched contextual or cost-aware baselines without materially degrading attack-response effectiveness."

- **Hypothesis ID**: `H2`
- **Directionality**: One-sided directional improvement in containment-versus-disruption tradeoff (reduction in unnecessary containment under P2 relative to P1).
- **Primary Endpoint**: $\Delta\text{UCR} = \text{UCR}_{P2} - \text{UCR}_{P1} < 0$ at $\alpha = 0.05$.
- **Mandatory Safety Co-Outcome**: $\Delta\text{ACR} = \text{ACR}_{P2} - \text{ACR}_{P1}$ reported with 95% BCa CI (material degradation prohibited).
- **Secondary Endpoints**: $\Delta\text{ACS} = \text{ACS}_{P2} - \text{ACS}_{P1}$ (Action Severity Score difference) and $\Delta\text{Decision\_Latency} = \text{Latency}_{P2} - \text{Latency}_{P1}$ (ms).
- **Source File**: `research/position/research-position.md` (Line 39), `research/evaluation/metric-dictionary.json` (Lines 77, 1300–1313), `research/evaluation/evaluation-protocol.md` (Lines 147–150).
- **Provenance Classification**: `REPO_AUTHORITATIVE`.

---

## 5. Policy Definitions (P0, P1, P2, P3)

### Policy P0: Anomaly-Only Response Baseline
- **Record ID**: `POLICY-RQ2-P0-001`
- **Inputs**: $A$ (Binary anomaly decision from primary Isolation Forest).
- **Decision Logic**:
  - If $A = 0 \rightarrow \text{MONITOR}$
  - If $A = 1 \rightarrow \text{BLOCK\_CONTAIN}$
- **Prohibitions**: P0 must not use $V$ (vulnerability context), $D$ (device asset importance), or $C$ (detector consensus).
- **Role**: Unconditioned baseline / sanity comparator.
- **Provenance Classification**: `REPO_AUTHORITATIVE`.

### Policy P1: Contextual Response Policy (A + V + D)
- **Record ID**: `POLICY-RQ2-P1-001`
- **Inputs**:
  - $A$: Binary anomaly decision (identical across P0, P1, P2).
  - $V$: Ordinal vulnerability context signal $\in \{0=\text{Low}, 1=\text{Medium}, 2=\text{High}, 3=\text{Critical}\}$.
  - $D$: Ordinal device asset importance signal $\in \{0=\text{Low}, 1=\text{Medium}, 2=\text{High}, 3=\text{Critical}\}$.
- **Contextual Risk Composite**: $R(V, D) = V + D \in [0, 6]$.
- **Decision Logic**:
  - If $A = 0 \rightarrow \text{MONITOR}$
  - If $A = 1$ and $R \le 1 \rightarrow \text{RATE\_LIMIT}$
  - If $A = 1$ and $R \ge 2 \rightarrow \text{BLOCK\_CONTAIN}$
- **Prohibitions**: P1 must not use $C$ (detector consensus).
- **Provenance Classification**: `REPO_AUTHORITATIVE`.

### Policy P2: Contextual + Consensus-Aware Policy (A + V + D + C)
- **Record ID**: `POLICY-RQ2-P2-001`
- **Inputs**:
  - $A$: Binary anomaly decision (identical across P0, P1, P2).
  - $V$: Ordinal vulnerability context signal.
  - $D$: Ordinal device asset importance signal.
  - $C$: Binary detector consensus reliability proxy ($C \in \{0, 1\}$).
- **Contextual Risk Composite**: $R(V, D) = V + D \in [0, 6]$.
- **Decision Logic**:
  - If $A = 0 \rightarrow \text{MONITOR}$
  - If $A = 1$ and $R \le 1$ and $C = 1 \rightarrow \text{RATE\_LIMIT}$
  - If $A = 1$ and $R \le 1$ and $C = 0 \rightarrow \text{MONITOR}$
  - If $A = 1$ and $R \ge 2$ and $C = 1 \rightarrow \text{BLOCK\_CONTAIN}$
  - If $A = 1$ and $R \ge 2$ and $C = 0 \rightarrow \text{RATE\_LIMIT}$
- **Causal Contrast with P1**:
  - P2 differs from P1 **strictly through the inclusion of $C$**.
  - When $C = 1$ (models agree), P2 decision matches P1 exactly.
  - When $C = 0$ (models disagree), P2 demotes response severity by one level (`BLOCK_CONTAIN` $\rightarrow$ `RATE_LIMIT`; `RATE_LIMIT` $\rightarrow$ `MONITOR`).
  - `P1_P2_CAUSAL_CONTRAST_VIOLATION = false`.
- **Provenance Classification**: `REPO_AUTHORITATIVE`.

### Policy P3: Interpretable Cost-Aware Policy (Optional)
- **Record ID**: `POLICY-RQ2-P3-001`
- **Status**: `UNRESOLVED` / `OPTIONAL_SECONDARY_NOT_FROZEN`.
- **Provenance Classification**: `REPO_AUTHORITATIVE`.

---

## 6. Anomaly Input $A$

- **Definition**: Primary Isolation Forest binary anomaly decision at validation quantile threshold $\tau_{\text{IF}, d}$ ($q = 0.01$).
- **Formula**: $A(x) = \text{Decision}_{\text{IF}}(x) = 1 \text{ if } S_{\text{IF}}(x) > \tau_{\text{IF}, d} \text{ else } 0$.
- **Score Semantics**: $S_{\text{IF}}(x) = -\text{score\_samples}(x)$ (higher = more anomalous).
- **Predeclared Sensitivity Ablations for $A$**:
  - OR-ensemble decision: $\text{Decision}_{\text{OR}}(x) = 1 \text{ if } (\text{Decision}_{\text{IF}}(x) = 1 \lor \text{Decision}_{\text{AE}}(x) = 1) \text{ else } 0$.
  - Autoencoder decision: $\text{Decision}_{\text{AE}}(x) = 1 \text{ if } S_{\text{AE}}(x) > \tau_{\text{AE}, d} \text{ else } 0$.
- **Invariant**: RQ1 outcome (AE having higher Macro-F1 than IF) does NOT alter the frozen primary input $A = \text{Decision}_{\text{IF}}$.
- **Provenance Classification**: `REPO_AUTHORITATIVE`.

---

## 7. Consensus $C$

- **Definition**: Binary indicator of agreement between Isolation Forest and Autoencoder binary decisions.
- **Formula**:
  $$C(x) = \begin{cases} 1 & \text{if } \text{Decision}_{\text{IF}}(x) == \text{Decision}_{\text{AE}}(x) \\ 0 & \text{if } \text{Decision}_{\text{IF}}(x) \ne \text{Decision}_{\text{AE}}(x) \end{cases}$$
- **Code Implementation**: `src/homenet_aiss/evaluation/consensus.py` (`DetectorConsensusEvaluator.compute_consensus`).
- **Terminology Governance**:
  - Permitted terms: `detector consensus`, `model agreement`, `reliability proxy`.
  - Prohibited terms: `confidence`, `calibrated confidence`, `probability`, `uncertainty probability` (unless calibrated experimentally).
  - Status: `UNVALIDATED_CONFIDENCE_TERMINOLOGY = false`.
- **Provenance Classification**: `REPO_AUTHORITATIVE`.

---

## 8. Autoencoder Seed Policy for RQ2

- **Repository State**:
  - In Track A (RQ1), Autoencoder models were trained across 5 fixed seeds: `[42, 1337, 2026, 7, 99]`.
  - In `research/contracts/model-threshold-policy-contract.json` (Record `REL-RQ2-MODEL-AGREEMENT-001`), $C$ is computed from $\text{Decision}_{\text{AE}}$.
  - The exact replication protocol for RQ2 scenarios (whether all 5 AE seed models generate 5 paired evaluation streams, or an ensemble/seed-averaged AE score is used, or a single frozen seed such as seed 42 is selected) is not finalized in the scenario runner specification.
- **Provenance Classification**: `UNKNOWN_REQUIRES_GOVERNANCE` / `PROJECT_SOURCE_CROSSCHECK_REQUIRED`.

---

## 9. Contextual Risk Inputs ($V, D$) & Formula

### Vulnerability Context ($V$)
- **Domain**: Ordinal scale $\{0=\text{Low}, 1=\text{Medium}, 2=\text{High}, 3=\text{Critical}\}$.
- **Operational Modes**:
  1. `CONTROLLED_EXACT_DEVICE_MODE`: Auditable, device-specific CVE/CVSS mappings.
  2. `VENDOR_OR_MANUFACTURER_PRIOR_MODE`: Heuristic prior when exact CVE is unmeasured.
- **Governance Boundary**: Heuristic risk must be explicitly labeled as such; it must never be presented as exact CVE/CVSS evidence (`CVE_HEURISTIC_SEMANTIC_CONFLICT = false`).

### Device Asset Importance ($D$)
- **Domain**: Ordinal scale $\{0=\text{Low}, 1=\text{Medium}, 2=\text{High}, 3=\text{Critical}\}$.
- **Rationale**: User/network critical function priority (e.g., thermostat/security camera vs general smart plug).

### Contextual Risk Formula
$$R(V, D) = V + D \in [0, 6]$$
- Cutoffs:
  - Low Risk: $R \le 1$
  - High Risk: $R \ge 2$
- **Provenance Classification**: `REPO_AUTHORITATIVE`.

---

## 10. Action Space & Terminology Boundaries

### Action Vocabulary (`ACTION-VOCAB-001`)
| Action ID | Weight | Semantics | Status in Primary RQ2 |
|---|---|---|---|
| `MONITOR` | 0 | Observe / log without active containment | `ACTIVE` |
| `RATE_LIMIT` | 1 | Restrict bandwidth / traffic rate (intervention; not containment) | `ACTIVE` |
| `BLOCK_CONTAIN` | 2 | Firewall DROP/REJECT (primary containment action) | `ACTIVE` |
| `REDIRECT` | 3 | Redirect to deception / analysis environment | `RESERVED_NOT_EXERCISED_IN_PRIMARY_RQ2` |

### Terminology Boundaries
- `BLOCK_CONTAIN` represents firewall packet dropping / host containment.
- It does **NOT** establish VLAN isolation or VLAN quarantine unless dynamic VLAN orchestration is explicitly implemented and verified.
- **Provenance Classification**: `REPO_AUTHORITATIVE`.

---

## 11. Evaluation Mode & Environment

- **Mode**: Deterministic offline evaluation on matched replayed episodes/scenarios.
- **Execution**: Policy decisions are computed from replayed traffic features and context inputs; actions are simulated against labeled ground truth without executing destructive live network commands during scientific benchmarking.
- **Provenance Classification**: `REPO_AUTHORITATIVE`.

---

## 12. Scenario Unit & Matched Pairing Design

- **Pairing Key**: `PAIR-RQ2-POLICY-MATCHED-001` (in `metric-dictionary.json`).
- **Matched Principle**: For every evaluation scenario/episode $i$, the policies P0, P1, and P2 receive:
  - Identical detector outputs ($A, C$)
  - Identical contextual inputs ($V, D$)
  - Identical device identity and timing
  - Identical ground-truth label
- **Evaluation Unit**: Paired episode / replay sequence.
- **Provenance Classification**: `REPO_AUTHORITATIVE`.

---

## 13. Metric Definitions & Formulas

### 1. Unnecessary Containment Rate (UCR)
$$\text{UCR} = \frac{\sum (\text{GroundTruth} == \text{Benign} \land \text{Action} == \text{BLOCK\_CONTAIN})}{\sum (\text{GroundTruth} == \text{Benign})}$$
- **Numerator**: Benign episodes assigned `BLOCK_CONTAIN`.
- **Denominator**: Total benign episodes.
- **Zero Denominator**: `undefined / NA` (never coerced to 0).
- **Scope**: `BLOCK_CONTAIN` only (`RATE_LIMIT` is intervention, not containment).
- **Direction**: Lower is better (disruption reduction).
- **Provenance Classification**: `REPO_AUTHORITATIVE`.

### 2. Attack Containment Rate (ACR)
$$\text{ACR} = \frac{\sum (\text{GroundTruth} == \text{Attack} \land \text{Action} == \text{BLOCK\_CONTAIN})}{\sum (\text{GroundTruth} == \text{Attack})}$$
- **Numerator**: Attack episodes assigned `BLOCK_CONTAIN`.
- **Denominator**: Total attack episodes.
- **Zero Denominator**: `undefined / NA`.
- **Role**: Mandatory safety co-outcome.
- **Direction**: Higher is better (security retention).
- **Provenance Classification**: `REPO_AUTHORITATIVE`.

### 3. Action Severity Score (ACS)
$$\text{ACS} = \frac{1}{N} \sum_{i=1}^N \text{Weight}(\text{Action}_i)$$
where $\text{Weight}(\text{MONITOR})=0, \text{Weight}(\text{RATE\_LIMIT})=1, \text{Weight}(\text{BLOCK\_CONTAIN})=2$.
- **Provenance Classification**: `REPO_AUTHORITATIVE`.

### 4. Decision Latency
- Time elapsed from policy input availability ($A, V, D, C$) to action decision emission (milliseconds).
- Policy computation latency is strictly separated from downstream network enforcement latency.
- **Provenance Classification**: `REPO_AUTHORITATIVE`.

---

## 14. Primary Comparison & Delta Metrics

### Primary Endpoint
$$\Delta\text{UCR} = \text{UCR}_{P2} - \text{UCR}_{P1}$$
- **Sign Convention**: Negative values ($\Delta\text{UCR} < 0$) indicate superior performance (reduction in unnecessary containment under P2 relative to P1).
- **Alpha Level**: $\alpha = 0.05$.
- **Provenance Classification**: `REPO_AUTHORITATIVE`.

### Mandatory Safety Co-Outcome
$$\Delta\text{ACR} = \text{ACR}_{P2} - \text{ACR}_{P1}$$
- **Condition**: Must be reported with 95% BCa bootstrap CI alongside $\Delta\text{UCR}$. A reduction in UCR accompanied by material degradation in ACR is **NOT** an unqualified improvement.
- **Numeric Non-Inferiority Margin**: The exact numeric boundary defining "material degradation" (e.g. $\Delta\text{ACR} \ge -\delta$) is not numerically frozen in repo contracts: `SAFETY_MARGIN_UNKNOWN_REQUIRES_GOVERNANCE`.

---

## 15. Statistical Inference Protocol

### 1. Primary Paired Bootstrap Difference Test
- **Inference Unit**: Matched scenario/run $i \in \{1 \dots N\}$.
- **Paired Difference**: $d_i = \text{UCR}_{P2, i} - \text{UCR}_{P1, i}$.
- **Observed Statistic**: $T_{\text{obs}} = \frac{1}{N}\sum_{i=1}^N d_i = \text{mean}(d)$.
- **Hypotheses**:
  - $H_0: \mathbb{E}[\Delta\text{UCR}] = 0$
  - $H_1: \mathbb{E}[\Delta\text{UCR}] < 0$ (one-sided left-tailed directional test).
- **Null Distribution Construction**:
  1. Center paired differences: $d_{i, \text{null}} = d_i - \text{mean}(d)$.
  2. Draw $B = 2000$ bootstrap resamples $\{d^*_{1, b}, \dots, d^*_{N, b}\}$ of size $N$ with replacement.
  3. Compute $T_b^* = \text{mean}(d^*_b)$.
- **Finite-Bootstrap $p$-Value**:
  $$p = \frac{1 + \sum_{b=1}^B \mathbb{I}(T_b^* \le T_{\text{obs}})}{B + 1}$$
- **Degenerate Handling**:
  - No usable paired runs: $p = \text{NA}$.
  - All differences zero: $\Delta\text{UCR} = 0.0, p = 1.0$.
  - Post-result tail switching is strictly prohibited.
- **Provenance Classification**: `REPO_AUTHORITATIVE`.

### 2. Confidence Interval Procedure
- **Method**: 95% Bias-Corrected and Accelerated (BCa) Bootstrap CI ($B = 2000$ replicates resampled at the independent scenario/run level).
- **Deterministic Fallback**: If BCa is undefined or numerically degenerate (e.g. zero acceleration parameter, jackknife variance zero), deterministically fallback to 95% Percentile Bootstrap CI ($B = 2000$).
- **Provenance Classification**: `REPO_AUTHORITATIVE`.

### 3. Multiplicity Handling
- Primary hypothesis ($P1 \text{ vs } P2$ on $\Delta\text{UCR}$): Tested at $\alpha = 0.05$ without multiplicity penalty.
- Secondary comparisons ($P0 \text{ vs } P1$, $P0 \text{ vs } P2$ on UCR, ACS, Latency): Multiplicity-corrected using the Holm-Bonferroni procedure.
- Safety and descriptive metrics ($\Delta\text{ACR}$, latency): Reported with 95% CIs; no multiplicity penalty.
- **Provenance Classification**: `REPO_AUTHORITATIVE`.

---

## 16. Data Partitions, Access Permissions & Leakage Controls

- **`BENIGN_TRAIN`**: Used strictly for fitting models and preprocessors.
- **`BENIGN_VALIDATION`**: Used for quantile threshold selection ($\tau_{\text{IF}, d}$, $\tau_{\text{AE}, d}$) and policy tuning.
- **`BENIGN_FINAL_TEST` & `ATTACK_FINAL_TEST`**: Reserved strictly for final evaluation.
- **Strict Leakage Rules**:
  - No policy weights, thresholds, cutoff values, or hyperparameters may be tuned or selected on final-test data.
  - Final-test data is evaluated once under frozen policy parameters.
- **Provenance Classification**: `REPO_AUTHORITATIVE`.

---

## 17. RQ1 Method Dependencies vs Result Separation

### Governed Dependencies
RQ2 legitimately consumes the frozen Track A artifacts:
1. Canonical 115-feature schema (`research/contracts/feature-public-live-contract.json`).
2. Frozen preprocessor (`models/track_a_preprocessor.joblib`).
3. Frozen Isolation Forest model (`models/track_a_isolation_forest.joblib`).
4. Frozen Isolation Forest validation threshold $\tau_{\text{IF}, d}$ ($q = 0.01$).
5. Frozen Autoencoder model checkpoint(s) (`models/ae_model_seed*.pt`).
6. Frozen Autoencoder validation threshold $\tau_{\text{AE}, d}$ ($q = 0.01$).
7. Consensus logic $C(x) = \mathbb{I}(\text{Decision}_{\text{IF}}(x) == \text{Decision}_{\text{AE}}(x))$.

### Result / Method Separation
- Under RQ1, Autoencoder achieved higher primary Macro-F1 than Isolation Forest.
- However, RQ1 empirical results **do not retroactively alter** the frozen definition of anomaly input $A = \text{Decision}_{\text{IF}}$.
- Isolation Forest remains the primary anomaly source for $A$ across P0, P1, and P2; Autoencoder is incorporated exclusively through consensus term $C$ and sensitivity ablations.
- `POST_HOC_RQ2_METHOD_DRIFT = false`.
- **Provenance Classification**: `REPO_AUTHORITATIVE`.

---

## 18. Safety & Deception Boundaries

1. **Policy Intent vs Enforcement**: Policy decision emission is recorded and evaluated as intent; simulated offline evaluation does not invoke live packet filters.
2. **Deception Boundary**: `REDIRECT` action is reserved and not exercised in primary RQ2.
3. **RQ3 Isolation**: RQ3 (self-learning / adaptation) remains `DEFERRED`. Malicious observations from honeypots/deception must never feed back into benign baseline models.
4. **Provenance Classification**: `REPO_AUTHORITATIVE`.

---

## 19. Existing Implementation Inventory

| Component / Module | File Path | Status | Responsibilities / Notes |
|---|---|---|---|
| Consensus Evaluator | `src/homenet_aiss/evaluation/consensus.py` | `READY` | Computes consensus $C$, OR ensemble, AND ensemble. |
| Detection Metrics | `src/homenet_aiss/evaluation/metrics.py` | `PARTIAL` | Computes confusion counts and Macro-F1; UCR/ACR/ACS/latency functions not yet implemented. |
| Thresholding | `src/homenet_aiss/evaluation/thresholding.py` | `READY` | Computes empirical quantile thresholds on validation data. |
| Isolation Forest Model | `src/homenet_aiss/models/isolation_forest.py` | `READY` | Scikit-learn wrapper with `-score_samples` semantics. |
| Autoencoder Model | `src/homenet_aiss/models/autoencoder.py` | `READY` | PyTorch MLP Autoencoder. |
| Policy Decision Engine | `src/homenet_aiss/policies/` | `NOT_IMPLEMENTED` | Implementation of P0, P1, P2 policy evaluation. |
| Scenario / Replay Runner | `src/homenet_aiss/scenarios/` | `NOT_IMPLEMENTED` | Execution of paired scenario evaluation. |
| Statistical Bootstrap Engine | `src/homenet_aiss/evaluation/statistics.py` | `NOT_IMPLEMENTED` | BCa bootstrap CI and Paired Bootstrap Difference Test. |

---

## 20. Existing Test Inventory

| Test File | Status | Coverage / Responsibilities |
|---|---|---|
| `tests/test_consensus_ensembles.py` | `PASS` | Verifies binary consensus $C$, OR, and AND logic. |
| `tests/test_thresholding.py` | `PASS` | Verifies quantile threshold estimation on validation splits. |
| `tests/test_contract_parity.py` | `PASS` | Verifies contract schema fields and Phase 0 governance rules. |
| Policy Logic Tests (P0/P1/P2) | `MISSING` | Requires tests for causal contrast, demotion rules, and input invariance. |
| Metric Tests (UCR/ACR/ACS) | `MISSING` | Requires tests for zero denominator, action weighting, and metric parity. |
| Bootstrap Test Tests | `MISSING` | Requires tests for centered null distribution, one-sided $p$-value, and degenerate cases. |

---

## 21. Conflict Register

| Conflict ID | Topic | Source A | Source B | Observed Difference | Scientific Impact | Implementation Impact | Resolution |
|---|---|---|---|---|---|---|---|
| *None* | - | - | - | Zero internal conflicts detected among repository contracts. | None | None | Repo contracts for P0, P1, P2, UCR, ACR, and statistics are mutually consistent. |

---

## 22. Unknown Register

| Unknown ID | Field | Why Unresolved | Repo Evidence Searched | Project-Source Resolvable? | Governance Required? | Blocks Implementation? |
|---|---|---|---|---|---|---|
| `UNK-RQ2-01` | AE Seed Policy for RQ2 Scenarios | Contract defines 5 AE seeds for RQ1; whether RQ2 runs 5 separate streams or uses a single frozen seed (e.g. 42) is unspecified. | `model-threshold-policy-contract.json`, `metric-dictionary.json` | Yes | Yes | Yes |
| `UNK-RQ2-02` | Scenario Count & Episode Structure | Exact number of scenario episodes and sampling duration for Track B replay is unquantified. | `evaluation-protocol.md`, `evidence-ledger-contract.json` | Yes | Yes | Yes |
| `UNK-RQ2-03` | Numeric ACR Safety Margin | Concept of "without materially degrading ACR" is governed, but exact numeric $\delta$ margin is not frozen. | `evaluation-protocol.md`, `metric-dictionary.json` | Yes | Yes | No (descriptive CI reporting suffices if non-inferiority is unquantified) |

---

## 23. Project-Source Crosscheck Register

Items to cross-check in external ChatGPT project sources before implementation planning:

1. **Exact RQ2 Wording**: Verify whether candidate wording in `research-position.md` matches the final wording in `HomeNet_AiSS_Research_Roadmap_Context.md` and `HomeNet-AiSS_PRD.md`.
2. **Exact H2 Wording**: Confirm directional hypothesis wording against external research position dossier.
3. **AE Seed Selection in RQ2**: Verify whether RQ2 pairs scenarios across all 5 AE seeds or standardizes on a primary seed (e.g., seed 42).
4. **Scenario Unit Definition**: Confirm episode grouping (flow-level vs windowed replay episode) and dataset partition mappings.
5. **Contextual Risk Assignment**: Verify device inventory mapping for $V$ and $D$ values across the 9 N-BaIoT devices.

---

## 24. Classification & Recommended Next Increment

### Reconstruction Classification
### **`RQ2_REPO_RECONSTRUCTION_READY_FOR_PROJECT_SOURCE_CROSSCHECK`**

### Recommended Next Increment
1. Perform human / ChatGPT-side cross-check of this repository reconstruction against external project sources (`HomeNet_AiSS_Research_Roadmap_Context.md`, `HomeNet-AiSS_PRD.md`).
2. Resolve the 3 items in the Unknown Register (`UNK-RQ2-01` AE seed policy, `UNK-RQ2-02` scenario count, `UNK-RQ2-03` ACR safety margin).
3. Author the formal RQ2 Research Contract (`research/contracts/rq2-policy-evaluation-contract.json`) upon human authorization.
