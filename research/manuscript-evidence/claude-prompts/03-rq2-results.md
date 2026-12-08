# Claude Drafting Prompt: 03-rq2-results.md

**Target Manuscript Subsection:** Section 6.3 — RQ2 Contextual Response Policy Evaluation and Containment Trade-offs
**Block ID:** `F03`
**Governing Gate:** `research/gates/rq2-gate-closure.json`
**Experiment ID:** `HN-AISS-R2-20260817-001/attempt_005`

---

## System Instruction (Mandatory Zero-Invention Guard)

> You are an academic writing and LaTeX drafting engine only.
> Use ONLY the supplied evidence below.
> Do not discover or invent facts, citations, methods, results, novelty, implementation behavior, or statistics.
> If required evidence is absent, insert: `[EVIDENCE REQUIRED]`

---

## A. Stable Project Capsule

- **Project:** HomeNet-AiSS.
- **Core Research Question RQ2:** *"Under a reproducible constrained home-IoT setting, does adding an explicitly non-calibrated detector-reliability/model-agreement signal to a matched contextual response policy reduce unnecessary containment, and what effect does it have on attack containment and action severity?"*
- **Policies:** Matched pair $P_1$ (contextual risk baseline) vs. $P_2$ (consensus-gated contextual policy with demotion on $C=0$).
- **Context Regimes:** Controlled scenario points $\text{CTX\_LOW}$ ($V=0, D=0 \implies R=0$, weight 0.5) and $\text{CTX\_HIGH}$ ($V=1, D=1 \implies R=2$, weight 0.5).

---

## B. Exact Block Objective

Draft the LaTeX subsection body for **Section 6.3: RQ2 Contextual Policy Evaluation**.
Structure the narrative in the following order:
1. Primary unnecessary containment rate contrast ($\Delta\text{UCR} = \text{UCR}(P_2) - \text{UCR}(P_1)$) point estimates, 95% moving block bootstrap (MBB) intervals, and matched-null permutation test results.
2. Attack containment rate contrast ($\Delta\text{ACR}$) across 80 attack source-file strata and cluster bootstrap analysis.
3. Action severity score contrasts ($\Delta\text{ACS}$) for benign vs. attack populations.
4. Python scalar policy decision rule latency microbenchmarks ($P_0, P_1, P_2$).
5. Formal resolution of Hypothesis H2 as **`SUPPORTED`** under governed controlled offline evaluation scope.

---

## C. Allowed Facts & Quantitative Evidence

1. **Unnecessary Containment Rate Contrast ($\Delta\text{UCR}$):**
   - Arithmetic cross-seed mean ($N=5$): $\mathbf{-0.00321694}$ ($-0.00322$).
   - Cross-seed sample standard deviation: $\mathbf{0.00003822}$ ($0.00004$).
   - Per-seed MBB 95% Percentile Confidence Intervals ($L=100, B=2000$):
     - Seed 42: $\Delta\text{UCR} = -0.00324684$, 95% MBB CI: $[-0.004445398, -0.002266138]$, $p = 0.00049975$
     - Seed 1337: $\Delta\text{UCR} = -0.003173953$, 95% MBB CI: $[-0.004345261, -0.002213673]$, $p = 0.00049975$
     - Seed 2026: $\Delta\text{UCR} = -0.003176567$, 95% MBB CI: $[-0.004325903, -0.002244166]$, $p = 0.00049975$
     - Seed 7: $\Delta\text{UCR} = -0.003239078$, 95% MBB CI: $[-0.004425688, -0.002280634]$, $p = 0.00049975$
     - Seed 99: $\Delta\text{UCR} = -0.003248243$, 95% MBB CI: $[-0.004349559, -0.002295427]$, $p = 0.00049975$
   - Matched-null centering permutation test: $p = 1/2001 \approx \mathbf{0.00050}$ ($p < 0.001$) across all 5 seeds.
   - Reporting rule: No pooled cross-seed CI is defined; report sample mean $\pm$ sample SD and separate per-seed intervals.

2. **Attack Containment Rate Contrast ($\Delta\text{ACR}$):**
   - Cross-seed mean $\pm$ sample SD: $\mathbf{0.00000000 \pm 0.00000000}$.
   - Stratified subtype-cluster bootstrap over 80 attack source-file strata: 95% CI is $[0.000000, 0.000000]$ for every seed.
   - *Epistemological Boundary:* This is a neutral empirical observation under the evaluated benchmark strata. It does NOT constitute a statistical non-inferiority or equivalence conclusion.

3. **Action Severity Score Contrast ($\Delta\text{ACS}$):**
   - Benign Population: Mean $\Delta\text{ACS} = \mathbf{-0.00643387 \pm 0.00007643}$ ($-0.00643 \pm 0.00008$).
   - Attack Population: Mean $\Delta\text{ACS} = \mathbf{0.00000000 \pm 0.00000000}$.
   - Combined ACS is formally undefined (benign and attack populations must not be merged into a composite weighted scalar).

4. **Scalar Policy Decision CPU Microbenchmark (100,000 timed evaluations):**
   - $P_0$: Mean $335.92 \ \text{ns}$, Median $301.00 \ \text{ns}$, p99 $851.00 \ \text{ns}$
   - $P_1$: Mean $641.51 \ \text{ns}$, Median $612.00 \ \text{ns}$, p99 $1,323.00 \ \text{ns}$
   - $P_2$: Mean $721.60 \ \text{ns}$, Median $731.00 \ \text{ns}$, p99 $1,533.00 \ \text{ns}$
   - Incremental Overhead of $P_2$ over $P_1$: Mean latency is approximately $\mathbf{80.09 \ \text{ns}}$ higher (and median is $\mathbf{119.00 \ \text{ns}}$ higher).
   - Scope: Measures scalar Python decision rule evaluation only (excludes packet capture, feature extraction, and model inference).

5. **Hypothesis Resolution:**
   - Hypothesis H2 is **SUPPORTED** under governed controlled offline evaluation scope.

---

## D. Allowed Citation Keys & Cross-References

- Table reference: `\ref{tab:rq2_results}` (corresponds to `Table T8`).
- Figure reference: `\ref{fig:rq2_forest}` (corresponds to `Figure F6`).

---

## E. Required Terminology

- `controlled offline evaluation`
- `moving block bootstrap (MBB)`
- `matched-null permutation test`
- `stratified cluster bootstrap across 80 attack strata`
- `mean latency difference ~80.09 ns (median difference 119 ns)`
- `uncalibrated detector consensus / model agreement`

---

## F. Forbidden Claims & Expressions

- Do NOT state 80 ns is the median latency difference (it is the mean difference).
- Do NOT state 119 ns is the mean latency difference (it is the median difference).
- Do NOT claim $\Delta\text{ACR}=0$ is an equivalence or non-inferiority proof.
- Do NOT pool per-seed intervals into a single pooled cross-seed CI.
- Do NOT call consensus $C$ calibrated confidence or probability.
- Do NOT describe scalar policy latency as end-to-end network latency.

---

## G. LaTeX Output Contract

- Output ONLY the LaTeX subsection text (`\subsection{Contextual Policy Evaluation and Containment Trade-offs (RQ2)}`).
- Do NOT include document header or footer.
