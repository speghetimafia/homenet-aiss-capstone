---
phase: 00-research-lock-and-experiment-contract
plan: 05
subsystem: safety-rq3-readiness
tags: [phase0, safety, terminology, rq3, deception, adaptation, evidence-gate]
requires: [00-02, 00-03]
provides:
  - Isolated-testbed safety and validity contract
  - Locked terminology glossary for consensus, action, OUI/vulnerability, data-zone, and engineering-status overclaims
  - Conditional adaptation barrier and provenance contract
  - Evidence-based proposed RQ3 deferral for Plan 00-06 human approval
  - Pending safety/RQ3 readiness gate with artifact hashes
affects: [00-06-approval-gates, phase4-safe-actuation, phase5-deception-adaptation, phase6-reporting]
actuals:
  tokens: multi-session
  tasks: 3
  commits: 3
tech-stack:
  added: []
  patterns: [isolated-testbed safety gate, context-aware terminology control, confirmed-malicious provenance barrier, proposed RQ3 deferral]
key-files:
  created:
    - research/safety/safety-validity-contract.md
    - research/safety/terminology-glossary.json
    - research/adaptation/adaptation-contract.json
    - research/adaptation/rq3-disposition.json
    - research/gates/safety-rq3-readiness.json
  modified: []
key-decisions:
  - "Passive gateway/bridge and managed-switch SPAN/mirror remain the preferred scientific capture topology classes; ARP-spoofing or active-capture exceptions require separate approval."
  - "MONITOR, RATE_LIMIT, BLOCK/CONTAIN, and REDIRECT are policy/action semantics, not live enforcement implementations."
  - "Detector agreement remains detector consensus/model agreement/reliability proxy unless calibration is experimentally validated."
  - "Confirmed-malicious or deception-derived evidence remains separate from trusted-benign normality training unless a separately approved exception experiment authorizes otherwise."
  - "RQ3 is proposed for deferral because the narrow literature residue does not currently have a leakage-safe held-out adaptation target, selected adaptation component, or capstone-feasible reproducible experiment chain."
  - "Safety approval, RQ3 gate approval, hypothesis support, implementation readiness, and publication evidence remain separate pending decisions."
patterns-established:
  - "Hash safety, terminology, adaptation, and RQ3 disposition artifacts into a pending readiness gate before final human approval."
  - "Represent RQ3 survival/defer as an explicit proposal field, not as a research-gate outcome."
  - "Keep deception providers replaceable behind an evidence interface; Cowrie is not locked as a scientific contribution."
requirements-completed: [SV-01, SV-02, SV-03, SV-04, SV-05, SV-06, SV-07, MF-05]
coverage:
  - id: SV-D1
    description: "Safety contract defines assets, threat model, isolated topology classes, permitted/prohibited testing, action semantics, controls, evidence handling, and approval authority."
    verification:
      - kind: integration
        ref: "node scripts/validate-phase0-contract.cjs --area safety"
        status: pass
    human_judgment: true
    rationale: "Automation validates structure and terminology; human review must approve safety boundaries and exact runtime values."
  - id: SV-D2
    description: "Terminology glossary and validator reject unsupported calibrated-confidence, VLAN-isolation/quarantine, exact OUI/CVE attribution, malicious-as-benign training, and engineering-as-research overclaims."
    verification:
      - kind: unit
        ref: "node --test scripts/validate-phase0-contract.test.cjs"
        status: pass
    human_judgment: true
    rationale: "Human review must confirm scientific wording remains appropriate for the final Phase 0 gate."
  - id: SV-D3
    description: "Adaptation contract keeps confirmed-malicious provenance, held-out barriers, trusted-benign separation, and replaceable deception interface inactive under proposed RQ3 deferral."
    verification:
      - kind: integration
        ref: "Task 3 custom RQ3 audit"
        status: pass
    human_judgment: true
    rationale: "The proposed RQ3 disposition requires Plan 00-06 human approval."
  - id: MF-D1
    description: "GSD engineering completion remains separated from safety-gate approval, research-gate approval, hypothesis support, scientific validation, and publication evidence."
    verification:
      - kind: integration
        ref: "node scripts/validate-phase0-contract.cjs --self-test"
        status: pass
    human_judgment: true
    rationale: "Final gate authority remains human and cannot be inferred from validator success."
