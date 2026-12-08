# S2 — Single-laptop isolated network design and gate preparation

**Created:** 2026-12-01
**Status:** DESIGN PROPOSED / NO NETWORK MUTATION OR PHYSICAL ISOLATION YET
**Prerequisite:** `LAPTOP_S1_PREFLIGHT_ACCEPTED`, accepted 2026-12-01
**Operator host:** Archcraft Linux 7.3.6-arch1-1 x86_64; Cloudflare WARP policy routing and enabled host IPv4 forwarding observed in S1
**Control:** [Hands-on validation protocol](../HANDS_ON_VALIDATION_PROTOCOL.md), [roadmap](../LAPTOP_ONLY_CONTROLLED_TESTBED_ROADMAP.md)

## Objective and boundaries

Validate real **owned** traffic between two Linux network namespaces on one laptop, with an isolated observer namespace used for passive capture in S3. The default host namespace and its `wlan0`, `CloudflareWARP`, `docker0`, `virbr0` and routing/firewall/forwarding configuration must remain untouched.

Design only: no `sudo`, `ip netns add`, `ip link add`, traffic generation or capture during initial S2 review. Every future R2 command requires the project owner's explicit scoped approval, pre-state snapshot, rollback and independent route/isolation proof.

## Proposed L2 topology (not implemented)

```text
    [HOST / DEFAULT NETWORK NAMESPACE]
    wlan0 | CloudflareWARP | docker0 | virbr0 | host IPv4 forwarding=1
                    X   NO VETH / BRIDGE / ROUTE / NAT LINK   X

     [hn-aiss-sender]                      [hn-aiss-receiver]
      test client                               lab service
         veth-s                                  veth-r
             \                                  /
              \ two isolated veth pair links  /
               [hn-aiss-observer / switch netns]
                    veth-ob-a  +  veth-ob-b
                             |
                       internal br-lab
                             |
                  passive capture process
                writes PCAP/JSONL to local
                   filesystem evidence path
```

- Three dedicated **network namespaces**: sender, receiver, observer/switch. No move/attach of any physical, Docker or libvirt interface.
- Two **veth pairs** connect sender->observer and receiver->observer; the bridge exists **only inside observer namespace**, and has no uplink. Both pair endpoints must ultimately be outside the default host namespace.
- Endpoint namespaces receive only their respective lab-facing veth, loopback and narrowly specified lab IPv4 addresses. No default gateway, DNS forwarding, host bridge, masquerading or Internet route. Address range/name selection is **provisional**, subject to collision inspection.
- Observer has the two internal veth ports and `br-lab`; passive capture can observe a specified observer veth ingress. Capture writes evidence to a local filesystem mount accessible to the process; this shares files, **not a network path** to the host.
- Host `ip_forward=1` and WARP policy routing are existing facts; without an interface/link into the host, they should not provide connectivity. This **must be experimentally verified**, not presumed. Also validate IPv6 routes/link-local behavior, not just IPv4.
- Start/stop and interface move semantics must be reviewed against actual kernel/iproute2 capabilities before privileged commands. Creation of temporary veth devices might briefly involve the initial namespace if implemented carelessly; do not claim zero host-side exposure without an audited command design.

## Design-time test and acceptance contract

1. **Baseline before actions:** record redacted links/addresses, named namespaces, physical and virtual interfaces, policy routing, host forwarding, tools and existing port/bridge names.
2. **Isolation proof before test traffic:** every veth/bridge endpoint lives in the expected lab namespace; no host namespace endpoint, default route, physical uplink or cross-namespace gateway; DNS/IPv6 behavior explicitly checked. Names not colliding with pre-existing namespaces/devices.
3. **Owned traffic only:** after isolation checks, send bounded benign packets sender<->receiver and independently confirm local reachability and lack of external reachability; route lookup alone is insufficient.
4. **Observation path:** retain named interfaces/timestamps/packet counts; capture occurs **in S3**, after S2 isolation is accepted. A received packet does not imply a canonical 115-feature vector.
5. **Cleanup:** stop all lab processes, remove only newly created lab namespace objects using exact names, independently verify the original host link/routes remain and no lab resources remain.
6. **Failure handling:** missing namespaces, unexpected routes to host, physical bridge membership, inability to stop/undo, or changes to WARP/Wi-Fi abort the gate. No automatic `iptables`/`nftables` fixes or routing sysctl changes on the host.

**S2 acceptance condition:** `CONTROLLED_LAPTOP_LAB_ACCEPTED` only if an operator-approved implementation passes independent isolation, benign connectivity, cleanup and preservation of host configuration. This file authorizes **design/review only**; R2 permission to execute specific commands is not implied.

## S2 inspection 1 — Read-only topology and collision inventory (next operator block)

Run with ordinary user permissions. This does not create namespaces, interfaces or sockets.

```bash
cd /home/user/Documents/homenet-aiss || exit 1

echo "========== NAMED NETWORK NAMESPACES =========="
ip netns list

echo "========== LINK INVENTORY AND BRIDGE NAMES =========="
ip -br link
ip -d link show type bridge

echo "========== HOST ADDRESSES (REDACT IF SHARED) =========="
ip -br -4 addr

echo "========== HOST MAIN IPv4 ROUTES =========="
ip -4 route show table main

echo "========== BRIDGE AND IP UTILITIES =========="
for tool in ip bridge ss; do
    command -v "$tool" || echo "$tool: NOT FOUND"
done
```

**Why:** check for pre-existing lab namespace/interface names, existing bridge ownership and lab subnet collision risk, with fresh evidence before drafting a precise privileged implementation. `ip -d link show type bridge` may list Docker/libvirt-related bridges; do not touch them. `bridge` binary presence alone does not prove available privileges or kernel support.

**Expected:** interpretable link/address/route output; possibly an empty `ip netns list`. Existing WARP/WLAN/Docker/libvirt objects are expected. The result does **not** prove isolation or permission to create a netns.

**Safety and failure meaning:** R0 read-only; no sudo, no traffic generation, no rollback. Redact any addresses or MACs before public sharing, but retain interface names, carrier/state, subnet prefix lengths and route roles for analysis. If commands fail, preserve exact stderr.

**After output:** inspect the evidence, choose collision-free names/subnets and write the minimal create/verify/rollback proposal. Do not execute privileged changes without a subsequent separate operator decision.

---

## S2 inspection 1 — Read-only network object / subnet inventory (2026-12-01)

**Source:** Operator-pasted `ip` and `bridge` output. **Verdict: PASS for the stated design-time inventory. S2-DESIGN IN PROGRESS; `CONTROLLED_LAPTOP_LAB_ACCEPTED` remains NOT ACCEPTED.**

### Observed facts

- `ip netns list`: empty output; no **named** namespaces listed at inspection time. Does not exclude anonymous namespaces.
- `ip -br link`: `lo`, `eno1`, `virbr0`, `docker0`, `wlan0`, `CloudflareWARP` only; no obvious existing `hn-aiss-*` or lab veth naming collision.
- `ip -d link show type bridge`: exactly two existing bridges, `virbr0` and `docker0`. Both reported DOWN/no carrier; `virbr0` has STP enabled, `docker0` STP disabled. These are **host infrastructure**, not available for repurposing.
- `ip -br -4 addr`: loopback `127.0.0.1/8`, host Wi-Fi private /20, Docker private /16, libvirt private /24, and WARP point-to-point/private /32. Host IP and MAC values intentionally omitted from public repository.
- `ip -4 route show table main`: normal WLAN default + connected Wi-Fi /20, Docker /16 and libvirt /24. These specific connected prefixes do not occupy the **proposed** `10.250.42.0/24` lab subnet, but host policy routing and extra routing-table overlaps have **not** been fully excluded by this check.
- `ip`, `bridge`, `ss` binaries found at `/usr/bin/`. Utility presence alone does not prove privileges or namespace/bridge functionality.
- The operator did not create a namespace, bridge or veth, run packet capture, send lab traffic, modify Wi-Fi/WARP or change forwarding policy.

### Revised provisional namespace/interface reservation

| Role | Proposed identifier | Notes |
|---|---|---|
| Sending endpoint | `hn-aiss-sender` (namespace), `ha-s0` (veth) | Provisional `10.250.42.10/24` |
| Receiving endpoint | `hn-aiss-receiver` (namespace), `ha-r0` (veth) | Provisional `10.250.42.20/24` |
| Isolated observer | `hn-aiss-observer` (namespace) | Internal `br-ha0` bridge, veth ends `ha-o0`/`ha-o1` |
| Lab IPv4 prefix | `10.250.42.0/24` | Provisional; never added to host namespace or host route table |
| Host networking | `wlan0`, `CloudflareWARP`, `virbr0`, `docker0` | Explicit no-touch boundary |

*Namespace names can be longer than Linux's 15-character interface-name limit; proposed interface names are deliberately short.*

**Safety reasoning:** A bridge internal to the observer namespace plus two private veth pairs gives the sender/receiver an L2 route to each other without any designed L2/L3 uplink to the host namespace. This is a hypothesis about the eventual constructed topology, **not experimentally proven isolation**. With host `net.ipv4.ip_forward=1` and WARP routing in place, verifying absence of any host-side lab interface, bridge port, default route or forwarding path is mandatory before traffic generation.

### S2 inspection 2 — Final R0 host-membership and prefix-overlap check

**Goal:** verify there are no currently attached bridge member ports or veth devices that affect our naming/design, then test candidate `10.250.42.0/24` against *host main-table route prefixes* without sending packets. The main-table overlap check deliberately does not claim WARP policy-route or broader global uniqueness.

```bash
cd /home/user/Documents/homenet-aiss || exit 1

echo "========== EXISTING BRIDGE PORT MEMBERSHIP =========="
bridge link show

echo "========== EXISTING VETH INTERFACES =========="
ip -d -br link show type veth

echo "========== NETWORK NAMESPACE INODE (HOST ONLY) =========="
readlink /proc/self/ns/net

echo "========== CANDIDATE LAB SUBNET VS HOST MAIN ROUTES =========="
python3 - <<'PY'
import ipaddress
import subprocess
import sys

candidate = ipaddress.ip_network("10.250.42.0/24")
proc = subprocess.run(
    ["ip", "-4", "route", "show", "table", "main"],
    capture_output=True, text=True
)
if proc.returncode:
    print("ERROR inspecting main routes:", proc.stderr.strip())
    sys.exit(proc.returncode)

overlaps = []
for line in proc.stdout.splitlines():
    token = line.split()[0]
    if token == "default":
        continue
    try:
        prefix = ipaddress.ip_network(token, strict=False)
    except ValueError:
        continue
    if candidate.overlaps(prefix):
        overlaps.append(line)

print("CANDIDATE:", candidate)
print("MAIN_TABLE_PREFIX_OVERLAPS:", len(overlaps))
for line in overlaps:
    print("OVERLAP:", line)
print("NOTE: This is not proof of namespace isolation or WARP policy-routing independence.")
PY
```

**Healthy:** `bridge link show` and `ip -d -br link show type veth` return interpretable membership/device inventories (empty is fine); host namespace symlink resolves; candidate route check reports `MAIN_TABLE_PREFIX_OVERLAPS: 0`. Any overlap will require another private range or design review. The listed output may expose host private prefixes/ports; sanitize addresses before sharing publicly. **R0 only:** no sudo, interface creation, packet transmission, bridge modification, netns creation or rollback.

**Next:** Review results and write the exact bounded S2 create/verify/rollback procedure for separate *explicit operator authorization*. Under no circumstances infer `CONTROLLED_LAPTOP_LAB_ACCEPTED` from an R0 inventory.

---

## S2 inspection 2 — Host bridge/veth membership and candidate main-table route overlap (2026-12-01)

**Source:** Operator-pasted output of the prescribed read-only command block on the Archcraft laptop.

**Inspection verdict: PASS for the stated design-time checks.** S2 remains **DESIGN / NOT IMPLEMENTED / NO PRIVILEGED COMMANDS AUTHORIZED**.

| Check | Observed | Interpretation |
|---|---|---|
| `bridge link show` | Empty | No bridge port members in the **current host network namespace** at time of inspection; does not inventory all possible unnamed netns |
| `ip -d -br link show type veth` | Empty | No host-visible veth devices at the time; does not prove no veth in another netns |
| `readlink /proc/self/ns/net` | `net:[4026531833]` | Observed identity of shell's host network namespace at this checkpoint; do not assume inode remains constant across reboot |
| Candidate subnet | `10.250.42.0/24` | Reserved **provisionally for lab-only configuration** |
| Candidate overlaps in **main** IPv4 route table | `0` | No overlapping non-default prefixes in the checked host `main` table; **does not check WARP alternate policy tables or global overlap** |

**Scientific/safety boundary:** No netns, veth, bridge, capture, packet generation or firewall action occurred in this step. Host routing still uses WARP policy routing and an enabled IPv4 forwarding setting. A nominally non-overlapping private subnet is not evidence that a future topology is isolated. The lab must have **no interface, route, L2 port, bridge uplink or NAT connection to the host namespace**, irrespective of address choice.

## Proposed S2 implementation contract for operator review — NOT AUTHORIZED

**Goal:** Build a fully isolated, deterministic 3-namespace virtual L2 segment and independently prove absence of host/uplink routes before sending any benign test packets.

### Fixed provisional objects

| Role | Namespace / link | Lab address |
|---|---|---|
| Sender | namespace `hn-aiss-sender`, interface `ha-s0` | `10.250.42.10/24` |
| Observer/switch | namespace `hn-aiss-observer`, interfaces `ha-o0` and `ha-o1`, bridge `br-ha0` | **No IP address on bridge or observer links** |
| Receiver | namespace `hn-aiss-receiver`, interface `ha-r0` | `10.250.42.20/24` |
| Pair 1 | `ha-s0` <-> `ha-o0` | Namespace-to-namespace veth only |
| Pair 2 | `ha-r0` <-> `ha-o1` | Namespace-to-namespace veth only |

No default routes, host-namespace veth endpoints, external bridge ports, DNS forwarding, host NAT, Wi-Fi/WARP connection, iptables/nftables modifications, IPv6 router advertisements from outside, or change to host sysctls. Private lab address choice is provisional; rootless inspection does not prove that the full host policy-route universe avoids it.

### Staged privileged workflow — separate explicit authorization per stage

**R2-A: Namespace creation only.** Snapshot original host namespace list, bridge members/links, addresses and route tables. Create exactly `hn-aiss-sender`, `hn-aiss-receiver` and `hn-aiss-observer` as named Linux network namespaces. Verify distinct inode identities, that each new namespace contains only a loopback interface, and that host network links/routes are unchanged. **No veth, bridge or traffic at this stage.** Failure must trigger an exact-name rollback before proceeding.

**R2-B: Internal virtual links/bridge only.** From within the observer namespace, create two veth pairs with the peer endpoints assigned directly to the sender and receiver namespaces (avoids intentionally introducing persistent host-side veth endpoints). Build `br-ha0` inside observer, attach `ha-o0` and `ha-o1`, and only then configure and enable the sender/receiver interfaces and lab IPs. The observer bridge is unnumbered. Bring up only lab interfaces and their loopback devices. Verify all objects are namespace-local and no host-side link appears. **Still no traffic.** Linux `veth(4)` supports links spanning network namespaces; review the exact local `iproute2` subcommand syntax prior to executable creation.

**R2-C: Independent static isolation verification.** Before any packet transmission, collect each namespace's `-4/-6 addr`, `-4/-6 route`, `ip rule`, link ownership, observer bridge member list, and route-get results for lab/Internet destinations; confirm there is no default route, external bridge port, gateway, physical interface, host lab IP, NAT or IPv6 default route. Compare host namespace snapshot from R2-A. If anything unexpected appears, **stop, do not send traffic**, and rollback exact lab objects.

**R2-D: Controlled benign functional check.** Only after R2-C passes, generate a small bounded amount of owned sender-to-receiver traffic with an explicit source/target and expected packet counts. Verify endpoint connectivity and absence of any network path to the host/uplink independently. Neither host WARP nor WLAN should see lab packets. No attack traffic, sniffing in S2, model inference, or real containment. Capture and payload inspection belong to S3 after S2 gate acceptance.

**R2-E: Cleanup/reproducibility.** Stop any lab processes first, inventory precise owned bridge/veth names, then remove only those lab objects and named namespaces in reverse dependency order. Verify no leftover named lab namespace, host veth, bridge, route, policy rule or modified host sysctl. Compare original host snapshot, preserving all evidence. Avoid glob-based cleanup, Docker/libvirt modifications, or blanket firewall resets.

### R2-A authorization boundary

The **first possible privileged operation** would be `ip netns add` for three exact namespace names, **not** veth creation, route configuration, captures, or traffic. After explicit operator approval, give one narrowly scoped command block with prechecks, controlled rollback, and required output for review. Namespaces are not created until that separate approval. `ip netns add` requires appropriate privileges including network/admin capabilities and may fail on namespace-mount restrictions; failure does not justify changing host security defaults.

### Risks still under review

- Existing Cloudflare WARP multi-table routing and host `ip_forward=1` mean the absence of a physical host lab endpoint is a critical isolation invariant, not simply an address selection.
- Linux interface-name limit (15 bytes) is respected by `ha-s0`, `ha-r0`, `ha-o0`, `ha-o1`, `br-ha0`. Namespace labels have independent naming rules.
- Bringing up IPv6-enabled veth endpoints may produce link-local addresses; explicitly verify no IPv6 **default/gateway** or host-side path rather than claiming IPv6 is absent. Any changes to disable IPv6 should remain scoped inside owned namespaces and receive separate review.
- Existing named namespaces were absent in inspection 1 but may change; re-check immediately before privileged commands. A namespace deletion while background processes still reference it can leave resources alive, so inspect processes before teardown.
- Lab outputs stored in `/tmp` are ephemeral and not publication evidence. Record Git SHA, topology/config, environment, packet counts/hashes and rollback results for future engineering acceptance.

**Next decision:** Review/approve this staged plan. Until authorization, allowed actions remain **R0 static inspection only**. The next S2 change, if authorized, is R2-A *namespace-only creation*, not the full network.

---

## R2-A namespace-only creation — explicit owner authorization (2026-12-01)

**Authorization:** Project owner explicitly stated `yeah yeah approved bro` in the chat after reviewing R2-A as **three empty named namespaces only**. This authorizes the narrow R2-A operator action, **not** R2-B veth/bridge creation, network traffic, capture, host firewall changes or any research-gated feature work.

**Important:** This document records the approved plan and exact operator command, not execution or observed host changes. **R2-A is PENDING OPERATOR RUN** until returned output is verified.

### R2-A operator command — run once in ordinary local shell (prompts for sudo)

