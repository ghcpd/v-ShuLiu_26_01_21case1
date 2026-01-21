# mini_logtool

Lightweight helpers and CLI utilities for line-oriented text logs. Supports filtering by severity and summarizing per-level counts for quick inspection.

## Library API

- `filter_stream(infile, outfile, min_level="INFO")`: copy only lines whose parsed level is at or above `min_level` (DEBUG < INFO < WARNING < ERROR < CRITICAL). Lines without a recognizable level are dropped.
- `summarize_levels(lines) -> Dict[str, int]`: count occurrences of known levels from an iterable of lines. Lines without a recognized level are counted under `"UNKNOWN"`. Only levels that appear are returned; order follows the level list with `UNKNOWN` last when present.

## CLI Usage

Invoke via the module entry point:

```bash
python -m mini_logtool.cli filter --min-level WARNING path/to/log.txt
python -m mini_logtool.cli stats --format json path/to/log.txt
```

### `filter`

- Filters lines by minimum level.
- Args: `--min-level` (default INFO), `path` (file path or `-` for stdin).
- Exit code: `0` on success.

### `stats`

- Produces per-level counts using the same parsing rules as `filter`.
- Args: `--format` (`text` or `json`, default `text`), `path` (file path or `-` for stdin).
- Text output: one `LEVEL count` line per level observed, in stable order. JSON output: object mapping levels to counts.
- Exit code: `0` on success.

## Development and Testing

Run the unified test runner from the repository root:

```bash
python run_tests.py
```

The runner prefers `pytest` if installed; otherwise it falls back to `unittest` discovery under `tests/`.
