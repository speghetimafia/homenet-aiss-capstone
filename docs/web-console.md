# HomeNet-AiSS Web Operations Console

## 1. Overview & Purpose

The HomeNet-AiSS Web Operations Console is a high-density, dark-telemetry web dashboard designed for evaluators, researchers, and technical stakeholders to inspect and interact with the offline IoT security decision pipeline.

It serves as the evaluator-facing capstone UI for visualizing:
- The 9 governed IoT device profiles.
- Dual anomaly detector outputs (Isolation Forest and Autoencoder).
- Binary model agreement reliability proxy ($C \in \{0, 1\}$).
- Contextual variables ($V \in \{0, 1\}$, $D \in \{0, 1\}$, $R = V + D \in \{0, 1, 2\}$).
- Policy comparison matrix ($P_0$ Anomaly Only, $P_1$ Contextual Static, $P_2$ Consensus-Gated Defense).
- Consensus-gated policy demotion events ($P_1 \ne P_2$).
- Persisted demonstration decision events and technical provenance.

```
       +--------------------------------------------------------------+
       |                  Browser Client (HTML5 / CSS3 / ES6)         |
       |                http://127.0.0.1:8000/ (Same-Origin)          |
       +------------------------------+-------------------------------+
                                      | HTTP REST / Polling (3s)
                                      v
       +--------------------------------------------------------------+
       |            FastAPI Service (src/homenet_aiss/service)        |
       |    GET /health | GET /v1/events | POST /v1/demo/run          |
       +------------------------------+-------------------------------+
                                      |
                                      v
       +--------------------------------------------------------------+
       |             DecisionService & SQLiteEventStore               |
       |        (runtime_data/demo_events.sqlite3, OFFLINE_DEMO)      |
       +------------------------------+-------------------------------+
```

---

## 2. Visual Design Reference & Color Tokens

The visual theme adapts the dense, high-contrast dark telemetry aesthetic of SentinelTrack to the HomeNet-AiSS IoT security domain:

### Theme Tokens
| CSS Token | Value | Semantic Meaning |
|---|---|---|
| `--bg` | `#0e0e0f` | Main background |
| `--bg-card` | `#141415` | Elevated surface / card background |
| `--bg-card2` | `#1a1a1c` | Active / highlighted card surface |
| `--border` | `#222224` | Subtle container borders |
| `--border-active` | `#2e2e32` | Focused / active borders |
| `--accent` | `#e2e240` | Yellow-lime accent (RATE_LIMIT, active controls, model disagreement) |
| `--accent-dim` | `rgba(226,226,64,0.12)` | Subtle accent fill |
| `--done` | `#4ade80` | Green positive indicator (MONITOR, model agreement $C=1$, connected) |
| `--done-dim` | `rgba(74,222,128,0.1)` | Subtle green fill |
| `--red` | `#f87171` | Red warning indicator (BLOCK_CONTAIN, detector anomaly $A=1$, offline) |
| `--red-dim` | `rgba(248,113,113,0.1)` | Subtle red fill |
| `--mono` | `'IBM Plex Mono', monospace` | Telemetry data, numbers, hashes, and code |
| `--sans` | `'IBM Plex Sans', sans-serif` | Support labels and UI text |

---

## 3. Server Startup & Access

The web console is bundled into the service package and served same-origin from the FastAPI runtime:

```bash
# Start server with default loopback binding:
homenet-aiss-api --host 127.0.0.1 --port 8000
```

Open a web browser and navigate to:
```
http://127.0.0.1:8000/
```

### M6.1 monitoring charts

The operational runtime samples its in-process counters from the supervised
service loop into a bounded SQLite history (`metrics_history.sqlite3`). The
read-only `GET /v1/operational/metrics/history` route accepts a 60, 300 or
900-second window and optional source provenance. Packet rates are derived from
timestamped counter deltas; runtime, session, source changes and counter
rollovers create an explicit gap. Queue depth and high-water are gauges.
Kernel drops remain `UNKNOWN` when the capture backend does not report them.

The Network monitoring view exposes throughput, queue/loss and measured latency
charts. Detection and policy exposes score/threshold history only when all
records share one source provenance, plus categorical risk and action counts.
Stopped, empty, stale and unsupported histories are shown as such; no values are
backfilled. Offline demo mode intentionally returns an empty metric history.

