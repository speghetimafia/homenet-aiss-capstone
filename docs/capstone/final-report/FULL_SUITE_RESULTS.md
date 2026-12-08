# Full-suite classification

The historical full suite was rerun in an isolated disposable Python 3.14
environment with `torch==2.15.0+cpu` and the existing release dependencies:

```text
475 passed, 41 failed, 156 warnings in 160.57s
```

No tests were deselected. The failures are blocked inputs/environment issues,
not failures of the new operational metrics path:

| Count | Class | Evidence |
|---:|---|---|
| 36 | Missing or integrity-invalid frozen research artifacts/workloads | Missing `research/workloads/arm64-portability/portability_fixture_100.npz`; missing `research/workloads/rq1-resource/workload_raw_Danmini_Doorbell.npz`; missing per-device preprocessor/AE artifacts; AE checksum mismatch for Danmini seed 1337; RQ4 workload manifest references absent files |
| 5 | Historical panel/launcher environment pin mismatch | `panel_cli` requires scikit-learn `1.9.0`; isolated environment has `1.9.1` |

The 36 artifact-dependent failures cover ARM64 portability (3), running-service
artifact checks (3), frozen evaluation/model loading (1 + 4), resource
benchmark workload/preflight cases (19), and RQ4 primary workload/preflight
cases (6). The five scikit-learn pin failures cover panel and launcher tests.
The exact test names and tracebacks are retained in the durable archive at
`evidence/final-observability/test-logs/HN-AISS-full-suite-torch-20261204.txt`;
this report does not turn them into passes or silently skip them.

## Compatible-version rerun

A separate disposable environment with `scikit-learn==1.9.0` and
`torch==2.15.0+cpu` was then run without changing repository artifacts:

```text
483 passed, 33 failed, 8 warnings in 199.82s
```

All five panel/launcher failures caused solely by the `1.9.0` versus `1.9.1`
pin were resolved. The remaining 33 failures are the artifact/workload class;
their file-level expected hashes and provenance are in
[`FROZEN_ARTIFACT_INVENTORY.md`](FROZEN_ARTIFACT_INVENTORY.md). The compatible
rerun log is preserved at
`evidence/final-observability/test-logs/HN-AISS-full-suite-sklearn190-20261204.txt`.

After the provenance cleanup and two additional regression tests, the final
branch rerun completed with:

```text
485 passed, 33 failed, 8 warnings in 192.31s
```

The final log is
`manifests/HN-AISS-full-suite-sklearn190-cleanup-20261204.txt`; the failure
class and unresolved file inventory are unchanged.

After the final provenance-integrity hardening and its regression test, the
exact committed implementation completed:

```text
486 passed, 33 failed, 8 warnings in 190.33s
```

The final committed-code log is
`manifests/HN-AISS-full-suite-sklearn190-final-20261204.txt`; the additional
passing test is the replay/live provenance mismatch rejection, and the 33
remaining failures are unchanged frozen artifact/workload blockers.

The separately scoped operational/action/capture regression gate remains
`175 passed` after the replay-provenance integrity tests. The base release environment without
Torch produced 22 collection errors; the isolated CPU-only Torch rerun proves
that collection can proceed, but does not supply the intentionally absent
research artifacts.

---

## M6 final checkout snapshot — 2026-12-05

The M6 final release acceptance records a focused M6/runtime selection of
**131 passed, 1 warning** and a full checkout run described as **618 collected,
580 passed, 38 failed, 1 skipped**. The reported result categories sum to 619.
The PR description and an earlier current-control snapshot instead report
**579 passed, 38 failed, 1 skipped**, which sums to 618. The raw pytest output
from the exact final M6 checkout must be retrieved to reconcile the count.

Until that raw output is checked, the full M6 suite result is
**UNRECONCILED — do not quote a definitive total**. Preserve both recorded
snapshots and their source documents; do not change test selection, regenerate
frozen artifacts or relabel governed failures as passes. The M6 focused result
and browser acceptance are separate scoped results, not a full-suite PASS.
See [M6 final release acceptance](../m6/M6_FINAL_RELEASE_ACCEPTANCE_20261205.md)
and [repository audit](../REPOSITORY_AUDIT_20261205.md).

## Source-level audit addendum — 2026-12-05

The clean `origin/main` source-level audit reran the full suite and recorded
**619 collected / 580 passed / 38 governed frozen-input failures / 1 skipped**.
Raw output is preserved at
`/home/user/HN-AISS-SOURCE-AUDIT-20261205-7b84eae/pytest-full-suite.txt`.
The eight-file failure classification and SHA-256 manifest are in
`docs/capstone/SOURCE_LEVEL_AUDIT_20261205.md`; the historical run above is
retained unchanged.
