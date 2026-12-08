# M0–M4 final regression matrix

Environment: Linux x86_64, Python 3.14, compatible scikit-learn 1.9.0
environment, CPU-only Torch where historical tests require it.

| Suite | Result |
|---|---|
| M0 service/CLI/API/restart | 55 passed |
| M0–M4 focused integration and action suite | 87 passed |
| Focused `ResourceWarning` gate | 87 passed; no ResourceWarning failures |
| Exact full repository run | 570 collected; 537 passed; 33 failed; 32,084 warnings |
| Evidence SHA-256 verification | PASS |
| Host read-only preflight (`sudo -n true`, links/routes/nftables) | PASS; no mutation |

The exact command for the focused gate is:

```bash
PYTHONPATH=src /home/user/Documents/homenet-aiss/.venv/bin/pytest -q \
  tests/test_m0_m4_integrated_harness.py tests/test_m3_adaptation.py \
  tests/test_m4_closed_loop.py tests/test_operational_v1.py \
  tests/test_operational_actions.py tests/test_operational_v1_api.py \
  tests/test_m1_m2_integration.py tests/test_m2_stagec.py tests/test_deception.py \
  tests/test_nft_lab.py tests/test_tc_lab.py tests/test_r3_stage_a.py \
  tests/test_r3_watchdog.py -W error::ResourceWarning --disable-warnings
```

The 33 full-suite failures are unchanged governed missing/integrity-invalid
research inputs. They are not backend regressions and were not skipped,
regenerated or weakened.
