"""Tests for mini_logtool.filter module."""

import unittest
from io import StringIO

from mini_logtool.filter import filter_stream, summarize_levels


class TestFilterStream(unittest.TestCase):
    """Test cases for filter_stream function."""

    def test_basic_filtering(self):
        """Test filtering with default INFO level."""
        input_lines = "[DEBUG] Debug message\n[INFO] Info message\n[ERROR] Error message\n"
        infile = StringIO(input_lines)
        outfile = StringIO()
        
        filter_stream(infile, outfile, min_level="INFO")
        
        result = outfile.getvalue()
        self.assertIn("[INFO] Info message", result)
        self.assertIn("[ERROR] Error message", result)
        self.assertNotIn("[DEBUG] Debug message", result)

    def test_filter_warning_level(self):
        """Test filtering at WARNING level."""
        input_lines = "[INFO] Info\n[WARNING] Warning\n[ERROR] Error\n[CRITICAL] Critical\n"
        infile = StringIO(input_lines)
        outfile = StringIO()
        
        filter_stream(infile, outfile, min_level="WARNING")
        
        result = outfile.getvalue()
        self.assertNotIn("[INFO]", result)
        self.assertIn("[WARNING]", result)
        self.assertIn("[ERROR]", result)
        self.assertIn("[CRITICAL]", result)

    def test_filter_unknown_levels(self):
        """Test that lines without recognized levels are filtered out."""
        input_lines = "[INFO] Info\nNo level here\n[ERROR] Error\n"
        infile = StringIO(input_lines)
        outfile = StringIO()
        
        filter_stream(infile, outfile, min_level="INFO")
        
        result = outfile.getvalue()
        self.assertIn("[INFO]", result)
        self.assertIn("[ERROR]", result)
        self.assertNotIn("No level here", result)

    def test_empty_input(self):
        """Test filtering with empty input."""
        infile = StringIO("")
        outfile = StringIO()
        
        filter_stream(infile, outfile)
        
        self.assertEqual(outfile.getvalue(), "")


class TestSummarizeLevels(unittest.TestCase):
    """Test cases for summarize_levels function."""

    def test_basic_counting(self):
        """Test basic level counting."""
        lines = [
            "[INFO] First info\n",
            "[ERROR] An error\n",
            "[INFO] Second info\n",
            "[DEBUG] A debug\n",
        ]
        
        result = summarize_levels(lines)
        
        self.assertEqual(result["INFO"], 2)
        self.assertEqual(result["ERROR"], 1)
        self.assertEqual(result["DEBUG"], 1)

    def test_unknown_lines(self):
        """Test that lines without levels are counted as UNKNOWN."""
        lines = [
            "[INFO] Info message\n",
            "No level here\n",
            "Another line without level\n",
            "[ERROR] Error message\n",
        ]
        
        result = summarize_levels(lines)
        
        self.assertEqual(result["INFO"], 1)
        self.assertEqual(result["ERROR"], 1)
        self.assertEqual(result["UNKNOWN"], 2)

    def test_all_standard_levels(self):
        """Test counting all standard log levels."""
        lines = [
            "[DEBUG] Debug\n",
            "[INFO] Info\n",
            "[WARNING] Warning\n",
            "[ERROR] Error\n",
            "[CRITICAL] Critical\n",
        ]
        
        result = summarize_levels(lines)
        
        self.assertEqual(result["DEBUG"], 1)
        self.assertEqual(result["INFO"], 1)
        self.assertEqual(result["WARNING"], 1)
        self.assertEqual(result["ERROR"], 1)
        self.assertEqual(result["CRITICAL"], 1)

    def test_case_insensitivity(self):
        """Test that level parsing is case-insensitive."""
        lines = [
            "[info] lowercase\n",
            "[INFO] uppercase\n",
            "[InFo] mixed case\n",
        ]
        
        result = summarize_levels(lines)
        
        self.assertEqual(result["INFO"], 3)

    def test_empty_input(self):
        """Test with empty input."""
        result = summarize_levels([])
        self.assertEqual(result, {})

    def test_whitespace_handling(self):
        """Test handling of whitespace around levels."""
        lines = [
            "   [INFO] Leading whitespace\n",
            "[ERROR]Trailing text\n",
            "  [ WARNING ] Spaces inside brackets\n",
        ]
        
        result = summarize_levels(lines)
        
        self.assertEqual(result["INFO"], 1)
        self.assertEqual(result["ERROR"], 1)
        self.assertEqual(result["WARNING"], 1)

    def test_malformed_levels(self):
        """Test handling of malformed level markers."""
        lines = [
            "[Unclosed bracket\n",
            "[] Empty brackets\n",
            "[INFO] Valid\n",
            "[ ] Only spaces\n",
        ]
        
        result = summarize_levels(lines)
        
        self.assertEqual(result["INFO"], 1)
        self.assertEqual(result["UNKNOWN"], 3)

    def test_custom_level_names(self):
        """Test that custom level names are counted correctly."""
        lines = [
            "[CUSTOM] Custom level\n",
            "[MYLOG] Another custom\n",
            "[CUSTOM] Second custom\n",
        ]
        
        result = summarize_levels(lines)
        
        self.assertEqual(result["CUSTOM"], 2)
        self.assertEqual(result["MYLOG"], 1)


if __name__ == "__main__":
    unittest.main()
