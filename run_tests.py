"""Unified test runner for mini_logtool.

This script discovers and runs all tests under the tests/ directory.
It prefers pytest if available, otherwise falls back to unittest.

Usage:
    python run_tests.py

Exit codes:
    0 - All tests passed
    Non-zero - One or more tests failed or an error occurred
"""

import sys
import os


def main():
    """Run tests using pytest if available, otherwise use unittest."""
    # Add src to path so tests can import mini_logtool
    src_path = os.path.join(os.path.dirname(__file__), "src")
    if src_path not in sys.path:
        sys.path.insert(0, src_path)
    
    # Try to use pytest first
    try:
        import pytest
        
        # Run pytest with the tests directory
        exit_code = pytest.main([
            "tests",
            "-v",
            "--tb=short",
        ])
        return exit_code
    
    except ImportError:
        # Fall back to unittest
        import unittest
        
        # Discover and run tests
        loader = unittest.TestLoader()
        start_dir = os.path.join(os.path.dirname(__file__), "tests")
        suite = loader.discover(start_dir, pattern="test_*.py")
        
        runner = unittest.TextTestRunner(verbosity=2)
        result = runner.run(suite)
        
        # Return non-zero exit code if there were failures or errors
        if result.wasSuccessful():
            return 0
        else:
            return 1


if __name__ == "__main__":
    sys.exit(main())
