# HomeNet-AiSS — M6 Final Release Audit and Acceptance

**Date:** 2026-12-05
**Branch:** `feat/m6-dashboard`
**Integration baseline:** merge commit `e736205c5634cfbae638c09e4c1e0179403e0f83` (normal merge of `origin/main` `81170c328340ca918af02fecc43c8c9d68a254b2`)
**Final audit commit:** `c3589b3dee506c03af8163d07d90b3924aef6a68`
**Scope:** rootless dashboard/runtime engineering only

This acceptance closes the M6 dashboard increment. It does not qualify live
capture, the canonical 115-feature path, detector effectiveness, or network
enforcement. The original manuscript checkout, sealed evidence directories,
frozen artifacts and research findings were not modified.

## Gate matrix

| Gate | Verdict | Evidence |
|---|---|---|
| M6 backend integration | **PASS** | Supervised operational replay; 90 replay packets, 10 complete windows, 10 persisted decisions/action receipts; SQLite and loopback FastAPI responses verified. |
| M6 dashboard visualization | **PASS** | All seven views remain reachable; charts use stored metric/event data and explicit idle/unknown states. |
| Event pagination correctness | **PASS** | Storage-layer filtering/pagination over 602-row fixture, deterministic ordering, combined/empty/unknown/tampered provenance cases; `tests/test_operational_v1_api.py`. |
| Metric-history integrity | **PASS** | 20,000-row bound, newest-first bounded retrieval, complete snapshot-group eviction, legacy migration, source filtering and restart coverage; `tests/test_metric_history.py`. |
| Provenance isolation | **PASS** | Provenance is re-derived from validated `source_label`; replay metadata cannot be promoted to live and unknown labels remain `UNKNOWN`. |
| Runtime lifecycle safety | **PASS** | PID start-time/cmdline ownership, stale-owner recovery, port conflict refusal, model gate, loopback-only API, restart/stop rehearsal; launcher tests 4/4. |
| Regression compatibility | **PARTIAL** | M6-focused selection: 131 passed, 1 warning. Full checkout: 580 passed, 38 failed, 1 skipped after preserving legacy shadow contract markers and trusted artifact-root handling; failures are governed artifact/workload absence or unrelated frozen research environment dependencies. |
| Browser acceptance | **PASS** | Fresh Playwright audit against loopback operational service: seven views, 1440/1280/1024/768/390 widths, no console/page/API errors and no horizontal overflow. Durable screenshots and machine-readable report are at `/home/user/HN-AISS-M6-FINAL-BROWSER-20261205/`; prior sealed M6.2 browser evidence remains at `/home/user/HN-AISS-M6-BROWSER-M62/`. |
| Host security status reconciliation | **PARTIAL** | Historical sudo cleanup evidence is preserved; current `/etc/sudoers.d` contents are unreadable without privilege and `sudo -n -k true` was denied. Current unrestricted-rule state therefore remains `HOST_SUDO_CURRENT_STATE=UNVERIFIED`. No sudo or privileged networking was used. |
| `LIVE_CAPTURE_QUALIFICATION` | **NOT_EXECUTED** | No privileged capture, namespace mutation or live packet acquisition in M6. |
| `AUTONOMOUS_ENFORCEMENT` | **NOT_AUTHORIZED** | Production worker inactive; all runtime receipts remain `SIMULATED_OFFLINE` / `NOT_AUTHORIZED`. |

## Repairs made

1. `OperationalEventStore.list_filtered()` now performs source-label and
   provenance filtering, count calculation and deterministic offset pagination
   in SQLite. Both FastAPI applications use it; neither loads a 500-row prefix
   into Python before filtering.
2. `MetricHistoryStore` now assigns a `snapshot_id`, migrates legacy rows, and
   evicts whole snapshots until the hard row bound is satisfied. A snapshot is
   never silently split by retention. A snapshot index keeps the bounded
   cleanup query efficient.
3. `tests/test_runtime_launcher.py` preserves an explicitly supplied trusted
   artifact root and uses the executing test interpreter; it no longer embeds
   a developer-specific Python or artifact path.
4. The dashboard prevents document-level horizontal overflow at mobile widths
   while retaining horizontal scrolling inside wide data tables.
5. The offline console retains discoverable `LAB_LIVE_MODEL_EXPERIMENTAL` and
   `LAB_WINDOW_V2` compatibility markers without presenting them as live or
   enforceable state.

## Full-suite classification

The exact run was:

