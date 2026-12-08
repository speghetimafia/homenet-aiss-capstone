# HomeNet-AiSS Nearest-Work Dossier

artifact_status: NON-FINAL
claim_status: provisional
contract_status: proposed
engineering_acceptance_status: pending
research_gate_status: pending
hypothesis_outcome: not_evaluated
decision_evidence.research_gate: []
decision_evidence.hypothesis: []

## Nearest Prior Work Register

| Nearest-work ID | Paper refs | Why it may be near | What it already does | Difference to investigate | Status |
|-----------------|------------|--------------------|----------------------|---------------------------|--------|
| NW-0001 | P-0001 | Real IoT IDS in a constrained IoT network setting. | Implements/evaluates an IoT IDS according to DOI/publisher metadata; primary-method details pending. | Whether it includes or resolves contextual detector-consensus-aware response-policy evaluation for home IoT gateway constraints. | provisional-tracer |
| NW-0002 | P-0002 | Strong per-device deep-autoencoder IoT anomaly baseline. | Uses per-device benign-normality AE anomaly detection for IoT botnet traffic according to verified arXiv/UCI evidence. | Whether HomeNet-AiSS uses AE only as a baseline/resource component rather than novelty. | provisional-pass-a |
| NW-0003 | P-0003 | Online unsupervised ensemble-autoencoder NIDS with edge/resource feasibility. | Uses online unsupervised ensemble AEs and incremental network-channel statistics. | Whether HomeNet-AiSS can distinguish response-policy contribution from existing online edge NIDS detection. | provisional-pass-a |
| NW-0004 | P-0010 | Smart-home edge anomaly detection using IF and LSTM-AE. | Publisher record supports smart-home anomaly detection, IF, LSTM-AE, and edge deployment framing. | Whether HomeNet-AiSS novelty must move away from IF/AE smart-home anomaly detection toward response-policy evaluation. | high-priority-threat |
| NW-0005 | P-0011 | Hybrid AE+IF IoT anomaly detection. | Publisher record supports AE feature extraction combined with IF anomaly identification. | Whether generic AE+IF combination claims must be discarded as standalone novelty. | high-priority-threat |
| NW-0006 | P-0016 | Direct IoT detection-and-mitigation system using SDN/RL rerouting. | Uses IoT attack alerts and QoS measurements to automatically reroute sensitive traffic away from compromised paths. | Whether HomeNet-AiSS can still justify a distinct home-gateway response-policy study with benign false-containment/resource metrics. | high-priority-threat-pass-b |
| NW-0007 | P-0015 | 5G-IoT self-healing IDS with uncertainty/safety-aware automated mitigation. | Combines DNN detection, uncertainty-quantified predictions, CMDP safety-aware RL, safety shield, and latency/resource reporting. | Whether HomeNet-AiSS RQ2 must avoid broad uncertainty/safety-aware response novelty and focus on interpretable/reproducible home-IoT evaluation. | high-priority-threat-pass-b |
| NW-0008 | P-0012, P-0013, P-0017, P-0018, P-0022 | Foundational cost/risk-aware IRS family. | Establishes risk-aware response, response-cost-aware selection, asset/service value, response effectiveness, and normal-operation impact as prior art. | Which simplified, fair baseline family should be used in Plan 00-03/00-04 without overbuilding full prior systems. | foundational-pass-b |
| NW-0009 | P-0019 | Embedded vehicle autonomous intrusion response. | Implements vehicle-domain dynamic response selection with response cost/benefit and memory/time evaluation. | Whether embedded response-selection findings transfer to constrained home-IoT gateway policy design. | domain-adjacent-pass-b |
| NW-0010 | P-0023 | IIoT adaptive deception and response/action orchestration with false-positive/resource terms. | Uses DDQN to choose honeypot deployment, moving target defense, fake telemetry, and node isolation under a multi-objective reward. | Whether RQ3 can survive only as a leakage-safe confirmed-evidence adaptation/evaluation protocol rather than broad deception-orchestration novelty. | high-priority-threat-pass-c |
| NW-0011 | P-0024, P-0025, P-0026 | Adaptive IoT/Cowrie honeypot behavior and engagement family. | Learns or expands honeypot responses, fidelity, protocol state, or attacker-engagement behavior from adversarial interactions. | Whether HomeNet-AiSS must avoid claiming novelty for adaptive honeypots and focus on detector or response-policy adaptation if RQ3 survives. | established-prior-art-pass-c |
| NW-0012 | P-0027 | Smart-home-relevant coordinated IoT honeypots and cyber-physical deception. | Coordinates multiple IoT honeypots based on attack traces, vulnerability modeling, and cyber-physical dependency rules. | Whether HomeNet-AiSS deception layer is only an evidence source rather than a standalone deception contribution. | direct-comparator-pass-c |
| NW-0013 | P-0028, P-0029, P-0030 | Continual and online IDS adaptation independent of honeypot feedback. | Shows detector adaptation, drift handling, and catastrophic-forgetting concerns without deception-derived evidence. | Whether RQ3 needs a continual-learning baseline and benign-degradation/forgetting safeguards. | comparator-family-pass-c |
| NW-0014 | P-0031, P-0032, P-0033 | Honeypot-generated data used for ML training or IDS/IPS pipelines. | Uses honeypot-derived or honeypot-intelligence evidence in ML detection/prevention pipelines, mostly static/offline in reviewed evidence. | Whether the surviving question is post-deployment confirmed-evidence adaptation rather than one-time honeypot-data training. | partial-overlap-pass-c |

