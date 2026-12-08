# HomeNet-AiSS complete engineering and results handoff

**Scope:** M0–M5 engineering and report preparation on the Linux x86_64
laptop. This document is a report-ready handoff, not a research-gate approval
and not an authorization for M6 or production enforcement.

## A. Project overview

HomeNet-AiSS is a laptop-hosted, bounded network-observation and response
prototype. Its engineering objective is to observe packet metadata, aggregate
an operational feature window, score it with a separately versioned Isolation
Forest (IF), apply contextual policy, persist an auditable decision, and expose
truthful status through a FastAPI service. Approved disposable namespaces
provide a safety boundary for action-layer experiments.

The defensible contribution is the integration boundary: capture provenance,
bounded feature processing, model/artifact identity, policy state, explicit
authorization, owner-scoped action receipts, watchdog rollback and durable
evidence. The original frozen research findings are unchanged: RQ1 H1 is
`NOT_SUPPORTED`, RQ2 H2 is `SUPPORTED`, RQ4 is closed, RQ3 adaptation is
deferred, and canonical B6-B2 115-feature compatibility remains `NO-GO`.

## B. Complete architecture

1. **M0 observability and lifecycle:** bounded service startup/shutdown,
   health/lifecycle/status APIs, SQLite persistence, source-provenance labels,
   restart-safe ledgers and report evidence indexing.
2. **M1/M2 engineering:** a versioned 18-feature operational path, frozen
   IF artifact loading, contextual `MONITOR`/action proposals, supervised
   namespace-local BLOCK and tc action layers, loopback deception providers and
   owner-scoped DNAT. Action layers remain separately authorized.
3. **M3 governance:** immutable candidate/provenance contracts, benign and
   held-out gates, audit records and rollback seams. RQ3 adaptation has not
   been scientifically authorized or promoted.
4. **M4 integration:** nonadaptive packet/event → feature window → IF score →
   contextual policy → simulated/action gateway → SQLite/API/lifecycle and
   failure/restart handling. The genuine live score in prior S8 evidence chose
   `MONITOR`; no autonomous action claim is made.
5. **M5 evaluation:** rootless synthetic systems measurements and a bounded
   passive live-ingestion qualification. Fresh L2 BLOCK, L3 RATE_LIMIT, L4
   DNAT/deception and L5 controller-crash measurements remain behind their
   independent-review contracts.

The safety boundary is explicit: the FastAPI/detector process does not issue
privileged commands; the S8 worker/watchdog is separate; default runtime state
is `SIMULATED_OFFLINE` and enforcement is `NOT_AUTHORIZED`.

## C. Implementation details

The implementation is Python 3.14 on Linux x86_64 using FastAPI, SQLite,
Scapy 2.7.0, scikit-learn, nftables/tc command-array boundaries and durable
JSON/JSONL evidence. Core responsibilities are separated across
`src/homenet_aiss/ingestion/` (B5 capture and authorization),
`src/homenet_aiss/operational_v1/` (feature/scoring/runtime/store),
`src/homenet_aiss/service/` (API), `src/homenet_aiss/executor/` (S8/tc/NAT
boundaries), and `src/homenet_aiss/deception/` (bounded providers/evidence).

Every measurement retains an experiment ID, source commit, configuration,
artifact digest, environment and raw-output manifest. Host-specific raw
directories remain outside Git.

## D. Experiments performed

### Rootless engineering (M5-001)

Five repetitions at 100, 500 and 1,000 synthetic `PacketMetadata` rows tested
ingestion/extraction, frozen operational IF loading/scoring, policy and
simulated receipts, SQLite, TestClient APIs, loopback deception and ledger
restart recovery. Evidence: `HN-AISS-M5-20261204-001`, manifest
`53947268f369340112fa8cb6438001393774d2e0d696bd5f6a0b6da95c6287de`.

### Live passive ingestion (M5-L1)

Experiment `HN-AISS-M5-L1-20261204-a473beb` used the reviewed source commit
`a473beb26d8a82cbd850567562125c3baff4bbc9` in the disposable three-namespace
topology. Fifteen sessions (low/medium/high offered ICMP intervals × five)
delivered and durably persisted five packets per session. Capture events report
`SO_TIMESTAMPNS_KERNEL`, `CLOCK_REALTIME` and nanoseconds; application metadata
retains the separate B5 application-observation UTC label. Every watchdog
receipt was `CLEANED`, and semantic host restoration was verified.

The three level manifests and aggregate manifest are indexed in
[`M5_RAW_EVIDENCE_INDEX.md`](../m5/M5_RAW_EVIDENCE_INDEX.md). Earlier failed or
incomplete attempts remain preserved and are not pooled.

