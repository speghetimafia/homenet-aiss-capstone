# Architecture Patterns: HomeNet-AiSS

**Domain:** Edge-deployable, reproducible IoT cyber-defence research pipeline  
**Researched:** 2026-08-14  
**Confidence:** MEDIUM — grounded in current primary product documentation and the project constraints; the project-specific detection and policy claims still require Phase 0 experimental validation.

## Recommendation

Build HomeNet-AiSS as a small event-driven edge system with three hard planes:

1. **Observation and evidence plane** — passive/gateway packet capture, flow construction, detector outputs, honeypot events, and immutable experiment records. It never enforces a network action.
2. **Decision plane** — deterministic context fusion and a versioned detector-consensus-aware policy. It emits an *action proposal*, never shell commands or firewall syntax.
3. **Actuation plane** — a narrow host-side network-control adapter that validates, applies, verifies, expires, and rolls back only project-owned firewall/traffic-control state.

Keep Redis Streams as the short-retention, replayable hand-off mechanism between stages; keep SQLite as the durable local system of record for configurations, flow/action/evaluation ledgers, and experiment manifests. Run a single, lightweight detector service initially (Isolation Forest baseline and optional autoencoder behind the same scoring interface), rather than making each model a service. The Nano's 4 GB budget rewards fewer Python processes and no heavyweight broker or orchestration layer.

```text
                         offline trace / live gateway or SPAN
                                           |
                          [capture + flow construction]
                                           | flow.v1
                                           v
       Cowrie JSON --> [evidence normalizer] --> Redis Streams <-- device/context snapshot
                                           |                  |
                                           v                  v
                              [detector scorer]        [audit/replay sink]
                                           | score.v1
                                           v
                                   [risk fusion]
                                           | risk.v1
                                           v
                         [consensus-aware policy engine]
                                           | action-proposal.v1
                                           v
                     [privileged host actuator + verifier] ----> nftables / tc
                                           | action-result.v1              |
                                           +-------------------------------+
                                                           re-evaluation

                     SQLite: manifests, schemas, model/policy versions,
                     raw-output references, action ledger, metrics
```

The arrows are versioned event contracts, not API calls. Every event carries `event_id`, `trace_id`, event and ingestion timestamps, schema version, source ID, experiment/run ID, configuration digest, and upstream event IDs. Payloads should contain packet-derived metadata or feature vectors—not unbounded packet bodies. Capture PCAP is an optional, separately retained evidence artifact referenced by digest and path.

## Component Boundaries

| Component | Responsibility | Inputs / outputs | Boundary rule |
|---|---|---|---|
| Capture adapter | Owns interface selection, BPF capture filter, loss counters, timestamping, and immediate packet metadata extraction using Scapy. | Host interface/PCAP → `packet_meta.v1` | `store=False`; no detector, database, or firewall imports. It must report capture drops and never silently synthesize missing packets. |
| Flow constructor | Converts packet metadata into bounded, timeout-based bidirectional flows and computes the locked feature schema. | `packet_meta.v1` → `flow.v1` | The feature-schema version is explicit. Late packets and flow expiry are deterministic and recorded. |
| Evidence normalizer | Normalizes Cowrie JSON and approved context inventories into typed evidence. | Cowrie log/context → `honeypot_event.v1`, `context.v1` | Honeypot evidence is labelled evidence, not benign training data. OUI/vendor context remains heuristic, never asserted CVE identity. |
| Detector scorer | Loads a frozen model artifact, validates feature compatibility, emits scores/labels and run-time telemetry for each detector. | `flow.v1` → `detector_score.v1` | Isolation Forest and autoencoder implement the same contract. Autoencoder is optional and disabled unless its resource budget and methodology are locked. |
| Risk fusion | Joins score(s) with time-bounded contextual facts: device identity confidence, importance, approved risk inputs, and deception evidence. | scores + context → `risk_assessment.v1` | It explains inputs and missing values; it does not select an action. |
| Policy engine | Applies a frozen, deterministic policy to risk and detector agreement/reliability proxy. | `risk_assessment.v1` → `action_proposal.v1` | Uses the term *consensus/reliability proxy*, not calibrated confidence. Produces only `MONITOR`, `RATE_LIMIT`, `BLOCK/CONTAIN`, or approved `REDIRECT` proposals with reason codes and TTL. |
| Host actuator | Validates proposals against an allowlist and applies/rolls back a constrained action. | proposal → `action_result.v1` | Privileged, small, separately auditable, and unable to run arbitrary commands or edit any non-HomeNet rule. |
| Re-evaluator | Compares post-action flows and honeypot evidence to pre-action evidence and records the outcome. | action + subsequent evidence → `evaluation.v1` | Outcome is observational; it cannot auto-retrain or escalate containment. |
| Experiment ledger/API | Persists append-only research records, exposes read-only status and controlled run management via FastAPI. | all durable records ↔ SQLite / API | API has no direct firewall or model-training endpoint. |

