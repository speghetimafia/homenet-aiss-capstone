# HomeNet-AiSS repository audit — 5 December 2026

**Audit baseline:** `main` at `905657a69059aff585d85bb278e755f738d25139`; documentation refresh PR #24 subsequently merged, current `main` is `c9d4a710420f15b4fbc36b08aee7c9f156713f28`  
**Release merged:** PR #23 — M6 final dashboard release audit and hardening  
**Repository:** `speghetimafia/homenet-aiss-capstone`  
**Audit type:** GitHub repository, architecture, control-documentation, evidence-index and workflow-state audit

> **Scope limitation:** This audit inspected the live GitHub tree, repository metadata, branches, pull requests, issues, README, GSD/control documents, M0–M6 acceptance records, API contracts and report handoff. It did not clone the repository, execute Python/JavaScript tests, inspect the operator's current host, or independently re-hash external evidence directories. Test results below are attributed to committed acceptance records, not represented as newly executed by this audit.

## 1. Executive decision

The integrated engineering repository is aligned on `main` through the M6 merge. The dashboard is no longer in progress: it is an accepted **read-only, rootless engineering release with documented limitations**.

The project is not a scientifically validated autonomous production defence system. The frozen research findings and explicit no-go boundaries remain controlling:

- RQ1: H1 not supported.
- RQ2: H2 supported within the governed offline evaluation.
- RQ3: deferred / NO-GO; no approved adaptation experiment or model update.
- RQ4: descriptive x86_64 systems operating-envelope results.
- Canonical B6-B2 115-feature live compatibility: NO-GO.
- Operational detector effectiveness: NOT_VALIDATED.
- Genuine detector-triggered containment: NOT_VALIDATED.
- Production network enforcement: NOT_AUTHORIZED.
- M5-L3 RATE_LIMIT: INCONCLUSIVE_KERNEL_COUNTERS.

**Repository release state:** M0–M5 engineering is scoped-closed with the L3 inconclusive result preserved; M6 dashboard engineering is merged and accepted within its rootless/read-only scope. Final report and panel-demo preparation can proceed, but unsupported scientific claims must remain excluded.

## 2. Canonical Git state

| Item | Observed value |
|---|---|
| Default branch | `main` |
| Main HEAD | `905657a69059aff585d85bb278e755f738d25139` |
| Main commit | Merge PR #23 — M6 final dashboard release audit and hardening |
| M6 feature commit | `45c76682a22c83d5f00e920666109b91957118c6` |
| M6 merge | Normal two-parent merge commit |
| PR #23 | CLOSED / MERGED |
| Feature branch | `feat/m6-dashboard`, still points to the feature head, one merge commit behind main |
| Repository tree | 1,825 entries at the audited main tree |
| Remote branches | 26 returned by branch search |
| Open pull requests | 8 |
| Open issues | 3 |

The merge commit has the expected parents: the pre-M6 main integration baseline `81170c328340ca918af02fecc43c8c9d68a254b2` and M6 head `45c76682a22c83d5f00e920666109b91957118c6`. The merge commit was the main HEAD at the M6 audit baseline. PR #24 subsequently merged the repository audit/control refresh, followed by small documentation-consistency commits; fetch live `main` before any new work.

### Open pull requests observed

These remain open and were not merged or closed as part of this audit:

1. B-LIVE1: separate fixture evidence hashes (partial)
2. C0: add offline test-only shadow policy proposals
3. B-LIVE0: qualify capture-provenance contracts with independent rootless fixtures
4. docs: align HomeNet-AiSS autonomy A–G program, gates and GSD workflow
5. Milestone B rootless replay and test-only detector engineering
6. docs(B0): prospective live-window feature/data contract and rootless B1 plan
7. WIP(s8): implement gated receiver nft driver and supervised recovery (R3 NO-GO)
8. WIP(s8): preserve guarded receiver preflight and fake crash-recovery rehearsal (REAL APPLY NO-GO)

