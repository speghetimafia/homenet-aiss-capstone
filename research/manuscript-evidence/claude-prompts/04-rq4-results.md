# Claude Drafting Prompt: 04-rq4-results.md

**Target Manuscript Subsection:** Section 6.4 — RQ4 Integrated Systems Operating Envelope and Saturation Dynamics
**Block ID:** `F04`
**Governing Finding:** `research/findings/rq4/RQ4-FINDING-FREEZE-20260820-001.json`
**Experiment ID:** `HN-AISS-R4-20260818-001/attempt_004`

---

## System Instruction (Mandatory Zero-Invention Guard)

> You are an academic writing and LaTeX drafting engine only.
> Use ONLY the supplied evidence below.
> Do not discover or invent facts, citations, methods, results, novelty, implementation behavior, or statistics.
> If required evidence is absent, insert: `[EVIDENCE REQUIRED]`

---

## A. Stable Project Capsule

- **Project:** HomeNet-AiSS.
- **Core Research Question RQ4:** *"What throughput, latency, CPU, worker-process memory, queueing, and input-record loss envelope does the integrated HomeNet-AiSS decision pipeline exhibit under reproducible increasing workload on the verified x86_64 deployment platform?"*
- **Execution Boundary:** x86_64 CPU-only single-worker synthetic replay S4 integrated decision-core boundary (excludes live capture, feature extraction, API, and network actuation).

---

## B. Exact Block Objective

Draft the LaTeX subsection body for **Section 6.4: Systems Operating Envelope and Saturation Dynamics (RQ4)**.
Structure the narrative in the following order:
1. Experimental load grid and exhaustive accounting verification (1 to 200 rec/s, 9 devices, 5 repetitions, 360/360 valid conditions, 247,995 submitted, 228,774 processed, 19,221 dropped, zero residual).
2. Presentation of Frozen Findings A through G:
   - Finding A: 50 rec/s sustainable offered load tracking.
   - Finding B: 60 rec/s saturation onset (backlog, post-measurement drain, completion deficit, 100% CPU).
   - Finding C: Empirical saturation transition bracket (50 to 60 records/s).
   - Finding D: 57–58 rec/s single-worker completion plateau at 80–200 rec/s offered load.
   - Finding E: Synthetic replay queue `DROP_NEW` input-record loss at 200 rec/s ($21.36 \pm 0.40\%$).
   - Finding F: Worker service time stability (median 16.9–17.6 ms) vs. queue waiting time escalation (p99 queue wait from 0.67 ms to 17.34 s).
   - Finding G: S4 worker-process RSS memory envelope (mean 578.1 MB, peak 711.0 MB).
3. Hypothesis H5 disposition: `H5_NOT_FORMALLY_TESTABLE_AGAINST_PREDEFINED_ACCEPTABILITY_THRESHOLD` (descriptive characterization; no post-hoc threshold used).

---

## C. Allowed Facts & Quantitative Evidence

1. **Experimental Setup & Accounting:**
   - Load grid: 1, 20, 40, 50, 60, 80, 100, 200 records/second.
   - 9 commercial devices, 5 repetitions per condition, 10-second half-open offered-load interval, 100 warmup records.
   - Queue capacity: 1,000 records with `DROP_NEW` drop policy.
   - Accounting ledger: 247,995 submitted records, 228,774 accepted/processed records, 19,221 dropped records, 0 residual accounting discrepancies across 360 valid conditions.

2. **Frozen Empirical Findings:**
   - **Finding A (Sustainable Load):** At 50 rec/s load, the integrated pipeline tracked offered load ($49.95 \pm 0.05$ rec/s completion) with zero observed `DROP_NEW` loss and negligible backlog ($0.47 \pm 0.36$ records).
   - **Finding B (Saturation Onset):** At 60 rec/s load, all 9 devices exhibited persistent backlog ($25.4 \pm 8.0$ records), post-interval drain ($0.44 \pm 0.14$ s), completion below offered rate ($57.56 \pm 0.72$ rec/s), and worker CPU saturation (~100%).
   - **Finding C (Empirical Transition Bracket):** The empirical saturation transition is bracketed between **50 and 60 records/second**.
   - **Finding D (Completion Plateau):** Under overload (80 to 200 rec/s), completion approaches a descriptive single-worker plateau of approximately **57–58 records/second** (57.2 to 57.8 rec/s) while queue waiting dominates total latency.
   - **Finding E (Queue Drop Loss):** At 200 rec/s load, synthetic replay `DROP_NEW` input-record loss was $21.36 \pm 0.40\%$ macro drop across devices (19,221 total dropped records).
   - **Finding F (Service vs Queue Latency):** Worker service time remained stable (median $16.9$ to $17.6$ ms across all conditions), whereas 99th-percentile queue wait time escalated from $0.67$ ms at 1 rec/s to $17.34$ s at 200 rec/s.
   - **Finding G (Worker Memory Envelope):** S4 worker-process resident set size (RSS) was bounded, with a cross-condition mean of $578.1 \pm 14.5$ MB and peak RSS of $711.0 \pm 5.2$ MB.

3. **Hypothesis H5 Disposition:**
   - `H5_NOT_FORMALLY_TESTABLE_AGAINST_PREDEFINED_ACCEPTABILITY_THRESHOLD`. No pre-execution numerical pass/fail operational threshold was frozen in the research contract; post-hoc thresholding is prohibited under research governance.

---

## D. Allowed Citation Keys & Cross-References

- Table reference: `\ref{tab:rq4_envelope}` (corresponds to `Table T9`).
- Figure references: `\ref{fig:rq4_throughput}` (corresponds to `Figure F7`), `\ref{fig:rq4_latencies}` (corresponds to `Figure F8`).

---

## E. Required Terminology

- `synthetic replay input-record DROP_NEW loss`
- `saturation transition bracket (50–60 records/s)`
- `descriptive completion plateau (~57–58 records/s)`
- `worker service time vs queue wait time`
- `worker-process RSS envelope`
- `H5 not formally testable against predefined threshold`

---

## F. Forbidden Claims & Expressions

- Do NOT state that 50 records/s is the system's "maximum capacity".
- Do NOT state that 57–58 records/s is a "guaranteed" or "asymptotic" capacity.
- Do NOT refer to DROP_NEW input loss as "packet loss", "live flow loss", or "network loss".
- Do NOT refer to worker-process RSS as "model memory" or "isolated weight footprint".
- Do NOT extrapolate x86 CPU benchmarks to physical NVIDIA Jetson Nano hardware.
- Do NOT mark H5 as supported or unsupported.

---

## G. LaTeX Output Contract

- Output ONLY the LaTeX subsection text (`\subsection{Systems Operating Envelope and Saturation Dynamics (RQ4)}`).
- Do NOT include document header or footer.
