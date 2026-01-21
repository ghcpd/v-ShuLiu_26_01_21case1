"""Tests for summarize_levels function."""

import unittest

from mini_logtool.filter import summarize_levels


class TestSummarizeLevels(unittest.TestCase):
    """Test cases for the summarize_levels function."""

    def test_empty_input(self):
        """Empty input should return an empty dict."""
        result = summarize_levels([])
        self.assertEqual(result, {})

    def test_single_info_line(self):
        """Single INFO line should return {'INFO': 1}."""
        lines = ["[INFO] Application started"]
        result = summarize_levels(lines)
        self.assertEqual(result, {"INFO": 1})

    def test_multiple_same_level(self):
        """Multiple lines of the same level should be counted correctly."""
        lines = [
            "[ERROR] First error",
            "[ERROR] Second error",
            "[ERROR] Third error",
        ]
        result = summarize_levels(lines)
        self.assertEqual(result, {"ERROR": 3})

    def test_multiple_different_levels(self):
        """Lines with different levels should each be counted."""
        lines = [
            "[DEBUG] Debug message",
            "[INFO] Info message",
            "[WARNING] Warning message",
            "[ERROR] Error message",
            "[CRITICAL] Critical message",
        ]
        result = summarize_levels(lines)
        self.assertEqual(result, {
            "DEBUG": 1,
            "INFO": 1,
            "WARNING": 1,
            "ERROR": 1,
            "CRITICAL": 1,
        })

    def test_mixed_levels_with_counts(self):
        """Test a realistic mix of log levels."""
        lines = [
            "[INFO] Starting application",
            "[DEBUG] Loading config",
            "[INFO] Config loaded",
            "[WARNING] Deprecated feature used",
            "[INFO] Processing request",
            "[ERROR] Connection failed",
            "[INFO] Retrying...",
            "[INFO] Request completed",
        ]
        result = summarize_levels(lines)
        self.assertEqual(result, {
            "INFO": 5,
            "DEBUG": 1,
            "WARNING": 1,
            "ERROR": 1,
        })

    def test_unknown_lines_no_bracket(self):
        """Lines without [LEVEL] prefix should be counted as UNKNOWN."""
        lines = [
            "This is a plain text line",
            "Another line without level",
        ]
        result = summarize_levels(lines)
        self.assertEqual(result, {"UNKNOWN": 2})

    def test_unknown_lines_empty_bracket(self):
        """Lines with empty brackets should be counted as UNKNOWN."""
        lines = ["[] Empty bracket line"]
        result = summarize_levels(lines)
        self.assertEqual(result, {"UNKNOWN": 1})

    def test_mixed_known_and_unknown(self):
        """Mix of known levels and unrecognized lines."""
        lines = [
            "[INFO] Valid info line",
            "Plain text without level",
            "[ERROR] Valid error line",
            "Another plain line",
        ]
        result = summarize_levels(lines)
        self.assertEqual(result, {
            "INFO": 1,
            "ERROR": 1,
            "UNKNOWN": 2,
        })

    def test_case_insensitivity(self):
        """Level parsing should be case-insensitive."""
        lines = [
            "[info] lowercase info",
            "[Info] Mixed case info",
            "[INFO] uppercase info",
            "[error] lowercase error",
        ]
        result = summarize_levels(lines)
        self.assertEqual(result, {"INFO": 3, "ERROR": 1})

    def test_level_with_spaces(self):
        """Levels with internal spaces should be handled."""
        lines = ["[ INFO ] Level with spaces"]
        result = summarize_levels(lines)
        self.assertEqual(result, {"INFO": 1})

    def test_custom_level_names(self):
        """Non-standard level names should be counted as their own key."""
        lines = [
            "[TRACE] Trace level message",
            "[FATAL] Fatal error",
            "[INFO] Standard info",
        ]
        result = summarize_levels(lines)
        self.assertEqual(result, {
            "TRACE": 1,
            "FATAL": 1,
            "INFO": 1,
        })

    def test_whitespace_prefix(self):
        """Lines with leading whitespace should still be parsed."""
        lines = [
            "  [INFO] Indented line",
            "\t[ERROR] Tab-indented line",
        ]
        result = summarize_levels(lines)
        self.assertEqual(result, {"INFO": 1, "ERROR": 1})

    def test_generator_input(self):
        """summarize_levels should accept any iterable, including generators."""
        def line_generator():
            yield "[INFO] Line 1"
            yield "[INFO] Line 2"
            yield "[ERROR] Line 3"

        result = summarize_levels(line_generator())
        self.assertEqual(result, {"INFO": 2, "ERROR": 1})

    def test_empty_lines(self):
        """Empty lines should be counted as UNKNOWN."""
        lines = ["", "[INFO] Message", ""]
        result = summarize_levels(lines)
        self.assertEqual(result, {"INFO": 1, "UNKNOWN": 2})

    def test_only_bracket_at_start(self):
        """Lines starting with [ but no closing ] should be UNKNOWN."""
        lines = ["[INFO Message without closing bracket"]
        result = summarize_levels(lines)
        self.assertEqual(result, {"UNKNOWN": 1})

    def test_bracket_not_at_start(self):
        """Lines with bracket not at the start should be UNKNOWN."""
        lines = ["Prefix [INFO] not at start"]
        result = summarize_levels(lines)
        self.assertEqual(result, {"UNKNOWN": 1})


class TestSummarizeLevelsEdgeCases(unittest.TestCase):
    """Edge case tests for summarize_levels."""

    def test_single_empty_line(self):
        """Single empty line should return UNKNOWN: 1."""
        result = summarize_levels([""])
        self.assertEqual(result, {"UNKNOWN": 1})

    def test_single_newline(self):
        """Single newline should return UNKNOWN: 1."""
        result = summarize_levels(["\n"])
        self.assertEqual(result, {"UNKNOWN": 1})

    def test_level_only_no_message(self):
        """Line with level but no message should still be counted."""
        lines = ["[INFO]", "[ERROR]"]
        result = summarize_levels(lines)
        self.assertEqual(result, {"INFO": 1, "ERROR": 1})

    def test_very_long_level_name(self):
        """Very long level names should be captured."""
        lines = ["[VERYLONGLEVELNAMETHATISUNUSUAL] Some message"]
        result = summarize_levels(lines)
        self.assertEqual(result, {"VERYLONGLEVELNAMETHATISUNUSUAL": 1})


if __name__ == "__main__":
    unittest.main()
