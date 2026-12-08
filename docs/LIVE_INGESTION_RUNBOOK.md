# HomeNet-AiSS: Live Ingestion & Device Identity Runbook (Phase B5)

## 1. Overview

Phase B5 provides the passive packet capture, packet metadata serialization, device observation (ARP, IPv4, IPv6), IP↔MAC state registry, operator device mapping override, and structured JSONL logging for the HomeNet-AiSS testbed.

> [!IMPORTANT]
> **Engineering / Research Boundary**:
> - **LIVE_115_FEATURE_EXTRACTION = NOT_IMPLEMENTED** (Scheduled for Phase B6 FlowBuilder).
> - **LIVE_DETECTOR_INFERENCE = NOT_IMPLEMENTED** (Scheduled for Phase B6/B9).
> - **NETWORK_ACTUATION = NOT_IMPLEMENTED** (Passive observation only; no firewall/route mutations).
> - **HONEYPOT_REDIRECT = NOT_IMPLEMENTED** (Scheduled for Phase B8).

---

## 2. Linux Permissions & Capabilities

Live network packet capture requires access to raw sockets.

### Recommended (Capability Grant):
Grant `CAP_NET_RAW` to the Python binary without running as root:
```bash
sudo setcap cap_net_raw+eip $(readlink -f .venv/bin/python)
```

### Alternative:
Run with `sudo` using the virtual environment interpreter:
```bash
sudo .venv/bin/python -m homenet_aiss.ingestion.cli --interface eth0
```

> [!NOTE]
> Standard unit tests (`tests/test_live_ingestion.py`) use synthetic packets and mocked capture drivers and **do not require root or raw socket capabilities**.

---

## 3. CLI Usage

### Step 1: List Available Network Interfaces
Inspect network interfaces on the host:
```bash
.venv/bin/python -m homenet_aiss.ingestion.cli --list-interfaces
```
Output example:
```
Available network interfaces:
  1. lo
  2. eth0
  3. wlan0
```

### Step 2: Start Passive Capture
Sniffing requires an explicit network interface. The sniffer will **never** silently guess or select an interface automatically.

**Basic capture on `eth0` with BPF filter:**
```bash
.venv/bin/python -m homenet_aiss.ingestion.cli \
  --interface eth0 \
  --filter "ip or arp" \
  --output runtime_data/capture/capture_session_001.jsonl
```

**Timed capture (e.g. 10 seconds):**
```bash
.venv/bin/python -m homenet_aiss.ingestion.cli \
  --interface eth0 \
  --duration 10 \
  --output runtime_data/capture/capture_10s.jsonl
```

**Packet-bounded capture (e.g. 500 packets):**
```bash
.venv/bin/python -m homenet_aiss.ingestion.cli \
  --interface eth0 \
  --count 500 \
  --output runtime_data/capture/capture_500pkts.jsonl
```

**With manual device mappings:**
```bash
.venv/bin/python -m homenet_aiss.ingestion.cli \
  --interface eth0 \
  --devices-config config/live_devices.yaml \
  --output runtime_data/capture/capture_testbed.jsonl
```

### Step 3: Stop Capture
- To stop an interactive capture, press **Ctrl+C** (`SIGINT`).
- The sniffer will drain the ingestion queue, finalize the `CaptureSessionRecord`, log `SESSION_STOP`, and print a capture session summary.

---

## 4. Manual Device Configuration (`config/live_devices.yaml`)

Operator mappings provide demonstration metadata and friendly labels for controlled testbed nodes:

```yaml
# This file contains operator-supplied demo mappings only.
# It is not inferred from OUI and does not establish equivalence to N-BaIoT training-device classes.
devices:
  - mac: "02:00:00:00:00:01"
    friendly_name: "Testbed Smart Doorbell"
    operator_assigned_device_class: "TESTBED_DOORBELL"
    device_importance: 1
    vulnerability_context: 1
    notes: "Controlled testbed smart doorbell node (demo operator mapping)"

  - mac: "02:00:00:00:00:02"
    friendly_name: "Testbed Smart Plug"
    operator_assigned_device_class: "TESTBED_SMART_PLUG"
    device_importance: 0
    vulnerability_context: 0
    notes: "Controlled testbed smart plug / secondary appliance (demo operator mapping)"
```

### Identity & Provenance Rules:
1. **OUI Provenance**: `manufacturer_hint` is derived from a local curated OUI-prefix manufacturer-hint table (heuristic only, not an authoritative IEEE database).
2. **Model-Class Boundary**:
   $$\text{manufacturer\_hint} \neq \text{operator\_assigned\_device\_class} \neq \text{frozen\_model\_device\_class}$$
   - Manufacturer hints do **not** assign device classes.
   - Operator-assigned device classes do **not** establish equivalence to frozen N-BaIoT model device classes without separate empirical justification in Phase B6.
3. **Vulnerability Context**: `vulnerability_context` is a demo operator scenario variable and is **not** derived from real-world CVE/CVSS assessments.
4. **Unknown Fallback**: If no operator mapping exists, device remains `operator_assigned_device_class = None` (`UNKNOWN`) and `mapping_source = "OBSERVED_DEFAULT"`.

---

## 5. Structured JSONL Log Schema

Log files (default: `runtime_data/capture/capture_<date>.jsonl`) record JSON objects on each line:

```json
{
  "capture_session_id": "HN-AISS-CAPTURE-20260820-001",
  "timestamp_utc": "2026-08-20T02:30:00.123456+00:00",
  "event_type": "PACKET_OBSERVED",
  "data": {
    "capture_session_id": "HN-AISS-CAPTURE-20260820-001",
    "timestamp_utc": "2026-08-20T02:30:00.123456+00:00",
    "interface": "eth0",
    "src_mac": "b8:27:eb:11:22:33",
    "dst_mac": "50:c7:bf:aa:bb:cc",
    "src_ip": "192.168.1.50",
    "dst_ip": "192.168.1.1",
    "ip_version": 4,
    "protocol": "TCP",
    "src_port": 54321,
    "dst_port": 80,
    "packet_length": 64,
    "arp_operation": null,
    "parse_status": "PARSED",
    "error_message": null
  }
}
```

---

## 6. Known Limitations

1. **Passive Observation Only**: Does not modify firewall rules, route tables, or inject packets.
2. **No 115-Feature Extractor**: Real-time flow state aggregation and 115-feature extraction are deferred to Phase B6.
3. **Queue Sizing**: Under high traffic volume (>50,000 pps), adjust `--queue-size` to prevent `INGESTION_QUEUE_DROP` events.
