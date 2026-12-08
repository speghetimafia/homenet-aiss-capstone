<!-- GSD Configuration — managed by gsd-core installer -->
# Instructions for GSD

- Use the gsd-core skill when the user asks for GSD or uses a `gsd-*` command.
- Treat `/gsd-...` or `gsd-...` as command invocations and load the matching file from `.github/skills/gsd-*`.
- When a command says to spawn a subagent, prefer a matching custom agent from `.github/agents`.
- Do not apply GSD workflows unless the user explicitly asks for them.
- After completing any `gsd-*` command (or any deliverable it triggers: feature, bug fix, tests, docs, etc.), ALWAYS: (1) offer the user the next step by prompting via `ask_user`; repeat this feedback loop until the user explicitly indicates they are done.
<!-- /GSD Configuration -->

## Current checkpoint (supersedes historical status statements below)

**2026-12-05:** See [Current Control Status](docs/capstone/CURRENT_CONTROL_STATUS_20261205.md), [Repository Audit](docs/capstone/REPOSITORY_AUDIT_20261205.md), and [Source-Level Audit](docs/capstone/SOURCE_LEVEL_AUDIT_20261205.md). PR #23 merged M6 into `main`; the source-level audit was based on `origin/main` `7b84eae6671182a2583b02d5e6051e60e4d89260`. M0–M5 engineering is scoped-closed with M5-L3 inconclusive; M6 is `PASS_WITH_DOCUMENTED_LIMITATIONS` within its read-only/rootless scope. The exact local suite is now verified as 619 collected / 580 passed / 38 governed-input failures / 1 skipped. Preserve the separate manuscript WIP and its backup. The M6 audit records current host sudoers state as `UNVERIFIED`; do not re-enable unrestricted sudo or infer present host state from historical cleanup evidence. Scientific and privileged-action gates remain independently binding.

## Persistent Repository Sync Rule

GitHub remote `origin` is the canonical shared repository for HomeNet-AiSS.

After every verified GSD increment or completed scoped deliverable:

1. Run the required verification/tests for that increment.
2. Check `git status` and review the scoped diff.
3. Commit only the intended project changes with a meaningful commit message.
4. Push the current branch to `origin`.
5. Report:
   - branch name
   - commit SHA
   - verification/tests run
   - whether the working tree is clean after the push

Do not:

- Force-push shared or research branches.
- Commit secrets, credentials, tokens, or private keys.
- Commit large raw datasets, PCAP corpora, generated model binaries, or other intentionally gitignored artifacts.
- Overwrite or delete failed experiment evidence.
- Silently change research methodology while implementing software.

For publication-grade experiments, preserve traceability to:

Experiment ID + Git commit + config + dataset/version/hash + seed + environment + raw outputs.

GSD "Ship" means the engineering increment passed acceptance criteria. It does not mean a research gate passed, a hypothesis was supported, or a paper claim was validated.

If the repository state and research methodology documents diverge, stop and surface the conflict before proceeding.

## Historical hands-on laptop validation workflow (2026-12-01; checkpoint superseded by M5/M6 acceptance)

The active capstone execution direction is **laptop-only, operator-run, step-by-step gated inspection**. The dry-run offline engineering core is accepted; real live capture and B6-B2 ML integration are separate gates. The physical Jetson Nano is excluded from active acceptance because the project owner reports faulty hardware.

**Before any capstone inspection, Codex task or Linux networking step, read**:
1. `.planning/STATE.md`
2. `docs/capstone/LAPTOP_ONLY_CONTROLLED_TESTBED_ROADMAP.md`
3. `docs/capstone/HANDS_ON_VALIDATION_PROTOCOL.md`
4. The most recent `docs/capstone/inspection/` evidence log

For laptop testing: reviewing assistant issues a **small explained R0 read-only command block** -> operator runs it -> pastes real output -> reviewer separates Facts/Evidence/Hypotheses/Unknowns, decides PASS/PARTIAL/FAIL/BLOCKED -> only then advance. Explain why/healthy/failure/rollback for commands. Never assume the repository is a live terminal, or advance gates from Codex's self-report alone. No privileged network changes, live adapter, synthetic OOD inference, or real enforcement without their separate specific authorizations. Preserve 16 uncommitted manuscript changes and frozen research evidence. Do not commit personal IP/MAC data.

**Historical hands-on checkpoint:** `LAPTOP_S1_PREFLIGHT_ACCEPTED` (2026-12-01); later S2–S4 and M5 action-layer evidence is recorded in dated reports. This old S1/S2 instruction is not the current active task. See [Current Control Status](docs/capstone/CURRENT_CONTROL_STATUS_20261205.md).

## HomeNet-AiSS Active Control (2026-12-04)

**Before any HomeNet-AiSS development, read [docs/capstone/CONTROL_REPO_INDEX.md](docs/capstone/CONTROL_REPO_INDEX.md), [docs/capstone/CURRENT_CONTROL_STATUS_20261205.md](docs/capstone/CURRENT_CONTROL_STATUS_20261205.md), and [docs/capstone/HOMENET_AISS_REMAINING_VISION_ROADMAP.md](docs/capstone/HOMENET_AISS_REMAINING_VISION_ROADMAP.md).** M0–M6 engineering milestones have shipped within scoped acceptance; new work is report/test-count reconciliation and panel-demo preparation unless the owner opens a new scoped task. Research gates control scientific methodology.

**Current:** M0–M5 scoped engineering closure and M6 dashboard release are integrated on `main`. The former M0→M6 Codex batches are historical and have been delivered. For new work, inspect current `main`, identify the exact report/demo objective, and follow Discuss → Plan → Execute → Verify → Ship when explicitly requested. Do not silently claim any research hypothesis passed.

Key nonnegotiables: preserved RQ1/RQ2/RQ4 outcomes and B6-B2 NO-GO; RQ3 adaptation remains deferred until a separately approved research protocol; operational model effectiveness and detector-triggered containment remain NOT_VALIDATED. Fail closed, no uncontrolled network mutation, and do not treat broad task instructions as Stage-B action-specific approval. Default network enforcement stays NOT_AUTHORIZED. No Jetson/JetPack/ARM64 deployment. Do not overwrite dirty manuscript or immutable experiment evidence.

## Host privilege state — current verification boundary

The M1–M5 closure documents historical removal of the temporary unrestricted NOPASSWD rule. The M6 final acceptance could not inspect current `/etc/sudoers.d` contents without privilege and records `HOST_SUDO_CURRENT_STATE=UNVERIFIED`. Do not claim the current host state is verified from historical cleanup evidence. Do not re-enable unrestricted NOPASSWD. Any future privileged action requires exact action-specific scope, identity, TTL, independent watchdog, rollback and host-baseline evidence. Do not copy sudoers contents or secrets into Git.

