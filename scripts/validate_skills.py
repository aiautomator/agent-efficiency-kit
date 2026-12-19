#!/usr/bin/env python3
"""Validate basic Agent Skills layout and frontmatter without third-party packages."""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS_DIR = ROOT / ".agents" / "skills"
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def fail(message: str) -> None:
    print(f"ERROR: {message}", file=sys.stderr)
    raise SystemExit(1)


def main() -> None:
    if not SKILLS_DIR.is_dir():
        fail(f"Missing skill directory: {SKILLS_DIR.relative_to(ROOT)}")

    skill_dirs = sorted(p for p in SKILLS_DIR.iterdir() if p.is_dir())
    if not skill_dirs:
        fail("No skill folders found")

    errors: list[str] = []
    for folder in skill_dirs:
        manifest = folder / "SKILL.md"
        if not manifest.is_file():
            errors.append(f"{folder.name}: missing SKILL.md")
            continue
        content = manifest.read_text(encoding="utf-8")
        if not content.startswith("---\n"):
            errors.append(f"{folder.name}: missing YAML frontmatter opening")
            continue
        parts = content.split("---", 2)
        if len(parts) < 3:
            errors.append(f"{folder.name}: missing YAML frontmatter closing")
            continue
        frontmatter = parts[1]
        name_match = re.search(r"^name:\s*([^\s]+)\s*$", frontmatter, re.MULTILINE)
        description_match = re.search(r"^description:\s*(.+?)\s*$", frontmatter, re.MULTILINE)
        if not name_match:
            errors.append(f"{folder.name}: missing name field")
        elif name_match.group(1) != folder.name:
            errors.append(f"{folder.name}: frontmatter name does not match folder")
        elif not NAME_RE.fullmatch(name_match.group(1)):
            errors.append(f"{folder.name}: name must be lowercase kebab-case")
        if not description_match or not description_match.group(1).strip():
            errors.append(f"{folder.name}: missing description field")
        if len(content.strip()) == 0:
            errors.append(f"{folder.name}: SKILL.md is empty")

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(1)

    print(f"Validated {len(skill_dirs)} skills:")
    for folder in skill_dirs:
        print(f"  - {folder.name}")


if __name__ == "__main__":
    main()
