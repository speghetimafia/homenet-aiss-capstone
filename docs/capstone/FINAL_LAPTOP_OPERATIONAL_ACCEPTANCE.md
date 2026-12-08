# Final laptop operational acceptance

Date: 2026-12-04 (Asia/Calcutta)

This closes the Issue #16 Linux x86_64 laptop increment. It does not qualify
the canonical B6-B2 packet-to-115-feature path, deploy to Jetson, or authorize
production enforcement.

## Gate matrix

| Gate | Result | Evidence / limitation |
|---|---|---|
| Stage-A live source | PASS (prior accepted result) | Preserved R3 Stage-A corrective evidence |
| Detector provenance | PASS (engineering boundary) | `LIVE_OPERATIONAL_V1_IF_MODEL_2026-12-04`; explicitly `NOT_N_BAIOT_REPRODUCTION` |
| Detector effectiveness | NOT VALIDATED | No independently sealed benign/held-out operational dataset; available model uses `R3_STAGE_A_CONTROLLED_BASELINE` |
| Policy integration | PASS (rootless) | `LIVE_OPERATIONAL_V1_POLICY_001`; genuine scores map to MONITOR or proposal only |
| nftables BLOCK | PASS (scoped disposable lab) | `/tmp/homenet-aiss-stageb-N9bHfv`; 3/3 → 0/3 → 3/3 and owned-table absence verified |
| tc RATE_LIMIT | PASS (scoped disposable lab) | `/tmp/homenet-aiss-stageb-tc-copYGL`; 100/100 → 15/100 → 100/100, 85 kernel drops, qdisc/filter absence verified |
| Independent watchdog | PASS for tc lease; PASS for BLOCK recovery mechanics | Separate tc watchdog survived controller SIGKILL. Fresh BLOCK evidence `/tmp/homenet-aiss-stageb-block-watch-Ewe8Pu` (SHA256SUMS `e54538f85b455fa997106ccc11630e7914fb9385710b80e6c6b1bd5e1021e209`) also survived controller SIGKILL, expired/removed the owned nftables objects, and recorded `OBJECT_ABSENCE_VERIFIED`; no persistent systemd unit is installed. |
| BLOCK watchdog containment interval | INCONCLUSIVE | During the fresh controller-death run, the receiver probe observed 1/3 replies before cleanup. The watchdog/journal recovery gate passed, but this interval is not a clean 0/3 containment sample; the independent static BLOCK qualification remains the 3/3 → 0/3 → 3/3 result above. |
| Real detector-triggered containment | NOT VALIDATED | No valid effectiveness dataset and no forced scores/actions allowed |
| API and CLI | PASS (read-only/non-enforcing) | `doctor`, `lab status`, `actions`, `logs`; operational endpoints read-only |
| Installation/startup | PASS for source checkout | CLI and focused runtime tests pass; Torch-dependent historical suites need trusted Torch |
| Host-network safety | PASS | Host links/routes/rules exact; nftables structurally exact; namespaces absent after cleanup |
| Production enforcement | NOT AUTHORIZED | Production worker inactive by default |
| Canonical B6-B2 | NO-GO | Frozen research decision preserved |

## tc qualification summary

The approved receiver ingress hook was verified with the exact argv arrays from
`rate_limit_commands()`: a 16 kbit/s flower/police rule matching only
`10.250.42.10 → 10.250.42.20` on `ha-r0`. A bounded 100-packet, 1228-byte
ICMP workload measured approximately 899.6 kbit/s at baseline, 134.8 kbit/s
with 85 kernel drops during policing, and 897.2 kbit/s after expiry. The
independent watchdog removed the owned filter and ingress qdisc after the
12-second absolute lease. The intent-writing controller was SIGKILLed after
the journal reached `ACTIVE`; the watchdog exited cleanly and the journal
ended `OBJECT_ABSENCE_VERIFIED`.

Immutable evidence: `/tmp/homenet-aiss-stageb-tc-copYGL`.
`SHA256SUMS` digest: `3212169ce3c61529132806303a7cfcda5d4c261db0fa10814d54d6310f89d0b6`.

## Remaining blockers

1. Detector effectiveness claims await a separately sealed benign, suspicious
   and held-out operational dataset.
2. Genuine detector-triggered containment remains unvalidated and must not be
   forced by changing thresholds or injecting scores.
3. The fresh BLOCK controller-death run proves watchdog/journal recovery and
   owned-object absence, but its short during probe was partial (1/3 replies).
   It must not be presented as a clean containment-interval result. The prior
   static BLOCK qualification remains the authoritative 3/3 → 0/3 → 3/3
   traffic-effect result.
4. Full historical Torch-dependent tests require trusted Torch and model
   artifacts; no research artifacts were changed.
