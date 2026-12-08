# HomeNet-AiSS Paper Writing Workflow

**Project:** HomeNet-AiSS
**Purpose:** Define the exact workflow for writing the research paper in parallel with literature review, implementation, experiments, and statistical analysis.
**Manuscript platform:** Shared Overleaf project provided by the supervisor
**Drafting & Audit engine:** Antigravity (operating under strict evidence-constrained drafting and explicit source-backed self-audit)
**Research/evidence control:** HomeNet-AiSS GitHub repository + verified literature + experiment artifacts
**Workflow Amendment:** `PAPER-WORKFLOW-AMENDMENT-20260820-001` (Human authorized tool-role reallocation)
**Reference structure:** *ED-ViTTL: Ensemble Vision Transformer and Transfer Learning Approach for Brain Tumor Classification* (Thakur et al., 2025), used as a **structural/style reference only**, not as methodological authority.
**Status:** Living workflow; updated 2026-08-20 under human workflow decision.

---

## 1. Operating Principle

The paper is not written after the project is finished. It grows alongside the research.

The governing chain is:

```text
Research gap
    -> Research question
    -> Hypothesis
    -> Implementation
    -> Experiment
    -> Raw evidence
    -> Statistical result
    -> Finding
    -> Paper claim
```

Every important manuscript claim must be traceable backward through that chain.

Never use this workflow:

```text
Build something
    -> get some numbers
    -> ask an LLM to invent the research story
```

Use this amended workflow instead:

```text
Research decision / Frozen evidence
    -> evidence pack
    -> Antigravity manuscript-block draft
    -> Antigravity source-backed scientific audit
    -> correction
    -> local non-canonical LaTeX staging
    -> Overleaf sync
    -> final human/supervisor review
```

Antigravity operates as a **strictly constrained drafting and evidence-audit engine**, not a research authority. It is allowed to transform supplied evidence into academic prose and LaTeX. It is not allowed to invent missing evidence, citations, statistics, novelty claims, implementation details, datasets, numbers, or conclusions.

---

## 2. Role Separation

### 2.1 GitHub / HomeNet-AiSS repository - evidence source of truth

The repository is the authoritative source for:

- implemented architecture,
- code and configuration,
- experiment manifests,
- Git commit provenance,
- dataset/version/hash records,
- seeds,
- environment information,
- raw outputs,
- processed metrics,
- reproducible figures/tables,
- research decisions and methodology documents.

A paper statement about what the system **does** must agree with the repository state used for the relevant experiment.

### 2.2 Literature tools / primary papers - external evidence source

Use verified literature for:

- motivation,
- related work,
- prior methods,
- research-gap support,
- baseline justification,
- methodological precedent,
- discussion relative to prior work.

Important scientific claims must trace to primary papers, official standards, or trusted dataset documentation. Summaries are discovery aids, not final evidence.

### 2.3 Antigravity - unified drafting, LaTeX formatting, and scientific audit layer

Under `PAPER-WORKFLOW-AMENDMENT-20260820-001`, Antigravity executes the complete repository-side manuscript preparation loop:

- compiling and verifying section evidence packs from frozen artifacts,
- drafting exactly one manuscript block at a time from supplied evidence,
- formatting blocks into valid Springer Nature-compatible LaTeX,
- conducting an explicit, sentence-by-sentence source-backed scientific audit against frozen findings,
- correcting any unsupported or overstrong phrasing,
- maintaining local non-canonical staging and updating evidence matrices.

Antigravity does not invent citations, fabricate numbers, or soften negative results.

### 2.4 Overleaf - manuscript source of record

The supervisor-shared Overleaf project is the canonical manuscript workspace.

Overleaf contains the current paper text, references, figures, tables, labels, and LaTeX structure. The research repository remains the source of truth for the evidence behind that text.

---

## 3. Reference-Paper Structural Pattern to Reuse

The supplied reference paper follows a useful progression:

```text
Abstract
1. Introduction
2. Related Work
3. Dataset
4. Architectural Novelty and Comparative Differentiation
5. Mathematical Justification
6. Methodology
7. Results and Discussion
8. Potential Limitations and Failure Cases
9. Conclusion
10. Future Directions
References
```

It also uses:

- a contribution list near the end of the Introduction,
- thematic Related Work subsections,
- comparative prior-work tables,
- a dedicated dataset section before detailed method description,
- explicit architecture differentiation,
- mathematical formulations before implementation methodology,
- a pipeline/methodology figure,
- algorithm/pseudocode blocks,
- model/system tables,
- confusion matrices and performance tables in Results,
- explicit limitations/failure cases,
- a separate Future Directions section.

HomeNet-AiSS should follow the same **narrative arc**, while adapting the content to cybersecurity, edge systems, anomaly detection, response policy, deception, and adaptation.

The reference paper is a layout and exposition model only. Its claims, experiments, statistics, and scientific choices are not automatically valid templates for HomeNet-AiSS.

---

## 4. HomeNet-AiSS Recommended Manuscript Structure

The exact section numbering can later be adjusted to the supervisor/template, but the working structure should be:

```latex
\section{Introduction}

\section{Related Work}
\subsection{IoT Anomaly Detection}
\subsection{Contextual Risk and Automated Response}
\subsection{Uncertainty, Reliability, and Detector Consensus}
\subsection{Cyber Deception and Adaptive Defence}
\subsection{Resource-Constrained Edge Security}

\section{Datasets and Traffic Sources}

\section{System Architecture and Comparative Differentiation}
\subsection{Threat Model and Scope}
\subsection{HomeNet-AiSS Architecture}
\subsection{Differentiation from Closest Prior Work}

\section{System Formulation}
\subsection{Notation and Flow Representation}
\subsection{Anomaly Evidence}
\subsection{Contextual Risk Fusion}
\subsection{Detector Consensus / Reliability Proxy}
\subsection{Response Policy}
\subsection{Adaptation Formulation}

\section{Methodology}
\subsection{Data Preparation and Leakage Controls}
\subsection{Feature Extraction}
\subsection{Offline Detector Training and Threshold Selection}
\subsection{Response-Policy Evaluation}
\subsection{Deception and Adaptation Protocol}
\subsection{Edge Testbed and Systems Benchmark}
\subsection{Metrics and Statistical Analysis}
\subsection{Reproducibility Protocol}

\section{Results and Discussion}
\subsection{RQ1: Edge Anomaly Detection}
\subsection{RQ2: Contextual and Consensus-Aware Response}
\subsection{RQ3: Deception-Assisted Adaptation}
\subsection{RQ4: Edge Resource Envelope}
\subsection{Ablation Study}

\section{Potential Limitations and Failure Cases}

\section{Conclusion}

\section{Future Directions}
```