## Final Nearest-Work Synthesis

No single paper is treated as universally nearest to HomeNet-AiSS. Plan 00-02 closes with nearest work organized by mechanism and research direction.

| Synthesis group | Primary refs | Role | Comparator interpretation |
|-----------------|--------------|------|---------------------------|
| RQ1 detector / edge | NW-0002, NW-0003, NW-0004, NW-0005; supporting P-0004, P-0005 | Detector/resource prior art and novelty threats. | True experimental comparators where dataset/features make them fair; no detector-method novelty claim. |
| RQ2 foundational response | NW-0008 | Risk/cost/asset/service-aware automated response prior art. | Mostly conceptual prior art; cost-sensitive variants may inform feasible baselines. |
| RQ2 direct / adjacent IoT response | NW-0006, NW-0007, NW-0009 | IoT/5G/CPS/embedded response-policy novelty threats. | Direct or adjacent comparators; full RL/CMDP reproduction is not required unless later claims demand it. |
| RQ3 adaptive deception | NW-0010, NW-0011, NW-0012 | Adaptive deception, adaptive honeypots, and coordinated IoT honeypot prior art. | Novelty threats and deception comparators; do not collapse honeypot/deception adaptation into detector adaptation. |
| RQ3 continual IDS | NW-0013 | Detector adaptation independent of honeypot feedback. | Candidate B4 family only if Plan 00-05 justifies complexity. |
| RQ3 honeypot-derived ML | NW-0014 | Static/offline honeypot-derived ML and IDS/IPS pipeline prior art. | Comparator for one-time training/pipeline use, not verified post-deployment adaptation. |
| Resource / edge | P-0003, P-0004, P-0005, P-0010, P-0015, P-0016, P-0019, P-0022, P-0023, P-0029, P-0032, P-0033 | Cross-cutting systems/resource evidence. | Supporting background for later CPU/RAM/latency/throughput/model-size/adaptation-cost/action-overhead contracts. |

## Meaningful Comparator Register

