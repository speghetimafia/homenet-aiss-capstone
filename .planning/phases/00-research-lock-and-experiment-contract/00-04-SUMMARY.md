---
phase: 00-research-lock-and-experiment-contract
plan: 04
subsystem: evaluation-and-reproducibility-protocol
tags: [phase0, evaluation, metrics, statistics, ablation, evidence-ledger, reproducibility]
requires: [00-03]
provides:
  - Proposed detection, response-policy, and system/resource metric dictionary
  - Pre-result statistical decision protocol with unresolved exact methods preserved
  - Candidate ablation matrix for detector, policy, deception/adaptation, and resource factors
  - Publication-grade evidence-ledger and raw/derived protocol
  - Pending evaluation-readiness gate with artifact hashes and unresolved blockers
affects: [00-05-safety-rq3, 00-06-approval-gates, phase1-reproducibility, phase3-evaluation-harness]
actuals:
  tokens: multi-session
  tasks: 3
  commits: 3
tech-stack:
  added: []
  patterns: [stable metric IDs, matched evidence pairing, pre-result statistics, append-only raw evidence, regenerable derived artifacts]
key-files:
  created:
    - research/evaluation/metric-dictionary.json
    - research/evaluation/evaluation-protocol.md
    - research/evaluation/ablation-matrix.json
    - research/reproducibility/evidence-ledger-contract.json
    - research/reproducibility/raw-derived-protocol.md
    - research/gates/evaluation-readiness.json
  modified: []
key-decisions:
  - "Metrics cover detector, response-policy, and system/resource families without introducing an unjustified accuracy metric."
  - "Policy comparisons use matched underlying evaluation evidence via PAIR-RQ2-POLICY-MATCHED-001, not merely the same dataset."
  - "Statistical procedure remains pre-result, assumption-driven, and not frozen to one universal test."
  - "Experiment IDs retain HN-AISS-<PHASE>-<YYYYMMDD>-<NNN>; attempts use immutable <experiment_id>-A<NNN> identities."
  - "Raw measurement, derived metric, interpretation, and paper claim layers remain separate."
  - "Evaluation readiness remains pending; no experiment ran, no result value exists, and no hypothesis or research gate is approved."
patterns-established:
  - "Hash evaluation and reproducibility protocol artifacts into readiness gates before human approval."
  - "Preserve failed, invalid, contaminated, aborted, negative, and null evidence rather than deleting or overwriting it."
  - "Record dirty-tree evidence through captured status, diff/patch artifact, hash, rationale, timestamp, and relation to later commit state."
requirements-completed: [EM-01, EM-02, EM-03, EM-04, EM-05, EM-06, MF-05]
coverage:
  - id: EM-D1
    description: "Detection, response-policy, and system/resource metrics specify units, applicability, aggregation, pairing, undefined behavior, precision, and evidence inputs."
    verification:
      - kind: integration
        ref: "node scripts/validate-phase0-contract.cjs --area evaluation"
        status: pass
    human_judgment: true
    rationale: "Automation validates shape and terminology; human review must approve final primary metrics and comparison families."
  - id: EM-D2
    description: "Statistical protocol is pre-result and assumption-driven with intervals, effects, missing/failed handling, and multiplicity considerations."
    verification:
      - kind: integration
        ref: "node --test scripts/validate-phase0-contract.test.cjs"
        status: pass
    human_judgment: true
    rationale: "Exact CI level, interval method, statistical branches, and multiplicity correction remain unresolved."
  - id: EM-D3
    description: "Ablation matrix keeps IF, AE, IF+AE, anomaly threshold, contextual-risk, detector-consensus/model-agreement policy, deception, adaptation, and resource factors distinguishable."
    verification:
      - kind: integration
        ref: "Task 2 structural audit"
        status: pass
    human_judgment: true
    rationale: "Candidate ablations do not declare winners, RQ3 survival, or final methodology."
  - id: EM-D4
    description: "Evidence ledger and raw/derived protocol cover D-18 through D-25 publication-grade traceability requirements."
    verification:
      - kind: integration
        ref: "Task 3 coverage audit"
        status: pass
    human_judgment: true
    rationale: "Contract completeness does not create experiment evidence or approve publication claims."
