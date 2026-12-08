# M0–M4 live-integration evidence ledger

This ledger keeps actual observations separate from rootless fixtures and
action-layer qualifications.

| Scenario | Evidence | Result | Boundary |
|---|---|---|---|
| Stage-A passive ICMP | `R3-STAGE-A-20261204-gzlkqklc` at `/home/user/HN-AISS-M1-M2-STAGE-A-20261204-gzlkqklc` | PASS, 5/5 observed, zero kernel/application drops | Passive source only; no detector efficacy |
| Stage-B BLOCK | `/home/user/HN-AISS-M1-STAGE-B-20261204-a74kdq6w` | PASS, 0%→100%→0% loss | `ACTION_LAYER_ONLY`; controller-death interval inconclusive |
| Stage-B RATE_LIMIT | Same Stage-B evidence | PASS, bounded effect and rollback | `ACTION_LAYER_ONLY` |
| Stage-C DNAT/deception | `/home/user/HN-AISS-M2-STAGE-C-20261204-puzzl7cv` | PASS_SCOPED, translated TCP sessions and rollback | No public exposure; ground truth UNKNOWN |
| M0–M4 rootless harness | `tests/test_m0_m4_integrated_harness.py` | PASS, 87-test focused gate | Simulated action; no kernel effect |
| Genuine detector-triggered kernel action | `/home/user/HN-AISS-S8-BRIDGE-20261204-fb6e095c` + action request evidence | NOT_VALIDATED | Genuine score selected MONITOR; action-layer request was separately authorized and explicitly not detector-triggered |

## Final S8 bridge action-layer qualification (2026-12-04)

`HN-AISS-S8-ACTION-20261204-ecc16223` at commit
`48109b79b22865c4a3ea4d277618313cef8b5890` is the final disposable bridge
run. The authenticated worker installed the exact owner-scoped receiver ICMP
BLOCK, source connectivity changed from 3/3 replies to 0/3, the independent
action watchdog removed the owned objects and returned `ACTION_ROLLED_BACK`,
and 3/3 replies returned. The namespace watchdog then cleaned all claimed
resources; the post-run host digest matched the pre-run digest. Its immutable
manifest is SHA-256
`690df3162d13a869b860da875476bf2691be23458eaf70e4aaa9c73fa50b5f85`.

This evidence proves the supervised, opt-in action layer in the reviewed
disposable namespace. It does not prove detector-triggered containment: the
genuine operational score was below its frozen threshold and policy selected
`MONITOR`.

The Stage-A manifest is `12848e0661e6b888ddc172de9bb79e82a37333627150aa1fbdcd5fe749c5e4e4`.
The Stage-C manifest is `7cebe9ce7b3e55cea8610414ecc4c4296726a524a0017ea271be599de12d3236`.
The current full-suite log is SHA-256 indexed in
`evidence/final-observability/SHA256SUMS`. No new privileged experiment was
run for this closeout because a fresh action-specific authorization package
was not created and prior scoped evidence already exists.