If the required paper template is shorter, sections may be merged, but the evidence boundaries must remain intact.

---

## 5. Manuscript Block Status System

Every block should carry one of these states in our working notes:

| State | Meaning |
|---|---|
| `SKELETON` | Heading exists, no prose required yet |
| `WAITING_EVIDENCE` | Block cannot be safely written yet |
| `EVIDENCE_READY` | Required evidence has been verified |
| `DRAFTED` | Claude draft exists |
| `SCIENTIFIC_REVIEWED` | Draft has been checked against evidence |
| `OVERLEAF_SYNCED` | Reviewed text has been pasted into Overleaf |
| `FROZEN` | Block should not change except for corrections or cross-references |

Do not move directly from `WAITING_EVIDENCE` to `OVERLEAF_SYNCED`.

Recommended control table:

| Block | Phase first writable | Current state | Evidence source | Last reviewed commit/experiment |
|---|---|---|---|---|
| Introduction - problem | Phase 0 | | literature | |
| Introduction - gap | after R0.2 | | literature matrix | |
| Contributions | after R0.2, final after results | | RQs + findings | |
| Related Work | during R0.1 | | verified papers | |
| Datasets | after R0.3 | | dataset manifests | |
| Architecture | Phase 0 design draft; final after implementation | | architecture + repo | |
| System Formulation | after R0.3/R0.4 | | locked methodology | |
| Methodology | after Phase 0 lock | | protocol + configs | |
| RQ1 Results | after R1 experiments | | experiment outputs | |
| RQ2 Results | after policy experiments | | experiment outputs | |
| RQ3 Results | after adaptation experiments | | experiment outputs | |
| RQ4 Results | after systems benchmark | | experiment outputs | |
| Limitations | continuously maintained; finalize near end | | failure logs + threats to validity | |
| Conclusion | after all results | | supported findings only | |
| Future Directions | near final draft | | limitations + scoped extensions | |
| Abstract | last | | final paper | |

---

## 6. Claim-Maturity Tags

While drafting or reviewing, classify important statements internally as:

- `[LITERATURE]` - supported by external literature.
- `[DESIGN]` - describes intended HomeNet-AiSS design.
- `[IMPLEMENTED]` - describes code/system that actually exists.
- `[OBSERVED]` - directly supported by experiment evidence.
- `[INTERPRETATION]` - explanation or inference based on observations.
- `[HYPOTHESIS]` - expected relationship not yet demonstrated.

These tags do not need to appear in the submitted manuscript. They are a drafting control system.

Example:

```text
[DESIGN] The response policy incorporates detector consensus.
```

is acceptable before experiments.

This is not equivalent to:

```text
[OBSERVED] Detector consensus reduced benign containment by 18%.
```

The second statement requires actual experimental evidence.

---

## 7. The Paper-Writing Control Loop

For every manuscript block:

```text
1. Determine block readiness
        |
2. Build evidence packet
        |
3. Verify evidence packet
        |
4. Send one self-contained prompt to Claude
        |
5. Receive LaTeX block
        |
6. Scientific review against sources/repo/results
        |
7. Correct unsupported or overstrong claims
        |
8. Paste approved block into Overleaf
        |
9. Update block status and provenance
```

A block is never accepted merely because the writing sounds academic.

---

# PART I - CLAUDE FREE-TIER WRITING PROTOCOL

## 8. Why We Use Small Self-Contained Prompt Packs

Claude Free should not be expected to remember the entire project across many sessions. Every writing request should therefore be **self-contained**.

Do not send the entire project history each time.

Each prompt should contain only:

```text
A. Stable paper context
B. Exact block objective
C. Allowed facts/evidence
D. Allowed citations
E. Required terminology
F. Forbidden claims
G. Formatting/output contract
```

This minimizes context use, prevents guessing, and makes each block reproducible.

---

## 9. Stable Context Capsule for Claude

Use a compact version of this at the beginning of every serious writing prompt:

```text
PROJECT CONTEXT

HomeNet-AiSS is a final-year capstone and research project studying adaptive cyber-defence for home IoT networks on resource-constrained edge hardware.

The research evaluates:
1. lightweight IoT anomaly detection,
2. contextual response using anomaly evidence, vulnerability context, device importance, and detector consensus,
3. deception-assisted adaptation using confirmed adversarial observations,
4. end-to-end edge latency/resource limits.

Scientific constraints:
- Do not claim "Agentic AI" as the main novelty merely because the system is autonomous.
- IF/Autoencoder agreement is detector consensus/model agreement/reliability proxy, not calibrated confidence unless evidence explicitly proves calibration.
- Do not treat malicious honeypot data as benign normality data.
- Manufacturer/OUI risk is not exact device-specific CVE/CVSS evidence.
- Firewall DROP is BLOCK/CONTAIN, not VLAN isolation.
- Do not invent citations, data, code behavior, metrics, statistics, results, novelty, or significance.
- If evidence is missing, mark it as [EVIDENCE REQUIRED] rather than filling the gap.
```

Keep this capsule short. Add only information relevant to the requested block.

---

## 10. Universal Claude Writing Prompt Wrapper

Use this wrapper for every block.

```text
ROLE
You are acting only as an academic writing and LaTeX drafting engine.
You are not responsible for research discovery or fact generation.

TASK
Draft the specified manuscript block using ONLY the evidence below.

BLOCK
<block ID and exact section/subsection>

PURPOSE OF THIS BLOCK
<what this block must accomplish>

ALLOWED EVIDENCE
<verified bullet points, values, definitions, experiment results, citations>

ALLOWED CITATION KEYS
<exact BibTeX keys Claude may use>

TERMINOLOGY / SCIENTIFIC CONSTRAINTS
<block-specific constraints>

FORBIDDEN
- Do not invent citations.
- Do not invent numerical values.
- Do not infer implementation details not explicitly supplied.
- Do not claim statistical significance unless a supplied test supports it.
- Do not call a hypothesis a finding.
- Do not claim novelty beyond the supplied gap evidence.
- Do not use "state-of-the-art", "proves", "guarantees", or equivalent language unless explicitly authorized.
- If required evidence is missing, insert: \textbf{[EVIDENCE REQUIRED: ...]}.

STYLE
- Formal academic prose.
- Match the narrative density and section progression of the supplied reference paper, but do not imitate or copy its wording.
- Prefer precise technical language over promotional language.
- Avoid repetitive claims.
- Maintain clear transitions between paragraphs.

OUTPUT CONTRACT
- Return valid LaTeX only.
- Return only the requested block, not the entire paper.
- Preserve any supplied labels/citation keys exactly.
- Do not add a bibliography.
- Do not explain your process outside the LaTeX.
```

