# Roadmap

This roadmap describes intended work, not completed capabilities. Status changes only when implementation, tests, and documentation are merged.

## Release 1.0 — Foundation

**Status: Foundation baseline present; hardening in progress.**

- [x] Three portable instruction skills: Agent Efficiency, Focused Debugging, Surgical Code Changes.
- [x] MIT licence, security policy, contribution guidance, and compatibility notes.
- [x] Automated skill metadata validation.
- [ ] Add validator unit tests and run them in CI.
- [ ] Establish canonical discoverable `skills/` layout.
- [ ] Publish explicit project principles, architecture, and release gates.

## Release 1.1 — MigrationGuardian

**Status: Planned.**

Initial focus: PostgreSQL and Supabase migration review.

Candidate checks:
- Destructive table, column, type, and data operations.
- Missing or risky foreign-key indexes.
- Constraint and dependency ordering.
- Row Level Security policy gaps and unintended broad access.
- Potential table locks, long-running operations, and downtime.
- Rollback feasibility and migration reversibility.

Release gate: fixture-based tests for safe, risky, and ambiguous migrations. The first version must be read-only and must not apply SQL.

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

- A hosted SaaS dependency.
- Mandatory LLM API calls.
- Automatic execution of untrusted third-party skills.
- Silent production database changes.
- Claims of guaranteed token savings or guaranteed security.

## How to influence the roadmap

Open a GitHub issue with the user problem, a concrete example, expected behavior, and why existing tools do not meet the need. Proposed modules may change as we learn from users and maintainers.