| Comparator ID | Based on | Comparator candidate | What it tests | Status |
|---------------|----------|---------------------|---------------|--------|
| COMP-0001 | P-0001, GAP-0001 | Prior-IoT-IDS response/detection baseline, exact operationalization pending primary-paper review. | Whether HomeNet-AiSS adds measurable response-policy value beyond existing IoT IDS behavior. | provisional |
| COMP-0002 | P-0002 | Per-device deep-autoencoder anomaly baseline. | RQ1 empirical AE baseline/resource behavior under locked feature/dataset contract. | provisional-pass-a |
| COMP-0003 | P-0003 | Online ensemble-autoencoder NIDS comparator. | RQ1 ensemble-AE/online detection and edge feasibility comparison. | provisional-pass-a |
| COMP-0004 | P-0004 | Discretized Isolation Forest resource-efficiency comparator. | IF algorithm/resource comparison, with limitation that iPhone edge-sensor benchmarks are not direct IoT network intrusion. | provisional-pass-a |
| COMP-0005 | P-0005 | Quantized autoencoder resource comparator. | Lightweight AE/Raspberry-Pi/resource comparison and benign-normality precedent. | provisional-pass-a |
| COMP-0006 | P-0006 | IoT-23 dataset/design comparator. | Dataset role, label, hash, and mapping candidate for Plan 00-03; not detector-model comparator. | provisional-pass-a |
| COMP-0007 | P-0007 | Edge-IIoTset dataset/design comparator. | Dataset/testbed role candidate for Plan 00-03; not detector-model comparator. | provisional-pass-a |
| COMP-0008 | P-0008 | ToN_IoT dataset/design comparator. | Dataset/testbed role candidate for Plan 00-03; not detector-model comparator. | provisional-pass-a |
| COMP-0009 | P-0010 | Smart-home IF/LSTM-AE edge anomaly comparator. | High-priority comparator/threat for edge smart-home anomaly detection; no response-policy inference. | high-priority-threat |
| COMP-0010 | P-0011 | Hybrid AE feature extraction plus IF anomaly-identification comparator. | High-priority comparator/threat to generic AE+IF combination novelty. | high-priority-threat |
| COMP-0011 | P-0012 | Dynamic optimal countermeasure selection. | CONCEPTUAL PRIOR ART for multi-objective response-cost/disruption-aware policy; full reproduction not required unless final RQ2 demands it. | provisional-pass-b |
| COMP-0012 | P-0013 | ARITO-style risk-impact/response-impact policy. | CONCEPTUAL PRIOR ART; possible lightweight baseline if risk threshold and response-impact logic can be matched without claiming full ARITO reproduction. | provisional-pass-b |
| COMP-0013 | P-0014 | Kholidy ARC/CMDP autonomous CPS mitigation. | CONCEPTUAL PRIOR ART; not recommended as implementation baseline unless CMDP comparison becomes necessary. | provisional-pass-b |
| COMP-0014 | P-0015 | SH-IDS safety-aware RL/CMDP 5G-IoT response. | CONCEPTUAL PRIOR ART and direct/adjacent novelty threat; full RL/CMDP baseline deferred unless necessary for fair claim. | provisional-pass-b |
| COMP-0015 | P-0016 | IoT QoS-aware SDN reroute mitigation. | FEASIBLE EXPERIMENTAL BASELINE candidate if replay/decision data include topology/path/QoS features; otherwise conceptual only. | provisional-pass-b |
| COMP-0016 | P-0017 | Cost-sensitive IRS baseline. | FEASIBLE EXPERIMENTAL BASELINE using intrusion damage, response effectiveness, and response cost with interpretable parameters. | provisional-pass-b |
| COMP-0017 | P-0018 | ACBIRS-style Response Merit policy. | CONCEPTUAL PRIOR ART; lightweight adaptation may be feasible if target/service/data value and response feedback are represented. | provisional-pass-b |
| COMP-0018 | P-0019 | REACT embedded response-selection family. | CONCEPTUAL PRIOR ART; domain-adjacent vehicle action space makes direct reproduction unfair for home IoT. | provisional-pass-b |
| COMP-0019 | P-0020 | ICASS context-aware IoT/IIoT CVSS scoring. | CONCEPTUAL PRIOR ART / supporting context-risk comparator; not a response-policy baseline alone. | provisional-pass-b |
| COMP-0020 | P-0021 | ICDF detector-reliability/refusal-voting evidence. | FEASIBLE COMPONENT BASELINE candidate for detector-reliability proxy, but no reviewed evidence verifies direct response-severity gating. | provisional-pass-b |
| COMP-0021 | P-0022 | Model-free RL intrusion response. | CONCEPTUAL PRIOR ART; avoid full RL baseline unless final RQ2 compares against learned response policies. | provisional-pass-b |
| COMP-0022 | GAP-0004 | P0 anomaly-only response policy. | FEASIBLE EXPERIMENTAL BASELINE: minimum mechanism is alert/anomaly evidence mapped to action severity without V/D/C context. | proposed-pass-b |
| COMP-0023 | GAP-0004 | P1 contextual A+V+D response policy. | FEASIBLE EXPERIMENTAL BASELINE: anomaly/intrusion evidence plus vulnerability and device/asset criticality, with formulas/weights unresolved. | proposed-pass-b |
| COMP-0024 | GAP-0004 | P2 contextual A+V+D+C reliability-proxy response policy. | Candidate HomeNet-AiSS comparison arm: adds detector-reliability/consensus proxy without treating it as validated probabilistic confidence. | proposed-pass-b |
| COMP-0025 | GAP-0004 | P3 interpretable cost-aware contextual response policy. | FEASIBLE EXPERIMENTAL BASELINE: contextual risk plus explicit action-cost/disruption terms, with policy semantics unresolved. | proposed-pass-b |
| COMP-0026 | P-0023 | D3O-IIoT-style adaptive deception/action orchestration. | CONCEPTUAL PRIOR ART for broad adaptive deception and response-policy novelty; not a honeypot-to-detector adaptation baseline. | provisional-pass-c |
| COMP-0027 | P-0024, P-0025, P-0026 | Adaptive honeypot behavior family. | COMPARATOR for deception-layer behavior only; tests whether HomeNet-AiSS should treat Cowrie/deception as replaceable evidence source rather than contribution. | provisional-pass-c |
| COMP-0028 | P-0027 | Coordinated smart-home IoT deception. | DIRECT DECEPTION COMPARATOR for smart-home consistency/coordination; not a detector-adaptation comparator. | provisional-pass-c |
| COMP-0029 | P-0028, P-0029, P-0030 | Continual/online IDS adaptation baseline family. | Candidate B4 comparator if later scope justifies continual learning and forgetting/safety evaluation. | proposed-pass-c |
| COMP-0030 | P-0031, P-0032, P-0033 | Static/offline honeypot-derived ML training baseline family. | Tests whether one-time training from honeypot-derived data differs from post-deployment confirmed-evidence adaptation. | provisional-pass-c |
| COMP-0031 | GAP-0005 | B0 no adaptation. | FEASIBLE EXPERIMENTAL BASELINE: evaluates detector/policy without using post-deployment confirmed malicious evidence. | proposed-pass-c |
| COMP-0032 | GAP-0005 | B1 threshold adaptation using confirmed malicious evidence. | Candidate adaptation baseline; high leakage discipline required and no threshold procedure is frozen. | proposed-pass-c |
| COMP-0033 | GAP-0005 | B2 attack-memory or secondary malicious classifier. | Candidate adaptation baseline with strong conceptual fit because it preserves separation from the benign-normality component. | proposed-pass-c |
| COMP-0034 | GAP-0005 | B3 supervised malicious-classifier update/retraining and optional B4 continual-learning baseline. | Candidate heavier baselines with higher leakage, overfitting, and implementation risks; B4 only if later experiment scope justifies it. | proposed-pass-c |

