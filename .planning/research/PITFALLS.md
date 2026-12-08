# Domain Pitfalls: HomeNet-AiSS Validity and Safety

**Domain:** Edge IoT intrusion/anomaly detection with adaptive network response
**Researched:** 2026-08-14
**Evidence confidence:** MEDIUM — claims were cross-checked against primary standards/vendor documentation and security-ML guidance. This file defines safeguards; it reports no experiment results.

## Critical Pitfalls

### Pitfall 1: Leakage and non-independent train/test traffic

**Confidence:** MEDIUM

**What goes wrong:** Randomly splitting individual flows from the same capture, device session, attack run, or time window puts near-duplicates and shared context on both sides of the split. Fitting feature selection, imputation, scaling, PCA, or oversampling before the split has the same effect. A detector then learns capture-specific artefacts rather than unseen behaviour.

**Why it happens:** Flow datasets make row-wise splitting easy, while their temporal, host, device, and scenario dependencies are easy to overlook. Labels or features may also encode information unavailable at decision time.

**Consequences:** Inflated detection and containment-effectiveness estimates; a false claim that a model generalises to unseen devices, attacks, or live traffic; expensive redesign once live capture is introduced.

**Prevention:**

- Freeze a split manifest before modeling. Group by capture run/session and, where the research question requires it, hold out time blocks, devices, attack variants, or entire attack families.
- Fit every learned transform inside training folds only; apply the fitted artefact unchanged to validation and final-test data.
- Keep raw inputs, labels, split group IDs, feature-generation version, and seed in an immutable manifest. Check for overlapping flow IDs, packet time intervals, source/destination tuples, trace files, and duplicate feature rows across partitions.
- Treat a public-dataset benchmark and the controlled live testbed as separate evaluation domains. Do not blend them merely to obtain a larger random split.

**Detection:** Near-identical train/validation/test scores, duplicate or overlapping flow/session identifiers, the same device/attack execution represented in multiple partitions, transforms fitted on the full corpus, or a model depending on fields unavailable in the online path are red flags. Audit partition intersection before every run.

### Pitfall 2: Test-set snooping and threshold tuning on the final test set

**Confidence:** MEDIUM

**What goes wrong:** The final test set is repeatedly used to select an anomaly threshold, detector weight, response cutoff, feature set, model, calibration method, or stopping point. Even without retraining, choices become optimised to that test set.

**Why it happens:** In anomaly detection, thresholds and response policies materially control the false-containment rate, so it is tempting to inspect final-test outcomes while refining them.

**Consequences:** The reported final metrics are selection-biased and cannot support the project’s core claim about reducing unnecessary containment. Re-running the same test after each change is no longer an independent evaluation.

**Prevention:**

- Reserve the final test manifest and labels until the protocol, detector configuration, threshold rules, and response policy are frozen.
- Select thresholds, normalisation, detector weights, abstention rules, and action mappings only using training plus validation data (or nested/group-aware cross-validation within development data).
- Record all pre-final-test decision rules in versioned configuration. If final-test inspection forces a change, declare that test set development data, create a new untouched final test, and report the protocol change.

**Detection:** An experiment log that changes a threshold after a final-test run, model-selection notes citing final-test metrics, or a missing pre-registered/committed threshold configuration signals test contamination.

### Pitfall 3: Treating public datasets as live-traffic equivalents

**Confidence:** MEDIUM

**What goes wrong:** A model trained or validated on N-BaIoT/UNSW-NB15-style records is fed live gateway/SPAN traffic without an explicit schema and distribution contract. Feature names may look alike while flow timeout, directionality, aggregation, label semantics, encryption, device mix, and attack execution differ.

**Why it happens:** Public datasets provide ready-to-use rows and high benchmark scores; the online pipeline is often built later with a different extractor and capture topology.

**Consequences:** Silent feature corruption/defaults, non-comparable measurements, distribution shift, and deployment claims unsupported by the benchmark. A very good offline score can coexist with an unusable live detector.

**Prevention:**

- Version a canonical feature schema with units, direction, aggregation window, missing-value semantics, extractor version, and online availability for every feature.
- Build an explicit adapter from each source dataset to that schema; reject unknown/missing/ambiguous fields rather than silently substituting values.
- Evaluate public data, controlled live benign data, and controlled live attack/replay data as named domains. Include at least one temporal, device, or cross-domain holdout and report failures rather than pooling results.
- Collect small, consented baseline traffic through the intended gateway/SPAN topology before committing to a detector feature set.

