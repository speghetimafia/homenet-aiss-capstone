# Phase 0 Approval Packet

artifact_status: NON-FINAL
contract_status: proposed
engineering_acceptance_status: passed
research_gate_status: approved
hypothesis_outcome: not_evaluated
decision_evidence.research_gate: [HUMAN-PHASE0-APPROVAL-20260815, Plan 00-06 human verification approved all six Phase 0 research gates]
decision_evidence.hypothesis: []

**Record ID:** `phase0-approval-00`
**Task Scope:** Phase 0 Final Approval Packet (Review of All Six Research Gates)
**Current Gate Status:** approved
**Decision Option:** `APPROVE_LOCKS_PLUS_RQ3_DEFERRED`
**Decision Authority:** Human scientific reviewer during Plan 00-06 approval gate

This packet prepares evidence for the final Phase 0 human decision. It does not approve any gate, mark Phase 0 complete, support or reject hypotheses, create publication-grade evidence, start Phase 1, or authorize detector, network-control, deception, or adaptation implementation.

Engineering acceptance does not imply research-gate approval, hypothesis support, publication evidence, scientific validation, or paper claim validity. A validator PASS means only that an artifact conforms to structural and semantic checks.

## Approval Recommendation

All six Phase 0 research gates have undergone exhaustive methodology audits, data leakage verification, and contract freezing. Zero active blocking items remain across the active core experimental program.

Binary recommendation: `READY_FOR_HUMAN_PHASE0_APPROVAL`.

Phase 0 remains in pending status until explicit human approval is granted, and Phase 1 remains locked. No experiments have run, no models have been trained, and zero final-test data has been accessed.

## Six-Gate Audit Summary

| Gate ID | Gate Role | Active Blockers | Satisfied Scope Items | Deferred Scope Items | Residual Unknowns (Non-Blocking) | Status |
|---|---|:---:|---|---|---|:---:|
| `LIT-GATE-00` | Literature Lock | 0 | Nearest-work dossier, gap-chain, comparator boundaries, novelty threat mitigation | None | Literature residue unlikely to change RQs | ready_for_human_review |
| `EXP-GATE-00` | Experiment Contract | 0 | N-BaIoT 60/20/20 contiguous split, 115-col StandardScaler, IF fixed config, AE 5-seed selection, validation quantile threshold, P0/P1/P2 response policies | DS-IOT23-V2, DS-TONIOT, DS-EDGEIIOTSET | None | ready_for_human_review |
| `FINALTEST-GATE-00` | Final-Test Isolation | 0 | BENIGN_FINAL_TEST and ATTACK_FINAL_TEST partition indices locked and selection-inaccessible | None | None (0 final-test access) | ready_for_human_review |
| `EVAL-GATE-00` | Evaluation & Statistics | 0 | Macro-F1 primary RQ1 metric, FPR safety metric, UCR primary RQ2 endpoint, ACR safety co-outcome, 95% BCa CI, paired bootstrap test, Holm correction | None | UR-EVAL-LOAD-POINTS-001 (procedure-frozen; hardware load rates set in Phase 1) | ready_for_human_review |
| `SAFETY-GATE-00` | Safety & Validity | 0 | PASSIVE_CONTROLLED_EDGE_TESTBED topology class, ARP spoofing default prohibited, researcher-controlled network boundary, terminology controls | None | Exact interface/VLAN IDs (Phase 1 configuration values) | ready_for_human_review |
| `RQ3-GATE-00` | RQ3 Disposition | 0 | Malicious honeypot data must not enter trusted-benign normality training without an explicitly approved exception experiment, hypothesis preserved as not_evaluated | RQ3 deception/adaptation formally deferred | Optional future extension under controlled research revision | ready_for_human_review |

## Core Methodology Freeze Summary

### Track A (Offline Public Benchmark — RQ1)
- Active Primary Dataset: `DS-NBAIOT-UCI-2018` (ACTIVE_FROZEN).
- Partitioning Protocol: 60% BENIGN_TRAIN (333,556 rows), 20% BENIGN_VALIDATION (111,183 rows), 20% BENIGN_FINAL_TEST (111,193 rows) per device contiguous range. All 6,506,674 attack rows assigned to ATTACK_FINAL_TEST. Random row mixing prohibited due to stream-derived feature representation.
- Preprocessing: Retain all 115 schema columns without dropping zero-variance features; fit StandardScaler on imputed BENIGN_TRAIN only.
- Detector Configurations:
  - Isolation Forest (IF): Fixed primary config (n_estimators=100, max_samples='auto', max_features=1.0, bootstrap=False, contamination='auto').
  - Autoencoder (AE): Candidate selection across 3 architectures evaluated on 5 predeclared seeds ([42, 1337, 2026, 7, 99]) using mean validation MSE. Best-seed reporting prohibited.