```bash
bash <<'BASH'
set -euo pipefail
names=(hn-aiss-sender hn-aiss-receiver hn-aiss-observer)

echo "========== ROOT ACCESS AND COLLISION PRECHECK =========="
sudo -v || exit 1
for n in "${names[@]}"; do
  if [ -e "/run/netns/$n" ] || sudo ip netns list | awk '{print $1}' | grep -Fxq "$n"; then
    echo "STOP: namespace $n already exists"
    exit 1
  fi
done

host_ns="$(readlink /proc/self/ns/net)"
links_before="$(ip -o link show)"
routes_before="$(ip -4 route show table main)"
rules4_before="$(ip -4 rule show)"
rules6_before="$(ip -6 rule show)"
echo "HOST_NETNS_BEFORE: $host_ns"
echo "PRECHECK: proposed namespace names absent"

echo "========== CREATE THREE EMPTY NAMESPACES ONLY =========="
for n in "${names[@]}"; do
  echo "CREATE: $n"
  if ! sudo ip netns add "$n"; then
    echo "STOP: namespace creation failed; preserve any partial objects"
    sudo ip netns list
    exit 1
  fi
done

echo "========== VERIFY NAMESPACE CONTENTS =========="
host_ino="$(stat -Lc '%i' /proc/self/ns/net)"
declare -A seen=()
for n in "${names[@]}"; do
  echo "CHECK: $n"
  ns_ino="$(sudo stat -Lc '%i' "/run/netns/$n")"
  echo "  inode=$ns_ino"
  if [ "$ns_ino" = "$host_ino" ] || [ -n "${seen[$ns_ino]+yes}" ]; then
    echo "STOP: namespace inode is not distinct"; exit 1
  fi
  seen[$ns_ino]=1
  sudo ip -n "$n" -br link
  count="$(sudo ip -n "$n" -o link show | wc -l)"
  if [ "$count" -ne 1 ]; then
    echo "STOP: unexpected extra link(s) in $n"; exit 1
  fi
  if [ -n "$(sudo ip -n "$n" -4 route show)" ] || [ -n "$(sudo ip -n "$n" -6 route show)" ]; then
    echo "STOP: unexpected namespace route(s)"; exit 1
  fi
done

echo "========== VERIFY HOST REMAINED UNCHANGED =========="
if [ "$(readlink /proc/self/ns/net)" != "$host_ns" ] ||
   [ "$(ip -o link show)" != "$links_before" ] ||
   [ "$(ip -4 route show table main)" != "$routes_before" ] ||
   [ "$(ip -4 rule show)" != "$rules4_before" ] ||
   [ "$(ip -6 rule show)" != "$rules6_before" ]; then
  echo "STOP: host network snapshot differs; preserve evidence and do not proceed"
  exit 1
fi

echo "========== NAMESPACES =========="
sudo ip netns list
echo "RESULT: R2-A NAMESPACE-ONLY CREATION PASS"
BASH
```

**Purpose and expected evidence:**
- Before creating objects, confirm privilege and no preexisting exact-name collisions, retain host namespace identity and read-only host link/main IPv4 route/IPv4+IPv6 policy-rule baselines.
- Create exactly `hn-aiss-sender`, `hn-aiss-receiver`, `hn-aiss-observer` using `sudo ip netns add`. No other changes to host networking are requested.
- Verify each namespace has a unique NSFS inode distinct from the original host and exactly one loopback interface. Both namespace IPv4 and IPv6 route listings should be empty.
- Compare host namespace/link/main-route/IPv4+IPv6-rule snapshots; expected unchanged. Output `RESULT: R2-A NAMESPACE-ONLY CREATION PASS` only after successful verification.

**Failure/partial state handling:** A failing `ip netns add` may leave some names created. The script intentionally **does not automatically delete** an unexpected or partially created namespace. STOP and paste all output; review ownership, `sudo ip netns pids <exact-name>`, and namespace contents before any individual `sudo ip netns del <exact-name>` rollback. Named netns deletion is a mountpoint/unmount operation and may not destroy a namespace while processes or file descriptors still refer to it. No blanket `ip netns del -all`, no `kill -9`, and no reset of WARP/host routing.

**Privileges/side effects:** The `sudo ip netns add` calls create named network namespace objects and related namespace bind-mounts under `/run/netns`. Existing host network interfaces are not moved or configured by this script. `sudo -v` may prompt for authentication. The verification uses `ip -n` and stat, not ping/curl. A PASS approves only namespace creation; R2-B still needs a separate scope review.

---

## R2-A — Operator execution verified (2026-12-01)

**Authorization:** The owner had explicitly approved R2-A namespace-only creation in the previous interaction. **Source:** Owner-pasted terminal output of the exact approved guarded `bash` block. **Verdict:** `R2_A_NAMESPACE_CREATION_ACCEPTED` (engineering). No authorization has been given for R2-B.

### Actual observed evidence

| Check | Operator-reported observation |
|---|---|
| `sudo -v` | Succeeded after interactive password prompt; no secret value saved |
| Exact-name precheck | `PRECHECK: proposed namespace names absent` |
| Host netns before creation | `net:[4026531833]` |
| Create `hn-aiss-sender` | `CREATE:` printed and namespace verified |
| Create `hn-aiss-receiver` | `CREATE:` printed and namespace verified |
| Create `hn-aiss-observer` | `CREATE:` printed and namespace verified |
| Sender NSFS inode | `4026533173`, `lo DOWN` only |
| Receiver NSFS inode | `4026533233`, `lo DOWN` only |
| Observer NSFS inode | `4026533286`, `lo DOWN` only |
| Namespace IPv4/IPv6 route checks | Script exited with PASS, so its empty-route assertions succeeded |
| Host interface/main IPv4 route/IPv4+IPv6 rule comparison | Script exited with PASS, so **snapshots within that one command execution** compared equal |
| Final named namespaces | `hn-aiss-observer`, `hn-aiss-receiver`, `hn-aiss-sender` |
| Final program verdict | `RESULT: R2-A NAMESPACE-ONLY CREATION PASS` |

The observations establish distinct newly named network namespace handles, with loopback only, and successful before/after snapshots for the checked host state. They do **not** prove future veth/bridge isolation; the snapshot was in-process and could not independently rule out transient or unobserved network changes. No lab addresses, default routes, host-side veth devices, bridges or test traffic were created by the approved block. All three named namespaces are **left in place** for the next gated step; do not recreate or delete them without review.

**Scope control:** No local application/research files modified; scientific results/frozen artifacts untouched; no claims of live capture, packet-to-115-feature model inference or real containment.

### Next proposed R2-B1 — links and bridge, kept DOWN (NOT YET AUTHORIZED)

The next **smallest privileged increment** is to create only the observer-local `br-ha0` and the two veth pairs `ha-o0 ↔ ha-s0`, `ha-o1 ↔ ha-r0`. Keep **all newly created links DOWN**, unnumbered, and with no host-side veth peer, default gateway, routing, firewall/NAT change or traffic generation. Creating a veth pair in the observer namespace with the peer assigned directly to the endpoint namespace is preferred over leaving an interface in the default host namespace.

**Why links DOWN:** Bringing up endpoints may automatically emit link-local IPv6 neighbor/discovery control traffic. No user-generated traffic is authorized before isolation inspection. Separating link creation from link activation provides a stronger evidence gate.

**Acceptance checks for R2-B1:** exact bridge and veth names/ownership in the three approved namespaces; no extra interface in the host namespace; no lab IP address, default route, or foreign bridge port; `wlan0`, `CloudflareWARP`, `docker0`, `virbr0`, host routes and policy rules unchanged in pre/post snapshots; `ip netns pids` shows no unexpected background processes. Record all generated object details and any errors without silently overwriting previous evidence.

**Failure/rollback:** Stop immediately, paste all output. For rollback, delete only precisely named created links/bridge in their owning namespaces after confirming they exist and carry no non-lab processes. Never delete the three accepted R2-A namespaces automatically, nor flush host firewall/routing or affect physical/VPN interfaces.

**Authorization boundary:** R2-B1 needs a fresh owner approval. Configuring `10.250.42.10/24` / `10.250.42.20/24`, bringing lab links UP, running traffic, capture, B6-B2 work or enforcement requires later separate gate reviews. Linux `iproute2` syntax and interface-state transitions should be reviewed against the operator host before issuing an executable R2-B1 block.

**Current next action:** Request approval for **R2-B1 only**, then issue a guarded one-step command after owner authorization. Until then do not execute `ip link add` or `bridge` mutations.

---

## R2-B1 — Explicit operator approval for DOWN-only veth and observer bridge (2026-12-01)

**Authorization:** After `R2_A_NAMESPACE_CREATION_ACCEPTED` the operator explicitly responded `approved` to the narrowly framed R2-B1 plan. **Scope:** only create two namespace-to-namespace veth pairs and a bridge in the observer namespace, attach observer ports, **all new links DOWN and unnumbered**. R2-B1 is **AUTHORIZED / EXECUTION PENDING**, not yet accepted.

### Verified command semantics

The Linux veth(4) manual documents direct creation in two named namespaces: `ip link add NAME netns NS1 type veth peer name NAME netns NS2`. The ip-link(8) manual supports a Linux bridge and `ip link set dev PORT master BRIDGE`. This design deliberately creates **both ends directly inside owned lab namespaces** rather than creating host-side veth endpoints to later move. It does not use or attach existing `docker0`, `virbr0`, `wlan0` or `CloudflareWARP`.

### Exact one-shot R2-B1 operator command

```bash
bash <<'BASH'
set -Eeuo pipefail
trap 'rc=$?; echo "RESULT: R2-B1 STOP/FAIL (exit $rc at line $LINENO). Preserve objects and paste output; DO NOT rerun." >&2' ERR
stop() { echo "STOP: $*" >&2; exit 1; }

sender=hn-aiss-sender
receiver=hn-aiss-receiver
observer=hn-aiss-observer

echo "========== R2-B1 SUDO / EXACT-SCOPE PRECHECK =========="
sudo -v || exit 1

for n in "$sender" "$receiver" "$observer"; do
  [ -e "/run/netns/$n" ] || stop "Missing accepted namespace $n"
  count="$(sudo ip -n "$n" -o link show | wc -l)"
  [ "$count" -eq 1 ] || stop "$n is not empty (expected lo only)"
  sudo ip -n "$n" link show dev lo >/dev/null
  [ -z "$(sudo ip -n "$n" -4 route show)" ] || stop "$n has IPv4 routes"
  [ -z "$(sudo ip -n "$n" -6 route show)" ] || stop "$n has IPv6 routes"
done

host_ns="$(readlink /proc/self/ns/net)"
links_before="$(ip -o link show)"
routes_before="$(ip -4 route show table main)"
rules4_before="$(ip -4 rule show)"
rules6_before="$(ip -6 rule show)"
echo "PRECHECK: all 3 namespaces contain only lo; routes empty"
echo "HOST_NETNS: $host_ns"

echo "========== CREATE BRIDGE INSIDE OBSERVER (DOWN) =========="
sudo ip -n "$observer" link add name br-ha0 type bridge

echo "========== CREATE VETH PAIRS DIRECTLY IN LAB NAMESPACES =========="
sudo ip link add ha-o0 netns "$observer" type veth peer name ha-s0 netns "$sender"
sudo ip link add ha-o1 netns "$observer" type veth peer name ha-r0 netns "$receiver"

echo "========== ATTACH OBSERVER PORTS (NO LINK-UP) =========="
sudo ip -n "$observer" link set dev ha-o0 master br-ha0
sudo ip -n "$observer" link set dev ha-o1 master br-ha0

echo "========== CHECK EXACT LAB OBJECT INVENTORY =========="
for spec in "$sender:2" "$receiver:2" "$observer:4"; do
  n="${spec%:*}"; expected="${spec#*:}"
  actual="$(sudo ip -n "$n" -o link show | wc -l)"
  [ "$actual" -eq "$expected" ] || stop "$n has $actual links; expected $expected"
  echo "NAMESPACE: $n ($actual interfaces)"
  sudo ip -n "$n" -br link
  [ -z "$(sudo ip -n "$n" -4 route show)" ] || stop "$n gained IPv4 routes"
  [ -z "$(sudo ip -n "$n" -6 route show)" ] || stop "$n gained IPv6 routes"
done

for item in "$sender:ha-s0" "$receiver:ha-r0" \
            "$observer:ha-o0" "$observer:ha-o1" "$observer:br-ha0"; do
  n="${item%:*}"; iface="${item#*:}"
  line="$(sudo ip -n "$n" -o link show dev "$iface")"
  [[ "$line" == *"state DOWN"* ]] || stop "$n/$iface is not DOWN"
  [ -z "$(sudo ip -n "$n" -o addr show dev "$iface")" ] ||
    stop "$n/$iface unexpectedly has an IP address"
done

for iface in ha-o0 ha-o1; do
  line="$(sudo ip -n "$observer" -o link show dev "$iface")"
  [[ "$line" == *"master br-ha0"* ]] || stop "$iface not attached to br-ha0"
done

echo "========== OBSERVER BRIDGE PORTS =========="
sudo ip netns exec "$observer" bridge link show

echo "========== VERIFY DEFAULT HOST NETWORK UNCHANGED =========="
[ "$(readlink /proc/self/ns/net)" = "$host_ns" ] || stop "Host namespace changed"
[ "$(ip -o link show)" = "$links_before" ] || stop "Host link inventory changed"
[ "$(ip -4 route show table main)" = "$routes_before" ] || stop "Host main IPv4 routes changed"
[ "$(ip -4 rule show)" = "$rules4_before" ] || stop "Host IPv4 policy rules changed"
[ "$(ip -6 rule show)" = "$rules6_before" ] || stop "Host IPv6 policy rules changed"
echo "HOST_SNAPSHOT: unchanged"
echo "RESULT: R2-B1 DOWN-ONLY LINK/BRIDGE CREATION PASS"
BASH
```

**Preconditions:** The same three accepted namespaces remain present, with exactly one loopback each, no namespace IPv4/IPv6 routes and no other links; sudo authentication works. No other lab objects should exist. The command snapshots the host's namespace, link inventory, main IPv4 routes and IPv4/IPv6 routing-policy rules before modifying anything.

**Modifications:** one observer-local unnumbered bridge `br-ha0`; veth `ha-o0` in observer paired with `ha-s0` in sender; veth `ha-o1` in observer paired with `ha-r0` in receiver; attach `ha-o0` and `ha-o1` to `br-ha0`. All are left DOWN. No IP address assignment, `link set up`, packet/flow generation, DNS, capture, host route/sysctl, firewall or NAT changes.

**Expected verification:** link counts sender=2, receiver=2, observer=4 including `lo`; all five new links report state DOWN and have no configured IP addresses; observer ports have master `br-ha0`; all three namespaces have no IPv4/IPv6 routes; host snapshot matches; `RESULT: R2-B1 DOWN-ONLY LINK/BRIDGE CREATION PASS`. A bridge member may be shown by `bridge link show` with forwarding disabled due to link down.

**Failure and rollback:** `set -Eeuo pipefail` and ERR trap stop on unexpected failure. **Do not rerun**: a failed command may have left a partial set of veth or bridge objects. Preserve output, inspect exact names and processes, then plan controlled deletion by owner after review. Deleting one veth endpoint also deletes its peer; only delete owned links after confirming scope. Do not delete the R2-A namespaces or touch physical/WARP/Docker/libvirt networking. WARP may autonomously change routing during the snapshot window; if host snapshots differ, stop and diagnose rather than blaming lab commands without evidence.

**Gate remaining:** R2-B1 PASS would validate only DOWN-only link/bridge existence and basic host preservation. It is **not** proof of isolation for active traffic. R2-B2 address/UP changes and R2-C static isolation tests need separate staged authorization, followed by R2-D bounded benign traffic only after isolation is proven. Packet capture in S3, B6-B2 packet-to-model work and enforcement remain unapproved.

---

## R2-B1 — Executed DOWN-only veth/bridge construction: PASS (2026-12-01)

**Source:** Operator-pasted output from the exact authorized guarded R2-B1 command. **Verdict: `R2_B1_DOWN_ONLY_LINKS_ACCEPTED` (engineering).** S2 as a whole remains **PARTIAL / NOT ACCEPTED**; R2-B2 link activation and IP assignment are **NOT AUTHORIZED**.

| Item | Operator-observed fact |
|---|---|
| Prechecks | Existing three namespaces contain only loopback, all namespace IPv4/IPv6 routes empty |
| Host identity | `net:[4026531833]` (before snapshot) |
| Bridge | Observer-local `br-ha0` created DOWN, unnumbered |
| Veth pair 1 | Sender `ha-s0@if3` DOWN ↔ observer `ha-o0@if2` DOWN |
| Veth pair 2 | Receiver `ha-r0@if4` DOWN ↔ observer `ha-o1@if2` DOWN |
| Sender links | Exactly 2: `lo`, `ha-s0`; both DOWN |
| Receiver links | Exactly 2: `lo`, `ha-r0`; both DOWN |
| Observer links | Exactly 4: `lo`, `br-ha0`, `ha-o0`, `ha-o1`; all DOWN |
| Bridge membership | `ha-o0` and `ha-o1` attached to `br-ha0`, both `state disabled`, `M-DOWN` |
| Network addressing | Script's new-link address and namespace route checks passed; no lab IP assigned |
| Host snapshots | `HOST_SNAPSHOT: unchanged` — host netns ID, link listing, main IPv4 routes and IPv4/IPv6 policy rules matched within R2-B1 script |
| Reported result | `RESULT: R2-B1 DOWN-ONLY LINK/BRIDGE CREATION PASS` |

**Interpretation:** DOWN-only, unnumbered L2 topology exists in the owned namespaces and the in-script checks passed. Displayed `@ifN` values denote peer interface indices, but the pairings are not independently established by the displayed names alone; verify cross-namespace `iflink` vs peer `ifindex` before activation. The bridge MAC matching one observer veth MAC is not automatically abnormal; don't infer a traffic path from the MAC alone.

**Not observed:** active forwarding, external isolation under link-up, IPv6 behavior, traffic, capture, packet-to-115-feature inference, enforcement, performance or scientific evidence.

### R2-C0 — Read-only ownership/route audit before any link activation

**Purpose:** Establish independent veth peer identity using kernel `ifindex`/`iflink`, review links/IPv4+IPv6 addresses/all-table routes and named-namespace processes, verify observer bridge membership and absence of host-visible lab endpoints. This is an **R0/R1 read-only inspection** of already approved objects; it does not create or activate anything.

