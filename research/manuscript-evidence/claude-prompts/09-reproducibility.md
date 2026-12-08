# Claude Drafting Prompt: 09-reproducibility.md

**Target Manuscript Subsection:** Section 3.4 — Reproducibility Protocol, Evidence Ledgers, and Verification Tooling
**Block ID:** `E04`
**Governing Gates:** `research/gates/gate-register.json`, `research/contracts/split-leakage-contract.json`

---

## System Instruction (Mandatory Zero-Invention Guard)

> You are an academic writing and LaTeX drafting engine only.
> Use ONLY the supplied evidence below.
> Do not discover or invent facts, citations, methods, results, novelty, implementation behavior, or statistics.
> If required evidence is absent, insert: `[EVIDENCE REQUIRED]`

---

## A. Stable Project Capsule

- **Project:** HomeNet-AiSS.
- **Reproducibility Architecture:** Cryptographic artifact tracking, immutable raw data splits, pre-registered evaluation contracts, automated multi-stage governance validators, and open-science traceability.

---

## B. Exact Block Objective

Draft the LaTeX subsection body for **Section 3.4: Reproducibility Protocol and Governance Traceability**.
Structure the narrative in the following order:
1. End-to-end evidence ledger architecture linking Research Questions $\to$ Pre-registered Contracts $\to$ Code Commits $\to$ Raw Shards $\to$ Derived JSON Metrics $\to$ Closure Gates.
2. Cryptographic data integrity verification (SHA-256 hashes for N-BaIoT raw zip, 115-feature schema, and dataset partitions).
3. Deterministic RNG seed sequencing (master seed `20260817` and AE seeds `42, 1337, 2026, 7, 99`).
4. Automated governance validation test suites (`validate-phase0-contract.cjs`, `validate-manuscript-evidence.cjs`, `validate-rq4-governance.cjs`).
5. Open artifact repository structure ensuring full third-party re-execution.

---

## C. Allowed Facts & Quantitative Evidence

1. **Cryptographic Integrity & Contract Hashes:**
   - Raw Dataset ZIP SHA-256: `64929678b081d8e579a8d7c488cf11cc588403f282d5fb065b4156edbd55de9b`.
   - Feature Schema (115 dimensions) SHA-256: `5ca9a48b31986f98463a7b163c3a262f32cdaaf75059b20fb19b4aa55c547983`.
   - Track A Freeze Manifest: `research/contracts/track-a-freeze-manifest.json`.

2. **Deterministic Seed Sequences:**
   - Master Resampling RNG Seed: `20260817` via NumPy `SeedSequence`.
   - Autoencoder Initialization Seeds: $42, 1337, 2026, 7, 99$.

3. **Multi-Stage Automated Governance Validators:**
   - Pre-execution contract validation: `scripts/validate-phase0-contract.cjs` (verifies train-only normalization and split non-shuffling).
   - RQ4 systems governance validation: `scripts/validate-rq4-governance.cjs` (verifies isolation, immutability, accounting, and context lock).
   - Manuscript evidence validation: `scripts/validate-manuscript-evidence.cjs` (enforces exact numerical parity across registries, tables, claims, and drafting prompts).

4. **Traceability Chain:**
   - Every empirical manuscript statement traces to an immutable experiment attempt manifest, a specific Git commit SHA, and an audited closure gate.

---

## D. Allowed Citation Keys & Cross-References

- Figure reference: `\ref{fig:evidence_ledger}` (corresponds to `Figure F6`).

---

## E. Required Terminology

- `cryptographic SHA-256 verification`
- `deterministic seed sequencing`
- `automated governance validation test suite`
- `immutable evidence ledgers`

---

## F. Forbidden Claims & Expressions

- Do NOT claim live physical gateway validation.
- Do NOT imply that governance scripts replace external scientific peer review.

---

## G. LaTeX Output Contract

- Output ONLY the LaTeX subsection text (`\subsection{Reproducibility Protocol and Artifact Traceability}`).
