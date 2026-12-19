# Architecture

Agent Efficiency Kit is a modular, local-first toolkit for AI coding agents and software developers.

## Repository layout

```text
skills/<skill-name>/SKILL.md
packages/migration_guardian/  # local SQL migration scanner
packages/change_radar/        # local import-impact scanner
scripts/                      # CLI entry points and validators
tests/                        # standard-library unit tests
docs/
.github/workflows/
```

## ChangeRadar MVP

- `scanner.py`: source collection, Python AST import analysis, conservative JS/TS import extraction, reverse dependency traversal, test candidates, and path-risk cues.
- `models.py`: structured imports, risks, impact summaries, and scan coverage.
- `cli.py`: text/JSON reporting and optional impact/risk exit gates.
- `scripts/change_radar.py`: repository-local entry point.

It supports Python source files and relative JS/TS import paths. It does not execute code, modify the repository, use package managers, or access the network.

## MigrationGuardian MVP

- `sql_lexer.py`: conservative SQL statement splitter with comment/string masking.
- `adapters.py`: shared rules plus MySQL and PostgreSQL-specific checks.
- `models.py`: findings and report data structures.
- `scanner.py`: read-only analysis API.
- `cli.py`: text/JSON reporting and severity-based exit status.
- `scripts/migration_guardian.py`: repository-local entry point.

The MVP reads local SQL files only. It has no database drivers, credentials, network calls, or SQL execution functionality.

## Runtime and dependencies

- Instruction-only skills require no runtime.
- MigrationGuardian and ChangeRadar use Python 3.10+ and the standard library only.
- The core project does not require a paid model API.
- Local tools remain local by default.

## Safety boundaries

- Static analysis must not execute scanned scripts, SQL, or project code.
- File modifications and repairs must preview planned changes.
- Destructive or production-impacting actions require explicit confirmation.
- Secret detection output should show finding type and location, not the secret value.
- Database checks begin read-only; no live database connection is part of MigrationGuardian's MVP.
- ChangeRadar's impact map is approximate and should show parse/read errors and unsupported behavior.
- If a scan is incomplete or a construct is not understood, report the limitation rather than implying full coverage.

## Integration model

The canonical source of portable skills is `skills/<name>/SKILL.md`. Installers and adapters map folders into host-specific discovery directories. The host controls discovery and invocation; Agent Efficiency Kit does not promise identical behavior across all agents.
