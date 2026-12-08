# HomeNet-AiSS — Live Physical Demonstration Tracker

**Workstream:** `DEMO-PHYSICAL-20261205-001`  
**Checkpoint:** 2026-12-05  
**Control repository:** `speghetimafia/homenet-aiss-capstone`  
**Baseline branch / commit:** `main` / `6c4bc58169a05ec8506f009f7c0b85934b77aa2d`  
**Status:** `D2_AP_BROADCAST_VERIFIED_CLIENT_ASSOCIATION_PENDING`  
**Execution status:** `AP_STARTED`  
**Network mutation status:** `WLAN2_AP_CONFIGURATION_AND_START_ONLY`

> This is a physical-demo engineering workstream, not a new research result or a reopening of M0–M6. The M6 dashboard release remains accepted within its existing rootless/read-only boundary. This tracker governs preparation and evidence for a controlled laptop + M5StickC Plus2 + authorized MacBook demonstration. The operator has configured and started the dedicated AP on `wlan2`. This checkpoint does not authorize DHCP, routing, bridging, NAT, firewall changes, packet generation, live capture, S8 actions, or production enforcement.

## 1. Demonstration objective

Prepare a controlled, isolated physical IoT testbed in which:

1. An M5StickC Plus2 acts as a real Wi-Fi IoT endpoint.
2. An operator-controlled MacBook generates bounded, predeclared traffic only to that endpoint.
3. The Linux laptop hosts or observes the lab network and captures actual traffic.
4. The HomeNet-AiSS operational path is evaluated for packet observation, metadata extraction, the independent 18-feature `LIVE_OPERATIONAL_V1` contract, Isolation Forest score/threshold output, policy proposal, persistence and dashboard representation.
5. The normal action gateway remains `SIMULATED_OFFLINE`; no live firewall action is implied or enabled by this demonstration.

The purpose is to demonstrate a traceable physical packet-to-dashboard path. A single demonstration session is an engineering demonstration, not a detector-effectiveness study and not evidence of accuracy, precision, recall, autonomous containment or production readiness.

## 2. Proposed equipment and roles

| Equipment | Intended role | Current evidence |
|---|---|---|
| Linux laptop | HomeNet-AiSS host, AP/observation point, operational backend and dashboard | Host network snapshot supplied by operator |
| TP-Link Archer T3U | Dedicated 2.4 GHz lab radio | USB ID `2357:0138`; driver `rtw88_8822bu`; firmware `30.20.0` |
| M5StickC Plus2 | Physical IoT target | Hardware available; firmware and network behavior not yet qualified |
| Teammate's MacBook | Authorized, bounded traffic-generation client | Planned; exact owner/device identity and client address to be recorded before a run |

The T3U PHY advertises AP and monitor modes. Actual hostapd startup is now verified from the operator-supplied log; client association, station-to-station packet visibility and capture behavior remain **untested**.

## 3. Operator-supplied host preflight snapshot

Source: terminal output supplied in the project conversation on 2026-12-05. This is a recorded observation, not a sealed experiment artifact. A sanitized machine-readable preflight log and SHA-256 manifest must be created before the first network mutation.

| Item | Observed state |
|---|---|
| USB adapter | TP-Link 802.11ac NIC, `2357:0138` |
| Driver / kernel | `rtw88_8822bu` / `7.3.6-arch1-1` |
| Firmware | `30.20.0` |
| USB wireless interface | `wlan2`, currently DOWN / disconnected |
| Built-in Wi-Fi | `wlan0`, connected to `EACCESS-M1`, address `172.16.39.245/20` |
| Default route | `172.16.32.1 dev wlan0` |
| VPN | Cloudflare WARP interface `CloudflareWARP`, active |
| WARP policy routing | Rule for fwmark `0x100cf`; routing table `65743` contains WARP routes |
| Regulatory domain | `IN`; T3U PHY reports 2.4 GHz availability |
| RF kill | Both Wi-Fi PHYs unblocked |
| `hostapd` | Installed; `hostapd v2.12-hostap_2_12+`; successful foreground AP startup verified |
| NetworkManager ownership of `wlan2` | Initially `GENERAL.NM-MANAGED: yes`; operator was instructed to mark `wlan2` unmanaged before AP startup; current NM state not re-read |
| `dnsmasq` | Installed, version `2.93-1` |
| `iw`, `nmcli`, `nft` | Installed |
| NetworkManager | Active; `wlan2` disconnected |
| IPv4 forwarding | **Already enabled**: `net.ipv4.ip_forward=1` |
| IPv6 forwarding | Disabled: `net.ipv6.conf.all.forwarding=0` |
| Firewall ruleset | **UNKNOWN** — no `nft list ruleset` / equivalent baseline was included |
| Current sudoers state | `HOST_SUDO_CURRENT_STATE=UNVERIFIED` in the latest M6 control record; this snapshot does not change that |

### Immediate safety implications

