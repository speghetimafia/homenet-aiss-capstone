# M0–M4 defect and repair log

## Runtime shutdown race

**Class:** `IMPLEMENTATION_DEFECT`
**Cause:** shutdown used an unbounded queue sentinel insertion and concurrent
callers were rejected while a first caller finalized.
**Repair:** deadline-bounded sentinel insertion/join, shared completion event,
failure propagation, idempotent concurrent stop, explicit `FAILED` state.
**Regression:** concurrent stop, queue backpressure and worker failure/recovery
tests in `tests/test_operational_v1.py`.

## Restart action duplication

**Class:** `INTEGRATION_GAP`
**Cause:** `ClosedLoopController` cached action receipts only in memory; a new
controller could re-submit the same action ID to an injected executor.
**Repair:** `LifecycleLedger.action_receipt()` reconstructs the sealed receipt;
`ClosedLoopController.dispatch()` consults it before execution.
**Regression:** `test_duplicate_action_after_controller_restart_is_idempotent`.

## Historical frozen inputs

**Class:** `MISSING_EVIDENCE` / `SCIENTIFIC_GATE`
**Cause:** 33 tests require unavailable or integrity-invalid governed ARM64,
RQ1, RQ2, RQ4 and frozen IF/AE artifacts/workloads.
**Disposition:** preserved as failures; no regeneration or substitution.

## Privileged live integration

**Class:** `UNAUTHORIZED_OPERATION` / `MISSING_EVIDENCE`
**Disposition:** prior Stage-A/B/C scoped evidence remains valid, but no new
detector-triggered action-specific authorization or fresh live trace was
created for this closeout. Detector effectiveness, genuine autonomous
containment and controller-death recovery remain unvalidated.

## Scientific adaptation

**Class:** `SCIENTIFIC_GATE`
**Disposition:** M3 governance remains `DEFERRED`; UNKNOWN deception evidence
cannot promote an adaptation candidate; RQ3 was not run or claimed.
