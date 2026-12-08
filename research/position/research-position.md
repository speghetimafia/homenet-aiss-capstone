# HomeNet-AiSS Research Position

artifact_status: NON-FINAL
claim_status: provisional
contract_status: proposed
engineering_acceptance_status: pending
research_gate_status: pending
hypothesis_outcome: not_evaluated
decision_evidence.research_gate: []
decision_evidence.hypothesis: []

## Responsibility Boundary

This file records provisional research-position structure only. Codex may maintain IDs, cross-references, and validation structure, but may not approve novelty, final research gaps, final RQs, final hypotheses, contribution claims, RQ3 survival, or literature-lock status.

## Status Separation

| Status field | Current allowed use in Plan 00-02 checkpoint |
|--------------|----------------------------------------------|
| claim_status | `provisional` for all candidate claims. |
| contract_status | `proposed` or `unresolved`; no frozen methodology. |
| engineering_acceptance_status | May indicate artifact validation only; cannot imply research approval. |
| research_gate_status | `pending` until human scientific review in Plan 00-06. |
| hypothesis_outcome | `not_evaluated`; no experiment has been run. |

## Candidate Research Questions

| RQ ID | Candidate question | Status | Literature refs | Comparator refs | Gap-chain refs | Notes |
|-------|--------------------|--------|-----------------|-----------------|----------------|-------|
| RQ1 | Candidate formulation, not frozen: How do retained lightweight anomaly-detector families compare empirically in detection behavior and resource cost under a reproducible home-IoT dataset, feature, split, and constrained-edge contract? | provisional | [P-0002, P-0003, P-0004, P-0005, P-0010, P-0011] | [COMP-0002, COMP-0003, COMP-0004, COMP-0005, COMP-0009, COMP-0010] | [GAP-0002] | Final Plan 00-02 synthesis classifies RQ1 as an empirical detector/resource comparison and systems support direction, not detector-method novelty. |
| RQ2 | Candidate formulation, not frozen: Under a reproducible constrained home-IoT setting, does adding an explicitly non-calibrated detector-reliability/model-agreement signal to contextual response reasoning improve the containment-versus-disruption tradeoff relative to matched anomaly-only, contextual, and cost-aware baselines? | provisional | [P-0001, P-0012, P-0013, P-0014, P-0015, P-0016, P-0017, P-0018, P-0019, P-0020, P-0021, P-0022] | [COMP-0011, COMP-0012, COMP-0014, COMP-0015, COMP-0016, COMP-0020, COMP-0022, COMP-0023, COMP-0024, COMP-0025] | [GAP-0004] | Final Plan 00-02 synthesis classifies RQ2 as an empirical response-policy evaluation contribution with possible narrow mechanism novelty; broad contextual/risk-aware automated response is prior art. |
| RQ3 | Candidate formulation, not frozen: Can confirmed malicious observations obtained through a controlled deception layer be used in a separate adaptation component to improve performance on leakage-safe held-out attack variants/families without materially increasing benign false positives or false containment? | provisional | [P-0023, P-0024, P-0025, P-0026, P-0027, P-0028, P-0029, P-0030, P-0031, P-0032, P-0033] | [COMP-0026, COMP-0027, COMP-0028, COMP-0029, COMP-0030, COMP-0031, COMP-0032, COMP-0033, COMP-0034] | [GAP-0005] | Final Plan 00-02 synthesis keeps RQ3 provisional and gated; broad honeypot/adaptive-deception/continual-IDS novelty is retired. |

## Candidate Hypotheses

