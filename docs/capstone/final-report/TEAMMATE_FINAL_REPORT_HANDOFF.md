# HomeNet-AiSS final report handoff

## Latest integrated status — 5 December 2026

The canonical repository is now `main` at merge commit
`905657a69059aff585d85bb278e755f738d25139`. PR #23 merged the M6 final
dashboard release.

**M0–M5:** scoped engineering closure remains as recorded in
[M1_M5_FINAL_ENGINEERING_CLOSURE_20261205.md](../M1_M5_FINAL_ENGINEERING_CLOSURE_20261205.md).
M5-L3 RATE_LIMIT remains inconclusive; detector effectiveness and genuine
detector-triggered containment remain NOT_VALIDATED; B6-B2 is NO-GO; RQ3 is
DEFERRED/NO-GO; production enforcement is NOT_AUTHORIZED.

**M6:** `PASS_WITH_DOCUMENTED_LIMITATIONS` as a read-only/rootless engineering
release. The final report is
[M6_FINAL_RELEASE_ACCEPTANCE_20261205.md](../m6/M6_FINAL_RELEASE_ACCEPTANCE_20261205.md).
The focused M6/runtime selection reports 131 passed. The source-level audit
supersedes the prior unresolved count: a clean `origin/main` run at
`7b84eae6671182a2583b02d5e6051e60e4d89260` collected **619** tests and
completed with **580 passed / 38 governed frozen-input failures / 1 skipped**.
The exact raw pytest log and eight-file failure classification are preserved in
`/home/user/HN-AISS-SOURCE-AUDIT-20261205-7b84eae/` and
`docs/capstone/SOURCE_LEVEL_AUDIT_20261205.md`.

Use [REPOSITORY_AUDIT_20261205.md](../REPOSITORY_AUDIT_20261205.md) for the
current GitHub inventory, architecture summary, control drift and next actions.
The older sections below preserve dated M0–M5 report material and must not be
mistaken for the latest full-project test snapshot.

---


For the complete M5 numerical tables, live-ingestion figures, authorization
audit and report-ready prose, start with
[`HOMENET_AISS_COMPLETE_ENGINEERING_AND_RESULTS_HANDOFF.md`](HOMENET_AISS_COMPLETE_ENGINEERING_AND_RESULTS_HANDOFF.md).

## Executive overview

Start with [EXECUTIVE_SUMMARY.md](EXECUTIVE_SUMMARY.md). The defensible result
is a laptop-native, bounded observation and engineering-response backend—not a
validated autonomous production defense system.

## Research context and scope

The project preserves the frozen RQ findings and B6-B2 NO-GO decision. The
operational 18-feature path is separately versioned and labelled
`LIVE_OPERATIONAL_V1`; it does not claim canonical 115-feature equivalence.
Use the existing B6-B2 dossier and final operational acceptance documents for
research provenance.

## Architecture and implementation

See [ARCHITECTURE.md](ARCHITECTURE.md). The key safety boundary is that the
FastAPI process and operational detector do not execute privileged commands.
The operator supervisor owns the child process; S8 workers/watchdogs remain
separate and require exact approvals.

## Technologies and environment

The verified laptop stack is Linux x86_64, Python 3.14.3, Scapy, scikit-learn,
FastAPI, SQLite, nftables/tc for previously approved disposable tests, and the
versioned operational Isolation Forest artifact. Exact runtime metadata and
artifact digest are in each benchmark/evidence manifest.

## Experimental setup and testing

Use [EXPERIMENT_MATRIX.md](EXPERIMENT_MATRIX.md),
[BENCHMARK_METHODOLOGY.md](BENCHMARK_METHODOLOGY.md), and
[ACCEPTANCE_MATRIX.md](ACCEPTANCE_MATRIX.md). Rootless P0 focused verification
completed with 175 passing scoped tests, including replay/live provenance
regressions. The baseline full suite was 475 passed/41 failed. The first
scikit-learn 1.9.0 rerun was 483 passed/33 failed; after the provenance
regressions were added, the intermediate rerun was 485 passed/33 failed and
the exact committed-code rerun was 486 passed/33 failed. All remaining
failures require missing frozen artifacts or workloads. No tests were silently
skipped; the remaining failures are precisely classified as unavailable or
integrity-invalid frozen inputs rather than suppressed.

