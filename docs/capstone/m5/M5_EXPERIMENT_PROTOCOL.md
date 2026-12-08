# M5 reproducible experiment protocol

## Scope

M5 measures the implemented Linux x86_64 backend without reopening frozen
research experiments. Rootless synthetic measurements use the separate
`LIVE_OPERATIONAL_V1` 18-feature Isolation Forest artifact. Deception timing
uses loopback-only listeners and `ground_truth=UNKNOWN`. No packet capture
socket, namespace, host firewall, production worker, or frozen 115-feature
model is used by the rootless runner.

The canonical run is `HN-AISS-M5-20261204-001` at commit
`17f09f3d9bf1481fba8ea1b5698db5cf1345b450`, with model SHA-256
`0fb0e241c6b91233400b3dfedab1c7a0acd9461157e0476d57c3fa52a8ce16a7`, seed
2026, Python 3.14, `CLOCK_MONOTONIC` durations and five independent
repetitions at 100, 500 and 1,000 synthetic `PacketMetadata` observations.

## Commands

```bash
PYTHONPATH=src /home/user/Documents/homenet-aiss/.venv/bin/python \
  docs/capstone/m5/scripts/run_m5_rootless.py \
  --model evidence/final-observability/stage-a/HN-AISS-R3-STAGE-A-20261204-tBZ5bY/operational-model.joblib \
  --output /home/user/HN-AISS-M5-20261204-001 \
  --repetitions 5 --levels 100,500,1000

PYTHONPATH=src /home/user/Documents/homenet-aiss/.venv/bin/python \
  docs/capstone/m5/scripts/analyze_m5.py \
  --input /home/user/HN-AISS-M5-20261204-001 \
  --output docs/capstone/m5/derived
```

Each run writes environment/config-equivalent metadata, raw JSONL/CSV samples,
stdout, a command record and a SHA-256 manifest. Failed runs are never
overwritten. The raw run is outside Git at
`/home/user/HN-AISS-M5-20261204-001`.

## Measurement rules

- Packet generator rate and measured throughput are reported separately.
- Five run-level repetitions are the independent units; packet observations
  within one run are not treated as independent replicates.
- Warm model inference is measured separately from five cold artifact loads.
- `resource.getrusage` RSS is process peak, not a per-stage allocation delta.
- API values are FastAPI `TestClient` in-process timings, not loopback-server
  timings.
- Unsupported kernel capture drops and live namespace groups are `UNKNOWN` or
  `NOT_EVALUATED`, never zero or PASS by implication.
- No score, threshold, frozen split or action was changed to improve results.
