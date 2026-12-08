# Raw And Derived Evidence Protocol

artifact_status: NON-FINAL
contract_status: proposed
engineering_acceptance_status: pending
research_gate_status: pending
hypothesis_outcome: not_evaluated
decision_evidence.research_gate: []
decision_evidence.hypothesis: []

This protocol defines the Plan 00-04 Task 3 boundary between raw evidence, derived artifacts, run status, interpretation, and manuscript traceability. It does not create experiment outputs, result values, p-values, figures, tables, hypothesis outcomes, or research-gate approval.

## Experiment And Attempt Identity

Publication-grade experiment IDs use exactly:

`HN-AISS-<PHASE>-<YYYYMMDD>-<NNN>`

Any example ID in Phase 0 reproducibility artifacts is `example_only_non_executed` unless a future experiment manifest records a real run. The experiment ID is the scientific experiment or run identity.

Attempt IDs identify immutable execution attempts under an experiment. Task 1 established the attempt pattern:

`<experiment_id>-A<NNN>`

A rerun is not an overwrite. A rerun uses a new immutable attempt ID under the same experiment where supported, or a new experiment ID. Relationships such as `supersedes`, `retries`, `replacement_for`, and `invalidated_by` are recorded explicitly.

## Required Ledger Fields

Every publication-grade experiment manifest must record the D-18 evidence categories below.

Identity:

- `experiment_id`
- `attempt_id`
- research question reference
- hypothesis reference
- experiment type or phase
- start and end timestamp
- operator or executor identity if the project records it

Repository state:

- Git commit SHA
- branch or ref
- clean-tree status
- `git status` output reference
- dirty-tree rationale, patch or diff reference, diff hash, and remote/ref context where applicable

Dataset:

- dataset ID
- authoritative source and version or release
- dataset manifest or hash reference
- mapping contract reference
- split contract reference
- exact split role
- held-out or final-test role where applicable
- acquisition manifest reference

Feature and preprocessing:

- feature schema ID
- preprocessing contract reference
- frozen preprocessing artifact or config reference
- preprocessing fit-data identity

Model:

- model candidate or frozen config ID
- model config hash or reference
- model artifact reference and hash if serialized later
- threshold contract or config reference
- threshold exact machine value where applicable
- ensemble or reliability-proxy references where applicable

Policy:

- policy ID
- policy config reference and hash
- action vocabulary reference
- response-cost or utility contract reference where applicable

Reproducibility:

- Python, NumPy, ML framework, data-order or loader, and `random_state` seeds where relevant
- deterministic-mode settings
- nondeterminism caveats

Environment:

- hardware, CPU, RAM, GPU or accelerator
- OS, kernel, container or runtime
- Python version and dependency versions
- CUDA, cuDNN, or JetPack where applicable
- environment manifest, hash, or reference

Execution:

- exact command
- working directory
- relevant environment variables with no secrets
- config path or reference
- start and end timestamps
- exit code
- stdout and stderr references

## Raw Directory And Path Contract

The exact storage path may evolve, but the publication-grade structure must preserve equivalent evidence categories:

```text
experiments/
  <experiment_id>/
    manifest/
    attempts/
      <attempt_id>/
        raw/
        logs/
        artifacts/
    derived/
    figures/
    tables/
```

Raw attempt evidence is immutable in practice. Derived outputs, figures, and tables are regenerable from preserved raw evidence plus analysis code, config, and environment records.

Large packet captures, dataset archives, generated model binaries, secrets, credentials, tokens, private keys, and unsafe network configuration must not be committed to Git. The ledger may point to external or local artifact stores through paths, references, manifests, hashes, and access/provenance notes.

## Raw Evidence Categories

Tracer raw schema ID: `RAW-RQ2-MATCHED-POLICY-EPISODE-001`

Detection raw:

- ground-truth label references
- anomaly scores
- normalized scores
- detector decisions
- threshold references
- per-unit identity or pairing keys

Policy raw:

- anomaly, vulnerability, device, and context inputs
- policy ID and config reference
- selected action
- action timestamp
- decision timestamp
- eligible attack or benign label
- action execution or request status if later measured

System raw:

- latency timestamp pairs
- CPU samples
- memory samples
- queue depth
- packet or drop counters
- flow-loss counters
- throughput or load observations
- storage measurements

Execution raw:

- stdout
- stderr
- command
- exit status
- logs
- failure traces

Fields labelled raw must not contain derived aggregate metrics or interpretive conclusions.

## Raw Evidence Immutability

Publication-grade raw evidence is append-only in practice. It must not be overwritten, manually edited to match conclusions, silently truncated, replaced after rerun, or deleted because a run failed.

If a correction is required, create a new attempt, a corrected derived artifact, or an explicit invalidation record. Never rewrite the original evidence history.

## Derived Evidence Contract

Tracer derived schema ID: `DER-RQ2-MATCHED-POLICY-METRICS-001`

Every derived artifact must record:

- `derived_artifact_id`
- source experiment ID
- source attempt IDs
- raw input references
- analysis script or code reference
- Git commit or ref for analysis
- analysis config
- exact generation command
- software or environment references where required
- generated timestamp
- output hash
- metric or statistical method references
- upstream protocol references

Derived artifacts include metrics JSON, aggregate CSV files, interval estimates, effect-size outputs, statistical-test outputs, plots, and manuscript table candidates.

If regeneration changes an output because analysis code, config, inputs, or environment changed, create a new derived artifact version with a new hash or reference. Do not silently overwrite provenance history.

## Raw Vs Derived Enforcement

RAW MEASUREMENT != DERIVED METRIC != INTERPRETATION != PAPER CLAIM.