These are historical or gated workstreams. Do not bulk-merge or delete them. Inspect unique commits, evidence and safety contracts before deciding whether to close, supersede or revive any PR.

### Open issues observed

- Issue #16 — Complete operational backend: Stage-B isolated enforcement, watchdog, packaging, end-to-end qualification.
- B-LIVE1 candidate collector / R2 capture procedure.
- B-LIVE0 capture-provenance and C0 shadow-policy work.

Issue #16 remains open in GitHub despite the subsequent M0–M6 delivery. It should be reviewed for closure or an explicit residual-scope update; this audit does not close it automatically.

### Branch protection / CI observation

The GitHub branch metadata returned `main` as unprotected with no required status checks configured. The M6 PR head had no associated commit status checks in the inspected status response. Local test and browser evidence in the acceptance records therefore must not be described as GitHub CI verification. Establishing CI and required checks is a repository-hardening recommendation, not a condition silently assumed to have passed.

## 3. Architecture inventory

The repository contains two deliberately separate inference/evaluation surfaces.

### A. Frozen offline research and demo

- N-BaIoT source records and governed per-device splits.
- Frozen 115-feature input contract.
- Train-only preprocessing and validation-derived thresholds.
- Per-device Isolation Forest and autoencoder artifacts.
- P0 / P1 / P2 policy comparison.
- RQ1, RQ2 and RQ4 frozen results and their research/evidence gates.

This path supports the frozen offline scientific findings. It is not a live packet-to-115-feature pipeline.

### B. Operational laptop engineering path

- B5 passive observation and replay ingestion with source provenance.
- Bounded packet queue and drop/error accounting.
- Independently versioned 18-feature event-time windows.
- Verified operational Isolation Forest artifact and threshold.
- Contextual operational policy and typed action proposals.
- Fail-closed gateway, default `SIMULATED_OFFLINE`.
- SQLite operational events, action receipts, lifecycle ledger and bounded metric history.
- Supervised runtime/operator CLI and read-only operational FastAPI service.

The operational 18-feature model is not interchangeable with the frozen 115-feature IF/AE research models.

### C. Separate privileged action and deception boundary

- S8 authenticated Unix-socket bridge and separately supervised worker.
- Exact action scope, owner/namespace identity, TTL, watchdog, durable journal and rollback checks.
- Disposable namespace BLOCK, RATE_LIMIT and DNAT/deception qualification records.
- Deception provider and hashed interaction evidence.
- M3 candidate/provenance/promotion/rollback barrier, disabled by default.

The default operational service does not enable kernel enforcement. Scoped action-layer tests are not detector-effectiveness evidence.

### D. M6 dashboard and service boundary

- Separate offline and operational FastAPI applications and contracts.
- FastAPI-served HTML/CSS/JavaScript console.
- Seven browser views, read-only event explorer/detail, source provenance labels and retained-metric charts.
- SQLite metric history with a 20,000-row bound and snapshot-coherent retention.
- Server-side operational event filtering/counting/pagination.
- Explicit idle, stale, mixed-source, unknown and unavailable states.
- No dashboard action-submission or privileged actuation route.

### E. Repository functional layout

| Area | Main path | Role |
|---|---|---|
| Python package | `src/homenet_aiss/` | Runtime, APIs, models, ingestion, policies, actions and evaluation |
| Offline demo | `src/homenet_aiss/demo/`, `policies/` | Frozen offline model and policy demonstration |
| Operational runtime | `src/homenet_aiss/operational_v1/` | 18-feature operational pipeline, metrics, SQLite and lifecycle |
| Ingestion | `src/homenet_aiss/ingestion/` | B5 capture, replay, provenance and session lifecycle |
| Action boundary | `src/homenet_aiss/executor/` | Typed action gateway and S8/tc/nft lab workers |
| Deception/adaptation | `src/homenet_aiss/deception/`, `adaptation/` | Isolated provider/evidence and governed adaptation barrier |
| FastAPI/UI | `src/homenet_aiss/service/` | Offline and operational API applications and static dashboard |
| Research | `research/` | RQ protocols, gates, results, compatibility and evidence |
| Experiments | `experiments/` | Experiment definitions and evidence metadata |
| Engineering tests | `tests/` | API, runtime, model, provenance, action, browser and regression tests |
| Project control | `.planning/`, `docs/capstone/` | Roadmap, state, acceptance, safety and report traceability |

