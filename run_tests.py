#!/usr/bin/env python
"""Unified test runner for mini_logtool.

This script discovers and runs all tests under the ``tests/`` directory.
It prefers ``pytest`` if available, otherwise falls back to the standard
library ``unittest`` discovery mechanism.

Usage:
    python run_tests.py

Exit codes:
    0 - All tests passed
    Non-zero - One or more tests failed or an error occurred
"""

import sys
import os

# Ensure the src directory is in the path for imports
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(ROOT_DIR, "src")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)


def run_with_pytest():
    """Run tests using pytest."""
    import pytest
    # Run pytest with the tests directory
    # Using minimal verbosity to avoid custom banners
    return pytest.main([os.path.join(ROOT_DIR, "tests"), "-v"])


def run_with_unittest():
    """Run tests using unittest discovery."""
    import unittest

    # Discover tests in the tests/ directory
    loader = unittest.TestLoader()
    suite = loader.discover(
        start_dir=os.path.join(ROOT_DIR, "tests"),
        pattern="test_*.py",
        top_level_dir=ROOT_DIR,
    )

    # Run the tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Return 0 if all tests passed, 1 otherwise
    return 0 if result.wasSuccessful() else 1


def main():
    """Main entry point for the test runner."""
    try:
        import pytest  # noqa: F401
        use_pytest = True
    except ImportError:
        use_pytest = False

    if use_pytest:
        exit_code = run_with_pytest()
    else:
        exit_code = run_with_unittest()

    return exit_code


if __name__ == "__main__":
    sys.exit(main())
