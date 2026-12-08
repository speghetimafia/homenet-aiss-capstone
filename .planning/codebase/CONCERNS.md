# Codebase Concerns

**Analysis Date:** 2026-08-14

## Tech Debt

**Generated artifacts dominate the checkout:**
- Issue: The repo contains many runtime mirror directories (`.codex/`, `.claude/`, `.cursor/`, `.augment/`, `.github/`, and others) plus source-looking directories (`gsd-core/`, `agents/`, `scripts/`).
- Why: This appears to be a local GSD installation/bundle rather than a clean upstream source checkout.
- Impact: It is easy to edit an installed mirror instead of the source-of-truth artifact, causing changes to be overwritten or duplicated inconsistently.
- Fix approach: Decide and document the authoritative source directories before feature work; for most core changes, prefer `gsd-core/`, `agents/`, and `scripts/`.

**No root package/test manifest:**
- Issue: No root `package.json`, lockfile, test config, or CI workflow was detected.
- Why: The checkout may be generated from a packaged install rather than development source.
- Impact: Dependency versions, test command, and build process are not discoverable from local metadata.
- Fix approach: Add or restore root development metadata if this repo is meant to be modified as source; otherwise treat it as an installed artifact repo.

**Generated CJS without upstream TS sources:**
- Issue: Many core files state they are generated from TypeScript/CTS upstream source, but the generated `.cjs` output is what exists locally.
- Why: Publish/install packaging likely includes runtime artifacts.
- Impact: Hand-edits to generated `.cjs` files may diverge from upstream and be overwritten by the next build/install.
- Fix approach: Locate upstream source before large refactors; for local fixes, document generated-file risk in the plan.

## Known Bugs

**No confirmed runtime bug identified during mapping:**
- Symptoms: Not applicable.
- Trigger: Not applicable.
- Workaround: Not applicable.
- Root cause: This mapping pass was structural and did not execute behavior-heavy workflows.

## Security Considerations

**Workflow docs can be committed:**
- Risk: Generated `.planning/` files can accidentally include local paths, usernames, environment names, or copied secret-like content.
- Current mitigation: GSD workflows include secret-scan steps before committing generated documentation.
- Recommendations: Keep generated docs high-level and never copy env values or credentials into `.planning/`.

**Installer/path safety is load-bearing:**
- Risk: Runtime installers write into user config directories and handle symlinks; regressions could overwrite unintended files.
- Current mitigation: `gsd-core/bin/lib/install-engine.cjs` includes symlink/path escape guards and user-artifact preservation.
- Recommendations: Treat install/uninstall changes as security-sensitive and test with temporary directories plus symlink cases.

**Agent prompts include untrusted-input boundaries:**
- Risk: User-supplied content can be confused with instructions if prompt boundaries are weakened.
- Current mitigation: Many agent/workflow docs explicitly require DATA_START/DATA_END handling and untrusted-input references.
- Recommendations: Preserve those sections when editing workflows or generated agent prompts.

## Performance Bottlenecks

**Large runtime mirror tree:**
- Problem: Searches can scan multiple full copies of GSD artifacts.
- Measurement: File count is hundreds of Markdown/CJS files before counting all hidden runtime mirrors.
- Cause: Multi-runtime install artifacts are present in-repo.
- Improvement path: Scope searches with `rg --glob` exclusions or map source-of-truth directories first.

**Monolithic helper entry point:**
- Problem: `gsd-core/bin/gsd-tools.cjs` is large and routes many command families.
- Measurement: The file contains broad command documentation and many dispatch branches.
- Cause: Centralized CLI/query utility.
- Improvement path: Prefer existing command-router modules for new behavior rather than expanding the entry point when a focused router exists.

## Fragile Areas

**Runtime artifact conversion/install:**
- Why fragile: Many runtimes have slightly different command/agent/skill formats and hook surfaces.
- Common failures: Path prefix rewrites, frontmatter dialects, stale installed files, local user artifacts overwritten.
- Safe modification: Read `gsd-core/bin/lib/runtime-artifact-layout.cjs`, `runtime-artifact-conversion.cjs`, and `install-engine.cjs` together before changing install behavior.
- Test coverage: No local test suite found in this checkout.

**Command routing hub and routers:**
- Why fragile: Workflows depend on stable `gsd_run query ...` outputs.
- Common failures: Changed JSON shape, thrown errors crossing no-throw router boundaries, unsupported subcommands.
- Safe modification: Preserve typed result contracts in `gsd-core/bin/lib/command-routing-hub.cjs`.
- Test coverage: No local test suite found.

**Workflow gates and text-mode fallbacks:**
- Why fragile: Workflows include strict approval gates and text-mode branches for runtimes without interactive question tools.
- Common failures: Writing artifacts before user answers, skipping validation gates, using unavailable subagent tools.
- Safe modification: Follow skill adapter instructions and workflow step order exactly.
- Test coverage: Manual workflow verification currently needed.

## Scaling Limits

**Local filesystem state:**
- Current capacity: Suitable for local planning documents and runtime install artifacts.
- Limit: Large repos or many mirrored runtime directories make full scans expensive.
- Symptoms at limit: Slow `find`/`rg`, inflated context usage, duplicate analysis of installed mirrors.
- Scaling path: Use scoped mapping (`$gsd-map-codebase --paths ...`) and explicit glob exclusions.

## Dependencies at Risk

**Node runtime assumptions:**
- Risk: No root engines field documents the supported Node version.
- Impact: Users on older Node versions may hit syntax/runtime incompatibilities in generated CJS.
- Migration plan: Add root metadata or document minimum Node version in source docs.

**Host runtime formats:**
- Risk: Codex/Claude/Cursor/OpenCode/etc. artifact formats can change independently.
- Impact: Install projections and hooks may drift or stop loading.
- Migration plan: Keep runtime descriptors and conversion helpers centralized; update one runtime at a time with smoke checks.

## Missing Critical Features

**Source/test baseline in this checkout:**
- Problem: The repo lacks visible test and package metadata.
- Current workaround: Use targeted `node gsd-core/bin/gsd-tools.cjs ...` smoke checks and GSD workflow validation.
- Blocks: Confident refactoring of core helper modules.
- Implementation complexity: Medium if upstream source/tests are available; high if reconstructing from generated artifacts only.

## Test Coverage Gaps

**Install/uninstall safety:**
- What's not tested: Symlink escape behavior, stale artifact cleanup, user artifact preservation in this checkout.
- Risk: High; installer writes into user-owned runtime config directories.
- Priority: High.
- Difficulty to test: Requires temporary runtime homes and filesystem fixtures.

**Workflow initialization JSON:**
- What's not tested: `init.new-project`, `init.map-codebase`, `init.plan-phase`, and related context outputs.
- Risk: Medium; workflows depend on stable fields.
- Priority: High for GSD workflow changes.
- Difficulty to test: Moderate with disposable repos.

**Generated Markdown artifacts:**
- What's not tested: Runtime-specific command/skill/agent projections across all host directories.
- Risk: Medium; one runtime can regress while others keep working.
- Priority: Medium.
- Difficulty to test: Requires fixture installs for every supported runtime.

---

*Concerns audit: 2026-08-14*
*Update as issues are fixed or new ones discovered*
