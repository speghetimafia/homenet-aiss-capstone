# Safety And Validity Contract

artifact_status: NON-FINAL
contract_status: proposed_frozen_frozen_frozen
engineering_acceptance_status: pending
research_gate_status: pending
hypothesis_outcome: not_evaluated
decision_evidence.research_gate: []
decision_evidence.hypothesis: []

This Plan 00-05 contract defines passive observation paths, isolated-testbed safety boundaries, safe action semantics, terminology controls, and the RQ3 adaptation barrier. It does not execute network actions, configure network devices, run captures, launch attacks, start deception services, train detectors, update thresholds, update policies, or perform adaptation.

## Safety Tracer

Tracer ID: `SAFETY-TRACE-PASSIVE-BRIDGE-RQ3-001`

Path:

```text
isolated testbed
-> passive traffic observation
-> hypothetical policy action vocabulary
-> safety controls
-> confirmed-malicious evidence provenance
-> held-out/adaptation barrier
-> pending safety/RQ3 gate
```

The tracer proves only that the contract can describe the boundary. It does not create experiment evidence or approve later active response.

## Passive Capture Topology

Topology ID: `TOP-PASSIVE-BRIDGE-001`

Preferred scientific path: Linux gateway/bridge passive capture.

| Field | Tracer value |
|---|---|
| Observed network segment | Isolated home-IoT testbed segment behind an approved Linux gateway/bridge. |
| Trusted components | Experiment controller, evidence capture host, frozen configs, approved gateway/bridge, evidence store. |
| Untrusted/attack components | Controlled attacker node, replay source, intentionally malicious test traffic inside the isolated testbed. |
| Capture point | Passive observation on the gateway/bridge path, before any later enforcement mechanism. |
| Traffic direction | Bidirectional IoT-device-to-gateway and gateway-to-testbed service traffic where approved. |
| Data path | Test device traffic crosses the Linux bridge/gateway and is observed passively for later flow/session records. |
| Management path | Separate management host/controller path for setup, approval records, and evidence custody. |
| Isolation boundary | The isolated testbed boundary prevents uncontrolled propagation to public networks or third-party systems. |
| Evidence path | Passive observation -> raw capture/flow evidence reference -> evidence ledger -> derived protocol only after later approved experiments. |
| Safety authority | Human safety reviewer and Phase 0 gate authority recorded in `RQ3-SAFETY-GATE-00`. |

Managed-switch SPAN/mirror capture remains an allowed preferred passive alternative. ARP spoofing is not the default capture design; any ARP-spoofing exception requires separate rationale, validity-impact record, and approval before use.

## Approved Topology Classes

| Topology ID | Capture point | Observable traffic | Expected blind spots | Validity caveats | Operational prerequisites | Evidence provenance | Timing/ordering impact |
|---|---|---|---|---|---|---|---|
| `TOP-PASSIVE-BRIDGE-001` | Passive capture on approved Linux gateway/bridge interface. | Traffic traversing the bridge/gateway between test devices, attacker/replay node, and approved testbed services. | Traffic that never crosses the bridge, management-plane traffic excluded by design, encrypted payload content, device-internal activity. | Bridge placement may affect forwarding path and must be recorded; do not claim zero observational impact unless measured. | Approved isolated testbed, bridge/gateway ownership, management access path, capture authorization, time/provenance logging. | Experiment/run ID, capture point ID, interface role, timestamp source, config hash, evidence hash/manifest. | Packet timing/order may differ from a switch mirror or direct host capture; record clock and capture-tool provenance later. |
| `TOP-SPAN-MIRROR-001` | Passive capture on approved managed-switch SPAN/mirror destination port. | Mirrored traffic from configured source port/VLAN/segment inside the isolated testbed. | Dropped mirror packets under load, traffic outside mirrored sources, switch control-plane behavior, encrypted payload content. | Mirror configuration can omit traffic or overload the destination; do not assume completeness without monitoring evidence. | Managed switch ownership, approved mirror config, destination capture host, isolation proof, mirror config evidence. | Experiment/run ID, switch config reference, source/destination port roles, timestamp source, evidence hash/manifest. | Mirroring may change timestamping and can drop packets under load; record mirror limitations and loss counters where possible. |

