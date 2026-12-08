# HomeNet-AiSS — Hands-on gated validation protocol

**Effective:** 2026-12-01
**Scope:** S1–S9 laptop-only controlled-testbed work, plus any follow-up host/network inspections.
**Status:** ACTIVE COLLABORATION CONTRACT
**Controlling roadmap:** [LAPTOP_ONLY_CONTROLLED_TESTBED_ROADMAP.md](LAPTOP_ONLY_CONTROLLED_TESTBED_ROADMAP.md)
**Most recent initial observation:** [S1 host inspection log](inspection/S1_HOST_INSPECTION_2026-12-01.md)
**Research boundaries:** Existing frozen experiment contracts and research-gate documents supersede implementation convenience.

## Roles

- **Operator (project owner):** runs the specific commands on the Linux laptop, captures exact outputs/error messages, authorizes disruptive/privileged changes, and can stop at any moment.
- **Reviewing assistant:** explains the system mental model and exact purpose of each command, evaluates pasted results, distinguishes facts from hypotheses, decides whether a gate passes, and issues only the next justified inspection. Does not infer host facts from repository files or claim local execution.
- **Codex:** used for bounded repository changes only when a verified inspection identifies a concrete implementation need. Before any task, inspect existing code/architecture and define objective, files, acceptance criteria, regression risks and tests; Codex does not operate or approve the physical lab by default.

## Mandatory loop — one bounded inspection at a time

1. **Re-establish state.** Read `.planning/STATE.md`, the active laptop-only roadmap, this protocol and the latest inspection log. Identify active step, last accepted gate, known limitations, and outstanding research or safety approvals.
2. **Define one inspection goal.** State Facts/Observed, Evidence, Hypotheses, Assumptions and Unknowns. Identify what a single command block can actually discriminate; no broad random debugging.
3. **Explain before executing.** For each meaningful command or grouped check: why it is needed, expected healthy output, what alternative outputs imply, privileges/network side effects, whether reversal is necessary, and the gate it affects.
4. **Issue a small copy/paste terminal block.** Prefer read-only and non-root checks first; use fixed paths and clear headings, avoid destructive shell one-liners, and do not hide exit errors. Never ask for credentials, tokens, private keys or unnecessary personal network identifiers.
5. **Operator runs and pastes results.** Preserve command stderr/exit codes where possible. If a command fails, stop interpreting later dependent steps as successful. Redact public or personal IPs, MACs, gateway identifiers and secrets before sharing outside the private chat.
6. **Analyze observed versus expected.** Check each output against the hypotheses. Explicitly label validated, falsified and still-unknown claims. An empty output, a missing tool, or a partial paste is not proof of success.
7. **Gate decision.** Mark PASS, FAIL, BLOCKED or PARTIAL with concrete evidence and a stated next experiment. No automatic promotion to the next roadmap step. Operator and assistant review implications before a privileged or disruptive experiment.
8. **Evidence preservation.** Store sanitized status and commands in the repo; raw logs/PCAPs and host-sensitive details stay in an approved local evidence directory outside Git. For publication-grade experiments follow their locked IDs, commits, configs, dataset hashes, seed, environment and raw-output retention. Do not overwrite past failures or scientific artifacts.
9. **Repeat.** Issue the next minimal command block only after reviewing returned evidence. When code changes are necessary, give Codex one narrowly scoped authorized task; independently inspect its commit and tests before resuming the laptop verification.

## Permission tiers

| Tier | Example | Allowed next action |
|---|---|---|
| **R0: non-mutating inspection** | `uname`, `git status`, `ip route`, `ip rule`, `sysctl -n` on network state | Give a read-only block; interpret pasted output |
| **R1: local benign execution** | Accepted offline preflight, isolated demo with a disposable SQLite DB | Explain input/output changes and check artifact paths before running |
| **R2: privileged testbed changes** | `sudo ip netns add`, veth/bridge changes, capture permissions, namespace traffic generation | Requires explicit operator authorization, scoped interface names, pre-state snapshot, independently checked physical isolation, rollback and emergency cleanup; no changes by default |
| **R3: scientific/actuation gate** | B6-B2 full 115-feature live adapter, synthetic OOD sample generation/scoring, applying firewall/rate-limit rules | Needs the distinct documented research or safety review and authorization; an R2 lab approval is insufficient |

