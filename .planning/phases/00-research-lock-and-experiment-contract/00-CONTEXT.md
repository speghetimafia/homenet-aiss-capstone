# Phase 0: Research Lock and Experiment Contract - Context

**Gathered:** 2026-08-14
**Status:** Ready for planning

<domain>
## Phase Boundary

Phase 0 delivers research-foundation artifacts only: a literature-lock boundary, experiment contract, evaluation/reproducibility contract, safety/validity terminology, and gates for later detector, response-policy, live-control, deception, and adaptation work. It does not deliver research-ready detector, policy, network-control, deception, or adaptation implementation.

</domain>

<decisions>
## Implementation Decisions

### Literature Lock Boundary
- **D-01:** Use a strict literature matrix gate before freezing final research questions, hypotheses, research gap, or contribution statement. The matrix must cover the dimensions relevant to the candidate contributions: IoT anomaly detection and per-device/per-class modelling; Isolation Forest, Autoencoder, and ensemble-style anomaly detection where relevant; contextual risk fusion and vulnerability/device-criticality signals; uncertainty, calibration, detector disagreement/consensus, and confidence-aware response; autonomous or adaptive intrusion response and containment; IoT honeypots and cyber deception; deception-assisted or adversarial-feedback adaptation; resource-constrained or edge IDS deployment; and benchmark/dataset limitations relevant to the experimental design. -- **Reversibility:** costly - Relaxing this gate later would change the evidentiary standard used to freeze the scientific claims.
- **D-02:** Apply a bounded stopping rule rather than exhaustive coverage. The review should prioritize nearest directly comparable systems, strongest competing methods and baselines, important recent work, necessary foundational older work, and papers that could invalidate or narrow the novelty claim. Do not require exhaustive coverage of every paper in each category.
- **D-03:** Freeze only when nearest prior work is identifiable, major novelty threats are documented, each final RQ has literature motivation, each contribution candidate has a meaningful comparator, claimed gaps are supported by evidence rather than absence of search results, contradictions or overlapping prior work are reconciled, and remaining literature uncertainty is unlikely to materially change the RQs or experiment design.
- **D-04:** If evidence is insufficient, keep the relevant RQ or contribution provisional rather than forcing a freeze.
- **D-05:** For each claimed research gap, record: claimed gap -> supporting papers -> what they already do -> unresolved issue -> how HomeNet-AiSS addresses it -> experiment that tests it.

### Experiment Contract Freeze Rules
- **D-06:** Use a full experiment contract before detector, policy, deception, or adaptation implementation is treated as research-ready. The contract must lock, or explicitly document as unresolved with a downstream gate, dataset identity, dataset role, mappings and labels, split contract, feature contract, model contract, threshold contract, and response-policy contract. -- **Reversibility:** costly - Weakening this boundary would alter when downstream implementation can claim research readiness.
- **D-07:** Dataset identity must include exact dataset name, authoritative source, version/date/release where available, dataset hash or manifest where practical, and licensing/access notes where relevant.
- **D-08:** Each dataset or testbed source must have an explicit role: exploratory analysis, training, validation, final test, held-out attack-family/variant evaluation, and/or live edge/system evaluation.
- **D-09:** Mappings and labels must document device/device-class mapping, attack-family and attack-variant mapping, benign/malicious label rules, exclusions and filtering rules, and handling of unknown or ambiguous labels.
- **D-10:** The split contract must define train/validation/test strategy, held-out family/variant strategy, grouping constraints, duplicate/session/device leakage controls, no test-set reuse for threshold or hyperparameter selection, and the exact freeze point for final test data.
- **D-11:** The feature contract must define flow/session semantics, feature schema, units/types, directionality, timeout/window rules, categorical handling, missing-value handling, normalization/scaling procedure, and which split may fit preprocessing parameters.
- **D-12:** The model contract must define, for every retained model or baseline, model family, candidate configuration space, seed handling, determinism policy, model-selection procedure, validation criterion, and configuration freeze point before final test evaluation.
- **D-13:** The threshold contract must define threshold-selection procedure, validation data permitted for threshold selection, optimization objective if any, threshold freeze point, and the rule that the final test set must never select or tune thresholds.
- **D-14:** The response-policy contract must define policy inputs, baselines, action set, policy-cost/severity definitions where retained, parameter selection procedure, and policy freeze point before final evaluation.
- **D-15:** Exploratory scripts, schema probes, dataset inspection, feature feasibility checks, and dry-run pipelines are allowed before the full contract is frozen only when clearly marked `NON-FINAL`. Exploratory work must not tune against final test labels, select final thresholds from final test data, silently redefine features/labels/splits, produce publication claims, or be treated as the final experiment.
- **D-16:** If exploratory findings force a methodology change, update the Phase 0 contract explicitly before continuing and record the rationale and research impact.
- **D-17:** Major implementation may begin only after the relevant contract portions are frozen sufficiently that another researcher could reproduce the intended experiment without inferring hidden choices.

