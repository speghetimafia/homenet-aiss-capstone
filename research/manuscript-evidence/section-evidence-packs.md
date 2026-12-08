# HomeNet-AiSS Reconciled Section Evidence Packs

**Document ID:** `SECTION-EVIDENCE-PACKS-20260820`
**Governing Gate Record:** [`research/gates/research-scope-completion-decision.json`](file:///home/user/Documents/homenet-aiss/research/gates/research-scope-completion-decision.json)
**Audited Head Commit:** `3205e57c3d6c537c4cbb2fd034b4a04cd1fc7f7e`
**Governance Status:** `RESEARCH_SCOPE_COMPLETE_WITH_DECLARED_DEFERRALS`
**Manuscript Status:** `EVIDENCE_READY`

---

## Block A01: Introduction — Problem & Motivation

- **BLOCK ID:** `A01`
- **READINESS STATE:** `EVIDENCE_READY`
- **PURPOSE:** Motivate the operational tension between false-alarm containment penalty and attack mitigation on resource-constrained residential IoT gateway environments.
- **ALLOWED CLAIMS:**
  - `[LITERATURE]` Proliferation of resource-constrained commercial IoT devices in smart homes creates significant attack surface for botnet malware (Mirai, BASHLITE/Gafgyt).
  - `[LITERATURE]` Traditional NIDS either run computationally intensive deep models unsuitable for edge micro-gateways or trigger coarse binary containment that disrupts critical device functions (cameras, baby monitors, smart thermostats).
  - `[DESIGN]` HomeNet-AiSS addresses this trade-off by combining lightweight anomaly detectors with a contextual, detector-consensus-aware automated response policy.
- **CLAIM MATURITY TAGS:** `[LITERATURE]`, `[DESIGN]`
- **CONTROLLING SOURCES:** `research/literature/literature-matrix.md`, `research/contracts/rq2-policy-evaluation-contract.json`
- **EXPERIMENT IDS:** N/A (Introductory Motivation)
- **REQUIRED TERMINOLOGY:** `resource-constrained IoT`, `false-alarm containment penalty`, `contextual response policy`, `detector consensus`, `benign disruption`.
- **FORBIDDEN WORDING:** `Agentic AI`, `state-of-the-art`, `production-ready`, `guarantees`, `VLAN isolation`, `calibrated confidence`.
- **KNOWN LIMITATIONS:** Contextual risk variables (V, D) are evaluated under controlled scenario regimes, not measured live residential prevalence.
- **REQUIRED CITATIONS:** `meidan2018nbaiot`, `mirsky2018kitsune`, `ortega2025dif`.
- **TABLES / FIGURES:** `Figure F1` (System Architecture).
- **CLAUDE WRITING NOTES:** Focus strictly on the trade-off between false containment of legitimate IoT streams and timely malware mitigation on constrained hardware.

---

## Block A02: Introduction — Research Gap, RQs & Contribution Claims

- **BLOCK ID:** `A02`
- **READINESS STATE:** `EVIDENCE_READY`
- **PURPOSE:** State the precise research questions (RQ1, RQ2, RQ4), declare formal deferrals (RQ3, physical Jetson hardware), and articulate bounded empirical contributions.
- **ALLOWED CLAIMS:**
  - `[DESIGN]` Formulates three concrete empirical research questions:
    - **RQ1:** *"How do retained lightweight anomaly-detector families compare empirically in detection behavior and resource cost under a reproducible home-IoT dataset, feature, split, and constrained-edge contract?"*
    - **RQ2:** *"Under a reproducible constrained home-IoT setting, does adding an explicitly non-calibrated detector-reliability/model-agreement signal to a matched contextual response policy reduce unnecessary containment, and what effect does it have on attack containment and action severity?"*
    - **RQ4:** *"What throughput, latency, CPU, worker-process memory, queueing, and input-record loss envelope does the integrated HomeNet-AiSS decision pipeline exhibit under reproducible increasing workload on the verified x86_64 deployment platform?"*
  - `[OBSERVED]` Reports negative fusion result at primary operating point ($H_1$ not supported; standalone AE strictly dominates OR ensemble).
  - `[OBSERVED]` Shows consensus gating ($P_2$ vs $P_1$) significantly reduces unnecessary benign containment ($\Delta\text{UCR} = -0.00322 \pm 0.00004$, $p=0.00050$) without observed difference in attack containment across 80 strata ($H_2$ supported under controlled offline scope).
  - `[OBSERVED]` Characterizes empirical saturation transition of integrated pipeline between 50 and 60 rec/s on single-worker x86 host.
  - `[DESIGN]` Explicitly declares deferrals: online model adaptation (RQ3), dynamic honeypot deception, physical Jetson hardware benchmarks, and kernel packet dropping.
- **CLAIM MATURITY TAGS:** `[DESIGN]`, `[OBSERVED]`
- **CONTROLLING SOURCES:** `research/gates/rq1-gate-closure.json`, `research/gates/rq2-gate-closure.json`, `research/findings/rq4/RQ4-FINDING-FREEZE-20260820-001.json`, `research/gates/research-scope-completion-decision.json`.
- **FORBIDDEN WORDING:** `first-ever`, `optimal`, `proven`, `guarantees`, `production deployment`, `autonomous self-learning`.
- **TABLES / FIGURES:** `Table T10` (Research Scope & Governance Summary).
- **CLAUDE WRITING NOTES:** Frame contributions defensively. Ensure negative RQ1 result and descriptive RQ4 characterization are explicitly highlighted as rigorous findings.

---

## Block B01–B06: Related Work Suite

- **BLOCK IDS:** `B01` (Lightweight Anomaly Detection), `B02` (Isolation Forest & Autoencoders), `B03` (Ensembles & Model Agreement), `B04` (Contextual Response & Risk), `B05` (Deception & Adaptation), `B06` (Edge Constraints).
- **READINESS STATE:** `B01–B06`: `EVIDENCE_READY` (Verified primary source DOIs locked in `verified-bibliography.bib` and `related-work-gap-matrix.md`).
- **PURPOSE:** Position HomeNet-AiSS relative to foundational and nearest literature across anomaly detection, decision policies, and edge resource constraints.
- **ALLOWED CLAIMS:**
  - `[LITERATURE]` Meidan et al. (2018) established per-device autoencoders on N-BaIoT for Mirai/BASHLITE detection (`meidan2018nbaiot`).
  - `[LITERATURE]` Mirsky et al. (2018) introduced Kitsune ensemble autoencoders utilizing damped incremental statistics (`mirsky2018kitsune`).
  - `[LITERATURE]` Ortega et al. (2025) and Liu et al. (2008) established compute-efficient tree-based Isolation Forest algorithms for constrained edge environments (`ortega2025dif`, `liu2008isolation`).
  - `[LITERATURE]` Sharmila & Nagapadma (2023) evaluated quantized neural architectures on IoT benchmarks (`sharmila2023qae`).
  - `[DESIGN]` HomeNet-AiSS differs by isolating the empirical benefit of an uncalibrated detector-agreement consensus gate ($C \in \{0,1\}$) within a matched contextual policy suite ($P_0, P_1, P_2$) rather than proposing new model architectures.
- **CLAIM MATURITY TAGS:** `[LITERATURE]`, `[DESIGN]`
- **CONTROLLING SOURCES:** `research/literature/literature-matrix.md`, `research/literature/nearest-work-dossier.md`, `research/manuscript-evidence/literature-readiness-audit.json`.
- **REQUIRED CITATION KEYS:** `meidan2018nbaiot`, `mirsky2018kitsune`, `ortega2025dif`, `sharmila2023qae`, `liu2008isolation`.
- **REQUIRED PLACEHOLDERS:** Insert `[CITATION VERIFICATION REQUIRED: ...]` for unverified contextual response, ensemble disagreement, or honeypot citations.
- **FORBIDDEN WORDING:** Unverified citation keys, claims of evaluating against the entire contemporary literature, calling consensus $C$ a Bayesian posterior.
- **TABLES / FIGURES:** `Table T1` (Related Work Comparison).

---

## Block C01–C03: Dataset, Traffic Sources & Preprocessing

- **BLOCK IDS:** `C01` (Dataset & Traffic Source), `C02` (Split & Leakage Controls), `C03` (Preprocessing).
- **READINESS STATE:** `EVIDENCE_READY`
- **PURPOSE:** Document dataset provenance, per-device population breakdown, contiguous non-shuffled partitioning, and strict train-only normalization contract.
- **ALLOWED CLAIMS:**
  - `[OBSERVED]` Benchmark dataset: N-BaIoT (UCI Machine Learning Repository, DOI: `10.24432/C5RC8J`, ZIP SHA-256: `64929678b081d8e579a8d7c488cf11cc588403f282d5fb065b4156edbd55de9b`).
  - `[OBSERVED]` 9 commercial IoT devices evaluated across 115 continuous stream features (Schema SHA-256: `5ca9a48b31986f98463a7b163c3a262f32cdaaf75059b20fb19b4aa55c547983`).
  - `[OBSERVED]` Partitioning strategy: Per-device source-order contiguous split without shuffling (60% benign train, 20% benign validation, 20% benign final test).
  - `[OBSERVED]` Exact row counts:
    - Benign Train (60%): 333,556 rows
    - Benign Validation (20%): 111,183 rows (used exclusively for threshold fitting)
    - Benign Final Test (20%): 111,193 rows
    - Attack Final Test: 6,506,674 rows across 80 governed attack source-file strata
    - Total Evaluated Final Rows: 6,617,867 rows
  - `[IMPLEMENTED]` Preprocessing: All 115 features retained at `float64` precision. Infinite values coerced to NaN and imputed using train-only medians. `StandardScaler` fitted strictly on imputed benign training data and applied out-of-sample to validation and test data.
  - `[DESIGN]` Leakage controls: Attack data and final test benign data never enter scaler fitting, hyperparameter selection, or threshold calibration.
- **CLAIM MATURITY TAGS:** `[OBSERVED]`, `[IMPLEMENTED]`, `[DESIGN]`
- **CONTROLLING SOURCES:** `research/contracts/track-a-freeze-manifest.json`, `research/contracts/split-leakage-contract.json`, `research/contracts/dataset-registry.json`.
- **REQUIRED TERMINOLOGY:** `source-order contiguous split`, `train-only StandardScaler`, `leakage-controlled`, `80 attack strata`.
- **FORBIDDEN WORDING:** Unverified temporal characterization, shuffled k-fold, RobustScaler, obsolete partition counts.
- **TABLES / FIGURES:** `Table T2` (Dataset Population), `Table T3` (Preprocessing Contract), `Figure F3` (Partitioning & Preprocessing Pipeline).

---

## Block D01–D02: System Architecture & Threat/Decision Model

- **BLOCK IDS:** `D01` (System Architecture), `D02` (Threat & Decision Model).
- **READINESS STATE:** `EVIDENCE_READY`
- **PURPOSE:** Formalize the HomeNet-AiSS decision boundary, parallel anomaly detector evaluation, uncalibrated detector consensus gating, and contextual response policies.
- **ALLOWED CLAIMS:**
  - `[IMPLEMENTED]` Ingress features pass to parallel Isolation Forest and Autoencoder models trained per device.
  - `[IMPLEMENTED]` Primary anomaly trigger: $A(x) = A_{\text{IF}}(x) = \mathbb{I}(S_{\text{IF}}(x) > \tau_{\text{IF}, d})$ at validation quantile $q=0.01$.
  - `[IMPLEMENTED]` Secondary detector: $A_{\text{AE}, s}(x) = \mathbb{I}(S_{\text{AE}, s}(x) > \tau_{\text{AE}, d, s})$.
  - `[IMPLEMENTED]` Binary model agreement consensus:
    $$C_s(x) = \begin{cases} 1 & \text{if } A_{\text{IF}}(x) == A_{\text{AE}, s}(x) \\ 0 & \text{if } A_{\text{IF}}(x) \ne A_{\text{AE}, s}(x) \end{cases}$$
    Treated strictly as an uncalibrated discrete reliability signal.
  - `[IMPLEMENTED]` Context variables: Vulnerability exposure $V \in \{0,1\}$, Device criticality $D \in \{0,1\}$, Composite risk $R = V + D \in \{0,1,2\}$.
  - `[IMPLEMENTED]` Policy Suite:
    - Baseline $P_0(A)$: $A=0 \to \text{MONITOR}$; $A=1 \to \text{BLOCK\_CONTAIN}$.
    - Contextual Baseline $P_1(A, R)$: $A=0 \to \text{MONITOR}$; $A=1, R \le 1 \to \text{RATE\_LIMIT}$; $A=1, R \ge 2 \to \text{BLOCK\_CONTAIN}$.
    - Consensus-Gated Policy $P_2(A, R, C)$: $A=0 \to \text{MONITOR}$; $A=1, R \le 1, C=1 \to \text{RATE\_LIMIT}$; $A=1, R \le 1, C=0 \to \text{MONITOR}$; $A=1, R \ge 2, C=1 \to \text{BLOCK\_CONTAIN}$; $A=1, R \ge 2, C=0 \to \text{RATE\_LIMIT}$.
  - `[DESIGN]` Action set: Analytical discrete actions $\text{MONITOR}$ ($w=0$), $\text{RATE\_LIMIT}$ ($w=1$), $\text{BLOCK\_CONTAIN}$ ($w=2$).
  - `[IMPLEMENTED]` System boundary: Evaluated in offline simulation mode and synthetic queue replay. Live kernel packet filtering (iptables/nftables) and VLAN reconfiguration are deferred.
- **CLAIM MATURITY TAGS:** `[IMPLEMENTED]`, `[DESIGN]`
- **CONTROLLING SOURCES:** `research/contracts/rq2-policy-evaluation-contract.json`, `src/homenet_aiss/policies/evaluator.py`.
- **REQUIRED TERMINOLOGY:** `detector consensus`, `model agreement`, `uncalibrated reliability proxy`, `action demotion`, `composite risk`.
- **FORBIDDEN WORDING:** `calibrated probability`, `Bayesian posterior`, `VLAN isolation`, `live firewall actuation`.
- **TABLES / FIGURES:** `Table T5` (Response Policies & Action Weights), `Figure F1` (System Architecture), `Figure F2` (Decision Flow Diagram).

---

## Block E01–E04: Experimental Methodology Suite

- **BLOCK IDS:** `E01` (RQ1 Detector Methodology), `E02` (RQ2 Policy Methodology), `E03` (RQ4 Systems Methodology), `E04` (Reproducibility Protocol).
- **READINESS STATE:** `EVIDENCE_READY`
- **PURPOSE:** Define the exact algorithmic configurations, hyperparameter selection criteria, resampling protocols, microbenchmark harness, and synthetic load testing boundaries.
- **ALLOWED CLAIMS:**
  - `[IMPLEMENTED]` **Isolation Forest:** scikit-learn ensemble, `n_estimators = 100`, `max_samples = 'auto'`, `max_features = 1.0`, `bootstrap = False`, `contamination = 'auto'`. Score: $S_{\text{IF}}(x) = -\text{score\_samples}(x)$. Threshold: per-device validation quantile $q=0.01$ (secondary $q=0.05$).
  - `[IMPLEMENTED]` **Autoencoder:** PyTorch MLP 115-64-32-64-115, selected based on lowest mean validation MSE across all 5 seeds ($42, 1337, 2026, 7, 99$). LeakyReLU ($\alpha=0.1$), linear output, He/Kaiming initialization, Adam ($lr=1e-3, weight\_decay=1e-5$), MSE loss, batch size 256, max 100 epochs, early stopping patience 10. Threshold: per-device $\times$ seed validation quantile $q=0.01$.
  - `[IMPLEMENTED]` **RQ1 Multi-Objective Evaluation:** Macro-F1, Macro-TPR, Macro-FPR across 9 devices. Descriptive Pareto frontier analysis.
  - `[IMPLEMENTED]` **RQ2 Resampling Protocol:**
    - Moving Block Bootstrap (MBB): Block length $L=100$, resamples $B=2000$, master seed `20260817` via `SeedSequence`. 95% linear percentile intervals calculated per seed.
    - Matched-null centering permutation test for $H_0: \mathbb{E}[\Delta\text{UCR}] = 0$, yielding empirical $p = (1 + \sum \mathbb{I}(T^* \le T_{\text{obs}})) / (B+1) \approx 0.00050$.
    - Stratified subtype-cluster bootstrap over 80 attack source-file strata ($B=2000$).
  - `[IMPLEMENTED]` **RQ4 Systems Harness:**
    - Evaluated load grid: 1, 20, 40, 50, 60, 80, 100, 200 records/s.
    - 9 governed devices, 5 repetitions, 10 s half-open offered load interval, 100 warmup records.
    - Queue capacity 1000 with `DROP_NEW` policy under S4 integrated worker boundary.
    - Excludes live packet capture, live feature extraction, and network actuation.
  - `[IMPLEMENTED]` **Reproducibility Protocol:** Complete raw NPZ shards, JSON metric ledgers, SHA-256 manifests, and automated governance validators.
- **CLAIM MATURITY TAGS:** `[IMPLEMENTED]`, `[DESIGN]`
- **CONTROLLING SOURCES:** `research/contracts/model-threshold-policy-contract.json`, `research/contracts/rq2-policy-evaluation-contract.json`, `research/contracts/rq4-systems-evaluation-contract.json`, `research/gates/gate-register.json`.
- **REQUIRED TERMINOLOGY:** `moving block bootstrap`, `matched-null permutation test`, `stratified cluster bootstrap`, `half-open offered load`, `DROP_NEW queue drop`.
- **FORBIDDEN WORDING:** `pooled cross-seed CI`, `inferential superiority test for RQ1`, `live network testing`.
- **TABLES / FIGURES:** `Table T4` (Detector Specifications), `Figure F6` (Evidence Ledger Flow).

---

## Block F01: Results — RQ1 Anomaly Detection Trade-offs

- **BLOCK ID:** `F01`
- **READINESS STATE:** `EVIDENCE_READY`
- **PURPOSE:** Present empirical detection metrics on N-BaIoT final test set (6,617,867 rows) at primary $q=0.01$ and secondary $q=0.05$, resolving hypothesis H1 as NOT_SUPPORTED.
- **ALLOWED CLAIMS:**
  - `[OBSERVED]` At primary operating point ($q=0.01$), standalone Autoencoder achieved the highest observed macro-averaged F1 score ($0.816423 \pm 0.010233$) with Macro-TPR $0.7207$ and Macro-FPR $0.0097$.
  - `[OBSERVED]` Logical OR fusion ($\text{IF} \lor \text{AE}$) achieved Macro-F1 $0.816374 \pm 0.010233$, Macro-TPR $0.7207$, and Macro-FPR $0.0162$. OR failed to improve F1 over AE while increasing FPR, and is strictly dominated by AE on the Pareto frontier.
  - `[OBSERVED]` Isolation Forest achieved Macro-F1 $0.283235 \pm 0.000000$, TPR $0.2028$, FPR $0.0088$. Logical AND fusion achieved Macro-F1 $0.283247 \pm 0.000000$, TPR $0.2028$, FPR $0.0023$. Both occupy low-FPR non-dominated points.
  - `[OBSERVED]` Governed hypothesis **H1 is NOT_SUPPORTED**. The negative result is valid and demonstrates that simple logical OR fusion is suboptimal at primary thresholding.
  - `[OBSERVED]` Secondary sensitivity ($q=0.05$): OR achieved Macro-F1 $0.931417 \pm 0.010655$ (TPR $0.8990$, FPR $0.0841$); AE achieved Macro-F1 $0.928534 \pm 0.006637$ (TPR $0.8877$, FPR $0.0487$); IF achieved Macro-F1 $0.731297$ (TPR $0.6015$, FPR $0.0465$); AND achieved Macro-F1 $0.728392 \pm 0.006860$ (TPR $0.5902$, FPR $0.0111$).
  - `[OBSERVED]` Isolation Forest continuous score ranking is strong (mean ROC-AUC $0.9523$, device range $0.8911$–$0.9943$, PR-AUC $\ge 0.994$ on all 9 devices), but thresholded recall is low ($0.2028$) at the validation-derived $q=0.01$ operating point.
- **CLAIM MATURITY TAGS:** `[OBSERVED]`, `[INTERPRETATION]`
- **CONTROLLING SOURCES:** `research/gates/rq1-gate-closure.json`, `research/results/rq1-track-a-finding.md`, `research/results/rq1-detection-resource-pareto.csv`.
- **EXPERIMENT ID:** `HN-AISS-R1-20260816-001` (attempt_002; attempt_001 is invalid and preserved).
- **GIT COMMIT:** `39b053dee16dbfa0b3aa3dcec74813afe5636a4f`
- **REQUIRED TERMINOLOGY:** `H1 NOT_SUPPORTED`, `Pareto dominance`, `descriptive empirical comparison`, `validation-derived quantile`.
- **FORBIDDEN WORDING:** `H1 supported`, `AE is optimal / SOTA`, `inferential proof of superiority`, `hiding negative result`.
- **TABLES / FIGURES:** `Table T6` (RQ1 Detection Results), `Figure F4` (Pareto Frontier).

---

## Block F02: Results — RQ1 Resource Profiling & ARM64 Portability

- **BLOCK ID:** `F02`
- **READINESS STATE:** `EVIDENCE_READY`
- **PURPOSE:** Present single-threaded x86_64 CPU computational cost benchmarks across batch sizes (1, 16, 64, 256, 1024) and document ARM64 userspace fixture portability.
- **ALLOWED CLAIMS:**
  - `[OBSERVED]` Throughput scaling on AMD Ryzen 5 5600H CPU:
    - Batch 1: IF $65.3127$, AE $703.6431$, Combined $63.3378$ rows/s
    - Batch 16: IF $1074.2957$, AE $10538.0537$, Combined $1037.1648$ rows/s
    - Batch 64: IF $4181.7430$, AE $38924.4613$, Combined $4024.1637$ rows/s
    - Batch 256: IF $15247.4672$, AE $121813.6978$, Combined $14511.7919$ rows/s
    - Batch 1024: IF $48554.3894$, AE $267547.7323$, Combined $44746.6467$ rows/s
  - `[OBSERVED]` Batch-1 Pipeline Latency: IF $15364.41 \ \mu\text{s}$, AE $1451.79 \ \mu\text{s}$, Combined $15846.50 \ \mu\text{s}$.
  - `[OBSERVED]` Batch-1 Component Decomposition: Preprocessing $985.02 \pm 86.09 \ \mu\text{s}$, IF inference $14379.39 \pm 293.06 \ \mu\text{s}$, AE inference $466.77 \pm 71.82 \ \mu\text{s}$.
  - `[OBSERVED]` Process Memory: Whole-process RSS was $1222.4 \pm 10.2$ MB (reflects Python/NumPy/PyTorch runtime footprint; not isolated model weight memory). CPU utilization $\approx 98.8\%$ of one active core. Total timing observations: 1,125,000.
  - `[OBSERVED]` ARM64 Portability (`HN-AISS-PORT-ARM64-20260817-001 / attempt_001`): Bit-exact match observed on tested $100 \times 115$ Danmini fixture (`ARM64_PASS_A_BIT_EXACT_ON_TESTED_FIXTURE`).
  - `[DESIGN]` Constraint: Resource benchmarks reflect x86 CPU execution; physical NVIDIA Jetson Nano hardware benchmarking was deferred due to hardware unavailability.
- **CLAIM MATURITY TAGS:** `[OBSERVED]`, `[DESIGN]`
- **CONTROLLING SOURCES:** `research/results/rq1-resource-summary.csv`, `research/gates/arm64-portability-gate-closure.json`.
- **EXPERIMENT IDS:** `HN-AISS-R1-RES-X86-20260817-001/attempt_001`, `HN-AISS-PORT-ARM64-20260817-001/attempt_001`.
- **REQUIRED TERMINOLOGY:** `single-threaded x86_64 CPU`, `whole-process RSS`, `userspace test fixture portability`.
- **FORBIDDEN WORDING:** `Jetson Nano benchmark`, `CUDA performance`, `model-only memory`.
- **TABLES / FIGURES:** `Table T7` (Resource & Portability), `Figure F5` (Throughput vs Batch Size).

---

## Block F03: Results — RQ2 Contextual Policy Evaluation

- **BLOCK ID:** `F03`
- **READINESS STATE:** `EVIDENCE_READY`
- **PURPOSE:** Report primary response-policy contrast ($P_2 - P_1$) across unnecessary containment rate ($\Delta\text{UCR}$), attack containment ($\Delta\text{ACR}$), action severity ($\Delta\text{ACS}$), and policy latency.
- **ALLOWED CLAIMS:**
  - `[OBSERVED]` Primary Unnecessary Containment Rate Contrast: $\Delta\text{UCR} = -0.00321694 \pm 0.00003822$ (mean $\pm$ sample SD across 5 AE seeds).
  - `[OBSERVED]` Per-Seed MBB 95% Confidence Intervals ($L=100, B=2000$):
    - Seed 42: $\Delta\text{UCR} = -0.00324684$, 95% CI: $[-0.004445, -0.002266]$, $p = 0.00050$
    - Seed 1337: $\Delta\text{UCR} = -0.00317395$, 95% CI: $[-0.004345, -0.002214]$, $p = 0.00050$
    - Seed 2026: $\Delta\text{UCR} = -0.00317657$, 95% CI: $[-0.004326, -0.002244]$, $p = 0.00050$
    - Seed 7: $\Delta\text{UCR} = -0.00323908$, 95% CI: $[-0.004426, -0.002281]$, $p = 0.00050$
    - Seed 99: $\Delta\text{UCR} = -0.00324824$, 95% CI: $[-0.004350, -0.002295]$, $p = 0.00050$
  - `[OBSERVED]` Matched-null centering test: $p = 1/2001 \approx 0.00050$ across all 5 seeds. Governed hypothesis **H2 is SUPPORTED** under controlled offline evaluation scope.
  - `[OBSERVED]` Attack Containment Rate Contrast: $\Delta\text{ACR} = 0.00000 \pm 0.00000$ across all 80 attack source-file strata (cluster bootstrap 95% CI: $[0.00000, 0.00000]$). Neutral empirical observation; does not constitute equivalence or non-inferiority proof.
  - `[OBSERVED]` Action Severity Contrast: Benign $\Delta\text{ACS} = -0.00643387 \pm 0.00007643$; Attack $\Delta\text{ACS} = 0.00000 \pm 0.00000$. Combined ACS is undefined.
  - `[OBSERVED]` Policy Decision CPU Microbenchmark:
    - $P_0$: Mean $335.92 \ \text{ns}$, Median $301.00 \ \text{ns}$, p99 $851.00 \ \text{ns}$
    - $P_1$: Mean $641.51 \ \text{ns}$, Median $612.00 \ \text{ns}$, p99 $1,323.00 \ \text{ns}$
    - $P_2$: Mean $721.60 \ \text{ns}$, Median $731.00 \ \text{ns}$, p99 $1,533.00 \ \text{ns}$
    - $P_2 - P_1$ difference: Mean difference $\mathbf{80.09036 \ \text{ns}}$, Median difference $\mathbf{119.00 \ \text{ns}}$.
- **CLAIM MATURITY TAGS:** `[OBSERVED]`, `[INTERPRETATION]`
- **CONTROLLING SOURCES:** `research/gates/rq2-gate-closure.json`, `experiments/rq2/HN-AISS-R2-20260817-001/attempt_005/derived/statistical_summary.json`, `experiments/rq2/HN-AISS-R2-20260817-001/attempt_005/derived/policy_latency.json`.
- **EXPERIMENT ID:** `HN-AISS-R2-20260817-001/attempt_005`
- **REQUIRED TERMINOLOGY:** `controlled offline evaluation`, `mean +/- sample SD`, `moving block bootstrap`, `80.09 ns mean latency difference`, `119 ns median latency difference`.
- **FORBIDDEN WORDING:** pooled cross-seed CI, equivalence / non-inferiority proof, misidentifying 80 ns mean latency difference as median, calibrated confidence, end-to-end network latency.
- **TABLES / FIGURES:** `Table T8` (RQ2 Policy Results), `Figure F6` (Forest Plot & Action Severity).

---

## Block F04: Results — RQ4 Systems Operating Envelope

- **BLOCK ID:** `F04`
- **READINESS STATE:** `EVIDENCE_READY`
- **PURPOSE:** Characterize throughput, saturation bracket, queueing behavior, input-record drop loss, and worker RSS memory of the integrated decision pipeline under synthetic offered load.
- **ALLOWED CLAIMS:**
  - `[OBSERVED]` Governed execution: x86_64 CPU-only single-worker synthetic replay across 8 offered load points (1 to 200 rec/s), 9 devices, 5 repetitions, 360/360 valid conditions (`HN-AISS-RQ4 primary attempt_004`).
  - `[OBSERVED]` Total accounting: 247,995 submitted, 228,774 accepted/processed, 19,221 dropped, residual accounting = 0.
  - `[OBSERVED]` **Finding A:** At 50 rec/s load, pipeline approximately tracked offered load ($49.95 \pm 0.05$ rec/s) with zero observed `DROP_NEW` loss and negligible backlog ($0.47 \pm 0.36$ records).
  - `[OBSERVED]` **Finding B:** At 60 rec/s load, all 9 devices exhibited persistent backlog ($25.4 \pm 8.0$ records), post-interval drain ($0.44 \pm 0.14$ s), completion below offered load ($57.56 \pm 0.72$ rec/s), and worker CPU saturation (~100%).
  - `[OBSERVED]` **Finding C:** Empirical saturation transition is bracketed between **50 and 60 records/s**.
  - `[OBSERVED]` **Finding D:** At higher tested loads (80 to 200 rec/s), completion rate reaches a descriptive plateau of approximately **57–58 records/s** while queueing dominates latency.
  - `[OBSERVED]` **Finding E:** At 200 rec/s load, synthetic replay `DROP_NEW` input-record loss reached $21.36 \pm 0.40\%$ macro drop (19,221 total dropped records).
  - `[OBSERVED]` **Finding F:** Worker service time remained stable (median $16.9$ to $17.6$ ms), while 99th-percentile queue wait time escalated from $0.67$ ms (1 rec/s) to $17.34$ s (200 rec/s).
  - `[OBSERVED]` **Finding G:** S4 worker-process RSS remained bounded (mean $578.1 \pm 14.5$ MB, peak $711.0 \pm 5.2$ MB).
  - `[OBSERVED]` **Hypothesis H5:** `H5_NOT_FORMALLY_TESTABLE_AGAINST_PREDEFINED_ACCEPTABILITY_THRESHOLD` (Descriptive operating envelope characterization; no post-hoc threshold used).
  - `[DESIGN]` Boundary: Excludes live packet capture, live feature extraction, database/API services, and network actuation.
- **CLAIM MATURITY TAGS:** `[OBSERVED]`, `[DESIGN]`
- **CONTROLLING SOURCES:** `research/findings/rq4/RQ4-FINDING-FREEZE-20260820-001.json`, `research/gates/rq4-extension-readiness.json`, `research/results/rq4/analysis/summary_table.json`.
- **EXPERIMENT ID:** `HN-AISS-R4-20260818-001 / attempt_004`
- **GIT COMMIT:** `24ee688fe9cabfd01a9c98e27bcd4148b8b3e541` (execution), `a247d1698fbd84cca533b0c7ac56ba6eb4653109` (evidence).
- **REQUIRED TERMINOLOGY:** `synthetic replay DROP_NEW input loss`, `saturation transition bracket 50-60 rec/s`, `descriptive completion plateau ~57-58 rec/s`, `worker-process RSS`.
- **FORBIDDEN WORDING:** `50 rec/s maximum capacity`, `57-58 rec/s guaranteed capacity`, `packet loss / live network loss`, `model weight memory`, `H5 supported/unsupported`.
- **TABLES / FIGURES:** `Table T9` (RQ4 Systems Envelope), `Figure F7` (Throughput & Drop), `Figure F8` (Service vs Queue Latency).

---

## Block G01–G03: Discussion Suite

- **BLOCK IDS:** `G01` (Cross-RQ Discussion), `G02` (Negative-Result Interpretation), `G03` (Practical System Interpretation).
- **READINESS STATE:** `EVIDENCE_READY`
- **PURPOSE:** Synthesize findings across RQ1, RQ2, and RQ4, provide rigorous interpretation of the negative detector fusion result, and contextualize practical deployment implications.
- **ALLOWED CLAIMS:**
  - `[INTERPRETATION]` Standalone Autoencoder dominates the evaluated detector space at primary thresholding because it captures complex non-linear feature correlations across 115 dimensions, whereas simple logical OR fusion with Isolation Forest only adds false alarms.
  - `[INTERPRETATION]` Isolation Forest provides strong ranking discrimination (ROC-AUC 0.9523) but suffers from high operating-point sensitivity at fixed quantile thresholds ($q=0.01$).
  - `[INTERPRETATION]` Consensus-gated demotion ($P_2$) succeeds because false alarms on benign IoT devices frequently exhibit model disagreement ($C=0$), allowing selective action attenuation without degrading attack containment across evaluated botnet strata.
  - `[INTERPRETATION]` System throughput envelope is bounded by Python single-worker compute (~17 ms per decision), demonstrating that lightweight edge deployment requires careful queue management or batching under bursty traffic.
  - `[IMPLEMENTED]` Implementation reality: Phase B6-B1 verified mathematical parity for clean-room stream statistics, but live physical traffic extraction remains an active engineering boundary.
- **CLAIM MATURITY TAGS:** `[INTERPRETATION]`, `[IMPLEMENTED]`
- **CONTROLLING SOURCES:** `research/manuscript-evidence/claim-registry.json`, `research/findings/rq4/RQ4-FINDING-FREEZE-20260820-001.json`.
- **FORBIDDEN WORDING:** `causal proof`, `universal optimality`, `production-grade deployment ready`.

---

## Block H01–H03: Limitations, Threats to Validity & Deferred Scope

- **BLOCK IDS:** `H01` (Limitations), `H02` (Threats to Validity), `H03` (Deferred Work).
- **READINESS STATE:** `EVIDENCE_READY`
- **PURPOSE:** Transparently document all scientific, statistical, system, and dataset limitations and formal project deferrals.
- **ALLOWED CLAIMS:**
  - `[DESIGN]` **Dataset Scope & Age:** N-BaIoT (2018) benchmark represents 9 commercial devices and 2 botnet families (Mirai, BASHLITE); does not encompass contemporary industrial IoT or novel zero-day attack protocols.
  - `[DESIGN]` **Split Protocol:** Partitioning is source-order contiguous without shuffling; cannot be asserted as strictly time-indexed without authoritative timestamp semantics.
  - `[DESIGN]` **Context Regimes:** Context regimes ($\text{CTX\_LOW}$, $\text{CTX\_HIGH}$) are controlled experimental constructs (weighted 0.5 each), not empirical home residential prevalence.
  - `[DESIGN]` **Consensus Construct:** Consensus $C \in \{0,1\}$ is an uncalibrated discrete heuristic reliability signal, not a calibrated probability distribution.
  - `[DESIGN]` **Statistical Inference Boundaries:** RQ1 is descriptive; RQ2 $\Delta\text{ACR}=0$ does not constitute equivalence or non-inferiority; attack cluster bootstrap measures subtype stratum variability across 80 files, not within-capture stochasticity.
  - `[DESIGN]` **Systems Boundaries:** Resource benchmarks and RQ4 systems envelope reflect x86_64 CPU execution; physical NVIDIA Jetson Nano benchmarking was unavailable and formally deferred.
  - `[DESIGN]` **Input Loss vs Network Loss:** RQ4 `DROP_NEW` measures synthetic replay queue drop under overload, not physical network interface packet loss.
  - `[DESIGN]` **Live Compatibility Boundaries:** Live full 115-vector packet adaptation remains an active engineering boundary (Phase B6); model transfer to live physical devices carries domain-shift risks.
  - `[DESIGN]` **Deferred Research:** Online model adaptation (RQ3), dynamic honeypot deception, live kernel firewall actuation, and VLAN reconfiguration are formally deferred.
- **CLAIM MATURITY TAGS:** `[DESIGN]`, `[OBSERVED]`
- **CONTROLLING SOURCES:** `research/gates/research-scope-completion-decision.json`, `research/manuscript-evidence/prohibited-claim-register.json`.
- **TABLES / FIGURES:** `Table T10` (Limitations & Scope Summary).
- **CLAUDE WRITING NOTES:** Maintain uncompromising academic honesty. Do not dilute, minimize, or omit any listed limitation.

---

## Block I01–I02 & J01: Conclusion, Future Work & Abstract

- **BLOCK IDS:** `I01` (Conclusion), `I02` (Future Directions), `J01` (Abstract).
- **READINESS STATE:** `WAITING_EVIDENCE` (Per workflow rules, Conclusion and Abstract are drafted only after Results and Discussion prose blocks are reviewed and finalized).
- **PURPOSE:** Synthesize paper conclusions and outline future research trajectories (physical Jetson validation, live gateway interception, contemporary multi-dataset benchmarks).
