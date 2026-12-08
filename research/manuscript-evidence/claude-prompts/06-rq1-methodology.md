# Claude Drafting Prompt: 06-rq1-methodology.md

**Target Manuscript Subsection:** Section 5.1 — RQ1 Detector Architectures and Resource Profiling Methodology
**Block ID:** `E01`
**Governing Contracts:** `research/contracts/track-a-freeze-manifest.json`, `research/contracts/model-threshold-policy-contract.json`, `research/contracts/rq1-resource-benchmark-contract.json`

---

## System Instruction (Mandatory Zero-Invention Guard)

> You are an academic writing and LaTeX drafting engine only.
> Use ONLY the supplied evidence below.
> Do not discover or invent facts, citations, methods, results, novelty, implementation behavior, or statistics.
> If required evidence is absent, insert: `[EVIDENCE REQUIRED]`

---

## A. Stable Project Capsule

- **Project:** HomeNet-AiSS.
- **RQ1 Methodology:** Formal detector specifications, hyperparameter freeze, quantile thresholding rules, and microbenchmark execution parameters.

---

## B. Exact Block Objective

Draft the LaTeX subsection body for **Section 5.1: RQ1 Detector Methodology and Resource Profiling**.
Structure the narrative in the following order:
1. Isolation Forest configuration and scoring formulation ($S_{\text{IF}}(x) = -\text{score\_samples}(x)$).
2. Autoencoder architecture selection (candidate MLPs, lowest mean validation MSE across 5 seeds: 42, 1337, 2026, 7, 99; MLP 115-64-32-64-115).
3. Out-of-sample decision threshold calibration at validation quantile $q=0.01$ (and secondary $q=0.05$).
4. Logical combination rules (OR, AND).
5. Single-threaded CPU resource benchmarking harness across batch sizes ($B \in \{1, 16, 64, 256, 1024\}$).

---

## C. Allowed Facts & Quantitative Evidence

1. **Isolation Forest Specification:**
   - Framework: scikit-learn standard ensemble.
   - Hyperparameters: `n_estimators = 100`, `max_samples = 'auto'`, `max_features = 1.0`, `bootstrap = False`, `contamination = 'auto'`.
   - Scoring: $S_{\text{IF}}(x) = -\text{score\_samples}(x)$ (higher values indicate greater anomaly).
   - Thresholding: Per-device validation threshold $\tau_{\text{IF}, d} = \text{Quantile}_{1-q}(S_{\text{IF}}(\mathcal{D}_{\text{val}, \text{benign}, d}))$.

2. **Autoencoder Specification & Selection:**
   - Architecture: PyTorch MLP $115 \to 64 \to 32 \to 64 \to 115$ (selected over candidates $115 \to 48 \to 16 \to 48 \to 115$ and $115 \to 32 \to 8 \to 32 \to 115$ based on lowest mean benign-validation MSE across all 5 seeds).
   - Activations: LeakyReLU ($\text{negative\_slope} = 0.1$), linear output layer.
   - Weights & Optimization: He/Kaiming Uniform initialization, Adam optimizer ($lr = 1\times 10^{-3}$, $\text{weight\_decay} = 1\times 10^{-5}$), MSE loss, batch size 256, max 100 epochs, early stopping patience 10 epochs.
   - Seeds: $42, 1337, 2026, 7, 99$.
   - Scoring: Sample MSE $S_{\text{AE}, s}(x) = \frac{1}{115} \sum_{j=1}^{115} (x_j - \hat{x}_{j, s})^2$.
   - Thresholding: Per-device $\times$ seed validation threshold $\tau_{\text{AE}, d, s} = \text{Quantile}_{1-q}(S_{\text{AE}, s}(\mathcal{D}_{\text{val}, \text{benign}, d}))$.

3. **Ensemble Formulation:**
   - Logical OR: $\text{OR}(x) = \mathbb{I}(S_{\text{IF}}(x) > \tau_{\text{IF}, d}) \lor \mathbb{I}(S_{\text{AE}, s}(x) > \tau_{\text{AE}, d, s})$.
   - Logical AND: $\text{AND}(x) = \mathbb{I}(S_{\text{IF}}(x) > \tau_{\text{IF}, d}) \land \mathbb{I}(S_{\text{AE}, s}(x) > \tau_{\text{AE}, d, s})$.

4. **Resource Profiling Protocol:**
   - Environment: AMD Ryzen 5 5600H Linux host, Python 3.14.7, PyTorch CPU single-threaded backend.
   - Evaluated Batch Sizes: $1, 16, 64, 256, 1024$.
   - Metrics: Throughput (rows/sec), component latencies (preprocessing, IF inference, AE inference), whole-process RSS memory, CPU core utilization over 1,125,000 timing observations.

---

## D. Allowed Citation Keys & Cross-References

- Table reference: `\ref{tab:detector_configs}` (corresponds to `Table T4`).

---

## E. Required Terminology

- `per-device validation quantile thresholding`
- `cross-seed average MSE architecture selection`
- `single-threaded CPU execution`
- `whole-process RSS memory`

---

## F. Forbidden Claims & Expressions

- Do NOT state that the best single seed was selected for AE (selection was based on mean validation MSE across all 5 seeds).
- Do NOT describe resource benchmarks as embedded Jetson Nano tests.

---

## G. LaTeX Output Contract

- Output ONLY the LaTeX subsection text (`\subsection{Anomaly Detector Formulation and Benchmarking Protocol (RQ1)}`).
