# Claude Drafting Prompt: 01-rq1-results.md

**Target Manuscript Subsection:** Section 6.1 — RQ1 Anomaly Detection Trade-offs and Multi-Objective Pareto Analysis
**Block ID:** `F01`
**Governing Gate:** `research/gates/rq1-gate-closure.json`
**Experiment ID:** `HN-AISS-R1-20260816-001/attempt_002`

---

## System Instruction (Mandatory Zero-Invention Guard)

> You are an academic writing and LaTeX drafting engine only.
> Use ONLY the supplied evidence below.
> Do not discover or invent facts, citations, methods, results, novelty, implementation behavior, or statistics.
> If required evidence is absent, insert: `[EVIDENCE REQUIRED]`

---

## A. Stable Project Capsule

- **Project:** HomeNet-AiSS (Defensible, reproducible evaluation of lightweight IoT anomaly detectors and contextual response policies on constrained edge gateway architecture).
- **Dataset:** N-BaIoT benchmark (9 commercial devices, 115 continuous stream features, 6,617,867 evaluated test rows).
- **Core Research Question RQ1:** *"How do retained lightweight anomaly-detector families compare empirically in detection behavior and resource cost under a reproducible home-IoT dataset, feature, split, and constrained-edge contract?"*
- **Hypothesis H1:** Governed hypothesis positing that logical detector combination improves detection performance over individual detector families at the primary operating threshold.

---

## B. Exact Block Objective

Draft the LaTeX subsection body for **Section 6.1: RQ1 Anomaly Detection Trade-offs**.
Structure the narrative in the rigorous empirical order:
1. Primary operating point ($q=0.01$) empirical observation and comparison across Autoencoder (AE), Isolation Forest (IF), Logical OR ($\text{IF} \lor \text{AE}$), and Logical AND ($\text{IF} \land \text{AE}$).
2. Multi-objective Pareto frontier analysis (Macro-F1 vs Macro-FPR).
3. Secondary operating point ($q=0.05$) sensitivity analysis.
4. Device-level heterogeneity observations.
5. Contrast between Isolation Forest continuous score ranking (ROC-AUC / PR-AUC) and thresholded recall.
6. Formal resolution of Hypothesis H1 as **`NOT_SUPPORTED`** (a rigorous negative scientific finding).

---

## C. Allowed Facts & Quantitative Evidence

1. **Primary Operating Point ($q=0.01$ Validation Quantile Threshold):**
   - **Autoencoder (AE):** Macro-F1 = $0.816423 \pm 0.010233$, Macro-TPR = $0.7207$, Macro-FPR = $0.0097$. Status: Non-dominated on Pareto frontier (highest observed Macro-F1).
   - **Logical OR Ensemble ($\text{IF} \lor \text{AE}$):** Macro-F1 = $0.816374 \pm 0.010233$, Macro-TPR = $0.7207$, Macro-FPR = $0.0162$. Status: Strictly dominated by standalone AE (identical TPR, higher FPR by $+0.0065$, lower F1 by $-0.000049$).
   - **Isolation Forest (IF):** Macro-F1 = $0.283235 \pm 0.000000$, Macro-TPR = $0.2028$, Macro-FPR = $0.0088$. Status: Non-dominated (low FPR operating point).
   - **Logical AND Ensemble ($\text{IF} \land \text{AE}$):** Macro-F1 = $0.283247 \pm 0.000000$, Macro-TPR = $0.2028$, Macro-FPR = $0.0023$. Status: Non-dominated (lowest observed FPR).

2. **Secondary Sensitivity Operating Point ($q=0.05$):**
   - **OR Ensemble:** Macro-F1 = $0.931417 \pm 0.010655$, Macro-TPR = $0.8990$, Macro-FPR = $0.0841$.
   - **Autoencoder (AE):** Macro-F1 = $0.928534 \pm 0.006637$, Macro-TPR = $0.8877$, Macro-FPR = $0.0487$.
   - **Isolation Forest (IF):** Macro-F1 = $0.731297$, Macro-TPR = $0.6015$, Macro-FPR = $0.0465$.
   - **AND Ensemble:** Macro-F1 = $0.728392 \pm 0.006860$, Macro-TPR = $0.5902$, Macro-FPR = $0.0111$.
   - *Observation:* While OR achieves highest F1 at $q=0.05$, its benign FPR ($0.0841$) is nearly double that of AE ($0.0487$).

3. **Device Heterogeneity Observations:**
   - On Danmini Doorbell: AE achieved F1 = $1.0000$, TPR = $1.0000$, FPR = $0.0061$.
   - On Ennio Doorbell: AE achieved F1 = $0.5197$, TPR = $0.3512$.
   - On Samsung SNH-1011-N Webcam: AE achieved F1 = $0.5241$, TPR = $0.3552$.

4. **Continuous Ranking vs. Thresholded Discrimination:**
   - Isolation Forest continuous score ranking is strong: mean ROC-AUC = $0.9523$ (device range $0.8911$ to $0.9943$); PR-AUC $\ge 0.994$ across all 9 devices.
   - However, at the primary validation-calibrated threshold ($q=0.01$), thresholded recall drops to $0.2028$, highlighting that strong ranking quality does not imply high operational recall under conservative quantile thresholds.

5. **Hypothesis Resolution:**
   - Hypothesis H1 is **NOT_SUPPORTED**. Standalone Autoencoder strictly dominated the logical OR combination under multi-objective evaluation at $q=0.01$.

---

## D. Allowed Citation Keys & Cross-References

- Citation keys: `meidan2018nbaiot`, `mirsky2018kitsune`, `ortega2025dif`.
- Table reference: `\ref{tab:rq1_detection}` (corresponds to `Table T6`).
- Figure reference: `\ref{fig:rq1_pareto}` (corresponds to `Figure F4`).

---

## E. Required Terminology

- `validation-derived quantile threshold (q=0.01)`
- `macro-averaged F1 score`
- `Pareto dominance / non-dominated operating point`
- `H1 is NOT_SUPPORTED`
- `descriptive empirical comparison`

---

## F. Forbidden Claims & Expressions

- Do NOT claim AE is "state-of-the-art" or "optimal".
- Do NOT claim H1 was supported or conceal the negative result.
- Do NOT make inferential claims of statistical superiority for RQ1 (it is descriptive).
- Do NOT cite unverified external literature.

---

## G. LaTeX Output Contract

- Output ONLY the LaTeX subsection text (starting with `\subsection{Anomaly Detection Performance and Trade-offs (RQ1)}`).
- Do NOT include `\documentclass`, `\begin{document}`, or preamble.
- Format mathematical equations and numbers with exact precision using standard LaTeX math mode.
