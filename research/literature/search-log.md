# HomeNet-AiSS Literature Search Log

artifact_status: NON-FINAL
claim_status: provisional
contract_status: proposed
engineering_acceptance_status: pending
research_gate_status: pending
hypothesis_outcome: not_evaluated
decision_evidence.research_gate: []
decision_evidence.hypothesis: []

## Search Workflow Boundary

Plugin/search summaries are discovery aids only. Important scientific claims must be checked against primary paper, publisher, DOI, or official repository evidence before they can support a gap, RQ, hypothesis, comparator, or contribution.

## Search-Run ID Convention

Search runs use `SR-YYYYMMDD-NNN`, where the date is the UTC/local execution date recorded by the reviewer and `NNN` is a zero-padded run number for that date.

## Search Log

| Search-run ID | Source / index | Query | Date | Result count | Screening decision | Included IDs | Excluded / deferred IDs | Backward snowball links | Forward snowball links | Bounded stopping contribution | Notes |
|---------------|----------------|-------|------|--------------|--------------------|--------------|-------------------------|-------------------------|------------------------|-------------------------------|-------|
| SR-20260814-001 | Web scholarly/publisher discovery leading to DOI record | `SVELTE Real-time intrusion detection in the Internet of Things DOI` | 2026-08-14 | Not used as corpus count | Include one tracer only | P-0001 | [] | pending-primary-review | pending-primary-review | Establishes skeleton path for nearest-work evidence; does not satisfy bounded stopping. | DOI verified at https://doi.org/10.1016/j.adhoc.2013.04.014. |
| SR-20260814-002 | Consensus scholarly discovery | `IoT anomaly detection per-device autoencoder Isolation Forest edge IDS benchmark dataset limitations` | 2026-08-14 | 10 returned | Candidate discovery for PASS A | P-0004, P-0005 | Bachar 2026 deferred until publisher verification in SR-20260814-005; other results held for later review | pending | pending | Identified IF/AE/edge-resource candidates; not exhaustive. | Discovery summaries treated as candidate evidence only. |
| SR-20260814-003 | Web scholarly/primary discovery | `N-BaIoT`, `Kitsune`, `IoT-23`, `Edge-IIoTset` primary/official sources | 2026-08-14 | Not used as corpus count | Include verified PASS A sources | P-0002, P-0003, P-0006, P-0007 | Kaggle/rehosted copies excluded where official sources exist | pending | pending | Verifies per-device AE, ensemble AE, and dataset records. | arXiv/UCI/GitHub/Zenodo/IEEE-style records used. |
| SR-20260814-004 | Web scholarly/primary discovery | `IoT IDS dataset benchmark limitations`, `TON_IoT`, `Arnaboldi Morisset IoT IDS evaluation` | 2026-08-14 | Not used as corpus count | Include dataset/design and review-background evidence | P-0008, P-0009 | Generic survey/product pages excluded | pending | pending | Adds dataset/testbed and evaluation-limitation evidence. | Arnaboldi & Morisset recorded as arXiv preprint/review background, not comparator. |
| SR-20260814-005 | Web/publisher verification | `Discretized-Isolation Forest`, `Quantized autoencoder RT-IoT2022`, `Edge AI smart homes DOI`, `Hybrid Autoencoder Isolation Forest DOI` | 2026-08-14 | Not used as corpus count | Include high-priority PASS A novelty threats and resource comparators | P-0004, P-0005, P-0010, P-0011 | Non-primary summaries excluded when publisher/DOI pages available | pending | pending | Verifies high-priority IF/AE edge and IF+AE novelty threats. | PASS A only; no response-policy claims inferred. |
| SR-20260814-006 | Consensus/web scholarly discovery | `risk-aware automated intrusion response asset value response cost intrusion response selection`; `IoT IIoT CVSS vulnerability asset criticality risk assessment intrusion response mitigation`; `uncertainty confidence detector disagreement consensus intrusion response automated mitigation`; exact-title PASS B searches | 2026-08-14 | Bounded PASS B checkpoint, not exhaustive | Candidate discovery for PASS B | P-0012, P-0013, P-0014, P-0015, P-0016, P-0017, P-0018, P-0019, P-0020, P-0021, P-0022 | Generic SOC surveys and detector-only ensemble papers deferred unless they materially constrain RQ2 | pending | pending | Identified decisive risk/cost/response-policy novelty threats and context/reliability comparators. | Discovery summaries treated as candidate evidence only. |
| SR-20260814-007 | Primary/publisher/official verification mini-pass | DOI/publisher/official repository checks for PASS B priority set and optional Hughes model-free IRS | 2026-08-14 | 11 retained records | Persist reviewed PASS B evidence with PARTIAL/UNVERIFIED fields where primary-method access was incomplete | P-0012, P-0013, P-0014, P-0015, P-0016, P-0017, P-0018, P-0019, P-0020, P-0021, P-0022 | Full RL/CMDP baselines deferred unless final RQ2 requires them; broad claim freeze deferred | pending | pending | Narrows RQ2 away from broad risk-aware automated-response novelty. | No PASS C evidence collected; no literature lock approval. |
| SR-20260814-008 | Consensus/web scholarly discovery | `IoT honeypot adaptive machine learning intrusion detection honeypot data`; `honeypot data train intrusion detection machine learning adaptation continual learning`; `adaptive honeypot dynamic deception orchestration IoT IIoT`; `continual learning intrusion detection unseen attack variants false positive catastrophic forgetting`; `deception assisted response policy adaptation honeypot reinforcement learning cyber defense` | 2026-08-14 | Bounded PASS C checkpoint, not exhaustive | Candidate discovery for PASS C | P-0023, P-0024, P-0025, P-0026, P-0027, P-0028, P-0029, P-0030, P-0031, P-0032, P-0033 | AIIPot, IoTPOT, SIPHON, HoneyPhy, QRASSH, adaptive honeypot engagement, honeypot-allocation, and related surveys deferred as supporting/background unless final synthesis requires them | pending | pending | Identified decisive deception/adaptation novelty threats without treating broad discovery as authority. | Sider Scholar access was blocked by reauthentication; plugin/search summaries remained discovery aids only. |
| SR-20260814-009 | Primary/publisher/official verification mini-pass | DOI/publisher/arXiv/USENIX/Crossref checks for decisive PASS C set: D3O-IIoT, HoneyIoT, SAGE, Q-Cowrie, CPDS, Wahab 2022, Prasath 2022, Banerjee 2026, Vishwakarma and Jain, Honey-block, BDML-IDHIS | 2026-08-14 | 11 retained records | Persist reviewed PASS C evidence with PARTIAL method fields where access was incomplete | P-0023, P-0024, P-0025, P-0026, P-0027, P-0028, P-0029, P-0030, P-0031, P-0032, P-0033 | No broad universal absence claim; further targeted verification remains possible for papers explicitly claiming honeypot-fed online detector retraining | SNOW-0008, SNOW-0009, SNOW-0010 | pending | Narrows RQ3 away from broad honeypot/adaptive-deception novelty and toward a bounded adaptation/evaluation protocol question. | Final synthesis closes Plan 00-02 after human review; literature gate research approval still belongs to Plan 00-06. |

