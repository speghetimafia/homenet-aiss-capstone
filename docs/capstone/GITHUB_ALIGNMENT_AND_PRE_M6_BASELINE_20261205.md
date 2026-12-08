# GitHub alignment and pre-M6 baseline

Date: 2026-12-05 (Asia/Calcutta)

## Scope and preservation

This document records the non-destructive reconciliation of the divergent
`main` and operational feature histories. It is a Git integration record, not
a dashboard implementation or a research re-qualification. No privileged
network operation, live capture, model training, threshold change, S8
activation, or containment operation was performed.

The protected dirty checkout at `/home/user/Documents/homenet-aiss` was not
modified. The merge was performed in the clean worktree
`/home/user/Documents/homenet-aiss-integration` on
`integration/pre-m6-main-alignment`.

## Inputs and resulting ancestry

| Ref | SHA / state | Role |
|---|---|---|
| `origin/main` before merge | `f59b79a1eef37e064e5fb59ee58eea89935806c5` | integration base |
| verified feature ref | `db7323d5f3c82df2a1dca7ef1ee9ec2e6e07eda1` | M0–M5 operational baseline plus M6 Phase 0 audit |
| common ancestor | `cdbb1d4a6c33d9fac6519f20bd3377c5f4b1f0a8` | divergence point |
| integration merge | `e300775c51142b56576bb714c7121e487d47a340` | regular `--no-ff` merge commit |

The merge has parents `f59b79a` and `db7323d`, preserving both histories. The
candidate branch is 130 commits ahead of the pre-merge `origin/main`. The
canonical remote `main` is **not yet changed**; it remains at
`f59b79a1eef37e064e5fb59ee58eea89935806c5` until the replacement pull request
passes normal review and branch protection.

## Conflict resolutions

Five files had textual conflicts. They were resolved manually and recorded in
the merge commit:

* `.planning/STATE.md`, `AGENTS.md`, `README.md`, and
  `docs/capstone/COMPLETION_PLAN.md`: retained the historical main/research
  context and the feature branch's current operational control text. No gate,
  finding, threshold, authorization boundary, or evidence record was removed.
* `src/homenet_aiss/executor/__init__.py`: retained the feature branch's
  `tc_lab` exports and combined them with the main-side S8 scope docstring.

`git diff --name-only --diff-filter=U` is empty. No frozen dataset, model,
experiment evidence, manifest, M5 receipt, or M6 audit output was overwritten.

## Branch and PR disposition

| Branch family | Disposition |
|---|---|
| `feat/issue16-operational-complete` | Integrated into the candidate merge; retain for traceability until PR review completes. |
| `main` | Integration base; remote remains unchanged pending review. |
| `fix/b5-capture-lifecycle`, `feat/b-live0-qualification`, `feat/b-live1-instrumented-source`, issue-11 work branches | Historical B5/B-LIVE evidence and superseded intermediate work; retain, do not blindly merge. |
| `feat/s8-1-nft-backend`, `feat/s8-1b-kernel`, `fix/s8-lab-executor`, `feat/final-operational-backend` | Superseded/absorbed by later S8 and operational seams; retain for provenance, no additional merge. |
| `feat/p3-s9-product-demo`, `feat/r3-2c-qualification`, task C/D/E, autonomous-monitoring and milestone branches | Historical qualification or intermediate milestones; retain and preserve their evidence. |
| `recovery/live-integration-gated`, `recovery/runtime-integration`, `origin/docs/autonomous-defense-program-20261203` | Recovery/documentation history; inspect independently when needed, do not merge blindly. |

The following compact matrix records the local branch inventory at the final
inspection. `unique` is the number of commits reachable from the branch but
not from the then-current `origin/main`; zero means the branch is already
contained by the remote base, not that its history should be deleted.

| Branch | Merge base (short) | Unique | Decision |
|---|---:|---:|---|
| `docs/milestone-b0-live-detector` | `f59b79a1eef3` | 5 | retain historical B0 docs |
| `feat/autonomous-milestone-b-engineering` | `f59b79a1eef3` | 7 | retain milestone history |
| `feat/autonomous-monitoring-a` | `f59b79a1eef3` | 4 | retain monitoring history |
| `feat/b-live0-qualification` | `f59b79a1eef3` | 13 | retain B-LIVE0 evidence |
| `feat/b-live1-instrumented-source` | `f59b79a1eef3` | 18 | retain B-LIVE1 evidence |
| `feat/c0-shadow-policy` | `f59b79a1eef3` | 11 | retain shadow-policy history |
| `feat/final-operational-backend` | `cdbb1d4a6c33` | 25 | superseded by operational branch |
| `feat/issue16-operational-complete` | `cdbb1d4a6c33` | 129 | integrated source; retain until review |
| `feat/p3-s9-product-demo` | `f59b79a1eef3` | 2 | retain accepted S9 history |
| `feat/r3-2c-qualification` | `f59b79a1eef3` | 4 | retain qualification history |
| `feat/s8-1-nft-backend` | `f59b79a1eef3` | 1 | retain S8 historical PR |
| `feat/s8-1b-kernel` | `f59b79a1eef3` | 2 | retain S8 historical PR |
| `feat/task-c-demonstrator`, `feat/task-d-lab-shadow`, `feat/task-e-lab-v2` | contained in main-side history | 0 | retain task lineage; no merge |
| `fix/b5-capture-lifecycle` | `cdbb1d4a6c33` | 0 | retained through feature ancestry |
| `fix/s8-lab-executor` | contained in its later branch ancestry | 0 | retained for safety provenance |
| `recovery/live-integration-gated` | `cdbb1d4a6c33` | 19 | retain recovery history |
| `recovery/runtime-integration` | `cdbb1d4a6c33` | 3 | retain recovery history |
| `work/issue11-negatives`, `work/issue11-oracle`, `work/issue11-provenance` | `f59b79a1eef3` | 8 / 10 / 8 | retain independent research worktrees |
| `integration/pre-m6-main-alignment` | `f59b79a1eef3` | 131* | candidate replacement PR |