### Action-layer and scientific boundaries

Prior Stage-B/C/S8 records remain separately labelled. Fresh M5-L2–L5 runs
were executed only after the independent approval recorded in
`../m5/M5_L2_L5_INDEPENDENT_REVIEW_PACKET.md`; raw evidence and manifests are
indexed in `../m5/M5_LIVE_EXECUTION_RECORD_20261205.md`. L2 BLOCK, L4
DNAT/deception and L5 controller-crash recovery passed as action-layer
measurements. L3 RATE_LIMIT is inconclusive because the approved kernel filter
was `not_in_hw` with zero counters. None was triggered by a genuine detector
anomaly.

## E. Numerical results

### Rootless M5-001

| Configuration | Input | Repetitions | Mean throughput (packets/s) | 95% CI | Accepted/rejected |
|---|---:|---:|---:|---:|---:|
| complete nonadaptive | 100 | 5 | 1,261.76 | ±50.03 | 100/0 |
| complete nonadaptive | 500 | 5 | 5,056.29 | ±120.27 | 500/0 |
| complete nonadaptive | 1,000 | 5 | 8,244.25 | ±64.96 | 1,000/0 |
| inference/policy simulated | 100 | 5 | 1,604.96 | ±37.05 | 100/0 |
| inference/policy simulated | 500 | 5 | 6,038.07 | ±61.85 | 500/0 |
| inference/policy simulated | 1,000 | 5 | 9,430.83 | ±121.56 | 1,000/0 |

Warm IF p50 averaged 12.97 ms over 64 scores/run; cold model-load p50
averaged 40.27 ms. SQLite commit p50 was approximately 0.69 ms in the
complete configuration. Peak cumulative `ru_maxrss` was approximately 238 MB.
These are performance observations only; no precision/recall or effectiveness
metric is supported.

### M5-L1 live ingestion

| Offered interval | Repetitions | Detector p50 mean (ms) | End-to-end p50 mean (ms) | Delivered/persisted | App/kernel drops |
|---:|---:|---:|---:|---:|---:|
| 200 ms | 5 | 13.363 ±0.173 | 26.047 ±0.383 | 25/25 | 0/0 |
| 50 ms | 5 | 13.650 ±0.470 | 26.510 ±0.385 | 25/25 | 0/0 |
| 10 ms | 5 | 13.820 ±0.574 | 26.334 ±0.550 | 25/25 | 0/0 |

RSS and file-descriptor telemetry are `UNKNOWN` for this runner, so L1 is
`PASS_SCOPED_INGESTION; RESOURCE_PARTIAL`, not a full capacity qualification.

### Other rootless measurements

TestClient endpoint p50 means were approximately 3.225 ms (health), 3.257 ms
(events), 2.611 ms (lifecycle) and 2.574 ms (adaptation status). Loopback
deception startup averaged 0.723 ms, stop approximately 500.78 ms, and each
of five runs sealed three events with `integrity=VERIFIED` and
`ground_truth=UNKNOWN`. Ledger append averaged 0.302 ms and restart recovery
0.184 ms. These are in-process/rootless measurements.

## F. Figures and tables

Tracked derived data and figures:

- [`m5/derived/throughput_and_drops.csv`](../m5/derived/throughput_and_drops.csv)
- [`m5/derived/inference_latency.csv`](../m5/derived/inference_latency.csv)
- [`m5/derived/api_latency.csv`](../m5/derived/api_latency.csv)
- [`m5/derived/deception_timing.csv`](../m5/derived/deception_timing.csv)
- [`m5/derived/resilience_timing.csv`](../m5/derived/resilience_timing.csv)
- [`m5/derived/throughput_vs_load.svg`](../m5/derived/throughput_vs_load.svg) — rootless throughput versus synthetic workload.
- [`m5/derived/end_to_end_latency_vs_load.svg`](../m5/derived/end_to_end_latency_vs_load.svg) — rootless complete/simulated p50 latency.
- [`m5/derived/live_l1_latency.svg`](../m5/derived/live_l1_latency.svg) — live L1 detector and event p50 means by offered interval; n=5 per point.
- [`m5/derived/live_l1_integrity.svg`](../m5/derived/live_l1_integrity.svg) — 25 delivered and 25 persisted packets per L1 load level; zero measured drops.
- [`m5/derived/live_l1_summary.csv`](../m5/derived/live_l1_summary.csv) — source-commit-bound L1 summary with intervals and integrity counters.