## 4. Milestone acceptance snapshot

| Milestone / group | Current decision | Correct interpretation |
|---|---|---|
| M0 | Scoped engineering closeout | Backend observability/evidence and service reliability; historical full-suite artifact failures remain |
| M1 | Scoped engineering/action-layer qualification | Detector effectiveness and genuine detector-triggered containment remain NOT_VALIDATED |
| M2 | Scoped deception/DNAT action-layer qualification | No claim of public honeypot effectiveness or detector coupling |
| M3 | Engineering barrier PASS; RQ3 deferred | No approved adaptation or trusted model update |
| M4 | Rootless nonadaptive integration PASS | Does not qualify production worker or autonomous enforcement |
| M5 rootless | PASS_SCOPED_ROOTLESS_ENGINEERING | Synthetic bounded engineering benchmark, not physical packet capacity |
| M5-L1 | PASS_SCOPED_INGESTION; RESOURCE_PARTIAL | 15 sessions, 75/75 packets delivered/persisted, zero measured application/kernel drops; RSS and file-descriptor telemetry not collected |
| M5-L2 BLOCK | PASS_ACTION_LAYER | Scoped disposable namespace action; not detector-triggered |
| M5-L3 RATE_LIMIT | INCONCLUSIVE_KERNEL_COUNTERS | tc filter reported not_in_hw, counters stayed zero, 100/100 ICMP packets delivered |
| M5-L4 DNAT/deception | PASS_ACTION_LAYER_AND_DECEPTION | Scoped namespace path; ground truth remains UNKNOWN |
| M5-L5 controller crash | PASS_CONTROLLER_CRASH_RECOVERY | Scoped worker/watchdog recovery; not detector-triggered |
| M6 dashboard | PASS_WITH_DOCUMENTED_LIMITATIONS | Merged read-only/rootless engineering release; no live-capture or production-enforcement qualification |

## 5. M5 measurements retained for reporting

The committed M5 rootless benchmark reports:

| Measurement | Reported result | Scope |
|---|---:|---|
| Complete pipeline throughput, 100 inputs | 1,261.76 pps | Synthetic rootless benchmark |
| Complete pipeline throughput, 500 inputs | 5,056.29 pps | Synthetic rootless benchmark |
| Complete pipeline throughput, 1,000 inputs | 8,244.25 pps | Synthetic rootless benchmark |
| Inference-policy throughput, 1,000 inputs | 9,430.83 pps | Synthetic rootless benchmark |
| Warm inference p50 | 12.97 ms | Operational IF path |
| Cold model-load p50 | 40.27 ms average | Model load |
| API p50 | 2.57–3.26 ms | Endpoint-dependent |
| Peak process RSS | approximately 238 MB | Process RSS, not host-wide memory |
| M5-L1 delivery | 75/75 packets | 15 disposable sessions, three offered rates |
| M5-L1 measured app/kernel drops | 0 / 0 | Only measured counters; RSS/FD not collected |

Do not present synthetic throughput as physical NIC packet capacity or as a Jetson result. Jetson/ARM64 deployment is outside the active laptop target.

## 6. M6 final release evidence

The merged M6 acceptance records report:

