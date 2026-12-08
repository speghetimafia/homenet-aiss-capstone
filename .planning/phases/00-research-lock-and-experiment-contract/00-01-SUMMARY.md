---
phase: 00-research-lock-and-experiment-contract
plan: 01
subsystem: validation
tags: [node-test, commonjs, schema-validation, research-governance]
requires: []
provides:
  - Methodology-neutral Phase 0 identity, status, document, and terminology validation
  - Explicit rejection of engineering-completion and scientific-validation conflation
  - Focused area sampling strategy for later Phase 0 plans
affects: [00-02-literature, 00-03-experiment-contract, 00-04-evaluation, 00-05-safety-rq3, 00-06-approval-gates]
actuals:
  tokens: 10222
  tasks: 2
  commits: 4
tech-stack:
  added: [Node.js built-in node:test]
  patterns: [CommonJS pure validation helpers, line-level terminology diagnostics, non-empty evidence/gate document sections]
key-files:
  created: [fixtures/phase0/invalid/terminology-overclaim.md]
  modified: [schemas/phase0/research-contract.schema.json, scripts/validate-phase0-contract.cjs, scripts/validate-phase0-contract.test.cjs, .planning/phases/00-research-lock-and-experiment-contract/00-VALIDATION.md]
key-decisions:
  - "Validator success and engineering completion remain disjoint from research-gate approval, hypothesis support, scientific validation, publication evidence, and paper claim validation."
  - "Terminology lint is line-context-aware so explicit prohibitions and approved-exception caveats remain valid."
  - "Only the foundation area passes until later plans create their assigned artifacts; --all is intentionally deferred."
patterns-established:
  - "Use stable record IDs, explicit gate references, and independent status vocabularies in Phase 0 records."
  - "Run focused --area checks after each plan, then --all only once every area exists."
requirements-completed: [MF-05]
coverage:
  - id: D1
    description: "Phase 0 validation prevents engineering acceptance or shipping language from being treated as scientific approval."
    requirement: MF-05
    verification:
      - kind: unit
        ref: "scripts/validate-phase0-contract.test.cjs#rejects every locked terminology overclaim with a line-level diagnostic"
        status: pass
      - kind: integration
        ref: "node scripts/validate-phase0-contract.cjs --fixture fixtures/phase0/invalid/terminology-overclaim.md"
        status: pass
    human_judgment: false
  - id: D2
    description: "Research-gate, hypothesis, and methodology choices remain unresolved pending later human review."
    verification: []
    human_judgment: true
    rationale: "Automated validation can establish artifact completeness and prohibited terminology only; it cannot establish scientific sufficiency or research-gate approval."
duration: 16min
completed: 2026-08-14
status: complete
---

# Phase 00 Plan 01: Methodology-Neutral Contract Validator Summary

**A dependency-free CommonJS validator now enforces Phase 0 record identity, separate scientific statuses, focused document-area checks, and all locked terminology boundaries without selecting methodology.**

## Performance

- **Duration:** 16 min
- **Started:** 2026-08-14T07:38:31Z
- **Completed:** 2026-08-14T07:54:08Z
- **Tasks:** 2
- **Files modified:** 8

## Accomplishments

- Created a versioned NON-FINAL record contract with stable IDs, explicit cross-record references, unresolved methodology fields, and independent claim, contract, engineering, research-gate, and hypothesis statuses.
- Added document-area sampling, non-empty evidence/gate section checks, and a safe `--all` path for once the later plans create their scoped records.
- Rejected calibrated-confidence, false VLAN-isolation, OUI/CVE precision, malicious-to-benign-training, and engineering-to-research-validation overclaims with line-level diagnostics while permitting caveat language.

## Verification

- `node --test scripts/validate-phase0-contract.test.cjs` — pass (11 tests)
- `node scripts/validate-phase0-contract.cjs --self-test` — pass
- `node scripts/validate-phase0-contract.cjs --area foundation` — pass
- `node scripts/validate-phase0-contract.cjs --fixture fixtures/phase0/valid/non-final-contract.json` — pass
- `node scripts/validate-phase0-contract.cjs --fixture fixtures/phase0/invalid/status-conflation.json` — expected failure with research-gate and hypothesis field diagnostics
- `node scripts/validate-phase0-contract.cjs --fixture fixtures/phase0/invalid/terminology-overclaim.md` — expected failure with eight line diagnostics covering all locked overclaims
- `git diff --check` — pass

## Task Commits

1. **Task 1: Structured contract tracer** — `4997561` (test), `91dae47` (feat)
2. **Task 2: Expand validation to documents, terminology, areas, and the Phase 0 sampling strategy** — `0894c5e` (test), `c399a73` (feat)

## Files Created/Modified

- `schemas/phase0/research-contract.schema.json` — record/status vocabularies and focused area manifest.
- `fixtures/phase0/valid/non-final-contract.json` — cross-linked, unresolved NON-FINAL contract fixture.
- `fixtures/phase0/invalid/status-conflation.json` — invalid approval/hypothesis status fixture.
- `fixtures/phase0/invalid/terminology-overclaim.md` — invalid examples for every locked terminology boundary.
- `scripts/validate-phase0-contract.cjs` — pure structured, document, status, and terminology validators with guarded CLI.
- `scripts/validate-phase0-contract.test.cjs` — Node regression tests for valid, invalid, caveated, focused-area, and populated-all-area behavior.
- `.planning/phases/00-research-lock-and-experiment-contract/00-VALIDATION.md` — executable sampling commands, measured focused runtime, and no placeholder Wave 0 task map entries.

## Decisions Made

- Treated the status-separation and terminology restrictions as correctness boundaries: passing validation cannot approve scientific claims.
- Kept `artifact_status: NON-FINAL` and explicit unresolved scientific values; no additional exploratory-status field or final methodological selection was introduced.
- Required evidence and gate-reference sections to contain content when the future area document exists, while not requiring unrelated, not-yet-created areas.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Corrected missing Phase 00 labels on state decisions**
- **Found during:** Plan metadata update
- **Issue:** The initial state-update calls omitted the optional phase flag, producing `[Phase ?]` labels.
- **Fix:** Re-recorded the three decisions with `--phase 00` and removed the malformed duplicate entries.
- **Files modified:** `.planning/STATE.md`
- **Verification:** Confirmed all three resulting entries use `[Phase 00]`.

---

**Total deviations:** 1 auto-fixed (Rule 1 - metadata accuracy)
**Impact on plan:** No implementation or methodology change.

## Issues Encountered

None - Task 2's RED tests failed for the intended missing checks before the production implementation was completed.

## Known Stubs

None - the `null` methodology values in the NON-FINAL fixture intentionally represent unresolved scientific decisions and do not flow to a user interface.

## Next Phase Readiness

- Plans 00-02 through 00-06 can invoke their focused `--area` checks after creating the files assigned in the schema manifest.
- All research gates, final methodology selections, statistical choices, and the RQ3 disposition remain pending human and evidence review; this engineering completion does not pass them.

## Self-Check: PASSED

- Verified all eight plan artifacts and this Summary exist.
- Verified Task 1 and Task 2 commits `4997561`, `91dae47`, `0894c5e`, and `c399a73` exist.
- Verified Phase 00 state-decision labels and `git diff --check`.

---
*Phase: 00-research-lock-and-experiment-contract*
*Completed: 2026-08-14*
