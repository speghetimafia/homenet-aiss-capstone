# HomeNet-AiSS — Current Control Status

**Checkpoint:** 2026-12-05  
**Canonical integration:** PR #18 and PR #23 merged. M6 was merged by PR #23 at `905657a69059aff585d85bb278e755f738d25139`; repository documentation/control refresh PR #24 is also merged, followed by small documentation-consistency commits on `main`; fetch the live branch head before starting new work. Always fetch current branch heads before working.  
**Active implementation:** M6 dashboard is merged into `main`; no dashboard feature branch is required for normal operation. New work should start from a fresh branch based on current `main`.
**Research authority:** frozen contracts/results in `research/`, not this documentation checkpoint.  
**Repository audit:** [REPOSITORY_AUDIT_20261205.md](REPOSITORY_AUDIT_20261205.md) records the full GitHub inventory and documentation drift.

## Current milestone status

| Scope | Status | Authoritative evidence |
|---|---|---|
| M0–M5 engineering baseline | `PASS_SCOPED_WITH_L3_INCONCLUSIVE`; scoped-closed | [M1–M5 closure](M1_M5_FINAL_ENGINEERING_CLOSURE_20261205.md) |
| M5 L1 bounded ingestion | `PASS_SCOPED_INGESTION; RESOURCE_PARTIAL` | [M5 live record](m5/M5_LIVE_EXECUTION_RECORD_20261204.md) |
| M5 L2 BLOCK | `PASS_ACTION_LAYER`, isolated scope only | [M5 live action record](m5/M5_LIVE_EXECUTION_RECORD_20261205.md) |
| M5 L3 RATE_LIMIT | `INCONCLUSIVE_KERNEL_COUNTERS` | Same action record |
| M5 L4 DNAT/deception | `PASS_ACTION_LAYER_AND_DECEPTION`, isolated scope only | Same action record |
| M5 L5 controller crash recovery | `PASS_CONTROLLER_CRASH_RECOVERY`, scoped | Same action record |
| RQ1 | H1 not supported | `research/gates/rq1-gate-closure.json` |
| RQ2 | H2 supported in controlled offline evaluation | `research/gates/rq2-gate-closure.json` |
| RQ4 | Descriptive x86_64 operating envelope | `research/results/rq4/analysis/attempt_004-analysis.md` |
| RQ3 | DEFERRED / NO-GO | `research/gates/research-scope-completion-decision.json` |
| B6-B2 canonical 115-feature live equivalence | NO-GO | `research/gates/b6b2-semantic-qualification-20261204.json` |
| Operational detector effectiveness | NOT_VALIDATED | [Claim evidence index](final-report/CLAIM_EVIDENCE_INDEX.md) |
| Genuine detector-triggered containment | NOT_VALIDATED | Same index |
| Production network enforcement | NOT_AUTHORIZED | [M1–M5 closure](M1_M5_FINAL_ENGINEERING_CLOSURE_20261205.md) |
| M6 Phase 0 API/frontend audit | COMPLETE | [M6 audit](m6/M6_PRE_DESIGN_FASTAPI_FRONTEND_AUDIT.md) |
| M6 dashboard implementation | `PASS_WITH_DOCUMENTED_LIMITATIONS`; merged on `main`, rootless/read-only only | [M6 final acceptance](m6/M6_FINAL_RELEASE_ACCEPTANCE_20261205.md) |

## M6 approved implementation boundary

The owner selected **Option A: lightweight explicit dual-mode console** using FastAPI with plain HTML/CSS/JavaScript. Maintain separate offline 115-feature demo and operational 18-feature runtime APIs, a read-only dashboard, accurate provenance and states, server-backed filtering/pagination, bounded time-stamped telemetry only where genuinely collected, and functional charts and logs. The owner requested the installed `unslop` Codex skill for visual design. No framework migration, production enforcement or scientific scope change was authorized.

