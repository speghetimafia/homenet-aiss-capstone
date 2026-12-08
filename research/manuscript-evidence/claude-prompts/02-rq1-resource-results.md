# Claude Drafting Prompt: 02-rq1-resource-results.md

**Target Manuscript Subsection:** Section 6.2 — Computational Resource Profiling and Cross-Architecture Portability
**Block ID:** `F02`
**Governing Gates:** `research/results/rq1-resource-summary.csv`, `research/gates/arm64-portability-gate-closure.json`
**Experiment IDs:** `HN-AISS-R1-RES-X86-20260817-001/attempt_001`, `HN-AISS-PORT-ARM64-20260817-001/attempt_001`

---

## System Instruction (Mandatory Zero-Invention Guard)

> You are an academic writing and LaTeX drafting engine only.
> Use ONLY the supplied evidence below.
> Do not discover or invent facts, citations, methods, results, novelty, implementation behavior, or statistics.
> If required evidence is absent, insert: `[EVIDENCE REQUIRED]`

---

## A. Stable Project Capsule

- **Project:** HomeNet-AiSS.
- **Resource Evaluation Scope:** Single-threaded CPU execution cost across batch sizes ($B \in \{1, 16, 64, 256, 1024\}$) and emulated ARM64 Linux userspace fixture reproducibility.

---

## B. Exact Block Objective

Draft the LaTeX subsection body for **Section 6.2: Computational Cost and Cross-Architecture Portability**.
Structure the narrative in the following order:
1. Single-threaded x86_64 CPU throughput and latency benchmark environment (AMD Ryzen 5 5600H, Linux 7.1.8, Python 3.14.7, PyTorch CPU).
2. Throughput scaling across batch sizes comparing Isolation Forest, Autoencoder, and the Combined pipeline.
3. Latency decomposition at batch size 1 (preprocessing, IF inference, AE inference).
4. Whole-process RSS memory footprint and single-core CPU utilization.
5. Cross-architecture ARM64 userspace test fixture validation results (bit-exact deterministic reproducibility).
6. Explicit hardware scope boundaries (clarifying that x86 benchmarks do not represent physical NVIDIA Jetson Nano edge hardware).

---

## C. Allowed Facts & Quantitative Evidence

1. **Benchmark Execution Platform:**
   - Host CPU: AMD Ryzen 5 5600H (single-threaded CPU execution, ~98.8% of one core utilized).
   - OS & Software: Linux 7.1.8-arch1-3, Python 3.14.7, PyTorch CPU single-threaded backend.
   - Total timing observations: 1,125,000 observations.

2. **Throughput Scaling (rows/second across batch sizes):**
   - **Batch 1:** IF = $65.3127$, AE = $703.6431$, Combined = $63.3378$
   - **Batch 16:** IF = $1074.2957$, AE = $10538.0537$, Combined = $1037.1648$
   - **Batch 64:** IF = $4181.7430$, AE = $38924.4613$, Combined = $4024.1637$
   - **Batch 256:** IF = $15247.4672$, AE = $121813.6978$, Combined = $14511.7919$
   - **Batch 1024:** IF = $48554.3894$, AE = $267547.7323$, Combined = $44746.6467$
   - *Key finding:* Standalone Autoencoder achieves an order of magnitude higher single-threaded throughput than Isolation Forest across all batch sizes, and the combined pipeline throughput is bottlenecked by the slower IF component.

3. **Batch-1 Latency & Component Breakdown:**
   - Overall Pipeline Latencies: IF = $15,364.41 \ \mu\text{s}$, AE = $1,451.79 \ \mu\text{s}$, Combined = $15,846.50 \ \mu\text{s}$.
   - Preprocessing stage: $985.02 \pm 86.09 \ \mu\text{s}$.
   - IF inference stage: $14,379.39 \pm 293.06 \ \mu\text{s}$.
   - AE inference stage: $466.77 \pm 71.82 \ \mu\text{s}$.
   - *Key finding:* Running IF alongside AE incurs an $\approx 11\times$ latency penalty over standalone AE at batch 1.

4. **Memory Footprint:**
   - Whole-process resident set size (RSS): $1,222.4 \pm 10.2$ MB (encompasses Python runtime, NumPy, PyTorch CPU, scikit-learn, and dataset buffer state; not detector-isolated model memory).

5. **ARM64 Userspace Portability (`HN-AISS-PORT-ARM64-20260817-001`):**
   - Tested on $100 \times 115$ Danmini benign-validation test fixture.
   - Result: `ARM64_PASS_A_BIT_EXACT_ON_TESTED_FIXTURE` (100.0% prediction match rate, maximum absolute score difference = $0.00000000$ across x86_64 and aarch64 Linux userspace).

6. **Hardware Boundary:**
   - Explicitly note that physical NVIDIA Jetson Nano edge benchmarking was formally deferred (`DEFERRED_HARDWARE_UNAVAILABLE`); ARM64 results establish deterministic userspace portability only.

---

## D. Allowed Citation Keys & Cross-References

- Table reference: `\ref{tab:rq1_resources}` (corresponds to `Table T7`).
- Figure reference: `\ref{fig:rq1_throughput}` (corresponds to `Figure F5`).

---

## E. Required Terminology

- `single-threaded x86_64 CPU benchmark`
- `batch size scaling`
- `component latency decomposition`
- `whole-process resident set size (RSS)`
- `bit-exact Linux userspace portability`

---

## F. Forbidden Claims & Expressions

- Do NOT describe x86 execution timings as NVIDIA Jetson Nano performance.
- Do NOT describe whole-process RSS as isolated model weight memory.
- Do NOT claim ARM64 fixture validation is CUDA GPU benchmarking or live physical device validation.

---

## G. LaTeX Output Contract

- Output ONLY the LaTeX subsection text (`\subsection{Computational Cost and Cross-Architecture Portability}`).
- Do NOT include document header or footer.
