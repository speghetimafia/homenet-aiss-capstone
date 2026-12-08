# Project Research Summary

**Project:** HomeNet-AiSS  
**Domain:** Edge-deployable, reproducible research system for adaptive home-IoT cyber-defence  
**Researched:** 2026-08-14  
**Confidence:** MEDIUM

## Executive Summary

HomeNet-AiSS is not primarily a dashboard or a generic intrusion-detection product. It is a controlled edge-security research system whose defensible contribution is a contextual, detector-consensus-aware response policy: can it reduce unnecessary containment of benign IoT activity without weakening attack containment? Experts build this kind of work by fixing the research question, data semantics, safety boundary, baselines, and evaluation protocol before implementation, then preserving an auditable chain from source traffic through flow features, policy decisions, network actions, and outcome evidence.

The recommended implementation is deliberately small and CPU-first for a Jetson Nano 4GB: a pinned arm64 CPython 3.11 analysis container, Scapy/libpcap capture, a project-owned bounded flow aggregator, scikit-learn Isolation Forest baseline, SQLite plus JSONL/immutable artifacts, and Docker Compose. Capture and enforcement stay outside the detector container behind narrow host adapters. Build the static baseline and policy-evaluation harness before optional neural models, deception, adaptation, APIs, dashboards, or distributed services.

The central risks are methodological rather than coding difficulty: leakage or final-test tuning, treating public benchmark records as live gateway traffic, calling detector agreement calibrated confidence, unsafe experiments, and measuring detection while ignoring false-containment harm. Phase 0 is therefore a hard research lock. It must produce approved dataset/schema/split/metric/action/safety/reproducibility contracts before detector, policy, capture, or network-control implementation can make research-affecting choices.

## Key Findings

### Recommended Stack

Use a single-node, pinned, CPU-first pipeline. JetPack 4.6.6 / Jetson Linux R32.7.6 is the final supported Nano platform and must be treated as a frozen, hardware-verified host boundary; do not adopt JetPack 5/6 or Orin assumptions. Pin the arm64 image digest, package hashes, host/kernel details, model artifacts, and run configuration. A Nano smoke test—not generic documentation—must verify capture, model scoring, SQLite behavior, and action lifecycle.

**Core technologies:**

- **JetPack 4.6.6 / L4T R32.7.6:** Nano host/kernel boundary — exact release captured per run.
- **arm64 CPython 3.11 container + Docker Compose:** reproducible application topology without coupling dependencies to legacy JetPack userland.
- **Scapy 2.6.x + libpcap:** filtered live/offline capture — use kernel BPF, `store=False`, compact metadata, and loss counters.
- **Project-owned bounded flow aggregator:** deterministic, versioned flow semantics and feature extraction under research control.
- **NumPy/SciPy + scikit-learn 1.3.2 / Isolation Forest:** compact CPU baseline; freeze seed, scaler, schema, threshold procedure, and artifact metadata.
- **SQLite WAL + JSONL/PCAP/derived files:** local durable manifest and ledger, while keeping raw evidence immutable and outside a packet database.
- **Host action agent using iptables + tc:** least-privilege BLOCK/CONTAIN and RATE_LIMIT adapter, with idempotent TTL actions, verification, and receipts.
- **Redis Streams only when proven necessary; Cowrie and autoencoder only as optional profiles:** neither belongs in the baseline experiment path.

### Expected Features

The required product surface is an experiment contract and evidence chain, not a polished operational console. Table stakes are a literature/novelty dossier, threat model and lab safety boundary, exact dataset registry and capture cards, a canonical versioned feature schema with public-to-live mapping tests, group/time-aware split and leakage controls, frozen preprocessing and threshold rules, a baseline policy suite, action semantics, episode protocol, metrics/statistics plan, and complete run/result lineage.

**Must have (table stakes):**

- **Phase 0 research-position, threat, and safety dossier** — locks contribution, terminology, permitted tests, and reversible action semantics.
- **Dataset, feature, split, and preprocessing contracts** — prevent leakage and invalid public-to-live equivalence.
- **Reproducible policy-evaluation harness** — manifests, raw predictions/actions/telemetry, paired baselines, and regenerable analysis.
- **Action outcome ledger** — measures containment success, unnecessary containment, duration, recovery, and service impact.

**Should have (differentiators):**

