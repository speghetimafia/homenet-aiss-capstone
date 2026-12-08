# S8-1 namespace containment — rootless implementation review

**Disposition: NO-GO for real apply.** The implementation has a real read-only namespace descriptor check, a narrowly scoped nft transaction **preview**, a locked/fsynced hash-chained rehearsal journal, and a detached fake watchdog/recovery exercise. It has **no functioning real nft driver or independent privileged rollback worker**, and `real_apply`, `apply`, `rollback`, and `recover` remain unconditionally disabled. No R3 approval is implied and no packet or firewall result is claimed. Existing S8-0 fake executor, Task C planning CLI and `SIMULATED_OFFLINE` remain unchanged.

## Scope and architecture

The only proposed rule is an IPv4 input-chain match for `ha-r0`, source `10.250.42.10`, destination `10.250.42.20`, ICMP echo-request in `hn-aiss-receiver`. A random 128-bit owner token derives a unique candidate table name. The preview proposes a source-address set whose element has a bounded timeout, an input base chain with accept policy, and an exact interface/destination/ICMP match. It generates fixed argv `['nft','-f','-']` and stdin text; it does **not** execute them, does not parse them with nft, and is **not an approved executable command**. No generic shell, host namespace fallback, NAT, forwarding chain, or other address is supported by the rehearsal.

The read-only `pinned_receiver` opens the fixed namespace path, checks the network-namespace ioctl type and reviewed inode, rejects equality with the current process or PID-1 namespace, holds the descriptor during the check and detects named-path replacement at exit. It does not prove PID 1 represents the initial host, does not inspect `ha-r0` or routes, and does not pin the descriptor across a future apply. Consequently successful preflight reports `PARTIAL`, not safety approval.

The rehearsal journal uses the existing private-directory/no-symlink checks, cross-process advisory locking, append with file fsync and parent directory fsync on initial intent, absolute expiry, owner and inode, and a hash chain with strict state validation. Hash chaining detects tested corruption, not malicious rewriting, tail truncation, filesystem compromise or rollback to an older journal. An in-memory fake timed set exercises ownership and deadline behavior; the detached **fake** worker can update only the rehearsal journal after controller death. Its wall-clock timing, liveness check and fake expiry are not a real, independently verified fail-open mechanism.

Netfilter documents timeout-capable named sets and automatic expiry of elements, but support, transaction behavior and observed fail-open timing must be verified on the exact lab kernel and nft version; a timed-out element may remain allocated until garbage collection. [nftables manual](https://www.netfilter.org/projects/nftables/manpage.html). Namespace descriptors and `setns` semantics require their own privilege and namespace-type validation. [Linux setns manual](https://man7.org/linux/man-pages/man2/setns.2.html). Neither reference is evidence of target-host behavior.

## Exact current command inventory — read-only or preview only

From a trusted checkout with `PYTHONPATH=src` and the project Python environment:

```bash
git rev-parse HEAD
stat -Lc '%i %n' /proc/self/ns/net /proc/1/ns/net /run/netns/hn-aiss-receiver
python -m homenet_aiss.executor.s8_1 preflight --inode REVIEWED_RECEIVER_INODE
python -m homenet_aiss.executor.s8_1 preview --action-id UNIQUE_ACTION_ID --owner 0123456789abcdef0123456789abcdef --ttl 30
python -m homenet_aiss.executor.s8_1 apply
python -m homenet_aiss.executor.s8_1 rollback
python -m homenet_aiss.executor.s8_1 recover
```

The first commands read Git and namespace metadata only. The separately reviewed operator must compare the output with independently inventoried host and receiver identity; PID 1 is not automatically proof of the initial host. `preview` returns data without invoking nft. The final three commands deliberately return failure and perform no action. The inode must come from the separately reviewed operator inventory; do not guess it. No current command can apply or remove a real firewall object, verify `ha-r0` inside the receiver, or independently confirm topology. An exact namespace-inspection, nft-apply and emergency-recovery command inventory remains a blocker for the future audited helper; it would be unsafe to present a guessed command as an operational recovery procedure.

## Blocking work before R3 actuation review

1. Implement and independently audit a privileged helper which retains an open verified receiver namespace FD through each operation; prove the initial-host namespace identity independently, verify the bound namespace mount and `ha-r0`/addresses/routes in the target namespace, and eliminate name-swap races. A failed verification must never fall back to the host.
2. Implement an atomic nft transaction and structural rule/set/table verification on the installed nft/kernel versions. Bind a persistent, unforgeable owner/action identity to exclusively owned objects; fail on existing or unexpected foreign objects. Test timeout semantics and worst-case expiry after controller termination. Kernel set expiry is a candidate second layer, not a verified guarantee.
3. Implement a separately supervised, privileged watchdog with explicit readiness before apply, persistent expiry, restart recovery, independent privileges and namespace FD ownership, plus reliable cross-process ownership locks. Address crash-before/after commit, power loss, journal corruption/truncation, clock changes, watchdog startup/death and namespace recreation. A fake worker writing `EXPIRED_FAKE` is not this service.
4. Implement owned-object-only rollback and independently check removal. Produce an **exact, executable, reviewed** emergency recovery command against the specific owner/namespace identity. None exists in this increment; do not substitute a broad table or host firewall deletion.
5. Review and approve the precise command inventory, binary paths/versions, namespace inode, action ID, object identity, TTL, watchdog/rollback and stop conditions as a separate rule-specific R3 decision.

## Proposed operator live-test protocol — do not execute now

Only after the preceding blockers are closed and R3 is granted, record a new unique evidence directory and hashes. Capture independent host and target namespace network/firewall snapshots; verify the owned namespace's current inode, `ha-r0`, fixed endpoints, isolated topology, current rules, command/tool versions, rollback ownership and independent watchdog readiness. Verify three of three benign probes succeed before the action. Apply exactly one approved receiver-input ICMP echo-request containment action and verify the owned rule and counter; independently verify all three probes are blocked during the bounded window. Kill the controller in a separately approved crash case and verify fail-open by the deadline without controller assistance. Verify the owned object is removed, three of three probes recover, and host snapshots are unchanged. Preserve failures and raw output. If any check fails, stop and use the independently reviewed exact owned-object recovery procedure; do not claim containment or VLAN isolation.

The currently available code cannot safely perform this procedure. No real apply/expiry/rollback acceptance can be inferred from rootless rehearsal results.
