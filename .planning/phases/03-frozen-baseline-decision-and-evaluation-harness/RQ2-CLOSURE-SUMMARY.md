# RQ2 Formal Scientific Closure Summary

## 1. Formal Experiment Identity & Lineage

- **Governed Research Question (RQ2):**  
  *"Under a reproducible constrained home-IoT setting, does adding an explicitly non-calibrated detector-reliability/model-agreement signal to a matched contextual response policy reduce unnecessary containment, and what effect does it have on attack containment and action severity?"*
- **Governed Hypothesis (H2):**  
  *"Consensus-gated response demotion will reduce unnecessary BLOCK_CONTAIN actions relative to the matched contextual policy; the magnitude of that reduction and the associated changes in attack containment and action severity will be quantified under the governed controlled-context evaluation."*
- **Final Hypothesis Outcome:** **`H2_SUPPORTED`**
- **Resolution Scope:** `SUPPORTED_UNDER_GOVERNED_CONTROLLED_OFFLINE_EVALUATION`
- **Accepted Formal Experiment:** `HN-AISS-R2-20260817-001`
- **Accepted Attempt:** `attempt_005` (Status: `COMPLETED`)
- **Execution Code Commit:** `a112d8e0a8cb4ac9961bd4f8028f2b2ce4856a54` (Parent: `ce8ff928a271339ff91839588aeb1699edbda5a1`)
- **Failed Preserved Attempt:** `attempt_004` (Status: `FAILED`, preserved immutable as forensic evidence only)
- **Governed Contract SHA-256:** `6a76ddfbc625d5815be3c7466b5052deb1436a48d6fa3177d4aa4cb78b283c09`
- **Governed Config SHA-256:** `029831abb8453ba571696f187707eb01c81be06c992a9dd172e4a04ad782de3a`

---

## 2. Final Data Reconciliation

- **Dataset Source:** N-BaIoT (UCI 2018 benchmark, 115 features, 9 IoT devices)
- **`BENIGN_FINAL_TEST` Source Rows:** 111,193
- **`ATTACK_FINAL_TEST` Source Rows:** 6,506,674 across 80 governed attack source-file strata
- **Total Source Rows:** 6,617,867
- **Matched Row×Seed Evaluations:** 33,089,335 ($6,617,867 \times 5\text{ AE seeds}$)
- **Policy Action Evaluations:** 198,536,010 ($33,089,335 \times 6\text{ actions/contexts}$)
- **Evidence Shards:** 930 raw NPZ shards (45 benign + 885 attack), all serialized with `allow_pickle=False`
- **Total Evidence Size:** 338,628,583 bytes (0.339 GB)

---

## 3. Primary Empirical Results

Primary comparison: $\Delta = P_2 - P_1$ (Consensus-gated policy $P_2$ vs. matched contextual policy $P_1$)

### A. Unnecessary Containment Rate ($\Delta\text{UCR}$)
- **Cross-Seed Mean $\pm$ Sample SD ($N=5$):** $-0.00321694 \pm 0.00003822$ ($-0.00322 \pm 0.00004$)
- **Per-Seed Point Estimates & 95% MBB Confidence Intervals ($L=100, B=2000$):**
  - Seed 42: $-0.00324684$ (95% CI: $[-0.004445, -0.002266]$, matched null $p = 0.00050$)
  - Seed 1337: $-0.00317395$ (95% CI: $[-0.004345, -0.002214]$, matched null $p = 0.00050$)
  - Seed 2026: $-0.00317657$ (95% CI: $[-0.004326, -0.002244]$, matched null $p = 0.00050$)
  - Seed 7: $-0.00323908$ (95% CI: $[-0.004426, -0.002281]$, matched null $p = 0.00050$)
  - Seed 99: $-0.00324824$ (95% CI: $[-0.004350, -0.002295]$, matched null $p = 0.00050$)
- **Matched-Null Test:** Each of the five governed AE realizations yielded the pre-declared matched-null $p$-value of $1/2001 \approx 0.00050$ ($p < 0.001$), with its per-seed MBB interval lying wholly below zero.

### B. Attack Containment Rate ($\Delta\text{ACR}$)
- **Cross-Seed Mean $\pm$ Sample SD:** $0.00000000 \pm 0.00000000$
- **Per-Seed Stratified Subtype-Cluster Bootstrap 95% CI ($B=2000$):** $[0.000000, 0.000000]$ for all 5 seeds.
- **Claim Boundary:** No difference in the governed attack BLOCK_CONTAIN-rate metric was observed between $P_2$ and $P_1$ in this controlled evaluation. This observation is not a non-inferiority or equivalence conclusion.

