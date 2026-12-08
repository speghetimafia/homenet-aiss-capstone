# LIVE_OPERATIONAL_V1 engineering runbook

This runbook is for the separately governed operational detector track. It is
not an N-BaIoT compatibility qualification and it does not authorize S8
firewall enforcement. B6-B2 remains `NO-GO`; the production worker remains
inactive.

## Rootless replay rehearsal

From a clean checkout, create an isolated environment and install the pinned
operational dependencies. The operational service is Torch-free; install the
separate `research` extra only when running the historical frozen IF/AE demo
and its tests. The rehearsal uses `PacketMetadata` fixtures and never opens a
raw socket:

```bash
python -m venv .venv
.venv/bin/python -m pip install -e '.[dev]'
PYTHONPATH=src .venv/bin/python -m pytest -q tests/test_operational_v1.py
```

Historical offline research/demo checks require the separately provisioned
trusted environment:

```bash
.venv/bin/python -m pip install -e '.[dev,research]'
```

The operational feature schema is
`LIVE_OPERATIONAL_V1_FEATURES_2026-12-04`. It is a bounded, five-second,
event-time flow/window schema built only from B5 metadata. The corrective R3
Stage-A source qualification separately proved kernel capture timestamps for
its exact backend; the operational feature contract remains explicitly
labelled `B5_APPLICATION_OBSERVATION_UTC` and makes no N-BaIoT equivalence
claim.

To exercise the API feed with an isolated database:

```bash
HOMENET_AISS_RUNTIME_DIR="$PWD/runtime_data/operator" \
HOMENET_AISS_DB_PATH="$PWD/runtime_data/operator/offline.sqlite3" \
PYTHONPATH=src .venv/bin/python -m homenet_aiss.service.cli --host 127.0.0.1 --port 8000
curl --fail http://127.0.0.1:8000/v1/operational/health
curl --fail 'http://127.0.0.1:8000/v1/operational/events?limit=50'
```

Only records with `source_label=LIVE_PACKET_OBSERVATION`,
`inference_mode=LIVE_OPERATIONAL_V1`, `action_mode=SIMULATED_OFFLINE`, and
`enforcement_status=NOT_AUTHORIZED` belong in this feed. The dashboard status
line is informational and does not start a collector.

Action lifecycle records are exposed separately at
`/v1/operational/actions`. They record detection, policy selection,
authorization, submission and receipt states. The default gateway is
`SIMULATED_OFFLINE`; an enforcement proposal without a fresh Stage-B approval
is rejected and recorded as `ACTION_AUTHORIZATION_REJECTED`, with no network
command attempted.

For a separately reviewed, non-privileged integration harness, an application
may pass `metadata_callback=operational_runtime.submit` to the existing
`LiveSniffer`. The callback is optional and defaults to `None`, so B5 JSONL
format and accepted capture behavior remain unchanged. This callback path is
not a live qualification or authorization to open a raw socket.

The bounded fixture/rehearsal command remains available through the Torch-free
entrypoint:

```bash
homenet-aiss-operational preflight --db runtime_data/operator/operational.sqlite3
homenet-aiss-operational replay --db runtime_data/operator/operational.sqlite3
homenet-aiss-operational health --db runtime_data/operator/operational.sqlite3
homenet-aiss-operational events --db runtime_data/operator/operational.sqlite3
homenet-aiss-operational actions --db runtime_data/operator/operational.sqlite3
homenet-aiss-operational logs --db runtime_data/operator/operational.sqlite3
homenet-aiss-operational shutdown --db runtime_data/operator/operational.sqlite3
```

## Supervised operator lifecycle

The `homenet-aiss` entrypoint now owns a real child process. It never silently
fits a model, reuses a historical N-BaIoT artifact, or starts S8:

```bash
export HOMENET_AISS_OPERATIONAL_MODEL=/absolute/path/operational-model.joblib
export HOMENET_AISS_OPERATIONAL_MANIFEST=/absolute/path/operational-model-manifest.json
export HOMENET_AISS_RUNTIME_DIR="$PWD/runtime_data/operator"
export HOMENET_AISS_OPERATIONAL_DB="$PWD/runtime_data/operator/operational_events.sqlite3"
export HOMENET_AISS_REPLAY_INPUT=/absolute/path/replay.pcap

homenet-aiss model verify --model "$HOMENET_AISS_OPERATIONAL_MODEL" \
  --manifest "$HOMENET_AISS_OPERATIONAL_MANIFEST"
homenet-aiss start --mode operational-replay --replay-input "$HOMENET_AISS_REPLAY_INPUT"
homenet-aiss status
homenet-aiss health
homenet-aiss restart
homenet-aiss logs
homenet-aiss stop
```

`passive-live` requires `--interface`, the verified model, and a complete
two-stage R3 authorization bundle. `authorized-lab` additionally requires an
action-specific bundle; both modes keep action execution simulated until a
separate executor authorization is supplied:

```bash
homenet-aiss start --mode passive-live --interface ha-r0 \
  --filter 'ip and icmp and src host 10.250.42.10 and dst host 10.250.42.20' \
  --duration 30 --authorization /absolute/path/r3-bundle.json
```

The command fails closed on a missing model, missing authorization, wrong
interface, stale owner, startup failure, or incomplete post-creation identity
seal. It does not invoke `sudo` itself and does not create permanent host
services or firewall state.

### M6 rootless replay console

For a reproducible source checkout, the supported dashboard launch is the
loopback-only wrapper below. The model, manifest and PCAP are explicit trusted
operator inputs; they are not regenerated or copied into Git. Use a separate
runtime directory for each rehearsal when preserving evidence.