---

## 4. Key UI Components & Interactions

### 4.1 Header & Status Indicators
* **Branding:** `HOMENET / AiSS` | `IoT SECURITY DECISION CONSOLE`.
* **Service Status:** `CONNECTED` (green dot with pulse) / `DEGRADED` (yellow) / `OFFLINE` (red).
* **Metadata Counters:** Total events, governed device count (9), mode (`OFFLINE_DEMO`), and action mode (`SIMULATED_OFFLINE`).
* **Controls:** `+ RUN DEMO DECISION` modal trigger and `REFRESH` button.

### 4.2 Sidebar
* **Telemetry Overview:** 3-second-polled summary tiles of total events, `MONITOR`, `RATE LIMIT`, `BLOCK CONTAIN`, `AGREEMENT (C=1)`, and `DISAGREEMENT (C=0)`.
* **Event Filters:** Filter persisted demonstration events by Device and Action.
* **Governed Device Profiles:** List of all 9 governed devices showing latest simulated action, $C$ consensus state, $R$ risk score, and event count.

### 4.3 Central Telemetry Pipeline
Visualizes the multi-stage decision pipeline for the selected event against a subtle dark grid canvas:
1. **Stage 1 (Input Vector):** 115 frozen N-BaIoT traffic features, canonical float64 SHA-256 hash.
2. **Stage 2 (Dual Detectors):**
   - Isolation Forest score $S_{\text{IF}}$, threshold $\tau_{\text{IF}}$, decision $A_{\text{IF}} \in \{0, 1\}$.
   - Autoencoder seed, score $S_{\text{AE}}$, threshold $\tau_{\text{AE}}$, decision $A_{\text{AE}} \in \{0, 1\}$.
3. **Stage 3 (Model Agreement Proxy):** $C \in \{0, 1\}$ labeled as *binary detector agreement reliability proxy*.
4. **Stage 4 (Contextual Risk):** Vulnerability context $V \in \{0, 1\}$, Device Importance $D \in \{0, 1\}$, composite risk $R = V + D \in \{0, 1, 2\}$, and preset (`CTX_LOW` / `CTX_HIGH`).
5. **Stage 5 (Policy Evaluation & Demotion Matrix):** 3-column comparative view of $P_0$, $P_1$, and $P_2$ actions and severity scores. If $P_1 \ne P_2$, displays a technical alert banner: `[DEMOTION] MODEL DISAGREEMENT (C=0) CAUSED P2 TO DEMOTE P1 ACTION.`
6. **Stage 6 (Final Simulated Action):** Prominent action banner with note: `SIMULATED_OFFLINE (Zero network enforcement, iptables, or live capture hooks)`.

### 4.4 Persisted Event History Table & Provenance Inspector
* **Event Table:** Chronological list of stored demonstration decisions from SQLite. Clicking any row immediately updates the central pipeline visualizer.
* **Provenance Inspector:** Shows event ID, created UTC timestamp, source ID (`FIXTURE-DEMO-DANMINI-10-20260818:row:<idx>`), schema hash (`5ca9a48b...`), serialization format, and non-research role tags.

### 4.5 Governed Built-in Demo Fixture Modal
* Built-in Demonstration Fixture: `FIXTURE-DEMO-DANMINI-10-20260818` (CSV: `danmini_validation_sample_10.csv`, 10 rows).
* Device binding: Bound strictly to `Danmini_Doorbell` fail-closed.
* Selectable parameters: AE seed (42, 1337, 2026, 7, 99), context preset (`CTX_LOW`, `CTX_HIGH`), policy (`all`, `P0`, `P1`, `P2`), and row index (0–9).

---

## 5. Safety & Scientific Governance Boundaries

> [!IMPORTANT]
> **SIMULATED_OFFLINE Action Mode**
> - The web console is strictly an offline demonstration interface.
> - The UI contains **zero** controls for active network intervention (`BLOCK NOW`, `QUARANTINE`, `VLAN ISOLATION`, `IPTABLES`).
> - Every displayed decision is labeled as `SIMULATED ACTION` and `APPLICATION_DEMO_EVENT (NOT_PUBLICATION_EXPERIMENT_EVIDENCE)`.
> - Model agreement $C$ is explicitly labeled as *reliability proxy*, never as statistical confidence or certainty.
