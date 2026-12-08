# M0–M4 backend test matrix

All commands below were run from the clean worktree on the compatible Python 3.14 environment (`/home/user/Documents/homenet-aiss/.venv`, scikit-learn 1.9.0, CPU Torch where required). No privileged test command was used by the rootless gates.

| Area | Command / evidence | Result |
|---|---|---|
| M0 service/CLI/restart/API | `pytest -q tests/test_operator_service.py tests/test_capstone_running_service.py tests/test_runtime_launcher.py tests/test_service_and_api.py tests/test_web_console.py tests/test_panel_cli.py --disable-warnings` | 55 passed |
| M1/M2/M3/M4 focused | `pytest -q tests/test_m0_m4_integrated_harness.py tests/test_m3_adaptation.py tests/test_m4_closed_loop.py tests/test_operational_v1.py tests/test_operational_actions.py tests/test_operational_v1_api.py tests/test_m1_m2_integration.py tests/test_m2_stagec.py tests/test_deception.py tests/test_nft_lab.py tests/test_tc_lab.py tests/test_r3_stage_a.py tests/test_r3_watchdog.py --disable-warnings` | 87 passed |
| Resource warning gate | Focused command with `-W error::ResourceWarning` | PASS (no ResourceWarning error) |
| Historical full suite | `PYTHONPATH=src .venv/bin/pytest -q --disable-warnings` | 537 passed, 33 failed, 32,084 warnings (570 collected; final output `evidence/final-observability/test-logs/HN-AISS-M0-M4-final-hardening-20261204.txt`) |
| Stage-A evidence | Manifest `12848e0661e6b888ddc172de9bb79e82a37333627150aa1fbdcd5fe749c5e4e4` | PASS, prior sealed run |
| Stage-C evidence | Manifest `7cebe9ce7b3e55cea8610414ecc4c4296726a524a0017ea271be599de12d3236` | PASS, prior sealed run |
| Host baseline | `ip -j link`, `ip -j route`, `sudo -n nft -j list ruleset` (read-only) | Captured; no mutation |
| M3/M4 evidence | `docs/capstone/M3_M4_ROOTLESS_EVIDENCE_20261204.json` | Hash-verified |

The focused count includes the cross-component harness and three new runtime lifecycle/fault tests. Historical artifact failures are classified in `M0_M4_FAILURE_AND_REPAIR_LOG.md`; no failure was hidden, weakened, or marked expected merely to obtain a green run.
