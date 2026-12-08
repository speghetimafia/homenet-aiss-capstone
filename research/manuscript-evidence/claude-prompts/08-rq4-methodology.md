# Claude Drafting Prompt: 08-rq4-methodology.md

**Target Manuscript Subsection:** Section 5.3 — RQ4 Integrated Systems Evaluation Methodology and Synthetic Workload Harness
**Block ID:** `E03`
**Governing Contracts:** `research/contracts/rq4-systems-evaluation-contract.json`, `research/gates/rq4-extension-readiness.json`

---

## System Instruction (Mandatory Zero-Invention Guard)

> You are an academic writing and LaTeX drafting engine only.
> Use ONLY the supplied evidence below.
> Do not discover or invent facts, citations, methods, results, novelty, implementation behavior, or statistics.
> If required evidence is absent, insert: `[EVIDENCE REQUIRED]`

---

## A. Stable Project Capsule

- **Project:** HomeNet-AiSS.
- **RQ4 Systems Methodology:** Synthetic replay load generation, open-loop arrival schedule, integrated S4 decision-core worker pipeline, queue drop policy, and memory measurement instrumentation.

---

## B. Exact Block Objective

Draft the LaTeX subsection body for **Section 5.3: RQ4 Systems Evaluation Methodology and Workload Harness**.
Structure the narrative in the following order:
1. Decision pipeline architecture under test (S4 integrated decision-core: ingress queue, feature unpacking, inference, consensus gating, policy engine, egress record ledger).
2. Synthetic offered-load generation grid (1, 20, 40, 50, 60, 80, 100, 200 records/s) with 10-second half-open arrival intervals and 100 warmup records.
3. Queueing model, queue capacity (1,000 records), and `DROP_NEW` drop policy.
4. Measurement instrumentation (worker service time, queue wait time, completion rate, worker-process RSS via `psutil`).
5. Experimental boundaries and exclusions (excludes packet capture, live feature extraction, API/SQLite database, and network actuation).

---

## C. Allowed Facts & Quantitative Evidence

1. **Integrated Pipeline Boundary:**
   - Evaluates the S4 standalone worker process executing the end-to-end decision path: ingress deserialization $\to$ train-only StandardScaler transform $\to$ parallel IF + AE inference $\to$ consensus evaluation $\to$ contextual policy selection $\to$ ledger accounting.
   - Execution environment: Single worker process on x86_64 host (PyTorch CPU, scikit-learn).

2. **Workload Grid & Parameter Matrix:**
   - Evaluated offered load rates: $1, 20, 40, 50, 60, 80, 100, 200$ records/second.
   - 9 governed commercial IoT devices.
   - 5 independent repetitions per load condition.
   - 10-second half-open offered-load measurement window per repetition, preceded by 100 untimed warmup records.
   - Total experimental matrix: $8 \times 9 \times 5 = 360$ valid conditions.

3. **Queue Architecture & Drop Protocol:**
   - Thread-safe ingress queue with fixed buffer capacity of $K = 1,000$ records.
   - Drop policy: `DROP_NEW` (when queue is full, newly arriving records are dropped immediately and recorded in the drop ledger).

4. **Latency & Memory Instrumentation:**
   - Service time: Internal computation duration from worker queue pop to policy decision completion.
   - Queue wait time: Duration elapsed from submission to queue pop.
   - Memory tracking: Whole worker-process RSS monitored continuously via `psutil` (records baseline, mean, and peak memory).

5. **Exclusion Scope:**
   - The testbed boundary explicitly isolates the decision core; it does not measure live PCAP sniffing, live stream feature extraction, SQLite/API storage overhead, or kernel firewall rule updates.

---

## D. Allowed Citation Keys & Cross-References

- Cross-reference to architecture: `\ref{sec:architecture}`.
- Cross-reference to results: `\ref{sec:rq4_results}`.

---

## E. Required Terminology

- `S4 integrated decision-core boundary`
- `half-open offered-load schedule`
- `DROP_NEW queue drop policy`
- `worker service time vs queue wait time`
- `whole worker-process resident set size (RSS)`

---

## F. Forbidden Claims & Expressions

- Do NOT describe the load testing as live network traffic injection.
- Do NOT describe DROP_NEW as network packet loss.
- Do NOT claim whole-system embedded gateway validation.

---

## G. LaTeX Output Contract

- Output ONLY the LaTeX subsection text (`\subsection{Integrated Systems Evaluation Methodology (RQ4)}`).
