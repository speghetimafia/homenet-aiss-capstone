# HomeNet-AiSS local recovery and demonstration runbook

This is the repeatable, laptop-hosted, safe demonstration path. It binds only
to `127.0.0.1`, uses a disposable SQLite database, and keeps action mode at
`SIMULATED_OFFLINE`. It never runs `sudo`, `nft`, `iptables`, `tc`, packet
capture, namespace creation, traffic generation, S8, or B6-B2 inference.

## Prerequisites

Use Linux x86_64 and the recorded compatible environment (the verified profile
used Python 3.14.10, NumPy 2.5.2, SciPy 1.18.0, scikit-learn 1.9.0, PyTorch
2.13.0+cu130, pandas 3.0.5, joblib 1.5.3, FastAPI 0.141.1, Uvicorn 0.52.3,
Pydantic 2.13.4, Scapy 2.7.0 and PyYAML 6.0.3). Install from a trusted source
with `python -m pip install -e '.[dev]'`; do not use held-out data or train.

The frozen manifest is tracked. Recover only the requested device/seed from a
trusted archive using the existing non-overwriting helper:

```sh
python -m homenet_aiss.demo.recover_artifacts \
  /absolute/path/to/trusted/attempt_001 \
  --repo /absolute/path/to/checkout \
  --device Danmini_Doorbell --seed 42
```

The equivalent release launcher command (from the checkout root) is:

```sh
./scripts/homenet-aiss.sh provision \
  --source /absolute/path/to/trusted/attempt_001 \
  --device Danmini_Doorbell --seed 42
```

The helper checks the manifest and every SHA-256 before linking bytes and never
replaces a different existing artifact. The raw model files are ignored by
Git and must not be committed.

## Lifecycle

From the repository root:

```sh
./scripts/homenet-aiss.sh verify --mode demo
./scripts/homenet-aiss.sh up --mode demo
./scripts/homenet-aiss.sh status
./scripts/homenet-aiss.sh health
./scripts/homenet-aiss.sh logs
./scripts/homenet-aiss.sh down
```

`up` performs the checked panel preflight, starts the loopback FastAPI console,
waits for `/health`, then posts one governed Danmini row-0 replay through the
real `DecisionService`. The response is saved under the disposable runtime
directory as `last-demo.json`. Re-running creates a new application event; it
does not overwrite prior SQLite records.

Override the port and runtime location without touching repository evidence:

```sh
HOMENET_AISS_SERVER_PORT=18000 \
HOMENET_AISS_DEMO_DIR=/tmp/homenet-aiss-demo-$USER \
./scripts/homenet-aiss.sh up --mode demo
```

The dashboard is `http://127.0.0.1:<port>/`. Show the event ID, genuine IF/AE
scores and frozen thresholds, the six stage records, and the simulated receipt.
Use `/v1/demo/policy-simulation` only as a clearly labelled hypothetical policy
comparison; it invokes no models and produces no scores.

## Expected evidence and stop conditions

Expected output includes `OFFLINE_DEMO`, `SIMULATED_OFFLINE`, a persisted
`APPLICATION_DEMO_EVENT`, and receipt status `SIMULATED`. Stop and preserve logs
if preflight fails, the manifest/artifact hash is wrong, the service is not
healthy within its bounded wait, the response is not persisted, or the API
advertises a live/enforcing mode. Never “fix” a failure by weakening hashes,
schema checks, thresholds, loopback binding, or action-mode labels.

## Explicit non-claims

The fixture is validation-derived benign data and contains no approved attack
showcase. This run is not live packet inference, not B-LIVE qualification, not
N-BaIoT extractor validation, not a Jetson result, and not containment evidence.
Keep S9/R3-2C/B-LIVE evidence directories unchanged. Any future passive capture,
live detector, namespace test, or enforcement requires its own reviewed operator
procedure and gate.
