# Historical system status — 2026-11-29 sprint

> **ARCHIVED STATUS SNAPSHOT:** Do not use this as the current system status. See [Control Repository Index](CONTROL_REPO_INDEX.md), [Remaining Vision Roadmap](HOMENET_AISS_REMAINING_VISION_ROADMAP.md) and [final-report/ACCEPTANCE_MATRIX.md](final-report/ACCEPTANCE_MATRIX.md). Stage-A passive capture and scoped BLOCK/RATE_LIMIT have since been qualified; autonomous detector-triggered action and deception remain unfinished. M0 is still IN PROGRESS.

**DRY_RUN_CORE_ACCEPTED** for the tested offline engineering scope: real frozen-model benign replay, six correlated stages, persistent hypothetical policy simulation, simulated action receipt, controlled failure/recovery, browser evidence and panel launcher passed the checks in `TEST_EVIDENCE.md`. This acceptance does not establish research or live-network claims.

**ANOMALY_INFERENCE_DEMO_ACCEPTED: BLOCKED** pending review and approved execution of the non-test synthetic OOD protocol. The prepared generator refuses to access the fixture without a matching human authorization gate. **CONTROLLED_LIVE_CAPTURE_ACCEPTED: NOT REVALIDATED** this sprint. **B6_B2_LIVE_INFERENCE_ACCEPTED: BLOCKED**, **NETWORK_ENFORCEMENT_ACCEPTED: NOT TESTED**, and **JETSON_HARDWARE_ACCEPTED: NOT TESTED**. The independent PCAP replay outputs packet metadata only and performs no model inference.

## Earlier status snapshots (historical)

# Current release-candidate status — 2026-11-29

**DRY_RUN_CORE_ACCEPTED: NOT YET ACCEPTED.** A clean non-editable wheel and benign offline replay, durable hypothetical simulations, six correlated completion stages and failure/restart paths were verified. Browser screenshots have not been saved, and the full required browser, failure and wheel acceptance matrix is incomplete. The latest results are in `TEST_EVIDENCE.md`. No synthetic OOD execution or live enforcement is authorized.

## Historical status entries

# Dry-run system status

- **IMPLEMENTED_AND_VERIFIED:** offline Danmini benign replay with locally recovered, hash-matched models; SQLite decision and simulated receipt persisted together; browser display of score, threshold, context, policies and simulated receipt. This is engineering evidence, not new research evidence.
- **IMPLEMENTED_NOT_LIVE_VALIDATED:** passive capture and device observation; no controlled live capture was run here. Responsive styling was checked at three viewport widths, not comprehensively audited.
- **BLOCKED:** an approved anomalous and a detector-disagreement fixture have not been identified. Fresh dependency resolution loaded pickles with a scikit-learn version warning. Non-editable installation cannot find repository assets.
- **DESIGN_ONLY:** separately persisted and correlated stage-by-stage event categories, live feature-to-detector bridge, verified actual network action.
- **DEFERRED:** RQ3 adaptation and physical Jetson performance. B6-B2 remains not authorized and its extractor semantics are unresolved.

Action receipts are nested within a decision record; they are not independent lifecycle events and do not prove firewall enforcement. Simulation does not modify networking. The dashboard's nine governed profiles are model profiles, not discovered live devices.

## Dry-run closure increment

- Real offline replay now atomically stores six independently identified completion-stage records alongside each new decision. `GET /v1/stages` provides bounded pagination and correlation/stage filters. Existing records are unchanged and are not backfilled. All stages share persistence time; they do not claim measured per-stage latency. A failed evaluation or transaction currently produces no persisted failure-stage record.
- `POLICY_SIMULATION` is an explicitly hypothetical, transient comparison; it invokes no models, returns null scores, and makes no network change. It is not persisted or part of the correlated event chain.
- The non-editable wheel supports `HOMENET_AISS_RESOURCE_ROOT` pointing to a trusted checkout; its HTML/CSS/JS are packaged. A separate x86 Python 3.14 environment with scikit-learn 1.9.0 ran the benign fixture. This is not a complete locked dependency environment or a Jetson qualification.
- Synthetic OOD remains proposed and unexecuted pending review. See `SYNTHETIC_OOD_PROTOCOL_PROPOSED.md`. Saved browser screenshots and comprehensive failure-stage/error-recovery coverage remain outstanding.

## Closure increment (2026-11-29)

- **IMPLEMENTED_AND_TESTED:** optionally persistent `POLICY_SIMULATION` records in a separate table with idempotency, paginated correlation filtering, no model inference or scores, and no contribution to decision counts. Successful decisions retain the six-stage atomic transaction. A separate failure table records sanitized last-confirmed and failed stages; API responses include correlation and whether failure persistence succeeded. SQLite unavailability is reported rather than claiming a failure was saved.
- **PARTIALLY VERIFIED:** real service restart and injected decision-write failure/recovery, model artifact and action/detector failures, and database unavailability. The displayed stage history and latest validation failure were checked in Chrome. The DB fault was exercised in a real-service test; the detector/action/database-unavailable paths additionally use injected unit-test failures.
- **OUTSTANDING:** saved browser screenshots; browser testing of keyboard navigation, event filtering, restart and live degraded database state; complete wheel-installed service acceptance; broader test-suite coverage; a reviewed synthetic anomaly protocol. See `TEST_EVIDENCE.md`. Synthetic OOD remains unauthorized; no real enforcement or B6-B2 work was undertaken.
