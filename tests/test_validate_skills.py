"""Unit tests for the Agent Skills validator (standard library only)."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from validate_skills import validate_skill_tree  # noqa: E402


class ValidateSkillsTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.skills = self.root / "skills"
        self.skills.mkdir()

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def write_skill(
        self,
        folder_name: str = "sample-skill",
        *,
        name: str = "sample-skill",
        description: str = "A sample skill for validator tests.",
        body: str = "# Sample Skill\n\nDo the work safely.\n",
    ) -> Path:
        folder = self.skills / folder_name
        folder.mkdir(parents=True)
        (folder / "SKILL.md").write_text(
            f"---\nname: {name}\ndescription: {description}\n---\n\n{body}",
            encoding="utf-8",
        )
        return folder

    def test_accepts_valid_skill(self) -> None:
        self.write_skill()
        self.assertEqual(validate_skill_tree(self.root), [])

    def test_rejects_missing_skills_directory(self) -> None:
        self.skills.rmdir()
        self.assertIn("Missing skills directory: skills", validate_skill_tree(self.root))

    def test_rejects_empty_skills_directory(self) -> None:
        self.assertIn("No skill folders found in skills/", validate_skill_tree(self.root))

    def test_rejects_missing_manifest(self) -> None:
        (self.skills / "sample-skill").mkdir()
        self.assertIn("sample-skill: missing SKILL.md", validate_skill_tree(self.root))

    def test_requires_folder_and_frontmatter_names_to_match(self) -> None:
        self.write_skill(folder_name="sample-skill", name="different-skill")
        self.assertTrue(any("does not match folder" in error for error in validate_skill_tree(self.root)))

    def test_requires_lowercase_kebab_case(self) -> None:
        self.write_skill(folder_name="Sample_Skill", name="Sample_Skill")
        errors = validate_skill_tree(self.root)
        self.assertTrue(any("folder name must be lowercase kebab-case" in error for error in errors))
        self.assertTrue(any("frontmatter name must be lowercase kebab-case" in error for error in errors))

    def test_requires_description(self) -> None:
        self.write_skill(description="")
        self.assertTrue(any("description" in error for error in validate_skill_tree(self.root)))

    def test_rejects_missing_frontmatter_closing(self) -> None:
        folder = self.skills / "sample-skill"
        folder.mkdir()
        (folder / "SKILL.md").write_text("---\nname: sample-skill\ndescription: Example\n", encoding="utf-8")
        self.assertTrue(any("missing YAML frontmatter closing" in error for error in validate_skill_tree(self.root)))

    def test_requires_nonempty_body(self) -> None:
        self.write_skill(body="")
        self.assertTrue(any("body must not be empty" in error for error in validate_skill_tree(self.root)))


if __name__ == "__main__":
    unittest.main()
