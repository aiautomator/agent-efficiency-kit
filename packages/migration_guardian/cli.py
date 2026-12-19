"""Command-line interface for the local MigrationGuardian scanner."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

from .scanner import scan_sql

SEVERITY_ORDER = {"critical": 0, "high": 1, "medium": 2, "low": 3}


def collect_sql_files(paths: list[Path]) -> list[Path]:
    found: list[Path] = []
    for path in paths:
        if path.is_symlink():
            raise ValueError(f"Refusing to scan symbolic link: {path}")
        if not path.exists():
            raise FileNotFoundError(f"Path does not exist: {path}")
        if path.is_file():
            if path.suffix.lower() == ".sql":
                found.append(path)
            else:
                raise ValueError(f"Not a .sql file: {path}")
        elif path.is_dir():
            for candidate in sorted(path.rglob("*.sql")):
                if candidate.is_symlink():
                    continue
                if candidate.is_file():
                    found.append(candidate)
        else:
            raise ValueError(f"Unsupported path: {path}")
    unique: dict[Path, None] = {}
    for item in found:
        unique[item.resolve()] = None
    return list(unique)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="migration-guardian",
        description="Locally scan MySQL or PostgreSQL SQL migration files. No database connection or SQL execution.",
    )
    parser.add_argument("--dialect", required=True, choices=("mysql", "postgresql"), help="SQL dialect for dialect-specific checks.")
    parser.add_argument("--format", choices=("text", "json"), default="text", help="Output format.")
    parser.add_argument("--fail-on", choices=("critical", "high", "medium", "low", "never"), default="never", help="Exit with status 1 when a finding at this severity or above is present.")
    parser.add_argument("paths", nargs="+", type=Path, help="SQL files or directories to scan.")
    args = parser.parse_args(argv)

    try:
        files = collect_sql_files(args.paths)
        if not files:
            raise ValueError("No .sql files found in the supplied paths.")
        all_findings = []
        statements = 0
        for file_path in files:
            source = file_path.read_text(encoding="utf-8")
            report = scan_sql(source, args.dialect)
            statements += report.statements_scanned
            all_findings.extend((file_path, finding) for finding in report.findings)

        summary = {
            "dialect": args.dialect,
            "files_scanned": len(files),
            "statements_scanned": statements,
            "read_only": True,
            "findings": [{**finding.to_dict(), "file": str(file_path)} for file_path, finding in all_findings],
        }
        if args.format == "json":
            print(json.dumps(summary, indent=2))
        else:
            print(f"MigrationGuardian | {args.dialect} | READ-ONLY")
            print(f"Files: {len(files)} | Statements: {statements} | Findings: {len(all_findings)}")
            for file_path, finding in all_findings:
                print(f"\n{finding.severity.upper()} {finding.rule_id} — {file_path}:{finding.line}")
                print(f"  {finding.title}: {finding.message}")
                print(f"  Recommendation: {finding.recommendation}")
            if not all_findings:
                print("\nNo configured rules were triggered. This is not proof that the migration is safe.")

        if args.fail_on == "never":
            return 0
        threshold = SEVERITY_ORDER[args.fail_on]
        has_blocking = any(SEVERITY_ORDER[finding.severity] <= threshold for _, finding in all_findings)
        return 1 if has_blocking else 0
    except (OSError, UnicodeError, ValueError) as error:
        print(f"migration-guardian: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
