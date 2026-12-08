# External Integrations

**Analysis Date:** 2026-08-14

## APIs & External Services

**Model / Agent Runtimes:**
- GSD integrates with many local AI runtimes through installed artifacts rather than a single remote API.
  - Codex: `.codex/skills/`, `.codex/agents/`, `.codex/config.toml`, `.codex/hooks.json`
  - Claude: `.claude/commands/`, `.claude/agents/`, `.claude/settings.local.json`
  - Cursor, Windsurf, Augment, OpenCode, Kilo, Qwen, Pi, CodeBuddy, Hermes, Zed/ZCode: runtime-specific hidden directories.
  - Integration method: runtime-specific command/agent/skill files generated from shared source artifacts.

**Web Research Providers:**
- Workflow and agent docs reference optional providers such as Brave, Firecrawl, Exa, Tavily, Context7, Ref, Jina, and Perplexity.
  - Implementation: provider routing lives in research workflow instructions and helpers such as `gsd-core/bin/lib/research-provider.cjs`.
  - Auth: provider-specific credentials are expected outside these docs; do not store real keys in repository files.
  - Current init context reported Brave, Firecrawl, and Exa unavailable for this session.

**GitHub / Repository Workflows:**
- `.github/agents/*.agent.md` and `.github/copilot-instructions.md` provide GitHub Copilot-facing integration artifacts.
- `scripts/changeset/github-release-notes.cjs` can render GitHub release notes from changeset fragments.
- There are no `.github/workflows/` CI files in the scanned checkout.

## Data Storage

**Databases:**
- None detected.
- GSD stores project memory and workflow artifacts as Markdown/JSON files in `.planning/`.

**File Storage:**
- Local filesystem is the primary persistence layer.
- User workflow state lives in `.planning/`.
- Installed runtime state lives in `.codex/`, `.claude/`, `.cursor/`, and other runtime folders.
- Global/default state may be read from `~/.gsd/defaults.json` by workflows.

**Caching:**
- Research cache helpers exist in `gsd-core/bin/lib/research-store.cjs`.
- Intel and workstream helpers store generated local artifacts; no external cache service was detected.

## Authentication & Identity

**Auth Provider:**
- No application authentication provider exists in this codebase.
- Agent/runtime integrations rely on the host environment and user-owned local config.

**OAuth Integrations:**
- No OAuth implementation was detected.
- Example OAuth/password language appears in templates and agent guidance only; treat it as documentation examples, not product code.

## Monitoring & Observability

**Error Tracking:**
- No Sentry/Datadog/New Relic integration was detected.
- Internal observability helpers live in `gsd-core/bin/lib/observability/event.cjs`, `logger.cjs`, and `redaction.cjs`.

**Analytics:**
- None detected.

**Logs:**
- CLI tools write to stdout/stderr.
- Hook scripts and command routers favor structured/local output rather than remote log collection.

## CI/CD & Deployment

**Hosting:**
- Not applicable. This codebase is a local CLI/runtime artifact set, not a hosted app.

**CI Pipeline:**
- No CI workflow directory was found.
- Some scripts support release/changelog generation, but automation is not represented in this checkout.

## Environment Configuration

**Development:**
- Required tools: Node.js, git, shell.
- Runtime selectors: `CODEX_HOME`, `CLAUDE_CONFIG_DIR`, `GSD_HOME`, and other runtime-specific config variables.
- Secrets location: external to repo. No `.env` files were detected in the mapped source.

**Staging:**
- Not applicable.

**Production:**
- Production-like use means installing artifacts into a runtime config directory and invoking GSD commands locally.

## Webhooks & Callbacks

**Incoming:**
- No HTTP webhook endpoints exist.

**Outgoing:**
- No product webhooks exist.
- Hook integrations are local runtime hooks such as `.codex/hooks/gsd-check-update.js`, `.codex/hooks/gsd-context-monitor.js`, and `.clinerules/hooks/PreToolUse`.

---

*Integration audit: 2026-08-14*
*Update when adding/removing external services*
