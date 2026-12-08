# HomeNet-AiSS — Phase B6-A Reference Implementation Strategy Assessment (CORRECTED)

---

> [!CAUTION]
> This document supersedes the initial assessment. It incorporates corrected AfterImage semantics and strengthened golden-oracle requirements.

---

## 1. Strategy Comparison (Updated)

| Evaluation Dimension | Option A: Wrap Original AfterImage (Kitsune-py) | Option B: Clean-Room Reimplementation with Golden Validation | Option C: Disconnect |
|---|---|---|---|
| **Description** | Direct wrapper around `ymirsky/Kitsune-py` AfterImage commit `28a654b5`. | Native Python/NumPy implementation of AfterImage equations. | Declare incompatible. |
| **Extractor Version Alignment** | Exact match to current reference (post-radius-fix, H commented out = 100 features). | Must explicitly re-enable H and choose radius semantics. | N/A. |
| **Mathematical Correctness** | Exact match to `28a654b5`. | Verifiable if matched to the same reference commit. | N/A. |
| **N-BaIoT Training Parity** | May differ from 2018 generation path. | Same risk as Option A until N-BaIoT extractor version is resolved. | N/A. |
| **Radius Formula** | Post-fix: `sqrt(var^2 + var^2)`. | Must use same post-fix formula if targeting current reference. | N/A. |
| **H Family** | H is commented out; would need explicit re-enable. | Must explicitly implement H via `HT_H.update_get_1D_Stats(srcIP, ...)`. | N/A. |
| **Covariance** | Exact residual-product `incStat_cov`. | Must implement `lastRes`, `CF3`, `w3` stateful residual-product estimator. | N/A. |
| **Testability / Unit Test Isolation** | Difficult to mock/isolate. | Clean component unit tests. | N/A. |
| **Memory & State Control** | Dict-based, limited bound management. | Explicit bounded LRU / TTL with monitored state. | None. |

---

## 2. Golden Oracle Requirements (Strengthened)

> [!IMPORTANT]
> A clean-room extractor is **NOT validated** by running a self-consistent hand-written formula generator as both oracle and implementation under test.

Validation requires an independently derived oracle:
1. **Primary oracle**: Run `ymirsky/Kitsune-py` at commit `28a654b5` (with H re-enabled) against a fixed known packet sequence, capture the 115-vector output, store as immutable golden fixtures.
2. **Secondary**: Cross-check a subset of known-simple cases against manual calculation using the exact reference formulas documented in this lock.
3. **Known limitation**: The golden oracle for the exact N-BaIoT training set cannot be reproduced without the original N-BaIoT extraction code (U1 — UNRESOLVED).

---

## 3. Recommendation

**Option B (Clean-Room) remains recommended**, with the following mandatory constraints:
1. Re-enable H stat computation: `HT_H.update_get_1D_Stats(srcIP, ...)` before `HHstat`.
2. Implement covariance as `incStat_cov` residual-product estimator (NOT simple `E[xy]`).
3. Implement radius as `sqrt(sum of var^2)` per `28a654b5`.
4. Validate parity against a golden vector derived from running Kitsune-py `28a654b5` with H re-enabled.
5. Explicitly document the unresolved risks: N-BaIoT extractor version, std-vs-var for HH/HpHp, pre/post radius fix.

**B6-B is NOT authorized until human review of this corrected assessment is complete.**