\* Includes the alignment-document commit on top of the 130-commit merge
candidate. Remote-only `origin/docs/autonomous-defense-program-20261203` was
also inspected and retained as documentation history.

PR #17 (`PR #17`) was open,
draft, and conflicting (`DIRTY`) at inspection because it points directly at
the divergent feature branch. It remains historical and is not silently
closed. A replacement PR from `integration/pre-m6-main-alignment` is the safe
normal-workflow handoff for this merge commit.

## Verification performed

All commands were run in the clean integration worktree with the documented
`PYTHONPATH=src:.` setup. Results:

| Suite | Result |
|---|---|
| M1–M4 integrated, M3/M4, operational V1/actions/API, M1/M2, deception, nft/tc, R3 | **87 passed**, 606 warnings |
| S8/B5/R3/action and packet adapter regressions | **146 passed**, 1 warning |
| M5 benchmark tests | **3 passed**, 1 warning |
| Combined post-commit operational/S8/B5/R3/M5 regression | **236 passed**, 606 warnings |
| Offline API/demo subset with external trusted resource root | **77 passed**, 15,737 warnings |
| M6 API/audit suite, clean artifact-free checkout | **51 passed, 11 failed**; all failures require the intentionally untracked trusted model artifact |
| Full clean checkout | **530 passed, 61 failed, 1 skipped, 12 errors** (604 collected) |
| Full suite with external trusted model root | **562 passed, 41 failed, 1 skipped** (604 collected) |

The full-suite output is preserved at:

* `/tmp/homenet-aiss-main-alignment-full-suite.txt`
* `/tmp/homenet-aiss-main-alignment-full-suite-trusted-root.txt`

The tracked M5 authorization package was independently checked after the final
documentation commit with `cd docs/capstone/m5/authorization && sha256sum -c
SHA256SUMS`; all seven listed records/documents returned `OK`.

The 41 remaining trusted-root failures are governed artifact/workload or
environment checks (ARM64 portability fixture, RQ1 resource workloads, RQ2/RQ4
evaluation inputs, and a small set of launcher tests that deliberately resolve
artifacts relative to the checkout). They are not new merge regressions. The
trusted external-root subset demonstrates that the offline runtime and API
paths pass when the approved model resources are provisioned. No artifact was
copied into Git, regenerated, or used to weaken a test.

## Evidence and research-gate integrity

The merged tree retains the M5 evidence indexes and the M6 Phase 0 snapshots.
Recorded snapshot hashes are:

* offline audit snapshot: `85334109b7d919a710ae9f60b8bf29d94ac7256054c1012015c40755469e3131`
* operational audit snapshot: `61d5b49dda69d03f14bb863bb49883e39de86b54cbf8c01636e640872a9285f8`

The accepted scoped M5 status is retained (L2/L4/L5 accepted, L3
inconclusive). Detector effectiveness remains `NOT_VALIDATED`, production
enforcement remains `NOT_AUTHORIZED`, and canonical B6-B2 remains `NO-GO`.
The tree contains M6 Phase 0 API/frontend audit material only; dashboard
implementation has not started.

## Pre-M6 baseline and remaining gate

`e300775c51142b56576bb714c7121e487d47a340` is the clean, reviewable starting
point for a fresh M6 implementation branch once the integration PR is merged.
No `.planning/STATE.md` or roadmap status was changed in this documentation
increment because the remote `main` merge is still awaiting GitHub review; the
engineering state has not legitimately advanced beyond a candidate baseline.

Next safe actions are:

1. Push `integration/pre-m6-main-alignment` and open the replacement PR against
   `main`, linking PR #17.
2. Obtain the repository's required reviews/checks and merge with the regular
   merge commit preserved.
3. Fetch the resulting `origin/main`, verify the merge ancestry and manifests,
   then create a fresh M6 dashboard branch from that commit.

Until step 2 completes, do not claim that `origin/main` contains the merged
operational baseline.
