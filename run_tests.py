"""Unified test runner for mini_logtool.

Run with:
    python run_tests.py

Prefers pytest if available; otherwise falls back to unittest discovery.
"""

from __future__ import annotations

import sys
from pathlib import Path


# Ensure the local src/ directory is importable without installation.
ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))


def main() -> int:
    try:
        import pytest  # type: ignore
    except ImportError:
        import unittest

        suite = unittest.defaultTestLoader.discover("tests")
        result = unittest.TextTestRunner().run(suite)
        return 0 if result.wasSuccessful() else 1

    return pytest.main(["tests"])


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
