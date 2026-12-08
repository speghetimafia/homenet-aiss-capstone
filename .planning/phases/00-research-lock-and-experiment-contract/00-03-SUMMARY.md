---
phase: 00-research-lock-and-experiment-contract
plan: 03
subsystem: experiment-contract
tags: [phase0, experiment-contract, datasets, splits, features, models, thresholds, response-policy]
requires: [00-01, 00-02]
provides:
  - Proposed dataset registry with retained/rejected source classifications and manifest/hash blockers
  - Proposed device/attack/label mapping, split/leakage, and public-to-live feature contracts
  - Proposed preprocessing, model, threshold, detector-reliability, and response-policy procedures
  - Pending experiment-contract readiness gate with artifact hashes, freeze criteria, and unresolved blockers
affects: [00-04-evaluation, 00-05-safety-rq3, 00-06-approval-gates, phase1-reproducibility]
actuals:
  tokens: 34637
  tasks: 3
  commits: 3
tech-stack:
  added: []
  patterns: [stable contract IDs, training-only preprocessing fit, validation-only selection, pending readiness gates]
key-files:
  created:
    - research/contracts/dataset-registry.json
    - research/contracts/mapping-contract.json
    - research/contracts/split-leakage-contract.json
    - research/contracts/feature-public-live-contract.json
    - research/contracts/model-threshold-policy-contract.json
    - research/gates/experiment-contract-readiness.json
  modified: []
key-decisions:
  - "DS-IOT23-V2, DS-NBAIOT-UCI-2018, DS-TONIOT-UNSW-2021, and DS-EDGEIIOTSET-2022 are retained with limitations; DS-UNSWNB15-2015 is rejected for the current RQs."
  - "Dataset identities, hashes/manifests, exact splits, label vocabularies, feature equivalence, and RQ3 held-out feasibility remain unresolved blockers."
  - "IF, AE, and IF+AE/ensemble remain proposed RQ1 comparator families, not novelty claims or final winners."
  - "RQ2 policy baselines P0-P3 are proposed with action semantics, context-signal caveats, cost/utility blockers, and validation-only selection."
  - "RQ3 adaptation design remains unresolved and routed to Plan 00-05; no adaptation mechanism is selected here."
patterns-established:
  - "Use artifact hashes in readiness gates so later approval can verify exactly which contract versions were reviewed."
  - "Separate attack-label ground truth from response-action utility; public malicious labels do not define a unique correct action."
  - "Treat detector agreement as a non-calibrated reliability proxy unless later evidence validates calibration."
requirements-completed: [EC-01, EC-02, EC-03, EC-04, EC-05, EC-06, EC-07, EC-08, EC-09]
coverage:
  - id: EC-D1
    description: "Dataset identities, roles, classifications, source/access notes, and manifest/hash unresolved blockers are recorded."
    verification:
      - kind: integration
        ref: "node scripts/validate-phase0-contract.cjs --area experiment"
        status: pass
    human_judgment: true
    rationale: "Automation validates record structure; human review is required to approve final dataset identity, role, license, and hash sufficiency."
  - id: EC-D2
    description: "Mapping, split/leakage, and feature/public-live contracts define explicit IDs, grouping, leakage controls, fit/selection permissions, and caveats."
    verification:
      - kind: integration
        ref: "Task 3 structural audit: model/split/feature refs resolve and final-test selection is prohibited"
        status: pass
    human_judgment: true
    rationale: "Automation checks consistency; human review is required before any split, label, feature schema, or public/live mapping becomes frozen methodology."
  - id: EC-D3
    description: "Preprocessing, model, threshold, reliability-proxy, and policy procedures are proposed with validation-only selection and unresolved scientific choices preserved."
    verification:
      - kind: integration
        ref: "node --test scripts/validate-phase0-contract.test.cjs"
        status: pass
      - kind: integration
        ref: "node scripts/validate-phase0-contract.cjs --self-test"
        status: pass
    human_judgment: true
    rationale: "Automation checks terminology and scope; human review is required to approve final candidate spaces, thresholds, policy cost semantics, and metric dependencies."
  - id: EC-D4
    description: "Experiment readiness gate remains pending with freeze criteria and blockers for unresolved dataset, split, feature, model, threshold, policy, and RQ3 decisions."
    verification:
      - kind: integration
        ref: "research/gates/experiment-contract-readiness.json#research_gate_status=pending"
        status: pass
    human_judgment: true
    rationale: "Only Plan 00-06 can approve the Phase 0 research gate."
