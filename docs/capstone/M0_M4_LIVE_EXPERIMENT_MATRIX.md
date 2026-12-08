# M0–M4 live experiment matrix

| Scenario | Source/evidence | Result | Reason / boundary |
|---|---|---|---|
| A: real packet → model → decision | Stage-A `R3-STAGE-A-20261204-gzlkqklc`; operational path rootless tests | PASS, scoped | Real passive packets and engineering IF proposal; no enforcement |
| B: detector-triggered BLOCK/RATE_LIMIT | No qualifying trace | BLOCKED | No authorized operational-to-S8 worker bridge; no score forcing |
| C: controller-crash BLOCK recovery | Prior Stage-B watchdog evidence | INCONCLUSIVE | Prior 1/3 interval; no silent promotion |
| D: M2 DNAT/deception | `HN-AISS-M2-STAGE-C-20261204-puzzl7cv` | PASS_SCOPED | Prior sealed namespace action-layer qualification |
| E: M3 UNKNOWN evidence | Rootless M3/M4 tests | PASS | UNKNOWN ground truth cannot promote adaptation |
| F: combined failure/recovery | Rootless harness and prior scoped watchdog tests | PASS, rootless/scoped | No claim of genuine autonomous containment |
| G: authenticated S8 bridge action layer | `HN-AISS-S8-ACTION-20261204-ecc16223` | PASS_SCOPED, 3/3 → 0/3 → 3/3; apply, independent rollback, namespace cleanup and host equality | Independently authorized action-layer request; genuine detector remained MONITOR |

The Stage-A manifest is
`12848e0661e6b888ddc172de9bb79e82a37333627150aa1fbdcd5fe749c5e4e4`; the
Stage-C manifest is
`7cebe9ce7b3e55cea8610414ecc4c4296726a524a0017ea271be599de12d3236`.
No new namespace, nftables, tc, capture or deception mutation was run for this
matrix.
