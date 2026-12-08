# HomeNet-AiSS Integrated Capstone Demonstration Runtime

## 1. Purpose & Scope

The HomeNet-AiSS Demonstration Runtime (`homenet_aiss.demo`) provides an offline, end-to-end orchestration CLI to demonstrate the flow of traffic features through the integrated HomeNet-AiSS architecture:

$$\text{Raw 115-Feature Vector} \longrightarrow \text{Fail-Safe Preprocessing} \longrightarrow \begin{cases} \text{Isolation Forest } (S_{\text{IF}} > \tau_{\text{IF}} \implies A_{\text{IF}}) \\ \text{Autoencoder } (S_{\text{AE}} > \tau_{\text{AE}} \implies A_{\text{AE}}) \end{cases} \longrightarrow \text{Consensus } C \longrightarrow \text{Context } (V \in \{0,1\}, D \in \{0,1\}, R = V+D) \longrightarrow \text{Policy } (P_0, P_1, P_2)$$

### Distinction: Demo Runtime vs. Scientific Experiment Runners
* **Demonstration Runtime (`homenet_aiss.demo`):** An illustrative orchestration layer over frozen artifacts for capstone evaluation, offline replay, and decision inspection. It does not run new experiments, does not alter contracts, and does not compute aggregate benchmark metrics (Macro-F1, UCR, ACR, ACS).
* **Governed Experiment Runners (`src/homenet_aiss/experiments/`):** Authoritative scientific test harnesses that execute locked multi-seed protocols, enforce gate checks, and emit frozen research ledger evidence.

---

## 2. Safety Boundary

> [!IMPORTANT]
> **Action Mode: `SIMULATED_OFFLINE`**
> The demonstration runtime operates in a completely isolated offline mode. The policy actions (`MONITOR`, `RATE_LIMIT`, `BLOCK_CONTAIN`) are evaluated and reported as structured decision symbols only.
> 
> The demo runtime **does NOT**:
> - Modify `iptables`, `nftables`, or `tc` traffic control queues.
> - Alter network interfaces, ARP tables, or VLAN tags.
> - Inject or drop live network packets.
> - Execute network packet sniffing.

---

## 3. Supported Devices & Seeds

### Governed Devices (9 N-BaIoT Devices)
1. `Danmini_Doorbell`
2. `Ecobee_Thermostat`
3. `Ennio_Doorbell`
4. `Philips_B120N10_Baby_Monitor`
5. `Provision_PT_737E_Security_Camera`
6. `Provision_PT_838_Security_Camera`
7. `Samsung_SNH_1011_N_Webcam`
8. `SimpleHome_XCS7_1002_WHT_Security_Camera`
9. `SimpleHome_XCS7_1003_WHT_Security_Camera`

### Governed Autoencoder Seeds
* `42` (default), `1337`, `2026`, `7`, `99`

---

## 4. Governed Context Domain

Under the frozen RQ2 contract, contextual variables are strictly binary:
* **Vulnerability Context Indicator $V \in \{0, 1\}$**
* **Device Criticality / Importance Indicator $D \in \{0, 1\}$**
* **Composite Risk $R = V + D \in \{0, 1, 2\}$**

### Governed Context Presets
* `CTX_LOW`: $V = 0, D = 0 \implies R = 0$
* `CTX_HIGH`: $V = 1, D = 1 \implies R = 2$
* *Intermediate combinations ($V=1, D=0 \implies R=1$; $V=0, D=1 \implies R=1$) are also supported via explicit CLI flags.*

---

## 5. Fail-Closed Input Data Contract

Inputs must provide the canonical 115-feature N-BaIoT representation in either:
* **CSV Format:** Must contain exactly 115 named columns matching `GovernedContractLoader.FROZEN_115_FEATURE_NAMES` in exact canonical order. Rejects missing, unexpected, or reordered columns.
* **NPZ Format:** NumPy archive containing an explicit `features` or `X_raw` 2D (or 1D) numeric array with shape `(N, 115)`. Direct ndarrays follow canonical feature order by explicit caller contract.