- Threshold Selection: Empirical validation quantile (tau_d = Quantile(S_val,d, 1 - q, method='linear') at target FPR q = 0.01).
- Primary Metric: Macro-averaged F1 score across 9 devices: Macro-F1 = (1 / 9) * sum(F1_d).
- Operational Safety Metric: False Positive Rate (FPR).

### Track B (Controlled Edge Testbed / Replay — RQ2)
- Response Policy Comparators:
  - P0 (Anomaly-Only Baseline): A = 0 -> MONITOR; A = 1 -> BLOCK_CONTAIN.
  - P1 (Contextual Risk): R(V, D) = V + D. A = 0 -> MONITOR; A = 1 and R <= 1 -> RATE_LIMIT; A = 1 and R >= 2 -> BLOCK_CONTAIN.
  - P2 (Contextual Risk + Reliability): Differs from P1 only through consensus C = I(Decision_IF == Decision_AE).
- Exact Anomaly Source (A): Primary Isolation Forest binary decision (A = Decision_IF) shared identically across P0, P1, P2 for every matched event.
- Action Vocabulary & Cost Scheme: MONITOR (0) < RATE_LIMIT (1) < BLOCK_CONTAIN (2). REDIRECT is RESERVED_NOT_EXERCISED_IN_PRIMARY_RQ2.
- Primary Inferential Endpoint: Delta_UCR = UCR_P2 - UCR_P1 at alpha = 0.05.
- Mandatory Safety Co-Outcome: Delta_ACR = ACR_P2 - ACR_P1 reported with 95% BCa bootstrap CI.
- Confidence Intervals & Statistical Tests: 95% BCa Bootstrap CI (B = 2000 replicates resampled at independent scenario/run level; percentile fallback if degenerate). Paired Bootstrap Difference Test with centered null distribution, one-sided direction (H1: E[Delta_UCR] < 0), B = 2000 replicates, and finite-bootstrap p-value p = (1 + count(T_b* <= T_obs)) / (B + 1).
- Multiplicity Handling: Primary hypothesis tested at alpha = 0.05; secondary comparisons (P0 vs P1, P0 vs P2) corrected using Holm-Bonferroni.

### Safety & Topology Class
- Approved Topology Class: PASSIVE_CONTROLLED_EDGE_TESTBED.
- Permitted Capture Paths: Linux gateway/bridge, managed switch SPAN/mirror, offline replay.
- Default Prohibited: ARP spoofing.
- Boundaries: Researcher-controlled testbed only; no unauthorized traffic; no production enforcement; ground truth from replay provenance. Exact interface/VLAN IDs are Phase 1 environment parameters.

### Formal RQ3 Disposition
- Status: Formally deferred from active core experiment program.
- Hypothesis Status: H3 = not_evaluated (not failed).
- Adaptation Mechanism: inactive / deferred.
- Scientific Rationale: Insufficient literature evidence to justify making end-to-end deception-assisted adaptation a required core contribution. Malicious honeypot data must not enter trusted-benign normality training without an explicitly approved exception experiment.

## Evidence Links

