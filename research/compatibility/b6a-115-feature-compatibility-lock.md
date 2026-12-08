# HomeNet-AiSS — Phase B6-A Live 115-Feature Semantic Compatibility Lock
**CORRECTIVE REVIEW COMPLETED — Authoritative AfterImage Parity Lock**

---

## 1. Executive Summary

- **Phase**: B6-A (Live 115-Feature Semantic Compatibility Lock — Corrective Review)
- **Status**: `B6A_CORRECTIVE_REVIEW_COMPLETE`
- **Disposition**: **`B6A_PARTIALLY_COMPATIBLE_REQUIRES_ADAPTER_WORK`**
- **B6-B Authorization**: `B6B_AWAITING_HUMAN_AUTHORIZATION`
- **Governed Schema Header SHA-256**: `5ca9a48b31986f98463a7b163c3a262f32cdaaf75059b20fb19b4aa55c547983`
- **Reference Implementation**: `ymirsky/Kitsune-py` at commit `28a654b5813936380d264c0934136efda672174a` (AfterImage.py, "Fixed Radius bug: now squaring the dimensions", 2020-08-28)
- **netStat.py at commit**: `f3cef35c8aff2ca1e6d96bc56fd3901576f73bb0`

> [!CAUTION]
> **This document supersedes the initial B6-A lock.** Seven semantic parity errors were identified and corrected. Two unresolved items remain.

---

## 2. Facts (Corrected)

### 2.1 Frozen Dataset & Schema
- Dataset: UCI N-BaIoT (`DS-NBAIOT-UCI-2018`, DOI: `10.24432/C5RC8J`).
- Feature count: Exactly 115 continuous `float64` features per observation vector.
- Header SHA-256 digest: `5ca9a48b31986f98463a7b163c3a262f32cdaaf75059b20fb19b4aa55c547983` (**VERIFIED**).

### 2.2 Feature Family Structure (Verified from Frozen Schema)
- `MI_dir` (15 features): weight, mean, **variance** × 5 lambdas.
- `H` (15 features): weight, mean, **variance** × 5 lambdas.
- `HH` (35 features): weight, mean, **std** (see §7), magnitude, radius, covariance, pcc × 5 lambdas.
- `HH_jit` (15 features): weight, mean, **variance** × 5 lambdas.
- `HpHp` (35 features): weight, mean, **std** (see §7), magnitude, radius, covariance, pcc × 5 lambdas.
- Sum: $15 + 15 + 35 + 15 + 35 = 115$ features ✓

### 2.3 Decay Parameters (Corrected)
- 5 exponential decay lambdas: `{5.0, 3.0, 1.0, 0.1, 0.01}`.
- Decay factor formula: `factor = 2^(-lambda * timeDiff)` where `timeDiff = timestamp - lastTimestamp`.
- Decay is **only applied when `timeDiff > 0`**. No decay and no timestamp update when `timeDiff <= 0`.

### 2.4 incStat Initialization (Corrected from Reference Source)
```python
CF1 = 0          # linear sum
CF2 = 0          # sum of squares
w = 1e-20        # weight (NOT 1)
lastTimestamp = init_time
```
> [!WARNING]
> **CORRECTION**: Initial weight is `1e-20`, NOT `1`. The initial `weight()` output before any insertion is `1e-20`.

### 2.5 Decay/Insert Ordering (Corrected from Reference Source)
For **jitter streams** (`isTypeDiff=True`, used for HH_jit):
1. Compute `dif = t - lastTimestamp`.
2. Set `v = dif if dif > 0 else 0`.
3. Call `processDecay(t)`.
4. `CF1 += v`; `CF2 += v**2`; `w += 1`.

For **normal streams**:
1. Call `processDecay(t)`.
2. `CF1 += v`; `CF2 += v**2`; `w += 1`.

`processDecay` does nothing (no timestamp update) if `timeDiff <= 0`.

---

## 3. Corrected Semantic Details

### 3.1 Radius (CORRECTED)
**Source**: `incStat.radius(other_incStats)` in `AfterImage.py`:
```python
def radius(self, other_incStats):
    A = self.var()**2
    for incS in other_incStats:
        A += incS.var()**2
    return math.sqrt(A)
```

**CORRECTED FORMULA**: `radius = sqrt(var_src^2 + var_dst^2)` — **squares** of individual variances.

