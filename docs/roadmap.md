# Roadmap

This roadmap describes intended work and current maturity. A module is not called released until its implementation, tests, documentation, and CI checks are complete.

## Release 1.0 — Foundation

**Status: Foundation published; validation workflow added.**

- [x] Three portable instruction skills: Agent Efficiency, Focused Debugging, Surgical Code Changes.
- [x] MIT licence, security policy, contribution guidance, and compatibility notes.
- [x] Canonical discoverable `skills/` layout.
- [x] Project principles, architecture, and release checklist.
- [x] Skill metadata validator and validator unit tests.
- [x] GitHub Actions runs validation and unit tests.

## Release 1.1 — MigrationGuardian

**Status: Experimental local MVP implemented; automated checks pending.**

Target: local, read-only static review of MySQL and PostgreSQL migration files. No database connection, driver, credential, network call, paid API, or SQL execution is required.

Implemented initial checks:
- Critical: DROP TABLE, DROP DATABASE/SCHEMA, TRUNCATE.
- Low: DROP TEMPORARY TABLE.
- High: DELETE/UPDATE without WHERE; selected column/constraint drops.
- Medium: selected column type changes.
- MySQL-specific: FOREIGN_KEY_CHECKS disabled; selected DDL implicit-commit warnings inside tracked transactions.
- PostgreSQL-specific: trigger/replication-role safeguards disabled; regular index build write-lock warning; CREATE INDEX CONCURRENTLY inside a tracked transaction.
- Text/JSON reports, line numbers, remediation guidance, and configurable failure threshold.

Implemented safeguards:
- [x] Separate MySQL and PostgreSQL adapter logic.
- [x] SQL lexer masks common comments and quoted literals, including PostgreSQL dollar-quoted bodies; MySQL hash comments are dialect-specific.
- [x] Tracks transaction boundaries and does not treat ROLLBACK TO SAVEPOINT as transaction completion.
- [x] Local file scanner skips symlinked migration files discovered under a directory and refuses an explicitly supplied symlink.
- [x] No database connection and no SQL execution.

Initial release gates:
- [x] Dialect adapters and local CLI.
- [x] Fixture-based unit tests for core rules, dialect behavior, CLI, and safety edges.
- [ ] New GitHub Actions run passes on the final implementation commit.
- [ ] Review false-positive and false-negative cases against more real migration fixtures.
- [ ] Add dialect/version compatibility notes and expand parser confidence handling.

Out of scope for this MVP: schema diffing, live database introspection, automatic SQL execution, full dependency graph analysis, RLS policy review, rollback generation, and a guarantee of migration safety.

## Release 1.2 — ChangeRadar and ProofOfWork

**Status: Planned.**

ChangeRadar:
- Map relevant files, symbols, callers, tests, API contracts, and data dependencies.
- Separate proven impact from possible impact.
- Identify missing evidence and uncertainty before edits.

ProofOfWork:
- Record changed files and exact verification commands.
- Capture actual test/build/lint outcomes.
- Distinguish passed, failed, skipped, and not-run checks.
- Produce a compact evidence receipt without claiming that checks ran when they did not.

Release gate: reproducible repository fixtures and tests for incomplete or misleading evidence.

## Release 1.3 — SkillShield and SecretSafe

**Status: Planned.**

SkillShield:
- Statically inspect skill instructions, scripts, and referenced files.
- Flag suspicious commands, credential access, hidden prompt instructions, risky network behavior, and obfuscated content.
- Explain findings with file and line references.
- Never execute scanned content.

SecretSafe:
- Detect common credential and secret patterns in logs and text.
- Redact values while preserving diagnostic context.
- Offer a local-only workflow and test cases for false positives and false negatives.

Release gate: benign and malicious fixtures, redaction tests, clear severity definitions, and explicit scanner limitations.

## Release 1.4 — EnvironmentDoctor and AgentHandoff Pro

**Status: Planned.**

EnvironmentDoctor:
- Diagnose runtime versions, missing tools, dependency state, port conflicts, and common configuration failures.
- Propose small repairs and verify after approval.
- Never run destructive cleanup or silently change global system configuration.

AgentHandoff Pro:
- Save portable project checkpoints with goals, decisions, current state, changed files, verified checks, blockers, and next steps.
- Avoid including secrets or unnecessary source-code dumps.
- Support handoff between compatible agents through plain-text files.

Release gate: isolated test environments, safe repair previews, and schema/versioned handoff fixtures.

## Out of scope for the initial releases

- Hosted SaaS dependencies.
- Mandatory LLM API calls.
- Automatic execution of untrusted third-party skills.
- Silent production database changes.
- Claims of guaranteed token savings or guaranteed security.

## How to influence the roadmap

Open a GitHub issue with the user problem, a concrete example, expected behavior, and why existing tools do not meet the need. Proposed modules may change as we learn from users and maintainers.
