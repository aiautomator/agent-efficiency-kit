"""Tests for API Toolbox's local catalogue and approval gates."""
from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "packages"))

from api_toolbox.cli import main as cli_main  # noqa: E402
from api_toolbox.models import ApiEntry  # noqa: E402
from api_toolbox.registry import RegistryError, add_entry, load_registry, save_registry, search_entries  # noqa: E402
from api_toolbox.review import approval_blockers  # noqa: E402


def make_entry(**overrides: object) -> ApiEntry:
    values = {
        "id": "example-api", "name": "Example API", "category": "utilities",
        "description": "Example public data API", "provider_url": "https://example.com",
        "docs_url": "https://example.com/docs", "terms_url": "https://example.com/terms",
        "base_url": "https://api.example.com", "auth": "none", "pricing_status": "free",
        "pricing_notes": "Free access stated in provider documentation.", "commercial_use": "allowed",
        "data_sensitivity": "public", "status": "candidate", "security_notes": "Public GET endpoint; no personal data sent.",
        "verified_on": "2026-12-22", "evidence_urls": ["https://example.com/docs", "https://example.com/terms"],
        "test_status": "passed", "test_notes": "Manual test returned the expected documented response.",
        "test_evidence_url": "https://example.com/docs", "tested_on": "2026-12-22",
    }
    values.update(overrides)
    return ApiEntry(**values)


class ModelValidationTests(unittest.TestCase):
    def test_rejects_http_urls(self) -> None:
        with self.assertRaisesRegex(ValueError, "HTTPS"):
            make_entry(provider_url="http://example.com")

    def test_rejects_embedded_url_credentials(self) -> None:
        with self.assertRaisesRegex(ValueError, "embedded credentials"):
            make_entry(docs_url="https://user:pass@example.com/docs")

    def test_rejects_unknown_fields_including_secret_fields(self) -> None:
        raw = make_entry().to_dict()
        raw["api_key"] = "should-never-be-stored"
        with self.assertRaisesRegex(ValueError, "Unsupported catalogue fields"):
            ApiEntry.from_dict(raw)

    def test_rejects_invalid_slug(self) -> None:
        with self.assertRaisesRegex(ValueError, "slug"):
            make_entry(id="Example API")

    def test_passed_test_requires_evidence(self) -> None:
        with self.assertRaisesRegex(ValueError, "passed test requires"):
            make_entry(test_evidence_url="", tested_on="")

    def test_approved_record_requires_approval_date(self) -> None:
        with self.assertRaisesRegex(ValueError, "approved_on"):
            make_entry(status="approved")

    def test_rejects_conflicting_noncommercial_and_commercial_metadata(self) -> None:
        with self.assertRaisesRegex(ValueError, "cannot be marked as commercially allowed"):
            make_entry(pricing_status="free_noncommercial", commercial_use="allowed")


class RegistryTests(unittest.TestCase):
    def test_round_trip_json_catalogue(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "catalog.json"
            save_registry(path, [make_entry()])
            loaded = load_registry(path)
            self.assertEqual([entry.id for entry in loaded], ["example-api"])

    def test_missing_catalogue_is_empty(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            self.assertEqual(load_registry(Path(temp) / "missing.json"), [])

    def test_rejects_duplicate_ids(self) -> None:
        with self.assertRaisesRegex(RegistryError, "already exists"):
            entries = [make_entry()]
            add_entry(entries, make_entry())

    def test_rejects_duplicate_ids_in_json(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "catalog.json"
            path.write_text(json.dumps({"schema_version": 1, "entries": [make_entry().to_dict(), make_entry().to_dict()]}), encoding="utf-8")
            with self.assertRaisesRegex(RegistryError, "duplicate"):
                load_registry(path)

    def test_refuses_symlink_catalogue(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            target = root / "target.json"
            target.write_text('{"schema_version": 1, "entries": []}', encoding="utf-8")
            link = root / "link.json"
            link.symlink_to(target)
            with self.assertRaisesRegex(RegistryError, "symbolic-link"):
                load_registry(link)

    def test_search_and_filters(self) -> None:
        entries = [make_entry(), make_entry(id="other-api", name="Other", category="media", description="Entertainment metadata")]
        self.assertEqual([e.id for e in search_entries(entries, "example")], ["example-api"])
        self.assertEqual([e.id for e in search_entries(entries, category="media")], ["other-api"])


class ApprovalTests(unittest.TestCase):
    def test_complete_candidate_has_no_blockers(self) -> None:
        self.assertEqual(approval_blockers(make_entry()), [])

    def test_unknown_and_missing_evidence_block_approval(self) -> None:
        entry = make_entry(auth="unknown", pricing_status="unknown", commercial_use="unknown", terms_url="", security_notes="", test_status="not_tested", evidence_urls=[])
        blockers = approval_blockers(entry)
        self.assertGreaterEqual(len(blockers), 7)

    def test_restricted_commercial_use_blocks_general_approval(self) -> None:
        self.assertTrue(any("restricted or prohibited" in item for item in approval_blockers(make_entry(commercial_use="restricted"))))


class CliTests(unittest.TestCase):
    def test_list_and_search_default_catalogue(self) -> None:
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = cli_main(["--catalog", str(ROOT / "data" / "api_catalog.json"), "search", "weather"])
        self.assertEqual(code, 0)
        self.assertIn("open-meteo", output.getvalue())

    def test_add_starts_as_candidate(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "catalog.json"
            output = io.StringIO()
            args = ["--catalog", str(path), "add", "--id", "demo-api", "--name", "Demo API", "--category", "demo", "--description", "A demo API", "--provider-url", "https://demo.example", "--docs-url", "https://demo.example/docs"]
            with contextlib.redirect_stdout(output):
                code = cli_main(args)
            self.assertEqual(code, 0)
            self.assertEqual(load_registry(path)[0].status, "candidate")

    def test_approve_requires_explicit_confirmation(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "catalog.json"
            save_registry(path, [make_entry()])
            with contextlib.redirect_stderr(io.StringIO()):
                code = cli_main(["--catalog", str(path), "approve", "example-api"])
            self.assertEqual(code, 2)
            self.assertEqual(load_registry(path)[0].status, "candidate")

    def test_approve_fails_when_restricted(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "catalog.json"
            save_registry(path, [make_entry(commercial_use="restricted")])
            with contextlib.redirect_stdout(io.StringIO()):
                code = cli_main(["--catalog", str(path), "approve", "example-api", "--confirm"])
            self.assertEqual(code, 1)
            self.assertEqual(load_registry(path)[0].status, "candidate")

    def test_record_test_does_not_send_network_request(self) -> None:
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "catalog.json"
            save_registry(path, [make_entry(test_status="not_tested", test_notes="", test_evidence_url="", tested_on="")])
            with contextlib.redirect_stdout(io.StringIO()):
                code = cli_main(["--catalog", str(path), "record-test", "example-api", "--status", "passed", "--notes", "Manual check passed", "--evidence-url", "https://example.com/docs"])
            self.assertEqual(code, 0)
            self.assertEqual(load_registry(path)[0].test_status, "passed")


if __name__ == "__main__":
    unittest.main()
