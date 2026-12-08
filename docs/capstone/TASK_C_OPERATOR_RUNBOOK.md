# Task C demonstrator operator runbook

This is a **rootless-tested engineering increment**, not an accepted new lab run. `LIVE_PACKET_OBSERVATION` reads a separately produced B5 log. `OFFLINE_FROZEN_INFERENCE` uses the approved offline fixture. `SIMULATED_OFFLINE` is not enforcement. `LAB_ENFORCEMENT` is `NOT_AVAILABLE`; the separate S8-1 actuation gate has not passed. No browser control starts capture, sends traffic, applies a firewall rule, or connects packets to a model.

## Preflight and disposable dashboard

Use a trusted Linux checkout with Python dependencies installed, scikit-learn 1.9.0, and the frozen Danmini artifacts present under the trusted resource root. Do not change frozen contracts, artifacts, or existing evidence. The example below uses the original checkout as the artifact root and the Task C worktree for source. Adjust those absolute paths only to other operator-verified trusted locations.

```bash
cd /home/user/Documents/homenet-aiss-task-c
export HOMENET_AISS_RESOURCE_ROOT=/home/user/Documents/homenet-aiss
export PYTHONPATH="$PWD/src"
export DEMO_PY=/home/user/Documents/homenet-aiss/.venv/bin/python
mkdir -p "$HOME/homenet-aiss-demo-runs"
chmod 700 "$HOME/homenet-aiss-demo-runs"
export HOMENET_AISS_OBSERVER_ROOT="$(mktemp -d "$HOME/homenet-aiss-demo-runs/HN-AISS-TASKC-$(date -u +%Y%m%dT%H%M%SZ)-XXXXXX")"
export HOMENET_AISS_OBSERVER_FILE=capture.jsonl
export DEMO_DB="$HOMENET_AISS_OBSERVER_ROOT/events.sqlite3"
git rev-parse HEAD
"$DEMO_PY" -m homenet_aiss.service.panel_cli --check-only --db-path "$DEMO_DB"
"$DEMO_PY" -m homenet_aiss.service.panel_cli --db-path "$DEMO_DB"
```

Open `http://127.0.0.1:8000/`. The unique directory and database are retained for evidence. Preflight validates the configured fixture, manifest and artifact hashes and SQLite, not lab isolation. For a restart use the **same** exported paths and DB; the dashboard reads existing state and does not replay actions. The observation reader allows only a direct `.jsonl` child of an owner-only, user-owned directory beneath the user's home; file must be owned by the dashboard user, regular, single-link, not group/world-writable, and at most 4 MiB.

## Separate B5 capture: operator-only, after its existing lab authorization

Before capture, independently verify the exact owned observer namespace, its current inode and `ha-o0`, lab-only links, and the approved capture/filter scope against `HANDS_ON_VALIDATION_PROTOCOL.md` and the current lab evidence. Stop if any check fails. The following is an **operator example only** after that existing capture authorization; it is not executed by the web app or by the Task C tests. The displayed B5 timestamps are processing timestamps, not established packet event-time timestamps.

In the dashboard shell **before** starting the operator capture, create an empty file without overwriting an existing one:

```bash
( set -C; umask 077; : > "$HOMENET_AISS_OBSERVER_ROOT/$HOMENET_AISS_OBSERVER_FILE" )
```

The operator may then run the independently approved B5 collector in a separate terminal and namespace, with a unique session ID and a bounded duration. For example, after copying the trusted absolute paths and confirming permissions:

```bash
sudo ip netns exec hn-aiss-observer /usr/bin/env \
  PYTHONPATH=/home/user/Documents/homenet-aiss-task-c/src \
  HOMENET_AISS_RESOURCE_ROOT=/home/user/Documents/homenet-aiss \
  /home/user/Documents/homenet-aiss/.venv/bin/python -m homenet_aiss.ingestion.cli --interface ha-o0 --duration 60 \
  --filter 'icmp and net 10.250.42.0/24' \
  --session-id HN-AISS-CAPTURE-REPLACE-WITH-UNIQUE-ID \
  --output "$HOMENET_AISS_OBSERVER_ROOT/$HOMENET_AISS_OBSERVER_FILE"
```

The pre-created file remains owned by the dashboard user when the collector appends as root. Do not use an existing file or replay output. The log view refreshes approximately every three seconds. `ACTIVE` means a recent log event, **not proof that the process is alive**; inactivity becomes `STALE`, a complete footer becomes `STOPPED`, and malformed/unsafe files become `ERROR`. Reaching 4 MiB requires a new session and file; counts are not silently truncated. Device manufacturer is a hint, not an approved model binding.

## Demo flow and shutdown

1. Show the B5 log lane and its status. Packet addresses/protocols are observations only.
2. Run the existing approved fixture decision. Explain that real IF/AE scores and six SQLite stages refer to **offline fixture input**, and its policy receipt is simulated.
3. Show `LAB_ENFORCEMENT: NOT_AVAILABLE`. No real block/rollback is available in this release.
4. Stop capture cleanly and confirm a single `SESSION_STOP`, a non-null stop timestamp and dashboard `STOPPED`. Stop the panel with Ctrl+C. Hash retained outputs after writers stop, for example `sha256sum "$HOMENET_AISS_OBSERVER_ROOT/$HOMENET_AISS_OBSERVER_FILE" "$DEMO_DB"`; preserve associated SQLite WAL/SHM files if present and follow the project's evidence procedure.

## Containment planning and R3 gate

The separate rootless planning interface uses a private directory and writes a durable **proposed plan only**:

```bash
export LAB_JOURNAL="$HOMENET_AISS_OBSERVER_ROOT/lab-plans.jsonl"
"$DEMO_PY" -m homenet_aiss.executor.nft_lab preflight
"$DEMO_PY" -m homenet_aiss.executor.nft_lab plan --journal "$LAB_JOURNAL" --action-id HN-AISS-LAB-UNIQUE-001 --ttl-seconds 30
"$DEMO_PY" -m homenet_aiss.executor.nft_lab inspect --journal "$LAB_JOURNAL"
```

`apply`, `rollback`, and `recover` intentionally return failure: there is no real nft backend, independent watchdog, or verified manual teardown. Do not substitute ad hoc firewall commands. A future reviewed implementation must pin and verify the receiver namespace descriptor/inode against the host; verify `ha-r0`, `10.250.42.10 → 10.250.42.20`, IPv4 ICMP echo-request and host baseline; pre-persist an owned intent; arm and independently verify crash-surviving rollback and bounded fail-open expiry; and verify owned-only deletion. A separate rule-specific R3 review must approve the exact executable procedure and emergency teardown. Only then may a new unique lab run independently show 3/3 reachability before, blocking during, 3/3 restored after, owned rule absent and host state unchanged.

## Diagnosis

- `NOT_AVAILABLE`: no configured file or no real action backend. Verify the fixed environment configuration; never pass a path in an HTTP request.
- `ERROR`: check ownership, permissions, root under home, symlinks/hardlinks, maximum size, valid JSONL and one consistent capture session. Preserve the faulty log; create a new run instead of rewriting it.
- `STALE`: no recent B5 event. Check the separately running collector; do not interpret this as a new observation.
- Offline preflight failure: verify the trusted root, original artifact hashes and scikit-learn version. Do not retrain or replace models to make preflight pass.
- DB/service restart: use the same DB to inspect persisted decisions; a fresh DB intentionally has no prior events.