**Detection:** Schema-adapter warnings, high missing/default rates, changed feature ranges after deployment, unlogged flow timeouts, or performance collapse on a new capture run signal mismatch. Compare feature distributions and data-quality counters before inference.

### Pitfall 4: Calling detector agreement “calibrated confidence”

**Confidence:** MEDIUM

**What goes wrong:** Agreement between Isolation Forest, autoencoder, or related detectors is exposed as a probability that an alert is correct, then used to justify autonomous containment.

**Why it happens:** Agreement is intuitively persuasive and easy to convert into a score. It is not, however, a probability estimate: correlated detectors can agree on the same wrong artefact, and anomaly scores are not automatically comparable.

**Consequences:** Overconfident response claims, unjustified action escalation, and invalid comparisons between “high-confidence” and “low-confidence” outcomes.

**Prevention:**

- Name the initial signal `detector_consensus`, `agreement`, or `reliability_proxy`; document its formula, component score normalisation, and missing-detector behaviour.
- Only use the term *calibrated confidence* after fitting/evaluating a probability mapping on data disjoint from model fitting and demonstrating calibration with reliability diagrams plus proper scoring measures such as Brier/log loss. Report interval uncertainty and subgroup behaviour.
- Use consensus first as a conservative policy input (for example, route to MONITOR or require corroboration), not proof of correctness.

**Detection:** No held-out calibration set, no reliability plot/score, consensus derived from highly correlated models, or prose equating agreement percentage with probability are release blockers.

### Pitfall 5: Unsafe capture and attack experimentation

**Confidence:** MEDIUM

**What goes wrong:** Traffic interception, active scans, exploit attempts, malware execution, replay, or redirects affect household devices, third-party services, neighbouring networks, or uninvolved people. Passive capture may also collect content or identifiers beyond research need.

**Why it happens:** “Realism” is mistaken for use of a live network; ARP spoofing or Internet-facing honeypots appear convenient; safety planning is deferred until the experiment is running.

**Consequences:** Harm to devices/users and third parties, invalid results caused by uncontrolled variables, unavailable evidence due to incident handling, and ethics/legal escalation.

**Prevention:**

- Use a dedicated isolated testbed, researcher-owned traffic, non-routable lab addressing, explicit egress controls, and a tested emergency stop/rollback for every active scenario.
- Prefer natural gateway/bridge or managed-switch SPAN capture. Do not make ARP spoofing the default capture method.
- Use benign emulation, controlled attack replay, or authorised disposable targets; never release self-propagating malware or probe external/shared infrastructure.
- Write a per-experiment risk assessment: target ownership/consent, data minimisation, containment boundaries, kill switch, monitoring, rollback, and stop conditions. Store packet payloads only when essential and protect or redact sensitive data.

**Detection:** Any route from the attack environment to the Internet/household LAN, an experiment without a named owner and rollback, unexpected DNS/egress, or captures containing uninvolved endpoints requires immediate stop and review.

## Moderate Pitfalls

### Pitfall 1: Honeypot/adversarial samples contaminate benign normality learning

**Confidence:** MEDIUM

**What goes wrong:** Honeypot traffic, scanner probes, attacker interaction, and decoy operational artefacts are merged into a benign corpus or used for automatic retraining of an anomaly detector.

**Why it happens:** “Unlabelled” is confused with “benign,” and the system treats all observed traffic as adaptation material.

**Consequences:** The normality boundary expands toward hostile behaviour; future attacks can evade detection; the experiment cannot distinguish genuine adaptation from poisoned learning.

**Prevention:** Keep honeypot data in an adversarial-evidence store with immutable provenance, capture topology, timestamps, decoy configuration version, and label confidence. Exclude it from benign/anomaly baseline training by default. Any adaptation experiment needs a separately approved hypothesis, confirmation rule, fixed update window, rollbackable model artefact, and before/after evaluation on untouched data.

**Detection:** Training manifests containing honeypot source IDs, unreviewed automatic model updates, or loss of provenance/label confidence are blockers. Monitor normal-score distributions after any approved update.

