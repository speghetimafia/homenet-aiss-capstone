# M1 + M2 integration report — Shot 1

## Result

**Combined engineering gate: `TESTED_ROOTLESS`; live qualification:
`BLOCKED` / `NOT_AUTHORIZED` / `NOT_VALIDATED`.**

The rootless integration test exercises:

```text
PacketMetadata fixture
  → LIVE_OPERATIONAL_V1 feature window
  → genuine fixture-trained operational IF score
  → explicit policy proposal
  → SIMULATED_OFFLINE action receipt
  → loopback deception interaction
  → hashed interaction evidence
```

The action receipt remains `NO_NETWORK_EFFECT` and `NOT_AUTHORIZED`. The
deception interaction is correlated by independently visible session/evidence
identity; it is not treated as a confirmed attack. No detector-triggered
kernel action, namespace redirect, or protected-network access was run.

## Verification command

```bash
PYTHONPATH="$PWD/src" /tmp/homenet-aiss-sklearn190-20261204/bin/python -m pytest -q \
  tests/test_deception.py tests/test_operational_evaluation_workflow.py \
  tests/test_m1_m2_integration.py tests/test_operational_v1_api.py \
  tests/test_operational_actions.py --disable-warnings
```

The Shot 1 focused set passed rootlessly with **185 passed and 5 warnings**.
The compatible full suite then completed with **496 passed, 33 failed and 8
warnings in 191.05s**. The exact console log is preserved at
`evidence/final-observability/test-logs/HN-AISS-shot1-full-suite-sklearn190-20261204.txt`
with SHA-256
`39bf13bb704e7a1667464beb72e773539f5bc6a3f9aa933c9ab9ba8165ff5dc3`.
The 33 failures are unchanged frozen-artifact/workload blockers from the
baseline-compatible run; no tests were weakened and no frozen artifacts were
regenerated.

After the gap-closure hardening, the full compatible suite completed with
**497 passed, 33 failed and 8 warnings in 192.36s**. The new log is preserved
at `evidence/final-observability/test-logs/HN-AISS-M1-M2-gap-closure-full-sklearn190-20261204.txt`
with SHA-256
`e407165b48a65706d432fd5ade639220cc0a34cc33ecb875088fa324cbc3b216`.
The additional passing test is the tamper-detection regression; the 33 failures
remain governed frozen-artifact/workload inputs.

The gap-closure regression subset after contract hardening passed **11 tests
with 1 warning**. The complete applicable rootless M1/M2/action subset passed
**102 tests with 1 warning** before the final 185-test gate. The additional
tests cover evidence tampering, explicit redirect scope and provider lifecycle
behavior.

The exact approval and post-creation identity requirements are recorded in
[`M1_M2_STAGE_B_AUTHORIZATION_TEMPLATE.md`](M1_M2_STAGE_B_AUTHORIZATION_TEMPLATE.md).
The latest read-only host result is recorded in
[`M1_M2_STAGE_B_READ_ONLY_PREFLIGHT.md`](M1_M2_STAGE_B_READ_ONLY_PREFLIGHT.md):
PID 1 namespace identity and unprivileged host nftables inventory remain
unavailable, and no approved disposable namespace currently exists.

## Explicit non-claims

- No detector effectiveness or false-containment rate is claimed.
- No autonomous defence or production enforcement is claimed.
- No isolated honeypot, namespace containment, REDIRECT effect, or internet
  exposure test is claimed.
- RQ3 adaptation remains deferred and honeypot evidence is not training data.

## Final Stage-B/Stage-C qualification increment (2026-12-04)

At reviewed commit `887a70472c8ad8d6355b9a6789a36009db4871a`, the owner-authorized
disposable action-layer run completed in
`/home/user/HN-AISS-M1-STAGE-B-20261204-a74kdq6w`. Namespace-local BLOCK and
RATE_LIMIT effects were observed and rolled back by independent watchdogs;
the before/after/post-cleanup host digest was identical and the evidence
manifest verified. This is `M1_ACTION_LAYER_PASS`, not detector-triggered
containment: no score was forced, the detector correlation is
`NOT_OBSERVED`, and the production worker was inactive.

The final M2 gate is now `PASS_SCOPED` for the namespace/deception action
layer. The repaired provider bound `10.250.42.20` inside the receiver
namespace, three owner-scoped DNAT actions translated 22/23/80 to
2222/2323/8080, seven interactions were sealed with UNKNOWN ground truth,
manual rollback restored refusal, and independent expiry verified object
absence. The combined decision is therefore
`M1_ACTION_LAYER_PASS / M1_EFFECTIVENESS_NOT_VALIDATED / M2_PASS_SCOPED`.
The complete record and artifact hashes are in
[`M1_M2_FINAL_STAGE_BC_QUALIFICATION_20261204.md`](M1_M2_FINAL_STAGE_BC_QUALIFICATION_20261204.md).

After the M2 implementation, the focused M1/M2/action suite passed **111
tests with 1 warning**. The full repository suite completed with **516 passed,
33 failed and 32,084 warnings in 209.58s**. The 33 failures remain the known
missing or integrity-invalid frozen research/workload artifacts; no governed
artifact was regenerated and no test was weakened.
