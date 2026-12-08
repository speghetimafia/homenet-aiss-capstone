# Phase 0 Source Coverage Audit

**Record ID:** `source-coverage-audit-00`
**Plan:** 00-06 Task 2
**Status:** pending human review

This audit reconciles Phase 0 source requirements to artifacts and gates. It is not a literature review, does not approve gates, and does not resolve `.planning/phases/00-research-lock-and-experiment-contract/00-RESEARCH.md` open questions.

## Source Role And Authority

The controlling hierarchy for scientific methodology is: Phase 0 context and roadmap decisions, research contracts, gate readiness records, then summaries and proposal/architecture convenience notes. Where earlier proposal convenience conflicts with later research-lock artifacts, the research-lock artifacts control.

## Phase 0 Goal Coverage

| Goal ID | Goal | Owning Plans | Artifacts | Gates | Coverage State | Unresolved Blockers |
|---|---|---|---|---|---|---|
| PHASE0-GOAL-001 | Establish a defensible, approved experiment contract that makes later detector, policy, actuation, deception, and adaptation work research-ready only when their relevant gates are satisfied. | 00-01, 00-02, 00-03, 00-04, 00-05, 00-06 | Phase 0 research, contract, evaluation, safety, and gate artifacts | LIT-GATE-00, EXP-GATE-00, FINALTEST-GATE-00, EVAL-GATE-00, SAFETY-GATE-00, RQ3-GATE-00 | COVERED-PENDING-APPROVAL | Experiment, final-test, evaluation, safety, and RQ3 blockers remain pending. |

## Requirement Coverage

