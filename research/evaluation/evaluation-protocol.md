# Evaluation Protocol

artifact_status: NON-FINAL
contract_status: proposed_frozen
engineering_acceptance_status: pending
research_gate_status: pending
hypothesis_outcome: not_evaluated
decision_evidence.research_gate: []
decision_evidence.hypothesis: []

Plan 00-04 Task 2 defines the proposed evaluation, aggregation, statistical-decision, and ablation protocol before final outcomes exist. It does not run experiments, generate metrics, claim a detector or policy winner, support or reject a hypothesis, or approve the Phase 0 research gate.

## Matched Episode Tracer

Preserved tracer episode ID: `EVAL-EP-RQ2-MATCHED-P1-P2-001`

Preserved pairing key: `PAIR-RQ2-POLICY-MATCHED-001`

Tracer comparison:

- `POLICY-RQ2-P1-001`: contextual anomaly plus vulnerability plus device-importance policy (`A+V+D`).
- `POLICY-RQ2-P2-001`: contextual anomaly plus vulnerability plus device-importance plus non-calibrated detector-consensus/model-agreement reliability proxy (`A+V+D+C`).

Pairing means the same underlying frozen evaluation evidence, not merely the same dataset. Records must not be paired if they differ in scenario/group, flow/session group, model configuration, preprocessing, threshold, split role, or seed/run identity.

## Selection And Final-Test Boundary

The protocol references `SPLIT-IOT23-V2-PROPOSED-001` and the Plan 00-03 split/leakage contract:

- Training: learned preprocessing and model fitting only where the split contract permits it.
- Validation: model, threshold, reliability-proxy, and policy selection only where the split contract permits it.
- Final test or locked evaluation role: evaluation only after freeze.

Final-test evidence must not select preprocessing, features, model configuration, threshold, detector-consensus/model-agreement reliability proxy, policy parameters, ablations, statistical tests, response-utility assumptions, or adaptation mechanisms.

Any later statistical-protocol change must record rationale, impact assessment, methodology-change record, and whether final evidence had already been inspected. Tests must not be revised because p-values or effects are unfavorable.

## Metric Families

The complete Task 2 metric dictionary is in `research/evaluation/metric-dictionary.json`.

Detection metrics:

- `MET-DETECT-CONFUSION-COUNTS-001`
- `MET-DETECT-PRECISION-001`
- `MET-DETECT-RECALL-TRACE-001`
- `MET-DETECT-FPR-001`
- `MET-DETECT-F1-001`
- `MET-DETECT-PR-AUC-001`
- `MET-DETECT-ROC-AUC-001`

Response-policy metrics:

- `MET-POLICY-BENIGN-FALSE-CONTAIN-001`
- `MET-POLICY-BENIGN-INTERVENTION-001`
- `MET-POLICY-UNNECESSARY-ACTION-BURDEN-001`
- `MET-POLICY-ATTACK-CONTAIN-EFFECT-TRACE-001`
- `MET-POLICY-MISSED-CONTAINMENT-001`
- `MET-POLICY-DELAYED-CONTAINMENT-001`
- `MET-POLICY-DECISION-LATENCY-001`
- `MET-POLICY-ACTION-REQUEST-LATENCY-001`
- `MET-POLICY-ACTION-UTILITY-ERROR-UNRESOLVED-001`

Systems/resource metrics:

- `MET-SYSTEM-DETECTION-LATENCY-001`
- `MET-SYSTEM-END-TO-END-LATENCY-001`
- `MET-SYSTEM-THROUGHPUT-001`
- `MET-SYSTEM-CPU-UTILIZATION-001`
- `MET-SYSTEM-MEMORY-001`
- `MET-SYSTEM-QUEUE-DEPTH-001`
- `MET-SYSTEM-PACKET-DROP-001`
- `MET-SYSTEM-FLOW-LOSS-RATE-001`
- `MET-SYSTEM-STORAGE-GROWTH-001`
- `MET-SYSTEM-EVENT-PROCESSING-RATE-001`
- `MET-SYSTEM-JETSON-FEASIBILITY-001`

Accuracy is not retained as a required Task 2 metric because class imbalance and response-burden interpretation make it insufficient without a separately justified role.

## Aggregation Hierarchy

Supported aggregation levels are:

- micro aggregation: pool eligible counts before rate computation;
- macro aggregation: compute subgroup metrics first, then average defined subgroup values;
- per-device;
- per-device-class;
- per-attack-family;
- per-dataset;
- per-run/seed.

Macro averages must list contributing units and undefined units. A device, family, dataset, or run with no eligible denominator is reported as undefined/not-applicable and is not silently converted to zero.

Rates from unequal denominators must not be averaged silently. Count-pooled micro values and equal-unit macro values answer different questions and must be labeled distinctly.

## Response-Utility Boundary

Attack/benign labels are not unique response-action ground truth. Attack labels may define eligibility for detection and attack-effectiveness metrics, but a malicious label alone must not assert that `BLOCK_CONTAIN` or `REDIRECT` is the single objectively correct action.

Current action handling:

- `MONITOR`: observation only.
- `RATE_LIMIT`: intervention; containment effectiveness depends on approved attack/action semantics and is not automatically equivalent to `BLOCK_CONTAIN`.
- `BLOCK_CONTAIN`: containment action under the scientific action vocabulary.
- `REDIRECT`: containment or analysis action only when the approved action semantics mark it applicable.

Any response-utility or action-cost comparison must reference `POLICY-COST-SEVERITY-001`. Numeric costs, severity weights, and correct-action utility remain unresolved.