- Seven dashboard views.
- Supervised operational replay: 90 replay packets, 10 complete windows and 10 persisted decisions/action receipts.
- Event pagination/filtering tested against a 602-row fixture, including combined, empty, unknown and tampered provenance cases.
- Metric-history retention bounded at 20,000 rows with complete-snapshot eviction, legacy migration and restart coverage.
- Provenance derived from validated source labels; replay cannot be promoted to live and unknown source labels remain UNKNOWN.
- Runtime lifecycle tests cover PID start-time/cmdline ownership, stale-owner recovery, port conflict refusal, model gate and loopback-only API.
- Playwright acceptance across 1440, 1280, 1024, 768 and 390 pixel widths; seven views, no console/page/API errors and no horizontal overflow.
- JavaScript syntax, Python compilation and diff checks passed according to the acceptance record.

M6 does not qualify privileged live capture, detector effectiveness, canonical 115-feature compatibility, S8 activation or autonomous enforcement.

### Full-suite count discrepancy — unresolved

The M6 final acceptance document says the run collected **618 tests** and reports **580 passed, 38 failed, 1 skipped**. Those result categories sum to **619**, not 618. The current-control snapshot and PR description instead say **579 passed, 38 failed, 1 skipped**, which sums to 618.

This audit does not choose one count without the original raw pytest output. Treat the exact full-suite total as **UNRECONCILED** until Codex/operator retrieves the raw log from the exact M6 final commit and verifies the summary. Preserve the original log and correct only the derived documentation after verification. The 38 failures are reported as governed artifact/workload or frozen research dependency failures; do not regenerate or weaken those artifacts/tests to obtain a green total.

## 7. Documentation and control drift found

The following contradictions were present on `main` at the audit baseline:

1. README said M6 was still being implemented and not accepted, although PR #23 was merged.
2. README master architecture labelled the dashboard implementation as in progress.
3. `.planning/STATE.md` YAML still identified B6-B1/August 2026 as the current phase and contained later M0/M5/M6-not-started snapshots.
4. `.planning/ROADMAP.md` said M6 was underway/not accepted and retained M0-in-progress/current Codex batch language.
5. `CURRENT_CONTROL_STATUS_20261205.md` pointed at the pre-PR-23 main SHA and described the feature branch as active.
6. `CONTROL_REPO_INDEX.md`, `AGENTS.md` and `HOMENET_AISS_REMAINING_VISION_ROADMAP.md` contained stale M0/M5/M6 and host-sudo checkpoint language.
7. `M1_M5_FINAL_ENGINEERING_CLOSURE_20261205.md` correctly records its historical M1–M5 closeout but says M6 has not started; that sentence needs a later M6 supersession note, not rewriting of the M1–M5 historical result.
8. `M6_DASHBOARD_IMPLEMENTATION_ACCEPTANCE_20261205.md` still has a pre-final status label despite the separate final acceptance.
9. `M6_API_CONTRACT_MATRIX.md` has a “future additions” section that must be checked against the shipped routes so implemented filters are not described as missing.
10. `TEAMMATE_FINAL_REPORT_HANDOFF.md` and `REPORT_HANDOFF_INDEX.md` emphasize older M0–M5 snapshots and do not lead with the merged M6 final acceptance.
11. `CURRENT_IMPLEMENTATION_AUDIT.md` is explicitly based on a November 29 commit and must remain labelled historical rather than being treated as the current implementation audit.

Dated experiment records and old acceptance logs are historical evidence. Do not rewrite their measured outcomes to make them appear contemporaneous. Use a new dated addendum when a later milestone supersedes an implementation status.

## 8. Repository hygiene and security

- The repository has 26 remote branches; multiple documentation, feature, integration and recovery branches remain. Retain historical branches until unique commits/evidence are reviewed. Do not bulk-delete or merge.
- Eight open PRs remain from earlier B-LIVE/C0/B0/S8 work. Their presence is not proof that their work is absent from main; compare ancestry and unique file changes before disposition.
- Issue #16 remains open and should be explicitly closed or updated by the owner once residual scope is decided.
- The inspected GitHub branch metadata reports `main` unprotected with no required status checks. Add CI and branch protection deliberately after checking the project's dependency/artifact requirements.
- M6 acceptance records current host sudoers state as `UNVERIFIED`; historical cleanup evidence exists, but this repository audit did not inspect the host. Do not infer current host privilege state from a historical cleanup report.
- Raw PCAPs, large frozen models, external workload artifacts, machine-specific runtime data and some sealed experiment directories are intentionally outside Git. A clean clone cannot be assumed to reproduce all artifact-dependent tests without the documented trusted resource bundle.

