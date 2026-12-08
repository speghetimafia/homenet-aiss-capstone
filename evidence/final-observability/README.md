# Final observability evidence archive

This directory is the project-controlled durable location for the final
observability cleanup. Raw evidence is intentionally ignored by Git because it
contains host-specific namespace inodes, interface addresses, process IDs,
SQLite journals, and other operator-machine metadata. The raw files remain on
this laptop and are covered by `SHA256SUMS`.

Sources copied without modification:

- `benchmark/HN-AISS-BENCH-20261204-001` from `/tmp/HN-AISS-BENCH-20261204-001`
- `benchmark/HN-AISS-BENCH-20261204-002` from `/tmp/HN-AISS-BENCH-20261204-002`
- `test-logs/` from `/tmp/HN-AISS-full-suite-20261204.txt`,
  `/tmp/HN-AISS-full-suite-torch-20261204.txt`, and
  `/tmp/HN-AISS-full-suite-sklearn190-20261204.txt`, plus the final cleanup
  rerun `/tmp/HN-AISS-full-suite-sklearn190-cleanup-20261204.txt` and the
  exact committed-code rerun `/tmp/HN-AISS-full-suite-sklearn190-final-20261204.txt`,
  and the M0–M4 acceptance reruns `/tmp/hnaiss-m0-m4-full-suite.txt` and
  `/tmp/hnaiss-m0-m4-final-hardening-suite.txt`
- `stage-a/HN-AISS-R3-STAGE-A-20261204-tBZ5bY` from
  `/home/user/HN-AISS-R3-STAGE-A-20261204-tBZ5bY`
- `stage-b/ISSUE16-BLOCK-003-N9bHfv` from `/tmp/homenet-aiss-stageb-N9bHfv`
- `stage-b/ISSUE16-BLOCK-WATCH-001-Ewe8Pu` from `/tmp/homenet-aiss-stageb-block-watch-Ewe8Pu`
- `stage-b/ISSUE16-PREFLIGHT-FAIL-pJGdnd` from `/tmp/homenet-aiss-stageb-pJGdnd`
- `stage-b/ISSUE16-TC-WATCH-FAIL-NPiQ7q` from `/tmp/homenet-aiss-stageb-tc-NPiQ7q`
- `stage-b/ISSUE16-TC-001-copYGL` from `/tmp/homenet-aiss-stageb-tc-copYGL`
- `test-logs/HN-AISS-S8-bridge-final-20261204.txt` from the exact final
  checkout regression (`578 collected, 545 passed, 33 governed failures`)
- `m5/HN-AISS-M5-20261204-001` from the current rootless M5 measurement run
  (75 raw rows, five repetitions, three load levels; manifest SHA-256
  `53947268f369340112fa8cb6438001393774d2e0d696bd5f6a0b6da95c6287de`)
- `test-logs/HN-AISS-M5-full-suite-20261204.txt` from the exact post-M5
  checkout full suite (`581 collected, 548 passed, 33 governed failures`)

The Stage-A source directory is root-owned and one file,
`R3-STAGE-A-20261204-tBZ5bY.json`, is not readable by the ordinary user. It
was not altered or guessed; the preservation gap is recorded in `SHA256SUMS`
and requires an operator with existing read authority to close. All other
Stage-A files were copied and hashed.

This archive is preservation-only. It does not authorize rerunning capture,
namespace creation, firewall actions, or model evaluation.

The M5 live closeout read-only preflight is preserved outside Git at
`/home/user/HN-AISS-M5-LIVE-PREFLIGHT-20261204-c55e8bfb/` with manifest
SHA-256 `7557a53462071bd545b407cb1e6fd4b1176047f1a4cb34e47ab1a6062ae01771`.
It records equal before/after semantic host baselines and an empty approved
namespace inventory. It is not an authorization or live qualification result.
