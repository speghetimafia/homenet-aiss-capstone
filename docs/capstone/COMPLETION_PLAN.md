> **NEXT MILESTONE — laptop-only controlled testbed (2026-11-29):** The offline sprint achieved DRY_RUN_CORE_ACCEPTED. Jetson deployment is removed from the active execution track by the project owner. Do not reopen the accepted offline release except for defects. Execute S0–S9 in [LAPTOP_ONLY_CONTROLLED_TESTBED_ROADMAP.md](LAPTOP_ONLY_CONTROLLED_TESTBED_ROADMAP.md) one step at a time. The next step is S1 host/preflight inventory; no network changes or research-gated work are authorized by this plan update. See [STATUS_REPORT_2026-11-29.md](STATUS_REPORT_2026-11-29.md).

> **Historical plan notice — 2026-12-05:** The S0–S9 / M0-in-progress statements in this document are preserved as a 2026-11-29 planning snapshot. M0–M5 scoped engineering and M6 dashboard engineering have since been delivered and integrated on `main`. Current status and remaining report/demo work are controlled by [CURRENT_CONTROL_STATUS_20261205.md](CURRENT_CONTROL_STATUS_20261205.md), [HOMENET_AISS_REMAINING_VISION_ROADMAP.md](HOMENET_AISS_REMAINING_VISION_ROADMAP.md), and [REPOSITORY_AUDIT_20261205.md](REPOSITORY_AUDIT_20261205.md).

---


---

# Sprint completion status — 2026-11-29
# Historical sprint completion status — 2026-11-29

> **HISTORICAL:** The active engineering delivery contract is [Control Repository Index](CONTROL_REPO_INDEX.md) and [Remaining Vision Roadmap](HOMENET_AISS_REMAINING_VISION_ROADMAP.md). M0 remains IN PROGRESS. This document preserves previous sprint decisions and is not a directive to pursue Jetson or B6-B2 adaptation.

Offline core acceptance is supported by the saved browser evidence, isolated regression, targeted failure tests, trusted-artifact preflight and installed-wheel smoke documented in `TEST_EVIDENCE.md`. The synthetic OOD generator remains gated and no governed sample was generated. PCAP replay is independent of ML; B6-B2, real enforcement and physical Jetson validation remain separately blocked or untested. Continue only through the review package and authorized controlled-testbed milestones.

## Earlier plans (historical)

# Capstone completion plan

Discuss: the requested program defines the scope; existing research and safety gates remain controlling. Execute in dependency order; acceptance is not a research finding. Preserve experiment evidence and pre-existing manuscript changes. Record commands and outcomes in test evidence before declaring each increment accepted.

| Increment | Objective and affected areas | Research impact and acceptance/tests | Artifacts and rollback risk |
|---|---|---|---|
| A | Track missing Python source, repair packaging/docs and validate a clean checkout; `.gitignore`, `src/homenet_aiss/models`, README | No changes to frozen models. Clean checkout installs and imports; manifest-matched supplied artifacts load; absence and hash mismatch fail closed. | Setup/recovery guidance; rollback source tracking only; never replace frozen artifacts. |
| B | Verify offline fixture → preprocessor → IF/AE → binary context and P0/P1/P2 → SQLite/API/UI | Preserve governed R=V+D; integration tests with real approved artifacts, benign and anomalous cases, explicit simulation. | Runbook and results; do not claim live operation. |
| C | Validate passive capture and device observations, ingestion diagnostics | Controlled interface only; packet provenance, JSONL, queue/drop and permission negative paths. | Capture logs outside Git; no network mutation. |
| D | Investigate feature compatibility and gated packet adapter | B6-B2 currently unauthorized. Require human review, accepted oracle strategy and bounded unresolved semantics; fail closed on uncertainty. | Comparison evidence and provenance; no inference on unsupported vectors. |
| E | Mock action executor, then approved isolated testbed only | Network safety gate and rollback, allowlist, expiry, receipts, probes and cleanup mandatory before real actions. | Test receipts; network impact risk; separate authorization. |
| F | Isolated deception demonstration if feasible | RQ3 adaptation deferred; no automatic training. Verify isolation, logs and cleanup under separate safety approval. | Isolated test logs; no uncontrolled exposure. |
| G | Inventory real Jetson and measure latency, throughput, resources and loss | Physical-board results only; x86/QEMU is not Jetson performance. | Hardware/environment logs; board unavailable until confirmed. |

Each increment requires relevant unit/integration and negative-path checks, exact command results, scoped diff review, and a scoped commit and push when verified. A failed or blocked gate is recorded rather than marked complete.

## Dry-run follow-up (2026-11-29)

Artifact recovery, a nested simulated receipt, and initial responsive styling have been implemented and checked. They do not close Increment A or B: independently reproducible pinned dependencies, approved anomalous replay, separate correlated stage events and complete browser/error-path acceptance remain. See `SYSTEM_STATUS.md` and `TEST_EVIDENCE.md` for observed results. Do not advance B6-B2 without its explicit research gate.

## Dry-run closure plan

1. Prepare a fixed non-test synthetic OOD protocol for review; do not execute it without the specified gate. Provide a separate, visibly hypothetical policy simulation with no model scores.
2. Add independently identified, correlated stage records to SQLite in the same transaction as each successful legacy decision; expose bounded filtered history and retain legacy rows. Test duplicate, rollback, restart and error paths. Record any stages not reached as absent rather than inventing success.
3. Investigate explicit resource-root configuration and observed model-library compatibility for wheel installs. Verify installed static assets and a clean isolated environment without moving frozen evidence.
4. Exercise real service startup, replay, simulation and restart with temporary data; verify desktop/tablet/mobile in a browser and preserve screenshots where supported. Record exact commands and unresolved failures before acceptance.

## Dry-run closure increment (2026-11-29)

The hypothetical policy run now has optional dedicated SQLite persistence, an idempotency key, independent IDs and bounded filtered history. Validation and processing failures use a separate sanitized failure log; a failed success transaction cannot commit partial decisions or completion stages. Test fixture corruption, unavailable databases and restart behavior without touching historical research data. Remaining acceptance work includes saved browser screenshots, comprehensive keyboard/filter/degraded browser verification and full wheel-installed service acceptance; do not mark scientific anomaly inference or B6-B2 authorized.
