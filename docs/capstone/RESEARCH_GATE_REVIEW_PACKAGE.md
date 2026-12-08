# Research gate review package — decisions pending

This is a review request, not authorization. No synthetic OOD vector, B6-B2 adapter or live model inference has been produced under this package.

## A. Synthetic OOD demo

Review the exact proposal in [SYNTHETIC_OOD_PROTOCOL_PROPOSED.md](SYNTHETIC_OOD_PROTOCOL_PROPOSED.md): validation-derived Danmini fixture row 0, fixed multiplication of `_mean` columns by 10, no random seed or outcome-dependent choice. A reviewer must approve source provenance, transformation, labeling, retention and safety boundaries before execution. Acceptance is schema/provenance/repeatability and honest reporting regardless of whether detectors flag it. It is artificial OOD, not an attack or new scientific evidence. Preserve model and preprocessing hashes; do not alter thresholds, train models, select from ATTACK_FINAL_TEST or add observations to frozen evidence.

## B. B6-B2 live adapter

The authoritative B6-A lock (`research/compatibility/b6a-115-feature-compatibility-lock.md`) is partially compatible and explicitly awaits human authorization. The pinned modern Kitsune `netStat.py` reference omits H and emits 100 features; the frozen N-BaIoT header requires 115. The exact 2018 extractor is unknown; HH/HpHp header `std` versus reference-returned variance and historical radius semantics are unresolved. Dimension matching does not resolve semantic identity.

Before authorization, reviewers need: (1) the original extractor or an independently sourced packet-to-vector oracle, or a written decision bounding each unresolved semantic; (2) a fixed, provenance-tracked PCAP suite covering directionality, timing, protocols and edge cases; (3) a predeclared comparison strategy, tolerances and acceptance/fail-closed rules, including 100 reference features and the 15 H positions; (4) a device-to-model binding policy that rejects unknown devices; (5) separate experimental output locations and a research-impact assessment. Compare packet metadata, ordered vector values and model inputs to the independent oracle; explicitly characterize uncertainty before any detector connection. B6-B1's accepted 674 primitive comparisons do not validate the complete 115-vector adapter.

No approval here permits network blocking, final-test selection, automatic retraining, research-result replacement or claims of Jetson performance. Existing research gates remain controlling.

The proposed generator checks for `research/gates/capstone-synthetic-ood-authorization.json` before loading the fixture. A future human-approved gate must specify `status: APPROVED_FOR_SYNTHETIC_OOD_DEMO`, the exact SHA-256 of `SYNTHETIC_OOD_PROTOCOL_PROPOSED.md`, `approved_by`, and `approved_at_utc`. This is an implementation proposal for the reviewer; no such approval file is created by the generator or this sprint. A missing, malformed or mismatched gate fails closed. The generator would create only a labeled vector and provenance manifest in a new output directory; it would not perform inference. The exact authorization process and later inference remain subject to human review and existing governance.
