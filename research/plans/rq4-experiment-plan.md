# HomeNet-AiSS — RQ4 Experiment Plan: Systems Operating Envelope

**Document ID:** `PLAN-RQ4-EXPERIMENT-20260818-001`  
**Governance Scope:** `RQ4_ISOLATED_EXTENSION`  
**Contract Reference:** `research/contracts/rq4-systems-evaluation-contract.json`  
**Gate Reference:** `research/gates/rq4-extension-readiness.json`  
**Status:** `DRAFT_AWAITING_HUMAN_REVIEW`  

---

## 1. Objective & Research Question

**RQ4:**
> *What throughput, latency, CPU, whole-process memory, queueing, and input-record loss envelope does the integrated HomeNet-AiSS decision pipeline exhibit under reproducible increasing workload on the verified deployment platform?*

This plan establishes the multi-phase experimental methodology for evaluating the runtime systems performance of the integrated pipeline on the verified host platform (`PLATFORM_C: X86_ONLY_AVAILABLE`).

---

## 2. Experimental Configurations

| Config ID | System Configuration | Role |
|---|---|---|
| **S1** | Preprocessing (train median + StandardScaler) + Isolation Forest | Component Baseline (Bottleneck Attribution) |
| **S2** | Preprocessing (train median + StandardScaler) + Autoencoder (Seed 42) | Component Baseline (Bottleneck Attribution) |
| **S3** | Preprocessing + IF + AE + Consensus $C$ | Dual Detector Ensemble Overhead |
| **S4** | **Full Integrated Core Pipeline** (Preprocessing + IF + AE + $C$ + Context $V,D,R$ + Policies $P_0,P_1,P_2$) | **Primary Target (Operating Envelope)** |
| **S5A** | Application Service ($S4$ + SQLite Persistence) | Secondary Systems Boundary Comparison |

---

## 3. Workload & Load Calibration Strategy

- **Source Ingestion:** 115-feature canonical float64 records from `BENIGN_VALIDATION` partition (`Danmini_Doorbell` profile, verified schema SHA-256 `5ca9a48b...`).
- **Primary Execution Mode:** `PER_RECORD_SINGLE_WORKER`.
- **Load Generation Process:**
  - Independent producer thread pushes records to bounded queue ($Q = 1000$).
  - Single-threaded worker process pulls from queue, computes pipeline decision, and records monotonic timestamps ($t_{\text{enqueue}}, t_{\text{start}}, t_{\text{end}}$ via `time.perf_counter_ns()`).
  - Overflow policy: `DROP_NEW` with explicit count of dropped records.
- **Pilot Calibration Candidates:**
  - $C_0$: $1\text{ rec/s}$ (Baseline Idle)
  - $C_1$: $50\text{ rec/s}$
  - $C_2$: $100\text{ rec/s}$
  - $C_3$: $200\text{ rec/s}$
  - $C_4$: $500\text{ rec/s}$
  - $C_5$: $1000\text{ rec/s}$
  *(Neutral candidate values reflecting single-record combined inference throughput bounds ~63.3 rec/s from prior evidence).*

---

## 4. Primary Metrics & Statistical Summary Plan

1. **Throughput:**
   - Offered Load vs. Completed Decisions per second ($\text{rec/s}$).
2. **Latency (Nanoseconds & Milliseconds):**
   - Service Time ($t_{\text{end}} - t_{\text{start}}$): Mean, Median ($p50$), $p95$, $p99$, Maximum.
   - Queue Wait Time ($t_{\text{start}} - t_{\text{enqueue}}$): Mean, $p99$.
   - Total Ingestion-to-Decision Latency ($t_{\text{end}} - t_{\text{enqueue}}$).
3. **Queue Depth & Loss:**
   - Mean & Peak Queue Depth.
   - Input-record drop count & drop rate: $\frac{\text{dropped}}{\text{submitted}}$.
4. **Host Resources:**
   - Process CPU Utilization ($\%$, where $100\% = 1\text{ logical core}$) and effective active cores.
   - Whole-process Resident Set Size ($\text{RSS}$ in MB) and Peak RSS.
5. **Statistical Analysis Structure:**
   - Hierarchical summary: Compute descriptive summaries per repetition run, then analyze distribution across independent runs to prevent pseudo-replication.

---

## 5. Phased Execution Roadmap

```
  +-------------------------------------------------------+
  | Phase 1: Governance Reconciliation & Draft Alignment  | <--- CURRENT STEP
  | (Reconciled with frozen evidence; draft contracts)    |
  +---------------------------+---------------------------+
                              | (Requires Human Review)
                              v
  +-------------------------------------------------------+
  | Phase 2: Pilot Instrumentation & Capacity Calibration |
  | (Verify queue, calibrate C0-C5, check variance)       |
  +---------------------------+---------------------------+
                              | (Pilot Audit)
                              v
  +-------------------------------------------------------+
  | Phase 3: Human Review & Formal Contract Freeze        |
  | (Freeze load points, repetitions, duration)           |
  +---------------------------+---------------------------+
                              | (Authorized Execution)
                              v
  +-------------------------------------------------------+
  | Phase 4: Primary RQ4 Benchmark Execution              |
  | (HN-AISS-R4-<YYYYMMDD>-<NNN>)                         |
  +---------------------------+---------------------------+
                              |
                              v
  +-------------------------------------------------------+
  | Phase 5: Scientific Audit, Closure & Registry Update  |
  +-------------------------------------------------------+
```

---

## 6. Strict Governance Invariants

- **Zero modification of RQ1/RQ2 frozen files or outputs.**
- **No manuscript evidence modification during draft planning.**
- **No physical Jetson claims on x86_64 host.**
- **No live network firewall manipulation.**
- **Model consensus $C$ strictly designated as model agreement reliability proxy.**
