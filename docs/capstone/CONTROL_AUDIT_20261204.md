# HomeNet-AiSS — Control Surface Audit (2026-12-04)

**Audit scope:** Live GitHub branch `feat/issue16-operational-complete` at `98c3699b40d8e7e9270738748b8dcc7414e0e3d7` **before** this documentation-only reconciliation; reviewed Git tree (1,658 entries), entrypoint/readme, GSD controls, historical B-phase plans/status, current M-roadmap, final acceptance/test/benchmark handoff, and RQ3/B6-B2 gate records. This is a **documentation/control-surface audit**, not a fresh source-code test or line-by-line review of every file.

## Findings and dispositions

| ID | Finding | Disposition / controlled location | Remaining action |
|---|---|---|---|
| CTRL-01 | No single authoritative startup index; newcomers could follow outdated README, B-phase or GSD YAML | Added `CONTROL_REPO_INDEX.md`; linked from `AGENTS.md`, README, PROJECT, ROADMAP, STATE and historical entrypoints | Follow index on every new Codex chat |
| CTRL-02 | August `.planning/ROADMAP.md` still calls for Jetson and ordered historical Phase 0–6 execution | Marked historical; the active M0 → [M1+M2] → [M3+M4] → [M5+M6] workflow remains separately versioned | No changes to frozen scientific gates |
| CTRL-03 | `.planning/PROJECT.md` claims Phase 0 current and Jetson target; older B4–B12 plans also look active | Explicit historical override headers; laptop-only binding remains in active M-roadmap | Future revisions may consolidate old docs only after evidence review |
| CTRL-04 | `.planning/STATE.md` YAML references B6-B1/August while a long appended journal contains 2026-12-04 progress | New current-status entrypoint directs to M0 active control; historical YAML intentionally retained to avoid breaking GSD tooling | If GSD tools require machine-current phase, reconcile schema through an inspected/tested GSD workflow rather than blindly rewriting YAML |
| CTRL-05 | Report handoff has stale wording describing full suite as Torch-blocked, despite a separately classified 475 PASS / 41 FAIL result | **Open M0 correction**, already assigned to ongoing Codex cleanup | Reconcile `TEAMMATE_FINAL_REPORT_HANDOFF.md` with `FULL_SUITE_RESULTS.md` |
| CTRL-06 | Benchmark/live Stage-A/Stage-B evidence cited under temporary `/tmp` directories | **Open M0 evidence durability gate** | Copy only actual available evidence to durable controlled archive, validate hashes, log missing/lost evidence truthfully. Never invent restored files |
| CTRL-07 | Old final-report/acceptance matrix labels policy/action engineering tested but integrated autonomous enforcement and deception missing | Explicit NOT_VALIDATED / NOT_IMPLEMENTED in control index/roadmap | M1+M2 tests must be separate; isolated drivers are not genuine detection-triggered actions |
| CTRL-08 | RQ3 disposition JSON contains historical proposed fields while signed Phase-0 safety gate records approved **deferral** | Preserve source files and defer RQ3 scientific adaptation until separately approved change | M3 can implement safe interfaces but not claim RQ3 validation or run gated adaptation experiment without authorization |
| CTRL-09 | B6-B2 historically appeared as a pending implementation task | Active index honors signed 2026-12-04 **NO_GO** | Keep canonical 115-feature frozen path separate from 18-feature operational runtime |
| CTRL-10 | No direct repository rule required Codex to read the M roadmap | Added explicit `AGENTS.md` gate and canonical index | Verify agents actually inspect it before executing shots |

## Control states that must not be modified by this audit

- **M0 = IN PROGRESS.** An ongoing Codex cleanup may produce newer evidence; verify the latest report first. These documentation commits do not qualify a new test, dataset or research result.
- M1/M2 remain unaccepted; no real detector-triggered containment or isolated honeypot/redirect accepted.
- M3 is research-gated: RQ3 deferred. M4, M5 and M6 remain in their documented pending states for the full vision.
- Production enforcement default `SIMULATED_OFFLINE` / `NOT_AUTHORIZED`; original B6-B2 `NO_GO`. No automatic trusted-benign training from honeypot/adversarial evidence.
- Scope: Linux laptop only; no Jetson deployment. This does not retrospectively remove frozen ARM64/Jetson-related historical evidence.

## Next evidence-gated actions

1. **Current M0 Codex output:** fetch latest local/remote state, raw evidence archive paths/hashes and updated handoff; resolve CTRL-05/06, distinguish M0 PASS versus incomplete accurately.
2. **Pre-M1/M2 intake:** freeze M0 artifact hashes, verify test/benchmark provenance and held-out detector feasibility, inspect network topology and whether SSH/Telnet/HTTP deception is feasible with isolation; design scope and valid operator authorizations.
3. **Shot 1:** independently test M1 ML/policy/executor and M2 deception/redirect isolation, followed by combined end-to-end test. Never claim a successful autonomous BLOCK if detector did not genuinely select it.
4. **Shot 2:** complete governed adaptation and closed loop only as separate scientific approval allows; preserve negative outcomes and nonadaptive fallback.
5. **Final shot:** reproducible systems/research results, truthful dashboard, physical laptop IoT experiment as topology permits.

## Audit outcome

**CONTROL ENTRYPOINTS RECONCILED; M0 NOT CLOSED.** No runtime implementation, live test, network mutation, privileged action, research dataset, model artifact or frozen findings changed in this control audit.