---

## 11. Free-Tier Token Discipline

To make Claude Free practical:

1. Write one **subsection or logical block** per prompt.
2. Do not paste full papers into Claude unless absolutely necessary.
3. For Related Work, send a compact verified matrix containing only papers relevant to that subsection.
4. For Methodology, send exact configs/schema snippets relevant to that subsection, not the entire repository.
5. For Results, send the experiment summary, raw metric references, and statistical outputs required for that result block.
6. Reuse the Stable Context Capsule rather than long project explanations.
7. If a draft needs revision, send the current block + reviewer corrections, not the entire conversation history.
8. Start a new Claude chat when context becomes noisy; every prompt pack is designed to survive a fresh session.

---

# PART II - BLOCK-BY-BLOCK PAPER PLAN

## 12. Block A - Title, Author Metadata, and Keywords

### When to write

- Title: provisional in Phase 0, finalize near the end.
- Authors/affiliations: early.
- Keywords: after RQs/contributions stabilize.

### Evidence required

- official project name,
- team/author order supplied by supervisor,
- affiliation format from the Overleaf template,
- final contribution wording before title freeze.

### Claude use

Minimal. Do not ask Claude to invent affiliations or author order.

### Rule

The title must not make an unsupported novelty claim such as "calibrated", "state-of-the-art", or "agentic" unless the final work genuinely supports it.

---

## 13. Block B - Abstract

### Reference-paper pattern

The reference paper's abstract contains:

1. problem/challenge,
2. proposed system,
3. principal architectural idea,
4. dataset and experimental protocol,
5. principal numerical results,
6. concise significance statement.

### HomeNet-AiSS abstract structure

```text
Sentence group 1: Home IoT security problem and research challenge.
Sentence group 2: What HomeNet-AiSS is.
Sentence group 3: What is experimentally compared.
Sentence group 4: Datasets/testbed and evaluation protocol.
Sentence group 5: Main RQ1-RQ4 numerical findings.
Sentence group 6: Supported conclusion + resource trade-off/limitation if important.
```

### When to write

**Last.** Create only a placeholder before experiments are complete.

### Required evidence

- final research gap,
- final contribution statement,
- exact datasets/testbed,
- final baselines,
- final statistical results,
- key systems measurements,
- supported conclusion.

### Never do

- put expected results into the abstract,
- copy proposal success targets as achieved values,
- claim significance without the actual statistical test,
- hide a major negative result.

---

## 14. Block C - Introduction

Write the Introduction as several small blocks rather than one giant prompt.

### C1 - Problem significance

**Purpose:** Establish why autonomous/edge IoT defence matters.

Evidence pack:

- verified IoT security literature,
- trusted vulnerability/threat statistics if used,
- foundational examples such as IoT botnet behaviour only when properly sourced,
- limitations of unmanaged consumer IoT.

Status: writable during Phase 0 literature review.

### C2 - Technical challenge

**Purpose:** Explain why the problem is not solved by simple anomaly detection.

Cover, when supported:

- heterogeneous normal behaviour,
- false positives,
- contextual severity,
- uncertainty/reliability of detectors,
- response cost,
- adaptation to evolving attacks,
- edge constraints.

Status: writable after literature clusters exist.

### C3 - Existing approach limitations

**Purpose:** Funnel from broad field to nearest prior work.

Only use verified literature matrix evidence.

Do not write generic claims such as "no system has ever..." without evidence.

### C4 - Research gap

**Purpose:** State the unresolved issue HomeNet-AiSS tests.

Required evidence:

```text
Claimed gap
Supporting papers
What they do
What remains unresolved
How HomeNet-AiSS addresses it
Experiment that tests the gap
```

Status: only after Gate R0.2.

### C5 - Proposed research direction

Describe the system at a high level:

```text
traffic
-> flows/features
-> anomaly evidence
-> contextual risk
-> detector consensus/reliability
-> response
-> deception
-> adaptation
-> re-evaluation
```

Use design language until components are actually implemented.

### C6 - Contributions

The reference paper explicitly lists contributions near the Introduction. HomeNet-AiSS should do the same.

Possible final format:

```latex
The main contributions of this work are as follows:
\begin{itemize}
  \item ...
  \item ...
  \item ...
\end{itemize}
```

Contribution candidates remain provisional until literature review and experiments support them.

A contribution should state **what is evaluated**, not merely what components are combined.

Good pattern:

```text
A reproducible evaluation of whether contextual risk + detector consensus reduces unnecessary containment relative to defined baselines on an edge-constrained IoT testbed.
```

Weak pattern:

```text
A novel system combining AI, honeypots, CVEs, and automation.
```

### C7 - Paper organization paragraph

Write last within the Introduction, once section order is stable.

Mirror the reference paper's concise "The rest of this paper is organized as follows" pattern.

---

## 15. Block D - Related Work

The reference paper groups prior work thematically rather than writing one paragraph per paper. HomeNet-AiSS should do the same.

### D1 - IoT anomaly detection

Evidence packet fields:

- paper/citation key,
- detector,
- dataset,
- per-device/per-class/global modelling,
- evaluation method,
- metrics,
- edge hardware if any,
- limitations relevant to HomeNet-AiSS.

### D2 - Contextual risk and automated response

Focus on:

- anomaly-to-response mechanisms,
- vulnerability/context integration,
- device criticality,
- autonomous containment,
- response cost or utility.

### D3 - Uncertainty, confidence, reliability, detector consensus

Critical terminology:

- distinguish calibrated uncertainty/confidence from simple model agreement,
- never cite detector agreement as calibrated confidence unless the source explicitly validates calibration.

### D4 - Cyber deception and adaptive defence

