# HomeNet-AiSS — Active capstone status checkpoint

**Date:** 2026-12-01
**Overall (latest checkpoint 2026-12-02):** OFFLINE ENGINEERING ACCEPTED; S1–S4 ACCEPTED within scoped x86 testbed limits; S5 READ-ONLY REVIEW NO-GO for canonical live model inference; S9 panel-hardening pending
**Scope:** Operator-run verification, not scientific experimentation or Jetson hardware testing.
**Source:** [S1 inspection log](inspection/S1_HOST_INSPECTION_2026-12-01.md), [S2 design proposal](inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md), [November dry-run acceptance](FINAL_CAPSTONE_READINESS.md), [November test evidence](TEST_EVIDENCE.md).

## Gate summary

| Gate | State | Grounded evidence or limitation |
|---|---|---|
| S0 laptop-only scope | COMPLETE | Jetson removed from active execution by project owner; original proposal limitations retained |
| `DRY_RUN_CORE_ACCEPTED` | ACCEPTED (prior release) | 281 isolated regression tests, 83 final targeted tests, 15 browser screenshots and wheel checks in documented 2026-11-29 engineering sprint |
| `LAPTOP_S1_PREFLIGHT_ACCEPTED` | **ACCEPTED 2026-12-01** | S1 inspections 1–12: x86 host/routing, tooling, packages, resources, six frozen hashes, benign IF/AE scores, localhost/SQLite trace and six stages, same-event recovery after process restart, final clean shutdown listener and integrity checks |
| S2 isolated network build | **ACCEPTED — QUALIFIED ENGINEERING SCOPE** | R2-A/B1/B2, R2-C0/C1, R2-D1/D2, R2-E1, R2-E2/E3/E4 documented: bounded owned packet delivery, structural no-uplink evidence, exact cleanup, stable host IPv4/routing; physical-NIC leakage not directly measured |
| `CONTROLLED_LAPTOP_LAB_ACCEPTED` | **ACCEPTED — SCOPE LIMITED** | Owned x86 netns/veth/bridge build/activation/traffic/deactivation/teardown verified; extra USB `ipheth` classified; no physical NIC packet trace; repeatable rebuild planned for S3-A |
| `PASSIVE_CAPTURE_ACCEPTED` | **ACCEPTED — BOUNDED OWNED ICMP CAPTURE / SESSION LIFECYCLE** | S3-B2 on patched B5: 12/12 ICMP packet observations, 6 each direction, final unique SESSION_STOP with non-null UTC, 0 parser/queue errors; rootless tests reported 52 passed; fix merged PR #1 |
| `PCAP_REPLAY_VERIFIED` (new lab) | **ACCEPTED — BOUNDED 12-PACKET METADATA PARITY** | Original S3-B PCAP replayed twice byte-identically; recovered S4-R1 compared all 12 matching same-run B5 observations in order and verified original evidence hashes unchanged; no model inference |
| `B6_B2_LIVE_INFERENCE_ACCEPTED` | **NOT AUTHORIZED — S5 READ-ONLY NO-GO** | Pinned netStat emits 100 vs frozen 115, original 2018 extractor/2D std-vs-var/radius unresolved; B6-A narrative 70/35/10 vs JSON matrix 90/15/10 discrepancy; no independent packet→115 oracle or device mapping |
| `LIVE_PIPELINE_ACCEPTED` | NOT ACCEPTED | Packet->canonical feature->frozen ML live integration not validated |
| `ANOMALY_INFERENCE_DEMO_ACCEPTED` | NOT AUTHORIZED | Synthetic OOD research protocol remains unapproved; no attack demonstration claimed |
| `NETWORK_ENFORCEMENT_ACCEPTED` | NOT AUTHORIZED | Receipts remain simulated; no rules applied |
| RQ1/RQ2/RQ4/RQ3 | UNCHANGED | Previously frozen scientific outcomes preserved; RQ3 deferred |

## S1 observed results (operator-supplied)

