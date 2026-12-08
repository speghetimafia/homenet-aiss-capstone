> **Current project status, 2026-12-05:** M0–M5 engineering is scoped-closed and M6 dashboard engineering is merged on `main` at `905657a69059aff585d85bb278e755f738d25139`. M5-L3 remains inconclusive; detector effectiveness, genuine detector-triggered containment, B6-B2 and RQ3 remain explicitly unvalidated/NO-GO/deferred. The Phase-0-only and Jetson-target text below is historical. See [current control status](../docs/capstone/CURRENT_CONTROL_STATUS_20261205.md) and [repository audit](../docs/capstone/REPOSITORY_AUDIT_20261205.md). Research contracts remain authoritative.

# HomeNet-AiSS

> **CURRENT OVERRIDE (2026-12-05):** This file retains the *original* research proposal and Phase-0 planning text below for historical traceability; its statements that the project is still in Phase 0, that only scaffolding exists, and that Jetson is the delivery target are **not current operational status**. M0–M6 engineering milestones have shipped within scoped acceptance and are integrated on `main`; the current active work is test-count reconciliation, final report evidence and panel-demo preparation. Read [Control Repository Index](../docs/capstone/CONTROL_REPO_INDEX.md), [Remaining Vision Roadmap](../docs/capstone/HOMENET_AISS_REMAINING_VISION_ROADMAP.md), and [Repository Audit](../docs/capstone/REPOSITORY_AUDIT_20261205.md). No Jetson deployment. Scientific research gates remain authoritative for methodology.

## What This Is

HomeNet-AiSS is a final-year capstone and reproducible research system for adaptive cyber-defence of home IoT networks. The intended system is an edge-deployable Linux/Jetson pipeline that observes network traffic, constructs flows, detects anomalies, fuses contextual risk, selects detector-consensus-aware responses, applies network actions, uses deception/honeypot evidence, adapts, and re-evaluates outcomes.

The project is currently in **Phase 0: Research Lock**. Major detector, policy, network-control, deception, and adaptation implementation must not begin until the research position, methodology, datasets, feature schema, metrics, experiment protocol, and reproducibility requirements are explicitly locked.

## Core Value

Produce defensible, reproducible evidence for whether a contextual detector-consensus-aware response policy can reduce unnecessary IoT containment actions while preserving attack-containment effectiveness on edge-constrained home-network infrastructure.

## Requirements

### Validated

- ✓ GSD planning workflow and local codebase mapping are available — existing repository state
- ✓ Repository currently contains GSD/runtime scaffolding rather than the HomeNet-AiSS implementation — existing codebase map
- ✓ Project state can be tracked through `.planning/` artifacts and committed to git — existing GSD workflow

### Active

- [ ] Lock literature review, nearest prior work, novelty threats, and defensible research gap before major implementation
- [ ] Define final research questions, formal working hypotheses, and candidate contribution statement
- [ ] Select datasets with exact versions/sources and document hashes where practical
- [ ] Define train/validation/test split strategy, held-out attack-family or variant strategy, and leakage-prevention rules
- [ ] Define exact feature schema, preprocessing, normalization, random seeds, determinism policy, model configuration freeze rules, and threshold-selection methodology
- [ ] Define evaluation metrics for detection, response policy quality, systems performance, statistical comparisons, confidence intervals/effect sizes, and ablations
- [ ] Define reproducibility artifacts: experiment IDs, manifests, git commit capture, environment/dependency capture, config capture, seed capture, raw-output preservation, derived-result separation, model artifact naming, and result schema
- [ ] Define research safety and validity boundaries: threat model, isolated attack testbed, confirmed malicious sample criteria, trusted-benign learning rules, deception adaptation rules, and terminology constraints
- [ ] Establish methodology-neutral repository structure, schemas, tests, environment scaffolding, and experiment infrastructure

### Out of Scope

- Kubernetes or heavy orchestration — not needed for initial capstone research success
- Cloud deployment, cloud SIEM/SOC integration, and production-scale multi-node deployment — outside the controlled edge research target
- Mobile application and polished production dashboard — not prerequisites for experiments
- LLM/agent framework solely to justify the term "Agentic AI" — contribution must be research-grounded, not branding-driven
- Enterprise IAM/authentication infrastructure — not central to the home IoT defence research question
- Production-grade NVD/CPE inventory and vulnerability attribution — OUI/vendor heuristics are not exact device-model/firmware CVE evidence
- Active network scanning as a core sensing mechanism — passive/gateway or SPAN/mirror capture is preferred
- Uncontrolled internet attack experimentation or real self-spreading malware outside an isolated lab — unsafe and scientifically unnecessary
- ARP spoofing as the preferred scientific capture method — use natural gateway/bridge capture or managed-switch mirroring where possible
- Production-grade VLAN orchestration for the MVP — VLAN quarantine may remain a future engineering extension
- Describing `iptables`/`nftables` DROP as VLAN isolation — use accurate BLOCK/CONTAIN terminology
- Blindly retraining benign anomaly/normality models on malicious honeypot traffic — adversarial adaptation requires explicit experiment approval
- Large-scale residential deployment studies beyond the available controlled testbed — too broad for the initial capstone

## Context

The target implementation is an edge pipeline:

```text
packet capture / flow construction
→ anomaly detection
→ contextual risk fusion
→ detector-consensus-aware response policy
→ network action
→ deception / honeypot
→ adaptation
→ re-evaluation
```

Target platform and likely stack:

- NVIDIA Jetson Nano 4GB
- Linux / JetPack
- Python
- Docker / Docker Compose
- Scapy
- Redis Streams
- SQLite
- scikit-learn
- Optional autoencoder path
- `iptables` / `nftables` / `tc`
- Cowrie or a lightweight honeypot
- FastAPI

Current strongest candidate contribution:

A contextual, detector-consensus-aware response policy for autonomous IoT defence that combines anomaly evidence, vulnerability context, device importance, and detector agreement/reliability, then evaluates whether it reduces unnecessary containment actions compared with simpler anomaly-threshold and contextual-risk baselines. This is provisional until Phase 0 literature review and nearest-prior-work analysis are complete.

Secondary research directions:

- Lightweight per-device or per-device-class anomaly detection on resource-constrained edge hardware
- Deception-assisted adaptation using confirmed adversarial observations
- End-to-end edge systems/resource evaluation

Candidate datasets:

- N-BaIoT
- UNSW-NB15 as a possible supplementary/general network-security dataset
- Later controlled gateway/testbed IoT traffic for live-system and edge experiments

Preferred live capture topology:

- Linux bridge/router/gateway through which traffic naturally traverses
- Managed-switch SPAN/mirror capture

Own traffic collection should include controlled benign device activity and controlled attack/replay scenarios inside an isolated test environment. Public datasets and live testbed traffic must not be assumed to share identical schemas or distributions; mapping between datasets, feature extraction, device classes, and live traffic must be explicit before experiments.

## Constraints

- **Research lock**: Major implementation must wait until Phase 0 methodology is locked — prevents accidental novelty, leakage, or evaluation drift
- **Terminology**: Isolation Forest / autoencoder agreement must initially be called detector consensus, model agreement, or a reliability proxy, not calibrated confidence — calibration requires experimental proof
- **Data validity**: Do not tune against the final test set — preserves evaluation integrity
- **Training hygiene**: Do not mix malicious honeypot samples into benign normality training without an explicitly approved experiment — avoids corrupting normality assumptions
- **Capture method**: Prefer passive/gateway capture over ARP spoofing — supports defensible scientific methodology
- **Network action language**: Use MONITOR, RATE_LIMIT, BLOCK/CONTAIN, and REDIRECT accurately; do not describe packet DROP as VLAN quarantine — prevents overstating enforcement semantics
- **Vulnerability context**: Manufacturer/OUI heuristics are not exact device CVE/CVSS data — avoids false precision
- **Hardware**: Jetson Nano 4GB edge target — implementation must eventually account for constrained CPU, RAM, and throughput
- **Reproducibility**: Publication-grade experiments must run from traceable repository states with preserved raw outputs and captured configs — supports auditability

## Key Decisions

| Decision | Rationale | Outcome |
|----------|-----------|---------|
| Treat Phase 0 as Research Lock | Methodology must be defensible before implementation choices shape results | — Pending |
| Keep primary contribution provisional | Novelty claim depends on literature review and nearest-prior-work analysis | — Pending |
| Use detector consensus / reliability proxy terminology | Agreement is not calibrated confidence unless later proven | — Pending |
| Prefer passive gateway/SPAN capture | Produces cleaner scientific traffic collection than ARP spoofing | — Pending |
| Limit Phase 0 engineering to methodology-neutral foundations | Allows repository progress without silently changing research methodology | — Pending |
| Use accurate network-action terminology | BLOCK/CONTAIN via firewall rules is not VLAN isolation | — Pending |

## Evolution

This document evolves at phase transitions and milestone boundaries.

**After each phase transition** (via `$gsd-transition`):
1. Requirements invalidated? → Move to Out of Scope with reason
2. Requirements validated? → Move to Validated with phase reference
3. New requirements emerged? → Add to Active
4. Decisions to log? → Add to Key Decisions
5. "What This Is" still accurate? → Update if drifted

**After each milestone** (via `$gsd-complete-milestone`):
1. Full review of all sections
2. Core Value check — still the right priority?
3. Audit Out of Scope — reasons still valid?
4. Update Context with current state

---
*Last updated: 2026-08-14 after initialization*


## Binding current implementation scope (2026-12-04)

**Current delivery target: Linux x86_64 laptop only. Jetson Nano/JetPack/ARM64 deployment and benchmarking are not required.** Jetson mentions earlier in this historical GSD project brief describe original intent and must not be interpreted as current implementation obligations. Preserve old research evidence without rewriting its scientific claims.

**Remaining original-vision requirements are NOT cancelled:** autonomous defence under validated policy and scoped execution, isolated deception/honeypot and authorized REDIRECT, separately governed adversarial adaptation and re-evaluation, integrated tests, research benchmarking, and genuine laptop dashboard/physical IoT demonstration. The controlling engineering continuation and exit criteria are in `docs/capstone/HOMENET_AISS_REMAINING_VISION_ROADMAP.md` (M0–M6); the research roadmap and gates continue to control methodology and claims. In particular, RQ3 is deferred pending explicit research approval, canonical B6-B2 remains NO-GO, and live autonomous enforcement remains unvalidated and disabled by default.