## Contradiction Register

| Contradiction ID | Paper refs | Claim affected | Contradiction / narrowing evidence | Resolution status |
|------------------|------------|----------------|------------------------------------|-------------------|
| CONTRA-0001 | pending | C-PRIMARY | No contradiction recorded yet; broad review not conducted. | unresolved |
| CONTRA-0002 | P-0002, P-0003, P-0010, P-0011 | C-SECONDARY-1 | PASS A contradicts any framing that per-device AE, ensemble AE, smart-home IF/LSTM-AE, or AE+IF hybrid anomaly detection is standalone HomeNet-AiSS novelty. | preserve-as-narrowing |
| CONTRA-0003 | P-0012, P-0013, P-0014, P-0015, P-0016, P-0017, P-0018, P-0019, P-0022 | C-PRIMARY, RQ2, H2 | PASS B contradicts any broad framing that contextual risk-aware, asset/service-aware, response-cost-aware, or operational-disruption-aware automated response is itself novel. | preserve-as-rq2-narrowing |
| CONTRA-0004 | P-0023, P-0024, P-0025, P-0026, P-0027, P-0028, P-0029, P-0031, P-0032, P-0033 | RQ3, H3, C-SECONDARY-2 | PASS C contradicts broad novelty claims for IoT honeypots, adaptive honeypots, honeypot data for ML, continual/adaptive IDS, adaptive deception orchestration, and deception plus automated containment. | preserve-as-rq3-narrowing |

## Overlap Register

| Overlap ID | Paper refs | HomeNet-AiSS element overlapped | Prior-work overlap | Required reconciliation |
|------------|------------|-------------------------------|--------------------|-------------------------|
| OVERLAP-0001 | P-0001 | Edge/resource-constrained IoT IDS foundation | SVELTE overlaps the general IoT IDS/edge-constrained detection space. | Determine whether response-policy, contextual-risk, detector-consensus, and home-gateway dimensions remain distinct. |
| OVERLAP-0002 | P-0002 | Per-device benign-normality AE learning | N-BaIoT overlaps per-device deep-AE anomaly detection and benign-normality learning. | RQ1 should treat AE as baseline/resource comparison, not presumed novelty. |
| OVERLAP-0003 | P-0003 | Online ensemble-autoencoder NIDS | Kitsune overlaps online unsupervised NIDS and edge-feasible ensemble AE detection. | Avoid smart-home/device-specific wording unless primary paper supports it. |
| OVERLAP-0004 | P-0004, P-0005 | Lightweight edge anomaly detection | DIF and QAE overlap lightweight IF/AE resource-efficiency claims. | Preserve platform/dataset limitations before comparator selection. |
| OVERLAP-0005 | P-0010, P-0011 | IF/AE combination in smart-home/IoT anomaly detection | Recent work overlaps IF+AE/hybrid edge/smart-home anomaly framing. | Remove standalone IF+AE novelty framing. |
| OVERLAP-0006 | P-0006, P-0007, P-0008, P-0009 | Dataset/benchmark and evaluation design | Public datasets/reviews overlap dataset selection and evaluation methodology concerns. | Plan 00-03 must define roles/mappings/splits explicitly. |
| OVERLAP-0007 | P-0012, P-0013, P-0017, P-0018, P-0022 | Risk/cost-aware automated response | Foundational IRS work overlaps response-cost, response-effectiveness, target value, and normal-operation impact reasoning. | RQ2 must use these as prior art or baselines, not novelty claims. |
| OVERLAP-0008 | P-0014, P-0015 | Autonomous/safety-aware CPS/5G-IoT mitigation | Prior work overlaps autonomous risk mitigation, safety constraints, CMDP/RL, and response/recovery timing. | Avoid broad uncertainty/safety-aware response novelty; preserve home-IoT comparability questions. |
| OVERLAP-0009 | P-0016 | IoT closed-loop detection plus mitigation | Gelenbe et al. overlaps IoT detection-to-action pipeline and QoS-aware automated rerouting. | Determine whether HomeNet-AiSS differs through home-gateway constraints, action semantics, and benign false-containment evaluation. |
| OVERLAP-0010 | P-0020 | Contextual vulnerability scoring | ICASS overlaps context-aware CVSS-style IoT/IIoT risk scoring. | Do not treat HomeNet-AiSS manufacturer/OUI heuristics as exact device-specific CVE/CVSS attribution. |
| OVERLAP-0011 | P-0021 | Detector-reliability proxy | ICDF overlaps detector reliability/refusal/voting ideas. | Reviewed evidence did not verify detector reliability directly controlling response severity. |
| OVERLAP-0012 | P-0023 | Adaptive deception/action orchestration | D3O-IIoT overlaps dynamic deception orchestration, node isolation/action selection, false-positive penalty, and resource-cost-aware reward design. | HomeNet-AiSS cannot claim broad adaptive deception or deception-plus-containment novelty. |
| OVERLAP-0013 | P-0024, P-0025, P-0026 | Adaptive honeypot behavior | Prior work overlaps attacker-interaction-driven honeypot response, fidelity, state, and engagement adaptation. | Keep deception implementation replaceable and avoid treating honeypot adaptation as detector or response-policy adaptation. |
| OVERLAP-0014 | P-0027 | Smart-home coordinated deception | CPDS overlaps coordinated IoT/smart-home honeypots and cyber-physical deception consistency. | If HomeNet-AiSS keeps deception, distinguish evidence provenance/adaptation evaluation rather than coordination novelty. |
| OVERLAP-0015 | P-0028, P-0029, P-0030 | Continual IDS adaptation | Continual and online IDS work overlaps detector adaptation, drift, and forgetting concerns independent of honeypots. | RQ3 baselines may need continual-learning comparison or explicit deferral rationale. |
| OVERLAP-0016 | P-0031, P-0032, P-0033 | Honeypot-derived ML / IDS pipeline | Prior work overlaps use of honeypot-generated or honeypot-intelligence data for ML training/detection/prevention pipelines. | Surviving RQ3 must focus on post-deployment confirmed-evidence adaptation, not one-time honeypot-data training. |

