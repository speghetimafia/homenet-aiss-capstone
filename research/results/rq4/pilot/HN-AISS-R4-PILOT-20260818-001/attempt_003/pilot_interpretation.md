# HomeNet-AiSS — RQ4 Pilot Calibration Interpretation (Attempt 003)

**Pilot Experiment ID:** `HN-AISS-R4-PILOT-20260818-001`  
**Attempt:** `attempt_003`  
**Date:** 2026-08-18  
**Execution Commit SHA:** `044526b75f1f55a8bd5839526f48057029934d70`  
**Governance Role:** `PILOT_ONLY` (Not Primary Manuscript Evidence)  
**Evaluated Pipeline:** Configuration S4 (Full Integrated Decision Pipeline: Preprocessing + IF + AE + Consensus C + Context + Policies P0/P1/P2)  
**Device Profile:** `Danmini_Doorbell` (Representative Systems Fixture)  
**Host Platform:** `PLATFORM_C: X86_ONLY_AVAILABLE` (AMD Ryzen 5 5600H, Linux 7.1.8 x86_64, single-threaded CPU execution)  

---

## 1. Executive Summary & Atomic Queue Validation

Attempt 003 was executed to validate atomic multiprocessing queue capacity enforcement and complete reproducibility artifact capture across focused candidate rates ($50, 60, 100, 200\text{ rec/s}$, 5 repetitions each, 20 conditions total):
1. **Atomic Queue Boundary Verified:** Multiprocessing queue was constructed with exact `maxsize = 1000`. Pure `put_nowait()` with `queue.Full` exception handling enforced `DROP_NEW` without any non-atomic `qsize()` precheck.
2. **Attempt-ID Accounting Closure:** Every submitted record received a sequential `attempt_id`. All 20 conditions verified:
   - $\text{accepted\_ids} \cap \text{dropped\_ids} = \emptyset$
   - $\text{accepted\_ids} \cup \text{dropped\_ids} = \{0, \dots, \text{submitted}-1\}$
   - $\text{processed\_ids} = \text{accepted\_ids}$
   - $\text{residual\_queue\_final} = 0$
3. **Reproducibility Artifacts Persisted:** Full persistence of `environment_manifest.json` (capturing execution Git commit SHA `044526b`), pre-generated `run_schedule.json`, `resource_samples.json` (3,631 phase-tagged samples), `scheduler_samples.json`, `accounting_validation.json`, and `summary_metrics.json`.

---

## 2. Quantitative Summary Across 5 Repetitions (Attempt 003)

| Offered Target (rec/s) | Actual Offered (rec/s) | Meas. Completion Rate (rec/s) | Meas. Drop Rate (%) | Outstanding Backlog at Meas. End | Drain Duration (s) | Median Service Time (ms) | p99 Service Time (ms) | Meas. RSS Mean (MB) |
|---|---|---|---|---|---|---|---|---|
| **$50.0$** | $50.04 \pm 0.01$ | $49.90 \pm 0.00$ | $0.00\%$ | $1.4 \pm 0.5$ | $0.01 \pm 0.00$ | $18.13 \pm 0.53$ | $22.27 \pm 1.25$ | $655.1 \pm 0.3$ |
| **$60.0$** | $60.03 \pm 0.01$ | $55.24 \pm 1.83$ | $0.00\%$ | $48.0 \pm 18.2$ | $0.87 \pm 0.32$ | $17.71 \pm 0.59$ | $23.32 \pm 3.12$ | $655.8 \pm 0.1$ |
| **$100.0$** | $100.02 \pm 0.01$ | $54.83 \pm 0.51$ | $0.00\%$ | $452.2 \pm 5.1$ | $8.35 \pm 0.10$ | $17.94 \pm 0.31$ | $23.15 \pm 1.15$ | $655.9 \pm 0.1$ |
| **$200.0$** | $199.95 \pm 0.09$ | $54.20 \pm 0.81$ | $22.87 \pm 0.40\%$ | $1001.0 \pm 0.0$ | $18.08 \pm 0.53$ | $17.89 \pm 0.47$ | $21.75 \pm 1.20$ | $655.8 \pm 0.1$ |

---

## 3. Pilot Calibration Conclusions

1. **Observed Capacity Plateau:** On the tested Danmini/x86_64 profile, the sustained service completion rate plateaus in the high-50 rec/s range (~$54 \dots 58\text{ rec/s}$) corresponding to an average single-record service time of $\approx 17.8\text{ ms}$.
2. **Transition & Backlog Dynamics:**
   - At **$50.0\text{ rec/s}$**, the pipeline is within its sustainable operating envelope (completed throughput tracks offered load, drop rate $0.0\%$, backlog $\le 2$).
   - At **$60.0\text{ rec/s}$**, unserviced backlog begins to accumulate linearly in the queue ($48$ items at $t=10\text{s}$, drained in $0.87\text{s}$).
   - At **$100.0\text{ rec/s}$**, backlog reaches $452$ items at $t=10\text{s}$ (drained in $8.35\text{s}$), with zero drops during the 10-second window.
   - At **$200.0\text{ rec/s}$**, the 1000-element queue completely fills, shedding $22.87\%$ of offered records via atomic `DROP_NEW`, leaving 1000 items in queue + 1 actively in service (drained in $18.08\text{s}$).
3. **Validity Status:** Attempt 003 successfully achieved 100% invariant closures, atomic queue enforcement, and unperturbed isolated load scheduling, completing pilot calibration requirements.

---

## 4. Recommendations for Primary RQ4 Contract Freeze

1. **Recommended Primary Offered-Load Grid (Common across all 9 devices):**
   - $L_0 = 1\text{ rec/s}$ (Idle Baseline)
   - $L_1 = 20\text{ rec/s}$ (Sub-saturation Light)
   - $L_2 = 40\text{ rec/s}$ (Sub-saturation Moderate)
   - $L_3 = 50\text{ rec/s}$ (Sub-saturation Near Capacity)
   - $L_4 = 60\text{ rec/s}$ (Capacity Boundary)
   - $L_5 = 80\text{ rec/s}$ (Backlog Accumulation)
   - $L_6 = 100\text{ rec/s}$ (Queue Accumulation)
   - $L_7 = 200\text{ rec/s}$ (Queue Saturation & Loss)
   *(Neutral labels $L_0 \dots L_7$ to be interpreted per device profile after primary execution).*
2. **Recommended Primary Duration & Repetitions:**
   - Duration: $10.0\text{ seconds}$ fixed measurement window + full drain per condition.
   - Repetitions: $R = 5$ independent repetitions per device condition ($9\text{ devices} \times 8\text{ load points} \times 5\text{ reps} = 360\text{ primary conditions}$).
3. **Primary Device Scope:**
   - **ALL 9 GOVERNED DEVICE PROFILES** under Configuration S4.
4. **Hypothesis Disposition:**
   - **`RQ4_SYSTEMS_CHARACTERIZATION_WITH_DIRECTIONAL_SATURATION_MODEL`** (descriptive characterization of throughput tracking, backlog accumulation, and loss envelope).
