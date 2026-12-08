# Phase 0: Research Lock and Experiment Contract - Discussion Log

> **Audit trail only.** Do not use as input to planning, research, or execution agents.
> Decisions are captured in CONTEXT.md - this log preserves the alternatives considered.

**Date:** 2026-08-14
**Phase:** 0-Research Lock and Experiment Contract
**Areas discussed:** Literature Lock Boundary, Experiment Contract Freeze Rules, Reproducibility Evidence Shape, Adaptation And Deception Gate

---

## Literature Lock Boundary

| Option | Description | Selected |
|--------|-------------|----------|
| Strict matrix gate | Freeze only after a structured nearest-work matrix covers IoT anomaly detection, adaptive response, deception/adaptation, benchmark limitations, and edge constraints. | X |
| Focused nearest-work gate | Freeze after the strongest directly comparable systems and datasets are analyzed, with broader literature summarized but not exhaustively matrixed. | |
| Provisional-first gate | Draft RQs/hypotheses early, then revise after literature review, accepting more churn later. | |

**User's choice:** Strict matrix gate with a bounded stopping rule.
**Notes:** The gate must cover research dimensions relevant to candidate contributions, prioritize directly comparable systems and novelty threats, and avoid exhaustive coverage requirements. Freeze only when nearest prior work, novelty threats, literature motivation, comparators, supported gaps, contradictions, and residual uncertainty have been addressed. Insufficient evidence keeps the relevant RQ/contribution provisional.

---

## Experiment Contract Freeze Rules

| Option | Description | Selected |
|--------|-------------|----------|
| Full contract before implementation | Lock exact dataset/source/version/hash where practical, device/attack mappings, train/validation/test splits, held-out variants, leakage rules, preprocessing, seeds, model freeze rules, and threshold freeze point before detector or policy implementation. | X |
| Skeleton contract first | Define the schema and decision process now, but allow dataset/split/feature details to remain open into early implementation. | |
| Implementation-assisted contract | Build exploratory tooling first, then use findings to settle dataset, feature, and threshold decisions. | |

**User's choice:** Full experiment contract before detector, policy, deception, or adaptation implementation is treated as research-ready.
**Notes:** Dataset identity, dataset role, mappings/labels, split contract, feature contract, model contract, threshold contract, and response-policy contract must be locked or explicitly unresolved with gates. Exploratory work is allowed only when clearly marked `NON-FINAL` and cannot tune against final test labels, silently redefine methodology, produce publication claims, or become the final experiment.

---

## Reproducibility Evidence Shape

| Option | Description | Selected |
|--------|-------------|----------|
| Strict evidence ledger | Every publication-grade run must trace to Experiment ID, Git commit, config, dataset/version/hash or manifest, split ID, seed, environment, command, raw outputs, derived outputs, status, and failure evidence where applicable. | X |
| Manifest plus outputs | Require experiment manifests and raw/derived output separation, but keep environment and failure evidence less formal until later. | |
| Lightweight traceability | Capture commit/config/dataset/seed in filenames or README notes and formalize later. | |

**User's choice:** Strict evidence ledger for every publication-grade experiment.
**Notes:** Mandatory traceability includes experiment, research, code, config, dataset, split, mapping, seed, environment, hardware, dependency, command, timestamp, raw output, derived output, status, failure, and separate interpretation fields. Raw evidence is immutable or append-only in practice and separate from derived outputs. Failed/invalid runs are preserved. Paper artifacts must trace to derived output, raw evidence, experiment manifest, config/code commit, and dataset manifest.

---

## Adaptation And Deception Gate

| Option | Description | Selected |
|--------|-------------|----------|
| Keep RQ3 provisional but gated | Retain deception/adaptation in the scientific design for now. Before implementation is research-ready, Phase 0 must lock the adaptation hypothesis, confirmed-malicious criteria, deception-evidence provenance, held-out-variant protocol, and leakage protections. | X |
| Defer RQ3 by default | Treat deception/adaptation as future work unless literature review strongly supports keeping it in the main capstone experiment. | |
| Implement architecture placeholder only | Keep Cowrie/lightweight honeypot as a later engineering placeholder, but avoid designing the adaptation experiment in Phase 0. | |

**User's choice:** Keep RQ3 provisional but gated.
**Notes:** RQ3 survives only if the literature review establishes a defensible unresolved question and the experiment can be leakage-safe and reproducible within capstone scope. Phase 0 must define the adaptation hypothesis, confirmed-malicious criteria, deception evidence provenance, held-out variant protocol, leakage protections, normality/adversarial separation, adaptation target/component, validation criteria, and replaceable deception implementation boundary.

---

## Agent Discretion

- Downstream researcher and planner may choose the exact Phase 0 artifact breakdown while preserving the locked discussion decisions.

## Deferred Ideas

- None.
