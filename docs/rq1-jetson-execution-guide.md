# RQ1 Constrained-Edge Resource Benchmark — Jetson Nano Execution Guide

This document defines the authoritative, frozen protocol for deploying, verifying, and executing the RQ1 detector-level resource benchmark on the physical **NVIDIA Jetson Nano Developer Kit 4GB**.

---

## 1. Frozen Pre-Deployment Checksums

Before initiating target setup, the following identities must match exactly:

* **Protocol Status:** `RESOURCE_BENCHMARK_PROTOCOL_FROZEN` (approved 2026-08-16)
* **Governed Resource Contract:** [`research/contracts/rq1-resource-benchmark-contract.json`](file:///home/user/Documents/homenet-aiss/research/contracts/rq1-resource-benchmark-contract.json)
* **Track A Freeze Manifest SHA-256:** `747f96f1064872c5d6fcae8bab35b2b8e05ddeebcbc1d108a256550130b2c85b`
* **Authorized Workload Manifest SHA-256:** `278d58d1eed7cbe94dd5d8ecf17210c15befe77ab8c946ac2438dfc1850e8742`
* **Portable Workload Bundle:** `rq1-resource-workload-v1.tar.gz`
  * Bundle SHA-256: `581fb38398f916c0969209f3b9f4ee96cce147b097775c398e5ea58933dae230`
  * Size: `49,653,321 bytes` (20 files total: 18 NPZ fixtures + manifest + inventory)
  * Bundle Inventory SHA-256: `fa8252e2c5b2ed17976386e6849170bdaf060d6ab92f571e5ac512de33cdd1d6`
* **N-BaIoT Source ZIP SHA-256:** `64929678b081d8e579a8d7c488cf11cc588403f282d5fb065b4156edbd55de9b`
* **115-Feature Schema Header SHA-256:** `5ca9a48b31986f98463a7b163c3a262f32cdaaf75059b20fb19b4aa55c547983`

---

## 2. Phase 1: Target Hardware & Runtime Probe (Read-Only)

When first connected to the physical Jetson Nano board, **do not alter or install system packages**. Perform the read-only hardware and runtime probe first.

```bash
# 1. Check Board Identity
cat /proc/device-tree/model
# Expected: "NVIDIA Jetson Nano Developer Kit"

# 2. Check L4T Tegra Release
cat /etc/nv_tegra_release

# 3. Check Kernel and Architecture
uname -a

# 4. Check OS Release
cat /etc/os-release

# 5. Check Python & Preinstalled Machine Learning Packages
python3 --version
python3 -c "import torch; print('Torch:', torch.__version__, 'CUDA available:', torch.cuda.is_available())" 2>/dev/null || echo "Torch not installed"
python3 -c "import sklearn; print('sklearn:', sklearn.__version__)" 2>/dev/null || echo "sklearn not installed"
python3 -c "import numpy; print('numpy:', numpy.__version__)" 2>/dev/null || echo "numpy not installed"
python3 -c "import joblib; print('joblib:', joblib.__version__)" 2>/dev/null || echo "joblib not installed"

# 6. Check Jetson Telemetry Tools
which tegrastats nvpmodel jetson_clocks
```

Report these facts for human methodology review prior to making runtime environment decisions.

---

## 3. Phase 2: Workload Bundle Deployment & Integrity Verification

On the target board, unpack the portable workload bundle into `research/workloads/rq1-resource/`. **Do NOT regenerate the workload on the Jetson.**

```bash
# Extract bundle
tar -xzf rq1-resource-workload-v1.tar.gz -C research/workloads/rq1-resource/ --strip-components=1

# Execute Workload Validation Mode
python3 -m homenet_aiss.benchmarking.cli --mode WORKLOAD_VALIDATION
```

Expected output:
```json
{
  "status": "COMPLETED",
  "mode": "WORKLOAD_VALIDATION",
  "semantic_fixtures_verified": 18,
  "file_hashes_verified": 18,
  "total_validation_rows_verified": 111183,
  "final_test_rows_accessed": 0
}
```

---

## 4. Phase 3: Artifact Deserialization & Compatibility Gate

Before formal timing measurements, verify that all 63 frozen Phase 1B models deserialize faithfully on the target runtime without accessing final-test data:

```bash
# Run target preflight guard
python3 -m homenet_aiss.benchmarking.cli --preflight-only --mode FORMAL_JETSON_RESOURCE
```

If any model fails to deserialize or if PyTorch/scikit-learn outputs deviate beyond acceptable numerical precision:
* **Halt immediately.**
* Raise `RESEARCH_REFERENCE_AE_RUNTIME_INCOMPATIBLE`.
* Do not convert to TorchScript or TFLite silently.

---

## 5. Phase 4: Formal Publication Benchmark Execution (Human-Gated)

Formal execution is authorized only after Phases 1–3 pass and human review approves target telemetry readiness.

```bash
# Formal Publication-Grade Benchmark Command
python3 -m homenet_aiss.benchmarking.cli \
  --mode FORMAL_JETSON_RESOURCE \
  --experiment-id HN-AISS-R1-RES-YYYYMMDD-001 \
  --attempt-id attempt_001 \
  --base-artifacts-dir experiments/track_a/HN-AISS-P1B-20260816-001/attempt_001
```

* Strict fail-closed requirements:
  * Clean Git working tree (`git_clean == True`)
  * Target host positively identified as `JETSON_NANO_TARGET`
  * Workload manifest SHA matches authorized contract
  * Target experiment directory does not already exist (append-only protection)
  * Final test rows accessed == 0.