- Archcraft Linux kernel 7.3.6-arch1-1 x86_64, UID 1000, project Python 3.14.10, scikit-learn 1.9.0, PyTorch 2.13.0, 6.0 GiB available RAM and 87 GiB available disk as observed during S1.
- `wlan0` primary physical uplink, `CloudflareWARP` policy route table 65743 for inspected unmarked IPv4/IPv6, marked IPv4 lookup selects WLAN; host `net.ipv4.ip_forward=1` and `net.ipv6.conf.all.forwarding=0` in inspected settings. Existing `docker0`/`virbr0` remain untouched.
- Six requested Track A / fixture SHA-256 checks passed (operator terminal output), pinned fixture/model loader and SQLite preflight passed.
- Genuine approved Danmini seed-42 row0 scores: IF `0.33959266259557414` vs threshold around `0.682872`; AE `0.00039314129389822483` vs threshold around `0.285892`, both NORMAL; `CTX_LOW`, R=0, P0/P1/P2=MONITOR.
- Original persisted engineering event `HN-AISS-DEMO-20261201101332-ed6d11d6`, one event with six stages and a `SIMULATED` action receipt. Verified GET-only after app restart, without a new POST.
- S1 local evidence: `/tmp/homenet-aiss-s1-Qszugt/` — **ephemeral, not archived in Git**. Important hashes:
  - Inspection9 `e38e674f1aceda7c0b36cdb324d3bb01e001d944190bf058c7e583a258131c68`
  - Inspection11B `ea4b098412e53a8fa0050e5959d356f77e14c1d2edfaeca5a0ac0b800dc08477`
- Final listener check after stop had no TCP listener on port 8765; local Git `main` at `c1b7e7946edbace20c99705935edbeec8de37486`; same 16 protected modified manuscript-related **paths** observed (their full contents not rehashed). Do not force-update/reset local Git.
- The S1 roadmap's policy-simulation-ID subcondition is explicitly inherited from the previously `DRY_RUN_CORE_ACCEPTED` hypothetical-policy persistence/idempotency tests, not rerun locally in S1. No new local simulation ID is claimed.

## Next action

**S2 inspections 1–2 PASSED (read-only). R2-A three empty named namespaces CREATED AND VERIFIED; `R2_A_NAMESPACE_CREATION_ACCEPTED`. R2-B1 CREATED/VERIFIED — ACCEPTED; R2-B2 NOT AUTHORIZED.** No host bridge members/veth devices reported, candidate lab prefix `10.250.42.0/24` has zero overlaps in host main IPv4 routes, and `net:[4026531833]` was the operator shell's netns inode. A staged R2-A namespace-only creation → R2-B internal veth/bridge → R2-C isolation proof → R2-D bounded traffic → R2-E cleanup plan is proposed in the [S2 design log](inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md), but **no privileged stage is approved or executed**. Next: operator review of the staged scope and explicit authorization before any R2-A actions. It is **not** permission for sudo, namespace creation, interface manipulation, traffic generation, packet capture, firewall modifications, synthetic OOD scoring or B6-B2.

Scientific acceptance remains entirely separate. A failed experiment remains evidence; no thresholds, trained model artifacts, research results or manuscript claims were altered during S1.


**Next operator step (2026-12-01):** R2-C0, a read-only review of sysfs veth peer indices, namespace addresses/routes, bridge ports, processes, and host lab-object absence. See [S2 inspection log](inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). No activation or traffic permitted yet.


**R2-C0 checkpoint (2026-12-01):** Operator's GET-only-equivalent, read-only networking inspection passed cross-namespace `ifindex/iflink` peer identity, empty namespace IPv4/IPv6 addresses/routes/PIDs, two observer bridge members, and no named host lab interface. No packet testing occurred. **Next: obtain explicit operator approval for R2-B2 lab-only IP configuration and link activation.** See [S2 inspection log](inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md).


**R2-B2 observed checkpoint (2026-12-01):** Operator R2-B2 activation PASS; no intentional traffic. IPv6 link-local automatically present; bridge `br-ha0` and `ha-o0` share a link-local address due to matching MAC. R2-C1 no-packet FIB route/isolation audit is next. [S2 log](inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md).


**R2-C1 checkpoint (2026-12-01):** Operator's active-state **read-only** static audit PASSED. Sender→receiver and receiver→sender FIBs resolve to `ha-s0`/`ha-r0`; sample external IPv4 and IPv6 lookups reject in all 3 namespaces, no default routes or custom lab policy rules, bridge ports only `ha-o0`/`ha-o1`, no host-visible named lab endpoint. This is not actual packet test evidence. **R2-D1 (bounded IPv4 ICMP only) awaits separate operator approval.** See [S2 inspection log](inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md).


**R2-D1 checkpoint (2026-12-01):** Three owned ICMP echoes each direction succeeded with 0% loss and mean RTTs of 0.061 ms (sender→receiver) and 0.046 ms (reverse), with +7/+7 RX/TX counter changes on all four virtual Ethernet endpoints; no host link/main-route/policy changes in the script snapshot. This is a controlled-lab connectivity measurement, not a detection/IDS performance result or proof of physical NIC non-leakage. **Next R2-D2: read-only no-uplink topology/FDB/neighbor inspection; preserve the lab until teardown is explicitly planned.** See [S2 inspection log](inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md).


