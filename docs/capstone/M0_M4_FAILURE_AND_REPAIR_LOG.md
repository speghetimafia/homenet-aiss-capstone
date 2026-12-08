# M0–M4 failure and repair log

## Repair completed in this increment

`OperationalRuntime.stop()` previously called a blocking `Queue.put(None)` and raised immediately for a concurrent STOPPING caller. A full bounded queue could therefore make shutdown exceed its caller deadline, while a second supervisor could not wait for the first finalization. The repair adds:

- deadline-bounded sentinel insertion and worker join;
- a completion event and propagated finalization failure;
- idempotent repeated stops, including concurrent callers waiting for the finalized decision list;
- explicit `FAILED` state on queue or join deadline exhaustion.

Regression coverage is in `tests/test_operational_v1.py` and passes in the focused gate. The repair does not alter packet schemas, feature semantics, thresholds, action authorization, or research artifacts.

## Full-suite failures

The current compatible run retains 33 failures in the governed historical artifact/workload class. The durable inventory is `docs/capstone/final-report/FROZEN_ARTIFACT_INVENTORY.md`; exact tracebacks are preserved in `evidence/final-observability/test-logs/` and the committed final manifest under `docs/capstone/final-report/manifests/`.

The affected groups are ARM64 portability fixtures, frozen IF/AE artifacts, RQ1 resource workloads, and RQ4 workload manifests. Recovery was not possible from the checkout without regenerating governed inputs, so the tests remain failures and the scientific gates remain unchanged. The earlier five scikit-learn compatibility failures were resolved in the separate compatible environment and are not present in the active backend subset.

## Warnings

Remaining warnings are historical/third-party: NumPy/joblib deprecations, Starlette/httpx status-code deprecation, Python fork-from-multithreaded-process deprecation, and pre-existing subprocess/pcap/pipe cleanup warnings in tests outside the accepted backend subset. The actionable SQLite/file-handle leaks found in the operational store and benchmark workload path were repaired in prior commits; the accepted subset has no ResourceWarning failure.

## Safety and scientific blockers retained

Detector effectiveness, genuine detector-triggered containment, controller crash containment, public deception exposure, canonical 115-feature inference, RQ3 adaptation, and production enforcement remain explicitly unvalidated or unauthorized. No synthetic anomaly was introduced to change those outcomes.
