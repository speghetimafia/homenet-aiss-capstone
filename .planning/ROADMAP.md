> **Current milestone checkpoint, 2026-12-05:** PR #23 merged M6 at `905657a69059aff585d85bb278e755f738d25139`; PR #24 then merged the repository audit/control refresh. Current `main` includes PR #24 and follow-up documentation-consistency commits; fetch live HEAD before work. M0–M5 engineering is scoped-closed with M5-L3 inconclusive; M6 is `PASS_WITH_DOCUMENTED_LIMITATIONS` within the rootless/read-only scope. The current project state is in [Current Control Status](../docs/capstone/CURRENT_CONTROL_STATUS_20261205.md) and [Repository Audit](../docs/capstone/REPOSITORY_AUDIT_20261205.md). Research gates are unchanged.

> **HISTORICAL SCOPE AMENDMENT — 2026-11-29 (laptop-only capstone).** The original phase descriptions below are retained as historical planning context. Physical Jetson Nano deployment and benchmarking are not active acceptance requirements. The controlling target is the Linux x86_64 laptop; see [Laptop-only controlled testbed roadmap](../docs/capstone/LAPTOP_ONLY_CONTROLLED_TESTBED_ROADMAP.md) and [Hardware scope change](../docs/capstone/HARDWARE_SCOPE_CHANGE_2026-11-29.md). Later M0–M6 delivery and current gates are summarized above and in Current Control Status.

---

# Roadmap: HomeNet-AiSS

> **CURRENT DELIVERY STATUS (2026-12-05):** M0–M5 scoped engineering closure and M6 dashboard release are complete and merged. The source-level audit verified 619 collected / 580 passed / 38 governed frozen-input failures / 1 skipped and repaired only stale browser-test selectors and OpenAPI snapshots. Remaining work is report/evidence packaging and panel-demo preparation, while research gates remain unchanged. See [Source-Level Audit](../docs/capstone/SOURCE_LEVEL_AUDIT_20261205.md) and [Remaining Vision Roadmap](../docs/capstone/HOMENET_AISS_REMAINING_VISION_ROADMAP.md). Historical phase descriptions below are preserved for provenance, not as current implementation tasks.

**HISTORICAL CODEX BATCH PLAN:** M0 → [M1+M2] → [M3+M4] → [M5+M6] has been executed. Each milestone retains its own acceptance gate. Any new work must start from current `main`, inspect existing state, and avoid reopening frozen research or privileged gates.

**CURRENT CONTROL INDEX:** [docs/capstone/CONTROL_REPO_INDEX.md](../docs/capstone/CONTROL_REPO_INDEX.md). Historical Phase 0–6 statuses and Jetson wording below are preserved as originally documented, not new assignments. M0–M6 engineering is shipped within scoped acceptance; open research and live-operational gates remain explicit.

## Overview

HomeNet-AiSS moves from a hard research lock to traceable foundations, offline policy evaluation, bounded laptop observation, separately authorized action-layer qualification, deception/adaptation barriers, systems evaluation and final reporting. An engineering increment can ship only after its acceptance criteria pass; that status never implies a research gate passed, a hypothesis was supported, or a capstone claim was validated.

## Phases

**Phase Numbering:**

- Integer phases (0, 1, 2): Planned milestone work.
- Decimal phases (for example, 2.1): Urgent inserted work.

- [ ] **Phase 0: Research Lock and Experiment Contract** - Establish the defensible research, safety, data, evaluation, and gate contracts that control all later implementation.
- [ ] **Phase 1: Reproducibility Foundations and Versioned Contracts** - Make every engineering and experiment artifact traceable, validated, and independently reproducible.
- [ ] **Phase 2: Observation and Data-Quality Vertical Slice** - Produce the locked flow schema from replay and approved passive capture with measurable data quality.
- [ ] **Phase 3: Frozen Baseline Decision and Evaluation Harness** - Compare the locked offline detector and response-policy baselines on matched, traceable evaluation episodes.
- [ ] **Phase 4: Safe Controlled Actuation and Re-evaluation** - Apply and reverse approved actions only inside an isolated testbed while recording their outcomes.
- [ ] **Phase 5: Deception, Optional Models, and Controlled Adaptation** - Test separately approved deception, AE, and adaptation variants without contaminating baseline evidence.
- [ ] **Phase 6: Edge Validation, Reproduction, and Reporting** - Reproduce evidence cleanly and establish end-to-end Jetson Nano feasibility and claim boundaries.

## Phase Details

### Phase 0: Research Lock and Experiment Contract