### C. Action Severity Score ($\Delta\text{ACS}$)
- **Benign $\Delta\text{ACS}$ (Mean $\pm$ SD):** $-0.00643387 \pm 0.00007643$ ($-0.00643 \pm 0.00008$)
- **Attack $\Delta\text{ACS}$ (Mean $\pm$ SD):** $0.00000000 \pm 0.00000000$
- **Combined ACS:** `NOT_DEFINED` (cross-population weighting not defined by contract).

---

## 4. Policy Latency Micro-Benchmark

- **Scope:** `POLICY_RULE_CPU_LATENCY_ONLY` (10,000 warmup, 100,000 timed iterations; Python 3.14.7 on Linux x86_64, Monotonic CPU timer)
- **Null-Timer Baseline:** Median 140.00 ns (Mean 140.08 ns, p99 221.00 ns)
- **$P_0$ Latency (Adjusted):** Median 301.00 ns (Mean 335.92 ns, p99 851.00 ns)
- **$P_1$ Latency (Adjusted):** Median 612.00 ns (Mean 641.51 ns, p99 1323.00 ns)
- **$P_2$ Latency (Adjusted):** Median 731.00 ns (Mean 721.60 ns, p99 1533.00 ns)
- **Incremental Rule Overhead ($P_2$ vs $P_1$):** ~80 ns median / ~210 ns p99.

---

## 5. Governed Scientific Claim & Limitation Boundaries

### Exact Frozen RQ2 Finding Statement
> *"Under the governed controlled offline evaluation, adding the non-calibrated IF/AE model-agreement gate to the matched contextual policy ($P_2$ vs. $P_1$) reduced benign unnecessary BLOCK_CONTAIN actions relative to $P_1$ across all five autoencoder realizations. The cross-seed mean $\Delta\text{UCR}$ was $-0.00322 \pm 0.00004$ (mean $\pm$ sample SD), and each realization's pre-declared moving-block-bootstrap interval lay wholly below zero with matched-null $p = 0.00050$. No difference in the governed attack BLOCK_CONTAIN rate was observed between $P_2$ and $P_1$ ($\Delta\text{ACR} = 0$ across all five realizations, with per-seed subtype-cluster bootstrap intervals $[0,0]$). Benign action severity also decreased ($\Delta\text{ACS} = -0.00643 \pm 0.00008$), while attack action severity was unchanged in this evaluation. These findings characterize the pre-declared controlled-context trade-off and do not establish unconstrained real-world operational superiority, non-inferiority/equivalence of attack containment, or general IoT network safety."*

### Explicit Claim Boundaries
1. **Structural Monotonicity:** Negative $\Delta\text{UCR}$ is structurally enabled by the consensus rule. The empirical results establish that consensus-gated demotion occurred on benign IF-positive/model-disagreement traffic under the governed final population, producing a measurable reduction in unnecessary BLOCK_CONTAIN actions relative to $P_1$. No difference in the governed attack BLOCK_CONTAIN-rate metric was observed between $P_2$ and $P_1$ in this controlled evaluation (this observation is not a non-inferiority or equivalence conclusion).
2. **No Non-Inferiority / Equivalence:** Zero observed difference in ACR does not establish non-inferiority or equivalence in general.
3. **Attack Bootstrap Limitation:** The cluster bootstrap quantifies variability across the 80 subtype strata; it does not estimate within-subtype between-capture variability.
4. **No Uncalibrated Confidence Claims:** $C$ is a model-agreement discrete proxy, not calibrated probability.
5. **No Jetson Nano Hardware Claims:** Latency measurements reflect x86 CPU scalar rule execution only.

---

## 6. Research State Traceability

| Milestone / Gate | State | Evidence Reference |
|------------------|-------|--------------------|
| RQ1 / H1 | `CLOSED` / `NOT_SUPPORTED` | `research/gates/rq1-gate-closure.json` |
| ARM64 Portability | `COMPLETE` | `research/gates/arm64-portability-gate-closure.json` |
| RQ2 / H2 | `CLOSED` / `H2_SUPPORTED` | `research/gates/rq2-gate-closure.json` |
| RQ3 | `DEFERRED` | Formal RQ3 deferral under Phase 00 agreement |
