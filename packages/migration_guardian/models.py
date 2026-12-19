"""Data structures shared by MigrationGuardian."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Literal

Severity = Literal["critical", "high", "medium", "low", "info"]


@dataclass(frozen=True)
class Finding:
    rule_id: str
    severity: Severity
    title: str
    message: str
    recommendation: str
    line: int
    dialect: str

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


@dataclass(frozen=True)
class ScanReport:
    dialect: str
    files_scanned: int
    statements_scanned: int
    findings: tuple[Finding, ...]
    read_only: bool = True

    def to_dict(self) -> dict[str, object]:
        return {
            "dialect": self.dialect,
            "files_scanned": self.files_scanned,
            "statements_scanned": self.statements_scanned,
            "read_only": self.read_only,
            "findings": [finding.to_dict() for finding in self.findings],
            "summary": {
                severity: sum(1 for finding in self.findings if finding.severity == severity)
                for severity in ("critical", "high", "medium", "low", "info")
            },
        }