**Goal**: Establish a defensible, approved experiment contract that makes later detector, policy, actuation, deception, and adaptation work research-ready only when their relevant gates are satisfied.
**Depends on**: Nothing (first phase; hard gate)
**Requirements**: RP-01, RP-02, RP-03, RP-04, EC-01, EC-02, EC-03, EC-04, EC-05, EC-06, EC-07, EC-08, EC-09, EM-01, EM-02, EM-03, EM-04, EM-05, EM-06, SV-01, SV-02, SV-03, SV-04, SV-05, SV-06, SV-07, MF-05
**Success Criteria** (what must be TRUE):

  1. A reviewer can inspect a current literature/nearest-work matrix and research-position dossier that distinguishes provisional candidate claims from the defensible research gap, RQs, hypotheses, and contribution statement.
  2. A reviewer can reproduce the approved data contract: exact dataset sources/versions and available hashes, device and attack mappings, canonical versioned feature schema, public-to-live mapping caveats, train/validation/test and held-out-variant splits, and leakage controls.
  3. An experimenter can follow a locked evaluation protocol that defines training-only preprocessing and threshold selection, detector and policy comparison baselines, metrics, aggregation/statistical treatment, and the IF vs AE vs IF+AE candidate comparison without using the final test set for selection.
  4. A safety reviewer can determine the permitted isolated-testbed topology and action semantics, including passive capture preference, BLOCK/CONTAIN terminology, heuristic-risk limits, detector-consensus terminology, and trusted-benign learning boundaries.
  5. If RQ3 survives, an approved adaptation contract states the adaptation hypothesis, confirmed-malicious/deception-evidence provenance, held-out-variant protocol, and leakage protections; otherwise deception/adaptation is explicitly deferred. Engineering Ship status is explicitly separate from research-gate and hypothesis outcomes.

**Plans**: 5/6 plans executed

Plans:
**Wave 1**

- [x] 00-01-PLAN.md — Establish the Phase 0 identity/status schema, focused validator, fixtures, and sampling strategy.

**Wave 2** *(blocked on Wave 1 completion)*

- [x] 00-02-PLAN.md — Build the bounded literature matrix, nearest-work dossier, and provisional research-position lock evidence.

**Wave 3** *(blocked on Wave 2 completion)*

- [x] 00-03-PLAN.md — Author the proposed data, mapping, split/leakage, feature, model, threshold, and policy contracts.

**Wave 4** *(blocked on Wave 3 completion)*

- [x] 00-04-PLAN.md — Lock the evaluation/statistics/ablation protocol and publication-grade evidence ledger contract.
- [x] 00-05-PLAN.md — Define isolated-testbed safety/terminology boundaries and the evidence-based RQ3 survival/defer proposal.

**Wave 5** *(blocked on Wave 4 completion)*

- [ ] 00-06-PLAN.md — Reconcile source coverage and execute the hash-frozen Phase 0 approval gate.

### Phase 1: Reproducibility Foundations and Versioned Contracts

**Goal**: Give researchers a validated evidence chain and neutral project foundation that records exactly how every approved experiment was run.
**Depends on**: Phase 0
**Requirements**: RE-01, RE-02, RE-03, RE-04, RE-05, MF-01, MF-02, MF-03
**Success Criteria** (what must be TRUE):

  1. An experimenter can create a run whose ID, Git state, config, dataset identity, seed, environment, hardware/OS, command, split, artifact references, and status are captured in a validated manifest.
  2. A reviewer can locate immutable raw evidence separately from derived figures, tables, and summaries, including failure records that have not been overwritten or deleted.
  3. A developer can validate versioned dataset, feature, split, manifest, model-artifact, result, and action-receipt contracts before an experiment consumes them.
  4. A contributor can set up the pinned local or Jetson-oriented environment and use a repository layout that keeps research documents, configs, source, tests, artifacts, raw outputs, and derived outputs distinct.

**Plans**: TBD

### Phase 2: Observation and Data-Quality Vertical Slice

**Goal**: Let researchers obtain the locked feature schema from approved replay and passive capture paths while seeing whether the evidence is fit for later experiments.
**Depends on**: Phase 1
**Requirements**: MF-04, GI-01
**Success Criteria** (what must be TRUE):

  1. An experimenter can safely replay representative fixtures through flow construction and validate schema and evaluation-tool behavior before a live experiment.
  2. An operator can use the approved passive gateway/bridge or SPAN/mirror path to produce canonical flow records without treating live and public traffic as inherently equivalent.
  3. A researcher can inspect capture loss, flow timeout, missingness, feature coverage, mapping/drift, and split/leakage diagnostics for each observation run.
  4. Detector implementation remains blocked until the Phase 0 feature-schema, capture-topology, data-mapping, and data-quality gates are demonstrably satisfied.

**Plans**: TBD

### Phase 3: Frozen Baseline Decision and Evaluation Harness