- Do not change, disconnect, reconfigure or route around `wlan0`, Cloudflare WARP, the current default route, Docker, libvirt or unrelated host networking.
- Do not assume that the lab is isolated merely because it uses a separate SSID or subnet. IPv4 forwarding is already enabled globally and the current nftables ruleset is unknown.
- Do not toggle global IPv4 forwarding as a convenience fix. First inspect the existing forwarding and firewall policy and design explicit lab-only containment with a reversible baseline.
- Do not bridge the lab AP to `wlan0`, WARP, Docker, libvirt, a phone hotspot or another upstream network.
- Do not add DHCP, forwarding, routing, bridging, NAT or firewall rules until the complete firewall/routing baseline and lab-only isolation design are reviewed.
- Do not reuse the old namespace-specific R3/M5 authorization records for a physical Wi-Fi interface. The physical interface, topology, identities, capture filter, duration, resource bounds, watchdog/stop procedure and rollback require a fresh scope-specific approval.

## 4. Architecture under evaluation

The active candidate topology is a dedicated AP on `wlan2`, with built-in `wlan0` retained for the laptop's existing management/Internet connectivity. No lab gateway, DHCP, forwarding, bridge or upstream path has been configured; do not assume isolation until the existing forwarding/firewall state and station traffic path are verified.

Candidate logical path:

```text
MacBook (authorized traffic client)          M5StickC Plus2 (IoT target)
                 \\                                  /
                  \\                                /
                   TP-Link T3U / wlan2 (AP)
                              |
                  packet visibility qualification
                              |
                    B5 / approved capture source
                              |
                     PacketMetadata + provenance
                              |
                 LIVE_OPERATIONAL_V1 (18 features)
                              |
                 Operational Isolation Forest
                              |
                  score + frozen threshold
                              |
                  contextual policy proposal
                              |
                 SIMULATED_OFFLINE action receipt
                              |
                    SQLite / read-only API
                              |
                       M6 dashboard
```

### Critical topology uncertainty

Two wireless stations on the same BSS may exchange unicast frames through AP/driver/bridge forwarding without those frames appearing at the laptop's ordinary IP packet-capture hook in the way required by B5. AP mode being advertised does not prove observation of station-to-station traffic.

Before connecting the live backend, perform a bounded packet-visibility qualification with a known client/server exchange and compare:
- sender-side transmitted packet counters;
- target-side received/request counters;
- packet capture records on the actual candidate interface(s);
- kernel capture-drop counters, where supported;
- packet timestamps and source/destination/protocol attribution.

If visibility is incomplete, stop and revise the topology. Do not silently label partial AP telemetry as complete bidirectional traffic. A routed/bridged alternative must be designed and separately reviewed; no host route or firewall changes are authorized by this tracker.

## 5. Demonstration scope and claim boundaries

### In scope, after gates pass

- M5Stick Wi-Fi association and a small, documented endpoint such as health/telemetry and a bounded echo/request handler.
- Benign periodic traffic to establish a visible baseline.
- A predeclared, rate- and duration-bounded traffic burst or connection pattern from the authorized MacBook, restricted to the M5Stick's verified lab address and exposed test service.
- Genuine packet capture, packet metadata and provenance checks.
- Operational 18-feature extraction, genuine model inference with the existing verified artifact and unchanged threshold, policy proposal and persisted event.
- Dashboard display of records from the same live capture session, with accurate `LIVE_PACKET_OBSERVATION` provenance.
- Honest `SIMULATED_OFFLINE` action state and recovery/cleanup verification.

### Explicitly out of scope

- Connecting the operational 18-feature model to the frozen 115-feature IF/AE research path.
- Claiming canonical B6-B2 compatibility; B6-B2 remains `NO-GO`.
- Threshold tuning or changing model artifacts to force an alert.
- Claiming detector effectiveness from a single demo; effectiveness remains `NOT_VALIDATED`.
- Claiming genuine detector-triggered containment or production enforcement; both remain `NOT_VALIDATED` / `NOT_AUTHORIZED`.
- Enabling S8, nftables BLOCK, tc RATE_LIMIT, DNAT or other kernel actions in this physical demo.
- Unbounded scanning, exploit attempts, credential attacks, public targets or traffic outside the isolated M5Stick endpoint.
- Deception exposure outside the isolated testbed. Existing M5 namespace DNAT evidence is not automatic approval for a physical-device deception deployment.

A real detector score may remain below threshold. If so, preserve and present the observed result; do not force a score, tune the threshold, relabel the event or fabricate an alert.

## 6. Work gates and acceptance criteria