```text
HOMENET_AISS_RESOURCE_ROOT=/home/user/Documents/homenet-aiss \
PYTHONPATH=src:. /home/user/Documents/homenet-aiss/.venv/bin/pytest -q --disable-warnings
```

It collected 618 tests and reported **580 passed, 38 failed, 1 skipped** on the
final pushed commit. The 38 failures were classified as follows:

| Dependency class | Files | Failures | Disposition |
|---|---|---:|---|
| Missing/invalid governed Track-A, RQ1 workload, portability or frozen model files | `test_arm64_portability.py`, `test_final_evaluation_runner.py`, `test_resource_benchmark.py`, `test_rq2_detector_adapter.py`, `test_rq2_end_to_end_verification.py`, `test_rq2_row_evaluator.py`, `test_rq2_runner_dev_mode.py`, `test_rq4_primary_runner.py` | 38 | Preserved as failures; artifacts were not regenerated, copied into Git, or replaced. |
| Legacy offline shadow contract markers absent from the new console HTML | `test_lab_live_shadow.py`, `test_lab_v2.py` | 0 remaining (2 repaired) | Repaired with noninteractive compatibility markers; both now pass. |

The final full-suite count is **580 passed, 38 failed, 1 skipped**. These
failures do not change B6-B2 (`NO-GO`), RQ3 (`DEFERRED`),
operational detector effectiveness (`NOT_VALIDATED`) or production enforcement
(`NOT_AUTHORIZED`). The historical 33-governed-failure classification in the
M0–M5 reports remains preserved as a dated result; this checkout's 38-file
count additionally reflects independent portability/resource-workload
dependencies that are not present in the fresh M6 worktree.

## Reproduction and safety boundaries

The supported rootless launch is documented in
[`LIVE_OPERATIONAL_V1_RUNBOOK.md`](../LIVE_OPERATIONAL_V1_RUNBOOK.md) and
`scripts/homenet-aiss-operational.sh`. It requires explicit paths to the
operator-supplied 18-feature model, its manifest and the replay PCAP. The
launcher refuses missing artifacts, refuses non-loopback API binding, records
process start time and command ownership, refuses unowned port conflicts and
never invokes `sudo`, `nft`, `tc`, capture, namespace or S8 operations.

The operational API remains read-only. `OFFLINE_REPLAY` is not a live source;
the dashboard displays `SIMULATED_OFFLINE`, `SHADOW_NO_ACTION` and
`NOT_AUTHORIZED` independently. Unsupported kernel counters remain `UNKNOWN`,
not zero.

## Decision

`M6_FINAL_ENGINEERING_RELEASE = PASS_WITH_DOCUMENTED_LIMITATIONS`

This is a release-ready rootless dashboard/runtime increment for owner review.
It is not a live-source qualification, scientific detector validation, or
production enforcement approval.

---

## Repository audit addendum — 2026-12-05

PR #23 merged this M6 final release into `main` at
`905657a69059aff585d85bb278e755f738d25139`. The engineering decision remains
`M6_FINAL_ENGINEERING_RELEASE = PASS_WITH_DOCUMENTED_LIMITATIONS`.

**Full-suite arithmetic discrepancy:** this report records 618 collected tests
and 580 passed / 38 failed / 1 skipped. The outcome categories sum to 619.
The PR description and an earlier current-control snapshot instead record
579 passed / 38 failed / 1 skipped, which sums to 618. Neither value is silently
substituted here. The exact raw pytest output from the final M6 checkout must
be retrieved and checked before a definitive total is used in the final report.
Until then, cite the focused M6/runtime result (131 passed, 1 warning) separately
and label the full-suite count UNRECONCILED.

This audit did not rerun tests or modify frozen artifacts, research findings,
thresholds, raw evidence or host state. All original acceptance outputs remain
preserved as recorded.

## Source-level audit supersession — 2026-12-05

The source-level audit reran the suite from a clean `origin/main` checkout at
`7b84eae6671182a2583b02d5e6051e60e4d89260` and captured raw output outside Git
under `/home/user/HN-AISS-SOURCE-AUDIT-20261205-7b84eae/`. That run collected
**619** tests and completed with **580 passed, 38 governed frozen-input
failures, and 1 skipped**. The focused M0–M6/action/runtime selection completed
**282 passed, 1 skipped**. The eight-file failure classification and evidence
manifest are recorded in `docs/capstone/SOURCE_LEVEL_AUDIT_20261205.md`; the
historical counts above remain preserved as prior-run records.
