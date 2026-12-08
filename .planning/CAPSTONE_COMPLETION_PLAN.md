# HomeNet-AiSS: Capstone Completion & Engineering Plan

> **HISTORICAL B4–B12 PLAN:** Do not execute these older phases or their Jetson dependencies as the current tasks. Active laptop-only implementation milestones, including deception, are in [Control Repository Index](../docs/capstone/CONTROL_REPO_INDEX.md) and [Remaining Vision Roadmap](../docs/capstone/HOMENET_AISS_REMAINING_VISION_ROADMAP.md). **M0 is IN PROGRESS** and is not closed by this documentation change. Frozen B6-B2 remains NO-GO.

This document governs the remaining engineering phases required to deliver the final live-device capstone demonstration and prepare the final academic report.

## Phased Implementation Roadmap

### Phase B4: Capstone Requirements Completion Lock [COMPLETED - CORRECTED]
- Comprehensive audit of Proposal, PRD, Architecture, and Roadmap against codebase.
- Reconciled conflicts (Consensus vs Confidence, Firewall vs VLAN, x86_64 vs Jetson, RQ3 boundary).
- Produced completion lock matrix and dependency plan.

### Phase B5: Live Ingestion & Device Identity [COMPLETED - ENGINEERING INCREMENT ACCEPTED]
- Scope strictly limited to: passive packet capture (`scapy.AsyncSniffer`), packet metadata/timestamps, interface lifecycle, passive device identity (ARP/DHCP sniffing + OUI lookup), manual device mapping overrides, and capture logging.
- Does NOT attempt 115-feature extraction.
- Tests: `tests/test_live_ingestion.py`.

### Phase B6-A: Live 115-Feature Semantic Compatibility Lock [COMPLETED - CORRECTIVE REVIEW LOCKED]
- Formal semantic investigation of the frozen 115-feature N-BaIoT model contract.
- Established per-packet AfterImage incremental damped statistics semantics (5 streams: MI_dir [15], H [15], HH [35], HH_jit [15], HpHp [35] = 115 features).
- Ruled out conventional 5-tuple completed flow aggregation as incompatible with frozen model inputs.
- Status: `B6A_CORRECTIVE_REVIEW_COMPLETE`.
- Disposition: `B6A_PARTIALLY_COMPATIBLE_REQUIRES_ADAPTER_WORK`.

### Phase B6-B: Live Packet Stream Extractor & Detection Adapter [AWAITING HUMAN AUTHORIZATION]
- Await human authorization for B6-B after B6-A corrective review.
- Status: `B6B_AWAITING_HUMAN_AUTHORIZATION`.
- Scope when authorized: Clean-room `stream_stats.py` and `packet_feature_adapter.py` validated against reference golden vectors before connecting to frozen detector inference.
- Tests: `tests/test_packet_feature_adapter.py` (pending authorization).

### Phase B7: Safe Network Action Executor
- Implement `src/homenet_aiss/executor/network_actions.py` (`tc` rate-limiting, `iptables`/`nftables` block/redirect, rollback commands).
- Implement safety guardrails (management subnet allowlist, auto-expire dry-run timers).
- Tests: `tests/test_network_actions.py`.

### Phase B8: Deception Honeypot & Session Logging
- Configure containerized Cowrie (SSH/Telnet) + Flask HTTP device mock in `docker/honeypot/`.
- Setup isolated Docker bridge (`honeypot-net`) with strict LAN egress DROP rules.
- Implement session logger emitting JSONL to `data/honeypot/`.
- Tests: `tests/test_honeypot_isolation.py`.

### Phase B9: Live Service & Dashboard Integration
- Wire live sniffer, decision engine, action executor, and web console via FastAPI WebSocket / REST.
- Update web UI with live/simulated mode toggle, active device cards, consensus badges, and rollback buttons.
- Tests: `tests/test_live_service_integration.py`.

### Phase B10: Full Controlled-Device Rehearsal
- Conduct end-to-end rehearsal on 2-4 testbed devices.
- Capture demo evidence log (`HN-AISS-DEMO-<YYYYMMDD>-001`).

### Phase B11: Final Demo Evidence Lock
- Package demo runbook, configuration manifests, sample PCAPs, and screencasts.

### Phase B12: Manuscript Assembly & Capstone Final Submission
- Assemble final LaTeX paper and capstone project report.
- Sync all empirical evidence from frozen RQ1, RQ2, and RQ4 registries.
