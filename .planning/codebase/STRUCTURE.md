# Codebase Structure

**Analysis Date:** 2026-08-14

## Directory Layout

```
homenet-aiss/
├── gsd-core/            # Primary GSD runtime helpers, workflows, templates, references
│   ├── bin/             # Executable/query entry points and generated CJS library
│   ├── contexts/        # Context profile docs
│   ├── references/      # Reusable workflow/agent guidance
│   ├── templates/       # Planning, research, roadmap, and codebase templates
│   └── workflows/       # Command workflow definitions
├── agents/              # Source agent role prompts for GSD subagents
├── scripts/             # Maintenance scripts and changeset tooling
├── .github/             # GitHub/Copilot-facing generated artifacts
├── .codex/              # Codex runtime install artifacts
├── .claude/             # Claude runtime install artifacts
├── .cursor/             # Cursor runtime install artifacts
├── .augment/            # Augment runtime install artifacts
├── .opencode/           # OpenCode runtime install artifacts
├── .windsurf/           # Windsurf runtime install artifacts
├── .qwen/               # Qwen runtime install artifacts
├── .planning/           # GSD project planning artifacts
├── AGENTS.md            # Repo-level agent instructions
├── gsd-file-manifest.json
└── gsd-install-state.json
```

## Directory Purposes

**`gsd-core/`:**
- Purpose: Main source-of-truth runtime bundle.
- Contains: CLI helpers, references, templates, workflows, shared manifests.
- Key files: `gsd-core/bin/gsd-tools.cjs`, `gsd-core/bin/gsd_run`, `gsd-core/workflows/new-project.md`, `gsd-core/templates/project.md`.
- Subdirectories: `bin/lib/` contains the large CommonJS helper surface.

**`agents/`:**
- Purpose: GSD subagent role definitions.
- Contains: Markdown role prompts such as `agents/gsd-planner.md`, `agents/gsd-executor.md`, `agents/gsd-codebase-mapper.md`.
- Key files: `agents/gsd-codebase-mapper.md`, `agents/gsd-roadmapper.md`, `agents/gsd-project-researcher.md`.
- Subdirectories: Flat directory.

**`scripts/`:**
- Purpose: Repository maintenance and generated artifact tooling.
- Contains: changeset CLI, slash-command fixer, capability registry generator, loop host contract generator.
- Key files: `scripts/changeset/cli.cjs`, `scripts/gen-capability-registry.cjs`, `scripts/gen-loop-host-contract.cjs`.
- Subdirectories: `scripts/changeset/`, `scripts/lib/`.

**Runtime hidden directories:**
- Purpose: Installed artifacts for different AI host runtimes.
- Contains: commands, skills, agents, hooks, settings, copied `gsd-core`.
- Key examples: `.codex/skills/gsd-new-project/SKILL.md`, `.codex/config.toml`, `.github/agents/gsd-roadmapper.agent.md`.
- Subdirectories: Vary by runtime; many mirror `gsd-core/`.

**`.planning/`:**
- Purpose: Project-local GSD planning state.
- Contains: Created project docs and codebase map.
- Key files: `.planning/codebase/STACK.md`, `.planning/codebase/ARCHITECTURE.md`.

## Key File Locations

**Entry Points:**
- `gsd-core/bin/gsd-tools.cjs`: Main CLI/query utility used by workflows.
- `gsd-core/bin/gsd_run`: Shell wrapper for GSD tool invocation.
- `scripts/changeset/cli.cjs`: Changelog/release fragment CLI.

**Configuration:**
- `.codex/config.toml`: Codex runtime settings.
- `.codex/hooks.json`: Codex hook wiring.
- `gsd-core/bin/shared/config-defaults.manifest.json`: Default config values.
- `gsd-core/bin/shared/config-schema.manifest.json`: Valid config schema keys.
- `gsd-core/bin/shared/model-catalog.json`: Model metadata.

**Core Logic:**
- `gsd-core/bin/lib/command-routing-hub.cjs`: Shared command dispatch hub.
- `gsd-core/bin/lib/init-command-router.cjs`: Workflow initialization dispatch.
- `gsd-core/bin/lib/install-engine.cjs`: Install/uninstall behavior.
- `gsd-core/bin/lib/runtime-artifact-layout.cjs`: Runtime artifact destination and staging logic.
- `gsd-core/bin/lib/runtime-artifact-conversion.cjs`: Runtime-specific artifact conversion.
- `gsd-core/bin/lib/config.cjs`, `configuration.cjs`, `config-loader.cjs`: Config loading and validation.

**Testing:**
- No root test directory or runner config was detected in this checkout.
- Test references in code comments appear to refer to upstream tests not present here.

**Documentation:**
- `AGENTS.md`: Local agent instructions.
- `gsd-core/references/*.md`: Shared workflow/agent guidance.
- `gsd-core/templates/*.md`: File templates used to generate `.planning/` artifacts.
- `gsd-core/workflows/*.md`: Workflow documentation and executable procedure definitions.

## Naming Conventions

**Files:**
- `kebab-case.cjs` for CommonJS helper modules.
- `kebab-case.md` for workflows, references, and templates.
- `gsd-*.md` for agent definitions and GSD command skills.
- `UPPERCASE.md` for major user-facing docs such as `AGENTS.md`.

**Directories:**
- `kebab-case` and plural collection names such as `templates/`, `references/`, `workflows/`, `agents/`.
- Runtime directories are hidden dot-directories named for each host.

**Special Patterns:**
- `*-command-router.cjs` modules route command families.
- `*.manifest.json` files are generated schema/default/catalog artifacts.
- `.agent.md`, `.toml`, and `SKILL.md` are runtime-specific projections of agent/command behavior.

## Where to Add New Code

**New GSD CLI Helper:**
- Primary code: `gsd-core/bin/lib/`.
- Router wiring: relevant `*-command-router.cjs` module and `gsd-core/bin/gsd-tools.cjs` dispatch.
- Generated manifests: update relevant generator/script flow rather than hand-editing generated outputs when applicable.

**New Workflow:**
- Implementation: `gsd-core/workflows/{name}.md`.
- Runtime exposure: corresponding command/skill artifacts in source and installed runtime directories.
- Supporting docs: `gsd-core/references/` or `gsd-core/templates/` as needed.

**New Agent Role:**
- Primary prompt: `agents/gsd-{role}.md`.
- Runtime projections: `.github/agents/`, `.codex/agents/`, and other runtime-specific install artifacts.

**New Maintenance Script:**
- Implementation: `scripts/`.
- Shared utilities: `scripts/lib/`.

## Special Directories

**Runtime mirrors (`.codex/`, `.claude/`, `.cursor/`, `.augment/`, etc.):**
- Purpose: Host-specific installed artifacts.
- Source: Generated/copied from shared GSD artifacts.
- Committed: Currently untracked in this repo; treat as install outputs unless intentionally making runtime-specific changes.

**`gsd-core/bin/lib/installer-migrations/`:**
- Purpose: Migration modules for install-state evolution.
- Source: Runtime helper code.
- Committed: Yes in this checkout.

---

*Structure analysis: 2026-08-14*
*Update when directory structure changes*
