# RQ4 Primary Systems Characterization — Attempt 004 Analysis Report

**Experiment ID:** `HN-AISS-R4-20260818-001`

**Attempt ID:** `attempt_004` (Accepted Primary Raw Dataset)

**Execution Commit:** `24ee688fe9cabfd01a9c98e27bcd4148b8b3e541`

**Evidence Commit:** `a247d1698fbd84cca533b0c7ac56ba6eb4653109`

**Analysis Code Commit:** `e661904a9df5c1ae34edec5e9d4c52f9009288c1`

**Platform:** x86_64 Development Host (AMD Ryzen 5 5600H, Linux 7.1.8-arch1-3)

**Execution Backend:** `CPU_ONLY_SINGLE_THREAD` (Single S4 Worker, `limits=1`, `CUDA_VISIBLE_DEVICES=""`)

---

## 1. Executive Summary

Primary execution `attempt_004` successfully evaluated all 360 scheduled conditions across 9 IoT devices, 8 offered load points (1.0 to 200.0 rec/s), and 5 repetitions. Across the 360 conditions, the integrated HomeNet-AiSS S4 decision pipeline exhibited three distinct operating regions:

1. **Linear Unsaturated Region (1.0 to 40.0 rec/s):**
   - Perfect offered-rate tracking (tracking ratio 1.0000 ± 0.0000).
   - Zero input-record drop (`DROP_NEW` rate = 0.0%).
   - Zero persistent queue backlog (mean outstanding work $\le 0.02$ records; drain duration $\le 0.01$ s).
   - Stable service latency (p50: 17.0–17.6 ms; p99: 20.5–22.4 ms).
   - Sub-millisecond queue wait times (p50: 0.31–0.36 ms; p99: 0.67–2.13 ms).
   - Linear CPU scaling from 4.0% at 1 rec/s to 70.8% at 40 rec/s.

2. **Saturation Transition Region (50.0 to 60.0 rec/s):**
   - Across all 9 devices, the empirical saturation transition bracket is **50.0 to 60.0 rec/s**.
   - At 50 rec/s, the pipeline sustains 49.95 rec/s completion with zero drop, negligible backlog (mean outstanding work = 0.47 records, drain duration = 0.02 s), and 88.4% worker CPU utilization.
   - At 60 rec/s, worker CPU reaches ~100% capacity (100.3%), accepted backlog accumulates during the measurement window (mean outstanding work = 25.4 records; mean drain duration = 0.44 s), and completion plateaus at 57.56 rec/s.

3. **Capacity-Saturated & Queue-Dropping Region (80.0 to 200.0 rec/s):**
   - Worker CPU saturates at ~100% single-core capacity (80 rec/s: 100.7%; 100 rec/s: 101.0%; 200 rec/s: 100.9%).
   - Completion rate plateaus at a single-worker maximum of **57.2 to 57.8 rec/s** across all 9 devices, governed by the ~17.0 ms per-record serial S4 pipeline execution cost ($1 / 0.017\text{ s} \approx 58.8\text{ rec/s}$).
   - Persistent backlog accumulates across the 1000-element queue, causing queue-wait expansion (queue p99: 3.80 s at 80 rec/s, 7.30 s at 100 rec/s, 17.34 s at 200 rec/s).
   - At 200 rec/s, `DROP_NEW` buffer saturation engages with a mean input-record drop rate of **21.36%** (19,221 total dropped flows across attempt 004).

---

## 2. Equal-Device Macro Operating Envelope

The table below reports equal-device macro summaries across the 9 devices (each device value is the arithmetic mean of its 5 repetitions; macro values give equal 1/9 weight to each device):

