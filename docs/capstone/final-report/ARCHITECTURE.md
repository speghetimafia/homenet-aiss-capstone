# Architecture

> **Current implementation status — 2026-12-05:** M6 dashboard is merged on `main` at `905657a69059aff585d85bb278e755f738d25139` and accepted as a rootless/read-only engineering release. The diagrams describe implemented, simulated and gated paths separately; no live detector-effectiveness or production-enforcement claim is made. See [M6 final acceptance](../m6/M6_FINAL_RELEASE_ACCEPTANCE_20261205.md) and [repository audit](../REPOSITORY_AUDIT_20261205.md).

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
    DASH["M6 dual-mode dashboard<br/>seven read-only views, charts, event explorer<br/>merged rootless engineering release"]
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


```mermaid
flowchart LR
  K[Approved capture source] --> B5[LiveSniffer / B5 metadata]
  B5 --> Q[Bounded OperationalRuntime queue]
  Q --> W[18-feature event-time windows]
  W --> IF[Versioned operational IF artifact]
  IF --> P[Operational risk policy]
  P --> G[Typed ActionGateway]
  G -->|default| S[SIMULATED_OFFLINE receipt]
  G -. separately authorized .-> E[S8 executor worker]
  W --> DB[(Operational SQLite)]
  IF --> DB
  P --> DB
  G --> DB
  DB --> API[Read-only FastAPI operational API]
  M[Bounded metrics + runtime state] --> API
  WD[Independent watchdog] -. owns expiry/rollback .-> E
```

The operator parent (`operator_runtime.py`) owns PID/start-time/command
identity and starts `operational_v1.service`. The child loads a verified
artifact, starts the bounded runtime, optionally binds B5 callbacks, writes
atomic state/metrics, and handles SIGTERM. It never starts the S8 worker or
elevates privileges.

`passive-live` requires a complete two-stage R3 authorization bundle and exact
receiver interface/filter scope. `authorized-lab` adds an action-specific
bundle but remains simulated until an independently reviewed executor is
supplied. FastAPI is read-only and cannot mutate networking.

