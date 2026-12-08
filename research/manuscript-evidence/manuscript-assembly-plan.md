# HomeNet-AiSS Manuscript Assembly Plan (Springer Nature Format)

**Document ID:** `MANUSCRIPT-ASSEMBLY-PLAN-20260820`
**Target Venue Template:** Springer Nature Standard Journal Template (`sn-article.tex`, `sn-bibliography.bib`)
**Canonical Manuscript Location:** Supervisor's Shared Overleaf Project
**Local Workspace Classification:** `NON_CANONICAL_MANUSCRIPT_STAGING`

---

## 1. Overleaf Synchronization & Canonical Boundary

> [!IMPORTANT]
> - **Source of Truth for Evidence:** The HomeNet-AiSS GitHub repository is the sole canonical source of truth for experiment manifests, raw/derived data, metrics, and frozen findings.
> - **Source of Truth for Manuscript:** The supervisor's shared Overleaf project is the canonical repository for LaTeX typesetting, editorial narrative, and final submission drafting.
> - Any local `.tex` files in this repository are strictly designated `NON_CANONICAL_MANUSCRIPT_STAGING`.
> - Manuscript blocks are compiled sequentially: **Evidence Pack → Constrained Claude Writing Prompt → LaTeX Subsection Draft → Scientific Review (ChatGPT) → Overleaf Sync**.

---

## 2. Manuscript Structural Outline

```text
Abstract [Drafted LAST — Block J01]
1. Introduction
   1.1 Problem Motivation and Residential IoT Threat Landscape [Block A01]
   1.2 Research Gap, Questions (RQ1, RQ2, RQ4), and Contributions [Block A02]
2. Related Work
   2.1 Lightweight IoT Anomaly Detection Paradigms [Block B01]
   2.2 Isolation Forests and Neural Autoencoders on Edge Devices [Block B02]
   2.3 Model Agreement and Ensemble Disagreement as Reliability Signals [Block B03]
   2.4 Contextual Risk Assessment and Automated Intrusion Containment [Block B04]
   2.5 Edge Execution Constraints and Deception/Adaptation as Deferred Scope [Block B05, B06]
3. Dataset, Preprocessing, and Experimental Setup
   3.1 N-BaIoT Dataset and Commercial Device Inventory [Block C01]
   3.2 Leakage-Controlled Source-Order Contiguous Split Protocol [Block C02]
   3.3 Normalization, Feature Handling, and Out-of-Sample Guarantees [Block C03]
   3.4 Evidence Provenance and Reproducibility Protocol [Block E04]
4. HomeNet-AiSS System Design
   4.1 Ingress Stream and Decision Pipeline Architecture [Block D01]
   4.2 Primary and Secondary Anomaly Detectors [Block D01]
   4.3 Contextual Response Policy Formulation (P0, P1, P2) [Block D02]
   4.4 Implementation Boundaries and Engineering Realities [Block D01]
5. Experimental Methodology
   5.1 RQ1 Multi-Objective Detection and Resource Benchmarking [Block E01]
   5.2 RQ2 Response Policy Evaluation and Resampling Protocols (MBB, Matched-Null) [Block E02]
   5.3 RQ4 Systems Operating Envelope and Synthetic Replay Stress Testing [Block E03]
6. Results
   6.1 RQ1 Anomaly Detection Trade-offs and H1 Resolution [Block F01]
   6.2 RQ1 Resource Cost and ARM64 Fixture Portability [Block F02]
   6.3 RQ2 Contextual Policy Contrast, Delta_UCR, and H2 Resolution [Block F03]
   6.4 RQ4 Systems Throughput, Saturation Bracket, and Queue Loss Envelope [Block F04]
7. Discussion
   7.1 Cross-RQ Synthesis and Model Dominance Analysis [Block G01]
   7.2 Methodological Rigor of Negative Detector Fusion Results [Block G02]
   7.3 Practical Deployment Implications for Residential Gateways [Block G03]
8. Limitations and Threats to Validity
   8.1 Internal, External, and Construct Validity [Block H01, H02]
   8.2 Systems Scope and Formal Research Deferrals [Block H03]
9. Conclusion and Future Directions
   9.1 Scientific Summary [Block I01]
   9.2 Future Research Trajectories [Block I02]
```

---

## 3. Registered Tables & Figures Integration

| Manuscript Section | Primary Tables | Primary Figures |
|-------------------|----------------|-----------------|
| Section 2: Related Work | `Table T1` (Related Work Comparison) | — |
| Section 3: Dataset & Setup | `Table T2` (Dataset Population), `Table T3` (Preprocessing) | `Figure F3` (Split & Preprocessing Pipeline) |
| Section 4: System Design | `Table T4` (Detector Configs), `Table T5` (Policies & Weights) | `Figure F1` (Architecture), `Figure F2` (Decision Flow) |
| Section 5: Methodology | — | `Figure F6` (Evidence Ledger Flow) |
| Section 6.1: RQ1 Detection | `Table T6` (RQ1 Detection Results) | `Figure F4` (Pareto Frontier) |
| Section 6.2: RQ1 Resource | `Table T7` (Resource & Portability) | `Figure F5` (Throughput vs Batch) |
| Section 6.3: RQ2 Policy | `Table T8` (RQ2 Policy Contrast) | `Figure F6` (Forest Plot & Action Severity) |
| Section 6.4: RQ4 Systems | `Table T9` (RQ4 Systems Envelope) | `Figure F7` (Load vs Completion/Drop), `Figure F8` (Service vs Queue) |
| Section 8: Limitations | `Table T10` (Scope & Deferrals Summary) | — |

---

## 4. Claude Drafting Protocol & Safety Enforcements

1. **Prompt Granularity:** Claude prompts are dispatched on a strict per-subsection basis. Under no circumstances is the full manuscript requested at once.
2. **System Prompt Enforcement:** Every prompt incorporates the mandatory zero-invention guard:
   > *"You are an academic writing and LaTeX drafting engine only. Use ONLY the supplied evidence. Do not discover or invent facts, citations, methods, results, novelty, implementation behavior, or statistics. If required evidence is absent, insert: `[EVIDENCE REQUIRED]`."*
3. **Scientific Review Gate:** No generated text enters Overleaf without verification against repository frozen evidence and review via ChatGPT / research supervisor.