## Data Flow and Delivery Semantics

1. **Capture is passive by design.** Deploy at a Linux bridge/router where traffic naturally traverses or consume a managed-switch mirror. Offline replay uses the identical capture-to-flow path with a PCAP adapter. Do not use ARP spoofing as a normal sensor.
2. The capture adapter emits only a bounded, validated `packet_meta.v1`; the flow constructor emits a final flow record on deterministic expiry. Its timeout/configuration digest must be in each record so offline and live runs are comparable.
3. Redis Streams provides inter-stage isolation and a local replay window. Use one stream per contract or a clearly prefixed stream family, consumer groups for each durable consumer, explicit `XACK` after SQLite persistence/output publication, periodic `XAUTOCLAIM` for abandoned pending entries, and bounded retention. Consumers must be idempotent on `event_id` because this is at-least-once delivery, not exactly-once execution.
4. The scorer emits one record per detector. Fusion preserves individual scores and model versions; policy computes consensus from those records rather than accepting a pre-collapsed boolean.
5. The policy emits an action proposal with subject, interface, scope, expiry, policy version, reasons, and all evidence IDs. The actuator independently re-checks every constraint before action.
6. The actuator publishes success/failure plus a before/after state digest. Re-evaluation consumes this event and subsequent telemetry on the same subject/window; it records outcome and uncertainty rather than assuming that a rule caused an observed change.

## Safety and Reproducibility Boundaries

### Privilege and enforcement boundary

The actuator should be the only component able to alter host networking. Prefer a tiny host service reached by a Unix socket with filesystem permissions, rather than mounting Docker's socket or giving the policy/API container `NET_ADMIN`. Permit only declarative action requests against configured interfaces and approved device identities.

For containment, own a dedicated nftables table, chains, named sets, and comments such as `homenet-aiss:<action-id>`; never flush or regenerate the host ruleset. Generate one native nft ruleset transaction and apply it with `nft -f`, then inspect the owned objects to verify the expected state. Every action needs a TTL and a compensating removal operation persisted before application. On actuator restart, reconcile only its tagged state and expire stale actions. A failure to score, fuse, or reach the actuator must result in `MONITOR`/no new action—not a block.

Use `tc` only through a dedicated, owned qdisc/class/filter subtree after a preflight snapshot. Traffic shaping controls egress and policing is ingress-specific; therefore a rate-limit proposal must declare direction and interface. Never replace the root qdisc or remove objects not created by HomeNet-AiSS. Phase 0 should make `REDIRECT` disabled by default: it has routing, session, and honeypot exposure implications beyond a simple firewall BLOCK.

### Deception boundary

Cowrie is an evidence sensor, not a trusted network service or an automatic training source. Isolate it in a dedicated network/namespace, deny paths from the honeypot to the production IoT LAN and management/control plane, mount its JSON logs read-only into the normalizer, and give it a fixed, documented exposure/redirect topology. A redirect must preserve the original connection semantics only where the testbed protocol explicitly supports it. Keep deception interaction artifacts separate from benign normality training unless a future, approved ablation defines otherwise.

### Experiment boundary

Compose is the reproducible service topology, not evidence of determinism by itself. Pin base images by digest where feasible, Python dependencies with hashes/lock files, model artifact hashes, schema versions, random seeds, CPU/GPU mode, host/JetPack/kernel details, input trace hashes, and the exact Compose/configuration digests. Compose healthchecks should gate dependent consumers (`service_healthy`); explicit CPU, memory, PID, and volume limits prevent the optional autoencoder or PCAP retention from exhausting the Nano.