Any other capture topology is non-default and requires a separate approval record.

## Isolated-Testbed Boundary

Boundary ID: `BOUNDARY-ISOLATED-TESTBED-001`

Exact IP ranges, VLAN IDs, switch ports, bridge names, and interface names remain unresolved until the implementation/testbed approval gate. Required boundary fields:

- in-scope interfaces, subnets, segments, and physical ports;
- management plane for controller access, evidence custody, and emergency disable;
- observation/data plane carrying IoT/replay/service traffic;
- attacker/replay plane confined to approved sources;
- optional deception plane confined to approved destinations;
- permitted egress for package updates, time sync, or evidence export only when approved;
- prohibited egress to public targets, third-party systems, or uncontrolled scanning destinations;
- DNS/NTP/update requirements or explicit offline alternatives;
- evidence export path with hashes/manifests and no raw artifact leakage into Git;
- emergency disable path independent of the action under test where feasible.

Approval authority: human safety reviewer plus final Phase 0 gate authority. Automated policy logic cannot expand the boundary.

## Threat Model

### Assets

- target IoT devices or replay-equivalent device roles;
- gateway / Linux bridge;
- Jetson Nano / analysis node where applicable;
- management/controller host;
- data/evidence store;
- switch, AP, or router where applicable;
- model/config store;
- deception endpoint as a conditional future component only.

### Attacker Capability

- controlled replay or controlled attack traffic within the isolated testbed;
- bounded traffic generation under experiment-controller authority;
- replaying known attack traces;
- generating approved attack traffic inside the isolated testbed;
- interacting with an approved deception endpoint if that component is approved later;
- attempting communication with approved test devices/services;
- no uncontrolled external propagation.

### Trusted Components

- experiment controller;
- approved capture component;
- evidence capture process, evidence logging, and evidence store;
- frozen configs and contracts;
- management interface;
- approved Linux gateway/bridge or approved passive SPAN/mirror equivalent;
- time/provenance capture.

### Untrusted Or Adversarial Components

- controlled attacker node;
- replay source;
- intentionally malicious test traffic inside the isolated testbed;
- deception-interacting client/session where applicable;
- compromised test device only if explicitly part of a later controlled experiment.

### Prohibited Testing

- uncontrolled public-Internet testing;
- self-spreading malware;
- attacks against third-party systems;
- bypass of isolation controls;
- autonomous propagation;
- uncontrolled credential harvesting;
- destructive actions beyond approved testbed scope;
- live network-control implementation before its later safety gate.

## Permitted And Prohibited Testing

### Permitted Without Active Enforcement

- passive observation;
- replay in isolated testbed under approved controller;
- offline feature extraction;
- offline detector/policy evaluation;
- evidence logging;
- contract/schema validation.

### Conditionally Permitted After Later Approval

- `RATE_LIMIT`;
- `BLOCK_CONTAIN`;
- `REDIRECT`;
- active scanning;
- deception service exposure inside the isolated testbed;
- controlled attack generation;
- policy-triggered network changes.

Conditional permission requires an approved experiment/run ID, target ownership, scope, safety controls, evidence plan, and rollback/verification plan.

### Prohibited

- third-party or public target attacks;
- uncontrolled Internet attack traffic;
- self-propagation;
- destructive device bricking;
- unbounded credential collection;
- safety-control bypass;
- silent expansion beyond approved topology;
- persistence outside the isolated segment;
- lateral movement outside the isolated segment.

## Active-Capture Exception Process

ARP spoofing, MITM-style interception, and active scanning are non-default methods. They are not allowed for convenience.

Any future exception must record:

- explicit scientific reason;
- why passive gateway/bridge or SPAN/mirror capture cannot answer the question;
- safety approval;
- topology containment proof;
- validity impact;
- potential timing or traffic perturbation;
- rollback plan;
- evidence annotation;
- separate experiment designation.

The exception must not alter final-test, held-out, or adaptation-selection boundaries without a documented methodology-change record.

