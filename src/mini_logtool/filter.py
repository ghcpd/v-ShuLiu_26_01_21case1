"""Core log filtering and (future) summarization helpers."""

from __future__ import annotations

from typing import IO, Iterable, Dict

_LEVEL_ORDER = ["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]
_LEVEL_INDEX = {name: i for i, name in enumerate(_LEVEL_ORDER)}


def _parse_level(line: str) -> str | None:
    """Extract a log level from a line like ``"[INFO] message"``.

    Returns the uppercased level name, or ``None`` if the line does not start
    with a recognized ``[LEVEL]`` prefix.
    """

    line = line.lstrip()
    if not line.startswith("["):
        return None
    closing = line.find("]")
    if closing <= 1:
        return None
    level = line[1:closing].strip().upper()
    return level or None


def _is_at_or_above(level: str, min_level: str) -> bool:
    try:
        return _LEVEL_INDEX[level] >= _LEVEL_INDEX[min_level]
    except KeyError:
        return False


def filter_stream(infile: IO[str], outfile: IO[str], min_level: str = "INFO") -> None:
    """Filter log lines by minimum severity.

    Each input line is expected (but not required) to start with ``"[LEVEL]"``.
    Lines whose level is unknown or below ``min_level`` are discarded.
    """

    min_level = min_level.upper()
    for line in infile:
        level = _parse_level(line)
        if level is None:
            # Unknown or missing level: treat as below threshold.
            continue
        if _is_at_or_above(level, min_level):
            outfile.write(line)


def summarize_levels(lines: Iterable[str]) -> Dict[str, int]:
    """Summarize log levels from an iterable of lines.

    Counts occurrences of known levels in ``_LEVEL_ORDER``. Lines without a
    recognizable level (missing prefix or unknown level name) are grouped
    under ``"UNKNOWN"``. Only levels that appear at least once are included
    in the returned mapping, preserving the order of ``_LEVEL_ORDER`` with
    ``"UNKNOWN"`` appended last when present.
    """

    counts: Dict[str, int] = {level: 0 for level in _LEVEL_ORDER}
    unknown = 0

    for line in lines:
        level = _parse_level(line)
        if level is None or level not in _LEVEL_INDEX:
            unknown += 1
            continue
        counts[level] += 1

    summary: Dict[str, int] = {level: count for level, count in counts.items() if count}
    if unknown:
        summary["UNKNOWN"] = unknown

    return summary
