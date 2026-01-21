"""Tests for filter_stream function."""

import io
import unittest

from mini_logtool.filter import filter_stream


class TestFilterStream(unittest.TestCase):
    """Test cases for the filter_stream function."""

    def test_filter_default_info_level(self):
        """Default filter should keep INFO and above."""
        infile = io.StringIO(
            "[DEBUG] Debug message\n"
            "[INFO] Info message\n"
            "[WARNING] Warning message\n"
            "[ERROR] Error message\n"
            "[CRITICAL] Critical message\n"
        )
        outfile = io.StringIO()

        filter_stream(infile, outfile)

        result = outfile.getvalue()
        self.assertNotIn("[DEBUG]", result)
        self.assertIn("[INFO]", result)
        self.assertIn("[WARNING]", result)
        self.assertIn("[ERROR]", result)
        self.assertIn("[CRITICAL]", result)

    def test_filter_debug_level(self):
        """Filter with DEBUG level should keep all standard levels."""
        infile = io.StringIO(
            "[DEBUG] Debug message\n"
            "[INFO] Info message\n"
        )
        outfile = io.StringIO()

        filter_stream(infile, outfile, min_level="DEBUG")

        result = outfile.getvalue()
        self.assertIn("[DEBUG]", result)
        self.assertIn("[INFO]", result)

    def test_filter_error_level(self):
        """Filter with ERROR level should keep only ERROR and CRITICAL."""
        infile = io.StringIO(
            "[DEBUG] Debug\n"
            "[INFO] Info\n"
            "[WARNING] Warning\n"
            "[ERROR] Error\n"
            "[CRITICAL] Critical\n"
        )
        outfile = io.StringIO()

        filter_stream(infile, outfile, min_level="ERROR")

        result = outfile.getvalue()
        self.assertNotIn("[DEBUG]", result)
        self.assertNotIn("[INFO]", result)
        self.assertNotIn("[WARNING]", result)
        self.assertIn("[ERROR]", result)
        self.assertIn("[CRITICAL]", result)

    def test_filter_critical_level(self):
        """Filter with CRITICAL level should keep only CRITICAL."""
        infile = io.StringIO(
            "[ERROR] Error\n"
            "[CRITICAL] Critical\n"
        )
        outfile = io.StringIO()

        filter_stream(infile, outfile, min_level="CRITICAL")

        result = outfile.getvalue()
        self.assertNotIn("[ERROR]", result)
        self.assertIn("[CRITICAL]", result)

    def test_filter_removes_unknown_lines(self):
        """Lines without a recognized level should be filtered out."""
        infile = io.StringIO(
            "[INFO] Valid line\n"
            "Plain text without level\n"
            "[ERROR] Another valid line\n"
        )
        outfile = io.StringIO()

        filter_stream(infile, outfile, min_level="INFO")

        result = outfile.getvalue()
        self.assertIn("[INFO]", result)
        self.assertIn("[ERROR]", result)
        self.assertNotIn("Plain text", result)

    def test_filter_case_insensitive_min_level(self):
        """min_level parameter should be case-insensitive."""
        infile = io.StringIO("[DEBUG] Debug\n[INFO] Info\n")
        outfile = io.StringIO()

        filter_stream(infile, outfile, min_level="info")

        result = outfile.getvalue()
        self.assertNotIn("[DEBUG]", result)
        self.assertIn("[INFO]", result)

    def test_filter_empty_input(self):
        """Empty input should produce empty output."""
        infile = io.StringIO("")
        outfile = io.StringIO()

        filter_stream(infile, outfile)

        self.assertEqual(outfile.getvalue(), "")

    def test_filter_preserves_line_content(self):
        """Filter should preserve the full line content."""
        original_line = "[INFO] This is a detailed message with special chars: @#$%\n"
        infile = io.StringIO(original_line)
        outfile = io.StringIO()

        filter_stream(infile, outfile, min_level="INFO")

        self.assertEqual(outfile.getvalue(), original_line)

    def test_filter_custom_level_ignored(self):
        """Custom/non-standard levels should be filtered out."""
        infile = io.StringIO(
            "[TRACE] Trace message\n"
            "[INFO] Info message\n"
        )
        outfile = io.StringIO()

        filter_stream(infile, outfile, min_level="DEBUG")

        result = outfile.getvalue()
        self.assertNotIn("[TRACE]", result)
        self.assertIn("[INFO]", result)


if __name__ == "__main__":
    unittest.main()
