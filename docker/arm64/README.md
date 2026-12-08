# ARM64 Linux Userspace Portability Container

## Scope & Purpose
This container setup provides an emulated `linux/arm64` runtime environment to validate that frozen HomeNet-AiSS anomaly detection artifacts (`preprocessor.joblib`, `isolation_forest_primary.joblib`, PyTorch `ae_*.pt` models) can be loaded and executed on ARM64 Linux userspace without retraining or silent model conversion.

## Important Governance Boundaries
- **Activity Kind:** `DEPLOYMENT_COMPATIBILITY_VALIDATION`
- **Emulation Mode:** QEMU / Docker emulation (`--platform linux/arm64`)
- **Performance Claims:** PROHIBITED (QEMU execution time has no physical hardware or RQ1 significance)
- **Physical Jetson Status:** `DEFERRED_HARDWARE_UNAVAILABLE`
- **x86 to Jetson Transferability:** `UNKNOWN`

## Build & Run Instructions
```bash
# 1. Build ARM64 container image
docker build --platform linux/arm64 -t homenet-aiss-arm64-portability:latest -f docker/arm64/Dockerfile .

# 2. Run portability validation suite
docker run --rm --platform linux/arm64 \
  -v $(pwd)/experiments:/app/experiments:ro \
  -v $(pwd)/research/workloads/arm64-portability:/app/research/workloads/arm64-portability:ro \
  homenet-aiss-arm64-portability:latest
```