## Results and figures

The benchmark package produces `samples.csv`, `summary.json`, API latency
percentiles and F12 telemetry-overhead plots from measured data only. Existing
BLOCK/RATE_LIMIT figures may be derived from their sealed evidence directories;
do not mix them with synthetic benchmark samples.

## Discussion and limitations

Use [LIMITATIONS.md](LIMITATIONS.md) verbatim as the minimum limitation list.
In particular, do not convert model loading into an effectiveness claim, and
do not convert a scoped disposable action into production containment.

The complete dependency-aware full-suite classification is in
[FULL_SUITE_RESULTS.md](FULL_SUITE_RESULTS.md). It records the isolated
CPU-only Torch rerun separately from the 175-test operational gate.

The exact frozen-input paths, expected hashes, presence state, and provenance
are in [FROZEN_ARTIFACT_INVENTORY.md](FROZEN_ARTIFACT_INVENTORY.md) and its
CSV inventory.

Dashboard-facing endpoint schemas and representative provenance states are in
[API_CONTRACTS.md](API_CONTRACTS.md).

Use [REPORT_HANDOFF_INDEX.md](REPORT_HANDOFF_INDEX.md) for the exact document,
figure, table, manifest, durable-evidence, conclusion, and limitation paths.

## Reproducibility

Use the exact branch commit reported in the acceptance report, the sealed model
digest, the commands in [BENCHMARK_METHODOLOGY.md](BENCHMARK_METHODOLOGY.md),
and the P0 runbook. Preserve raw run directories and SHA256 manifests outside
Git when they contain host-specific information.

## Claim index and pending inputs

Use [CLAIM_EVIDENCE_INDEX.md](CLAIM_EVIDENCE_INDEX.md). Remaining report inputs
are final author metadata, durable copies of the raw benchmark/evidence
directories, any approved browser screenshots, and an independent held-out
operational evaluation if the team wants to make detector-performance claims.

## Final M0–M4 backend closeout

The final engineering commit is the current closeout commit on
`feat/issue16-operational-complete`. The focused M0–M4 gate passed 87 tests,
including bounded runtime shutdown, worker recovery, cross-component API/
SQLite/ledger/deception integration, and restart-safe action idempotency. The
exact full tree collected 570 tests and completed with 537 passed and 33
governed frozen-input failures; the raw log and SHA-256 entry are in
`evidence/final-observability/`. This is an active-backend engineering result,
not detector-effectiveness or autonomous-containment validation.

The final live closed-loop review is recorded in
`../M0_M4_LIVE_CLOSED_LOOP_QUALIFICATION.md`. A fresh, separately authorized
disposable run now qualifies the opt-in bridge action layer: the exact BLOCK
changed traffic from 3/3 replies to 0/3, the independent watchdog rolled it
back, 3/3 replies returned, the namespace watchdog cleaned the topology and
the host baseline matched. Evidence is
`/home/user/HN-AISS-S8-ACTION-20261204-ecc16223` with manifest
`690df3162d13a869b860da875476bf2691be23458eaf70e4aaa9c73fa50b5f85`.
Keep this as `PASS_SCOPED_ACTION_LAYER`, not autonomous containment: the
genuine operational score selected `MONITOR`, so detector-triggered action is
still `NOT_VALIDATED`. See `../S8_WORKER_BRIDGE_CONTRACT.md`.

The final exact-checkout full-tree rerun collected 578 tests and completed with
545 passed and the same 33 governed frozen-input failures. The raw output is
`evidence/final-observability/test-logs/HN-AISS-S8-bridge-final-20261204.txt`
with SHA-256
`a8126221b0928a96ad2d3bf3cd60dddb8a11f743e1ada000a00eb0df571a6c85`.

