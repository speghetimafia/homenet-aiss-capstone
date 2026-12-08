# Recovery gate report

| Gate | Decision | Evidence |
| --- | --- | --- |
| Safe offline runtime integration | **PASS** | launcher/API/demo regression suite: 82 passed |
| Frozen artifact/schema integrity | **PASS for provisioned Danmini seed 42** | existing recovery helper, manifest SHA-256 checks, demo dry-run |
| Service persistence/restart/error paths | **PASS for existing supported scope** | existing service/API and running-service regressions included in 82-test run |
| Full repository regression | **PARTIAL / ENVIRONMENT-BLOCKED** | Final exact-commit run: 331 passed, 33 failed (364 collected); the same 33 failures are classified in `RECOVERY_FULL_SUITE_CLASSIFICATION.md` |
| Fresh-checkout provisioning | **PASS for supported demo** | `RECOVERY_ARTIFACT_REQUIREMENTS.md`, `provision` command, manifest/hash-checked recovery |
| Live packet → canonical 115-feature inference | **NO-GO / NOT IMPLEMENTED** | B6-A/B6-B1/S6 compatibility decisions remain unchanged |
| Experimental V1/V2 detector promotion | **NO-GO** | shadow-only research contract preserved |
| S8 production worker or enforcement | **NOT AUTHORIZED** | API capabilities remain `network_enforcement_available=false`; launcher has no privileged path |
| R3-2C qualification | **PRESERVED** | prior disposable evidence is external and untouched |

## Remaining blockers

The full suite cannot be green from this checkout without restoring the
separately managed research workload bundle and all manifest-pinned device
artifacts. Those files are intentionally ignored and must be recovered from a
trusted archive under the relevant experiment procedure; this increment does
not copy or commit them. B-LIVE compatibility, approved anomalous fixture
selection, live capture, and any action authorization remain separate gates.

`.planning/STATE.md` still records B6-B1 parity accepted, B6-B2 not authorized,
offline B1-B3 acceptance, and deferred hardware/live work. This recovery branch
does not modify those research decisions.

## Next operator verification

Use `docs/RECOVERY_RUNBOOK.md` on the Linux x86_64 laptop with a trusted archive
and the recorded environment. The operator may review the loopback demo only;
no privileged or live-network procedure is included or executed here.