| Hypothesis ID | Candidate hypothesis | Status | RQ refs | Evidence refs | Outcome |
|---------------|----------------------|--------|---------|---------------|---------|
| H1 | Retained lightweight detector families may differ in detection behavior and resource cost under the locked IoT dataset/feature/schema contract. | provisional | RQ1 | [EVID-0002, EVID-0003, EVID-0004, EVID-0005, EVID-0010, EVID-0011] | not_evaluated |
| H2 | Adding a detector-reliability/model-agreement proxy may improve the containment/disruption tradeoff relative to matched contextual or cost-aware baselines without materially degrading attack-response effectiveness. | provisional | RQ2 | [EVID-0012, EVID-0013, EVID-0015, EVID-0016, EVID-0017, EVID-0019, EVID-0021] | not_evaluated |
| H3 | Using confirmed malicious/deception-derived observations through a separately defined adaptation component may improve held-out attack performance while keeping benign degradation within a predefined acceptable bound. | provisional | RQ3 | [EVID-0023, EVID-0024, EVID-0025, EVID-0026, EVID-0027, EVID-0028, EVID-0029, EVID-0030, EVID-0031, EVID-0032, EVID-0033] | not_evaluated |

## Candidate Contributions

| Contribution ID | Candidate contribution | Boundary | Status | Evidence refs | Novelty-threat refs | Comparator refs |
|-----------------|------------------------|----------|--------|---------------|---------------------|-----------------|
| C-PRIMARY | Candidate, not frozen: reproducible empirical evaluation of contextual and detector-reliability-aware response under constrained home-IoT conditions against established risk/cost baseline families. | Primary candidate; classification: EMPIRICAL EVALUATION CONTRIBUTION, with possible narrow-mechanism novelty still provisional. | provisional | [EVID-0012, EVID-0013, EVID-0014, EVID-0015, EVID-0016, EVID-0017, EVID-0018, EVID-0019, EVID-0020, EVID-0021, EVID-0022] | [NT-0001, NT-0011, NT-0012, NT-0013, NT-0014, NT-0015, NT-0016, NT-0017] | [COMP-0011, COMP-0012, COMP-0014, COMP-0015, COMP-0016, COMP-0020, COMP-0022, COMP-0023, COMP-0024, COMP-0025] |
| C-SECONDARY-1 | Candidate, not frozen: supporting detector/resource baseline evaluation for retained lightweight anomaly-detector families. | Secondary direction; classification: EMPIRICAL / SUPPORTING CONTRIBUTION, not IF+AE or detector-method novelty. | provisional | [EVID-0002, EVID-0003, EVID-0004, EVID-0005, EVID-0010, EVID-0011] | [NT-0002, NT-0003, NT-0004, NT-0005, NT-0009, NT-0010] | [COMP-0002, COMP-0003, COMP-0004, COMP-0005, COMP-0009, COMP-0010] |
| C-SECONDARY-2 | Candidate, not frozen: reproducible leakage-safe evaluation of deception-derived adversarial adaptation against held-out attack variants, including explicit benign degradation and normality-learning safety controls. | Secondary/gated direction; current classification is primarily SAFETY / EVALUATION CONTRIBUTION, with possible narrow mechanism novelty candidate only if later literature and experiment design justify it. | provisional | [EVID-0023, EVID-0024, EVID-0025, EVID-0026, EVID-0027, EVID-0028, EVID-0029, EVID-0030, EVID-0031, EVID-0032, EVID-0033] | [NT-0018, NT-0019, NT-0020, NT-0021, NT-0022, NT-0023, NT-0024] | [COMP-0026, COMP-0027, COMP-0028, COMP-0029, COMP-0030, COMP-0031, COMP-0032, COMP-0033, COMP-0034] |
| C-SECONDARY-3 | Candidate, not frozen: edge systems/resource characterization and reproducibility evidence for the retained pipeline. | Secondary direction; classification: SYSTEMS CHARACTERIZATION plus REPRODUCIBILITY CONTRIBUTION. | provisional | [EVID-0003, EVID-0004, EVID-0005, EVID-0010, EVID-0015, EVID-0016, EVID-0019, EVID-0022, EVID-0023, EVID-0029, EVID-0032, EVID-0033] | [NT-0004, NT-0005, NT-0006, NT-0009, NT-0013, NT-0014, NT-0015, NT-0018, NT-0021, NT-0023, NT-0024] | [COMP-0003, COMP-0004, COMP-0005, COMP-0009, COMP-0014, COMP-0015, COMP-0018, COMP-0021, COMP-0026, COMP-0029, COMP-0030] |

## Gap Chains

