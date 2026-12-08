<!-- Moved out of README.md so the front page stays readable; content unchanged apart from heading levels. -->

# Master system architecture — functional blocks and evidence flow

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


## 1. Top-level architecture and trust boundaries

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

## 2. Operational packet-to-record path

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

## 3. Offline decision model

The frozen research policy suite uses binary anomaly trigger `A`, contextual risk `R = V + D`, and binary IF/AE model-agreement signal `C`. The context variables `V` (vulnerability exposure) and `D` (device criticality) are controlled scenario inputs, **not verified device-specific CVE scores**. `C` is **uncalibrated model agreement**, not a probability of correctness.

| Policy | Rule (summary) | Meaning |
|---|---|---|
| **P0** | Anomaly → `BLOCK_CONTAIN`; otherwise `MONITOR` | Threshold-only baseline |
| **P1** | Anomaly + risk 0–1 → `RATE_LIMIT`; risk 2 → `BLOCK_CONTAIN` | Contextual baseline |
| **P2** | P1 with action-severity demotion when IF/AE disagree | Detector-consensus-gated contextual policy |

For exact definitions and the evaluated contract, see [RQ2 gate closure](../research/gates/rq2-gate-closure.json) and [section evidence packs](../research/manuscript-evidence/section-evidence-packs.md). These offline decisions are **analytical/simulated actions**.
