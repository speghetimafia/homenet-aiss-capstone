# LAB_WINDOW_V2 — first real held-out benign evaluation: unacceptable false alerts

**Date:** 2026-12-02 (operator in Asia/Kolkata). **Disposition:** negative engineering result; **NO-GO for automatic containment**, **no publication-grade population FPR estimate**. The assistant inspected an uploaded archive of train/validation/test feature vectors/PCAPs and independently reconstructed the reported KNN scores using the same numeric specification; the trained binary artifact and original per-window post-training shadow report were **not** uploaded for direct inspection. Operator logs provide artifact hash and official evaluation aggregate. This note neither changes the V1 nor V2 model.

## Source / model provenance

- LAB_WINDOW_V2 source commit at experiment: `17b94d06a42aed760279adae1f714782039469d7` (PR #5 subsequently merged as `b9b619b5edb4d389440eb0a2162f6173e71a2200`).
- Evidence root on operator machine: `/home/user/HN-AISS-V2-BENIGN-20261202T112000Z-e7DzGb`.
- Manifest SHA-256: `2a348db15f460968783a229f5997c660e2c4a07245f7c8aeef87024070b0f081`.
- PCAP SHA-256: train `1710ef81c738a8b767535b3464117d503d777133d39507eab97a2bff64fcb39c`; validation `4006b602646af9a78a4eceb5388cfe43b22459239eb92dca22dd5752ce6da6e5`; held-out benign test `7b2067beb0d1710c0b27e532d1621fa3345c4e340bbe99c18467576940aaea85`.
- Observed packet counts: train 520, validation 382, test 360; zero kernel drops reported by tcpdump in each session. V2 eligible windows 33 / 27 / 28; two boundary exclusions per session.
- Model: `knn5_v2`, train-only StandardScaler; 5-nearest-neighbor Euclidean mean distance; validation-only 95th-percentile `higher`, strict greater. Frozen threshold `1.0736794584013813`. Artifact SHA-256 `aaf5b281dd55dcd6908b49ae0885cc06d7c5c5e65d74568802b3dbbc440a7789`.
- Operator frozen post-test aggregate: **10 / 28** independently held-out benign windows flagged; **35.714285714285715% observed window-level false-positive fraction**. That is unacceptable for autonomous containment; adjacent windows are correlated, so it is NOT a defensible long-run deployment FPR estimate.
- Operator evidence hashes: aggregate `c4922c7947b1ac870d86f58a3b6f7543c57bd6fdbd0256c448d079499a1e567e`; detailed shadow report `15bd90e04f57fcb660e01c1e231686761bd091424517d210047fdaab97f48dfa`; SQLite `07014a456170c0cfef2bc1c7da517264ab44728161db43992ad5774230315e8b`. Preserve original files unchanged, even if revised experiments are run.

## What the input data reveals (read-only after the result)

All four V2 feature coordinates are `[packet_count, forward_fraction, length_mean_bytes, icmp_fraction]`. All captured windows have `forward_fraction=0.5`, `icmp_fraction=1.0`, so only count and mean frame length vary. The benign generator changed payload size **at the same time** as request interval, inadvertently confounding rate with size.

For 16-byte ICMP payloads (58-byte captured frames):
- Training used interval 0.4 seconds and produced five-second packet counts **24–26** (7 eligible windows).
- Validation used interval 0.45 seconds and produced counts **22** (8 eligible windows).
- Held-out benign test used interval 0.9 seconds and yielded count **10** (10 eligible windows) and **12** (2 eligible windows).

The feature combination `[10,0.5,58.0,1.0]` was absent from training/validation but is legitimate owned-lab traffic. The training data did include low-count examples, but only with *larger payloads*. This is a concrete data-design coverage gap.

A separate reconstruction from the previously uploaded archive (using sklearn 1.8.0 rather than operator's 1.9.0, same `StandardScaler`/5NN/quantile specification) obtained threshold `1.0736794584013813` and exactly **10/28** flags. The ten `[10,0.5,58.0,1.0]` windows had reconstructed score `1.210767083` and were flagged; the two `[12,0.5,58.0,1.0]` windows had reconstructed score `1.0368537` and were not flagged. No other test vector crossed the threshold in the reconstruction. These per-window scores are **reconstructions, not direct original artifact scores**; confirm against the operator's preserved `benign-test-v2-report.json` for scientific traceability.

## Interpretation, limitation, next independent experiment

- The negative result is **observed benign false alerts**, not a demonstrated malicious detection result.
- Evidence strongly supports **rate–payload confounding and insufficient benign coverage** as an explanation for this run's alerts. It is not evidence that numerical inference or packet capture malfunctioned.
- Do **not** lower the frozen threshold, add these held-out test rows to the frozen model, or reuse the same test as unseen after redesign. The entire observed test is now development diagnostic material.
- Plan new **prospective factorial benign capture**: independently vary intervals and payload lengths so all normal combinations are represented in training, using fresh, independently collected validation and held-out benign sessions; randomize block order where feasible and preserve generator schedules. Predeclare the split, candidate model, threshold/calibration, binary decision rule and success criteria **before** viewing new held-out results.
- A future detector may have a new **model artifact** on the same `LAB_WINDOW_V2` schema if that schema is unchanged; do not invent a V3 schema merely because a new training dataset is needed.
- New held-out anomalous traffic must be independent of the old 20-request/s V1 burst and any seen V2 data. Preserve benign false alarms and misses.
- S8 rootless nftables executor engineering can proceed independently but no current ML model is authorized to actuate kernel containment; require R3 scoped review, bounded TTL, watchdog-independent expiry, verifiable rollback and crash recovery before any real action.