```bash
bash <<'BASH'
set -Eeuo pipefail
sudo -v

echo "========== VERIFY VETH PEER CROSS-REFERENCES =========="
for item in \
  'hn-aiss-sender:ha-s0:hn-aiss-observer:ha-o0' \
  'hn-aiss-receiver:ha-r0:hn-aiss-observer:ha-o1'
do
  IFS=: read -r ns iface peer_ns peer_iface <<< "$item"
  our_index="$(sudo ip netns exec "$ns" cat "/sys/class/net/$iface/ifindex")"
  peer_link="$(sudo ip netns exec "$ns" cat "/sys/class/net/$iface/iflink")"
  peer_index="$(sudo ip netns exec "$peer_ns" cat "/sys/class/net/$peer_iface/ifindex")"
  our_link="$(sudo ip netns exec "$peer_ns" cat "/sys/class/net/$peer_iface/iflink")"
  echo "$ns/$iface (ifindex=$our_index, iflink=$peer_link) <-> $peer_ns/$peer_iface (ifindex=$peer_index, iflink=$our_link)"
  [ "$peer_link" = "$peer_index" ] && [ "$our_link" = "$our_index" ] || {
    echo "STOP: veth peer indices do not match"; exit 1;
  }
done

echo "========== NAMESPACE ADDRESS / ROUTE / PROCESS AUDIT =========="
for ns in hn-aiss-sender hn-aiss-receiver hn-aiss-observer; do
  echo "NAMESPACE: $ns"
  sudo ip -n "$ns" -br link
  sudo ip -n "$ns" -br -4 addr
  sudo ip -n "$ns" -br -6 addr
  echo "IPv4 routes:"
  sudo ip -n "$ns" -4 route show table all
  echo "IPv6 routes:"
  sudo ip -n "$ns" -6 route show table all
  echo "Namespace processes:"
  sudo ip netns pids "$ns"
done

echo "========== OBSERVER BRIDGE PORTS =========="
sudo ip netns exec hn-aiss-observer bridge link show

echo "========== HOST LAB-OBJECT LEAK CHECK =========="
if ip -o link show | grep -Eq '(^|[ :])(ha-s0|ha-r0|ha-o0|ha-o1|br-ha0)(@|:)'; then
  echo "STOP: lab interface unexpectedly visible in default host namespace"
  exit 1
fi
echo "PASS: no named lab interface in default host namespace"

echo "RESULT: R2-C0 READ-ONLY OWNERSHIP AUDIT PASS"
BASH
```

**Healthy:** exactly two cross-namespace peer-index matches; expected interfaces remain DOWN, no configured lab IP or unexpected routes; observer bridge has exactly the two intended ports; no host `ha-*`/`br-ha0` interface appears; no unexpected namespace processes; final `RESULT: R2-C0 READ-ONLY OWNERSHIP AUDIT PASS`. Note `ip route show table all` may display kernel local routes for built-in loopback if configured; interpret exact output, do not assume an empty table without checking. The audit checks interface names but not all conceivable external paths.

**Failure handling:** If any `iflink` mismatch, namespace routing, unexpected interface or process appears, stop, preserve output and don't configure IPs or enable links. No automatic rollback; all existing lab objects remain to be inspected. Some `sudo ip netns pids` output may legitimately show a namespace resident process; investigate rather than terminating unrelated work.

**Side effects:** Reads Linux sysfs/netns state, addresses/routes and bridge ports with sudo. No packet transmission, interface activation, root namespace mutation, Git worktree modification, or host firewall/VPN changes. The only expected host-side effect is sudo authentication logging.

**Next gate:** On PASS, separately review authorization for R2-B2 (assign only `10.250.42.10/24` and `10.250.42.20/24` and bring approved lab links UP), followed by independent static isolation verification R2-C before any bounded benign traffic R2-D. R2-B2 **not yet authorized**.

---

## R2-C0 — Independent read-only topology ownership audit: PASS (2026-12-01)

**Source:** Operator-pasted output of the prescribed R2-C0 `ifindex/iflink`, netns link/address/route/process, bridge and host lab-name checks. **Verdict: `R2_C0_OWNERSHIP_AUDIT_ACCEPTED` for the inactive topology; active-state isolation is NOT YET VERIFIED.**

| Check | Observed result |
|---|---|
| Sender veth peer | `hn-aiss-sender/ha-s0 (ifindex=2, iflink=3)` ↔ `hn-aiss-observer/ha-o0 (ifindex=3, iflink=2)` |
| Receiver veth peer | `hn-aiss-receiver/ha-r0 (ifindex=2, iflink=4)` ↔ `hn-aiss-observer/ha-o1 (ifindex=4, iflink=2)` |
| Sender links | `lo` DOWN, `ha-s0@if3` DOWN |
| Receiver links | `lo` DOWN, `ha-r0@if4` DOWN |
| Observer links | `lo`, `br-ha0`, `ha-o0@if2`, `ha-o1@if2`, all DOWN |
| IPv4 addresses | None printed for lab interfaces |
| IPv6 addresses | None printed for lab interfaces |
| IPv4/IPv6 routes (table all) | No entries printed for any of the three netns |
| Namespace PIDs | Empty for sender, receiver and observer at inspection time |
| Bridge | `ha-o0` and `ha-o1` are only listed members; each `state disabled` and `M-DOWN` |
| Host lab interface-name check | `PASS: no named lab interface in default host namespace` |
| Operator script verdict | `RESULT: R2-C0 READ-ONLY OWNERSHIP AUDIT PASS` |

**Interpretation and limits:** Independent kernel cross-references positively validate both intended veth relationships across network namespaces and absence of named host-side lab interfaces in the checked output. There is no observed IPv4/IPv6 configured routing in the lab; no processes or traffic. This audit does **not** demonstrate link-up IPv6 behavior, packet forwarding, host/WARP separation under active traffic, or packet-capture correctness. The `ifindex` value of 2 in two different namespaces is normal: interface indices are namespace-local.

### Next proposed R2-B2 — Address and activate lab links (NOT YET AUTHORIZED)

**Bounded proposed actions:** In the existing R2-A namespaces and R2-B1 interfaces only, assign `10.250.42.10/24` to sender's `ha-s0` and `10.250.42.20/24` to receiver's `ha-r0`; bring up sender/receiver loopback, endpoint veth, observer `br-ha0`, and observer `ha-o0`/`ha-o1` only. The bridge itself stays without IPv4/IPv6 application address. No lab default gateway, DNS forwarding, host route/policy changes, WARP/WLAN link, `iptables`/`nft`, NAT, or attachment to Docker/libvirt.

**Sequence after separate explicit approval:** Revalidate existing namespace/link ownership and lab process absence, take pre-change host network snapshots, assign only the two IPv4 addresses, bring up only named lab links, verify exact assigned addresses, namespace IPv4/IPv6 routes, host lab-name absence and host snapshots. Stop on first unexpected condition and **do not generate deliberate packet probes** before separate R2-C active-state isolation review.

**Important side effect:** Bringing up IPv6-enabled links may automatically generate IPv6 link-local addressing and kernel neighbor discovery or duplicate-address-detection traffic within the virtual segment. Therefore "no traffic of any kind" cannot be guaranteed by R2-B2 unless IPv6 behavior is explicitly controlled and verified. No IPv6 global address/default route or host uplink is intended. Do not silently disable IPv6 or change sysctls; any such changes require review and must be namespace-local.

**Stop/rollback:** If creation/configuration is partial, preserve output and do not rerun. A future scoped rollback must first inspect which exact IPs/links were changed, delete only assigned lab addresses and take down only approved lab links. Preserve the three namespaces and their R2-B1 veth/bridge objects unless a separately reviewed teardown is needed. Never reset host WARP, firewall or unrelated network devices.

**Gate boundary:** R2-B2 is **PROPOSED / NOT AUTHORIZED**. Passing R2-B2 would not accept S2; R2-C active-state static isolation and R2-D bounded benign traffic remain necessary, each independently gated. No S3 passive capture, B6-B2 inference, synthetic OOD or enforcement is authorized by R2-C0.

---

## R2-B2 — Owner-approved lab-only IP assignment and link activation (2026-12-01)

**Authorization:** After R2-C0 ownership audit PASSED, the project owner responded `yeah lets go` to a narrowly described R2-B2 step: assign the exact two endpoint IPv4 addresses and bring UP only the existing sender, receiver and observer interfaces. **Scope explicitly excludes** traffic probes, packet capture, host Wi-Fi/WARP, Docker/libvirt, host firewall/NAT, B6-B2 live feature inference or synthetic OOD. R2-B2 is **AUTHORIZED / EXECUTION PENDING**, not yet verified as a PASS.

### Operator procedure — execute once, preserve output

```bash
bash <<'BASH'
set -Eeuo pipefail
trap 'rc=$?; echo "RESULT: R2-B2 STOP/FAIL (exit $rc at line $LINENO); preserve partial state and DO NOT rerun" >&2' ERR
stop() { echo "STOP: $*" >&2; exit 1; }

s=hn-aiss-sender
r=hn-aiss-receiver
o=hn-aiss-observer

echo "========== R2-B2 PRECHECK =========="
sudo -v || exit 1
for ns in "$s" "$r" "$o"; do
  [ -e "/run/netns/$ns" ] || stop "Missing namespace $ns"
  [ -z "$(sudo ip netns pids "$ns")" ] || stop "Unexpected process inside $ns"
  [ -z "$(sudo ip -n "$ns" -4 route show table all)" ] || stop "Unexpected IPv4 routes in $ns"
  [ -z "$(sudo ip -n "$ns" -6 route show table all)" ] || stop "Unexpected IPv6 routes in $ns"
done

for spec in "$s:2:ha-s0" "$r:2:ha-r0" "$o:4:br-ha0"; do
  IFS=: read -r ns expected iface <<< "$spec"
  actual="$(sudo ip -n "$ns" -o link show | wc -l)"
  [ "$actual" -eq "$expected" ] || stop "$ns link count: $actual (expected $expected)"
  sudo ip -n "$ns" link show dev "$iface" >/dev/null
done

for spec in "$s:ha-s0" "$r:ha-r0" "$o:br-ha0" "$o:ha-o0" "$o:ha-o1"; do
  IFS=: read -r ns iface <<< "$spec"
  line="$(sudo ip -n "$ns" -o link show dev "$iface")"
  [[ "$line" == *"state DOWN"* ]] || stop "$ns/$iface is not DOWN"
  [ -z "$(sudo ip -n "$ns" -o addr show dev "$iface")" ] || stop "$ns/$iface has an address"
done
for iface in ha-o0 ha-o1; do
  [[ "$(sudo ip -n "$o" -o link show dev "$iface")" == *"master br-ha0"* ]] ||
    stop "Missing bridge membership for $iface"
done

host_ns="$(readlink /proc/self/ns/net)"
host_links="$(ip -o link show)"
host_routes="$(ip -4 route show table main)"
host_rules4="$(ip -4 rule show)"
host_rules6="$(ip -6 rule show)"
echo "PRECHECK: existing namespaces/links DOWN, unnumbered, no routes or lab PIDs"
echo "HOST_NETNS: $host_ns"

echo "========== ASSIGN TWO LAB IPv4 ADDRESSES ONLY =========="
sudo ip -n "$s" addr add 10.250.42.10/24 dev ha-s0
sudo ip -n "$r" addr add 10.250.42.20/24 dev ha-r0

echo "========== ACTIVATE APPROVED LAB LINKS ONLY =========="
sudo ip -n "$o" link set dev br-ha0 up
sudo ip -n "$o" link set dev ha-o0 up
sudo ip -n "$o" link set dev ha-o1 up
sudo ip -n "$s" link set dev lo up
sudo ip -n "$r" link set dev lo up
sudo ip -n "$o" link set dev lo up
sudo ip -n "$s" link set dev ha-s0 up
sudo ip -n "$r" link set dev ha-r0 up

echo "========== VERIFY LAB ADDRESS / ROUTES / LINK STATES =========="
for spec in "$s:ha-s0:10.250.42.10/24" "$r:ha-r0:10.250.42.20/24"; do
  IFS=: read -r ns iface address <<< "$spec"
  sudo ip -n "$ns" -br link show dev "$iface"
  out="$(sudo ip -n "$ns" -o -4 addr show dev "$iface")"
  echo "$out"
  [[ "$out" == *"inet $address "* ]] || stop "Expected IPv4 address missing on $ns/$iface"
  [ "$(printf '%s\n' "$out" | grep -c ' inet ')" -eq 1 ] || stop "Unexpected extra IPv4 address"
done

for ns in "$s" "$r" "$o"; do
  echo "NAMESPACE: $ns"
  sudo ip -n "$ns" -br link
  sudo ip -n "$ns" -br -6 addr
  echo "IPv4 routes (all tables):"
  sudo ip -n "$ns" -4 route show table all
  echo "IPv6 routes (all tables):"
  sudo ip -n "$ns" -6 route show table all
  if sudo ip -n "$ns" -4 route show table all | grep -Eq '^default '; then
    stop "Unexpected IPv4 default route in $ns"
  fi
  if sudo ip -n "$ns" -6 route show table all | grep -Eq '^default '; then
    stop "Unexpected IPv6 default route in $ns"
  fi
done

echo "========== OBSERVER BRIDGE MEMBERS =========="
sudo ip netns exec "$o" bridge link show

echo "========== VERIFY HOST SNAPSHOT =========="
[ "$(readlink /proc/self/ns/net)" = "$host_ns" ] || stop "Host network namespace changed"
[ "$(ip -o link show)" = "$host_links" ] || stop "Host link inventory changed"
[ "$(ip -4 route show table main)" = "$host_routes" ] || stop "Host IPv4 main routes changed"
[ "$(ip -4 rule show)" = "$host_rules4" ] || stop "Host IPv4 rules changed"
[ "$(ip -6 rule show)" = "$host_rules6" ] || stop "Host IPv6 rules changed"
if ip -o link show | grep -Eq '(^|[ :])(ha-s0|ha-r0|ha-o0|ha-o1|br-ha0)(@|:)'; then
  stop "Unexpected lab interface visible in host namespace"
fi
echo "HOST_SNAPSHOT: unchanged"
echo "RESULT: R2-B2 LAB ADDRESS/LINK ACTIVATION PASS"
BASH
```

**Why / expected result:** Confirm all namespaces persist, no resident processes, exact link counts, all lab links DOWN/unaddressed, no IPv4/IPv6 routes, and observer bridge ownership. Snapshot default-host namespace identity, link list, main IPv4 routes and IPv4+IPv6 policy rules. Assign `10.250.42.10/24` to `hn-aiss-sender/ha-s0` and `10.250.42.20/24` to `hn-aiss-receiver/ha-r0`. Bring UP only `br-ha0`, `ha-o0`, `ha-o1`, and `lo` and approved endpoint links in the owned namespaces. Confirm the two exact addresses, inspect all-table IPv4/IPv6 routes and bridge membership, detect any IPv4/IPv6 default route, verify unchanged sampled host links/routes/rules and absence of host lab interface. Print PASS only at the end.

**Expected IPv4:** a connected `10.250.42.0/24` route in sender and receiver with corresponding local routes in the local tables. No default route. The observer bridge remains **without an intentionally assigned L3 address**.

**IPv6 behavior:** UP interfaces can auto-assign `fe80::/64` link-local IPv6 addresses and emit kernel control frames/DAD/neighbor discovery within the isolated bridge. This is not deliberate traffic injection; inspect observed IPv6 addresses/routes and **no IPv6 default route**. No IPv6 disabling or sysctl change is authorized. The inspection does not claim absolutely zero frames on the new segment.

**Failure handling:** If any precheck, command or postcondition fails, **do not rerun** (some addresses/links may already have changed). Preserve all output, inspect exact partial state and propose a bounded rollback of the two assigned addresses and only created lab link-UP states; keep accepted namespaces and veth/bridge for diagnosis. The script does not auto-delete/auto-flush anything. NetworkManager/WARP may asynchronously change host routing; if the host snapshot differs, do not assume root cause without checking.

**Postcondition limitations:** A PASS verifies the requested configuration and checked host snapshot but **does not prove active isolation or safe network transport**. A separate R2-C1 **read-only** audit must inspect all namespace IPv4/IPv6 addresses, routes, rules, host/bridge ownership, WARP routing policy, IPv6 behavior and route-get outcomes before any deliberately generated benign packets (R2-D). S3 capture, actual packet-to-ML pipeline and enforcement remain unauthorized.

---

## R2-B2 — Lab-only address assignment and link activation: PASS (2026-12-01)

**Source:** Operator-provided full output of the previously authorized R2-B2 one-shot command. **Decision: `R2_B2_LAB_ACTIVATION_ACCEPTED` for engineering configuration only; S2 remains PARTIAL / NOT ACCEPTED.**

| Check | Operator-observed evidence |
|---|---|
| Preconditions | Three existing namespaces and links DOWN/unaddressed/no routes or PIDs; host namespace `net:[4026531833]` |
| Sender | `hn-aiss-sender/ha-s0` UP, LOWER_UP, `10.250.42.10/24` |
| Receiver | `hn-aiss-receiver/ha-r0` UP, LOWER_UP, `10.250.42.20/24` |
| Observer | `br-ha0`, `ha-o0`, `ha-o1` UP/LOWER_UP; bridge ports now `state forwarding` |
| Loopbacks | UP in all three namespaces |
| IPv4 routes | Sender and receiver: connected `10.250.42.0/24`, own local/broadcast and loopback routes; observer: loopback only |
| IPv6 | Kernel-assigned `fe80::/64` link-local addresses on lab links with link-local/multicast routes and loopback; no IPv6 default |
| Observer IPv6 detail | `br-ha0` and `ha-o0` both `fe80::dce3:7eff:fe08:44c6/64` (they share MAC); `ha-o1` `fe80::f800:3ff:fe82:e0c6/64` |
| Host | In-script host namespace/link/main IPv4 routes/IPv4+IPv6 rules snapshot unchanged; named lab interfaces absent in host |
| Final output | `RESULT: R2-B2 LAB ADDRESS/LINK ACTIVATION PASS` |

**Interpretation:** Lab virtual links are now administratively and operationally UP and have the expected IPv4 endpoints. The observer bridge has **no IPv4 address** but does have automatically created IPv6 link-local addressing. Shared observer bridge/port MAC implies a shared link-local IPv6 address; note this for later IPv6 neighbor/source-choice review and do not describe the bridge as wholly unnumbered.

**Limitations:** No independent post-activation isolation test or deliberate packet connectivity probe performed yet. No evidence of external path or of complete inaccessibility. Linux kernel may generate IPv6 link-local/DAD traffic on activation; this does not count as a user-authorized test flow. No new packet capture, research ML inference, synthetic OOD or network enforcement.

### R2-C1 — Independent active-state route and namespace boundary audit (READ-ONLY)

**Purpose:** Independently inspect the now-live lab network, IPv4/IPv6 routing/policy rules, expected addresses and bridge membership, and run kernel FIB route lookups for both lab endpoints and sample external destinations. **This command performs no network transmission.**

