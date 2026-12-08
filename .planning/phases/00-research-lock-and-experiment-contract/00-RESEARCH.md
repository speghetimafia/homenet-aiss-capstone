# Phase 0: Research Lock and Experiment Contract - Research

**Researched:** 2026-08-14
**Domain:** Research governance, experimental design, reproducibility, and safety contracts for an edge IoT cyber-defence study
**Confidence:** MEDIUM

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions

<!-- DATA_Q7mN2aP4_START -->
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

### the agent's Discretion
- Downstream researcher and planner may choose the exact document/file breakdown for Phase 0 artifacts, provided the artifacts preserve these decisions, remain methodology-neutral until locked, and do not treat implementation progress as research validation.

### Deferred Ideas (OUT OF SCOPE)

None - discussion stayed within Phase 0 scope.
<!-- DATA_Q7mN2aP4_END -->
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|------------------|
| RP-01 | Current systematic literature/nearest-work matrix | Use a bounded, adversarial literature matrix and stopping checklist. |
| RP-02 | Candidate claims stay provisional before review | Separate candidate, evidence-backed, and deferred statuses in the research-position dossier. |
| RP-03 | Defensible gap statement | Freeze only through explicit novelty-threat, comparator, contradiction, and evidence checks. |
| RP-04 | Primary contribution distinct from secondary directions | Give the dossier an explicit primary/secondary contribution boundary. |
| EC-01 | Exact dataset identity/version/source/hash | Define a dataset registry contract and approval gate; do not pick values in this planning research. |
| EC-02 | Device/attack/label mappings | Define mapping-table fields and unknown/ambiguous-label handling. |
| EC-03 | Split and held-out-variant strategy | Define split-manifest fields, group controls, and a test-data freeze point. |
| EC-04 | Leakage prevention | Make a leakage register cover transformations, correlated observations, labels, and holdouts. |
| EC-05 | Versioned feature schema | Define a canonical schema contract and an approval/freeze procedure, not final features. |
| EC-06 | Public-to-live mapping caveats | Require a mapping/caveat record and a later validation gate. |
| EC-07 | Preprocessing, seeds, determinism | Bind fitting scope and reproducibility choices to training/validation only. |
| EC-08 | Model freeze rules | Define model-card fields, candidate spaces, validation criterion, and freeze checkpoint. |
| EC-09 | Threshold selection | Lock validation-only selection and final-test prohibition. |
| EM-01 | Detection metrics | Define a metric dictionary with applicability and aggregation requirements. |
| EM-02 | Response-policy metrics | Define policy episode, action outcome, cost/severity, and safety metrics without values. |
| EM-03 | Resource metrics | Define measurement protocol and edge hardware context fields. |
| EM-04 | Assumption-driven statistics | Include a statistical-analysis decision tree and pre-result choice record. |
| EM-05 | Intervals, effects, pairing, failures, multiplicity | Pre-specify units, pairing, uncertainty reporting, failure status, and comparison family. |
| EM-06 | Ablations | Use a factor/comparator matrix that preserves IF, AE, IF+AE, policy, deception, adaptation, and systems boundaries as candidates. |
| SV-01 | Threat model and isolated testbed | Create the safety/topology contract and human approval gate. |
| SV-02 | Consensus terminology | Enforce a terminology glossary and review rule. |
| SV-03 | OUI heuristic boundary | Require a provenance/precision disclaimer in the context-risk contract. |
| SV-04 | Accurate BLOCK/CONTAIN language | Define action semantics without treating firewall DROP as VLAN isolation. |
| SV-05 | Separate benign learning from adaptation | Encode data-flow boundaries and an exception approval path. |
| SV-06 | Passive capture preference | Make passive gateway/bridge or SPAN/mirror the approved topology default. |
| SV-07 | Confirmed-malicious provenance | Define evidence criteria and chain-of-custody fields before any adaptation. |
| MF-05 | Ship ≠ research validation | Record engineering acceptance, research-gate disposition, and hypothesis outcome as separate fields. |
</phase_requirements>

## Project Constraints (from AGENTS.md)

