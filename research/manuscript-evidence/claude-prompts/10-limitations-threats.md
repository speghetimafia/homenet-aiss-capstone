# Claude Drafting Prompt: 10-limitations-threats.md

**Target Manuscript Section:** Section 8 — Limitations, Threats to Validity, and Formal Deferrals
**Block IDs:** `H01`, `H02`, `H03`
**Governing Gate:** `research/gates/research-scope-completion-decision.json`

---

## System Instruction (Mandatory Zero-Invention Guard)

> You are an academic writing and LaTeX drafting engine only.
> Use ONLY the supplied evidence below.
> Do not discover or invent facts, citations, methods, results, novelty, implementation behavior, or statistics.
> If required evidence is absent, insert: `[EVIDENCE REQUIRED]`

---

## A. Stable Project Capsule

- **Project:** HomeNet-AiSS.
- **Section Scope:** Comprehensive, uncompromising presentation of scientific limitations, threats to validity (internal, external, construct, statistical, systems), and formal project deferrals.

---

## B. Exact Block Objective

Draft the LaTeX section body for **Section 8: Limitations and Threats to Validity**.
Structure the narrative in the following subsections:
1. Internal & Dataset Validity (N-BaIoT dataset age, 9-device scope, 2 botnet families, source-order contiguous split vs. true temporal order).
2. Construct & Policy Validity (uncalibrated model agreement $C \in \{0, 1\}$ vs. true Bayesian confidence, controlled context regimes $\text{CTX\_LOW}/\text{CTX\_HIGH}$ vs. empirical residential prevalence, analytical action severity weights).
3. Statistical & Inferential Limits (RQ1 is descriptive, RQ2 $\Delta\text{ACR}=0$ is an empirical observation and does not constitute equivalence or non-inferiority proof, attack cluster bootstrap measures subtype stratum variability across 80 files).
4. Systems & Hardware Boundaries (x86_64 CPU benchmark execution, emulated ARM64 userspace fixture portability vs. physical NVIDIA Jetson Nano edge benchmarking, synthetic DROP_NEW input-record drop vs. live packet loss).
5. Live Compatibility & Implementation Boundaries (clean-room AfterImage primitive parity in Phase B6 vs. unvalidated full live 115-vector extraction, physical device model domain-shift concerns).
6. Formal Research Scope Deferrals (online model adaptation RQ3, dynamic honeypot deception, kernel-level packet dropping, VLAN reconfiguration).

---

## C. Allowed Facts & Quantitative Evidence

1. **Dataset & Traffic Scope Limitations:**
   - Evaluated on N-BaIoT (2018), capturing 9 commercial IoT devices and 2 botnet malware families (Mirai, BASHLITE). Does not evaluate contemporary multi-protocol IoT environments (e.g., Matter, Thread, Zigbee) or novel zero-day attack vectors.
   - Per-device splits are source-order contiguous without shuffling; cannot be asserted as strictly temporal without authoritative packet timestamp metadata.

2. **Construct Validity Boundaries:**
   - Detector consensus $C = \mathbb{I}(A_{\text{IF}} == A_{\text{AE}})$ is an uncalibrated heuristic reliability proxy, not a validated probability distribution or calibrated posterior.
   - Context regimes ($\text{CTX\_LOW}$, $\text{CTX\_HIGH}$) weighted at 0.5 each are controlled experimental test points; they do not reflect measured residential vulnerability or criticality prevalence.
   - Action severity weights ($\text{MONITOR}=0, \text{RATE\_LIMIT}=1, \text{BLOCK\_CONTAIN}=2$) are analytical ordinal weights.

3. **Statistical Inference Boundaries:**
   - RQ1 multi-objective Pareto analysis is descriptive; no formal inferential hypothesis test was pre-registered for RQ1.
   - Observed attack containment difference $\Delta\text{ACR} = 0.00000 \pm 0.00000$ across 80 strata reflects evaluated benchmark data; it does not constitute a statistical equivalence or non-inferiority proof.
   - Moving Block Bootstrap intervals are reported per autoencoder seed; no pooled cross-seed CI is valid under the contract.

4. **Systems & Platform Scope:**
   - Resource benchmarks and RQ4 systems envelope reflect x86_64 host execution (AMD Ryzen 5 5600H); physical NVIDIA Jetson Nano hardware benchmarking was unavailable and formally deferred.
   - ARM64 validation proves deterministic userspace fixture portability; it does not evaluate physical edge throughput, thermal throttling, or GPU acceleration.
   - RQ4 `DROP_NEW` input loss ($21.36\%$ at 200 rec/s) measures synthetic queue drop under worker saturation, not physical network packet loss.
   - RQ4 boundary isolates the decision core and excludes live packet capture, live feature extraction, SQLite/API ingestion, and network actuation.

5. **Live Compatibility & Domain Shift:**
   - Phase B6-B1 verified clean-room AfterImage mathematical primitive parity (432 tests against Kitsune oracle), but full live 115-vector packet adaptation and live frozen detector inference remain unvalidated and pending authorization.
   - Transferring offline N-BaIoT device models to live physical hardware carries potential feature-drift and domain-shift risks.

6. **Formal Deferrals (Phase 00 Agreement):**
   - Online model adaptation (RQ3) and dynamic honeypot deception were formally deferred to protect baseline scientific validity.
   - Live kernel packet filtering (iptables/tc) and dynamic VLAN reconfiguration are deferred to v2.

---

## D. Allowed Citation Keys & Cross-References

- Table reference: `\ref{tab:governance_scope}` (corresponds to `Table T10`).

---

## E. Required Terminology

- `threats to internal, external, construct, and statistical validity`
- `uncalibrated discrete reliability proxy`
- `controlled experimental context regimes`
- `absence of equivalence / non-inferiority claim`
- `synthetic input-record drop vs. network packet loss`
- `formal governance deferral`

---

## F. Forbidden Claims & Expressions

- Do NOT soften, obscure, or downplay any limitation.
- Do NOT claim live production deployment or hardware Jetson validation.
- Do NOT describe consensus $C$ as calibrated confidence.

---

## G. LaTeX Output Contract

- Output ONLY the LaTeX section body (`\section{Limitations and Threats to Validity}`).