### Reproducibility Evidence Shape
- **D-18:** Use a strict evidence ledger for every publication-grade experiment. Mandatory traceability includes Experiment ID, research question, hypothesis, Git commit SHA, branch/ref where relevant, config files, dataset name/source/version, dataset hash or manifest, split ID/manifest, relevant device/class and attack family/variant mappings, random seeds, environment and hardware information, software/dependency versions, exact command or script entry point, start/end timestamp, raw stdout/stderr, raw predictions/events/system measurements, derived metrics, derived figures/tables, run status, failure reason/evidence if failed, and notes/interpretation kept separate from raw evidence. -- **Reversibility:** costly - Relaxing this later would weaken manuscript traceability and reproducibility evidence.
- **D-19:** Raw evidence must be immutable or append-only in practice and stored separately from derived outputs. Raw examples include predictions, packet/flow counters, latency samples, CPU/RAM samples, event logs, stdout, and stderr. Derived examples include aggregate metrics, confidence intervals, statistical tests, tables, and plots.
- **D-20:** Derived artifacts must be regenerable from preserved raw evidence and analysis code.
- **D-21:** Failed or invalid experiments must not be deleted or overwritten. Record status, failure/invalidity reason, useful partial outputs, and whether the run is excluded from final analysis and why. A rerun receives a new experiment ID unless the workflow explicitly supports immutable attempt IDs under one parent experiment.
- **D-22:** Before a publication-grade run, record `git rev-parse HEAD`, record `git status`, prefer a clean working tree, and if the tree is dirty document exactly why and capture the diff.
- **D-23:** Use experiment ID format `HN-AISS-<PHASE>-<YYYYMMDD>-<NNN>`, for example `HN-AISS-R1-20260820-001`.
- **D-24:** Each publication-grade run should have a directory equivalent to `experiments/<experiment-id>/` containing `manifest.yaml`, `config.yaml`, `git_commit.txt`, `environment.txt`, `dataset_hashes.txt` or `dataset_manifest.*`, `split_manifest.*`, `command.txt`, `stdout.log`, `stderr.log`, `raw/`, `derived/`, and `notes.md`. Exact filenames may evolve, but evidence categories must remain present.
- **D-25:** Every numerical result, figure, or table used in the manuscript must trace through paper artifact -> derived output -> raw evidence -> experiment manifest -> config/code commit/dataset manifest.

### Adaptation And Deception Gate
- **D-26:** Keep RQ3 provisional but gated. Deception/adaptation remains part of Phase 0 scientific design for now, but must not be treated as a confirmed contribution or research-ready implementation until its gates are locked. -- **Reversibility:** costly - Removing or confirming RQ3 changes downstream research design and comparator planning.
- **D-27:** RQ3 survives Research Lock only if the literature review establishes a defensible unresolved question around using confirmed adversarial/deception evidence to improve detection or response on unseen/held-out attack variants under the target constraints. If nearest prior work resolves the question, or if the experiment cannot be made leakage-safe and reproducible within capstone scope, revise or remove RQ3 explicitly.
- **D-28:** The working adaptation hypothesis is: using confirmed adversarial observations should improve performance against related held-out attack variants without materially increasing benign false-positive or false-containment rates. Do not assume this hypothesis is true.
- **D-29:** Confirmed-malicious criteria must be deterministic/auditable where practical before deception evidence can enter an adaptation experiment. Acceptable criteria may include interaction with an intentionally exposed honeypot-only service, controlled attack scenario with known source/destination and experiment ID, attack replay with known ground truth, or analyst-confirmed event under a documented procedure. Do not treat every anomalous flow or honeypot connection as automatically trustworthy malicious ground truth without a documented rule.
- **D-30:** Every deception-derived sample used for research must trace to experiment/session ID, timestamp, honeypot/profile version, source scenario, raw interaction/session log, feature-extraction version, resulting label, and adaptation run using the sample.
- **D-31:** Phase 0 must define a leakage-safe held-out adaptation design. An acceptable pattern is: attack family X has variants A/B available for initial evaluation/adaptation evidence, variant C held out from model selection, threshold tuning, adaptation, and policy tuning, evaluate C before adaptation, adapt using allowed confirmed adversarial evidence excluding C, and evaluate the same locked held-out target after adaptation. Any different design must be documented explicitly.
- **D-32:** The held-out adaptation target must not influence training, threshold selection, feature selection, hyperparameter tuning, ensemble weighting, policy parameters, or adaptation mechanism selection. If exploratory inspection contaminates the holdout, record the contamination and create a new clean holdout where possible.
- **D-33:** Preserve the separation between trusted benign normality learning and confirmed-malicious adversarial adaptation. Do not blindly merge malicious honeypot samples into Isolation Forest or Autoencoder benign normality training. If retraining the underlying normality model using malicious data is ever proposed, it requires a separate explicit experiment and justification.
- **D-34:** Before implementation, Phase 0 must state which component is allowed to adapt, such as threshold/calibration, attack-memory or secondary supervised model, ensemble weighting, response-policy parameters, or another justified mechanism.
- **D-35:** An adapted model/policy must not replace the baseline merely because attack recall improves. Acceptance criteria must consider both improvement on the intended held-out attack target and benign degradation/false-positive or false-containment change. Preserve negative results and reject adaptations that violate locked safety/performance criteria.
- **D-36:** Do not lock Cowrie itself as part of the scientific contribution during Phase 0. Cowrie, a lightweight HTTP emulator, or another controlled deception service are replaceable implementation choices. The scientific requirement is isolated deception environment, reproducible interaction capture, confirmed adversarial evidence, provenance, safe feature mapping, and leakage-safe adaptation evaluation.