| Requirement ID | Meaning | Owning Plan/Task | Artifact Evidence | Gate | Coverage State | Unresolved Issue |
|---|---|---|---|---|---|---|
| RP-01 | Systematic/current literature matrix | 00-02 | `research/literature/literature-matrix.md` | LIT-GATE-00 | COVERED | Gate pending. |
| RP-02 | Candidate claims remain provisional before review | 00-02 | `research/position/research-position.md` | LIT-GATE-00 | COVERED | Gate pending; no hypothesis support. |
| RP-03 | Defensible gap statement against novelty threats | 00-02 | `research/literature/nearest-work-dossier.md` | LIT-GATE-00 | COVERED | Human approval pending. |
| RP-04 | Primary contribution distinct from secondary directions | 00-02 | `research/position/research-position.md` | LIT-GATE-00 | COVERED | Contribution status provisional. |
| EC-01 | Dataset identity/version/source/hash values | 00-03 | `research/contracts/dataset-registry.json` | EXP-GATE-00 | COVERED-WITH-BLOCKER | Dataset manifests/hashes unresolved. |
| EC-02 | Device/attack/label mappings | 00-03 | `research/contracts/mapping-contract.json` | EXP-GATE-00 | COVERED-WITH-BLOCKER | Source label vocabularies unresolved. |
| EC-03 | Train/validation/test and held-out strategy | 00-03 | `research/contracts/split-leakage-contract.json` | EXP-GATE-00, FINALTEST-GATE-00 | COVERED-WITH-BLOCKER | Exact split assignments unresolved. |
| EC-04 | Leakage-prevention rules | 00-03, 00-06 | `research/contracts/split-leakage-contract.json` | FINALTEST-GATE-00 | COVERED-WITH-BLOCKER | Final grouping and selection freeze unresolved. |
| EC-05 | Feature schema selected/versioned/locked | 00-03 | `research/contracts/feature-public-live-contract.json` | EXP-GATE-00 | COVERED-WITH-BLOCKER | Feature equivalence unresolved. |
| EC-06 | Public-to-live mapping caveats | 00-03 | `research/contracts/feature-public-live-contract.json` | EXP-GATE-00 | COVERED-WITH-BLOCKER | Live equivalence validation unresolved. |
| EC-07 | Preprocessing, seeds, determinism | 00-03 | `research/contracts/model-threshold-policy-contract.json` | EXP-GATE-00 | COVERED-WITH-BLOCKER | Preprocessing scaler, feature selection, seed decisions unresolved. |
| EC-08 | Model configuration freeze rules | 00-03 | `research/contracts/model-threshold-policy-contract.json` | EXP-GATE-00 | COVERED-WITH-BLOCKER | Hyperparameter ranges and selection objective unresolved. |
| EC-09 | Threshold selection and freeze point | 00-03 | `research/contracts/model-threshold-policy-contract.json` | EXP-GATE-00, FINALTEST-GATE-00 | COVERED-WITH-BLOCKER | Threshold objective and tie rule unresolved. |
| EM-01 | Detection metrics | 00-04 | `research/evaluation/metric-dictionary.json` | EVAL-GATE-00 | COVERED-WITH-BLOCKER | Primary metric priority unresolved. |
| EM-02 | Response-policy metrics | 00-04 | `research/evaluation/metric-dictionary.json` | EVAL-GATE-00 | COVERED-WITH-BLOCKER | Response utility/action-cost semantics unresolved. |
| EM-03 | Systems/resource metrics | 00-04 | `research/evaluation/metric-dictionary.json` | EVAL-GATE-00 | COVERED-WITH-BLOCKER | Final load points unresolved. |
| EM-04 | Assumption-driven statistics | 00-04 | `research/evaluation/evaluation-protocol.md` | EVAL-GATE-00 | COVERED-WITH-BLOCKER | Exact branch and test selection unresolved. |
| EM-05 | Intervals, effects, pairing, failures, multiplicity | 00-04 | `research/evaluation/evaluation-protocol.md` | EVAL-GATE-00 | COVERED-WITH-BLOCKER | CI method and multiplicity correction unresolved. |
| EM-06 | Ablation plan | 00-04 | `research/evaluation/ablation-matrix.json` | EVAL-GATE-00, RQ3-GATE-00 | COVERED-WITH-BLOCKER | RQ3 ablation factors conditional on disposition. |
| SV-01 | Threat model and isolated testbed | 00-05 | `research/safety/safety-validity-contract.md` | SAFETY-GATE-00 | COVERED-WITH-BLOCKER | Exact topology values and approval pending. |
| SV-02 | Consensus terminology | 00-05 | `research/safety/terminology-glossary.json` | SAFETY-GATE-00 | COVERED | Safety approval pending. |
| SV-03 | OUI heuristic boundary | 00-05 | `research/safety/terminology-glossary.json` | SAFETY-GATE-00 | COVERED | Safety approval pending. |
| SV-04 | Accurate BLOCK/CONTAIN language | 00-05 | `research/safety/terminology-glossary.json` | SAFETY-GATE-00 | COVERED | Safety approval pending. |
| SV-05 | Separate benign learning from adaptation | 00-05 | `research/adaptation/adaptation-contract.json` | SAFETY-GATE-00, RQ3-GATE-00 | COVERED | Exception experiment not approved. |
| SV-06 | Passive capture preference | 00-05 | `research/safety/safety-validity-contract.md` | SAFETY-GATE-00 | COVERED-WITH-BLOCKER | Active exceptions separately gated. |
| SV-07 | Confirmed malicious criteria and provenance | 00-05 | `research/adaptation/adaptation-contract.json` | RQ3-GATE-00 | COVERED-WITH-BLOCKER | RQ3 deferred proposal pending approval. |
| MF-05 | Engineering Ship is not research validation | 00-01, 00-05, 00-06 | schema, validator, gate packet | all | COVERED | Human gate decision pending. |

## Decision Coverage