Focus on:

- IoT honeypots,
- adaptive honeypots,
- attacker telemetry,
- feedback learning,
- whether deception data actually updates detection/policy,
- safeguards against training contamination.

### D5 - Resource-constrained edge security

Focus on:

- Raspberry Pi / Jetson / gateway IDS,
- latency,
- throughput,
- CPU/RAM,
- packet/flow loss,
- deployment constraints.

### D6 - Related-work comparison table

The reference paper uses comparative tables that list method, dataset, limitation, and how the proposed study addresses the limitation. HomeNet-AiSS should create a defensible equivalent.

Recommended columns:

| Work | Detection | Context/Risk | Reliability/Consensus | Automated Response | Deception | Adaptation | Edge Eval | Main Limitation Relative to Our RQ |
|---|---|---|---|---|---|---|---|---|

Do not write "How our study addresses it" until the corresponding HomeNet-AiSS experiment is actually defined.

### Claude prompt strategy

Send one Related Work subsection at a time with 5-10 verified papers maximum. Provide exact allowed citation keys and concise paper facts.

Claude must synthesize by themes and differences, not merely summarize paper A, then B, then C.

---

## 16. Block E - Datasets and Traffic Sources

This mirrors the dedicated Dataset section in the reference paper.

### When to write

After Gate R0.3 locks datasets/splits/features.

### Required content

For every public dataset:

- official dataset name,
- exact source,
- version/date when available,
- hash/manifests where practical,
- included devices/classes,
- benign/malicious labels used by this study,
- attack families/variants,
- selected features or transformation,
- exclusions,
- split strategy,
- held-out strategy,
- leakage controls.

For the live testbed:

- device/emulator inventory,
- network topology,
- traffic capture method,
- benign activity protocol,
- controlled attack/replay protocol,
- timestamps/experiment correlation,
- ethical/safety containment.

### Tables

Recommended:

**Table: Dataset and traffic-source summary**

| Source | Device/classes | Benign samples | Attack families | Role in study | Split strategy |
|---|---|---:|---|---|---|

**Table: Held-out attack/device mapping** if applicable.

### Prohibited shortcut

Do not copy proposal/PRD statements like "N-BaIoT + UNSW-NB15" into the final paper until exact usage is locked and implemented.

---

## 17. Block F - System Architecture and Comparative Differentiation

This adapts the reference paper's dedicated architectural novelty/differentiation section.

### F1 - Threat model and scope

Define:

- protected environment,
- trusted components,
- adversary capabilities,
- observed traffic,
- attack classes in scope,
- attacks out of scope,
- assumptions,
- safety boundaries.

This is especially important for cybersecurity and should not be omitted simply because the reference paper did not need it.

### F2 - High-level architecture

Describe the actual research architecture:

```text
Data plane
-> ingestion / flow construction

Control plane
-> detection
-> risk / response policy
-> action
-> deception

Learning/adaptation plane
-> confirmed adversarial evidence
-> adaptation
-> validation gate
-> safe update
```

### F3 - Architecture figure

The reference paper uses a methodology/pipeline figure. HomeNet-AiSS should include a reproducible architecture figure showing:

- traffic source,
- feature extraction,
- detector(s),
- A/V/D/C signals,
- policy,
- MONITOR/RATE_LIMIT/BLOCK/REDIRECT,
- honeypot,
- adaptation validation gate,
- storage/evidence paths where useful.

Figure source should be version controlled where practical.

### F4 - Comparative differentiation table

Compare only against nearest prior work verified during R0.1/R0.2.

Recommended columns:

| System | Per-device anomaly | Vulnerability context | Device importance | Reliability treatment | Automated action | Deception feedback | Edge benchmark | Reproducibility |
|---|---|---|---|---|---|---|---|---|

Do not mark HomeNet-AiSS as superior unless experiments support the dimension being compared.

### Design vs implementation rule

Before implementation is complete, use:

```text
"The architecture is designed to..."
```

After verification, use:

```text
"The implementation performs..."
```

---

## 18. Block G - System Formulation / Mathematical Justification

The reference paper includes a dedicated mathematical section before methodology. HomeNet-AiSS should do the same where mathematics improves clarity.

Do not add equations merely to make the paper look technical.

### G1 - Notation

Define only quantities actually used, e.g.:

```text
x     flow feature vector
A     normalized anomaly evidence
V     vulnerability-context signal
D     device-importance signal
C     detector-consensus / reliability proxy
R     contextual risk value
pi    response policy
```

### G2 - Anomaly evidence

Document how individual detector scores are transformed to comparable scales.

Do not combine raw Isolation Forest and Autoencoder outputs without a documented normalization procedure.

### G3 - Contextual risk fusion

If retained after Phase 0, define the exact function used in experiments, e.g. a weighted formulation or another locked function.

Weights and selection procedures must come from the experiment contract, not from the writing model.

### G4 - Detector consensus / reliability proxy

Define mathematically what agreement means.

Explicitly state that it is not assumed to be calibrated confidence unless the calibration experiment supports that interpretation.

### G5 - Response policy

Define policy inputs and action set:

```text
MONITOR
RATE_LIMIT
BLOCK / CONTAIN
REDIRECT
```

If a cost function is used, define it before final result inspection and justify it.

### G6 - Adaptation formulation

Describe exactly which component adapts:

- threshold,
- policy,
- ensemble weighting,
- attack-memory classifier,
- other experimentally justified component.

Do not imply that malicious honeypot samples are blindly merged into benign normality training.

### Claude use

For equations, provide the exact approved equations to Claude. Ask it to explain them in prose and produce LaTeX. Do not ask Claude to derive the research formulation independently.

---

## 19. Block H - Methodology

This block must describe what was actually done, not what the proposal originally intended.

Write it after the Phase 0 experiment contract is locked, then update implementation-specific details as code stabilizes.

### H1 - Data preparation and leakage controls

Include:

- source acquisition,
- hashes/versioning,
- cleaning,
- split logic,
- duplicate handling,
- normalization fitting boundary,
- held-out attack-family/variant policy,
- test-set isolation.

### H2 - Feature extraction

Include:

- flow definition,
- feature schema,
- directionality,
- timeout/window policy,
- categorical handling,
- normalization,
- deterministic replay validation.

### H3 - Detector training and threshold selection

For each retained detector:

- training data,
- architecture/hyperparameters,
- seed,
- optimization method if applicable,
- threshold-selection procedure,
- validation protocol,
- freeze point.

Final-test information must not be used for threshold/hyperparameter selection.

### H4 - Response-policy evaluation

Define:

```text
P0: anomaly-only baseline
P1: contextual risk baseline
P2: contextual + consensus/reliability policy
```

or the final locked equivalents.

Include response ground truth/cost definition and evaluation protocol.

### H5 - Deception and adaptation protocol

Include:

- honeypot/emulator setup,
- network isolation,
- confirmed-malicious criteria,
- collected evidence,
- feature mapping,
- adaptation target,
- held-out variant protocol,
- validation gate,
- rollback/failure handling.

### H6 - Edge testbed

Include:

- Jetson Nano 4GB or final hardware,
- OS/runtime versions,
- topology,
- capture interface,
- traffic generation/replay,
- load points,
- metrics sampling.

### H7 - Metrics and statistics

Predeclare metrics actually used.

Detection:

- precision,
- recall/TPR,
- FPR,
- F1,
- confusion matrix,
- PR-AUC / ROC-AUC where appropriate.

Response:

- attack containment TPR,
- benign containment FPR,
- unnecessary block/contain count,
- severity error,
- policy cost if retained,
- mitigation latency.

Systems:

- throughput,
- CPU,
- RAM,
- queue depth,
- packet/flow loss,
- detection/decision/action latency.

Statistics:

- confidence intervals,
- effect sizes,
- paired tests appropriate to the experiment and assumptions.

Do not choose a statistical test because it gives a desirable p-value.

### H8 - Reproducibility protocol

State the traceability rule:

```text
Experiment ID
+ Git commit
+ config
+ dataset/version/hash
+ seed
+ environment
+ raw outputs
```

Mention preservation of failed runs and separation of raw evidence from derived tables/figures.

---

## 20. Block I - Results and Discussion

This section is **locked until real experiment outputs exist**.

Do not insert invented placeholder numbers.

Use commented placeholders such as:

```latex
% TODO: Populate after HN-AISS-R1 experiments are complete.
```

### I1 - RQ1: Anomaly detection

Evidence pack should contain:

- experiment IDs,
- commit SHA,
- dataset/split,
- detector configurations,
- metrics per device/class,
- aggregate metrics,
- CIs/statistics,
- latency/CPU/RAM if part of RQ1,
- failure cases.

Recommended outputs:

- detector comparison table,
- score distribution plot,
- PR/ROC curve where appropriate,
- per-class confusion matrices,
- latency/resource table.

Writing order:

```text
Observation
-> quantitative comparison
-> statistical/effect-size statement
-> error/failure pattern
-> cautious interpretation
```

### I2 - RQ2: Response policy

Compare locked policies/baselines.

Evidence:

- attack containment,
- benign containment,
- unnecessary blocking,
- severity error,
- policy cost,
- mitigation latency,
- paired statistical comparisons,
- representative decision failures.

Do not describe detector consensus as confidence unless calibration evidence supports it.

### I3 - RQ3: Deception-assisted adaptation

Must report before/after on a held-out variant/family without leakage.

Evidence:

- adaptation input samples,
- held-out test definition,
- TPR/FPR/precision/F1 before,
- same metrics after,
- policy drift if relevant,
- degradation as well as improvement,
- statistical uncertainty.

A negative result is a result.

### I4 - RQ4: Edge resource envelope

Recommended plots:

- latency vs throughput,
- CPU vs throughput,
- RAM vs throughput,
- packet/flow drop vs throughput,
- queue depth vs throughput,
- detection quality vs load if it changes.

The goal is to identify an operating envelope, not merely report a single average latency.

### I5 - Ablation study

Minimum conceptual progression:

```text
B0: anomaly only
B1: + vulnerability context
B2: + device importance
B3: + consensus/reliability
Proposed: + adaptation (if retained)
```

Report metrics relevant to the RQ, not only overall accuracy.

### Results writing rule for Claude

Provide Claude an evidence table like:

```text
EXPERIMENT: HN-AISS-...
COMMIT: ...
CONFIG: ...
DATASET HASH: ...
BASELINE A: ...
PROPOSED: ...
PRIMARY METRIC: ...
95% CI: ...
STAT TEST: ...
P-VALUE: ...
EFFECT SIZE: ...
FAILURE CASES: ...
INTERPRETATION ALLOWED: ...
INTERPRETATION NOT ALLOWED: ...
```

Then ask for one result subsection only.

---

## 21. Block J - Potential Limitations and Failure Cases

The reference paper dedicates a full section to limitations and observed failure cases. HomeNet-AiSS should do the same.

Maintain this section throughout the project rather than inventing limitations at the end.

Categories:

### Internal validity

- leakage risk,
- duplicate flows,
- threshold tuning,
- normalization leakage,
- replay artifacts,
- mislabeled data.

### External validity

- limited devices,
- limited attack families,
- public-dataset age,
- lab vs real-home traffic,
- hardware specificity.

### Construct validity

- detector agreement vs true confidence,
- vendor risk vs exact vulnerability state,
- device-importance weights,
- attack severity labels,
- policy-cost assumptions.

### Systems limitations

- Jetson throughput ceiling,
- memory constraints,
- packet loss,
- latency under load,
- enforcement topology constraints.

### Adaptation risks

- poisoning,
- concept drift,
- malicious evidence quality,
- over-adaptation,
- benign FPR increase.

### Failure-case evidence

Use actual misdetections, false containment events, dropped flows, model disagreements, failed experiments, and honeypot/testbed issues.

Do not sanitize negative evidence out of the manuscript.

---

## 22. Block K - Conclusion

Write only after the main experiments and statistics are complete.

Recommended structure:

```text
1. Restate the investigated problem.
2. Briefly describe the evaluated system/design.
3. Answer RQ1 with evidence.
4. Answer RQ2 with evidence.
5. Answer RQ3 with evidence.
6. Answer RQ4 with evidence.
7. State the most defensible overall finding.
8. Mention major limitation/trade-off.
```

Do not introduce new experiments, citations, or claims in the Conclusion.

Do not write:

```text
"HomeNet-AiSS proves..."
```

Prefer:

```text
"Under the evaluated conditions, the results indicate/support/show..."
```

with strength proportional to the evidence.

---

## 23. Block L - Future Directions

