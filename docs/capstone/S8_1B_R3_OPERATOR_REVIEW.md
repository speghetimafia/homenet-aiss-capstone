# S8-1B receiver containment review

This package provides the production driver and supervised recovery worker. The older S8 rehearsal and planning CLI retain their own entry points. Real eligibility depends on separately reviewed kernel timeout evidence and an emergency procedure. The rootless tests inject command output at the production driver boundary.

## Design and operating assumptions

The worker is the sole writer. It holds an advisory process lock and pins the receiver network namespace descriptor throughout its lifetime. A separate submitter checks the worker lock and a recent boot-clock readiness lease. SQLite serializes a single use of the approval and durably records its complete identity and wall-clock and boot-clock deadlines before any write to nftables. A restart cancels queued work and attempts cleanup for incomplete or active transactions. It never replays installation.

The only transaction creates an exclusive IPv4 table, INPUT base chain, timed set and one rule. The rule checks both the exact source and set membership, the exact destination, receiver interface and echo-request type. Its INPUT policy accepts traffic outside the match. Maximum authorized lifetime is 30 seconds from submit. The worker subtracts setup time and two subprocess timeouts when selecting the element timeout. Kernel set expiration and scheduler behavior still require measurement. References: [nftables manual](https://www.netfilter.org/projects/nftables/manpage.html), [nsenter manual](https://man7.org/linux/man-pages/man1/nsenter.1.html), and [libnftables JSON](https://manpages.debian.org/testing/libnftables1/libnftables-json.5.en.html).

The receiver ruleset must start empty and be exclusively managed by the worker for the run. An unexpected object, ownership marker or recorded handle mismatch blocks deletion. The worker verifies the complete expected receiver ruleset before deleting the owned table by numeric handle, then verifies absence. Read-back and delete are separate transactions. An external privileged writer could race them, so exclude all other receiver firewall writers for the duration. Protect the namespace bind mount from recreation and the journal and approval from edits. Missing or corrupt state, mount replacement or an unsupported read-back shape can require manual intervention. A failed recovery is reflected in the journal when writable and in systemd logs otherwise. Object absence and traffic restoration are separate observations.

## Package and inventory for review

The commands below are for the authorized operator. Use a root-controlled clean source tree with the reviewed commit and build dependencies installed. Start on the independently identified initial host. Verify the receiver veth peer against the owned topology and record the sender's address and interface. Review the exact kernel, nft JSON rendering and timeout behavior on the approved platform. In particular, collect timeout evidence independently before enabling this worker. Its own apply path cannot bootstrap that evidence.

```bash
cd /opt/homenet-s8-source
git rev-parse HEAD
git status --short
python3 -m venv /opt/homenet-s8
/opt/homenet-s8/bin/pip install --no-deps .
install -D -m 0644 docs/capstone/homenet-s8-worker.service /etc/systemd/system/homenet-s8-worker.service
install -d -m 0700 /var/lib/homenet-s8
systemctl daemon-reload

uname -r
/usr/bin/nft --version
/usr/bin/nsenter --version
/usr/bin/ip -Version
cat /proc/sys/kernel/random/boot_id
stat -Lc '%i %n' /proc/self/ns/net /proc/1/ns/net /run/netns/hn-aiss-receiver
ip netns list
ip -n hn-aiss-receiver -j -d link show
ip -n hn-aiss-sender -j -d link show
ip -n hn-aiss-sender -j -4 addr show
ip -n hn-aiss-sender -j -4 route show table all
```

Confirm `ha-r0` is the approved receiver veth with `10.250.42.20/24`. Confirm the sender owns `10.250.42.10` and the peer path is isolated. Set `HOST_INODE` and `RECEIVER_INODE` from that reviewed inventory. In a new private evidence directory, set `S8_EVIDENCE` to its absolute path.

```bash
s8() { /opt/homenet-s8/bin/python -I -m homenet_aiss.executor.s8_worker "$@"; }
s8_inventory() { s8 inventory --host-inode "$HOST_INODE" --receiver-inode "$RECEIVER_INODE"; }
s8_probe() { /usr/bin/ip netns exec hn-aiss-sender /usr/bin/ping -n -I 10.250.42.10 -c 3 -i 0.2 -W 1 10.250.42.20; }
s8_host_snapshot() {
  /usr/bin/ip -j -d link show
  /usr/bin/ip -j addr show
  /usr/bin/ip -j route show table all
  /usr/bin/ip -j rule show
  /usr/bin/ip -j -6 route show table all
  /usr/bin/ip -j -6 rule show
  /usr/bin/nft -j -s list ruleset
}
s8_host_snapshot > "$S8_EVIDENCE/host-before.txt"
s8_inventory > "$S8_EVIDENCE/receiver-before.json"
```

The receiver inventory must record an empty ruleset. The R3 reviewer installs three root-owned mode-0600 files in `/var/lib/homenet-s8`:

- `timeout-evidence.json` with independently observed timed-set fail-open behavior and the exact boot, kernel and nft version. Do not create a placeholder.
- `emergency-review.json` with the reviewed emergency procedure and the specific owner, namespace, action and tool versions.
- `approval.json` with the fields below. The root installation is the authorization boundary. The code checks file hashes and binds the approval to boot and tool versions. It relies on the reviewer for the content and authenticity of the evidence.

```text
action_id                 unique reviewed case ID
owner                     unique 32-character lowercase hexadecimal token
host_inode                independently verified initial-host inode, integer
receiver_inode            pinned receiver inode, integer
boot_id                   from receiver-before.json
kernel                    from receiver-before.json
nft_version               exact full string from receiver-before.json
topology_sha256           from receiver-before.json
timeout_evidence_sha256   SHA-256 of timeout-evidence.json
emergency_review_sha256   SHA-256 of emergency-review.json
reviewer                  named reviewer
valid_until               absolute Unix seconds, integer
ttl                       approved requested duration, integer 10 through 30
```

Generate a unique owner with `/opt/homenet-s8/bin/python -I -c 'import secrets; print(secrets.token_hex(16))'`. Record `sha256sum /var/lib/homenet-s8/{approval,timeout-evidence,emergency-review}.json` before starting. Preserve the approval and database together. The single-action journal is intentionally not reset by the CLI. Use separately authorized cases and preserve the previous state directory after proving absence and stopping the worker before starting another case.

## Authorized test cases

1. **Baseline and containment.** Require 3/3 replies using `s8_probe > "$S8_EVIDENCE/ping-before.txt" 2>&1`. Run `systemctl start homenet-s8-worker.service` and `s8 status`. Require an active unit and a readiness lease. Start `/opt/homenet-s8/bin/python -I -m homenet_aiss.executor.s8_worker submit --wait > "$S8_EVIDENCE/submit.txt" 2>&1 &` and save `S8_CONTROLLER=$!`. Poll `s8 status` until `ACTIVE`, recording its handles and deadline. Run `s8_probe > "$S8_EVIDENCE/ping-during.txt" 2>&1` promptly. Require 0/3 replies during the active interval and capture the receiver rule counter with `s8_inventory > "$S8_EVIDENCE/receiver-during.json"`. If probes overlap expiry, treat the case as inconclusive.
2. **Controller death.** After observing `ACTIVE`, use `kill -KILL "$S8_CONTROLLER"` while that same submitter is still running. Recheck the independent unit PID with `systemctl show -p MainPID --value homenet-s8-worker.service`. The worker should remain active and remove the owned object by the deadline. In a separate case after `ACTIVE`, use `systemctl kill --signal=SIGKILL --kill-whom=main homenet-s8-worker.service` and verify restart recovery, no second install and a recorded outcome. Record the old and new worker PID and the journal.
3. **Kernel-only expiry.** Use a separate authorization. After confirming `ACTIVE` and blocked traffic, stop the service using `systemctl stop homenet-s8-worker.service`. Confirm it is inactive. Observe an independent probe after the recorded deadline. Require 3/3 replies while the table is still present and the timed element is ineffective. Run `s8 emergency` to remove the verified owned object and independently capture the resulting empty ruleset. This case tests the kernel bound without worker assistance.
4. **Rollback and emergency.** With a healthy worker use `s8 rollback`, then poll `s8 status` for `OBJECT_ABSENCE_VERIFIED`. If the worker is unavailable, use `systemctl stop homenet-s8-worker.service` and then `s8 emergency`. That command takes the same exclusive lock and rechecks pinned identity, ownership, handles when recorded, and absence. On mismatch or journal corruption preserve all evidence and stop. Do not flush the firewall or switch to name-only deletion.
5. **Acceptance evidence.** Require 3/3 replies again after removal. Run `s8_probe > "$S8_EVIDENCE/ping-after.txt" 2>&1`, `s8_inventory > "$S8_EVIDENCE/receiver-after.json"`, `s8_host_snapshot > "$S8_EVIDENCE/host-after.txt"`, and `s8 status > "$S8_EVIDENCE/status.json"`. Record `journalctl -u homenet-s8-worker.service --no-pager > "$S8_EVIDENCE/worker.log"`. Compare snapshots for firewall or topology drift and retain the original snapshots even if dynamic fields differ. Stop the unit, copy the closed journal and approved evidence into the evidence directory and run `(cd "$S8_EVIDENCE" && find . -maxdepth 1 -type f ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS)`. Preserve failures as separate cases.

Abort on unequal namespace identity, wrong topology, readiness failure, uncertainty about exclusive receiver ownership, an unexpected counter or reachability result, missed expiry, or failed removal. An authorized operator must independently assess the evidence for kernel validation and containment acceptance.