## Inclusion / Exclusion Rationale Register

| Rationale ID | Applies to | Decision | Rationale | Reviewer action needed |
|--------------|------------|----------|-----------|------------------------|
| INR-0001 | P-0001 | include-as-tracer | Real DOI-linked IoT IDS paper useful to test evidence-chain structure. | Review full primary paper before using as substantive evidence. |
| INR-0002 | P-0002 | include-pass-a | Strong per-device deep-autoencoder IoT anomaly baseline and novelty threat to per-device benign-normality AE claims. | Do not claim exact train/split methodology beyond verified evidence. |
| INR-0003 | P-0003 | include-pass-a | Online unsupervised NIDS, ensemble-autoencoder comparator, and edge/resource-feasibility comparator. | Do not call smart-home or device-specific without primary-paper evidence. |
| INR-0004 | P-0004 | include-pass-a | Strong IF algorithm/resource-efficiency comparator. | Record iPhone edge-sensor benchmark limitation; not direct IoT network-intrusion comparator. |
| INR-0005 | P-0005 | include-pass-a | Strong lightweight AE/resource comparator, benign-normality-learning precedent, Raspberry-Pi deployment evidence. | Resolve preprocessing/split standardization question before borrowing methodology. |
| INR-0006 | P-0006, P-0007, P-0008 | include-pass-a | Dataset/benchmark/experimental-design evidence. | Do not treat as detector-model comparators. |
| INR-0007 | P-0009 | include-background | Review/background evidence for IoT IDS evaluation limitations. | Preserve preprint/review status; not a primary experimental comparator. |
| INR-0008 | P-0010 | include-high-priority-threat | Smart-home IF/LSTM-AE edge anomaly detection is a high-priority novelty threat. | Do not infer response-policy capability from anomaly detection alone. |
| INR-0009 | P-0011 | include-high-priority-threat | AE feature extraction plus IF anomaly identification is a high-priority novelty threat to generic AE+IF-combination claims. | Do not infer contextual risk or autonomous response capability. |
| INR-0010 | P-0012 | include-pass-b-high-priority-threat | Dynamic countermeasure selection establishes response-cost and operational-disruption-aware countermeasure selection as prior art. | Mark implementation/evaluation fields PARTIAL where full primary details were unavailable. |
| INR-0011 | P-0013 | include-pass-b-high-priority-threat | ARITO establishes risk-impact/response-impact-aware automated response with feedback. | Do not generalize to home-IoT gateway settings without a comparator contract. |
| INR-0012 | P-0014 | include-pass-b-high-priority-threat | Kholidy ARC establishes asset-criticality-aware autonomous CPS mitigation using abstract-level verified evidence. | Keep full method/testbed details PARTIAL until full paper review. |
| INR-0013 | P-0015 | include-pass-b-high-priority-threat | SH-IDS provides direct/adjacent 5G-IoT uncertainty/safety-aware automated response evidence. | Do not require a full RL/CMDP baseline unless final RQ2 makes it necessary. |
| INR-0014 | P-0016 | include-pass-b-direct-comparator | Gelenbe et al. verifies IoT closed-loop detection plus RL/SDN mitigation with QoS-aware rerouting. | Treat evaluation as preliminary and platform comparability as unresolved. |
| INR-0015 | P-0017 | include-pass-b-baseline | Cost-sensitive IRS provides a feasible interpretable baseline family for response-cost-aware policy comparison. | Do not freeze exact formulas, weights, thresholds, or action costs. |
| INR-0016 | P-0018 | include-pass-b-high-priority-threat | ACBIRS establishes adaptive cost-based response with target service/data value and feedback. | Keep method/evaluation details PARTIAL without full primary access. |
| INR-0017 | P-0019 | include-pass-b-domain-adjacent | REACT provides embedded dynamic response-selection evidence with cost/benefit and resource measurements in vehicles. | Treat as domain-adjacent, not direct home-IoT proof. |
| INR-0018 | P-0020 | include-pass-b-supporting-risk | ICASS establishes context-aware CVSS-style IoT/IIoT risk scoring. | Not a response-policy comparator by itself and not exact HomeNet-AiSS device CVE attribution. |
| INR-0019 | P-0021 | include-pass-b-reliability | ICDF is the strongest reviewed detector-reliability/disagreement record, but reviewed evidence does not verify response-severity gating. | Do not call agreement validated probabilistic confidence. |
| INR-0020 | P-0022 | include-pass-b-optional | Hughes et al. materially constrains response-utility and operational-disruption framing through model-free RL on a virtualized testbed. | Treat as conceptual prior art unless final RQ2 requires RL comparison. |
| INR-0021 | P-0023 | include-pass-c-high-priority-threat | D3O-IIoT verifies adaptive deception/action orchestration with false-positive and resource tradeoffs in IIoT. | Do not classify as honeypot-observation-driven detector adaptation or as the complete RQ3 chain. |
| INR-0022 | P-0024 | include-pass-c-comparator | HoneyIoT verifies adaptive high-interaction IoT honeypot engagement using attack traces and reinforcement learning. | Classify as HONEYPOT ADAPTATION, not detector or response-policy adaptation. |
| INR-0023 | P-0025 | include-pass-c-comparator | SAGE verifies adaptive IoT/IIoT honeypot emulation and response generation with state-response expansion. | Classify as HONEYPOT ADAPTATION unless later primary evidence shows a detector or response-policy update. |
| INR-0024 | P-0026 | include-pass-c-comparator | Q-Cowrie verifies Cowrie-based RL/MDP attacker-engagement adaptation. | Keep separate from HomeNet-AiSS detector or containment-policy adaptation. |
| INR-0025 | P-0027 | include-pass-c-direct-comparator | CPDS verifies coordinated smart-home-relevant IoT honeypots and cyber-physical deception consistency. | Do not represent deception coordination as detector adaptation. |
| INR-0026 | P-0028 | include-pass-c-continual-ids | Prasath et al. verifies continual IDS adaptation and catastrophic-forgetting/FPR concerns independent of honeypots. | Use as continual IDS comparator, not deception-derived adaptation evidence. |
| INR-0027 | P-0029 | include-pass-c-continual-ids | Banerjee et al. verifies IoT catastrophic-forgetting and continual-learning benchmark identity. | Use as safety/stability comparator; not honeypot-driven. |
| INR-0028 | P-0030 | include-pass-c-partial | Wahab 2022 verifies online/adaptive IoT IDS under data/concept drift, but method extraction remains PARTIAL. | Do not overuse method details until primary full text is reviewed. |
| INR-0029 | P-0031 | include-pass-c-static-honeypot-ml | Vishwakarma and Jain verifies honeypot-generated data used for ML training/detection evidence. | Classify as STATIC/OFFLINE unless post-deployment feedback adaptation is verified. |
| INR-0030 | P-0032 | include-pass-c-edge-honeypot-ids | Honey-block verifies edge honeypot plus IDS/IPS pipeline evidence. | Do not claim online honeypot-to-detector update without primary evidence. |
| INR-0031 | P-0033 | include-pass-c-supporting-ml-edge | BDML-IDHIS verifies honeypot-intelligence IDS pipeline and Flink processing evidence. | Treat as static/pre-collected training unless stronger evidence is verified. |

