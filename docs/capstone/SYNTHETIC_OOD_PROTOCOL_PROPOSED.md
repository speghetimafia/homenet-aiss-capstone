# Proposed synthetic OOD engineering demonstration — NOT AUTHORIZED

Status: `PROPOSED_AWAITING_RESEARCH_REVIEW`. Do not generate or score this sample until an authorized reviewer approves this exact protocol. It is an engineering illustration, not an attack trace or a publication experiment.

Source: `FIXTURE-DEMO-DANMINI-10-20260818`, row 0, device Danmini_Doorbell, seed 42, the existing validation-derived non-test demonstration fixture. Verify its tracked fixture manifest and CSV SHA-256 before use. No attack or final-test rows are accessed.

Predeclared transformation: copy the 115 float64 features in their frozen order, then multiply each feature whose canonical name ends in `_mean` by exactly 10.0; leave all other features unchanged. Deterministic seed: none (no random generator). The factor is an artificial perturbation to illustrate a distribution shift; it is not derived from model outputs and it is not a claim about physically realizable network traffic. Reject non-finite results, any change in names/order/count, missing source integrity, or mismatched device binding.

Before execution, reviewer must approve the source and transformation, the required label `SYNTHETIC_OOD_DEMO / OFFLINE_REPLAY / NOT_REAL_ATTACK / NOT_RESEARCH_EVIDENCE`, and no training, threshold tuning, or research metric updates. Record fixture ID and row, original and transformed canonical SHA-256, exact code and commit, feature schema digest, artifact hashes, model library versions, seed, detector scores and frozen thresholds, decisions, timestamps, policy outputs and simulated action receipt. Preserve outputs separately from historical experiment evidence. Do not repeat with alternative factors or select transformations based on detector results.

Acceptance is independent of detector decisions: verified provenance, deterministic repeatability, 115 finite values in canonical order, genuine inference when authorized, and clear labeling. A normal result is valid and must be reported as observed. Approval does not authorize B6-B2, live capture, enforcement, or new scientific claims.
