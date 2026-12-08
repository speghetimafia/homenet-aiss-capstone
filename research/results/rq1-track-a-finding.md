# RQ1 Track A Empirical Finding: Lightweight Anomaly Detector Evaluation

- **Status:** `frozen-finding`
- **Date:** `2026-08-16`
- **Authoritative Experiment:** `HN-AISS-R1-20260816-001`
- **Attempt:** `attempt_002`
- **Execution Commit SHA:** `e2657131ff97b7c16a4055fdd36f7d328b0173be`
- **Freeze Manifest SHA-256:** `747f96f1064872c5d6fcae8bab35b2b8e05ddeebcbc1d108a256550130b2c85b`
- **Primary Operating Point:** $q = 0.01$ (Validation-Derived Quantile Threshold)
- **Predeclared Ablation:** $q = 0.05$
- **Track A Detection Gate State:** `RQ1_TRACK_A_DETECTION_EVIDENCE_COMPLETE_H1_NOT_SUPPORTED`
- **Full RQ1 Gate State:** `OPEN` (Pending hardware resource/latency characterization)
- **RQ2 State:** `NOT_STARTED`

---

## 1. Evidence Identity & Integrity

| Evidence Field | Value / Path | SHA-256 Digest |
| :--- | :--- | :--- |
| **Freeze Contract** | `research/contracts/track-a-freeze-manifest.json` | `747f96f1064872c5d6fcae8bab35b2b8e05ddeebcbc1d108a256550130b2c85b` |
| **Experiment Manifest** | `experiments/track_a/HN-AISS-R1-20260816-001/attempt_002/manifest.json` | `cfaad383d47bfda166d48259df95b369c3a30ff7d2bcf319ff940be6d3a6d3f2` |
| **Derived Summary JSON** | `experiments/track_a/HN-AISS-R1-20260816-001/attempt_002/derived/rq1_final_evaluation_summary.json` | `e20ac6dcf2f3b8c4d9ce3910ac621b7d664bc331678e79cb1b1bd146728a6557` |
| **Derived Metrics CSV** | `experiments/track_a/HN-AISS-R1-20260816-001/attempt_002/derived/rq1_detailed_device_metrics.csv` | `76d592199c6fa81e3ee1a993573978bacea4ad01f45d7995f9173cb3b736627a` |
| **Raw Evidence Root** | `experiments/track_a/HN-AISS-R1-20260816-001/attempt_002/raw/` | 186 checksummed `.npz` shards |
| **Total Evaluated Rows** | `6,617,867` (Benign: `111,193`, Attack: `6,506,674`) | 100% sample representation (0 missing, 0 duplicates) |

---

## 2. Research Question 1 (RQ1) Scope
> **RQ1:** How do retained lightweight anomaly-detector families compare empirically in detection behavior and resource cost under a reproducible home-IoT dataset, feature, split, and constrained-edge contract?

*Scope & Boundary Note:*
- This Track A offline benchmark establishes the empirical detection, false-positive, and thresholding behavior across 9 IoT devices under the frozen N-BaIoT benchmark contract.
- Detector resource consumption, throughput, and inference latency on constrained physical edge hardware (e.g., Jetson) remain to be measured in subsequent systems/testbed evaluations.
- No prior governed scope split currently assigns all resource evaluation exclusively to a separate RQ. Therefore, the **Full RQ1 Gate remains OPEN** pending complete hardware resource characterization.

---

## 3. Working Hypothesis 1 (H1)
> **H1:** The combined anomaly ensemble will produce a better detection / false-positive trade-off than either Isolation Forest or Autoencoder alone.

---

## 4. Primary Results & Metric Aggregation ($q = 0.01$)

### Metric Aggregation Definitions:
1. **Primary Governed Endpoint (Macro-F1):** For each seed $s \in \{42, 1337, 2026, 7, 99\}$, compute per-device F1 on each of the 9 devices, calculate the unweighted arithmetic mean $\text{Macro-F1}_s = \frac{1}{9} \sum_{d=1}^9 \text{F1}_{d,s}$, then report the mean and sample standard deviation ($N-1$) across the 5 seeds.
2. **Macro-Device Secondary Metrics:** Unweighted arithmetic mean across the 9 devices, averaged across 5 seeds:
   $\text{Macro-Metric} = \frac{1}{5} \sum_{s} \left( \frac{1}{9} \sum_{d=1}^9 \text{Metric}_{d,s} \right)$.