| Gate | Work | Required evidence | Status |
|---|---|---|---|
| D0 | Read-only host/network safety audit | Interface/PHY inventory, regulatory state, NetworkManager profiles, full routes/rules, nftables and available legacy firewall baselines, forwarding sysctls, WARP state, host baseline manifest | **IN PROGRESS — partial snapshot only** |
| D1 | Physical AP design and authorization | Exact AP interface, address plan, no-uplink/no-forwarding design, bounded DHCP scope, firewall isolation, stop/rollback plan, operator approval | **NOT STARTED** |
| D2 | AP bring-up and client association | hostapd config/hash, service logs, station list, DHCP leases, client identities and address mapping, before/after host baseline | **NOT STARTED** |
| D3 | Packet visibility | Sender/target/capture counter reconciliation, capture timestamps, supported kernel-drop counters, direction and protocol validation | **NOT STARTED** |
| D4 | Live operational ingestion | Approved capture source, actual interface/filter/duration, LIVE provenance, queue/drop accounting, source-to-event trace | **NOT STARTED** |
| D5 | Model/policy/dashboard trace | Verified model + manifest digests, unchanged threshold, 18-feature schema, genuine scores, policy result, SQLite event ID and matching dashboard record | **NOT STARTED** |
| D6 | Demo rehearsal and cleanup | Bounded scenario record, timing/metrics, complete logs, stop/rollback, host state restored, evidence hashes and demo runbook | **NOT STARTED** |

No gate is PASS until its evidence is present and reviewed. A package install or AP beacon alone does not pass D2/D3.

## 7. Required metrics and evidence

For each actual run, create a fresh experiment ID using the project convention `HN-AISS-<PHASE>-<YYYYMMDD>-<NNN>`. The workstream ID above is a tracking identifier, not an experiment ID.

Record at minimum:

- exact Git commit, dirty/clean state, runtime configuration and experiment ID;
- laptop OS/kernel, adapter USB ID, driver/firmware, PHY/interface, regulatory domain and AP channel/width;
- AP configuration hash, DHCP lease mapping and device identity evidence;
- capture executable/library versions and hashes, BPF filter, timestamp source/resolution and capture interface;
- sender packet/byte counts, target request/packet counts, captured packet/byte counts, kernel/application drops and any sequence gaps;
- queue depth/high-water, capture-to-event delay, feature-window close delay, inference latency and event persistence latency;
- model and manifest SHA-256, feature contract/version, unchanged threshold, score and policy output;
- event provenance, action mode/authorization state and exact dashboard record correlation;
- host network baseline before/after, cleanup receipts, raw logs and SHA-256 manifest.

Keep raw evidence immutable and separate from derived plots/tables. Unknown counters remain `UNKNOWN`; do not convert missing telemetry into zero. Do not claim precision/recall/F1 or general detector effectiveness from this demonstration.

## 8. Immediate next actions

1. Complete D0 using read-only commands. In particular, capture the full nftables ruleset and identify any active legacy iptables backend without changing it.
2. Inspect NetworkManager ownership/autoconnect for `wlan2`, the T3U's exact PHY/interface combinations, hostapd package availability/version and the driver/AP-mode limitations.
3. Inspect the existing HomeNet B5 live capture and `LIVE_OPERATIONAL_V1` startup contracts to determine whether the physical `wlan2` source is supported. The current runbook's namespace-specific `ha-r0` examples do not by themselves authorize or prove physical-interface support.
4. Resolve the station-to-station capture visibility question before connecting model inference.
5. Draft a physical-testbed-specific authorization and rollback record. Do not execute D1/D2 until the operator has reviewed the exact plan.
6. Only after D3, integrate the actual source with the operational runtime and M6 dashboard. Keep actions simulated.

## 9. Current facts / hypotheses / assumptions / unknowns

### Facts

- The operator-provided snapshot identifies TP-Link USB ID `2357:0138` with driver `rtw88_8822bu`.
- `wlan2` was DOWN/disconnected at the snapshot.
- `hostapd` was absent; `dnsmasq`, `iw`, `nmcli` and `nft` were installed.
- The laptop's existing `wlan0` and Cloudflare WARP were active.
- Global IPv4 forwarding was already enabled at the snapshot.
- The current firewall ruleset was not supplied.
- No AP, client, capture or operational live-ingestion experiment has been executed under this workstream.

### Hypotheses

- The T3U/driver may host the isolated 2.4 GHz AP successfully.
- B5 or an explicitly reviewed capture adapter may be able to observe the required traffic from the AP interface.
- The existing operational runtime may be adaptable to a physical interface after contract and safety review.

These are hypotheses until verified.

### Assumptions to verify

- The M5StickC Plus2 firmware can join the selected 2.4 GHz security configuration and expose the planned bounded test service.
- The teammate's MacBook can join the same isolated AP and run the fixed traffic scenario.
- The laptop can host the AP while preserving its existing `wlan0`/WARP connectivity.

### Unknowns

- Actual nftables/iptables forwarding policy and whether it currently constrains the lab subnet.
- Actual AP startup behavior and station association stability.
- AP/monitor concurrency remains UNKNOWN: the attempted `sed` extraction returned no lines because its end-pattern did not match; the full `iw phy phy2 info` output has not yet been inspected. The demo only needs AP mode initially; capture will be tested on the AP interface.
- Whether station-to-station unicast traffic is visible to the host packet-capture hook.
- Whether B5 accepts `wlan2` as a live source without code changes and what authorization schema applies.
- Whether the current operational model scores the predeclared physical traffic above or below its frozen threshold.
- End-to-end capture, inference, persistence and dashboard latency on this physical topology.