```bash
export HOMENET_AISS_PYTHON=/absolute/path/to/.venv/bin/python
export HOMENET_AISS_RESOURCE_ROOT=/absolute/path/to/trusted/research-resource-root
export HOMENET_AISS_RUNTIME_DIR="$PWD/runtime_data/operator"
export HOMENET_AISS_OPERATIONAL_DB="$HOMENET_AISS_RUNTIME_DIR/operational_events.sqlite3"
export HOMENET_AISS_OPERATIONAL_MODEL=/absolute/path/operational-model.joblib
export HOMENET_AISS_OPERATIONAL_MANIFEST=/absolute/path/operational-model-manifest.json
export HOMENET_AISS_REPLAY_INPUT=/absolute/path/replay.pcap
export HOMENET_AISS_SERVER_PORT=8000

./scripts/homenet-aiss-operational.sh verify-model
./scripts/homenet-aiss-operational.sh start
./scripts/homenet-aiss-operational.sh health
./scripts/homenet-aiss-operational.sh status
./scripts/homenet-aiss-operational.sh restart
./scripts/homenet-aiss-operational.sh stop
```

The wrapper records PID start time and command identity, refuses a port owned
by another process, refuses missing/unverified model inputs, and cleans only
its own metadata/processes. `GET /v1/operational/events` applies bounded
SQLite filtering and pagination over the complete retained dataset; metric
history is bounded to 20,000 rows and evicts complete snapshots. The console
is read-only, action receipts remain `SIMULATED_OFFLINE`, and enforcement stays
`NOT_AUTHORIZED`.

For the read-only FastAPI console use
`homenet-aiss-operational-api --host 127.0.0.1 --port 8000 --runtime-dir "$HOMENET_AISS_RUNTIME_DIR" --db "$HOMENET_AISS_OPERATIONAL_DB"`,
or launch both the supervised replay service and read-only FastAPI together via
`./scripts/homenet-aiss-operational.sh start`; it binds loopback only and
reports `collector_state=NOT_RUNNING` until a separately reviewed runtime is
supplied.
The exact disposable topology, preflight, watchdog, and authorization template
are in `docs/capstone/LIVE_OPERATIONAL_V1_R3_PACKAGE.md`.

For a rootless qualification rehearsal, construct a
`QualificationSession`/`QualificationBridge`, pass
`bridge.on_enqueue`, `bridge.on_metadata`, and `bridge.on_queue_drop` to the
optional B5 observer hooks, then call `request_stop()` and `finalize()` into a
new evidence directory. The resulting JSON is sealed atomically and will be
`INCONCLUSIVE` while capture-time timestamps or kernel counters are `UNKNOWN`.

## Required operator review before any live-source work

No live command is approved by this document. A future R2/R3 review must pin a
capture executable and library hash, the owned namespace/interface, BPF filter,
maximum duration, disk/queue limits, and an independently sealed receipt. It
must establish packet-capture timestamps, kernel loss support, process identity,
and restart/cleanup behavior on the actual laptop. Unsupported capabilities are
`UNKNOWN`, not inferred.

The following are intentionally blocked in this increment:

* raw/privileged capture, namespace creation, packet generation, and firewall
  changes;
* feeding operational vectors to the frozen 115-feature IF/AE artifacts;
* automatic S8 action dispatch or host-network fallback;
* tuning thresholds on held-out research data.

## Stop and recovery

For the rootless API rehearsal, stop the foreground process with `Ctrl-C`, then
verify that only the operator runtime directory changed. If a process dies,
re-run the health endpoint after restart and inspect the SQLite WAL files. A
future live qualification must define an external watchdog and an emergency
rollback before receiving authorization; this runbook does not provide that
authorization.

## R3 Stage-A preparation (operator approval required; not executed)

The disposable lab is a source → gateway → receiver topology owned entirely by
the approved namespaces. Use `TopologyPlan.commands()` to render the exact
argv inventory. The plan uses `hn-aiss-source`, `hn-aiss-gateway`,
`hn-aiss-receiver`, veths `ha-s0`, `ha-gs`, `ha-gr`, `ha-r0`, private
`10.250.42.0/29`, `10.250.42.8/29`, and `10.250.42.16/29`, with source
`10.250.42.10`, receiver `10.250.42.20`, gateway addresses `10.250.42.9` and
`10.250.42.17`, and namespace-local gateway forwarding. It does not alter the
host default route, physical interfaces,
VPN, DNS, firewall, or host routes.

Approval is two-stage. Before creation, seal an immutable
`PreCreationApproval` containing the exact commit, names, argv tuples,
30-second maximum, host baseline hash, rollback, operator and expiry. After
creation, seal a `PostCreationIdentitySeal` containing actual namespace inodes,
ifindexes/MACs, addresses, routes, capture executable/library hashes, exact
ICMP filter, evidence path, and independent watchdog/cleanup identities.
`StageARunner` refuses to start without both records and a matching digest; no
inode or interface may be guessed and no `/proc/1` fallback is permitted.

Once separately approved, run the read-only preflight, execute only the
approved argv tuples, collect the post-creation seal, and start the runner with
a fresh evidence directory. The runner connects B5 observers to
`QualificationSession`, feeds the existing operational 18-feature runtime, and
keeps actions simulated. The corrective Stage-A source qualification proved
kernel timestamps and Linux packet statistics for its exact capture backend.
A later Stage-B action qualification still requires a separate approval,
independent timeout evidence, and a supervised worker.

At the 30-second deadline, stop capture, bounded-drain callbacks, atomically
seal evidence, stop the operational runtime, and verify API/dashboard records.
Use a separately supervised watchdog and fresh-process reverse-order cleanup.
Compare pre/post namespace, links, addresses, routes and host firewall
snapshots. Any mismatch, timeout, unknown ownership, failed cleanup, or
incomplete evidence is a failure stop. This task did not execute the procedure
and did not create namespaces or open a capture socket.
