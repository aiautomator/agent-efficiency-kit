"""Structured data models for ChangeRadar."""
from __future__ import annotations
from dataclasses import asdict, dataclass

@dataclass(frozen=True)
class ImportReference:
    importer: str
    imported_file: str
    line: int
    specifier: str

@dataclass(frozen=True)
class RiskFlag:
    category: str
    severity: str
    reason: str
    def to_dict(self) -> dict[str, str]:
        return asdict(self)

@dataclass(frozen=True)
class TargetImpact:
    target: str
    direct_dependants: tuple[str, ...]
    indirect_dependants: tuple[str, ...]
    related_tests: tuple[dict[str, str], ...]
    risk_flags: tuple[RiskFlag, ...]

    def to_dict(self) -> dict[str, object]:
        return {
            "target": self.target,
            "direct_dependants": list(self.direct_dependants),
            "indirect_dependants": list(self.indirect_dependants),
            "related_tests": list(self.related_tests),
            "risk_flags": [flag.to_dict() for flag in self.risk_flags],
        }

@dataclass(frozen=True)
class ChangeReport:
    root: str
    targets: tuple[TargetImpact, ...]
    scanned_files: int
    parsed_python_files: int
    scanned_javascript_files: int
    parse_errors: tuple[dict[str, str], ...]
    read_only: bool = True

    def to_dict(self) -> dict[str, object]:
        return {
            "tool": "ChangeRadar",
            "root": self.root,
            "read_only": self.read_only,
            "coverage": {
                "scanned_files": self.scanned_files,
                "parsed_python_files": self.parsed_python_files,
                "scanned_javascript_files": self.scanned_javascript_files,
                "parse_errors": list(self.parse_errors),
            },
            "targets": [target.to_dict() for target in self.targets],
            "limitations": [
                "Static import analysis only; dynamic imports, reflection, dependency injection, generated code, and runtime behavior may be missed.",
                "JavaScript/TypeScript imports are extracted with text patterns, not a full language parser.",
                "Path aliases, package export maps, and arbitrary module resolution are not currently resolved.",
                "Test suggestions are candidates, not proof of test coverage.",
                "A low-impact report does not prove a change is safe.",
            ],
        }