## Snowball Register

| Snowball ID | Direction | Seed paper | Candidate paper | Link basis | Status |
|-------------|-----------|------------|-----------------|------------|--------|
| SNOW-0001 | backward | P-0001 | pending | References section not reviewed in skeleton stage. | pending |
| SNOW-0002 | forward | P-0001 | pending | Citation graph not reviewed in skeleton stage. | pending |
| SNOW-0003 | backward | P-0011 | P-0002, P-0007, P-0008 | ETASR references include N-BaIoT, Edge-IIoTset, TON_IoT. | candidate |
| SNOW-0004 | backward | P-0010 | pending | MDPI references not yet mined beyond publisher verification. | pending |
| SNOW-0005 | backward | P-0013 | P-0017 | ARITO references Stakhanova/Strasburg cost-sensitive intrusion response work. | candidate |
| SNOW-0006 | backward | P-0019 | P-0012, P-0017, P-0018 | REACT references established IRS response-selection families. | candidate |
| SNOW-0007 | forward | P-0017 | P-0012, P-0013, P-0018, P-0022 | Cost-sensitive IRS appears as foundational response-selection prior art in later papers. | candidate |
| SNOW-0008 | backward | P-0027 | P-0024 | CPDS builds on prior HoneyIoT-style adaptive IoT honeypot work by the same research group. | candidate |
| SNOW-0009 | backward | P-0026 | QRASSH and adaptive honeypot engagement literature | Q-Cowrie cites prior Q-learning/adaptive honeypot systems; supporting records deferred unless final synthesis needs them. | deferred-supporting |
| SNOW-0010 | backward | P-0033 | P-0031, Q-Cowrie/QRASSH-style honeypot ML records | BDML-IDHIS references honeypot plus ML and adaptive honeypot work that informed PASS C screening. | candidate |

