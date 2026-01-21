"""Tests for the filter_stream function."""

import io
import unittest
from mini_logtool.filter import filter_stream


class TestFilterStream(unittest.TestCase):
    """Test cases for filter_stream functionality."""

    def test_filter_info_and_above(self):
        """Test filtering at INFO level (default)."""
        infile = io.StringIO(
            "[DEBUG] debug message\n"
            "[INFO] info message\n"
            "[WARNING] warning message\n"
            "[ERROR] error message\n"
        )
        outfile = io.StringIO()

        filter_stream(infile, outfile, min_level="INFO")

        result = outfile.getvalue()
        self.assertNotIn("[DEBUG]", result)
        self.assertIn("[INFO] info message", result)
        self.assertIn("[WARNING] warning message", result)
        self.assertIn("[ERROR] error message", result)

    def test_filter_warning_and_above(self):
        """Test filtering at WARNING level."""
        infile = io.StringIO(
            "[DEBUG] d\n"
            "[INFO] i\n"
            "[WARNING] w\n"
            "[ERROR] e\n"
            "[CRITICAL] c\n"
        )
        outfile = io.StringIO()

        filter_stream(infile, outfile, min_level="WARNING")

        result = outfile.getvalue()
        self.assertNotIn("[DEBUG]", result)
        self.assertNotIn("[INFO]", result)
        self.assertIn("[WARNING]", result)
        self.assertIn("[ERROR]", result)
        self.assertIn("[CRITICAL]", result)

    def test_filter_error_and_above(self):
        """Test filtering at ERROR level."""
        infile = io.StringIO(
            "[INFO] i\n"
            "[WARNING] w\n"
            "[ERROR] e\n"
            "[CRITICAL] c\n"
        )
        outfile = io.StringIO()

        filter_stream(infile, outfile, min_level="ERROR")

        result = outfile.getvalue()
        self.assertNotIn("[INFO]", result)
        self.assertNotIn("[WARNING]", result)
        self.assertIn("[ERROR]", result)
        self.assertIn("[CRITICAL]", result)

    def test_filter_debug_keeps_all(self):
        """Test that DEBUG level keeps all standard levels."""
        infile = io.StringIO(
            "[DEBUG] d\n"
            "[INFO] i\n"
            "[WARNING] w\n"
            "[ERROR] e\n"
            "[CRITICAL] c\n"
        )
        outfile = io.StringIO()

        filter_stream(infile, outfile, min_level="DEBUG")

        result = outfile.getvalue()
        self.assertIn("[DEBUG]", result)
        self.assertIn("[INFO]", result)
        self.assertIn("[WARNING]", result)
        self.assertIn("[ERROR]", result)
        self.assertIn("[CRITICAL]", result)

    def test_filter_critical_only(self):
        """Test that CRITICAL level keeps only critical."""
        infile = io.StringIO(
            "[DEBUG] d\n"
            "[INFO] i\n"
            "[WARNING] w\n"
            "[ERROR] e\n"
            "[CRITICAL] c\n"
        )
        outfile = io.StringIO()

        filter_stream(infile, outfile, min_level="CRITICAL")

        result = outfile.getvalue()
        self.assertNotIn("[DEBUG]", result)
        self.assertNotIn("[INFO]", result)
        self.assertNotIn("[WARNING]", result)
        self.assertNotIn("[ERROR]", result)
        self.assertIn("[CRITICAL]", result)

    def test_filter_case_insensitive_min_level(self):
        """Test that min_level is case-insensitive."""
        infile = io.StringIO("[DEBUG] d\n[INFO] i\n")
        outfile = io.StringIO()

        filter_stream(infile, outfile, min_level="info")  # lowercase

        result = outfile.getvalue()
        self.assertNotIn("[DEBUG]", result)
        self.assertIn("[INFO]", result)

    def test_filter_discards_unknown_lines(self):
        """Test that lines without levels are discarded."""
        infile = io.StringIO(
            "no level here\n"
            "[INFO] valid\n"
            "another no level\n"
        )
        outfile = io.StringIO()

        filter_stream(infile, outfile, min_level="INFO")

        result = outfile.getvalue()
        self.assertNotIn("no level", result)
        self.assertIn("[INFO] valid", result)

    def test_filter_empty_input(self):
        """Test with empty input."""
        infile = io.StringIO("")
        outfile = io.StringIO()

        filter_stream(infile, outfile, min_level="INFO")

        self.assertEqual(outfile.getvalue(), "")

    def test_filter_preserves_line_content(self):
        """Test that line content is preserved exactly."""
        original_line = "[INFO] Message with special chars: @#$%^&*()\n"
        infile = io.StringIO(original_line)
        outfile = io.StringIO()

        filter_stream(infile, outfile, min_level="INFO")

        self.assertEqual(outfile.getvalue(), original_line)


if __name__ == "__main__":
    unittest.main()