## 9. Prioritized remediation

| Priority | Action | Owner / method | Acceptance |
|---|---|---|---|
| P0 | Reconcile 618 vs 619 M6 full-suite arithmetic | Codex/operator using exact raw pytest log | One verified count, preserved raw log, corrected current status and handoff |
| P0 | Refresh authoritative README, control status, GSD state/roadmap and milestone handoffs | Documentation-only branch/PR | M6 shown merged; M0–M6 and research gates agree; historical snapshots explicitly labelled |
| P1 | Inspect M6 API matrix “future additions” against current source/OpenAPI | Codex source audit | Each route/filter classified implemented, partial or future |
| P1 | Triage 8 open PRs and 3 issues | Repository owner | Each classified keep-open, close, superseded or active with reason; no bulk merge |
| P1 | Add reproducible CI checks and main branch protection | Owner/Codex | Required checks are artifact-aware and do not regenerate frozen evidence |
| P2 | Perform a local clean-worktree install/test audit with trusted external resources | Codex on Linux x86_64 | Exact commit, env, commands, raw logs, test classifications and clean status recorded |
| P2 | Refresh report material and panel demo runbook after audit | Research/report owner | All charts/tables trace to source data and sealed evidence; unsupported claims excluded |

## 10. Required local Codex verification

This GitHub audit is not a substitute for a local code/test audit. Run the local follow-up on a fresh worktree at the exact main SHA:

1. Verify `git rev-parse HEAD`, `git status --short --branch`, `git remote -v` and ancestry against the merge commit.
2. Inspect `AGENTS.md`, the current control index, M6 audit/acceptance, OpenAPI snapshots, package metadata, dependencies, scripts and test configuration.
3. Run the focused M6/API/runtime/browser suites and the documented complete suite using the exact trusted external resource root. Do not regenerate missing frozen artifacts.
4. Capture the original raw pytest output and reconcile the 618/619 discrepancy.
5. Run static checks, Python compilation, JavaScript syntax checks, Markdown-link checks and Playwright at the documented viewport widths.
6. Verify all tracked SHA-256 manifests that are available in the checkout; list external/unreadable evidence separately.
7. Check the M6 API contract matrix against actual FastAPI routes and OpenAPI snapshots.
8. Review the open PRs/issues and branch ancestry without merging or deleting anything.
9. Update current control documents and teammate handoff from verified outputs only.
10. Commit on a dedicated branch, push, and open a PR. Do not alter frozen research results, thresholds, datasets, manifests, manuscript files or safety authorization contracts.

## 11. Authoritative entrypoints after refresh

- [Current Control Status](CURRENT_CONTROL_STATUS_20261205.md)
- [Control Repository Index](CONTROL_REPO_INDEX.md)
- [Remaining Vision Roadmap](HOMENET_AISS_REMAINING_VISION_ROADMAP.md)
- [M6 Final Release Acceptance](m6/M6_FINAL_RELEASE_ACCEPTANCE_20261205.md)
- [M1–M5 Engineering Closure](M1_M5_FINAL_ENGINEERING_CLOSURE_20261205.md)
- [Final Report Handoff Index](final-report/REPORT_HANDOFF_INDEX.md)
- [Claim Evidence Index](final-report/CLAIM_EVIDENCE_INDEX.md)

**Final audit verdict:** Git integration for M6 is complete. Documentation/control drift and a full-suite count inconsistency require reconciliation. The project is ready to move into report finalization and demo preparation only with the research and operational limitations above kept explicit.