```bash
bash <<'BASH'
set -Eeuo pipefail
stop() { echo "STOP: $*" >&2; exit 1; }
sudo -v || exit 1

s=hn-aiss-sender
r=hn-aiss-receiver
o=hn-aiss-observer

echo "========== VERIFY LIVE LAB DEVICES / IPv4 =========="
for spec in "$s:ha-s0:10.250.42.10/24" "$r:ha-r0:10.250.42.20/24"; do
  IFS=: read -r ns iface address <<< "$spec"
  link="$(sudo ip -n "$ns" -o link show dev "$iface")"
  [[ "$link" == *"UP,LOWER_UP"* ]] ||
    stop "$ns/$iface not UP with LOWER_UP"
  ipv4="$(sudo ip -n "$ns" -o -4 addr show dev "$iface")"
  [[ "$ipv4" == *"inet $address "* ]] ||
    stop "$ns/$iface does not have expected IPv4 address"
  echo "$ns/$iface $address: UP/LOWER_UP"
done
for iface in br-ha0 ha-o0 ha-o1; do
  link="$(sudo ip -n "$o" -o link show dev "$iface")"
  [[ "$link" == *"UP,LOWER_UP"* ]] || stop "$o/$iface not UP/LOWER_UP"
  if [ -n "$(sudo ip -n "$o" -o -4 addr show dev "$iface")" ]; then
    stop "$o/$iface unexpectedly has IPv4 address"
  fi
done
echo "PASS: named lab interfaces UP; observer ports and bridge lack IPv4"

echo "========== NAMESPACE ROUTES, POLICY RULES, IPv6 =========="
for ns in "$s" "$r" "$o"; do
  echo "NAMESPACE: $ns"
  echo "IPv4 ALL TABLES:"
  route4="$(sudo ip -n "$ns" -4 route show table all)"
  printf '%s\n' "$route4"
  echo "IPv6 ALL TABLES:"
  route6="$(sudo ip -n "$ns" -6 route show table all)"
  printf '%s\n' "$route6"
  if printf '%s\n' "$route4" "$route6" | grep -Eq '^default([[:space:]]|$)'; then
    stop "$ns has a default route"
  fi
  echo "IPv4 rules:"; sudo ip -n "$ns" -4 rule show
  echo "IPv6 rules:"; sudo ip -n "$ns" -6 rule show
  echo "IPv6 addresses:"; sudo ip -n "$ns" -br -6 addr
  echo "Netns processes:"; sudo ip netns pids "$ns"
done

echo "========== ROUTE LOOKUPS (NO PACKETS TRANSMITTED) =========="
for spec in "$s:10.250.42.20:ha-s0" "$r:10.250.42.10:ha-r0"; do
  IFS=: read -r ns target iface <<< "$spec"
  result="$(sudo ip -n "$ns" -4 route get "$target")" ||
    stop "No connected route from $ns to $target"
  echo "$ns -> $target: $result"
  [[ "$result" == *"dev $iface"* ]] ||
    stop "Unexpected route interface for $ns -> $target"
done

for ns in "$s" "$r" "$o"; do
  if result="$(sudo ip -n "$ns" -4 route get 1.1.1.1 2>&1)"; then
    stop "$ns unexpectedly has an IPv4 route to external destination: $result"
  fi
  echo "$ns: external IPv4 route lookup failed as intended"
  if result="$(sudo ip -n "$ns" -6 route get 2606:4700:4700::1111 2>&1)"; then
    stop "$ns unexpectedly has an IPv6 route to external destination: $result"
  fi
  echo "$ns: external IPv6 route lookup failed as intended"
done

echo "========== BRIDGE OWNERSHIP =========="
sudo ip netns exec "$o" bridge link show

echo "========== HOST LAB-NAME LEAK CHECK =========="
if ip -o link show | grep -Eq '(^|[ :])(ha-s0|ha-r0|ha-o0|ha-o1|br-ha0)(@|:)'; then
  stop "A named lab interface is visible in host namespace"
fi
echo "PASS: no named lab interface in host namespace"
echo "RESULT: R2-C1 STATIC ACTIVE-ISOLATION AUDIT PASS"
BASH
```

**Expected:** Sender/receiver addresses match, endpoint and observer lab links UP/LOWER_UP, observer bridge and ports have no IPv4 address, no lab IPv4/IPv6 default routes, endpoint `ip route get` to the peer selects respective veth, sample external IPv4 and IPv6 lookups fail in all 3 namespaces, and host has no named lab interface. Review IPv6 link-local and policy route output; do not infer global isolation solely from checking two external addresses. A PASS is an evidence checkpoint, not full S2 acceptance.

**Failure meaning:** Any unexpected external route, custom policy route, host lab interface or wrong bridge port is a STOP before traffic. Failed lookups can reflect command/kernel errors, so interpret with printed routing tables rather than treating failure alone as conclusive evidence. No automatic rollback or re-execution of R2-B2; preserve current lab state for diagnosis.

**Side effects:** sudo may log authorization; commands read kernel/link/routing data and perform only FIB lookups. No `ping`, `curl`, PCAP capture, interface or firewall changes. R2-D active traffic still requires a later explicit gate decision.

---

## R2-C1 — Independent ACTIVE-state static isolation audit: PASS (2026-12-01)

**Source:** Operator-pasted output from the previously prescribed R2-C1 read-only namespace, interface, all-table route, rule, kernel FIB, and bridge audit. **Verdict:** `R2_C1_STATIC_ACTIVE_ISOLATION_ACCEPTED`, limited to the inspected active configuration and lookup targets. **S2 overall remains PARTIAL; no deliberate traffic has yet been tested.**

| Tested condition | Operator-observed result |
|---|---|
| Sender | `hn-aiss-sender/ha-s0` UP/LOWER_UP, `10.250.42.10/24` |
| Receiver | `hn-aiss-receiver/ha-r0` UP/LOWER_UP, `10.250.42.20/24` |
| Observer | All three lab links UP/LOWER_UP, no IPv4 address on observer bridge/ports |
| Sender IPv4 FIB lookup for receiver | `10.250.42.20 dev ha-s0 src 10.250.42.10 uid 0` |
| Receiver IPv4 FIB lookup for sender | `10.250.42.10 dev ha-r0 src 10.250.42.20 uid 0` |
| Sender/receiver IPv4 routes | Only the lab-connected `10.250.42.0/24`, local, broadcast, and loopback |
| Observer IPv4 routes | Loopback local routes only |
| IPv4 and IPv6 policy rules | Standard local/main/default rules; no custom lab policy rule reported |
| IPv4 external FIB lookup `1.1.1.1` | Failed as intended in all three lab namespaces |
| IPv6 external FIB lookup `2606:4700:4700::1111` | Failed as intended in all three lab namespaces |
| IPv4/IPv6 default routes | None in all three namespace all-table inventories |
| IPv6 addresses/routes | Automatic `fe80::/64` link-local and multicast, `::1` local; observer `br-ha0` and `ha-o0` share link-local `fe80::dce3:7eff:fe08:44c6/64` |
| Observer bridge ownership | Exactly `ha-o0` and `ha-o1` attached to `br-ha0`, both `state forwarding` |
| Namespace processes | No processes reported by `ip netns pids` |
| Host-visible lab names | No named lab interface detected in default host namespace |
| Exact script outcome | `RESULT: R2-C1 STATIC ACTIVE-ISOLATION AUDIT PASS` |

**Interpretation:** The kernel's routing configuration and connected-route lookups agree with the intended sender↔observer↔receiver L2 design; there is no normal IPv4/IPv6 global external forwarding path in these namespaces according to the inspected tables and policy rules, and no host-visible lab interface was detected. R2-C1 checks **routing intent**, not packet delivery or every potential kernel/network-device behavior. This is **not** a general proof against all escape paths or a claim that WARP policy has been modified.

**IPv6 observation:** The automatically assigned link-local on observer `br-ha0` duplicates the link-local on `ha-o0` (their link MAC addresses match); no IPv6 default route is present. Do not interpret this as an external connection. Before any observer-targeted IPv6 service/test, evaluate the duplicate link-local/source selection issue separately. The proposed bounded test below is IPv4 only.

### Proposed R2-D1 — Owned internal IPv4 connectivity only (requires separate approval)

**Purpose:** Generate a tiny bounded number of actual benign ICMP echo request/reply packets between the two explicitly owned lab IPs, in both directions, to verify L2/L3 data-plane function after static routing checks.

**Requested scope, not yet authorized:** execute `sudo ip netns exec hn-aiss-sender ping -n -c 3 -W 2 -I ha-s0 10.250.42.20`, then `sudo ip netns exec hn-aiss-receiver ping -n -c 3 -W 2 -I ha-r0 10.250.42.10`, only after prechecks revalidate exact endpoints and lack of default routes. Record ping loss/RTT, after-test interface packet counters and observer bridge membership. No connection to external IPv4/IPv6 destination, no ARP spoofing, scanning, attack payload, monitor/capture, or process that outlives the command. ARP and kernel IPv6 control frames inside the lab may accompany the pings.

**Success criteria:** all three requested echo replies in each direction, zero packet loss (under the test conditions), expected lab interfaces selected and lab veth/bridge counters increase. Packet count differences due to ARP/IPv6 control must be distinguished from ICMP and not overinterpreted. A successful ping does **not independently prove** absence of egress on the physical NIC; the topology/route evidence remains necessary and the independent no-uplink acceptance evidence must be checked before marking S2 fully accepted.

**Failure criteria:** no replies, unexpected target/interface, changes in host links/routes or evidence of external forwarding. If anomalous, STOP; do not turn on packet capture or modify host WARP/firewall as a workaround. Keep lab objects and review exact counters and routes before any rollback.

**Authorization:** `R2-D1` is **PROPOSED / NOT AUTHORIZED** as of this checkpoint. The owner must separately approve only these bounded owned ICMP probes before receiving an executable one-shot block. Later S2 final teardown/reproducibility checks and S3 passive capture remain separate gates.

---

## R2-D1 — Bounded owned IPv4 ping explicitly authorized (2026-12-01)

**Owner authorization:** After `R2_C1_STATIC_ACTIVE_ISOLATION_ACCEPTED`, user responded `yeah lets go` to R2-D1. **Scope:** Exactly three IPv4 ICMP echo requests from sender `10.250.42.10` to receiver `10.250.42.20`, followed by three in the reverse direction; bind to `ha-s0` and `ha-r0`. Routine kernel ARP/IPv6 control traffic may accompany the test. **R2-D1 EXECUTION PENDING**, not yet an observed PASS.

### One-shot operator command

```bash
bash <<'BASH'
set -Eeuo pipefail
export LC_ALL=C
trap 'rc=$?; echo "RESULT: R2-D1 STOP/FAIL (exit $rc, line $LINENO). Preserve output; do not rerun." >&2' ERR
stop() { echo "STOP: $*" >&2; exit 1; }

s=hn-aiss-sender
r=hn-aiss-receiver
o=hn-aiss-observer

echo "========== SCOPE / ROUTE PRECHECK =========="
sudo -v || exit 1
command -v ping >/dev/null || stop "ping unavailable"
for ns in "$s" "$r" "$o"; do
  [ -e "/run/netns/$ns" ] || stop "Missing namespace $ns"
  [ -z "$(sudo ip netns pids "$ns")" ] || stop "Unexpected process in $ns"
  if sudo ip -n "$ns" -4 route show table all | grep -Eq '^default([[:space:]]|$)'; then
    stop "Unexpected IPv4 default route in $ns"
  fi
  if sudo ip -n "$ns" -6 route show table all | grep -Eq '^default([[:space:]]|$)'; then
    stop "Unexpected IPv6 default route in $ns"
  fi
  if sudo ip -n "$ns" -4 route get 1.1.1.1 >/dev/null 2>&1; then
    stop "External IPv4 route unexpectedly exists in $ns"
  fi
  if sudo ip -n "$ns" -6 route get 2606:4700:4700::1111 >/dev/null 2>&1; then
    stop "External IPv6 route unexpectedly exists in $ns"
  fi
done

for spec in "$s:ha-s0:10.250.42.10/24:10.250.42.20" \
            "$r:ha-r0:10.250.42.20/24:10.250.42.10"; do
  IFS=: read -r ns dev addr peer <<< "$spec"
  [[ "$(sudo ip -n "$ns" -o -4 addr show dev "$dev")" == *"inet $addr "* ]] ||
    stop "IPv4 address mismatch on $ns/$dev"
  [[ "$(sudo ip -n "$ns" -o link show dev "$dev")" == *"UP,LOWER_UP"* ]] ||
    stop "$ns/$dev not operational"
  route="$(sudo ip -n "$ns" -4 route get "$peer")" ||
    stop "No connected route in $ns"
  [[ "$route" == *"dev $dev"* ]] || stop "Wrong peer route in $ns"
  echo "ROUTE_OK: $ns -> $peer via $dev"
done

ports="$(sudo ip netns exec "$o" bridge link show)"
echo "$ports"
[ "$(printf '%s\n' "$ports" | grep -c 'master br-ha0')" -eq 2 ] ||
  stop "Bridge does not have exactly two ports"
for dev in ha-o0 ha-o1; do
  [[ "$(sudo ip -n "$o" -o link show dev "$dev")" == *"master br-ha0"* ]] ||
    stop "$dev not in observer bridge"
done
if ip -o link show | grep -Eq '(^|[ :])(ha-s0|ha-r0|ha-o0|ha-o1|br-ha0)(@|:)'; then
  stop "Lab interface unexpectedly visible in default host namespace"
fi

host_ns="$(readlink /proc/self/ns/net)"
host_links="$(ip -o link show)"
host_routes="$(ip -4 route show table main)"
host_rule4="$(ip -4 rule show)"
host_rule6="$(ip -6 rule show)"

echo "========== BEFORE LAB INTERFACE COUNTERS =========="
baseline="$(
  for item in "$s:ha-s0" "$r:ha-r0" "$o:ha-o0" "$o:ha-o1"; do
    IFS=: read -r ns dev <<< "$item"
    rx="$(sudo ip netns exec "$ns" cat "/sys/class/net/$dev/statistics/rx_packets")"
    tx="$(sudo ip netns exec "$ns" cat "/sys/class/net/$dev/statistics/tx_packets")"
    printf '%s %s %s %s\n' "$ns" "$dev" "$rx" "$tx"
  done
)"
printf '%s\n' "$baseline"

echo "========== SENDER -> RECEIVER (3 OWNED ICMP REQUESTS) =========="
output="$(sudo ip netns exec "$s" ping -4 -n -c 3 -W 2 -w 10 -I ha-s0 10.250.42.20 2>&1)" || {
  printf '%s\n' "$output"; stop "Sender ICMP test failed";
}
printf '%s\n' "$output"
grep -Eq '3 packets transmitted, 3 received, 0% packet loss' <<< "$output" ||
  stop "Sender did not receive all 3 replies"

echo "========== RECEIVER -> SENDER (3 OWNED ICMP REQUESTS) =========="
output="$(sudo ip netns exec "$r" ping -4 -n -c 3 -W 2 -w 10 -I ha-r0 10.250.42.10 2>&1)" || {
  printf '%s\n' "$output"; stop "Receiver ICMP test failed";
}
printf '%s\n' "$output"
grep -Eq '3 packets transmitted, 3 received, 0% packet loss' <<< "$output" ||
  stop "Receiver did not receive all 3 replies"

echo "========== AFTER LAB INTERFACE COUNTER DELTAS =========="
while read -r ns dev old_rx old_tx; do
  rx="$(sudo ip netns exec "$ns" cat "/sys/class/net/$dev/statistics/rx_packets")"
  tx="$(sudo ip netns exec "$ns" cat "/sys/class/net/$dev/statistics/tx_packets")"
  drx=$((rx - old_rx))
  dtx=$((tx - old_tx))
  echo "$ns/$dev RX_DELTA=$drx TX_DELTA=$dtx"
  [ "$drx" -gt 0 ] && [ "$dtx" -gt 0 ] ||
    stop "No RX/TX increase on $ns/$dev"
done <<< "$baseline"

echo "========== HOST POST-CHECK =========="
[ "$(readlink /proc/self/ns/net)" = "$host_ns" ] || stop "Host netns changed"
[ "$(ip -o link show)" = "$host_links" ] || stop "Host link inventory changed"
[ "$(ip -4 route show table main)" = "$host_routes" ] || stop "Host main IPv4 routes changed"
[ "$(ip -4 rule show)" = "$host_rule4" ] || stop "Host IPv4 rules changed"
[ "$(ip -6 rule show)" = "$host_rule6" ] || stop "Host IPv6 rules changed"
echo "HOST_SNAPSHOT: unchanged"
echo "RESULT: R2-D1 OWNED BIDIRECTIONAL ICMP PASS"
BASH
```

**Preconditions:** All three existing namespaces, no resident lab processes, no IPv4/IPv6 default routes, external example FIB destinations rejected, exact endpoint addresses/UP links and connected peer routes, two observer bridge ports, no host-visible lab-named interface. Host namespace/link/main IPv4 routes/IPv4+IPv6 policy rules snapshotted.

**Traffic and acceptance:** Sequential `ping -4 -n -c 3 -W 2 -w 10 -I <approved-device> <owned-target>` only, one direction then the other. Each must report **3 transmitted, 3 received, 0% packet loss**. Before/after RX/TX counters must increase on the two endpoint and two observer veth devices; counter deltas include ARP/IPv6 control, not exclusively ICMP. Check host snapshot unchanged. A failure after the first ping does not authorize a rerun.

**Boundaries:** No external destination ping, capture/PCAP, scanning, attack, firewall/route/namespace modifications, B6-B2 live ML inference or enforcement. A successful internal ping validates owned packet delivery but is not independent proof that no traffic leaked to Wi-Fi/WARP. S2 remains open pending no-uplink validation and safe teardown/reproducibility plan.

**Failure handling:** STOP, preserve whole output and existing lab objects, and do not rerun without explicit review; no automatic rollback. Asynchronous WARP/NetworkManager policy changes could cause a host snapshot mismatch independent of the lab. No raw log is written automatically; operator terminal output is the evidence source.

---

## R2-D1 — Operator-executed bounded owned bidirectional IPv4 ICMP: PASS (2026-12-01)

**Source:** Operator-pasted full terminal output from the previously authorized single-run R2-D1 script. **Engineering verdict: `R2_D1_OWNED_BIDIRECTIONAL_ICMP_ACCEPTED`.** `CONTROLLED_LAPTOP_LAB_ACCEPTED` is still **NOT ACCEPTED** pending independent no-uplink/topology evidence and teardown/reproducibility review.

| Criterion | Observed |
|---|---|
| Scope/route prechecks | Passed: all three named namespaces, no unexpected process/default routes/external route, expected peer `ip route get`, exactly two bridge members, no named host lab interface |
| Sender→receiver | Target `10.250.42.20` from `10.250.42.10` via `ha-s0`; `3 transmitted, 3 received, 0% packet loss` |
| Sender→receiver echo RTT | min `0.051 ms`, avg `0.061 ms`, max `0.083 ms`, mdev `0.015 ms` |
| Receiver→sender | Target `10.250.42.10` from `10.250.42.20` via `ha-r0`; `3 transmitted, 3 received, 0% packet loss` |
| Receiver→sender echo RTT | min `0.039 ms`, avg `0.046 ms`, max `0.057 ms`, mdev `0.007 ms` |
| Sender `ha-s0` counters | Baseline RX/TX `42/14`, delta `+7/+7` |
| Receiver `ha-r0` counters | Baseline RX/TX `40/14`, delta `+7/+7` |
| Observer `ha-o0` counters | Baseline RX/TX `14/42`, delta `+7/+7` |
| Observer `ha-o1` counters | Baseline RX/TX `14/40`, delta `+7/+7` |
| Host link/main IPv4 route/IPv4+IPv6 policy snapshot | `HOST_SNAPSHOT: unchanged` |
| Script final marker | `RESULT: R2-D1 OWNED BIDIRECTIONAL ICMP PASS` |