Use two explicit modes with the same contracts:

- **Replay/experiment mode:** reads immutable PCAP/dataset fixtures, has network actions disabled or directed only at an isolated test namespace, and preserves raw stage outputs.
- **Live isolated-testbed mode:** permits capture and the approved, reversible actuator path; records environment inventory and actions. It is never an uncontrolled internet experiment.

SQLite is the durable provenance store, not the high-rate packet store. Enable WAL only after validating the target filesystem/power-loss behavior; use a single-writer/retry discipline and periodic integrity-checked exports. Store normalized records and artifact references, not large blobs. API and dashboard reads must not block capture or flow expiration.

## Deployment Shape

Use Docker Compose for `redis`, `capture-flow`, `analytics` (detector + fusion + policy), `ledger-api`, and optionally `cowrie`. Keep the host actuator outside Compose for the first controlled build, because it is the privileged boundary; a later containerized version still needs a deliberately minimal capability/socket interface. `capture-flow` may require `NET_RAW` and, depending on capture mode, carefully scoped `NET_ADMIN`; every other application container drops both. The `analytics` process remains one container initially and processes a single event at a time per key/flow to preserve ordering and fit memory. GPU access is optional and only assigned to the autoencoder service/profile after a measured need.

This deployment has one controlled external surface: FastAPI on a management-only interface. It serves health, run metadata, action ledger, and replay controls; it does not expose packet bodies, raw Cowrie sessions, arbitrary SQL, model upload, or actuator methods.

## Build Order Implications

1. **Foundation and contracts first.** Define Pydantic/JSON schemas, event IDs, experiment manifest, SQLite migrations, configuration validation, and offline fixtures before any detector or firewall work. Contract tests should run the same flow through replay and synthetic-stream adapters.
2. **Observation vertical slice.** Implement PCAP replay → capture metadata → flows → SQLite/Redis ledger, including loss/timeout telemetry and deterministic feature extraction. This locks the data seam needed for leakage and feature-schema decisions.
3. **Baseline decision slice.** Add frozen Isolation Forest scoring, contextual fusion, policy explanations, and a dry-run action proposal ledger. Compare against simple anomaly-threshold and contextual baselines before interpreting consensus as beneficial.
4. **Safe enforcement slice.** Add the host actuator in an isolated network namespace/testbed with TTL rollback, failure injection, rule/qdisc ownership tests, and re-evaluation telemetry. Do not introduce live host enforcement before these tests pass.
5. **Deception and re-evaluation slice.** Add Cowrie normalization and a manually approved redirect experiment. Validate isolation and evidence linkage before using events in any adaptation study.
6. **Adaptation and optional autoencoder last.** Treat adaptation as an experiment-controlled consumer of labelled/approved evidence, not an online side effect. Add the autoencoder only if it fits the frozen feature schema, memory budget, and ablation plan.

## Patterns to Follow

### Versioned, idempotent event contracts

**What:** Each stage is independently restartable and writes a contract version plus causal IDs.

**When:** Always; especially when replaying public datasets and comparing live traffic.

**Example:**

```python
FlowEvent(
    schema_version="flow.v1",
    event_id=uuid7(),
    trace_id=packet.trace_id,
    experiment_id=run.id,
    config_digest=config.digest,
    feature_schema="features.v1",
    flow=features,
)
```

Deduplicate durable writes on `(event_id, output_type)` and acknowledge the stream message only after the durable write is committed.

### Proposal–validate–apply–verify–expire

**What:** Network effects progress through explicit states rather than a direct policy-to-shell call.

**When:** For every `RATE_LIMIT`, `BLOCK/CONTAIN`, or future `REDIRECT`.

```text
PROPOSED -> VALIDATED -> APPLIED -> VERIFIED -> EXPIRED/ROLLED_BACK
                  \-> REJECTED/FAILED (with reason and no silent retry)
```

## Anti-Patterns to Avoid

### Detector process with root networking privileges

**Why bad:** A parsing/model defect becomes a host-control defect; it also makes policy experiments unreproducible and hard to audit.

**Instead:** Emit a declarative proposal to the narrow, independently validating actuator.

