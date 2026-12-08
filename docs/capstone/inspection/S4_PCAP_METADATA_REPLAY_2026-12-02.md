# S4 — Immutable PCAP replay, ordered B5 metadata parity: ACCEPTED

**Recorded:** 2026-12-02 (project reporting time). Source directory timestamps are UTC and refer to 2026-12-01.
**Gate:** `S4_METADATA_REPLAY_VERIFIED` / `PCAP_REPLAY_VERIFIED` **ACCEPTED**, scoped to 12-frame, owned ICMP traffic replay on x86.
**Source of evidence:** Operator-pasted S4 initial attempt and S4-R1 recovery terminal transcript. Assistant did not execute the commands on the laptop.
**Source checkout:** Local `fix/b5-capture-lifecycle`, `cdbb1d4a6c33d9fac6519f20bd3377c5f4b1f0a8`. Code of `src/homenet_aiss/ingestion/pcap_replay.py` verified byte-identical between this branch and merged `main`.
**Evidence integrity:** Original raw files and derived replay files are on the operator laptop, **not uploaded to GitHub**. Hashes below are verified by operator command output.

## Immutable source artifacts

| File role | Operator-local location | SHA-256 |
|---|---|---|
| S3-B original raw PCAP | `$HOME/homenet-aiss-evidence/S3B-20261201T185856Z-dAOXonwF/ha-o0-icmp.pcap` | `4a2950a769192c7d78826da709f080cf31dca26665645ccc08db730def0a2131` |
| S3-B original B5 JSONL (incomplete lifecycle, 12 valid packet observations) | `$HOME/homenet-aiss-evidence/S3B-20261201T185856Z-dAOXonwF/b5-capture.jsonl` | `fe9e1dc463dc2c7179162e4a17f3eb2d08c0c224f50ec545729536c6f94a7ae3` |

**Important:** The S3-B source capture had the known and subsequently corrected `SESSION_STOP` defect. S4 compares the 12 `PACKET_OBSERVED` entries only. The successful S3-B2 capture is a **different run** and is not substituted for the matching original B5 source.

## Replay and recovery provenance

- Unique derived evidence directory: `$HOME/homenet-aiss-evidence/S4-20261201T192245Z-CnKeLDZY`.
- First operator S4 script verified source SHA-256 hashes and replay imports, replayed the exact PCAP **twice**, each reporting `Replayed 12 packet(s); no feature extraction or model inference performed.` The original two derived replay files were byte-identical (`REPLAY_BYTE_DETERMINISM: PASS`).
- **Initial comparison did not execute**: assistant-supplied shell heredoc pipe formatting placed a `tee` statement inside the Python input, yielding `IndentationError: unexpected indent`. The original failed S4 script recorded `RESULT: S4 STOP/FAIL (exit 1 at line 197)`. This is an operator-script syntax defect, **not evidence of a replay-engine failure**. The error and partial result are retained.
- S4-R1 **did not rerun replay**. It rechecked both immutable source hashes, `cmp` of the already-created outputs, then ran a corrected Python heredoc and wrote a derived comparison transcript in the **same existing S4 directory**.
- S4-R1 produced `LIVE_PACKET_COUNT: 12`, `REPLAY_RECORD_COUNT: 12`, direction counts 6/6 and `ORDERED_PACKET_METADATA_PARITY: PASS`.
- Verified per-packet fields included Ethernet src/dst MAC, IPv4 src/dst, IP version, protocol, ports, packet length, ARP operation, parse status and error message, plus replay index, source hash, replay interface name and provenance flags.
- PCAP **capture** timestamp is preserved into replay records. B5 live timestamps are **packet processing timestamps** and intentionally excluded from parity assertions; likewise session IDs and interface labels have different intended values.
- `ORIGINAL_EVIDENCE_UNCHANGED: PASS`, final `RESULT: S4-R1 REPLAY DETERMINISM + ORDERED METADATA VERIFICATION PASS`.

## Derived S4 artifacts

| File | SHA-256 |
|---|---|
| `replay-1.jsonl` | `d600c34aeccae811f39a3030bcaf2d7f2afc7619f29ec7fc3fdc164b367bb91c` |
| `replay-2.jsonl` | `d600c34aeccae811f39a3030bcaf2d7f2afc7619f29ec7fc3fdc164b367bb91c` |
| `comparison.txt` | `fe5b822e75ff33abc72e73fa1fd74311d32b77dde476b97f2bcdaa1a60f6a39d` |

**Validity boundary:** This demonstrates deterministic PCAP-to-project packet metadata replay and ordered agreement with the *same project's* live B5 parser for 12 owned ICMP frames. It is **not an independent parser correctness oracle**, not complete protocol coverage, not resource/latency benchmarking, not 115-feature N-BaIoT-compatible extraction, not calibrated IF/AE confidence, not live IDS model inference and not real network containment. Research decisions, frozen datasets/splits/models/thresholds and RQs remain unchanged.

## Next gate

S5 review of 100-vs-115 feature contract and AfterImage/FeatureBuilder provenance to decide whether live inference can be implemented validly (research-controlled human gate; **not authorized solely by S4 PASS**). Meanwhile run read-only S9/panel readiness checks or the already accepted offline demo; do not conflate S4 with model-output validity. Local checkout remains on fix branch with 16 protected manuscript changes; do not blindly pull/reset/clean.