3. **Micro/Global Sums:** Cumulative sample sums $\sum \text{TP}, \sum \text{FP}, \sum \text{TN}, \sum \text{FN}$ across all $6,617,867$ evaluated test samples.

| Detector Configuration | Primary Macro-F1 (Mean $\pm$ SD) | 5-Seed Range | Macro-Device TPR (Recall) | Macro-Device FPR | Macro-Device Bal. Acc. | Global Cumulative Confusion ($q=0.01$, Seed 42) |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **Autoencoder (`AE-115-64-32-64-115`)** | $\mathbf{0.816423} \pm 0.010233$ | $[0.800614, 0.829310]$ | $0.7207$ | $0.0097$ | $0.8555$ | $\text{TP}=4.78\text{M}, \text{FP}=918, \text{TN}=110\text{k}, \text{FN}=1.73\text{M}$ |
| **OR Ensemble (`IF \|\| AE`)** | $\mathbf{0.816374} \pm 0.010233$ | $[0.800565, 0.829261]$ | $0.7207$ | $0.0162$ | $0.8522$ | $\text{TP}=4.84\text{M}, \text{FP}=1.88\text{k}, \text{TN}=109\text{k}, \text{FN}=1.66\text{M}$ |
| **AND Ensemble (`IF && AE`)** | $\mathbf{0.283247} \pm 0.000000$ | $[0.283247, 0.283247]$ | $0.2028$ | $0.0023$ | $0.6002$ | $\text{TP}=1.42\text{M}, \text{FP}=27, \text{TN}=111\text{k}, \text{FN}=5.09\text{M}$ |
| **Isolation Forest (Primary Baseline)** | $\mathbf{0.283235} \pm 0.000000$ | $[0.283235, 0.283235]$ | $0.2028$ | $0.0088$ | $0.5970$ | $\text{TP}=1.48\text{M}, \text{FP}=987, \text{TN}=110\text{k}, \text{FN}=5.03\text{M}$ |

---

## 5. Comparator & Trade-Off Analysis

1. **Autoencoder vs. Isolation Forest:**
   - The selected Autoencoder achieved an absolute Macro-F1 advantage of $+0.533188$ over Isolation Forest ($0.816423$ vs $0.283235$).
   - Macro-device TPR was substantially higher for the Autoencoder ($0.7207$ vs $0.2028$) at comparable macro-device benign FPR ($0.0097$ vs $0.0088$).

2. **Autoencoder vs. OR Ensemble:**
   - OR fusion produced virtually identical macro-device recall ($0.720668$ vs $0.720668$).
   - OR fusion increased macro-device benign false positive rate by approximately $66\%$ ($0.016172$ vs $0.009732$, an absolute FPR increase of $+0.006440$).
   - Consequently, OR fusion slightly decreased mean Macro-F1 by $-0.000049$ relative to the standalone Autoencoder.

3. **Autoencoder vs. AND Ensemble:**
   - AND fusion severely degraded recall to $0.2028$, constrained by the high false-negative rate of Isolation Forest.
   - While AND fusion reduced macro-device benign FPR to $0.0023$, its Macro-F1 dropped by $-0.533176$ down to $0.283247$.

---

## 6. Device-Level Results & Heterogeneity

Evaluated on 100% full-population samples at primary operating point $q = 0.01$:

| Device Name | IF F1 | AE Mean F1 | OR Mean F1 | AND Mean F1 | IF TPR | AE Mean TPR | IF FPR | AE Mean FPR | IF ROC-AUC | AE Mean ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `Danmini_Doorbell` | $0.8025$ | $1.0000$ | $0.9999$ | $0.8025$ | $0.6702$ | $1.0000$ | $0.0070$ | $0.0061$ | $0.9943$ | $0.9993$ |
| `Ecobee_Thermostat` | $0.5955$ | $0.8895$ | $0.8895$ | $0.5955$ | $0.4240$ | $0.8059$ | $0.0149$ | $0.0296$ | $0.9795$ | $0.9825$ |
| `Ennio_Doorbell` | $0.0021$ | $0.5197$ | $0.5197$ | $0.0021$ | $0.0010$ | $0.3512$ | $0.0137$ | $0.0124$ | $0.9644$ | $0.9881$ |
| `Philips_B120N10_Baby_Monitor` | $0.0813$ | $0.9037$ | $0.9036$ | $0.0813$ | $0.0424$ | $0.8282$ | $0.0044$ | $0.0056$ | $0.9735$ | $0.9966$ |
| `Provision_PT_737E_Security_Camera` | $0.0001$ | $0.8425$ | $0.8425$ | $0.0001$ | $0.0001$ | $0.7280$ | $0.0109$ | $0.0083$ | $0.8911$ | $0.9964$ |
| `Provision_PT_838_Security_Camera` | $0.4870$ | $0.9394$ | $0.9393$ | $0.4871$ | $0.3220$ | $0.8949$ | $0.0061$ | $0.0077$ | $0.9028$ | $0.9980$ |
| `Samsung_SNH_1011_N_Webcam` | $0.0001$ | $0.5241$ | $0.5240$ | $0.0001$ | $0.0000$ | $0.3552$ | $0.0072$ | $0.0082$ | $0.9415$ | $0.9687$ |
| `SimpleHome_XCS7_1002_WHT_Security_Camera` | $0.1114$ | $0.8663$ | $0.8663$ | $0.1114$ | $0.0590$ | $0.7642$ | $0.0105$ | $0.0067$ | $0.9357$ | $0.9924$ |
| `SimpleHome_XCS7_1003_WHT_Security_Camera` | $0.4691$ | $0.8626$ | $0.8626$ | $0.4691$ | $0.3064$ | $0.7583$ | $0.0044$ | $0.0030$ | $0.9876$ | $0.9944$ |

### Device Observations:
- **Strongest Performing Device:** `Danmini_Doorbell` (AE achieved F1 $= 1.0000$, TPR $= 1.0000$, FPR $= 0.0061$).
- **Lower-Performing Devices:** `Ennio_Doorbell` (AE F1 $= 0.5197$, TPR $= 0.3512$) and `Samsung_SNH_1011_N_Webcam` (AE F1 $= 0.5241$, TPR $= 0.3552$), where both detectors exhibited lower attack recall at this operating point.
- **Largest AE over IF Advantage:** `Provision_PT_737E_Security_Camera` ($\Delta \text{F1} = +0.8424$) and `Philips_B120N10_Baby_Monitor` ($\Delta \text{F1} = +0.8224$).

---

## 7. Seed Variability & Stability

Across all 5 retained evaluation seeds for `AE-115-64-32-64-115`:
- Seed 42: Macro-F1 $= 0.800614$
- Seed 1337: Macro-F1 $= 0.817405$
- Seed 2026: Macro-F1 $= 0.829310$
- Seed 7: Macro-F1 $= 0.817388$
- Seed 99: Macro-F1 $= 0.817397$

*Assessment:* Seed variability for the Autoencoder is low (sample SD $= 0.010233$, range width $= 0.028696$). The $+0.533$ gap between Autoencoder and Isolation Forest is an order of magnitude larger than seed-level variance.

---

## 8. Isolation Forest AUC-vs-Threshold Evidence

Isolation Forest exhibits a divergence between ranking capacity and thresholded operational performance:
- Across all 9 devices, IF maintains strong continuous ranking ability with mean full-population **ROC-AUC of $0.9523$** (ranging from $0.8911$ on Provision 737E to $0.9943$ on Danmini Doorbell) and **PR-AUC $\ge 0.994$** on all devices.
- However, when evaluated at the frozen validation-derived empirical quantile threshold ($q = 0.01$), IF achieves a macro-device TPR of only $0.2028$ and a Macro-F1 of $0.2832$.
- *Evidence-Bounded Interpretation:* Despite strong overall score-ranking discrimination, many held-out attack samples remain below the frozen validation-derived $q = 0.01$ IF threshold, resulting in low thresholded operational recall.

