# S8 bridge live qualification authorization template

This is a required operator record, not an authorization by itself. It must be
completed and signed for one disposable run after resource creation and before
any bridge request can reach the worker.

## Pre-creation approval

```yaml
schema: HOMENET_AISS_S8_BRIDGE_AUTH_V1
git_commit: <40-hex reviewed commit>
experiment_id: <unique HN-AISS-S8-BRIDGE-...>
host_boot_id: <read-only host value>
host_namespace_inode: <read-only host value>
receiver_namespace: hn-aiss-receiver
receiver_namespace_inode: <post-creation value>
receiver_interface: ha-r0
source: 10.250.42.10
destination: 10.250.42.20
protocol: ipv4-icmp-echo-request
action: BLOCK_CONTAIN
owner: <32-hex S8 owner token>
watchdog_identity: <independent process identity>
worker_identity: <supervised worker identity>
bridge_socket: </root-owned absolute socket path>
bridge_client_uid: <exact unprivileged client uid>
model_version: <operational artifact version>
model_provenance_sha256: <trusted artifact/manifest digest>
topology_sha256: <reviewed receiver inventory digest>
timeout_evidence_sha256: <reviewed watchdog/timeout evidence digest>
emergency_review_sha256: <reviewed emergency procedure digest>
ttl_seconds: <1..30>
approval_expires_utc: <absolute UTC expiry>
operator: <named operator>
reviewer: <independent reviewer>
rollback: <exact owned-object removal and verification command set>
host_baseline: <links/routes/ruleset hashes and evidence path>
stop_conditions: <identity, watchdog, provenance, receipt or cleanup failure>
```

The current repository contains no completed record for this bridge and no
live experiment evidence. Do not fill this template with guessed inodes,
hashes or signatures.

## Required post-creation seal

Record actual namespace inode, pinned FD identity, interface MAC/IP, routes,
capture interface/filter, worker and watchdog executable hashes, socket owner
and mode, baseline/after host snapshots, evidence directory and immutable
manifest. Any mismatch invalidates the run before a bridge request is sent.