**Interpretation:** Data-plane transmission of the approved **six ICMP echo requests**, plus their replies, succeeded on a single-laptop virtual link/bridge arrangement. The 7-frame deltas on each lab veth are consistent with ICMP+ARP and possibly background kernel control frames; they are **not a protocol-level packet classification** without capture. The observed sub-millisecond ping RTT samples are a small local connectivity check, **not** HomeNet-AiSS IDS detection latency or an RQ4 publication measurement. No public endpoint was deliberately probed.

**Limitations:** A host link/routing snapshot alone does not establish *zero physical NIC leakage*. No contemporaneous physical NIC capture or trace was collected. Neither B5 passive capture, 115-feature packet-to-model inference, simulated policy action, synthetic OOD, nor real blocking was exercised by R2-D1. Existing generated lab traffic must not be retested without separate authorization.

### R2-D2 — Read-only no-uplink topology and neighbor review (next operator block)

**Purpose:** Reinspect actual host network membership and host route lookups for the lab addresses, revalidate exact cross-namespace veth peer identities, inspect observer bridge learned forwarding database (FDB) and endpoint ARP/neighbor entries produced by R2-D1, and verify absence of default routes in all three namespaces. No packet transmission; `ip route get` uses FIB queries only.

```bash
bash <<'BASH'
set -Eeuo pipefail
stop() { echo "STOP: $*" >&2; exit 1; }
sudo -v || exit 1

echo "========== HOST NAMESPACE / EXTERNAL INTERFACES =========="
readlink /proc/self/ns/net
ip -br link
echo "HOST VETH / BRIDGE PORT INVENTORY:"
ip -d -br link show type veth
bridge link show
echo "HOST ROUTES TO PROPOSED LAB IPs (FIB LOOKUP ONLY):"
ip -4 route get 10.250.42.10 || true
ip -4 route get 10.250.42.20 || true
echo "HOST IPV4 POLICY RULES:"
ip -4 rule show
echo "HOST IPV6 POLICY RULES:"
ip -6 rule show

echo "========== LAB PEER INODES / IFINDEX CROSSCHECK =========="
for pair in \
  'hn-aiss-sender:ha-s0:hn-aiss-observer:ha-o0' \
  'hn-aiss-receiver:ha-r0:hn-aiss-observer:ha-o1'; do
  IFS=: read -r ns dev other peer <<< "$pair"
  left="$(sudo ip netns exec "$ns" cat "/sys/class/net/$dev/ifindex")"
  leftpeer="$(sudo ip netns exec "$ns" cat "/sys/class/net/$dev/iflink")"
  right="$(sudo ip netns exec "$other" cat "/sys/class/net/$peer/ifindex")"
  rightpeer="$(sudo ip netns exec "$other" cat "/sys/class/net/$peer/iflink")"
  echo "$ns/$dev ($left->$leftpeer) <-> $other/$peer ($right->$rightpeer)"
  [ "$leftpeer" = "$right" ] && [ "$rightpeer" = "$left" ] ||
    stop "Veth peer identity mismatch"
done

echo "========== OBSERVER BRIDGE / LEARNED FDB =========="
sudo ip netns exec hn-aiss-observer bridge link show
sudo ip netns exec hn-aiss-observer bridge fdb show br br-ha0

echo "========== ENDPOINT NEIGHBOR ENTRIES =========="
sudo ip -n hn-aiss-sender -4 neigh show dev ha-s0
sudo ip -n hn-aiss-receiver -4 neigh show dev ha-r0

echo "========== LAB DEFAULT ROUTE / POLICY GUARD =========="
for ns in hn-aiss-sender hn-aiss-receiver hn-aiss-observer; do
  echo "NAMESPACE: $ns"
  sudo ip -n "$ns" -4 rule show
  sudo ip -n "$ns" -6 rule show
  for family in -4 -6; do
    if sudo ip -n "$ns" "$family" route show table all | grep -Eq '^default([[:space:]]|$)'; then
      stop "$ns has $family default route"
    fi
  done
  echo "NO_DEFAULT_ROUTE: $ns"
done

echo "========== HOST LAB-NAME CHECK =========="
if ip -o link show | grep -Eq '(^|[ :])(ha-s0|ha-r0|ha-o0|ha-o1|br-ha0)(@|:)'; then
  stop "Lab-named interface visible in default host namespace"
fi
echo "NO_NAMED_LAB_INTERFACE_ON_HOST: PASS"
echo "RESULT: R2-D2 READ-ONLY NO-UPLINK TOPOLOGY INSPECTION PASS"
BASH
```

**Expected observations:** Host's `ip -br link` lists original WLAN/WARP/Docker/libvirt, not lab veth; host bridge-port/veth listings contain no new lab objects; two peer `ifindex`/`iflink` cross-references still match; observer has exactly the two intended bridge member ports and may have dynamically learned sender/receiver MAC addresses; endpoint neighbors may show lab peer IPv4/MAC (or may have expired); no lab namespace default routes or host-named lab endpoint. The host **may route an address in the lab subnet via its ordinary default route/WARP** because host networking has no specific lab interface; do not misinterpret a host FIB route as proof of host-to-lab connectivity.

**Important limitation:** FDB/ARP are time-dependent (learned entries can expire). Their absence does not invalidate R2-D1 connectivity; the R2-D1 packet counters and ping transcripts are the direct evidence of delivery. The command's final PASS marker confirms only its explicit interface/namespace/default-route assertions. It **cannot observe physical NIC packet leakage**, and a default route lookup from the host is not evidence that it connects to the lab. Any unexpected host bridge membership or namespace link requires a STOP, before cleanup or capture.

**Safety:** Read-only inspection via sudo; no ping, tcpdump, packet injection, host network modification, firewall operations or lab interface activation. This step does not authorize S3 capture. Capture-based leak testing would require separate scope/approval. Next review should decide whether structural absence of any host interface/uplink plus historical route and counter evidence satisfy the engineering no-uplink acceptance criterion; if not, design a separate, explicitly approved test.

**Remaining gate:** Reproducible exact-name teardown/rebuild plan and independent post-cleanup host preservation check must be reviewed before marking full S2 accepted; do not automatically delete the current lab or claim full isolation.

---

## R2-D2 — No-uplink structural and neighbor inspection: PASS (2026-12-01)

**Source:** Operator-pasted output of the approved R2-D2 no-packet, read-only command. **Verdict: `R2_D2_NO_UPLINK_TOPOLOGY_ACCEPTED` for structural/routing evidence only.** S2 overall remains PARTIAL until deactivation and verified reproducible teardown; zero physical-NIC leakage has not been measured by independent capture.

| Test | Operator-observed outcome |
|---|---|
| Host network namespace | `net:[4026531833]` |
| Host interfaces | Only `lo`, `eno1`, `virbr0`, `docker0`, `wlan0`, `CloudflareWARP` |
| Host veth and bridge ports | Both listings empty |
| Host FIB to `10.250.42.10` and `10.250.42.20` | Routes through **host default WLAN gateway via `wlan0`**, not a lab link. A mistakenly generated host packet could leak toward WLAN; never use host-originated ping to these lab addresses |
| Host policy rules | Existing WARP-mark policy rules remain present in IPv4 and IPv6 |
| Sender peer identity | `ha-s0 2→3` ↔ observer `ha-o0 3→2` |
| Receiver peer identity | `ha-r0 2→4` ↔ observer `ha-o1 4→2` |
| Bridge ports | Exactly `ha-o0` and `ha-o1`, both forwarding, `master br-ha0` |
| Bridge FDB | Sender MAC dynamically learned on `ha-o0`, receiver MAC dynamically learned on `ha-o1`; permanent self/multicast entries expected |
| Endpoint ARP | Sender has receiver `10.250.42.20` MAC, receiver has sender `10.250.42.10` MAC; both `STALE` (normal aging) |
| Lab namespace IPv4/IPv6 rules | Standard local/main/default policy rules |
| Lab namespace default routes | Absent in all three namespaces |
| Host lab-named interface | Absent |
| Script marker | `RESULT: R2-D2 READ-ONLY NO-UPLINK TOPOLOGY INSPECTION PASS` |

**Meaning:** The observed bridge FDB, neighbor tables, kernel veth peer identities and previous successful R2-D1 owned traffic agree with the intended private sender→observer switch→receiver data path. No host-side lab veth/bridge member or lab default route was observed. Host FIB fallback toward WLAN **does not establish access to the actual lab**; it does mean host-originated traffic to those addresses must not be generated.

**Limits:** No physical NIC capture during the R2-D1 packets. Therefore `NO_PHYSICAL_NIC_LEAKAGE_MEASURED` remains **NOT ESTABLISHED**, even though structural isolation is strongly supported. No S3 passive capture, live 115-feature inference, attacks, enforcement or publication inference results are claimed.

### Proposed next: R2-E1 controlled deactivation only — approval required

Proposed authorized objects: bring DOWN only the existing `hn-aiss-sender/ha-s0`, `hn-aiss-receiver/ha-r0`, and observer `ha-o0`, `ha-o1`, `br-ha0`. Preserve the three namespaces, both veth pairs, observer bridge and both endpoint IPv4 addresses for inspection. No deletion, no route/firewall/IP edits, no WARP/Wi-Fi/host changes, no packet probes or capture.

**Before changes:** recheck exact namespace names, PID lists, interface ownership and bridge membership; record before-host link/main routes/policy-rule snapshots. **After changes:** verify those five new lab links are DOWN, named namespaces still exist, lab IPs still present, host snapshots unchanged (or investigate unrelated WARP churn), no new default route, and no extra devices. Script must STOP on any mismatch; preserve partial state and do not rerun blindly.

**Later R2-E2 (separate approval):** delete specifically the observer's two owned veth interfaces (automatically deleting their peers), the observer's exact `br-ha0`, then the three exact named namespaces after confirming no processes; compare original host networking and ensure no lab objects remain. No broad namespace deletion or host network reset. Successful R2-E1 alone is not cleanup acceptance; reproducible teardown/rebuild contract and post-teardown comparison are needed for full S2.

**Gate:** `CONTROLLED_LAPTOP_LAB_ACCEPTED` remains NOT ACCEPTED. R2-E1 is **NOT AUTHORIZED** until explicitly approved by operator; leave lab intact meanwhile.

---

## R2-E1 — Operator-approved deactivation of exactly five lab interfaces (2026-12-01)

**Authorization:** The owner responded `yeah lets go` to the immediately preceding R2-E1 scope proposal, after accepted `R2_D2_NO_UPLINK_TOPOLOGY_ACCEPTED`. Permission is **only** to bring DOWN exactly `hn-aiss-sender/ha-s0`, `hn-aiss-receiver/ha-r0`, `hn-aiss-observer/ha-o0`, `hn-aiss-observer/ha-o1`, and `hn-aiss-observer/br-ha0`. It does **not** authorize deleting veth/bridge/netns objects, removing endpoint IPs, changing host routes/WARP, traffic/capture, or R2-E2 teardown. R2-E1 **EXECUTION PENDING**, not yet an accepted result.

### One-shot local R2-E1 operator command

```bash
bash <<'BASH'
set -Eeuo pipefail
trap 'rc=$?; echo "RESULT: R2-E1 STOP/FAIL (exit $rc at line $LINENO). Preserve state; DO NOT rerun." >&2' ERR
stop() { echo "STOP: $*" >&2; exit 1; }

s=hn-aiss-sender
r=hn-aiss-receiver
o=hn-aiss-observer

echo "========== R2-E1 SCOPE PRECHECK =========="
sudo -v || exit 1
for spec in "$s:2" "$r:2" "$o:4"; do
  IFS=: read -r ns expected <<< "$spec"
  [ -e "/run/netns/$ns" ] || stop "Missing namespace $ns"
  [ -z "$(sudo ip netns pids "$ns")" ] || stop "Processes exist in $ns"
  actual="$(sudo ip -n "$ns" -o link show | wc -l)"
  [ "$actual" -eq "$expected" ] ||
    stop "$ns has $actual interfaces; expected $expected"
  if sudo ip -n "$ns" -4 route show table all |
     grep -Eq '^default([[:space:]]|$)'; then
    stop "$ns has unexpected IPv4 default route"
  fi
  if sudo ip -n "$ns" -6 route show table all |
     grep -Eq '^default([[:space:]]|$)'; then
    stop "$ns has unexpected IPv6 default route"
  fi
done

for spec in "$s:ha-s0:10.250.42.10/24" "$r:ha-r0:10.250.42.20/24"; do
  IFS=: read -r ns dev addr <<< "$spec"
  line="$(sudo ip -n "$ns" -o -4 addr show dev "$dev")"
  [[ "$line" == *"inet $addr "* ]] || stop "Unexpected address on $ns/$dev"
done

for spec in "$s:ha-s0" "$r:ha-r0" "$o:ha-o0" "$o:ha-o1" "$o:br-ha0"; do
  IFS=: read -r ns dev <<< "$spec"
  line="$(sudo ip -n "$ns" -o link show dev "$dev")"
  flags="$(printf '%s\n' "$line" | awk -F'[<>]' '{print $2}')"
  [[ ",$flags," == *",UP,"* ]] || stop "$ns/$dev not administratively UP before shutdown"
done

for dev in ha-o0 ha-o1; do
  [[ "$(sudo ip -n "$o" -o link show dev "$dev")" == *"master br-ha0"* ]] ||
    stop "$dev has unexpected bridge membership"
done
[ "$(sudo ip netns exec "$o" bridge link show | grep -c 'master br-ha0')" -eq 2 ] ||
  stop "Observer bridge does not have exactly two ports"

if ip -o link show | grep -Eq '(^|[ :])(ha-s0|ha-r0|ha-o0|ha-o1|br-ha0)(@|:)'; then
  stop "Lab-named link visible in default host namespace"
fi

host_ns="$(readlink /proc/self/ns/net)"
host_links="$(ip -o link show)"
host_main="$(ip -4 route show table main)"
host_rule4="$(ip -4 rule show)"
host_rule6="$(ip -6 rule show)"
echo "PRECHECK: five owned lab links UP, exact topology present"
echo "HOST_NETNS: $host_ns"

echo "========== DEACTIVATE ONLY FIVE LAB LINKS =========="
sudo ip -n "$s" link set dev ha-s0 down
sudo ip -n "$r" link set dev ha-r0 down
sudo ip -n "$o" link set dev ha-o0 down
sudo ip -n "$o" link set dev ha-o1 down
sudo ip -n "$o" link set dev br-ha0 down

echo "========== VERIFY LINKS DOWN / OBJECTS RETAINED =========="
for spec in "$s:ha-s0" "$r:ha-r0" "$o:ha-o0" "$o:ha-o1" "$o:br-ha0"; do
  IFS=: read -r ns dev <<< "$spec"
  line="$(sudo ip -n "$ns" -o link show dev "$dev")"
  flags="$(printf '%s\n' "$line" | awk -F'[<>]' '{print $2}')"
  echo "$ns/$dev: $line"
  [[ ",$flags," != *",UP,"* ]] || stop "$ns/$dev still administratively UP"
done
for spec in "$s:ha-s0:10.250.42.10/24" "$r:ha-r0:10.250.42.20/24"; do
  IFS=: read -r ns dev addr <<< "$spec"
  line="$(sudo ip -n "$ns" -o -4 addr show dev "$dev")"
  [[ "$line" == *"inet $addr "* ]] ||
    stop "Expected existing IPv4 address missing from $ns/$dev"
done
for ns in "$s" "$r" "$o"; do
  echo "NAMESPACE STILL PRESENT: $ns"
  sudo ip -n "$ns" -br link
done
echo "BRIDGE PORTS AFTER DEACTIVATION:"
sudo ip netns exec "$o" bridge link show

echo "========== VERIFY HOST SNAPSHOT UNCHANGED =========="
[ "$(readlink /proc/self/ns/net)" = "$host_ns" ] || stop "Host netns changed"
[ "$(ip -o link show)" = "$host_links" ] || stop "Host interface inventory changed"
[ "$(ip -4 route show table main)" = "$host_main" ] || stop "Host main IPv4 routes changed"
[ "$(ip -4 rule show)" = "$host_rule4" ] || stop "Host IPv4 rules changed"
[ "$(ip -6 rule show)" = "$host_rule6" ] || stop "Host IPv6 rules changed"
echo "HOST_SNAPSHOT: unchanged"
echo "RESULT: R2-E1 LAB-ONLY INTERFACE DEACTIVATION PASS"
BASH
```

**Prechecks:** sudo available; exact three named namespaces exist with sender/receiver/observer link inventories of 2/2/4; no resident namespace processes; no default IPv4/IPv6 routes; exact endpoint addresses `10.250.42.10/24` and `10.250.42.20/24`; exactly five new lab interfaces administratively UP; observer `ha-o0` and `ha-o1` are the only `br-ha0` ports; no lab-named link in host namespace. Snapshot host netns identity, default-host link inventory, main IPv4 routes, IPv4+IPv6 rules.

**Actions:** `sudo ip -n <lab-namespace> link set dev <exact-lab-interface> down` for those five names only. Endpoint and observer `lo` remain UP and are intentionally not altered. This uses supported iproute2 link administrative-state behavior (ip-link(8), Linux man-pages).

**Expected:** all five exact links are administratively DOWN, endpoint IPv4 addresses remain configured, all original namespaces/veth/bridge persist, bridge ports remain attached but disabled, and checked host networking snapshots match. IPv6 automatically assigned link-local addresses may disappear or change when links transition DOWN; inspect rather than demanding an exact IPv6 match. No deliberate packet probe, no capture.

**Failure/rollback:** STOP and paste full output; do **not rerun** because a subset of links may have been deactivated. Retain partial objects for scoped review, no automatic UP/teardown or broad cleanup. If WARP asynchronously changes host routing, investigate independent of the controlled lab operation.

**Next gate:** R2-E2 exact-name veth/bridge/netns deletion remains **NOT AUTHORIZED**; only after R2-E1 verification may we separately propose approval for teardown and post-cleanup host preservation. S2 is **PARTIAL / not accepted** while lab objects remain.

---

## R2-E1 — Scoped interface deactivation successfully verified (2026-12-01)

**Source:** Operator-pasted full output from the previously authorized R2-E1 one-shot block. **Decision: `R2_E1_LAB_DEACTIVATION_ACCEPTED` (engineering); full S2 still PARTIAL, exact object deletion not authorized.**

