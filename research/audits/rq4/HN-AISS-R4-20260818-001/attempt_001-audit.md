# RQ4 Primary Benchmark Attempt 001 — Independent Audit Report

- **Experiment ID:** `HN-AISS-R4-20260818-001`
- **Attempt ID:** `attempt_001`
- **Audit Date:** 2026-08-19
- **Auditor:** Human Research Governance & Lead Auditor
- **Audit Classification:** `INVALID_FOR_PRIMARY_RQ4_INFERENCE_WITH_USEFUL_DIAGNOSTIC_EVIDENCE`
- **Primary Failure Class:** `FROZEN_THREAD_CONTROL_NOT_EFFECTIVELY_ENFORCED`
- **Secondary Failure Class:** `FROZEN_RESOURCE_METRICS_INCOMPLETE`
- **Preservation Directive:** Attempt 001 raw evidence is permanently preserved and locked under its 369-file SHA-256 manifest. It is **NOT** manuscript evidence and must not be used for scientific inferences.

---

## 1. Audit Findings

### Finding A: Effective Thread-Pool Enforcement Failure (Primary)
* **Contract Specification:** Frozen contract requires single-threaded CPU execution controls:
  - `OMP_NUM_THREADS = 1`
  - `OPENBLAS_NUM_THREADS = 1`
  - `MKL_NUM_THREADS = 1`
  - `torch_num_threads = 1`
  - `torch_num_interop_threads = 1`
* **Observed State in Attempt 001:** While environment variables were recorded as `"1"`, the loaded numerical thread pools initialized by NumPy, SciPy, and scikit-learn reported `num_threads = 12`.
* **Root Cause:** In the attempt 001 execution runner, numerical libraries were imported at module level *before* environment variables were exported and runtime thread-pool limits (`threadpoolctl.threadpool_limits`) were applied.
* **Methodological Impact:** Thread parallelism alters per-record inference throughput and latency distributions. This directly changes downstream queue backlog accumulation, queue wait times, and the onset of `DROP_NEW` queue saturation. Therefore, the entire primary operating envelope is qualified, and attempt 001 cannot serve as publication-grade evidence.

### Finding B: Missing Frozen Resource Metric Fields (Secondary)
* **Contract Specification:** Frozen contract requires explicit pre-load and post-load worker memory baselines:
  - `s4_worker_rss_pre_load_mb`
  - `s4_worker_rss_post_load_mb`
  - Canonical field names: `residual_queue_final`, `post_measurement_completions`, `drain_duration`, `outstanding_accepted_work_at_measurement_end`.
* **Observed State in Attempt 001:** Device load-event memory baselines were not captured during device switching, and certain metric names used runner-internal aliases rather than exact frozen contract field names.

---

## 2. Corrective Directives for Attempt 002

1. **Module Startup Ordering:** Export thread-control environment variables before importing any numerical packages (NumPy, SciPy, sklearn, PyTorch).
2. **Runtime Thread-Pool Control:** Wrap the execution loop with `threadpoolctl.threadpool_limits(limits=1)` and enforce `torch.set_num_threads(1)` and `torch.set_num_interop_threads(1)`.
3. **Fail-Closed Runtime Inspection:** Check `threadpoolctl.threadpool_info()`. If any applicable numerical pool reports `num_threads > 1`, raise `PRIMARY_EFFECTIVE_THREAD_CONTROL_VIOLATION` immediately before executing any condition.
4. **Environment Manifest Separation:** Record both `requested_thread_controls` and `observed_effective_thread_pools` alongside `effective_thread_control_status`.
5. **Memory Baseline Capture:** Capture `s4_worker_rss_pre_load_mb` before resolving device runtime artifacts and `s4_worker_rss_post_load_mb` after loading artifacts and evaluator before warmup.
6. **Frozen Field Name Schema:** Emit all frozen metric fields explicitly.
7. **Attempt Provenance:** Maintain the same experiment ID `HN-AISS-R4-20260818-001` and execute corrective attempt as `attempt_002` once authorized.

---

## 3. Manuscript Evidence Invariant

Attempt 001 is classified as diagnostic evidence only. No numeric value, table, or figure from attempt 001 shall enter:
- `research/manuscript-evidence/evidence-registry.json`
- `research/manuscript-evidence/claim-registry.json`
- `research/manuscript-evidence/table-registry.json`
- `research/manuscript-evidence/figure-registry.json`
