# Requirements: HomeNet-AiSS

**Defined:** 2026-08-14
**Core Value:** Produce defensible, reproducible evidence for whether a contextual detector-consensus-aware response policy can reduce unnecessary IoT containment actions while preserving attack-containment effectiveness on edge-constrained home-network infrastructure.

## v1 Requirements

Requirements for the Phase 0 / research-foundation scope. Major detector, decision-policy, live network-control, deception, and adaptation implementation must not be treated as research-ready until the relevant Phase 0 gates pass.

### Research Position

- [ ] **RP-01**: The project has a systematic/current literature matrix covering nearest prior work, competing systems, benchmark limitations, adaptive response, IoT anomaly detection, and deception/adaptation where relevant.
- [ ] **RP-02**: The research gap, primary contribution, research questions, and hypotheses remain explicitly provisional until the literature review and nearest-prior-work analysis are complete.
- [ ] **RP-03**: The final Phase 0 research-gap statement is defensible against novelty threats and does not convert candidate novelty into an established claim.
- [ ] **RP-04**: The candidate contribution statement distinguishes the response-policy contribution from secondary directions such as lightweight edge detection, deception-assisted adaptation, and end-to-end systems evaluation.

### Experiment Contract

- [ ] **EC-01**: Phase 0 explicitly selects, justifies, documents, and locks exact dataset/version/source/hash values where practical.
- [ ] **EC-02**: Device, device-class, attack-family, attack-variant, benign, and malicious mapping rules are documented before experiments.
- [ ] **EC-03**: Train/validation/test and held-out-variant split strategies are locked before final evaluation.
- [ ] **EC-04**: Leakage-prevention rules cover correlated packets/flows/windows, devices, sessions, scenarios, transformations, labels, future information, and final-test access.
- [ ] **EC-05**: The exact feature schema is selected, justified, documented, versioned, and locked before model/policy experiments.
- [ ] **EC-06**: Public-dataset-to-live-traffic mapping is explicitly defined, tested, and caveated; public datasets and live testbed data are not assumed to share identical schemas or distributions.
- [ ] **EC-07**: Preprocessing, normalization, imputation, feature-selection, seed, and determinism policies are documented and locked.
- [ ] **EC-08**: Model configuration freeze rules are documented without prematurely hard-coding model hyperparameters merely because they appear in proposals or architecture notes.
- [ ] **EC-09**: Threshold-selection methodology and freeze point are documented; final thresholds are not selected using the final test set.

### Evaluation Methodology

- [ ] **EM-01**: Detection metrics include precision, recall/TPR, FPR, F1, confusion matrix, and PR-AUC and/or ROC-AUC where appropriate.
- [ ] **EM-02**: Response-policy metrics include false-positive containment, unnecessary containment burden, attack-containment effectiveness, containment latency, missed/delayed containment, and action cost if cost-based comparison is retained.
- [ ] **EM-03**: Systems/resource metrics include latency, throughput, CPU, RAM, queue depth, packet/flow loss, storage growth, and Jetson Nano feasibility where applicable.
- [ ] **EM-04**: Statistical tests are chosen according to data and experiment assumptions, not merely to obtain significance.
- [ ] **EM-05**: Confidence intervals, effect sizes, aggregation units, paired comparisons, missing/failed-run handling, and multiple-comparison handling are documented where appropriate.
- [ ] **EM-06**: The ablation plan isolates anomaly-threshold, contextual-risk, detector-consensus-aware policy, IF, AE, IF+AE, deception, adaptation, and systems/resource factors as applicable after Research Lock.

### Reproducibility Evidence

- [ ] **RE-01**: Every publication-grade experiment traces to experiment ID, Git commit, config, dataset/version/hash, seed, environment, and raw outputs.
- [ ] **RE-02**: Experiment manifest schema records command, timestamp, dirty-state marker, schema version, split ID, dependency versions, model artifacts, hardware/OS, and status.
- [ ] **RE-03**: Raw evidence is preserved separately from derived tables, figures, summaries, and plots.
- [ ] **RE-04**: Failed experiments are not overwritten or deleted; they remain traceable with status and failure evidence.
- [ ] **RE-05**: Model artifact naming/versioning and result schemas are documented before publication-grade runs.
- [ ] **RE-06**: At least one representative table or figure can be regenerated from preserved raw outputs in a clean, documented environment.

### Safety & Validity

- [ ] **SV-01**: The threat model defines assets, attacker capability, trusted components, controlled attack-testbed boundaries, permitted actions, exclusions, and safety controls.
- [ ] **SV-02**: IF/AE agreement is described as detector consensus, model agreement, or reliability proxy, not calibrated confidence unless experimentally validated.
- [ ] **SV-03**: Manufacturer/OUI risk heuristic is documented as distinct from exact device-specific CVE/CVSS attribution.
- [ ] **SV-04**: `iptables`/`nftables` DROP is documented as BLOCK/CONTAIN, not VLAN isolation.
- [ ] **SV-05**: Trusted-benign normality learning remains separate from adversarial adaptation unless an explicit approved experiment justifies otherwise.
- [ ] **SV-06**: Passive gateway/bridge capture or managed-switch SPAN/mirror capture is preferred over ARP spoofing for scientific experiments.
- [ ] **SV-07**: Confirmed malicious sample criteria and honeypot/deception evidence provenance are defined before adaptation uses those observations.

### Methodology-Neutral Foundations

