# Feature Landscape

**Domain:** Reproducible capstone/research system for adaptive cyber-defence of home IoT networks  
**Researched:** 2026-08-14  
**Overall confidence:** MEDIUM — conclusions are cross-checked against current NIST and ACM guidance plus IDS literature; exact dataset/version choices and the nearest-work novelty position remain Phase 0 decisions.

## Scope Decision

For HomeNet-AiSS, the core Phase 0 deliverable is an **experiment contract**, not an operational defence product. It must make a later claim falsifiable: whether a contextual, detector-consensus-aware policy reduces unnecessary containment without reducing attack containment. A dashboard, full network orchestration, or an adaptive learner cannot substitute for this evidence.

Public benchmark data and live-testbed traffic are separate evidence domains. A common feature schema can make them comparable, but it does not make them identical or justify pooling them. Every experiment must state which domain it evaluates: public-only benchmark, live-testbed-only, or explicitly defined cross-domain transfer.

## Table Stakes

Features and artifacts required for a defensible, reproducible capstone. Missing any of these makes performance or policy claims hard to audit.

| Feature / artifact | Why expected | Complexity | Notes |
|---|---|---:|---|
| Research-position dossier | Defines research questions, working hypotheses, candidate contribution, nearest prior work, and novelty threats before implementation narrows the study. | Med | Lock a provisional contribution only after a literature matrix identifies direct comparators. Do not claim novelty from combining familiar components. |
| Threat model and safety boundary | Cyber-defence research needs explicit assets, attacker capability, trusted components, allowed lab actions, and exclusions. | Med | Use an isolated lab; no uncontrolled internet attacks or self-spreading malware. Define MONITOR, RATE_LIMIT, BLOCK/CONTAIN, and REDIRECT precisely. |
| Dataset registry with immutable identity | Makes each training/evaluation source traceable and prevents silent dataset drift. | Med | Record dataset name, exact version/source URL, acquisition date, license, checksum where practical, device/attack labels, capture period, known limitations, and use permission. |
| Dataset card plus live-capture card | Public and self-collected traffic need provenance, labels, topology, device state, collection conditions, and limitations. | Med | For live captures, record firmware/app state, controller/smart-hub use, DNS/internet availability, device isolation, user activity, capture point, clock source, and deviations. NIST IR 8349 specifically treats environmental variables as material to IoT behavior. |
| Versioned canonical flow-feature contract | Model features must have names, meanings, units, types, valid ranges, directionality, windowing, missing-value behavior, and provenance. | High | Define features at the flow/window level and freeze a schema version before experiments. Include whether a field was packet-derived, flow-derived, manually supplied context, or label-derived. Labels and future-only fields are never model inputs. |
| Public-to-live schema mapping | The selected public dataset and live testbed will differ in raw fields, capture tooling, device mix, labels, and distributions. | High | Maintain a machine-readable mapping: canonical feature, public source field/transform, live source field/transform, unit, availability, null policy, semantic caveat, and tests. Mark unavailable features as unavailable; do not manufacture equivalence or backfill from labels. |
| Split and leakage-control specification | Random row splits can place related packets, flows, time windows, device sessions, or attack traces in both train and test. | High | Predefine train/validation/test partitions by time and correlated group (device, capture session, scenario, attack run as applicable); fit scaling/selection/thresholds on training or validation only. Reserve final test untouched. Include a held-out attack family or variant strategy where feasible. |
| Preprocessing and threshold policy | Scaling, imputation, feature selection, balancing, and thresholds can change results as much as the detector. | Med | Fit transforms on training data only; version each fitted transformer. Choose anomaly/action thresholds on validation data with a predeclared objective and freeze them before final testing. |
| Baseline suite | The contribution is a response policy claim, so it needs comparators that isolate the added value. | Med | At minimum: anomaly-threshold-only response; contextual-risk-only or context-without-consensus response; proposed contextual + detector-consensus-aware policy. Hold detector, action space, scenario set, and evaluation episodes constant unless the ablation says otherwise. |
| Detector-consensus contract | Consensus must be computed deterministically and described as agreement/reliability proxy rather than calibrated confidence. | Med | Declare detector versions, per-detector scores/thresholds, agreement rule, disagreement handling, missing-score behavior, and calibration status. A calibrated-confidence claim requires dedicated calibration evaluation. |
| Response-action semantics and evidence | Action outcomes cannot be judged if enforcement and success are vague. | Med | Define trigger, target, duration, rollback, enforcement point, verification probe, and expected side effect for every action. Firewall DROP is BLOCK/CONTAIN, not VLAN isolation. |
| Episode-level experiment protocol | A policy acts over time; individual flow classification alone cannot measure action burden or containment. | High | Predefine scenario/episode start-stop, attack ground truth, benign control, warm-up, response observation window, reset procedure, repetitions, and termination/rollback conditions. |
| Metric and statistical-analysis plan | Accuracy alone hides class imbalance and cannot show policy burden. | High | Pre-register primary and secondary metrics, aggregation unit, confidence-interval method, paired comparison/test, effect size, treatment of multiple comparisons, and missing/failed runs. Use identical held-out episodes for paired policy comparison. |
| Multi-layer evaluation output | Detection quality, response quality, and edge feasibility answer distinct questions. | Med | Report confusion matrix; precision, recall, F1, false-alarm rate, PR curve/PR-AUC; plus containment success, missed/delayed containment, unnecessary containment of benign episodes, actions per benign episode, time to action/containment, service-disruption proxy, CPU/RAM, throughput, and latency. |
| Run manifest and experiment ID | Reproducibility needs a one-to-one link between an output and its exact conditions. | Med | Capture experiment ID, git commit and dirty-state marker, dataset IDs/checksums, schema version, split ID, seed(s), configs, model and dependency versions, hardware/OS, command, timestamps, and status. |
| Raw-output preservation and result lineage | Tables and plots must be regenerable without manually transcribing results. | Med | Preserve predictions/scores/actions/timing/telemetry and structured failure logs as raw outputs; write derived summaries/figures separately with scripts that identify their input runs. |
| Environment and artifact capture | Edge claims require reproducible software/hardware context. | Med | Record Jetson/Linux/JetPack or equivalent CPU/RAM/network details, container digest or lockfile, Python/package versions, model artifact hashes, and expected runtime. |
| Reproducibility acceptance check | A project needs a concrete definition of “reproducible.” | Low | From a clean environment, reproduce at least one representative figure/table and verify hashes/row counts/schemas. Publish a README with setup, command, expected runtime, and expected outputs. |

