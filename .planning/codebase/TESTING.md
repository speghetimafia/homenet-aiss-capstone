# Testing Patterns

**Analysis Date:** 2026-08-14

## Test Framework

**Runner:**
- No root test runner config was detected.
- No root `package.json` scripts were detected.
- Comments in generated CJS mention upstream tests, but this checkout does not include a visible test suite.

**Assertion Library:**
- None detected in committed root files.

**Run Commands:**
```bash
# No canonical test command detected in this checkout.
# For CLI smoke checks, run targeted read-only/help commands, for example:
node gsd-core/bin/gsd-tools.cjs --help
node gsd-core/bin/gsd-tools.cjs query init.map-codebase
```

## Test File Organization

**Location:**
- No `tests/`, `__tests__/`, `*.test.cjs`, or common JavaScript test config was found in the mapped source.
- Upstream comments reference tests such as `tests/agent-fragments-emission.install.test.cjs`, but those files are absent here.

**Naming:**
- Not established in this checkout.

**Structure:**
```
homenet-aiss/
├── gsd-core/bin/lib/       # Implementation helpers
├── scripts/                # Script logic
└── .planning/codebase/     # Generated map docs
```

## Test Structure

**Suite Organization:**
```javascript
// No local suite pattern detected.
// If adding tests, prefer a small CommonJS-compatible runner and keep fixtures
// close to the router/helper under test.
```

**Patterns:**
- Manual smoke testing through `node gsd-core/bin/gsd-tools.cjs ...` is currently the only local verification pattern visible.
- Use structured JSON outputs where available instead of asserting brittle human text.

## Mocking

**Framework:**
- No mocking framework detected.

**Patterns:**
```javascript
// Not established locally.
// For future tests of filesystem-heavy modules, inject dependencies where the
// module already supports it; otherwise use temporary directories and avoid
// touching runtime config homes.
```

**What to Mock:**
- Runtime config homes and environment variables.
- Git commands and child-process execution where tests would otherwise mutate the user environment.
- Network/provider lookups for research integrations.

**What NOT to Mock:**
- Pure parsing helpers such as roadmap, markdown table, config schema, and command argument parsers.
- Path safety checks; test them against temporary directories and symlinks where possible.

## Fixtures and Factories

**Test Data:**
```javascript
// Not established locally.
// Suggested future pattern:
// - fixtures/runtime-homes/{runtime}/ for install layout cases
// - fixtures/planning/{scenario}/ for ROADMAP.md, STATE.md, REQUIREMENTS.md cases
```

**Location:**
- No fixture directory detected.

## Coverage

**Requirements:**
- No coverage target detected.
- High-risk areas should get regression coverage before broad changes: install/uninstall, path guards, command routing, config schema, roadmap/requirements parsing, write/commit helpers.

**Configuration:**
- None detected.

**View Coverage:**
```bash
# No coverage command detected.
```

## Test Types

**Unit Tests:**
- Best fit for pure helpers under `gsd-core/bin/lib/`: command routing, schema validation, markdown parsing, semver comparison, path normalization.

**Integration Tests:**
- Best fit for installer/runtime projection flows involving `install-engine.cjs`, `runtime-artifact-layout.cjs`, and generated manifests.
- Should run in temporary config directories to avoid changing real `.codex/`, `.claude/`, or user home state.

**E2E Tests:**
- Best fit for command workflows that create `.planning/` artifacts.
- Should use disposable git repos because GSD commit helpers and worktree checks are part of behavior.

## Common Patterns

**Async Testing:**
```javascript
// No local pattern detected.
```

**Error Testing:**
```javascript
// Future router tests should assert structured failure variants:
// { ok: false, kind: 'InvalidArgs', arg: '...', reason: '...' }
```

**Snapshot Testing:**
- No snapshot pattern detected.
- If used for generated Markdown, pair snapshots with semantic checks so formatting churn does not hide behavioral regressions.

---

*Testing analysis: 2026-08-14*
*Update when test patterns change*