completed: 2026-08-14
status: complete
---

# Phase 00 Plan 05: Safety And RQ3 Readiness Summary

Plan 00-05 produced the proposed isolated-testbed safety boundary and an evidence-based RQ3 deferral proposal for final Phase 0 review. It did not approve safety, approve RQ3, run experiments, implement deception/adaptation, support H3, or validate any paper claim.

## Accomplishments

- Created the safety and validity contract covering testbed boundaries, passive capture preference, threat model, permitted/prohibited testing, action semantics, rollback/verification obligations, evidence handling, and approval authority.
- Added terminology controls for detector consensus, network action semantics, OUI/vulnerability limits, trusted-benign/adversarial data separation, and engineering-versus-research status separation.
- Created the adaptation contract with confirmed-malicious provenance tracer, held-out barrier, data-zone separation, replaceable deception evidence interface, and inactive/deferred proposed status.
- Created the RQ3 disposition record proposing `deferred` for Plan 00-06 review because literature, leakage-safe held-out design, reproducibility, and scope evidence do not support research-ready RQ3 implementation in the current Phase 0 contract.
- Updated `research/gates/safety-rq3-readiness.json` with Task 3 artifact hashes, D-27 predicate outcomes, unresolved blockers, and Plan 00-06 approval requirements.

## Task Commits

1. **Task 1: Passive capture/action/RQ3 barrier tracer** - `d557fb9` (`docs(00-05): add safety rq3 tracer`)
2. **Task 2: Safety topology, terminology, and controls** - `35eec67` (`docs(00-05): complete safety terminology controls`)
3. **Task 3: RQ3 survival/defer proposal** - `030c156` (`docs(00-05): propose rq3 deferral`)

## Files Created/Modified

- `research/safety/safety-validity-contract.md` - Reviewer-facing safety, topology, action-semantics, testbed, evidence-handling, and approval contract.
- `research/safety/terminology-glossary.json` - Structured terminology rules, allowed phrasing, caveats, prohibited overclaims, and replacement wording.
- `research/adaptation/adaptation-contract.json` - Inactive proposed adaptation contract with data-zone separation, confirmed-malicious tracer, held-out barrier, and deferral requirements.
- `research/adaptation/rq3-disposition.json` - Evidence-based proposed RQ3 deferral with D-27 predicate outcomes and downstream effects.
- `research/gates/safety-rq3-readiness.json` - Pending safety/RQ3 readiness gate with hashes, blockers, freeze criteria, and Plan 00-06 requirements.

## Verification

- `node scripts/validate-phase0-contract.cjs --area safety` - pass
- `node --test scripts/validate-phase0-contract.test.cjs` - pass, 11 tests
- `node scripts/validate-phase0-contract.cjs --self-test` - pass
- Task 3 custom RQ3 audit - pass for exact deferred proposal, provisional RQ3, H3 `not_evaluated`, pending gates, inactive adaptation contract, no selected adaptation component, held-out blocker, trusted-benign separation, replaceable Cowrie status, Plan 00-06 approval requirement, no implementation unlock, and no broad novelty claim.
- `git diff --check` - pass

## Gate Semantics

`research/gates/safety-rq3-readiness.json` remains `safety_gate_status: pending`, `rq3_gate_status: pending`, `research_gate_status: pending`, and `hypothesis_outcome: not_evaluated`. Plan 00-05 completion means the proposed safety/RQ3 contract passed engineering validation for review. It does not approve Phase 0, approve RQ3, validate H3, authorize live action, or create publication evidence.

## Next Plan Readiness

Plan 00-06 may review the complete Phase 0 package after human verification. It must approve, reject, or revise the proposed RQ3 deferral and safety gate separately. Plan 00-06 has not been started.

---
*Phase: 00-research-lock-and-experiment-contract*
*Completed: 2026-08-14*
