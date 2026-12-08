# Technology Stack

**Analysis Date:** 2026-08-14

## Languages

**Primary:**
- JavaScript / CommonJS - Runtime implementation for the GSD CLI, hooks, install logic, generators, and maintenance scripts under `gsd-core/bin/`, `gsd-core/bin/lib/`, `scripts/`, and runtime hook folders.
- Markdown - Workflow, agent, skill, template, reference, and instruction artifacts under `gsd-core/workflows/`, `gsd-core/templates/`, `gsd-core/references/`, `agents/`, `.github/agents/`, and runtime skill directories.

**Secondary:**
- JSON / TOML - Runtime configuration, generated manifests, model catalogs, settings, and hook package metadata.
- Shell - Small launcher and hook integration scripts such as `gsd-core/bin/gsd_run` and `.clinerules/hooks/PreToolUse`.

## Runtime

**Environment:**
- Node.js - Required to execute `gsd-core/bin/gsd-tools.cjs`, hook scripts, and helper scripts.
- POSIX-like shell - Used by embedded workflow snippets and launcher scripts.
- Git - GSD commit helpers, worktree detection, phase state, and install metadata expect a git worktree; this repo currently has no first commit.

**Package Manager:**
- No root `package.json` or lockfile is present in this checkout.
- Hook bundles have local package metadata, for example `.codex/hooks/package.json`, but those appear to be installed runtime artifacts rather than the root project manifest.

## Frameworks

**Core:**
- No web or application framework.
- Custom Node/CommonJS command router and workflow helper stack centered on `gsd-core/bin/gsd-tools.cjs`.
- Markdown-driven orchestration: commands and skills load `gsd-core/workflows/*.md`, `gsd-core/references/*.md`, and `gsd-core/templates/*.md`.

**Testing:**
- No test runner config was found at the repo root.
- Code comments reference tests from the upstream/source project, but no committed `tests/`, `vitest.config.*`, or `jest.config.*` files are present in this installed checkout.

**Build/Dev:**
- Generated CommonJS artifacts are checked in under `gsd-core/bin/lib/`.
- `gsd-core/bin/ensure-runtime-build.cjs` performs self-healing/build-artifact checks for runtime use.
- `scripts/gen-capability-registry.cjs` and `scripts/gen-loop-host-contract.cjs` generate committed registry/contract artifacts from declarative inputs.

## Key Dependencies

**Critical:**
- Node built-ins (`fs`, `path`, `os`, `child_process`) - Core file operations, install/update logic, shell dispatch, git integration, and CLI behavior.
- `gsd-core/bin/lib/command-routing-hub.cjs` - Central no-throw CJS dispatch hub for command families.
- `gsd-core/bin/lib/init-command-router.cjs` - Routes `gsd_run query init.*` workflow initialization commands.
- `gsd-core/bin/lib/install-engine.cjs` - Runtime artifact install/uninstall orchestration and user-artifact preservation.
- `gsd-core/bin/lib/runtime-artifact-layout.cjs` - Resolves runtime-specific command, skill, and agent layouts.
- `gsd-core/bin/lib/configuration.cjs` and `gsd-core/bin/shared/config-schema.manifest.json` - Central config schema and defaults.

**Infrastructure:**
- Runtime descriptors and manifests in `gsd-core/bin/shared/` and generated capability registry files.
- Installed runtime config surfaces in `.codex/`, `.claude/`, `.cursor/`, `.augment/`, `.opencode/`, `.windsurf/`, `.qwen/`, and related directories.

## Configuration

**Environment:**
- `CODEX_HOME`, `CLAUDE_CONFIG_DIR`, `GSD_HOME`, and other runtime-specific env vars are used by workflow snippets to locate GSD tools.
- `.codex/config.toml` enables Codex hooks and sets agent depth.
- `.gsd-profile`, `gsd-install-state.json`, and `gsd-file-manifest.json` describe installed profile/runtime state.

**Build:**
- No root `tsconfig.json`, bundler config, or root package manifest exists in this checkout.
- Source comments indicate many `.cjs` files are generated from TypeScript sources in the upstream build, but only generated runtime artifacts are present here.

## Platform Requirements

**Development:**
- Node.js and git are required.
- Workflows assume shell availability for file checks, git operations, and command snippets.
- Because this repository is currently all untracked files with no `HEAD`, any first commit will establish the baseline.

**Production:**
- This is not a deployed service. It is a local GSD runtime/install bundle used by agent hosts.
- Runtime installation targets multiple assistant environments through generated artifacts in hidden runtime directories.

---

*Stack analysis: 2026-08-14*
*Update after major dependency or runtime layout changes*
