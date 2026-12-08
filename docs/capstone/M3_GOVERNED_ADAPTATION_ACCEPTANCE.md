# M3 governed adaptation acceptance

Date: 2026-12-04
Implementation commit: `36f01ddb0bececd64f7db7801c6052e109a5fcd7`
Experiment: `HN-AISS-M3-M4-ROOTLESS-20261204`

## Decision

**`M3_ENGINEERING_BARRIER_PASS / RQ3_RESEARCH_NO-GO`**

The repository now contains an isolated, provenance-aware candidate registry
and promotion barrier. The default gate reads as `DEFERRED`; no production
configuration can create, promote or activate an adaptation candidate while
the governed RQ3 contract remains deferred. The `TEST_ONLY_APPROVED` gate is
used only by rootless contract tests and is not a production setting.

The barrier requires:

- registered evidence with SHA-256, experiment, commit, session and timestamp
  provenance;
- `CONFIRMED_ADVERSARIAL` ground-truth authority (UNKNOWN deception evidence
  is rejected);
- no held-out partition contamination;
- a separate held-out pass and benign false-positive guard;
- explicit, expiring research authorization for candidate creation and
  promotion;
- immutable candidate bytes, append-only fsync'd audit records and explicit
  rollback that retains the artifact for review.

No trusted-benign IF/AE model was retrained, no threshold or policy was
changed, no honeypot interaction was promoted to an attack label, and no RQ3
effectiveness result is claimed. The frozen adaptation contract at
`research/adaptation/adaptation-contract.json` remains deferred and unchanged.

## Verification

```bash
PYTHONPATH=src .venv/bin/pytest -q tests/test_m3_adaptation.py \
  tests/test_m4_closed_loop.py --disable-warnings
```

Result: **16 passed**.

The full applicable M3/M4 + operational regression subset passed **43 tests**;
the broader M1/M2/action subset passed **68 tests**. The compatible full suite
passed **532 tests** and retained **33 governed frozen-artifact/workload
failures**. No failure was hidden or weakened.

