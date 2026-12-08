# RQ2-IMPL-06 Increment Summary: Pure CPU Policy Decision Latency Benchmark

**Increment ID:** `RQ2-IMPL-06`  
**Phase:** `03-frozen-baseline-decision-and-evaluation-harness`  
**Base Commit:** `d1fe5a3f3ac2a7db9765a47f51ff1a321119c17b`  
**Governing Contract:** `research/contracts/rq2-policy-evaluation-contract.json` (SHA-256: `6a76ddfbc625d5815be3c7466b5052deb1436a48d6fa3177d4aa4cb78b283c09`)  
**Freeze ID:** `RQ2-CONTRACT-FREEZE-20260817-001`  

---

## 1. Objective

Implement an isolated, reproducible micro-benchmark to measure the CPU execution latency of the frozen scalar policy evaluation functions (`P0`, `P1`, `P2`):
1. **Scientific Boundary:** Measures `POLICY_RULE_CPU_LATENCY` only. Does NOT measure end-to-end response latency, network containment latency, packet inspection, firewall enforcement (iptables/nftables), API transport, or scenario orchestration.
2. **Observation Unit:** Exactly one scalar policy invocation (`evaluate_p0`, `evaluate_p1`, `evaluate_p2`) with inputs resident in memory prior to timer start.
3. **Branch Space Coverage:** Pre-defined deterministic workloads covering all governed branches (`MONITOR`, `RATE_LIMIT`, `BLOCK_CONTAIN`, and P2 $C=0$ demotion). Zero runtime random numbers.
4. **Execution Protocol:** 10,000 warmup invocations and 100,000 timed invocations per policy using `time.perf_counter_ns()`.
5. **Null Timer Baseline Calibration:** 100,000 timed observations of `_noop()`, with median baseline reference subtraction (`adjusted_ns = raw_ns - baseline_reference_ns`). Negative adjusted observations are preserved as signed integers without zero-clipping.
6. **GC Management:** Cyclic GC is disabled during warmup/timing and restored in a `try...finally` block.
7. **Derived Statistics:** Mean, median, and p99 (`method="linear"`) in nanoseconds and microseconds.

---

## 2. Files Created and Modified

### Files Created:
* `src/homenet_aiss/benchmarking/policy_latency.py`: `PolicyLatencyBenchmarkRunner`, `PolicyLatencyBenchmarkResult`, `PolicyLatencyResult`, `PolicyLatencySummary`, workloads (`WORKLOAD_P0`, `WORKLOAD_P1`, `WORKLOAD_P2`), constants (`FORMAL_WARMUP_COUNT = 10000`, `FORMAL_TIMED_COUNT = 100000`, `FORMAL_P99_METHOD = "linear"`).
* `tests/test_rq2_policy_latency.py`: 8 unit test suites covering timer boundary isolation, exact counts, unclipped baseline subtraction, summary statistics, branch coverage, GC state restoration, clock info/provenance capture, and timing array export.
* `.planning/phases/03-frozen-baseline-decision-and-evaluation-harness/RQ2-IMPL-06-SUMMARY.md`: This summary artifact.

### Files Modified:
* `src/homenet_aiss/benchmarking/__init__.py`: Exported policy latency benchmark runners and data structures.
* `.planning/STATE.md`: Updated GSD state.

---

## 3. Benchmark Architecture and Timing Isolation

### A. Timing Wrapper
```python
# Pure timed region
t0 = timer_fn()
action = eval_fn(a, v, d, c)
t1 = timer_fn()
raw_timings[i] = t1 - t0
timed_checksum += int(action.value)
```

### B. Baseline Subtraction Rule
* Null baseline calibration: $T_{\text{null}, i} = t_1 - t_0$ over `_noop()`.
* Reference: $T_{\text{ref}} = \text{median}(T_{\text{null}})$.
* Adjusted timing: $T_{\text{adj}, i} = T_{\text{raw}, i} - T_{\text{ref}}$.
* **No zero clipping:** Negative values are retained to accurately reflect timing wrapper noise.

---

## 4. Verification Results

* **Policy Latency Test Suite:** 8 / 8 passed in `tests/test_rq2_policy_latency.py`.
* **Total RQ2 Test Suite:** 57 / 57 passed across all 7 RQ2 modules.
* **Full Repository Pytest Suite:** 147 / 147 passed cleanly.
* **Node Contract Validators:** 31 / 31 passed (`scripts/validate-phase0-contract.test.cjs`).
* **Dataset Rows Accessed:** **0** (Zero dataset access).
* **Final-Test Rows Accessed:** **0**.
* **Model Inference Count:** **0**.
* **Empirical RQ2 Policy-Effect Results:** **None** (`RQ2_RESULTS = UNKNOWN`).

---

## 5. Next Dependency

`RQ2-IMPL-07` — Development-Validation Policy Evaluation Runner.