- Use the GSD workflow only when explicitly requested; this request is an explicit Phase 0 GSD research request. [VERIFIED: AGENTS.md:4-8]
- After this verified scoped deliverable, run verification, review the scoped diff, commit only intended changes, push the current branch to `origin`, and report branch, SHA, verification, and working-tree status. [VERIFIED: AGENTS.md:13-25]
- Do not force-push, commit secrets or large raw datasets/PCAPs/model binaries, overwrite failed experiment evidence, or silently change methodology. [VERIFIED: AGENTS.md:27-33]
- Preserve publication-grade traceability to experiment ID, commit, config, dataset/version/hash, seed, environment, and raw outputs. [VERIFIED: AGENTS.md:35-37]
- Treat GSD “Ship” as acceptance-criteria completion only; it does not establish a research gate, hypothesis, or paper claim. [VERIFIED: AGENTS.md:39-41]

## Summary

Phase 0 is a governance-and-contract phase, not a detector, policy, data-ingestion, deception, or actuation build. Its plan should create reviewable artifacts that make every later scientific choice explicit, including a way to leave an item provisional or deferred. This aligns with the locked boundary: “Phase 0 delivers research-foundation artifacts only” and “does not deliver research-ready detector, policy, network-control, deception, or adaptation implementation.” [VERIFIED: .planning/phases/00-research-lock-and-experiment-contract/00-CONTEXT.md:7-10]