## 10. Control and research invariants

- Research methodology and frozen research gates remain authoritative. This workstream does not change RQs, hypotheses, datasets, splits, metrics or thresholds.
- The operational 18-feature model remains separate from the frozen 115-feature IF/AE research models.
- No detector score is treated as calibrated confidence.
- No threshold/model retraining is permitted to make the demo appear successful.
- No malicious/deception evidence is mixed into trusted-benign normality learning.
- No host networking, WARP, default-route, firewall or service changes occur without exact reviewed scope and rollback.
- S8 remains opt-in/inactive; this demonstration uses simulated action receipts only.
- The host sudoers state remains `UNVERIFIED`; do not re-enable unrestricted passwordless sudo.
- A successful GSD engineering gate does not establish a scientific hypothesis or detector-effectiveness claim.

## 11. Evidence and decision log

| Date | Decision / event | Result |
|---|---|---|
| 2026-12-05 | Initial operator-supplied read-only host preflight recorded | T3U identified; hostapd absent; dnsmasq present; IPv4 forwarding already enabled; firewall state unknown |
| 2026-12-05 | Physical demo workstream opened | Planning only; no AP configuration, capture, traffic generation or network mutation |
| 2026-12-05 | Operator installed and verified hostapd | `hostapd v2.12-hostap_2_12+`; package installation is complete; daemon has not been started |
| 2026-12-05 | Rechecked T3U / NetworkManager state | USB ID `2357:0138`, driver `rtw88_8822bu`; AP and monitor modes listed; `wlan2` is disconnected but NetworkManager-managed; AP/monitor concurrency remains unknown |
| 2026-12-05 | PR #26 merged | Physical-demo tracker and control-state references are now on `main`; no host networking mutation performed |


| 2026-12-05 | D2 AP startup verified | Operator output confirms `hostapd v2.12` reached `wlan2: AP-ENABLED`; `iw dev wlan2 info` reports AP mode/channel 6 (2437 MHz), interface UP; no IPv4 address; station dump empty at capture time. Hostapd observed a probe request from a client MAC, but no association was evidenced. No DHCP, routing, NAT, bridge or firewall changes were made. |


| 2026-12-05 | AP transmit-power cap attempt | Operator ran `sudo iw dev wlan2 set txpower fixed 2000`; command emitted no visible error, but subsequent `iw dev wlan2 info` still reported `txpower 30.00 dBm`. Requested 20 dBm is NOT VERIFIED/APPLIED. Treat actual/configured TX power as UNKNOWN pending readback and per-PHY regulatory/driver diagnostics; do not claim a 20 dBm cap. |


| 2026-12-05 | TX-power limit readback rechecked | `iw dev wlan2 set txpower limit 2000` returned exit code 0, but `iw dev wlan2 info` continued to report 30.00 dBm on channel 6. `iw phy phy2 info` reports channel 6 max 30.0 dBm. The 20 dBm cap remains NOT VERIFIED. A September 2026 rtw88 patch discussion describes requested mac80211 TX power being silently ignored on RTL8822BU-class hardware; treat this as a plausible driver explanation, not proof of the exact local kernel build. No driver/module changes made. India G.S.R. 45(E) table specifies 1 W (30 dBm) maximum transmitter output and 4 W (36 dBm) maximum EIRP for the 2.4 GHz band, with antenna gain included in EIRP and type-approval conditions; software readback is not an RF measurement or a device-compliance certificate. |


| 2026-12-05 | D2 AP restart verified after stopping stale hostapd process | Operator reports stopping the previous hostapd process and restarting. Uploaded debug log confirms `wlan2: AP-ENABLED`, `Setup of interface done`, channel 6 / 2437 MHz, WPA2 PSK configured (9-character temporary credential; value intentionally not recorded), and a received probe request followed by a probe response. This is unsealed console evidence, not a hash-sealed experiment artifact. No station association is shown; no DHCP, IP assignment, routing, bridge, NAT, firewall or packet capture is evidenced. TX-power readback remains 30.00 dBm; requested 20 dBm cap remains NOT VERIFIED. |


| 2026-12-05 | Client disconnect symptom reported | Operator reports clients connect briefly and then disconnect from the AP. Root cause is UNKNOWN. Diagnosis is in progress; no driver/configuration/network changes made in response. Next evidence required: hostapd event sequence for one MacBook attempt, contemporaneous `iw dev wlan2 station dump`, interface counters, and kernel/rtw88 messages. Test one client at a time; distinguish association, WPA handshake, and post-authentication disconnect. |


