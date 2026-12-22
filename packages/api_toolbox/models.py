"""Data model and validation for the local API catalogue."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import date
import re
from typing import Any
from urllib.parse import urlsplit

AUTH_OPTIONS = {"none", "api_key", "oauth", "other", "unknown"}
PRICING_OPTIONS = {"free", "free_tier", "free_noncommercial", "paid", "commercial_quote", "unknown"}
COMMERCIAL_OPTIONS = {"allowed", "restricted", "prohibited", "unknown"}
SENSITIVITY_OPTIONS = {"public", "personal", "sensitive", "unknown"}
STATUS_OPTIONS = {"candidate", "approved"}
TEST_OPTIONS = {"not_tested", "passed", "failed", "skipped"}
ID_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")

# Deliberately narrow: API secrets must never be part of catalogue records.
ALLOWED_FIELDS = {
    "id", "name", "category", "description", "provider_url", "docs_url",
    "terms_url", "base_url", "auth", "pricing_status", "pricing_notes",
    "commercial_use", "data_sensitivity", "status", "security_notes",
    "verified_on", "evidence_urls", "test_status", "test_notes",
    "test_evidence_url", "tested_on", "approved_on", "source_repository",
}
TEXT_FIELDS = ALLOWED_FIELDS - {"evidence_urls"}


@dataclass(slots=True)
class ApiEntry:
    id: str
    name: str
    category: str
    description: str
    provider_url: str
    docs_url: str
    terms_url: str = ""
    base_url: str = ""
    auth: str = "unknown"
    pricing_status: str = "unknown"
    pricing_notes: str = ""
    commercial_use: str = "unknown"
    data_sensitivity: str = "unknown"
    status: str = "candidate"
    security_notes: str = ""
    verified_on: str = ""
    evidence_urls: list[str] = field(default_factory=list)
    test_status: str = "not_tested"
    test_notes: str = ""
    test_evidence_url: str = ""
    tested_on: str = ""
    approved_on: str = ""
    source_repository: str = "https://github.com/public-apis/public-apis"

    def __post_init__(self) -> None:
        self.validate()

    @classmethod
    def from_dict(cls, raw: dict[str, Any]) -> "ApiEntry":
        if not isinstance(raw, dict):
            raise ValueError("Each catalogue entry must be a JSON object.")
        unknown = sorted(set(raw) - ALLOWED_FIELDS)
        if unknown:
            raise ValueError(f"Unsupported catalogue fields: {', '.join(unknown)}")
        try:
            return cls(**raw)
        except TypeError as exc:
            raise ValueError(f"Invalid catalogue entry fields: {exc}") from exc

    def validate(self) -> None:
        if not isinstance(self.id, str) or not ID_PATTERN.fullmatch(self.id):
            raise ValueError("id must be a lowercase hyphen-separated slug (for example: open-meteo).")
        for field_name in TEXT_FIELDS:
            value = getattr(self, field_name)
            if not isinstance(value, str):
                raise ValueError(f"{field_name} must be a string.")
        for field_name in ("name", "category", "description", "provider_url", "docs_url"):
            if not getattr(self, field_name).strip():
                raise ValueError(f"{field_name} must be a non-empty string.")
        for field_name in ("provider_url", "docs_url", "terms_url", "base_url", "test_evidence_url", "source_repository"):
            value = getattr(self, field_name)
            if value:
                validate_https_url(value, field_name)
        if self.auth not in AUTH_OPTIONS:
            raise ValueError(f"auth must be one of: {', '.join(sorted(AUTH_OPTIONS))}.")
        if self.pricing_status == "free_noncommercial" and self.commercial_use == "allowed":
            raise ValueError("free_noncommercial pricing cannot be marked as commercially allowed.")
        if self.pricing_status not in PRICING_OPTIONS:
            raise ValueError(f"pricing_status must be one of: {', '.join(sorted(PRICING_OPTIONS))}.")
        if self.commercial_use not in COMMERCIAL_OPTIONS:
            raise ValueError(f"commercial_use must be one of: {', '.join(sorted(COMMERCIAL_OPTIONS))}.")
        if self.data_sensitivity not in SENSITIVITY_OPTIONS:
            raise ValueError(f"data_sensitivity must be one of: {', '.join(sorted(SENSITIVITY_OPTIONS))}.")
        if self.status not in STATUS_OPTIONS:
            raise ValueError(f"status must be one of: {', '.join(sorted(STATUS_OPTIONS))}.")
        if self.test_status not in TEST_OPTIONS:
            raise ValueError(f"test_status must be one of: {', '.join(sorted(TEST_OPTIONS))}.")
        if not isinstance(self.evidence_urls, list) or any(not isinstance(url, str) for url in self.evidence_urls):
            raise ValueError("evidence_urls must be a list of HTTPS URLs.")
        for url in self.evidence_urls:
            validate_https_url(url, "evidence_urls entry")
        for field_name in ("verified_on", "tested_on", "approved_on"):
            value = getattr(self, field_name)
            if value:
                try:
                    date.fromisoformat(value)
                except ValueError as exc:
                    raise ValueError(f"{field_name} must use YYYY-MM-DD format.") from exc
        if self.test_status == "passed" and not (self.test_notes.strip() and self.tested_on and self.test_evidence_url):
            raise ValueError("A passed test requires test_notes, tested_on, and test_evidence_url.")
        if self.status == "approved" and not self.approved_on:
            raise ValueError("Approved entries must include approved_on.")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def validate_https_url(value: str, field_name: str) -> None:
    """Reject credentials, non-HTTPS schemes, missing hosts, and control chars."""
    if any(ord(char) < 32 for char in value):
        raise ValueError(f"{field_name} contains control characters.")
    parsed = urlsplit(value)
    if parsed.scheme != "https" or not parsed.hostname:
        raise ValueError(f"{field_name} must be an absolute HTTPS URL.")
    if parsed.username or parsed.password:
        raise ValueError(f"{field_name} must not contain embedded credentials.")
    if parsed.port and not (1 <= parsed.port <= 65535):
        raise ValueError(f"{field_name} contains an invalid port.")