## Latency Boundaries

Latency metrics must keep timestamp boundaries distinct:

- detection latency: feature vector available -> detector output available;
- decision latency: policy input available -> policy action decision emitted;
- action-request latency: policy decision emitted -> actuator/action request submitted;
- enforcement latency: action request accepted -> enforcement confirmed, deferred to later implementation;
- end-to-end mitigation latency: approved episode start -> approved mitigation end, only if boundaries are identical across compared systems.

Negative latencies, reversed timestamps, missing timestamps, and incompatible clock domains are invalid and must not be accepted.

## Resource Aggregation

Resource metrics must record:

- sample interval;
- monitoring tool/source;
- warm-up interval;
- steady-state interval;
- aggregation per experiment/run;
- mean, median, quantiles, and max/peak where meaningful;
- missing sample count;
- monitor failure status.

Load points and operating-envelope thresholds remain unresolved. Traffic rate, packet rate, flow rate, and event processing rate are distinct and must declare units.

## Statistical Decision Protocol

Statistical inference follows a predeclared, assumption-driven hierarchy before final outcome inspection:

### RQ1 Aggregation Order
1. For each seed s in [42, 1337, 2026, 7, 99]:
   - Compute F1_{d, s} separately for each of the 9 devices (d = 1 .. 9).
   - Compute unweighted arithmetic mean: Macro_F1_s = (1 / 9) * sum_{d=1}^9 F1_{d, s}.
2. Summarize the 5 seed-level values using Mean +- SD. Best-seed reporting is prohibited.

### RQ2 Inferential Hierarchy
- **Primary Hypothesis Endpoint**: Delta_UCR = UCR_P2 - UCR_P1 tested at alpha = 0.05 (negative = less unnecessary containment).
- **Mandatory Safety Co-Outcome**: Delta_ACR = ACR_P2 - ACR_P1 reported with 95% BCa CI. Lowering UCR while materially degrading ACR is not an unqualified improvement.
- **Secondary Outcomes**: Delta_ACS and Delta_Decision_Latency.

### Confidence Intervals & Statistical Tests
- **Primary CI Procedure**: 95% Bias-Corrected and Accelerated (BCa) Bootstrap CI (B = 2000 replicates resampled at the independent paired scenario/run level).
- **Deterministic CI Fallback**: If BCa is undefined or numerically degenerate, fallback deterministically to Percentile Bootstrap CI (B = 2000).
- **Primary Paired Test**: Paired Bootstrap Difference Test for Delta_UCR:
  - *Inference Unit*: matched scenario/run i in {1 .. N}.
  - *Paired Difference*: d_i = UCR_P2,i - UCR_P1,i.
  - *Observed Statistic*: T_obs = (1 / N) * sum_{i=1}^N d_i.
  - *Hypotheses*: H0: E[Delta_UCR] = 0 vs H1: E[Delta_UCR] < 0 (one-sided predeclared directional test).
  - *Null Construction*: Centered differences d_{i, null} = d_i - mean(d). For B = 2000 resamples of size N, calculate T_b^* = mean(resample).
  - *Finite-Bootstrap p-value*: p = (1 + count(T_b^* <= T_obs)) / (B + 1).
  - *Degenerate Handling*: Zero usable runs -> p = NA; all differences zero -> Delta_UCR = 0.0, p = 1.0. Post-result tail switching prohibited.
- **Secondary Non-Parametric Test**: Wilcoxon signed-rank uses Pratt zero-difference handling and average tie ranks.
- **Multiplicity Correction**: Primary P1 vs P2 tested at alpha = 0.05; secondary comparisons (P0 vs P1, P0 vs P2) corrected using Holm-Bonferroni.

## Precision And Tied Results

Machine precision and presentation precision are separate.

- Raw calculations preserve full stored precision.
- Rounding is presentation-only.
- Rounded values must not feed statistical tests.
- Stable reporting order for ties may use declared comparator order or stable IDs.
- Stable ordering must not imply a winner when values are equal or indistinguishable at reported precision.

## Manuscript Claim Linkage

Later claim examples and required evidence:

- "reduced benign false containment" requires paired comparator, metric definition, effect estimate, interval where meaningful, experiment IDs, and raw/derived refs.
- "significantly reduced" requires an approved inferential statistical result.
- "lower" may be descriptive if clearly presented as observed under evaluated conditions.

No claims are made in Task 2.

## Evidence Links

- `research/evaluation/metric-dictionary.json`
- `research/evaluation/ablation-matrix.json`
- `research/reproducibility/evidence-ledger-contract.json`
- `research/reproducibility/raw-derived-protocol.md`
- `research/gates/evaluation-readiness.json`
- `research/contracts/split-leakage-contract.json`
- `research/contracts/model-threshold-policy-contract.json`

## Gate References

- `EVAL-GATE-00`
- `EXP-GATE-00`
- `SPLIT-IOT23-V2-PROPOSED-001`
- `THR-RQ1-RQ2-VALIDATION-001`
- `POLICY-RQ2-P0-001`
- `POLICY-RQ2-P1-001`
- `POLICY-RQ2-P2-001`
- `POLICY-RQ2-P3-001`
- `REL-RQ2-MODEL-AGREEMENT-001`
- `POLICY-COST-SEVERITY-001`

## Status Separation

Engineering acceptance means this protocol passed its file and validation checks. It does not establish research-gate approval, hypothesis support, scientific validation, publication evidence, or paper claim validation.