## Bounded-Stopping Checklist

| Predicate ID | D-02 / D-03 predicate | Current state | Evidence refs | Blocking reason |
|--------------|------------------------|---------------|---------------|-----------------|
| STOP-01 | Nearest directly comparable systems identifiable | ready-after-final-synthesis | [NW-0002, NW-0003, NW-0004, NW-0005, NW-0006, NW-0007, NW-0008, NW-0009, NW-0010, NW-0011, NW-0012, NW-0013, NW-0014] | Nearest work is identified by RQ/mechanism rather than as one universal nearest paper. |
| STOP-02 | Strongest competing methods/baselines identified | ready-after-final-synthesis | [COMP-0002, COMP-0003, COMP-0004, COMP-0005, COMP-0009, COMP-0010, COMP-0011, COMP-0012, COMP-0014, COMP-0015, COMP-0016, COMP-0020, COMP-0022, COMP-0023, COMP-0024, COMP-0025, COMP-0026, COMP-0027, COMP-0028, COMP-0029, COMP-0030, COMP-0031, COMP-0032, COMP-0033, COMP-0034] | Final implementation details remain for Plan 00-03/00-05; literature baseline families are sufficient. |
| STOP-03 | Important recent work covered | ready-after-final-synthesis | [P-0004, P-0005, P-0010, P-0011, P-0015, P-0019, P-0022, P-0023, P-0025, P-0026, P-0027, P-0029, P-0032, P-0033] | Coverage is bounded, not exhaustive; no material literature blocker remains. |
| STOP-04 | Foundational older work covered where necessary | ready-after-final-synthesis | [P-0001, P-0002, P-0003, P-0013, P-0017, P-0018, P-0024, P-0031] | Supporting snowballing may continue later but does not block Plan 00-02 closure. |
| STOP-05 | Papers that could invalidate/narrow novelty documented | ready-after-final-synthesis | [NT-0001, NT-0002, NT-0003, NT-0004, NT-0005, NT-0009, NT-0010, NT-0011, NT-0012, NT-0013, NT-0014, NT-0015, NT-0016, NT-0017, NT-0018, NT-0019, NT-0020, NT-0021, NT-0022, NT-0023, NT-0024] | Major novelty threats are documented and reflected in narrowed research-position wording. |
| STOP-06 | Contradictions/overlap reconciled | ready-after-final-synthesis | [CONTRA-0002, CONTRA-0003, CONTRA-0004, OVERLAP-0007, OVERLAP-0008, OVERLAP-0009, OVERLAP-0010, OVERLAP-0011, OVERLAP-0012, OVERLAP-0013, OVERLAP-0014, OVERLAP-0015, OVERLAP-0016] | Contradictions/overlaps are preserved as narrowing evidence rather than erased. |
| STOP-07 | Remaining uncertainty unlikely to change RQs/design | ready-after-final-synthesis | [RU-0001, RU-0002, RU-0003, RU-0004, RU-0005, RU-0006, RU-0007, RU-0008, RU-0009, RU-0010, RU-0011, RU-0012, RU-0013, RU-0014, RU-0015, RU-0016, RU-0017, RU-0018, RU-0019] | Remaining uncertainty is routed to Plan 00-03, Plan 00-04/00-05, later experiments, paper limitations, or low-priority future literature review. |
