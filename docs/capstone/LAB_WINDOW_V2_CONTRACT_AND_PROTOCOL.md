# LAB_WINDOW_V2 — experimental shadow contract and operator protocol

**Status:** rootless engineering verification only. No V2 real-lab training, held-out evaluation, anomaly detection, 115-feature compatibility, or enforcement acceptance is implied. V1's 0/3 burst result and frozen model remain unchanged. This work is separate from N-BaIoT and its research gates; all V2 decisions are `SHADOW_NO_ACTION`.

## V1 development diagnosis

The hash-verified V1 artifact and original feature outputs were read without changing them. The complete derived development-only output is [LAB_V1_TASK_E_DIAGNOSTIC_2026-12-02.json](inspection/LAB_V1_TASK_E_DIAGNOSTIC_2026-12-02.json), SHA-256 `2b322830a2642033d663bc40cda0fa83341b08d2e8f6e5c7f4a345594df3ff48`. It records input hashes, code baseline and diagnostic-source hash, score distributions, candidate boundary/interior scores, ranges and correlations, and synthetic single-feature perturbations. First/last **emitted V1 rows** are only boundary candidates; the V1 feature file alone cannot prove capture coverage.

- V1 training/validation/test score ranges were 0.3208666–0.8593219, 0.3236571–0.8593219, and 0.3258082–0.8593219. The maximum validation score `0.8593219365560169` was a two-packet boundary candidate. Independent PCAP inspection places its last packet at `2026-12-01T20:50:25.397497Z` in that same final observed bin (`1796158225`); the capture log reports 90 packets and zero kernel drops but does not establish full coverage through the bin end. The previously held-out burst produced three identical `0.6729080670103615` scores below threshold; 0/3 detected remains a negative result.
- In these observed ICMP captures packet count, bytes, packet/s, bytes/s and ICMP count are effectively perfectly correlated; mean length was 98 bytes throughout. One-feature synthetic perturbations of count, packet/s, ICMP count or mean IAT by increasing multiples produced identical V1 scores within each perturbation series. These edits need not correspond to plausible packets and are **diagnostics**, not observed attacks. They demonstrate saturation for these tests, not the sole cause of the V1 miss.
- The independent live/PCAP comparison found 400/400 identity tuples matching, maximum timestamp difference 1 microsecond, four nonidentical V1 feature values, and maximum IAT-feature absolute difference `6.472583775050424e-9`. This is descriptive, not a retroactively approved parity tolerance. Timestamps straddling a window boundary can change membership even for very small differences.

Reproduce the diagnostic with `python -m homenet_aiss.lab_live.v1_diagnostics --help`; provide the hash-verified frozen artifact, V1 train/validation/test/burst feature files, burst PCAP and captured event file. Output is JSON on stdout; redirect only to a new unique evidence file. Load only a trusted artifact: joblib uses pickle and a hash supplied by an attacker is not a safety guarantee.

## Fixed V2 features and boundaries

`LAB_WINDOW_V2` uses packet event-time UTC, five-second epoch-aligned half-open bins and the same packet-to-event conversion for PCAP and live capture files. Every input must have a valid, ordered event time, separate processing time, valid IPv4 owned-lab endpoint pair, frame length and protocol. Empty bins are not scored. To conservatively address incomplete capture coverage, **the first and last observed occupied bins are always excluded**, even when capture ends normally. An occupied bin is eligible only when it is strictly between two observed bins. A low count is not evidence of incompleteness: a single packet in a bracketed interior bin is eligible. Empty gap runs and boundary exclusions are recorded with reasons. A live trailing bin is pending rather than permanently excluded until capture closes; after a subsequent bin appears it may become eligible.

Bracketing proves only that event timestamps occur on both sides; it does not prove capture was continuous, complete or loss-free. Operator capture/drop evidence is still required. If no eligible bin exists, no prediction is produced. Late/out-of-order input fails closed. The source event precision is bounded by the shared V1 conversion to floating-point seconds/microsecond ISO timestamps. V2 bins the resulting ISO event time with integer microseconds rather than another floating-point epoch conversion. V2 avoids IAT features, but independently captured timestamps can still fall on opposite sides of a boundary.

Ordered four-dimensional features: `packet_count` (total in five seconds), `forward_fraction` (sender `10.250.42.10` to receiver `10.250.42.20` count divided by total), `length_mean_bytes` (Scapy frame length), and `icmp_fraction` (ICMP count divided by total). This removes exact count/rate and bytes/rate redundancies seen in V1 while retaining direction and protocol composition. Fractions may legitimately be zero. Source/destination identity is restricted to the known pair; no missing features are imputed. Names, order, time rules and direction are encoded in a canonical SHA-256 contract; preprocessing and algorithms have a separate configuration SHA-256. Feature code and shared packet-reader hashes are checked on model load.

## Candidate and split protocol

All input PCAPs must be operator-attested `TRUSTED_BENIGN`. The program checks each SHA-256, unique session ID and file hash, and absence of overlapping time bins across sessions. It cannot establish that a declared benign capture is truly benign or detect all repackaged duplicates. At least 20 eligible train, 10 eligible validation and 10 eligible benign test windows are required, after boundary exclusion. These minimums are engineering checks, not statistical sufficiency. Collect diverse benign traffic and independent sessions; document capture start/end and drops.

The V1 burst SHA is forbidden in all V2 benign splits. The known V1 training, validation and benign test PCAP hashes cannot be V2 validation/test; they are already development evidence. Hash checks cannot detect altered copies or other previously inspected data: the operator must declare and preserve provenance. The original 20-requests/s burst must never be called an unseen V2 test.