| Artifact Path | Governed Role | SHA-256 |
|---|---|---|
| `research/contracts/dataset-registry.json` | Active Dataset Scope & Manifests | `b951429d8eff3f2679917ba0e81253d3189d0e2522961bd089ac50e025b2aab1` |
| `research/contracts/mapping-contract.json` | Device/Family/Subtype Mapping | `b41e2df3ee7dea980813cf39b50e21ad9f50e10a3d5de18becc84b0f20ec038d` |
| `research/contracts/split-leakage-contract.json` | N-BaIoT 60/20/20 Contiguous Split | `8a2015b044dc1b948ec3df3c128d5f76248539b0556dbc6de8cdab8c730015e7` |
| `research/contracts/feature-public-live-contract.json` | 115-Feature Schema & Equivalence | `76c4f81a4d3b684ecd2e33f6d5ca144a67ad3423e7e723a61bf59d4e39917bc8` |
| `research/contracts/model-threshold-policy-contract.json` | Preprocessing, Models, Thresholds, Policies | `a65d6121d37ed0108cff65b86443047c6e0a63caa1a3c37cc4075f73b4c450fc` |
| `research/evaluation/metric-dictionary.json` | Metric Definitions & Multiplicity Families | `9e3035de049211d63e3432a59cf5e6a91e7371d2ed9655c932e91cc1f78f04dc` |
| `research/evaluation/evaluation-protocol.md` | Pre-Result Statistics & CI Protocol | `48159f489552523a91f77d58582d8b5d9c304b56e6036c66f19fd624639b990f` |
| `research/evaluation/ablation-matrix.json` | Predeclared Sensitivity Ablations | `b7caeadd7e2dc6984d2f04eb6c2daa2975967be969dfd0a0a0b6adf1d44a15ed` |
| `research/safety/safety-validity-contract.md` | Passive Topology & Safety Controls | `396cc9d378c9c9ec30cc577d3a1ccab76c2c1b6d1cbf417189be276f8920b154` |
| `research/safety/terminology-glossary.json` | Terminology & Overclaim Controls | `58cf5103e82962c412d2e31a3a90ad3032a609e3fb167c85fef9ed118b0dd99c` |
| `research/adaptation/adaptation-contract.json` | Inactive/Deferred Adaptation Contract | `0a53e1a80bcc412879eaee433ef026e51ef7d3d6fe72df423c915673c9cfcc9d` |
| `research/adaptation/rq3-disposition.json` | RQ3 Formal Deferral Record | `7657dfc8c83a4c7a540d74689eb84874e0164ed7a1f97f811f97ef475aedf0f5` |
| `research/reproducibility/evidence-ledger-contract.json` | Publication-Grade Traceability Ledger | `7414f40921cc2cf5293724f7b42279c600ef21f8748b239738d75edb5b7c913c` |
| `research/reproducibility/raw-derived-protocol.md` | Raw vs Derived Separation Protocol | `5bf3f3110761c31cab49b0e46e80447c004e151e861cadcf91068fdf4232639b` |
| `research/gates/literature-lock.json` | Literature Readiness Source Gate | `a9272c852e62c24ad5410db149940e4c44dace7feae2842570bcc8e79f1d2e25` |
| `research/gates/experiment-contract-readiness.json` | Experiment Readiness Source Gate | `15990b4e43928ba033208e2f703e00f6777b3cff3d9f5d2b92546bf090f16b95` |
| `research/gates/evaluation-readiness.json` | Evaluation Readiness Source Gate | `a8316967c5458ec7be64ecc76dee4da9cc99927d4533b683a202d51710bc4ae8` |
| `research/gates/safety-rq3-readiness.json` | Safety/RQ3 Readiness Source Gate | `f34142f29e9b3457348d5ef4db93a35fd9492b433903b12ac7f6d6067cb726af` |
| `research/gates/gate-register.json` | Master Phase 0 Gate Register | `f638043b0af682ba1d7631c4ad6719e695996c8615ea62da28bc0b4b2477f537` |

## Gate References

- `LIT-GATE-00`: Literature lock gate
- `EXP-GATE-00`: Experiment contract readiness gate
- `FINALTEST-GATE-00`: Final-test isolation lock gate
- `EVAL-GATE-00`: Evaluation and statistics readiness gate
- `SAFETY-GATE-00`: Safety and validity approval gate
- `RQ3-GATE-00`: RQ3 formal disposition gate
- `phase0-gate-register-00`: Master Phase 0 gate register

## Status Separation

Engineering acceptance verifies document and schema validation. It does not establish research-gate approval, hypothesis support, scientific validation, publication evidence, or paper claim validation. All research gates remain pending until explicit human sign-off.

## Hash Freeze Semantics

Approval applies strictly to the exact immutable artifact contents identified by their cryptographic SHA-256 digests. Any modification to a governed artifact invalidates previous approvals and requires a new revision record.

## D-16 Change Control

Any post-approval modification to a frozen scientific contract requires:
1. Incrementing record version and generating a new artifact version;
2. Recording new cryptographic SHA-256 hashes;
3. Documenting explicit rationale and change description;
4. Performing methodology, implementation, experiment, and paper-claim impact assessments;
5. Explicit human re-review and approval. Silent in-place methodology edits are strictly prohibited.
