# HomeNet-AiSS — End-product demonstrator contract (2026-12-02)

**Objective:** Deliver one coherent, demonstrably operating Linux-x86 product by the Dec 5 panel, pursuing an engineering rehearsal today. This contract reframes narrow S8-1 backend implementation as a **usable operator-facing demonstrator** with independent real packet visibility, real offline ML inference, and, if separately authorized and independently verified, real lab-only containment. It is not a scientific shortcut for 115-feature live model inference.

**Status:** PRODUCT INTEGRATION IMPLEMENTATION PENDING — acceptance must be based on operator evidence, not a proposed diagram or rootless tests alone.
**Evidence baseline:** S1–S4 bounded accepted, S5/S6-0 canonical 2018 N-BaIoT feature semantic equivalence no-go, S8-0 fake backend merged in PR #2; no actual lab kernel enforcement yet.

## Existing repository interfaces (inspected)

- Current loopback FastAPI at `src/homenet_aiss/service/api.py` exposes `/health`, frozen 115-feature offline decisions, persisted stages, policy simulation and an HTML console served from `src/homenet_aiss/service/static/index.html`, `app.js` and `app.css`. API application declares `OFFLINE_DEMO` and `SIMULATED_OFFLINE` intentionally; **do not change these existing semantics**.
- `src/homenet_aiss/service/decision_service.py` evaluates actual frozen models on schema-validated CSV/demo fixture data, persists a simulated action receipt and stages. Scores are real for those **offline inputs**, not network packet predictions.
- `src/homenet_aiss/ingestion/cli.py` and `sniffer.py` support bounded real Scapy capture on specified interface and BPF and log `PACKET_OBSERVED`, `DEVICE_OBSERVED`, `SESSION_START` and repaired `SESSION_STOP` JSONL events; S3-B2 validated complete stop lifecycle on `hn-aiss-observer/ha-o0`.
- S4 `pcap_replay.py` deterministically reproduces metadata only from immutable original PCAP (12 packets) with explicit `NOT_IMPLEMENTED` feature extraction / `NOT_PERFORMED` model inference.
- `src/homenet_aiss/executor/network_actions.py` is **fake-only** and prevents real driver injection. Do not mutate or weaken it; real kernel action belongs in separate namespace-only backend with independent safety review.

## End-product view

One loopback web console with **three explicitly separate operational lanes**. In every card, show *source, mode, timestamp, run ID and acceptance boundary*:

1. **Live Lab Observer:** read-only display of real B5 events and device identities from an explicitly configured safe **owned-lab JSONL path**. Show time, source/destination, protocol, packet counters, collector state `ACTIVE/STOPPED/STALE/ERROR`; update on polling without allowing arbitrary file traversal. The existing B5 collector remains a separate, bounded operator-started process in the observer namespace. This lane performs **no inference**.
2. **Frozen Offline Detector + Policy:** preserve existing actual IF/AE frozen-model scoring, frozen thresholds, consensus and P0/P1/P2, six correlated SQLite stages and **SIMULATED_OFFLINE** receipts. Input remains approved 115-feature fixture/CSV, not B5 packets. Explicit source badge `OFFLINE_N_BAIOT_FIXTURE`.
3. **Lab Containment and Recovery:** read-only presentation of privileged executor's durable action ledger (if implemented/accepted), exact receiver namespace + allowed rule, operator action ID, `PROPOSED/EXECUTED/VERIFIED/ROLLED_BACK/FAILED` and expiry. Start **manual exact-scope** kernel action from a separate operator CLI under explicit approved gate, not from arbitrary HTTP post; never infer ML-triggered enforcement. Display independently verified `PING_BEFORE_OK`, `PING_DURING_BLOCKED`, `PING_AFTER_RESTORED` results and rollback status with source-provenance labels. Until S8-1 real validation passes, UI must show `NOT_AVAILABLE`, not FAKE as real.

An operator may use browser + a separate safe lab-control terminal to demonstrate real state transitions. Do not turn the browser's localhost API into an unrestricted privileged firewall executor. If an explicit browser control is desired later, it requires its own auth/CSRF/least-privilege safety review and a fixed action scope; this release does not require it.

```text
OWNED SENDER -----> RECEIVER                  APPROVED 115-FEATURE FIXTURE
       |                 ^                                   |
       v                 |                                   v
  Observer ha-o0 ---- B5 JSONL ----> [LIVE OBSERVER]      [IF + AE] -> policy -> SQLite
                            |              |                  |
                            +---- read-only FastAPI CONSOLE --+
                                           |
                        [LAB-ONLY ACTION STATUS / PROOF]
                                           ^
                                durable S8 journal
                                           ^
                            operator CLI, exact-scope gate
                                           |
                        ns fd + receiver INPUT nft rule
                         + independent TTL/rollback
```

**Non-negotiable architecture boundary:** No arrow `B5 packets -> frozen 115-feature IF/AE` until S6 canonical independent packet-vector oracle, event-time mapping and approved device binding pass. Manual lab containment does not prove autonomous detection. A firewall DROP is **block/contain**, not VLAN quarantine.

