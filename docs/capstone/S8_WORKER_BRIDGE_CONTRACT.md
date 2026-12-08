# S8 worker bridge contract

**Schema:** `HOMENET_AISS_S8_WORKER_BRIDGE_V1_2026-12-04`
**Implementation:** `src/homenet_aiss/executor/s8_bridge.py`
**Status:** `ROOTLESS_ENGINEERING_PASS; LIVE_NOT_AUTHORIZED`

## Boundary

The operational controller remains an unprivileged process. The normal
`ActionGateway` still constructs `SimulatedActionExecutor`; no production
configuration selects the bridge. An operator may explicitly inject
`S8WorkerBridgeExecutor` only for a separately approved disposable lab run.

The bridge uses a private Unix stream socket and newline-delimited bounded JSON
frames. The worker side checks `SO_PEERCRED`, an exact client UID, a root-owned
socket path, and non-world-writable permissions. No shell, `sudo`, dynamic
command, arbitrary namespace, address, interface or protocol is accepted.

## Request binding

Every request is bound to:

- `BLOCK_CONTAIN` only;
- namespace `hn-aiss-receiver`, interface `ha-r0`;
- source `10.250.42.10`, destination `10.250.42.20`;
- IPv4 ICMP echo-request;
- exact action ID and approval reference;
- approved namespace/host identities, owner, watchdog and worker identities;
- exact request SHA-256 and model-provenance SHA-256;
- `LIVE_PACKET_OBSERVATION` provenance;
- an absolute approval expiry and maximum 30-second action TTL.

The worker rejects replay provenance, forged owners, stale or mismatched
namespace identity, duplicate-conflicting action IDs, malformed fields and
approval records whose request/model digests do not match. The durable client
journal reserves the action before sending it and recovers a crash after
reservation through a bounded worker-status query rather than resubmitting a
possibly active action.

## Worker contract

`s8_worker` remains the only component allowed to submit the durable journal
intent and call the receiver-pinned nftables driver. Its optional
`--bridge-socket PATH --bridge-uid UID` mode starts the authenticated listener
only after approval, receiver identity, topology and empty-ruleset checks pass.
The listener reports `ACTIVE` only after the worker has read back the owned
kernel objects. Rollback waits for `OBJECT_ABSENCE_VERIFIED`; recovery failures
remain visible and are never converted into a success receipt.

## Qualification boundary

Rootless transport, schema, peer authentication, provenance, durable
idempotency, worker-handler and failure-path tests pass. No live bridge process,
namespace, nftables rule or detector-triggered action was executed in this
increment. The following remain required before live qualification:

1. Fresh action-specific approval containing actual host/receiver inodes,
   worker/watchdog identities, evidence digests, socket UID and expiry.
2. Disposable topology creation and post-creation identity seal.
3. A genuine packet-derived operational decision; no forced score or threshold.
4. Independent controller-death and watchdog rollback evidence with host
   restoration.

Until those records exist, `LIVE_DETECTOR_TO_KERNEL`, detector effectiveness,
RQ3 and production enforcement remain `NOT_VALIDATED`/`NO-GO`.

## Qualification addendum (2026-12-04)

The required disposable records now exist for one scoped action-layer run:
`HN-AISS-S8-ACTION-20261204-ecc16223`, commit
`48109b79b22865c4a3ea4d277618313cef8b5890`, manifest
`690df3162d13a869b860da875476bf2691be23458eaf70e4aaa9c73fa50b5f85`.
The exact receiver BLOCK produced 0/3 replies, the independent action
watchdog returned `ACTION_ROLLED_BACK`, 3/3 replies recovered, and the
namespace watchdog removed its owned resources with host-baseline equality.
This qualifies the opt-in disposable action layer only. The genuine
operational detector selected `MONITOR`; no detector-triggered kernel action,
detector-effectiveness claim, or production-worker authorization follows.
