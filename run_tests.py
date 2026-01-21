#!/usr/bin/env python
"""Unified test runner for mini_logtool.

This script discovers and runs all tests under the tests/ directory.
It prefers pytest if available, otherwise falls back to unittest.

Usage:
    python run_tests.py

Exit code:
    0  - All tests passed
    >0 - One or more tests failed or an error occurred
"""

import sys
import os

# Ensure the src directory is on the path so tests can import mini_logtool
src_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src")
if src_path not in sys.path:
    sys.path.insert(0, src_path)


def run_with_pytest():
    """Run tests using pytest."""
    import pytest
    # Run pytest with the tests directory
    return pytest.main(["tests", "-v"])


def run_with_unittest():
    """Run tests using unittest discovery."""
    import unittest
    
    # Discover all tests in the tests/ directory
    loader = unittest.TestLoader()
    suite = loader.discover("tests", pattern="test_*.py")
    
    # Run the tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Return 0 if all tests passed, 1 otherwise
    if result.wasSuccessful():
        return 0
    return 1


def main():
    """Main entry point for the test runner."""
    # Change to the script's directory to ensure consistent path handling
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)
    
    try:
        import pytest
        exit_code = run_with_pytest()
    except ImportError:
        # pytest not available, fall back to unittest
        exit_code = run_with_unittest()
    
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
