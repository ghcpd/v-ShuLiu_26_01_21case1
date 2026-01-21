"""Tests for mini_logtool CLI."""

import json
import sys
import unittest
from io import StringIO
from unittest.mock import patch

from mini_logtool.cli import main


class TestFilterCommand(unittest.TestCase):
    """Test cases for filter CLI subcommand."""

    def test_filter_from_stdin(self):
        """Test filter command reading from stdin."""
        input_data = "[DEBUG] Debug\n[INFO] Info\n[ERROR] Error\n"
        
        with patch("sys.stdin", StringIO(input_data)), \
             patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            result = main(["filter", "--min-level", "INFO", "-"])
        
        self.assertEqual(result, 0)
        output = mock_stdout.getvalue()
        self.assertIn("[INFO]", output)
        self.assertIn("[ERROR]", output)
        self.assertNotIn("[DEBUG]", output)

    def test_filter_default_level(self):
        """Test filter command with default INFO level."""
        input_data = "[DEBUG] Debug\n[INFO] Info\n"
        
        with patch("sys.stdin", StringIO(input_data)), \
             patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            result = main(["filter"])
        
        self.assertEqual(result, 0)
        output = mock_stdout.getvalue()
        self.assertIn("[INFO]", output)
        self.assertNotIn("[DEBUG]", output)


class TestStatsCommand(unittest.TestCase):
    """Test cases for stats CLI subcommand."""

    def test_stats_text_format(self):
        """Test stats command with text format output."""
        input_data = "[INFO] Info 1\n[INFO] Info 2\n[ERROR] Error\n"
        
        with patch("sys.stdin", StringIO(input_data)), \
             patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            result = main(["stats"])
        
        self.assertEqual(result, 0)
        output = mock_stdout.getvalue()
        self.assertIn("Log Level Statistics", output)
        self.assertIn("INFO", output)
        self.assertIn("ERROR", output)
        self.assertIn("2", output)  # Count for INFO
        self.assertIn("1", output)  # Count for ERROR

    def test_stats_json_format(self):
        """Test stats command with JSON format output."""
        input_data = "[INFO] Info 1\n[ERROR] Error\n[INFO] Info 2\n"
        
        with patch("sys.stdin", StringIO(input_data)), \
             patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            result = main(["stats", "--format", "json"])
        
        self.assertEqual(result, 0)
        output = mock_stdout.getvalue()
        
        # Parse JSON output
        data = json.loads(output)
        self.assertEqual(data["INFO"], 2)
        self.assertEqual(data["ERROR"], 1)

    def test_stats_with_unknown_lines(self):
        """Test stats command with lines without log levels."""
        input_data = "[INFO] Info\nNo level\n[ERROR] Error\nAnother no level\n"
        
        with patch("sys.stdin", StringIO(input_data)), \
             patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            result = main(["stats", "--format", "json"])
        
        self.assertEqual(result, 0)
        output = mock_stdout.getvalue()
        
        data = json.loads(output)
        self.assertEqual(data["INFO"], 1)
        self.assertEqual(data["ERROR"], 1)
        self.assertEqual(data["UNKNOWN"], 2)

    def test_stats_empty_input(self):
        """Test stats command with empty input."""
        with patch("sys.stdin", StringIO("")), \
             patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            result = main(["stats"])
        
        self.assertEqual(result, 0)
        output = mock_stdout.getvalue()
        self.assertIn("No log lines found", output)

    def test_stats_stdin_explicit(self):
        """Test stats command with explicit stdin argument."""
        input_data = "[INFO] Info\n[ERROR] Error\n"
        
        with patch("sys.stdin", StringIO(input_data)), \
             patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            result = main(["stats", "-"])
        
        self.assertEqual(result, 0)
        output = mock_stdout.getvalue()
        self.assertIn("INFO", output)
        self.assertIn("ERROR", output)

    def test_stats_from_file(self):
        """Test stats command reading from a file."""
        import tempfile
        import os
        
        # Create a temporary file with log data
        with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".log") as f:
            f.write("[INFO] Info message\n")
            f.write("[ERROR] Error message\n")
            f.write("[INFO] Another info\n")
            temp_path = f.name
        
        try:
            with patch("sys.stdout", new_callable=StringIO) as mock_stdout:
                result = main(["stats", "--format", "json", temp_path])
            
            self.assertEqual(result, 0)
            output = mock_stdout.getvalue()
            
            data = json.loads(output)
            self.assertEqual(data["INFO"], 2)
            self.assertEqual(data["ERROR"], 1)
        finally:
            os.unlink(temp_path)


class TestIntegration(unittest.TestCase):
    """Integration tests combining filter and stats."""

    def test_filter_then_stats_workflow(self):
        """Test a workflow of filtering logs and then getting stats."""
        input_data = "[DEBUG] Debug\n[INFO] Info 1\n[INFO] Info 2\n[ERROR] Error\n"
        
        # First, filter
        with patch("sys.stdin", StringIO(input_data)), \
             patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            result = main(["filter", "--min-level", "INFO"])
        
        self.assertEqual(result, 0)
        filtered_output = mock_stdout.getvalue()
        
        # Now get stats on the filtered output
        with patch("sys.stdin", StringIO(filtered_output)), \
             patch("sys.stdout", new_callable=StringIO) as mock_stdout:
            result = main(["stats", "--format", "json"])
        
        self.assertEqual(result, 0)
        output = mock_stdout.getvalue()
        
        data = json.loads(output)
        # DEBUG should not appear in filtered output
        self.assertNotIn("DEBUG", data)
        self.assertEqual(data["INFO"], 2)
        self.assertEqual(data["ERROR"], 1)


if __name__ == "__main__":
    unittest.main()