Interpretive notes such as "P2 appears better" must not live inside immutable measurement fields. Interpretation and manuscript notes remain separate from factual raw and derived evidence.

## Analysis Code Provenance

All publication-grade derived results must identify:

- analysis script or module
- Git commit
- config
- generation command
- source raw IDs
- dependency or environment reference where relevant

A manually computed spreadsheet number cannot become a final paper result unless its derivation is reproducibly captured.

## Failed Invalid And Contaminated Runs

Run status values are independent from engineering, research-gate, and hypothesis status values.

`completed` means execution reached the planned endpoint and preserved required evidence. It does not approve the research gate and does not support a hypothesis by itself.

`failed` preserves attempt identity, command, environment, stdout/stderr, error or failure reason, partial raw evidence where safe, timestamps, and exit status.

`invalid` preserves why the run is scientifically invalid, when invalidity was detected, affected evidence, whether evidence was inspected, exclusion rationale, and replacement experiment or attempt references if created.

`contaminated` preserves contamination vector, affected split or test evidence, decisions potentially influenced, invalidated downstream artifacts, and replacement holdout or run references if feasible.

`aborted` preserves stop trigger, partial logs, timestamps, status, and evidence disposition.

Failed, invalid, contaminated, and aborted evidence must not be deleted or overwritten.

## Evidence Exclusion Rule

Any evidence excluded from final analysis must retain:

- original status
- exclusion reason
- decision authority
- timestamp
- affected derived outputs
- whether the exclusion rule was predeclared

Do not silently remove an inconvenient run.

## Negative Results

Negative and null results are preserved like positive results. No improvement, worse performance, higher false-positive rate, failed adaptation, and resource overload are valid evidence states and must remain traceable.

## Dirty Tree Policy

Publication-grade runs should normally execute from a clean repository state.

If a dirty tree is allowed, the ledger must capture:

- dirty status
- exact diff or patch artifact
- diff or patch hash
- rationale
- timestamp
- relationship to eventual committed state

A dirty run without captured diff is not publication-grade reproducible evidence. Do not silently auto-commit merely to make the tree appear clean.

## Config Dataset And Model Provenance

Config identity requires config path or reference, SHA-256 or equivalent hash, resolved config after defaults, source config version, and generated or expanded runtime values where configuration layers merge.

Dataset names alone are insufficient publication provenance. Publication-grade experiment manifests must point to dataset acquisition and hash manifests, including acquired file lists, version/release information, split manifests, mapping manifests, and access/licensing notes where relevant. Plan 00-03 dataset-manifest blockers remain unresolved until explicitly closed.

Serialized model artifacts later require model artifact ID, model config ID, training experiment ID, artifact hash, feature schema reference, preprocessing reference, and threshold relation reference. Model binaries do not need to be committed to Git when repository policy excludes them.

## Timestamp And Clock Semantics

Latency evidence must record enough provenance to interpret values:

- clock source
- timestamp unit
- monotonic or wall-clock designation
- multi-host synchronization assumptions or unresolved marker

Task 3 does not select a final synchronization method.

## System Measurement Provenance

Resource measurements must later identify:

- sampler or tool
- sampling interval
- target process, container, or system scope
- units
- start/end relation to workload
- monitor failure status

Task 3 does not choose final monitoring tools or load points.

## Privacy Security And Large Artifacts

Raw evidence and manifests must not contain secrets, credentials, private keys, tokens, unsafe network configuration, or private access material.

Large packet captures, dataset archives, and generated model binaries are referenced through artifact paths, external storage references, manifests, hashes, and access/provenance notes rather than committed to Git.

## Regeneration Contract

Every derived figure, table, and metric must be regenerable from:

```text
raw evidence + analysis code + config + environment -> derived artifact
```

The derived artifact record must include generation command, dependencies, inputs, expected output IDs, and output hashes.

Numeric and data regeneration is required. Bitwise-identical cosmetic rendering is not required unless the project later freezes that requirement.

## Manuscript Traceability

Every result-bearing manuscript table, figure, or claim must trace through:

```text
manuscript claim
-> result table/figure
-> derived output
-> analysis code/config
-> raw evidence
-> experiment attempt
-> experiment manifest
-> dataset/split/config/model refs
-> Git commit/environment/command
```

Trace records must be able to include:

- `claim_id`
- `result_artifact_id`
- `derived_artifact_id`
- experiment ID(s)
- attempt ID(s)
- raw reference(s)
- analysis code reference
- protocol or metric ID

No actual manuscript claims are created by Task 3.

## Claim Maturity

Claim-maturity labels may distinguish literature, design, implemented, observed, interpretation, and hypothesis states. They do not convert proposed or `not_evaluated` records into observed results or supported hypotheses.

## Status Separation

The following dimensions remain separate:

- `run_status`
- `engineering_acceptance_status`
- `research_gate_status`
- `hypothesis_outcome`

Engineering acceptance, validator success, or implementation completion does not imply research-gate approval, hypothesis support, scientific validation, publication evidence, or paper claim validation.

## Evidence Links

- `research/reproducibility/evidence-ledger-contract.json`
- `research/evaluation/metric-dictionary.json`
- `research/evaluation/evaluation-protocol.md`
- `research/evaluation/ablation-matrix.json`
- `research/gates/evaluation-readiness.json`

## Gate References

- `EVAL-GATE-00`
- `RAW-RQ2-MATCHED-POLICY-EPISODE-001`
- `DER-RQ2-MATCHED-POLICY-METRICS-001`
- `HN-AISS-<PHASE>-<YYYYMMDD>-<NNN>`