| Gap-chain ID | Claimed gap | Supporting papers | What prior work already does | Unresolved issue | Proposed HomeNet-AiSS response | Experiment that would test it | Status |
|--------------|-------------|-------------------|------------------------------|------------------|-------------------------------|-------------------------------|--------|
| GAP-0001 | Historical tracer gap candidate, superseded by the refined Plan 00-02 gap structure. | P-0001 | SVELTE remains a real IoT IDS tracer. | Final synthesis supersedes this broad tracer with GAP-0004 for response-policy evaluation. | Preserve the historical evidence path; do not use this as a standalone final gap. | Later response-policy evaluation should consume GAP-0004 rather than this tracer. | superseded-merge-candidate |
| GAP-0002 | RQ1 detector/resource empirical-comparison gap. | P-0002, P-0003, P-0004, P-0005, P-0010, P-0011 | Prior work already covers per-device AE, online ensemble AE, IF resource efficiency, quantized AE, smart-home IF/LSTM-AE, and AE+IF hybrid anomaly detection. | Generic IF/AE/IF+AE combination is not defensible as standalone HomeNet-AiSS novelty; a reproducible home-IoT edge baseline/resource comparison remains needed for this system study. | Keep anomaly detection as a measured baseline/resource component feeding the system-level response-policy study. | Later locked RQ1 baseline/resource comparison under Plan 00-03/00-04 contracts; no model winner selected here. | literature-ready-provisional |
| GAP-0003 | Dataset/benchmark design caution. | P-0006, P-0007, P-0008, P-0009 | Public IoT/IIoT datasets and reviews expose varied testbeds, labels, and evaluation limitations. | Public datasets cannot be silently treated as equivalent to HomeNet-AiSS live gateway traffic. | Plan 00-03 must lock exact dataset roles, mappings, splits, leakage rules, and public-to-live caveats. | Dataset/split/feature contract and evaluation protocol. | provisional |
| GAP-0004 | RQ2 contextual plus reliability-proxy response evaluation gap. | P-0012, P-0013, P-0014, P-0015, P-0016, P-0017, P-0018, P-0019, P-0020, P-0021, P-0022 | Existing work already establishes broad risk-aware automated intrusion response, asset/service-aware response selection, response-cost-aware countermeasure selection, operational-disruption/QoS-aware response, closed-loop IoT/CPS/5G mitigation, and uncertainty/safety-aware response in adjacent/direct domains. | The reviewed corpus did not verify detector consensus/disagreement directly controlling response severity in the HomeNet-AiSS-style A+V+D+C policy; explicit benign false-containment evaluation under constrained home-IoT edge conditions remains a bounded empirical question. | Treat RQ2 as a reproducible empirical evaluation of contextual/cost-aware response with a non-calibrated detector-reliability/model-agreement signal, not broad contextual-response novelty. | Proposed, not frozen: P0 anomaly-only response, P1 contextual A+V+D response, P2 contextual A+V+D+C reliability-proxy response, and P3 interpretable cost-aware contextual response; no formulas, weights, thresholds, action-cost values, or policy semantics are frozen. | literature-ready-provisional |
| GAP-0005 | RQ3 leakage-safe confirmed-adversarial-evidence adaptation gap. | P-0023, P-0024, P-0025, P-0026, P-0027, P-0028, P-0029, P-0030, P-0031, P-0032, P-0033 | Prior work establishes IoT honeypots, adaptive honeypots, attacker-interaction-driven honeypot behavior, adaptive deception placement/orchestration, continual IDS independent of honeypot feedback, honeypot-generated ML training, and deception plus automated containment/action selection. | The reviewed corpus did not verify a leakage-safe confirmed-deception-evidence adaptation evaluation with explicit benign degradation safeguards in the target framing. | Treat RQ3 as a provisional safety/evaluation contribution around confirmed-evidence adaptation and leakage-safe re-evaluation, not broad deception-learning novelty. | Proposed, not frozen: B0 no adaptation; B1 threshold adaptation using confirmed malicious evidence; B2 attack-memory or secondary malicious classifier; B3 supervised malicious-classifier update/retraining; optional B4 continual-learning IDS baseline only if later scope justifies it. | literature-ready-provisional |

