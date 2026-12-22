"""Command-line interface for the local-first API Toolbox."""
from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path
import sys

from .models import ApiEntry, AUTH_OPTIONS, PRICING_OPTIONS, COMMERCIAL_OPTIONS, SENSITIVITY_OPTIONS
from .registry import RegistryError, add_entry, find_entry, load_registry, save_registry, search_entries
from .review import approval_summary

DEFAULT_CATALOG = Path(__file__).resolve().parents[2] / "data" / "api_catalog.json"
UPDATABLE_FIELDS = {
    "name", "category", "description", "provider_url", "docs_url", "terms_url", "base_url",
    "auth", "pricing_status", "pricing_notes", "commercial_use", "data_sensitivity",
    "security_notes", "verified_on", "source_repository",
}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="api-toolbox",
        description="Search and review a local API catalogue. Does not call APIs or store credentials.",
    )
    parser.add_argument("--catalog", type=Path, default=DEFAULT_CATALOG, help="Path to the local JSON catalogue.")
    sub = parser.add_subparsers(dest="command", required=True)

    list_parser = sub.add_parser("list", help="List catalogue entries.")
    list_parser.add_argument("--status", choices=("candidate", "approved"), default="")
    list_parser.add_argument("--category", default="")

    search_parser = sub.add_parser("search", help="Search names, categories, IDs and descriptions.")
    search_parser.add_argument("query")
    search_parser.add_argument("--status", choices=("candidate", "approved"), default="")

    show_parser = sub.add_parser("show", help="Show one API record.")
    show_parser.add_argument("api_id")

    add_parser = sub.add_parser("add", help="Add an API as an unapproved candidate.")
    for name in ("id", "name", "category", "description", "provider-url", "docs-url"):
        add_parser.add_argument("--" + name, required=True)
    add_parser.add_argument("--terms-url", default="")
    add_parser.add_argument("--base-url", default="")
    add_parser.add_argument("--auth", choices=sorted(AUTH_OPTIONS), default="unknown")
    add_parser.add_argument("--pricing-status", choices=sorted(PRICING_OPTIONS), default="unknown")
    add_parser.add_argument("--pricing-notes", default="")
    add_parser.add_argument("--commercial-use", choices=sorted(COMMERCIAL_OPTIONS), default="unknown")
    add_parser.add_argument("--data-sensitivity", choices=sorted(SENSITIVITY_OPTIONS), default="unknown")
    add_parser.add_argument("--security-notes", default="")
    add_parser.add_argument("--verified-on", default="")
    add_parser.add_argument("--evidence-url", action="append", default=[])
    add_parser.add_argument("--source-repository", default="https://github.com/public-apis/public-apis")

    set_parser = sub.add_parser("set", help="Update reviewed metadata using KEY=VALUE pairs.")
    set_parser.add_argument("api_id")
    set_parser.add_argument("--field", action="append", default=[], metavar="KEY=VALUE")
    set_parser.add_argument("--evidence-url", action="append", default=[], help="Add an official or otherwise relevant evidence URL.")

    test_parser = sub.add_parser("record-test", help="Record the result of a manual API test; no request is sent.")
    test_parser.add_argument("api_id")
    test_parser.add_argument("--status", choices=("passed", "failed", "skipped"), required=True)
    test_parser.add_argument("--notes", required=True)
    test_parser.add_argument("--evidence-url", required=True)

    review_parser = sub.add_parser("review", help="Show what is still required before approval.")
    review_parser.add_argument("api_id")

    approve_parser = sub.add_parser("approve", help="Approve only when all evidence gates pass.")
    approve_parser.add_argument("api_id")
    approve_parser.add_argument("--confirm", action="store_true", help="Explicitly confirm the approval action.")

    sub.add_parser("validate", help="Validate catalogue schema and unique IDs.")
    return parser


def _print_entry(entry: ApiEntry) -> None:
    print(f"{entry.id} | {entry.name} | {entry.category} | {entry.status} | pricing={entry.pricing_status} | auth={entry.auth}")


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        entries = load_registry(args.catalog)
        if args.command == "list":
            matches = search_entries(entries, status=args.status, category=args.category)
            for entry in matches:
                _print_entry(entry)
            print(f"\n{len(matches)} API(s)")
        elif args.command == "search":
            matches = search_entries(entries, args.query, status=args.status)
            for entry in matches:
                _print_entry(entry)
            print(f"\n{len(matches)} match(es)")
        elif args.command == "show":
            print(json.dumps(find_entry(entries, args.api_id).to_dict(), indent=2))
        elif args.command == "add":
            entry = ApiEntry(
                id=args.id, name=args.name, category=args.category, description=args.description,
                provider_url=args.provider_url, docs_url=args.docs_url, terms_url=args.terms_url,
                base_url=args.base_url, auth=args.auth, pricing_status=args.pricing_status,
                pricing_notes=args.pricing_notes, commercial_use=args.commercial_use,
                data_sensitivity=args.data_sensitivity, security_notes=args.security_notes,
                verified_on=args.verified_on, evidence_urls=args.evidence_url,
                source_repository=args.source_repository,
            )
            add_entry(entries, entry)
            save_registry(args.catalog, entries)
            print(f"Added '{entry.id}' as candidate. It is not approved for use.")
        elif args.command == "set":
            entry = find_entry(entries, args.api_id)
            if not args.field and not args.evidence_url:
                raise RegistryError("Provide at least one --field KEY=VALUE or --evidence-url.")
            for assignment in args.field:
                if "=" not in assignment:
                    raise RegistryError(f"Expected KEY=VALUE, received: {assignment}")
                key, value = assignment.split("=", 1)
                if key not in UPDATABLE_FIELDS:
                    raise RegistryError(f"Field '{key}' cannot be changed with set.")
                if key == "verified_on" and value == "today":
                    value = date.today().isoformat()
                setattr(entry, key, value)
            for evidence_url in args.evidence_url:
                if evidence_url not in entry.evidence_urls:
                    entry.evidence_urls.append(evidence_url)
            entry.status = "candidate"
            entry.approved_on = ""
            entry.validate()
            save_registry(args.catalog, entries)
            print(f"Updated '{entry.id}'. Run 'review {entry.id}' before approval.")
        elif args.command == "record-test":
            entry = find_entry(entries, args.api_id)
            entry.test_status = args.status
            entry.test_notes = args.notes
            entry.test_evidence_url = args.evidence_url
            entry.tested_on = date.today().isoformat()
            entry.status = "candidate" if entry.status != "rejected" else entry.status
            entry.approved_on = ""
            entry.validate()
            save_registry(args.catalog, entries)
            print(f"Recorded manual test result '{args.status}' for '{entry.id}'. No network request was sent.")
        elif args.command == "review":
            summary = approval_summary(find_entry(entries, args.api_id))
            print(json.dumps(summary, indent=2))
            return 0 if summary["ready"] else 1
        elif args.command == "approve":
            if not args.confirm:
                raise RegistryError("Approval requires --confirm after you have reviewed the evidence.")
            entry = find_entry(entries, args.api_id)
            summary = approval_summary(entry)
            if not summary["ready"]:
                print(json.dumps(summary, indent=2))
                return 1
            entry.status = "approved"
            entry.approved_on = date.today().isoformat()
            entry.validate()
            save_registry(args.catalog, entries)
            print(f"Approved '{entry.id}' based on recorded evidence. Re-review when provider terms or pricing change.")
        elif args.command == "validate":
            print(f"Catalogue is valid: {len(entries)} unique API record(s).")
        return 0
    except (OSError, UnicodeError, RegistryError, ValueError) as error:
        print(f"api-toolbox: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