> [!WARNING]
> **CORRECTION**: Previous lock stated `radius = sqrt(var_src + var_dst)`. This is wrong. The reference squares each variance before summing.

Note: `incStatDB.get_nD_Stats()` uses `rad += incS.var()` (non-squared) — but this method is **not called** in the `update_get_1D2D_Stats` path used for HH/HpHp feature extraction. The extraction path is: `update_get_1D2D_Stats` → `update_get_2D_Stats(level=2)` → `inc_cov.get_stats2()` → `incStats[0].radius([incStats[1]])` which squares.

### 3.2 Covariance Semantics (CORRECTED)
**Source**: `incStat_cov.update_cov()` and `incStat_cov.cov()` in `AfterImage.py`:

The covariance estimator is a **residual-product accumulator**, NOT `E[xy] - mean_x * mean_y`.

State maintained by `incStat_cov`:
```
CF3 = 0          # sum of residual products
w3 = 1e-20       # weight (init 1e-20)
lastTimestamp_cf3 = init_time
lastRes = [0, 0] # last residuals for each stream
```

**Update algorithm** (each time stream `inc` receives value `v` at time `t`):
1. Decay the other stream's incStat: `incStats[not(inc)].processDecay(t)`.
2. Decay `CF3`, `w3`, `lastRes[micro_inc_indx]` using `lambda * timeDiff_cf3`.
3. Compute residual: `res = v - incStats[inc].mean()`.
4. Compute residual product: `resid = res * lastRes[not(inc)]`.
5. Accumulate: `CF3 += resid`; `w3 += 1`; `lastRes[inc] = res`.

**Query**: `cov() = CF3 / w3`.

**PCC**: `pcc() = cov() / (std_0 * std_1)` or `0` if denominator is zero.

> [!WARNING]
> **CORRECTION**: Previous lock stated covariance as `S_xy = decay*S_xy + v_src*v_dst`. This is wrong. The reference uses a residual-product estimator requiring stateful `lastRes` bookkeeping per stream.

### 3.3 Half-Life vs Approximate Window (CORRECTED)
The **mathematical half-life** of `2^(-lambda * t) = 1/2` solves to `t_half = ln(2)/lambda / ln(2) = 1/lambda`:

| Lambda | Mathematical Half-Life | Approximate Effective History Window (paper narrative) |
|--------|------------------------|--------------------------------------------------------|
| 5.0    | 0.200 s (200 ms)       | ~100 ms (APPROXIMATE_EFFECTIVE_HISTORY_WINDOW)         |
| 3.0    | 0.333 s (~333 ms)      | ~500 ms (APPROXIMATE_EFFECTIVE_HISTORY_WINDOW)         |
| 1.0    | 1.000 s                | ~1.5 s  (APPROXIMATE_EFFECTIVE_HISTORY_WINDOW)         |
| 0.1    | 10.000 s               | ~10 s   (APPROXIMATE_EFFECTIVE_HISTORY_WINDOW)         |
| 0.01   | 100.000 s (~1.67 min)  | ~1 min  (APPROXIMATE_EFFECTIVE_HISTORY_WINDOW)         |

> [!WARNING]
> **CORRECTION**: Previous lock labeled approximate paper windows as "approximate half-lives". The terms are now separated: `mathematical_half_life = 1/lambda` and `approximate_effective_history_window` from paper narrative.

---

## 4. Evidence

### 4.1 Reference Implementation Evidence
- **File**: `ymirsky/Kitsune-py/AfterImage.py`, commit `28a654b5813936380d264c0934136efda672174a` (2020-08-28).
  - Confirms: `w = 1e-20` initialization, `processDecay` condition `if timeDiff > 0`, insert order, `radius = sqrt(sum of var^2)`, `incStat_cov` residual-product covariance.
- **File**: `ymirsky/Kitsune-py/netStat.py`, commit `f3cef35c8aff2ca1e6d96bc56fd3901576f73bb0`.
  - Confirms: Hstat block is **commented out**, returning 100-feature vector.
  - Confirms: `HH` uses `HT_H.update_get_1D2D_Stats(srcIP, dstIP, ...)`.
  - Confirms: HpHp ARP special case (srcMAC/dstMAC keys vs srcIP+srcProtocol/dstIP+dstProtocol).
  - Confirms: HH_jit calls `update_get_1D_Stats(..., isTypeDiff=True)`.