## Provisional PASS A Conclusions

- Combining Isolation Forest and Autoencoder methods, including hybrid or ensemble use on edge/smart-home IoT workloads, is not presently defensible as a standalone HomeNet-AiSS novelty claim.
- This is a literature finding narrowing candidate novelty, not a frozen HomeNet-AiSS contribution.
- RQ1, H1, C-SECONDARY-1, RQ2, RQ3, and the literature gate remain provisional/pending.

## Provisional PASS B Conclusions

- Broad risk-aware automated intrusion response is established prior art.
- Asset/service importance in response selection is established prior art.
- Response-cost-aware countermeasure selection is established prior art.
- Operational disruption and QoS-aware response are established prior art.
- Closed-loop IoT/CPS/5G detection-and-mitigation systems already exist.
- Uncertainty/safety-aware automated response exists in adjacent/direct domains.
- The reviewed corpus did not verify detector consensus/disagreement directly controlling response severity.
- Explicit benign false-containment evaluation under a constrained home-IoT edge setting remains a plausible unresolved question, but remains provisional.
- RQ2 must no longer be framed as broad methodological novelty around contextual risk-aware automated response.
- The surviving C-PRIMARY direction is currently best treated as either a narrow reliability-gating mechanism question or a reproducible empirical evaluation contribution, pending PASS C and final literature synthesis.

## Provisional PASS C Conclusions

- IoT honeypot deployment and attacker telemetry collection are established prior art.
- Adaptive IoT honeypots are established prior art.
- Attacker-interaction-driven adaptation of honeypot behavior or engagement is established prior art.
- Adaptive deception placement/orchestration and response/action selection are established prior art.
- Continual, online, and adaptive IDS mechanisms exist independently of honeypot feedback.
- Honeypot-generated data has been used for ML training and detection pipelines.
- HomeNet-AiSS must not claim novelty merely for using IoT honeypots, making honeypots adaptive, using honeypot data for ML, performing continual/adaptive IDS, dynamically orchestrating deception, or combining deception with automated containment.
- In the reviewed and primary-verified PASS C corpus, no paper was verified as establishing the complete chain: detect, respond/redirect, deception observation, confirmed malicious evidence, post-deployment detector or response-policy adaptation, leakage-safe held-out variant/family re-evaluation, and benign false-positive or false-containment safety check.
- This is a bounded corpus finding only; it is not a universal first-system claim.
- RQ3 remains provisional. Its current research value appears to lie primarily in a safety/evaluation contribution, with possible narrow mechanism novelty only if later literature and experiment-contract work justify it.
- Publication-grade RQ3 design must distinguish initial training, initial evaluation, confirmed adversarial evidence, adaptation, and final evaluation on evidence not exposed during adaptation.
- Random sample holdout must not be described as a held-out attack variant.
- RQ3 evaluation must report adaptation benefit and possible degradation, potentially including recall/TPR change, precision/F1 change, benign FPR change, false-containment change where response is evaluated, catastrophic forgetting/prior-task degradation where applicable, adaptation cost/latency, and model or policy stability.
- Confirmed-malicious or deception-derived samples must not be blindly merged into trusted-benign normality training.

## Final Plan 00-02 Synthesis

The reviewed literature establishes lightweight IoT anomaly detection, risk/cost-aware automated response, adaptive cyber deception, honeypot-derived ML, and continual IDS as prior art. The remaining HomeNet-AiSS research value is therefore not the aggregation of these components, but their reproducible evaluation under a constrained home-IoT edge contract: detector/resource tradeoffs; the marginal value of a non-calibrated detector-reliability/model-agreement signal for contextual response; and, if feasibility gates are satisfied, leakage-safe adaptation from confirmed adversarial evidence with explicit benign-safety controls.

This synthesis is bounded to the reviewed PASS A/B/C corpus. It is not an exhaustive-literature claim and does not assert universal absence of related systems.

## Candidate Systems Characterization Direction

