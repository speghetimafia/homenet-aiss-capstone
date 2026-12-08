# Experimental lab shadow detector contract — LAB_WINDOW_V1

**Status:** rootless implementation under test; no real lab run or validated detection claim. This is a separately trained engineering model, not the frozen N-BaIoT IF/AE, not canonical 115 features, and not RQ1/RQ2 evidence. It makes no firewall calls, uses no P0/P1/P2 consensus, and never fabricates a second detector. Existing B5 JSONL timestamps are processing time and are not valid inputs. The separate bounded lab capture command records Scapy `packet.time` as event time and an independent UTC processing time.

## Feature and state contract

Input is one IPv4 ICMP/TCP/UDP packet between exactly `10.250.42.10` and `10.250.42.20` in either direction, explicit capture session, event timestamp, processing timestamp and Scapy frame length `len(packet)`. Unknown identities/protocols, absent/naive timestamps, negative timestamps, invalid lengths, mixed sessions and event-time reversal fail closed. No empty window is scored; a window with fewer than two packets is warm-up/ineligible. Missing features are never filled. Five-second windows are aligned to UTC Unix epoch `[5k,5(k+1))`; no overlapping windows. A window closes when a later event arrives; the final window closes only when an explicit successful capture footer appears. Event time is neither collector processing time nor the time the dashboard displays the result. PCAP replay and capture use the same packet conversion and window implementation. Very sparse traffic may produce no scores until a window closes.

Ordered 11-dimensional schema: `packet_count` (packets), `bytes` (frame bytes), `packets_per_second` (count/5 s), `bytes_per_second` (bytes/5 s), `length_mean_bytes`, `length_variance_bytes2` (population), `iat_mean_seconds`, `iat_variance_seconds2` (population over consecutive within-window event gaps), `icmp_count`, `tcp_count`, `udp_count`. Unsupported protocols fail rather than receiving a default feature. Capture timestamps are converted to floating-point seconds and microsecond ISO precision; original PCAP remains authoritative. `inference_latency_ms` is local scaler/model compute time. For `LIVE_CAPTURE_FILE` only, `event_to_inference_ms` is wall-clock time from the last packet event timestamp to completion of inference, including window-closing and polling delay; it excludes SQLite commit and dashboard rendering and depends on comparable capture/host clocks. It is unavailable for PCAP replay or negative clock differences. Neither is capture-to-dashboard latency.

## Predeclared benign training procedure

Before looking at an anomaly scenario, an operator must select independently verified trusted-benign PCAP sessions and explicitly record each file's SHA-256, session ID and split in a manifest. The program checks declared labels, distinct session IDs, distinct file hashes and nonoverlapping five-second event-time buckets across sessions. It cannot prove a human's `TRUSTED_BENIGN` assertion. Do not use malware, honeypot data, ATTACK_FINAL_TEST, or suspicious traffic. Minimum eligible windows: 20 train, 5 validation, 5 held-out benign test. More independent sessions and data are needed to justify stability; these are engineering minimums, not statistical power claims.

The scaler is `StandardScaler` fit on train only; one `IsolationForest(n_estimators=100, max_samples='auto', contamination='auto', random_state=42, n_jobs=1)` is fit on scaled train only. Anomaly score is negative `score_samples`; larger is more anomalous. The threshold is the 95th percentile of validation scores using NumPy `higher` quantile, fixed in the model before any held-out evaluation; decision is anomaly only if score is strictly greater than threshold. The threshold is not tuned on burst data. A manifest hash is embedded in the model and evaluation requires the identical manifest. A held-out false-positive rate from five windows is only a coarse demonstration, not a validated estimate.

A newly created output directory contains the model/scaler and JSON manifest with input file hashes, split declarations, code commit, worktree-dirty flag, source hashes, Python/NumPy/scikit-learn/platform, seed, threshold and artifact SHA-256. The runtime refuses to train without a full code commit; for a non-Git installation the operator must explicitly supply `HOMENET_AISS_LAB_CODE_COMMIT` and independently verify that provenance. Output inside a repository is restricted to `runtime_data/lab_live`; do not commit model binaries or raw PCAP. Supply the independently recorded trusted artifact SHA-256 for all inference. **Joblib is pickle-based:** only load artifacts whose provenance and hash were verified out of band; a matching hash supplied by an attacker does not make a pickle safe.

## Commands (operator-run; no lab traffic is executed by tests)