A sample demonstration fixture is available at:
`fixtures/demo/danmini_validation_sample_10.csv`

---

## 6. Usage & CLI Options

Run via Python module invocation or installed executable:

```bash
# 1. Evaluate sample rows from Danmini Doorbell with default CTX_LOW context
python -m homenet_aiss.demo --device Danmini_Doorbell --input fixtures/demo/danmini_validation_sample_10.csv --limit 5

# 2. Evaluate with high-risk contextual regime (CTX_HIGH: V=1, D=1 => R=2)
python -m homenet_aiss.demo --device Danmini_Doorbell --input fixtures/demo/danmini_validation_sample_10.csv --context-preset CTX_HIGH --limit 5

# 3. Export structured JSON records to file
python -m homenet_aiss.demo --device Danmini_Doorbell --input fixtures/demo/danmini_validation_sample_10.csv --context-preset CTX_HIGH --output-json output.json

# 4. Perform preflight dry run (strictly validates artifacts and input schema without scoring)
python -m homenet_aiss.demo --device Danmini_Doorbell --input fixtures/demo/danmini_validation_sample_10.csv --dry-run
```

### CLI Arguments
| Flag | Description | Default |
|---|---|---|
| `--device` | Governed IoT device name | `Danmini_Doorbell` |
| `--input`, `-i` | Path to CSV or NPZ feature file | *(Required)* |
| `--ae-seed` | Autoencoder seed (42, 1337, 2026, 7, 99) | `42` |
| `--context-preset` | Preset context regime (`CTX_LOW` or `CTX_HIGH`) | `None` |
| `-v`, `--vulnerability-context` | Binary vulnerability indicator $V \in \{0, 1\}$ | `0` |
| `-d`, `--device-criticality` | Binary device importance indicator $D \in \{0, 1\}$ | `0` |
| `--policy`, `-p` | Policy to evaluate (`P0`, `P1`, `P2`, `all`) | `all` |
| `--row-index` | Specific single row index to evaluate ($\ge 0$) | `None` |
| `--limit` | Maximum rows to evaluate in batch replay ($\ge 1$) | `10` |
| `--output-json`, `-o` | Destination path for structured JSON records | `None` |
| `--dry-run` | Strictly validate artifacts and inputs without scoring | `False` |

---

## 7. Structured Output Format

When exported with `--output-json`, each record contains:

```json
{
  "schema_version": "1.0.0",
  "mode": "OFFLINE_DEMO",
  "action_mode": "SIMULATED_OFFLINE",
  "device_name": "Danmini_Doorbell",
  "row_index": 0,
  "manifest_id": "HN-AISS-FREEZE-TRACK-A-20260816-001",
  "feature_schema_hash": "5ca9a48b31986f98463a7b163c3a262f32cdaaf75059b20fb19b4aa55c547983",
  "detector_results": {
    "isolation_forest": {
      "score": 0.339593,
      "threshold": 0.682872,
      "anomaly_decision": 0
    },
    "autoencoder": {
      "seed": 42,
      "architecture": "AE-115-64-32-64-115",
      "score": 0.000393,
      "threshold": 0.285892,
      "anomaly_decision": 0
    },
    "detector_consensus": {
      "c": 1,
      "agreement": true,
      "semantic_role": "uncalibrated_model_agreement_reliability_proxy"
    }
  },
  "context": {
    "vulnerability_score_v": 1,
    "device_criticality_d": 1,
    "composite_risk_r": 2,
    "preset": "CTX_HIGH"
  },
  "policy_decisions": {
    "P0": "MONITOR",
    "P1": "MONITOR",
    "P2": "MONITOR"
  },
  "policy_severities": {
    "P0": 0,
    "P1": 0,
    "P2": 0
  },
  "selected_policy": "all",
  "final_action": "MONITOR"
}
```
