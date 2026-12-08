# Capstone implementation audit

> **Historical baseline notice — 2026-12-05:** This source audit is explicitly based on commit `951ced86f257eabc242fa7c738f1135a078e831c` and local state from 2026-11-29. Its statements about README absence, packaging/source tracking, M6 implementation and unverified components are not the current repository state. Use [REPOSITORY_AUDIT_20261205.md](REPOSITORY_AUDIT_20261205.md), [CURRENT_CONTROL_STATUS_20261205.md](CURRENT_CONTROL_STATUS_20261205.md), and the M6 final acceptance for the current integrated baseline. This document is retained as historical audit evidence; do not rewrite its original observations.

---


Audit baseline: commit `951ced86f257eabc242fa7c738f1135a078e831c`, local x86 Linux, 2026-11-29. Existing 16 manuscript edits predate this audit and were left untouched. This is an engineering audit, not new research evidence.

## Evidence and uncertainty

- **Fact:** `models/` in `.gitignore` ignores `src/homenet_aiss/models/`; its four Python files exist locally but were never tracked in Git. `README.md` is absent although packaging references it. The editable install succeeded locally, which does not establish clean-clone reproducibility.
- **Fact:** local Track A artifacts exist but `experiments/` is ignored. The tracked freeze manifest provides per-device SHA-256 values, and `ArtifactResolver` validates each file before deserialization. Their availability in a fresh clone is not established.
- **Evidence:** two rows of the tracked Danmini demo fixture ran using local frozen artifacts with IF and AE scores, both normal, in `OFFLINE_DEMO` / `SIMULATED_OFFLINE`. This is not an anomalous or live traffic demonstration.
- **Fact:** B6-B1 Attempt 001's 432 bit-exact comparisons used an invalid oracle. Attempt 002 reports 674 comparisons with maximum relative error 3.62e-14 against the corrected oracle under rtol/atol 1e-12, with some bit-exact primitives. See `research/compatibility/b6b1-attempt-history.md` and `b6b1-reference-parity-results.json`.
- **Unknown:** the original N-BaIoT extraction version and HH/HpHp std-versus-variance semantics. The pinned modern reference yields 100 features versus the frozen 115; dimensional agreement alone is insufficient. B6-B2 remains explicitly unauthorized.
- **Assumption:** ignored local model source is the workspace implementation used by existing tests, not independently verified historical provenance. Review and regression testing are required before treating it as a supported recovery.
- **Hypothesis:** missing tracked models and README prevent a usable clean checkout; a clean-checkout test is required to demonstrate the repair.

## Capability matrix

| Component | Expected behavior | Observed implementation | Test result | Blocker | Next action |
|---|---|---|---|---|---|
| Packaging/source | Clean install and imports | Missing README; model source ignored; local editable install succeeds | Clean clone not yet tested | Untracked source, external artifacts | Restore tracked source and documentation; test checkout |
| Frozen models | Verified per-device preprocessing, IF and AE | Manifest and SHA-256 checks before loading; artifacts local and ignored | 2 actual demo rows scored | No documented portable artifact transfer | Document verified transfer, test absence and mismatch |
| Offline policy | Binary V, D; R=V+D; P0/P1/P2 | Existing demo engine | 2 benign rows produce MONITOR | Anomalous case not yet demonstrated | Verify broader fixture and API path |
| Service/UI/storage | FastAPI, dashboard and SQLite event history | Existing service, web console, SQLite code | Full-suite results pending | End-to-end interactive session unverified here | Run focused integration tests and browser check |
| Ingestion | Passive capture, metadata, identity and JSONL | Scapy sniffer, parser, bounded queue, registry, JSONL; queue drop counter | 19 ingestion tests passed in initial suite | Controlled live capture not run; kernel drop accounting unknown | Controlled authorized capture and diagnostics audit |
| Live feature adapter | Semantically validated 115-vector and inference | B6-B1 primitives; B6-A flags ten unresolved positions and extractor provenance | Corrected historical reference: 674 comparisons | B6-B2 not authorized; original semantic oracle unavailable | Seek gate approval and resolve/bound uncertainties |
| Network response | Explicit lab-only execution and rollback | Offline symbolic actions | No live action test | Safety gate and isolated testbed | Keep disabled; separate approval for actual execution |
| Deception/adaptation | Isolated extension and logging | Research RQ3 deferred | Not tested | Separate protocol and isolation | Preserve deferral |
| ARM/Jetson | Actual board validation | ARM64 emulation documentation | No physical board test | Hardware and version compatibility unknown | Inventory board and measure on hardware |

Research outcomes recorded by project state: RQ1 H1 not supported; RQ2 H2 supported within governed offline evaluation; RQ4 x86 systems findings frozen. No engineering success changes these conclusions. Agreement is not calibrated confidence, simulated actions are not enforcement, and manufacturer risk is not exact device CVE knowledge.

## Follow-up verification and test isolation

The focused 88-test suite passed; API and UI integration tests run in-process, not an interactive browser. The initial full suite was interrupted after 247 passes and two formal host-fingerprint failures; see `TEST_EVIDENCE.md`. A test regenerated files in the frozen RQ4 analysis directory. The tracked timestamp changes were restored and the responsible tests now use temporary output directories; the analysis function's default remains potentially destructive. A staged-tree archive built and imported with existing dependencies; a clean independent dependency installation and recovered-artifact copy remain unverified. Do not run the full suite against irreplaceable evidence without isolation.