| Load ID | Target Rate (rec/s) | Actual Offered (rec/s) | Completion Rate (rec/s) | Drop Rate (%) | Outstanding Work (recs) | Drain Dur (s) | Service p50 (ms) | Service p99 (ms) | Queue p50 (ms) | Queue p99 (ms) | Total Latency p50 (ms) | Total Latency p99 (ms) | Worker CPU (%) | Worker RSS Peak (MB) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L0 | 1.0 | 1.00 ± 0.00 | 1.00 ± 0.00 | 0.00% | 0.0 ± 0.0 | 0.00s | 17.59 | 20.53 | 0.36 | 1.48 | 18.11 | 21.14 | 4.0% | 712.1 |
| L1 | 20.0 | 20.00 ± 0.00 | 20.00 ± 0.00 | 0.00% | 0.0 ± 0.0 | 0.00s | 17.20 | 22.43 | 0.33 | 0.67 | 17.54 | 23.08 | 36.8% | 711.1 |
| L2 | 40.0 | 40.00 ± 0.00 | 40.00 ± 0.01 | 0.00% | 0.0 ± 0.1 | 0.01s | 17.04 | 22.27 | 0.31 | 2.13 | 17.36 | 24.05 | 70.8% | 710.8 |
| L3 | 50.0 | 50.00 ± 0.00 | 49.95 ± 0.04 | 0.00% | 0.5 ± 0.4 | 0.02s | 17.07 | 21.98 | 1.26 | 18.49 | 18.43 | 38.13 | 88.4% | 710.8 |
| L4 | 60.0 | 60.10 ± 0.00 | 57.56 ± 0.82 | 0.00% | 25.4 ± 8.2 | 0.44s | 16.96 | 21.25 | 226.41 | 424.03 | 243.69 | 441.17 | 100.3% | 710.8 |
| L5 | 80.0 | 80.00 ± 0.00 | 57.77 ± 1.16 | 0.00% | 222.3 ± 11.6 | 3.84s | 16.90 | 21.17 | 1922.68 | 3795.24 | 1939.86 | 3812.29 | 100.7% | 710.8 |
| L6 | 100.0 | 100.00 ± 0.00 | 57.40 ± 1.12 | 0.00% | 426.0 ± 11.2 | 7.38s | 17.00 | 21.56 | 3699.84 | 7301.74 | 3717.10 | 7318.68 | 101.0% | 710.8 |
| L7 | 200.0 | 200.00 ± 0.00 | 57.21 ± 0.80 | 21.36% | 1000.8 ± 0.2 | 17.28s | 16.95 | 21.76 | 9775.37 | 17339.25 | 9792.52 | 17356.27 | 100.9% | 711.0 |

---

## 3. Per-Device Saturation Transition Brackets

In accordance with the frozen bracketed-transition methodology (identifying the highest tested load without saturation indicators and the lowest tested load exhibiting saturation indicators):

