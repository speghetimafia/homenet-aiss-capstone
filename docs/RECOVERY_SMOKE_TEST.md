# Recovery smoke-test report

The clean recovery branch was created from the existing implementation commit
without touching the dirty manuscript checkout. Hash-checked Danmini seed-42
artifacts were recovered into the ignored clean worktree using the existing
recovery helper; no model bytes are committed.

## Verified commands

```sh
PYTHONPATH=src .venv/bin/pytest -q \
  tests/test_demo_runtime.py tests/test_capstone_running_service.py \
  tests/test_service_and_api.py tests/test_web_console.py \
  tests/test_runtime_launcher.py
```

The expected result after this increment is 82 passed (the service restart test
is skipped when artifacts are not provisioned). The baseline before launcher
changes was 69 passed with the same artifact set. The two additional launcher
tests cover stale-owner recovery and port-conflict cleanup; the launcher test
also verifies restart, model provenance, persisted event lookup, six stage
records, and the simulated receipt.

```sh
PYTHONPATH=src .venv/bin/python -m homenet_aiss.demo \
  --device Danmini_Doorbell \
  --input fixtures/demo/danmini_validation_sample_10.csv \
  --limit 2 --dry-run
```

This must print `Preflight Dry Run PASSED`, the frozen schema count of 115, and
the manifest-pinned IF/AE thresholds. The launcher test starts the real panel
service on an ephemeral loopback port, posts row 0, checks persisted event and
receipt fields, reads health, and stops the owned process.

## Acceptance interpretation

Passing these checks establishes only `OFFLINE_DEMO_ENGINEERING_VERIFIED` for
the local service. It does not change the canonical live 115-feature gate,
does not qualify B-LIVE, and does not authorize production S8 or enforcement.