| Decision ID | Subject | Owning Plan | Artifact | Status | Gate Relevance | Unresolved/Deferral Note |
|---|---|---|---|---|---|---|
| D-01 | Strict literature matrix dimensions | 00-02 | literature matrix | COVERED | LIT-GATE-00 | Pending human approval. |
| D-02 | Bounded stopping rule | 00-02 | search log | COVERED | LIT-GATE-00 | Not exhaustive by design. |
| D-03 | Literature freeze predicates | 00-02, 00-06 | literature lock, gate register | COVERED | LIT-GATE-00 | Ready for review, not approved. |
| D-04 | No forced freeze | 00-02, 00-06 | research position, approval packet | COVERED | LIT-GATE-00 | RQs/hypotheses/contributions remain provisional. |
| D-05 | Gap chains | 00-02 | literature matrix | COVERED | LIT-GATE-00 | Gate pending. |
| D-06 | Full experiment contract | 00-03 | experiment contracts | COVERED-WITH-BLOCKER | EXP-GATE-00 | Several freeze blockers remain. |
| D-07 | Dataset identity | 00-03 | dataset registry | COVERED-WITH-BLOCKER | EXP-GATE-00 | Dataset hashes/manifests unresolved. |
| D-08 | Dataset roles | 00-03 | dataset registry | COVERED-WITH-BLOCKER | EXP-GATE-00 | Final roles pending approval. |
| D-09 | Mappings and labels | 00-03 | mapping contract | COVERED-WITH-BLOCKER | EXP-GATE-00 | Source vocabularies unresolved. |
| D-10 | Split contract | 00-03 | split-leakage contract | COVERED-WITH-BLOCKER | EXP-GATE-00, FINALTEST-GATE-00 | Exact assignments unresolved. |
| D-11 | Feature contract | 00-03 | feature-public-live contract | COVERED-WITH-BLOCKER | EXP-GATE-00 | Equivalence unresolved. |
| D-12 | Model contract | 00-03 | model-threshold-policy contract | COVERED-WITH-BLOCKER | EXP-GATE-00 | Model objective/seed/range unresolved. |
| D-13 | Threshold contract | 00-03 | model-threshold-policy contract | COVERED-WITH-BLOCKER | FINALTEST-GATE-00 | Threshold objective/tie rule unresolved. |
| D-14 | Response-policy contract | 00-03 | model-threshold-policy contract | COVERED-WITH-BLOCKER | EXP-GATE-00 | Cost/action-utility unresolved. |
| D-15 | NON-FINAL exploratory work | 00-01, 00-03 | schema and contracts | COVERED | EXP-GATE-00 | No final experiment claim allowed. |
| D-16 | Change-control on methodology change | 00-06 | gate register | COVERED | all | Requires re-review after approval. |
| D-17 | Major implementation gate | 00-03, 00-06 | gate register | COVERED-WITH-BLOCKER | all | Implementation remains blocked. |
| D-18 | Evidence ledger traceability | 00-04 | evidence ledger contract | COVERED | EVAL-GATE-00 | Gate pending. |
| D-19 | Raw vs derived separation | 00-04 | raw-derived protocol | COVERED | EVAL-GATE-00 | Gate pending. |
| D-20 | Derived regeneration | 00-04 | raw-derived protocol | COVERED | EVAL-GATE-00 | Gate pending. |
| D-21 | Failed/invalid preservation | 00-04 | raw-derived protocol | COVERED | EVAL-GATE-00 | Future tooling later. |
| D-22 | Clean-state provenance | 00-04 | evidence ledger contract | COVERED | EVAL-GATE-00 | No publication-grade runs yet. |
| D-23 | Experiment ID format | 00-04 | evidence ledger contract | COVERED | EVAL-GATE-00 | Gate pending. |
| D-24 | Experiment directory shape | 00-04 | evidence ledger contract | COVERED | EVAL-GATE-00 | Gate pending. |
| D-25 | Paper traceability | 00-04 | raw-derived protocol | COVERED | EVAL-GATE-00 | No paper result claims. |
| D-26 | RQ3 provisional/gated | 00-05 | rq3 disposition | COVERED | RQ3-GATE-00 | Gate pending. |
| D-27 | RQ3 survival rule | 00-05 | rq3 disposition, safety gate | COVERED-WITH-BLOCKER | RQ3-GATE-00 | Deferred proposed, not approved. |
| D-28 | Adaptation hypothesis | 00-05 | adaptation contract | DEFERRED-PROPOSED | RQ3-GATE-00 | H3 not evaluated. |
| D-29 | Confirmed-malicious criteria | 00-05 | adaptation contract | COVERED-WITH-BLOCKER | RQ3-GATE-00 | Criteria tracer not final. |
| D-30 | Deception evidence provenance | 00-05 | adaptation contract | COVERED-WITH-BLOCKER | RQ3-GATE-00 | No consuming run approved. |
| D-31 | Held-out adaptation design | 00-05 | adaptation contract | COVERED-WITH-BLOCKER | RQ3-GATE-00 | Held-out target unresolved. |
| D-32 | Adaptation leakage protections | 00-05 | adaptation contract | COVERED-WITH-BLOCKER | RQ3-GATE-00 | Barrier remains closed. |
| D-33 | Benign/adversarial separation | 00-05 | adaptation contract | COVERED | SAFETY-GATE-00, RQ3-GATE-00 | Exception experiment not approved. |
| D-34 | Adaptation component | 00-05 | adaptation contract | DEFERRED-PROPOSED | RQ3-GATE-00 | No component selected. |
| D-35 | Adaptation validation/rollback | 00-05 | adaptation contract | DEFERRED-PROPOSED | RQ3-GATE-00 | Required only if reopened. |
| D-36 | Replaceable deception implementation | 00-05 | adaptation contract | COVERED | RQ3-GATE-00 | Cowrie not locked. |

