"""Evidence-based approval gate for catalogue entries."""
from __future__ import annotations

from .models import ApiEntry


def approval_blockers(entry: ApiEntry) -> list[str]:
    blockers: list[str] = []
    if not entry.docs_url:
        blockers.append("Official API documentation URL is missing.")
    if not entry.terms_url:
        blockers.append("Official terms or usage-policy URL is missing.")
    if entry.auth == "unknown":
        blockers.append("Authentication requirements have not been verified.")
    if entry.pricing_status == "unknown":
        blockers.append("Pricing/free-tier status has not been verified.")
    if entry.commercial_use == "unknown":
        blockers.append("Commercial-use permissions have not been verified.")
    if entry.data_sensitivity == "unknown":
        blockers.append("Data sensitivity has not been classified.")
    if not entry.security_notes.strip():
        blockers.append("Security review notes are missing.")
    if not entry.verified_on:
        blockers.append("Verification date is missing.")
    if not entry.evidence_urls:
        blockers.append("Evidence URLs are missing.")
    if entry.test_status != "passed":
        blockers.append("A successful test has not been recorded.")
    if entry.test_status == "passed" and not (entry.test_notes.strip() and entry.tested_on and entry.test_evidence_url):
        blockers.append("Test evidence is incomplete.")
    if entry.commercial_use in {"restricted", "prohibited"}:
        blockers.append("Commercial use is restricted or prohibited; do not approve for general/commercial reuse.")
    return blockers


def approval_summary(entry: ApiEntry) -> dict[str, object]:
    blockers = approval_blockers(entry)
    return {"id": entry.id, "ready": not blockers, "blockers": blockers}
