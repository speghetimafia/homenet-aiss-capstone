---
phase: 00
slug: research-lock-and-experiment-contract
status: active
nyquist_compliant: false
wave_0_complete: false
created: 2026-08-14
---

# Phase 00 - Validation Strategy

> Per-phase validation contract for feedback sampling during execution.

---

## Test Infrastructure

| Property | Value |
|----------|-------|
| **Framework** | Node.js built-in `node:test` |
| **Config file** | none; the repository-owned CommonJS validator is dependency-free |
| **Quick run command** | `node scripts/validate-phase0-contract.cjs --area foundation` |
| **Full suite command** | `node --test scripts/validate-phase0-contract.test.cjs && node scripts/validate-phase0-contract.cjs --self-test && node scripts/validate-phase0-contract.cjs --area foundation && node scripts/validate-phase0-contract.cjs --fixture fixtures/phase0/valid/non-final-contract.json && ! node scripts/validate-phase0-contract.cjs --fixture fixtures/phase0/invalid/status-conflation.json && ! node scripts/validate-phase0-contract.cjs --fixture fixtures/phase0/invalid/terminology-overclaim.md && git diff --check` |
| **Measured runtime** | Under one second on 2026-08-14 for the focused suite and fixture checks; no watch mode |

---

## Sampling Rate

- **After every task commit:** Run the focused validator for the changed artifact and `git diff --check`.
- **After Plan 00-01:** Run the full-suite command above. `--area foundation` is the only passing area until later plans create their assigned artifacts.
- **After each later plan:** Run its now-populated `--area literature`, `--area experiment`, `--area evaluation`, `--area safety`, or `--area gates` command. Run `--all` only after every area artifact exists.
- **Before `$gsd-verify-work`:** Run `node scripts/validate-phase0-contract.cjs --all`, the Node test suite, and `git diff --check`; then record required human research-gate decisions separately.
- **Max feedback latency:** under one second for the Plan 00-01 focused suite; later area checks must remain targeted and non-watch-mode.

---

## Per-Task Verification Map

| Task ID | Plan | Wave | Requirement | Threat Ref | Secure Behavior | Test Type | Automated Command | File Exists | Status |
|---------|------|------|-------------|------------|-----------------|-----------|-------------------|-------------|--------|
| 00-01-01 | 00-01 | 1 | EC-01-EC-09, MF-05 | methodology-drift, status-overclaim | NON-FINAL identity/status records retain explicit unresolved values and independent evidence fields | schema + fixture tests | `node --test scripts/validate-phase0-contract.test.cjs` | yes | complete; research choices remain unresolved |
| 00-01-02 | 00-01 | 1 | RP-01-RP-04, EM-01-EM-06, SV-01-SV-07 | methodology-drift, invalid-inference, safety-overclaim | Area documents require evidence/gate sections, locked terminology overclaims fail, and engineering completion cannot become research validation | document + terminology lint | `node --test scripts/validate-phase0-contract.test.cjs && node scripts/validate-phase0-contract.cjs --self-test && node scripts/validate-phase0-contract.cjs --area foundation` | yes | complete; later areas activate when their artifacts exist |

---

## Wave 0 Requirements

- [x] Minimal schema/document validation command and fixture set establishes methodology-neutral foundation coverage for RP-01-RP-04, EC-01-EC-09, EM-01-EM-06, SV-01-SV-07, and MF-05; it does not mark those research requirements complete.
- [x] Canonical status and gate vocabulary prevents implementation acceptance from inferring research readiness.
- [x] Prohibited-overclaim lint rejects unsupported calibrated confidence, firewall DROP/BLOCK/CONTAIN as VLAN isolation/quarantine, OUI/manufacturer as exact CVE/CVSS attribution, malicious/deception data as trusted-benign normality training without an approved exception, and engineering-completion claims as research validation.

---

## Manual-Only Verifications

| Behavior | Requirement | Why Manual | Test Instructions |
|----------|-------------|------------|-------------------|
| Literature freeze approval | RP-01-RP-04 | Determining novelty threats and sufficiency of literature evidence requires reviewer judgment | Review the literature matrix, nearest-work dossier, contradiction register, and freeze decision record before marking any RQ/gap/contribution frozen |
| Experiment contract freeze approval | EC-01-EC-09, EM-01-EM-06 | Dataset, split, feature, model, threshold, policy, metric, and statistical decisions are scientific methodology choices | Confirm every unresolved item either has a recorded freeze decision or an explicit downstream research-ready blocker |
| Safety and RQ3 disposition approval | SV-01-SV-07 | Testbed safety and adaptation survival/deferment cannot be inferred from schema validity alone | Review threat model, permitted topology/actions, confirmed-malicious criteria, leakage protections, and RQ3 survival/deferment rationale |

---

## Validation Sign-Off

- [x] Plan 00-01 tasks have automated verification commands.
- [x] Sampling continuity: each Plan 00-01 task has targeted automated feedback.
- [x] Foundation schema, fixtures, and validator references are implemented.
- [x] No watch-mode flags.
- [x] Feedback latency target is recorded above.
- [ ] `nyquist_compliant: true` is deferred until Plans 00-02 through 00-06 create all area artifacts and `--all` passes.

**Approval:** pending