## Action Semantics

This contract defines policy-action vocabulary only. It does not implement enforcement.

| Action | Policy meaning | Traffic modified? | Intended scope | Reversibility | Non-binding later examples | Required verification | Rollback/logging |
|---|---|---|---|---|---|---|---|
| `MONITOR` | Observe, log, alert, and record the decision only. It is not containment. | No enforcement. | Event, flow, device, or session evidence. | Reversible by closing/marking the alert; raw evidence remains preserved. | Log/event record, analyst queue, dashboard flag. | Evidence record exists with timestamp, policy ID, and reason. | Audit log required; no network rollback because no traffic change occurs. |
| `RATE_LIMIT` | Constrain traffic service while traffic remains permitted; not equivalent to blocking. | Yes, after later approval. | Specific device/session/flow/service scope. | Must be reversible through TTL/expiry or rollback. | Traffic shaping or policing under an approved mechanism. | Measured permitted traffic rate changes as expected for the declared scope. | Action ID, target, rate parameter owner, duration/TTL, verification status, rollback status. |
| `BLOCK_CONTAIN` | Deny or contain traffic between specified endpoints/scopes. | Yes, after later approval. | Explicit source/destination/service/action scope. | Must be reversible through TTL/expiry or rollback where feasible. | Firewall/filtering under an approved mechanism. | Declared traffic scope is denied while management path remains safe. | Action ID, target, policy reason, experiment ID, rollback mechanism ref, post-rollback verification. |
| `REDIRECT` | Intentionally steer selected traffic to an approved isolated destination, potentially a deception endpoint. | Yes, after later approval. | Explicit source/destination/service/action scope and approved destination. | Must be reversible through TTL/expiry or rollback where feasible. | Route/NAT/proxy steering to an approved isolated destination. | Traffic reaches approved destination and not unintended endpoints. | Destination ownership validation, action ID, TTL where applicable, audit log, rollback verification. |

`BLOCK_CONTAIN` must not be called VLAN isolation or VLAN quarantine unless actual VLAN reassignment/quarantine is implemented and validated. A firewall deny or DROP rule is BLOCK/CONTAIN terminology, not VLAN isolation.

## Action And Enforcement Separation

Policy action and enforcement implementation are separate layers.

Task 1 defines action semantics only. It adds no `iptables`, `nftables`, `tc`, DNAT, bridge, VLAN, route, or capture commands.

Later enforcement implementation must define:

- ownership and target validation;
- TTL or expiry where appropriate;
- verification probe;
- rollback;
- audit trail;
- human approval boundary.

## Ownership And Target Validation

Before any future active action:

- target device/session must be inside the approved testbed;
- source and destination ownership must be known;
- action scope must be explicit;
- management interfaces must be excluded unless intentionally approved;
- action must not escape the testbed;
- policy request must be attributable to an experiment/run ID;
- wildcard or unbounded enforcement requires explicit rationale and safety review.

## TTL Expiry Rollback And Verification

Every future transient action where appropriate must record:

- action ID;
- creation timestamp;
- expiry/TTL;
- target;
- policy reason;
- experiment ID;
- verification status;
- rollback command/mechanism reference;
- rollback status.

If an action type cannot safely auto-expire, explicit rollback verification is required before the experiment can be treated as publication-grade evidence.

Enforcement success and policy decision are separate evidence records. Do not claim successful containment merely because an implementation command returns exit code 0.

## Rollback And Fail-Safe Obligations

Active enforcement tests require a safe recovery path before execution:

- management access path;
- emergency disable path;
- action-state inventory;
- pre-test state capture;
- rollback procedure;
- post-rollback verification;
- timeout/TTL where feasible.

Task 2 defines obligations only. It does not implement rollback or enforcement commands.

## Safety Stop Conditions

Later active testing must stop if:

- traffic escapes the approved segment;
- management connectivity is unintentionally lost;
- third-party destination is observed;
- action scope exceeds the approved target;
- rollback fails;
- unexpected device instability occurs;
- evidence/provenance capture fails;
- isolation boundary cannot be verified.

No numerical thresholds are selected here.