- **Containment-versus-unnecessary-action utility curve** — the clearest evidence for the proposed policy value.
- **Feature availability/semantic-drift and leakage-audit reports** — make external-validity limits reviewable.
- **Detector-disagreement analysis and edge-feasibility profile** — test whether consensus adds value and whether it fits the target hardware.

**Defer (v2+ / separate ablation):**

- **Optional autoencoder and additional detector families** — only after a fixed classical baseline and resource/fairness protocol.
- **Cowrie redirect, deception-assisted adaptation, and automatic retraining** — require isolation, confirmed adversarial provenance, rollbackable models, and a separate hypothesis.
- **Dashboard, cloud/SIEM integration, enterprise IAM, Kubernetes, or broad VLAN orchestration** — add cost without strengthening the research claim.

### Architecture Approach

Use three hard planes: observation/evidence, deterministic decision, and narrowly privileged actuation. Components exchange versioned, idempotent event contracts carrying causal IDs, schema/configuration versions, timestamps, and run IDs. The policy emits declarative proposals only; a host actuator validates, applies, verifies, expires, and rolls back project-owned state. Public/live capture remain separate evidence domains even when mapped to the same canonical schema.

**Major components:**

1. **Capture adapter and flow constructor** — filtered passive/gateway or SPAN capture, bounded deterministic flows, locked `flow.v1` features, and loss/expiry telemetry.
2. **Evidence normalizer and durable ledger** — provenance-tagged context/Cowrie evidence, manifests, raw-output references, model/policy/action/evaluation records.
3. **Detector scorer** — frozen artifact compatibility checks plus scores and telemetry through a common detector interface.
4. **Risk fusion and consensus-aware policy** — explains context and missing values, computes agreement/reliability proxy, and issues MONITOR/RATE_LIMIT/BLOCK/CONTAIN/approved REDIRECT proposals with TTL and reason codes.
5. **Host actuator and re-evaluator** — proposal → validate → apply → verify → expire/rollback, then observes outcomes without automatic escalation or retraining.

### Critical Pitfalls

1. **Leakage and non-independent splits** — freeze group/time/device/scenario split manifests; fit all transforms only on training data; audit duplicates and overlap before every run.
2. **Final-test snooping** — select thresholds, weights, and models on training/validation only; treat any inspected final test as development data and replace it.
3. **Public-to-live schema mismatch** — version a canonical feature contract and explicit adapters; measure coverage and drift, keep domains separate, and reject ambiguous mappings.
4. **Agreement presented as confidence** — call it detector consensus/reliability proxy; reserve calibration claims for disjoint calibration data with reliability and proper-scoring evidence.
5. **Unsafe or overstated response experiments** — use an isolated, egress-controlled researcher-owned testbed, exact BLOCK/CONTAIN language, project-owned rule state, reachability checks, and tested rollback/kill switches.

## Implications for Roadmap

Based on research, suggested phase structure:

### Phase 0: Research Lock and Experiment Contract

**Rationale:** This is a mandatory gate, not preliminary paperwork. Every later component depends on the research question, novelty position, exact data semantics, safety scope, evaluation episodes, and frozen comparison rules.

**Delivers:** Literature/nearest-work matrix; final research questions and working hypotheses; threat model; safety-case template; terminology/action glossary; exact dataset registry and capture-card templates; canonical feature-schema and public-to-live mapping plan; split/leakage, preprocessing, threshold, baseline, metric/statistical, and reproducibility protocols.

**Addresses:** All table-stakes experiment-contract features, especially policy baselines and action-level outcome measures.

**Avoids:** Premature implementation, leakage, test snooping, invalid novelty claims, unsafe capture/attacks, false CVE certainty, and consensus-as-confidence claims.

### Phase 1: Reproducibility Foundations and Versioned Contracts

**Rationale:** Once methodology is locked, create the infrastructure that makes deviations visible before implementing research logic.

**Delivers:** Pinned arm64 environment/Compose specification, schema/configuration validation, experiment IDs/manifests, SQLite migrations and append-only result layout, fixture corpus, event contracts, artifact hashes, and contract/golden tests.

**Uses:** CPython 3.11 container, Docker Compose, SQLite/JSONL, pytest, Pydantic/JSON schemas.

**Implements:** Ledger and contract boundaries shared by every plane.

### Phase 2: Observation and Data-Quality Vertical Slice

**Rationale:** Detection and policy cannot be valid until the live and offline paths yield the locked, observable feature schema with known limits.