### Direct packet capture to SQLite or FastAPI

**Why bad:** Disk/API latency can drop traffic or alter flow timing; it couples data capture to presentation and research persistence.

**Instead:** Bound packet metadata, construct flows in memory, then publish to Streams and persist durable flow/evidence records asynchronously.

### Automatic retraining from honeypot traffic or post-action observations

**Why bad:** It can contaminate a benign normality model and makes the experiment's causal chain unknowable.

**Instead:** Write immutable adaptation candidates and require a separately versioned, approved training/re-evaluation run.

### Imperative firewall command sequences

**Why bad:** They can expose an inconsistent intermediate policy and overwrite unrelated host rules.

**Instead:** Apply a generated, validated nft transaction scoped to HomeNet-owned objects, with rollback and state verification.

## Capacity and Scaling Posture

| Concern | Initial Nano / controlled testbed | Later evaluation scale | Design guardrail |
|---|---|---|---|
| Capture | One filtered interface, bounded metadata queue, expose drop counters | Partition capture by interface/flow shard | Never claim no loss without measured counters. |
| Stream backlog | Short retention, bounded streams, one consumer per stage | Multiple consumers within group, monitor PEL/reclaims | Backpressure becomes a recorded experiment condition. |
| Inference | One baseline model in-process; autoencoder opt-in | Batch/parallel scoring only after comparable latency tests | Keep model interface and artifact metadata stable. |
| SQLite | Local WAL ledger with bounded records and export | Separate analytic replica/export, not a shared packet database | Capture path never waits on dashboard queries. |
| Actuation | One testbed gateway/namespace, project-owned nft/tc state | Multiple gateways only with a new coordination design | No distributed enforcement claim in this milestone. |

## Source Notes

All sources below were retrieved through the research seam and classified **MEDIUM** confidence by the configured provider classifier after cross-checking. They substantiate platform behavior, not the project's research outcome.

- [Scapy usage / AsyncSniffer](https://scapy.readthedocs.io/en/stable/usage.html) — documents non-storing asynchronous filtered capture.
- [Redis Streams](https://redis.io/docs/latest/develop/data-types/streams/) and [Redis streaming guidance](https://redis.io/docs/latest/develop/use-cases/streaming/) — consumer groups, acknowledgements, pending entries, replay, `XAUTOCLAIM`, and bounded retention.
- [Docker Compose services](https://docs.docker.com/reference/compose-file/services/) and [Deploy specification](https://docs.docker.com/reference/compose-file/deploy/) — health-gated dependencies and service resource constraints.
- [nftables ruleset operations](https://wiki.nftables.org/wiki-nftables/index.php/Operations_at_ruleset_level) and [nftables scripting](https://wiki.nftables.org/wiki-nftables/index.php/Scripting) — atomic ruleset file loading and the risk of imperative scripts.
- [Linux `tc` manual](https://man7.org/linux/man-pages/man8/tc.8.html) — shaping/policing semantics and qdisc/class/filter ownership.
- [Cowrie documentation](https://cowrie.readthedocs.io/_/downloads/en/latest/pdf/) — JSON event logs and output-plugin model.
- [IoT honeypot survey](https://arxiv.org/abs/2108.02287) and [edge IoT IDS review](https://arxiv.org/abs/2012.01174) — support the broader pattern of complementary edge detection and deception, but not a validated HomeNet-AiSS result.

## Phase-Specific Research Flags

| Phase topic | Why deeper research is needed |
|---|---|
| Feature/schema lock and dataset mapping | Public datasets, live traffic, and Scapy-derived flow features are not interchangeable; define mappings and leakage controls before model selection. |
| nftables/tc actuator | Interface topology, existing host rules, DNS/DHCP safety, connection tracking, and rollback behavior must be tested on the actual Jetson/testbed. |
| REDIRECT to Cowrie | Protocol coverage, routing/NAT, client behavior, exposure, and isolation require a dedicated safety review. |
| Consensus-aware policy | Agreement is not calibrated confidence. Thresholds, reliability weighting, baselines, and ablations need a pre-registered experimental protocol. |
| Optional autoencoder | ARM/JetPack compatibility, CPU/GPU memory, determinism, and a fair baseline comparison remain unverified. |
