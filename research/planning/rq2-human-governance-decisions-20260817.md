# RQ2 Human Governance Decisions & Methodological Lineage Record

**Date**: 2026-08-17
**Status**: `GOVERNANCE_DECISIONS_RECORDED`
**Base Commit**: `e88b07dadd00c4dfdde2d55589d9a00b952162d6`
**Governed Research State**:
- RQ1: `CLOSED` (`APPROVED_INTEGRATED_EVIDENCE_COMPLETE`, `H1_NOT_SUPPORTED`)
- ARM64 Portability: `COMPLETE` (`ARM64_PASS_A_BIT_EXACT_ON_TESTED_FIXTURE`)
- Physical Jetson Benchmark: `DEFERRED_HARDWARE_UNAVAILABLE`
- RQ2: `NOT_STARTED` (No implementation or experiments authorized)
- RQ3: `DEFERRED`

---

## 1. Authoritative Human Decisions Recorded

### Decision 1: Autoencoder Seed Policy (APPROVED WITH CLARIFICATION)
* **Policy**: `RQ2_AE_SEED_POLICY = ALL_FIVE_RETAINED_SEEDS`
* **Retained Seeds**: `[42, 1337, 2026, 7, 99]`
* **Protocol**:
  - For each seed $s$, compute consensus $C_s(x) = \mathbb{I}(\text{Decision}_{\text{IF}}(x) == \text{Decision}_{\text{AE}, s}(x))$.
  - Evaluate the exact same matched scenario population separately under each seed model realization.
  - Compute $\Delta\text{UCR}_s, \Delta\text{ACR}_s, \Delta\text{ACS}_s$, latency, and governed CIs/tests per seed.
  - Report seed-level results along with sample $\text{Mean} \pm \text{SD}$ across the 5 model realizations.
* **Prohibitions**:
  - `SEED_CHERRY_PICKING_PROHIBITED`: No best-seed reporting or selecting seed 42 as representative.
  - `SEED_REALIZATIONS_NOT_INDEPENDENT_TRAFFIC_EPISODES`: Repeated seed evaluations of the same traffic episode are model variations, not independent traffic observations. No majority-vote pooling across seeds.

### Decision 2: Primary Controlled Context Protocol (APPROVED)
* **Regimes**:
  - `CTX_LOW`: $V = 0, D = 0 \implies R = 0$
  - `CTX_HIGH`: $V = 1, D = 1 \implies R = 2$
* **Within-Traffic-Unit Weighting**: $0.5 \text{ (LOW)} + 0.5 \text{ (HIGH)}$
* **Claim Boundary**: `REAL_WORLD_CONTEXT_PREVALENCE_NOT_CLAIMED` (50/50 is an experimental coverage protocol across policy branches, NOT a real-world prevalence estimate).

### Decision 3: ACR Safety Criterion (PARTIALLY APPROVED / CLAIM RULE REJECTED)
* **Approved**: $\Delta\text{ACR} = \text{ACR}(P2) - \text{ACR}(P1)$ is a mandatory safety co-outcome reported with 95% BCa CI.
* **Rejected Claim Rule**: Reject the assumption that "CI includes zero $\implies$ no material degradation / full H2 supported" (absence of evidence is not evidence of non-inferiority).
* **Status**: `ACR_NONINFERIORITY_MARGIN = NONE_JUSTIFIED`, `NO_POST_HOC_ACR_MARGIN_ALLOWED = TRUE`, `NO_NONINFERIORITY_CLAIM_AUTHORIZED = TRUE`.
* **Resolution**: Targeted academic literature search confirmed no transferable standardized non-inferiority margin for attack containment exists in intrusion-response literature. Therefore, claims must remain descriptive without formal "non-inferior / comparable" terminology.

### Decision 4: Hypothesis Lineage (APPROVED)
* **Status**: `HYPOTHESIS_LINEAGE_CONFIRMED`
* **Lineage Mapping**:
  - `ROADMAP_WORKING_H2 = SUPERSEDED_BY_PHASE0_NARROWING`
  - `ROADMAP_WORKING_H3 = INCORPORATED_IN_FINAL_RQ2_POLICY_HYPOTHESIS`
* **Controlling Wording**: The Phase-0 repository wording is confirmed as the approved synthesis of working H2 and H3.

### Decision 5: Cost-Aware Baseline & RQ2 Wording (APPROVED)
* **Status**: `RQ2_WORDING_COST_AWARE_BASELINE_MISMATCH = RESOLVE_BY_WORDING_NARROWING`
* **Policy Scope**: Primary evaluation consists of $P0, P1, P2$ with primary contrast $P1 \text{ vs } P2$. P3 is not in primary RQ2.

### Decision 6: Scenario Unit (APPROVED)
* **Status**: `SCENARIO_UNIT = ROW_LEVEL`
* **Rationale**: N-BaIoT rows are continuous rolling-window feature vectors without session boundaries. Row-level evaluation directly matches detector inference and metric definitions while avoiding arbitrary window length $W$.

### Decision 7: Structural Monotonicity & Scientific Interpretation (APPROVED)
* **Status**: `RQ2_UCR_REDUCTION_STRUCTURALLY_MONOTONE_UNDER_P2 = TRUE`
* **Scientific Rule**: `RQ2_POLICY_SUPERIORITY_NOT_INFERRED_FROM_DELTA_UCR_ALONE = TRUE`
* **Interpretation**: Because P2 strictly demotes P1 actions when $C=0$, $\Delta\text{UCR} \le 0$ and $\Delta\text{ACR} \le 0$ are structurally enforced. The primary scientific result is the empirical trade-off between unnecessary containment reduction ($\Delta\text{UCR}$) and attack containment reduction ($\Delta\text{ACR}$).

### Decision 8: Exact Dependence-Aware Resampling Protocol (CORRECTED & FROZEN)
* **Status**: `RQ2_DEPENDENCE_AWARE_RESAMPLING_AMENDMENT_RECORDED = TRUE`
* **Amendment Reference**: `AMEND-RQ2-STAT-20260817-002` (superseding `001`)
* **Audit Reference**: `AUDIT-RQ2-RESAMPLING-20260817-001`
* **Benign Resampling**: Moving Block Bootstrap (MBB) with globally frozen block length $L = 100$ rows (derived from `BENIGN_VALIDATION` autocorrelation decay, persisted in `research/analysis/rq2-benign-validation-dependence-analysis-20260817.json`).
* **Attack Resampling**: Stratified subtype-cluster bootstrap over available subtypes within device/family strata (persisted in `research/analysis/rq2-attack-cluster-inventory-20260817.json`).
* **CI & Null Test**: 95% Percentile Block Bootstrap CI ($B = 2000$, RNG seed `20260817`); exact row-level null-centered MBB test.
* **Decision Latency**: Scalar policy-rule invocation timing with null-timer baseline subtraction.
