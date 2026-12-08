# HomeNet-AiSS

**HomeNet-AiSS — Autonomous, Interoperable Security System for Smart Home IoT Networks**  
*A research-driven IoT anomaly-detection, contextual-response and controlled network-security engineering prototype.*

HomeNet-AiSS investigates a practical question: **when IoT traffic appears anomalous, can a lightweight detector and a contextual policy reduce unnecessary disruption without exceeding the computing and operational safety limits of a home-network edge platform?**

The project combines two **separate** evaluation surfaces: a reproducible **115-feature N-BaIoT offline research pipeline** (Isolation Forest, autoencoder and policies P0/P1/P2), and a **Linux x86_64 operational engineering pipeline** (bounded passive observation, independently versioned 18-feature windows, Isolation Forest scoring, simulated decisions, durable evidence and a read-only FastAPI service). Separately authorized, disposable-network tests assess the action layer. These components have **different evidence and validity boundaries**; they are not interchangeable.

> **Status — 5 December 2026:** The M6 engineering merge is complete on `main` (PR #23); PR #24 and follow-up control commits are included. M0–M5 engineering is **`PASS_SCOPED_WITH_L3_INCONCLUSIVE`**; M6 dashboard engineering is **`PASS_WITH_DOCUMENTED_LIMITATIONS`** and merged. M5-L3 RATE_LIMIT remains inconclusive. RQ1/RQ2/RQ4 findings remain frozen; RQ3 is deferred. Operational detector effectiveness and genuine detector-triggered containment remain `NOT_VALIDATED`; production enforcement remains `NOT_AUTHORIZED`; canonical B6-B2 remains `NO-GO`. The source-level audit verified **619 collected / 580 passed / 38 governed-input failures / 1 skipped**; see [source-level audit](docs/capstone/SOURCE_LEVEL_AUDIT_20261205.md).

## System at a glance

This simplified diagram summarizes the intended flow for presentations and first-time readers. The **offline research** path and **operational laptop** path use different feature schemas and models; the security-response layer is simulated by default, with real lab actions requiring separate authorization.

```mermaid
flowchart LR
    A["IoT traffic<br/>or governed replay"] --> B["Capture / ingestion<br/>and feature extraction"]
    B --> C["Anomaly detection<br/>operational IF or offline IF + AE"]
    C --> D["Contextual decision<br/>risk and policy"]
    D --> E["Response / deception<br/>simulated by default"]
    E --> F["Evidence and monitoring<br/>SQLite, APIs, dashboard"]
    S["Safety gates<br/>authorization, watchdog, rollback"] -. "gates lab execution" .-> E
    F --> G["Reproducible evaluation<br/>manifests and research findings"]
```

**Flow:** Observe → Extract → Detect → Decide → Respond (simulated or separately authorized) → Record → Evaluate.

**Scope:** The offline model consumes frozen **115-feature N-BaIoT vectors**; the independent operational model uses **18-feature windows**. The diagram does **not** claim validated autonomous detector-triggered enforcement, a working adaptation feedback loop, or canonical live 115-feature equivalence. See the [master architecture](#master-system-architecture--functional-blocks-and-evidence-flow) for complete functional blocks, source boundaries and evidence gates.

## Contents

- [System at a glance](#system-at-a-glance)
- [What the project does](#what-the-project-does)
- [Architecture](#architecture)
- [Master system architecture](#master-system-architecture--functional-blocks-and-evidence-flow)
- [Two distinct inference and data contracts](#two-distinct-inference-and-data-contracts)
- [Core components](#core-components)
- [Research methodology and findings](#research-methodology-and-findings)
- [Getting started](#getting-started)
- [Operational service and API](#operational-service-and-api)
- [Experiments and engineering evidence](#experiments-and-engineering-evidence)
- [Repository layout](#repository-layout)
- [Security and scientific boundaries](#security-and-scientific-boundaries)
- [Documentation and contribution workflow](#documentation-and-contribution-workflow)

## What the project does

The capstone addresses three distinct problems:

1. **Detection and resource cost:** Compare Isolation Forest (IF), autoencoder (AE) and simple IF/AE fusion against the same frozen IoT dataset/split, and measure their computational trade-offs.
2. **Decision quality:** Compare a threshold-only action policy (P0), a contextual policy (P1), and a detector-agreement-gated contextual policy (P2) for unnecessary containment and action severity.
3. **Systems engineering:** Build and characterize an observable, restart-safe and fail-closed operational pipeline on a Linux laptop, with separately authorized, reversible network-action experiments.

The intended wider research vision also includes deception-assisted adaptation. Its engineering safety barrier exists, but **RQ3 adaptation was not scientifically authorized or demonstrated**. No result in this repository establishes a fully autonomous, production-ready home-network defense system.

**Active target:** Linux x86_64 laptop. Physical Jetson Nano deployment and ARM64 performance claims are outside the currently accepted execution scope.

## Architecture

## Master system architecture — functional blocks and evidence flow

The diagram below covers the **intended end-to-end functional architecture** while marking the paths that are **actually supported, simulated, independently authorization-gated or not scientifically approved**. Solid arrows mean an implemented or documented data/control relationship; **dashed arrows are gated or proposed relationships, not evidence that autonomous enforcement or adaptation has been validated**.

```mermaid
flowchart TB
  subgraph SRC["1 · Sources and input context"]
    NB["N-BaIoT benchmark<br/>115-feature records"]
    RP["Operational replay<br/>or fixture source"]
    LV["B5 passive packet observation<br/>authorized capture only"]
    CTX["Context inputs<br/>risk, device criticality, policy"]
  end

  subgraph RS["2 · Frozen offline research"]
    SPL["Governed device splits<br/>train / validation / final test"]
    PRE["Train-only preprocessing<br/>frozen 115-feature contract"]
    DET["Per-device IF + AE<br/>independent frozen artifacts"]
    THR["Validation-only thresholds<br/>detector agreement, not confidence"]
    POL["P0 / P1 / P2 offline policy comparison"]
    RES["RQ1 + RQ2 findings<br/>frozen statistics, tables and figures"]
    NB --> SPL --> PRE --> DET --> THR --> POL --> RES
  end

  subgraph OP["3 · Laptop operational path — independently versioned"]
    ING["B5 ingestion / provenance<br/>capture lifecycle"]
    QUE["Bounded packet queue<br/>drop and freshness accounting"]
    FEAT["18-feature event-time<br/>window extractor"]
    OIF["Verified operational IF<br/>artifact + threshold"]
    OPL["Contextual operational policy<br/>typed action proposal"]
    GW["Fail-closed action gateway"]
    SIM["SIMULATED_OFFLINE<br/>default action receipt"]
    RP --> ING
    LV --> ING
    ING --> QUE --> FEAT --> OIF --> OPL --> GW --> SIM
  end

  subgraph ACT["4 · Separate privileged lab boundary"]
    AUTH["Exact action authorization<br/>namespace, owner, TTL, scope"]
    BR["Opt-in S8 worker bridge<br/>inactive by default"]
    WRK["Independently supervised<br/>network action worker"]
    NW["Namespace-only BLOCK / tc<br/>DNAT action qualification"]
    WD["Independent watchdog<br/>verify, expire, rollback"]
    AUTH -. "explicit approval" .-> BR
    BR -. "supervised execution" .-> WRK
    WRK --> NW
    WD --> WRK
  end

  subgraph DEC["5 · Deception and guarded adaptation"]
    HP["Isolated SSH / Telnet / HTTP<br/>deception provider"]
    DE["Hashed interaction evidence<br/>session + provenance"]
    SEP["Separate trusted-benign<br/>and adversarial evidence zones"]
    CAD["Candidate / promotion / rollback<br/>engineering barrier"]
    NO["RQ3 adaptation deferred<br/>no approved model update"]
    HP --> DE --> SEP
    SEP -. "research approval required" .-> CAD
    CAD -. "NO-GO" .-> NO
  end

  subgraph STORE["6 · Persistence, service and operator view"]
    DB[("Operational SQLite<br/>events / decisions / action records")]
    MET["Runtime state / bounded metrics<br/>UNKNOWN and freshness preserved"]
    LED["Lifecycle and evidence ledgers"]
    OA["Operational read-only FastAPI<br/>18-feature provenance"]
    FA["Offline demo FastAPI<br/>115-feature governed fixtures"]
    DASH["M6 dual-mode dashboard<br/>read-only charts, event explorer<br/>merged rootless engineering release"]
    DB --> OA
    MET --> OA
    LED --> OA
    OA --> DASH
    FA --> DASH
  end

  subgraph GOV["7 · Reproducibility and claim governance"]
    TST["Rootless API, safety, regression<br/>and isolated qualification tests"]
    EVID["Experiment ID · commit · config<br/>seed · dataset hashes · environment"]
    FREEZE["Raw evidence + SHA-256 manifests<br/>derived outputs kept distinct"]
    GATE["Research gates / acceptance matrix<br/>claim-evidence ledger / paper"]
    TST --> EVID --> FREEZE --> GATE
  end

  CTX --> POL
  CTX --> OPL
  RES --> FA
  FEAT --> DB
  OIF --> DB
  OPL --> DB
  SIM --> DB
  GW -. "NOT_AUTHORIZED by default" .-> BR
  NW -. "separately qualified receipts" .-> LED
  WD --> LED
  NW -. "isolated lab DNAT only" .-> HP
  DE --> LED
  DB --> EVID
  RES --> EVID
  DE --> EVID
```

**Interpretation:** The frozen offline IF/AE detector and the operational 18-feature IF are **not interchangeable**; canonical B6-B2 115-feature live compatibility is **NO-GO**. The operational service remains simulated/read-only by default. Isolated action-layer experiments do not establish autonomous detector-triggered containment; M5-L3 RATE_LIMIT was **inconclusive**. The M3 adaptation barrier exists, but **RQ3 remains deferred** and no model-update loop is approved. M6 is merged as a read-only, rootless engineering dashboard; it does not qualify live capture, detector effectiveness or production enforcement.


### 1. Top-level architecture and trust boundaries

The project deliberately separates the frozen scientific evaluation from operational traffic handling. The shared idea is *anomaly evidence → contextual decision → traceable outcome*; the data schema, model artifacts and validity claims differ.

```mermaid
flowchart TB
    subgraph OFF["Offline research and demonstration — 115 features"]
      D["N-BaIoT source records<br/>9 devices / governed splits"]
      F["Train-only preprocessing<br/>115-feature schema"]
      M["Frozen per-device IF + AE"]
      C["Validation-derived thresholds<br/>binary detector agreement"]
      P["P0 / P1 / P2 policy evaluation"]
      R["Offline metrics, simulations<br/>and frozen research evidence"]
      D --> F --> M --> C --> P --> R
    end

    subgraph OP["Operational laptop engineering — 18 features"]
      S["Approved B5 passive capture<br/>or operational replay"]
      Q["Bounded ingestion queue"]
      W["18-feature event-time windows"]
      I["Verified operational IF artifact"]
      O["Operational policy and typed action proposal"]
      G["Fail-closed action gateway<br/>simulation by default"]
      DB[("Operational SQLite and<br/>lifecycle/evidence records")]
      S --> Q --> W --> I --> O --> G
      W --> DB
      I --> DB
      O --> DB
      G --> DB
    end

    subgraph UI["Read-only observation"]
      ST["Runtime state and<br/>bounded metrics"]
      API["Operational FastAPI API"]
      CON["M6 monitoring console<br/>seven read-only views<br/>merged rootless release"]
      DB --> API
      ST --> API
      API --> CON
    end

    subgraph LAB["Separate authorized disposable testbed"]
      EX["Owner-scoped S8 nft/tc/NAT worker"]
      WD["Independent watchdog<br/>expiry / rollback / verification"]
      EV["Sealed lab evidence"]
      EX --> EV
      WD --> EX
    end

    G -. "No default privilege;<br/>separate action authorization" .-> EX
```

**Critical separation:** The 115-feature research pipeline is not a live packet adapter. The operational 18-feature model is not a validated replacement for the frozen N-BaIoT detector. The dashboard reads evidence; it does not grant authorization or actuate network changes.

### 2. Operational packet-to-record path

```mermaid
flowchart LR
  CAP["B5 capture<br/>or replay"] --> QUE["Bounded queue"]
  QUE --> WIN["18-feature windows"]
  WIN --> IF["Operational IF"]
  IF --> POL["Contextual policy"]
  POL --> ACT["Typed gateway"]
  ACT -->|"default"| SIM["SIMULATED_OFFLINE receipt"]
  WIN --> SQL[("SQLite")]
  IF --> SQL
  POL --> SQL
  SIM --> SQL
  SQL --> READ["Read-only FastAPI"]
  MET["State / metrics / provenance"] --> READ
```

The supervised operator process owns the child service's PID/start-time identity, supports bounded termination and recovery, checks model artifact identity, and publishes atomic runtime state/metrics. The runtime does **not** spawn an unrestricted privileged worker.

The optional S8 action execution system uses a separate worker, exact-scoped authorization, owned resources, an independent watchdog, TTL and rollback. Its previously accepted BLOCK/DNAT/crash measurements were **controlled action-layer experiments**, not proof of detector-triggered autonomous containment.

### 3. Offline decision model

The frozen research policy suite uses binary anomaly trigger `A`, contextual risk `R = V + D`, and binary IF/AE model-agreement signal `C`. The context variables `V` (vulnerability exposure) and `D` (device criticality) are controlled scenario inputs, **not verified device-specific CVE scores**. `C` is **uncalibrated model agreement**, not a probability of correctness.

| Policy | Rule (summary) | Meaning |
|---|---|---|
| **P0** | Anomaly → `BLOCK_CONTAIN`; otherwise `MONITOR` | Threshold-only baseline |
| **P1** | Anomaly + risk 0–1 → `RATE_LIMIT`; risk 2 → `BLOCK_CONTAIN` | Contextual baseline |
| **P2** | P1 with action-severity demotion when IF/AE disagree | Detector-consensus-gated contextual policy |

For exact definitions and the evaluated contract, see [RQ2 gate closure](research/gates/rq2-gate-closure.json) and [section evidence packs](research/manuscript-evidence/section-evidence-packs.md). These offline decisions are **analytical/simulated actions**.

## Two distinct inference and data contracts

| Property | Frozen offline research/demo | Operational laptop path |
|---|---|---|
| Source | N-BaIoT feature-vector records / approved fixtures | Operational replay or separately authorized B5 capture |
| Features | 115 frozen schema features | Independently versioned 18-feature event-time windows |
| Detector | Per-device IF and AE; OR/AND comparisons | Verified operational Isolation Forest artifact |
| Thresholds | Per-device, validation-derived (primary `q=0.01`) | Separate operational artifact/threshold |
| Policy | P0/P1/P2; binary detector agreement | Operational risk policy and proposed actions |
| Persistence | Demo decisions/stages/simulations and research experiment outputs | Operational SQLite, metrics/state, action/lifecycle ledger, deception evidence |
| API | `service.api.create_app` | `service.operational_api.create_operational_app` |
| Interpretation | Frozen offline scientific results / demo | Engineering observation and limited lab qualification |
| Network enforcement | None | Default `NOT_AUTHORIZED`; separate gated S8 action system |

Never merge the two modes' event counts, thresholds, model scores or provenance in one apparently live series. `OFFLINE_DEMO`, `OFFLINE_REPLAY`, `LIVE_PACKET_OBSERVATION`, `SHADOW_NO_ACTION`, `SIMULATED_OFFLINE`, `UNKNOWN` and `INCONCLUSIVE` have different meanings. The M6 final audit repaired the source-label/provenance boundary: provenance is re-derived from validated source labels, replay cannot be promoted to live, and unrecognized labels remain `UNKNOWN`.

## Core components

| Subsystem | Primary implementation | Responsibility |
|---|---|---|
| Offline data, models and policies | `src/homenet_aiss/demo/`, `src/homenet_aiss/policies/` | Frozen IF/AE scoring, thresholds, consensus and P0/P1/P2 demonstrations |
| Passive capture and provenance | `src/homenet_aiss/ingestion/` | B5 capture lifecycle, observed metadata, source qualification and authorization checks |
| Operational model and runtime | `src/homenet_aiss/operational_v1/` | 18-feature windows, validated model loading, queues, policy, persistence and metrics |
| Supervisor and CLI | `src/homenet_aiss/operator_runtime.py`, `operator_cli.py` | Owned process lifecycle, recovery and local commands |
| Simulated and gated network actions | `src/homenet_aiss/executor/` | Typed actions; separately authorized nft/tc workers, time-bounded cleanup |
| Deception and evidence | `src/homenet_aiss/deception/` | Loopback provider, namespace/DNAT contracts and tamper-evident evidence |
| Adaptation safety barrier | `src/homenet_aiss/adaptation/` | Provenance, candidate and promotion gates; disabled research adaptation |
| FastAPI service and existing console | `src/homenet_aiss/service/` | Separate offline and operational apps; shared static assets in audited baseline |
| Experiments and research | `research/`, `experiments/` | Frozen contracts, experiment manifests, raw/derived evidence, findings and gates |
| Engineering tests | `tests/` | API, contract, runtime, ingestion, network-action, safety and regression tests |

The M6 dashboard is implemented and merged on `main` as a lightweight FastAPI-served HTML/CSS/JS UI. It provides seven read-only views, retained-metric charts, provenance-aware event filtering/detail, and explicit idle/unknown states. See the [M6 final release acceptance](docs/capstone/m6/M6_FINAL_RELEASE_ACCEPTANCE_20261205.md).

## Research methodology and findings

**Dataset:** [N-BaIoT](https://archive.ics.uci.edu/dataset/442/detection+of+iot+botnet+attacks+n+baiot) (9 IoT devices, 115 features, Mirai/BASHLITE-family attack records). Benign data is divided per device into a **source-order contiguous 60% train / 20% validation / 20% final test** split, without shuffling. Scaling/imputation statistics are fitted on training benign only; thresholds are derived from benign validation only. The final evaluation contains **111,193 benign** and **6,506,674 attack** rows across 80 attack source-file strata, totaling **6,617,867 rows**. These are offline benchmark records, not collected live packets.

### RQ1 — Detector accuracy versus cost

At primary validation quantile `q=0.01`:

| Detector policy | Macro-F1 (mean ± sample SD across 5 AE seeds) | Macro benign FPR | x86 single-vector pipeline latency |
|---|---:|---:|---:|
| AE | **0.816423 ± 0.010233** | 0.0097 | 1.45 ms |
| IF | 0.283235 ± 0.000000 | 0.0088 | 15.36 ms |
| IF OR AE | 0.816374 ± 0.010233 | 0.0162 | 15.85 ms |
| IF AND AE | 0.283247 ± 0.000000 | 0.0023 | 15.85 ms |

**Finding:** Standalone AE produced the strongest observed Macro-F1/resource-cost balance and strictly dominated OR fusion on the evaluated objectives; the predeclared fusion-benefit hypothesis **H1 was not supported**. CPU measurements used a single-threaded **AMD Ryzen 5 5600H** x86 host, not Jetson.

Sources: [RQ1 integrated finding](research/results/rq1-integrated-finding.md), [RQ1 gate closure](research/gates/rq1-gate-closure.json).

### RQ2 — Contextual policy and detector consensus

For the matched `P2 − P1` comparison, across the five AE realizations:

- Unnecessary benign containment difference: **ΔUCR = −0.00322 ± 0.00004** (cross-seed mean ± sample SD).
- Every per-seed moving-block bootstrap interval lay below zero; the governed matched-null test reported **p ≈ 0.00050 per seed**.
- Observed attack containment difference: **ΔACR = 0.00000 ± 0.00000** across governed attack strata.
- Benign action-severity difference: **ΔACS = −0.00643 ± 0.00008**.

**Finding:** H2 was supported **within the governed controlled offline evaluation**. A zero observed attack-containment difference is **not** a proof of equivalence or non-inferiority, and the controlled action-rate effects do not establish real-world firewall effectiveness.

Source: [RQ2 gate closure and exact statistical scope](research/gates/rq2-gate-closure.json).

### RQ4 — Integrated systems operating envelope

A separate, frozen **single-worker CPU-only** x86 benchmark evaluated **360 conditions** (9 devices × 8 offered rates × 5 repetitions):

| Offered records/s | Completed records/s | Mean input-record drop rate | Main observation |
|---:|---:|---:|---|
| 40 | 40.00 | 0% | Unsaturated |
| 50 | 49.95 | 0% | Highest tested unsaturated point |
| 60 | 57.56 | 0% | Backlog and CPU saturation transition |
| 100 | 57.40 | 0% | Queue delay grows |
| 200 | 57.21 | 21.36% | Queue-full `DROP_NEW` behavior |

Observed saturation transition bracket: **50–60 records/s**. Worker service time stayed roughly **16.9–17.6 ms median**, while queue waiting dominated under overload. These are *input records/s in a synthetic processing benchmark*, not network packet/s. No post-hoc pass/fail capacity threshold was imposed, and no physical Jetson feasibility claim follows.

Source: [RQ4 accepted analysis](research/results/rq4/analysis/attempt_004-analysis.md).

## Getting started

### Requirements

- Linux x86_64 recommended for the verified operational engineering target.
- Python **3.10+** per package metadata; specific historical frozen artifacts may require their recorded Python/scikit-learn/PyTorch environment.
- An isolated Python environment.
- Trusted model artifacts (deliberately **not** committed to Git) for frozen offline inference or operational model execution.

```bash
git clone https://github.com/speghetimafia/homenet-aiss-capstone.git
cd homenet-aiss-capstone

python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
```

For frozen AE research/demo execution, provision a compatible Torch environment separately with the `research` extra and the recorded dependency versions. The operational runtime itself is designed to be Torch-free. Never load untrusted pickle/joblib model files.

### Run the safe offline demonstration

Provision a **trusted, checksum-matched** copy of the frozen artifact archive first (see [artifact recovery](docs/RECOVERY_ARTIFACT_REQUIREMENTS.md)). Then:

```bash
# Safe preflight; no packet capture or firewall activity
bash scripts/homenet-aiss.sh verify

# Loopback-only offline demo server + one governed fixture request
bash scripts/homenet-aiss.sh up
# Open http://127.0.0.1:8000/

bash scripts/homenet-aiss.sh status
bash scripts/homenet-aiss.sh logs
bash scripts/homenet-aiss.sh down
```

The launcher deliberately supports **only `OFFLINE_DEMO / SIMULATED_OFFLINE`**. Its `up` preflight fails closed if required trusted resources are absent. Do not use that script to start live capture or privileged experiments.

For direct frozen vector scoring, after matching artifact provisioning:

```bash
python -m homenet_aiss.demo --device Danmini_Doorbell \
  --input fixtures/demo/danmini_validation_sample_10.csv --limit 2
```

Restore one approved device/seed checkpoint from a trusted extracted `attempt_001` directory without silently generating substitute models:

```bash
python -m homenet_aiss.demo.recover_artifacts \
  /path/to/trusted/attempt_001 --device Danmini_Doorbell --seed 42
```

### Test the repository

```bash
python -m pytest
```

The full suite is **not expected to be all green** in a clean checkout without governed frozen experiment workloads, snapshots and model artifacts. See [full-suite classification](docs/capstone/final-report/FULL_SUITE_RESULTS.md) and [frozen-artifact inventory](docs/capstone/final-report/FROZEN_ARTIFACT_INVENTORY.md). Do not regenerate test evidence to make missing fixtures pass.

## Operational service and API

The operational backend is a **different application and data store** from the frozen demo API. It does not silently load the 115-feature research models.

### Safe inspection and model verification

```bash
homenet-aiss doctor
homenet-aiss model verify --model /path/to/trusted/operational-model
```

The model verifier checks the versioned artifact's schema and integrity. The operator CLI supports modes `offline`, `operational-replay`, `passive-live` and `authorized-lab`, but **passive-live and authorized-lab require additional reviewed authorization**. See the [operational runbook](docs/capstone/LIVE_OPERATIONAL_V1_RUNBOOK.md) for exact source, artifact, duration and safety requirements; do not infer that a mode name grants permission.

```bash
# Read-only operational API on local loopback; does not start packet capture
homenet-aiss-operational-api
# http://127.0.0.1:8000/docs
```

This API is intended for local controlled access. The operational service and API must reference the **same runtime directory** for meaningful state: the CLI API entrypoint above uses its documented default `runtime_data`; consult the runbook or application factory before using a different runtime directory.

Representative **read-only operational routes** in the audited M6 baseline:

| Route | Purpose |
|---|---|
| `GET /health` | API liveness / store health |
| `GET /v1/operational/health` | Runtime, model, capture, counters, queue and resource summaries |
| `GET /v1/operational/status` | Runtime state and explicit enforcement boundary |
| `GET /v1/operational/events` | Paginated persisted operational event records |
| `GET /v1/operational/actions` | Persisted action history; **not** an execution endpoint |
| `GET /v1/operational/lifecycle` | Closed-loop lifecycle ledger |
| `GET /v1/deception/health` | Deception provider state |
| `GET /v1/deception/evidence` | Hashed, bounded interaction metadata |
| `GET /v1/adaptation/status` | Deferred adaptation gate/read-only status |

For the complete split API contracts, see [M6 contract matrix](docs/capstone/m6/M6_API_CONTRACT_MATRIX.md), [offline OpenAPI snapshot](docs/capstone/m6/M6_OPENAPI_OFFLINE.json), and [operational OpenAPI snapshot](docs/capstone/m6/M6_OPENAPI_OPERATIONAL.json). These are the merged M6 release contracts; revalidate them whenever API source changes.

## Experiments and engineering evidence

These are **different experiment populations and measurement boundaries**—do not combine their rates or latencies in a single performance claim.

| Evaluation | Observed result | Qualification |
|---|---|---|
| M1–M5 focused regressions | **110 passed** | Historical scoped engineering gate; see dated M1–M5 closure |
| M1–M5 historical full suite | **548 passed, 33 governed failures** | Historical M1–M5 checkout; not the M6 full-suite run |
| Integration checkout full suite (trusted external resources) | **562 passed, 41 failed, 1 skipped** | Historical integration checkout; different artifact/environment prerequisites |
| M5 rootless complete nonadaptive pipeline, 1,000 inputs | **8,244.25 packets/s** mean | Synthetic bounded engineering benchmark, not physical capture capacity |
| M5-L1 bounded live ingestion | **75/75 packets persisted**, zero measured application/kernel drops | 15 disposable-namespace sessions; RSS/FD telemetry unavailable |
| M5-L2 BLOCK | **PASS_ACTION_LAYER** | Authorized isolated namespace traffic effect |
| M5-L3 RATE_LIMIT | **INCONCLUSIVE_KERNEL_COUNTERS** | Zero reported tc counters, `not_in_hw`, 100/100 ICMP replies |
| M5-L4 DNAT/deception | **PASS_ACTION_LAYER_AND_DECEPTION** | Isolated path only; ground truth unknown |
| M5-L5 controller-crash recovery | **PASS_CONTROLLER_CRASH_RECOVERY** | Scoped watchdog/action recovery, not genuine detector-triggered containment |
| M6 focused/runtime regression | **131 passed, 1 warning** | Final M6 audit selection; rootless/browser scope only |
| M6 full checkout | **619 collected; 580 passed, 38 governed-input failures, 1 skipped** | Exact raw pytest output is preserved in the source-level audit evidence directory. Do not claim a clean full-suite PASS |

Sources: [M1–M5 closure](docs/capstone/M1_M5_FINAL_ENGINEERING_CLOSURE_20261205.md), [M5 benchmark results](docs/capstone/m5/M5_BENCHMARK_RESULTS.md), [M5 live execution records](docs/capstone/m5/M5_LIVE_EXECUTION_RECORD_20261205.md), [Git alignment verification](docs/capstone/GITHUB_ALIGNMENT_AND_PRE_M6_BASELINE_20261205.md).

Measured charts and derived data are in [M5 derived artifacts](docs/capstone/m5/derived/) and [RQ4 analysis figures](research/results/rq4/analysis/figures/). [The final-report index](docs/capstone/final-report/REPORT_HANDOFF_INDEX.md) links result tables, evidence, manifests and figures. Some original experiment directories and large frozen model artifacts are intentionally outside Git; a checked-in summary is not a replacement for its raw evidence.

## Repository layout

```text
homenet-aiss/
├── src/homenet_aiss/
│   ├── demo/                 # Frozen offline model/demo workflow
│   ├── policies/             # Contextual policy evaluation
│   ├── ingestion/            # B5 capture, R3 qualification, provenance
│   ├── operational_v1/       # 18-feature runtime, IF, metrics, persistence
│   ├── operator_cli.py       # Supervised operational lifecycle CLI
│   ├── operator_runtime.py   # Owned service process management
│   ├── executor/             # Gated nft/tc action workers and watchdogs
│   ├── deception/            # Provider, NAT contracts, evidence
│   ├── adaptation/           # Candidate / promotion safety barriers
│   └── service/              # Offline + operational FastAPI; static frontend
├── research/
│   ├── contracts/            # Frozen scientific/data/experiment contracts
│   ├── gates/                # Research approval and NO-GO decisions
│   ├── results/              # Frozen findings and derived figures
│   └── manuscript-evidence/  # Paper claim/figure/table traceability
├── experiments/              # Versioned runs and evidence references
├── tests/                    # Unit, integration, safety and contract tests
├── scripts/                  # Safe demo launcher and specific lab scripts
├── docs/capstone/
│   ├── m5/                   # Systems/live action evidence
│   ├── m6/                   # API/frontend audit and dashboard work scope
│   └── final-report/         # Report handoff, acceptance, limitations
├── manuscript/               # Research-paper source and Overleaf package
└── .planning/                # GSD plans, state and historical roadmap
```

## Security and scientific boundaries

- **Read-only is not enforcement.** The FastAPI operational API reports evidence; network actions are not exposed as dashboard controls.
- **No production auto-containment.** The privileged worker is inactive by default; any lab action requires specific authorization, ownership, timeout, watchdog and cleanup verification.
- **No calibrated-confidence claim.** IF/AE binary agreement is an uncalibrated reliability proxy in the controlled offline policy study.
- **No feature-schema substitution.** N-BaIoT's frozen 115-feature vectors cannot be inferred from the independently versioned 18-feature operational windows. B6-B2 remains `NO-GO`.
- **No unapproved adaptation.** Honeypot evidence cannot be used to retrain a trusted benign-normality detector without a separately approved protocol and benign-safety evaluation.
- **No false device-vulnerability attribution.** Binary controlled vulnerability context and vendor-level heuristics are not exact firmware-CVE/CVSS knowledge.
- **No false network isolation wording.** BLOCK, RATE_LIMIT and DNAT are specific action semantics; a firewall DROP is not VLAN quarantine.
- **No synthetic-to-live metric relabeling.** Frozen offline F1, synthetic processing records/s, live capture packets and lab action success are different evidence classes.
- **No unrestricted sudo.** The temporary passwordless sudo rule was reported removed after M5; see [verified historical cleanup record](docs/capstone/M1_M5_FINAL_ENGINEERING_CLOSURE_20261205.md). New privileged work requires fresh independent safety review.

## Documentation and contribution workflow

| Need | Start here |
|---|---|
| Most recent agreed engineering status | [Current control status](docs/capstone/CURRENT_CONTROL_STATUS_20261205.md) |
| Engineering governance and milestone controls | [Control repo index](docs/capstone/CONTROL_REPO_INDEX.md), [remaining-vision roadmap](docs/capstone/HOMENET_AISS_REMAINING_VISION_ROADMAP.md) |
| Operational architecture, APIs and limitations | [Architecture](docs/capstone/final-report/ARCHITECTURE.md), [API contracts](docs/capstone/final-report/API_CONTRACTS.md), [limitations](docs/capstone/final-report/LIMITATIONS.md) |
| M6 dashboard decisions and acceptance | [M6 audit](docs/capstone/m6/M6_PRE_DESIGN_FASTAPI_FRONTEND_AUDIT.md), [M6 final acceptance](docs/capstone/m6/M6_FINAL_RELEASE_ACCEPTANCE_20261205.md), [frontend gaps](docs/capstone/m6/M6_FRONTEND_REUSE_AND_GAP_MATRIX.md), [owner decisions](docs/capstone/m6/M6_OWNER_DESIGN_DECISIONS.md) |
| Frozen research claims and methodology | [RQ1](research/results/rq1-integrated-finding.md), [RQ2](research/gates/rq2-gate-closure.json), [RQ4](research/results/rq4/analysis/attempt_004-analysis.md), [research gates](research/gates/) |
| Engineering acceptance, raw evidence and report material | [Acceptance matrix](docs/capstone/final-report/ACCEPTANCE_MATRIX.md), [claim-evidence index](docs/capstone/final-report/CLAIM_EVIDENCE_INDEX.md), [report handoff](docs/capstone/final-report/HOMENET_AISS_COMPLETE_ENGINEERING_AND_RESULTS_HANDOFF.md) |
| Safe operation and authorized lab workflows | [Operational runbook](docs/capstone/LIVE_OPERATIONAL_V1_RUNBOOK.md), [M1/M2 operator runbook](docs/capstone/M1_M2_OPERATOR_RUNBOOK.md) |

Use the repository's GSD and [`AGENTS.md`](AGENTS.md) workflow for substantial changes: **Inspect → Discuss → Plan → Execute → Verify → Ship**. Ship refers to a verified engineering increment, **not** approval of a scientific hypothesis. For publication-grade experiments, every claim must trace to an experiment ID, Git commit, configuration, dataset/artifact hashes, seed, execution environment and immutable raw outputs.

**Contributions:** Focus on scoped, testable changes. Do not edit accepted research results or historical evidence to make a demonstration appear stronger. Start new scoped work from the latest `main`; keep manuscript work separate. Open PRs against `main` with test output, API/source provenance changes and explicit limitations.

---

*HomeNet-AiSS is a capstone research and controlled engineering project. Evidence supports the specific findings and scoped experiments documented above, not a general production-security guarantee.*
