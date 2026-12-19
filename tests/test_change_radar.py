"""Fixture-based tests for ChangeRadar's local, read-only impact scanner."""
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
from change_radar.cli import main as cli_main  # noqa: E402
from change_radar.scanner import analyze_changes  # noqa: E402

class ChangeRadarTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def write(self, rel, text):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def test_python_direct_and_indirect_dependants(self):
        self.write("app/core.py", "def run():\n return True\n")
        self.write("app/service.py", "from app.core import run\n")
        self.write("app/controller.py", "from app.service import run\n")
        impact = analyze_changes(self.root, [Path("app/core.py")]).targets[0]
        self.assertEqual(impact.direct_dependants, ("app/service.py",))
        self.assertEqual(impact.indirect_dependants, ("app/controller.py",))

    def test_python_relative_import(self):
        self.write("app/__init__.py", "")
        self.write("app/core.py", "VALUE = 1\n")
        self.write("app/service.py", "from .core import VALUE\n")
        self.assertIn("app/service.py", analyze_changes(self.root, [Path("app/core.py")]).targets[0].direct_dependants)

    def test_python_src_layout(self):
        self.write("src/myapp/core.py", "VALUE = 1\n")
        self.write("src/myapp/service.py", "from myapp.core import VALUE\n")
        self.assertIn("src/myapp/service.py", analyze_changes(self.root, [Path("src/myapp/core.py")]).targets[0].direct_dependants)

    def test_python_packages_layout(self):
        self.write("packages/demo/__init__.py", "")
        self.write("packages/demo/core.py", "VALUE = 1\n")
        self.write("scripts/run_demo.py", "from demo.core import VALUE\n")
        self.assertIn("scripts/run_demo.py", analyze_changes(self.root, [Path("packages/demo/core.py")]).targets[0].direct_dependants)

    def test_typescript_relative_import(self):
        self.write("src/lib/math.ts", "export const add = (a: number, b: number) => a+b;\n")
        self.write("src/components/calc.tsx", "import { add } from '../lib/math';\n")
        self.assertIn("src/components/calc.tsx", analyze_changes(self.root, [Path("src/lib/math.ts")]).targets[0].direct_dependants)

    def test_javascript_reexport_and_require(self):
        self.write("src/shared.js", "module.exports = {};\n")
        self.write("src/index.js", "export { thing } from './shared';\n")
        self.write("src/consumer.cjs", "const shared = require('./shared');\n")
        impact = analyze_changes(self.root, [Path("src/shared.js")]).targets[0]
        self.assertEqual(set(impact.direct_dependants), {"src/index.js", "src/consumer.cjs"})

    def test_related_test_import_edge(self):
        self.write("src/auth.py", "def login():\n pass\n")
        self.write("tests/test_auth.py", "from src.auth import login\n")
        impact = analyze_changes(self.root, [Path("src/auth.py")]).targets[0]
        self.assertEqual(impact.related_tests[0]["match"], "import-dependency")

    def test_test_filename_heuristic_is_labelled(self):
        self.write("src/billing.py", "def invoice():\n pass\n")
        self.write("tests/test_billing_flow.py", "def test_total():\n assert True\n")
        impact = analyze_changes(self.root, [Path("src/billing.py")]).targets[0]
        self.assertEqual(impact.related_tests[0]["match"], "filename/content-heuristic")

    def test_risk_flags(self):
        target = Path("src/api/auth/login.py")
        self.write(target.as_posix(), "def login():\n pass\n")
        flags = {flag.category for flag in analyze_changes(self.root, [target]).targets[0].risk_flags}
        self.assertTrue({"api-contract", "security"}.issubset(flags))

    def test_parse_errors_reported(self):
        self.write("app/good.py", "VALUE = 1\n")
        self.write("app/broken.py", "def broken(:\n pass\n")
        report = analyze_changes(self.root, [Path("app/good.py")])
        self.assertEqual(len(report.parse_errors), 1)
        self.assertIn("app/broken.py", report.parse_errors[0]["file"])

    def test_ignored_directories(self):
        self.write("app/core.py", "VALUE = 1\n")
        self.write("node_modules/pkg/index.js", "import '../app/core';\n")
        self.assertEqual(analyze_changes(self.root, [Path("app/core.py")]).scanned_files, 1)

    def test_unknown_and_outside_targets_rejected(self):
        with self.assertRaises(ValueError):
            analyze_changes(self.root, [Path("missing.py")])
        with tempfile.TemporaryDirectory() as other:
            outside = Path(other) / "outside.py"
            outside.write_text("VALUE=1", encoding="utf-8")
            with self.assertRaises(ValueError):
                analyze_changes(self.root, [outside])

    def test_cli_json_and_fail_on_impact(self):
        self.write("app/core.py", "VALUE = 1\n")
        self.write("app/use.py", "from app.core import VALUE\n")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cli_main(["--root", str(self.root), "--format", "json", "--fail-on-impact", "app/core.py"])
        self.assertEqual(code, 1)
        data = json.loads(out.getvalue())
        self.assertTrue(data["read_only"])
        self.assertEqual(data["targets"][0]["direct_dependants"], ["app/use.py"])

    def test_cli_fail_on_risk(self):
        self.write("migrations/001_change.sql", "SELECT 1;\n")
        with contextlib.redirect_stdout(io.StringIO()):
            code = cli_main(["--root", str(self.root), "--fail-on-risk", "migrations/001_change.sql"])
        self.assertEqual(code, 1)

    def test_no_dependants_not_claimed_safe(self):
        self.write("app/standalone.py", "VALUE = 1\n")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cli_main(["--root", str(self.root), "app/standalone.py"])
        self.assertEqual(code, 0)
        self.assertIn("do not prove a change is safe", out.getvalue())

    def test_analysis_does_not_modify_files(self):
        source = self.write("app/core.py", "VALUE = 1\n")
        before = source.read_bytes()
        analyze_changes(self.root, [Path("app/core.py")])
        self.assertEqual(source.read_bytes(), before)

if __name__ == "__main__":
    unittest.main()
