# mini_logtool

A minimal command-line and library tool for processing line-based text logs.

## Overview

`mini_logtool` provides utilities for filtering and analyzing plain-text log files. It expects each log line to begin with a severity level marker in the format `[LEVEL]`, such as `[INFO]` or `[ERROR]`.

## Features

### 1. Log Filtering

Filter log lines by minimum severity level, keeping only lines at or above a specified threshold.

### 2. Log Statistics

Compute per-level statistics from log files, showing how many lines exist at each severity level.

## Installation

This tool uses only the Python standard library and requires Python 3.8 or later.

To use the library API:

```python
# Add the src directory to your Python path, or install the package
import sys
sys.path.insert(0, "path/to/mini_logtool/src")

from mini_logtool import filter_stream, summarize_levels
```

## API Reference

### `filter_stream(infile, outfile, min_level="INFO")`

Filter log lines by minimum severity level.

**Parameters:**
- `infile` (IO[str]): Input file object to read log lines from
- `outfile` (IO[str]): Output file object to write filtered lines to
- `min_level` (str): Minimum severity level to keep (default: "INFO")

**Recognized Levels (in order):**
- DEBUG
- INFO
- WARNING
- ERROR
- CRITICAL

Lines without a recognized `[LEVEL]` prefix or with levels below the threshold are discarded.

**Example:**

```python
from mini_logtool import filter_stream
import sys

# Filter stdin to stdout, keeping WARNING and above
filter_stream(sys.stdin, sys.stdout, min_level="WARNING")
```

### `summarize_levels(lines)`

Compute statistics on log levels from an iterable of log lines.

**Parameters:**
- `lines` (Iterable[str]): An iterable of log line strings

**Returns:**
- `Dict[str, int]`: A dictionary mapping level names to their counts

Lines without a recognizable `[LEVEL]` prefix are counted under the key `"UNKNOWN"`.

**Example:**

```python
from mini_logtool import summarize_levels

lines = [
    "[INFO] Application started\n",
    "[ERROR] Connection failed\n",
    "[INFO] Retrying connection\n",
    "Plain text line without level\n",
]

stats = summarize_levels(lines)
# Result: {'INFO': 2, 'ERROR': 1, 'UNKNOWN': 1}
```

## CLI Usage

The tool provides two subcommands: `filter` and `stats`.

### Filter Subcommand

Filter log lines by severity level.

**Usage:**

```bash
python -m mini_logtool.cli filter [--min-level LEVEL] [FILE]
```

**Arguments:**
- `--min-level`: Minimum severity level to keep (DEBUG, INFO, WARNING, ERROR, CRITICAL). Default: INFO
- `FILE`: Path to log file, or `-` for stdin (default: stdin)

**Examples:**

```bash
# Filter stdin, keeping INFO and above
cat app.log | python -m mini_logtool.cli filter

# Filter a file, keeping WARNING and above
python -m mini_logtool.cli filter --min-level WARNING app.log

# Filter stdin with ERROR threshold
python -m mini_logtool.cli filter --min-level ERROR < app.log
```

**Exit Codes:**
- `0`: Success
- Non-zero: Error occurred

### Stats Subcommand

Display statistics showing the count of each log level.

**Usage:**

```bash
python -m mini_logtool.cli stats [--format FORMAT] [FILE]
```

**Arguments:**
- `--format`: Output format, either `text` (default) or `json`
- `FILE`: Path to log file, or `-` for stdin (default: stdin)

**Examples:**

```bash
# Get text statistics from stdin
cat app.log | python -m mini_logtool.cli stats

# Get JSON statistics from a file
python -m mini_logtool.cli stats --format json app.log

# Get statistics from stdin explicitly
python -m mini_logtool.cli stats - < app.log
```

**Text Output Format:**

```
Log Level Statistics:
------------------------------
ERROR          :      3
INFO           :     10
UNKNOWN        :      1
WARNING        :      2
```

**JSON Output Format:**

```json
{
  "INFO": 10,
  "WARNING": 2,
  "ERROR": 3,
  "UNKNOWN": 1
}
```

**Exit Codes:**
- `0`: Success
- Non-zero: Error occurred

## Log Format

`mini_logtool` expects log lines to follow this format:

```
[LEVEL] message text
```

Where `LEVEL` is one of: DEBUG, INFO, WARNING, ERROR, CRITICAL (case-insensitive).

**Examples of valid log lines:**

```
[INFO] Application started successfully
[ERROR] Database connection failed
[WARNING] Deprecated API usage detected
  [DEBUG] Verbose diagnostic information
```

Lines without a recognizable level prefix are:
- **Filtered out** by `filter_stream`
- **Counted as "UNKNOWN"** by `summarize_levels`

## Composing Filter and Stats

You can combine filtering and statistics in a pipeline:

```bash
# Get statistics only for ERROR and CRITICAL levels
python -m mini_logtool.cli filter --min-level ERROR < app.log | \
  python -m mini_logtool.cli stats --format json
```

## Running Tests

The project includes a comprehensive test suite covering both the API and CLI functionality.

**Run all tests:**

```bash
python run_tests.py
```

The test runner automatically uses `pytest` if available, otherwise falls back to the standard library `unittest` module.

**Exit codes:**
- `0`: All tests passed
- Non-zero: One or more tests failed

**Test coverage includes:**
- Basic filtering functionality
- Statistics computation for various log formats
- CLI subcommands with different arguments
- Edge cases (empty input, malformed lines, unknown levels)
- Integration tests combining filter and stats

## Requirements

- **Python**: 3.8 or later
- **Platform**: Windows 10+ (tested), but should work on any platform supporting Python 3.8+
- **Dependencies**: Python standard library only (no external packages required)

## License

This is a minimal demonstration tool for educational purposes.
