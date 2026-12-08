# HomeNet-AiSS Application Service & REST API

## 1. Architecture & Service Boundary

The HomeNet-AiSS Application Service (`homenet_aiss.service`) wraps the validated Phase B1 demonstration runtime in a clean service layer with durable local SQLite persistence and a FastAPI REST interface.

```
       +--------------------------------------------------------------+
       |                  REST Clients / UI / Future Capture          |
       +------------------------------+-------------------------------+
                                      |
                                      v
       +--------------------------------------------------------------+
       |            FastAPI REST Application (src/homenet_aiss/service) |
       |    GET /health | GET /v1/capabilities | POST /v1/decisions   |
       +------------------------------+-------------------------------+
                                      |
                                      v
       +--------------------------------------------------------------+
       |             DecisionService (Application Layer)              |
       |  - Schema Verification & Cryptographic Binding              |
       |  - Thread-Safe Process-Local Artifact Caching                |
       |  - Invariant Enforcement & Event Minting (HN-AISS-DEMO-*)    |
       +--------------+-------------------------------+---------------+
                      |                               |
                      v                               v
       +------------------------------+ +-----------------------------+
       |   SQLiteEventStore           | |   OfflineDecisionEngine     |
       |   (Durable Local DB)         | |   (Phase B1 Engine)         |
       |   runtime_data/demo_events   | |   - TrackAPreprocessor      |
       |                              | |   - TrackAIsolationForest   |
       |                              | |   - TrackAAutoencoder       |
       |                              | |   - Consensus Proxy C       |
       |                              | |   - Policy P0 / P1 / P2     |
       +------------------------------+ +-----------------------------+
```

### Distinction: Research Evidence vs. Demonstration Events
* **Publication-Grade Research Evidence (`experiments/`, `research/results/`):** Produced exclusively by formal, gated scientific experiment runners (`src/homenet_aiss/experiments/`).
* **Application Demonstration Events (`runtime_data/demo_events.sqlite3`):** Produced by the demonstration REST API / CLI for capstone illustration. Every persisted record explicitly carries:
  ```json
  "record_role": "APPLICATION_DEMO_EVENT",
  "scientific_evidence_role": "NOT_PUBLICATION_EXPERIMENT_EVIDENCE",
  "mode": "OFFLINE_DEMO",
  "action_mode": "SIMULATED_OFFLINE"
  ```
* **Transient Non-Persisted Requests (`persist=false`):** Returned decisions do not mint a persistent `event_id`, are not stored in SQLite, and return `event_id: null` with `persisted: false`.

---

## 2. Safety & Network Boundary

> [!IMPORTANT]
> **Action Mode: `SIMULATED_OFFLINE`**
> The demonstration REST API is strictly an offline evaluation and decision-inspection interface.
> - Default server bind: `127.0.0.1` (localhost only). Non-loopback bindings are rejected fail-closed.
> - Actions (`MONITOR`, `RATE_LIMIT`, `BLOCK_CONTAIN`) are emitted as symbolic data and stored in the demonstration event store.
> - The service contains **zero** live packet capture or network enforcement capabilities (`iptables`, `nftables`, `tc`, VLAN modifications).

---

## 3. Server Startup & Configuration Precedence

Start the local REST API server via the entry point or Python module:

```bash
# Using installed entry point:
homenet-aiss-api --host 127.0.0.1 --port 8000

# Using Python module invocation:
python -m homenet_aiss.service --host 127.0.0.1 --port 8000
```

### Configuration Precedence
1. **Explicit CLI flags** (`--host`, `--port`, `--db-path`, `--log-level`)
2. **Environment variables** (`HOMENET_AISS_SERVER_HOST`, `HOMENET_AISS_SERVER_PORT`, `HOMENET_AISS_DB_PATH`, `HOMENET_AISS_RUNTIME_DIR`, `HOMENET_AISS_LOG_LEVEL`)
3. **Safe built-in defaults** (`127.0.0.1`, `8000`, `<repo>/runtime_data/demo_events.sqlite3`, `INFO`)

---

## 4. REST API Endpoints

### 4.1 `GET /health`
Returns sanitized service and persistence health status (no internal filesystem paths or raw exceptions).

**Response (200 OK):**
```json
{
  "status": "HEALTHY",
  "service": "HomeNet-AiSS Demonstration Decision Service",
  "version": "0.1.0",
  "mode": "OFFLINE_DEMO",
  "action_mode": "SIMULATED_OFFLINE",
  "persistence": {
    "status": "HEALTHY",
    "backend": "sqlite",
    "event_count": 42,
    "writable": true
  }
}
```

### 4.2 `GET /v1/runtime/capabilities`
Returns immutable runtime capabilities and context constraints.

### 4.3 `GET /v1/devices`
Returns the 9 governed IoT device identifiers.

### 4.4 `POST /v1/decisions`
Evaluates one 115-feature IoT traffic record.

#### Feature Input Formats
1. **Ordered List Format:** Requires the authoritative `schema_header_sha256`:
   ```json
   {
     "device_name": "Danmini_Doorbell",
     "features": [0.0, 0.0, "... (115 finite numbers) ..."],
     "schema_header_sha256": "5ca9a48b31986f98463a7b163c3a262f32cdaaf75059b20fb19b4aa55c547983",
     "context_preset": "CTX_HIGH",
     "policy": "all",
     "persist": true
   }
   ```
2. **Keyed Dictionary Format:** Key names explicitly establish the schema (keys are validated against the 115 canonical features independent of dictionary key order):
   ```json
   {
     "device_name": "Danmini_Doorbell",
     "features": {
       "MI_dir_L5_weight": 1.0,
       "MI_dir_L5_mean": 60.0,
       "...": 0.0
     },
     "context_preset": "CTX_LOW",
     "policy": "P2",
     "persist": true
   }
   ```

### 4.5 `GET /v1/events`
Query paginated demonstration decision records.
* Validated parameters: `limit` (1-500), `offset` (>=0), `device` (must be governed device), `final_action` (`MONITOR`, `RATE_LIMIT`, `BLOCK_CONTAIN`).

### 4.6 `GET /v1/events/{event_id}`
Returns exact persisted demonstration record for the specified `event_id` (404 if not found).
