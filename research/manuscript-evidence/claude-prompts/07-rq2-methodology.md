# Claude Drafting Prompt: 07-rq2-methodology.md

**Target Manuscript Subsection:** Section 5.2 — RQ2 Contextual Policy Formulation and Statistical Protocol
**Block ID:** `E02`
**Governing Contract:** `research/contracts/rq2-policy-evaluation-contract.json`

---

## System Instruction (Mandatory Zero-Invention Guard)

> You are an academic writing and LaTeX drafting engine only.
> Use ONLY the supplied evidence below.
> Do not discover or invent facts, citations, methods, results, novelty, implementation behavior, or statistics.
> If required evidence is absent, insert: `[EVIDENCE REQUIRED]`

---

## A. Stable Project Capsule

- **Project:** HomeNet-AiSS.
- **RQ2 Policy Formulation:** Mathematical definition of contextual states $(V, D, R)$, binary model agreement consensus $C \in \{0, 1\}$, response policy suite ($P_0, P_1, P_2$), and resampling protocols (Moving Block Bootstrap, matched-null permutation test, stratified cluster bootstrap).

---

## B. Exact Block Objective

Draft the LaTeX subsection body for **Section 5.2: Contextual Policy Formulation and Statistical Evaluation Protocol (RQ2)**.
Structure the narrative in the following order:
1. Signal Definitions: Primary anomaly indicator $A = A_{\text{IF}}$, vulnerability context $V \in \{0, 1\}$, device criticality $D \in \{0, 1\}$, composite risk $R = V + D \in \{0, 1, 2\}$, and discrete detector consensus $C = \mathbb{I}(A_{\text{IF}} == A_{\text{AE}})$.
2. Mathematical definition of policies $P_0, P_1, P_2$.
3. Action severity scoring and controlled context regimes ($\text{CTX\_LOW}$, $\text{CTX\_HIGH}$).
4. Moving Block Bootstrap (MBB) resampling protocol for $\Delta\text{UCR}$.
5. Matched-null centering permutation test for $H_0: \mathbb{E}[\Delta\text{UCR}] = 0$.
6. Stratified subtype-cluster bootstrap over 80 attack source-file strata for $\Delta\text{ACR}$.

---

## C. Allowed Facts & Quantitative Evidence

1. **Signals & Context Formulation:**
   - Primary anomaly trigger: $A(x) = \mathbb{I}(S_{\text{IF}}(x) > \tau_{\text{IF}, d})$.
   - Secondary anomaly trigger: $A_{\text{AE}, s}(x) = \mathbb{I}(S_{\text{AE}, s}(x) > \tau_{\text{AE}, d, s})$.
   - Binary detector agreement consensus:
     $$C_s(x) = \begin{cases} 1 & \text{if } A_{\text{IF}}(x) == A_{\text{AE}, s}(x) \\ 0 & \text{if } A_{\text{IF}}(x) \ne A_{\text{AE}, s}(x) \end{cases}$$
   - Vulnerability state $V \in \{0, 1\}$, Device criticality $D \in \{0, 1\}$, Composite risk $R = V + D \in \{0, 1, 2\}$.

2. **Policy Definitions:**
   - $P_0(A)$: Maps $A=0 \to \text{MONITOR}$, $A=1 \to \text{BLOCK\_CONTAIN}$.
   - $P_1(A, R)$: Maps $A=0 \to \text{MONITOR}$; $A=1 \land R \le 1 \to \text{RATE\_LIMIT}$; $A=1 \land R \ge 2 \to \text{BLOCK\_CONTAIN}$.
   - $P_2(A, R, C)$: Maps $A=0 \to \text{MONITOR}$; $A=1 \land R \le 1 \land C=1 \to \text{RATE\_LIMIT}$; $A=1 \land R \le 1 \land C=0 \to \text{MONITOR}$; $A=1 \land R \ge 2 \land C=1 \to \text{BLOCK\_CONTAIN}$; $A=1 \land R \ge 2 \land C=0 \to \text{RATE\_LIMIT}$.

3. **Evaluation Metrics & Context Regimes:**
   - Action weights: $w(\text{MONITOR})=0, w(\text{RATE\_LIMIT})=1, w(\text{BLOCK\_CONTAIN})=2$.
   - Context regimes: $\text{CTX\_LOW}$ ($V=0, D=0 \implies R=0$, weight 0.5) and $\text{CTX\_HIGH}$ ($V=1, D=1 \implies R=2$, weight 0.5).
   - $\text{UCR}_{i, s}(P) = 0.5 \cdot \mathbb{I}(\text{Act}_{\text{LOW}} == \text{BLOCK}) + 0.5 \cdot \mathbb{I}(\text{Act}_{\text{HIGH}} == \text{BLOCK})$ on benign traffic.
   - $\Delta\text{UCR}_{i, s} = \text{UCR}_{i, s}(P_2) - \text{UCR}_{i, s}(P_1)$.

4. **Statistical Resampling Protocols:**
   - **Moving Block Bootstrap (MBB):** Block length $L = 100$ contiguous records to preserve short-term serial dependence; $B = 2000$ bootstrap iterations; master RNG seed `20260817` via `SeedSequence`. 95% linear percentile confidence intervals computed per autoencoder seed.
   - **Matched-Null Permutation Test:** Center paired differences $\tilde{d}_i = d_i - \bar{d}_{\text{device}}$ to enforce the exact null hypothesis $H_0: \mathbb{E}[\Delta\text{UCR}] = 0$. Empirical $p$-value calculated as $p = (1 + \sum_{b=1}^B \mathbb{I}(T_b^* \le T_{\text{obs}})) / (B + 1)$.
   - **Stratified Attack Cluster Bootstrap:** Stratified resampling over the 80 attack source-file clusters ($B=2000$) to evaluate subtype-level stability.

---

## D. Allowed Citation Keys & Cross-References

- Table reference: `\ref{tab:policy_definitions}` (corresponds to `Table T5`).

---

## E. Required Terminology

- `binary model agreement consensus`
- `uncalibrated discrete reliability proxy`
- `moving block bootstrap (L=100, B=2000)`
- `matched-null centering test`
- `stratified cluster bootstrap`

---

## F. Forbidden Claims & Expressions

- Do NOT describe consensus $C$ as calibrated confidence, probability, or a Bayesian posterior.
- Do NOT pool per-seed intervals into a single pooled cross-seed CI.
- Do NOT describe context regimes as empirical residential prevalence.

---

## G. LaTeX Output Contract

- Output ONLY the LaTeX subsection text (`\subsection{Contextual Response Policy Formulation and Statistical Protocol (RQ2)}`).
