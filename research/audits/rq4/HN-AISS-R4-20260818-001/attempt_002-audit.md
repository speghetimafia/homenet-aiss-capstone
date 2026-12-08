# RQ4 Primary Systems Evaluation — Independent Audit Report: Attempt 002

**Experiment ID:** `HN-AISS-R4-20260818-001`  
**Attempt ID:** `attempt_002`  
**Governing Contract:** `CONTRACT-RQ4-SYSTEMS-EVALUATION-20260818-001` (v3, Amendment `AMEND-RQ4-PREEXEC-20260818-001`, SHA-256 `4ccd739e1ce62d180d595dda3cf39b918085ce4c581991bef20028ac82314ef5`)  
**Execution Commit SHA:** `338402c750982e97cc273905a7db5dea15c3515e`  
**Candidate Runner Source SHA:** `9b80e692c76693b10a8d550468686149fa3aeb09`  
**Audit Date:** 2026-08-19  

---

## 1. Executive Audit Decision

* **Audit Classification:** **`INCOMPLETE_INTERRUPTED_WITH_USEFUL_DIAGNOSTIC_EVIDENCE`**
* **Primary Inference Status:** **`NOT_VALID_FOR_PRIMARY_RQ4_INFERENCE`**
* **Primary Reason:** `ONLY_161_OF_360_FROZEN_CONDITIONS_COMPLETED`
* **Interruption Context:** `REPORTED_EXTERNAL_IDE_SERVER_RESTART_DURING_CONDITION_162` (Supported by external operator/environment notice; runner process was terminated externally).
* **Manuscript Evidence Status:** **`NOT_MANUSCRIPT_EVIDENCE`** (No RQ4 numbers from attempt_002 shall enter manuscript registries).

---

## 2. Immutability & Anti-Resume Policy

* `attempt_002_resume_authorized`: `false`
* `partial_result_merging_authorized`: `false`
* The 161 completed condition outputs remain permanently preserved under their 169-file SHA-256 manifest as diagnostic evidence.
* Future primary inference must originate from a clean, uninterrupted attempt executing all 360 conditions from condition 1.

---

## 3. Provenance & Metadata Corrections

### 3.1 Candidate Runner Source SHA Correction
* **Correction ID:** `CORR-RQ4-AUTH-RUNNER-SHA-20260819-001`
* **Affected Decision:** `HUMAN-AUTH-RQ4-CORRECTIVE-ATTEMPT-002-20260819-001`
* **Incorrect Candidate Runner SHA (Typo in gate record):** `9b80e69904253ae7b8ebf4bbfbc9c7e2b109e3e3`
* **Correct Authoritative Candidate Runner SHA:** `9b80e692c76693b10a8d550468686149fa3aeb09`
* **Execution Code Impact:** None (`scripts/research/run_rq4_primary.py` in authorized execution commit `338402c` contains the exact intended evaluator-ready runner implementation).

### 3.2 Start Timestamp Provenance Reconciliation
* **Runtime-Recorded Start UTC:** `2026-08-18T20:11:19.605030+00:00` (from `environment_manifest.json`)
* **Operator-Reconstructed Start UTC:** `2026-08-18T20:11:15.000000+00:00`
* **Authoritative Source:** `environment_manifest.json`
* **Preservation Note:** The committed `attempt_status.json` is preserved byte-identically under hash lock; reconciliation is recorded in this audit.

---

## 4. Integrity & Diagnostic Verification of Attempt 002 Data

1. **SHA-256 Manifest Verification:** Recomputed and verified all 169 entries in `research/results/rq4/primary/HN-AISS-R4-20260818-001/attempt_002/sha256_manifest.json` $\to$ **100% Bit-Exact Match (0 mismatches, 0 missing)**.
2. **Condition Count & Sequence:** Exactly 161 valid condition JSON files matching the first 161 scheduled conditions in `run_schedule.json`. Last valid condition: `cond_161_Ennio_Doorbell_rep3_L1_rate20`.
3. **Interrupted Artifact:** Condition 162 (`cond_162_Ennio_Doorbell_rep3_L6_rate100.json`) was unfinalized (0 bytes) due to mid-write process termination; preserved but classified non-valid.
4. **28-Field Frozen Schema Coverage:** All 161 completed condition files contain all 28 canonical metric fields.
5. **Accounting Closures:** 100% closure satisfaction across all 161 conditions ($\text{submitted} = \text{accepted} + \text{dropped}$, $\text{processed} = \text{accepted}$, $\text{residual\_queue\_final} = 0$).
6. **Thread Control Enforcement:** `environment_manifest.json` confirms all loaded numerical thread pools (OpenBLAS, OpenMP) operated at `num_threads = 1`.
7. **Device Load Events Aggregate:** `device_runtime_load_events.json` was not emitted due to mid-run termination (`ATTEMPT_LEVEL_DEVICE_LOAD_EVENT_AGGREGATE_NOT_FINALIZED_DUE_INTERRUPTION`). Per-condition `device_load_event_id`, `s4_worker_rss_pre_load_mb`, and `s4_worker_rss_post_load_mb` are present in all 161 files.

---

## 5. Corrective Action for Attempt 003

* A future run shall be prepared under identifier **`HN-AISS-R4-20260818-001` / `attempt_003`**.
* Attempt 003 must execute the full 360-condition schedule starting from condition 1 under a stable execution environment.
* Attempt 003 is currently **NOT AUTHORIZED**.