completed: 2026-08-14
status: complete
---

# Phase 00 Plan 03: Experiment Contract Summary

Plan 00-03 produced the proposed experiment-contract records needed for scientific review without freezing final methodology or making any detector, policy, deception, or adaptation implementation research-ready.

## Accomplishments

- Created linked dataset, mapping, split/leakage, feature/public-live, and model/threshold/policy contracts with stable IDs and explicit cross-record references.
- Preserved all major unresolved blockers: dataset manifests/hashes, exact split assignments, source label vocabularies, public/live feature equivalence, preprocessing choices, model-selection objectives, threshold objectives, policy cost/action-utility semantics, and RQ3 adaptation feasibility.
- Defined validation-only model/threshold/policy selection procedures, training-only learned preprocessing fit, final-test prohibitions, detector-reliability terminology, action vocabulary semantics, and baseline fairness rules.

## Task Commits

1. **Task 1: Data-to-selection tracer** - `fd523a4` (`docs(00-03): add experiment contract tracer`)
2. **Task 2: Dataset, mapping, split/leakage, feature, and readiness contracts** - `3a5b966` (`docs(00-03): complete experiment data contracts`)
3. **Task 3: Model, preprocessing, threshold, reliability, and policy procedures** - `f29ddfa` (`docs(00-03): complete model policy procedures`)

## Files Created/Modified

- `research/contracts/dataset-registry.json` - Proposed retained/rejected dataset identities, roles, source/access notes, hash/manifest status, and unresolved blockers.
- `research/contracts/mapping-contract.json` - Proposed device, device-class, attack-family, attack-variant, label, unknown/ambiguous, and exclusion mappings.
- `research/contracts/split-leakage-contract.json` - Proposed split roles, grouping constraints, leakage register, final-test permissions, and contamination policy.
- `research/contracts/feature-public-live-contract.json` - Proposed feature schemas, source availability, public-to-live caveats, and later validation gates.
- `research/contracts/model-threshold-policy-contract.json` - Proposed preprocessing, seed/determinism, model candidate, model-selection, threshold, reliability-proxy, response-policy, action, cost, and fairness contracts.
- `research/gates/experiment-contract-readiness.json` - Pending readiness gate with artifact hashes, freeze criteria, unresolved blockers, human decisions, and downstream unlock boundaries.

## Verification

- `node scripts/validate-phase0-contract.cjs --area experiment` - pass
- `node --test scripts/validate-phase0-contract.test.cjs` - pass, 11 tests
- `node scripts/validate-phase0-contract.cjs --self-test` - pass
- Task 3 structural audit - pass for model/split/feature refs, training-only preprocessing fit, final-test prohibitions, threshold fail-safe behavior, locked terminology, no numeric policy costs, unresolved RQ3, no frozen contract statuses, and pending readiness gate.
- `git diff --check` - pass

## Gate Semantics

`research/gates/experiment-contract-readiness.json` remains `research_gate_status: pending` and `readiness_status: pending`. Plan 00-03 engineering completion means the proposed contract is ready for human verification and later Plan 00-04/00-05/00-06 use; it does not lock EC-01 through EC-09 as final scientific methodology.

## Next Plan Readiness

Plan 00-04 may use these proposed contracts after human verification to author the evaluation, metrics, statistics, ablation, and publication-grade evidence-ledger protocol. Plan 00-04 must not begin automatically from this closeout.

---
*Phase: 00-research-lock-and-experiment-contract*
*Completed: 2026-08-14*