| Verified object / property | Operator-observed outcome |
|---|---|
| Prechecks | Exact three owned namespaces, 2/2/4 interface inventory, zero unexpected PIDs/default routes, five original lab links UP and bridge ports attached, host namespace `net:[4026531833]` |
| `hn-aiss-sender/ha-s0` | Administratively DOWN, `link-netns hn-aiss-observer`, retained expected endpoint address via postcheck |
| `hn-aiss-receiver/ha-r0` | DOWN, `link-netns hn-aiss-observer`, retained expected endpoint address via postcheck |
| `hn-aiss-observer/ha-o0` | DOWN, still `master br-ha0`, peer `hn-aiss-sender` |
| `hn-aiss-observer/ha-o1` | DOWN, still `master br-ha0`, peer `hn-aiss-receiver` |
| `hn-aiss-observer/br-ha0` | DOWN; bridge still exists |
| Loopbacks | `lo` UP, LOWER_UP in all three lab namespaces |
| Bridge members after shutdown | Exactly `ha-o0`, `ha-o1`, both `state disabled`, `M-DOWN` |
| Host pre/post snapshot | `HOST_SNAPSHOT: unchanged` for namespace, interfaces, main IPv4 route, IPv4/IPv6 policy rules during command |
| Final terminal marker | `RESULT: R2-E1 LAB-ONLY INTERFACE DEACTIVATION PASS` |

**Interpretation:** All five scoped L2 devices were deactivated successfully without deleting or renaming lab network objects. IPv4 addresses were retained by explicit command assertions, though not printed separately. These observations are not proof that previously generated packets never reached any host physical NIC, and no application, security policy, capture or scientific ML inference was exercised. Host WARP/WLAN interfaces were not targeted.

### Proposed R2-E2 — Exact-name teardown and host preservation (NOT YET AUTHORIZED)

After **separate explicit owner approval**, first revalidate names and process absence and that all five owned links remain DOWN: sender has only `lo` and `ha-s0`; receiver has only `lo` and `ha-r0`; observer has only `lo`, `br-ha0`, `ha-o0`, `ha-o1`. Verify that `ha-o0`/`ha-o1` are still the only observer bridge ports and cross-namespace peer identities match. Confirm no named lab link on default host. Collect fresh host interface/route/rule snapshots and existing namespace identities.

**Requested future destructive operation order:** delete ONLY `hn-aiss-observer/ha-o0`, then `hn-aiss-observer/ha-o1` (each veth peer in sender/receiver should disappear automatically); verify that sender and receiver now contain only loopback. Delete ONLY observer `br-ha0`; verify observer contains only loopback. Then delete exactly `hn-aiss-sender`, `hn-aiss-receiver`, and `hn-aiss-observer` by name, only after inspecting PIDs. Confirm the named namespaces no longer exist, no unexpected host veth/bridge member or lab interface appears, and Wi-Fi/WARP/Docker/libvirt host links, routes and policy rules remain unchanged relative to pre-operation and earlier S1/S2 evidence. **No blanket `ip netns del -all`, no host route reset or firewall flush, and never touch other namespaces.**

**Failure policy:** A failure halfway may leave partially deleted lab objects; STOP, preserve full terminal output, don't rerun automatically. Use remaining exact object inventory to plan follow-up. Named netns deletion may not release all references if a process holds the netns despite no listed `ip netns pids`; review unexpected remnants instead of forcing system-wide cleanup.

**Reproducibility caveat:** After R2-E2, require a final evidence review comparing host snapshots and recording the tested create/verify/activate/traffic/deactivate/delete sequence and available raw terminal evidence. R2-E2 alone does not establish scientifically calibrated isolation metrics, contemporaneous physical-NIC zero-leakage, or publication-grade performance. Preserve frozen research protocols and historical GSD milestones.

**Current authorization:** R2-E2 deletion is **NOT AUTHORIZED**. Existing lab namespaces, bridge, veths and endpoint addresses remain in place but their five lab links are DOWN.

---

## R2-E2 — Owner authorization and safeguarded exact-name teardown (2026-12-02)

**Owner instruction:** `yeah bro its all aproved from not dont even ask we gotta complete this entire testing and make this project done and ready for final presentation on 5 dec`. This is explicit approval for the **already planned, owned, laptop-local R2-E2 teardown**, and a standing preference not to interrupt remaining bounded, isolated R2 engineering tests with repeated approval prompts. It does **not** waive safety checks, owner-run execution, scientific/research protocol evidence, the B6-B2 independent oracle decision, or permissions to change host Wi-Fi/WARP/firewall/enforcement.

**Scope:** Delete only the two `hn-aiss-observer` bridge-owned veth ends `ha-o0`, `ha-o1` (which also remove the linked sender/receiver peers), observer-local bridge `br-ha0`, and named namespaces `hn-aiss-sender`, `hn-aiss-receiver`, `hn-aiss-observer`. Existing five lab links were already verified DOWN in R2-E1; this operation removes them and their in-namespace addresses as a consequence. No other namespaces, Docker/libvirt, Wi-Fi, WARP, system routing, firewall, network sysctls or research files are affected by the intended commands.

**R2-E2 state:** AUTHORIZED / OPERATOR EXECUTION PENDING; the command below is not a verified result.

### One-shot local teardown command

```bash
bash <<'BASH'
set -Eeuo pipefail
trap 'rc=$?; echo "RESULT: R2-E2 STOP/FAIL (exit $rc at line $LINENO). DO NOT rerun; preserve output and partial state." >&2' ERR
stop() { echo "STOP: $*" >&2; exit 1; }

s=hn-aiss-sender
r=hn-aiss-receiver
o=hn-aiss-observer

echo "========== R2-E2 EXACT-OBJECT PRECHECK =========="
sudo -v || exit 1
[ "$(readlink /proc/self/ns/net)" = 'net:[4026531833]' ] ||
  stop "Not executing from original host netns"

for item in "$s:4026533173:2" "$r:4026533233:2" "$o:4026533286:4"; do
  IFS=: read -r ns expected_inode expected_links <<< "$item"
  [ -e "/run/netns/$ns" ] || stop "Missing named namespace $ns"
  inode="$(sudo stat -Lc '%i' "/run/netns/$ns")"
  [ "$inode" = "$expected_inode" ] ||
    stop "$ns inode mismatch: $inode; refusing to delete unexpected namespace"
  [ -z "$(sudo ip netns pids "$ns")" ] ||
    stop "Process inside $ns; no deletion allowed"
  actual="$(sudo ip -n "$ns" -o link show | wc -l)"
  [ "$actual" -eq "$expected_links" ] ||
    stop "$ns link count $actual; expected $expected_links"
  sudo ip -n "$ns" link show dev lo >/dev/null
  if sudo ip -n "$ns" -4 route show table all | grep -Eq '^default([[:space:]]|$)'; then
    stop "$ns IPv4 default route present"
  fi
  if sudo ip -n "$ns" -6 route show table all | grep -Eq '^default([[:space:]]|$)'; then
    stop "$ns IPv6 default route present"
  fi
  echo "OWNED: $ns inode=$inode links=$actual no-process/default-route"
done

for item in "$s:ha-s0:10.250.42.10/24" "$r:ha-r0:10.250.42.20/24"; do
  IFS=: read -r ns dev address <<< "$item"
  [[ "$(sudo ip -n "$ns" -o -4 addr show dev "$dev")" == *"inet $address "* ]] ||
    stop "$ns/$dev address mismatch"
done

for item in "$s:ha-s0" "$r:ha-r0" "$o:br-ha0" "$o:ha-o0" "$o:ha-o1"; do
  IFS=: read -r ns dev <<< "$item"
  flags="$(sudo ip -n "$ns" -o link show dev "$dev" | awk -F'[<>]' '{print $2}')"
  [[ ",$flags," != *",UP,"* ]] || stop "$ns/$dev unexpectedly UP"
done

for item in "$s:ha-s0:$o:ha-o0" "$r:ha-r0:$o:ha-o1"; do
  IFS=: read -r ns dev peer_ns peer_dev <<< "$item"
  our_idx="$(sudo ip netns exec "$ns" cat "/sys/class/net/$dev/ifindex")"
  our_peer="$(sudo ip netns exec "$ns" cat "/sys/class/net/$dev/iflink")"
  peer_idx="$(sudo ip netns exec "$peer_ns" cat "/sys/class/net/$peer_dev/ifindex")"
  peer_link="$(sudo ip netns exec "$peer_ns" cat "/sys/class/net/$peer_dev/iflink")"
  [ "$our_peer" = "$peer_idx" ] && [ "$peer_link" = "$our_idx" ] ||
    stop "Peer identity mismatch $ns/$dev ↔ $peer_ns/$peer_dev"
done

for dev in ha-o0 ha-o1; do
  [[ "$(sudo ip -n "$o" -o link show dev "$dev")" == *"master br-ha0"* ]] ||
    stop "Unexpected bridge membership for $dev"
done
members="$(sudo ip netns exec "$o" bridge link show)"
echo "$members"
[ "$(printf '%s\n' "$members" | grep -c 'master br-ha0')" -eq 2 ] ||
  stop "Unexpected bridge member count"
if ip -o link show | grep -Eq '(^|[ :])(ha-s0|ha-r0|ha-o0|ha-o1|br-ha0)(@|:)'; then
  stop "Lab-named interface unexpectedly on host"
fi

host_ns="$(readlink /proc/self/ns/net)"
host_links="$(ip -o link show)"
host_addr4="$(ip -o -4 addr show)"
host_main4="$(ip -4 route show table main)"
host_main6="$(ip -6 route show table main)"
host_rule4="$(ip -4 rule show)"
host_rule6="$(ip -6 rule show)"
host_bridge_ports="$(bridge link show)"
host_veth="$(ip -d -br link show type veth)"
forward4="$(sysctl -n net.ipv4.ip_forward)"
echo "PRECHECK: exact owned objects confirmed, no resident processes"
echo "HOST_NETNS: $host_ns"

echo "========== DELETE ONLY TWO OBSERVER VETH ENDPOINTS =========="
sudo ip -n "$o" link del dev ha-o0
sudo ip -n "$o" link del dev ha-o1

for ns in "$s" "$r"; do
  [ "$(sudo ip -n "$ns" -o link show | wc -l)" -eq 1 ] ||
    stop "Unexpected leftover link in $ns after veth deletion"
  sudo ip -n "$ns" link show dev lo >/dev/null
done
[ "$(sudo ip -n "$o" -o link show | wc -l)" -eq 2 ] ||
  stop "Observer should have only lo and br-ha0 after veth deletion"
echo "PASS: both veth peers removed from endpoint namespaces"

echo "========== DELETE ONLY OBSERVER LAB BRIDGE =========="
sudo ip -n "$o" link del dev br-ha0
[ "$(sudo ip -n "$o" -o link show | wc -l)" -eq 1 ] ||
  stop "Observer has unexpected link after bridge deletion"
sudo ip -n "$o" link show dev lo >/dev/null
echo "PASS: observer bridge removed"

echo "========== DELETE EXACT THREE NAMED NAMESPACES =========="
for ns in "$s" "$r" "$o"; do
  [ -z "$(sudo ip netns pids "$ns")" ] ||
    stop "$ns now contains a process"
  echo "DELETE_NAMESPACE: $ns"
  sudo ip netns del "$ns"
done

echo "========== POST-TEARDOWN INVENTORY =========="
sudo ip netns list
for ns in "$s" "$r" "$o"; do
  [ ! -e "/run/netns/$ns" ] || stop "Namespace handle remains: $ns"
  if sudo ip netns list | awk '{print $1}' | grep -Fxq "$ns"; then
    stop "Namespace still listed: $ns"
  fi
done
if ip -o link show | grep -Eq '(^|[ :])(ha-s0|ha-r0|ha-o0|ha-o1|br-ha0)(@|:)'; then
  stop "Lab-named link remains on host"
fi

echo "========== HOST PRESERVATION CHECK =========="
[ "$(readlink /proc/self/ns/net)" = "$host_ns" ] || stop "Host namespace changed"
[ "$(ip -o link show)" = "$host_links" ] || stop "Host links changed"
[ "$(ip -o -4 addr show)" = "$host_addr4" ] || stop "Host IPv4 addresses changed"
[ "$(ip -4 route show table main)" = "$host_main4" ] || stop "Host IPv4 main routes changed"
[ "$(ip -6 route show table main)" = "$host_main6" ] || stop "Host IPv6 main routes changed"
[ "$(ip -4 rule show)" = "$host_rule4" ] || stop "Host IPv4 rules changed"
[ "$(ip -6 rule show)" = "$host_rule6" ] || stop "Host IPv6 rules changed"
[ "$(bridge link show)" = "$host_bridge_ports" ] || stop "Host bridge ports changed"
[ "$(ip -d -br link show type veth)" = "$host_veth" ] || stop "Host veth inventory changed"
[ "$(sysctl -n net.ipv4.ip_forward)" = "$forward4" ] || stop "Host IPv4 forwarding changed"
echo "HOST_SNAPSHOT: unchanged"
echo "RESULT: R2-E2 EXACT-NAME CLEANUP AND HOST RESTORATION PASS"
BASH
```

**Safety properties:** Validate the original host network namespace `net:[4026531833]` and exact original namespace inodes sender `4026533173`, receiver `4026533233`, observer `4026533286` before any deletion; this prevents accidentally deleting a replaced/misidentified namespace. Validate exact link counts (2/2/4), no resident namespace processes, no default routes, all five lab links administratively DOWN, exact two endpoint IPs, cross-namespace veth `ifindex`/`iflink` peer identity, exactly two intended observer bridge members and no host-visible lab interface. Record host network identity, links, IPv4 addresses, main IPv4/IPv6 routes, IPv4/IPv6 policy rules, bridge membership, veth inventory and IPv4 forwarding state.

**Order:** Delete observer `ha-o0`, `ha-o1` sequentially; verify endpoint peer removal. Delete observer `br-ha0`; verify observer only loopback. Delete all three exact named namespaces sequentially and verify namespace names/handles absent. Compare host state to in-process baseline; no packet generation or capture, and no changes to unrelated host networking.

**Fail-stop:** No blind rerun if an error occurs after partial deletion. Preserve output; inspect exact surviving namespace and devices. Before deleting a namespace the script rechecks for resident PIDs. A namespace could still be referenced by external file descriptors not shown in `ip netns pids`; unexpected remnants require a bounded follow-up, not host network reset. A differing host WARP/route snapshot could be unrelated asynchronous activity; investigate rather than misassigning causality. Zero physical-NIC packet leakage was never directly measured, regardless of teardown success.

**Next milestone:** after operator outputs are verified, decide `R2_E2_EXACT_TEARDOWN_ACCEPTED` and whether the scoped `CONTROLLED_LAPTOP_LAB_ACCEPTED` criteria have been fulfilled, preserving the physical NIC measurement limitation. Continue staged S3/S4 capture/replay tests by rebuilding an owned isolated topology with verified scripts rather than pretending the torn-down lab remains operational.

---

## R2-E2 — Exact-name deletion completed, host-address verification unresolved (2026-12-02)

**Source:** Operator-pasted terminal output of the approved R2-E2 exact-object teardown. **Decision: `R2_E2_CLEANUP_PARTIAL` — owned objects were deleted and checked absent, but the host-address snapshot assertion failed.** Do **not** rerun any deletion command. No conclusion of changed addresses or complete host restoration without additional evidence.

| Stage | Actual operator evidence |
|---|---|
| Pre-delete identities | Sender inode `4026533173` (2 links), receiver `4026533233` (2 links), observer `4026533286` (4 links); PIDs/default routes absent |
| Pre-delete ownership and DOWN state | Addresses, DOWN states, exact peer indices and two disabled bridge members passed |
| Delete observer `ha-o0`, `ha-o1` | Commands executed; peer-removal assertion passed: `PASS: both veth peers removed` |
| Delete observer `br-ha0` | Command executed; assertion passed: `PASS: observer bridge removed` |
| Delete three named namespaces | All three explicit `DELETE_NAMESPACE:` lines emitted, no errors |
| Post-delete namespace checks | `sudo ip netns list` returned empty; each exact `/run/netns/...` existence/list check passed |
| Post-delete lab interface checks | Host lab-name check passed |
| Post-delete host ns and links | Script proceeded past those two preservation assertions |
| Post-delete host IPv4 address text | `STOP: Host IPv4 addresses changed` |
| Subsequent comparisons | Host main IPv4/IPv6 routes, policy rules, bridge ports, veth inventory, forwarding **not executed** because script stopped |
| Script outcome | No final R2-E2 PASS marker; final verdict **PARTIAL** |

**Potential false-positive (not confirmed):** The script compared literal `ip -o -4 addr show` output from two points in time. According to iproute2 `ip-address(8)`, address listings may include `valid_lft`/`preferred_lft` values in seconds; the text can change solely from ordinary lease aging. This would cause a raw-text mismatch without any change to actual IPv4 address/prefix. DHCP renewal or a genuine address change remains possible. Do not diagnose solely from the STOP line. The command's original before-snapshot was only held in shell variables and not preserved as a raw file, so the exact before/after diff cannot be reconstructed.

### R2-E3 — Read-only post-teardown host-state and lifetime-drift audit (next operator block)

```bash
bash <<'BASH'
set -Eeuo pipefail
stop() { echo "STOP: $*" >&2; exit 1; }
sudo -v || exit 1

echo "========== ORIGINAL HOST NETWORK NAMESPACE =========="
readlink /proc/self/ns/net
[ "$(readlink /proc/self/ns/net)" = 'net:[4026531833]' ] ||
  stop "Host namespace differs from accepted baseline"

echo "========== EXACT LAB NAMESPACE REMNANT CHECK =========="
sudo ip netns list
for ns in hn-aiss-sender hn-aiss-receiver hn-aiss-observer; do
  [ ! -e "/run/netns/$ns" ] ||
    stop "Lab namespace handle remains: $ns"
  if sudo ip netns list | awk '{print $1}' | grep -Fxq "$ns"; then
    stop "Lab namespace name still listed: $ns"
  fi
done
echo "LAB_NAMESPACE_NAMES_ABSENT: PASS"

echo "========== HOST LINKS / BRIDGE AND VETH INVENTORY =========="
ip -br link
echo "Host veth devices:"
ip -d -br link show type veth
echo "Host bridge ports:"
bridge link show
if ip -o link show | grep -Eq '(^|[ :])(ha-s0|ha-r0|ha-o0|ha-o1|br-ha0)(@|:)'; then
  stop "Lab-named interface visible in host namespace"
fi
echo "LAB_INTERFACE_NAMES_ABSENT_ON_HOST: PASS"

echo "========== HOST IPv4 ADDRESSES (STABLE FIELDS) =========="
ip -br -4 addr
echo "interface + IPv4 prefix (lifetime-independent):"
ip -o -4 addr show | awk '$3 == "inet" { print $2, $4 }' | sort

echo "========== TEST WHETHER IPv4 LISTING TEXT DRIFTS WITH TIME =========="
raw_before="$(ip -o -4 addr show)"
stable_before="$(printf '%s\n' "$raw_before" | awk '$3 == "inet" { print $2, $4 }' | sort)"
sleep 2
raw_after="$(ip -o -4 addr show)"
stable_after="$(printf '%s\n' "$raw_after" | awk '$3 == "inet" { print $2, $4 }' | sort)"
if [ "$stable_before" = "$stable_after" ]; then
  echo "IPv4_INTERFACE_PREFIXES_STABLE_OVER_2S: YES"
else
  echo "IPv4_INTERFACE_PREFIXES_STABLE_OVER_2S: NO"
  printf 'BEFORE:\n%s\nAFTER:\n%s\n' "$stable_before" "$stable_after"
fi
if [ "$raw_before" = "$raw_after" ]; then
  echo "FULL_IPv4_TEXT_IDENTICAL_OVER_2S: YES"
else
  echo "FULL_IPv4_TEXT_IDENTICAL_OVER_2S: NO (possible lifetime/metadata drift)"
fi

echo "========== HOST ROUTE AND POLICY SNAPSHOT =========="
echo "IPv4 main routes:"; ip -4 route show table main
echo "IPv6 main routes:"; ip -6 route show table main
echo "IPv4 rules:"; ip -4 rule show
echo "IPv6 rules:"; ip -6 rule show
echo "Host forwarding (read only):"
sysctl net.ipv4.ip_forward net.ipv6.conf.all.forwarding

echo "RESULT: R2-E3 READ-ONLY POST-TEARDOWN AUDIT COMPLETED -- REVIEW REQUIRED"
BASH
```