### Pitfall 2: Overclaiming CVE/CVSS context from vendor/OUI heuristics

**Confidence:** MEDIUM

**What goes wrong:** A MAC-address OUI or manufacturer string is used to claim a device model, firmware version, applicable CVE, or CVSS risk score.

**Why it happens:** Device inventory is incomplete and vendor context is available from passive observation, while authoritative vulnerability applicability needs much finer product/version/configuration evidence.

**Consequences:** False precision drives incorrect risk fusion and response, and the project overstates its vulnerability-awareness contribution.

**Prevention:** Model OUI/manufacturer as coarse, explicitly uncertain vendor context only. Attribute a CVE only when the exact product/version/configuration mapping and provenance have been independently established using CPE/vendor evidence; otherwise emit “unverified applicability.” Keep CVSS base score separate from environment-specific risk and never infer either from an OUI.

**Detection:** A data model lacking model/firmware/provenance fields, or a UI/report that maps a vendor name directly to a CVE/CVSS, is invalid.

### Pitfall 3: Network-action terminology and enforcement overclaims

**Confidence:** MEDIUM

**What goes wrong:** A host-side `iptables`/`nftables` DROP is described as “VLAN quarantine” or full device isolation, without proving packet path, direction, coverage, or recovery behaviour.

**Why it happens:** Both mechanisms limit communications in some cases, but firewall filtering and Layer-2/Layer-3 segmentation are different controls with different scopes.

**Consequences:** Claimed containment exceeds actual enforcement; traffic can bypass the policy path; evaluation silently measures a narrower action than described.

**Prevention:** Use an action contract: `MONITOR` (no enforcement), `RATE_LIMIT` (state exact `tc` scope/rate), `BLOCK`/`CONTAIN` (state nftables chain, direction, selectors, and policy path), and `REDIRECT` (state destination and session effect). Reserve “VLAN isolation/quarantine” for an actual network segmentation change. Test allow/deny paths, existing connections, DNS/DHCP/control traffic, expiry, and rollback from a separate management host.

**Detection:** A claimed action lacks rule IDs and before/after reachability tests; a DROP rule exists only on INPUT/OUTPUT when forwarded traffic is the intended target; or documentation uses “VLAN” without a configured VLAN boundary.

### Pitfall 4: Response-policy evaluation omits false-containment harm

**Confidence:** MEDIUM

**What goes wrong:** The system reports alert accuracy or attack blocks only, while autonomous actions disrupt legitimate device functions. A policy that blocks aggressively can appear successful even if it imposes unacceptable unnecessary containment.

**Why it happens:** Detection metrics are familiar; action outcomes, recovery, duration, and device-criticality costs require an explicit experiment design.

**Consequences:** The core contribution cannot be defended: lower alerts do not prove better response decisions.

**Prevention:** Define an action-level outcome ledger before implementation: trigger evidence, action, scope, start/end, rollback, expected/observed reachability, ground-truth scenario, and operator override. Compare the consensus-aware policy with frozen anomaly-threshold and contextual-risk baselines using containment effectiveness, false-containment rate/duration, recovery, and resource cost with uncertainty intervals.

**Detection:** Evaluation tables without action exposure/opportunity denominators, a missing baseline, or no record of legitimate connectivity impact are insufficient.

## Minor Pitfalls

### Pitfall 1: Ambiguous ground truth and temporal labelling

**Confidence:** MEDIUM

**What goes wrong:** All flows near an attack event are labelled malicious, benign and malicious activity share a capture window, or the attack start/end evidence is not retained.

**Prevention:** Store scenario scripts, event times, device identities, attack/benign intervals, and label provenance. Mark ambiguous flows as unknown/excluded rather than forcing a binary label. State label policy and assess sensitivity to ambiguous samples.

### Pitfall 2: Class imbalance and operational base-rate blindness

**Confidence:** MEDIUM

**What goes wrong:** Balancing before splitting or emphasising ROC-AUC hides the volume of false actions a low-prevalence home network will generate.

**Prevention:** Resample only inside training folds; keep validation/final test in the operational prevalence unless a separately labelled stress test is reported. Include precision-recall, false-positive/false-containment rates per unit time/device, and action counts.

