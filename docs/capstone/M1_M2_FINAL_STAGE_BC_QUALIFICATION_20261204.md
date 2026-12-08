# M1/M2 final Stage-B and Stage-C qualification record

Date: 2026-12-04
Branch: `feat/issue16-operational-complete`
Reviewed implementation commit: `2756eb1302948b4527fd021100a3c748ddae3c15`

This record closes the action-layer portion of the owner-authorized M1
Stage-B experiment and the bounded M2 Stage-C qualification. It does not alter
the frozen B6-B2 result, detector thresholds, or any previous evidence
directory.

## M1 Stage-B — PASS, action layer only

Experiment evidence is sealed outside Git at
`/home/user/HN-AISS-M1-STAGE-B-20261204-a74kdq6w`. The top-level
authorization record binds commit `887a70472c8ad8d6355b9a6789a36009db4871a8`,
boot ID `ee997f7b-7b41-4e0d-b4cf-13f803168d90`, host namespace inode
`4026531833`, receiver inode `4026533200`, the three approved namespaces and
four veths, a 30-second maximum action TTL, and the explicit prohibitions on
physical interfaces, host firewall, VPN/WARP, Docker, DNS, default routes and
the production worker. The operator instruction is the authorization source;
no handwritten signature or unobserved value is invented.

| Action | Owned scope | Observed effect | Recovery |
|---|---|---|---|
| BLOCK | `hn-aiss-receiver`, `ha-r0`, `10.250.42.10 → 10.250.42.20`, IPv4 ICMP echo-request; table `hn_aiss_1131aae7f7934713aea33c65c5d69756` | 0% loss before, 100% loss during, 0% loss after | watchdog exit 0; `OBJECT_ABSENCE_VERIFIED`; exact table absent |
| RATE_LIMIT | `hn-aiss-receiver`, `ha-r0`, same endpoints; 16 kbit/s, preference `44176` | 0% loss baseline, 8% loss during the bounded flood; tc read-back recorded 1,000 packets and 638 drops/overlimits | watchdog exit 0; `OBJECT_ABSENCE_VERIFIED`; owned filter/qdisc absent |

The independent watchdog receipts are
`block-watchdog-receipt.json` and `rate-watchdog-receipt.json` in the sealed
directory. The post-cleanup namespace inventory is empty. The canonical host
links/addresses/routes/nftables digest is
`cc86fe69cf4e02d15cb87de5c473579e04d83783ab66f706e8fc667dce17e3ca` before,
after, and post-cleanup. The complete manifest verifies successfully with
SHA-256
`346c7f1ce539c203aa83d1df59da0070db6984e6b7779ae08720763d66a0ed1a`.

This is a real, namespace-local action-layer result. It is **not** genuine
detector-triggered containment: `detector-correlation.json` is
`NOT_OBSERVED`, no score was forced, and no production worker was active.
Controller-crash recovery was not claimed; the run qualifies independent
watchdog expiry and exact rollback only.

## M2 Stage-C — PASS, bounded namespace/deception action layer

Fresh evidence is sealed at
`/home/user/HN-AISS-M2-STAGE-C-20261204-puzzl7cv` with manifest SHA-256
`7cebe9ce7b3e55cea8610414ecc4c4296726a524a0017ea271be599de12d3236`.
The prior failed Stage-C attempt is preserved at
`/home/user/HN-AISS-M2-STAGE-C-20261204-0p0xip5k` and is explicitly
excluded from the passing evidence because its watchdog ownership check failed
closed before the repaired run.
The authorization binds commit `2756eb1302948b4527fd021100a3c748ddae3c15`,
host inode `4026531833`, gateway inode `4026533147`, the three namespaces and
four veths, private routes only, receiver `10.250.42.20`, listener ports
2222/2323/8080, original ports 22/23/80, a five-second action TTL and the
independent `nat_watchdog` process. The operator instruction is the approval
source; no signature or unobserved identity is invented.

DNAT was selected rather than REDIRECT because the services run in the
receiver namespace while packets enter the gateway on `ha-gs`. Three separate
owner-scoped prerouting tables translated source `10.250.42.10` traffic to
`10.250.42.20:{2222,2323,8080}`. All three direct listener probes and all
three translated probes returned the expected SSH/Telnet/HTTP banners.
Manual rollback made all original ports refuse connections. A second action
survived provider shutdown until its watchdog deadline; the target then
refused connections and the watchdog receipt was `OBJECT_ABSENCE_VERIFIED`.
The provider sealed seven `OBSERVED_INTERACTION` records with
`ground_truth=UNKNOWN` and an integrity-verified evidence manifest. Host
before/after digest was identical and all namespaces were absent after cleanup.

This is a bounded namespace/deception and DNAT action-layer qualification. It
does not claim malicious ground truth, detector effectiveness, detector-
triggered action, production enforcement, or public-network exposure.

## Gate decisions

| Gate | Decision |
|---|---|
| M1 action-layer BLOCK | PASS |
| M1 action-layer RATE_LIMIT | PASS |
| M1 watchdog expiry and owned rollback | PASS |
| M1 controller-crash recovery | NOT_VALIDATED |
| M1 genuine detector → policy → kernel action | NOT_VALIDATED |
| M1 detector effectiveness | NOT_VALIDATED |
| M2 rootless provider/evidence | PASS |
| M2 isolated listener | PASS_SCOPED |
| M2 real DNAT traffic effect | PASS_SCOPED |
| M2 rollback/recovery | PASS_SCOPED |
| Production worker / host enforcement | NOT AUTHORIZED |
| Canonical B6-B2 115-feature path | NO-GO (unchanged) |

The focused rootless/action regression passed **111 tests with 1 warning**.
The full repository suite passed **516 tests and retained 33 frozen
artifact/workload failures**; no governed artifact or test was altered.

No M3/M4 work is entered by this record.