**Purpose:** Confirm host netns unchanged, all three specifically named lab namespaces absent, no host lab-named links, display current host network interfaces/veth/bridge state, inspect stable IPv4 address/prefix fields, test whether the full raw IPv4 output drifts across a two-second observation window without changing addresses, and display current main IPv4/IPv6 routes, WARP policy rules and forwarding settings. No network mutation, packet probe, capture or deletion. Output may include private IPs and VPN policy names; keep raw evidence private.

**Expected:** Names absent; interface inventory consistent with S1/S2 host baseline (`lo`, `eno1`, `virbr0`, `docker0`, `wlan0`, `CloudflareWARP`), no host veth/bridge lab port, expected ordinary IPv4 addresses and WLAN/WARP policy routes. A `FULL_IPv4_TEXT_IDENTICAL_OVER_2S: NO` with `IPv4_INTERFACE_PREFIXES_STABLE_OVER_2S: YES` supports the lifetime-text hypothesis but does not definitively explain the initial pre/post mismatch. If stable address/prefixes changed, check DHCP/NetworkManager/WARP events without making changes.

**Status discipline:** Script ends `AUDIT COMPLETED -- REVIEW REQUIRED` deliberately; it is **not** an automatic PASS for complete host restoration. The last R2-E2 in-process host routes/rules snapshots were lost, so compare against grounded S1/S2 inventories and note remaining limitations. Do not claim physically measured zero egress or scientific results.

---

## R2-E3 — Post-teardown read-only audit: lab cleanup substantiated; new host link detected (2026-12-02)

**Source:** Operator-pasted R2-E3 read-only command output. **Decision:** `R2_E2_EXACT_OBJECT_TEARDOWN_VERIFIED` for original named objects, and `R2_E3_POST_TEARDOWN_AUDIT_PARTIAL` for exact host-inventory restoration. **Full `CONTROLLED_LAPTOP_LAB_ACCEPTED` remains under final review** while the additional host link is classified; this is not a failure of the lab deletion itself.

| Check | Actual output / interpretation |
|---|---|
| Host netns | `net:[4026531833]`, matching S1/S2 |
| Named lab namespaces | Absent; `LAB_NAMESPACE_NAMES_ABSENT: PASS` |
| Host lab interfaces | No `ha-s0`, `ha-r0`, `ha-o0`, `ha-o1`, `br-ha0`; host veth and bridge member lists empty |
| Original host links | `lo`, `eno1`, `virbr0`, `docker0`, `wlan0`, `CloudflareWARP` all still reported |
| **New host link** | `enp6s0f3u1c4i2`, DOWN/NO-CARRIER, no IPv4 address; **absent from prior S1 and R2-D2 inventory**, origin **unknown** |
| Stable IPv4 interface+prefix pairs | `lo 127.0.0.1/8`, `virbr0 192.168.122.1/24`, `docker0 172.17.0.1/16`, `wlan0 172.16.37.94/20`, `CloudflareWARP 172.16.0.2/32`: same pairs as prior accepted host inventory |
| Two-second raw vs stable IPv4 outputs | `IPv4_INTERFACE_PREFIXES_STABLE_OVER_2S: YES`, `FULL_IPv4_TEXT_IDENTICAL_OVER_2S: NO` |
| IPv4 main table | Same expected WLAN default/connected `172.16.32.0/20` and Docker/libvirt disconnected routes |
| IPv6 main table | WLAN/RA private routes and WARP-related/link-local routes displayed; exact lifetime-dependent RA details not proven bit-for-bit identical to pre-R2 snapshot |
| IPv4 and IPv6 policy rules | Same WARP fwmark lookup `65743` plus local/main/default arrangement observed earlier |
| IPv4/IPv6 forwarding | `net.ipv4.ip_forward=1`; `net.ipv6.conf.all.forwarding=0`, matching baseline |
| R2-E3 script marker | `RESULT: R2-E3 READ-ONLY POST-TEARDOWN AUDIT COMPLETED -- REVIEW REQUIRED` |

**Interpreting R2-E2 STOP:** The earlier R2-E2 script stopped because it compared the **entire** `ip -o -4 addr show` text with an earlier snapshot. The new audit demonstrates that raw output can change over two seconds even with an identical IP address/prefix list; time-dependent lifetime fields are a plausible cause. The earlier snapshot was never preserved, so the exact original mismatch cannot be proven retroactively. Do not claim an exact diff. The previously incomplete host route/policy/forwarding checks are now separately verified against S1/S2 baselines by R2-E3.

**Residual discrepancy:** The additional down `enp6s0f3u1c4i2` is **not** one of the named lab interfaces and is not a host-visible veth; it has no shown IPv4 address, is not a bridge member and was not visible in R2-D2. It may be independent hotplug or interface enumeration, but its origin is NOT VERIFIED. Do not remove, disable or configure it.

### R2-E4 — Classify unexpected host interface and inspect S3 prerequisites (READ-ONLY)

The following bounded inspection identifies the new link using sysfs/udev without reading serial numbers, verifies it is not an existing lab namespace artifact, and checks that the accepted laptop checkout still contains capture entry points and tooling. No packet capture, ping, repo modification, interface mutation or package installation.

```bash
bash <<'BASH'
set -Eeuo pipefail
dev=enp6s0f3u1c4i2

echo "========== NEW HOST DEVICE IDENTIFICATION (READ ONLY) =========="
if [ -e "/sys/class/net/$dev" ]; then
  ip -d link show dev "$dev"
  echo "Kernel device path:"
  readlink -f "/sys/class/net/$dev/device" || true
  echo "Udev nonsecret identification fields:"
  if command -v udevadm >/dev/null 2>&1; then
    udevadm info -q property -p "/sys/class/net/$dev" |
      grep -E '^(INTERFACE|ID_BUS|ID_NET_DRIVER|ID_VENDOR_ID|ID_MODEL_ID|ID_NET_NAME_PATH|ID_PATH|DEVTYPE)=' || true
  fi
  echo "IPv4/IPv6 addresses on device:"
  ip -4 addr show dev "$dev"
  ip -6 addr show dev "$dev"
  echo "Routes specifically using device:"
  ip -4 route show dev "$dev"
  ip -6 route show dev "$dev"
else
  echo "DEVICE_NOT_PRESENT_NOW: $dev"
fi

echo "========== LAB REMNANT ASSERTIONS =========="
ip netns list
for ns in hn-aiss-sender hn-aiss-receiver hn-aiss-observer; do
  [ ! -e "/run/netns/$ns" ] || { echo "STOP: lab namespace remains: $ns"; exit 1; }
done
ip -d -br link show type veth
bridge link show

echo "========== S3 LOCAL REPOSITORY / RUNTIME READINESS =========="
git rev-parse --verify HEAD
git branch --show-current
echo "Tracked/untracked changes (paths only):"
git status --short
echo "Capture CLI file and interpreter presence:"
test -f src/homenet_aiss/ingestion/cli.py && echo "INGESTION_CLI_SOURCE: PRESENT" || echo "INGESTION_CLI_SOURCE: MISSING"
test -x .venv/bin/python && echo "PROJECT_VENV_PYTHON: PRESENT" || echo "PROJECT_VENV_PYTHON: MISSING"
echo "Packet capture tooling:"
for tool in ip tcpdump dumpcap; do
  if command -v "$tool" >/dev/null 2>&1; then command -v "$tool"; else echo "$tool: NOT_FOUND"; fi
done
echo "RESULT: R2-E4/S3 PRECHECK READ-ONLY INVENTORY COMPLETED -- REVIEW REQUIRED"
BASH
```

**Expected:** no exact lab namespace remnants; optional new link may or may not remain present; show link kind/path/driver/bus and no route or address assigned to it; local checkout SHA and status accurately reported without touching 16 protected manuscript modifications; capture CLI and virtual environment present (if missing, investigate). This is a diagnosis of current host inventory, not proof of how/when the additional device appeared.

**Stop condition:** If any lab remnant appears, do not rebuild or capture. If unexpected routing/bridge membership of the new link is reported, inspect before proceeding. The operation is entirely R0 read-only and does not change the physical NIC, WARP or firewall.

---

## R2-E4 — Host interface classification and S3 preflight: PASS (2026-12-02)

**Source:** Operator-provided output of R2-E4 read-only inspection; no S3 network creation or packet capture took place.

| Check | Operator-observed evidence |
|---|---|
| Additional host link | `enp6s0f3u1c4i2`, DOWN/NO-CARRIER; no IPv4/IPv6 address or routes assigned |
| Driver | `ipheth` |
| Device bus | USB (`ID_BUS=usb`) and USB parent path |
| USB vendor/model | `05ac` / `12a8` (Apple USB device identifiers); consistent with `ipheth` USB tethering |
| Link type relative to lab | Not a veth or observer bridge port; no named lab endpoint |
| Lab remains deleted | `ip netns list` empty; host veth and bridge membership listings empty |
| Local Git | `main`, local HEAD `c1b7e7946edbace20c99705935edbeec8de37486`; remote docs are newer; no local merge or reset permitted |
| Protected local changes | Exactly 16 previously recorded manuscript/Overleaf tracked modifications still present |
| Capture source/runtime | `src/homenet_aiss/ingestion/cli.py` present; `.venv/bin/python` executable present |
| Capture tooling | `/usr/bin/ip`, `/usr/bin/tcpdump`, `/usr/bin/dumpcap` available |
| Script final marker | `RESULT: R2-E4/S3 PRECHECK READ-ONLY INVENTORY COMPLETED -- REVIEW REQUIRED` |

**Decision:** `R2_E4_HOST_INTERFACE_CLASSIFIED`: additional link is a USB `ipheth` interface with Apple USB vendor ID, consistent with a separately enumerated USB network function. Exact attachment time/origin is unknown; no reason/evidence to modify it. This resolves its identity/class relative to the isolated veth lab, **not** a time-causal proof of independence. The host's original interface/IP/route baseline remains separately supported by R2-E3.

**Scoped S2 gate:** `CONTROLLED_LAPTOP_LAB_ACCEPTED` for **engineering-only isolated x86 namespace testbed construction, routing, owned internal ICMP, structural no-uplink check, controlled shutdown, exact cleanup**. The first teardown command's raw IPv4 equality check was overstrict because lease-lifetime text can drift; subsequent stable-prefix audit and routing inventory passed. Physical-NIC packet leakage was never independently measured; an independent reproducibility rerun is still desirable and is now planned as S3-A. No claim of Jetson/ARM validation, live packet-to-115-feature IDS, real enforcement, calibrated detector confidence or publication-grade performance. This scoped acceptance does not bypass scientific/research acceptance.

### S3-A — Rebuild same owned namespace topology, validate static isolation (NO TRAFFIC)

**Why:** Passive-capture verification requires an active isolated lab, but R2-E2 intentionally deleted the earlier accepted one. Rebuild the **same** previously demonstrated three-namespace, two-veth-pair, observer-bridge topology; do not invent an alternative host-facing architecture. This doubles as a reproducibility test after full teardown.

**Operator one-shot block:**

```bash
bash <<'BASH'
set -Eeuo pipefail
trap 'rc=$?; echo "RESULT: S3-A STOP/FAIL (exit $rc at line $LINENO). Do not rerun; preserve partial lab for inspection." >&2' ERR
stop() { echo "STOP: $*" >&2; exit 1; }

s=hn-aiss-sender
r=hn-aiss-receiver
o=hn-aiss-observer

echo "========== S3-A SAFE REBUILD PRECHECK =========="
sudo -v || exit 1
[ "$(readlink /proc/self/ns/net)" = 'net:[4026531833]' ] ||
  stop "Unexpected default host netns"
for ns in "$s" "$r" "$o"; do
  [ ! -e "/run/netns/$ns" ] || stop "Namespace $ns already exists"
  if sudo ip netns list | awk '{print $1}' | grep -Fxq "$ns"; then
    stop "Existing namespace name $ns"
  fi
done
if ip -o link show | grep -Eq '(^|[ :])(ha-s0|ha-r0|ha-o0|ha-o1|br-ha0)(@|:)'; then
  stop "Unexpected lab-named host link"
fi
host_netns="$(readlink /proc/self/ns/net)"
host_links="$(ip -o link show)"
host_ipv4="$(ip -o -4 addr show | awk '$3=="inet" {print $2,$4}' | sort)"
host_routes4="$(ip -4 route show table main)"
host_rules4="$(ip -4 rule show)"
host_rules6="$(ip -6 rule show)"
host_veth="$(ip -d -br link show type veth)"
host_bridge="$(bridge link show)"
echo "HOST_NETNS: $host_netns"
echo "EXACT_LAB_NAMES: free"

echo "========== CREATE ONLY THREE NAMED NETWORK NAMESPACES =========="
for ns in "$s" "$r" "$o"; do
  echo "CREATE_NETNS: $ns"
  sudo ip netns add "$ns"
  [ "$(sudo ip -n "$ns" -o link show | wc -l)" -eq 1 ] ||
    stop "$ns should initially contain lo only"
  [ -z "$(sudo ip netns pids "$ns")" ] || stop "Unexpected process in $ns"
done
a="$(sudo stat -Lc %i /run/netns/"$s")"
b="$(sudo stat -Lc %i /run/netns/"$r")"
c="$(sudo stat -Lc %i /run/netns/"$o")"
[ "$a" != "$b" ] && [ "$a" != "$c" ] && [ "$b" != "$c" ] ||
  stop "Namespaces are not distinct"
echo "NEW_NAMESPACE_INODES sender=$a receiver=$b observer=$c"

echo "========== CREATE OBSERVER-ONLY BRIDGE AND INTERNAL VETH PAIRS =========="
sudo ip -n "$o" link add name br-ha0 type bridge
sudo ip link add ha-o0 netns "$o" type veth peer name ha-s0 netns "$s"
sudo ip link add ha-o1 netns "$o" type veth peer name ha-r0 netns "$r"
sudo ip -n "$o" link set dev ha-o0 master br-ha0
sudo ip -n "$o" link set dev ha-o1 master br-ha0

for item in "$s:ha-s0:$o:ha-o0" "$r:ha-r0:$o:ha-o1"; do
  IFS=: read -r ns dev peer_ns peer_dev <<< "$item"
  our_idx="$(sudo ip netns exec "$ns" cat "/sys/class/net/$dev/ifindex")"
  our_peer="$(sudo ip netns exec "$ns" cat "/sys/class/net/$dev/iflink")"
  peer_idx="$(sudo ip netns exec "$peer_ns" cat "/sys/class/net/$peer_dev/ifindex")"
  peer_link="$(sudo ip netns exec "$peer_ns" cat "/sys/class/net/$peer_dev/iflink")"
  [ "$our_peer" = "$peer_idx" ] && [ "$peer_link" = "$our_idx" ] ||
    stop "Veth peer identity mismatch for $dev/$peer_dev"
  echo "PEER_OK: $ns/$dev <-> $peer_ns/$peer_dev"
done

for item in "$s:2" "$r:2" "$o:4"; do
  IFS=: read -r ns want <<< "$item"
  [ "$(sudo ip -n "$ns" -o link show | wc -l)" -eq "$want" ] ||
    stop "$ns interface inventory mismatch"
done
members="$(sudo ip netns exec "$o" bridge link show)"
[ "$(printf '%s\n' "$members" | grep -c 'master br-ha0')" -eq 2 ] ||
  stop "Observer bridge port count not exactly 2"
echo "$members"

echo "========== ASSIGN ONLY LAB IPv4 ADDRESSES =========="
sudo ip -n "$s" addr add 10.250.42.10/24 dev ha-s0
sudo ip -n "$r" addr add 10.250.42.20/24 dev ha-r0

echo "========== ACTIVATE LAB DEVICES (KERNEL IPv6 CONTROL TRAFFIC POSSIBLE) =========="
sudo ip -n "$o" link set dev br-ha0 up
sudo ip -n "$o" link set dev ha-o0 up
sudo ip -n "$o" link set dev ha-o1 up
for ns in "$s" "$r" "$o"; do sudo ip -n "$ns" link set dev lo up; done
sudo ip -n "$s" link set dev ha-s0 up
sudo ip -n "$r" link set dev ha-r0 up

echo "========== STATIC ISOLATION AND ADDRESS POSTCHECK =========="
for item in "$s:ha-s0:10.250.42.10/24:10.250.42.20" \
            "$r:ha-r0:10.250.42.20/24:10.250.42.10"; do
  IFS=: read -r ns dev addr peer <<< "$item"
  [[ "$(sudo ip -n "$ns" -o -4 addr show dev "$dev")" == *"inet $addr "* ]] ||
    stop "$ns/$dev address mismatch"
  [[ "$(sudo ip -n "$ns" -o link show dev "$dev")" == *"UP,LOWER_UP"* ]] ||
    stop "$ns/$dev not UP/LOWER_UP"
  route="$(sudo ip -n "$ns" -4 route get "$peer")"
  [[ "$route" == *"dev $dev"* ]] || stop "$ns peer FIB not via $dev"
  echo "PEER_ROUTE_OK: $ns -> $peer ($route)"
done
for dev in br-ha0 ha-o0 ha-o1; do
  [ -z "$(sudo ip -n "$o" -o -4 addr show dev "$dev")" ] ||
    stop "Unexpected observer IPv4 on $dev"
done
for ns in "$s" "$r" "$o"; do
  for family in -4 -6; do
    if sudo ip -n "$ns" "$family" route show table all |
       grep -Eq '^default([[:space:]]|$)'; then
      stop "$ns has unexpected $family default route"
    fi
  done
  if sudo ip -n "$ns" -4 route get 1.1.1.1 >/dev/null 2>&1; then
    stop "$ns has unexpected external IPv4 route"
  fi
  if sudo ip -n "$ns" -6 route get 2606:4700:4700::1111 >/dev/null 2>&1; then
    stop "$ns has unexpected external IPv6 route"
  fi
  echo "LAB_ISOLATION_CHECK: $ns no default or sampled external FIB route"
  sudo ip -n "$ns" -br link
done

echo "========== HOST NETWORK SNAPSHOT =========="
[ "$(readlink /proc/self/ns/net)" = "$host_netns" ] || stop "Host netns changed"
[ "$(ip -o link show)" = "$host_links" ] || stop "Host links changed"
[ "$(ip -o -4 addr show | awk '$3=="inet" {print $2,$4}' | sort)" = "$host_ipv4" ] ||
  stop "Host stable IPv4 address/prefix inventory changed"
[ "$(ip -4 route show table main)" = "$host_routes4" ] ||
  stop "Host main IPv4 route snapshot changed"
[ "$(ip -4 rule show)" = "$host_rules4" ] || stop "Host IPv4 rules changed"
[ "$(ip -6 rule show)" = "$host_rules6" ] || stop "Host IPv6 rules changed"
[ "$(ip -d -br link show type veth)" = "$host_veth" ] ||
  stop "Host veth inventory changed"
[ "$(bridge link show)" = "$host_bridge" ] ||
  stop "Host bridge port inventory changed"
echo "HOST_SNAPSHOT: unchanged"
echo "RESULT: S3-A REBUILT LAB + STATIC ISOLATION PASS (NO DELIBERATE PACKET PROBES)"
BASH
```