## Novelty-Threat Register

| Novelty-threat ID | Paper refs | Candidate contribution affected | Threat | Status |
|-------------------|------------|---------------------------------|--------|--------|
| NT-0001 | P-0001 | C-PRIMARY, C-SECONDARY-1 | Prior IoT IDS systems may already include detection and response behavior that narrows the candidate contribution. | unresolved-pending-primary-review |
| NT-0002 | P-0002 | C-SECONDARY-1, RQ1 | Strong novelty threat to per-device benign-normality AE claims. | accepted-pass-a |
| NT-0003 | P-0003 | C-SECONDARY-1, RQ1 | Strong novelty threat to online ensemble-autoencoder edge NIDS claims. | accepted-pass-a |
| NT-0004 | P-0004 | C-SECONDARY-1, RQ1 | Strong novelty threat to lightweight/resource-efficient IF claims, with non-network edge-sensor benchmark limitation. | accepted-pass-a |
| NT-0005 | P-0005 | C-SECONDARY-1, RQ1 | Strong novelty threat to lightweight AE/resource and benign-normality claims; preprocessing/split question remains. | accepted-pass-a |
| NT-0006 | P-0006, P-0007, P-0008, P-0009 | RQ1, C-SECONDARY-3 | Dataset/testbed literature threatens simplistic public-to-live benchmark assumptions. | accepted-pass-a |
| NT-0009 | P-0010 | RQ1, C-SECONDARY-1 | High-priority novelty threat to edge/smart-home IF/LSTM-AE anomaly detection claims. | accepted-pass-a |
| NT-0010 | P-0011 | RQ1, C-SECONDARY-1 | High-priority novelty threat to generic AE+IF-combination claims. | accepted-pass-a |
| NT-0011 | P-0012, P-0013, P-0017, P-0018 | RQ2, H2, C-PRIMARY | Foundational IRS literature already establishes risk-aware, response-cost-aware, and asset/service-aware automated response. | accepted-pass-b |
| NT-0012 | P-0014 | RQ2, C-PRIMARY | CPS autonomous mitigation with asset criticality and CMDP narrows broad autonomous risk-response novelty. | accepted-pass-b-partial-method |
| NT-0013 | P-0015 | RQ2, C-PRIMARY | 5G-IoT uncertainty/safety-aware self-healing response narrows broad uncertainty-aware IoT response novelty. | accepted-pass-b |
| NT-0014 | P-0016 | RQ2, C-PRIMARY | IoT closed-loop detection and QoS-aware SDN mitigation narrows broad IoT detection-to-action novelty. | accepted-pass-b |
| NT-0015 | P-0019 | RQ2, C-PRIMARY | Embedded vehicle dynamic IRS narrows broad constrained embedded response-selection novelty. | accepted-pass-b |
| NT-0016 | P-0020 | RQ2, C-PRIMARY | Context-aware CVSS-style IoT/IIoT scoring narrows broad contextual vulnerability-risk fusion novelty. | accepted-pass-b |
| NT-0017 | P-0021 | RQ2, C-PRIMARY | Detector reliability/refusal/voting exists as IDS evidence, but response-severity gating was not verified. | accepted-pass-b-unresolved |
| NT-0018 | P-0023 | RQ3, C-SECONDARY-2 | Major novelty threat to broad adaptive deception orchestration, dynamic containment/action selection, and false-positive/resource-aware deception response claims. | accepted-pass-c |
| NT-0019 | P-0024, P-0025, P-0026 | RQ3, C-SECONDARY-2 | Adaptive IoT/Cowrie honeypots already learn or expand attacker-engagement and response behavior. | accepted-pass-c |
| NT-0020 | P-0027 | RQ3, C-SECONDARY-2 | Smart-home-relevant coordinated IoT honeypots already model attack traces, vulnerabilities, and cyber-physical dependencies for deception. | accepted-pass-c |
| NT-0021 | P-0028, P-0029, P-0030 | RQ3, C-SECONDARY-2 | Continual/online IDS adaptation and catastrophic-forgetting evaluation already exist independently of honeypot feedback. | accepted-pass-c |
| NT-0022 | P-0031 | RQ3, C-SECONDARY-2 | Honeypot-generated data has already been used for IoT ML detection training. | accepted-pass-c-partial-method |
| NT-0023 | P-0032 | RQ3, C-SECONDARY-2 | Edge honeypot plus IDS/IPS ensemble pipelines already exist. | accepted-pass-c |
| NT-0024 | P-0033 | RQ3, C-SECONDARY-2 | Honeypot-intelligence IDS pipelines with stream processing and redirection already exist. | accepted-pass-c |