Captions must retain the labels **rootless synthetic**, **passive live
ingestion**, **action-layer qualification**, or **scientific result**; these
categories must not be pooled.

## G. Research results and limitations

Only the frozen RQ1/RQ2/RQ4 results and the B6-B2 compatibility dossier are
research claims. The operational 18-feature model is not an AfterImage-equivalent
115-feature implementation. Detector effectiveness, independent held-out live
performance, RQ3 adaptation effectiveness, production enforcement and genuine
detector-triggered containment are `NOT_VALIDATED` or `NOT_AUTHORIZED`.

The 33 full-suite failures are preserved governed frozen-artifact/workload
failures; tests were not skipped, regenerated or weakened. The exact suite log
is `evidence/final-observability/test-logs/HN-AISS-M5-full-suite-20261204.txt`
with SHA-256
`fdfa43a914245f19df3b3bc4274748c3e1a957e6098074b68c4635fd626eeb01`.

## H. Reproducibility

Rootless focused gate:

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q \
  tests/test_m5_benchmark.py tests/test_r3_watchdog.py \
  tests/test_r3_authorization.py tests/test_s8_kernel.py tests/test_tc_lab.py \
  tests/test_m2_stagec.py tests/test_m1_m2_integration.py
```

Full suite (expected to preserve the governed failures):

```bash
PYTHONPATH=src .venv/bin/python -m pytest -q
```

Verify every sealed run without altering it:

```bash
(cd /home/user/HN-AISS-M5-20261204-001 && sha256sum -c SHA256SUMS)
(cd /home/user/HN-AISS-M5-L1-20261204-a473beb-final-aggregate-230730 && sha256sum -c SHA256SUMS)
```

The three L1 level directories have their own manifests and must also be
checked. No privileged M5-L2–L5 command is reproducible from this handoff
alone: the designated independent reviewer must first approve fresh records
bound to the final reviewed commit.

## I. Report-ready prose

### Introduction

HomeNet-AiSS implements a bounded laptop-native monitoring and response
backend. The engineering emphasis is not an unqualified autonomous-defense
claim, but an auditable chain from packet observation to feature processing,
policy state, authorization and reversible lab action.

### Proposed system and implementation

The system separates passive capture, the operational 18-feature detector,
contextual policy, durable SQLite/API records and privileged action workers.
Namespace and watchdog contracts constrain any kernel action to exact owned
resources with a finite lifetime. Default execution remains simulated and
non-enforcing.

### Experimental setup and results

Five-run rootless sweeps establish bounded engineering throughput and latency
for synthetic observations. A separate 15-session disposable-namespace L1
qualification establishes packet delivery and persistence under three offered
ICMP intervals. The L1 result is scoped to ingestion because RSS/file-descriptor
telemetry was unavailable and no fresh action-group review was recorded.

### Discussion and conclusion

The evidence supports a reproducible, provenance-aware observation backend and
bounded engineering action layers. It does not support a claim of detector
effectiveness, canonical 115-feature compatibility, autonomous containment,
production firewall protection or RQ3 adaptation. Those claims require the
explicit independent datasets, approvals and experiments listed in the formal
acceptance records.

## Final gate matrix

| Gate | Decision |
|---|---|
| Rootless M5 systems benchmark | `PASS_SCOPED_ROOTLESS_ENGINEERING` |
| M5-L1 passive live ingestion | `PASS_SCOPED_INGESTION; RESOURCE_PARTIAL` |
| M5-L2 BLOCK | `PASS_ACTION_LAYER` |
| M5-L3 RATE_LIMIT | `INCONCLUSIVE_KERNEL_COUNTERS` |
| M5-L4 DNAT/deception | `PASS_ACTION_LAYER_AND_DECEPTION` |
| M5-L5 controller crash | `PASS_CONTROLLER_CRASH_RECOVERY` |
| Evidence manifests | `PASS` for sealed listed directories |
| Statistical analysis | `PASS_SCOPED` with normal-approximation intervals; no significance claims |
| Reproducibility | `PASS_SCOPED` |
| Active backend regressions | Focused gate passing; full suite retains 33 governed failures |
| Detector effectiveness | `NOT_VALIDATED` |
| Autonomous/production enforcement | `NOT_AUTHORIZED` |
| M6 | Not started |

The independent review is recorded in GitHub comment `7422370577` and its
exact record hashes are preserved in the review packet. L3 remains the sole
inconclusive action-layer measurement; no reviewer identity, signature or
approval was fabricated.

The formal governance resolution is
[`../m5/M5_GOVERNANCE_DECISION_20261205.md`](../m5/M5_GOVERNANCE_DECISION_20261205.md).
