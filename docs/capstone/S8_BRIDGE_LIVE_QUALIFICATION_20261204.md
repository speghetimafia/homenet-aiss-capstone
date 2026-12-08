# S8 live bridge qualification — 2026-12-04

## Decision

`PASS_SCOPED_ACTION_LAYER`; `LIVE_DETECTOR_TO_KERNEL` and detector-triggered
containment remain `NOT_VALIDATED`.

This record is a disposable namespace qualification. It is not authorization
for the production worker, host firewall, physical interfaces, or autonomous
containment.

## Immutable binding

| Field | Observed value |
|---|---|
| Experiment | `HN-AISS-S8-ACTION-20261204-ecc16223` |
| Git commit | `48109b79b22865c4a3ea4d277618313cef8b5890` |
| Evidence | `/home/user/HN-AISS-S8-ACTION-20261204-ecc16223` |
| Evidence manifest SHA-256 | `690df3162d13a869b860da875476bf2691be23458eaf70e4aaa9c73fa50b5f85` |
| Host boot ID | `ee997f7b-7b41-4e0d-b4cf-13f803168d90` |
| Host namespace inode | `4026531833` |
| Topology | `hn-aiss-source → hn-aiss-gateway → hn-aiss-receiver` |
| Namespaces | source `4026533092`, gateway `4026533152`, receiver `4026533205` |
| Approved path | `10.250.42.10 → 10.250.42.20`, IPv4 ICMP echo-request, `ha-r0` |
| Owner | `d4b8332723aa41cda87caf27d3932346` |
| Action TTL | 10 seconds; namespace watchdog maximum 30 seconds |
| Model artifact | `LIVE_OPERATIONAL_V1_IF_001`, SHA-256 `0fb0e241c6b91233400b3dfedab1c7a0acd9461157e0476d57c3fa52a8ce16a7` |
| Capture executable | `/usr/bin/python3.14`, SHA-256 `2f02aa4f93265e0ad19d8ffaaef9703d515921c14474a451b8e2d83c583ca233` |
| Capture library | Scapy `__init__.py`, SHA-256 `cf76e841a019cd2b3c38eb659fbdc26fd780f70f8bf8af82b96bb445da415f76` |
| Worker/bridge/kernel source hashes | `executable-provenance.json` in the evidence directory; `s8_worker.py` `9080e9dd…`, `s8_bridge.py` `3409465b…`, `s8_kernel.py` `e8d50702…` |
| Kernel/nft | `7.3.6-arch1-1`; nftables `1.1.7` |

The complete approval, post-creation identity seal, request, and executable
identities are retained in `approval.json`, `postseal.json`, `request.json`,
and `commit.txt` in the evidence directory. The approval references the
previously reviewed timeout and emergency-recovery records and the exact
topology digest.

## Observed trace

The genuine passive source run was
`/home/user/HN-AISS-S8-BRIDGE-20261204-fb6e095c`. It delivered four bounded
ICMP observations to B5, persisted all four with zero application drops,
zero parse errors, no duplicate/ordinal gaps, kernel packet count four and
kernel drops zero. The operational 18-feature window reached SQLite and the
read-only API. Its genuine IF score was `0.13032011728418125`, below the
frozen threshold `0.1416955166300703`; policy selected `MONITOR`.

Because the genuine policy did not propose BLOCK, the request in this
qualification was a separately authorized action-layer request with the same
sealed event/window/model provenance. It must not be presented as a
detector-triggered action.

The authenticated bridge and supervised worker then produced:

1. `ACTION_VERIFIED` / `KERNEL_NFTABLES_BLOCK` for the exact owned receiver
   rule.
2. Three source probes during the active rule: `0/3` replies (100% loss).
3. Independent watchdog receipt `ACTION_ROLLED_BACK` and journal state
   `OBJECT_ABSENCE_VERIFIED`.
4. Three source probes after rollback: `3/3` replies.
5. Namespace watchdog receipt `CLEANED`, with all four veths and all three
   namespaces removed.
6. Host before/after digest equality (`host.equal=True`); no host-wide rule,
   route, Wi-Fi, VPN, DNS or physical-interface mutation.

## Gate matrix

| Gate | Result | Boundary |
|---|---|---|
| Genuine B5 passive observation | PASS, prior bounded Stage-A evidence | Source qualification only |
| Genuine operational 18-feature score | PASS, score below threshold | Engineering model, not effectiveness |
| Policy-generated BLOCK | NOT_VALIDATED | Genuine policy selected MONITOR |
| Authenticated bridge request | PASS | Exact owner/provenance/scope |
| Receiver nftables BLOCK effect | PASS_SCOPED | Disposable namespace only |
| Independent action watchdog rollback | PASS | `ACTION_ROLLED_BACK`, owned-object absence |
| Namespace watchdog cleanup | PASS | Exact claimed resources only |
| Traffic recovery | PASS_SCOPED | 3/3 after rollback |
| Host preservation | PASS | Baseline digest equal |
| Detector effectiveness | NOT_VALIDATED | No independent held-out operational set |
| Production enforcement | NOT_AUTHORIZED | Worker remains inactive by default |
| Canonical B6-B2 | NO-GO | Frozen research decision |

## Preserved failed attempts

Earlier action attempts remain untouched and are not reclassified: loopback
startup/identity failures, watchdog races, approval-expiry rejection,
namespace-path loss during rollback, and the successful apply with an
insufficient namespace lease are preserved under the corresponding
`/home/user/HN-AISS-S8-ACTION-20261204-*` directories. Their failures
motivated the explicit loopback validation, socket ownership fix, 120-second
approval window, and 30-second namespace watchdog used here.

## Reproduction and safety

The rootless verification commands are:

```text
PYTHONPATH=src /home/user/Documents/homenet-aiss/.venv/bin/python -m pytest -q \
  tests/test_s8_bridge.py tests/test_s8_1.py tests/test_r3_authorization.py \
  tests/test_r3_stage_a.py tests/test_r3_watchdog.py tests/test_s8_kernel.py
PYTHONPATH=src /home/user/Documents/homenet-aiss/.venv/bin/python -m pytest -q \
  tests/test_operational_v1.py tests/test_operational_v1_api.py \
  tests/test_operational_actions.py tests/test_operational_policy.py \
  tests/test_m4_closed_loop.py tests/test_m0_m4_integrated_harness.py
```

No live experiment is repeatable from this document alone: a new approval,
fresh identity seal, watchdog lease and evidence directory are mandatory.
The normal controller remains non-enforcing, and no production worker is
running.

The exact final-checkout repository regression collected 578 tests: 545 passed
and 33 governed frozen-artifact/workload tests failed (32,084 warnings). The
focused bridge/authorization/kernel suite passed 71 tests and the operational
M0–M4 integration suite passed 41 tests. The governed failures remain
preserved in the raw log and are not skipped, regenerated or reclassified.