Before evaluating a new anomaly, select and record the candidate and freeze its manifest, schema/configuration, scaler, model and validation-only threshold:

- `iforest_v2`: StandardScaler fit on train only, IsolationForest 100 trees, seed 42, max_samples/contamination auto, one worker; score `-score_samples`. This model can saturate out of range.
- `knn5_v2`: same train-only scaler, five-neighbor Euclidean index fit on benign training windows; score is mean distance to five neighbors. This is a numerical novelty model, not an alert rule, and can grow beyond training range. Its sensitivity does not establish real detection or false-positive performance.

For either candidate, threshold is the validation-only 95th percentile using NumPy `higher`; anomaly iff score is strictly greater. Candidate choice and threshold must not be changed after seeing final held-out results. Comparing candidates on development/validation is permitted only before the new final test, with selection rule recorded. No model is selected by a hidden rule guardrail, and no second-detector agreement is fabricated. The output model and metadata are separately versioned, hash-bound, and never committed with raw data. A full Git commit, worktree-dirty status, source hashes, package versions, platform, splits, window exclusions and threshold are recorded.

## Operator commands

Install the project dependencies and set `PYTHONPATH` to this worktree's `src`. Collect new independent benign PCAP sessions through the already reviewed operator procedure; do not run capture or traffic generation from the web app. Predeclare this manifest, replacing all paths and hashes with verified values:

```json
{"schema":"LAB_WINDOW_V2","sessions":[
 {"session_id":"new-benign-train","split":"train","label":"TRUSTED_BENIGN","pcap":"/absolute/train.pcap","sha256":"<sha256>"},
 {"session_id":"new-benign-validation","split":"validation","label":"TRUSTED_BENIGN","pcap":"/absolute/validation.pcap","sha256":"<sha256>"},
 {"session_id":"new-benign-test","split":"test","label":"TRUSTED_BENIGN","pcap":"/absolute/test.pcap","sha256":"<sha256>"}
]}
```

```bash
python -m homenet_aiss.lab_live.v2_cli train --manifest /absolute/v2-sessions.json --output /absolute/new-v2-model --algorithm knn5_v2
sha256sum /absolute/new-v2-model/lab-v2-model.joblib
python -m homenet_aiss.lab_live.v2_cli evaluate --manifest /absolute/v2-sessions.json --model /absolute/new-v2-model/lab-v2-model.joblib --sha256 V2_MODEL_SHA256
python -m homenet_aiss.lab_live.v2_cli features --pcap /absolute/test.pcap --session new-benign-test --output /absolute/new-v2-features.json
python -m homenet_aiss.lab_live.v2_cli replay --pcap /absolute/test.pcap --session new-benign-test --model /absolute/new-v2-model/lab-v2-model.joblib --sha256 V2_MODEL_SHA256 --db /absolute/v2-shadow.sqlite3
python -m homenet_aiss.lab_live.v2_cli report --db /absolute/v2-shadow.sqlite3 --session new-benign-test
```

V2 reuses the existing Task D `python -m homenet_aiss.lab_live.cli capture` to create a **new** event-time capture file; it does not use B5's processing timestamps. Capture remains a separate operator-started bounded `ha-o0` process under the existing approved lab procedure, never a browser request. Once the file exists:

```bash
python -m homenet_aiss.lab_live.v2_cli watch --events /absolute/new-events.jsonl --model /absolute/new-v2-model/lab-v2-model.joblib --sha256 V2_MODEL_SHA256 --db /absolute/v2-shadow.sqlite3
```

Set `HOMENET_AISS_LAB_V2_DB` to that user-owned SQLite file beneath the user's home before starting the panel. The V2 card is separate from V1 and offline frozen-model cards. The isolated `lab_shadow_v2` and `lab_v2_exclusions` tables persist scores and exclusion reasons. Re-reading an unchanged file and database after watcher restart deduplicates windows and rejects changed previously committed vectors; it is not a proof of crash-safe packet capture. Feature-only outputs and model directories must be new; inputs and old evidence are never overwritten. For non-Git installs provide independently verified `HOMENET_AISS_LAB_CODE_COMMIT`.

## New held-out laboratory evaluation (not executed here)

1. First obtain operator authorization for the owned lab and collect new diverse trusted-benign training, validation and held-out benign sessions. Record exact source hashes, time coverage, drops, code/environment, session IDs and predeclared split manifest. Select one candidate using development/validation only; freeze all parameters and threshold.
2. Evaluate the new held-out benign PCAP and preserve individual V2 rows, exclusions, scores, false flags and model/config/source hashes. A small sample cannot establish operational false-positive performance.
3. Before the new anomaly, record its exact unique run ID, topology, bounded traffic rate/duration, capture methods, expected acceptance criteria and rollback/stop conditions. A possible distinct candidate is 80 owned ICMP echo requests at a nominal 8 requests/s for about 10 seconds, subject to separately reviewed operator authorization. This is **a new proposed variant**, not the old 20-requests/s test, not malware and not proof of intrusion.
4. Preserve the untouched new PCAP and event log, hashes and network/drop evidence. Replay the *same new PCAP* separately with frozen V1 and frozen V2 artifacts, use their report commands, and compare only matching eligible windows with the boundary exclusions shown. V1 and V2 scores have different scales; compare decisions and documented rates, not raw scores as equivalent quantities.
5. Preserve misses and failures as results. Never change model, feature contract, split, threshold or success criterion after inspecting the final test and call the same test independent. No result authorizes firewall action or demonstrates frozen N-BaIoT compatibility.