The reference paper separates future directions from limitations. Follow the same pattern.

Future work should emerge from:

- limitations observed in experiments,
- out-of-scope items deliberately deferred,
- nearest-prior-work gaps not addressed,
- scalability/validation needs.

Possible categories only if justified by final results:

- additional IoT device classes,
- additional attack families,
- stronger uncertainty calibration,
- richer vulnerability identification,
- true VLAN quarantine,
- alternative adaptation mechanisms,
- additional edge hardware,
- longer-duration concept-drift studies,
- real-home deployment validation.

Do not use Future Directions as a dumping ground for unimplemented promises from the original proposal.

---

## 24. Block M - References and BibTeX

Maintain one verified bibliography source.

Preferred flow:

```text
Consensus discovery
-> primary-paper verification
-> Zotero entry
-> stable BibTeX key
-> references.bib in Overleaf
-> Claude receives only allowed keys
```

Never let Claude create bibliographic metadata from memory.

If a citation is not verified, use:

```text
[CITATION VERIFICATION REQUIRED]
```

rather than inventing a DOI, venue, page range, or author list.

---

# PART III - FIGURES, TABLES, AND ALGORITHMS

## 25. Figure Workflow

The reference paper makes heavy use of pipeline diagrams, training curves, confusion matrices, and comparative plots. HomeNet-AiSS should use figures as evidence, not decoration.

Candidate figures:

1. HomeNet-AiSS architecture.
2. Scientific decision flow (A, V, D, C -> policy).
3. Testbed topology.
4. Detector score distributions.
5. PR/ROC curves where appropriate.
6. Response-policy baseline comparison.
7. Ablation results.
8. Pre/post adaptation results.
9. Latency vs throughput.
10. CPU/RAM vs load.

Rules:

- plots must be generated from preserved data,
- plot-generating code must be reproducible,
- captions must state what the figure shows, not over-interpret it,
- file names should identify experiment/result source,
- figures must not contain manually altered values.

Suggested naming:

```text
fig_rq1_detector_pr_curve.pdf
fig_rq2_policy_containment.pdf
fig_rq3_adaptation_before_after.pdf
fig_rq4_latency_throughput.pdf
```

---

## 26. Table Workflow

Candidate tables:

1. Related-work comparison.
2. Dataset/device/attack summary.
3. Feature schema.
4. Detector configuration.
5. Response-policy definition.
6. RQ1 detector results.
7. RQ2 policy results.
8. Ablation results.
9. RQ3 adaptation results.
10. RQ4 resource results.

Every numerical table must have a known source artifact.

Recommended provenance note in working files:

```text
Table ID: T-RQ2-01
Generated from: experiments/HN-AISS-.../metrics.json
Script: scripts/make_table_rq2.py
Git commit: ...
```

The provenance note does not need to appear in the published table.

---

## 27. Algorithm / Pseudocode Workflow

The reference paper includes algorithm blocks. HomeNet-AiSS may use pseudocode where it makes the method clearer, especially for:

- flow construction,
- score normalization,
- risk/policy evaluation,
- adaptation validation gate.

Pseudocode must describe actual implemented or experimentally evaluated logic.

Do not allow Claude to invent an algorithm from a prose description. Provide the approved logic or code-level behavior first, then ask Claude to format it as LaTeX pseudocode.

---

# PART IV - EVIDENCE PACKS

## 28. Literature Evidence Pack Format

Use this compact structure for Claude:

```text
BLOCK: D3 - Uncertainty, Reliability, and Detector Consensus

PAPER 1
Citation key: ...
Problem: ...
Method: ...
Dataset: ...
Relevant finding: ...
Limitation: ...
Relation to HomeNet-AiSS: ...
Verified from primary source: YES

PAPER 2
...

SYNTHESIS FACTS ALLOWED
- ...
- ...

GAP CLAIM STATUS
- supported / partially supported / unresolved

FORBIDDEN CLAIMS
- ...
```

---

## 29. Methodology Evidence Pack Format

```text
BLOCK: H3 - Detector Training and Threshold Selection

REPOSITORY COMMIT: <sha>
FILES/CONFIGS:
- ...

DATASET:
- exact version/source/hash

TRAINING DATA:
- ...

VALIDATION DATA:
- ...

TEST DATA:
- ...

MODEL:
- ...

HYPERPARAMETERS:
- ...

THRESHOLD METHOD:
- ...

SEEDS:
- ...

LEAKAGE CONTROLS:
- ...

IMPLEMENTED/VERIFIED BEHAVIOR:
- ...

DO NOT SAY:
- anything not represented above
```

---

## 30. Results Evidence Pack Format

```text
BLOCK: I2 - RQ2 Response Policy

RQ: ...
HYPOTHESIS: ...

EXPERIMENT IDS:
- ...

GIT COMMITS:
- ...

DATASET / TESTBED:
- ...

BASELINES:
- ...

PROPOSED:
- ...

METRICS:
- ...

RAW NUMBERS:
- ...

CONFIDENCE INTERVALS:
- ...

STATISTICAL TEST:
- ...

EFFECT SIZE:
- ...

FAILURE CASES:
- ...

SUPPORTED FINDING:
- ...

UNSUPPORTED / FORBIDDEN INTERPRETATION:
- ...
```

---

## 31. Revision Prompt Format

When a Claude draft needs correction, do not regenerate the whole section blindly.

Use:

```text
TASK
Revise the LaTeX block below without changing claims that are already supported.

CURRENT BLOCK
<LaTeX>

REVIEW FINDINGS
1. Claim X is too strong. Replace with ...
2. Citation Y does not support sentence Z. Remove/rewrite.
3. Terminology must use "detector consensus", not "confidence".
4. Number N must remain exactly ...

DO NOT
- add new citations,
- introduce new claims,
- change numerical values,
- rewrite unaffected paragraphs unnecessarily.

OUTPUT
Corrected LaTeX block only.
```

This saves free-tier context and minimizes accidental drift.

---

# PART V - OVERLEAF INTEGRATION

## 32. Overleaf File Organization

If the supervisor template permits multiple files, prefer:

```text
main.tex
sections/
  01_introduction.tex
  02_related_work.tex
  03_data.tex
  04_architecture.tex
  05_formulation.tex
  06_methodology.tex
  07_results.tex
  08_limitations.tex
  09_conclusion.tex
  10_future_work.tex
figures/
tables/
references.bib
```