## Differentiators

These improve research value once the table stakes are locked; they are not substitutes for them.

| Feature / artifact | Value proposition | Complexity | Notes |
|---|---|---:|---|
| Policy-level utility curve | Shows the containment-vs-burden trade-off across threshold/policy settings rather than selecting a flattering single operating point. | Med | Plot containment effectiveness against unnecessary containment and resource cost. Select the final operating point on validation data. |
| Scenario matrix spanning public and live domains | Makes external-validity limits visible and avoids presenting a benchmark result as a home-network result. | High | Include rows for public benchmark, benign live baseline, controlled attack/replay live run, and cross-domain transfer only when the schema mapping supports it. |
| Feature-availability and semantic-drift report | Exposes which canonical features survive mapping to the live edge pipeline. | Med | Test field coverage, units, window alignment, missingness, and distribution shift; report unsupported features rather than silently dropping them post hoc. |
| Leakage audit artifact | Turns a common IDS validity risk into a reviewable deliverable. | Med | Emit split membership by source/session/device/time, duplicate/near-duplicate overlap checks, transform-fit provenance, and a checklist for label/future-feature leakage. |
| Detector-disagreement analysis | Tests whether agreement adds useful policy information rather than merely adding model complexity. | Med | Stratify outcomes by agreement state, quantify disagreement rates, and compare against non-consensus ablations. Do not call it confidence without calibration evidence. |
| Safety-case log | Demonstrates that every attack/replay, containment action, honeypot route, and rollback was allowed and isolated. | Med | Record approval, scenario, scope, route isolation, kill/rollback mechanism, sample provenance, and any deviation. |
| Reproducibility “claim-to-artifact” index | Lets a reviewer move from each paper claim to its run IDs, raw outputs, analysis script, and figure/table. | Low | This is exceptionally useful for a capstone defence and artifact review. |
| Edge feasibility profile | Separates algorithmic quality from deployability on the Jetson-class target. | Med | Report p50/p95 inference and policy latency, peak RSS, CPU use, throughput/drop count, storage growth, and recovery behavior under a fixed workload. |
| Controlled adaptation gate | Allows later deception-assisted adaptation without contaminating the normality model. | High | Treat confirmed honeypot observations as an approved, separately versioned experiment; compare frozen, adapted, and no-adaptation conditions. Never silently retrain benign normality on them. |

## Anti-Features

| Anti-feature | Why avoid | What to do instead |
|---|---|---|
| “Adaptive” implementation before frozen baselines | Moving detector, policy, thresholds, and data together makes causal attribution impossible. | Lock a static detector/policy experiment first; add adaptation only as a separately designed ablation. |
| One pooled dataset of N-BaIoT and live traffic | Matching column names does not establish equivalent semantics or distributions; pooling risks leakage and false generalization. | Keep domains separate; use the canonical schema and explicit mapping. Run cross-domain transfer as its own experiment. |
| Random row-level train/test split | Correlated traffic windows and attack traces can leak into test data and inflate performance. | Split by time plus capture/session/device/scenario group, with a held-out final test set. |
| Final-test threshold tuning | Converts the test set into validation data and invalidates the reported generalization estimate. | Choose operating points and policy weights on a validation split, then freeze them. |
| Accuracy-only or detector-only evaluation | It obscures imbalance, false alarms, unnecessary containment, and the actual contribution of the response policy. | Use the multi-layer detection, policy, service-impact, and edge metrics above. |
| “Confidence” language for detector agreement | Agreement is not probability calibration by default. | Call it detector consensus/model agreement/reliability proxy; run calibration tests before making stronger claims. |
| Claiming firewall DROP equals VLAN quarantine | It overstates enforcement and makes experiments incomparable. | Name the action BLOCK/CONTAIN and document the enforcement point and traffic that remains possible. |
| Live capture via ARP spoofing as the default | It distorts network conditions and weakens scientific validity. | Use traffic that naturally crosses a Linux gateway/bridge or a managed-switch SPAN/mirror port. |
| Blind honeypot-data retraining | Adversarial traffic is not benign normality; it can corrupt anomaly-model assumptions. | Keep it as evidence/labels or use it only in an approved, versioned adaptation experiment. |
| Premature dashboard, cloud SIEM, mobile app, or enterprise IAM | These consume capstone time without strengthening the Phase 0 causal claim. | Provide a minimal run browser/CLI and documented artifacts; defer productization. |
| Uncontrolled external attack traffic or real self-spreading malware | Unsafe, unnecessary, and not reproducible. | Use isolated controlled attacks or approved replay with documented reset and kill/rollback procedures. |