No formal RQ4 record exists in this file as of Plan 00-02 closure. The systems/resource direction is therefore preserved through `C-SECONDARY-3` rather than silently creating or freezing a new RQ ID. Later methodology-contract work may propose formal numbering/status reconciliation if the project needs a dedicated systems-characterization RQ.

Candidate systems measurements for later contracts include latency, throughput, CPU, RAM, model size, adaptation cost, action/policy overhead, packet/flow loss, and constrained edge operating limits. No final numeric load points are selected here.

## Provisional Baseline Family Map

| Scope | Baseline family | Recommendation | Rationale |
|-------|-----------------|----------------|-----------|
| RQ1 | Isolation Forest | REQUIRED | Central retained lightweight anomaly-detector family and supported by PASS A comparators. |
| RQ1 | Autoencoder | REQUIRED | Central retained benign-normality anomaly-detector family and supported by PASS A comparators. |
| RQ1 | Ensemble/hybrid detector where feasible | STRONGLY RECOMMENDED | Needed to handle IF+AE/ensemble prior art without claiming novelty; exact inclusion depends on Plan 00-03 feasibility. |
| RQ1 | Lightweight resource-focused comparator | OPTIONAL | Useful when dataset/feature/platform constraints make a fair comparison feasible. |
| RQ2 | P0 anomaly-only response | REQUIRED | Minimum response baseline for measuring marginal context and reliability-proxy value. |
| RQ2 | P1 contextual A+V+D response | REQUIRED | Matches established contextual response reasoning while leaving formulas unresolved. |
| RQ2 | P2 contextual plus non-calibrated reliability/model-agreement proxy | REQUIRED | Candidate HomeNet-AiSS comparison arm for the narrowed RQ2 question. |
| RQ2 | P3 interpretable cost-aware response | STRONGLY RECOMMENDED | Literature establishes response cost/disruption as prior art; a lightweight interpretable baseline is likely fair. |
| RQ2 | RL/CMDP/deep policy-learning response systems | CONCEPTUAL PRIOR ART ONLY | Do not require complex learned-response baselines unless later claims specifically demand direct comparison. |
| RQ3 | B0 no adaptation | REQUIRED | Necessary baseline if RQ3 survives. |
| RQ3 | B1 threshold adaptation from confirmed malicious evidence | OPTIONAL | Candidate simple adaptation path; leakage discipline and threshold method remain unresolved. |
| RQ3 | B2 attack-memory / secondary malicious classifier | STRONGLY RECOMMENDED | Conceptually preserves separation from benign-normality learning while using confirmed malicious evidence. |
| RQ3 | B3 supervised malicious-model update | OPTIONAL | Heavier baseline with higher leakage/overfitting burden. |
| RQ3 | B4 continual-learning IDS | OPTIONAL | Include only if scientifically necessary and feasible after Plan 00-05. |
| Systems/resource | Fixed load/resource measurement points | REQUIRED LATER CONTRACT WORK | Plan 00-03/00-04 must define measurements without freezing numeric load points here. |

## Freeze-Readiness Register

| Record ID | Freeze-ready | Reason |
|-----------|--------------|--------|
| RQ1 | true | Literature position is ready to hand to Plan 00-03 as a provisional empirical detector/resource comparison; dataset, feature, model, threshold, and metric details remain unresolved. |
| RQ2 | true | Literature position is ready to hand to Plan 00-03 as a provisional empirical response-policy evaluation with a non-calibrated reliability/model-agreement proxy; policy details remain unresolved. |
| RQ3 | true | Literature position is ready to hand to Plan 00-05 as a provisional, gated safety/evaluation direction; survival, adaptation target, and safety/feasibility details remain unresolved. |
| C-PRIMARY | true | Literature position is narrowed to an empirical evaluation contribution with possible narrow-mechanism novelty still provisional. |
| C-SECONDARY-1 | true | Literature position is narrowed to supporting detector/resource baseline evaluation, not detector-method novelty. |
| C-SECONDARY-2 | true | Literature position is narrowed to gated safety/evaluation of confirmed-deception-evidence adaptation, not broad deception/adaptation novelty. |
| C-SECONDARY-3 | true | Literature position preserves systems/resource characterization and reproducibility as a supporting contribution without novelty dependence. |

