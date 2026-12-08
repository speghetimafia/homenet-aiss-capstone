# Panel runbook — tested offline demonstration

## Prerequisites and startup

Use a trusted checkout with the tracked contracts and fixture plus the original hash-matched Danmini seed-42 artifacts; see the root README for recovery. Use the recorded x86 Python environment and scikit-learn 1.9.0. Install the project with `python -m pip install -e '.[dev,browser]'` (the browser extra is needed only to reproduce browser tests). For a non-editable wheel, set `HOMENET_AISS_RESOURCE_ROOT` to the trusted checkout. This is not a complete dependency lock or a Jetson compatibility claim.

```sh
export HOMENET_AISS_RESOURCE_ROOT=/absolute/path/to/trusted/checkout
homenet-aiss-panel --port 8000 --db-path /tmp/homenet-panel-demo.sqlite3
```

The launcher fails closed if the fixture, device artifacts, scikit-learn version, configuration or SQLite preflight fails. It binds loopback and prints `OFFLINE_DEMO` and `SIMULATED_OFFLINE`. Open `http://127.0.0.1:8000/`. For checks without starting a server, add `--check-only`.

## Panel sequence

1. Select **Run demo decision** and row 0. The fixture is `FIXTURE-DEMO-DANMINI-10-20260818:row:0`. Show genuine IF and AE scores, frozen thresholds, decisions, agreement, context and P0/P1/P2.
2. Inspect the event ID, input hash and six stages through the simulated action receipt. The receipt is not a network rule.
3. Select **Policy Simulation**. IF=1 and AE=0 are explicitly hypothetical; no detector or score is invented, and the simulation is stored separately.
4. For a controlled, non-network failure demonstration, submit an invalid fixture row to the loopback API: `curl -i -H 'Content-Type: application/json' -d '{"row_index":999}' http://127.0.0.1:8000/v1/demo/run`. Show the failure correlation and last confirmed stage in the dashboard. Submit a valid replay to show recovery. `X-Failure-Recorded: false` means the DB could not record the failure.
5. Stop the server with Ctrl+C. The selected DB remains for restart and can be removed later by the operator if it is disposable. If the UI or network is unavailable, use `python -m homenet_aiss.demo --device Danmini_Doorbell --input "$HOMENET_AISS_RESOURCE_ROOT/fixtures/demo/danmini_validation_sample_10.csv" --limit 1` for the verified offline CLI fallback.

PCAP replay is independent observation only; no live packet-to-feature inference, approved anomaly inference, real enforcement or physical Jetson result is claimed. See `CONTROLLED_NETWORK_READINESS.md` for the future testbed gate.

## Earlier runbook details (historical)

# Current offline demo instructions — 2026-11-29

Use a trusted checkout with the manifest, fixture and hash-verified frozen artifacts. See the root README for recovery. The tested non-editable wheel requires `HOMENET_AISS_RESOURCE_ROOT` pointing at that checkout; install with the x86 Python 3.14 scikit-learn constraint in `docs/capstone/demo-constraints-py314-x86.txt`. This constraint is not a complete lock and does not establish Jetson support.

```sh
export HOMENET_AISS_RESOURCE_ROOT=/absolute/path/to/trusted/checkout
homenet-aiss-api --host 127.0.0.1 --port 8000 --db-path /tmp/homenet-demo.sqlite3
```

Open `http://127.0.0.1:8000/` and run the Danmini row 0 replay. The policy simulation is hypothetical and separately stored; all responses are simulated. Query stage and failure history as documented below. No anomalous inference, live detector bridge or network enforcement is claimed.

## Earlier runbook details

# Offline demo runbook

From a trusted checkout with the original compatible Python environment and the externally archived frozen files, install `python -m pip install -e '.[dev]'`. Recover the Danmini seed-42 artifacts as described in the root README, then run:

```sh
python -m homenet_aiss.demo --device Danmini_Doorbell --input fixtures/demo/danmini_validation_sample_10.csv --limit 1
homenet-aiss-api --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/, select **Run demo decision**, choose row 0 and a context preset, and run evaluation. The input is `FIXTURE-DEMO-DANMINI-10-20260818:row:0` and is bound to Danmini; it is offline validation-derived data. Inspect both scores and thresholds, agreement, V/D and P0/P1/P2. The generated receipt is simulated and attached to the persisted decision. Restarting with the same SQLite path retains history. The fixture has no verified anomalous case; do not present any of its ten rows as an attack.

The service defaults to loopback and offline simulation. It does not connect captured traffic to the model or apply firewall rules. See `SYSTEM_STATUS.md` and `KNOWN_LIMITATIONS.md` before presenting.

## Policy-only comparison and stage history

Select **POLICY SIMULATION** for a fixed hypothetical IF=1, AE=0, V=1, D=1 comparison. It displays P0 BLOCK_CONTAIN, P1 BLOCK_CONTAIN, P2 RATE_LIMIT; no model scores, model inference, persisted event, or network enforcement are involved. For a real offline replay, query `/v1/stages?correlation_id=<event_id>` for six separately identified completion records. Old events have no generated stage history.

For a non-editable wheel, set `HOMENET_AISS_RESOURCE_ROOT` to the trusted checkout containing frozen contracts, fixture and recovered artifacts. For the tested x86 Python 3.14 environment, `docs/capstone/demo-constraints-py314-x86.txt` constrains scikit-learn to 1.9.0; this is not a complete lock or hardware qualification.

## Durable hypothetical simulation and failures

The dashboard policy button stores a hypothetical simulation separately from real inference. The API also accepts `POST /v1/demo/policy-simulation` with `persist: true` and an optional `idempotency_key`; an identical retry returns the same record, while reuse with different inputs is rejected. `GET /v1/demo/policy-simulations` and `GET /v1/failures` support `correlation_id`, `limit` and `offset`. Failure responses for decision requests include `X-Correlation-ID` and `X-Failure-Recorded`; `false` means storage was unavailable and no durable failure record is promised.

For example, an observed benign decision was `HN-AISS-DEMO-20261129123727-a1d33d07`; an observed invalid-request failure was `HN-AISS-INVALID-e6f28bc828c04ed49883579cc5563405`. These examples were created in a temporary demo database, not research evidence. New runs generate different IDs. The six-stage history represents a committed successful decision; failure records are separate and identify the last in-memory confirmed stage.
