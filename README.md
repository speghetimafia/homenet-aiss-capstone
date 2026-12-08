<div align="center">

# HomeNet-AiSS

### Adaptive security for smart-home IoT networks

Lightweight anomaly detection · contextual response · bounded deception · reproducible evidence

[![Python](https://img.shields.io/badge/python-3.10%2B-3776ab?style=flat-square&logo=python&logoColor=white)](pyproject.toml)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)](#dashboard-and-api)
[![Models](https://img.shields.io/badge/models-Isolation%20Forest%20%2B%20Autoencoder-6b7fd7?style=flat-square)](#detection)
[![Dataset](https://img.shields.io/badge/dataset-N--BaIoT-d9a441?style=flat-square)](https://archive.ics.uci.edu/dataset/442/detection+of+iot+botnet+attacks+n+baiot)
[![Response](https://img.shields.io/badge/response-simulated%20by%20default-5a9367?style=flat-square)](#safety-by-construction)
[![Status](https://img.shields.io/badge/status-research%20prototype-8a6ab0?style=flat-square)](#scope-and-honest-limits)

<br>

<img src="docs/assets/diagrams/fig-arch.png" alt="HomeNet-AiSS pipeline. Top row, operational laptop path: passive capture, 18-feature 5-second windows, operational Isolation Forest, conservative policy, action gateway, SQLite ledger with read-only API and dashboard. Bottom row, frozen research path: 115-feature vector, preprocessing, Isolation Forest and autoencoder, agreement signal, policy P2 and a MONITOR, RATE-LIMIT or BLOCK action. A dashed red link marks the deliberately unconnected, no-go gate between the two paths." width="900">

<sub>**Top:** the operational laptop path (18-feature windows, its own model). **Bottom:** the frozen offline research path (115 features, IF + autoencoder, policy P2). The dashed red link is the deliberately *unconnected* gate between them.</sub>

<br>

**[The question](#the-question) · [Highlights](#highlights) · [Architecture](#architecture) · [Safety](#safety-by-construction) · [Results](#research-results) · [Quick start](#quick-start) · [Docs](#documentation-map)**

</div>

---

## The question

> When IoT traffic looks anomalous, can a **lightweight detector** and a **contextual policy** reduce unnecessary disruption, *without* exceeding the compute and operational-safety limits of a home-network edge device?

Home IoT devices (cameras, doorbells, thermostats, baby monitors) are numerous, rarely patched and hard to instrument. Blocking every alarm breaks benign devices; ignoring alarms leaves compromised ones online. HomeNet-AiSS studies the space in between, as three connected problems:

| | Problem | What this repository contains |
|---|---|---|
| **Detect** | How accurate and how expensive are Isolation Forest (IF), an autoencoder (AE) and their fusion? | Per-device frozen models on the N-BaIoT benchmark, with a measured accuracy-versus-cost comparison |
| **Decide** | Does device context, and agreement between detectors, reduce unnecessary containment? | Three policies (P0 / P1 / P2) compared offline with predeclared statistics |
| **Act safely** | Can a laptop-class gateway observe, decide and respond without risking the network it protects? | A fail-closed, restart-safe pipeline with authorisation-gated, time-limited, reversible actions in disposable network namespaces |

> [!NOTE]
> **Status, 5 December 2026.** M0–M5 engineering is `PASS_SCOPED_WITH_L3_INCONCLUSIVE`; the M6 dashboard is `PASS_WITH_DOCUMENTED_LIMITATIONS`. RQ1, RQ2 and RQ4 findings are frozen; RQ3 (adaptation) is deferred. Operational detector effectiveness and genuine detector-triggered containment remain `NOT_VALIDATED`; production enforcement remains `NOT_AUTHORIZED`. Full detail: [current control status](docs/capstone/CURRENT_CONTROL_STATUS_20261205.md).

## Highlights

| **0.816** vs 0.283 | **−0.0032** | **50–60 records/s** | **75 / 75** |
|:---:|:---:|:---:|:---:|
| Macro-F1 of the autoencoder vs Isolation Forest, 9 devices, 6.6 M test rows | Change in unnecessary benign containment, consensus-gated policy P2 vs contextual P1 | Single-worker CPU saturation point; queue delay dominates beyond it | Live-ingested packets persisted in disposable namespaces, with zero application or kernel drops |

Every number above is a *scoped* result, tied to a frozen contract and preserved raw evidence. The [research results](#research-results) section says exactly what each one does and does not show.

## Architecture

The system is a set of small, independently testable components. Detection never touches the kernel; only a separate, authorisation-gated executor can, and only inside disposable namespaces.

<p align="center">
  <img src="docs/assets/diagrams/fig-component.png" alt="Component diagram. Operational core: ingestion, runtime, detector, policy and action boundary, persisting to a SQLite operational store. Interface layer: operator runtime, dashboard and read-only operational API. Deception service: redirect, provider and evidence. Enforcement executor: s8 bridge, s8 worker and tc worker, and kernel objects owned by the action." width="900">
</p>

### Two evaluation surfaces, deliberately kept apart

| | Frozen offline research | Operational laptop path |
|---|---|---|
| Source | N-BaIoT feature-vector records and approved fixtures | Operational replay, or separately authorised passive capture |
| Features | 115 frozen features | Independently versioned 18-feature, 5-second windows |
| Detectors | Per-device IF and AE; OR / AND fusion | Verified operational Isolation Forest artifact |
| Policy | P0 / P1 / P2 with binary detector agreement | Operational risk policy producing typed action proposals |
| Persistence | Demo decisions, research outputs | Operational SQLite, lifecycle ledger, deception evidence |
| API | `service.api.create_app` | `service.operational_api.create_operational_app` |
| Network enforcement | None | `NOT_AUTHORIZED` by default; separate, gated S8 system |

Never merge the two surfaces' counts, thresholds, scores or provenance into one apparently live series. `OFFLINE_DEMO`, `OFFLINE_REPLAY`, `LIVE_PACKET_OBSERVATION`, `SIMULATED_OFFLINE`, `UNKNOWN` and `INCONCLUSIVE` mean different things; replay is never promoted to live. For the full block diagram and evidence gates see **[Master system architecture](docs/MASTER_ARCHITECTURE.md)**.

### Detection

**Operational path.** Packets become 18-feature windows (volume, direction, packet size, timing, behaviour and protocol shares) that a versioned Isolation Forest scores against a threshold.

<p align="center">
  <img src="docs/assets/diagrams/fig-window.png" alt="Operational feature pipeline: packets on the lab interface, kernel-timestamped capture, bounded metadata queue and a 5-second window extractor, producing 18 features in six groups, scored by a versioned Isolation Forest to MONITOR or a proposed BLOCK that needs separate authorisation." width="620">
</p>

**Research path.** One Isolation Forest and one autoencoder (115-64-32-64-115) per device and seed. Thresholds come from benign *validation* data only.

<p align="center">
  <img src="docs/assets/diagrams/fig-detectors.png" alt="Detector architectures: autoencoder 115-64-32-64-115 flagged when its reconstruction error exceeds the benign-validation quantile; Isolation Forest of 100 trees with 256 samples, flagged when the average path length is short." width="620">
</p>

<details>
<summary><b>Leakage controls and data split</b></summary>

<br>

Benign records of each device use a contiguous 60 / 20 / 20 split in source order, with no shuffling. Preprocessing is fitted on training rows only, thresholds on benign validation only, and attack rows are used exactly once, in the final evaluation.

<p align="center">
  <img src="docs/assets/diagrams/fig-split.png" alt="Data split: benign records 60 percent training, 20 percent validation, 20 percent test per device. Training fits preprocessing and models, validation sets thresholds, and the final evaluation opens once with 111,193 benign and 6,506,674 attack rows. Attack rows never enter training, model selection or thresholds." width="620">
</p>

</details>

### Contextual policy

Three policies turn a detector alarm into a graded response. `A` is the IF alarm, `R = V + D` is context risk (exposure `V`, device criticality `D`), and `C` is whether both detectors agree. `C` is an *uncalibrated* agreement signal, not a probability of correctness; `V` and `D` are controlled scenario inputs, not verified CVE scores.

<p align="center">
  <img src="docs/assets/diagrams/fig-policy.png" alt="Policy matrix. P0 alarm-only: MONITOR with no alarm, BLOCK otherwise. P1 contextual: MONITOR with no alarm, RATE-LIMIT at low risk, BLOCK at risk 2. P2 consensus-gated: as P1 but demoted one severity step when the detectors disagree." width="720">
</p>

### Dashboard and API

A read-only FastAPI service exposes the operational store to a lightweight HTML/CSS/JS console. **Read-only is not enforcement**: no dashboard control can apply a network action.

<p align="center">
  <img src="docs/assets/diagrams/console-overview.jpg" alt="HomeNet-AiSS security decision console in offline demo mode, showing demo telemetry, the nine governed devices, and a decision inspector walking one event through input vector, Isolation Forest, autoencoder, model agreement, contextual risk and policy evaluation to a simulated MONITOR action." width="900">
</p>

<details>
<summary><b>More: policy simulation view and API surface</b></summary>

<br>

<p align="center">
  <img src="docs/assets/diagrams/console-policy-sim.jpg" alt="Console policy-simulation view showing hypothetical P0, P1 and P2 outcomes for one event, labelled as a stored hypothetical simulation with no network enforcement." width="900">
</p>

<p align="center">
  <img src="docs/assets/diagrams/fig-api.png" alt="API surface: dashboard and operator tools call a loopback, GET-only FastAPI service with operational, deception, adaptation and runtime route groups, backed by the SQLite operational store, deception evidence and runtime state." width="560">
</p>

| Route | Purpose |
|---|---|
| `GET /health` | API liveness and store health |
| `GET /v1/operational/health` | Runtime, model, capture, counters, queue and resource summaries |
| `GET /v1/operational/status` | Runtime state and the explicit enforcement boundary |
| `GET /v1/operational/events` | Paginated persisted event records |
| `GET /v1/operational/actions` | Persisted action history; **not** an execution endpoint |
| `GET /v1/operational/lifecycle` | Closed-loop lifecycle ledger |
| `GET /v1/deception/evidence` | Hashed, bounded interaction metadata |
| `GET /v1/adaptation/status` | Deferred adaptation gate (read-only) |

Contracts: [M6 API matrix](docs/capstone/m6/M6_API_CONTRACT_MATRIX.md), [offline OpenAPI](docs/capstone/m6/M6_OPENAPI_OFFLINE.json), [operational OpenAPI](docs/capstone/m6/M6_OPENAPI_OPERATIONAL.json).

</details>

## Safety by construction

A security tool that can reconfigure a network is itself a risk. HomeNet-AiSS is built so that **a detector can propose, but cannot act**.

<table>
<tr>
<td width="50%" valign="top">

<img src="docs/assets/diagrams/fig-trust.png" alt="Three trust zones. Decision zone with no kernel effect: policy proposal, typed action request, and a simulated receipt by default. Authorisation boundary: the request is checked against the reviewed approval, action ID, owner, watchdog, worker, expiry and namespace; any failure rejects it and nothing is applied. Enforcement zone, disposable namespaces only: the worker applies one owned object; on TTL expiry or controller death it removes it and verifies absence.">

</td>
<td width="50%" valign="top">

**1. Decision zone: no kernel effect.** Policy output is a typed action request. By default it ends in a `SIMULATED_OFFLINE` receipt.

**2. Authorisation boundary.** A real action needs a reviewed approval bound to *this* action: exact owner, ID, TTL, namespace and watchdog. Any failed check rejects it, and nothing is applied.

**3. Enforcement zone: disposable namespaces only.** The worker applies one owned object. If the TTL expires or the controller dies, an independent watchdog removes it, then verifies absence by comparing host state.

The host firewall, routes, DNS and physical NICs are never modified.

</td>
</tr>
</table>

Every action moves through an explicit lifecycle, and every claim in the project traces back to sealed evidence:

<p align="center">
  <img src="docs/assets/diagrams/fig-state.png" alt="Action lifecycle state machine: REQUESTED goes to SIMULATED receipt by default, or to AUTHORISED with a valid bundle, then APPLIED, then EXPIRED when the TTL is reached, then ROLLED BACK by the watchdog. A controller crash also leads to rollback, and ABSENCE VERIFIED confirms the cleanup. Failed scope or host checks lead to REJECTED." width="900">
</p>

<p align="center">
  <img src="docs/assets/diagrams/fig-evidence.png" alt="Evidence chain: review packet of hashed immutable records, independent approval quoting the digests, bounded one-action run, raw evidence directory sealed with a SHA-256 manifest, verification with sha256sum and host-snapshot comparison, repository record of the execution and gate decision, and finally report claims traceable to a record." width="440">
</p>

### Where it was tested

Authorised tests ran on a Linux laptop inside three disposable network namespaces (source, gateway, receiver) on private lab addresses. The host network was untouched.

<p align="center">
  <img src="docs/assets/diagrams/fig-lab.png" alt="Laboratory topology: on the laptop, a traffic generator, a NAT executor and the operational service control three namespaces joined by veth pairs: hn-aiss-source, hn-aiss-gateway and hn-aiss-receiver, all on private addresses that exist only inside the namespaces." width="640">
</p>

The *intended* deployment is a Linux gateway that passively copies a home router's traffic, scores each device, proposes a graded response and keeps every real action behind explicit operator authorisation. **Only the laptop laboratory has been evaluated**; the home deployment is a design target.

<details>
<summary><b>Intended deployment (design target, not measured)</b></summary>

<br>

<p align="center">
  <img src="docs/assets/diagrams/fig-home.png" alt="Intended deployment: IoT devices connect through an existing home router to the Internet; the router passively copies traffic to the HomeNet-AiSS Linux gateway, which feeds a home-owner dashboard." width="620">
</p>

</details>

## Research results

Three research questions, each evaluated under a frozen, predeclared contract. Failed and inconclusive runs are preserved, never overwritten.

<p align="center">
  <img src="docs/assets/diagrams/fig-workflow.png" alt="Research workflow: literature matrix, locked research questions and contracts, N-BaIoT load and verified 60/20/20 split, preprocessing fitted on benign training data, IF and AE training over five seeds, thresholds from benign validation, locked frozen artifacts, one-time test scoring, policies P0 to P2 with bootstrap on the unnecessary-containment difference, benign replay at eight loads, and versioned evidence files feeding the paper and report." width="540">
</p>

**Dataset.** [N-BaIoT](https://archive.ics.uci.edu/dataset/442/detection+of+iot+botnet+attacks+n+baiot) (Meidan et al., 2018): 9 IoT devices, 115 features, Mirai and BASHLITE attack families. The final evaluation holds **111,193 benign** and **6,506,674 attack** rows (80 attack source-file strata), all offline benchmark records rather than live packets.

### RQ1: detector accuracy versus cost

At the primary validation quantile `q = 0.01`:

| Detector policy | Macro-F1 (mean ± SD, 5 AE seeds) | Macro benign FPR | x86 single-vector latency |
|---|---:|---:|---:|
| **AE** | **0.816 ± 0.010** | 0.0097 | 1.45 ms |
| IF | 0.283 ± 0.000 | 0.0088 | 15.36 ms |
| IF OR AE | 0.816 ± 0.010 | 0.0162 | 15.85 ms |
| IF AND AE | 0.283 ± 0.000 | 0.0023 | 15.85 ms |

<p align="center">
  <img src="docs/assets/diagrams/fig-rq1bars.png" alt="Bar charts at q = 0.01. Macro-F1: IF 0.283, AE 0.816, OR 0.816, AND 0.283. Macro-FPR: IF 0.0088, AE 0.0097, OR 0.0162, AND 0.0023." width="720">
</p>

**Finding.** The standalone autoencoder gave the best accuracy-per-cost balance and dominated OR fusion; the predeclared fusion-benefit hypothesis **H1 was not supported**. Latency was measured single-threaded on an AMD Ryzen 5 5600H, not on a Jetson.

<details>
<summary><b>Per-device F1</b></summary>

<br>

<p align="center">
  <img src="docs/assets/diagrams/fig-device-f1.png" alt="Per-device F1 at q = 0.01 for Isolation Forest versus the autoencoder (mean of five seeds) across nine devices. The autoencoder ranges from 0.52 to 1.00; Isolation Forest ranges from 0.00 to 0.80 and is below 0.5 on most devices." width="620">
</p>

</details>

### RQ2: contextual policy and detector consensus

For the matched `P2 − P1` comparison across the five AE realisations:

- Unnecessary benign containment: **ΔUCR = −0.00322 ± 0.00004**. Every per-seed bootstrap interval lies below zero, and the matched-null test gave p ≈ 0.0005 per seed.
- Attack containment: **ΔACR = 0.00000 ± 0.00000** on the governed attack strata.
- Benign action severity: **ΔACS = −0.00643 ± 0.00008**.

<p align="center">
  <img src="docs/assets/diagrams/fig-rq2bars.png" alt="Unnecessary containment rate by policy: P0 0.0088, P1 0.0044, P2 0.0012. Attack containment rate: P0 0.1702, P1 0.0851, P2 0.0851." width="720">
</p>

**Finding.** H2 was supported *within the governed offline evaluation*. A zero attack-containment difference is not a proof of equivalence, and simulated action rates do not establish real-world firewall effectiveness.

### RQ4: integrated operating envelope

A frozen, single-worker, CPU-only benchmark covered **360 conditions** (9 devices × 8 offered rates × 5 repetitions):

| Offered records/s | Completed records/s | Mean input drop rate | Observation |
|---:|---:|---:|---|
| 40 | 40.00 | 0 % | Unsaturated |
| 50 | 49.95 | 0 % | Highest tested unsaturated point |
| 60 | 57.56 | 0 % | Backlog and CPU saturation begins |
| 100 | 57.40 | 0 % | Queue delay grows |
| 200 | 57.21 | 21.36 % | Queue-full `DROP_NEW` |

<p align="center">
  <img src="docs/assets/diagrams/fig-rq4.png" alt="Left: completed records per second versus offered load, tracking the ideal line up to about 50 and flattening near 57. Right: p99 queue wait on a log scale rising sharply beyond 50 offered records per second." width="720">
</p>

Worker service time stayed near 16.9–17.6 ms (median) while queue waiting dominated under overload. These are synthetic *input records per second*, not network packets per second, and imply no Jetson feasibility claim.

### Systems evaluation (M5)

Bounded, authorised experiments in the disposable-namespace laboratory. These are different populations and measurement boundaries, so do not combine their rates or latencies.

<table>
<tr>
<td width="50%" valign="top">
<img src="docs/assets/diagrams/fig-m5-l1.png" alt="Live ingestion latency by offered ICMP interval (200, 50 and 10 ms): detector p50 about 13.5 ms and end-to-end p50 about 26 ms, 25 of 25 packets delivered and persisted per interval, zero application drops and zero kernel drops.">
</td>
<td width="50%" valign="top">
<img src="docs/assets/diagrams/fig-m5-throughput.png" alt="Throughput of the rootless pipeline at 100, 500 and 1,000 packets: complete non-adaptive 1,262, 5,056 and 8,244 per second; inference, policy and simulated receipt 1,605, 6,038 and 9,431 per second. Every packet accepted, zero queue or overflow drops.">
</td>
</tr>
</table>

| Experiment | Outcome | Qualification |
|---|---|---|
| M5-L1 bounded live ingestion | **75 / 75** packets persisted, zero measured drops | 15 disposable-namespace sessions; RSS and FD telemetry unavailable |
| M5-L2 `BLOCK` | `PASS_ACTION_LAYER` | Authorised, isolated-namespace traffic effect |
| M5-L3 `RATE_LIMIT` | `INCONCLUSIVE_KERNEL_COUNTERS` | Zero reported `tc` counters; 100 / 100 ICMP replies |
| M5-L4 DNAT deception | `PASS_ACTION_LAYER_AND_DECEPTION` | Isolated path only; ground truth unknown |
| M5-L5 controller-crash recovery | `PASS_CONTROLLER_CRASH_RECOVERY` | Watchdog and action recovery, not detector-triggered containment |

Sources: [M5 benchmark results](docs/capstone/m5/M5_BENCHMARK_RESULTS.md), [M5 live execution record](docs/capstone/m5/M5_LIVE_EXECUTION_RECORD_20261205.md), [final-report index](docs/capstone/final-report/REPORT_HANDOFF_INDEX.md). Large frozen model artifacts and some raw experiment directories are intentionally kept outside Git; a checked-in summary does not replace its raw evidence.

## Quick start

**Requirements:** Python 3.10+, an isolated virtual environment, Linux x86_64 recommended. Trusted model artifacts are deliberately **not** committed to Git.

```bash
git clone https://github.com/speghetimafia/homenet-aiss-capstone.git
cd homenet-aiss-capstone

python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
```

The operational runtime is Torch-free. Frozen autoencoder research and demo runs need a compatible Torch environment provisioned separately (`pip install -e '.[research]'`). Never load untrusted pickle or joblib model files.

### Safe offline demo

Provision a **trusted, checksum-matched** copy of the frozen artifacts first ([artifact recovery](docs/RECOVERY_ARTIFACT_REQUIREMENTS.md)), then:

```bash
bash scripts/homenet-aiss.sh verify   # preflight; no capture, no firewall activity
bash scripts/homenet-aiss.sh up       # loopback-only demo server at http://127.0.0.1:8000/
bash scripts/homenet-aiss.sh status
bash scripts/homenet-aiss.sh down
```

The launcher supports **only** `OFFLINE_DEMO / SIMULATED_OFFLINE` and fails closed if trusted resources are missing. Score a fixture directly with:

```bash
python -m homenet_aiss.demo --device Danmini_Doorbell \
  --input fixtures/demo/danmini_validation_sample_10.csv --limit 2
```

### Operational service

```bash
homenet-aiss doctor                                        # environment check
homenet-aiss model verify --model /path/to/trusted/operational-model
homenet-aiss-operational-api                               # read-only API, http://127.0.0.1:8000/docs
```

`passive-live` and `authorized-lab` modes need additional reviewed authorisation; a mode's name never grants permission. See the [operational runbook](docs/capstone/LIVE_OPERATIONAL_V1_RUNBOOK.md).

### Tests

```bash
python -m pytest
```

A clean checkout is **not expected to be fully green**: some tests need governed frozen workloads and model artifacts that live outside Git. See the [full-suite classification](docs/capstone/final-report/FULL_SUITE_RESULTS.md). Do not regenerate evidence to make missing fixtures pass.

## Repository layout

```text
homenet-aiss-capstone/
├── src/homenet_aiss/
│   ├── demo/                 # frozen offline model and demo workflow
│   ├── policies/             # contextual policy evaluation (P0 / P1 / P2)
│   ├── ingestion/            # passive capture, source qualification, provenance
│   ├── operational_v1/       # 18-feature runtime, IF, metrics, persistence
│   ├── executor/             # gated nft / tc action workers and watchdogs
│   ├── deception/            # decoy provider, DNAT contracts, evidence
│   ├── adaptation/           # candidate and promotion safety barriers
│   └── service/              # offline + operational FastAPI apps, static console
├── research/                 # frozen contracts, gates, results, manuscript evidence
├── tests/                    # unit, integration, safety and contract tests
├── scripts/                  # safe demo launcher and lab scripts
├── docs/
│   ├── assets/diagrams/      # figures used in this README (+ editable .drawio sources)
│   ├── capstone/             # milestone evidence, API contracts, final-report material
│   └── MASTER_ARCHITECTURE.md
├── manuscript/               # research-paper source
└── .planning/                # project plans, state and historical roadmap
```

## Scope and honest limits

This is a capstone research and engineering prototype. The evidence supports the specific, scoped findings above, **not** a production-security guarantee.

- **No production auto-containment.** The privileged worker is inactive by default; any lab action needs specific authorisation, ownership, a timeout, a watchdog and verified cleanup.
- **No live-detector claim.** Operational detector effectiveness and genuine detector-triggered containment are `NOT_VALIDATED`.
- **No schema substitution.** The frozen 115-feature vectors cannot be inferred from the 18-feature operational windows; the bridge between them (B6-B2) is `NO-GO`.
- **No calibrated confidence.** IF / AE agreement is an uncalibrated reliability proxy.
- **No unapproved adaptation.** Honeypot evidence cannot retrain a trusted benign-normality detector without a separately approved protocol. RQ3 is deferred.
- **No false device attribution.** Controlled context variables are not firmware-level CVE or CVSS knowledge.
- **No false isolation wording.** `BLOCK`, `RATE_LIMIT` and DNAT are specific action semantics; a firewall drop is not VLAN quarantine.
- **No metric relabelling.** Offline F1, synthetic records/s, live capture packets and lab action success are different evidence classes.
- **Platform scope.** The accepted target is a Linux x86_64 laptop. Physical Jetson Nano deployment and ARM64 performance are out of scope.

## Documentation map

| Need | Start here |
|---|---|
| Current agreed engineering status | [Current control status](docs/capstone/CURRENT_CONTROL_STATUS_20261205.md) · [control index](docs/capstone/CONTROL_REPO_INDEX.md) |
| Architecture, APIs and limitations | [Master architecture](docs/MASTER_ARCHITECTURE.md) · [Architecture](docs/capstone/final-report/ARCHITECTURE.md) · [API contracts](docs/capstone/final-report/API_CONTRACTS.md) · [Limitations](docs/capstone/final-report/LIMITATIONS.md) |
| Frozen research claims and methodology | [RQ1](research/results/rq1-integrated-finding.md) · [RQ2](research/gates/rq2-gate-closure.json) · [RQ4](research/results/rq4/analysis/attempt_004-analysis.md) · [research gates](research/gates/) |
| Acceptance and raw evidence | [Acceptance matrix](docs/capstone/final-report/ACCEPTANCE_MATRIX.md) · [claim-evidence index](docs/capstone/final-report/CLAIM_EVIDENCE_INDEX.md) · [report handoff](docs/capstone/final-report/HOMENET_AISS_COMPLETE_ENGINEERING_AND_RESULTS_HANDOFF.md) |
| M6 dashboard | [Final acceptance](docs/capstone/m6/M6_FINAL_RELEASE_ACCEPTANCE_20261205.md) · [audit](docs/capstone/m6/M6_PRE_DESIGN_FASTAPI_FRONTEND_AUDIT.md) |
| Safe operation and lab workflows | [Operational runbook](docs/capstone/LIVE_OPERATIONAL_V1_RUNBOOK.md) · [M1/M2 operator runbook](docs/capstone/M1_M2_OPERATOR_RUNBOOK.md) |

**Contributing.** Prefer scoped, testable changes, and never edit accepted research results or historical evidence to make a result look stronger. For publication-grade experiments, every claim must trace to an experiment ID, Git commit, configuration, dataset and artifact hashes, seed, environment and immutable raw outputs. See [`AGENTS.md`](AGENTS.md) for the project's engineering workflow.

<div align="center">

<sub>HomeNet-AiSS is a capstone research and controlled-engineering project. Figures in <code>docs/assets/diagrams</code> ship with editable <code>.drawio</code> sources where available.</sub>

</div>