| 2026-12-05 | D2 station and USB diagnostic snapshot | Operator readback: AP remains UP on channel 6 / 2437 MHz; `iw dev wlan2 info` now reports TX power 20.00 dBm (driver readback only, not RF measurement). Exactly one station is listed, authenticated/authorized/associated; identity not yet mapped to MacBook or M5Stick. Station signal -25 dBm (strong); connected time 444 s; inactive time 209111 ms (~209 s); RX 4,057 packets / 198,121 bytes; TX 38 packets / 6,765 bytes; TX retries 0; TX failed 18; RX drop misc 98; TX bitrate unknown. Interface counters: RX 250 packets, TX 251 packets, zero RX/TX errors and drops. Kernel log shows TP-Link USB ID 2357:0138 disconnect/re-enumeration around 06:42 and `rtw88_8822bu write register 0xc4 failed with -110`. This is evidence of a USB/driver interruption and a plausible stability contributor, not yet a proven cause of the reported client instability. No DHCP, IP assignment, routing, bridge, NAT, firewall or packet capture was performed. |


| 2026-12-05 | D2 USB topology recheck | `lsusb -t` shows TP-Link `rtw88_8822bu` adapter on USB bus 002 / port 002 at `5000M` SuperSpeed; sysfs path `/sys/devices/pci0000:00/0000:00:08.1/0000:06:00.3/usb2/2-2/2-2:1.0`. Recent 15-minute kernel filter returned no matching USB/rtw88 events. Current USB transport looks healthy; earlier 06:42 disconnect/re-enumeration remains unexplained and may correspond to deliberate physical reconnection (operator confirmation pending). No USB power-management, driver or kernel changes justified. Client lifecycle stability remains unresolved; previous single-station snapshot had 209111 ms inactive time while still associated. |

| 2026-12-05 | D2 five-sample association check | Operator ran `iw dev wlan2 station dump` five times at 10-second intervals from 07:58:00 to 07:58:40 IST; every sample returned no station entries. Hostapd log shows one probe request from MAC `c2:b3:d9:af:94:b9` at 2437 MHz with reported signal `-85` (driver log signal units), followed by a probe-response TX request marked `noack=1`; frame TX command was accepted by the driver but over-the-air ACK/delivery is not confirmed. The MAC is not identified as either test client. Hostapd also logged scan events on foreign interface `wlan0` (ifindex 4), which is not itself evidence of an AP failure. No association, DHCP, IP assignment, data traffic, packet capture or backend inference is evidenced. Current fault boundary is pre-association / client discovery-authentication; root cause UNKNOWN. |

| 2026-12-05 | D2 M5Stick WPA2 association | Operator reports the M5Stick connection attempt displayed `WiFi offline`. Supplied hostapd excerpt for station MAC `f0:24:f9:9b:33:b4` shows EAPOL message 2/4 received, message 3/4 sent, message 4/4 received, `PTKINITDONE`, `authorized=1`, `AP-STA-CONNECTED`, `WPA: pairwise key handshake completed (RSN)`, and `EAPOL-4WAY-HS-COMPLETED`. This proves successful AP-side WPA2 association/authentication for that station during the excerpt; physical-device-to-MAC mapping is operator-attributed, not independently verified. The excerpt contains no DHCP lease, assigned IP, ARP, gateway reachability, DNS, Internet or backend evidence. `WiFi offline` may mean no IP/connectivity or no Internet rather than failed Wi-Fi authentication; exact Bruce UI semantics remain UNKNOWN. Earlier D2 pre-association diagnosis is superseded for this attempt. Next gate: inspect AP IPv4/DHCP configuration and observe DHCP/ARP during one fresh M5Stick reconnect. No NAT, routing, firewall, capture or backend changes yet. |

| 2026-12-05 | D2 DHCP/IP diagnosis | Operator reports `ip -4 addr show dev wlan2` returned no IPv4 address. M5Stick station `f0:24:f9:9b:33:b4` remained associated/authorized for 179 seconds, signal -24 dBm (average -21 dBm), with 1,263 RX packets and 33 TX packets in the supplied snapshot. `pgrep -a dnsmasq` showed only libvirt dnsmasq processes using `/var/lib/libvirt/dnsmasq/default.conf`; UDP/67 listener was bound to `virbr0`, not `wlan2`. No DHCP configuration was found for the demo AP; the only matching setting shown was `interface=wlan2` in hostapd.conf. Evidence supports successful Wi-Fi/WPA2 association but no configured AP-side IPv4/DHCP service. DHCP exchange and client IP remain unobserved. No pod simulation, network configuration, routing, NAT, firewall or backend change has been performed. Recommended decision: preserve physical M5Stick/AP as the Wi-Fi edge, configure an isolated lab subnet and DHCP on `wlan2` after explicit operator go-ahead, and run the HomeNet-AiSS backend in a container/pod if useful. Pods alone would be a separate simulated network experiment and cannot demonstrate real Wi-Fi association/traffic from the M5Stick. |
Update this section after each gate. Link raw evidence and manifests; never overwrite failed or inconclusive runs.


### D3/D4 approved isolated addressing and DHCP scope

