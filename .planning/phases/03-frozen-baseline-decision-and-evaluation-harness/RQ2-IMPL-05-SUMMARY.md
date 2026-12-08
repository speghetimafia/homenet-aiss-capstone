# RQ2-IMPL-05 Increment Summary: Append-Only Raw and Derived Evidence Ledger

**Increment ID:** `RQ2-IMPL-05`  
**Phase:** `03-frozen-baseline-decision-and-evaluation-harness`  
**Base Commit:** `3324dfad0748d429652864facdbe730dde89c811`  
**Governing Contract:** `research/contracts/rq2-policy-evaluation-contract.json` (SHA-256: `6a76ddfbc625d5815be3c7466b5052deb1436a48d6fa3177d4aa4cb78b283c09`)  
**Freeze ID:** `RQ2-CONTRACT-FREEZE-20260817-001`  
**Controlling Statistical Amendment:** `AMEND-RQ2-STAT-20260817-002`  

---

## 1. Objective

Implement a publication-grade, append-only raw and derived evidence storage layer for future RQ2 evaluations:
1. **Append-Only Experiment Layout:** `experiments/rq2/HN-AISS-R2-<YYYYMMDD>-<NNN>/attempt_<NNN>/` (`config/`, `raw/`, `derived/`, `manifests/`, `logs/`).
2. **Attempt Collision Prevention:** Pre-existing completed or failed attempts can never be overwritten, truncated, or reused.
3. **Raw Traffic-Unit Serialization:** Chunked NPZ without Python pickle (`allow_pickle=False`), preserving exact source order and deterministic shard ordering.
4. **Metric NA Applicability Preservation:** Explicit boolean masks (`ucr_applicable`, `acr_applicable`) preserve `None` (not applicable) distinctly from numeric `0.0`.
5. **Derived Evidence Persistence:** Hierarchical aggregated metrics JSON, statistical summaries, and full $B=2000$ bootstrap distributions saved cleanly.
6. **Cryptographic Integrity & Tamper Detection:** Full SHA-256 hash manifest generated upon attempt completion with fail-closed tamper detection.

---

## 2. Files Created and Modified

### Files Created:
* `src/homenet_aiss/ledger/rq2_evidence_ledger.py`: `RQ2EvidenceLedger`, constants (`RQ2_RAW_EVIDENCE_SCHEMA_VERSION = "1.0.0"`, `DEFAULT_CHUNK_SIZE = 50000`, `GOVERNED_CONTRACT_SHA256`, `GOVERNED_FREEZE_ID`, `GOVERNED_AMENDMENT_ID`).
* `tests/test_rq2_evidence_ledger.py`: 9 comprehensive unit test suites covering attempt creation, collision rejection, raw shard roundtrip with `allow_pickle=False`, metric NA applicability preservation, shard boundary invariance, completed attempt immutability, failed attempt preservation, derived/bootstrap persistence, hash manifest tamper detection, and contract parity.
* `.planning/phases/03-frozen-baseline-decision-and-evaluation-harness/RQ2-IMPL-05-SUMMARY.md`: This summary artifact.

### Files Modified:
* `src/homenet_aiss/ledger/__init__.py`: Exported `RQ2EvidenceLedger` and schema constants.
* `.planning/STATE.md`: Updated GSD increment state.

---

## 3. Storage Layout and Schema Architecture

### A. Directory Layout
```text
experiments/rq2/HN-AISS-R2-<YYYYMMDD>-<NNN>/attempt_<NNN>/
├── config/
├── raw/
│   └── <PARTITION>/
│       └── <DEVICE_NAME>/
│           └── seed_<AE_SEED>/
│               └── shard_<CHUNK_INDEX:06d>.npz
├── derived/
│   ├── hierarchical_metrics.json
│   ├── statistical_summary.json
│   └── bootstrap_distributions.npz
├── manifests/
│   ├── manifest.json
│   └── hash_manifest.json
└── logs/
    └── failure.log (if failed)
```

### B. Raw Evidence Arrays (`allow_pickle=False`)
* **Identities & Signals:** `traffic_unit_ids` (`U128`), `device_names` (`U64`), `source_file_ids` (`U128`), `source_order_indices` (`int64`), `partitions` (`U32`), `ground_truth` (`int8`), `attack_families` (`U32`), `attack_subtypes` (`U32`), `ae_seeds` (`int64`), `a` (`int8`), `if_decisions` (`int8`), `ae_decisions` (`int8`), `c` (`int8`).
* **Actions & Weights:** `actions` (`int8`, shape `(N, 2, 3)`), `action_weights` (`int8`, shape `(N, 2, 3)`).
  - Axis 1: `0 = CTX_LOW`, `1 = CTX_HIGH`.
  - Axis 2: `0 = P0`, `1 = P1`, `2 = P2`.
  - Action codes: `0 = MONITOR`, `1 = RATE_LIMIT`, `2 = BLOCK_CONTAIN`.
* **Metric Contributions & Applicability Masks:**
  - `ucr_contributions` (`float64`, shape `(N, 3)`), `ucr_applicable` (`bool_`, shape `(N,)`).
  - `acr_contributions` (`float64`, shape `(N, 3)`), `acr_applicable` (`bool_`, shape `(N,)`).
  - `acs_contributions` (`float64`, shape `(N, 3)`).
  - `d_ucr` (`float64`, shape `(N,)`), `d_acr` (`float64`, shape `(N,)`), `d_acs` (`float64`, shape `(N,)`).

---

## 4. Evidence Size Estimation

1. **Per Traffic Unit / Seed:**
   - Uncompressed logical memory: ~550 bytes / row.
   - Compressed in NPZ: ~60 to 90 bytes / row.
2. **Benign Population (111,193 rows $\times$ 5 seeds = 555,965 row-realizations):**
   - Uncompressed logical size: ~305 MB.
   - Compressed disk footprint: ~40 to 50 MB.
3. **Attack Population (6,506,674 rows $\times$ 5 seeds = 32,533,370 row-realizations):**
   - Uncompressed logical size: ~17.9 GB.
   - Compressed disk footprint: ~2.0 to 2.8 GB.
4. **Bootstrap & Metadata Evidence:**
   - $B=2000$ distributions across 5 seeds: ~80 KB.
   - Manifests, provenance, and logs: ~500 KB.
5. **Total Projected Attempt Footprint:** ~2.1 to 2.9 GB compressed (easily manageable on local storage).

---

## 5. Verification Results

* **Targeted Ledger Suite:** 9 / 9 passed in `tests/test_rq2_evidence_ledger.py`.
* **Total RQ2 Test Suite:** 49 / 49 passed across all 6 RQ2 modules.
* **Shard Boundary Invariance Proof:** Sharding synthetic rows across 5 small shards vs 2 large shards reconstructs bit-identical row sequences in exact source order.
* **Tamper Detection Proof:** Modifying 1 byte in a raw NPZ shard causes `verify_attempt_integrity` to detect SHA mismatch and fail closed.
* **Dataset Rows Accessed:** **0** (Synthetic fixtures only).
* **Final-Test Rows Accessed:** **0**.
* **Model Inference Count:** **0**.

---

## 6. Next Dependency

`RQ2-IMPL-06` — Decision Latency Benchmark Harness (`time.perf_counter_ns()`, 10,000 warmup runs, 100,000 timed evaluations, timer overhead subtraction).