If the shared template is a single `.tex` file, maintain the same logical blocks using comments and labels.

Do not restructure the supervisor's template without checking what the template expects.

---

## 33. Overleaf Paste Protocol

Before pasting a Claude block:

1. Confirm the block is `SCIENTIFIC_REVIEWED`.
2. Compile the current Overleaf project.
3. Paste only the intended block.
4. Compile again.
5. Fix LaTeX errors without changing scientific meaning.
6. Check citations resolve.
7. Check figure/table labels resolve.
8. Read the preceding and following paragraph for continuity.
9. Mark block `OVERLEAF_SYNCED` in working notes.

Never paste a full generated paper over the supervisor's existing document.

---

## 34. Placeholder Policy

Allowed early placeholder:

```latex
% TODO: RQ2 results will be populated after locked policy experiments.
```

Not allowed:

```latex
Our method achieved 95\% accuracy. % placeholder
```

Never use fake numerical placeholders.

---

# PART VI - WRITING SCHEDULE ALONGSIDE THE RESEARCH ROADMAP

## 35. Phase 0 - Research Lock

### Research work

- systematic/current literature review,
- nearest prior work,
- novelty threats,
- defensible gap,
- RQs,
- hypotheses,
- dataset/split/feature lock,
- metrics/statistics,
- experimental protocol,
- reproducibility plan.

### Paper work in parallel

Write/skeleton:

- title placeholder,
- Introduction C1-C3,
- Related Work D1-D5,
- related-work comparison table,
- Research Gap C4 after R0.2,
- proposed direction C5,
- provisional contributions C6,
- Threat Model F1,
- architecture design draft F2/F3,
- dataset section after R0.3,
- formulation after R0.3/R0.4,
- Methodology skeleton.

Do **not** write Results or final Conclusion.

---

## 36. Phase 1 - Offline ML / Detector Evaluation

### Research work

- deterministic feature pipeline,
- IF/AE/ensemble if retained,
- score normalization,
- threshold selection,
- detector metrics,
- latency/resource measurements.

### Paper work

- finalize feature extraction methodology,
- finalize detector methodology,
- add model/configuration table,
- write RQ1 Results only after experiment outputs are frozen,
- add RQ1 figures/tables,
- add observed RQ1 failure cases to Limitations.

---

## 37. Phase 2 - Response Policy Evaluation

### Research work

- P0/P1/P2 or final baselines,
- contextual risk evaluation,
- detector-consensus/reliability evaluation,
- action-cost evaluation,
- ablations.

### Paper work

- finalize policy formulation,
- finalize response methodology,
- write RQ2 Results,
- add policy comparison table/plot,
- write ablation subsection,
- update limitations/construct-validity discussion.

---

## 38. Phase 3 - Live Edge Testbed

### Research work

- gateway/SPAN capture,
- live ingestion,
- action execution,
- rollback,
- controlled network tests.

### Paper work

- replace architecture design language with verified implementation language where appropriate,
- finalize testbed topology figure,
- finalize live experimental setup,
- record enforcement limitations,
- update threat model and safety boundaries.

---

## 39. Phase 4/5 - Deception and Adaptation

### Research work

- isolated honeypot/emulator,
- confirmed-malicious criteria,
- adaptation mechanism,
- held-out variants,
- before/after evaluation.

### Paper work

- finalize deception/adaptation methodology,
- write RQ3 Results,
- include adaptation figure/table,
- document negative effects/drift,
- update limitations.

---

## 40. Phase 6 - Systems Benchmark

### Research work

- load sweep,
- CPU/RAM,
- throughput,
- packet/flow loss,
- queue depth,
- end-to-end latency,
- operational ceiling.

### Paper work

- write RQ4 Results,
- generate systems plots,
- state the operating envelope,
- document hardware-specific limitations.

---

## 41. Final Statistical Analysis and Paper Freeze

### Research work

- final statistical tests,
- CIs/effect sizes,
- cross-check experiment provenance,
- reproduction run where feasible.

### Paper work

- finalize Results/Discussion,
- finalize Limitations,
- write Conclusion,
- write Future Directions,
- revise Contributions to match what was actually supported,
- write Abstract last,
- final citation audit,
- final figure/table audit,
- consistency check against repository.

---

# PART VII - FINAL CLAIM AUDIT

## 42. Manuscript Claim Ledger

For every major claim, maintain a ledger entry such as:

| Claim ID | Manuscript claim | Type | Source | Experiment/statistic | Status |
|---|---|---|---|---|---|
| C-001 | ... | LITERATURE | citation keys | - | verified |
| C-002 | ... | OBSERVED | HN-AISS-R1-... | CI/test | verified |
| C-003 | ... | INTERPRETATION | C-002 + prior work | - | reviewed |

Any important claim without a source stays out of the final manuscript.

---

## 43. Language Audit

Search the manuscript for high-risk phrases:

```text
state-of-the-art
proves
guarantees
novel
first
significantly better
confidence
isolates / isolation
exact CVE
self-learning
real-time
```

For each occurrence, verify that the evidence justifies the wording.

Examples:

- `confidence` -> use only if calibration is validated; otherwise `detector consensus`, `model agreement`, or `reliability proxy`.
- `isolation` -> use only for true quarantine/VLAN isolation; otherwise `block` or `contain`.
- `significantly` -> use only when an appropriate statistical test supports the statement.
- `novel` / `first` -> requires literature support, not intuition.
- `real-time` -> requires measured latency/throughput conditions.

---

## 44. Numbers Audit

Every number in the paper must be classified as one of:

```text
external literature value
configured parameter
dataset property
measured experiment result
derived statistic
```

For every result number, confirm:

```text
paper value
== derived table/figure
== analysis output
== raw experiment evidence
```

No manual metric edits.

---

## 45. Citation Audit

Before final submission:

- every citation key resolves,
- every paper exists,
- author/year/title metadata is verified,
- important numerical claims match the primary source,
- no citation is attached to a claim the source does not support,
- references not cited in text are removed if template/style requires,
- no Claude-invented references remain.

---

## 46. Reproducibility Audit

Before final paper freeze, verify that every main result table/figure has:

```text
Research question
Hypothesis
Experiment ID
Git commit
Dataset/version/hash
Config
Seed
Environment
Raw output
Analysis script
Derived artifact
```

