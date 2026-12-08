# M5 raw evidence index

| Experiment | Location | Manifest SHA-256 | Contents |
|---|---|---|---|
| `HN-AISS-M5-20261204-001` | `/home/user/HN-AISS-M5-20261204-001` | `53947268f369340112fa8cb6438001393774d2e0d696bd5f6a0b6da95c6287de` | Environment, raw JSONL/CSV samples, derived-run command, stdout, scope and SHA-256 manifest |
| `HN-AISS-M5-L1-20261204-a473beb` (low) | `/home/user/HN-AISS-M5-L1-20261204-a473beb-cleanlow-230107` | `a10b15e1ad0a6ed1ffa55408c7c955cdbd5b806ae1c6e4999439a5fbff7592fc` | Five bounded passive-capture sessions, watchdog receipt, per-session B5 events, SQLite/runtime records and host snapshots |
| `HN-AISS-M5-L1-20261204-a473beb` (medium) | `/home/user/HN-AISS-M5-L1-20261204-a473beb-cleanmedium-230603` | `9ad62347fb9bd126b7c97bd7cc6e8f2cd0da39c78843590e79b6776c5f01ddc4` | Five bounded passive-capture sessions, watchdog receipt, per-session B5 events, SQLite/runtime records and host snapshots |
| `HN-AISS-M5-L1-20261204-a473beb` (high) | `/home/user/HN-AISS-M5-L1-20261204-a473beb-cleanhigh-230633` | `8af47e4070af2883979bc0445db3666bd58baefa4932dbc131d1cbe10c8ca4c1` | Five bounded passive-capture sessions, watchdog receipt, per-session B5 events, SQLite/runtime records and host snapshots |
| `HN-AISS-M5-L1-20261204-a473beb` (aggregate) | `/home/user/HN-AISS-M5-L1-20261204-a473beb-final-aggregate-230730` | `590258a843eb6101c72838ceb0d5a68353829d5545b4af09521121c66df8afcf` | Aggregate summary plus per-level host-restoration records and manifest |
| `HN-AISS-M5-L2-20261205-81d02789` | `/home/user/HN-AISS-M5-L2-20261205-81d02789` | `cdfeb1e7e46fc6e2258bd40787c3f2e6a8b8bd196d183f8535448b9d26d13201` | Fresh authenticated S8 BLOCK, traffic suppression, rollback, worker state and host snapshots |
| `HN-AISS-M5-L3-20261205-9895bc27` | `/home/user/HN-AISS-M5-L3-20261205-9895bc27` | `7ba09cd1544fb3379a25b0dea1c7adce1dd27c68a3385a4156bed5813b32ad72` | Fresh tc RATE_LIMIT object/read-back and counters; kernel effect inconclusive (`not_in_hw`) |
| `HN-AISS-M5-L4-20261205-e5ea82c5` | `/home/user/HN-AISS-M5-L4-20261205-e5ea82c5` | `d1a53eb35ececdf5575cc1c982cb09d5a56cc7621df51dfdd84403159ae22285` | Fresh DNAT/deception SSH/Telnet/HTTP interactions, owner receipts, rollback and host snapshots |
| `HN-AISS-M5-L5-20261205-178575a0` | `/home/user/HN-AISS-M5-L5-20261205-178575a0` | `9a6af1b07d5dcd8165c950098f81f42601b98a9a4b38ebccfe4ecb10fa6765a8` | Fresh controller SIGKILL, surviving worker, expiry cleanup, connectivity recovery and host snapshots |

The directory is intentionally outside Git because it contains host/runtime
metadata. Reproduce the manifest with:

```bash
(cd /home/user/HN-AISS-M5-20261204-001 && sha256sum -c SHA256SUMS)
```

Derived CSV tables and SVG figures are tracked under `docs/capstone/m5/derived/`
and are generated only from the sealed raw samples.

The L2–L5 records and exact gate decisions are summarized in
`M5_LIVE_EXECUTION_RECORD_20261205.md`.