The Phase 0 audit found two separate FastAPI apps, historical chart/telemetry
gaps and a provenance bug in offline `/v1/operational/events`. The final M6
audit records the implemented rootless repairs and their limitations below;
this status file remains an engineering control document, not a live or
scientific qualification.

## M6 final audit checkpoint (2026-12-05)

The source-level audit ran from a clean `origin/main` checkout at
`7b84eae6671182a2583b02d5e6051e60e4d89260`. The rootless M0–M6/action/runtime
selection completed **282 passed, 1 skipped**. The exact full-suite result is
verified as **619 collected / 580 passed / 38 governed frozen-input failures /
1 skipped**. Historical 33-failure M0–M5 reports remain unchanged and are not
relabeled. See [source-level audit](SOURCE_LEVEL_AUDIT_20261205.md) for raw-log
and failure-classification paths.

M6 is accepted only as a read-only rootless dashboard/runtime increment.
`LIVE_CAPTURE_QUALIFICATION=NOT_EXECUTED`, `AUTONOMOUS_ENFORCEMENT=NOT_AUTHORIZED`,
`B6-B2=NO-GO`, `RQ3=DEFERRED/NO-GO`, and operational detector effectiveness
remain `NOT_VALIDATED`. Current host sudoers contents could not be inspected
without privilege; a noninteractive sudo check was denied, so
`HOST_SUDO_CURRENT_STATE=UNVERIFIED` while the historical cleanup evidence is
preserved.

## Repository/workspace control

