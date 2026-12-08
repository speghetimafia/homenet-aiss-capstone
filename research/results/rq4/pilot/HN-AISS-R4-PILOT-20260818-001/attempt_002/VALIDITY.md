# HomeNet-AiSS — RQ4 Pilot Attempt 002 Validity Record

**Experiment ID:** `HN-AISS-R4-PILOT-20260818-001`  
**Attempt:** `attempt_002`  
**Classification:** `VALID_FOR_SERVICE_CAPACITY_AND_BACKLOG_CALIBRATION; INVALID_FOR_EXACT_QUEUE_CAPACITY_AND_DROP_CALIBRATION`  
**Date:** 2026-08-18  

---

## 1. Classification & Scope of Validity

This attempt is formally classified as:
- **`VALID_FOR_SERVICE_CAPACITY_AND_BACKLOG_CALIBRATION`**: Accurately observed the single-worker S4 service capacity plateau in the high-50 rec/s range (~58 rec/s) on the Danmini profile, confirmed the sub-saturation operating envelope (1–50 rec/s), and observed the linear accumulation of unserviced backlog at 60–100 rec/s.
- **`INVALID_FOR_EXACT_QUEUE_CAPACITY_AND_DROP_CALIBRATION`**: Emulated queue capacity via non-atomic `qsize() >= queue_capacity` checks on an oversized `mp.Queue(maxsize=queue_capacity + 500)`, producing non-atomic boundary artifacts (`outstanding_accepted_work_at_measurement_end = 1001`).

---

## 2. Identified Defect & Remediation Requirement

- **Defect:** `NON_ATOMIC_MULTIPROCESSING_QUEUE_CAPACITY_ENFORCEMENT`. The queue was constructed with `maxsize = 1500` and relied on Python thread/process `qsize()` prechecks, which are non-atomic and race-prone under high load.
- **Remediation for Attempt 003:** Construct `mp.Queue(maxsize=queue_capacity)` exactly at the governed boundary, eliminate `qsize()` from admission control, and rely strictly on atomic `put_nowait()` with `queue.Full` catching.
- **Preservation Guarantee:** Raw Attempt 002 data remains preserved in the repository for capacity and service time calibration history.
