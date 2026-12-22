#!/usr/bin/env python3
"""Run API Toolbox from a repository checkout without installing a package."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "packages"))

from api_toolbox.cli import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())