- `main`: authoritative integrated baseline at `c9d4a710420f15b4fbc36b08aee7c9f156713f28` (PR #24 merged after M6 PR #23).
- `feat/m6-dashboard`: historical feature branch at the merged PR head; not the current main ref.
- `wip/manuscript-wip-20261205`: separate manuscript workspace previously reported with 16 modified LaTeX files; preserve it and its external hash-verified backup. Re-check current local state before any manuscript operation.
- Older branches and eight open PRs remain for historical/gated work; inspect unique commits before disposition and do not bulk-merge/delete.
- Issue #16 remains open in GitHub despite later implementation; owner should explicitly close or update it after residual scope review.

## Testing and evidence boundaries

Previous M1–M5 focused tests: **110 passed**. Their earlier full-suite baseline: **548 passed, 33 governed frozen-artifact/workload failures**. The integration checkout with external trusted resource root recorded **562 passed, 41 failed, 1 skipped** (different environment/inputs; see [alignment record](GITHUB_ALIGNMENT_AND_PRE_M6_BASELINE_20261205.md)); do not present this as all green. M6 workspace readiness reported **80 passed** for the non-launcher API/frontend/demo subset; three additional launcher tests require a trusted artifact within the checkout. These are historical verified/reported checkpoint results, not new test execution by this documentation PR.

## Host privilege state

[M1–M5 closure](M1_M5_FINAL_ENGINEERING_CLOSURE_20261205.md) preserves historical evidence that the temporary unrestricted `/etc/sudoers.d/homenet-aiss` rule was removed and `sudo -n -k true` required a password at that cleanup checkpoint. The M6 final acceptance could not inspect current `/etc/sudoers.d` contents without privilege and records `HOST_SUDO_CURRENT_STATE=UNVERIFIED`. These statements are time-scoped, not contradictory: historical cleanup was verified, current host state was not re-inspected. Do not re-enable unrestricted sudo.

## GitHub repository hygiene

The audit observed eight open pull requests, three open issues (including completed-scope Issue #16), and 26 remote branches. No historical PR or branch was bulk-merged or deleted. The GitHub branch metadata reported `main` as unprotected with no required status checks; local tests in acceptance reports are not GitHub Actions checks. See [repository audit](REPOSITORY_AUDIT_20261205.md) for the exact inventory and recommendations.

## Authority and next gate

Research methodology and gates control publication claims. Current runtime contracts and tests control engineering descriptions. Scoped isolated action-layer PASS must not be called autonomous operational containment. M6 is merged and accepted only as a rootless/read-only engineering release. Preserve negative findings, unknowns and raw evidence. The current host sudoers state remains UNVERIFIED in the M6 acceptance; do not infer present host privilege state from historical cleanup evidence. Historical dated project files may contain earlier `IN PROGRESS` / `NOT STARTED` statements; interpret them as archived checkpoints, not the current authority.


## Live physical panel demonstration (2026-12-05)

A separate controlled physical-demo workstream has been opened in
[the live physical demo tracker](demo/LIVE_PHYSICAL_DEMO_TRACKER_20261205.md),
tracking ID `DEMO-PHYSICAL-20261205-001`.

Current state is `D2_AP_RUNNING_ONE_STATION_USB_STABILITY_UNRESOLVED`. The AP remains UP on channel 6 / 2437 MHz. Current `iw` output reports 20.00 dBm TX power (driver readback only; not an RF measurement). One station is authenticated, authorized and associated, but its identity is not yet mapped to the MacBook or M5Stick. The station reports -25 dBm signal, 444 s connected time, 209111 ms inactive time, 4,057 RX packets, 38 TX packets, 0 TX retries, 18 TX failures and 98 miscellaneous RX drops. Interface counters show zero RX/TX errors and drops. Kernel logs show USB disconnect/re-enumeration for TP-Link ID `2357:0138` and `rtw88_8822bu` register-write timeout `-110`. USB/driver interruption is a plausible stability contributor, not a confirmed root cause. These are operator-supplied console readings, not sealed experiment evidence.

The operator has configured and started the dedicated AP on `wlan2`; this is the only reported host-network mutation for this workstream. The shorter temporary WPA2 credential is 9 characters; its value is intentionally omitted from Git. `wlan2` was initially NetworkManager-managed; its current NM-managed state has not been re-read. No DHCP service, client IP assignment, routing, bridge, NAT, firewall change or packet capture has been performed. Existing `wlan0`, WARP, Docker, libvirt and host routes must remain untouched.

D0 remains incomplete for any additional network changes: inspect the complete firewall ruleset, routing/policy-routing state, NetworkManager profiles and interface ownership. The immediate next gate is association-only verification for the authorized MacBook and M5Stick; do not add DHCP, forwarding, routes, bridges, NAT or firewall rules until the lab-only isolation and rollback design is reviewed. Namespace-specific R3/M5 approvals do not authorize those physical-network changes.

The planned presentation path is physical traffic -> verified packet
observation -> separate 18-feature operational pipeline -> genuine score and
frozen threshold -> policy proposal -> `SIMULATED_OFFLINE` receipt -> SQLite
and read-only M6 dashboard. Detector effectiveness, autonomous containment,
B6-B2 compatibility and production enforcement claims remain unchanged.


The physical-demo tracking PR #26 has been merged. The AP transmit-power cap attempts (`fixed 2000` and `limit 2000` mBm) returned success/no visible error, but `wlan2` readback remained `30.00 dBm`; the 20 dBm cap is NOT VERIFIED. The `rtw88_8822bu` driver may be ignoring requested TX-power changes (consistent with a September 2026 upstream patch discussion for RTL8822BU), but this is not confirmed for the installed kernel. No driver/module modifications were made. Client association-only checks may proceed, but do not claim that the requested 20 dBm cap is active. Before any wider/public demonstration, verify the adapter's applicable certification and antenna/EIRP limits; no RF measurement has been made. Subsequent readiness updates are recorded in the tracker on `main`.


The AP was restarted using a shorter temporary WPA2 credential (9 characters); its value is deliberately omitted from Git. Rotate it before any wider/public demonstration and do not commit secrets.


D2 diagnostic update: preserve the currently working AP and do not change driver/channel/security settings yet. Next, identify which physical client corresponds to the one associated MAC, inspect `lsusb -t` and recent USB/rtw88 kernel events, and capture one controlled association attempt for the other client. The USB disconnect is a hypothesis to investigate, not a final root-cause finding.


Current USB topology recheck: `lsusb -t` reports the T3U/`rtw88_8822bu` on bus 002 port 002 at `5000M` SuperSpeed; sysfs path ends in `usb2/2-2/2-2:1.0`. The last-15-minute kernel filter returned no USB/rtw88 matches. This supports a currently healthy USB transport and does not justify driver, kernel or USB power-management changes. The earlier 06:42 disconnect/re-enumeration is unexplained; whether it was an intentional unplug/replug is not yet confirmed. Next investigation is client lifecycle/WPA/idle behavior, mapping the single associated station to its physical client, and contemporaneous hostapd plus station-counter observations.


D2 five-sample association result: `iw dev wlan2 station dump` returned no stations in five samples at 10-second intervals (07:58:00–07:58:40 IST). Hostapd logged a probe request from unidentified MAC `c2:b3:d9:af:94:b9` at reported signal -85 and attempted a probe response (`noack=1`; driver TX command accepted, over-air ACK not established). Hostapd also observed a scan event on foreign interface `wlan0`; this is not an AP failure by itself. No authenticated association or data path has been demonstrated. The current fault boundary is before association; DHCP/backend are not yet relevant. Next controlled test must identify and connect one known client while correlating its randomized/private MAC with hostapd events and station state.


D2 M5Stick WPA2 association update (newer evidence supersedes the earlier pre-association diagnosis for this attempt): operator reports the M5Stick UI displayed `WiFi offline`. The supplied hostapd excerpt for station MAC `f0:24:f9:9b:33:b4` shows EAPOL 2/4 and 4/4 received, AP 3/4 sent, `PTKINITDONE`, `authorized=1`, `AP-STA-CONNECTED`, RSN pairwise-key handshake completed, and `EAPOL-4WAY-HS-COMPLETED`. AP-side WPA2 authentication therefore succeeded for this station in the supplied trace. The physical identity of the MAC is not independently verified. The excerpt does not establish DHCP lease/IP, ARP, gateway, DNS, Internet or backend reachability. Interpret `WiFi offline` as a post-association connectivity/status symptom until proven otherwise; exact Bruce UI semantics remain unknown. Next: read-only inspection of `ip -4 addr show dev wlan2`, dnsmasq process/config/listener/lease state, then capture DHCP/ARP during one controlled reconnect. Do not add NAT or alter firewall/routing before confirming the isolated-LAN addressing path.


D2 DHCP/IP diagnosis: `ip -4 addr show dev wlan2` returned no IPv4 address. M5Stick station `f0:24:f9:9b:33:b4` remained authorized/associated for 179 seconds with signal -24 dBm (average -21 dBm), RX 1,263 packets and TX 33 packets. The only running dnsmasq processes use libvirt's `/var/lib/libvirt/dnsmasq/default.conf`; the only UDP/67 listener is bound to `virbr0`, not `wlan2`. No demo DHCP service/configuration for `wlan2` was found in the supplied output. This establishes successful Wi-Fi/WPA2 association but an unconfigured AP-side IPv4/DHCP path; no DHCP exchange or client IP is evidenced. Pods-only would be a separate simulated network and cannot validate the physical M5Stick Wi-Fi path. Preferred proposed topology: physical M5Stick + T3U AP for the wireless edge, isolated `wlan2` subnet/DHCP, and HomeNet-AiSS backend containerized if desired. No network changes have been made; explicit operator approval is required before configuring the lab subnet/DHCP.


### D3/D4 approved isolated addressing and DHCP scope

The operator approved a narrow physical-lab configuration: assign `192.168.77.1/24` to `wlan2` and run a dedicated dnsmasq instance with DHCP pool `192.168.77.100-192.168.77.150`, bound exclusively to `wlan2` and `192.168.77.1`. Preserve `wlan0`, `virbr0` and the existing libvirt dnsmasq process. No forwarding, NAT, bridge, firewall mutation, DNS forwarding or upstream route is authorized by this scope. Recheck the proposed subnet and interface state before mutation. This records approval only; D3/D4 remain pending execution and lease/reachability evidence.


### D3 preflight interface disappearance — 2026-12-05

The attempted D3 preflight exited before `ip addr add`. The subsequent operator output shows `nmcli device show wlan2` -> `Device 'wlan2' not found` and `iw dev wlan2 station dump` -> `No such device (-19)`; no route for `192.168.77.0/24` exists. The libvirt dnsmasq processes on `virbr0` remain present. A hostapd process remains in the process table, but this alone does not prove that the wireless netdev exists or that the AP is functioning. Root cause is unknown; T3U USB presence, current wireless interface names and kernel disconnect/reset events must be checked read-only. No IP/DHCP/network changes were applied. D3/D4 remain BLOCKED pending recovery and re-identification of the AP interface.


### D3 T3U re-enumeration and wlan6 state — 2026-12-05

Correction: `lsusb -nn` is unsupported by this host's `lsusb`; therefore the derived `T3U NOT DETECTED` message is invalid. The USB topology does show a device on bus 002/port 002 at 5000M with driver `rtw88_8822bu`. The wireless stack now exposes `phy#6 / wlan6` in managed mode, with `wlan6` DOWN; `wlan2` is absent. The earlier hostapd process is also absent. Kernel history records repeated USB disconnect/re-enumeration and Realtek register-write timeout (-110) events. Current working hypothesis: adapter re-enumeration/interface recreation changed the interface name, with USB/driver instability as a contributing concern. Confirm `wlan6` maps to USB bus 002/port 002 using sysfs and ethtool before any configuration. No AP address or DHCP configuration has been applied. D3/D4 remain blocked.


### D3 verified T3U mapping to wlan6 — 2026-12-05

USB ID `2357:0138` is present at bus 002/device 004. Both `wlan6` and `phy6` resolve to USB device path `.../usb2/2-2/2-2:1.0`. Driver is `rtw88_8822bu` version `7.3.6-arch1-1`, firmware `30.20.0`; permanent MAC `30:68:93:b5:1d:80`; current MAC `06:55:e5:55:05:71`. AP mode is supported. The interface is currently DOWN and managed mode; old `wlan2` and old hostapd process are absent. T3U identity is now confirmed as `wlan6`. Next controlled recovery: ensure only wlan6 is unmanaged by NetworkManager, use a separate hostapd config copy with `interface=wlan6`, verify AP-ENABLED, then apply `192.168.77.1/24` and isolated DHCP on wlan6. No other host network changes are in scope.


### D3 hostapd AP-ENABLED on wlan6 — 2026-12-05

The operator supplied the hostapd debug log for `/etc/homenet-aiss-demo/hostapd-wlan6.conf`. The config uses `interface=wlan6`; hostapd initialized `rtw88_8822bu` on phy6, switched nl80211 to AP mode, configured SSID `HomeNet-AiSS-Lab`, channel 6 / 2437 MHz and WPA2-PSK, then reported `wlan6: AP-ENABLED` and `Setup of interface done.` Physical AP activation is PASS. The `ctrl_iface not configured!` notice means no hostapd control socket was configured and did not prevent activation. Still NOT VERIFIED: AP IPv4 address, DHCP service/lease, M5Stick association/reachability, live packet capture, backend ingestion and dashboard live telemetry. Next: inspect wlan6 IPv4, lab subnet route and UDP/67 listener; only then configure the isolated `192.168.77.0/24` lab subnet and dedicated DHCP. No changes to wlan0/default route, virbr0, NAT, forwarding or firewall.


### D4 AP IPv4 assigned on wlan6 — 2026-12-05

The operator verified `wlan6` has `192.168.77.1/24` and the connected route `192.168.77.0/24 dev wlan6 proto kernel scope link src 192.168.77.1`; AP IPv4 addressing is PASS. The root-invoked dnsmasq syntax test returned `cannot read /etc/homenet-aiss-demo/dnsmasq-wlan6.conf: Permission denied`. The cause is unknown; DHCP has not started and no lease is evidenced. Inspect path traversal, ownership, ACLs and root readability before changing anything. Do not alter libvirt dnsmasq or apply recursive permission changes.


### D4 dnsmasq AppArmor denial confirmed — 2026-12-05

Unix ownership/modes are valid for root: `/etc/homenet-aiss-demo` is root:root 0700, the config is root:root 0600, and `sudo head` reads it. Kernel audit explicitly records AppArmor `DENIED operation=open profile=dnsmasq` for `/etc/homenet-aiss-demo/dnsmasq-wlan6.conf` with requested/denied read permission. The blocker is the loaded dnsmasq AppArmor policy, not ordinary filesystem permissions. DHCP is not running; no lease is evidenced. Inspect the exact loaded profile and local includes. Use an already allowed config path if explicitly covered, or add exact-path local policy rules for this config and dedicated lease file. Do not disable AppArmor or modify libvirt dnsmasq.


### D4 client association PASS; DHCP exchange unresolved — 2026-12-05

Observed: T3U AP `wlan6` is active on channel 6; client `f0:24:f9:9b:33:b4` is authenticated/associated/authorized with signal average -21 dBm. Dedicated dnsmasq is running and bound to UDP/67 on wlan6; libvirt dnsmasq remains on virbr0. Dedicated lease file is empty; neighbour entry `192.168.77.136 FAILED` exists. Wi-Fi association and WPA authorization PASS. DHCP lease acquisition is not established. The neighbour entry does not prove the client's IP or cause. Next capture DHCP and ARP packets on wlan6 during a controlled reconnect and inspect dnsmasq foreground logs. No networking changes until the packet sequence identifies the fault.


## Two-laptop fallback plan — 2026-12-05

The M5Stick DHCP path remains unresolved despite successful T3U AP activation, WPA association and a running DHCP listener. Preferred final-demo fallback: use the Linux laptop as isolated T3U AP/backend/packet observer (`wlan6=192.168.77.1/24`) and the MacBook as a static client/traffic generator (`192.168.77.2/24`, no router/DNS). This bypasses DHCP without changing the AP or subnet. Direct Ethernet with static IPs is the second choice; phone hotspot is conditional on client-to-client connectivity. A two-laptop test can establish real packet observation and controlled traffic, but cannot be called M5Stick/IoT validation, live detector inference, detector effectiveness, autonomous containment or live dashboard ingestion. Existing M6/source audit boundaries remain: operational APIs are read-only and live capture/packet-to-detector qualification is absent. Preserve dashboard provenance; if no verified live ingestion exists, show live packet capture separately from the explicitly labelled offline demo workflow.


## Selected panel path: two-laptop live B5 observer lane — 2026-12-05

Owner selected Option A (Linux laptop + T3U AP + MacBook static client). Source inspection confirms an existing passive-observer display path: offline API `GET /v1/lab/observation` reads a bounded operator-selected B5 JSONL file; the Offline research demo view polls it every 3 seconds. The loader validates owner-controlled paths/files and returns `inference=NOT_PERFORMED` with `B5_PROCESSING_TIME`. B5 CLI performs passive Scapy metadata capture only and explicitly does no 115-feature extraction. In LIVE_OPERATIONAL_V1 mode the frontend deliberately disables this panel, so the panel demo must use the offline API/console on a separate loopback port (e.g. 8001); keep operational M6 metrics/detector charts separate. Planned lab: Linux `wlan6=192.168.77.1/24`; MacBook `192.168.77.2/24`, no router/DNS; verify ping, then bounded B5 capture on wlan6 with a filter restricted to the MacBook/lab ARP and a fresh JSONL under an owner-only home directory; run only a low-rate TCP connect scan to `192.168.77.1`. Expected visible movement: B5 session status, packet count, last event and recent packet metadata. No live detector score, risk/action update, attack classification, enforcement or B6-B2 claim follows. Capture/API file ownership must match; do not run API as root or set CAP_NET_RAW on a shared system Python binary. Inspect venv interpreter target before choosing a dedicated capture capability approach. This design is selected but not yet executed; Mac static connectivity, B5 live capture, browser update, SESSION_STOP and evidence hashes remain pending.
