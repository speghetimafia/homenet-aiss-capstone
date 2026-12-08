# M2 deception acceptance — Stage-C qualification

Date: 2026-12-04. Branch: `feat/issue16-operational-complete`. Reviewed
implementation commit: `2756eb1302948b4527fd021100a3c748ddae3c15`.

## Independent gate

**Decision: `QUALIFIED_IN_ISOLATED_LAB` for the bounded namespace/deception
and DNAT action layer; no detector or public-network claim follows.**

| Capability | Status | Evidence / limitation |
|---|---|---|
| Replaceable provider interface | `IMPLEMENTED`, `TESTED_ROOTLESS` | `DeceptionProvider` and `LoopbackDeceptionProvider` |
| SSH-like/Telnet-like bounded listeners | `IMPLEMENTED`, `TESTED_ROOTLESS` | Loopback banner-only handlers; no command execution |
| HTTP smart-device emulator | `IMPLEMENTED`, `TESTED_ROOTLESS` | Fixed loopback HTTP response |
| Session and interaction identity | `IMPLEMENTED`, `TESTED_ROOTLESS` | Session IDs, timestamps, source identity, payload digest |
| Evidence durability/integrity | `IMPLEMENTED`, `TESTED_ROOTLESS` | Append-only JSONL, idempotency, SHA-256 sealing and restart test |
| Ground-truth discipline | `IMPLEMENTED` | Default `UNKNOWN`; ambiguous interactions require a reason |
| Isolation proof in a disposable namespace | `PASS_SCOPED` | Fresh three-namespace identity seal, no default routes, host digest unchanged |
| Namespace-local SSH/Telnet/HTTP listener | `PASS_SCOPED` | Receiver `10.250.42.20`, ports 2222/2323/8080; 7 observed interactions |
| Real DNAT | `PASS_SCOPED` | Gateway `ha-gs` prerouting, source/destination/port allowlists, three owned tables |
| Protected-network / public egress boundary | `PASS_SCOPED` | Only private lab routes; no public/default route or host mutation |
| TTL/watchdog/rollback | `PASS_SCOPED` | Manual rollback and independent expiry receipt verified exact table absence |

Honeypot interactions are evidence, not automatic malicious labels, and are
not used for trusted-benign detector retraining. The loopback provider is a
rootless engineering rehearsal and must not be described as an isolated
honeypot qualification.

The final Stage-C qualification is sealed at
`/home/user/HN-AISS-M2-STAGE-C-20261204-puzzl7cv`; its manifest SHA-256 is
`7cebe9ce7b3e55cea8610414ecc4c4296726a524a0017ea271be599de12d3236`.
The earlier failed attempt remains preserved unchanged at
`/home/user/HN-AISS-M2-STAGE-C-20261204-0p0xip5k`; it is excluded from
acceptance because its first watchdog run reported ambiguous ownership and its
client/protocol matrix was incomplete. Its host restoration digest still
matched and its disposable namespaces were removed.
The namespace provider and DNAT executor are separately gated; the ordinary
provider still rejects non-loopback binding and the default gateway remains
dry-run. See
[`M1_M2_FINAL_STAGE_BC_QUALIFICATION_20261204.md`](M1_M2_FINAL_STAGE_BC_QUALIFICATION_20261204.md).

## Gap-closure update

Provider startup cleanup, bounded session/payload configuration, stop deadline
reporting, evidence tamper detection and explicit approved redirect CIDRs are
now covered by rootless tests. The isolated result uses DNAT (not REDIRECT)
because the listener is in the receiver namespace; the selected hook and
return path are sealed in the Stage-C evidence. Detector-triggered action,
attack ground truth and public-network exposure remain out of scope.
