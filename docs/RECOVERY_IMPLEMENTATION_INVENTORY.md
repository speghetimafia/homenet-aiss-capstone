# Recovery implementation inventory

## Scope and evidence boundary

This increment is a local, loopback-only integration of the existing offline
demonstration. It does not promote B6/B-LIVE compatibility, does not connect
packets to the frozen 115-feature models, and does not authorize S8 or any
firewall operation. Existing S9, R3-2C and B-LIVE evidence directories remain
external, immutable inputs.

The preserved disposable-kernel result is
`~/HN-AISS-R3-2C-DISPOSABLE-_g8yhak9` (qualification pass, production worker
inactive). The B5/B-LIVE evidence and the 16 pre-existing manuscript edits are
not modified by this branch.

## Implemented components

| Area | Existing implementation | Recovery decision |
| --- | --- | --- |
| Offline inference | `homenet_aiss.demo` resolves manifest-pinned preprocessor, IF and AE artifacts and validates the frozen 115-column schema | Reused unchanged; artifacts are recovered only by the existing hash-checked recovery helper |
| Decision/policy flow | `DecisionService` and `OfflineDecisionEngine` persist a decision, six stage records, and a simulated action receipt | Reused unchanged; no new model or threshold path |
| Persistence | SQLite event store with health, failure and restart semantics | Reused with a disposable runtime DB path |
| HTTP/UI | FastAPI loopback service and static console | Reused; `/health`, `/v1/demo/run`, `/v1/events`, `/v1/stages` are the supported interfaces |
| Launcher | No single safe lifecycle command existed | Added `scripts/homenet-aiss.sh`: `verify`, `up`, `status`, `health`, `logs`, `demo`, `down` |
| Reproducibility | `pyproject.toml` declares dependencies; the historical `requirements.lock` is environment-specific | Added a tested dependency profile and explicit artifact recovery/preflight instructions in `RECOVERY_RUNBOOK.md` |

## Deliberately not implemented

Redis, Docker/Compose, a packet-to-115-feature adapter, live ML inference,
production worker activation, anomaly training/tuning, and network enforcement
are not required by the current supported runtime and are not silently replaced
with mocks. The API advertises `live_capture_available=false` and
`network_enforcement_available=false`.

## Known runtime boundary

The supported demo requires the trusted frozen artifact archive and the tested
Python environment. If the artifacts are absent or hashes do not match, the
preflight fails closed. A successful demo is offline fixture inference only;
its simulated action receipt is not evidence of a network action.
