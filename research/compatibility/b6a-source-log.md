# HomeNet-AiSS — Phase B6-A Source & Provenance Log (CORRECTED)
**CORRECTIVE REVIEW 2026-08-20 — Authoritative Citations with Exact Commit SHAs**

---

> [!CAUTION]
> This log supersedes the original B6-A source log. Kitsune reference implementation and N-BaIoT dataset generator are now explicitly separated as distinct evidence sources.

---

## 1. Reference Implementation — Kitsune-py (NOT directly N-BaIoT generator)

### Source 1a: Kitsune-py / AfterImage.py
- **Repository**: `https://github.com/ymirsky/Kitsune-py`
- **File**: `AfterImage.py`
- **Commit inspected**: `28a654b5813936380d264c0934136efda672174a`
- **Commit message**: "Fixed Radius bug: now squaring the dimensions"
- **Commit date**: 2020-08-28
- **License**: MIT
- **Evidence type**: `KITSUNE_REFERENCE_IMPLEMENTATION`
- **Relevant classes/functions**:
  - `incStat.__init__`: `CF1=0, CF2=0, w=1e-20, lastTimestamp=init_time`
  - `incStat.processDecay`: applies `factor = 2^(-Lambda * timeDiff)` only when `timeDiff > 0`
  - `incStat.insert`: applies `processDecay` then `CF1+=v; CF2+=v**2; w+=1`
  - `incStat.allstats_1D`: returns `[w, mean, var]` (NOT std)
  - `incStat.getHeaders_1D`: returns `["weight", "mean", "std"]` (header says std, returns var)
  - `incStat.radius`: `sqrt(self.var()**2 + sum(incS.var()**2 for incS in other_incStats))`
  - `incStat_cov.__init__`: `CF3=0, w3=1e-20, lastRes=[0,0]`
  - `incStat_cov.update_cov`: residual-product accumulator using `lastRes`
  - `incStat_cov.cov`: `CF3 / w3`
  - `incStat_cov.pcc`: `cov() / (std_0 * std_1)` or `0`
- **Critical notes**:
  - Radius was buggy before this commit (was NOT squaring variances). N-BaIoT 2018 dataset predates this fix.
  - This is the Kitsune reference implementation, not the confirmed N-BaIoT dataset generation script.

### Source 1b: Kitsune-py / netStat.py
- **Repository**: `https://github.com/ymirsky/Kitsune-py`
- **File**: `netStat.py`
- **Commit inspected**: `f3cef35c8aff2ca1e6d96bc56fd3901576f73bb0`
- **Commit message**: "Fixed 'AfterImage.py' not found error"
- **Evidence type**: `KITSUNE_REFERENCE_IMPLEMENTATION`
- **Key facts confirmed**:
  - `Lambdas` default: `[5, 3, 1, .1, .01]`
  - Hstat block is **COMMENTED OUT** → `updateGetStats` returns `MIstat + HHstat + HHstat_jit + HpHpstat` = 100 features.
  - `HHstat` uses `HT_H.update_get_1D2D_Stats(srcIP, dstIP, ...)`.
  - `HH_jit` uses `HT_jit.update_get_1D_Stats(srcIP+dstIP, ..., isTypeDiff=True)`.
  - `HpHp` ARP special case: keys = `srcMAC` / `dstMAC`.
  - `HpHp` non-ARP: keys = `srcIP + srcProtocol` / `dstIP + dstProtocol` (string concat).

---

## 2. N-BaIoT Dataset — Specific Extractor Evidence

### Source 2a: UCI N-BaIoT Dataset
- **Title**: Detection of IoT Botnet Attacks N-BaIoT
- **Authors**: Yair Meidan, Michael Bohadana, Asaf Shabtai, Yuval Elovici
- **Year**: 2018
- **Repository URI / DOI**: `10.24432/C5RC8J`
- **Evidence type**: `N_BAIOT_DATASET_RECORD`
- **Facts established from UCI data**:
  - 115 continuous float64 feature columns confirmed.
  - Column ordering: `MI_dir_*` (15), `H_*` (15), `HH_*` (35), `HH_jit_*` (15), `HpHp_*` (35).
  - 1D column name suffix: `_variance` (MI_dir, H, HH_jit).
  - 2D first column suffix (3rd per 7-stat block): `_std` (HH, HpHp).
  - Header SHA-256 digest: `5ca9a48b31986f98463a7b163c3a262f32cdaaf75059b20fb19b4aa55c547983`.

### Source 2b: N-BaIoT-Specific Extraction Code
- **Status**: `N_BAIOT_EXACT_EXTRACTOR_VERSION = UNRESOLVED`
- No public commit tag or release corresponding to the 2018 N-BaIoT dataset generation has been confirmed.
- The current Kitsune-py master does not produce 115 features (Hstat is commented out).
- The radius bug fix (2020-08-28) post-dates the N-BaIoT dataset (2018).
- **Impact**: Radius formula in training data may differ from current reference.

---

## 3. Primary Academic Sources

### Source 3a: N-BaIoT Paper
- **Title**: N-BaIoT: Network-Based Detection of IoT Botnet Attacks Using Deep Autoencoders
- **Authors**: Yair Meidan et al.
- **Year**: 2018
- **DOI**: `10.1109/MPRV.2018.03367731` | arXiv:1805.03409
- **Evidence type**: `N_BAIOT_PAPER`
- **Claims supported**: Feature extraction methodology via AfterImage; 5 stream families; 5 decay lambdas; per-packet online statistics.

### Source 3b: Kitsune Paper
- **Title**: Kitsune: An Ensemble of Autoencoders for Online Network Intrusion Detection
- **Authors**: Yisroel Mirsky et al.
- **Year**: 2018
- **DOI**: `10.14722/ndss.2018.23204` | arXiv:1802.09089
- **Evidence type**: `KITSUNE_PAPER`
- **Claims supported**: AfterImage framework mathematical derivations; incStat/incStat_cov algorithms.
