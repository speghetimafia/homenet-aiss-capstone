> **CURRENT TESTBED DIRECTION — 2026-11-29:** The two-laptop/switch/Jetson proposal below is historical, not a requirement. The active plan uses one owned Linux laptop with independent sender/receiver namespaces and an isolated veth/bridge observation point, contingent on S1 host inventory and S2 verification of *no path to any physical uplink*. Do not configure an interface, initiate live capture or generate traffic under this documentation-only decision. Use [LAPTOP_ONLY_CONTROLLED_TESTBED_ROADMAP.md](LAPTOP_ONLY_CONTROLLED_TESTBED_ROADMAP.md) as the active gate plan. B5 capture, replay metadata and B6-B2 model inference have distinct acceptance states.

---

# Controlled-network readiness (design; no live inference authorization)

Use two owned laptops and a physically isolated switch or dedicated isolated AP: laptop A generates explicitly authorized benign test traffic; laptop B observes a SPAN/mirror or gateway interface. An optional M5Stick/ESP32 may generate only controlled traffic on that network. An optional Jetson may host observation after its board revision, JetPack, Python and dependencies are inventoried. Do not connect this testbed to an uncontrolled residential/office network; do not use ARP spoofing.

1. Record topology, interface, operator, capture permission, start/stop times and expected traffic. Confirm the interface is the isolated capture interface. Grant only the necessary packet-capture privileges.
2. Use the B5 passive sniffer and session JSONL; record device observation identity provenance, bounded-queue drop counts and unsupported protocol diagnostics. Compare with a controlled packet count and capture-library/kernel loss telemetry where available; unknown loss is unavailable, not zero.
3. Save PCAP and JSONL outside Git with source hash, permissions and retention rules. `python -m homenet_aiss.ingestion.pcap_replay input.pcap --output new-output.jsonl` produces packet-indexed metadata with the original PCAP timestamps and SHA-256, without network access or model inference. It does not create the frozen 115-feature vector.
4. Compare replay records with source packet timestamps and expected endpoints. Treat observed addresses as observations, not automatic N-BaIoT model identities. Keep captures and failures append-only. Delete disposable testbed resources only under the operator's approved procedure.

The B6-B2 adapter remains NOT_AUTHORIZED; the research decision package covers the 100/115 discrepancy, H family, std/variance and independent oracle. No packet replay output should be sent to frozen models until that gate is separately satisfied.

## Future enforcement interface (not implemented)

An authorized isolated-lab executor must require explicit enablement and target/interface allowlists; use least privilege, uniquely owned rules, idempotent operations, TTL/expiry, structured receipts, independent reachability checks, deterministic rollback and emergency cleanup. Verify isolation from the host's primary network before any rule application. `ACTION_PROPOSED`, `ACTION_SIMULATED`, `ACTION_EXECUTED`, `ACTION_VERIFIED`, `ACTION_FAILED` and `ACTION_ROLLED_BACK` are distinct states; a simulated receipt proves no enforcement. BLOCK_CONTAIN means host/firewall containment, not VLAN isolation. No actual firewall command is authorized by this document.