**Delivers:** PCAP replay and controlled passive/gateway/SPAN capture; BPF filtering; bounded flow construction; source adapters; canonical schema mapping tests; split manifests; capture loss, timeout, missingness, and drift diagnostics.

**Addresses:** Dataset/capture cards, public-to-live mapping, feature availability reports, and leakage audits.

**Avoids:** Random-row leakage, silently fabricated features, traffic retention overload, and benchmark-to-deployment overclaims.

### Phase 3: Frozen Baseline Decision and Evaluation Harness

**Rationale:** Establish the causal comparison before any automation: a policy claim requires matched episodes and fixed non-consensus baselines.

**Delivers:** Isolation Forest baseline; training/validation-only transforms and thresholds; deterministic risk fusion; anomaly-threshold-only, contextual-risk-only, and contextual-plus-consensus policies; dry-run proposal ledger; paired episode runner; detection, action-burden, service-impact, resource, confidence-interval, and ablation reports.

**Uses:** scikit-learn 1.3.2, project policy contracts, SQLite/JSONL result lineage.

**Avoids:** Final-test tuning, accuracy-only reporting, and agreement mislabeled as calibrated confidence.

### Phase 4: Safe Controlled Actuation and Re-evaluation

**Rationale:** Enforcement comes only after decision quality is observable and policy proposals can be evaluated without risking a household or production network.

**Delivers:** Isolated-testbed host action agent; MONITOR/RATE_LIMIT/BLOCK/CONTAIN action contracts; TTL, ownership tags, validation, application receipts, reachability probes, rollback/reconciliation, failure injection, and post-action outcome ledger.

**Uses:** Host-native iptables on Nano JetPack 4 and tc; investigate nftables only after exact-host validation.

**Avoids:** Detector `NET_ADMIN`, arbitrary shell control, DROP-as-VLAN language, bypassed paths, unmanaged rules, and unmeasured false containment.

### Phase 5: Deception, Optional Models, and Controlled Adaptation

**Rationale:** These are distinct experimental variables, not baseline features. Add them only when frozen baseline outcomes and safety conditions make their incremental value testable.

**Delivers:** Isolated Cowrie evidence normalizer; optionally approved REDIRECT experiments; optional autoencoder behind the common scorer; provenance-segregated adaptation candidate workflow; frozen-vs-adapted ablation and rollbackable model artifacts.

**Addresses:** Detector-disagreement analysis, controlled adaptation gate, and deception evidence linkage.

**Avoids:** Honeypot contamination of benign training, unsafe exposure/redirect routing, unverified arm64 ML stacks, and conflating adaptation with policy improvement.

### Phase 6: Edge Validation, Reproduction, and Reporting

**Rationale:** The capstone claim is complete only when evidence can be reproduced and edge feasibility is measured end-to-end on the target topology.

**Delivers:** Jetson Nano replay/live-testbed performance profile, clean-environment reproduction of a representative figure/table, finalized claim-to-artifact index, limitations/cross-domain report, and capstone-ready methods/results package.

**Avoids:** Development-machine performance claims, untraceable figures, and unsupported generalization/deployment assertions.

### Phase Ordering Rationale

- Phase 0 locks what a valid experiment means; Phases 1–2 enforce that contract in artifacts and data before research logic can drift.
- Phase 3 establishes the only comparison that can substantiate the core contribution: equal episodes, frozen detectors/action space, and policy-level false-containment outcomes.
- Phase 4 deliberately separates decision evidence from real network effect. Phase 5 adds high-variance, safety-sensitive variables only as ablations. Phase 6 validates both reproducibility and Nano feasibility.
- This order matches the architecture’s trust boundary: observe and record, decide deterministically, then apply constrained reversible actions.

### Research Flags

Phases likely needing deeper research during planning:

- **Phase 0:** Nearest-prior-work/novelty analysis, exact datasets/licenses/checksums, threat model, experiment ethics, split design, metrics/statistics, and final feature schema require explicit primary-source validation.
- **Phase 2:** Dataset-to-live feature semantics, flow timeout/directionality, gateway/SPAN topology, and cross-domain evaluation need targeted research and a small pilot capture.
- **Phase 3:** Consensus formula, score normalization, threshold selection, calibration boundaries, paired statistical tests, and action-utility metric definitions require a pre-registered protocol.
- **Phase 4:** Jetson-specific firewall/qdisc behavior, Docker interaction, connection tracking, DNS/DHCP preservation, and rollback require host/testbed research and hardware trials.
- **Phase 5:** Cowrie arm64 support, REDIRECT topology, honeypot isolation, autoencoder compatibility/determinism, and adaptation validity require dedicated research.