## Fallback Probe Inventory

| Probe ID | Status | Requirement/Category | Owning Plan | Current Artifact | Assumption Classification | Final Review Implication |
|---|---|---|---|---|---|---|
| PROBE-RP-01-unclassified | FLAGGED-ASSUMPTION | RP-01 literature edge coverage | 00-02 | literature matrix | bounded/mitigated by supervised review | Human reviewer may accept or request more literature. |
| PROBE-RP-02-unclassified | FLAGGED-ASSUMPTION | RP-02 provisional status edge | 00-02 | research position | bounded/mitigated by status schema | Confirm no provisional claim is frozen. |
| PROBE-RP-03-unclassified | FLAGGED-ASSUMPTION | RP-03 novelty-threat edge | 00-02 | nearest-work dossier | bounded/mitigated by novelty register | Confirm threat coverage sufficiency. |
| PROBE-RP-04-unclassified | FLAGGED-ASSUMPTION | RP-04 contribution-boundary edge | 00-02 | research position | bounded/mitigated by contribution split | Confirm primary/secondary wording. |
| PROBE-EC-01-unclassified | FLAGGED-ASSUMPTION | EC-01 dataset identity edge | 00-03 | dataset registry | material blocker | Dataset manifests/hashes unresolved. |
| PROBE-EC-02-unclassified | FLAGGED-ASSUMPTION | EC-02 mapping edge | 00-03 | mapping contract | material blocker | Source label vocabularies unresolved. |
| PROBE-EC-03-unclassified | FLAGGED-ASSUMPTION | EC-03 split edge | 00-03 | split-leakage contract | material blocker | Exact split assignments unresolved. |
| PROBE-EC-04-empty | FLAGGED-ASSUMPTION | EC-04 empty leakage case | 00-03 | split-leakage contract | documented residual requiring later validation | Validate when split manifests exist. |
| PROBE-EC-04-encoding | FLAGGED-ASSUMPTION | EC-04 encoding leakage case | 00-03 | split-leakage contract | documented residual requiring later validation | Validate transform/provenance tooling later. |
| PROBE-EC-05-unclassified | FLAGGED-ASSUMPTION | EC-05 feature edge | 00-03 | feature contract | material blocker | Feature equivalence unresolved. |
| PROBE-EC-06-unclassified | FLAGGED-ASSUMPTION | EC-06 public/live edge | 00-03 | feature contract | material blocker | Live equivalence unresolved. |
| PROBE-EC-07-unclassified | FLAGGED-ASSUMPTION | EC-07 preprocessing edge | 00-03 | model-threshold-policy contract | material blocker | Scaler/feature-selection details unresolved. |
| PROBE-EC-08-unclassified | FLAGGED-ASSUMPTION | EC-08 model freeze edge | 00-03 | model-threshold-policy contract | material blocker | Model ranges/objective/seed unresolved. |
| PROBE-EC-09-boundary | FLAGGED-ASSUMPTION | EC-09 threshold boundary | 00-03 | model-threshold-policy contract | material blocker | Threshold objective unresolved. |
| PROBE-EC-09-adjacency | FLAGGED-ASSUMPTION | EC-09 threshold adjacency | 00-03 | model-threshold-policy contract | material blocker | Tie rule unresolved. |
| PROBE-EC-09-empty | FLAGGED-ASSUMPTION | EC-09 invalid validation case | 00-03 | model-threshold-policy contract | bounded/mitigated by fail-safe rule | Confirm implementation later. |
| PROBE-EC-09-ordering | FLAGGED-ASSUMPTION | EC-09 ordering edge | 00-03 | model-threshold-policy contract | documented residual requiring later validation | Validate runner ordering later. |
| PROBE-EC-09-precision | FLAGGED-ASSUMPTION | EC-09 precision edge | 00-03 | model-threshold-policy contract | material blocker | Numeric precision unresolved. |
| PROBE-EM-01-unclassified | FLAGGED-ASSUMPTION | EM-01 metric edge | 00-04 | metric dictionary | material blocker | Primary metric unresolved. |
| PROBE-EM-02-unclassified | FLAGGED-ASSUMPTION | EM-02 policy metric edge | 00-04 | metric dictionary | material blocker | Action utility unresolved. |
| PROBE-EM-03-unclassified | FLAGGED-ASSUMPTION | EM-03 resource metric edge | 00-04 | metric dictionary | material blocker | Load points unresolved. |
| PROBE-EM-04-unclassified | FLAGGED-ASSUMPTION | EM-04 statistics edge | 00-04 | evaluation protocol | material blocker | Statistical branch unresolved. |
| PROBE-EM-05-adjacency | FLAGGED-ASSUMPTION | EM-05 multiplicity adjacency | 00-04 | evaluation protocol | material blocker | Correction unresolved. |
| PROBE-EM-05-empty | FLAGGED-ASSUMPTION | EM-05 missing/failed case | 00-04 | raw-derived protocol | bounded/mitigated by preservation contract | Validate future runs. |
| PROBE-EM-05-ordering | FLAGGED-ASSUMPTION | EM-05 ordering case | 00-04 | evaluation protocol | documented residual requiring later validation | Validate analysis runner later. |
| PROBE-EM-06-boundary | FLAGGED-ASSUMPTION | EM-06 ablation boundary | 00-04 | ablation matrix | material blocker | RQ3 factors conditional. |
| PROBE-EM-06-precision | FLAGGED-ASSUMPTION | EM-06 ablation precision | 00-04 | ablation matrix | documented residual requiring later validation | Confirm final factor set. |
| PROBE-SV-01-unclassified | FLAGGED-ASSUMPTION | SV-01 threat/testbed edge | 00-05 | safety contract | material blocker | Exact topology approval pending. |
| PROBE-SV-02-unclassified | FLAGGED-ASSUMPTION | SV-02 consensus terminology edge | 00-05 | terminology glossary | bounded/mitigated by validator | Human wording review pending. |
| PROBE-SV-03-unclassified | FLAGGED-ASSUMPTION | SV-03 OUI heuristic edge | 00-05 | terminology glossary | bounded/mitigated by terminology rule | Human wording review pending. |
| PROBE-SV-04-unclassified | FLAGGED-ASSUMPTION | SV-04 action terminology edge | 00-05 | terminology glossary | bounded/mitigated by action semantics | Human wording review pending. |
| PROBE-SV-05-unclassified | FLAGGED-ASSUMPTION | SV-05 data-zone edge | 00-05 | adaptation contract | bounded/mitigated by data-zone separation | Exception path not approved. |
| PROBE-SV-06-unclassified | FLAGGED-ASSUMPTION | SV-06 capture preference edge | 00-05 | safety contract | material blocker if exception needed | ARP exception requires approval. |
| PROBE-SV-07-unclassified | FLAGGED-ASSUMPTION | SV-07 confirmed-malicious edge | 00-05 | adaptation contract | material blocker if RQ3 reopened | Criteria tracer not final. |
| PROBE-MF-05-unclassified | FLAGGED-ASSUMPTION | MF-05 status separation edge | 00-01/00-06 | schema, validator, gate packet | bounded/mitigated by validator and packet | Human decision must preserve separation. |