---

## 9. Predeclared $q = 0.05$ Threshold Ablation

At the wider $q = 0.05$ threshold:
- **Isolation Forest:** Macro-F1 increases to $0.731297$ (Macro TPR $= 0.6015$, Macro FPR $= 0.0465$).
- **Autoencoder:** Macro-F1 increases to $0.928534 \pm 0.006637$ (Macro TPR $= 0.8877$, Macro FPR $= 0.0487$).
- **OR Ensemble:** Macro-F1 reaches $0.931417 \pm 0.010655$ (Macro TPR $= 0.8990$, Macro FPR $= 0.0841$).
- **AND Ensemble:** Macro-F1 reaches $0.728392 \pm 0.006860$ (Macro TPR $= 0.5902$, Macro FPR $= 0.0111$).

*Ablation Finding:* The $q = 0.05$ operating point substantially increases benign false-positive rates to approximately $4.87\%$ for AE and $8.41\%$ for OR, illustrating the false-alarm cost of the higher-recall operating point. The primary finding that Autoencoder provides the superior standalone operating trade-off remains consistent across both evaluated quantile thresholds.

---

## 10. Hypothesis Disposition
### **Classification: `NOT_SUPPORTED`**

**Rationale:**
1. At the primary governed $q = 0.01$ operating point, neither the OR ensemble nor the AND ensemble achieved a superior detection / false-positive trade-off compared to the Autoencoder alone.
2. OR combination failed to provide meaningful recall recovery over the Autoencoder while inflating the false positive rate by $66\%$ ($0.0162$ vs $0.0097$).
3. AND combination suffered from severe false negative propagation from the weaker Isolation Forest component, dropping Macro-F1 down to $0.2832$.

---

## 11. Supported Claims
1. Under the frozen N-BaIoT $q = 0.01$ operating contract, the selected autoencoder (`AE-115-64-32-64-115`) achieved the highest mean Macro-F1 ($0.8164 \pm 0.0102$) among all evaluated configurations.
2. OR ensemble fusion did not improve primary Macro-F1 over the standalone Autoencoder and substantially increased benign false alarm rates.
3. Isolation Forest demonstrated high aggregate ranking AUC alongside poor frozen-threshold operational recall.
4. Device-level heterogeneity is observed across the benchmark, with detectors achieving strong detection on several camera/doorbell devices (F1 $> 0.84$) while exhibiting lower recall on specific devices such as Ennio Doorbell and Samsung Webcam.

---

## 12. Prohibited & Unsupported Claims
- Do NOT claim that Autoencoder is "state-of-the-art" or universally superior for all network intrusion detection.
- Do NOT claim that these results prove Jetson edge resource superiority (resource benchmarks are evaluated in subsequent hardware testbeds).
- Do NOT claim that these offline tabular results generalize directly to live streaming packet pipelines without measured FlowBuilder latency.
- Do NOT claim statistical significance without an explicit inferential hypothesis test.

---

## 13. Limitations
1. **Benchmark Domain:** Evidence is derived from offline N-BaIoT 115-feature summary statistics; live uncurated network streams may exhibit different drift dynamics.
2. **Threshold Sensitivity:** Detector operational performance is highly sensitive to the empirical quantile threshold selection policy.
3. **Class Imbalance:** Attack volumes in public benchmarks dominate benign test rows ($6.5\text{M}$ attack vs $111\text{k}$ benign), making false alarm control critical to avoid precision degradation.

---

## 14. Traceability Chain
- **Phase 0 Contract:** `research/contracts/track-a-freeze-manifest.json`
- **Phase 1B Provenance:** `experiments/track_a/HN-AISS-P1B-20260816-001/attempt_001/`
- **Phase 1C Freeze:** `HN-AISS-FREEZE-TRACK-A-20260816-001`
- **Execution Run:** `experiments/track_a/HN-AISS-R1-20260816-001/attempt_002/`
- **Raw Evidence NPZ Checksums:** 186/186 validated against manifest.
- **Reproducibility Test:** Deterministically reproduced via `.venv/bin/pytest tests/`.
