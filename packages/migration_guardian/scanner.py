"""Public scanning API for MigrationGuardian."""
from __future__ import annotations

from .adapters import get_adapter
from .models import ScanReport
from .sql_lexer import split_sql


def scan_sql(source: str, dialect: str, *, files_scanned: int = 1) -> ScanReport:
    """Analyze SQL text without connecting to or modifying a database."""
    adapter = get_adapter(dialect)
    statements = split_sql(source, adapter.name)
    findings = adapter.analyze(statements)
    findings.sort(
        key=lambda item: (
            item.line,
            {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}[item.severity],
            item.rule_id,
        )
    )
    return ScanReport(
        dialect=adapter.name,
        files_scanned=files_scanned,
        statements_scanned=len(statements),
        findings=tuple(findings),
        read_only=True,
    )