**R2-D2 checkpoint (2026-12-01):** Operator read-only structural inspection PASS: host has no lab veth/bridge ports; intended veth peers validated; observer learned sender/receiver MACs on their respective two ports; ARP peers correct but STALE; no lab default routes. Host FIB for `10.250.42.x` would select WLAN default **without connecting to actual lab** — never test from host. Zero physical-NIC leakage not independently captured. Next proposal R2-E1 deactivate lab interfaces only (requires approval), then exact-name teardown with independent host restoration evidence. See [S2 inspection log](inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md).


**R2-E1 observed checkpoint (2026-12-01):** Operator's approved shutdown deactivated exactly five lab links, retained all three namespaces and lab L2 objects, two IPv4 endpoint addresses passed the assertion checks, loopbacks remain UP, observer ports became disabled, host snapshot unchanged. **`R2_E1_LAB_DEACTIVATION_ACCEPTED`.** Next: seek explicit R2-E2 authorization for exact-name veth/bridge/netns deletion and post-cleanup preservation checks. No deletion authorized yet. See [S2 inspection log](inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md).


**R2-E2 observed checkpoint (2026-12-02):** Exact inode-checked teardown deleted both veth pairs, observer bridge, and all three named lab namespaces. Post-delete absence checks passed. Script stopped at raw `ip -o -4 addr show` equality; dynamic `valid_lft`/`preferred_lft` text may explain the mismatch but is not confirmed, and host route/policy/forwarding assertions did not run. **Verdict: `R2_E2_CLEANUP_PARTIAL`, not FAIL of deletion.** Next R2-E3 read-only address/prefix and host network audit. Never rerun deletion. See [S2 inspection log](inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md).


**R2-E3 checkpoint (2026-12-02):** All three owned netns and lab interfaces absent. Original five host IPv4 interface/prefix pairs remained identical; full address text drifted over 2 seconds despite stable pairs, consistent with lifetime fields (original mismatch diff unavailable). Host routes/WARP rules/forwarding consistent with S1. A new DOWN/NO-CARRIER, unnumbered `enp6s0f3u1c4i2` appeared compared with earlier host snapshots; origin unknown. R2-E4 read-only udev/sysfs classification and S3 capture preflight next; no host mutation. See [S2 inspection log](inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md).


**R2-E4 / S2 closure (2026-12-02):** New host link `enp6s0f3u1c4i2` independently classified by udev/sysfs as USB `ipheth`, Apple VID/PID `05ac:12a8`, DOWN/no address/no route; exact appearance time unverified. No HomeNet-AiSS namespace/veth/bridge remnants. `CONTROLLED_LAPTOP_LAB_ACCEPTED` **only for structural, bounded x86 engineering testbed** with explicit zero-leakage measurement limitation; not a scientific research finding. **S3-A rebuild** next, one-shot bounded operator-run command in [S2/S3 log](inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). No actual capture done yet.


**S3-A observed checkpoint (2026-12-02):** Second clean reconstruction of three named namespaces, two direct cross-namespace veth pairs and one observer bridge passed with new namespace inodes `4026532844`, `4026533149`, `4026533202`. Peer identities, owned IPv4 addresses, active links, no sampled external routes and stable host network inventories verified. **`S3_A_LAB_REBUILD_ACCEPTED`** for construction/static evidence only; S3-B capture and S4 replay not yet executed. See [S2/S3 inspection log](inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md).


**S3-B incident (2026-12-02):** B5 observer capture produced 12 `PACKET_OBSERVED` entries (6/6 ICMP directions), 2 `DEVICE_OBSERVED` and 10 `DEVICE_UPDATED`, but no `SESSION_STOP`; command halted before PCAP parsing and hashes. `LiveSniffer.stop` has a potential timer/main shutdown race. Preserve original local evidence; next read-only forensic file inspection and bounded Codex/GSD lifecycle fix. `PASSIVE_CAPTURE_ACCEPTED` not accepted. See [S3-B incident log](inspection/S3B_B5_SESSION_FINALIZATION_2026-12-02.md).


**S3-B forensic closure (2026-12-02):** Original 12-packet PCAP and 12-packet B5 JSONL observed with 6/6 ICMP directions; raw SHA-256s recorded in [incident report](inspection/S3B_B5_SESSION_FINALIZATION_2026-12-02.md). TCPDUMP reports 0 kernel drops; B5 console 0 parse or ingestion queue drops. `Stop UTC: None`, no `SESSION_STOP` conclusively establish missing finalization despite process exit 0. Fix B5 concurrent stop lifecycle with deterministic rootless tests before new capture; S4 independent replay may use immutable existing PCAP, without changing previous failed-run evidence. Full capture gate remains PARTIAL.


