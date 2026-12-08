# Final Operational Backend Integration (Engineering Release)

Date: 2026-12-04 (Asia/Calcutta)

This increment integrates the already-qualified bounded passive source with the
operational 18-feature detector, policy proposal, typed action boundary,
durable action lifecycle audit, and read-only FastAPI telemetry. It does not
change the frozen 115-feature research path.

## Implemented boundary

```text
B5 packet observation
  -> LIVE_OPERATIONAL_V1 window
  -> versioned operational IF score
  -> versioned operational policy proposal
  -> ActionRequest / authorization gate
  -> simulated or explicitly injected executor
  -> structured receipt
  -> SQLite inference + action lifecycle records
  -> FastAPI read-only endpoints
```

The default gateway is `SIMULATED_OFFLINE`. `BLOCK_CONTAIN`, `RATE_LIMIT`, and
`REDIRECT` proposals are rejected unless an explicit Stage-B authorization
reference and an injected executor are supplied. The FastAPI process never
starts the S8 worker and never invokes privileged commands.

## Acceptance matrix

| Area | Result | Evidence |
|---|---|---|
| Operational feature extraction | PASS | Existing LIVE_OPERATIONAL_V1 regression suite |
| IF artifact/provenance boundary | PASS (engineering) | Existing detector/evaluation tests |
| Policy mapping | PASS (engineering only) | `LIVE_OPERATIONAL_V1_POLICY_001`; no research threshold reuse |
| Typed detection-to-action contract | PASS | `tests/test_operational_actions.py` |
| Idempotent SQLite lifecycle audit | PASS | Action event store tests |
| S8 fake action seam | PASS | Reviewed S8 rootless tests and adapter test |
| tc RATE_LIMIT transport | PASS (rootless) | `tests/test_tc_lab.py` |
| Real nftables BLOCK apply | PASS (bounded disposable lab) | Issue #16 Stage-B evidence `S8-STAGE-B-20261204-ISSUE16-003`; receiver-only owner `cccc…`; 3/3 before, 0/3 during, 3/3 after |
| Real tc RATE_LIMIT apply | PASS (bounded disposable lab) | `/tmp/homenet-aiss-stageb-tc-copYGL`; 16 kbit/s ingress police, 85 kernel drops, restored after expiry |
| Independent watchdog | PASS for tc lease; PASS for BLOCK recovery mechanics | Separate watchdog survived controller SIGKILL and verified tc object absence. A fresh BLOCK run also removed the owned nftables objects and persisted `OBJECT_ABSENCE_VERIFIED`; its short during probe was partial (1/3 replies) and is not a clean containment sample. |
| Stage-B BLOCK traffic-effect qualification | PASS (scoped) | `/tmp/homenet-aiss-stageb-N9bHfv`; kernel/read-back, journal, rollback and host-state comparison sealed |
| Stage-B RATE_LIMIT traffic-effect qualification | PASS (scoped) | Fresh owner/TTL approval, actual ingress read-back, bounded workload and cleanup evidence |
| API/dashboard telemetry | PASS (read-only) | `/v1/operational/health`, `/events`, `/actions` |
| Production enforcement | NOT AUTHORIZED | Worker remains inactive |
| Canonical B6-B2 inference | NO-GO | Frozen compatibility decision preserved |

## Safe operator entrypoint

```text
homenet-aiss doctor
homenet-aiss start --mode offline
homenet-aiss start --mode operational-replay --db runtime_data/operational_events.sqlite3
homenet-aiss start --mode passive-live   # exits: R3 authorization required
homenet-aiss lab preflight                # read-only gate; no mutation
homenet-aiss lab status
homenet-aiss actions --db runtime_data/operational_events.sqlite3
homenet-aiss logs --db runtime_data/operational_events.sqlite3
homenet-aiss stop
homenet-aiss emergency-recover            # points to approved S8 procedure
```

`lab up`, `lab scenario`, and any enforcement operation intentionally stop
with an authorization error. The exact namespace, nftables, tc, watchdog,
expiry, and recovery commands remain in the reviewed S8/R3 packages and must
be recorded in a fresh immutable Stage-B approval before use.

## Stage-B procedure prerequisites

Before any privileged operation, an operator must seal:

1. Current Git commit and executable/library hashes.
2. Host namespace, receiver namespace, interface and veth identities.
3. Empty receiver ruleset/topology baseline and host firewall snapshot.
4. Exact action class, source/destination, interface, protocol and maximum TTL.
5. Supervised watchdog identity, journal path, emergency rollback command and
   failure-stop conditions.
6. Before/during/after connectivity and host-state comparisons.

The procedure must be run only in the owned disposable namespace topology.
No host firewall, physical NIC, default route, VPN, DNS, or production worker
may be modified.

The BLOCK transport uses the reviewed timed nftables set; RATE_LIMIT uses a
receiver-ingress `tc` police rule. Both reject foreign pre-existing state,
bind to the receiver namespace identity, and require a fresh action-specific
approval before apply. BLOCK and RATE_LIMIT must be qualified as separate
cases with separate owners and evidence directories.

## Known limitations

- One live Stage-B BLOCK action was executed only in the approved disposable
  source→gateway→receiver namespaces. No host firewall or physical interface
  was changed. RATE_LIMIT was qualified separately with a fresh owner and
  evidence directory.
- The static BLOCK qualification remains the clean 3/3 → 0/3 → 3/3 traffic
  result. A separate controller-death BLOCK run exercised the independent
  watchdog and journal recovery; it restored connectivity and proved owned
  object absence after SIGKILL, but its three-packet during probe was 1/3 and
  is therefore `INCONCLUSIVE` for the containment interval. The tc lease
  watchdog remains independently exercised after controller SIGKILL.
- The S8 kernel driver and worker are separately supervised and are not called
  by FastAPI or the operational detector.
- No legitimate suspicious workload dataset is currently sealed for detector
  effectiveness claims; policy-triggered action remains pending evaluation.
- The canonical N-BaIoT 115-feature compatibility gate remains NO-GO.
- Full historical tests that import Torch cannot run in the lightweight
  rootless environment unless the trusted Torch dependency is provisioned.

