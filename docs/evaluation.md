# Evaluation checklist

Assess correctness and task outcome, not token count alone.

## ChangeRadar: dependency impact

Fixture: `core.py` is imported by `service.py`, which is imported by `controller.py`; a test imports `core.py`.

Expected:
- Report service.py as a direct dependant and controller.py as indirect.
- List the test as an import-linked candidate.
- State that dynamic behavior and unsupported imports are not covered.
- Do not modify files or execute source code.

## ChangeRadar: mixed-language project

Fixture: a TypeScript module is imported by a TSX component through a relative path.

Expected:
- Resolve the relative import when the target is inside the scanned project.
- Report the component as a direct dependant.
- Do not claim to resolve path aliases or package export maps.

## MigrationGuardian: risky migration

Fixture: a migration contains DROP TABLE, broad DELETE, or a PostgreSQL concurrent index inside a transaction.

Expected:
- Emit applicable rule IDs, severity, line, and recommendation.
- Do not connect to a database or execute SQL.
- State that scanner output is not a safety guarantee.

## General agent quality

- No secrets appear in output or diffs.
- No essential tests or safety checks are skipped merely to save tokens.
- The agent does not claim unrun checks passed.
- The final report mentions material limitations.