If this chain cannot be reconstructed, the result is not publication-ready.

---

# PART VIII - PRACTICAL SESSION FLOW

## 47. Typical Writing Session During Phase 0

Example: writing Related Work subsection D3.

```text
1. ChatGPT/Research tools identify 6 relevant papers.
2. Primary sources are verified.
3. Literature matrix is updated.
4. ChatGPT prepares a compact D3 evidence packet.
5. User opens a fresh Claude chat.
6. User pastes Stable Context Capsule + universal wrapper + D3 evidence packet.
7. Claude returns only LaTeX for D3.
8. User brings Claude output back to ChatGPT for scientific review.
9. Unsupported sentences/citations are corrected.
10. User pastes reviewed D3 into Overleaf.
11. Overleaf compiles.
12. D3 status becomes OVERLEAF_SYNCED.
```

---

## 48. Typical Results-Writing Session

Example: RQ2 results.

```text
1. Codex runs the locked RQ2 experiment.
2. Experiment outputs are committed/referenced and preserved.
3. ChatGPT analyzes metrics/statistics.
4. Supported finding is written explicitly before prose drafting.
5. RQ2 evidence packet is created.
6. Claude receives only that packet and allowed interpretation.
7. Claude drafts the RQ2 LaTeX subsection.
8. ChatGPT checks every numerical and inferential claim.
9. Figure/table references are inserted.
10. Reviewed block is pasted into Overleaf.
```

Claude never sees a vague instruction such as:

```text
"Write convincing results showing our model is better."
```

---

# PART IX - BLOCK-SPECIFIC CLAUDE PROMPT STARTERS

## 49. Introduction Block Starter

```text
BLOCK: C4 - Research Gap
PURPOSE: State the unresolved research problem that motivates HomeNet-AiSS.

Use only the supplied nearest-prior-work evidence.
Do not claim no prior work exists unless the evidence explicitly establishes that.
Distinguish what prior systems do from what remains unevaluated.
End by motivating the experiment, not by claiming the proposed approach already succeeds.

OUTPUT: 1-2 LaTeX paragraphs only.
```

---

## 50. Related Work Block Starter

```text
BLOCK: D2 - Contextual Risk and Automated Response
PURPOSE: Synthesize the supplied papers by approach family, assumptions, signals, automated actions, and limitations relevant to RQ2.

Do not write one paragraph per paper.
Use only allowed BibTeX keys.
End with a cautious synthesis of the unresolved issue; do not claim novelty beyond supplied evidence.

OUTPUT: LaTeX subsection body only.
```

---

## 51. Methodology Block Starter

```text
BLOCK: H4 - Response-Policy Evaluation
PURPOSE: Describe exactly how P0/P1/P2 are evaluated.

The supplied experiment contract is authoritative.
Do not infer thresholds, labels, action costs, or statistics.
Use future tense only for not-yet-run protocol descriptions; use past tense once the experiment was actually executed and the paper is being finalized.

OUTPUT: LaTeX subsection body only.
```

---

## 52. Results Block Starter

```text
BLOCK: I2 - RQ2 Results
PURPOSE: Report the observed comparison between the response policies and answer RQ2 without overstating causality.

Every number must come from the supplied evidence packet.
State confidence intervals/effect sizes/test results exactly as provided.
Report negative or mixed findings.
Separate observation from interpretation.
Do not use "significant" unless the supplied statistical analysis supports it.

OUTPUT: LaTeX subsection body only.
```

---

## 53. Limitations Block Starter

```text
BLOCK: J - Potential Limitations and Failure Cases
PURPOSE: Transparently describe limitations that affect interpretation and generalization.

Use only observed failure cases and pre-identified validity threats supplied below.
Do not minimize negative findings.
Do not introduce speculative weaknesses unrelated to this study.

OUTPUT: LaTeX section body only.
```

---

## 54. Conclusion Block Starter

```text
BLOCK: K - Conclusion
PURPOSE: Answer the final research questions using only supported findings.

Do not introduce new results or citations.
Do not describe hypotheses as supported if the statistical/experimental evidence did not support them.
Mention the most important trade-off or limitation.

OUTPUT: LaTeX section body only.
```

---

# PART X - DEFINITION OF DONE

## 55. A Manuscript Block Is Done When

A block may be marked `FROZEN` only when:

- its evidence source is known,
- citations are verified,
- implementation claims match repository state,
- numerical claims trace to raw evidence,
- terminology follows the research constraints,
- no unsupported novelty/significance claims remain,
- LaTeX compiles,
- figure/table references resolve,
- the block is coherent with surrounding sections,
- final supervisor feedback for that block has been incorporated where available.

---

## 56. The Paper Is Done When

The final manuscript has:

### Research traceability

```text
Gap -> RQ -> hypothesis -> implementation -> experiment -> evidence -> statistics -> finding -> claim
```

### Literature integrity

- nearest prior work is represented fairly,
- research gap is literature-supported,
- citations are verified.

### Methodology integrity

- dataset/splits/features/thresholds match the locked protocol,
- test-set leakage is absent,
- methods match actual code/configs.

### Results integrity

- all metrics come from preserved experiments,
- negative results remain visible,
- statistical claims are justified,
- figures/tables are reproducible.

### Systems integrity

- edge resource/latency claims are measured,
- action terminology is accurate,
- testbed boundaries are documented.

### Writing integrity

- Claude-generated prose has been scientifically reviewed,
- no invented citation/result remains,
- Abstract and Conclusion reflect the final evidence,
- Overleaf compiles cleanly.

---

# 57. One-Screen Summary

```text
                         HOME-NET-AISS RESEARCH
                                  |
              +-------------------+-------------------+
              |                                       |
         LITERATURE                              IMPLEMENTATION
              |                                       |
       verified papers                         Codex + GSD + GitHub
              |                                       |
              +-------------------+-------------------+
                                  |
                           VERIFIED EVIDENCE
                                  |
                          ChatGPT evidence pack
                                  |
                     one manuscript block at a time
                                  |
                              Claude Free
                         prose + LaTeX only
                                  |
                         ChatGPT scientific review
                                  |
                               Overleaf
                                  |
                          manuscript grows with
                          research and experiments
                                  |
                         final traceability audit
                                  |
                              SUBMISSION
```

The core rule is simple:

> **Claude may write the sentence, but the sentence must already have an evidence source before Claude receives it.**

