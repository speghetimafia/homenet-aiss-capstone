# Experiment matrix

| ID | Purpose | Source/workload | Result | Evidence |
|---|---|---|---|---|
| R3-STAGE-A corrective | B5 source qualification | Disposable source→gateway→receiver, ICMP | PASS for bounded passive source | `/home/user/HN-AISS-R3-STAGE-A-20261204-tBZ5bY` |
| ISSUE16-BLOCK-003 | Receiver nftables BLOCK | Disposable ICMP | PASS, 3/3→0/3→3/3 | `/tmp/homenet-aiss-stageb-N9bHfv` |
| ISSUE16-TC-001 | Receiver tc RATE_LIMIT | 100-packet ICMP | PASS, 100/100→15/100→100/100 | `/tmp/homenet-aiss-stageb-tc-copYGL` |
| ISSUE16-BLOCK-WATCH-001 | Controller-death BLOCK recovery | SIGKILL + independent watchdog | Recovery PASS; during interval INCONCLUSIVE (1/3) | `/tmp/homenet-aiss-stageb-block-watch-Ewe8Pu` |
| P0-ROOTLESS-001 | Service/model/API lifecycle | Operational replay, sealed model | PASS | Focused test suite and smoke logs |
| HN-AISS-BENCH-20261204-002 | Telemetry overhead | Synthetic bounded metadata, rootless | Measured; performance-only | `/tmp/HN-AISS-BENCH-20261204-002` |
| FULL-SUITE-BASELINE-20261204 | Historical regression classification | CPU-only Torch, installed scikit-learn 1.9.1 | 475 passed / 41 failed (36/5 split) | `manifests/HN-AISS-full-suite-torch-20261204.txt` |
| FULL-SUITE-COMPAT-20261204 | Historical regression compatibility rerun | CPU-only Torch, scikit-learn 1.9.0 | 483 passed / 33 failed before cleanup; intermediate rerun 485/33; committed-code rerun 486/33; remaining failures are frozen inputs | `manifests/HN-AISS-full-suite-sklearn190-final-20261204.txt` |
| M0-M4-BACKEND-20261204 | Final active backend integration and recovery | Rootless x86_64, compatible Python 3.14, synthetic fixtures plus prior sealed Stage-A/B/C evidence | Focused 86 passed; exact full tree 536 passed / 33 governed failures | `docs/capstone/M0_M4_FINAL_BACKEND_INTEGRATION_ACCEPTANCE.md`; `evidence/final-observability/test-logs/HN-AISS-M0-M4-final-20261204.txt` |
| HN-AISS-S8-ACTION-20261204-ecc16223 | Authenticated S8 bridge action layer | Disposable source→gateway→receiver, exact ICMP BLOCK | PASS_SCOPED: 3/3 → 0/3 → 3/3; independent rollback and host equality | `/home/user/HN-AISS-S8-ACTION-20261204-ecc16223`; manifest `690df3162d13a869b860da875476bf2691be23458eaf70e4aaa9c73fa50b5f85` |

No new privileged experiment was run in this increment. Existing evidence is
not overwritten.

