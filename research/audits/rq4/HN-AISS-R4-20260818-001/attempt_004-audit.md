# RQ4 Primary Execution Audit Report — Attempt 004

**Experiment ID:** `HN-AISS-R4-20260818-001`  
**Attempt ID:** `attempt_004`  
**Audit Status:** **`ACCEPTED_AS_PRIMARY_RQ4_RAW_EVIDENCE`**  
**Audit Classification:** `PRIMARY_EXECUTION_ACCEPTED_VALID`  
**Primary Inference Status:** `ACCEPTED_PRIMARY_RQ4_RAW_EVIDENCE`  
**Audit Date (UTC):** 2026-08-19  

---

## 1. Executive Summary

Primary execution **attempt 004** was executed under verified human authorization (`HUMAN-AUTH-RQ4-PRIMARY-ATTEMPT-004-20260819-001`) from clean authorization commit `24ee688fe9cabfd01a9c98e27bcd4148b8b3e541`. The run completed all 360 scheduled conditions across 9 governed devices, 8 load rates (1, 20, 40, 50, 60, 80, 100, 200 rec/s), and 5 independent repetitions per condition.

All 360 conditions finalized with `status: "VALID"` and satisfied 100% of mathematical accounting closures (disjointness, union closure, processed equality, zero residual queue). Effective single-thread controls were verified across all 45 device runtime load events, and CPU-only execution without CUDA driver probing or GPU descriptor allocation was confirmed.

All 370 raw condition records and metadata files are locked under a verified bit-exact SHA-256 manifest.

---

## 2. Audit Provenance and Commit Identification

| Item | Value |
|---|---|
| **Governing Contract** | `CONTRACT-RQ4-SYSTEMS-EVALUATION-20260818-001` (Record Version 3) |
| **Contract SHA-256** | `4ccd739e1ce62d180d595dda3cf39b918085ce4c581991bef20028ac82314ef5` |
| **Schedule SHA-256** | `85d1fa7ed90dbc4d22fcd9d7ffe2105f80f6bd4716e67375133a60402e529520` |
| **Workload Manifest SHA-256** | `e09ff35a87fb41783e2f0e02c26de65f822d6128ab37f84ce91999f6cad06e50` |
| **Artifact Manifest SHA-256** | `782dd262e92432dc59aaa1618deca74dedace89a4d03aa6bbda3dc0d8ef799e1` |
| **Preflight Manifest SHA-256** | `17f13967da627286b5a5bb25c5122e922ea9da1713edd7817f90e3b40dd305ce` |
| **Candidate Runner Implementation SHA** | `0f287192f9a92bb7e3b30a6c8da43c9a445b069f` |
| **Execution Authorization Git SHA** | `24ee688fe9cabfd01a9c98e27bcd4148b8b3e541` |
| **Evidence Repository Commit SHA** | `a247d1698fbd84cca533b0c7ac56ba6eb4653109` |
| **Raw Result Directory** | `research/results/rq4/primary/HN-AISS-R4-20260818-001/attempt_004` |
| **Execution Start Time (UTC)** | `2026-08-19T15:10:00.228747+00:00` |
| **Execution End Time (UTC)** | `2026-08-19T16:41:35.617445+00:00` |
| **Total Wall-Clock Duration** | 5,495.389 s (~1h 31m 35s) |

---

## 3. Condition Completion & Accounting Closure

* **Conditions Scheduled:** 360
* **Conditions Completed:** 360 (100.0%)
* **Conditions Valid:** 360 (100.0%)
* **Conditions Invalid:** 0 (0.0%)

### Aggregate Flow Accounting
$$\text{Total Submitted} = 247,995$$
$$\text{Total Accepted} = 228,774$$
$$\text{Total Dropped} = 19,221$$
$$\text{Total Processed} = 228,774$$

* **Conservation Law Check:**
  $$\text{Total Submitted} = \text{Total Accepted} + \text{Total Dropped} \implies 247,995 = 228,774 + 19,221 \quad (\text{Exact})$$
  $$\text{Total Processed} = \text{Total Accepted} \implies 228,774 = 228,774 \quad (\text{Exact})$$
* **Queue Drainage:** Residual queue length is **0** across all 360 conditions upon condition finalization.
* **ID Disjointness & Union Closure:** Verified across all 360 conditions with zero ID collision, zero phantom flow IDs, and zero dropped-record leakage into completed sets.

---

## 4. Execution Platform & Thread Control Audit

1. **Effective Single-Thread Pool Enforcement:**
   - Evaluated using `threadpoolctl.threadpool_info()`.
   - Verified that OpenBLAS, OpenMP, and MKL numerical libraries operated with `num_threads <= 1` across all 45 device load events.
   - Status: `VERIFIED_ALL_APPLICABLE_POOLS_LE_1`.

2. **CPU-Only Isolation & Truthful CUDA Metadata:**
   - `CUDA_VISIBLE_DEVICES = ""` enforced prior to library import.
   - Host fingerprint capture truthfully recorded `torch_cuda_available: null`, `cuda_probe_performed: false`, and `cuda_runtime_status: "NOT_PROBED_CPU_ONLY_PRIMARY"`.
   - Live runtime verification confirmed **0 open `/dev/nvidia*` file descriptors** throughout the entire 360-condition execution.

3. **Runtime Memory Lifecycle Provenance:**
   - 45 runtime load events recorded in [`device_runtime_load_events.json`](file:///home/user/Documents/homenet-aiss/research/results/rq4/primary/HN-AISS-R4-20260818-001/attempt_004/device_runtime_load_events.json#L1).
   - Every condition links directly to a valid `device_load_event_id` tracking worker RSS pre-load and post-load.

---

## 5. Cryptographic Verification & Immutability

1. **SHA-256 Manifest Verification:**
   - Operator recomputed SHA-256 digests for all 370 files under `attempt_004/`.
   - Missing files: 0
   - Mismatched digests: 0
   - Manifest Status: `100% BIT-EXACT MATCH`.

2. **Prior Attempt Immutability:**
   - `attempt_001` (369 files): Verified unchanged against original SHA-256 manifest.
   - `attempt_002` (169 files): Verified unchanged against original SHA-256 manifest.
   - `attempt_003` (5 files): Verified unchanged against original SHA-256 manifest.

---

## 6. Audit Decision

The raw evidence produced in `attempt_004` is **ACCEPTED** as the authoritative primary raw dataset for RQ4 systems characterization.

* Signed: Independent Post-Execution Audit Verification
* Date: 2026-08-19
