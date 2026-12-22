# Roadmap

This roadmap describes intended work and current maturity. A module is not called released until its implementation, tests, documentation, and CI checks are complete.

## Release 1.0 — Foundation

**Status: Foundation published; validation workflow operational.**
- [x] Three portable instruction skills: Agent Efficiency, Focused Debugging, Surgical Code Changes.
- [x] MIT licence, security policy, contribution guidance, and compatibility notes.
- [x] Canonical discoverable `skills/` layout.
- [x] Project principles, architecture, and release checklist.
- [x] Skill metadata validator and validator unit tests.
- [x] GitHub Actions runs validation and unit tests.

## Release 1.1 — MigrationGuardian

**Status: Experimental local MVP; initial CI passed.**

Target: local, read-only static review of MySQL and PostgreSQL migration files. No database connection, driver, credential, network call, paid API, or SQL execution is required.

Implemented checks include selected destructive table/schema operations, TRUNCATE, broad UPDATE/DELETE, selected ALTER TABLE changes, MySQL foreign-key-check disabling and DDL implicit-commit warnings, and PostgreSQL trigger/index checks.

Limitations: conservative pattern-based analysis; not a full SQL parser, schema-diff engine, live database inspector, or safety guarantee. More engine-version fixtures and false-positive/false-negative review are needed.

## Release 1.2 — ChangeRadar

**Status: Experimental local MVP; initial CI passed (59 repository tests across 5 skill validations).**

Target: help an agent understand likely code impact before editing.

Implemented:
- Python imports parsed with the standard-library AST.
- Relative JavaScript/TypeScript imports, re-exports, side-effect imports, and literal `require()` paths using text patterns.
- Direct and transitive reverse dependency relationships.
- Related test candidates from import edges or a labelled filename/content heuristic.
- Path-based risk cues for database/migration, security/authentication, API/route, configuration, and dependency files.
- Parse/read error reporting, JSON/text output, and optional non-zero exit for impact/risk findings.
- Local read-only operation; no repository writes, code execution, package installation, network calls, or paid APIs.

Limitations: not a compiler, language server, type checker, call graph, package-manager resolver, or runtime tracer. TypeScript path aliases, package export maps, arbitrary dynamic imports, reflection, dependency injection, generated code, and some Python package layouts are not resolved. JS/TS extraction can miss syntax or match text inside comments/strings. Test candidates are not proof of coverage.

Release gates:
- [x] Local CLI and portable agent skill.
- [x] Python and JavaScript/TypeScript import analysis.
- [x] Direct/transitive impact and test-candidate reporting.
- [x] Fixture-based unit tests for supported behavior and safety boundaries.
- [x] GitHub Actions run passes on the implementation commit.
- [ ] Add larger real-world monorepo fixtures and evaluate false positives/negatives.
- [ ] Add path-alias and package-boundary configuration if justified by fixtures.


## Release 1.x Add-on — API Toolbox

**Status: Experimental local MVP; implementation and focused tests prepared for CI review.**

Target: help developers turn API discoveries into a small, evidence-backed catalogue rather than treating every directory listing as a vetted integration.

Implemented:
- Versioned local JSON catalogue with unique API IDs.
- Offline list, category filter, search, detail, add, and validation commands.
- Review metadata for official docs, terms, authentication, pricing, commercial-use rights, data sensitivity, security notes, verification date, and evidence links.
- Manual test-result recording that does not itself send network requests.
- Explicit approval gate requiring evidence and a successful recorded test.
- Refusal to approve entries marked restricted/prohibited for general commercial reuse.
- HTTPS-only metadata links, rejection of embedded URL credentials and unknown fields, duplicate-ID checks, atomic local writes, and symlink refusal.
- No API credentials in the schema, no network calls, no SDK/MCP installation, and no third-party code execution.

Starter entries (Open-Meteo, NASA POWER, NHTSA vPIC) remain candidates. Open-Meteo's free endpoint is explicitly non-commercial; do not use it in paid or ad-supported products without a suitable commercial licence. NASA POWER and NHTSA vPIC require further terms/commercial-use review.

Limitations: API Toolbox is a local evidence register, not a live API tester, uptime monitor, crawler, legal opinion, or security certification. Manual test results are user-recorded. Provider terms, pricing, rate limits, authentication and availability can change and must be rechecked before production use.

Release gates:
- [x] Local CLI and portable agent skill.
- [x] Catalogue schema, CRUD-lite workflow, search/filter and approval blockers.
- [x] Security boundary tests and starter catalogue.
- [x] Focused API Toolbox unit tests pass locally.
- [ ] Full repository CI passes on the feature branch.
- [ ] Test installation with supported Antigravity/GitHub CLI versions.
- [ ] Add more real-world APIs only after official terms, pricing and commercial-use evidence is reviewed.

## Release 1.3 — ProofOfWork and SkillShield

**Status: Planned.**

ProofOfWork records changed files and exact verification commands, captures actual outcomes, distinguishes passed/failed/skipped/not-run, and creates evidence receipts without false claims.

SkillShield statically inspects skill instructions and scripts for suspicious commands, credential access, hidden prompt instructions, risky network behavior, and obfuscation. It never executes scanned content.

## Release 1.4 — SecretSafe and EnvironmentDoctor

**Status: Planned.**

SecretSafe detects and redacts secrets in logs and text using local-only workflows. EnvironmentDoctor diagnoses runtime versions, missing tools, dependencies, port conflicts, and common configuration failures, then proposes reviewed repairs.

## Release 1.5 — AgentHandoff Pro

**Status: Planned.**

Portable project checkpoints contain goals, decisions, current state, changed files, verified checks, blockers, and next steps without exposing secrets or dumping unnecessary source code.

## Out of scope for initial releases

- Hosted SaaS dependencies or mandatory LLM API calls.
- Automatic execution of untrusted third-party skills.
- Silent production/database changes.
- Claims of guaranteed token savings or security.

Open a GitHub issue with a concrete user problem, expected behavior, and why existing tools do not meet the need.