### Agent Discretion
- Downstream researcher and planner may choose the exact document/file breakdown for Phase 0 artifacts, provided the artifacts preserve these decisions, remain methodology-neutral until locked, and do not treat implementation progress as research validation.

</decisions>

<canonical_refs>
## Canonical References

**Downstream agents MUST read these before planning or implementing.**

### Project Research Boundary
- `.planning/PROJECT.md` - Project purpose, current Phase 0 research-lock boundary, candidate contribution, target platform, safety and terminology constraints.
- `.planning/ROADMAP.md` - Phase 0 goal, requirements, success criteria, and gated implementation sequencing.
- `.planning/REQUIREMENTS.md` - Requirement IDs and acceptance expectations for research position, experiment contract, evaluation methodology, reproducibility evidence, safety/validity, and methodology-neutral foundations.
- `.planning/STATE.md` - Current project state, active decisions, deferred items, and known blockers.

### Repository Operating Rules
- `AGENTS.md` - Persistent repository-sync rule, GSD Ship terminology boundary, and constraints on commits, datasets, secrets, and research methodology drift.

### Codebase Maps
- `.planning/codebase/STRUCTURE.md` - Existing repository layout and where planning/runtime artifacts live.
- `.planning/codebase/TESTING.md` - Current verification reality: no root test runner is detected; targeted GSD smoke checks are the visible local verification pattern.
- `.planning/codebase/CONVENTIONS.md` - Markdown/workflow naming conventions and safe mutation expectations for GSD artifacts.

</canonical_refs>

<code_context>
## Existing Code Insights

### Reusable Assets
- GSD planning runtime: `.codex/gsd-core/bin/gsd-tools.cjs` can validate roadmap/phase state and record session updates.
- Planning artifact structure: `.planning/PROJECT.md`, `.planning/REQUIREMENTS.md`, `.planning/ROADMAP.md`, and `.planning/STATE.md` already hold the project-level research boundary and phase traceability.
- Codebase maps: `.planning/codebase/*.md` provide local structure, testing, and convention context for methodology-neutral planning.

### Established Patterns
- Phase artifacts live under `.planning/phases/{padded-phase}-{slug}/` and use padded file prefixes such as `00-CONTEXT.md`.
- Major GSD docs use Markdown with explicit phase/status metadata and clear success criteria.
- The repository currently has no canonical test runner; verification for planning-only increments should use targeted GSD/tooling checks unless later Phase 0 infrastructure adds tests.

### Integration Points
- Phase 0 planning should produce downstream research and plan files in `.planning/phases/00-research-lock-and-experiment-contract/`.
- State updates should go through `gsd-tools.cjs` handlers rather than direct manual edits to `.planning/STATE.md`.
- Future methodology-neutral foundations may introduce schema, fixture, manifest, and validation directories, but those are not part of this discussion artifact.

</code_context>

<specifics>
## Specific Ideas

- Literature matrix entries for claimed gaps should use the structure: claimed gap -> supporting papers -> what they already do -> unresolved issue -> how HomeNet-AiSS addresses it -> experiment that tests it.
- Publication-grade experiment IDs should follow `HN-AISS-<PHASE>-<YYYYMMDD>-<NNN>`.
- Publication-grade experiment directories should include, at minimum, manifest/config/provenance files, command/stdout/stderr logs, raw evidence, derived outputs, and separate notes.
- Example adaptation holdout pattern: variants A/B may be used for initial evaluation/adaptation evidence while variant C remains held out from model selection, threshold tuning, adaptation, and policy tuning, then is evaluated before and after adaptation.

</specifics>

<deferred>
## Deferred Ideas

None - discussion stayed within Phase 0 scope.

</deferred>

---

*Phase: 0-Research Lock and Experiment Contract*
*Context gathered: 2026-08-14*
