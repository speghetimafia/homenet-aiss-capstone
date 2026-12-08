# RQ2 Project-Source Cross-Check & Governance Audit Record

**Date**: 2026-08-17  
**Status**: `CORE_DESIGN_CROSSCHECK = CONFIRMED`  
**Base Commit**: `9b9758a4953b54f323f166749eb28fbe1dac18c1`  
**Governed Research State**:
- RQ1: `CLOSED` (`APPROVED_INTEGRATED_EVIDENCE_COMPLETE`, `H1_NOT_SUPPORTED`)
- ARM64 Portability: `COMPLETE` (`ARM64_PASS_A_BIT_EXACT_ON_TESTED_FIXTURE`)
- Physical Jetson Benchmark: `DEFERRED_HARDWARE_UNAVAILABLE`
- RQ2: `NOT_STARTED` (Implementation not authorized; contract preparation only)
- RQ3: `DEFERRED`

---

## 1. Project-Source Cross-Check Summary

A joint review comparing the repository-side reconstruction against external ChatGPT project sources (`HomeNet_AiSS_Research_Roadmap_Context.md`, `architecture_fixed.md`, `HomeNet-AiSS_PRD.md`, `HomeNet_AiSS_Capstone_Proposal_final (8).pdf`, `RESEARCH_PLUGIN_USAGE_GUIDE.md`, `GSD_README.md`, `HomeNet-AiSS_Paper_Writing_Workflow.md`) has been performed.

### Confirmed Core Design Elements
1. **Policy Structure**:
   - `P0`: Anomaly-only baseline ($A$).
   - `P1`: Contextual response ($A + V + D$).
   - `P2`: Contextual plus detector consensus ($A + V + D + C$).
2. **Primary Inferential Contrast**: `P1 vs P2` (isolating the marginal contribution of consensus term $C$).
3. **Primary Anomaly Source**: $A = \text{Decision}_{\text{IF}}$ at validation quantile threshold $q = 0.01$ (unaltered by RQ1 empirical outcome).
4. **Consensus Reliability Proxy**: $C(x) = \mathbb{I}(\text{Decision}_{\text{IF}}(x) == \text{Decision}_{\text{AE}}(x))$. Terminology is strictly `detector consensus` / `model agreement` / `reliability proxy`; not unvalidated `confidence` or `probability`.
5. **Contextual Risk Inputs**: Ordinal $V, D \in \{0, 1, 2, 3\}$ with composite risk score $R(V, D) = V + D \in [0, 6]$.
6. **Action Vocabulary**: `MONITOR` (0), `RATE_LIMIT` (1), `BLOCK_CONTAIN` (2). `REDIRECT` (3) is reserved and unexercised.
7. **Action Semantics**: `BLOCK_CONTAIN` represents firewall packet drop / host containment; it does NOT imply VLAN isolation or VLAN quarantine.
8. **Evaluation Mode**: Deterministic offline evaluation on matched replayed scenario episodes (`PAIR-RQ2-POLICY-MATCHED-001`).
9. **Primary Metrics**:
   - $\text{UCR} = \frac{\sum (\text{Benign} \land \text{BLOCK\_CONTAIN})}{\sum \text{Benign}}$ (Primary endpoint: $\Delta\text{UCR} = \text{UCR}_{P2} - \text{UCR}_{P1} < 0$).
   - $\text{ACR} = \frac{\sum (\text{Attack} \land \text{BLOCK\_CONTAIN})}{\sum \text{Attack}}$ (Mandatory safety co-outcome: $\Delta\text{ACR} = \text{ACR}_{P2} - \text{ACR}_{P1}$).
   - $\text{ACS} = \frac{1}{N}\sum \text{Weight}(\text{Action}_i)$.
   - $\text{Decision Latency}$ (ms).
10. **Statistical Protocol**: One-sided Paired Bootstrap Difference Test on centered null distribution ($B = 2000$) and 95% BCa Bootstrap CI (with percentile fallback).
11. **Partition Isolation**: Strict prohibition of threshold, weight, or policy tuning on final-test data.
12. **RQ3 Isolation**: RQ3 adaptation remains deferred; no feedback of honeypot observations into benign models.

---

## 2. Hypothesis Lineage Audit

### Roadmap Working Hypotheses
- **Working H2 (Roadmap)**: *"Contextual risk fusion will rank attack severity more effectively than anomaly score alone."*
- **Working H3 (Roadmap)**: *"Adding detector-consensus gating to the response policy will reduce false-positive containment compared with threshold-only response while maintaining comparable attack-containment effectiveness."*

### Phase-0 Approved Research-Position Hypothesis (H2)
- **Approved Wording**: *"Adding a detector-reliability/model-agreement proxy may improve the containment/disruption tradeoff relative to matched contextual or cost-aware baselines without materially degrading attack-response effectiveness."*

### Lineage Resolution
1. **Narrowing & Merger**: During Phase 0 literature synthesis and research-position locking, working H2 (contextual risk) and working H3 (consensus gating) were merged and narrowed into a single primary response-policy research question (RQ2) and hypothesis (H2).
2. **Component Roles**:
   - The contextual contribution of working H2 is evaluated via secondary comparison $P0 \text{ vs } P1$.
   - The consensus contribution of working H3 is evaluated via primary comparison $P1 \text{ vs } P2$ on $\Delta\text{UCR}$ and $\Delta\text{ACR}$.
3. **Lineage Status**:
   - `ROADMAP_WORKING_H2 = SUPERSEDED_BY_PHASE0_NARROWING`
   - `ROADMAP_WORKING_H3 = INCORPORATED_IN_FINAL_RQ2_HYPOTHESIS`
   - `FINAL_RQ2_HYPOTHESIS = "Adding a detector-reliability/model-agreement proxy may improve the containment/disruption tradeoff relative to matched contextual or cost-aware baselines without materially degrading attack-response effectiveness."`
   - `RQ2_HYPOTHESIS_LINEAGE_STATUS = RECONCILED_AND_CONFIRMED`
