# Recovery repair log

## Discuss

The repository was inspected from a clean worktree based on the existing
implementation commit. The original checkout remained on its dirty branch with
all 16 manuscript edits untouched. Existing code already provided the governed
offline path: fixture loading, canonical 115-feature validation, manifest-pinned
IF/AE loading, policy evaluation, SQLite persistence, failure records, stage
history, FastAPI, and the static console.

The actual blocker was operational rather than a missing detector: there was no
single bounded command that performed artifact preflight, started the local
service, exercised the real decision path, exposed health, and stopped only its
own process. The current research gates explicitly prohibit connecting live
packets, experimental detectors, or S8 actions.

## Plan and execution

1. Create a separate branch/worktree and recover only hash-verified Danmini
   seed-42 artifacts using the existing non-overwriting helper.
2. Add one safe launcher with a strict offline-mode allowlist and a bounded
   readiness loop.
3. Exercise the existing API with row-0 fixture data; do not add a parallel
   inference implementation.
4. Add rootless lifecycle tests and operator-facing inventory/runbook/report
   documents.
5. Run focused regressions, then the full suite to expose unrelated missing
   research artifacts without weakening their contracts.

## Verification outcome

The focused runtime/API suite passed 82 tests. The baseline full repository
suite at `d0e2ab9` ran 362 tests: 329 passed and 33 failed. The final exact
commit run collected 364 tests: 331 passed and the same 33 failed because this
clean checkout intentionally lacks
large ignored portability/workload artifacts and the other eight device model
sets. Those failures are pre-existing input-availability failures, not launcher
failures; the focused suite provisions the trusted Danmini archive and passes.

No privileged command, packet capture, traffic generation, namespace mutation,
firewall operation, model training, threshold change, or S8 worker activation
was performed.
