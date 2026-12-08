# Claude Drafting Prompt: 05-dataset-methodology.md

**Target Manuscript Section:** Section 3 — Dataset, Preprocessing, and Split Protocol
**Block IDs:** `C01`, `C02`, `C03`
**Governing Contracts:** `research/contracts/track-a-freeze-manifest.json`, `research/contracts/split-leakage-contract.json`, `research/contracts/dataset-registry.json`

---

## System Instruction (Mandatory Zero-Invention Guard)

> You are an academic writing and LaTeX drafting engine only.
> Use ONLY the supplied evidence below.
> Do not discover or invent facts, citations, methods, results, novelty, implementation behavior, or statistics.
> If required evidence is absent, insert: `[EVIDENCE REQUIRED]`

---

## A. Stable Project Capsule

- **Project:** HomeNet-AiSS.
- **Dataset:** N-BaIoT (UCI Machine Learning Repository, 2018, DOI: `10.24432/C5RC8J`).
- **Device Scope:** 9 commercial IoT devices across 115 continuous stream statistics features.

---

## B. Exact Block Objective

Draft the LaTeX section body for **Section 3: Dataset, Preprocessing, and Experimental Setup**.
Structure the narrative in the following subsections:
1. Dataset Provenance and Commercial IoT Device Inventory (9 devices, 115 features, SHA-256 integrity).
2. Leakage-Controlled Partitioning Protocol (per-device source-order contiguous 60/20/20 benign split and 80 isolated attack strata).
3. Preprocessing, Imputation, and Normalization (`StandardScaler` fit exclusively on benign training data).

---

## C. Allowed Facts & Quantitative Evidence

1. **Dataset Provenance & Device Inventory:**
   - Source: UCI Machine Learning Repository (DOI: `10.24432/C5RC8J`, ZIP SHA-256: `64929678b081d8e579a8d7c488cf11cc588403f282d5fb065b4156edbd55de9b`).
   - Feature schema: 115 continuous stream features (Schema SHA-256: `5ca9a48b31986f98463a7b163c3a262f32cdaaf75059b20fb19b4aa55c547983`).
   - Evaluated devices: Danmini Doorbell, Ecobee Thermostat, Ennio Doorbell, Philips B120N10 Baby Monitor, Provision PT 737E Security Camera, Provision PT 838 Security Camera, Samsung SNH 1011 N Webcam, SimpleHome XCS7 1002 WHT Security Camera, SimpleHome XCS7 1003 WHT Security Camera.

2. **Split Protocol & Exact Populations:**
   - Partitioning rule: Per-device source-order contiguous split without shuffling (60% benign train, 20% benign validation, 20% benign final test).
   - Benign Train partition: 333,556 rows across 9 devices.
   - Benign Validation partition: 111,183 rows across 9 devices (reserved strictly for quantile threshold calibration).
   - Benign Final Test partition: 111,193 rows across 9 devices.
   - Attack Final Test partition: 6,506,674 rows across 80 governed attack source-file strata (Gafgyt combo/junk/scan/tcp/udp; Mirai ack/scan/syn/udp/udpplain).
   - Total Evaluated Final Test Population: 6,617,867 rows.

3. **Data Hygiene & Preprocessing:**
   - Precision: Float64 precision for all 115 continuous features.
   - Imputation: Infinite values coerced to NaN and imputed using train-only feature medians.
   - Scaling: `StandardScaler` fitted strictly on imputed benign training data; applied out-of-sample to validation and final test partitions.
   - Strict Leakage Controls: Attack data and final test benign data never enter scaler fitting, hyperparameter selection, or threshold calibration.

---

## D. Allowed Citation Keys & Cross-References

- Citation keys: `meidan2018ucidata`, `meidan2018nbaiot`.
- Table references: `\ref{tab:dataset_inventory}` (corresponds to `Table T2`), `\ref{tab:preprocessing}` (corresponds to `Table T3`).
- Figure reference: `\ref{fig:data_pipeline}` (corresponds to `Figure F3`).

---

## E. Required Terminology

- `source-order contiguous split (no shuffling)`
- `train-only StandardScaler`
- `out-of-sample quantile calibration`
- `80 attack source-file strata`

---

## F. Forbidden Claims & Expressions

- Do NOT describe the split as a "temporal split" without authoritative timestamp semantics.
- Do NOT write "RobustScaler" (the contract uses `StandardScaler`).
- Do NOT use the obsolete 41,200 row count.

---

## G. LaTeX Output Contract

- Output ONLY the LaTeX section body (`\section{Dataset and Experimental Setup}`).
