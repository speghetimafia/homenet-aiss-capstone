# HomeNet-AiSS — RQ4 Pilot Attempt 001 Validity Record

**Experiment ID:** `HN-AISS-R4-PILOT-20260818-001`  
**Attempt:** `attempt_001`  
**Classification:** `INVALID_FOR_CONTRACT_CALIBRATION_WITH_USEFUL_DIAGNOSTIC_INFORMATION`  
**Date:** 2026-08-18  

---

## 1. Classification & Non-Use Guarantee

This attempt is formally classified as **`INVALID_FOR_CONTRACT_CALIBRATION`**.
- It **must not** be used as primary RQ4 evidence.
- It **must not** be used for numerical contract-freeze calibration.
- It **must not** enter manuscript evidence registries.
- It remains preserved in the repository exclusively for forensic traceability and diagnostic identification of runner accounting defects.

---

## 2. Identified Methodological Defects

1. **Measurement Window & Drain Mixing Defect:**
   - The runner computed `completed_throughput = processed / producer_measurement_duration` where `processed` included records processed during the post-producer 5-second drain window.
   - Drained records were divided by the 10-second producer duration rather than separating measurement-window completion rate from drain completion rate.
2. **Incomplete Drain Accounting Defect:**
   - An arbitrary 5-second drain cutoff caused conditions under overload (e.g. 200, 500, 1000 rec/s) to terminate with `accepted != processed` (e.g. accepted 1103, processed 398; accepted 1558, processed 852) despite reporting accounting closure.
3. **Incomplete Latency Population:**
   - Latency percentiles under overload were computed on the truncated prefix of processed records rather than preserving and partitioning the complete accepted population.
4. **Load Generator GIL Contention:**
   - The offered-load producer ran as a Python thread using tight busy-wait loops (`while perf_counter_ns() < deadline: pass`), creating artificial GIL contention with the single-worker inference pipeline at high offered loads (e.g. 1000 rec/s).

---

## 3. Retained Useful Diagnostic Insights

- Verified end-to-end execution of the S4 decision pipeline on raw 115-feature validation vectors.
- Verified that single-record S4 service latency is order-of-magnitude ~17 ms.
- Verified that the nominal capacity boundary lies between 50 and 100 rec/s.
- Provided the architectural requirements to repair the runner in `attempt_002` (separate producer process, exact phase tagging, full drain without arbitrary timeouts, and separate measurement vs drain throughput metrics).
