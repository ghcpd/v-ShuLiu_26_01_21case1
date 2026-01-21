"""Tests for the CLI module."""

import io
import json
import sys
import unittest
from unittest.mock import patch

from mini_logtool.cli import main


class TestStatsCommand(unittest.TestCase):
    """Tests for the stats CLI subcommand."""

    def test_stats_text_format(self):
        """Test stats command with text output format."""
        log_input = "[INFO] message1\n[ERROR] message2\n[INFO] message3\n"

        with patch("sys.stdin", io.StringIO(log_input)):
            with patch("sys.stdout", new_callable=io.StringIO) as mock_stdout:
                exit_code = main(["stats", "--format", "text"])

        output = mock_stdout.getvalue()
        self.assertEqual(exit_code, 0)
        self.assertIn("INFO: 2", output)
        self.assertIn("ERROR: 1", output)

    def test_stats_json_format(self):
        """Test stats command with JSON output format."""
        log_input = "[INFO] message1\n[DEBUG] message2\n[INFO] message3\n"

        with patch("sys.stdin", io.StringIO(log_input)):
            with patch("sys.stdout", new_callable=io.StringIO) as mock_stdout:
                exit_code = main(["stats", "--format", "json"])

        output = mock_stdout.getvalue()
        self.assertEqual(exit_code, 0)
        data = json.loads(output)
        self.assertEqual(data["INFO"], 2)
        self.assertEqual(data["DEBUG"], 1)

    def test_stats_default_format(self):
        """Test that default format is text."""
        log_input = "[WARNING] test\n"

        with patch("sys.stdin", io.StringIO(log_input)):
            with patch("sys.stdout", new_callable=io.StringIO) as mock_stdout:
                exit_code = main(["stats"])

        output = mock_stdout.getvalue()
        self.assertEqual(exit_code, 0)
        self.assertIn("WARNING: 1", output)
        # JSON output would have quotes around keys
        self.assertNotIn('"WARNING"', output)

    def test_stats_empty_input(self):
        """Test stats with empty input."""
        with patch("sys.stdin", io.StringIO("")):
            with patch("sys.stdout", new_callable=io.StringIO) as mock_stdout:
                exit_code = main(["stats"])

        output = mock_stdout.getvalue()
        self.assertEqual(exit_code, 0)
        self.assertIn("No log lines found", output)

    def test_stats_unknown_levels(self):
        """Test stats with lines that have no level."""
        log_input = "no level here\n[INFO] valid\n"

        with patch("sys.stdin", io.StringIO(log_input)):
            with patch("sys.stdout", new_callable=io.StringIO) as mock_stdout:
                exit_code = main(["stats", "--format", "json"])

        data = json.loads(mock_stdout.getvalue())
        self.assertEqual(exit_code, 0)
        self.assertEqual(data["INFO"], 1)
        self.assertEqual(data["UNKNOWN"], 1)

    def test_stats_json_output_valid(self):
        """Test that JSON output is valid JSON."""
        log_input = "[ERROR] e1\n[ERROR] e2\n[WARNING] w1\n"

        with patch("sys.stdin", io.StringIO(log_input)):
            with patch("sys.stdout", new_callable=io.StringIO) as mock_stdout:
                main(["stats", "--format", "json"])

        # Should not raise JSONDecodeError
        data = json.loads(mock_stdout.getvalue())
        self.assertIsInstance(data, dict)


class TestFilterCommand(unittest.TestCase):
    """Tests to verify filter command still works."""

    def test_filter_basic(self):
        """Test basic filter functionality."""
        log_input = "[DEBUG] d\n[INFO] i\n[ERROR] e\n"

        with patch("sys.stdin", io.StringIO(log_input)):
            with patch("sys.stdout", new_callable=io.StringIO) as mock_stdout:
                exit_code = main(["filter", "--min-level", "INFO"])

        output = mock_stdout.getvalue()
        self.assertEqual(exit_code, 0)
        self.assertNotIn("[DEBUG]", output)
        self.assertIn("[INFO] i", output)
        self.assertIn("[ERROR] e", output)

    def test_filter_returns_zero(self):
        """Test that filter command returns 0 on success."""
        with patch("sys.stdin", io.StringIO("[INFO] test\n")):
            with patch("sys.stdout", new_callable=io.StringIO):
                exit_code = main(["filter"])

        self.assertEqual(exit_code, 0)


class TestCLIArgumentParsing(unittest.TestCase):
    """Tests for CLI argument parsing."""

    def test_stats_accepts_file_argument(self):
        """Test that stats accepts a file path argument."""
        import tempfile
        import os

        with tempfile.NamedTemporaryFile(mode="w", suffix=".log", delete=False) as f:
            f.write("[INFO] from file\n")
            temp_path = f.name

        try:
            with patch("sys.stdout", new_callable=io.StringIO) as mock_stdout:
                exit_code = main(["stats", temp_path])

            self.assertEqual(exit_code, 0)
            self.assertIn("INFO: 1", mock_stdout.getvalue())
        finally:
            os.unlink(temp_path)

    def test_invalid_format_rejected(self):
        """Test that invalid format option is rejected."""
        with patch("sys.stderr", new_callable=io.StringIO):
            with self.assertRaises(SystemExit) as cm:
                main(["stats", "--format", "invalid"])
        # argparse exits with code 2 for invalid arguments
        self.assertEqual(cm.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