**Goal**: Let researchers compare a frozen, traceable offline detector and response-policy suite on equal evaluation episodes before any live containment is attempted.
**Depends on**: Phase 2
**Requirements**: GI-02, GI-03
**Success Criteria** (what must be TRUE):

  1. A researcher can run the approved RQ1 detector comparison—Isolation Forest, autoencoder, and IF+AE—under the Phase 0 frozen comparison protocol, unless the literature review has defensibly revised it.
  2. A researcher can compare anomaly-threshold, contextual-risk, and detector-consensus-aware response policies on matched episodes using training/validation-only transforms and threshold selection.
  3. A reviewer can inspect per-episode predictions, proposals, action-cost semantics, detector-consensus/reliability-proxy evidence, and outcome metrics without any claim that agreement is calibrated confidence.
  4. A researcher can regenerate detection, policy-burden, containment-effectiveness, resource, uncertainty/statistical, and ablation results from the recorded evaluation evidence before enabling live action.

**Plans**: TBD

### Phase 4: Safe Controlled Actuation and Re-evaluation

**Goal**: Let an approved isolated testbed apply, verify, expire, and roll back network actions while making their service and containment outcomes auditable.
**Depends on**: Phase 3
**Requirements**: GI-04
**Success Criteria** (what must be TRUE):

  1. An operator can submit only validated MONITOR, RATE_LIMIT, or BLOCK/CONTAIN action proposals to a narrowly privileged, isolated-testbed actuator; unsupported or unsafe actions are rejected.
  2. Each applied action has an ownership tag, TTL, verification probe, receipt, and deterministic expiry or rollback that restores the approved testbed state.
  3. A researcher can observe containment latency, reachability/service impact, recovery, failed application, and post-action outcome evidence for each action episode.
  4. Live network-control remains unavailable until safe-actuation contracts, accurate terminology, rollback, verification probes, and isolated-testbed approval have passed their gates.

**Plans**: TBD

### Phase 5: Deception, Optional Models, and Controlled Adaptation

**Goal**: Let researchers test separately approved deception, autoencoder, and adaptation variants as provenance-safe ablations rather than as unvalidated baseline behavior.
**Depends on**: Phase 4
**Requirements**: GI-05, GI-06
**Success Criteria** (what must be TRUE):

  1. If RQ3 passed Phase 0, a researcher can run the approved deception/adaptation hypothesis against held-out variants using only confirmed-malicious, provenance-tagged evidence and the locked leakage protections.
  2. A reviewer can compare frozen and adapted runs, including the optional AE/IF+AE variants, as distinct ablations with rollbackable model artifacts and resource evidence.
  3. Trusted-benign normality training remains separate from honeypot or other adversarial observations unless the approved experiment explicitly authorizes and records an exception.
  4. Any Cowrie or replacement deception component can be changed behind a locked evidence/architecture contract; no particular honeypot is treated as scientifically required before that decision.

**Plans**: TBD

### Phase 6: Edge Validation, Reproduction, and Reporting

**Goal**: Give reviewers reproducible end-to-end Jetson Nano evidence and a capstone claim package whose scope matches the observed results.
**Depends on**: Phase 5
**Requirements**: RE-06
**Success Criteria** (what must be TRUE):

  1. A reviewer can regenerate at least one representative table or figure from preserved raw outputs in a clean, documented environment.
  2. A researcher can inspect an end-to-end Jetson Nano replay or isolated-live-testbed profile covering latency, throughput, CPU, RAM, queue depth, loss, and storage behavior where applicable.
  3. A reader can trace each capstone conclusion to its evidence artifacts, experiment contract, and limitations, including public-to-live mapping and cross-domain boundaries.
  4. Engineering Ship records show only acceptance-criteria completion; research-gate decisions and hypothesis support remain separately evidenced in the final report.

**Plans**: TBD

## Progress

**Execution Order:**
Phase 0 is a hard gate. Execute in numeric order: 0 → 1 → 2 → 3 → 4 → 5 → 6.

| Phase | Plans Complete | Status | Completed |
|-------|----------------|--------|-----------|
| 0. Research Lock and Experiment Contract | 6/6 | Complete | 2026-08-15 |
| 1. Reproducibility Foundations and Versioned Contracts | Complete | Complete | 2026-08-16 |
| 2. Observation and Data-Quality Vertical Slice | Complete | Complete | 2026-08-16 |
| 3. Frozen Baseline Decision and Evaluation Harness | Complete | Complete (RQ1 & RQ2 Closed) | 2026-08-18 |
| 4. Safe Controlled Actuation and Re-evaluation | 0/TBD | Deferred (Live network testbed) | - |
| 5. Deception, Optional Models, and Controlled Adaptation | 0/TBD | Deferred (RQ3 adaptation) | 2026-08-15 |
| 6. Edge Validation, Reproduction, and Reporting | Complete | ARM64 Portability Complete / Jetson HW Deferred | 2026-08-17 |
| RQ4. Isolated Systems Operating Envelope Extension | Contract Frozen | Pilot Validated / Contract Frozen (Amend 001) | 2026-08-18 |

---
*Roadmap updated: 2026-08-18*