completed: 2026-08-14
status: complete
---

# Phase 00 Plan 04: Evaluation Protocol Summary

Plan 00-04 produced the proposed evaluation, statistics, ablation, and reproducibility-evidence protocol needed for final Phase 0 review. The work remains methodology-neutral: no experiment was run, no result values were created, and no research gate or hypothesis was approved.

## Accomplishments

- Created a stable metric dictionary covering confusion counts, precision/PPV, recall/TPR, FPR, F1, PR-AUC, ROC-AUC, response-policy burden/effectiveness/latency metrics, and system/resource metrics including Jetson feasibility fields.
- Authored a pre-result evaluation/statistics protocol that preserves assumption-driven test selection, confidence intervals, effect sizes, failed/missing-run treatment, and multiplicity handling without choosing final methods prematurely.
- Created a candidate ablation matrix for detector family, policy levels, contextual signals, deception/adaptation factors, and resource load factors.
- Completed the publication-grade evidence-ledger and raw/derived protocol for D-18 through D-25, including immutable attempts, failure preservation, dirty-tree capture, config/dataset/model provenance, regeneration, and manuscript traceability.
- Updated `research/gates/evaluation-readiness.json` with artifact hashes while keeping `readiness_status: pending`, `research_gate_status: pending`, and `hypothesis_outcome: not_evaluated`.

## Task Commits

1. **Task 1: Matched evaluation evidence tracer** - `ffa15d4` (`docs(00-04): add evaluation evidence tracer`)
2. **Task 2: Metrics, statistics, and ablation matrix** - `3fe0616` (`docs(00-04): complete evaluation metrics protocol`)
3. **Task 3: Evidence ledger and raw/derived protocol** - `ca225e1` (`docs(00-04): complete evidence ledger protocol`)

## Files Created/Modified

- `research/evaluation/metric-dictionary.json` - Proposed metric records, families, formulas, units, applicability, aggregation, pairing, undefined behavior, precision, and evidence inputs.
- `research/evaluation/evaluation-protocol.md` - Proposed evaluation-unit, freeze, paired-comparison, statistical, final-test, failure, and reporting protocol.
- `research/evaluation/ablation-matrix.json` - Candidate detector, policy, context, RQ3, and resource ablation factors and interpretation limits.
- `research/reproducibility/evidence-ledger-contract.json` - Publication-grade experiment/attempt identity, required D-18 fields, status dimensions, preservation, provenance, and traceability contract.
- `research/reproducibility/raw-derived-protocol.md` - Reviewer-facing raw/derived, failure, rerun, dirty-tree, provenance, regeneration, and manuscript trace protocol.
- `research/gates/evaluation-readiness.json` - Pending gate with protocol hashes, freeze criteria, blockers, and downstream unlock boundaries.

## Verification

- `node scripts/validate-phase0-contract.cjs --area evaluation` - pass
- `node -e "const e=require('./research/reproducibility/evidence-ledger-contract.json'); if(!e.experiment_id_pattern||!e.required_fields||!e.status_dimensions) process.exit(1)"` - pass
- `node --test scripts/validate-phase0-contract.test.cjs` - pass, 11 tests
- `node scripts/validate-phase0-contract.cjs --self-test` - pass
- Task 3 coverage audit - pass for experiment ID grammar, immutable attempt identity, rerun preservation, D-18 fields, dirty-state capture, config/dataset/model provenance, raw/derived separation, failed/invalid/contaminated preservation, exclusion rationale, independent status dimensions, manuscript traceability, pending gate status, and no result values.
- `git diff --check` - pass

## Gate Semantics

`research/gates/evaluation-readiness.json` remains `readiness_status: pending`, `research_gate_status: pending`, and `hypothesis_outcome: not_evaluated`. Plan 00-04 completion means the proposed evaluation and reproducibility contract passed engineering validation for review. It does not freeze methodology, approve Phase 0, support a hypothesis, or validate a paper claim.

## Next Plan Readiness

Plan 00-05 may proceed after human verification to define isolated-testbed safety/terminology boundaries and the evidence-based RQ3 survival/defer proposal. Plan 00-05 must not begin automatically from this closeout.

---
*Phase: 00-research-lock-and-experiment-contract*
*Completed: 2026-08-14*