| Device | Highest Non-Saturated Load | Lowest Saturated Load | Saturation Transition Bracket | Evidence at 50 rec/s | Evidence at 60 rec/s | Drop Onset Load |
|---|---|---|---|---|---|---|
| `Danmini_Doorbell` | 50 rec/s | 60 rec/s | **50–60 rec/s** | completion=49.92rec/s; drop=0.0%; backlog=0.80recs; queue_p50=0.30ms; cpu=89.4% | completion=58.08rec/s; drop=0.0%; backlog=20.20recs; drain=0.33s; queue_p50=177.07ms; cpu=99.9% | 200 rec/s |
| `Ecobee_Thermostat` | 50 rec/s | 60 rec/s | **50–60 rec/s** | completion=49.96rec/s; drop=0.0%; backlog=0.40recs; queue_p50=0.29ms; cpu=88.7% | completion=56.40rec/s; drop=0.0%; backlog=37.00recs; drain=0.66s; queue_p50=308.29ms; cpu=100.2% | 200 rec/s |
| `Ennio_Doorbell` | 50 rec/s | 60 rec/s | **50–60 rec/s** | completion=50.00rec/s; drop=0.0%; backlog=0.00recs; queue_p50=0.28ms; cpu=87.0% | completion=56.60rec/s; drop=0.0%; backlog=35.00recs; drain=0.59s; queue_p50=324.04ms; cpu=100.5% | 200 rec/s |
| `Philips_B120N10_Baby_Monitor` | 50 rec/s | 60 rec/s | **50–60 rec/s** | completion=49.98rec/s; drop=0.0%; backlog=0.20recs; queue_p50=0.28ms; cpu=87.8% | completion=57.32rec/s; drop=0.0%; backlog=27.80recs; drain=0.47s; queue_p50=209.78ms; cpu=100.1% | 200 rec/s |
| `Provision_PT_737E_Security_Camera` | 50 rec/s | 60 rec/s | **50–60 rec/s** | completion=50.00rec/s; drop=0.0%; backlog=0.00recs; queue_p50=0.28ms; cpu=87.3% | completion=58.50rec/s; drop=0.0%; backlog=16.00recs; drain=0.28s; queue_p50=165.78ms; cpu=100.2% | 200 rec/s |
| `Provision_PT_838_Security_Camera` | 50 rec/s | 60 rec/s | **50–60 rec/s** | completion=49.90rec/s; drop=0.0%; backlog=1.00recs; queue_p50=3.29ms; cpu=89.4% | completion=57.20rec/s; drop=0.0%; backlog=29.00recs; drain=0.52s; queue_p50=304.95ms; cpu=100.1% | 200 rec/s |
| `Samsung_SNH_1011_N_Webcam` | 50 rec/s | 60 rec/s | **50–60 rec/s** | completion=49.96rec/s; drop=0.0%; backlog=0.40recs; queue_p50=0.29ms; cpu=89.9% | completion=58.88rec/s; drop=0.0%; backlog=12.20recs; drain=0.21s; queue_p50=104.36ms; cpu=102.0% | 200 rec/s |
| `SimpleHome_XCS7_1002_WHT_Security_Camera` | 50 rec/s | 60 rec/s | **50–60 rec/s** | completion=49.94rec/s; drop=0.0%; backlog=0.60recs; queue_p50=0.27ms; cpu=85.9% | completion=57.72rec/s; drop=0.0%; backlog=23.80recs; drain=0.41s; queue_p50=217.99ms; cpu=99.8% | 200 rec/s |
| `SimpleHome_XCS7_1003_WHT_Security_Camera` | 50 rec/s | 60 rec/s | **50–60 rec/s** | completion=49.92rec/s; drop=0.0%; backlog=0.80recs; queue_p50=6.06ms; cpu=90.6% | completion=57.32rec/s; drop=0.0%; backlog=27.80recs; drain=0.47s; queue_p50=225.43ms; cpu=100.1% | 200 rec/s |

---

## 4. Systems Latency & Resource Breakdown

### Service Time vs. Queue Waiting Breakdown
- **Service Latency (S4 Model + Policy Evaluation Cost):**
  - Stable across all 8 load levels: median per-record processing time was **16.9 to 17.6 ms** across all 360 conditions.
  - 99th percentile service latency was **20.5 to 22.4 ms**.
  - Service latency is bounded and independent of queue backlog.
- **Queue Waiting Time (Load-Induced Backlog):**
  - At loads $\le 40$ rec/s: sub-millisecond ($0.31–0.36$ ms median; $< 2.2$ ms p99).
  - At 50 rec/s: median queue wait remained low ($1.26$ ms), with p99 at $18.49$ ms.
  - At 60 rec/s: median queue wait rose to $226.4$ ms, p99 reached $424.0$ ms.
  - At $\ge 80$ rec/s: queue wait dominates total latency, reaching $1.92$ s at 80 rec/s, $3.70$ s at 100 rec/s, and $9.78$ s (median) / $17.34$ s (p99) at 200 rec/s as the 1000-element queue buffers backlog.

### Worker Process Memory Envelope
- Worker RSS remained stable throughout the benchmark: mean worker RSS was **578.1 ± 14.5 MB** across conditions, with a stable peak of **711.0 ± 5.2 MB**.
- Pre-load and post-load RSS lifecycle tracking across all 45 device load events confirmed that device runtime swaps operate with bounded memory overhead.