## Data Zones

| Zone ID | Meaning | Entry rule | Exit/use rule |
|---|---|---|---|
| `TRUSTED_BENIGN_NORMALITY` | Approved benign evidence for normality learning. | Only sources approved as trusted benign under the split/label contract. | May fit benign-normality components only within approved training scope. |
| `CONFIRMED_MALICIOUS_OR_ADVERSARIAL` | Controlled malicious or adversarial evidence with deterministic/auditable provenance. | Requires confirmation criteria, provenance record, isolated boundary, and no label conflict. | May reach candidate adaptation barrier only; it must not enter trusted-benign normality learning without a separate approved exception experiment. |
| `HELD_OUT_EVALUATION` | Held-out family, variant, final-test scenario, final-test device, or equivalent protected evaluation evidence. | Assigned through the split/leakage contract. | Evaluation only after freeze; must not influence selection or adaptation. |
| `UNKNOWN_OR_AMBIGUOUS` | Evidence whose label, source, or provenance is not sufficient. | Any unresolved, conflicting, or ambiguous item. | Must not be treated as trusted benign or confirmed malicious until adjudicated. |

Operational rule: `TRUSTED_BENIGN_NORMALITY` may be used for benign-normality fitting according to approved split rules. `CONFIRMED_MALICIOUS_OR_ADVERSARIAL` may be used only by separately contracted malicious-classifier, attack-memory, policy-adaptation, or other approved adversarial adaptation mechanisms if RQ3 survives later. It must not be merged into IF/AE benign-normality learning by default.

## Exception Experiment Path

Malicious or adversarial evidence must not intentionally enter normality learning unless a separately approved D-33 exception experiment exists.

The exception path must include:

- explicit hypothesis/rationale;
- separate experiment ID;
- safety/scientific approval;
- contamination analysis;
- isolated baseline copy;
- no overwrite of canonical benign model;
- held-out evaluation separation;
- rollback/rejection criteria.

No exception experiment is approved by Task 2.

## Confirmed-Malicious Provenance Tracer

Tracer evidence ID: `MAL-EVID-CTRL-REPLAY-001`

Source route: controlled attack replay inside the isolated testbed.

| Field | Tracer value |
|---|---|
| Source experiment/controller | Future publication-grade experiment controller ID; unresolved until evidence-ledger run exists. |
| Capture/session ID | Future `session_id`; not created by Task 1. |
| Source device | Controlled attacker/replay node inside isolated testbed. |
| Target device | Test device or test service role inside isolated testbed; exact target unresolved. |
| Attack family | Known only if the controller label and mapping contract provide it. |
| Attack variant | Known only if the controller label and held-out mapping provide it. |
| Timestamp window | Future start/end timestamp from evidence ledger. |
| Ground-truth authority | Controlled replay scenario label plus experiment-controller record. |
| Evidence hash/ref | Future raw evidence hash/ref; not created by Task 1. |
| Isolation boundary | `TOP-PASSIVE-BRIDGE-001`. |
| Confirmation method | Controlled attack/replay + known experiment label + provenance record + isolated testbed + no label conflict. |
| Reviewer/approval ref | `RQ3-SAFETY-GATE-00`; pending. |
| Ambiguity flag | `false` only when all fields above are verified; otherwise unresolved. |

Detector output alone is not sufficient confirmed-malicious evidence. A high anomaly score must not become confirmed malicious without the deterministic provenance route above or another approved confirmation rule.

## Held-Out And Adaptation Barrier

Barrier ID: `ADAPT-BARRIER-RQ3-001`

The tracer stops here:

```text
confirmed malicious evidence
-> provenance validated
-> eligible_for_candidate_adaptation = maybe/proposed
-> held-out leakage check
-> STOP
```

The candidate evidence item must not be admitted if it would contaminate:

- held-out attack family;
- held-out attack variant;
- final-test scenario;
- final-test device;
- validation-only selection boundary;
- comparison baseline.

Held-out reference: `UR-SPLIT-IOT23-RQ3-HOLDOUT-001` and `LEAK-IOT23-ADAPTATION` remain unresolved in `SPLIT-IOT23-V2-PROPOSED-001`.