### Pitfall 3: Edge-performance claims without representative measurement

**Confidence:** MEDIUM

**What goes wrong:** Resource claims are based on a development machine or omit capture/flow construction and response overhead.

**Prevention:** Benchmark the whole pipeline on the Jetson Nano target with a fixed traffic replay, declared power/performance mode, capture rate, drop counters, CPU/RAM, latency, and action-installation time. Describe results as testbed-specific.

## Phase-Specific Warnings

| Phase topic | Likely pitfall | Mitigation / exit criterion |
|-------------|----------------|-----------------------------|
| Research lock and threat model | Implementing a detector before defining what counts as benign, malicious, ambiguous, and safe to collect | Approve a threat model, data-governance plan, terminology glossary, and no-live-harm safety boundary before implementation. |
| Dataset and feature-schema selection | Row-wise split, full-corpus preprocessing, public/live feature mismatch | Commit dataset hashes, schema contracts, and group/time/device split manifests; make preprocessing train-only and validate adapter quality. |
| Detector baselines | Choosing the model/threshold using final-test metrics | Freeze development procedure and validation-selected thresholds; provide the final test only after configuration freeze. |
| Consensus/risk fusion | Naming agreement as confidence; turning OUI into CVE certainty | Use `detector_consensus`/`reliability_proxy`; require calibration evidence for confidence language; retain vulnerability provenance and uncertainty. |
| Response control | Calling packet DROP VLAN isolation or omitting false-containment costs | Define exact action semantics and scope; test enforcement/rollback; evaluate action outcomes against frozen baselines. |
| Honeypot/deception | Adversarial or ambiguous decoy traffic enters benign retraining | Separate provenance-tagged honeypot evidence from normality data; make adaptation opt-in, reviewable, rollbackable, and independently evaluated. |
| Controlled live experiments | Traffic interception or attacks escape the lab | Use gateway/SPAN capture and an isolated researcher-owned testbed with egress controls, stop conditions, and a kill switch. |
| Reproducibility and reporting | Retrospective configuration edits or untraceable results | Store git revision, configs, seeds, manifests, raw outputs, derived metrics, and any protocol deviation; never imply unrun experiments. |

## Sources

- [MEDIUM] [Ross Anderson et al., *Dos and Don'ts of Machine Learning in Computer Security*](https://www.mlsec.org/docs/2022-sec.pdf) — security-ML-specific warnings on unrealistic data and test snooping.
- [MEDIUM] [AWS Prescriptive Guidance: splits and data leakage](https://docs.aws.amazon.com/prescriptive-guidance/latest/ml-operations-planning/splits-leakage.html) — validation versus final-test roles and leakage controls.
- [MEDIUM] [scikit-learn: probability calibration](https://scikit-learn.org/stable/modules/calibration.html) — calibrated probabilities, reliability diagrams, Brier/log loss.
- [MEDIUM] [NIST NVD: Common Platform Enumeration](https://nvd.nist.gov/products/cpe) and [CPE Match Criteria API](https://nvd.nist.gov/developers/products) — product/version/configuration-oriented vulnerability applicability.
- [MEDIUM] [IETF: Guidelines for Performing Safe Measurement on the Internet](https://www.ietf.org/archive/id/draft-irtf-pearg-safe-internet-measurement-07.html) and [RFC 6815: Network Test Environment](https://www.rfc-editor.org/rfc/rfc6815.html) — isolated testbeds, risk control, and experiment separation.
- [MEDIUM] [USENIX Security ethics guidelines](https://www.usenix.org/conference/usenixsecurity25/ethics-guidelines) — harm analysis and minimisation for live-system studies.
- [MEDIUM] [Ubuntu Security documentation: nftables](https://documentation.ubuntu.com/security/security-features/network/firewall/nftables/) — `drop` verdict semantics.
- [MEDIUM] [Methodology for Detection of Contaminated Training Datasets for ML-based NIDS](https://www.mdpi.com/1424-8220/24/2/479) — contamination as a NIDS training-data validity concern.
- [MEDIUM] [TRUSTLab IoT/edge IDS dataset paper](https://www.frontiersin.org/journals/computer-science/articles/10.3389/fcomp.2026.1803271/full) — feature-schema and label-quality limitations in public IoT IDS datasets.