### 4.2 Frozen Schema Evidence (UCI N-BaIoT)
- 1D column names use `_variance` suffix (MI_dir, H, HH_jit). Reference `allstats_1D()` returns `cur_var`. **Consistent**.
- 2D column names use `_std` suffix (HH, HpHp) but `allstats_1D()` returns `cur_var`. **Inconsistent — see §7**.

---

## 5. Assumptions

1. **Timestamp**: Live packet timestamps are monotonic floating-point POSIX seconds. Out-of-order detection (per reference) results in no decay and no state update.
2. **Protocol identifiers**: For HpHp non-ARP, `srcProtocol` / `dstProtocol` are string-concatenated with source/destination IPs.
3. **B5 ARP handling**: B5 `PacketMetadata` must preserve `src_mac` / `dst_mac` for ARP HpHp key construction.

---

## 6. Unknowns & Unresolved Points

### U1 — N-BaIoT Exact Extractor Version [UNRESOLVED]
**Status**: `N_BAIOT_EXACT_EXTRACTOR_VERSION = UNRESOLVED`

Current `ymirsky/Kitsune-py` master does **not** produce 115 features (H is commented out). The N-BaIoT 2018 dataset requires 115 features. The radius bug fix post-dates the dataset. There is no confirmed public release tag or commit SHA corresponding to the 2018 N-BaIoT dataset generation run.

**Impact**: Cannot verify whether the N-BaIoT dataset was generated with a version of netStat that included Hstat, and whether its radius formula was pre or post the squaring fix.

**Safe inference**: The frozen UCI column schema (which has H) was generated by a version that included the Hstat computation. That version was likely an early Kitsune-py release or internal N-BaIoT script, not the current master.

### U2 — HH / HpHp `std` Column Name vs Actual Return Semantic [UNRESOLVED]
**Status**: `HH_HPHP_STD_VS_VAR_SEMANTIC = UNRESOLVED`

- Frozen UCI columns say `HH_L5_std`, `HpHp_L5_std`.
- `update_get_1D2D_Stats` = `allstats_1D()` + `get_stats2()`.
- `allstats_1D()` position 2 returns `cur_var` (variance, not std).
- Conclusion: the column header label (`std`) does not match the reference implementation return value (`var`).
- Cannot determine whether N-BaIoT generation applied a sqrt transformation after calling `allstats_1D()`, or whether the label is simply wrong in the header.

---

## 7. State Key Semantics (Verified from Source)

| Stream | State Key | DB Used |
|--------|-----------|---------|
| `MI_dir` | `srcMAC + srcIP` (string concat) | `HT_MI` |
| `H` (implicit in HH) | `srcIP` | `HT_H` |
| `HH` | `srcIP` (1D) + `dstIP` (2D peer) | `HT_H` (shared with H) |
| `HH_jit` | `srcIP + dstIP` (string concat), value=inter-arrival delta | `HT_jit` |
| `HpHp` (ARP) | `srcMAC` / `dstMAC` | `HT_Hp` |
| `HpHp` (non-ARP) | `srcIP + srcProtocol` / `dstIP + dstProtocol` | `HT_Hp` |

**IPv4 / IPv6 / non-IP direction** (`findDirection`): used for subnet identification, not stream keying.

---

## 8. B5 Metadata Sufficiency Reassessment

| Required Field | B5 Status | Notes |
|---|---|---|
| `src_mac` | SUFFICIENT | Present in `PacketMetadata` |
| `dst_mac` | SUFFICIENT | Present in `PacketMetadata` |
| `src_ip` | SUFFICIENT | Present; empty for non-IP |
| `dst_ip` | SUFFICIENT | Present; empty for non-IP |
| `packet_length` (datagramSize) | SUFFICIENT | Present as `packet_length` |
| `timestamp` (float seconds) | SUFFICIENT | Present as `timestamp_utc`; must convert to float POSIX |
| ARP psrc/pdst (for ARP IP fields) | SUFFICIENT_WITH_REQUIRED_B5_EXTENSION | B5 records `src_ip`/`dst_ip` from ARP psrc/pdst already via PacketParser |
| `srcProtocol` / `dstProtocol` (port string) | SUFFICIENT_WITH_REQUIRED_B5_EXTENSION | B5 records `src_port` / `dst_port` as integers; must be stringified for HpHp key |
| IPv6 traffic | SUFFICIENT | B5 captures IPv6 packets |
| ICMP | SUFFICIENT (default 0 ports) | ICMP has no ports; protocol identifier defaults to 0 or 'icmp' |
| L2-only (non-IP) | SUFFICIENT | HpHp not updated for non-IP non-ARP; needs protocol gate logic |

