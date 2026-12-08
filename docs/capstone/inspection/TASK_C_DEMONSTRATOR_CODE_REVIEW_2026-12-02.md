# Task C — Integrated demonstrator code review (2026-12-02)

Original branch: feat/task-c-demonstrator; commits 165840e457c85a2c5556b12f5eff3a416337713a and 895078097e2ce2de38df33f9904eea997aab4e2d.
Integration: PR #3 merged into main at b2f14899cc179cac9cac1caf01dc5d7d8e1744c2. Exactly nine changed files (source, UI, tests, operator runbook).
Verification: 123 tests passed and Chromium UI/mobile smoke with ROOTLESS FAKE capture, as reported by Codex. The assistant inspected GitHub sources and diff; did NOT rerun tests on the operator laptop.

## Accepted implementation boundary

- Bounded read-only B5 JSONL loader, configured by operator environment, not HTTP request. It validates single session and packet/device schema, file ownership/mode, limits 4 MiB and shows up to 50 packet/device entries.
- New FastAPI read-only GET /v1/lab/observation and browser textContent-only packet/device display (avoids injecting untrusted HTML).
- ACTIVE means log recently changed, NOT proof a collector is alive; B5 timestamp basis is processing time. Fresh actual live lab capture-to-browser evidence is still PENDING.
- Existing offline frozen IF/AE fixture inference and SIMULATED_OFFLINE policy/stages persist unmodified; no unsupported connection from B5 to the frozen models.
- The nft_lab.py component provides receiver-namespace read-only preflight and a durable fsync-ed action PLAN journal. Apply, rollback and recover explicitly fail. No real kernel rule, independent watchdog, expiry or rollback has been implemented.
- No privileged/network commands, host changes or manuscript changes in these commits.

## Acceptance states

- TASK_C_OBSERVER_UI_IMPLEMENTATION_MERGED: YES.
- LIVE_LAB_UI_OPERATOR_ACCEPTANCE: PENDING new real same-run B5 capture, API/browser, SESSION_STOP and raw evidence/hash verification.
- S8_REAL_KERNEL_ENFORCEMENT: NOT IMPLEMENTED.
- S7_CANONICAL_NBAIOT_LIVE_INFERENCE: NO-GO, original 115-feature packet-oracle incompatibility unresolved.
- LAB_LIVE_ML_EXPERIMENTAL: PROPOSED SEPARATE DEMO LANE, not yet built or trained.

## Priority

1. Same-run new owned namespace B5 capture -> live JSONL -> browser visible real packets, with screenshots/evidence. Operator must independently recheck exact lab namespace/interface and separate capture authorization.
2. Develop a new, explicitly non-canonical LAB_LIVE_ML_EXPERIMENTAL path: frozen, versioned streaming window contract; packet event-time and length fidelity; trusted-benign only train/validation in isolated lab; blind held-out burst evaluation; no final-test tuning and no fabricated scores or second-detector agreement. Keep detector in shadow mode (no firewall).
3. Separately implement real S8-1 receiver-only INPUT rule with kernel timeout set element, owned rule, verified namespace identity, crash-surviving emergency removal and bounded R3 operator test. A set timeout feature does not itself establish fail-open behavior on the user's actual kernel.
4. Only after real live model decision and S8-1 independent safety acceptance may an autonomous lab actuation experiment be considered. Report whether the controlled traffic event is actually detected; do not force anomalies.

Independent technical references: https://wiki.nftables.org/wiki-nftables/index.php/Element_timeouts and https://man7.org/linux/man-pages/man1/nsenter.1.html
