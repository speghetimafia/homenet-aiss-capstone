# Phase 0: Research Lock and Experiment Contract - Pattern Map

**Mapped:** 2026-08-14
**Files analyzed:** 9
**Analogs found:** 8 / 9

## File Classification

| New/Modified File | Role | Data Flow | Closest Analog | Match Quality |
|---|---|---|---|---|
| `research/literature/literature-matrix.md` | research record | transform | `.planning/REQUIREMENTS.md` | role-match |
| `research/position/research-position.md` | research record | transform | `.planning/PROJECT.md` | role-match |
| `research/contracts/experiment-contract.yaml` | config/contract | transform | `.planning/config.json` | partial-match |
| `research/evaluation/evaluation-protocol.md` | protocol document | transform | `.planning/REQUIREMENTS.md` | role-match |
| `research/safety/safety-validity-contract.md` | safety contract | transform | `.planning/PROJECT.md` | role-match |
| `research/gates/gate-register.md` | gate/status register | state-transition | `.planning/STATE.md` | role-match |
| `schemas/research-contract.schema.json` | schema/config | validation | `gsd-core/bin/shared/config-schema.manifest.json` | partial-match |
| `fixtures/research-contract.valid.yaml` | fixture/config | transform | no close analog | none |
| `scripts/validate-phase0-contract.cjs` | validation utility / CLI | file-I/O | `scripts/changeset/lint.cjs` and `scripts/lib/cli-exit.cjs` | role-match |

Paths are repository-root relative. The `research/`, `schemas/`, `fixtures/`, and `scripts/` layout is inferred from the recommended Phase 0 structure in `00-RESEARCH.md` lines 176-190 and its Wave 0 validation requirements (lines 374-405); no application/runtime implementation is in scope.

## Pattern Assignments

### `research/literature/literature-matrix.md` (research record, transform)

**Analog:** `.planning/REQUIREMENTS.md` (lines 7-103)

**Heading and traceability pattern:** organize a durable Markdown record by responsibility area, then enumerate reviewable identifiers rather than prose-only claims.

```markdown
## v1 Requirements

Requirements for the Phase 0 / research-foundation scope. Major detector,
decision-policy, live network-control, deception, and adaptation implementation
must not be treated as research-ready until the relevant Phase 0 gates pass.

### Research Position

- [ ] **RP-01**: The project has a systematic/current literature matrix ...
```

**Copy for Phase 0:** give each matrix row a stable paper/reference ID and the locked gap chain: claimed gap → supporting papers → what they already do → unresolved issue → HomeNet-AiSS response → experiment that tests it. Retain contradictory or novelty-threatening work as first-class records; do not convert absence of a paper into evidence of a gap.

---

### `research/position/research-position.md` (research record, transform)

**Analog:** `.planning/PROJECT.md` (lines 1-37, 71-96)

**Scope/status pattern:** lead with project identity, current phase boundary, core value, and explicit active vs out-of-scope sections.

```markdown
# HomeNet-AiSS

## What This Is

... The project is currently in **Phase 0: Research Lock**. Major detector,
policy, network-control, deception, and adaptation implementation must not begin
until the research position, methodology, datasets, feature schema, metrics,
experiment protocol, and reproducibility requirements are explicitly locked.

## Core Value

Produce defensible, reproducible evidence for whether ...
```

**Copy for Phase 0:** model candidate gap, RQs, hypotheses, primary contribution, and secondary directions as separately identified entries with `provisional | frozen | deferred` status and evidence/comparator/approval links. Preserve the distinction between a candidate and a defensible final claim.

---

### `research/contracts/experiment-contract.yaml` (config/contract, transform)

**Analog:** `.planning/config.json` (lines 1-29) and `00-RESEARCH.md` (lines 212-231)

**Structured-record pattern:** use a small versioned declarative object, with explicit status and references instead of inferred defaults.

```yaml
# Methodology-neutral skeleton; no dataset, feature, threshold, or model value is selected here.
contract_status: unresolved
dataset_registry_ref: null
split_manifest_ref: null
feature_schema_ref: null
preprocessing_fit_scope: training_only
threshold_selection_scope: validation_only
final_test_selection_allowed: false
```

