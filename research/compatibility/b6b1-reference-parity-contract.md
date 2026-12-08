# Phase B6-B1 AfterImage Core Reference Parity Contract

## 1. Overview
This document establishes the governed reference parity contract for the clean-room Python implementation of the AfterImage incremental damped statistics engine ([`stream_stats.py`](file:///home/user/Documents/homenet-aiss/src/homenet_aiss/ingestion/stream_stats.py)).

- **Phase**: B6-B1 (Clean-Room AfterImage Core + Independent Reference Oracle)
- **Status**: **`B6B1_AFTERIMAGE_CORE_REFERENCE_PARITY_ACCEPTED`**
- **Attempt**: Attempt 002 (Attempt 001 marked `INVALID_REFERENCE_ORACLE` in [`b6b1-attempt-history.md`](file:///home/user/Documents/homenet-aiss/research/compatibility/b6b1-attempt-history.md))
- **B6-B2 Authorization**: **`NOT_AUTHORIZED`**
- **Live Detector Inference**: **`NOT_AUTHORIZED`**

---

## 2. Governed Reference Baseline & Provenance
- **Upstream Repository**: `ymirsky/Kitsune-py`
- **AfterImage.py Commit**: [`28a654b5813936380d264c0934136efda672174a`](https://github.com/ymirsky/Kitsune-py/blob/28a654b5813936380d264c0934136efda672174a/AfterImage.py)
- **netStat.py Commit**: [`f3cef35c8aff2ca1e6d96bc56fd3901576f73bb0`](https://github.com/ymirsky/Kitsune-py/blob/f3cef35c8aff2ca1e6d96bc56fd3901576f73bb0/netStat.py)
- **Raw Upstream Bytes SHA256**: `baff6a4e490ced5c56eafdba49421b46040f9fb1b3bf268a5030aeb5cefc3836`
- **Local Reference File SHA256**: `2046762b3db4abe92bcb792be78a5a2c30e086fddb0ba9687feb550f01738c42`
- **Exact Byte Match**: `false` (local copy stripped trailing whitespace for git diff compliance)
- **Semantic Source Match**: `true` (algorithm logic and execution behavior are identical)
- **Integrity Manifest**: [`research/compatibility/b6b1-upstream-reference-integrity.json`](file:///home/user/Documents/homenet-aiss/research/compatibility/b6b1-upstream-reference-integrity.json)
- **Oracle Harness**: [`scripts/compatibility/run_afterimage_reference.py`](file:///home/user/Documents/homenet-aiss/scripts/compatibility/run_afterimage_reference.py) executing exact upstream source copy [`tests/reference/AfterImage.py`](file:///home/user/Documents/homenet-aiss/tests/reference/AfterImage.py).

---

## 3. Predeclared Numerical Tolerance Contract
- **Relative Tolerance (`rtol`)**: `1e-12`
- **Absolute Tolerance (`atol`)**: `1e-12`
- **Rule**: Tolerance was predeclared before running candidate parity evaluation and was not modified post-hoc.

---

## 4. Evaluated Event-Driven Primitives & Equations

### 4.1 1D Damped Statistics (`DampedStat1D`)
- **Initialization**: $CF_1 = 0.0, CF_2 = 0.0, w = 10^{-20}, t_{\text{last}} = t_{\text{init}}$
- **Decay**: If $\Delta t = t - t_{\text{last}} > 0$:
  $$\text{factor} = 2^{-\lambda \Delta t}$$
  $$CF_1 \gets CF_1 \cdot \text{factor}, \quad CF_2 \gets CF_2 \cdot \text{factor}, \quad w \gets w \cdot \text{factor}, \quad t_{\text{last}} \gets t$$
- **Insertion**: $CF_1 \gets CF_1 + v, \quad CF_2 \gets CF_2 + v^2, \quad w \gets w + 1$
- **Jitter Mode (`is_type_diff=True`)**: $v = \Delta t$ if $\Delta t > 0$ else $0.0$.
- **Outputs**:
  - $\text{weight} = w$
  - $\text{mean} = \frac{CF_1}{w}$
  - $\text{variance} = \left| \frac{CF_2}{w} - \text{mean}^2 \right|$
  - $\text{std} = \sqrt{\text{variance}}$

### 4.2 2D Event-Driven Residual Covariance (`DampedCovariance`)
- **Initialization**: $CF_3 = 0.0, w_3 = 10^{-20}, t_{\text{last\_cf3}} = t_{\text{init}}, \text{lastRes} = [0, 0]$
- **Event Update (`update_cov(stream_id, v, t)`)**:
  When stream $\text{inc} \in \{0, 1\}$ emits event $(v, t)$:
  1. Decay opposite stream: `other_stat.process_decay(t)`
  2. Decay covariance accumulator: $\text{factor} = 2^{-\lambda_{\text{inc}} \Delta t}$ if $\Delta t_{\text{cf3}} > 0$; $CF_3 \gets CF_3 \cdot \text{factor}, w_3 \gets w_3 \cdot \text{factor}, \text{lastRes}[\text{inc}] \gets \text{lastRes}[\text{inc}] \cdot \text{factor}, t_{\text{last\_cf3}} \gets t$
  3. Compute residual: $\text{res} = v - \text{mean}_{\text{inc,new}}$
  4. Compute residual product: $\text{resid} = \text{res} \cdot \text{lastRes}[\text{other\_inc}]$
  5. Update: $CF_3 \gets CF_3 + \text{resid}, w_3 \gets w_3 + 1, \text{lastRes}[\text{inc}] \gets \text{res}$
- **Derived Outputs**:
  - $\text{covariance} = \frac{CF_3}{w_3}$
  - $\text{PCC} = \frac{\text{covariance}}{\text{std}_A \cdot \text{std}_B}$ if $\text{std}_A \cdot \text{std}_B \ne 0$ else $0.0$
  - $\text{radius} = \sqrt{\text{var}_A^2 + \text{var}_B^2}$
  - $\text{magnitude} = \sqrt{\text{mean}_A^2 + \text{mean}_B^2}$

---

## 5. Unresolved Items Preserved
- `N_BAIOT_EXACT_EXTRACTOR_VERSION = UNRESOLVED`
- `HH_HPHP_STD_VS_VAR_SEMANTIC = UNRESOLVED`

---

## 6. Scope Boundaries & Non-Claims
- **No full 115-vector claim**: Full packet-to-115-vector routing (`packet_feature_adapter.py`) is NOT implemented in B6-B1.
- **No live detector inference**: Detector model inference remains disconnected.
- **B6-B2 remains human-gated**.
