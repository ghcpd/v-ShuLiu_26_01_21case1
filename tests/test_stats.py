import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from unittest.mock import patch

import mini_logtool
from mini_logtool import cli


class SummarizeLevelsTests(unittest.TestCase):
    def test_counts_known_and_unknown(self) -> None:
        lines = [
            "[INFO] Started app\n",
            "[debug] verbose thing\n",
            "[WARNING] something off\n",
            "[ERROR] failure\n",
            "noise without level\n",
        ]

        summary = mini_logtool.summarize_levels(lines)

        self.assertEqual(
            summary,
            {
                "DEBUG": 1,
                "INFO": 1,
                "WARNING": 1,
                "ERROR": 1,
                "UNKNOWN": 1,
            },
        )

    def test_only_unknown_lines(self) -> None:
        lines = ["no level here\n", "still nothing\n"]

        summary = mini_logtool.summarize_levels(lines)

        self.assertEqual(summary, {"UNKNOWN": 2})


class StatsCliTests(unittest.TestCase):
    def test_text_output_uses_stable_order(self) -> None:
        log_input = """[INFO] ok\n[ERROR] bad\n[INFO] again\n"""
        stdin = io.StringIO(log_input)
        stdout = io.StringIO()

        with patch.object(sys, "stdin", stdin):
            with redirect_stdout(stdout):
                exit_code = cli.main(["stats", "-", "--format", "text"])

        self.assertEqual(exit_code, 0)
        self.assertEqual(stdout.getvalue(), "INFO 2\nERROR 1\n")

    def test_json_output(self) -> None:
        log_input = """[CRITICAL] boom\nunknown line\n"""
        stdin = io.StringIO(log_input)
        stdout = io.StringIO()

        with patch.object(sys, "stdin", stdin):
            with redirect_stdout(stdout):
                exit_code = cli.main(["stats", "-", "--format", "json"])

        self.assertEqual(exit_code, 0)
        parsed = json.loads(stdout.getvalue())
        self.assertEqual(parsed, {"CRITICAL": 1, "UNKNOWN": 1})


class FilterStreamTests(unittest.TestCase):
    def test_respects_min_level(self) -> None:
        log_input = """[DEBUG] verbose\n[INFO] info\n[ERROR] bad\n"""
        infile = io.StringIO(log_input)
        outfile = io.StringIO()

        mini_logtool.filter_stream(infile, outfile, min_level="ERROR")

        outfile.seek(0)
        self.assertEqual(outfile.read(), "[ERROR] bad\n")


if __name__ == "__main__":  # pragma: no cover
    unittest.main()