## Residual Literature Uncertainty Register

| Uncertainty ID | Affected IDs | Uncertainty | Potential impact | Status |
|----------------|--------------|-------------|------------------|--------|
| RU-0001 | RQ1, RQ2, RQ3, C-PRIMARY | Broad D-01 corpus has now been reviewed under the supervised PASS A/B/C workflow. | Historical blocker reconciled by final Plan 00-02 synthesis. | superseded-reconciled-by-final-synthesis |
| RU-0002 | RQ1, H1, C-SECONDARY-1 | PASS A narrows anomaly-detector novelty, but exact baselines, resources, datasets, and feature schemas remain unresolved. | RQ1 should be framed as empirical baseline/resource comparison required by the system study. | plan-00-03-resolution |
| RU-0003 | RQ2, C-PRIMARY | PASS B narrowed broad response-policy novelty and final synthesis now classifies RQ2 as empirical/narrow mechanism candidate. | Historical synthesis blocker reconciled by final Plan 00-02 synthesis. | superseded-reconciled-by-final-synthesis |
| RU-0004 | RQ3, C-SECONDARY-2 | PASS C deception/adaptation literature narrows broad RQ3 novelty but final RQ3 survival and experiment feasibility remain unresolved. | Literature synthesis is complete; survival/defer moves to Plan 00-05 and Plan 00-06. | superseded-reconciled-by-final-synthesis |
| RU-0005 | RQ2, H2, C-PRIMARY | Whether stronger primary evidence exists for detector reliability directly gating response severity remains unresolved. | Could be revisited later but does not block the literature freeze because RQ2 is already bounded to the reviewed corpus. | low-priority-literature-uncertainty |
| RU-0006 | RQ2, H2, C-PRIMARY | Whether any reviewed or later-discovered system already evaluates the equivalent A+V+D+C mechanism remains unresolved. | Could be revisited later but does not block Plan 00-03 because baselines and claim boundaries are already narrowed. | low-priority-literature-uncertainty |
| RU-0007 | RQ2, C-PRIMARY | Comparability of SH-IDS 5G evaluation to home-IoT gateway conditions remains unresolved. | Affects comparator status and experiment-contract scoping rather than requiring more literature. | plan-00-03-resolution |
| RU-0008 | RQ2 | Exact automation depth for partially verified IRS papers remains unresolved. | Some records remain conceptual prior art only; this does not block literature closure. | paper-limitation-future-work |
| RU-0009 | RQ2, Plan-00-03 | Exact device-specific vulnerability attribution requirements remain unresolved. | Affects whether vulnerability context can be used as V evidence without overclaiming OUI/manufacturer heuristics. | plan-00-03-resolution |
| RU-0010 | RQ2, H2 | Whether benign false-containment should remain the primary RQ2 outcome after final literature synthesis remains unresolved. | Final outcome priority requires empirical/evaluation-contract evidence, not more literature. | later-experiment-resolution |
| RU-0011 | RQ3, C-SECONDARY-2 | Whether additional primary literature exists specifically on honeypot-fed post-deployment detector retraining remains unresolved. | Could be revisited later but does not block literature closure because RQ3 is explicitly bounded and gated. | low-priority-literature-uncertainty |
| RU-0012 | RQ3, H3 | The final scientific adaptation target is unresolved: threshold, attack-memory classifier, secondary malicious classifier, response policy, or another mechanism. | Affects Plan 00-03/00-05 contracts and implementation boundaries. | plan-00-03-resolution |
| RU-0013 | RQ3, H3 | Whether attack-memory or secondary-classifier adaptation provides the cleanest separation from trusted-benign normality learning remains unresolved. | Empirical/evaluation-contract evidence should decide this; no literature blocker remains. | later-experiment-resolution |
| RU-0014 | RQ3, Plan-00-03 | Exact definition of held-out attack variant/family or temporal future segment for selected datasets remains unresolved. | Could determine whether RQ3 is reproducible and leakage-safe. | plan-00-03-resolution |
| RU-0015 | RQ3, H3 | Acceptable benign degradation criterion is not locked. | Prevents research-ready adaptation implementation until evaluation/safety contracts are authored. | plan-00-04-plan-00-05-resolution |
| RU-0016 | RQ3 | Whether a continual-learning baseline is scientifically necessary and feasible remains unresolved. | Could increase implementation burden or require RQ3 deferral. | plan-00-04-plan-00-05-resolution |
| RU-0017 | RQ3, H3 | Poisoning and trusted-label requirements for deception-derived evidence remain unresolved. | Affects confirmed-malicious criteria and evidence-provenance contract. | plan-00-04-plan-00-05-resolution |
| RU-0018 | RQ3, C-SECONDARY-3 | Resource feasibility of adaptation on the target edge platform remains unresolved. | Could constrain adaptation mechanism or defer RQ3. | plan-00-04-plan-00-05-resolution |
| RU-0019 | RQ3, C-SECONDARY-2 | Whether RQ3 should survive Phase 0 or be deferred after dataset/protocol feasibility review remains unresolved. | Plan 00-05 and Plan 00-06 must make the survival/defer decision. | plan-00-04-plan-00-05-resolution |

