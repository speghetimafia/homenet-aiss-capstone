# LAB_WINDOW_V1 — first held-out burst negative result and model-level diagnosis

**Recorded:** 2026-12-02 (operator-local Asia/Kolkata); evidence filenames include UTC 2026-12-01 timestamps.

**Claim scope:** Operator-reported controlled laboratory experiment and read-only diagnostic. The assistant reviewed the supplied logs/feature comparisons; it did **not independently access the operator's full original runtime** or execute kernel/network/model commands. Preserve raw artifacts at their original location. This is **not** a publication-grade detection-rate claim or an accepted S7 canonical N-BaIoT experiment. No experiment ID/seed beyond those already reported is retrospectively invented.

## Locked model and source
- Code/worktree commit: `c7b98df23f53a7d9eb78a10ceaaadf51531ec565`, clean at execution.
- Schema: `LAB_WINDOW_V1`, 11 real packet-derived features, nonoverlapping 5-second windows; separate from frozen N-BaIoT models.
- Training root: `/home/user/HN-AISS-BENIGN-20261201T204725Z-I6Yvid`.
- Trusted-benign split manifest SHA-256: `34b462a021efdf1e0ae9565f6076a8c5865dc06b14cbb203556c1255cd3eb512` (human-supplied benign provenance declaration).
- Model artifact SHA-256: `0807893d6707bddf1e15e30b4776551483ef8c017280b616e94dd4e315cbab9d`.
- Training, validation, held-out benign test eligible windows: **26, 10, 10**. Trial operator reported held-out benign **0/10** flagged, which is insufficient for an operational false-positive estimate.
- Pre-attack frozen score threshold: **0.8593219365560169**, from 95th percentile of 10 benign-validation scores with NumPy `higher` method; anomaly iff score **strictly greater** than threshold.

## Separate pre-attack live benign shadow test
- Real 30/30 benign echo requests delivered; seven `LIVE_CAPTURE_FILE` windows scored, all NORMAL; no action.
- Evidence `/home/user/HN-AISS-SHADOW-20261201T205711Z-0Jk6Lz`.
- Live JSONL SHA-256: `f27d0bbf6d850b3affdddf26003c202691fa37e9c11524a32aa6f2798ec19131`.
- Shadow report SHA-256: `0313ca41d3f1e91f81c4d7e76bd12e8f8585ccf175cdec1edcf24179149c2d21`.

## First independent held-out bounded ICMP burst
- Evidence root: `/home/user/HN-AISS-HELDOUT-20261201T210539Z-VDZEHv`.
- Session: `HN-AISS-BURST-20261201T210539Z`.
- Operator traffic: 200 ICMP echo requests at 0.05 second nominal interval, 200/200 replies, ~10.165 s elapsed, all within owned sender/receiver namespaces. This is traffic-anomaly emulation, not Mirai malware or an actual compromise.
- Independent PCAP: 400 packets captured, 400 received by filter, **0 reported kernel drops**.
- Frozen model returned **3/3 NORMAL**, **0/3 anomalies**; each score `0.6729080670103615`, below `0.8593219365560169`. This is an observed **false negative for this chosen anomalous scenario**. No firewall effects; shadow-only.
- PCAP SHA-256: `64010bc83e2e08c4d40ad16c77508f1137ca4974c4c5d9359443267a5382044b`.
- Live events JSONL SHA-256: `c5bcb3b8ccf81514b0c934ed9105c1784df2db11b5a029bf58dd756d266ee4f3`.
- Replay feature JSONL SHA-256: `212aa637cfd6ddcbab573eb24ece5c71e7bd0a7dc62cfab1646d09658b1f6940`.
- Shadow result SHA-256: `36a3e0edfcdc715b2a3024251ce415e48e0eacfe51b6e4b541f091e46832b41f`.

## Forensic source comparison

- Both independent captures reported **400 packets** across the same three epoch windows, with exact counts 154, 196, 50; **400/400 packet identity tuples** (addresses, protocol, length) matched in order.
- PCAP and live captured **29 of 33** feature values matched bitwise. The four small differences were in `iat_mean_seconds` (window 1) and `iat_variance_seconds2` (all three windows), maximum absolute deviation **6.47258e-9** feature units. Packet event timestamp differences were between 0 and 0.001 ms; mean 0.0004975 ms. This supports a **timestamp precision** hypothesis, NOT yet locked parity tolerance or proven capture correctness across protocols.
- Previous conversational description saying 28 exact / five differences was an arithmetic error: 2+1+1=**four differences**, hence 29 exact.
- Observed frozen validation score distribution: maximum `0.8593219365560169` belongs to epoch window `1796158225`, **2 packets**, 0.4 pps, mean IAT `3.29e-05` s, variance zero. Typical interior validation window: 10 packets / 2 pps, mean IAT ~0.455s. The `higher` quantile over ten windows makes this maximum the threshold; **confirmed** explanation for threshold provenance.
- Train and held-out benign maximum score also `0.8593219365560169`, suggesting similar sparse boundary examples. This is still a hypothesis until exact windows verified.
- Why the high-burst windows all scored exactly `0.6729080670103615` is **not established**. Isolation Forest may saturate when inputs lie far outside the narrow benign training range, but this needs explicit read-only model-score sensitivity analysis. Repetitive benign traffic has redundant count/rate/bytes/ICMP features and constant 98-byte packets.

## Acceptance and V2 research-integrity contract

- V1 benign-model training + live shadow execution: **ENGINEERING VALIDATED for observed lab run**.
- V1 anomalous-traffic detection: **FAIL (0/3)**, preserve negative.
- Full two-capture exact feature parity: **NO-GO (4 IAT differences)**; numerical tolerance must be independently predeclared for a future run, not retrofitted to declare this held-out run passed.
- Original frozen 115-feature N-BaIoT S6/S7 canonical inference: **still blocked**, wholly independent of LAB_WINDOW_V1.
- V2: create a new explicitly versioned `LAB_WINDOW_V2` contract and new model artifact; treat incomplete first/last capture windows as ineligible unless complete coverage is independently established; preserve reasons/counts. Diversify **trusted-benign** sessions and separate development/validation/final held-out splits. Examine feature redundancy and alternative benign-only novelty scoring. Predeclare algorithms, model selection, thresholds, and new untouched held-out traffic scenario before running it. Prior 20 req/s burst is now **seen diagnostic evidence** and cannot be reused as an unseen final V2 test. Preserve V1 source/artifact/threshold unchanged.
- No autonomous containment or claim of P0/P1/P2 detector consensus from a single experimental IF. S8 kernel actuation remains unimplemented and requires separate R3 review.
