"""CLI for ChangeRadar local static impact analysis."""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import sys

from .scanner import analyze_changes

def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="change-radar",
        description="Read-only local import-impact analysis for Python and JavaScript/TypeScript projects.",
    )
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Project root (defaults to current directory).")
    parser.add_argument("--format", choices=("text", "json"), default="text", help="Output format.")
    parser.add_argument("--fail-on-impact", action="store_true", help="Exit 1 when any target has direct or indirect dependants.")
    parser.add_argument("--fail-on-risk", action="store_true", help="Exit 1 when any target has a high or medium path-based risk flag.")
    parser.add_argument("targets", nargs="+", type=Path, help="Files proposed for change, relative to --root or absolute within it.")
    args = parser.parse_args(argv)

    try:
        report = analyze_changes(args.root, args.targets)
    except (OSError, ValueError) as exc:
        print(f"change-radar: {exc}", file=sys.stderr)
        return 2

    if args.format == "json":
        print(json.dumps(report.to_dict(), indent=2))
    else:
        print("ChangeRadar | READ-ONLY STATIC ANALYSIS")
        print(f"Root: {report.root}")
        print(
            f"Scanned files: {report.scanned_files} | Python: {report.parsed_python_files} "
            f"| JavaScript/TypeScript: {report.scanned_javascript_files} | Parse/read errors: {len(report.parse_errors)}"
        )
        for impact in report.targets:
            print(f"\nTARGET {impact.target}")
            print(f"  Direct dependants ({len(impact.direct_dependants)}):")
            for path in impact.direct_dependants:
                print(f"    - {path}")
            print(f"  Indirect dependants ({len(impact.indirect_dependants)}):")
            for path in impact.indirect_dependants:
                print(f"    - {path}")
            print(f"  Related test candidates ({len(impact.related_tests)}):")
            for test in impact.related_tests:
                print(f"    - {test['file']} [{test['match']}]")
            print("  Risk flags:")
            if impact.risk_flags:
                for flag in impact.risk_flags:
                    print(f"    - {flag.severity.upper()} {flag.category}: {flag.reason}")
            else:
                print("    - No configured path-based risk flags.")
        if report.parse_errors:
            print("\nFiles that could not be fully analyzed:")
            for error in report.parse_errors:
                print(f"  - {error['file']}: {error['error']}")
        print("\nNote: Static import analysis is incomplete by design. No findings do not prove a change is safe.")
    
    has_impact = any(item.direct_dependants or item.indirect_dependants for item in report.targets)
    has_risk = any(flag.severity in {"high", "medium"} for item in report.targets for flag in item.risk_flags)
    if args.fail_on_impact and has_impact:
        return 1
    if args.fail_on_risk and has_risk:
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