No ARP spoofing, no physical Wi-Fi/Ethernet bridging/NAT/forwarding into the lab, no unapproved attack generation or enforcement. Cloudflare WARP, existing Docker and libvirt virtual interfaces are host infrastructure and must be left untouched without a separately reviewed design.

## Event and proof distinctions

- **OFFLINE_DEMO:** approved frozen CSV -> frozen preprocessing/IF/AE -> governed context/policy -> simulated receipt -> dashboard. This is the accepted dry-run core.
- **PCAP_REPLAY:** packet metadata observation only; not a frozen 115-feature model input or live detection.
- **PASSIVE_CAPTURE:** real packets observed on a specified controlled interface; not automatically ML inference.
- **LIVE_INFERENCE:** requires B6-B2 compatible full-vector validation and a supported device/model mapping before model execution.
- **NETWORK_ENFORCEMENT:** requires actual rule execution, independent reachability verification, rollback and a separate safety approval.
- A policy simulation does not invoke models; detector agreement is not calibrated confidence; a DROP is not VLAN isolation.

## S1 acceptance conditions

S1 is COMPLETE only once the operator provides traceable evidence for (1) exact local Git commit/status, (2) host OS/kernel, interfaces/routing incl. policy/VPN, privilege and required tools, (3) runtime/dependency/resource/artifact preflight, and (4) accepted benign offline service/CLI reproduction with a separate disposable event DB, without modifying research evidence. Record any unavailable evidence rather than assuming it passes.

**Updated 2026-12-01:** `LAPTOP_S1_PREFLIGHT_ACCEPTED` for host/routing inventory, SHA-256 verified frozen artifacts, benign offline inference, durable event/stages and GET-only restart recovery; see [S1 closure](inspection/S1_HOST_INSPECTION_2026-12-01.md). Policy-only simulation acceptance is carried forward from the previous accepted engineering sprint, **not rerun in local S1**. S2 is at **read-only topology design**, not privileged implementation; see [S2 design](inspection/S2_TOPOLOGY_DESIGN_2026-12-01.md). No netns/veth/bridge has been created. The current local Git HEAD remains the accepted offline sprint; newer remote documentation is not yet locally synchronized.

## Cross-chat handoff

In a new HomeNet-AiSS project chat: read `AGENTS.md`, `.planning/STATE.md`, `docs/capstone/HANDS_ON_VALIDATION_PROTOCOL.md`, `docs/capstone/LAPTOP_ONLY_CONTROLLED_TESTBED_ROADMAP.md`, and the most recent `docs/capstone/inspection/` log. Start from the recorded gate and **ask for fresh operator outputs before asserting local host state**. GitHub is the shared code/documentation record, not a live shell and not a guarantee that a new chat has automatically loaded these files.

---

## Owner execution preference update — 2026-12-02

The owner explicitly instructed the team to proceed with remaining testing without repeated approval questions, aiming for a final presentation on 2026-12-05. Treat this as **standing procedural approval for bounded, lab-owned, laptop-only R2 engineering stages that have a documented safe scope and stop criteria** (including the previously scoped R2-E2 teardown). Continue the same operator-runs-and-pastes-evidence loop and do not infer success from permission. Avoid any execution that touches host Wi-Fi/WARP, Docker/libvirt, system firewall/routes or uncontrolled networks unless a new specific design and safety review independently establishes authorization; there is no standing authority to modify those objects.

**Research boundaries unchanged:** R3/B6-B2 115-feature live semantic equivalence, governed synthetic OOD, actual network enforcement and publication-facing scientific claims cannot be approved wholesale by a blanket `all approved` message. Retain explicit research gates, immutable raw experiment evidence, and reviewer-verified results. The project's safest fully accepted presentation fallback remains `DRY_RUN_CORE_ACCEPTED` until new controlled-live capabilities are actually validated. Operator can stop at any point.
