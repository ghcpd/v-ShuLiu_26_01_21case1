"""Tests for the CLI module."""

import io
import json
import sys
import unittest
from unittest.mock import patch

from mini_logtool.cli import main


class TestStatsCLI(unittest.TestCase):
    """Test cases for the stats CLI subcommand."""

    def test_stats_text_format_basic(self):
        """Stats command with text format should produce human-readable output."""
        log_content = "[INFO] Message 1\n[ERROR] Message 2\n[INFO] Message 3\n"

        with patch("sys.stdin", io.StringIO(log_content)):
            with patch("sys.stdout", new_callable=io.StringIO) as mock_stdout:
                exit_code = main(["stats", "-"])

        self.assertEqual(exit_code, 0)
        output = mock_stdout.getvalue()
        self.assertIn("Total lines: 3", output)
        self.assertIn("INFO: 2", output)
        self.assertIn("ERROR: 1", output)

    def test_stats_json_format_basic(self):
        """Stats command with JSON format should produce valid JSON."""
        log_content = "[INFO] Message 1\n[ERROR] Message 2\n[INFO] Message 3\n"

        with patch("sys.stdin", io.StringIO(log_content)):
            with patch("sys.stdout", new_callable=io.StringIO) as mock_stdout:
                exit_code = main(["stats", "--format", "json", "-"])

        self.assertEqual(exit_code, 0)
        output = mock_stdout.getvalue()
        data = json.loads(output)
        self.assertEqual(data, {"INFO": 2, "ERROR": 1})

    def test_stats_empty_input(self):
        """Stats on empty input should return empty results."""
        with patch("sys.stdin", io.StringIO("")):
            with patch("sys.stdout", new_callable=io.StringIO) as mock_stdout:
                exit_code = main(["stats", "-"])

        self.assertEqual(exit_code, 0)
        output = mock_stdout.getvalue()
        self.assertIn("Total lines: 0", output)

    def test_stats_empty_input_json(self):
        """Stats on empty input in JSON format should return empty object."""
        with patch("sys.stdin", io.StringIO("")):
            with patch("sys.stdout", new_callable=io.StringIO) as mock_stdout:
                exit_code = main(["stats", "--format", "json", "-"])

        self.assertEqual(exit_code, 0)
        output = mock_stdout.getvalue()
        data = json.loads(output)
        self.assertEqual(data, {})

    def test_stats_unknown_lines(self):
        """Stats should count lines without levels as UNKNOWN."""
        log_content = "[INFO] Valid line\nPlain text line\n"

        with patch("sys.stdin", io.StringIO(log_content)):
            with patch("sys.stdout", new_callable=io.StringIO) as mock_stdout:
                exit_code = main(["stats", "--format", "json", "-"])

        self.assertEqual(exit_code, 0)
        output = mock_stdout.getvalue()
        data = json.loads(output)
        self.assertEqual(data, {"INFO": 1, "UNKNOWN": 1})

    def test_stats_all_levels(self):
        """Stats should correctly count all standard levels."""
        log_content = (
            "[DEBUG] Debug\n"
            "[INFO] Info\n"
            "[WARNING] Warning\n"
            "[ERROR] Error\n"
            "[CRITICAL] Critical\n"
        )

        with patch("sys.stdin", io.StringIO(log_content)):
            with patch("sys.stdout", new_callable=io.StringIO) as mock_stdout:
                exit_code = main(["stats", "--format", "json", "-"])

        self.assertEqual(exit_code, 0)
        data = json.loads(mock_stdout.getvalue())
        self.assertEqual(data, {
            "DEBUG": 1,
            "INFO": 1,
            "WARNING": 1,
            "ERROR": 1,
            "CRITICAL": 1,
        })

    def test_stats_text_level_order(self):
        """Text format should display standard levels in severity order."""
        log_content = (
            "[CRITICAL] Critical\n"
            "[DEBUG] Debug\n"
            "[ERROR] Error\n"
        )

        with patch("sys.stdin", io.StringIO(log_content)):
            with patch("sys.stdout", new_callable=io.StringIO) as mock_stdout:
                exit_code = main(["stats", "-"])

        self.assertEqual(exit_code, 0)
        output = mock_stdout.getvalue()
        # Check that DEBUG appears before ERROR appears before CRITICAL
        debug_pos = output.find("DEBUG")
        error_pos = output.find("ERROR")
        critical_pos = output.find("CRITICAL")
        self.assertLess(debug_pos, error_pos)
        self.assertLess(error_pos, critical_pos)


class TestFilterCLI(unittest.TestCase):
    """Test cases for the filter CLI subcommand."""

    def test_filter_basic(self):
        """Filter command should filter lines by minimum level."""
        log_content = "[DEBUG] Debug\n[INFO] Info\n[ERROR] Error\n"

        with patch("sys.stdin", io.StringIO(log_content)):
            with patch("sys.stdout", new_callable=io.StringIO) as mock_stdout:
                exit_code = main(["filter", "--min-level", "INFO", "-"])

        self.assertEqual(exit_code, 0)
        output = mock_stdout.getvalue()
        self.assertNotIn("[DEBUG]", output)
        self.assertIn("[INFO]", output)
        self.assertIn("[ERROR]", output)

    def test_filter_error_level(self):
        """Filter with ERROR level should only show ERROR and CRITICAL."""
        log_content = "[INFO] Info\n[WARNING] Warning\n[ERROR] Error\n[CRITICAL] Critical\n"

        with patch("sys.stdin", io.StringIO(log_content)):
            with patch("sys.stdout", new_callable=io.StringIO) as mock_stdout:
                exit_code = main(["filter", "--min-level", "ERROR", "-"])

        self.assertEqual(exit_code, 0)
        output = mock_stdout.getvalue()
        self.assertNotIn("[INFO]", output)
        self.assertNotIn("[WARNING]", output)
        self.assertIn("[ERROR]", output)
        self.assertIn("[CRITICAL]", output)

    def test_filter_default_level(self):
        """Filter without --min-level should default to INFO."""
        log_content = "[DEBUG] Debug\n[INFO] Info\n"

        with patch("sys.stdin", io.StringIO(log_content)):
            with patch("sys.stdout", new_callable=io.StringIO) as mock_stdout:
                exit_code = main(["filter", "-"])

        self.assertEqual(exit_code, 0)
        output = mock_stdout.getvalue()
        self.assertNotIn("[DEBUG]", output)
        self.assertIn("[INFO]", output)


if __name__ == "__main__":
    unittest.main()