## Delivery slices and acceptance

### P1 — Real Lab Observability integrated in existing console (can implement without R3)
- Inspect existing static JS and API structure and use a minimal additive read-only endpoint for a fixed, operator-controlled JSONL source in approved home evidence root. Validate path ownership, resolution and size/rotation limits, parse defensively, never let HTTP user select paths. Handle missing/stale/malformed files. No API paths from JS to start capture or run network tools.
- Preserve all existing routes, offline fixture schema, action simulator, model and research artifacts; tests must prove data lane separation and old API behavior.
- Acceptance: fresh bounded observer-side B5 capture produces real UI packet counters and device views, with one final SESSION_STOP; no model scores attached to capture records. Operator captures a screenshot and source log/hash.

### P2 — Real S8-1 kernel backend + crash-safe rollback (separate safety gate)
- Implement distinct, disabled-by-default exact namespace `hn-aiss-receiver` only kernel backend with pinned fd/inode, bounded input, owned nft rule **receiver INPUT, source 10.250.42.10 → destination 10.250.42.20, IPv4 ICMP echo-request only**; no host-level rules, no NAT/forward chains, no general UDP/TCP blocking.
- Pre-persist fsynced owner/action intent and expiry with interprocess lock. Worker must survive controller failure and verify identity, owned rule, expiry and removal. Prefer *actual* kernel-time-bounded block behavior (e.g. native timeout set element where supported and tested) as independent protective layer. For a crash, fail-open after TTL must be independently demonstrated on the owned lab; an inert, expired rule object must be cleaned by recovery.
- Operator CLI must expose `preflight`, `plan`, `inspect`, `apply`, `rollback`, `recover`; `apply` always fails closed until a separately approved exact action-specific R3 authorization is supplied. Use argv lists and least privilege; no shell interpolation or arbitrary command injection.
- Rootless injected-backend tests must cover namespace identity/TOCTOU, missing watchdog, journal loss, crash-after-apply, partial rollback, expiry, foreign ownership, restoration, malformed targets, no host fallback. **No privileged commands during development/tests**.
- **Separate S8-1 operator review required** before actual kernel application. Preflight verifies lab inodes/interfaces/FIB and host baseline, worker ready, exact rule and manual emergency teardown. One unique run includes independent 3/3 benign ping reachability BEFORE, expected echo-request failure DURING, restored 3/3 AFTER, owned object absent, host unchanged. Record receipts and raw/hashes. Failure means no S8-1 acceptance. Never run against the host netns.

### P3 — One-command/orchestrated product rehearsal + final UI
- Provide an operator runbook to start the independent bounded B5 capture and existing loopback panel in separate processes, not by auto-raising privileges inside FastAPI. Use fresh disposable SQLite DB and new evidence directory; prevent overwrites, check exact local Git SHA/artifact hashes and preflight.
- Demo order: (a) real 6 owned pings and B5 packet rows; (b) real frozen IF/AE on **offline fixture**, show policy/receipt; (c) only if S8-1 passes, show **manually triggered** real receiver-block and rollback with observed before/after reachability. Dashboard displays distinct sources/statuses.
- Rootless API/static UI tests and one operator laptop smoke test must pass; record measured CPU/RAM/latency separately from ping RTT, clean Ctrl+C shutdown and restart. Save 1–2 screenshots/video and evidence hashes.

## Acceptance gates

| Capability | Product-ready acceptance evidence |
|---|---|
| Real observer | B5 capture log, 12 packet observations and complete lifecycle, verified in console from **same actual run** |
| Actual IF/AE | Frozen artifact hashes, real inference scores on approved offline fixture, SQLite events and simulated receipt |
| Real lab containment | Privileged S8-1 driver independently audited, rule-specific R3 authorization, receiver INPUT applied/observed/removed, recovery and host safety verified |
| Single console | Loopback UI displays separate source-labeled states from above; no false live ML bridge |
| **Fully autonomous live IDS** | **NOT ACCEPTED** until S6/S7 canonical feature oracle + device-model binding and integrated experiment pass |

## Sprint instructions

Use **small separately reviewable Codex increments**, not a speculative entire-platform rewrite. Suggested order: P1 additive live-observer web console + tests; P2 S8-1 code + rootless tests + safety review + separately authorized bounded live test; P3 integration and presentation lock. These may be carried sequentially in the same clean worktree but source/code PRs must remain auditable. If a safety gate is blocked, skip *execution* of that feature, keep an explicit unavailable UI status and continue P1/P3.

**Prohibited:** change frozen 115 schema, detector artifacts/thresholds, final research results; fake live vectors; install unapproved host firewall; hide `S6_0 NO-GO`; alter 16 dirty manuscript files; conflate original feature extraction with completed 5-tuple flows. Negative results and disabled controls are legitimate observed boundaries.
