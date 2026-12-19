# Architecture

Agent Efficiency Kit is a modular, local-first toolkit for AI coding agents and software developers.

## Repository layout

```text
skills/
  <skill-name>/
    SKILL.md
packages/
  migration_guardian/   # local Python scanner package
scripts/                 # thin command-line entry points and validators
tests/                   # standard-library unit tests and fixtures
adapters/                # future host-specific integrations, when implemented
docs/
.github/workflows/
```

Only directories with maintained files are added. No empty placeholders are required.

## MigrationGuardian MVP

- `sql_lexer.py`: conservatively splits SQL statements while masking common comments and quoted literals.
- `adapters.py`: shared rules plus MySQL and PostgreSQL-specific checks.
- `models.py`: findings and report data structures.
- `scanner.py`: read-only analysis API.
- `cli.py`: text/JSON command-line reporting and severity-based exit status.
- `scripts/migration_guardian.py`: repository-local entry point.

The MVP reads local SQL files only. It has no database drivers, credentials, network calls, or execution functionality.

## Skill contract

Every published skill must:
1. Use a lowercase, hyphen-separated directory name.
2. Include `SKILL.md` with matching `name` and useful `description` frontmatter.
3. Explain when it should and should not be used.
4. State assumptions, inputs, expected outputs, and limitations.
5. Prefer bounded, reviewable operations.
6. Keep vendor-specific behavior outside shared instructions where possible.
7. Include tests or reproducible evaluation scenarios appropriate to its behavior.

## Runtime and dependencies

- Instruction-only skills require no runtime.
- Current MigrationGuardian uses Python 3.10+ and the standard library only.
- The core project does not require a paid model API.
- Local tools should remain local by default. Network access must be explicit and documented for any future feature that needs it.

## Safety boundaries

- Static analysis must not execute scanned scripts or SQL.
- File modifications and repairs must preview planned changes.
- Destructive or production-impacting actions require explicit confirmation.
- Secret detection output should show finding type and location, not the secret value.
- Database checks begin read-only; no live database connection is part of MigrationGuardian's current MVP.
- If a scan is incomplete or a construct is not understood, report the limitation rather than implying full coverage.

## Integration model

The canonical source of portable skills is `skills/<name>/SKILL.md`. Installers and adapters map folders into host-specific discovery directories. The host controls discovery and invocation; Agent Efficiency Kit does not promise identical behavior across all agents.
