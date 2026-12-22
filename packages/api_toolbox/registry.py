"""Safe local JSON catalogue operations. No network calls or API execution."""
from __future__ import annotations

import json
import os
from pathlib import Path
import tempfile
from typing import Iterable

from .models import ApiEntry

SCHEMA_VERSION = 1


class RegistryError(ValueError):
    """Raised for invalid or inconsistent catalogue operations."""


def load_registry(path: Path) -> list[ApiEntry]:
    if path.is_symlink():
        raise RegistryError(f"Refusing to read a symbolic-link catalogue: {path}")
    if not path.exists():
        return []
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise RegistryError(f"Cannot read catalogue {path}: {exc}") from exc
    if not isinstance(raw, dict) or raw.get("schema_version") != SCHEMA_VERSION:
        raise RegistryError(f"Catalogue must be an object with schema_version={SCHEMA_VERSION}.")
    entries_raw = raw.get("entries")
    if not isinstance(entries_raw, list):
        raise RegistryError("Catalogue 'entries' must be a list.")
    entries = [ApiEntry.from_dict(item) for item in entries_raw]
    ids = [entry.id for entry in entries]
    if len(ids) != len(set(ids)):
        raise RegistryError("Catalogue contains duplicate API ids.")
    return entries


def save_registry(path: Path, entries: Iterable[ApiEntry]) -> None:
    if path.is_symlink():
        raise RegistryError(f"Refusing to overwrite a symbolic-link catalogue: {path}")
    validated = list(entries)
    ids = [entry.id for entry in validated]
    if len(ids) != len(set(ids)):
        raise RegistryError("Cannot save duplicate API ids.")
    for entry in validated:
        entry.validate()
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {"schema_version": SCHEMA_VERSION, "entries": [entry.to_dict() for entry in validated]}
    temp_name: str | None = None
    try:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as handle:
            temp_name = handle.name
            json.dump(payload, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_name, path)
    finally:
        if temp_name and os.path.exists(temp_name):
            os.unlink(temp_name)


def find_entry(entries: Iterable[ApiEntry], api_id: str) -> ApiEntry:
    for entry in entries:
        if entry.id == api_id:
            return entry
    raise RegistryError(f"API '{api_id}' was not found in the catalogue.")


def add_entry(entries: list[ApiEntry], entry: ApiEntry) -> None:
    if any(existing.id == entry.id for existing in entries):
        raise RegistryError(f"API id '{entry.id}' already exists.")
    entries.append(entry)


def search_entries(entries: Iterable[ApiEntry], query: str = "", *, status: str = "", category: str = "") -> list[ApiEntry]:
    needle = query.casefold().strip()
    category_filter = category.casefold().strip()
    return [
        entry for entry in entries
        if (not needle or needle in " ".join((entry.id, entry.name, entry.category, entry.description)).casefold())
        and (not status or entry.status == status)
        and (not category_filter or entry.category.casefold() == category_filter)
    ]