## Evidence Links

| Evidence ref | Linked IDs | Source | Status |
|--------------|------------|--------|--------|
| EVID-0001 | P-0001, RQ2, H2, C-PRIMARY, GAP-0001 | https://doi.org/10.1016/j.adhoc.2013.04.014 | provisional tracer only |
| EVID-0002 | P-0002, RQ1, H1, C-SECONDARY-1, GAP-0002 | https://arxiv.org/abs/1805.03409; https://doi.org/10.24432/C5RC8J | strong per-device AE baseline; exact split/methodology pending |
| EVID-0003 | P-0003, RQ1, H1, C-SECONDARY-1, GAP-0002 | https://arxiv.org/abs/1802.09089; https://github.com/ymirsky/Kitsune-py | online ensemble-AE/edge-feasibility comparator |
| EVID-0004 | P-0004, RQ1, H1, C-SECONDARY-1, GAP-0002 | https://doi.org/10.1109/JIOT.2024.3468950 | IF resource comparator; not direct IoT network-intrusion comparator |
| EVID-0005 | P-0005, RQ1, H1, C-SECONDARY-1, GAP-0002 | https://doi.org/10.1186/s42400-023-00178-5; https://doi.org/10.24432/C5P338 | lightweight AE/resource comparator; preprocessing/split question pending |
| EVID-0006 | P-0006, GAP-0003 | https://doi.org/10.5281/zenodo.4743746 | dataset/design evidence |
| EVID-0007 | P-0007, GAP-0003 | https://doi.org/10.1109/ACCESS.2022.3165809 | dataset/design evidence |
| EVID-0008 | P-0008, GAP-0003 | https://research.unsw.edu.au/projects/toniot-datasets; https://doi.org/10.1109/ACCESS.2020.3022862 | dataset/design evidence |
| EVID-0009 | P-0009, GAP-0003 | https://arxiv.org/abs/2105.08096 | preprint/review background evidence |
| EVID-0010 | P-0010, RQ1, H1, C-SECONDARY-1, GAP-0002 | https://doi.org/10.3390/fi17040179 | high-priority smart-home IF/LSTM-AE edge novelty threat |
| EVID-0011 | P-0011, RQ1, H1, C-SECONDARY-1, GAP-0002 | https://doi.org/10.48084/etasr.15288 | high-priority AE+IF novelty threat |
| EVID-0012 | P-0012, RQ2, H2, C-PRIMARY, GAP-0004 | https://espace2.etsmtl.ca/id/eprint/13853/; https://doi.org/10.1109/TDSC.2016.2615622 | PASS B dynamic countermeasure novelty threat; method details PARTIAL |
| EVID-0013 | P-0013, RQ2, H2, C-PRIMARY, GAP-0004 | https://doi.org/10.1007/s10207-013-0222-9 | PASS B ARITO novelty threat |
| EVID-0014 | P-0014, RQ2, C-PRIMARY, GAP-0004 | https://doi.org/10.1016/j.future.2020.09.002 | PASS B autonomous CPS mitigation novelty threat; method details PARTIAL |
| EVID-0015 | P-0015, RQ2, H2, C-PRIMARY, GAP-0004 | https://doi.org/10.32604/cmc.2026.074274 | PASS B 5G-IoT uncertainty/safety-aware response novelty threat |
| EVID-0016 | P-0016, RQ2, H2, C-PRIMARY, GAP-0004 | https://doi.org/10.1109/MECO49872.2020.9134241 | PASS B IoT detection-and-mitigation comparator |
| EVID-0017 | P-0017, RQ2, H2, C-PRIMARY, GAP-0004 | https://doi.org/10.3233/JCS-2011-0436 | PASS B cost-sensitive IRS baseline evidence |
| EVID-0018 | P-0018, RQ2, C-PRIMARY, GAP-0004 | https://doi.org/10.1080/01969722.2017.1319693 | PASS B ACBIRS novelty threat; method details PARTIAL |
| EVID-0019 | P-0019, RQ2, H2, C-PRIMARY, GAP-0004 | https://arxiv.org/abs/2401.04792; https://doi.org/10.1016/j.cose.2024.104008 | PASS B embedded vehicle IRS comparator |
| EVID-0020 | P-0020, RQ2, C-PRIMARY, GAP-0004 | https://ceur-ws.org/Vol-3488/paper25.pdf | PASS B context-aware IoT/IIoT CVSS supporting risk evidence |
| EVID-0021 | P-0021, RQ2, H2, C-PRIMARY, GAP-0004 | https://doi.org/10.1002/int.22877 | PASS B detector-reliability evidence; response-severity gating not verified |
| EVID-0022 | P-0022, RQ2, C-PRIMARY, GAP-0004 | https://pure.qub.ac.uk/en/publications/a-model-free-approach-to-intrusion-response-systems/; https://doi.org/10.1016/j.jisa.2022.103150 | PASS B model-free IRS conceptual prior art |
| EVID-0023 | P-0023, RQ3, H3, C-SECONDARY-2, GAP-0005 | https://www.nature.com/articles/s41598-025-33426-4; https://doi.org/10.1038/s41598-025-33426-4 | PASS C D3O-IIoT novelty threat; not honeypot-to-detector adaptation |
| EVID-0024 | P-0024, RQ3, H3, C-SECONDARY-2, GAP-0005 | https://doi.org/10.1145/3558482.3590195; https://arxiv.org/abs/2305.06430 | PASS C HoneyIoT adaptive honeypot evidence |
| EVID-0025 | P-0025, RQ3, H3, C-SECONDARY-2, GAP-0005 | https://doi.org/10.1145/3769011 | PASS C SAGE adaptive honeypot emulation evidence |
| EVID-0026 | P-0026, RQ3, H3, C-SECONDARY-2, GAP-0005 | https://doi.org/10.1007/s10207-026-01221-5 | PASS C Q-Cowrie honeypot engagement adaptation evidence |
| EVID-0027 | P-0027, RQ3, H3, C-SECONDARY-2, GAP-0005 | https://www.usenix.org/system/files/conference/usenixsecurity25/sec25cycle1-prepub-815-guan.pdf | PASS C coordinated IoT/smart-home deception evidence |
| EVID-0028 | P-0028, RQ3, H3, C-SECONDARY-2, GAP-0005 | https://doi.org/10.1109/ACCESS.2022.3222715 | PASS C continual IDS comparator evidence |
| EVID-0029 | P-0029, RQ3, H3, C-SECONDARY-2, GAP-0005 | https://doi.org/10.1109/ICC59461.2026.11587817; https://arxiv.org/abs/2603.00363 | PASS C IoT catastrophic-forgetting comparator evidence |
| EVID-0030 | P-0030, RQ3, H3, C-SECONDARY-2, GAP-0005 | https://doi.org/10.1109/JIOT.2022.3167005; https://www.techrxiv.org/doi/10.36227/techrxiv.19210197 | PASS C online/adaptive IoT IDS evidence; method details PARTIAL |
| EVID-0031 | P-0031, RQ3, H3, C-SECONDARY-2, GAP-0005 | https://doi.org/10.1109/ICOEI.2019.8862720 | PASS C honeypot-generated ML-training evidence; post-deployment adaptation not verified |
| EVID-0032 | P-0032, RQ3, H3, C-SECONDARY-2, GAP-0005 | https://doi.org/10.1016/j.comcom.2023.11.023 | PASS C edge honeypot plus IDS/IPS evidence; online update not verified |
| EVID-0033 | P-0033, RQ3, H3, C-SECONDARY-2, GAP-0005 | https://doi.org/10.1007/s11416-024-00545-x | PASS C honeypot-intelligence IDS evidence; static/pre-collected training unless stronger evidence is found |

## Gate References

| Gate ref | Status | Notes |
|----------|--------|-------|
| LIT-GATE-00 | pending | Final literature lock requires human scientific approval after bounded review. |