Operator approved proceeding with a dedicated IPv4/DHCP setup for the physical demo AP. Proposed AP address: `192.168.77.1/24` on `wlan2`; proposed DHCP pool: `192.168.77.100-192.168.77.150`; DHCP service must use a dedicated config and bind only to `wlan2` / `192.168.77.1`. Existing libvirt dnsmasq on `virbr0` must remain untouched. No default-route, DNS-forwarding, IP-forwarding, NAT, bridge, firewall or upstream connectivity is in scope. The earlier route preflight reported no existing route for the proposed subnet, but a fresh local preflight is required immediately before applying it. This is an approved plan, not evidence that the address or DHCP service has been configured. Acceptance requires a DHCP lease for the M5Stick and a successful local ping/HTTP reachability test to `192.168.77.1`.


### D3 preflight interface disappearance — 2026-12-05

The operator's D3 preflight shell exited before the address assignment. Follow-up output: `nmcli device show wlan2` returned `Device 'wlan2' not found`; `iw dev wlan2 station dump` returned `No such device (-19)`; no `192.168.77.0/24` route was present. Two libvirt dnsmasq processes remained running against `virbr0`. A foreground `hostapd -dd /etc/homenet-aiss-demo/hostapd.conf` process remained present (PIDs 277620/277625/277626 in supplied snapshot), but that does not prove the wireless netdev still exists. Root cause UNKNOWN: possible USB adapter disconnect/reset, interface rename/removal, or stale hostapd process. No AP IPv4 address, DHCP config/service, route, NAT, forwarding, bridge or firewall change was applied. D3/D4 are blocked until the T3U device/netdev is re-identified and a fresh interface preflight passes.


### D3 T3U re-enumeration and wlan6 state — 2026-12-05

Corrected interpretation of operator diagnostics: the `lsusb -nn` command was invalid on this host, so its printed `T3U NOT DETECTED` line is not valid evidence. `lsusb -t` does show a vendor-specific USB device at bus 002 / port 002, driver `rtw88_8822bu`, speed `5000M`. `iw dev` shows a new `phy#6` with interface `wlan6` in managed mode; `ip -br link` shows `wlan6 DOWN`. The prior `wlan2` interface is absent. The prior hostapd process PIDs are absent. The loaded driver modules include `rtw88_8822bu`, `rtw88_usb`, `rtw88_8822b` and `rtw88_core`. Kernel history includes multiple USB disconnect/re-enumeration events and Realtek register-write timeouts (-110) at 08:12 and 10:19. The T3U is currently enumerated and bound to its driver, but exact mapping of `phy6/wlan6` to USB bus 002 port 002 should be confirmed via sysfs/ethtool before use. No AP, IP address, DHCP, route, NAT, forwarding, bridge or firewall configuration is currently evidenced. D3/D4 remain blocked pending interface mapping and stability check.


### D3 verified T3U mapping to wlan6 — 2026-12-05

The operator verified USB ID `2357:0138` at bus 002/device 004. `wlan6` and `phy6` resolve to sysfs path `/sys/devices/pci0000:00/0000:00:08.1/0000:06:00.3/usb2/2-2/2-2:1.0`, matching USB bus 002/port 002. `ethtool -i wlan6` reports `rtw88_8822bu`, version `7.3.6-arch1-1`, firmware `30.20.0`, bus-info `2-2:1.0`. Permanent MAC is `30:68:93:b5:1d:80`; current interface MAC is `06:55:e5:55:05:71`. `iw phy phy6 info` confirms AP mode is supported. Current `wlan6` is DOWN in managed mode; old `wlan2` and previous hostapd process are absent. Adapter mapping is confirmed; AP has not yet been recreated. Next: mark only wlan6 unmanaged in NetworkManager if required, create a separate hostapd config copy with interface=wlan6, start hostapd and verify AP-ENABLED before assigning the isolated lab IPv4/DHCP configuration. No wlan0, virbr0, route, NAT, forwarding or firewall changes.


### D3 hostapd AP-ENABLED on wlan6 — 2026-12-05

Operator supplied the complete foreground hostapd debug log for `/etc/homenet-aiss-demo/hostapd-wlan6.conf`. The copied config changed only `interface=wlan2` to `interface=wlan6`; NetworkManager was told to stop managing wlan6. Evidence in the log: driver `rtw88_8822bu` initialized on phy6; nl80211 set iftype AP; hostapd selected SSID `HomeNet-AiSS-Lab`, channel 6 / 2437 MHz, WPA2-PSK; interface hardware address `30:68:93:b5:1d:80`; final state `COUNTRY_UPDATE->ENABLED`; explicit `wlan6: AP-ENABLED` and `Setup of interface done.` This confirms hostapd successfully activated the physical AP. The `ctrl_iface not configured!` message indicates no hostapd control socket is configured; it did not prevent AP activation. This log does not establish AP IPv4 configuration, DHCP, client association, M5Stick reachability, packet capture, backend ingestion or live dashboard telemetry. Next gate: read-only check of wlan6 IPv4, lab subnet route and UDP/67 listener before assigning `192.168.77.1/24` and starting dedicated DHCP. Keep wlan0/default route, virbr0, NAT, forwarding and firewall unchanged.