Set `PYTHONPATH` to this checkout's `src`, select its Python environment and work in a new private evidence directory. Create the manifest before fitting, replacing the example paths and hashes with separately recorded real benign session evidence:

```json
{"schema":"LAB_WINDOW_V1","sessions":[
 {"session_id":"benign-train-001","split":"train","label":"TRUSTED_BENIGN","pcap":"/absolute/train.pcap","sha256":"<sha256>"},
 {"session_id":"benign-validation-001","split":"validation","label":"TRUSTED_BENIGN","pcap":"/absolute/validation.pcap","sha256":"<sha256>"},
 {"session_id":"benign-test-001","split":"test","label":"TRUSTED_BENIGN","pcap":"/absolute/test.pcap","sha256":"<sha256>"}
]}
```

```bash
python -m homenet_aiss.lab_live.cli train --manifest /absolute/sessions.json --output /absolute/new-model-directory
sha256sum /absolute/new-model-directory/lab-model.joblib
python -m homenet_aiss.lab_live.cli evaluate --manifest /absolute/sessions.json --model /absolute/new-model-directory/lab-model.joblib --sha256 MODEL_SHA256
python -m homenet_aiss.lab_live.cli features --pcap /absolute/test.pcap --session benign-test-001 --output /absolute/new-test-features.jsonl
python -m homenet_aiss.lab_live.cli replay --pcap /absolute/test.pcap --session benign-test-001 --model /absolute/new-model-directory/lab-model.joblib --sha256 MODEL_SHA256 --db /absolute/shadow.sqlite3
python -m homenet_aiss.lab_live.cli report --db /absolute/shadow.sqlite3 --session benign-test-001
```

`capture` is a separate operator-started process with fixed interface `ha-o0`, fixed two-host BPF and a maximum 300-second duration. It requires separately approved observer-network privileges; it does not create a namespace, transmit packets or change a firewall. Use a new output file. If launched as root, pass `--owner-uid` for the unprivileged watcher to read the mode-0600 log. The exact namespace/process launch is subject to the existing R2 operator procedure; the command below is the process to place inside the verified observer namespace, not an instruction to alter the host:

```bash
python -m homenet_aiss.lab_live.cli capture --output /absolute/new-events.jsonl --session HN-AISS-LAB-UNIQUE-001 --duration 60 --owner-uid OPERATOR_UID
python -m homenet_aiss.lab_live.cli watch --events /absolute/new-events.jsonl --model /absolute/new-model-directory/lab-model.joblib --sha256 MODEL_SHA256 --db /absolute/shadow.sqlite3
```

Start `watch` after the capture file exists. Restarting watch on the same log/database replays it deterministically and commits only unseen complete windows; changed previously committed vectors are rejected. The log is bounded to 16 MiB and PCAPs to 64 MiB/100,000 packets. A capture failure leaves no successful footer; packet-conversion failures additionally record an error marker. For the dashboard, set `HOMENET_AISS_LAB_SHADOW_DB` to the private, user-owned absolute database path under the user's home before starting the panel. The UI reads persisted scores; `PCAP_REPLAY` and `LIVE_CAPTURE_FILE` remain distinct. The latter is an operator-provided capture file, not cryptographic proof of capture provenance. SQLite and the JSONL are separate from existing offline events. No trained model or source session is bundled.

## Bounded held-out evaluation protocol (not executed here)

1. Under separately approved owned-lab capture authorization, gather distinct normal ICMP/benign-variation PCAP sessions. Preserve raw files and SHA-256; declare and freeze splits and feature/model configuration before inspecting held-out behavior.
2. Train and validate as above. Preserve the exact manifest, code commit, environment, scaler/model, threshold and hashes. Run held-out benign evaluation separately and record all windows, false flags and latency; do not alter threshold after viewing the results.
3. Only after separate operator approval, create a new bounded ICMP burst between the two owned lab endpoints and record a new unique raw PCAP and capture metadata. This is controlled traffic emulation, not Mirai or a proven intrusion. Do not run traffic generators from tests or from the dashboard.
4. Replay the untouched held-out PCAP with the frozen model into a new shadow DB. Save the per-window report, features, scores, threshold, model/config/PCAP hashes, session ID and timestamps. Record both compute latency and, for live files with comparable clocks, event-to-inference latency; independently measure capture-to-dashboard latency if needed.
5. Preserve a non-detection as a negative result. Do not select a new threshold or retrain based on the held-out burst and claim independent evaluation. No outcome authorizes containment or proves scientific intrusion detection.