**Copy for Phase 0:** retain separate linked sections for dataset identity/role; mappings/labels; split and leakage controls; feature/preprocessing; model, seed, and determinism policy; threshold policy; response policy; final-test freeze; public-to-live caveats; and RQ3 adaptation disposition. An unresolved value must carry a downstream gate, not a guessed final choice.

---

### `research/evaluation/evaluation-protocol.md` (protocol document, transform)

**Analog:** `.planning/REQUIREMENTS.md` (lines 35-48)

**Checklist pattern:** make every evaluation concern independently reviewable and preserve applicability language.

```markdown
### Evaluation Methodology

- [ ] **EM-01**: Detection metrics include precision, recall/TPR, FPR, F1,
  confusion matrix, and PR-AUC and/or ROC-AUC where appropriate.
- [ ] **EM-04**: Statistical tests are chosen according to data and experiment
  assumptions, not merely to obtain significance.
```

**Copy for Phase 0:** document metric definitions/units, aggregation unit, pairing, intervals/effects, multiplicity, missing/failed-run treatment, and candidate ablation factors. State that preprocessing is fitted only on training data and selection/tuning is validation-only; final-test data cannot choose thresholds, features, parameters, or policies.

---

### `research/safety/safety-validity-contract.md` (safety contract, transform)

**Analog:** `.planning/PROJECT.md` (lines 37-64) and `.planning/REQUIREMENTS.md` (lines 57-66)

**Boundary pattern:** state prohibited claims/actions alongside the permitted research boundary.

```markdown
### Safety & Validity

- [ ] **SV-02**: IF/AE agreement is described as detector consensus, model
  agreement, or reliability proxy, not calibrated confidence unless experimentally validated.
- [ ] **SV-04**: `iptables`/`nftables` DROP is documented as BLOCK/CONTAIN,
  not VLAN isolation.
- [ ] **SV-05**: Trusted-benign normality learning remains separate from
  adversarial adaptation unless an explicit approved experiment justifies otherwise.
```

**Copy for Phase 0:** specify threat model, isolated topology, preferred passive capture, allowed action semantics, prohibited terminology, OUI/CVE precision caveat, confirmed-malicious criteria, provenance fields, and trusted-benign/adversarial separation. Do not name Cowrie as a scientific requirement.

---

### `research/gates/gate-register.md` (gate/status register, state-transition)

**Analog:** `.planning/STATE.md` (lines 1-87) and `00-VALIDATION.md` (lines 54-76)

**Decision-status pattern:** use named fields/checklists and record blockers explicitly; validation status cannot silently imply human approval.

```markdown
## Validation Sign-Off

- [ ] All tasks have automated verify commands or Wave 0 dependencies.
- [ ] Sampling continuity: no 3 consecutive tasks without automated verify or explicit manual gate.
- [ ] Wave 0 covers all missing validator and fixture references.

**Approval:** pending
```

**Copy for Phase 0:** one row/section per literature freeze, experiment-contract freeze, final-test freeze, safety approval, and RQ3 survive/defer decision. Include dependencies, evidence links, decision authority, status, unlocked work, change/reversal process, date, and rationale. Maintain separate engineering acceptance, research-gate disposition, and hypothesis outcome fields.

---

### `schemas/research-contract.schema.json` (schema/config, validation)

**Analog:** `gsd-core/bin/shared/config-schema.manifest.json` (lines 1-120)

**Declarative-schema pattern:** keep field definitions and validity constraints in a versioned data file, separate from the consumer/validator. The repository’s current schema manifest is the closest structured validation artifact, but it targets runtime configuration rather than research contracts.

**Copy for Phase 0:** define required record identity/status fields and controlled vocabularies; require explicit `null`/`unresolved` plus a gate reference where final values are intentionally unknown. Keep schema values methodology-neutral—no dataset, feature, threshold, hyperparameter, or detector winner is selected here.

---

### `fixtures/research-contract.valid.yaml` (fixture/config, transform)

**Analog:** none

**Use research pattern:** `00-RESEARCH.md` lines 401-405 requires a minimal fixture set, and lines 201-231 provide non-final status-bearing and contract-first skeletons. Create an explicitly `NON-FINAL` example exercising every required contract branch without recording research results or final methodology choices.

**Planner note:** the fixture must never be interpreted as an approved dataset/model/policy record or used for final-test selection.

---

### `scripts/validate-phase0-contract.cjs` (validation utility / CLI, file-I/O)