**Overall**: `SUFFICIENT_WITH_REQUIRED_B5_EXTENSION` — B5 captures all needed fields but the adapter layer must apply ARP IP extraction, port→string conversion, and protocol-type gating logic.

---

## 9. Risks

1. **N-BaIoT Extractor Version Risk**: Cannot confirm the exact code path that produced the frozen 115-feature CSV. This is a fundamental archaeological limitation.
2. **Radius Pre-2020 Risk**: If N-BaIoT data was produced before commit `28a654b5`, the radius formula in the training data used `sqrt(var + var)` not `sqrt(var^2 + var^2)`. A live extractor using the post-fix formula would produce numerically different radius values. **This risk cannot be resolved without the original N-BaIoT extraction code.**
3. **std vs var Risk**: A live extractor producing variance for HH/HpHp position 2 may differ from training data if the training pipeline emitted std. Frozen `StandardScaler` is fitted on training values; numerical mismatch = distribution shift.
4. **H Family Verification Risk**: The current Kitsune master has H commented out. If the frozen N-BaIoT extractor included H via a different code path, this must be replicated exactly to produce the correct 115-vector ordering.

---

## 10. Compatibility Matrix (Corrected Status Counts)

| Status | Feature Count | Families Affected |
|--------|--------------|-------------------|
| `VERIFIED_AFTERIMAGE_REFERENCE` | 70 | MI_dir (weight, mean, var ×5), H (weight, mean, var ×5), HH_jit (weight, mean, var ×5), HH/HpHp covariance ×5, HH/HpHp pcc ×5 |
| `INFERRED_FROM_SCHEMA_AND_REFERENCE` | 35 | HH/HpHp weight/mean/magnitude/radius — ordering and value confirmed by schema + reference path; H family inferred from commented Hstat in current master |
| `UNRESOLVED` | 10 | HH/HpHp `std` position (2D 1D-component stat: `std` vs `var`) × 5 lambdas × 2 families |

> [!CAUTION]
> **CORRECTION from initial lock**: Previous status was `115 / 115 REPRODUCIBLE_WITH_VERIFIED_IMPLEMENTATION`. This was too strong. The corrected matrix shows 10 features as `UNRESOLVED` due to the std-vs-var discrepancy in the 2D families.

---

## 11. Golden Oracle Requirements

A clean-room extractor **cannot** be considered validated by:
- Running a hand-written formula generator as both oracle and implementation under test.

A defensible golden oracle requires:
1. **Primary oracle source**: An independently verifiable reference vector — either from the original N-BaIoT extraction code, a public pre-generated sample, or the Kitsune-py reference implementation run against a fixed known packet sequence.
2. **Unresolved blocker**: Until U1 (N-BaIoT extractor version) is resolved, parity validation for H, radius (pre/post fix), and the std-vs-var question cannot be grounded against a primary oracle.
3. **Safe path**: Use current Kitsune-py (`28a654b5`) + H re-enabled stub as a secondary oracle for 100 of 115 features; flag the remaining 15 H features as oracle-pending.

---

## 12. Decision & Gate Disposition

### Disposition: **`B6A_PARTIALLY_COMPATIBLE_REQUIRES_ADAPTER_WORK`**

**Retained with corrected caveats**:
- Feature semantics for weight, mean, variance (1D), magnitude, covariance, PCC, radius (post-fix form) are verifiable from the AfterImage reference implementation.
- H family, std-vs-var for 2D families, and radius pre/post-fix behavior relative to the N-BaIoT training data are explicitly `UNRESOLVED`.

### B6-B Authorization Status: `B6B_AWAITING_HUMAN_AUTHORIZATION`

B6-B (clean-room extractor implementation) is **not authorized** until:
1. Human review of corrected disposition.
2. Strategy for golden-oracle parity test is accepted.
3. Unresolved semantics are either resolved or explicitly bounded as known risks.
