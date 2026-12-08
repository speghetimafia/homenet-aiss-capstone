# Architecture

**Analysis Date:** 2026-08-14

## Pattern Overview

**Overall:** Markdown-driven local workflow engine with a CommonJS command/helper core and multi-runtime artifact projection.

**Key Characteristics:**
- File-based state and documentation rather than a database.
- Runtime artifacts are generated or mirrored into multiple assistant-specific directories.
- `gsd-core/bin/gsd-tools.cjs` provides command/query helpers used by workflows.
- Workflow behavior is mostly described in Markdown files and enforced by helper scripts, hooks, and generated manifests.
- Many `.cjs` files are generated build artifacts from an upstream typed source of truth.

## Layers

**Workflow Layer:**
- Purpose: Defines high-level GSD command behavior, gates, questions, and orchestration steps.
- Contains: Markdown workflows and step fragments.
- Location: `gsd-core/workflows/`, `.codex/gsd-core/workflows/`, `.github/gsd-core/workflows/`.
- Depends on: `gsd_run` / `gsd-tools.cjs` query helpers and runtime tools.
- Used by: Skills, slash commands, and command invocations like `$gsd-new-project`.

**Instruction Artifact Layer:**
- Purpose: Defines agent roles, runtime commands, skills, references, and templates.
- Contains: `agents/*.md`, `gsd-core/references/*.md`, `gsd-core/templates/*.md`, `.codex/skills/*/SKILL.md`, `.github/agents/*.agent.md`.
- Depends on: Markdown includes and generated path rewriting.
- Used by: Runtime agents and workflow orchestrators.

**CLI / Query Layer:**
- Purpose: Provides machine-readable state, validation, config, commit, roadmap, requirement, and initialization helpers.
- Contains: `gsd-core/bin/gsd-tools.cjs` plus command routers in `gsd-core/bin/lib/*-command-router.cjs`.
- Depends on: Node built-ins and the generated CJS helper library.
- Used by: Shell snippets embedded in workflows and agent instructions.

**Runtime Installation Layer:**
- Purpose: Installs or updates GSD artifacts into supported runtime directories.
- Contains: `gsd-core/bin/lib/install-engine.cjs`, `runtime-artifact-layout.cjs`, `runtime-artifact-conversion.cjs`, `install-profiles.cjs`, and migration modules.
- Depends on: Runtime descriptors, manifest files, local filesystem, and symlink/path safety guards.
- Used by: GSD installer/update flows.

**Local Hook Layer:**
- Purpose: Enforces workflow safety and runtime integration events.
- Contains: runtime hook files such as `.codex/hooks/gsd-check-update.js`, `.codex/hooks/gsd-context-monitor.js`, `.agents/hooks/gsd-write-guard.js`, `.clinerules/hooks/PreToolUse`.
- Depends on: Runtime-specific hook surfaces.
- Used by: Agent hosts during tool calls and sessions.

## Data Flow

**GSD Command Execution:**

1. User invokes a command/skill such as `$gsd-new-project`.
2. The skill reads a workflow file from `gsd-core/workflows/`.
3. The workflow initializes context via `node gsd-core/bin/gsd-tools.cjs query init.<workflow>`.
4. The workflow asks questions or inspects local files.
5. It writes `.planning/` artifacts using templates from `gsd-core/templates/`.
6. It validates/commits through `gsd_run query commit`, `roadmap.*`, `requirements.*`, or related helpers.

**Runtime Install / Update:**

1. Install code resolves runtime home and artifact layout.
2. Source artifacts are staged from `agents/`, commands, templates, references, and workflow files.
3. Runtime-specific converters rewrite frontmatter, paths, command formats, and agent metadata.
4. Install state and file manifests are written for later drift/patch detection.

**State Management:**
- Project state is file-based: `.planning/PROJECT.md`, `.planning/REQUIREMENTS.md`, `.planning/ROADMAP.md`, `.planning/STATE.md`, `.planning/codebase/*.md`.
- Runtime install state is file-based: `.gsd-profile`, `gsd-install-state.json`, `gsd-file-manifest.json`, and runtime-specific settings.
- No persistent in-memory service or database exists.

## Key Abstractions

**Workflow:**
- Purpose: A durable Markdown procedure with explicit gates.
- Examples: `gsd-core/workflows/new-project.md`, `gsd-core/workflows/map-codebase.md`, `gsd-core/workflows/execute-phase.md`.
- Pattern: Declarative prose plus executable shell/query snippets.

**Router:**
- Purpose: Dispatch command families to CJS handlers without throwing.
- Examples: `gsd-core/bin/lib/command-routing-hub.cjs`, `init-command-router.cjs`, `roadmap-command-router.cjs`.
- Pattern: Family/subcommand routing with typed result payloads.

**Runtime Artifact Layout:**
- Purpose: Describes where commands, agents, skills, hooks, and config land for each runtime.
- Examples: `gsd-core/bin/lib/runtime-artifact-layout.cjs`, `runtime-artifact-conversion.cjs`, `runtime-name-policy.cjs`.
- Pattern: Descriptor-driven staging and conversion.

**Config Schema / Manifest:**
- Purpose: Centralizes allowed config keys and runtime defaults.
- Examples: `gsd-core/bin/shared/config-schema.manifest.json`, `config-defaults.manifest.json`, `model-catalog.json`.
- Pattern: Generated manifest consumed by runtime helpers.

## Entry Points

**GSD Tools CLI:**
- Location: `gsd-core/bin/gsd-tools.cjs`
- Triggers: Workflow shell snippets and direct `node ... query ...` calls.
- Responsibilities: Query routing, project initialization context, commit helpers, validation, roadmap/requirement operations, state updates.

**Runtime Launcher:**
- Location: `gsd-core/bin/gsd_run`
- Triggers: Shell snippets expecting a stable GSD executable wrapper.
- Responsibilities: Invoke GSD tools in the active runtime install.

**Generator Scripts:**
- Location: `scripts/gen-capability-registry.cjs`, `scripts/gen-loop-host-contract.cjs`, `scripts/changeset/cli.cjs`.
- Triggers: Maintenance/release workflows.
- Responsibilities: Generate registry/contract artifacts and changelog/release content.

## Error Handling

**Strategy:** Fail loud in CLI/router helpers where correctness matters, return structured failure variants where command dispatch must stay no-throw.

**Patterns:**
- Router modules convert thrown handler failures into typed `{ ok: false, kind: ... }` variants.
- Install logic uses path/symlink guards and explicit thrown errors for unsafe operations.
- Workflow Markdown commonly instructs agents to stop at gates rather than silently default.

## Cross-Cutting Concerns

**Logging:**
- CLI output goes to stdout/stderr.
- Observability helpers are local modules under `gsd-core/bin/lib/observability/`.

**Validation:**
- Config keys validated through manifest-backed helpers.
- Roadmap, summary, requirements, frontmatter, and codebase drift validations live under `gsd-core/bin/lib/`.

**Security:**
- Secret-scanning and untrusted-input guidance is represented in workflows and references.
- Install code contains symlink/path escape defenses.
- Generated docs must avoid leaking local secrets because `.planning/` can be committed.

---

*Architecture analysis: 2026-08-14*
*Update when major patterns change*