Phases with standard patterns (skip research-phase unless Phase 0 changes the methodology):

- **Phase 1:** Container pinning, manifest capture, SQLite migrations, schema validation, and replay/golden tests are established engineering patterns.
- **Phase 6:** Artifact packaging and resource benchmarking are standard once workload, metrics, and target topology are locked; verification remains required.

## Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| Stack | MEDIUM | Official documentation supports the choices, but Nano arm64 wheels/images, kernel behavior, and resource limits require target-hardware smoke tests. |
| Features | MEDIUM | NIST/ACM guidance and IDS literature strongly support the methodology, but exact dataset versions and novelty position remain Phase 0 decisions. |
| Architecture | MEDIUM | Component and safety boundaries are well supported by established documentation; eventing choice has a research-file tension (in-process queue baseline vs Redis architecture) that Phase 1 should resolve against measured need. |
| Pitfalls | MEDIUM | Cross-checked security-ML, safety, and platform guidance identifies credible risks; prevention effectiveness must be demonstrated through the locked protocol. |

**Overall confidence:** MEDIUM

### Gaps to Address

- **Research contribution/nearest work:** Complete and freeze the literature matrix before naming novelty or selecting a consensus formulation.
- **Dataset and live-domain contract:** Select exact sources/versions and prove a tested mapping; do not promise cross-domain transfer before semantic coverage and drift measurements.
- **Event transport decision:** Start in-process unless process isolation/replay needs are measured; if Redis Streams is adopted, document at-least-once/idempotency and resource costs. Resolve this before Phase 1 architecture freeze.
- **Nano deployment facts:** Produce arm64 dependency lock, capture and SQLite smoke results, and action-agent dry-run/rollback evidence on JetPack 4.6.6.
- **Network enforcement scope:** Verify actual packet path, direction, connection behavior, DNS/DHCP/control reachability, and recovery; use BLOCK/CONTAIN terminology unless genuine segmentation exists.
- **Deception/adaptation:** Keep optional until there are confirmed malicious-sample criteria, isolation proof, a separate approved hypothesis, and untouched before/after evaluation data.

## Sources

### Primary (HIGH confidence)

- [NVIDIA JetPack archive](https://developer.nvidia.com/embedded/jetpack-archive) — Jetson Nano support and final JetPack 4 line.
- [Scapy documentation](https://scapy.readthedocs.io/en/stable/usage.html) — filtered/non-storing capture behavior.
- [scikit-learn IsolationForest documentation](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.IsolationForest.html) — baseline detector API.
- [SQLite WAL documentation](https://www.sqlite.org/wal.html) — local WAL concurrency and operational limits.
- [Docker Compose reference](https://docs.docker.com/reference/compose-file/) — reproducible service topology.
- [NIST IR 8349](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=935850) — IoT network-behavior capture methodology.

### Secondary (MEDIUM confidence)

- [NIST AI RMF Playbook](https://airc.nist.gov/airmf-resources/playbook/measure/) and [ACM reproducibility guidance](https://reproducibility.sigmodconf.hosting.acm.org/index.html) — experiment documentation and result lineage.
- [N-BaIoT original paper](https://arxiv.org/abs/1805.03409) and [cross-evaluation of ML-based NIDS](https://arxiv.org/abs/2203.04686) — benchmark scope and cross-domain limitations.
- [Dos and Don'ts of Machine Learning in Computer Security](https://www.mlsec.org/docs/2022-sec.pdf) — leakage and unrealistic-evaluation risks.
- [scikit-learn probability calibration guidance](https://scikit-learn.org/stable/modules/calibration.html) — calibration requirements.
- [RFC 6815](https://www.rfc-editor.org/rfc/rfc6815.html) and [USENIX Security ethics guidelines](https://www.usenix.org/conference/usenixsecurity25/ethics-guidelines) — isolated testing and research harm minimization.
- [Redis Streams documentation](https://redis.io/docs/latest/develop/data-types/streams/), [nftables operations](https://wiki.nftables.org/wiki-nftables/index.php/Operations_at_ruleset_level), and [Linux tc manual](https://man7.org/linux/man-pages/man8/tc.8.html) — optional eventing and safe actuation patterns.

---
*Research completed: 2026-08-14*  
*Ready for roadmap: yes — Phase 0 Research Lock is the required entry gate.*