**Analog:** `scripts/changeset/lint.cjs` (lines 1-28, 126-175) and `scripts/lib/cli-exit.cjs` (lines 1-51)

**Imports and entrypoint pattern:** CommonJS, strict mode, direct local imports, and a guarded CLI entrypoint that remains importable for targeted checks.

```javascript
'use strict';

const { runMain } = require('../lib/cli-exit.cjs');

if (require.main === module) runMain(main);

module.exports = { evaluateLint, LINT_REASON, OPT_OUT_LABEL, isUserFacing, isFragment, DEFAULT_BASE };
```

**Structured failure/output pattern:** collect all validation failures, emit actionable stderr entries, and return a numeric status rather than exiting from core logic.

```javascript
process.stderr.write(`\nERROR changeset-lint: ${verdict.reason}\n`);
process.stderr.write(`The following .changeset fragment(s) failed content validation:\n`);
for (const f of verdict.failures) {
  const detail = f.detail !== undefined ? ` (${f.detail})` : '';
  process.stderr.write(`  ${f.file}: ${f.reason}${detail}\n`);
}
return verdict.ok ? 0 : 1;
```

**Error wrapper pattern:** keep unexpected stack output and expected error exit codes centralized.

```javascript
function runMain(main) {
  Promise.resolve()
    .then(() => main())
    .then((code) => {
      if (typeof code === 'number') process.exitCode = code;
    })
    .catch((err) => {
      process.stderr.write(`${err && err.stack ? err.stack : String(err)}\n`);
      process.exitCode = 1;
    });
}
```

**Copy for Phase 0:** expose a pure validation function for the fixture/schema/document checks, then a thin `main()` for paths and output. Validate prohibited overclaims and the required separation of engineering/research/hypothesis statuses. Do not add a package or broad test framework solely for this phase.

## Shared Patterns

### Markdown contract structure and metadata

**Sources:** `00-CONTEXT.md` lines 1-10; `.planning/PROJECT.md` lines 1-37; `.planning/REQUIREMENTS.md` lines 7-15.

Use an H1 title, date/status metadata directly below it, explicit responsibility headings, stable identifiers, and a clear scope fence. Major records must retain reviewable statuses rather than narrating finality in prose.

### Methodology neutrality and explicit unknowns

**Sources:** `00-RESEARCH.md` lines 212-231; `00-CONTEXT.md` decisions D-06 through D-17.

```yaml
contract_status: unresolved
dataset_registry_ref: null
split_manifest_ref: null
feature_schema_ref: null
preprocessing_fit_scope: training_only
threshold_selection_scope: validation_only
final_test_selection_allowed: false
```

Apply to all contract/schema/fixture artifacts. Use a visible unresolved status plus downstream gate rather than selecting unsupported values.

### Validation and human gates are distinct

**Sources:** `00-VALIDATION.md` lines 54-76; `00-RESEARCH.md` lines 395-405.

```markdown
| Literature freeze approval | RP-01-RP-04 | Determining novelty threats and sufficiency of literature evidence requires reviewer judgment | Review the literature matrix, nearest-work dossier, contradiction register, and freeze decision record before marking any RQ/gap/contribution frozen |
```

Automated validation may establish artifact completeness and prohibited-term compliance; it must not mark a literature/contract/safety/RQ3 research gate approved.

### CommonJS CLI safety

**Sources:** `scripts/lib/cli-exit.cjs` lines 1-51; `.planning/codebase/CONVENTIONS.md` lines 19-54.

Use `'use strict';`, `require(...)`, single quotes, semicolons, exported pure helpers, a `require.main` guard, numeric return codes, and `runMain`. Avoid `process.exit()` in validation logic.

## No Analog Found

| File | Role | Data Flow | Reason |
|---|---|---|---|
| `fixtures/research-contract.valid.yaml` | fixture/config | transform | No committed experiment-contract fixtures or test suite exist. Use the methodology-neutral examples in `00-RESEARCH.md` and validate the fixture with the new focused utility. |

## Metadata

**Analog search scope:** `.planning/`, `gsd-core/templates/`, `gsd-core/bin/shared/`, `gsd-core/bin/lib/`, `scripts/`, and `agents/`
**Files scanned:** 20 primary planning/template/utility artifacts
**Pattern extraction date:** 2026-08-14
