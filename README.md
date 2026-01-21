# mini_logtool

A minimal command-line and library tool for line-based log processing.

## Overview

`mini_logtool` provides utilities for filtering and analyzing plain-text log files. It expects log lines to start with a level marker in the format `[LEVEL]` (e.g., `[INFO]`, `[ERROR]`).

## Features

- **Log Filtering**: Filter log lines by minimum severity level
- **Log Statistics**: Count and summarize occurrences of each log level

## Installation

Clone the repository and ensure the `src` directory is on your Python path:

```bash
cd oswe-large-m5a1s120-low
export PYTHONPATH="$PWD/src:$PYTHONPATH"  # Linux/macOS
# or
set PYTHONPATH=%CD%\src;%PYTHONPATH%       # Windows CMD
```

## API Reference

### `filter_stream(infile, outfile, min_level="INFO")`

Filter log lines by minimum severity.

**Parameters:**
- `infile`: Input file-like object to read log lines from
- `outfile`: Output file-like object to write filtered lines to
- `min_level`: Minimum severity level to keep (default: `"INFO"`)

**Behavior:**
- Lines with recognized levels at or above `min_level` are written to output
- Lines without a recognized level are discarded
- Standard levels in order: `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`

**Example:**
```python
import io
from mini_logtool import filter_stream

infile = io.StringIO("[DEBUG] d\n[INFO] i\n[ERROR] e\n")
outfile = io.StringIO()

filter_stream(infile, outfile, min_level="INFO")
print(outfile.getvalue())
# Output: [INFO] i
#         [ERROR] e
```

### `summarize_levels(lines)`

Summarize log levels from an iterable of lines.

**Parameters:**
- `lines`: An iterable of log line strings

**Returns:**
- `Dict[str, int]`: A dictionary mapping level names to their counts

**Behavior:**
- Parses each line for a `[LEVEL]` prefix
- Level names are normalized to uppercase
- Lines without a recognized level marker are counted under `"UNKNOWN"`
- Custom/non-standard levels are counted as-is

**Example:**
```python
from mini_logtool import summarize_levels

lines = [
    "[INFO] Application started",
    "[ERROR] Connection failed",
    "[INFO] Retrying",
    "No level here",
]

stats = summarize_levels(lines)
print(stats)
# Output: {'INFO': 2, 'ERROR': 1, 'UNKNOWN': 1}
```

## CLI Usage

### Filter Subcommand

Filter log lines by minimum severity level.

```bash
# From stdin
cat app.log | python -m mini_logtool.cli filter --min-level WARNING

# From file
python -m mini_logtool.cli filter --min-level ERROR app.log
```

**Arguments:**
- `--min-level`: Minimum level to keep (default: `INFO`)
- `path`: Log file path or `-` for stdin (default: stdin)

**Exit codes:**
- `0`: Success

### Stats Subcommand

Show per-level statistics for a log stream.

```bash
# Human-readable text output (default)
cat app.log | python -m mini_logtool.cli stats

# JSON output
python -m mini_logtool.cli stats --format json app.log
```

**Arguments:**
- `--format`: Output format, either `text` or `json` (default: `text`)
- `path`: Log file path or `-` for stdin (default: stdin)

**Exit codes:**
- `0`: Success

**Output formats:**

Text format (default):
```
Log Level Statistics (total: 5 lines)
----------------------------------------
  DEBUG: 1
  INFO: 2
  WARNING: 1
  ERROR: 1
```

JSON format:
```json
{
  "DEBUG": 1,
  "ERROR": 1,
  "INFO": 2,
  "UNKNOWN": 0,
  "WARNING": 1
}
```

## How Filter and Stats Work Together

The `filter` and `stats` commands are complementary:

1. Use `stats` to get an overview of log level distribution in a file
2. Use `filter` to extract only the relevant log lines for investigation

Example workflow:
```bash
# First, check the distribution of log levels
python -m mini_logtool.cli stats app.log

# Then filter to see only errors and above
python -m mini_logtool.cli filter --min-level ERROR app.log
```

## Running Tests

Run the test suite from the repository root:

```bash
python run_tests.py
```

The test runner:
- Discovers and runs all tests in the `tests/` directory
- Uses `pytest` if installed, otherwise falls back to `unittest`
- Returns exit code `0` if all tests pass, non-zero on any failure

## Requirements

- Python 3.8+
- No external dependencies (standard library only)
- Supports Windows 10+ and Linux/macOS

## License

This project is provided as-is for educational and evaluation purposes.