- [ ] **MF-01**: Repository structure separates research docs, schemas, experiment configs, raw outputs, derived outputs, source code, tests, and artifacts.
- [ ] **MF-02**: Schema validation and tests exist for experiment manifests, dataset registry entries, feature schema, split manifests, model artifacts, result records, and action receipts.
- [ ] **MF-03**: Environment scaffolding supports pinned dependencies and reproducible local/Jetson-oriented setup without locking research methodology prematurely.
- [ ] **MF-04**: Fixtures and replay infrastructure support safe validation of schema, flow construction, and evaluation tooling before live experiments.
- [x] **MF-05**: Engineering increments can be shipped only when their acceptance criteria pass; GSD "Ship" does not mean a research gate passed, a hypothesis was supported, or a paper claim was validated.

### Gated Implementation Roadmap

- [ ] **GI-01**: Observation/capture/flow implementation is gated by locked feature schema, capture topology, dataset mapping, and data-quality requirements.
- [ ] **GI-02**: Offline model implementation includes IF vs AE vs IF+AE as a candidate RQ1 comparison unless literature review defensibly changes the design.
- [ ] **GI-03**: Response-policy implementation is gated by locked baselines, policy metrics, action cost semantics, detector-consensus terminology, threshold selection, and evaluation episodes.
- [ ] **GI-04**: Live network-control implementation is gated by safe actuation contracts, terminology, rollback, verification probes, and isolated-testbed approval.
- [ ] **GI-05**: Deception/adaptation implementation is gated by the Research Lock outcome; if RQ3 survives, Phase 0 must define adaptation hypothesis, held-out-variant protocol, confirmed-malicious criteria, and leakage protections.
- [ ] **GI-06**: Cowrie remains a replaceable implementation choice until deception architecture is locked.

## v2 Requirements

Deferred to future release or later gated implementation phases.

### Productization

- **PROD-01**: Polished dashboard/API beyond minimal experiment inspection.
- **PROD-02**: Cloud deployment or cloud SIEM/SOC integration.
- **PROD-03**: Mobile application.
- **PROD-04**: Enterprise IAM/authentication infrastructure.
- **PROD-05**: Kubernetes or heavy orchestration.
- **PROD-06**: Production-scale multi-node deployment.
- **PROD-07**: Production-grade VLAN orchestration.

### Advanced Research Extensions

- **ADV-01**: Broad cross-domain transfer claims beyond explicitly tested mappings.
- **ADV-02**: Production-grade NVD/CPE inventory and exact vulnerability attribution.
- **ADV-03**: Large-scale residential deployment studies beyond the controlled testbed.

## Out of Scope

Explicitly excluded. Documented to prevent scope creep.

| Feature | Reason |
|---------|--------|
| Cloud SIEM/SOC integration | Not required for the capstone research claim |
| Kubernetes/heavy orchestration | Too much operational complexity for Jetson Nano research artifact |
| Production dashboard/API polish | Reproducible evidence is the priority |
| Mobile app | Not relevant to Phase 0 or initial evidence generation |
| Enterprise IAM | Not central to the research question |
| Active network scanning as core sensing | Passive gateway/bridge or SPAN capture is scientifically preferred |
| ARP spoofing as preferred capture | Distorts the experimental topology and weakens validity |
| Uncontrolled internet attack experimentation | Unsafe and not reproducible |
| Real self-spreading malware outside isolated lab | Unsafe and outside capstone scope |
| DROP described as VLAN isolation | Incorrect terminology and overclaims enforcement |
| Blind benign retraining on honeypot traffic | Contaminates normality learning unless explicitly justified |

## Traceability

Which phases cover which requirements. Updated during roadmap creation.

| Requirement | Phase | Status |
|-------------|-------|--------|
| RP-01 | Phase 0 | Pending |
| RP-02 | Phase 0 | Pending |
| RP-03 | Phase 0 | Pending |
| RP-04 | Phase 0 | Pending |
| EC-01 | Phase 0 | Pending |
| EC-02 | Phase 0 | Pending |
| EC-03 | Phase 0 | Pending |
| EC-04 | Phase 0 | Pending |
| EC-05 | Phase 0 | Pending |
| EC-06 | Phase 0 | Pending |
| EC-07 | Phase 0 | Pending |
| EC-08 | Phase 0 | Pending |
| EC-09 | Phase 0 | Pending |
| EM-01 | Phase 0 | Pending |
| EM-02 | Phase 0 | Pending |
| EM-03 | Phase 0 | Pending |
| EM-04 | Phase 0 | Pending |
| EM-05 | Phase 0 | Pending |
| EM-06 | Phase 0 | Pending |
| RE-01 | Phase 1 | Pending |
| RE-02 | Phase 1 | Pending |
| RE-03 | Phase 1 | Pending |
| RE-04 | Phase 1 | Pending |
| RE-05 | Phase 1 | Pending |
| RE-06 | Phase 6 | Pending |
| SV-01 | Phase 0 | Pending |
| SV-02 | Phase 0 | Pending |
| SV-03 | Phase 0 | Pending |
| SV-04 | Phase 0 | Pending |
| SV-05 | Phase 0 | Pending |
| SV-06 | Phase 0 | Pending |
| SV-07 | Phase 0 | Pending |
| MF-01 | Phase 1 | Pending |
| MF-02 | Phase 1 | Pending |
| MF-03 | Phase 1 | Pending |
| MF-04 | Phase 2 | Pending |
| MF-05 | Phase 0 | Complete |
| GI-01 | Phase 2 | Pending |
| GI-02 | Phase 3 | Pending |
| GI-03 | Phase 3 | Pending |
| GI-04 | Phase 4 | Pending |
| GI-05 | Phase 5 | Pending |
| GI-06 | Phase 5 | Pending |

**Coverage:**

- v1 requirements: 43 total
- Mapped to phases: 43
- Unmapped: 0

---
*Requirements defined: 2026-08-14*
*Last updated: 2026-08-14 after roadmap creation*