## Feature Dependencies

```text
Research questions + threat model + safety boundary
  → literature-position dossier + candidate contribution statement
  → scenario matrix + action semantics

Dataset registry + capture cards
  → canonical feature schema
  → public-to-live mapping + mapping tests
  → split/leakage specification + preprocessing contract
  → detector configurations + threshold policy
  → baseline suite + detector-consensus contract
  → fixed episode protocol
  → run manifests + raw outputs
  → metrics/statistics + ablations
  → reproducible claims and edge-feasibility evaluation

Honeypot evidence + confirmed malicious-sample criteria
  → approved adaptation protocol (optional; after frozen-policy baseline)
```

## MVP Recommendation

Prioritize:

1. **Research lock dossier and safety/threat-model contract.** Freeze the question, terminology, action semantics, permitted lab activity, and direct novelty threats first.
2. **Data and feature contract.** Select exact public dataset versions; create dataset/capture cards; define the canonical feature schema and tested public-to-live mapping; then lock splits, leakage controls, preprocessing, and threshold selection.
3. **Reproducible policy-evaluation harness.** Implement immutable run manifests, baseline/proposed policy configuration, episode protocol, raw result storage, and scripts to generate metrics, paired comparisons, and one representative report.

The first differentiator to include is a **policy-level containment-versus-unnecessary-action analysis**. It directly tests the project’s stated value. It is more valuable than early autoencoder sophistication, online adaptation, a deception loop, or a dashboard.

Defer:

- **Deception-assisted adaptation:** it requires confirmed malicious-sample criteria, a frozen baseline, and a separate safety/validity protocol.
- **Full live blocking automation:** begin with controlled, reversible actions in the isolated testbed; expand enforcement only after policy outcomes are measurable.
- **Cross-dataset generalization claims:** attempt only after mapping coverage and semantic compatibility are measured; a schema adapter alone is not evidence of transfer.
- **New detector families:** use a compact, fixed baseline set until ablations show that model novelty, rather than response policy, is the research objective.

## Sources

- [NIST AI RMF Playbook — Measure](https://airc.nist.gov/airmf-resources/playbook/measure/) — MEDIUM confidence (web search result cross-checked with ACM artifact guidance); supports documenting test sets, metrics, and TEVV tools/processes.
- [ACM SIGSIM artifact evaluation guidance](https://sigsim.acm.org/conf/pads/2026/blog/artifact-evaluation/) — MEDIUM confidence; supports environment, dependencies, expected runtimes, reproducible-result lists, and scripts for figures/tables.
- [ACM SIGMOD availability and reproducibility initiative](https://reproducibility.sigmodconf.hosting.acm.org/index.html) — MEDIUM confidence; supports preserving configuration, initialization, workload, measurement protocol, raw data, and automated result-generation scripts.
- [NIST IR 8349: Methodology for Characterizing Network Behavior of IoT Devices](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=935850) — MEDIUM confidence; supports consistent, documented capture environment variables and IoT behavior characterization.
- [NIST SP 1800-15: Securing Small-Business and Home IoT Devices](https://www.nccoe.nist.gov/publication/1800-15/VolD/index.html) — MEDIUM confidence; supports a reproducible modular home-IoT reference design with documented tests, results, capture, and policy enforcement points.
- [N-BaIoT original paper](https://arxiv.org/abs/1805.03409) — MEDIUM confidence; establishes the benchmark as network-behavior snapshots for IoT botnet detection, not as a direct substitute for the project’s live traffic.
- [Smart-home anomaly detection metric study](https://link.springer.com/article/10.1007/s10922-025-09973-6) — MEDIUM confidence; supports PR-AUC/PR curves and explicit false-positive treatment under smart-home dataset imbalance.
- [Cross-evaluation of ML-based NIDS](https://arxiv.org/abs/2203.04686) — MEDIUM confidence; supports treating cross-dataset evaluation as distinct evidence rather than assuming one dataset generalizes.

Confidence labels are assigned through the research-confidence seam: web search findings independently verified against primary NIST/ACM or original research sources are **MEDIUM**. No experiment outcome is asserted here.
