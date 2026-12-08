# Task D — LAB_WINDOW_V1 shadow inference engineering review (2026-12-02)

**Branch:** feat/task-d-lab-shadow `c7b98df23f53a7d9eb78a10ceaaadf51531ec565`.
**Integrated:** PR #4, merge commit `228c07847d28efdffaa291c8c14b168e933fa904`. 11 changed files.  
**Implementation acceptance:** `LAB_WINDOW_V1_SHADOW_IMPLEMENTATION_MERGED`.  
**Operator run acceptance:** **PENDING** real trusted-benign dataset, live capture/watch, independent testbed and held-out anomaly trial.  
**Privilege/enforcement:** NONE. `SHADOW_NO_ACTION`.

## Independently inspected source

- `features.py`: Scapy `packet.time` vs independent UTC processing timestamp; exactly two allowlisted lab IPv4 endpoints `10.250.42.10` and `10.250.42.20`, ICMP/TCP/UDP; non-overlapping 5-second epoch-aligned windows; 11 named count/byte/length/IAT/protocol features, min two packets per window; event-time reversal, unknown sources, malformed timestamps and incorrect lengths rejected.
- `model.py`: manifest-declared `TRUSTED_BENIGN` PCAP sessions; SHA-256, per-session identity, identical capture rejection and cross-session 5-second time-bucket overlap checks. Min 20 train, 5 validation, 5 held-out benign test **windows**. Train only the first split with `StandardScaler` plus `IsolationForest` (100 estimators, seed 42); threshold is 95th percentile of benign-validation `-score_samples` with `higher` quantile, strict score > threshold to flag. Model artifact hash/source/version binding. Actual numerical fit/inference exists in synthetic fixture tests.
- `cli.py`: bounded Scapy `capture` via `ha-o0` exact owned two-host BPF; event log `SESSION_END` only on successful capture; `watch` polls complete JSONL lines and withholds trailing window until closed. PCAP replay and live capture share the same feature conversion. `capture` stores JSONL; model **training requires actual separate benign PCAP files**.
- `shadow.py`: independent SQLite `lab_shadow_v1` keyed by session/window/model/source, dedup with changed vector rejection. Result records mode, source, features, threshold, raw score, runtime and hashes; `enforcement = NOT_PERFORMED`.
- FastAPI `GET /v1/lab/shadow` reads operator-selected protected DB, UI labeled `LAB_LIVE_MODEL_EXPERIMENTAL` and `SHADOW_NO_ACTION`. Frozen N-BaIoT IF/AE demo remains separate; no live data is passed into the original 115-feature scaler.

## Evidence and explicit limits

Codex reported **127 targeted tests passed**, with 10,889 dependency deprecation warnings; Chromium display tested using a **synthetic fixture-trained** model. Assistant independently inspected source files but **did not** execute tests or observe the operator laptop. GitHub commit had no reported CI statuses/workflows at review.

**No real trusted-benign data have been provided or used, no trained lab model on real network traffic has been accepted, no live attack score has been observed, and no actual network enforcement or automatic policy coupling exists.**

A manifest `TRUSTED_BENIGN` label is *an operator assertion*, not automatic provenance proof. Source model is pickle/joblib: use only a trusted hash/provenance-verified artifact. The current data minimum is an engineering smoke-test floor and is insufficient for reliable statistical attack-detection claims.

Additional limitations: 5-second window finalization requires next-window traffic or complete success footer, watcher rereads up to 16MiB JSONL, compute latency excludes capture/poll/SQLite/dashboard latency, and only IPv4 ICMP/TCP/UDP between the exact owned lab endpoints is supported. The detector's response to a held-out bounded ICMP burst is **unknown** until actual measured experiment.

## Immediate operator gate

1. Read-only inventory exact original/Task D worktree, active `ip netns` identities, lab-owned veths and addresses, capture tool, original venv and available disk. Avoid pulling/resetting any dirty worktree.
2. Confirm lab structural isolation and existing R2 procedural authorization; create **three separate, new, user-owned** benign capture sessions as PCAP with source hashes (at least 20, 5, 5 eligible five-second windows in train/validation/held-out test respectively); preserve raw files and avoid overlapping event-time buckets.
3. Freeze the manifest and train one real `LAB_WINDOW_V1` Isolation Forest. Record exact source SHA/code/config/scaler/model threshold, held-out benign flag rate and failures, before any abnormal burst trial.
4. Start independently verified lab-scoped `lab_live.cli capture` + watcher and dashboard; show actual `LIVE_CAPTURE_FILE` windows and event-time lineage.
5. Only afterward perform a separately permitted bounded held-out lab burst **without threshold changes**, record negative or positive result.
6. S8 real nftables apply/rollback is still NOT IMPLEMENTED; separate exact rule-specific R3 actuation approval and tested fail-open expiry required to ever claim containment.

Canonical original N-BaIoT S6 115-feature identity remains unproved and entirely separate from this experimental model.