**B5 repair milestone (2026-12-02):** Verified remote fix/b5-capture-lifecycle branch at cdbb1d4 with three files changed, rootless test report of 52 passed and regression reproduced before fix. Draft PR #1 opened, mergeable but not yet merged. S3-B2 is the next isolated live lifecycle test; do not claim PASSIVE_CAPTURE_ACCEPTED from tests alone. Original S3-B immutable run and hashes remain preserved. See [S3-B investigation](inspection/S3B_B5_SESSION_FINALIZATION_2026-12-02.md).


**S3-B2 + B5 merge (2026-12-02):** Patched B5 observer capture completed successfully: 3+3 benign owned pings, 12 metadata records, one final `SESSION_STOP`, recorded `2026-12-01T19:18:22.272397+00:00`, zero reported parse/queue drops, new source hashes in [incident report](inspection/S3B_B5_SESSION_FINALIZATION_2026-12-02.md). `PASSIVE_CAPTURE_ACCEPTED` only for bounded low-volume x86 lab, not measured high-rate losslessness or model inference. PR #1 merged to main `c111b2c1`. S4 offline replay next, original S3-B hashed PCAP and matching JSONL source preserved; no new packets required.


**S4 acceptance (2026-12-02):** Operator initial attempt produced two byte-identical 12-packet replay JSONLs but malformed assistant-supplied heredoc prevented comparison; corrected S4-R1 reused those existing derived files and passed ordered packet metadata parity (12/12, 6/6 ICMP directions), original source immutability and replay-index/source-hash checks. Derived replay SHA-256 `d600c34aeccae811f39a3030bcaf2d7f2afc7619f29ec7fc3fdc164b367bb91c`; comparison SHA-256 `fe5b822e75ff33abc72e73fa1fd74311d32b77dde476b97f2bcdaa1a60f6a39d`. Gate `PCAP_REPLAY_VERIFIED` accepted for bounded metadata consistency **only**; independent parser oracle and packet-to-115-feature live inference remain unresolved. See [S4 inspection](inspection/S4_PCAP_METADATA_REPLAY_2026-12-02.md).


**S5 read-only review (2026-12-02):** Source-code/contract audit formally records `S5_READ_ONLY_AUDIT_COMPLETED_NO_GO`; no B6-B2 adapter authorization or live detector inference. Corrected B6-A markdown table status-count **70/35/10** conflicts with direct 115-row JSON matrix aggregation **90/15/10** (verified/inferred/unresolved). This is an evidence inconsistency to reconcile in a separate versioned review. B5 runtime timestamps are parse/processing-time and cannot silently substitute for PCAP event times in damped stream calculations. Original N-BaIoT extractor, 2D std/variance and historical radius concerns persist. Next S9 laptop panel-hardening, preserve offline demo. See [S5 inspection](inspection/S5_FEATURE_COMPATIBILITY_AUDIT_2026-12-02.md).


**Execution priority update (2026-12-02):** Owner mandates continued work toward S6–S8 before the panel. [S6–S8 critical-path plan](S6_S8_EXECUTION_CRITICAL_PATH_2026-12-02.md) now defines parallel S6-0 oracle/provenance and S8-0 rootless action executor work, followed by conditional S6-1 canonical adapter, S7 integrated live IF/AE if independently compatible, and separately authorized S8-1 exact-namespace reversible block test. S5 no-go and existing R3 authorization restrictions remain in force; no actual live inference or firewall apply is claimed yet.


**S6-0 Task A (2026-12-02):** Read-only Codex archaeological review completed with explicit NO-GO for canonical packet-to-115 and S7 frozen-model inference. Pinned 2018/2020 Kitsune references reveal H disabled in 100-feature netStat, differing historical radius formula, 2D radius/magnitude output order inconsistent with frozen schema, `std` label but variance return, and shared H/HH key-state ambiguity. 70/35/10 vs 90/15/10 classification discrepancy remains; primary original N-BaIoT extractor not verified. [S6-0 review](inspection/S6_0_ORACLE_PROVENANCE_REVIEW_2026-12-02.md). Next S8-0 rootless action executor, not yet authorized to apply firewall rules.


**S8-0 integration checkpoint (2026-12-02):** Independent source review of `b87ef87`: exactly three new fake-only executor/source/test files, 115 rootless tests reported passed. PR #2 merged into main `894028c`. Default DRY_RUN cannot affect networking; LAB_EXECUTE accepts **only** FakeCommandBackend and labels receipts `FAKE_BACKEND_ONLY`. **S8-0 accepted for simulation only; no kernel rule driver, durable intent or independent watchdog exists.** S8-1 requires new separate R3-reviewed implementation and operator test; current source cannot block lab packets. [Review](inspection/S8_0_FAKE_EXECUTOR_CODE_REVIEW_2026-12-02.md).
