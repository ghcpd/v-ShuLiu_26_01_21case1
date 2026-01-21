# mini_logtool

A minimal command-line and library tool for line-based log processing.

## Overview

`mini_logtool` provides utilities for working with plain-text log files that use
a `[LEVEL]` prefix format (e.g., `[INFO]`, `[ERROR]`). It offers both a Python
API for programmatic use and a CLI for command-line operations.

### Features

- **Log Filtering**: Filter log lines by minimum severity level
- **Log Statistics**: Generate summaries of log level distribution

## Installation

The tool uses only the Python standard library and supports Python 3.8+.

```bash
# Clone or copy the repository
cd mini_logtool

# The package can be used directly from the src/ directory
# Or install in development mode:
pip install -e .
```

## Log Format

`mini_logtool` expects log lines to start with a level marker in square brackets:

```
[DEBUG] Detailed debugging information
[INFO] General information about program execution
[WARNING] Warning messages for potentially problematic situations
[ERROR] Error messages for serious problems
[CRITICAL] Critical errors that may cause program termination
```

Lines without a recognized `[LEVEL]` prefix are treated as unknown.

## Python API

### `filter_stream(infile, outfile, min_level="INFO")`

Filter log lines by minimum severity level.

```python
from mini_logtool import filter_stream

with open("app.log", "r") as infile:
    with open("errors.log", "w") as outfile:
        filter_stream(infile, outfile, min_level="ERROR")
```

**Parameters:**
- `infile`: Input file-like object (readable text stream)
- `outfile`: Output file-like object (writable text stream)
- `min_level`: Minimum level to include (default: `"INFO"`)

**Behavior:**
- Lines with levels at or above `min_level` are written to `outfile`
- Lines without a recognized level are discarded
- Standard levels in order: `DEBUG`, `INFO`, `WARNING`, `ERROR`, `CRITICAL`

### `summarize_levels(lines)`

Compute statistics over log levels from an iterable of lines.

```python
from mini_logtool import summarize_levels

with open("app.log", "r") as f:
    stats = summarize_levels(f)

print(stats)
# Example output: {'INFO': 150, 'WARNING': 23, 'ERROR': 5, 'UNKNOWN': 2}
```

**Parameters:**
- `lines`: Any iterable of strings (file object, list, generator, etc.)

**Returns:**
- `Dict[str, int]`: Mapping from level name to count of lines at that level
  - Standard levels (e.g., `"INFO"`, `"ERROR"`) are keyed by their name
  - Lines without a recognized level are counted under `"UNKNOWN"`
  - Only levels with count > 0 are included in the result

**Examples:**

```python
# From a list
lines = ["[INFO] Started", "[ERROR] Failed", "Plain text"]
summarize_levels(lines)
# Returns: {'INFO': 1, 'ERROR': 1, 'UNKNOWN': 1}

# From a generator
def read_lines():
    yield "[INFO] Line 1"
    yield "[INFO] Line 2"

summarize_levels(read_lines())
# Returns: {'INFO': 2}

# Empty input
summarize_levels([])
# Returns: {}
```

## Command-Line Interface

The CLI provides two subcommands: `filter` and `stats`.

### `filter` - Filter logs by level

```bash
# Filter stdin, keeping INFO and above (default)
cat app.log | python -m mini_logtool filter

# Filter a file, keeping only ERROR and CRITICAL
python -m mini_logtool filter --min-level ERROR app.log

# Explicit stdin
python -m mini_logtool filter --min-level WARNING -
```

**Arguments:**
- `path`: Log file path or `-` for stdin (default: `-`)
- `--min-level LEVEL`: Minimum level to keep (default: `INFO`)

**Exit codes:**
- `0`: Success

### `stats` - Show log statistics

```bash
# Statistics from stdin (text format)
cat app.log | python -m mini_logtool stats

# Statistics from a file (JSON format)
python -m mini_logtool stats --format json app.log

# Explicit stdin
python -m mini_logtool stats -
```

**Arguments:**
- `path`: Log file path or `-` for stdin (default: `-`)
- `--format {text,json}`: Output format (default: `text`)

**Exit codes:**
- `0`: Success

**Output formats:**

*Text format* (human-readable):
```
Total lines: 180
  DEBUG: 50
  INFO: 100
  WARNING: 20
  ERROR: 8
  CRITICAL: 1
  UNKNOWN: 1
```

*JSON format* (machine-readable):
```json
{"CRITICAL": 1, "DEBUG": 50, "ERROR": 8, "INFO": 100, "UNKNOWN": 1, "WARNING": 20}
```

Note: In text format, standard levels are displayed in severity order (DEBUG,
INFO, WARNING, ERROR, CRITICAL), followed by any non-standard levels
alphabetically. In JSON format, keys are sorted alphabetically.

## Composing Filter and Stats

The `filter` and `stats` commands can be composed using pipes:

```bash
# Get statistics for ERROR+ lines only
python -m mini_logtool filter --min-level ERROR app.log | python -m mini_logtool stats

# Filter then summarize in JSON
cat app.log | python -m mini_logtool filter --min-level WARNING | python -m mini_logtool stats --format json
```

## Running Tests

A unified test runner script is provided at the repository root:

```bash
python run_tests.py
```

This script:
- Discovers and runs all tests in the `tests/` directory
- Uses `pytest` if installed, otherwise falls back to `unittest`
- Exit code `0` means all tests passed; non-zero means failure

To install pytest (optional):
```bash
pip install pytest
```

## Project Structure

```
mini_logtool/
├── src/
│   └── mini_logtool/
│       ├── __init__.py    # Public API exports
│       ├── cli.py         # Command-line interface
│       └── filter.py      # Core filtering and statistics logic
├── tests/
│   ├── __init__.py
│   ├── test_cli.py              # CLI tests
│   ├── test_filter_stream.py    # filter_stream tests
│   └── test_summarize_levels.py # summarize_levels tests
├── run_tests.py           # Unified test runner
└── README.md              # This file
```

## Requirements

- Python 3.8 or higher
- Windows 10+ (also works on Linux/macOS)
- No external dependencies (standard library only)

## License

This project is provided for educational and demonstration purposes.
