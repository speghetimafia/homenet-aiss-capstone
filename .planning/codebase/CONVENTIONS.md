# Coding Conventions

**Analysis Date:** 2026-08-14

## Naming Patterns

**Files:**
- `kebab-case.cjs` for Node/CommonJS modules: `command-routing-hub.cjs`, `runtime-artifact-layout.cjs`.
- `kebab-case.md` for Markdown workflows/references/templates: `new-project.md`, `model-profile-resolution.md`.
- `gsd-{role}.md` for source agent prompts: `agents/gsd-codebase-mapper.md`.
- `SKILL.md` for Codex/OpenCode-style skill entry points.

**Functions:**
- `camelCase` for exported/public helpers: `createHub`, `routeInitCommand`, `isValidConfigKey`.
- Internal/private helpers often use an underscore prefix: `_safeJson`, `_validateErrResult`, `_hostBehaviors`.
- Command handlers use `cmd*` names in lower-level init modules, for example `cmdInitNewProject`.

**Variables:**
- `camelCase` for ordinary local values.
- `UPPER_SNAKE_CASE` for constants such as `ERROR_KINDS`, `USER_OWNED_ARTIFACTS`, `CONFIG_SCHEMA_PATH`.
- Destructured CommonJS imports are common.

**Types:**
- This checkout is runtime CommonJS, not TypeScript source.
- Comments frequently reference upstream typed `.cts` sources and ADRs, but emitted `.cjs` files do not expose TypeScript types.

## Code Style

**Formatting:**
- CommonJS modules use `'use strict';`.
- Imports use `require(...)`.
- Strings are usually single-quoted in implementation files.
- Semicolons are used.
- Generated/transpiled files may contain TypeScript helper boilerplate such as `__importDefault`.

**Linting:**
- No root ESLint config was found.
- Some files include eslint suppression comments, especially generated CommonJS artifacts such as `gsd-core/bin/lib/install-engine.cjs`.

## Import Organization

**Order:**
1. `'use strict'` and file-level documentation.
2. Node built-ins, commonly with `node:` prefixes in newer modules.
3. Local CommonJS modules from `./` or `../`.
4. Destructuring of imported module exports.

**Grouping:**
- Large modules use section dividers in comments.
- Generated files preserve mechanical ordering from upstream build output.

**Path Aliases:**
- No JavaScript path aliases were detected in this checkout.
- Markdown uses explicit path references and `@/...` include-style references inside skill/workflow instructions.

## Error Handling

**Patterns:**
- Router code converts failures into structured result variants rather than throwing past dispatch boundaries.
- CLI scripts use helper error classes such as `ExitError` and `runMain` from `scripts/lib/cli-exit.cjs`.
- Install code throws for unsafe filesystem states and catches non-critical preservation/restore failures where best-effort behavior is intentional.

**Error Types:**
- Closed error-kind objects are frozen, for example `ERROR_KINDS` in `gsd-core/bin/lib/command-routing-hub.cjs`.
- Handler failure payloads wrap non-Error thrown values to preserve diagnostic context.

## Logging

**Framework:**
- No third-party logger was detected.
- CLI/hook code writes to stdout/stderr.
- Observability modules exist under `gsd-core/bin/lib/observability/`.

**Patterns:**
- Workflow-facing commands usually emit JSON or concise text.
- Dispatch hub logger failures are caught so logging does not break command execution.

## Comments

**When to Comment:**
- This codebase uses comments heavily for ADR references, issue numbers, invariants, and migration rationale.
- Comments often explain why a safety guard or compatibility branch exists.
- Generated CJS files include comments from upstream source and should not be casually rewritten.

**JSDoc/TSDoc:**
- JSDoc-style comments document helper behavior and exported functions.
- Markdown agents/workflows use structured XML-ish sections (`<process>`, `<success_criteria>`, `<execution_flow>`).

**TODO Comments:**
- No simple implementation TODO cluster was found in core source; many TODO examples appear inside agent/workflow guidance and should not be treated as live code debt by default.

## Function Design

**Size:**
- Many runtime helper modules are large and generated; prefer small, local changes around the existing helper/export shape.
- For new helpers, match the existing pattern: pure functions near related router/utility modules, explicit exports at bottom.

**Parameters:**
- Object parameters are used for larger helper APIs, for example `createHub({ cjsRegistry, manifest, logger })`.
- CLI scripts parse positional/flag args manually.

**Return Values:**
- Router surfaces prefer structured results over process exits.
- CLI top-level wrappers may print and exit through shared helpers.

## Module Design

**Exports:**
- CommonJS `module.exports = { ... }` is the standard export mechanism.
- Avoid introducing ESM unless the runtime installer and all host environments are updated for it.

**Barrel Files:**
- There is no broad barrel-file convention; modules are imported directly by path.
- Generated command routers and registry manifests are explicit integration points.

---

*Convention analysis: 2026-08-14*
*Update when patterns change*