## In-Scope Research Recommendations And Constraints

| Category | Source Constraint | Artifact Evidence | Gate | Coverage State |
|---|---|---|---|---|
| Architecture constraints | Phase 0 is governance and contract work, not runtime detector/policy/control/deception/adaptation implementation. | ROADMAP, gate register | all | COVERED |
| Stack/tooling constraints | No new data/ML/security package is justified in Phase 0 solely for contracts. | 00-RESEARCH.md, current diff | all | COVERED |
| Leakage prevention | Split before selection; final-test evidence cannot influence preprocessing, features, models, thresholds, policies, ablations, statistics, or adaptation. | split-leakage, model-threshold-policy, final-test gate | FINALTEST-GATE-00 | COVERED-WITH-BLOCKER |
| Reproducibility | Publication-grade runs need manifest, commit, config, dataset hash, seed, environment, raw outputs, failures, and derived separation. | evidence ledger, raw-derived protocol | EVAL-GATE-00 | COVERED |
| Metric/statistical guidance | Use pre-result, assumption-driven statistics with intervals/effects and multiplicity handling. | evaluation protocol | EVAL-GATE-00 | COVERED-WITH-BLOCKER |
| Safety | Isolated testbed, permitted/prohibited testing, action semantics, rollback/verification, and human approval boundary. | safety contract | SAFETY-GATE-00 | COVERED-WITH-BLOCKER |
| Terminology | Detector agreement is reliability proxy unless validated; BLOCK/CONTAIN is not VLAN isolation; OUI is not exact device CVE/CVSS. | terminology glossary | SAFETY-GATE-00 | COVERED |
| Dataset handling | Public datasets and live traffic require explicit mapping and caveats; large raw datasets stay out of git. | dataset registry, feature contract, AGENTS.md | EXP-GATE-00 | COVERED-WITH-BLOCKER |
| Testbed capture preference | Passive gateway/bridge or SPAN/mirror preferred; ARP spoofing is non-default and gated. | safety contract | SAFETY-GATE-00 | COVERED-WITH-BLOCKER |
| Benign/adversarial separation | Trusted-benign normality learning remains separate from confirmed-malicious/adversarial evidence. | adaptation contract | SAFETY-GATE-00, RQ3-GATE-00 | COVERED |
| Failure preservation | Failed/invalid/contaminated evidence must not be overwritten or deleted. | raw-derived protocol | EVAL-GATE-00 | COVERED |

## Open Questions Status

The research open questions remain pending final approval. Proposed mappings:

- Primary papers and datasets: literature and experiment gates, pending.
- RQ3 survival/deferment: RQ3 gate, proposed deferred, pending.
- Validation tooling: validator and gate packet, pending final gate.

## Coverage Summary

- Phase 0 goal rows: 1
- Phase 0 requirement IDs: 27
- Decision IDs: 36
- Fallback probe rows: 35
- In-scope research recommendation/constraint categories: 11

Phase 0 remains incomplete until Task 3 human decision and any required closeout.