### D4 AP IPv4 assigned on wlan6 — 2026-12-05

Operator output confirms `192.168.77.1/24` was successfully assigned to `wlan6`, and the connected route `192.168.77.0/24 dev wlan6 proto kernel scope link src 192.168.77.1` is present. D4 AP addressing: PASS. The subsequent `sudo dnsmasq --test --conf-file=/etc/homenet-aiss-demo/dnsmasq-wlan6.conf` returned `cannot read ... Permission denied`. Root cause of the config-read failure is not established; DHCP service has not started and no client lease is evidenced. Next diagnostic: inspect directory/file permissions and ACL/path traversal with `namei -l`, `stat`, `getfacl`, verify root can read via `sudo head`, and inspect kernel security denials if needed. Do not recursively chmod or modify libvirt dnsmasq. No DHCP success claimed.


### D4 dnsmasq AppArmor denial confirmed — 2026-12-05

The operator's read-only diagnostics show ordinary Unix permissions are not the cause: `/etc/homenet-aiss-demo` is root:root mode 0700, config is root:root mode 0600, and `sudo head` successfully reads the file. The dnsmasq syntax test still returns Permission denied. Kernel audit records explicitly show `apparmor="DENIED" operation="open" profile="dnsmasq" name="/etc/homenet-aiss-demo/dnsmasq-wlan6.conf" requested_mask="r" denied_mask="r" fsuid=0` (events at 10:36:24 and 10:37:54). Root cause is confirmed as AppArmor policy denial, not filesystem mode/owner. DHCP service remains unstarted and no lease is evidenced. Next inspect the loaded dnsmasq AppArmor profile and its local include/allowed config and lease paths. Prefer placing a dedicated config in an already allowed dnsmasq config directory if the profile explicitly permits it; otherwise add only narrowly scoped local rules for this exact config and lease file. Do not disable AppArmor, unconfine dnsmasq, broaden directory permissions or modify libvirt dnsmasq.


### D4 client association PASS; DHCP exchange unresolved — 2026-12-05

Operator diagnostics show T3U AP `wlan6` broadcasting `HomeNet-AiSS-Lab` on channel 6. Client MAC `f0:24:f9:9b:33:b4` is authenticated, associated and authorized; signal average -21 dBm, no TX retries/failures reported in this snapshot. Dedicated dnsmasq process is running with UDP/67 bound to `wlan6`; libvirt dnsmasq remains separately bound to `virbr0`. Dedicated lease file is empty. Neighbour table contains `192.168.77.136 FAILED`. Therefore 802.11 association/WPA authorization are PASS, DHCP lease acquisition is NOT VERIFIED/NOT PASS. The FAILED neighbour entry alone does not establish the client's assigned address or the reason DHCP failed. Next controlled diagnostic: capture `udp port 67 or 68 or arp` on wlan6 while the M5 disconnects/reconnects; inspect foreground dnsmasq logs and classify whether DHCPDISCOVER/OFFER/REQUEST/ACK are observed. Do not change AP, DHCP config, routes, NAT, forwarding or firewall until packet evidence identifies the failing exchange.


## Two-laptop fallback plan — 2026-12-05

The M5Stick DHCP path is currently blocked: the T3U AP is active, the client has associated/authenticated/authorized, and dedicated dnsmasq is listening on wlan6, but the lease file is empty and the neighbour entry is FAILED. To avoid spending the final-demo window on Bruce/DHCP troubleshooting, the preferred fallback is a two-laptop controlled lab.

### Preferred setup: Linux AP + MacBook static client

- Linux laptop: HomeNet-AiSS host, T3U AP on `wlan6`, address `192.168.77.1/24`, packet capture point, backend/dashboard host.
- MacBook: controlled client/traffic generator, manually configure IPv4 `192.168.77.2/24`, no router and no DNS. This bypasses DHCP while preserving the already activated isolated WPA2 AP.
- Keep the existing AP and dnsmasq running; static client address is outside the configured DHCP pool (.100-.150).
- Validate with ping to `192.168.77.1`, then capture traffic on `wlan6` while generating low-impact, explicitly authorized traffic to the Linux lab host.

### Alternative setups

1. Direct Ethernet between the two laptops with static addresses on a dedicated link; preferred if a cable/adapters are available and the T3U AP proves unstable.
2. Both laptops on the phone hotspot only if client-to-client connectivity is verified; hotspot client isolation may prevent peer traffic.

### Scientific/demo claim boundary

A successful two-laptop exercise can demonstrate a real client, isolated lab connectivity, actual packet observation, and controlled traffic generation. It does NOT by itself demonstrate M5Stick/IoT-device behaviour, live detector inference, detector effectiveness, autonomous containment, or live dashboard ingestion. Prior M6/source audit records say live capture and packet-to-detector integration are not qualified; operational APIs are read-only. Dashboard charts must retain their true provenance (live only where a verified live source exists; otherwise explicitly OFFLINE_DEMO/SIMULATED_OFFLINE). Do not label the two-laptop client as an IoT device or claim detector-triggered defence unless a real supported path and evidence establish it.