The phase should be organized around two hard decision gates. First, a literature/nearest-work dossier establishes whether final RQs, hypotheses, gaps, and contribution claims can be frozen. Second, an experiment contract establishes exactly what must be decided before each downstream capability may be called research-ready. NIST describes a scientific workflow as the processes and relevant data needed to reproduce and validate an experiment, including tools, parameters, inputs, assumptions, and provenance. [CITED: https://www.nist.gov/programs-projects/scientific-workflow]

The planner should deliberately avoid prematurely selecting datasets, numerical thresholds, hyperparameters, or feature definitions. Instead, build schemas, registers, templates, validators, fixtures, and decision records that capture future approved choices. This preserves the project’s stated requirement that the candidate contribution remains provisional and prevents methodology drift. [VERIFIED: .planning/PROJECT.md:5-7]

**Primary recommendation:** Plan Phase 0 as a small, validated research-governance system: literature-lock dossier → experiment-contract schemas → safety/validity contract → gate register, with explicit human approval checkpoints for costly locks and RQ3 disposition.

## Architectural Responsibility Map

| Capability | Primary Tier | Secondary Tier | Rationale |
|------------|-------------|----------------|-----------|
| Literature and research-position lock | Repository / research governance | Human review | Claims require documented evidence and reviewer judgment, not runtime code. |
| Dataset, mapping, split, feature, model, threshold, and policy contracts | Repository / experiment configuration | Validation tooling | These are versioned methodological records that later code consumes. |
| Leakage controls and evaluation protocol | Analysis / experiment harness | Repository governance | The protocol specifies permitted data use before model or policy execution. |
| Evidence ledger and Ship/research separation | Repository / reproducibility tooling | Human review | Provenance is captured by artifacts; status interpretation remains auditable. |
| Isolated topology and action semantics | Testbed / network operations | Repository safety contract | The contract constrains later testbed actions; it does not implement network control. |
| Deception/adaptation disposition | Research governance | Analysis / experiment harness | RQ3 is a literature-and-design gate before any implementation choice. |

## Standard Stack

### Core

No new external package is justified for Phase 0. Use version-controlled Markdown, YAML/JSON contracts, JSON Schema or an equivalent declarative schema format, and the existing GSD/Node runtime. The repository currently contains planning/runtime scaffolding rather than HomeNet-AiSS implementation. [VERIFIED: .planning/PROJECT.md:15-19]

| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| Existing GSD Node runtime | repository-provided | Validate phase state and commit planning artifacts | Existing repository integration point; avoid adding tooling before the methodology contract identifies a concrete need. [VERIFIED: .planning/phases/00-research-lock-and-experiment-contract/00-CONTEXT.md:89-102] |
| Markdown + YAML/JSON | format, not package | Human-reviewable dossiers and machine-validatable contract records | Separates research prose from structured decisions without binding the implementation stack. [ASSUMED] |

### Supporting

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| None selected | — | Do not install a data/ML/security package in Phase 0 merely to create contracts | Add only after the contract identifies a concrete implementation need and package legitimacy is audited. [VERIFIED: .planning/phases/00-research-lock-and-experiment-contract/00-CONTEXT.md:23-35] |

### Alternatives Considered

| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| Repository-owned declarative contracts | A database or experiment-tracking platform | Adds operational and methodological commitment before dataset, experiment, and deployment decisions are locked. [ASSUMED] |

**Installation:** No external packages in this phase.

## Architecture Patterns

### System Architecture Diagram

```text
Literature sources ──> Literature matrix ──> Research-position dossier
                              │                       │
                              │                       ├─> RQ/contribution status: provisional | frozen | deferred
                              ▼                       │
Candidate datasets/testbed ─> Dataset + mapping registry ─┐
Candidate features/models ─> Feature/model/threshold contracts ├─> Experiment contract
Safety constraints ────────> Threat model + topology/action glossary ┘          │
                                                                                ▼
                         Contract validators + review checklists ──> Gate register
                                                                                │
             ┌──────────────────────────────────────────────────────────────────┴───────────────────┐
             ▼                                                                                      ▼
     Approved downstream research-ready work                                            Explicitly deferred/provisional work
```

The diagram is a document-and-decision flow, deliberately not an implementation pipeline. It makes the literature and contract gates the only route to downstream research-ready work. [VERIFIED: .planning/ROADMAP.md:18-30]

### Recommended Project Structure

```text
research/
├── literature/             # Matrix, search/stopping log, nearest-work dossiers
├── position/               # Provisional/frozen RQs, hypotheses, gaps, contribution status
├── contracts/              # Dataset, mapping, split, feature, model, threshold, policy records
├── evaluation/             # Metric dictionary, statistical-analysis and ablation protocol
├── safety/                 # Threat model, topology, action semantics, terminology glossary
└── gates/                  # Gate register, approval evidence, deferrals, change log
schemas/                    # Versioned validation schemas for structured contract records
fixtures/                   # Non-final example records used only to validate schemas
```

The exact file breakdown is discretionary, but it must preserve decisions, stay methodology-neutral, and avoid treating implementation progress as research validation. [VERIFIED: .planning/phases/00-research-lock-and-experiment-contract/00-CONTEXT.md:60-61]

### Pattern 1: Status-bearing research position dossier

**What:** Keep candidate contribution, research gap, RQs, and hypotheses as separate records with a status (`provisional`, `frozen`, or `deferred`) and links to the literature matrix, novelty threats, comparators, and approval decision.

**When to use:** From the first literature record through the freeze review. Never replace a provisional statement with a final claim merely because it is an attractive candidate.

**Example:**

```yaml
# Methodology-neutral skeleton; identifiers/status vocabulary must be confirmed in the Phase 0 schema. [ASSUMED]
claim_id: candidate-rq2
status: provisional
literature_matrix_refs: []
novelty_threats: []
meaningful_comparator: null
freeze_decision: pending
```

The required gap chain is “claimed gap -> supporting papers -> what they already do -> unresolved issue -> how HomeNet-AiSS addresses it -> experiment that tests it.” [VERIFIED: .planning/phases/00-research-lock-and-experiment-contract/00-CONTEXT.md:17-21]

### Pattern 2: Contract-first experiment design

**What:** Use separate but linked records for dataset identity/role, mappings and labels, split/leakage controls, canonical feature schema, preprocessing, model configuration space, threshold procedure, response policy, metrics/statistics, and freeze decisions.

**When to use:** Before downstream detector, policy, deception, or adaptation work is research-ready. Mark any incomplete record as unresolved and link it to a downstream gate rather than filling it with guesses.

**Example:**

```yaml
# Methodology-neutral skeleton; no dataset, feature, threshold, or model value is selected here. [ASSUMED]
contract_status: unresolved
dataset_registry_ref: null
split_manifest_ref: null
feature_schema_ref: null
preprocessing_fit_scope: training_only
threshold_selection_scope: validation_only
final_test_selection_allowed: false
```

Scikit-learn’s official guidance says to split before preprocessing, learn transformations only from training data, and never use test data to make model choices. [CITED: https://scikit-learn.org/stable/common_pitfalls.html]

### Pattern 3: Gate register rather than implied readiness

**What:** Record each gate’s dependencies, evidence links, decision authority, status, downstream work it unlocks, and reversal/change procedure.

**When to use:** For literature freeze, contract freeze, safety approval, final-test freeze, RQ3 survival/deferment, and each downstream research-readiness decision.

**Anti-Patterns to Avoid**

- **A “final” experiment document with blanks silently filled by code:** keep unresolved items visible and blocking.
- **One mixed policy/detector/adaptation configuration:** it prevents leakage and ablation review from seeing which choices changed.
- **A checklist with no evidence pointers:** a reviewer cannot tell a completed item from a claim.
- **Writing research results in Phase 0:** no experiment results exist; only protocol and evidence requirements are in scope.

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Evidence provenance | An informal lab notebook or mutable results folder | Structured manifest/evidence-ledger contract plus immutable/raw-vs-derived separation | Reproducibility requires tools, parameters, inputs, assumptions, and provenance sufficient to validate results. [CITED: https://www.nist.gov/programs-projects/scientific-workflow] |
| Leakage safety | A prose-only promise not to look at test data | Split manifest, fit-scope fields, final-test lock, and validator/checklist | Transform fitting, feature selection, and tuning can leak even when test evaluation appears separate. [CITED: https://scikit-learn.org/stable/common_pitfalls.html] |
| Statistical claim selection | Choose tests after inspecting favorable results | Pre-result statistical decision record with comparison family and assumptions | Multiple pairwise comparisons alter the overall confidence level; NIST documents preselection and correction procedures. [CITED: https://www.itl.nist.gov/div898/handbook/prc/section4/prc47.htm] |
| Testbed safety boundary | Ad hoc live-network actions | Scoped test plan, topology/action contract, reviewer approval, and rollback requirements | NIST SP 800-115 treats security testing as a planned process with scope, logistics, and data-handling requirements. [CITED: https://csrc.nist.gov/pubs/sp/800/115/final] |

**Key insight:** Phase 0 should automate contract completeness and traceability, not automate scientific judgment or invent final methodological values.

## Common Pitfalls

### Pitfall 1: Premature research freeze

**What goes wrong:** Candidate novelty becomes a final contribution before nearest work, contradictions, and comparators are documented.

**How to avoid:** Make a gate validator require the locked literature stopping criteria and a human freeze decision; otherwise retain `provisional` status. [VERIFIED: .planning/phases/00-research-lock-and-experiment-contract/00-CONTEXT.md:17-21]

### Pitfall 2: Final-test leakage by preprocessing or selection

**What goes wrong:** Scaling, imputation, feature selection, model configuration, or thresholds are fitted or chosen using final-test information.

**How to avoid:** Freeze the split before fitting; bind every fit-producing step to training data and every selection step to validation data; record the final-test freeze point. [CITED: https://scikit-learn.org/stable/common_pitfalls.html]

### Pitfall 3: Treating public and live traffic as interchangeable

**What goes wrong:** Schema and distribution differences invalidate claims without a documented mapping.

**How to avoid:** Require a public-to-live mapping/caveat record and a later validation gate; do not accept “same feature name” as equivalence. [VERIFIED: .planning/REQUIREMENTS.md:23-24]

### Pitfall 4: Overstated safety and uncertainty language

**What goes wrong:** Detector agreement is called calibrated confidence; OUI data is described as exact CVE/CVSS evidence; firewall DROP is called VLAN isolation.

**How to avoid:** Treat the terminology glossary as a required contract artifact and block unsafe/overclaiming words in review. [VERIFIED: .planning/REQUIREMENTS.md:49-54]

### Pitfall 5: Adaptation contamination

**What goes wrong:** A held-out attack variant influences adaptation choices or malicious deception samples enter benign normality training.

**How to avoid:** Specify before implementation what may adapt, retain an untouched variant, and preserve separation between trusted-benign learning and adversarial adaptation. [VERIFIED: .planning/phases/00-research-lock-and-experiment-contract/00-CONTEXT.md:53-57]

### Pitfall 6: Engineering completion becomes a paper claim

**What goes wrong:** “Ship” or a passing schema test is reported as evidence that a research gate passed or a hypothesis is supported.

**How to avoid:** Store three separate statuses: engineering acceptance, research-gate disposition, and hypothesis outcome. [VERIFIED: AGENTS.md:35-41]

## Code Examples

Verified patterns from official sources:

### Training-only preprocessing boundary

```python
# Source: https://scikit-learn.org/stable/common_pitfalls.html
# Illustrative contract behavior; no repository package is selected in Phase 0. [ASSUMED]
transformer.fit(train_features)
train_ready = transformer.transform(train_features)
validation_ready = transformer.transform(validation_features)
final_test_ready = transformer.transform(final_test_features)
```

The contract must ensure `fit` is never applied to validation or final-test data. [CITED: https://scikit-learn.org/stable/common_pitfalls.html]

### Reproducibility evidence chain

```text
paper artifact
  -> derived metric/table/figure
  -> preserved raw output
  -> experiment manifest + command + environment
  -> code commit + configuration + dataset/split manifest
```

This is directly consistent with the project’s required manuscript traceability chain. [VERIFIED: .planning/phases/00-research-lock-and-experiment-contract/00-CONTEXT.md:37-45]

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| One holdout reused for tuning and reported performance | Explicit train/validation/test separation, or nested CV when optimizing hyperparameters | Current scikit-learn guidance | Prevents optimistically biased model-selection evaluation. [CITED: https://scikit-learn.org/stable/auto_examples/model_selection/plot_nested_cross_validation_iris.html] |
| Mutable experiment folders with undocumented manual steps | Versioned workflow/provenance records that retain tools, parameters, inputs, assumptions, and data | Current NIST reproducibility framing | Lets another researcher reproduce and validate the procedure. [CITED: https://www.nist.gov/programs-projects/scientific-workflow] |

**Deprecated/outdated:**

- Treating a single reported score as sufficient evidence: Phase 0 requires predeclared aggregation, intervals/effect estimates, paired comparisons where valid, and multiple-comparison handling. [VERIFIED: .planning/REQUIREMENTS.md:31-36]

## Assumptions Log

| # | Claim | Section | Risk if Wrong |
|---|-------|---------|---------------|
| A1 | Markdown plus YAML/JSON is sufficient as the Phase 0 contract representation. | Standard Stack | A later need for a stronger schema or workflow tool could require migration. |
| A2 | The suggested `research/`, `schemas/`, and `fixtures/` structure is an appropriate artifact layout. | Architecture Patterns | Naming/location may conflict with later repository conventions; preserve the required categories even if paths change. |
| A3 | `provisional`, `frozen`, and `deferred` are suitable status vocabulary. | Architecture Patterns | The project may need a different controlled vocabulary; validate it before encoding. |
| A4 | A formal approval checkpoint is required for costly phase locks. | Summary / Architecture Patterns | Project governance might use documented sign-off in another form; planner must preserve an auditable decision either way. |

## Open Questions

1. **Which exact primary papers and datasets satisfy the literature and data gates?**
   - What we know: Candidate areas and candidate datasets are scoped, but the phase forbids hard-coding final choices before review. [VERIFIED: .planning/PROJECT.md:79-96]
   - What's unclear: Nearest work, novelty threats, authoritative releases/hashes/licenses, and the final defensible gap.
   - Recommendation: Make literature and dataset selection explicit Phase 0 tasks with human review checkpoints; do not create result claims.

2. **Does RQ3 survive?**
   - What we know: The working adaptation hypothesis is provisional and requires leakage-safe, provenance-safe design. [VERIFIED: .planning/phases/00-research-lock-and-experiment-contract/00-CONTEXT.md:47-58]
   - What's unclear: Whether literature leaves a defensible unresolved question inside capstone scope.
   - Recommendation: Treat `survives` and `deferred` as equally valid contract outcomes.

3. **Which concrete schema validator/test framework should later foundations use?**
   - What we know: There is no root test runner or package manifest in the checkout. [VERIFIED: .planning/codebase/TESTING.md:5-13]
   - What's unclear: Whether Phase 0 needs executable schema tests immediately or only schema acceptance examples, before Phase 1 establishes the foundation.
   - Recommendation: Plan a minimal validation approach against fixtures only if needed to demonstrate Phase 0 contracts; avoid adding a broad implementation stack.

## Environment Availability

| Dependency | Required By | Available | Version | Fallback |
|------------|-------------|-----------|---------|----------|
| Git | versioned research artifacts and commit provenance | ✓ | 2.55.0 | — |
| Node.js | existing GSD validation/commit tooling | ✓ | v26.7.0 | — |
| Python | future experiment tooling only; not required to execute Phase 0 research | ✓ | 3.14.7 | defer environment pinning to Phase 1 contract foundation |
| Docker / Compose | future isolated testbed/environment work only | ✓ | Docker 29.7.2 / Compose 5.4.0 | defer testbed creation to later gated phase |

**Missing dependencies with no fallback:** None for Phase 0 planning/research.

**Missing dependencies with fallback:** None detected.

## Validation Architecture

### Test Framework

| Property | Value |
|----------|-------|
| Framework | None detected — this checkout has no root test runner. [VERIFIED: .planning/codebase/TESTING.md:5-13] |
| Config file | none — see Wave 0 |
| Quick run command | `node .codex/gsd-core/bin/gsd-tools.cjs query init.phase-op 0` |
| Full suite command | No canonical suite exists; execute targeted schema/document validation introduced by the plan, then run `git diff --check`. |

### Phase Requirements → Test Map

| Req ID | Behavior | Test Type | Automated Command | File Exists? |
|--------|----------|-----------|-------------------|-------------|
| RP-01–RP-04 | Dossier/matrix contains required fields and no frozen claim lacks evidence links | schema + document lint | planner-defined validator against fixtures | ❌ Wave 0 |
| EC-01–EC-09 | Contract records contain required identity, mapping, split, leakage, feature, model, and threshold fields | schema validation | planner-defined validator against fixtures | ❌ Wave 0 |
| EM-01–EM-06 | Evaluation protocol declares metrics, aggregation, statistics, and ablations | schema + document lint | planner-defined validator against fixtures | ❌ Wave 0 |
| SV-01–SV-07 | Threat model/topology/terminology/adaptation boundaries are explicit | schema + prohibited-term lint | planner-defined validator against fixtures | ❌ Wave 0 |
| MF-05 | Engineering, research-gate, and hypothesis status are distinct | document lint | planner-defined validator against fixture/status record | ❌ Wave 0 |

### Sampling Rate

- **Per task commit:** targeted document/schema validation plus `git diff --check`.
- **Per wave merge:** all Phase 0 validators and `node .codex/gsd-core/bin/gsd-tools.cjs query init.phase-op 0`.
- **Phase gate:** human review confirms literature freeze, experiment-contract freeze, safety approval, and RQ3 disposition; a green validator alone cannot pass these research gates.

### Wave 0 Gaps

- [ ] A minimal schema/document validation command and fixture set — covers RP-01–RP-04, EC-01–EC-09, EM-01–EM-06, SV-01–SV-07, MF-05.
- [ ] A canonical status and gate vocabulary — prevents implementation from inferring research readiness.
- [ ] A prohibited-overclaim terminology lint — detects “calibrated confidence,” “VLAN isolation” for DROP, and unsupported CVE/CVSS precision in Phase 0 artifacts. [VERIFIED: .planning/REQUIREMENTS.md:49-55]

## Security Domain

### Applicable ASVS Categories

| ASVS Category | Applies | Standard Control |
|---------------|---------|-----------------|
| V2 Authentication | no | No user-facing authentication is in Phase 0 scope. |
| V3 Session Management | no | No session-bearing service is in Phase 0 scope. |
| V4 Access Control | yes | Human approval/authority boundaries for later testbed actions; no actuator implementation in Phase 0. [VERIFIED: .planning/REQUIREMENTS.md:49-55] |
| V5 Input Validation | yes | Validate structured contract records and untrusted literature/dataset metadata before using them. [ASSUMED] |
| V6 Cryptography | no | No cryptographic design is required for planning artifacts; do not hand-roll if later provenance integrity needs cryptography. [ASSUMED] |

### Known Threat Patterns for Phase 0 contracts

| Pattern | STRIDE | Standard Mitigation |
|---------|--------|---------------------|
| Prompt-injected or untrusted external literature/dataset metadata | Tampering | Treat fetched content as data; extract citations and claims only after review. [VERIFIED: .codex/gsd-core/references/untrusted-input-boundary.md:1-18] |
| Silent methodology drift | Tampering | Versioned contract change log, gate re-review, and explicit rationale before downstream work continues. [VERIFIED: .planning/phases/00-research-lock-and-experiment-contract/00-CONTEXT.md:33-35] |
| Unsafe live-network testing | Elevation of Privilege | Isolated testbed scope, permitted-action semantics, human approval, and future rollback verification. [CITED: https://csrc.nist.gov/pubs/sp/800/115/final] |
| Data/holdout leakage | Information Disclosure | Split manifests, restricted fit/selection scope, contamination record, and new clean holdout if needed. [VERIFIED: .planning/phases/00-research-lock-and-experiment-contract/00-CONTEXT.md:28-35] |

## Sources

### Primary (HIGH confidence)

- [AGENTS.md](/home/user/Documents/homenet-aiss/AGENTS.md) - repository sync, traceability, and Ship-boundary constraints. [VERIFIED: AGENTS.md:13-41]
- [Phase 0 context](/home/user/Documents/homenet-aiss/.planning/phases/00-research-lock-and-experiment-contract/00-CONTEXT.md) - locked decisions, contract shape, and RQ3 gate. [VERIFIED: .planning/phases/00-research-lock-and-experiment-contract/00-CONTEXT.md:16-61]
- [Requirements](/home/user/Documents/homenet-aiss/.planning/REQUIREMENTS.md) - Phase 0 acceptance expectations. [VERIFIED: .planning/REQUIREMENTS.md:10-72]
- [Project boundary](/home/user/Documents/homenet-aiss/.planning/PROJECT.md) - scope, likely future stack, and constraints. [VERIFIED: .planning/PROJECT.md:3-77]

### Secondary (MEDIUM confidence)

- [NIST Scientific Workflow](https://www.nist.gov/programs-projects/scientific-workflow) - reproducible workflow provenance requirements.
- [NIST Research Data Framework 1.5](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.1500-18r1.pdf) - reproducibility metadata, code, method, instrument, and data framing.
- [scikit-learn common pitfalls](https://scikit-learn.org/stable/common_pitfalls.html) - train-only preprocessing and test-set leakage controls.
- [scikit-learn nested cross-validation](https://scikit-learn.org/stable/auto_examples/model_selection/plot_nested_cross_validation_iris.html) - separation of hyperparameter optimization from generalization estimation.
- [NIST SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final) - planned, scoped security testing and assessment processes.
- [NIST paired observations](https://www.itl.nist.gov/div898/handbook/prc/section3/prc311.htm) and [multiple comparisons](https://www.itl.nist.gov/div898/handbook/prc/section4/prc47.htm) - pairing, intervals, and multiplicity guidance.

### Tertiary (LOW confidence)

- None.

## Metadata

**Confidence breakdown:**

- Standard stack: HIGH - Phase 0 must not install packages; this follows the locked methodology-neutral scope and existing repository tooling.
- Architecture: HIGH - Artifact and gate responsibilities are directly constrained by Phase 0 decisions and requirements.
- Pitfalls: MEDIUM - Core leakage/reproducibility/safety patterns are supported by official sources; domain-specific literature outcomes remain intentionally unresolved.

**Research date:** 2026-08-14
**Valid until:** Literature/dataset/research-position findings require refresh at execution; methodology guidance is stable for 30 days.
