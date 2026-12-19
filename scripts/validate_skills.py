#!/usr/bin/env python3
"""Validate Agent Skills folder layout and required frontmatter fields.

Uses only the Python standard library. The parser intentionally validates the
small required frontmatter contract without attempting to interpret arbitrary YAML.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def _frontmatter_value(frontmatter: str, key: str) -> tuple[str | None, str | None]:
    matches = re.findall(rf"^{re.escape(key)}:\s*(.*?)\s*$", frontmatter, re.MULTILINE)
    if len(matches) != 1:
        return None, f"expected exactly one '{key}' field"
    value = matches[0].strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
        value = value[1:-1].strip()
    if not value:
        return None, f"'{key}' must not be empty"
    return value, None


def validate_skill_tree(root: Path) -> list[str]:
    """Return validation errors for root/skills; an empty list means valid."""
    skills_dir = root / "skills"
    if not skills_dir.is_dir():
        return ["Missing skills directory: skills"]

    skill_dirs = sorted(path for path in skills_dir.iterdir() if path.is_dir())
    if not skill_dirs:
        return ["No skill folders found in skills/"]

    errors: list[str] = []
    seen_names: set[str] = set()

    for folder in skill_dirs:
        if folder.is_symlink():
            errors.append(f"{folder.name}: skill folders must not be symbolic links")
            continue
        if not NAME_RE.fullmatch(folder.name):
            errors.append(f"{folder.name}: folder name must be lowercase kebab-case")
        manifest = folder / "SKILL.md"
        if not manifest.is_file():
            errors.append(f"{folder.name}: missing SKILL.md")
            continue

        content = manifest.read_text(encoding="utf-8")
        lines = content.splitlines()
        if not lines or lines[0].strip() != "---":
            errors.append(f"{folder.name}: missing YAML frontmatter opening")
            continue
        try:
            closing_index = next(index for index in range(1, len(lines)) if lines[index].strip() == "---")
        except StopIteration:
            errors.append(f"{folder.name}: missing YAML frontmatter closing")
            continue

        frontmatter = "\n".join(lines[1:closing_index])
        name, name_error = _frontmatter_value(frontmatter, "name")
        description, description_error = _frontmatter_value(frontmatter, "description")

        if name_error:
            errors.append(f"{folder.name}: {name_error}")
        elif name:
            if name != folder.name:
                errors.append(f"{folder.name}: frontmatter name '{name}' does not match folder")
            if not NAME_RE.fullmatch(name):
                errors.append(f"{folder.name}: frontmatter name must be lowercase kebab-case")
            if name in seen_names:
                errors.append(f"{folder.name}: duplicate skill name '{name}'")
            seen_names.add(name)

        if description_error:
            errors.append(f"{folder.name}: {description_error}")
        elif description and len(description) > 1024:
            errors.append(f"{folder.name}: description exceeds 1024 characters")

        if not any(line.strip() for line in lines[closing_index + 1:]):
            errors.append(f"{folder.name}: SKILL.md body must not be empty")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate Agent Skills in skills/<name>/SKILL.md.")
    parser.add_argument(
        "--root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="Project root directory (defaults to this repository).",
    )
    args = parser.parse_args()

    errors = validate_skill_tree(args.root.resolve())
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    skill_count = sum(
        1
        for folder in (args.root.resolve() / "skills").iterdir()
        if folder.is_dir() and (folder / "SKILL.md").is_file()
    )
    print(f"Validated {skill_count} skill(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