## Evidence Links

| Evidence ref | Linked IDs | Source | Status |
|--------------|------------|--------|--------|
| EVID-0001 | P-0001, NW-0001, COMP-0001, GAP-0001, NT-0001 | https://doi.org/10.1016/j.adhoc.2013.04.014 | bibliographic identity verified; scientific interpretation pending |
| EVID-0002 | P-0002, NW-0002, COMP-0002, GAP-0002, NT-0002 | https://arxiv.org/abs/1805.03409; https://doi.org/10.24432/C5RC8J | verified PASS A evidence; detailed split/methodology pending |
| EVID-0003 | P-0003, NW-0003, COMP-0003, GAP-0002, NT-0003 | https://arxiv.org/abs/1802.09089; https://github.com/ymirsky/Kitsune-py | verified PASS A evidence; exact dataset/deployment interpretation pending |
| EVID-0004 | P-0004, COMP-0004, GAP-0002, NT-0004 | https://doi.org/10.1109/JIOT.2024.3468950 | verified bibliographic evidence; not direct IoT network-intrusion comparator |
| EVID-0005 | P-0005, COMP-0005, GAP-0002, NT-0005 | https://doi.org/10.1186/s42400-023-00178-5; https://doi.org/10.24432/C5P338 | verified PASS A evidence; preprocessing/split question pending |
| EVID-0006 | P-0006, COMP-0006, GAP-0003 | https://doi.org/10.5281/zenodo.4743746 | verified dataset evidence |
| EVID-0007 | P-0007, COMP-0007, GAP-0003 | https://doi.org/10.1109/ACCESS.2022.3165809 | verified dataset/design evidence |
| EVID-0008 | P-0008, COMP-0008, GAP-0003 | https://research.unsw.edu.au/projects/toniot-datasets; https://doi.org/10.1109/ACCESS.2020.3022862 | verified dataset/design evidence |
| EVID-0009 | P-0009, GAP-0003 | https://arxiv.org/abs/2105.08096 | preprint/review background evidence |
| EVID-0010 | P-0010, NW-0004, COMP-0009, GAP-0002, NT-0009 | https://doi.org/10.3390/fi17040179 | high-priority PASS A novelty threat; no response-policy inference |
| EVID-0011 | P-0011, NW-0005, COMP-0010, GAP-0002, NT-0010 | https://doi.org/10.48084/etasr.15288 | high-priority PASS A novelty threat; no contextual-risk/response inference |
| EVID-0012 | P-0012, NW-0008, COMP-0011, GAP-0004, NT-0011 | https://espace2.etsmtl.ca/id/eprint/13853/; https://doi.org/10.1109/TDSC.2016.2615622 | PASS B verified; method details PARTIAL |
| EVID-0013 | P-0013, NW-0008, COMP-0012, GAP-0004, NT-0011 | https://doi.org/10.1007/s10207-013-0222-9 | PASS B publisher verified |
| EVID-0014 | P-0014, NW-0007, COMP-0013, GAP-0004, NT-0012 | https://doi.org/10.1016/j.future.2020.09.002 | PASS B bibliographic verified; full method details PARTIAL |
| EVID-0015 | P-0015, NW-0007, COMP-0014, GAP-0004, NT-0013 | https://doi.org/10.32604/cmc.2026.074274 | PASS B publisher verified |
| EVID-0016 | P-0016, NW-0006, COMP-0015, GAP-0004, NT-0014 | https://doi.org/10.1109/MECO49872.2020.9134241; https://iitis.pl/en/bibcite/reference/15454 | PASS B primary/official metadata verified |
| EVID-0017 | P-0017, NW-0008, COMP-0016, GAP-0004, NT-0011 | https://doi.org/10.3233/JCS-2011-0436 | PASS B publisher verified |
| EVID-0018 | P-0018, NW-0008, COMP-0017, GAP-0004, NT-0011 | https://doi.org/10.1080/01969722.2017.1319693 | PASS B bibliographic verified; method details PARTIAL |
| EVID-0019 | P-0019, NW-0009, COMP-0018, GAP-0004, NT-0015 | https://arxiv.org/abs/2401.04792; https://doi.org/10.1016/j.cose.2024.104008 | PASS B full-text/DOI verified |
| EVID-0020 | P-0020, COMP-0019, GAP-0004, NT-0016 | https://ceur-ws.org/Vol-3488/paper25.pdf | PASS B primary PDF verified |
| EVID-0021 | P-0021, COMP-0020, GAP-0004, NT-0017 | https://doi.org/10.1002/int.22877 | PASS B bibliographic verified; response gating not verified |
| EVID-0022 | P-0022, NW-0008, COMP-0021, GAP-0004 | https://pure.qub.ac.uk/en/publications/a-model-free-approach-to-intrusion-response-systems/; https://doi.org/10.1016/j.jisa.2022.103150 | PASS B primary repository verified |
| EVID-0023 | P-0023, NW-0010, COMP-0026, GAP-0005, NT-0018 | https://www.nature.com/articles/s41598-025-33426-4; https://doi.org/10.1038/s41598-025-33426-4 | PASS C primary verified; deception-policy/response-policy adaptation, not honeypot-to-detector adaptation |
| EVID-0024 | P-0024, NW-0011, COMP-0027, GAP-0005, NT-0019 | https://doi.org/10.1145/3558482.3590195; https://arxiv.org/abs/2305.06430 | PASS C verified adaptive IoT honeypot evidence |
| EVID-0025 | P-0025, NW-0011, COMP-0027, GAP-0005, NT-0019 | https://doi.org/10.1145/3769011 | PASS C publisher verified adaptive honeypot emulation evidence |
| EVID-0026 | P-0026, NW-0011, COMP-0027, GAP-0005, NT-0019 | https://doi.org/10.1007/s10207-026-01221-5 | PASS C primary verified Cowrie-based honeypot engagement adaptation evidence |
| EVID-0027 | P-0027, NW-0012, COMP-0028, GAP-0005, NT-0020 | https://www.usenix.org/system/files/conference/usenixsecurity25/sec25cycle1-prepub-815-guan.pdf | PASS C primary prepublication verified coordinated smart-home deception evidence |
| EVID-0028 | P-0028, NW-0013, COMP-0029, GAP-0005, NT-0021 | https://doi.org/10.1109/ACCESS.2022.3222715 | PASS C verified continual IDS comparator evidence |
| EVID-0029 | P-0029, NW-0013, COMP-0029, GAP-0005, NT-0021 | https://doi.org/10.1109/ICC59461.2026.11587817; https://arxiv.org/abs/2603.00363 | PASS C verified IoT catastrophic-forgetting comparator evidence |
| EVID-0030 | P-0030, NW-0013, COMP-0029, GAP-0005, NT-0021 | https://doi.org/10.1109/JIOT.2022.3167005; https://www.techrxiv.org/doi/10.36227/techrxiv.19210197 | PASS C bibliographic verified; method fields PARTIAL |
| EVID-0031 | P-0031, NW-0014, COMP-0030, GAP-0005, NT-0022 | https://doi.org/10.1109/ICOEI.2019.8862720 | PASS C bibliographic verified; static/offline classification unless stronger evidence is found |
| EVID-0032 | P-0032, NW-0014, COMP-0030, GAP-0005, NT-0023 | https://doi.org/10.1016/j.comcom.2023.11.023 | PASS C metadata verified; online honeypot-to-detector update not verified |
| EVID-0033 | P-0033, NW-0014, COMP-0030, GAP-0005, NT-0024 | https://doi.org/10.1007/s11416-024-00545-x | PASS C primary verified; static/pre-collected training unless stronger evidence is found |

## Gate References

| Gate ref | Status | Notes |
|----------|--------|-------|
| LIT-GATE-00 | pending | Nearest-work dossier is not sufficient for lock approval. |