### Next gate

1. Connect MacBook to `HomeNet-AiSS-Lab`.
2. Configure Mac IPv4 manually as `192.168.77.2/24`; leave router/DNS blank.
3. Confirm `ping 192.168.77.1` and bidirectional packet visibility.
4. Inspect whether the existing backend has a supported, provenance-safe live telemetry ingestion path before promising dashboard live charts.
5. If no live detector path exists, demonstrate live packet observation separately and use the explicitly labelled offline dashboard fixture for the detector/event workflow.


## Selected panel path: two-laptop live B5 observer lane — 2026-12-05

Owner selected Option A: Linux laptop + TP-Link T3U AP + MacBook static client. The objective is to make the dashboard visibly update when the MacBook generates a bounded, authorized reconnaissance workload against the Linux lab host.

### Existing implementation verified from current main source

- Offline console route `GET /v1/lab/observation` in `src/homenet_aiss/service/api.py` calls the bounded read-only `service.live_observer.snapshot` loader using operator-configured `HOMENET_AISS_OBSERVER_ROOT` and `HOMENET_AISS_OBSERVER_FILE`.
- `src/homenet_aiss/service/live_observer.py` accepts only a direct-child JSONL file in an owner-controlled, non-group/world-writable directory under the current user's home; it validates a single B5 session, file ownership/mode, regular-file/no-symlink/no-hardlink conditions, 4 MiB maximum and bounded 50-packet/device presentation. Response explicitly reports `inference=NOT_PERFORMED` and timestamp basis `B5_PROCESSING_TIME`.
- Existing frontend has a Live packet observation panel in the Offline research demo view and polls `/v1/lab/observation` every 3 seconds when running in offline mode. In `LIVE_OPERATIONAL_V1` mode, `refreshLab()` deliberately marks this panel inactive. Therefore launch the offline console/API on a separate loopback port for the live observer panel; do not try to use the operational M6 dashboard's detector/metric charts as live packet charts.
- B5 CLI `python -m homenet_aiss.ingestion.cli` provides bounded passive Scapy capture on an explicitly selected interface with BPF and JSONL output. Its banner explicitly says `PASSIVE_OBSERVATION (NO 115-FEATURE EXTRACTION)`.

### Demo topology and traffic

- Linux laptop: T3U AP `wlan6=192.168.77.1/24`; B5 passive observer on `wlan6`; offline FastAPI console bound only to `127.0.0.1` on a free local port (suggest 8001); browser on Linux opens that console.
- MacBook: joins `HomeNet-AiSS-Lab`, static `192.168.77.2/24`, no router/DNS.
- First verify MacBook can ping `192.168.77.1`.
- Capture filter should be restricted to the lab client (for example `host 192.168.77.2 or arp`) and a fresh, unique JSONL file under a mode-0700 directory owned by the API user. Capture should be time-bounded and stopped cleanly so a final `SESSION_STOP` is written.
- During capture, MacBook runs a low-rate TCP connect scan against only `192.168.77.1` (e.g. `nmap -sT -Pn -p 1-100 192.168.77.1`) and optionally a few HTTP requests to an explicitly started lab-only test listener. No flooding, exploit payloads, external targets or enforcement.

### What moves on screen / claim boundary

The **Live packet observation** panel in the Offline research demo view should update its B5 session status, packet count, last-event time and bounded recent packet metadata on the existing 3-second polling interval. This is actual packet observation if the fresh B5 JSONL is produced by the live capture process and verified in the same run. It is NOT live detector inference: the panel returns `inference=NOT_PERFORMED`; it does not update the operational detector score/risk/action charts. Keep the frozen 115-feature IF/AE fixture demonstration as a separate OFFLINE_DEMO lane. Do not call the scan a detected attack or claim an autonomous response. This two-laptop demonstration proves a controlled external client generated packets visible to the passive observer, not detector effectiveness, canonical B6-B2 compatibility, M5Stick behavior or enforcement.

### Capture privilege and ownership

The observer API rejects files not owned by its own UID. Do not run the JSONL capture as root and expect the unprivileged API to read it. The B5 runbook documents CAP_NET_RAW as the capture privilege. Before granting any capability, inspect the venv Python symlink target; avoid applying capabilities to a shared system Python binary. Prefer a dedicated copied venv interpreter/capture launcher with narrowly scoped `CAP_NET_RAW`, or another operator-reviewed way to give only the capture process raw-socket access while keeping the JSONL directory/file owned by the API user. Remove any temporary capability after the demo. Never run the FastAPI server as root.

### Current acceptance state

Selected design is documented, not yet executed. AP activation and AP IPv4 are verified; MacBook static connectivity, B5 capture on wlan6, live observer UI update, clean SESSION_STOP and evidence/hash capture are still PENDING. The M6 operational dashboard's detector/metrics views remain separate and must not be labelled as moving from this passive observer lane.
