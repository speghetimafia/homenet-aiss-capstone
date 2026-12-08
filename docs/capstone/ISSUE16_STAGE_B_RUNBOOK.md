# Issue #16 Stage-B disposable action qualification

This is an operator procedure, not an automatic command. It must be copied to
a fresh evidence directory and approved with the exact current commit before
any privileged action. Issue #16 BLOCK was subsequently qualified once in
`/tmp/homenet-aiss-stageb-N9bHfv`; that evidence is immutable and is not a
substitute for a new approval on a later run.

## Rootless preflight

```bash
git rev-parse HEAD
git status --short
PYTHONPATH=src .venv/bin/python -m homenet_aiss.operator_cli doctor
PYTHONPATH=src .venv/bin/python -m homenet_aiss.operator_cli lab status
```

Record `/usr/bin/ip`, `/usr/bin/nft`, `/usr/bin/tc`, `/usr/bin/nsenter`,
kernel release, boot ID, and hashes of the Python executable and loaded Scapy
library. Create a new evidence directory; never reuse a previous run.

## Host baseline

Run read-only snapshots before creating resources:

```bash
/usr/bin/ip -j -d link show > "$EVIDENCE/host-links-before.json"
/usr/bin/ip -j addr show > "$EVIDENCE/host-addresses-before.json"
/usr/bin/ip -j route show table all > "$EVIDENCE/host-routes-before.json"
/usr/bin/ip -j rule show > "$EVIDENCE/host-rules-before.json"
/usr/bin/nft -j -s list ruleset > "$EVIDENCE/host-nft-before.json"
```

Abort if the baseline cannot be read or if any approved namespace/interface
already exists.

## Pre-creation approval and topology

Seal `PreCreationApproval` for the exact current commit, namespaces
`hn-aiss-source`, `hn-aiss-gateway`, `hn-aiss-receiver`, veths `ha-s0`,
`ha-gs`, `ha-gr`, `ha-r0`, private CIDRs `10.250.42.0/29`,
`10.250.42.8/29`, `10.250.42.16/29`, and a maximum 30-second duration.
Apply only `TopologyPlan.commands()` through an argv-array backend. Record every
successful command and roll back only those commands in reverse order.

After creation, seal actual namespace inodes, ifindexes, MACs, addresses,
routes, and the receiver identity. Never reuse stale Stage-A identities.

## Action-specific approvals

Create separate approvals for BLOCK and RATE_LIMIT. Each approval must bind:

- current Git commit and executable/library hashes;
- host and receiver namespace inodes;
- receiver interface `ha-r0` and ifindex;
- source `10.250.42.10`, destination `10.250.42.20`;
- IPv4 ICMP echo-request for BLOCK, ingress police scope for RATE_LIMIT;
- unique owner token, absolute expiry, maximum TTL ≤30 seconds;
- empty receiver nftables/tc baseline;
- independent watchdog identity and journal path;
- timeout evidence and emergency rollback hashes.

The template is `research/gates/s8-stage-b-action-approval-template.json`.

## BLOCK case

Use the supervised worker only after approval installation and readiness:

```bash
sudo systemctl start homenet-s8-worker.service
sudo /opt/homenet-s8/bin/python -I -m homenet_aiss.executor.s8_worker status > "$EVIDENCE/block-worker-ready.json"
sudo /opt/homenet-s8/bin/python -I -m homenet_aiss.executor.s8_worker submit --wait > "$EVIDENCE/block-submit.txt" 2>&1
```

Measure 3/3 ICMP before, during, and after. Capture receiver nftables
read-back, owned handles, expiry deadline, rollback status, and host snapshots.
Never flush a ruleset or delete by name alone.

## RATE_LIMIT case

Use a separate owner, journal, and evidence directory. Verify the receiver
ingress baseline is empty, then apply the exact `tc` command arrays emitted by
`rate_limit_commands()`. Read back the owned preference and police rate.
Measure a bounded throughput baseline, during interval, expiry, and recovery.
If any foreign qdisc/filter exists, stop; do not replace or flush it.

## Crash and recovery

After an independently verified active action, kill only the approved
controller process. Verify the external worker remains supervised, removes the
owned object by the absolute deadline, records recovery state, and proves
object absence. If recovery is uncertain, preserve evidence and stop.

## Final cleanup and acceptance

```bash
sudo /opt/homenet-s8/bin/python -I -m homenet_aiss.executor.s8_worker emergency
sudo systemctl stop homenet-s8-worker.service
/usr/bin/ip -j -d link show > "$EVIDENCE/host-links-after.json"
/usr/bin/ip -j addr show > "$EVIDENCE/host-addresses-after.json"
/usr/bin/ip -j route show table all > "$EVIDENCE/host-routes-after.json"
/usr/bin/nft -j -s list ruleset > "$EVIDENCE/host-nft-after.json"
```

Require owned namespace/veth absence, empty receiver action state, restored
connectivity, byte-for-byte host snapshots except explicitly documented dynamic
metadata (DHCP lifetimes and nft counters), and a verified immutable manifest.
The completed BLOCK evidence recorded 3/3 before, 0/3 during, and 3/3 after;
the receiver nftables read-back returned to the metainfo-only baseline. Any
mismatch is `FAILED` or `INCONCLUSIVE`, never PASS. RATE_LIMIT remains a
separate qualification and must not reuse the BLOCK evidence.