Task 1 does not update Isolation Forest, Autoencoder, thresholds, policy parameters, attack memory, supervised classifiers, production state, or any adaptation component.

## RQ3 Scientific Boundary

RQ3 status: provisional.

Adaptation contract status: inactive_or_pending.

Proposed disposition: unresolved.

Broad novelty is not claimed for IoT honeypots, adaptive honeypots, deception orchestration, continual IDS, honeypot data used for ML, or deception plus containment. The only remaining possible RQ3 residue is a bounded safety/evaluation question around confirmed malicious or deception-derived evidence, a separate adaptation component, leakage-safe held-out evaluation, and benign-safety checks. Task 1 does not decide whether RQ3 survives or is deferred.

## Deception Evidence Interface

Interface ID: `DECEPTION_EVIDENCE_PROVIDER_INTERFACE`

Deception is a replaceable evidence-producing interface. Cowrie may later be one implementation, but Cowrie is not locked as the scientific mechanism.

Minimum future interface fields:

- session ID;
- source identity;
- observed commands/events;
- ground-truth authority;
- timestamps;
- evidence hash;
- provenance;
- isolation boundary;
- feature-extraction version where evidence becomes features.

Future deception safety obligations:

- isolated listener/service;
- no Internet exposure unless separately approved;
- synthetic/test credentials only;
- controlled retention;
- session provenance;
- no propagation;
- no use of captured credentials outside the experiment;
- replaceable deception provider interface.

Cowrie, a lightweight HTTP emulator, or another provider may later implement the interface. No provider is mandatory here.

## Evidence And Data Handling

Evidence handling rules:

- packet/flow evidence requires metadata, provenance, and artifact hash/manifest;
- attack logs require source/controller/session provenance;
- honeypot/deception events require session provenance and retention rules if used later;
- synthetic credentials must not be reused outside experiments;
- potentially sensitive device traffic requires restricted storage where needed;
- large PCAPs and raw datasets are referenced by hash/manifest rather than committed to Git;
- secrets, credentials, tokens, and private keys must not be committed to Git;
- redaction is allowed only when it does not destroy required reproducibility or when the original-to-sanitized provenance is preserved.

Do not silently modify raw publication evidence. If redaction is needed, preserve provenance from original to sanitized derivative where policy allows.

## Approval Authority

Approval statuses are separate:

- engineering readiness: artifact or implementation acceptance checks;
- safety approval: human safety authority for topology, capture, and active action risk;
- research methodology approval: scientific reviewer/Plan 00-06 authority for Phase 0 gates and RQ3 disposition.

Automated policy cannot grant unrestricted approval authority for active network actions. Future runtime human authorization requirements must be recorded per experiment/action class.

## Terminology Boundaries

Detector agreement must be described as detector consensus, model agreement, or reliability proxy. It must not be called calibrated confidence, probability of correctness, or calibrated certainty without experimental calibration evidence.

Network actions may use MONITOR, RATE_LIMIT, BLOCK, CONTAIN, BLOCK_CONTAIN, and REDIRECT. BLOCK_CONTAIN must not be called VLAN isolation or VLAN quarantine unless VLAN reassignment/quarantine is implemented and validated.

Vendor/manufacturer/OUI context may be described as a vendor prior, OUI-derived vendor context, or heuristic manufacturer-risk context. It is not exact device-specific CVE/CVSS attribution unless exact device/software identity and authoritative vulnerability mapping are known.

## Evidence Links

- `research/safety/terminology-glossary.json`
- `research/adaptation/adaptation-contract.json`
- `research/adaptation/rq3-disposition.json`
- `research/gates/safety-rq3-readiness.json`
- `research/contracts/split-leakage-contract.json`
- `research/contracts/model-threshold-policy-contract.json`
- `research/evaluation/ablation-matrix.json`

## Gate References

- `RQ3-SAFETY-GATE-00`
- `SAFETY-GATE-00`
- `RQ3-GATE-00`
- `EXP-GATE-00`
- `EVAL-GATE-00`