**Expected:** three new namespaces with new distinct inodes, sender `ha-s0=10.250.42.10/24` and receiver `ha-r0=10.250.42.20/24`, observer `br-ha0` with exactly two veth ports `ha-o0`, `ha-o1`, all UP/LOWER_UP, reverse veth `ifindex/iflink` identities match, routing uses only owned lab links and rejects sampled external destinations, no host veth/bridge port added, host network identity/links/stable IPv4 prefixes/IPv4 main routes and policy rules unchanged.

**Safety:** sudo affects exclusively the exact three new namespaces, four veth endpoints and one observer-local bridge. Link activation can create *automatic kernel IPv6 DAD/neighbor packets*; no user-generated ICMP/ARP payloads or capture in S3-A. No host firewall/sysctl/NAT, physical Wi-Fi/WARP, Docker/libvirt or USB adapter changes. If any precondition, partial creation or host snapshot fails, stop and paste output; do not rerun blindly. The script intentionally does **not** auto-delete partially created lab devices. Do not use raw `ip -o -4 addr show` text for host equivalence: normalize to interface/prefix pairs to avoid dynamic lease lifetime fields.

**Next independent gate:** Operator output for S3-A is reviewed before any passive capture or intentional lab packet stimulus. Later S3-B capture involves B5 CLI on an **observer namespace interface**, not host `wlan0` or `CloudflareWARP`; run first bounded passive capture with a trusted local evidence path, then a separately coordinated bounded owned packet source. S4 PCAP/replay parity remains separate. Original local repo protected manuscript edits must remain untouched.

---

## S3-A — Same internal lab rebuilt from zero: PASS (2026-12-02)

**Source:** Operator-pasted full output of the S3-A one-shot namespace construction and static isolation script. **Engineering decision: `S3_A_LAB_REBUILD_ACCEPTED` for repeatable topology construction and static inspection.** No deliberate user packet probes or passive capture occurred during this S3-A execution. Kernel IPv6 link initialization may emit DAD/ND traffic.

| Requirement | Observed operator evidence |
|---|---|
| Precheck | Original host namespace `net:[4026531833]`; exact lab names were free |
| New namespaces | Sender inode `4026532844`, receiver `4026533149`, observer `4026533202`; all distinct |
| Veth peers | `hn-aiss-sender/ha-s0`↔`hn-aiss-observer/ha-o0`, `hn-aiss-receiver/ha-r0`↔`hn-aiss-observer/ha-o1`; both `PEER_OK` |
| Bridge | `br-ha0` with exactly `ha-o0`, `ha-o1`, initially disabled during creation |
| IPv4 endpoint configuration | Sender `10.250.42.10/24`; receiver `10.250.42.20/24` |
| FIB (packetless) | Sender `10.250.42.20 dev ha-s0 src 10.250.42.10`; reverse receiver `10.250.42.10 dev ha-r0 src 10.250.42.20` |
| Active links | `ha-s0`, `ha-r0`, `ha-o0`, `ha-o1`, `br-ha0` UP/LOWER_UP, loopbacks UP |
| Observer IPv4 | No IPv4 assigned to bridge/ports |
| External routing | No default routes or sampled external IPv4/IPv6 FIB destinations in any lab namespace |
| Host preservation | `HOST_SNAPSHOT: unchanged` for original netns, link list, **normalized** IPv4 prefixes, main IPv4 routes, WARP IPv4/IPv6 policy rules, host bridge/veth inventory |
| Exact script marker | `RESULT: S3-A REBUILT LAB + STATIC ISOLATION PASS (NO DELIBERATE PACKET PROBES)` |

**Interpretation:** We successfully repeated the physical host-independent three-netns/two-veth/one-internal-bridge construction after exact teardown, with newly assigned namespace inodes. This independently strengthens network engineering reproducibility; no actual packet connectivity or passive capture has yet been verified on this second build. The automatically chosen bridge MAC may match a port MAC; duplicate observer IPv6 link-local behavior remains outside this IPv4-only test plan.

**Scope boundary:** S2 stays accepted **only for bounded engineering demonstration**, not for measured zero physical-NIC leakage or research attack/detector claims. S3 passive-capture acceptance and S4 PCAP-replay parity remain pending; no actual firewall action, live 115-feature inference or synthetic OOD scoring is implied.

**Next gate:** Plan a bounded observer-interface passive sniffer run with capture filter restricted to owned `10.250.42.0/24` traffic and exact packet-generation limits. Verify local CLI runtime and evidence logging before issuing traffic. Preserve unmodified engineering raw outputs outside Git; avoid taking over host `wlan0`, `CloudflareWARP`, USB `ipheth` or existing virtual bridges.

---

## S3-B — B5 passive ingestion plus simultaneous raw PCAP on observer `ha-o0` (AUTHORIZED / EXECUTION PENDING)

**Source code reviewed:** `src/homenet_aiss/ingestion/cli.py`, `sniffer.py`, `capture_log.py`, `packet_types.py`, `ingestion/pcap_replay.py`, and B5 runbook. The CLI requires explicit `--interface`, supports bounded duration, BPF `--filter`, `--output` JSONL and session ID. `LiveSniffer` uses Scapy `AsyncSniffer(store=False)` and emits `SESSION_START`, `PACKET_OBSERVED`, `SESSION_STOP`, parse/drop evidence. **No 115-feature extraction or live model inference.**

**Permission/safety:** Owner's 2026-12-02 standing authorization covers bounded lab-owned R2 work. S3-A just passed with identical owned interfaces. This script operates on exactly `hn-aiss-observer/ha-o0`, `hn-aiss-sender/ha-s0`, `hn-aiss-receiver/ha-r0`. It does not sniff the host `wlan0`, `CloudflareWARP` or USB interface; it does not attach any veth to the host, run ARP spoofing, scan, attempt containment or modify host network config. A single execution sends at most 3 ICMP echo requests in each direction; kernel ARP/IPv6 control traffic may occur but the BPF filter stores IPv4 ICMP only.

**Evidence:** A unique `$HOME/homenet-aiss-evidence/S3B-...` directory outside Git stores B5 JSONL, raw PCAP, two ping transcripts, capture process logs, manifest with local SHA/interface/filter, summary and hashes. Actual file paths/hashes are only known after operator execution; never invent. Capture processes are bounded by internal timeout and B5's own `--duration`. All STOP/FAIL cases preserve evidence; no automatic rerun or network cleanup. Root-owned raw files may require sudo for review.

### Operator command: S3-B

```bash
bash <<'BASH'
set -Eeuo pipefail
export LC_ALL=C
trap 'rc=$?; echo "RESULT: S3-B STOP/FAIL (exit $rc at line $LINENO). Preserve evidence and namespace state; do not rerun." >&2' ERR
stop() { echo "STOP: $*" >&2; exit 1; }

s=hn-aiss-sender
r=hn-aiss-receiver
o=hn-aiss-observer
filter='icmp and src net 10.250.42.0/24 and dst net 10.250.42.0/24'

echo "========== S3-B PRECHECK: OWNED, ISOLATED ACTIVE LAB =========="
sudo -v || exit 1
[ "$(readlink /proc/self/ns/net)" = 'net:[4026531833]' ] ||
  stop "Not in accepted default host netns"
[ "$(git rev-parse HEAD)" = 'c1b7e7946edbace20c99705935edbeec8de37486' ] ||
  stop "Local checkout has changed: review before capture"
test -x "$PWD/.venv/bin/python" || stop "Project virtualenv Python missing"
PYTHONPATH="$PWD/src" "$PWD/.venv/bin/python" -c 'from homenet_aiss.ingestion.cli import main; import scapy; print("B5_CLI_AND_SCAPY: IMPORT_OK")'
command -v tcpdump >/dev/null || stop "tcpdump missing"
command -v timeout >/dev/null || stop "timeout missing"
for item in "$s:4026532844:2" "$r:4026533149:2" "$o:4026533202:4"; do
  IFS=: read -r ns inode count <<< "$item"
  [ -e "/run/netns/$ns" ] || stop "Missing $ns"
  [ "$(sudo stat -Lc %i "/run/netns/$ns")" = "$inode" ] ||
    stop "$ns identity differs from S3-A"
  [ "$(sudo ip -n "$ns" -o link show | wc -l)" -eq "$count" ] ||
    stop "$ns link inventory changed"
  [ -z "$(sudo ip netns pids "$ns")" ] ||
    stop "Unexpected process in $ns"
  for family in -4 -6; do
    if sudo ip -n "$ns" "$family" route show table all |
       grep -Eq '^default([[:space:]]|$)'; then
      stop "$ns unexpected $family default route"
    fi
  done
  if sudo ip -n "$ns" -4 route get 1.1.1.1 >/dev/null 2>&1; then
    stop "$ns unexpected external IPv4 FIB route"
  fi
done
for item in "$s:ha-s0:10.250.42.10/24:10.250.42.20" \
            "$r:ha-r0:10.250.42.20/24:10.250.42.10"; do
  IFS=: read -r ns dev ipaddr peer <<< "$item"
  [[ "$(sudo ip -n "$ns" -o -4 addr show dev "$dev")" == *"inet $ipaddr "* ]] ||
    stop "$ns/$dev address mismatch"
  [[ "$(sudo ip -n "$ns" -o link show dev "$dev")" == *"UP,LOWER_UP"* ]] ||
    stop "$ns/$dev link not operational"
  [[ "$(sudo ip -n "$ns" -4 route get "$peer")" == *"dev $dev"* ]] ||
    stop "$ns route to owned peer unexpected"
done
[ "$(sudo ip netns exec "$o" bridge link show | grep -c 'master br-ha0')" -eq 2 ] ||
  stop "Observer bridge membership changed"
[[ "$(sudo ip -n "$o" -o link show dev ha-o0)" == *"UP,LOWER_UP"* ]] ||
  stop "Observer ha-o0 down"
if ip -o link show | grep -Eq '(^|[ :])(ha-s0|ha-r0|ha-o0|ha-o1|br-ha0)(@|:)'; then
  stop "Unexpected lab endpoint in host network namespace"
fi

echo "========== CREATE UNIQUE LOCAL EVIDENCE DIRECTORY =========="
evidence_root="$HOME/homenet-aiss-evidence"
mkdir -p "$evidence_root"
chmod 700 "$evidence_root"
run_dir="$(mktemp -d "$evidence_root/S3B-$(date -u +%Y%m%dT%H%M%SZ)-XXXXXXXX")"
echo "EVIDENCE_DIR: $run_dir"
printf 'mode=S3_B_PASSIVE_LAB_ICMP\nlocal_git_sha=%s\nhost_netns=%s\nobserver_netns_inode=4026533202\ninterface=hn-aiss-observer/ha-o0\nfilter=%s\nowned_sender=10.250.42.10\nowned_receiver=10.250.42.20\nplanned_echo_requests_each_direction=3\n' \
  "$(git rev-parse HEAD)" "$(readlink /proc/self/ns/net)" "$filter" > "$run_dir/manifest.txt"

echo "========== START B5 PASSIVE JSONL SNIFFER =========="
sudo ip netns exec "$o" timeout -s TERM -k 3s 19s \
  env PYTHONPATH="$PWD/src" "$PWD/.venv/bin/python" \
  -m homenet_aiss.ingestion.cli \
  --interface ha-o0 --filter "$filter" \
  --duration 14 --output "$run_dir/b5-capture.jsonl" \
  --session-id HN-AISS-CAPTURE-S3B-001 \
  --notes "Isolated x86 namespace testbed; benign ICMP only; no model inference" \
  > "$run_dir/b5-console.txt" 2>&1 &
b5_pid=$!

echo "========== START RAW PCAP ON SAME OBSERVER VETH =========="
sudo ip netns exec "$o" timeout -s INT -k 3s 19s \
  tcpdump -p -nn -i ha-o0 -s 0 -U -c 12 -Z root \
  -w "$run_dir/ha-o0-icmp.pcap" "$filter" \
  > "$run_dir/tcpdump-console.txt" 2>&1 &
pcap_pid=$!

echo "========== WAIT FOR BOTH CAPTURE PROCESSES TO BE READY =========="
ready=0
for attempt in $(seq 1 40); do
  if sudo test -s "$run_dir/b5-capture.jsonl" &&
     sudo grep -q '"event_type": "SESSION_START"' "$run_dir/b5-capture.jsonl" &&
     grep -q 'listening on' "$run_dir/tcpdump-console.txt"; then
    ready=1
    break
  fi
  if ! kill -0 "$b5_pid" 2>/dev/null || ! kill -0 "$pcap_pid" 2>/dev/null; then
    break
  fi
  sleep 0.25
done
[ "$ready" -eq 1 ] || {
  echo "B5 diagnostic:"; cat "$run_dir/b5-console.txt" || true
  echo "tcpdump diagnostic:"; cat "$run_dir/tcpdump-console.txt" || true
  stop "Capture process was not ready; NO deliberate ping executed"
}
sleep 1
echo "CAPTURE_PROCESSES: READY"

echo "========== OWNED BENIGN TRAFFIC: EXACTLY 3 PINGS EACH DIRECTION =========="
sudo ip netns exec "$s" ping -4 -n -c 3 -W 2 -w 10 -I ha-s0 10.250.42.20 |
  tee "$run_dir/sender-ping.txt"
sudo ip netns exec "$r" ping -4 -n -c 3 -W 2 -w 10 -I ha-r0 10.250.42.10 |
  tee "$run_dir/receiver-ping.txt"
for f in "$run_dir/sender-ping.txt" "$run_dir/receiver-ping.txt"; do
  grep -Eq '3 packets transmitted, 3 received, 0% packet loss' "$f" ||
    stop "Not all three echoes returned; preserve raw capture"
done

echo "========== WAIT FOR BOUNDED CAPTURE EXIT =========="
if wait "$pcap_pid"; then
  echo "PCAP_PROCESS: EXIT_0"
else
  stop "tcpdump failed or reached 19-second safety timeout"
fi
if wait "$b5_pid"; then
  echo "B5_PROCESS: EXIT_0"
else
  stop "B5 sniffer failed or reached 19-second safety timeout"
fi

echo "========== VERIFY B5 EVENT SUMMARY =========="
sudo "$PWD/.venv/bin/python" - "$run_dir/b5-capture.jsonl" <<'PY'
import json, sys
from collections import Counter
from pathlib import Path
f = Path(sys.argv[1])
events = [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
kind = Counter(x["event_type"] for x in events)
obs = [x["data"] for x in events if x["event_type"] == "PACKET_OBSERVED"]
flows = Counter((x.get("src_ip"), x.get("dst_ip"), x.get("protocol")) for x in obs)
print("EVENT_TYPES:", dict(kind))
print("OBSERVED_FLOW_COUNTS:", dict(flows))
stops = [x["data"] for x in events if x["event_type"] == "SESSION_STOP"]
if len(stops) != 1:
    raise SystemExit("STOP: B5 session did not close exactly once")
session = stops[0]
for name in ("observed_packet_count","parse_error_count","ingestion_queue_drop_count"):
    print(name.upper()+":", session.get(name))
if session.get("capture_interface") != "ha-o0":
    raise SystemExit("STOP: incorrect capture interface")
if session.get("parse_error_count") != 0 or session.get("ingestion_queue_drop_count") != 0:
    raise SystemExit("STOP: B5 parser or queue reported errors/drops")
if len(obs) != 12:
    raise SystemExit(f"STOP: expected 12 B5 ICMP frames; observed {len(obs)}")
if flows.get(("10.250.42.10","10.250.42.20","ICMP")) != 6 or flows.get(("10.250.42.20","10.250.42.10","ICMP")) != 6:
    raise SystemExit("STOP: B5 directions/protocol counts unexpected")
print("B5_METADATA_COUNTS: PASS")
PY

echo "========== VERIFY AND HASH RAW PCAP (NO REPLAY YET) =========="
sudo tcpdump -nn -r "$run_dir/ha-o0-icmp.pcap" "$filter" | \
  tee "$run_dir/pcap-readable.txt"
[ "$(wc -l < "$run_dir/pcap-readable.txt")" -eq 12 ] ||
  stop "PCAP count not 12; preserve evidence"
sudo sha256sum "$run_dir/b5-capture.jsonl" "$run_dir/ha-o0-icmp.pcap" |
  tee "$run_dir/sha256.txt"
echo "EVIDENCE_DIR: $run_dir"
echo "RESULT: S3-B B5 LIVE PASSIVE METADATA + RAW PCAP CAPTURE PASS"
BASH
```

**Acceptance:** Verify exact current S3-A namespace inodes and links, no namespace default routes or sampled external FIB paths, no host-facing lab interface, B5 runtime imports and unique evidence path. Start B5 and tcpdump within observer namespace, ensure capture processes are running before traffic. Execute 3 owned echo requests each way and require 3/3 replies. Expect 12 IPv4 ICMP frames on `ha-o0` (6 packets each direction), B5 one `SESSION_STOP` with zero parsing/queue drops and expected counts, PCAP 12 recorded packet rows, and SHA-256 manifests. **S4 replay comparison is not performed by S3-B**; no model inference.

**Known limitations/failure semantics:** B5 JSONL timestamps are observation processing timestamps, while PCAP packet timestamps are capture timestamps; do not demand exact textual JSONL↔PCAP timestamp equality in S4. A capture process can fail due to missing CAP_NET_RAW, unavailable libpcap/BPF or driver errors. The command's success marker is only an engineering capture gate; it is not a calibration, no-leak measurement or IDS latency result. Strict 12-packet expectations may fail if capture misses frames; preserve partial PCAP/JSONL for loss analysis rather than assuming the lab is insecure. No automatic retry if failure; the packet budget was consumed.