---

## 5. Frozen Hypothesis H5 Disposition

**Hypothesis H5 Statement:**
> *"The complete contextual consensus response system can process representative home-IoT traffic on edge hardware within operational latency and resource constraints."*

**Methodological Disposition:**
**`H5_NOT_FORMALLY_TESTABLE_AGAINST_PREDEFINED_ACCEPTABILITY_THRESHOLD`**

*Rationale:*
1. While the empirical operating envelope of the system is conclusively characterized by `attempt_004` (sustaining up to 50.0 rec/s per device with zero drop and ~1.26 ms median queue wait, plateauing at 57.5 rec/s), the frozen research contract (`CONTRACT-RQ4-SYSTEMS-EVALUATION-20260818-001`) intentionally did not pre-freeze an operational binary numerical threshold (e.g. "sustained throughput must exceed $X$ rec/s") prior to execution.
2. Under strict research governance, post-hoc threshold selection is prohibited to prevent outcome-dependent hypothesis confirmation.
3. Therefore, RQ4 is fully answered descriptively through the empirical operating envelope without asserting an uncalibrated binary pass/fail for H5.

---

## 6. Authoritative Answer to Research Question RQ4

**Research Question RQ4:**
> *What throughput, latency, CPU, worker-process memory, queueing, and input-record loss envelope does the integrated HomeNet-AiSS decision pipeline exhibit under reproducible increasing workload on the verified x86_64 deployment platform?*

**Authoritative Evidence-Based Answer:**
On the verified x86_64 host under strict CPU-only single-thread controls (`limits=1`), the integrated HomeNet-AiSS decision pipeline (Autoencoder feature reconstruction + Isolation Forest anomaly detection + Contextual Consensus Tri-Policy evaluation) exhibits the following empirical systems envelope:
1. **Sustainable Throughput:** Fully sustains offered load up to **50.0 rec/s** per device with zero input loss (`DROP_NEW` = 0.0%), negligible persistent backlog (0.47 records), low median queueing (1.26 ms), and 17.1 ms service latency at 88.4% single-core CPU utilization.
2. **Saturation Transition:** Saturation onset occurs across all 9 devices within the **50.0 to 60.0 rec/s bracket**, where worker CPU reaches ~100% capacity and queue backlog begins accumulating.
3. **Maximum Completion Capacity:** Completion rate plateaus at an empirical single-worker ceiling of **57.2 to 57.8 rec/s** across all 9 devices, governed by the ~17.0 ms per-record serial S4 pipeline execution cost ($1 / 0.017\text{ s} \approx 58.8\text{ rec/s}$).
4. **Memory Footprint:** The worker process operates with a resident set size of **578.1 ± 14.5 MB** (peak 711.0 ± 5.2 MB), remaining bounded across repeated device model swaps and load shifts.
5. **Overload Behavior:** When offered load exceeds completion capacity (80–200 rec/s), the 1000-element queue buffers excess records, expanding latency up to 17.34 s (p99) before engaging `DROP_NEW` backpressure (21.36% drop at 200 rec/s), protecting the worker from memory exhaustion.

---

## 7. Threats to Validity and Explicit Limitations

- **Platform Boundary:** Results characterize an x86_64 development host with uncontrolled CPU affinity. Physical NVIDIA Jetson Nano benchmarking remains `DEFERRED_HARDWARE_UNAVAILABLE`.
- **Workload Boundary:** Evaluated under synthetic replay (`BENIGN_VALIDATION` partition with source-order wrapping) of 115-feature vectors. Live network packet capture, real-time feature extraction from raw PCAPs, and kernel firewall/tc actuation latency are not measured in RQ4.
- **Process Isolation Boundary:** Whole-process worker RSS includes PyTorch/Scikit-learn runtimes and is not an isolated model-weight measurement.
- **Autocorrelation:** Repetition conditions (n=5) represent experimental replicates; latency samples within a 10-second condition are autocorrelated queueing samples.
