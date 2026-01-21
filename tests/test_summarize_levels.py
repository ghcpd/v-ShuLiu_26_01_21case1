"""Tests for the summarize_levels function."""

import unittest
from mini_logtool.filter import summarize_levels


class TestSummarizeLevels(unittest.TestCase):
    """Test cases for summarize_levels functionality."""

    def test_basic_level_counting(self):
        """Test counting of standard log levels."""
        lines = [
            "[INFO] Application started\n",
            "[DEBUG] Initializing components\n",
            "[INFO] Loading configuration\n",
            "[ERROR] Connection failed\n",
            "[WARNING] Retrying connection\n",
        ]
        result = summarize_levels(lines)
        self.assertEqual(result["INFO"], 2)
        self.assertEqual(result["DEBUG"], 1)
        self.assertEqual(result["ERROR"], 1)
        self.assertEqual(result["WARNING"], 1)

    def test_case_insensitivity(self):
        """Test that level parsing is case-insensitive."""
        lines = [
            "[info] lowercase\n",
            "[INFO] uppercase\n",
            "[Info] mixed case\n",
        ]
        result = summarize_levels(lines)
        # All should be normalized to uppercase
        self.assertEqual(result["INFO"], 3)

    def test_unknown_lines(self):
        """Test handling of lines without recognizable levels."""
        lines = [
            "Plain text with no level\n",
            "[INFO] Valid log line\n",
            "Another plain line\n",
            "  [INFO] Line with leading whitespace\n",
        ]
        result = summarize_levels(lines)
        self.assertEqual(result["INFO"], 2)
        self.assertEqual(result["UNKNOWN"], 2)

    def test_empty_input(self):
        """Test with empty input."""
        result = summarize_levels([])
        self.assertEqual(result, {})

    def test_all_unknown_lines(self):
        """Test when all lines have no recognizable level."""
        lines = [
            "No level here\n",
            "Another line\n",
            "Yet another\n",
        ]
        result = summarize_levels(lines)
        self.assertEqual(result, {"UNKNOWN": 3})

    def test_custom_levels(self):
        """Test that custom/non-standard levels are captured."""
        lines = [
            "[TRACE] Very detailed\n",
            "[FATAL] System crash\n",
            "[INFO] Normal message\n",
        ]
        result = summarize_levels(lines)
        self.assertEqual(result["TRACE"], 1)
        self.assertEqual(result["FATAL"], 1)
        self.assertEqual(result["INFO"], 1)

    def test_all_standard_levels(self):
        """Test all five standard log levels."""
        lines = [
            "[DEBUG] debug message\n",
            "[INFO] info message\n",
            "[WARNING] warning message\n",
            "[ERROR] error message\n",
            "[CRITICAL] critical message\n",
        ]
        result = summarize_levels(lines)
        self.assertEqual(result["DEBUG"], 1)
        self.assertEqual(result["INFO"], 1)
        self.assertEqual(result["WARNING"], 1)
        self.assertEqual(result["ERROR"], 1)
        self.assertEqual(result["CRITICAL"], 1)

    def test_malformed_brackets(self):
        """Test lines with malformed bracket patterns."""
        lines = [
            "[INFO valid log\n",  # Missing closing bracket
            "INFO] not valid\n",  # Missing opening bracket
            "[] empty brackets\n",  # Empty brackets
            "[ ] space in brackets\n",  # Only space in brackets
            "[INFO] valid\n",  # Valid for comparison
        ]
        result = summarize_levels(lines)
        self.assertEqual(result.get("INFO", 0), 1)
        self.assertEqual(result.get("UNKNOWN", 0), 4)

    def test_iterator_input(self):
        """Test that function works with iterators, not just lists."""
        def line_generator():
            yield "[INFO] First\n"
            yield "[ERROR] Second\n"
            yield "[INFO] Third\n"

        result = summarize_levels(line_generator())
        self.assertEqual(result["INFO"], 2)
        self.assertEqual(result["ERROR"], 1)

    def test_whitespace_handling(self):
        """Test handling of various whitespace scenarios."""
        lines = [
            "  [INFO] Leading spaces before bracket\n",
            "[INFO]No space after bracket\n",
            "[  INFO  ] Spaces in level name\n",
            "\t[DEBUG] Tab before bracket\n",
        ]
        result = summarize_levels(lines)
        # Leading whitespace should be stripped
        self.assertEqual(result.get("INFO", 0), 3)
        self.assertEqual(result.get("DEBUG", 0), 1)


class TestSummarizeLevelsEdgeCases(unittest.TestCase):
    """Edge case tests for summarize_levels."""

    def test_single_line(self):
        """Test with a single line."""
        result = summarize_levels(["[ERROR] Single error\n"])
        self.assertEqual(result, {"ERROR": 1})

    def test_empty_lines(self):
        """Test with empty lines mixed in."""
        lines = [
            "[INFO] Valid\n",
            "\n",
            "",
            "[ERROR] Another\n",
        ]
        result = summarize_levels(lines)
        self.assertEqual(result["INFO"], 1)
        self.assertEqual(result["ERROR"], 1)
        self.assertEqual(result["UNKNOWN"], 2)

    def test_lines_without_newlines(self):
        """Test lines without trailing newlines."""
        lines = [
            "[INFO] No newline",
            "[DEBUG] Also no newline",
        ]
        result = summarize_levels(lines)
        self.assertEqual(result["INFO"], 1)
        self.assertEqual(result["DEBUG"], 1)


if __name__ == "__main__":
    unittest.main()
