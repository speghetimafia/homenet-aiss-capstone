# M5 research and evidence traceability

| Item | Identity | Boundary |
|---|---|---|
| Source commit | `17f09f3d9bf1481fba8ea1b5698db5cf1345b450` | Current bridge-enabled branch |
| M5 raw run | `/home/user/HN-AISS-M5-20261204-001` | Rootless synthetic/loopback only |
| M5 raw manifest | SHA-256 recorded in the run `SHA256SUMS` | Includes environment, samples, stdout and command |
| Model | `LIVE_OPERATIONAL_V1_IF_001`, SHA `0fb0e241…` | Separate 18-feature engineering artifact |
| Historical benchmark | `HN-AISS-BENCH-20261204-002` | Preserved, not pooled |
| Stage-A source | `HN-AISS-R3-STAGE-A-20261204-tBZ5bY` | Prior bounded passive source qualification |
| S8 bridge | `HN-AISS-S8-ACTION-20261204-ecc16223` | Prior separately authorized action-layer qualification |
| M5-L1 live source | `HN-AISS-M5-L1-20261204-a473beb` | 15 bounded passive sessions; aggregate manifest `590258a843eb6101c72838ceb0d5a68353829d5545b4af09521121c66df8afcf`; resource telemetry partial |
| Frozen research | RQ1/RQ2/RQ4 records and B6-B2 NO-GO | Not reopened or retuned |

M5 numerical claims are derived only from `samples.jsonl` by
`docs/capstone/m5/scripts/analyze_m5.py`. No raw benchmark data, PCAP, model
artifact or host-specific namespace state is committed to Git.
